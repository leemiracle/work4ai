# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/common/00sideimage.rpy](renpy/common/00sideimage.rpy)
- [renpy/execution.py](renpy/execution.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/python.py](renpy/python.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)
- [renpy/styledata/.gitignore](renpy/styledata/.gitignore)
- [renpy/styledata/style_common.pxd](renpy/styledata/style_common.pxd)
- [run.sh](run.sh)
- [scripts/README.rst](scripts/README.rst)
- [scripts/fetch_prism.py](scripts/fetch_prism.py)
- [scripts/generate_styles.py](scripts/generate_styles.py)
- [sphinx/build.sh](sphinx/build.sh)
- [sphinx/source/license.rst](sphinx/source/license.rst)
- [sphinx/source/side_image.rst](sphinx/source/side_image.rst)

</details>



This wiki documents the internal architecture of the Ren'Py visual novel engine codebase at [https://github.com/renpy/renpy](). It targets engine developers who need to understand, modify, or extend the engine. It does not cover game-author API usage (see the official Sphinx docs in `sphinx/source/`). 

For details on overall engine subsystems and architectural relationships, see [System Architecture](#1.1).
For details on the native C/Cython extension layer and build scripts, see [Native Extensions and Build Toolchain](#1.2).
For details on bundled demo games, templates, and test harnesses, see [Sample Projects and Templates](#1.3).

Sources: [README.rst:1-122]()

---

## What is Ren'Py

Ren'Py is a Python-based runtime for visual novels and story-driven games. At runtime a Ren'Py game consists of:

- **Script files** (`.rpy`) parsed into an abstract syntax tree and executed as a linear sequence of `Node` objects ([renpy/ast.py:22-28]()).
- **Displayables** arranged in a scene list and rendered each frame through an OpenGL pipeline or a software fallback.
- **Audio channels** managing concurrent music, sound effect, and voice playback.
- **A rollback system** allowing players to step backward through game history ([renpy/python.py:22-25]()).
- **Screen Language (SL2)** for declaring reactive user interface screens.
- **A launcher** for project creation, building, and distribution.

### Supported Platforms

Platform detection occurs at import time in [renpy/__init__.py:158-191]().

| Module Flag | Platform |
|---|---|
| `renpy.windows` | Windows |
| `renpy.macintosh` | macOS |
| `renpy.linux` | Linux |
| `renpy.android` | Android |
| `renpy.ios` | iOS |
| `renpy.emscripten` | Web (Emscripten / WASM) |
| `renpy.mobile` | True when `android or ios or emscripten` |

Sources: [renpy/__init__.py:158-194]()

---

## Repository Layout

| Path | Contents |
|---|---|
| `renpy/` | Main engine Python package |
| `renpy/display/` | Display core, renderables, scene lists, screen system |
| `renpy/audio/` | Audio channel management and filters |
| `renpy/text/` | Text layout, font loading, FreeType/HarfBuzz integration |
| `renpy/gl2/` | OpenGL 2 model-based rendering pipeline, Live2D, Assimp |
| `renpy/sl2/` | Screen Language 2: AST nodes, parser, displayable bindings |
| `renpy/translation/` | Translation extraction, generation, and merging |
| `renpy/test/` | Automated testing framework |
| `renpy/update/` | Updater state machine and RPU format |
| `renpy/common/` | Built-in `.rpy` scripts (GUI defaults, `00compat.rpy`) |
| `launcher/` | Launcher application (project management, builds) |
| `sphinx/source/` | Sphinx documentation sources |
| `game/` | Tutorial game (also used as a test fixture) |
| `module/` | C extension sources |

Sources: [README.rst:1-122]()

---

## Major Subsystems

Diagram: Ren'Py Engine Subsystem Map

```mermaid
graph TD
    Boot["renpy.bootstrap\nbootstrap()"] --> Init["renpy.__init__\n_install_system_python_hook()"]
    Init --> CoreEngine["Core Engine"]
    Init --> DisplaySystem["Display System"]
    Init --> AudioSystem["Audio System"]
    Init --> DataMgmt["Data Management"]
    Init --> DevTools["Dev Tools"]

    CoreEngine --> ScriptMod["renpy.script.Script"]
    CoreEngine --> ASTMod["renpy.ast.Node"]
    CoreEngine --> ExecMod["renpy.execution.Context"]
    CoreEngine --> ParseMod["renpy.parser / renpy.lexer"]
    CoreEngine --> PythonMod["renpy.python.StoreDict"]
    CoreEngine --> SL2Mod["renpy.sl2.slast.SLScreen"]
    CoreEngine --> ATLMod["renpy.atl.ATLTransformBase"]

    DisplaySystem --> IfaceMod["renpy.display.core.Interface"]
    DisplaySystem --> RenderMod["renpy.display.render.Render"]
    DisplaySystem --> GL2Mod["renpy.gl2.gl2draw.GL2Draw"]
    DisplaySystem --> IMCache["renpy.display.im.Cache"]
    DisplaySystem --> TextMod["renpy.text.text.Text"]

    AudioSystem --> ChanMod["renpy.audio.audio.Channel"]
    AudioSystem --> FiltMod["renpy.audio.filter.AudioFilter"]

    DataMgmt --> LoadSave["renpy.loadsave.save_game / load_game"]
    DataMgmt --> Persist["renpy.persistent._Persistent"]
    DataMgmt --> Trans["renpy.translation.ScriptTranslator"]
    DataMgmt --> Loader["renpy.loader.file_open_callbacks"]

    DevTools --> Launcher["launcher.ProjectManager"]
    DevTools --> LintMod["renpy.lint.lint()"]
    DevTools --> TestMod["renpy.test.TestCase"]
```

Sources: [renpy/__init__.py:32-112](), [renpy/main.py:57-133]()

---

## Key Code Entities

This table maps each subsystem concept to the primary file and class or function that anchors it.

| Subsystem | Primary File | Key Class / Function |
|---|---|---|
| Script loading | `renpy/script.py` | `Script` |
| Script parsing | `renpy/parser.py` | `parse_image_name()` |
| Lexer | `renpy/lexer.py` | `Lexer`, `ParseError` |
| AST nodes | `renpy/ast.py` | `PyCode`, `Scry` |
| Execution context | `renpy/execution.py` | `Context` |
| Python store | `renpy/python.py` | `StoreDict`, `StoreModule` |
| Rollback | `renpy/rollback.py` | `RollbackLog` |
| Global game state | `renpy/game.py` | `script`, `contexts`, `interface`, `log` |
| Display loop | `renpy/display/core.py` | `Interface` |
| OpenGL renderer | `renpy/gl2/gl2draw.py` | `GL2Draw` |
| Render tree node | `renpy/display/render.py` | `Render` |
| Screen language AST | `renpy/sl2/slast.py` | `SLScreen` |
| Text rendering | `renpy/text/text.py` | `Text`, `Layout` |
| ATL transforms | `renpy/atl.py` | `ATLTransformBase`, `Transform` |
| Audio channels | `renpy/audio/audio.py` | `Channel` |
| Audio filters | `renpy/audio/filter.py` | `AudioFilter` |
| Persistent data | `renpy/persistent.py` | `_Persistent` |
| Translation | `renpy/translation/` | `ScriptTranslator` |
| Launcher | `launcher/` | `ProjectManager` |
| Testing | `renpy/test/` | `TestCase`, `TestSuite` |

Sources: [renpy/script.py:96-117](), [renpy/parser.py:62-99](), [renpy/execution.py:151-174](), [renpy/python.py:78-115]()

---

## Startup Sequence

Diagram: Engine Startup Sequence

```mermaid
sequenceDiagram
    participant OS as "renpy.py (entry point)"
    participant Boot as "renpy.bootstrap.bootstrap()"
    participant Init as "renpy.__init__ hook"
    participant Main as "renpy.main.run()"
    participant Ctx as "renpy.execution.Context"
    participant Iface as "renpy.display.core.Interface"

    OS->>Boot: launch
    Boot->>Init: install hooks / package search
    Boot->>Main: run(restart=False)
    Main->>Main: "renpy.python.clean_stores()"
    Main->>Ctx: "Context(True) → game.contexts[0]"
    Main->>Ctx: "goto_label('_start' or 'start')"
    Main->>Iface: "enter_context()"
    Main->>Main: "renpy.execution.run_context(True)"
    Iface->>Iface: "interact() loop / draw_screen()"
```

`renpy.main.run()` ([renpy/main.py:57-133]()) resets store dicts, loads cached screen analysis, constructs a fresh `Context`, jumps to `_start` or `start`, and then delegates to `Interface.enter_context()` and `run_context()`.

Sources: [renpy/main.py:57-133](), [renpy/bootstrap.py:197-225]()

---

## Global Game State

All global runtime state is held in `renpy/game.py` as module-level references, accessible throughout the engine as `renpy.game.*`:

| Variable | Type | Purpose |
|---|---|---|
| `game.script` | `renpy.script.Script` | All loaded AST nodes and label map |
| `game.context()` | `renpy.execution.Context` | Current execution context |
| `game.contexts` | `list[Context]` | Context stack; menus push a new context |
| `game.interface` | `renpy.display.core.Interface` | Active display manager |
| `game.log` | `renpy.rollback.RollbackLog` | Rollback log for the running game |
| `game.preferences` | `renpy.preferences.Preferences` | Persistent player preferences |

Sources: [renpy/game.py:33-107]()

---

## Data Flow: Script Statement to Rendered Frame

Diagram: Data Flow from Statement to Window

```mermaid
graph LR
    RPYFile[".rpy file"] --> ParserFn["renpy.parser"]
    ParserFn --> SayNode["renpy.ast.Node"]
    SayNode --> CtxExec["renpy.execution.Context\nexecute()"]
    CtxExec --> ShowScreen["renpy.display.screen\nshow_screen()"]
    ShowScreen --> SLScreenExec["renpy.sl2.slast.SLScreen"]
    SLScreenExec --> TextObj["renpy.text.text.Text"]
    TextObj --> RenderObj["renpy.display.render.Render"]
    RenderObj --> GL2Draw["renpy.gl2.gl2draw.GL2Draw"]
    GL2Draw --> SDLWindow["SDL Window"]
```

Sources: [renpy/ast.py:22-42](), [renpy/execution.py:151-174](), [renpy/main.py:57-133]()

---

## Wiki Navigation & Child Pages

- [System Architecture](#1.1) — Describe overall engine architecture and cross-subsystem interactions.
- [Native Extensions and Build Toolchain](#1.2) — Document C/Cython native layer (`src/`), pygame SDL bindings, and generators (`scripts/`).
- [Sample Projects and Templates](#1.3) — Document bundled projects (`the_question`, tutorial, `gui/` template, `testcases/`, and documentation examples).

Sources: [README.rst:1-122]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/character.py](renpy/character.py)
- [renpy/common/00compat.rpy](renpy/common/00compat.rpy)
- [renpy/config.py](renpy/config.py)
- [renpy/display/anim.py](renpy/display/anim.py)
- [renpy/display/behavior.py](renpy/display/behavior.py)
- [renpy/display/core.py](renpy/display/core.py)
- [renpy/display/layout.py](renpy/display/layout.py)
- [renpy/display/transition.py](renpy/display/transition.py)
- [renpy/execution.py](renpy/execution.py)
- [renpy/exports/__init__.py](renpy/exports/__init__.py)
- [renpy/exports/actionexports.py](renpy/exports/actionexports.py)
- [renpy/exports/contextexports.py](renpy/exports/contextexports.py)
- [renpy/exports/debugexports.py](renpy/exports/debugexports.py)
- [renpy/exports/displayexports.py](renpy/exports/displayexports.py)
- [renpy/exports/loaderexports.py](renpy/exports/loaderexports.py)
- [renpy/exports/mediaexports.py](renpy/exports/mediaexports.py)
- [renpy/exports/persistentexports.py](renpy/exports/persistentexports.py)
- [renpy/exports/platformexports.py](renpy/exports/platformexports.py)
- [renpy/exports/predictexports.py](renpy/exports/predictexports.py)
- [renpy/exports/restartexports.py](renpy/exports/restartexports.py)
- [renpy/exports/rollbackexports.py](renpy/exports/rollbackexports.py)
- [renpy/exports/sayexports.py](renpy/exports/sayexports.py)
- [renpy/exports/scriptexports.py](renpy/exports/scriptexports.py)
- [renpy/exports/statementexports.py](renpy/exports/statementexports.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/python.py](renpy/python.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)
- [sphinx/source/age.rst](sphinx/source/age.rst)
- [sphinx/source/changelog.rst](sphinx/source/changelog.rst)
- [sphinx/source/config.rst](sphinx/source/config.rst)
- [sphinx/source/incompatible.rst](sphinx/source/incompatible.rst)

</details>



## Purpose and Scope
This document details the overall engine architecture of Ren'Py, describing the interplay between the script execution layer, the display and rendering subsystems, the audio system, data management (rollback, persistence, saves), and development tooling. It defines the primary execution paths and data flows across the core engine components.

Sources: `[renpy/__init__.py:1-194](), [renpy/main.py:57-134]()`

## Architectural Layers

Ren'Py follows a clear layered design that separates concerns and provides well-defined interfaces between subsystems:

### High-Level Layer Overview (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Layer 1: Content Creation"
        RpyFiles[".rpy Script Files"]
        Assets["Image/Audio Assets"]
        Screens["Screen Definitions"]
    end
    
    subgraph "Layer 2: Parsing and Compilation"
        Parser["renpy.parser<br/>renpy.lexer"]
        AST["renpy.ast.Node"]
        SL2["renpy.sl2.slparser<br/>renpy.sl2.slast"]
    end
    
    subgraph "Layer 3: Core Execution Engine"
        Script["renpy.script.Script"]
        Execution["renpy.execution.Context"]
        Python["renpy.python<br/>StoreModules"]
    end
    
    subgraph "Layer 4: Display System"
        Displayables["renpy.display.displayable.Displayable<br/>renpy.display.layout.Container"]
        Render["renpy.display.render.Render"]
        Transform["renpy.display.transform"]
    end
    
    subgraph "Layer 5: Rendering Backends"
        GL2["renpy.gl2.gl2draw.GL2Draw"]
        Software["renpy.display.swdraw"]
    end
    
    subgraph "Cross-Cutting: State and Resources"
        Config["renpy.config"]
        Loader["renpy.loader"]
        Rollback["renpy.rollback.RollbackLog"]
        SaveLoad["renpy.loadsave"]
    end
    
    RpyFiles --> Parser
    Screens --> SL2
    Parser --> AST
    SL2 --> Displayables
    AST --> Script
    Script --> Execution
    Execution --> Python
    Execution --> Displayables
    Displayables --> Render
    Transform --> Render
    Render --> GL2
    Render --> Software
    
    Config --> Execution
    Assets --> Loader
    Loader --> Displayables
    Execution --> Rollback
    Rollback --> SaveLoad
```

**Layer 1 (Content):** User-created `.rpy` files, assets, and screen definitions. These are the inputs to the engine.

**Layer 2 (Parsing):** The `renpy.parser` and `renpy.lexer` modules parse `.rpy` files into `renpy.ast.Node` objects. Screen Language is parsed by `renpy.sl2.slparser` into `renpy.sl2.slast.SLNode` trees `[renpy/parser.py:22-38]()`.

**Layer 3 (Execution):** The `renpy.script.Script` object manages the parsed script. `renpy.execution.Context` executes statements, maintaining the call stack and managing control flow. Python integration occurs through `renpy.python` store modules `[renpy/python.py:78-105]()`.

**Layer 4 (Display):** Displayable objects (`renpy.display.displayable.Displayable`) represent visual elements `[renpy/display/core.py:38-40]()`. These are transformed and rendered into `renpy.display.render.Render` trees `[renpy/display/layout.py:31-32]()`.

**Layer 5 (Backend):** Either `renpy.gl2.gl2draw.GL2Draw` (OpenGL) or `renpy.display.swdraw` (software renderer) draws the final output.

**Cross-Cutting:** `renpy.config` controls behavior across all layers `[renpy/config.py:22-38]()`, `renpy.loader` provides unified asset access, and `renpy.rollback.RollbackLog` with `renpy.loadsave` manage state persistence `[renpy/python.py:61-72]()`.

Sources: `[renpy/__init__.py:32-112](), [renpy/display/core.py:33-40](), [renpy/config.py:22-38]()`

## Script Parsing and Compilation

The front-end of Ren'Py transforms human-readable `.rpy` script files into executable representations through a multi-stage parsing and compilation process.

### Parsing Pipeline (Code Entity Mapping)

```mermaid
graph LR
    subgraph "Lexical Analysis"
        RpyFile[".rpy Source File"]
        Lexer["renpy.lexer.Lexer"]
        Tokens["Logical Lines"]
    end
    
    subgraph "Syntactic Analysis"
        Parser["renpy.parser"]
        AST["renpy.ast.Node Tree"]
    end
    
    subgraph "Compilation"
        PyCode["renpy.ast.PyCode"]
        Bytecode["Python Bytecode"]
        Script["renpy.script.Script"]
    end
    
    subgraph "Script Database"
        ScriptNode["script.namemap<br/>dict[str, Node]"]
        AllScripts["script.all_scripts<br/>dict[str, list]"]
    end
    
    RpyFile --> Lexer
    Lexer --> Tokens
    Tokens --> Parser
    Parser --> AST
    AST --> PyCode
    PyCode --> Bytecode
    AST --> Script
    Script --> ScriptNode
    Script --> AllScripts
```

The `renpy.lexer.Lexer` class tokenizes `.rpy` files into logical lines. The `renpy.parser` module parses these into `renpy.ast.Node` subclasses representing different statement types `[renpy/parser.py:22-38]()`. Python code is compiled into bytecode via `renpy.ast.PyCode` objects `[renpy/ast.py:78-158]()`. The `renpy.script.Script` class maintains the parsed script in `script.namemap` (mapping labels to nodes) and `script.all_scripts` (file-to-statements mapping).

Sources: `[renpy/parser.py:22-38](), [renpy/ast.py:78-158]()`

### AST Node Types and Statement Execution

The Abstract Syntax Tree consists of `renpy.ast.Node` subclasses, each implementing `execute()` and `predict()` methods `[renpy/ast.py:25-48]()`:

| Node Type | Class | Key Methods | Purpose |
|-----------|-------|-------------|---------|
| Say | `renpy.ast.Say` | `execute()`, `predict()` | Character dialogue |
| Menu | `renpy.ast.Menu` | `execute()` | Choice menus |
| Python | `renpy.ast.Python` | `execute()`, `py_exec()` | Python code blocks |
| Jump | `renpy.ast.Jump` | `execute()` | Control flow jumps |
| Call | `renpy.ast.Call` | `execute()` | Subroutine calls |
| Show | `renpy.ast.Show` | `execute()`, `predict()` | Display images |
| With | `renpy.ast.With` | `execute()` | Transitions |
| Scene | `renpy.ast.Scene` | `execute()` | Scene changes |

Each node type has a `node.next` pointer to the subsequent statement, forming a linked list through the script. Labels are entry points stored in `renpy.script.Script.namemap`.

Sources: `[renpy/ast.py:25-48]()`

## Execution Engine

The execution engine interprets the AST and manages the runtime state of the game.

### Execution Context and Call Stack

```mermaid
graph TB
    subgraph "renpy.execution.Context"
        Current["current: str<br/>(label name)"]
        CallStack["call_stack: list<br/>ExecutionStackFrame"]
        SceneListsObj["scene_lists<br/>SceneLists"]
        DynamicStack["dynamic_stack: list"]
    end
    
    subgraph "renpy.execution.ExecutionStackFrame"
        Return["return_node: Node"]
        NextNode["next_node: Node"]
        Locals["locals: dict"]
    end
    
    subgraph "renpy.game"
        Contexts["contexts: list<br/>Context"]
        Log["log: RollbackLog"]
        Interface["interface: Interface"]
    end
    
    subgraph "Execution Flow"
        RunContext["renpy.execution.run_context"]
        ExecuteNode["node.execute()"]
        Interact["interface.interact()"]
    end
    
    Current --> RunContext
    CallStack --> ExecuteNode
    SceneListsObj --> Interact
    
    RunContext --> ExecuteNode
    ExecuteNode --> |"advances"| Current
    ExecuteNode --> |"may call"| Interact
    
    Contexts --> Current
    Log --> |"checkpoints"| ExecuteNode
    Interface --> |"returns event"| ExecuteNode
```

The `renpy.execution.Context` object represents an execution context (main game, menu, replay). It maintains execution state pointers, call stacks, and scene lists `[renpy/main.py:108-116]()`. The `renpy.main.run()` function initializes contexts and drives the main entry point `[renpy/main.py:57-134]()`.

Sources: `[renpy/main.py:57-134]()`

### Python Integration and Store System

```mermaid
graph LR
    subgraph "Store Modules"
        StoreMain["store<br/>(main namespace)"]
        StoreDict["renpy.python.StoreDict<br/>(custom dict subclass)"]
        StoreModule["renpy.python.StoreModule"]
    end
    
    subgraph "Variable Access"
        PyCode["renpy.ast.PyCode"]
        PyExec["renpy.python.py_exec"]
        PyEval["renpy.python.py_eval"]
    end
    
    subgraph "Rollback Tracking"
        StoreOld["StoreDict.old<br/>DictItems"]
        Changes["get_changes()"]
        RollbackLog["renpy.rollback.RollbackLog"]
    end
    
    StoreMain --> StoreDict
    StoreDict --> StoreModule
    
    PyCode --> PyExec
    PyCode --> PyEval
    PyExec --> StoreDict
    PyEval --> StoreDict
    
    StoreDict --> StoreOld
    StoreOld --> Changes
    Changes --> RollbackLog
```

Python code executes in store modules (`renpy.python.StoreModule`), which use `renpy.python.StoreDict` as their `__dict__` `[renpy/python.py:78-115]()`. `StoreDict` tracks changes for rollback by maintaining `old` snapshots and capturing deltas via `get_changes()` `[renpy/python.py:116-186]()`.

Sources: `[renpy/python.py:78-186]()`

## State Management and Rollback

Ren'Py implements sophisticated state management allowing players to rollback to previous game states.

### Rollback Architecture

```mermaid
graph TB
    subgraph "Rollback Log"
        RBLog["renpy.rollback.RollbackLog"]
        Forward["forward: list<br/>RollbackEntry"]
        RollbackStack["rollback: list<br/>RollbackEntry"]
        Current["current: RollbackEntry"]
    end
    
    subgraph "RollbackEntry"
        NodeRef["node: Node"]
        Stores["stores: dict<br/>changes per store"]
        Context["context: ContextState"]
        RNGState["random: bytes"]
    end
    
    subgraph "Change Tracking"
        StoreDict["renpy.python.StoreDict"]
        GetChanges["get_changes()"]
        Checkpoint["checkpoint()"]
    end
    
    subgraph "Operations"
        BeginRB["log.begin()"]
        CompleteRB["log.complete()"]
        RollbackOp["log.rollback()"]
        RollForward["log.forward()"]
    end
    
    RBLog --> Forward
    RBLog --> RollbackStack
    RBLog --> Current
    
    Current --> NodeRef
    Current --> Stores
    Current --> Context
    Current --> RNGState
    
    StoreDict --> GetChanges
    GetChanges --> Checkpoint
    
    BeginRB --> |"creates"| Current
    CompleteRB --> |"finalizes"| Current
    RollbackOp --> |"restores from"| RollbackStack
    RollForward --> |"reapplies from"| Forward
```

The `renpy.rollback.RollbackLog` maintains checkpoint histories. `begin_stores()` marks the start of rollback periods across all store dictionaries `[renpy/python.py:188-195]()`.

Sources: `[renpy/python.py:116-195]()`

### Save/Load System

`renpy.loadsave` handles serialization of game state, combining rollback history, store dictionary snapshots, and persistent data into loadable archives.

Sources: `[renpy/python.py:116-186]()`

## Display and Rendering System

The display system transforms logical displayable objects into rendered pixels through a hierarchical rendering pipeline.

### Display Tree and Scene Management

```mermaid
graph TB
    subgraph "Scene Organization"
        SceneLists["renpy.display.scenelists.SceneLists"]
        Layers["layers: dict<br/>str -> list[SceneListEntry]"]
        Entry["SceneListEntry<br/>(tag, zorder, displayable)"]
    end
    
    subgraph "Displayable Hierarchy"
        Displayable["renpy.display.displayable.Displayable"]
        Container["renpy.display.layout.Container"]
        Position["renpy.display.layout.Position"]
        Transform["renpy.display.transform.Transform"]
        Image["renpy.display.im.Image"]
    end
    
    subgraph "Rendering Process"
        RenderFunc["renpy.display.render.render()"]
        RenderObj["renpy.display.render.Render"]
        Blit["render.blit()"]
    end
    
    SceneLists --> Layers
    Layers --> Entry
    Entry --> Displayable
    
    Displayable --> Container
    Displayable --> Transform
    Displayable --> Image
    Container --> Position
    
    Displayable --> |"render(w, h, st, at)"| RenderFunc
    RenderFunc --> RenderObj
    Container --> |"render children"| RenderFunc
    RenderObj --> Blit
```

`renpy.display.scenelists.SceneLists` organizes displayables into layers `[renpy/display/core.py:39]()`. All visual elements inherit from `renpy.display.displayable.Displayable`, implementing `render(width, height, st, at)` `[renpy/display/core.py:38]()`. Container classes like `renpy.display.layout.Container` manage child lists and bounds `[renpy/display/layout.py:95-128]()`.

Sources: `[renpy/display/core.py:38-40](), [renpy/display/layout.py:95-128]()`

### Rendering Pipeline and Backend

```mermaid
graph TB
    subgraph "Frame Generation"
        Interface["Interface.interact()"]
        RenderScreen["Interface.render_screen()"]
        SceneListsRender["scene_lists.render()"]
    end
    
    subgraph "Render Tree Construction"
        RootRender["Root Render Object"]
        LayerRender["Per-Layer Renders"]
        ChildRender["Child Displayable Renders"]
    end
    
    subgraph "Backend Selection"
        DrawInit["renpy.display.draw"]
        GL2Draw["GL2Draw<br/>(renpy.gl2.gl2draw)"]
        SwDraw["SWDraw<br/>(renpy.display.swdraw)"]
    end
    
    subgraph "OpenGL Backend"
        DrawScreen["draw_screen()"]
        Models["GL2Model objects"]
        Shaders["GL2Shader programs"]
        Textures["GL2Texture objects"]
    end
    
    Interface --> RenderScreen
    RenderScreen --> SceneListsRender
    SceneListsRender --> RootRender
    RootRender --> LayerRender
    LayerRender --> ChildRender
    
    RootRender --> DrawInit
    DrawInit --> GL2Draw
    DrawInit --> SwDraw
    
    GL2Draw --> DrawScreen
    DrawScreen --> Models
    DrawScreen --> Shaders
    DrawScreen --> Textures
```

The rendering backend (`GL2Draw` or `SWDraw`) consumes the hierarchical `Render` output tree and rasterizes elements onto the display surface `[renpy/display/core.py:185-200]()`.

Sources: `[renpy/display/core.py:185-200]()`

## Cross-Cutting Systems

Several systems span multiple architectural layers, providing fundamental services throughout the engine.

### Configuration System

`renpy.config` manages configuration variables (`screen_width`, `screen_height`, callbacks, file paths) that govern global engine state `[renpy/config.py:36-165]()`.

Sources: `[renpy/config.py:36-165]()`

### Main Loop and Event Processing

```mermaid
graph TB
    subgraph "Main Loop (renpy.main.run)"
        Init["Initialization"]
        ContextSetup["Setup Context"]
        RunContext["renpy.execution.run_context"]
    end
    
    subgraph "Execution Loop"
        Execute["Execute Statement"]
        CheckInteract["Need Interaction?"]
        Interact["Interface.interact()"]
    end
    
    subgraph "Interface.interact"
        Render["Render Scene"]
        PygameEvents["pygame.event.get()"]
        DispatchEvent["Event Dispatch"]
        ProcessEvent["Displayable.event()"]
    end
    
    subgraph "Event Types"
        KeyEvent["KEYDOWN/KEYUP"]
        MouseEvent["MOUSEBUTTONDOWN"]
        TimeEvent["TIMEEVENT"]
        Periodic["PERIODIC"]
    end
    
    Init --> ContextSetup
    ContextSetup --> RunContext
    RunContext --> Execute
    Execute --> CheckInteract
    CheckInteract --> |"yes"| Interact
    CheckInteract --> |"no"| Execute
    Interact --> |"returns value"| Execute
    
    Interact --> Render
    Render --> PygameEvents
    PygameEvents --> KeyEvent
    PygameEvents --> MouseEvent
    PygameEvents --> TimeEvent
    PygameEvents --> Periodic
    KeyEvent --> DispatchEvent
    MouseEvent --> DispatchEvent
    DispatchEvent --> ProcessEvent
    ProcessEvent --> |"returns value"| Interact
```

The engine runs via `renpy.main.run()`, alternating between script execution (`renpy.execution.run_context()`) and user interaction loops `[renpy/main.py:57-134]()`. Pygame event dispatching handles inputs through `renpy.display.behavior` `[renpy/display/behavior.py:42-214]()`.

Sources: `[renpy/main.py:57-134](), [renpy/display/behavior.py:42-214]()`

## Engine Initialization and Lifecycle

The engine initializes through `renpy.bootstrap`, loads modules via `renpy.__init__`, cleans and sets up stores (`renpy.python.clean_stores()`), and starts execution with `renpy.main.run(restart)` `[renpy/main.py:57-68]()`.

Sources: `[renpy/main.py:57-68](), [renpy/__init__.py:109-112]()`

---

# Page: Native Extensions and Build Toolchain

# Native Extensions and Build Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [renpy/gl2/gl2functions.py](renpy/gl2/gl2functions.py)
- [renpy/pygame/__init__.py](renpy/pygame/__init__.py)
- [renpy/pygame/color.pxd](renpy/pygame/color.pxd)
- [renpy/pygame/controller.pyx](renpy/pygame/controller.pyx)
- [renpy/pygame/display.pyx](renpy/pygame/display.pyx)
- [renpy/pygame/image.pyx](renpy/pygame/image.pyx)
- [renpy/pygame/joystick.pyx](renpy/pygame/joystick.pyx)
- [renpy/pygame/key.pyx](renpy/pygame/key.pyx)
- [renpy/pygame/locals.pyx](renpy/pygame/locals.pyx)
- [renpy/pygame/rect.pxd](renpy/pygame/rect.pxd)
- [renpy/pygame/scrap.pyx](renpy/pygame/scrap.pyx)
- [renpy/pygame/sdl.pxd](renpy/pygame/sdl.pxd)
- [renpy/pygame/sdl3_gfx.pxd](renpy/pygame/sdl3_gfx.pxd)
- [renpy/pygame/sdl_image.pxd](renpy/pygame/sdl_image.pxd)
- [renpy/pygame/surface.pxd](renpy/pygame/surface.pxd)
- [renpy/pygame/surface.pyx](renpy/pygame/surface.pyx)
- [renpy/pygame/time.pyx](renpy/pygame/time.pyx)
- [renpy/pygame/transform.pyx](renpy/pygame/transform.pyx)
- [renpy/text/emoji_trie.py](renpy/text/emoji_trie.py)
- [renpy/text/linebreak.pxi](renpy/text/linebreak.pxi)
- [renpy/uguu/gl.pxd](renpy/uguu/gl.pxd)
- [renpy/uguu/gl.pyx](renpy/uguu/gl.pyx)
- [renpy/uguu/uguu.pyx](renpy/uguu/uguu.pyx)
- [run.ps1](run.ps1)
- [scripts/generate_matrix_functions.py](scripts/generate_matrix_functions.py)
- [scripts/generate_pyi.py](scripts/generate_pyi.py)
- [scripts/sdl3/.gitignore](scripts/sdl3/.gitignore)
- [scripts/sdl3/.python-version](scripts/sdl3/.python-version)
- [scripts/sdl3/generate.sh](scripts/sdl3/generate.sh)
- [scripts/sdl3/main.py](scripts/sdl3/main.py)
- [scripts/sdl3/pyproject.toml](scripts/sdl3/pyproject.toml)
- [scripts/sdl3/uv.lock](scripts/sdl3/uv.lock)
- [scripts/setuplib.py](scripts/setuplib.py)
- [scripts/uguu/generate_required_functions.py](scripts/uguu/generate_required_functions.py)
- [scripts/uguu/gl.pxd.in](scripts/uguu/gl.pxd.in)
- [scripts/uguu/gl.pyx.in](scripts/uguu/gl.pyx.in)
- [scripts/uguu/uguu.pyx.in](scripts/uguu/uguu.pyx.in)
- [scripts/uguu/xml_to_pyx.py](scripts/uguu/xml_to_pyx.py)
- [scripts/unicode/LineBreak.txt](scripts/unicode/LineBreak.txt)
- [scripts/unicode/emoji-test.txt](scripts/unicode/emoji-test.txt)
- [scripts/unicode/generate_linebreak.py](scripts/unicode/generate_linebreak.py)
- [setup.py](setup.py)
- [src/_renpy.pyx](src/_renpy.pyx)
- [src/core.c](src/core.c)
- [src/khrplatform.h](src/khrplatform.h)
- [src/live2dcsm.c](src/live2dcsm.c)
- [src/live2dcsm.h](src/live2dcsm.h)
- [src/pygame/surface_deallocation.c](src/pygame/surface_deallocation.c)
- [src/pygame/surface_deallocation.h](src/pygame/surface_deallocation.h)
- [src/renpy.h](src/renpy.h)
- [src/renpygl.h](src/renpygl.h)
- [unittests/test_setuplib.py](unittests/test_setuplib.py)
- [unittests/test_surface_deallocation.py](unittests/test_surface_deallocation.py)

</details>



## Purpose and Scope
This document details the C/Cython native layer and the build toolchain of the Ren'Py visual novel engine. It covers the low-level C modules located in `src/`, the SDL3-backed bindings in `renpy/pygame`, the OpenGL loading infrastructure in `renpy/uguu`, and the code generation scripts in `scripts/` that automate the creation of extension wrappers, bindings, and support tables.

Sources: `setup.py:35-171` [setup.py:35-171](), `scripts/setuplib.py:35-108` [scripts/setuplib.py:35-108]()

---

## 1. Native Extensions Layer (`src/`)
The `src/` directory contains platform-specific and high-performance C implementations that interface directly with system libraries, audio codecs, GUI dialogs, and hardware acceleration toolkits.

### Audio and Media Core (`renpysound_core` and `ffmedia`)
The audio system relies on `src/renpysound_core.c` and `src/ffmedia.c`, exposed to Python via `renpy.audio.renpysound` [setup.py:99-104](). These modules utilize FFmpeg libraries (`libavformat`, `libavcodec`, `libavutil`, `libswresample`, `libswscale`) to decode multi-channel audio streams and feed SDL3 audio buffers.

Sources: `setup.py:99-104` [setup.py:99-104]()

### Live2D Cubism Integration (`live2dcsm`)
Live2D Cubism support is handled by `src/live2dcsm.c` [src/live2dcsm.c:1-19](), compiled when the `CUBISM` environment variable points to the Live2D SDK [setup.py:137-143](). On desktop platforms, it uses SDL dynamic loading functions (`SDL_LoadObject` and `SDL_LoadFunction`) to bind the Live2D native runtime [src/live2dcsm.c:10-18](), while on Emscripten/Web targets, it uses `EM_JS` macros to route calls to JavaScript implementations (`window.live2d_csm`) [src/live2dcsm.c:55-95]().

Sources: `src/live2dcsm.c:1-100` [src/live2dcsm.c:1-100](), `setup.py:137-143` [setup.py:137-143]()

### Native File Dialogs (`tinyfiledialogs`)
The `renpy.tfd` module wraps the single-header C library `src/tinyfiledialogs/tinyfiledialogs.c` to provide native OS open/save file dialogs and message boxes [setup.py:91-96](). On Windows, it links against `ole32` and `comdlg32` [setup.py:94]().

Sources: `setup.py:91-96` [setup.py:91-96]()

### Pygame C Helpers
Performance-critical operations for the pygame replacement subsystem are implemented in C:
- `src/pygame/write_png.c`: Provides `Pygame_SDL3_SavePNG_IO` to export `SDL_Surface` structures directly to PNG compressed streams via SDL streams [renpy/pygame/image.pyx:29-30]().
- `src/pygame/surface_deallocation.c`: Manages threaded deallocation of surfaces to prevent main-thread stuttering during asset garbage collection [renpy/pygame/surface.pyx:33-42]().
- `src/pygame/SDL3_rotozoom.c` & `src/pygame/SDL3_gfxPrimitives.c`: Implements rotozooming and primitive geometry drawing routines [setup.py:67,80]().

Sources: `renpy/pygame/image.pyx:29-30` [renpy/pygame/image.pyx:29-30](), `renpy/pygame/surface.pyx:33-42` [renpy/pygame/surface.pyx:33-42](), `setup.py:67-82` [setup.py:67-82]()

---

## 2. SDL3 Bindings and `renpy/pygame` Subsystem
Ren'Py replaces legacy pygame with `renpy/pygame`, a complete set of Cython wrappers built directly on top of SDL3.

### Subsystem Initialization and Window Management
The initialization lifecycle starts with `sdl_main_init()` in `renpy/pygame/display.pyx`, which sets the SDL main ready flag and initializes the SDL subsystem [renpy/pygame/display.pyx:83-94](). The `Window` class manages window creation, OpenGL context creation, and swap intervals:

```mermaid
graph TD
    A["sdl_main_init()"] --> B["SDL_SetMainReady()"]
    B --> C["SDL_Init(0)"]
    D["Window.__init__()"] --> E["SDL_CreateWindow()"]
    E --> F["SDL_GL_CreateContext()"]
    F --> G["SDL_GL_MakeCurrent()"]
    G --> H["SDL_GL_SetSwapInterval()"]

    subsources [Sources: renpy/pygame/display.pyx:83-220]
```
Sources: `renpy/pygame/display.pyx:83-220` [renpy/pygame/display.pyx:83-220]()

### Image Loading and Conversion
The `renpy.pygame.image` module utilizes SDL_image bindings to load images from file descriptors or memory streams via `SDL_IOStream` [renpy/pygame/image.pyx:61-113](). Surfaces that do not match `SDL_PIXELFORMAT_RGBA32` are converted using `SDL_ConvertSurface` [renpy/pygame/image.pyx:117-120]().

Sources: `renpy/pygame/image.pyx:61-127` [renpy/pygame/image.pyx:61-127]()

### Surface Operations
`renpy.pygame.surface.Surface` wraps `SDL_Surface`, managing pixel buffers, blitting rectangles, and tracking total memory footprint via `total_size` [renpy/pygame/surface.pyx:104-190]().

Sources: `renpy/pygame/surface.pyx:104-190` [renpy/pygame/surface.pyx:104-190]()

---

## 3. OpenGL Loader and `renpy/uguu`
Ren'Py interfaces with OpenGL ES / desktop OpenGL via `renpy/uguu`, which supplies generated `.pxd` and `.pyx` bindings for GL functions and tokens [setup.py:121-122]().

### GL Loader Architecture
`renpy/uguu/gl.pxd` defines raw `cdef extern` declarations for all Khronos OpenGL types (`GLenum`, `GLint`, `GLuint`, `GLfloat`, etc.) and constants [renpy/uguu/gl.pxd:27-212](). `renpy/uguu/uguu.pyx` imports these low-level functions with prefixed aliases (`_glActiveTexture`, `_glBindTexture`, etc.) and exposes python-safe buffer protocol handling using `PyObject_GetBuffer` [renpy/uguu/uguu.pyx:29-50]().

Sources: `renpy/uguu/gl.pxd:27-72` [renpy/uguu/gl.pxd:27-72](), `renpy/uguu/uguu.pyx:29-50` [renpy/uguu/uguu.pyx:29-50]()

---

## 4. Build Toolchain and Code Generators (`scripts/`)
The build process is orchestrated by `setup.py` in conjunction with `scripts/setuplib.py` [setup.py:28-41]().

### The `setuplib` Framework
`scripts/setuplib.py` encapsulates setuptools extension configuration, parallel Cython compilation queues, compiler flag management, and platform-specific macro definitions [scripts/setuplib.py:22-108](). The custom build extension class `RenpyBuildExt` handles MinGW and MSVC compiler adjustments before invoking standard builds [scripts/setuplib.py:109-118]().

```mermaid
graph TD
    A["setup.py"] --> B["setuplib.init()"]
    B --> C["generate_styles.generate()"]
    C --> D["cython() calls"]
    D --> E["scripts/setuplib.py:extensions"]
    E --> F["RenpyBuildExt.build_extensions()"]
    F --> G["Compiled .so / .pyd Binaries"]

    subsources [Sources: setup.py:35-41, scripts/setuplib.py:35-118]
```
Sources: `setup.py:35-41` [setup.py:35-41](), `scripts/setuplib.py:35-118` [scripts/setuplib.py:35-118]()

### Code Generation Scripts
The `scripts/` directory houses several auxiliary generators:
- `scripts/sdl3/main.py`: Uses `libclang` to parse SDL3 C header files and automatically generate corresponding Cython `.pxd` interface files [scripts/sdl3/main.py:1-87]().
- `scripts/generate_pyi.py`: Introspects loaded Python and Cython extension modules to generate stub (`.pyi`) files for type checkers and IDE autocompletion [scripts/generate_pyi.py:103-215]().
- `scripts/uguu/xml_to_pyx.py`: Parses XML-based Khronos specifications to generate the `renpy/uguu` GL binding files.
- `scripts/unicode/generate_linebreak.py`: Compiles Unicode line-breaking tables from standard data sources.

Sources: `scripts/sdl3/main.py:1-87` [scripts/sdl3/main.py:1-87](), `scripts/generate_pyi.py:103-215` [scripts/generate_pyi.py:103-215]()

---

# Page: Sample Projects and Templates

# Sample Projects and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/game/gui.rpy](gui/game/gui.rpy)
- [gui/game/guisupport.rpy](gui/game/guisupport.rpy)
- [gui/game/libs/libs.txt](gui/game/libs/libs.txt)
- [gui/game/options.rpy](gui/game/options.rpy)
- [gui/game/screens.rpy](gui/game/screens.rpy)
- [gui/game/script.rpy](gui/game/script.rpy)
- [launcher/game/gui7.rpy](launcher/game/gui7.rpy)
- [launcher/game/gui7/__init__.py](launcher/game/gui7/__init__.py)
- [launcher/game/gui7/code.py](launcher/game/gui7/code.py)
- [launcher/game/gui7/images.py](launcher/game/gui7/images.py)
- [launcher/game/gui7/parameters.py](launcher/game/gui7/parameters.py)
- [launcher/game/itch.rpy](launcher/game/itch.rpy)
- [renpy/common/00gui.rpy](renpy/common/00gui.rpy)
- [renpy/common/00musicroom.rpy](renpy/common/00musicroom.rpy)
- [renpy/display/imagelike.py](renpy/display/imagelike.py)
- [testcases/game/Box-LICENSE.txt](testcases/game/Box-LICENSE.txt)
- [testcases/game/screens.rpy](testcases/game/screens.rpy)
- [testcases/game/script.rpy](testcases/game/script.rpy)
- [testcases/game/sound/1.ogg](testcases/game/sound/1.ogg)
- [testcases/game/sound/2.ogg](testcases/game/sound/2.ogg)
- [testcases/game/sound/3.ogg](testcases/game/sound/3.ogg)
- [testcases/game/sound/4.ogg](testcases/game/sound/4.ogg)
- [testcases/game/sound/5.ogg](testcases/game/sound/5.ogg)
- [testcases/game/test_musicroom.rpy](testcases/game/test_musicroom.rpy)
- [the_question/game/gui.rpy](the_question/game/gui.rpy)
- [the_question/game/options.rpy](the_question/game/options.rpy)
- [the_question/game/screens.rpy](the_question/game/screens.rpy)
- [the_question/project.json](the_question/project.json)
- [tutorial/game/examples.rpy](tutorial/game/examples.rpy)
- [tutorial/game/gui.rpy](tutorial/game/gui.rpy)
- [tutorial/game/indepth_text.rpy](tutorial/game/indepth_text.rpy)
- [tutorial/game/options.rpy](tutorial/game/options.rpy)
- [tutorial/game/screens.rpy](tutorial/game/screens.rpy)
- [tutorial/game/script.rpy](tutorial/game/script.rpy)
- [tutorial/game/sunflower-slow-drag.ogg](tutorial/game/sunflower-slow-drag.ogg)
- [tutorial/game/target1.png](tutorial/game/target1.png)
- [tutorial/game/target2.png](tutorial/game/target2.png)
- [tutorial/game/tl/french/tutorial_atl.rpy](tutorial/game/tl/french/tutorial_atl.rpy)
- [tutorial/game/tl/french/tutorial_nvlmode.rpy](tutorial/game/tl/french/tutorial_nvlmode.rpy)
- [tutorial/game/tl/french/tutorial_quickstart.rpy](tutorial/game/tl/french/tutorial_quickstart.rpy)
- [tutorial/game/tl/french/tutorial_screen_displayables.rpy](tutorial/game/tl/french/tutorial_screen_displayables.rpy)
- [tutorial/game/tutorial_atl.rpy](tutorial/game/tutorial_atl.rpy)
- [tutorial/game/tutorial_nvlmode.rpy](tutorial/game/tutorial_nvlmode.rpy)
- [tutorial/game/tutorial_quickstart.rpy](tutorial/game/tutorial_quickstart.rpy)
- [tutorial/game/tutorial_video.rpy](tutorial/game/tutorial_video.rpy)
- [tutorial/project.json](tutorial/project.json)

</details>



This section documents the pre-bundled sample projects, structural templates, and associated code generation and translation pipelines included in the Ren'Py repository. These components serve as reference implementations for game creators, automated test runners for engine developers, and initialization payloads for new projects created through the launcher.

---

## 1.3.1 Catalog of Bundled Projects and Templates

The Ren'Py repository includes several standard directories at its root that contain complete projects or template structures:

*   `the_question/`: A minimal, complete demonstration visual novel that illustrates basic script flow, character definitions, branching choices, and screen interactions [the_question/game/options.rpy](), [the_question/project.json]().
*   `tutorial/`: An extensive, interactive showcase game providing step-by-step documentation and live examples for script statements, Screen Language (SL2), ATL, audio mixing, and in-depth text formatting [tutorial/game/script.rpy](), [tutorial/game/tutorial_quickstart.rpy](), [tutorial/game/options.rpy]().
*   `gui/`: The core template directory containing the default user interface implementation (`gui.rpy`, `screens.rpy`, `options.rpy`) [gui/game/gui.rpy](), [gui/game/screens.rpy](), [gui/game/options.rpy](). This is copied and modified when instantiating new projects.
*   `testcases/`: A dedicated project containing automated test scripts and scenarios used to validate engine features, media playback, and screen actions [testcases/game/script.rpy](), [testcases/game/test_musicroom.rpy]().
*   `sphinx/source/oshs`: Documentation source files, keywords, and code examples linking engine systems to Sphinx documentation builds.

Sources: [the_question/game/options.rpy](), [tutorial/game/script.rpy](), [gui/game/gui.rpy](), [testcases/game/script.rpy]()

---

## 1.3.2 The GUI Template Generation System (`launcher/game/gui7/`)

When a user creates a new project via the launcher or command line, Ren'Py dynamically generates customized GUI assets and configuration files using the `gui7` subsystem located in `launcher/game/gui7/`.

### Architecture and Data Flow

The core orchestration happens in `launcher/game/gui7/__init__.py`, which parses command-line arguments via `generate_gui_command()` [launcher/game/gui7/__init__.py:112-188](), instantiates parameter maps through `GuiParameters`, and dispatches tasks to `ImageGenerator` [launcher/game/gui7/images.py:29-35]() and `CodeGenerator` [launcher/game/gui7/code.py:102-105]().

```mermaid
graph TD
    CLI["generate_gui_command"] -->|Parse Args| GP["GuiParameters"]
    GP -->|Parameters| IG["ImageGenerator"]
    GP -->|Parameters| CG["CodeGenerator"]
    IG -->|"generate_all()"| IMG["Custom GUI PNGs"]
    CG -->|"generate_gui()"| GUI["gui.rpy"]
    CG -->|"generate_gui()"| SCR["screens.rpy"]
    CG -->|"generate_code()"| OPT["options.rpy"]
```
Sources: [launcher/game/gui7/__init__.py:67-188](), [launcher/game/gui7/code.py:102-105](), [launcher/game/gui7/images.py:29-35]()

### Key Classes in Code Generation

*   `CodeGenerator`: Responsible for loading template files, replacing GUI scaling parameters via `remove_scale()` [launcher/game/gui7/code.py:134-148](), updating viewport dimensions via `update_size()` [launcher/game/gui7/code.py:149-160](), and writing variable definitions via `update_defines()` [launcher/game/gui7/code.py:161-204]() [launcher/game/gui7/code.py:102-105]().
*   `ImageGenerator`: Utilizes `pygame_sdl2` surfaces to programmatically generate theme-specific UI graphics (such as textboxes, nameboxes, scrollbars, and choice buttons) based on accent and background colors [launcher/game/gui7/images.py:29-35]().
*   `GuiParameters`: Holds configuration state including screen resolution (`width`, `height`), color selections (`accent_color`, `boring_color`), and scaling factors.

Sources: [launcher/game/gui7/code.py:102-204](), [launcher/game/gui7/images.py:29-35]()

---

## 1.3.3 Initialization and Configuration (`gui.init`)

Generated templates and bundled projects initialize their user interface scaling and viewport dimensions by invoking `gui.init()` during the early init phase (`init offset = -2`) [gui/game/gui.rpy:7-12]().

```mermaid
graph TD
    Init["init offset = -2"] -->|Calls| GUIInit["gui.init(width, height, fov)"]
    GUIInit -->|Sets| ScreenDim["config.screen_width / config.screen_height"]
    GUIInit -->|Computes| Persp["config.perspective (FOV & Z-depth)"]
    GUIInit -->|Resets| LayoutDef["layout.defaults()"]
    GUIInit -->|Resets Styles| StyleReset["_style_reset"]
```
Sources: [renpy/common/00gui.rpy:32-61](), [gui/game/gui.rpy:5-12]()

The function `gui.init()` [renpy/common/00gui.rpy:32-61]() establishes screen dimensions, computes 3D perspective field-of-view matrices, resets layout defaults, and prepares the virtual size preferences for multi-resolution support.

Sources: [renpy/common/00gui.rpy:32-61]()

---

## 1.3.4 Translation and Localization Workflows

Bundled templates and sample projects participate in Ren'Py's translation extraction and merging pipelines:

1.  **File Registration**: Template files such as `gui.rpy`, `options.rpy`, and `screens.rpy` are registered into `config.translate_files` during early initialization [launcher/game/gui7.rpy:79-82]().
2.  **Define Translation**: `translate_define()` registers overrides for variables (like `gui.text_font`) when generating code under specific language targets [launcher/game/gui7/code.py:46-66]().
3.  **Asset and Code Copying**: `translate_copy()` and `translate_code()` inject locale-specific fonts, translation strings, and custom script blocks into newly generated projects [launcher/game/gui7/code.py:68-100]().

Sources: [launcher/game/gui7.rpy:47-86](), [launcher/game/gui7/code.py:46-100]()

---

# Page: Core Engine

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

# Page: Script Execution and Interface

# Script Execution and Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/common/00start.rpy](renpy/common/00start.rpy)
- [renpy/execution.py](renpy/execution.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/python.py](renpy/python.py)
- [renpy/rollback.py](renpy/rollback.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)

</details>



This document covers Ren'Py's script execution model, including Abstract Syntax Tree (AST) node structures, the `Script` class and its `namemap`, the execution `Context` stack, the `Interface` class loop orchestration, configuration variables, and the rollback/revertable object system.

Sources: `[renpy/script.py:1-1221]()`, `[renpy/ast.py:1-3186]`, `[renpy/execution.py:1-1129]()`, `[renpy/rollback.py:1-1217]()`

---

## Script Loading and the `Script` Class

The `Script` class [renpy/script.py:96-178]() manages the discovery, parsing, compilation, compression, and lookup of all Ren'Py script files (`.rpy`, `.rpyc`, `.rpym`).

### Script Discovery and Namemap Construction

During initialization, `Script.__init__()` [renpy/script.py:118-182]() scans source files via `scan_script_files()`, processes translation chains, and compresses AST nodes into optimized arrays. 

```mermaid
flowchart TD
    A["Script.__init__()"] --> B["scan_script_files()"]
    B --> C["renpy.loader.listdirfiles()"]
    C --> D["Parse .rpy or load .rpyc bytecode"]
    D --> E["Build AST Node Hierarchy"]
    E --> F["Populate Script.namemap"]
    F --> G["translator.chain_translates()"]
    G --> H["compress()"]
```

Script Discovery and Namemap Population

The `namemap` dictionary maps explicit or synthesized node names (strings or integers) to their corresponding `Node` instances [renpy/script.py:103-107](). This allows `Context` jumps, calls, and save-game restorations to quickly locate entry points in the script. If a label lookup fails, `LabelNotFound` [renpy/script.py:60-81]() computes closest-match suggestions via `renpy.error.compute_closest_value`.

Sources: `[renpy/script.py:96-182]()`

---

## Abstract Syntax Tree (AST) Node Types

Ren'Py represents parsed scripts as an AST composed of subclasses of the base `Node` class. Each class corresponds to a script statement or structural block.

### Node Type Hierarchy

```mermaid
classDiagram
    class Node {
        +NodeName name
        +Node next
        +str filename
        +int linenumber
        +execute() void
        +predict() list
        +scry() Scry
        +chain(next) void
    }
    
    class Say {
        +str who
        +str what
        +execute() void
    }
    
    class Label {
        +list[Node] block
        +ParameterInfo parameters
        +execute() void
    }
    
    class Jump {
        +str target
        +bool expression
        +execute() void
    }
    
    class Call {
        +str target
        +ArgumentInfo arguments
        +execute() void
    }
    
    class Python {
        +PyCode code
        +execute() void
    }
    
    Node <|-- Say
    Node <|-- Label
    Node <|-- Jump
    Node <|-- Call
    Node <|-- Python
```

AST Node Type Hierarchy

Every `Node` defines lifecycle methods:
- `execute()`: Runs the runtime behavior of the statement within the active `Context`.
- `predict()`: Gathers asset paths (images, audio) for pre-loading cache management.
- `scry()`: Extracts structural look-ahead data for prediction engines.
- `chain()`: Links sequential statement nodes during script loading.

Sources: `[renpy/ast.py:254-527]()`, `[renpy/script.py:82-94]()`

---

## Execution Context Stack

Ren'Py manages script execution using a stack of `Context` objects [renpy/execution.py:151-234](). Each context maintains independent control flow state, return stacks, scoped variable environments, scene lists, and rollback participation flags.

### Context Lifecycle and Execution Flow

```mermaid
flowchart TD
    A["renpy.main.run()"] --> B["Create Root Context"]
    B --> C["context.goto_label('_start')"]
    C --> D["renpy.display.interface.enter_context()"]
    D --> E["run_context(True)"]
    E --> F["Fetch context.current Node"]
    F --> G["Node.execute()"]
    G --> H{Jump/Call/Return?}
    H -->|Jump| I["Update current = target"]
    H -->|Call| J["Push return stack & Jump"]
    H -->|Return| K["Pop return stack"]
    H -->|Linear| L["Advance to Node.next"]
    I --> F
    J --> F
    K --> F
    L --> F
```

Context Execution Loop and Flow Control

### Key Context Fields
- `current`: The node identifier (`NodeName`) currently being executed.
- `return_stack`: A list of return node names for `call` and `return` nesting.
- `scene_lists`: Tracks displayables rendered on layers (`master`, `transient`, `screens`, etc.).
- `rollback`: Boolean flag indicating whether the context participates in the rollback log.

Sources: `[renpy/execution.py:151-234]`, `[renpy/main.py:105-133]()`

---

## Interface Class and Interaction Loop

The `Interface` class (managed via `renpy.display.interface` and `renpy.game.interface`) coordinates input events, screen updates, audio mixing, and drawing frames during a user interaction.

### Interaction Loop Architecture

```mermaid
flowchart TD
    A["Statement requiring interaction (e.g., Say, Menu)"] --> B["renpy.exports.interact()"]
    B --> C["Interface.interact()"]
    C --> D["Redraw Displayable Tree & Screens"]
    D --> E["Process SDL2 Events / Input / Mouse"]
    E --> F{Interaction Ends?}
    F -->|No| C
    F -->|Yes| G["Commit Rollback Checkpoint"]
    G --> H["Return to Script Execution"]
```

Interaction Loop and Event Processing

The interaction loop freezes script execution while rendering UI displayables, processing user clicks, keyboard inputs, and window events until an action or user input breaks the interaction (e.g., clicking advance, choosing a menu option, or reaching an explicit pause).

Sources: `[renpy/game.py:49-51]`, `[renpy/main.py:128-132]()`

---

## Configuration Variables and `EARLY_CONFIG`

Configuration variables govern engine behavior, window properties, default directories, and compilation flags. A subset of configuration settings defined in `EARLY_CONFIG` [renpy/ast.py:61-75]() are initialized twice—once during initial script parsing and again at init-time—to ensure directory structures and build properties apply before modules load.

| Configuration Category | Representative Variables | Purpose |
|------------------------|--------------------------|---------|
| Core & Build | `config.name`, `config.version`, `steam_appid` | Application identification |
| Storage & Saves | `config.save_directory`, `config.save_token_keys` | Save folder naming and validation |
| Parsing & Lint | `config.allow_duplicate_labels`, `config.check_conflicting_properties` | Script analysis rules |
| Interface Layers | `config.interface_layer`, `config.defer_tl_scripts` | Screen and translation pipeline settings |

Sources: `[renpy/ast.py:59-75]()`

---

## Rollback System and Revertable Objects

Ren'Py's rollback system allows players to roll back the game state to previous points in time. This is implemented via `RollbackLog` [renpy/python.py:105](), `StoreDict` [renpy/python.py:106-186](), and container wrappers (`RevertableList`, `RevertableDict`, `RevertableSet`, `RevertableObject`) [renpy/python.py:50-60]() located in `renpy.revertable`.

### Rollback and Revertable Data Flow

```mermaid
flowchart TD
    A["Python Variable Assignment in Store"] --> B["StoreDict logs set/delete"]
    C["Revertable Mutation (e.g. list.append)"] --> D["RollbackLog records delta"]
    E["User triggers Rollback"] --> F["RollbackLog pops previous state"]
    F --> G["Restore StoreDict snapshot"]
    F --> H["Undo Revertable mutations"]
    G --> I["Restore Context Stack & Scene Lists"]
    H --> I
    I --> J["State rolled back successfully"]
```

Rollback State Restoration Workflow

### Store Rollback Mechanics
- **`StoreDict`**: Subclasses Python's `dict` to log variable mutations and creations (`begin()` [renpy/python.py:133-141](), `get_changes()` [renpy/python.py:143-186]()).
- **Revertable Collections**: Operations on `RevertableList`, `RevertableDict`, and `RevertableSet` record undo operations into the active rollback log so that collection contents revert correctly without serializing the entire object graph on every statement step.
- **Object Reachability**: `reached()` and `reached_vars()` [renpy/rollback.py:111-199]() scan live object references to filter stale or unreferenced data prior to checkpointing or serialization.

Sources: `[renpy/python.py:78-196]`, `[renpy/rollback.py:1-235]()`

---

# Page: Screen Language

# Screen Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/display/displayable.py](renpy/display/displayable.py)
- [renpy/display/dragdrop.py](renpy/display/dragdrop.py)
- [renpy/display/model.py](renpy/display/model.py)
- [renpy/display/predict.py](renpy/display/predict.py)
- [renpy/display/screen.py](renpy/display/screen.py)
- [renpy/screenlang.py](renpy/screenlang.py)
- [renpy/sl2/slast.py](renpy/sl2/slast.py)
- [renpy/sl2/sldisplayables.py](renpy/sl2/sldisplayables.py)
- [renpy/sl2/slparser.py](renpy/sl2/slparser.py)
- [renpy/ui.py](renpy/ui.py)
- [sphinx/source/screens.rst](sphinx/source/screens.rst)
- [tutorial/image_cache.txt](tutorial/image_cache.txt)

</details>



## Purpose and Scope

This page documents the Screen Language 2 (SL2) system: how `.rpy` screen declarations are parsed into an AST, how those AST nodes execute to produce displayables, how screens are registered and shown, and how static analysis enables runtime caching optimizations.

For the built-in screen definitions (`say`, `choice`, `main_menu`, etc.), see [5.5](). For style properties and GUI configuration, see [5.1](). For the general Ren'Py script execution model and AST node types, see [2.1](). For ATL transforms used inside screens, see [2.3]().

Sources: [renpy/sl2/slast.py:46-70](), [renpy/display/screen.py:216-223]()

---

## System Overview

SL2 operates in three distinct phases across a game's lifetime:

1. **Parse** — `.rpy` screen declarations are lexed and parsed by `renpy/sl2/slparser.py` into a tree of `SLNode` subclasses defined in `renpy/sl2/slast.py`.
2. **Prepare** — Before the game runs, `analyze_screens()` and `prepare_screens()` in `renpy/display/screen.py` run static analysis and pre-compile expressions.
3. **Execute** — Each interaction, `ScreenDisplayable.update()` calls `SLScreen.execute()`, which recursively executes the node tree to build a displayable tree.

Diagram: SL2 System Phases and Key Code Entities
```mermaid
flowchart LR
    subgraph ParsePhase["Parse Phase"]
        direction TB
        RPY["screen block in .rpy"]
        slparser["renpy/sl2/slparser.py"]
        slast["renpy/sl2/slast.py"]
        RPY --> slparser --> slast
    end
    subgraph PreparePhase["Prepare Phase"]
        direction TB
        analyze["analyze_screens()"]
        prepare["prepare_screens()"]
        analyze --> prepare
    end
    subgraph ExecutePhase["Execute Phase"]
        direction TB
        SD["ScreenDisplayable.update()"]
        SLexec["SLScreen.execute()"]
        SLCache["SLCache"]
        dtree["DisplayableTree"]
        SD --> SLexec --> SLCache --> dtree
    end
    slast --> analyze
    prepare --> SD
```
Sources: [renpy/sl2/slast.py:56-74](), [renpy/sl2/slparser.py:48-63](), [renpy/display/screen.py:992-1048]()

---

## AST Node Types

All SL2 AST nodes are defined in `renpy/sl2/slast.py`.

### `SLNode`

`SLNode` is the base class for all nodes. Each instance receives a unique `serial` integer at construction time (used as a cache key at runtime). Key methods:

| Method | Purpose |
|--------|---------|
| `analyze(analysis)` | Marks variables as constant or non-constant |
| `prepare(analysis)` | Pre-compiles expressions; run before game start |
| `execute(context)` | Builds the displayable tree at runtime |
| `keywords(context)` | Propagates keyword arguments upward to a parent |
| `copy(transclude)` | Deep-copies the node for a `use` with a block |
| `used_screens(callback)` | Reports which other screens are referenced (for topological sort) |
| `has_transclude()` | Returns `True` if the subtree contains a `transclude` node |
| `has_python()` | Returns `True` if the subtree contains a `python` or `$` node |
| `dump_const(prefix)` | Writes constness information to `profile_screen.txt` |

Sources: [renpy/sl2/slast.py:195-356]()

### `SLBlock`

`SLBlock` extends `SLNode` and holds a list of `(name, expr)` keyword pairs and a list of child `SLNode` instances. It is the body type for most compound statements.

During `prepare()`, keywords are split:
- **Globally constant** keywords are evaluated to Python values and stored in `keyword_values` (a plain dict).
- **Dynamic** keywords are compiled into a single `ast.Dict` bytecode object stored in `keyword_exprs`.

During `execute()`, `SLBlock.keywords()` merges both into `context.keywords`, evaluating only `keyword_exprs` at runtime.

Sources: [renpy/sl2/slast.py:384-607]()

### `SLDisplayable`

`SLDisplayable` extends `SLBlock` and represents any statement that instantiates a displayable (e.g. `text`, `vbox`, `button`). Key fields:

| Field | Type | Description |
|-------|------|-------------|
| `displayable` | `callable` | Factory function called with positional/keyword args |
| `positional` | `list[str]` | Positional argument expressions |
| `scope` | `bool` | If True, the screen scope dict is passed as `scope=` |
| `child_or_fixed` | `bool` | If True, wraps multiple children in a `Fixed` |
| `pass_context` | `bool` | If True, `SLContext` is passed as the first argument |
| `imagemap` | `bool` | If True, manages `renpy.ui.imagemap_stack` |
| `hotspot` | `bool` | If True, re-creates if the parent imagemap changed |
| `replaces` | `bool` | If True, the prior displayable is passed as `replaces=` |
| `variable` | `str` or `None` | Variable name from an `as` clause |

`SLDisplayable.execute()` checks an `SLCache` (keyed by `serial`) to determine whether the displayable can be reused.

Sources: [renpy/sl2/slast.py:672-782]()

### `SLCache`

`SLCache` stores per-statement runtime cache data. A new instance is created on first execution and persisted in `ScreenDisplayable.cache`. It compares the current positional arguments, keyword arguments, and style prefix against the prior call to decide whether to reuse or re-create:

| Field | Description |
|-------|-------------|
| `displayable` | Previously created displayable |
| `positional` / `keywords` | Arguments used to create it |
| `children` | Children added to the displayable |
| `outer_transform` / `inner_transform` | Cached transform wrappers |
| `constant` | Fully cached displayable for `GLOBAL_CONST` statements |
| `copy_on_change` | Whether to copy (rather than mutate) when args change |
| `style_prefix` | Style prefix when this cache entry was created |

Sources: [renpy/sl2/slast.py:612-665]()

### `SLContext`

`SLContext` is passed through every `execute()` call and carries all mutable state for one screen evaluation pass. It implements `renpy.ui.Addable`, allowing displayables to be pushed onto `renpy.ui.stack` during execution:

| Field | Description |
|-------|-------------|
| `scope` | Local variable scope for Python evaluation |
| `globals` | Global variable scope |
| `children` | Accumulated child displayables |
| `keywords` | Current keyword argument accumulator |
| `style_prefix` | Current style prefix |
| `new_cache` / `old_cache` / `miss_cache` | Dicts from `serial` to `SLCache` |
| `predicting` | True during image prediction |
| `updating` | True when updating an existing screen |
| `showif` | Current `showif` condition value |
| `transclude` | The `use` statement providing a transcluded block |
| `sticky` | Inherited sticky style properties (`group_alt`, `extra_alt`) |
| `same_version` | True if the cache version allows direct reuse |

Sources: [renpy/sl2/slast.py:90-193]()

### Node Type Reference

| Class | Statement | Key Fields |
|-------|-----------|------------|
| `SLScreen` | `screen` | `name`, `parameters`, `tag`, `layer`, `zorder`, `modal` |
| `SLBlock` | (block body) | `keyword`, `children` |
| `SLDisplayable` | any displayable | `displayable`, `positional`, `scope`, `hotspot` |
| `SLIf` | `if`/`elif`/`else` | `entries: list[(condition, SLBlock)]` |
| `SLShowIf` | `showif` | `entries: list[(condition, SLBlock)]` |
| `SLFor` | `for` | `variable`, `expression`, `index_expression` |
| `SLPython` | `python:` / `$` | `code: PyCode` |
| `SLDefault` | `default` | `variable`, `expression` |
| `SLUse` | `use` | `target`, `args`, `id_expr`, `block: SLBlock` |
| `SLTransclude` | `transclude` | — |
| `SLPass` | `pass` | — |
| `SLBreak` | `break` | — |
| `SLContinue` | `continue` | — |

Diagram: SL2 AST Class Hierarchy
```mermaid
classDiagram
    class SLNode {
        +serial: int
        +location: tuple
        +constant: int
        +analyze(analysis)
        +prepare(analysis)
        +execute(context)
        +copy(transclude)
    }
    class SLBlock {
        +keyword: list
        +children: list
        +keyword_values: dict
        +keyword_exprs: bytecode
        +keywords(context)
    }
    class SLDisplayable {
        +displayable: callable
        +positional: list
        +scope: bool
        +hotspot: bool
        +imagemap: bool
        +variable: str
        +execute(context)
    }
    class SLScreen {
        +name: tuple
        +parameters: Parameters
        +tag: str
        +layer: str
        +analyze_screen()
        +prepare_screen()
    }
    class SLIf {
        +entries: list
    }
    class SLShowIf {
        +entries: list
    }
    class SLFor {
        +variable: str
        +expression: str
        +index_expression: str
    }
    class SLPython {
        +code: PyCode
    }
    class SLDefault {
        +variable: str
        +expression: str
    }
    class SLUse {
        +target: str
        +args: ArgumentInfo
        +id_expr: str
        +block: SLBlock
        +variable: str
    }
    class SLTransclude
    class SLPass
    class SLBreak
    class SLContinue

    SLNode <|-- SLBlock
    SLNode <|-- SLIf
    SLNode <|-- SLShowIf
    SLNode <|-- SLPython
    SLNode <|-- SLDefault
    SLNode <|-- SLPass
    SLNode <|-- SLBreak
    SLNode <|-- SLContinue
    SLNode <|-- SLTransclude
    SLBlock <|-- SLDisplayable
    SLBlock <|-- SLScreen
    SLBlock <|-- SLFor
    SLBlock <|-- SLUse
```
Sources: [renpy/sl2/slast.py:195-607](), [renpy/sl2/slparser.py:748-1040]()

---

## The Parser

`renpy/sl2/slparser.py` contains a set of `Parser` subclasses. When the Ren'Py lexer encounters a `screen` statement, it hands control to the `screen_parser` (`ScreenParser` instance), which uses these parsers to build an SL2 AST.

### `Parser`

`Parser` is base class. It maintains:
- `positional` — ordered list of `Positional` descriptors
- `keyword` — dict from name → `Keyword`/`Style`/`PrefixStyle` descriptor
- `children` — dict from child statement name → child `Parser`
- `nchildren` — `0`, `1`, or the `many` sentinel

Sources: [renpy/sl2/slparser.py:150-508]()

### Property Descriptors

These are instantiated at module load time in `renpy/sl2/sldisplayables.py` to declare each statement's interface:

| Class | Registered In | Description |
|-------|--------------|-------------|
| `Positional` | `parser.positional` | A required positional argument |
| `Keyword` | `parser.keyword[name]` | An optional keyword argument |
| `Style` | `parser.keyword[prefix+name]` for each of 10 prefixes | A style property, expanded with all state prefixes |
| `PrefixStyle` | `parser.keyword[prefix+state+name]` | A style property with an additional namespace prefix |

The 10 `STYLE_PREFIXES` are: `""`, `"insensitive_"`, `"hover_"`, `"idle_"`, `"activate_"`, `"selected_"`, `"selected_insensitive_"`, `"selected_hover_"`, `"selected_idle_"`, `"selected_activate_"`. 

Sources: [renpy/sl2/slparser.py:34-46]()

### Control Flow Parsers

| Parser Class | Statement | Creates |
|-------------|-----------|---------|
| `DisplayableParser` | any displayable | `SLDisplayable` |
| `IfParser` | `if` / `showif` | `SLIf` or `SLShowIf` |
| `ForParser` | `for` | `SLFor` |
| `UseParser` | `use` | `SLUse` |
| `TranscludeParser` | `transclude` | `SLTransclude` |
| `DefaultParser` | `default` | `SLDefault` |
| `OneLinePythonParser` | `$` | `SLPython` |
| `MultiLinePythonParser` | `python:` | `SLPython` |
| `PassParser` | `pass` | `SLPass` |
| `BreakParser` | `break` | `SLBreak` |
| `ContinueParser` | `continue` | `SLContinue` |

Sources: [renpy/sl2/slparser.py:638-1040]()

Diagram: Parsing Phase Data Flow
```mermaid
flowchart TD
    RPY["screen statement"]
    Lexer["Ren'Py Lexer"]
    ScreenParser["ScreenParser"]
    ParseContents["Parser.parse_contents()"]
    DP["DisplayableParser"]
    IP["IfParser"]
    FP["ForParser"]
    UP["UseParser"]
    PP["PythonParser"]
    SLD["SLDisplayable"]
    SLI["SLIf"]
    SLF["SLFor"]
    SLU["SLUse"]
    SLP["SLPython"]
    SLS["SLScreen"]

    RPY --> Lexer --> ScreenParser --> ParseContents
    ParseContents --> DP --> SLD
    ParseContents --> IP --> SLI
    ParseContents --> FP --> SLF
    ParseContents --> UP --> SLU
    ParseContents --> PP --> SLP
    SLD --> SLS
    SLI --> SLS
    SLF --> SLS
    SLU --> SLS
    SLP --> SLS
```
Sources: [renpy/sl2/slparser.py:150-508](), [renpy/sl2/slast.py:195-340]()

---

## Screen Registration

### `Screen`

`renpy.display.screen.Screen` holds all metadata for a registered screen:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `tuple[str]` | Name as a tuple (e.g. `("say",)`) |
| `function` | `SLScreen` or callable | Used to evaluate the screen |
| `ast` | `SLScreen` or `None` | Set when `function` is an `SLScreen` |
| `modal` | `str` | Python expression for modality |
| `zorder` | `str` | Python expression for z-order |
| `tag` | `str` | Screen tag for replacement |
| `predict` | `bool` | Participates in image prediction |
| `parameters` | `Parameters` or `bool` | Screen parameter spec |
| `layer` | `str` | Layer for display |
| `variant` | `list[str]` | Registered variants |
| `roll_forward` | `bool` or `None` | Roll-forward behavior with `call screen` |
| `docstring` | `str` or `None` | Docstring from first string in screen body |

Sources: [renpy/display/screen.py:216-305]()

### `define_screen()`

`define_screen(*args, **kwargs)` in `renpy/display/screen.py` wraps `Screen(*args, **kwargs)` and registers instances into `screens` and `screens_by_name`.

Sources: [renpy/display/screen.py:1051-1090]()

### Screen Lookup Functions

| Function | Description |
|----------|-------------|
| `get_screen_variant(name, candidates)` | Returns the best `Screen` for `name` by trying `config.variants` |
| `get_all_screen_variants(name)` | Returns all `(variant, Screen)` pairs |
| `get_screen(tag, layer, tag_only)` | Returns the active `ScreenDisplayable` for a tag/layer combination |
| `get_screen_docstring(name, variant)` | Returns the docstring string from the screen definition |

Sources: [renpy/display/screen.py:862-1150]()

### `show_screen` / `hide_screen`

At the script level, `show screen name(args)` creates a `ScreenDisplayable` and puts it on the appropriate layer via `renpy.show_screen()` and `renpy.hide_screen()`.

Sources: [renpy/display/screen.py:1-1714]()

---

## `ScreenDisplayable`

`ScreenDisplayable` manages a screen's lifecycle. Its `cache` dict persists across interaction updates to allow displayable reuse.

### Lifecycle Phases

| Constant | Value | Description |
|----------|-------|-------------|
| `PREDICT` | 0 | Being predicted before first display |
| `SHOW` | 1 | First time rendered |
| `UPDATE` | 2 | Subsequent renders |
| `HIDE` | 3 | Running hide transitions |
| `OLD` | 4 | Frozen copy for transition outgoing side |

Sources: [renpy/display/screen.py:307-320]()

Diagram: Screen Update Sequence
```mermaid
sequenceDiagram
    participant Interface as "Interface.interact()"
    participant SD as "ScreenDisplayable"
    participant SLScreen as "SLScreen.execute()"
    participant SLDisp as "SLDisplayable.execute()"
    participant Cache as "SLCache"

    Interface->>SD: "per_interact()"
    SD->>SD: "update()"
    SD->>SLScreen: "function(**scope)"
    SLScreen->>SLDisp: "execute(context)"
    SLDisp->>Cache: "old_cache.get(serial)"
    alt "args match"
        Cache-->>SLDisp: "reuse cached displayable"
    else "args changed"
        SLDisp->>SLDisp: "displayable(*positional, **keywords)"
        SLDisp->>Cache: "store new cache"
    end
    SLDisp-->>SD: "child appended"
    SD-->>Interface: "ready to render"
```
Sources: [renpy/display/screen.py:644-760](), [renpy/sl2/slast.py:876-1200]()

---

## `register_sl_displayable`

`register_sl_displayable()` in `renpy/sl2/slparser.py` is the public API for adding custom SL2 statements. It instantiates a `DisplayableParser`, links it to container statements, and registers parser options.

Sources: [renpy/sl2/slparser.py:514-635]()

---

## Static Analysis and Optimization

SL2 performs static analysis via `renpy/pyanalysis.py` to determine which expressions are constant, enabling aggressive caching.

### Constness Levels

| Constant | Value | Meaning |
|----------|-------|---------|
| `GLOBAL_CONST` | 2 | Same value on every call, anywhere in the game |
| `LOCAL_CONST` | 1 | Same value for a given screen invocation |
| `NOT_CONST` | 0 | May change between evaluations |

Sources: [renpy/pyanalysis.py:322-334]()

Diagram: Static Analysis and Preparation Pipeline
```mermaid
flowchart TD
    screens_dict["screens dict"]
    sort_screens["sort_screens()"]
    analyze_screens["analyze_screens()"]
    Analysis["pyanalysis.Analysis"]
    PyAnalysis["PyAnalysis"]
    prepare_screens["prepare_screens()"]
    SLBlockPrepare["SLBlock.prepare()"]
    SLDispPrepare["SLDisplayable.prepare()"]
    ConstCache["SLCache.constant"]

    screens_dict --> sort_screens --> analyze_screens
    analyze_screens --> Analysis
    Analysis --> PyAnalysis --> Analysis
    Analysis --> prepare_screens
    prepare_screens --> SLBlockPrepare
    SLBlockPrepare --> SLDispPrepare
    SLDispPrepare --> ConstCache
```
Sources: [renpy/display/screen.py:914-1048](), [renpy/pyanalysis.py:386-938](), [renpy/sl2/slast.py:420-870]()

---

## Screen Scope and Variable Resolution

Variable resolution during expression evaluation follows this order:
1. Local variables (in `use`d screens)
2. Screen variables (`default`, `$`, `python:`)
3. Screen parameters
4. Global store

Sources: [sphinx/source/screens.rst:46-97]()

---

# Page: Animation and Transformation Language (ATL)

# Animation and Transformation Language (ATL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/atl.py](renpy/atl.py)
- [renpy/common/00definitions.rpy](renpy/common/00definitions.rpy)
- [renpy/common/00images.rpy](renpy/common/00images.rpy)
- [renpy/display/accelerator.pyx](renpy/display/accelerator.pyx)
- [renpy/display/motion.py](renpy/display/motion.py)
- [renpy/display/movetransition.py](renpy/display/movetransition.py)
- [renpy/display/transform.py](renpy/display/transform.py)
- [sphinx/source/atl.rst](sphinx/source/atl.rst)
- [sphinx/source/displayables.rst](sphinx/source/displayables.rst)
- [sphinx/source/displaying_images.rst](sphinx/source/displaying_images.rst)
- [sphinx/source/im.rst](sphinx/source/im.rst)
- [sphinx/source/quickstart.rst](sphinx/source/quickstart.rst)
- [sphinx/source/rooms.rst](sphinx/source/rooms.rst)
- [sphinx/source/trans_trans_python.rst](sphinx/source/trans_trans_python.rst)
- [sphinx/source/transform_properties.rst](sphinx/source/transform_properties.rst)
- [sphinx/source/transforms.rst](sphinx/source/transforms.rst)
- [sphinx/source/transitions.rst](sphinx/source/transitions.rst)
- [testcases/game/tests/test_movetransition.rpy](testcases/game/tests/test_movetransition.rpy)
- [unittests/test_movetransition.py](unittests/test_movetransition.py)

</details>



This wiki page documents Ren'Py's Animation and Transformation Language (ATL) subsystem, covering script compilation, execution mechanics, property interpolation, time warpers, state management, the `Transform` and `ATLTransformBase` classes, motion-based legacy displayables (`Motion`, `Pan`, `Move`, `Zoom`), and scrollable container integration (`Viewport`/`VPGrid`).

For broader display rendering details, see page [3.3](). For screen language definitions, see page [2.2]().

---

## ATL Language System and Compilation

The ATL subsystem parses high-level animation scripts into executable Python statement objects that update transform properties frame-by-frame. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Script[""ATLTransformScript""] --> RawBlk[""RawBlockDefinition""]
        RawBlk --> RawStmt[""RawStatements""]
    end
    subgraph "CodeEntitySpace"
        RawBlk --> RB["RawBlock (renpy/atl.py)"]
        RawStmt --> RM["RawMultipurpose (renpy/atl.py)"]
        RB --> |"compile(context)"| Bl["Block (renpy/atl.py)"]
        RM --> |"compile()"| St["Interpolation / Child / Event (renpy/atl.py)"]
    end
    St --> Ex["Block.execute() (renpy/atl.py)"]
    Ex --> TS["TransformState (renpy/display/transform.py)"]

    style Script fill:none,stroke:none
    style RawBlk fill:none,stroke:none
    style RawStmt fill:none,stroke:none
    style RB fill:none,stroke:none
    style RM fill:none,stroke:none
    style Bl fill:none,stroke:none
    style St fill:none,stroke:none
    style Ex fill:none,stroke:none
    style TS fill:none,stroke:none
```

`RawBlock` [renpy/atl.py:822-891]() serves as the top-level container for unparsed AST statements. During analysis, `analyze()` traverses child nodes via `mark_constant()` [renpy/atl.py:825-850]() to determine if the block contains only global constants (`GLOBAL_CONST`). If constant, it is pre-compiled and cached. 

`RawMultipurpose` [renpy/atl.py:1072-1200]() aggregates raw clauses (warpers, durations, property assignments, splines) and compiles them into concrete statement nodes (`Interpolation`, `Child`, `Time`, `Event`, `Repeat`).

Sources: [renpy/atl.py:822-891](), [renpy/atl.py:1072-1200]()

---

## Compiled Statement Types and Execution Protocol

Once compiled, an ATL block consists of an ordered sequence of statement classes managed by a `Block` container [renpy/atl.py:894-1022]().

| Class | File Location | Purpose |
|-------|--------------|---------|
| `Interpolation` | [renpy/atl.py:1200-1380]() | Animates property values over a given duration using a warper function |
| `Child` | [renpy/atl.py:1380-1420]() | Dynamically replaces the transform's child displayable |
| `Time` | [renpy/atl.py:1420-1450]() | Jumps execution index based on elapsed block time |
| `Event` | [renpy/atl.py:1450-1480]() | Triggers a named event string up to the transform executor |
| `Repeat` | [renpy/atl.py:1480-1510]() | Loops execution back to the block start, tracking repetition counts |
| `Block` | [renpy/atl.py:894-1022]() | Executes an ordered list of substatements and handles loop control |

The `Block.execute()` method uses a standardized return tuple protocol:

| Return Tuple | Execution Meaning |
|---|---|
| `("continue", state, pause)` | Statement remains active; resume with `state` after `pause` seconds |
| `("next", timeleft, pause)` | Statement completed; carry remaining `timeleft` to subsequent statement |
| `("event", (name, timeleft), pause)` | Event emitted; propagate signal upward |
| `("repeat", (count, timeleft), pause)` | Request block restart loop |

Sources: [renpy/atl.py:780-820](), [renpy/atl.py:894-1510]()

---

## Property Interpolation and Type System

Property values are interpolated across frames using typed conversion functions mapped inside `PROPERTIES` [renpy/atl.py:149]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PropExpr[""PropertyAssignment""] --> WarpedVal[""WarpedInterpolation""]
    end
    subgraph "CodeEntitySpace"
        WarpedVal --> Interp["interpolate(t, a, b, typ) (renpy/atl.py)"]
        Interp --> Conv["position_or_none / float_or_none / matrix (renpy/atl.py)"]
        Conv --> ValType["DualAngle / Matrix / float (renpy/atl.py)"]
    end

    style PropExpr fill:none,stroke:none
    style WarpedVal fill:none,stroke:none
    style Interp fill:none,stroke:none
    style Conv fill:none,stroke:none
    style ValType fill:none,stroke:none
```

`interpolate(t, a, b, typ)` [renpy/atl.py:154-205]() handles linear interpolation from start `a` to end `b` at normalized time `t ∈ [0,1]`. It supports nested tuples, callable modifiers (such as `TransformMatrix` instances), and fallback snapping for non-numeric types (`bool`, `str`, `Displayable`, `Camera`). Spline interpolation is managed by `interpolate_spline()` [renpy/atl.py:227-257]() using Bézier or Catmull-Rom algorithms.

Sources: [renpy/atl.py:149-275]()

---

## Warpers

Warpers modify the linear progression of time `t ∈ [0, 1]` passed into interpolation routines. They are registered in the global `warpers` dictionary [renpy/atl.py:51]() using the `@atl_warper` decorator [renpy/atl.py:54-57]().

Built-in warpers include:
- `pause` [renpy/atl.py:64-69](): Holds at `0.0` until `t >= 1.0`, then snaps to `1.0`.
- `instant` [renpy/atl.py:72-73](): Instantly returns `1.0`.
- `linear`, `ease`, `easein`, `easeout` [renpy/common/00definitions.rpy:107-110](): Standard easing curves defined in common script definitions.

Sources: [renpy/atl.py:50-76](), [renpy/common/00definitions.rpy:107-110]()

---

## Transform State Management and Transform Displayable

Transforms manage property storage through `TransformState` [renpy/display/transform.py:116-628](), which maintains coordinates, anchors, rotations, and shaders.

`Transform` instances expose properties via the `Proxy` descriptor [renpy/display/transform.py:640-652](), forwarding attribute access directly to an underlying `TransformState` object. 

```mermaid
graph TD
    subgraph "renpy/display/transform.py"
        Transform["Transform"] --> TS["TransformState"]
        Transform --> |"uses descriptor"| Proxy["Proxy"]
        Transform --> |"renders via"| RT["RenderTransform (renpy/display/accelerator.pyx)"]
    end
    subgraph "renpy/atl.py"
        ATLTransformBase --> Transform
    end
```

The `take_state(ts)` method [renpy/display/transform.py:150-183]() copies properties from an existing state while preserving inheritance for unassigned positional properties (`inherited_xpos`, `inherited_ypos`, etc.).

Sources: [renpy/display/transform.py:116-652](), [renpy/display/accelerator.pyx:137-200]()

---

## Rendering Pipeline Integration

Rendering is handled by `RenderTransform` [renpy/display/accelerator.pyx:137-200](), a Cython `cdef class` executing a structured render pipeline:

1. **Child Rendering & Sizing** [renpy/display/accelerator.pyx:204-265](): Evaluates `xsize`, `ysize`, and renders the child displayable.
2. **Tiling and Panning** [renpy/display/accelerator.pyx:326-400](): Applies `xtile`, `ytile`, `xpan`, and `ypan` properties.
3. **Cropping** [renpy/display/accelerator.pyx:401-442](): Applies rectangular cropping boundaries.
4. **Zoom, Scale & Rotation** [renpy/display/accelerator.pyx:443-550](): Applies `zoom`, `xzoom`, `yzoom`, `rotate`, and generates transformation matrices (`self.reverse`).
5. **Mesh Generation** [renpy/display/accelerator.pyx:202-219](): Builds vertex meshes when `mesh`, `mesh_pad`, or `blur` are active.
6. **Camera & Matrix Operations** [renpy/display/accelerator.pyx:551-760](): Applies 3D transformations, `point_to`, `zpos`, and camera orientations.

Sources: [renpy/display/accelerator.pyx:137-760]()

---

## ATLTransformBase and Transform Execution

`ATLTransformBase` [renpy/atl.py:322-741]() orchestrates ATL compilation and runtime state. 

- `__init__()` [renpy/atl.py:330-360]() registers raw AST blocks and parameter signatures (`Signature`).
- `compile()` [renpy/atl.py:618-670]() evaluates constant expressions against the execution context or retrieves cached compiled blocks.
- `execute()` [renpy/atl.py:672-730]() advances animation timebases, handles hidden/replaced transition events, and invokes `Block.execute()`.

Sources: [renpy/atl.py:322-741]()

---

## Motion, Pan, Move, and Zoom Displayables

Legacy motion helpers located in `renpy/display/motion.py` provide alternative function-driven displayable movement without full ATL scripts:

- `Motion` [renpy/display/motion.py:39-205](): Evaluates a user-supplied callable taking normalized time `t ∈ [0, 1]` to compute target positions.
- `Pan` [renpy/display/motion.py:227-285]() and `Move` [renpy/display/motion.py:288-341](): Specialized subclasses wrapping `Motion` and `Interpolate` for panning large displayables or sliding UI widgets.
- `Zoom` [renpy/display/motion.py:550-590]() and `RotoZoom` [renpy/display/motion.py:593-650]() [renpy/display/motion.py:438-713](): Handle zoom scaling and rotational transformations on child displayables.

Sources: [renpy/display/motion.py:39-713]()

---

## Viewport and VPGrid Containers

Scrollable layout displayables like `Viewport` and `VPGrid` (implemented in layout modules) integrate with transforms and motion by clipping child displayables to a virtual viewport rect, supporting mouse dragging, mousewheel scrolling, and programmatic offset manipulation via transform properties (`xoffset`, `yoffset`).

Sources: [renpy/display/layout.py:1-1000]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/000namespaces.rpy](renpy/common/000namespaces.rpy)
- [renpy/common/000window.rpy](renpy/common/000window.rpy)
- [renpy/common/00action_data.rpy](renpy/common/00action_data.rpy)
- [renpy/common/00barvalues.rpy](renpy/common/00barvalues.rpy)
- [renpy/common/00gallery.rpy](renpy/common/00gallery.rpy)
- [renpy/common/00inputvalues.rpy](renpy/common/00inputvalues.rpy)
- [renpy/common/00layeredimage_ren.py](renpy/common/00layeredimage_ren.py)
- [renpy/easy.py](renpy/easy.py)
- [renpy/parameter.py](renpy/parameter.py)
- [sphinx/source/cds.rst](sphinx/source/cds.rst)
- [sphinx/source/dialogue.rst](sphinx/source/dialogue.rst)
- [sphinx/source/language_basics.rst](sphinx/source/language_basics.rst)
- [sphinx/source/layeredimage.rst](sphinx/source/layeredimage.rst)
- [sphinx/source/menus.rst](sphinx/source/menus.rst)
- [sphinx/source/persistent.rst](sphinx/source/persistent.rst)
- [sphinx/source/python.rst](sphinx/source/python.rst)
- [sphinx/source/save_load_rollback.rst](sphinx/source/save_load_rollback.rst)
- [sphinx/source/screen_actions.rst](sphinx/source/screen_actions.rst)
- [sphinx/source/screen_python.rst](sphinx/source/screen_python.rst)
- [sphinx/source/statement_equivalents.rst](sphinx/source/statement_equivalents.rst)
- [sphinx/source/style.rst](sphinx/source/style.rst)
- [sphinx/source/voice.rst](sphinx/source/voice.rst)
- [testcases/game/mygallery.rpy](testcases/game/mygallery.rpy)

</details>



This page documents how Python code is embedded in and interacts with the Ren'Py script language. It covers the runtime namespace (store) system, all variants of `python`/`$`/`init python`/`define`/`default` statements, the `PyCode` compilation object, creator-defined statements via `renpy.register_statement`, statement equivalents, and the `ParameterInfo`/`ArgumentInfo` system for callable Ren'Py constructs.

Sources: [sphinx/source/python.rst:1-190](), [renpy/python.py:79-255](), [renpy/ast.py:43-202]()

---

## The Store System

All game-accessible Python variables live in a sandboxed namespace called the **store**, implemented as a Python module named `"store"`. The store is the implicit globals dict for all script-level Python execution.

### Core Classes

**`StoreModule`** [renpy/python.py:79-104]() is a Python module whose `__dict__` is a `StoreDict`. All attribute access is routed through the dict, enabling rollback tracking.

**`StoreDict`** [renpy/python.py:107-186]() is a `dict` subclass that tracks mutations for rollback:

| Field | Type | Purpose |
|---|---|---|
| `old` | `DictItems` | Snapshot at the start of the current rollback period |
| `ever_been_changed` | `set` | Variables changed since the end of init |

Key methods:
- `begin()` — Snapshots the current dict state before a potential rollback checkpoint.
- `get_changes(cycle, previous)` — Computes the diff between the current state and the last `begin()` snapshot.
- `reset()` — Clears the dict and resets tracking, called during store initialization.

**Store lifecycle diagram**

```mermaid
classDiagram
    class StoreModule {
        +__dict__ : StoreDict
        +__setattr__(key, value)
        +__delattr__(key)
        +__reduce__()
    }
    class StoreDict {
        +old : DictItems
        +ever_been_changed : set
        +begin()
        +reset()
        +get_changes(cycle, previous)
    }
    StoreModule --> StoreDict : "wraps via __dict__"
```
*Diagram 1: Store Class Architecture bridging Natural Language Space to Code Entity Space (`StoreModule`, `StoreDict`).*

Sources: [renpy/python.py:79-186]()

### Store Namespaces

All stores are tracked in two module-level dicts in `renpy/python.py`:

- `store_dicts` [renpy/python.py:200]() — maps name → `StoreDict`
- `store_modules` [renpy/python.py:203]() — maps name → `StoreModule`

`create_store(name)` [renpy/python.py:210-255]() initializes a new store by creating a `StoreDict`, setting it up with default contents from `renpy.minstore`, and registering it in `sys.modules`.

Sources: [renpy/python.py:79-255]()

---

## Python Statement Variants

All Python statement forms are parsed into an `ast.Python` node (or `ast.Define`/`ast.Default`) [renpy/ast.py:43-75](). Execution always uses execution functions in `renpy/python.py` [renpy/python.py:79-255]().

### Statement Reference

| Syntax | AST node | Execution scope | Execution phase |
|---|---|---|---|
| `python:` | `ast.Python` | Default store | Game execution |
| `$ expr` | `ast.Python` | Default store | Game execution |
| `init python:` | `ast.Python` | Default store | Init, priority 0 |
| `init N python:` | `ast.Python` | Default store | Init, priority N |
| `python hide:` | `ast.Python` (hide=True) | Anonymous scope | Game execution |
| `python in ns:` | `ast.Python` | Named sub-store | Game execution |
| `define var = expr` | `ast.Define` | Store or special ns | Init phase |
| `default var = expr` | `ast.Default` | Store | Init + after loads/rollback |

`$` is a single-line shorthand for `python:` and produces the same AST node [sphinx/source/python.rst:69-93]().

### Statement Type to Code Entity Map

```mermaid
flowchart LR
    subgraph Natural_Language_Space["Natural Language Space"]
        S1["Python Block\n(python: / $)"]
        S2["Init Python\n(init N python:)"]
        S3["Hide Python\n(python hide:)"]
        S4["In Store\n(python in ns:)"]
        S5["Define\n(define var = expr)"]
        S6["Default\n(default var = expr)"]
    end
    subgraph Code_Entity_Space["Code Entity Space"]
        N1["ast.Python\n(code: PyCode, hide: bool, store: str)"]
        N2["ast.Define\n(code: PyCode, operator: str, index: PyCode)"]
        N3["ast.Default\n(code: PyCode)"]
        E1["py_exec_bytecode()\nrenpy/python.py"]
    end
    S1 --> N1
    S2 --> N1
    S3 --> N1
    S4 --> N1
    S5 --> N2
    S6 --> N3
    N1 --> E1
    N2 --> E1
    N3 --> E1
```
*Diagram 2: Statement Mapping bridging Natural Language Space to Code Entity Space (`ast.Python`, `ast.Define`, `ast.Default`, `py_exec_bytecode`).*

Sources: [sphinx/source/python.rst:31-180](), [renpy/ast.py:43-75](), [renpy/python.py:79-255]()

---

## Variable Declaration Statements

### `define`

The `define` statement sets a single variable to a value at init time [sphinx/source/python.rst:147-190](). `ast.Define` [renpy/ast.py:43-75]() evaluates its expression once during the init phase and assigns the result. Variables set with `define` participate in rollback by restoring to their init-phase value and are treated as constants by convention [sphinx/source/python.rst:147-190]().

### `default`

The `default` statement sets a variable only if it doesn't already hold a value [sphinx/source/save_load_rollback.rst:38-54](). `ast.Default` [renpy/ast.py:43-75]() re-evaluates at game start, after each save load, and after rollback [sphinx/source/save_load_rollback.rst:38-54](). It sets `rollback = "never"` at the class level [sphinx/source/save_load_rollback.rst:38-54]().

Sources: [sphinx/source/python.rst:147-190](), [sphinx/source/save_load_rollback.rst:38-54](), [renpy/ast.py:43-75]()

---

## PyCode: Code Compilation and Caching

**`PyCode`** [renpy/ast.py:78-202]() is the AST-level wrapper for a compiled Python code fragment, embedded in `ast.Python`, `ast.Define`, `ast.Default`, and other nodes containing Python expressions.

### Fields and Caching

| Field | Type | Description |
|---|---|---|
| `source` | `str` | Dedented source code text |
| `filename` | `str` | Elided source filename |
| `linenumber` | `int` | Source line number |
| `mode` | `"eval" \| "exec" \| "hide"` | Compilation mode |
| `bytecode` | `bytes \| None` | Compiled bytecode |

Compiled bytecode is cached in `renpy.python.py_compile_cache`, mapping source hashes to code objects to prevent redundant recompilation [renpy/ast.py:78-202]().

Sources: [renpy/ast.py:78-202]()

---

## Execution Phases

Python code in Ren'Py runs in distinct phases managed by the engine [sphinx/source/python.rst:96-136]().

```mermaid
flowchart TD
    A["Script Load\nEARLY_CONFIG evaluated"] --> B["Init Phase\ninit N python: blocks run in priority order"]
    B --> C["Default Phase\ndefault statements evaluated"]
    C --> D["Game Execution\npython: / $ blocks execute"]
```
*Diagram 3: Execution phases flow chart.*

Sources: [sphinx/source/python.rst:96-136](), [renpy/ast.py:61-75]()

---

## Creator-Defined Statements

`renpy.register_statement` [sphinx/source/cds.rst:59-65]() registers a custom statement keyword recognized by the Ren'Py parser [sphinx/source/cds.rst:1-4]().

### `ast.UserStatement`

The `ast.UserStatement` node represents a parsed custom statement in the AST, holding its raw line, block, and parsed object returned by the `parse` callback [sphinx/source/cds.rst:148-212]().

```mermaid
sequenceDiagram
    participant Parser as "renpy/parser.py"
    participant Registry as "renpy/statements.py"
    participant USNode as "ast.UserStatement"
    Parser->>Registry: "lookup(name)"
    Registry-->>Parser: "registered callbacks"
    Parser->>USNode: "create(parsed=parse(lexer))"
    USNode->>Registry: "execute_init(parsed)"
    USNode->>Registry: "execute_default(parsed)"
    USNode->>Registry: "execute(parsed)"
```
*Diagram 4: Creator-Defined Statement Execution Lifecycle (`renpy/statements.py`, `ast.UserStatement`).*

Sources: [sphinx/source/cds.rst:1-212](), [renpy/statements.py](), [renpy/ast.py]()

---

## Statement Equivalents and Caveats

While many Ren'Py statements have Python function equivalents (e.g., `renpy.show()`, `renpy.say()`), script statements offer advantages such as image prediction, lint analysis, and rollback integration [sphinx/source/python.rst:27-30](). Functions invoked via Python cannot be statically predicted by the engine in the same manner as script language constructs [sphinx/source/python.rst:27-30]().

Sources: [sphinx/source/python.rst:27-30]()

---

## Parameter and Signature System

`renpy/parameter.py` [renpy/parameter.py]() provides parameter handling for constructs accepting arguments like labels, screens, and creator-defined statements.

### Classes and Binding

- **`Parameter`**: Single parameter definition (name, default, kind) [renpy/parameter.py]().
- **`Signature`**: Ordered collection of `Parameter` objects [renpy/parameter.py]().
- **`ParameterInfo`**: Parser descriptor for label/screen parameter lists [renpy/parameter.py]().
- **`ArgumentInfo`**: Parser descriptor for call site argument lists [renpy/parameter.py]().

`apply_arguments(params, args, locals)` binds an `ArgumentInfo` against a `ParameterInfo` to produce the populated local variables dict [renpy/parameter.py]().

Sources: [renpy/parameter.py](), [renpy/ast.py:43-56]()

---

## Module Architecture Overview

```mermaid
flowchart TD
    subgraph Code_Modules["Code Modules"]
        PyCode["PyCode\nrenpy/ast.py"]
        AstPython["ast.Python\nrenpy/ast.py"]
        StoreDictC["StoreDict\nrenpy/python.py"]
        RegStmt["register_statement()\nrenpy/statements.py"]
        ParamSys["Parameter / Signature\nrenpy/parameter.py"]
    end
    PyCode --> AstPython
    AstPython --> StoreDictC
    RegStmt --> AstPython
    ParamSys --> AstPython
```
*Diagram 5: Module Architecture Overview bridging system components to Python files.*

Sources: [renpy/ast.py](), [renpy/python.py](), [renpy/statements.py](), [renpy/parameter.py]()

---

# Page: Lexer, Parser, and Script Editing

# Lexer, Parser, and Script Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/astsupport.pyx](renpy/astsupport.pyx)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/cslots.pyi](renpy/cslots.pyi)
- [renpy/cslots.pyx](renpy/cslots.pyx)
- [renpy/execution.py](renpy/execution.py)
- [renpy/exports/fetchexports.py](renpy/exports/fetchexports.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/lexersupport.pyi](renpy/lexersupport.pyi)
- [renpy/lexersupport.pyx](renpy/lexersupport.pyx)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/pygame/color.pyx](renpy/pygame/color.pyx)
- [renpy/pygame/error.pyx](renpy/pygame/error.pyx)
- [renpy/pygame/iostream.pxd](renpy/pygame/iostream.pxd)
- [renpy/pygame/iostream.pyx](renpy/pygame/iostream.pyx)
- [renpy/python.py](renpy/python.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)
- [scripts/check_copyright.py](scripts/check_copyright.py)
- [scripts/update_compat_import.py](scripts/update_compat_import.py)
- [scripts/update_copyright.py](scripts/update_copyright.py)
- [scripts/utflf.py](scripts/utflf.py)

</details>



## Purpose and Scope

This page covers the pipeline that converts `.rpy` source files into an executable AST, and the runtime facilities for modifying source and AST at development time. The modules covered are:

- `renpy/lexer.py` — tokenization and logical-line grouping [renpy/lexer.py:1-45]()
- `renpy/lexersupport.pyx` — Cython-compiled lexer primitives [renpy/lexer.py:34-38]()
- `renpy/parser.py` — statement-level parsing and AST construction [renpy/parser.py:22-56]()
- `renpy/scriptedit.py` — runtime source and AST editing
- `renpy/add_from.py` — "Add From to Calls" developer utility

For how the resulting AST is stored in `Script.namemap` and executed, see [Script Execution and Interface (2.1)](../2.1/index.md). For creator-defined statements that plug into the parser dispatch, see [Python Integration (2.4)](../2.4/index.md).

---

## Parsing Pipeline Overview

**Title: Source-to-AST Pipeline Mapping Code Entities**

```mermaid
flowchart LR
    RPY["RPYFile[.rpy]"] -->|"list_logical_lines()"| LL["LogicalLinesList"]
    LL -->|"group_logical_lines()"| BLK["BlockStructureList"]
    BLK -->|"Lexer()"| LX["LexerClass"]
    LX -->|"parse_block()"| ASTNODES["NodeList[ast.Node]"]
    ASTNODES -->|"script.load_file()"| NM["ScriptNamemap[Script.namemap]"]
    RPYC["RPYCFile[.rpyc]"] -.->|"skip parse if current"| ASTNODES
```

`.rpyc` files are pre-compiled pickle representations of the AST that skip the lexer and parser entirely when valid [renpy/script.py:44-56]().

Sources: [renpy/parser.py:31-37](), [renpy/__init__.py:114-156](), [renpy/script.py:44-56]()

---

## Lexer (`renpy/lexer.py`)

### Logical Line Processing

Ren'Py source uses significant indentation. The lexer first flattens raw text into **logical lines**, then groups them into a nested block structure.

#### `list_logical_lines(filename, filedata=None, linenumber=1)`

Reads a source file (or `filedata` string) and returns a flat list of `(filename, line_number, text)` tuples, one per complete logical statement. The function handles:

| Input feature | Behavior |
|---|---|
| Backslash continuation | Joins to previous logical line |
| Open-bracket continuation | Joins lines until brackets are balanced |
| Triple-quoted strings | Kept as a single token |
| `#` comments | Stripped from output |
| Indentation | Preserved as leading whitespace on `text` |

#### `group_logical_lines(lines)`

Takes the output of `list_logical_lines` and constructs a nested block structure — a list of `(line_info, subblock)` pairs where each `subblock` is a list of the same structure. This is the tree consumed by `Lexer`.

**Example of the nesting produced:**

```
label start:         →  ( "label start:", [
    "Hello."                  ( "    \"Hello.\"", [] ),
    jump end                  ( "    jump end",   [] ),
                         ] )
```

Sources: [renpy/lexer.py:1-40](), [renpy/parser.py:31-38]()

---

### `ParseError`

Raised by the lexer and parser when syntax is invalid [renpy/lexer.py:44-64]().

| Attribute | Description |
|-----------|-------------|
| `filename` | Source file where the error occurred [renpy/lexer.py:63]() |
| `lineno` | Line number [renpy/lexer.py:63]() |
| `msg` | Human-readable message [renpy/lexer.py:74]() |
| `offset` | Character offset within the line [renpy/lexer.py:58]() |

Instances are appended to `renpy.parser.parse_errors` [renpy/parser.py:44-45]() rather than propagated immediately, so all `.rpy` files can be processed before errors are reported together.

Sources: [renpy/lexer.py:44-126](), [renpy/parser.py:44-50]()

---

### The `Lexer` Class

`Lexer` wraps a block structure and provides a rich token-matching API. All parser functions receive a `Lexer` as their first argument, conventionally named `l`.

**Position and navigation:**

| Method | Description |
|--------|-------------|
| `advance()` | Advances to the next logical line; returns `False` at end of block |
| `checkpoint()` | Saves current parse position; returns an opaque token |
| `revert(pos)` | Restores to a saved checkpoint (backtracking) |
| `get_location()` | Returns `(filename, line_number)` for the current line |
| `skip_whitespace()` | Advances past whitespace at the current position |

**Token matching** (each returns the matched text, or `None` on failure):

| Method | Description |
|--------|-------------|
| `match(regexp)` | Matches a regex at the current position |
| `keyword(word)` | Matches a keyword (not a prefix of a longer identifier) |
| `name()` | Matches a Python identifier |
| `image_name_component()` | Matches one image-name component (alphanumeric + underscore) |
| `string()` | Matches a single- or double-quoted string literal |
| `triple_string()` | Matches a triple-quoted string literal |
| `simple_expression(image=False)` | Matches a complete Python expression, handling nested brackets |
| `integer()` | Matches an integer literal |
| `float_number()` | Matches a float literal |
| `number()` | Matches any numeric literal |
| `python_string()` | Matches a Python string as used in Python syntax |

**Requiring tokens (raise `ParseError` on failure):**

| Method | Description |
|--------|-------------|
| `require(fn, ...)` | Calls `fn`; raises `ParseError` if the result is `None` |
| `error(msg)` | Unconditionally raises `ParseError` at the current position |

**Line and block boundaries:**

| Method | Description |
|--------|-------------|
| `eol()` | Returns `True` if positioned at end of the current logical line |
| `expect_eol()` | Raises `ParseError` if not at end of line |
| `expect_noblock(stmt)` | Raises `ParseError` if the current line has a following sub-block |
| `subblock_lexer()` | Returns a new `Lexer` for the current line's indented sub-block |

**Public API:** `renpy.lex_string(s)` constructs a `Lexer` for an arbitrary string, useful for creator-defined statement parsers that need to re-lex embedded expressions.

Sources: [renpy/lexer.py:1-1827]()

---

### Filename Utilities

| Function | Description | Citations |
|----------|-------------|---|
| `munge_filename(fn)` | Converts a filename to a Python-identifier-safe form for generated names | [renpy/lexer.py:161-176]() |
| `elide_filename(fn)` | Shortens a filename to a game-relative path for error message display | [renpy/lexer.py:178-204]() |
| `unelide_filename(fn)` | Expands an elided filename back to an absolute path | [renpy/lexer.py:207-214]() |

Sources: [renpy/lexer.py:137-214]()

---

## Cython Optimizations (`renpy/lexersupport`)

`renpy/lexersupport` is a Cython extension module providing fast implementations of inner scanning loops used by `Lexer` — primarily character-by-character scanning for balanced brackets, string terminators, and comment boundaries (`match_logical_word`, `match_operator`, `match_string`, `match_whitespace`) [renpy/lexer.py:34-38](). It is compiled during the Ren'Py build and automatically used by `renpy/lexer.py` at runtime through a safe `try...except ImportError` import block. The Python fallback in `lexer.py` remains active if the compiled module is unavailable.

Sources: [renpy/lexer.py:34-38]()

---

## Parser (`renpy/parser.py`)

The parser takes `Lexer` instances and emits `renpy.ast.Node` subclass instances. Functions follow the pattern `parse_<construct>(l, ...)` where `l` is a `Lexer`.

### Error Tracking

[renpy/parser.py:44-50]()

| Name | Type | Purpose |
|------|------|---------|
| `parse_errors` | `list` | All parse error messages accumulated across the current load |
| `deferred_parse_errors` | `collections.defaultdict(list)` | Errors that may be suppressed depending on later context |

### Sub-Expression Parsers

These functions are called by the top-level statement parser. All accept a `Lexer l` as their first argument [renpy/parser.py:62-211]().

| Function | Returns | Description |
|----------|---------|-------------|
| `parse_image_name(l, string, nodash)` | `tuple` | Parses a multi-component image name such as `eileen happy` [renpy/parser.py:62-99]() |
| `parse_simple_expression_list(l, image)` | `list[str]` | Parses a comma-separated expression list [renpy/parser.py:102-122]() |
| `parse_image_specifier(l)` | 7-tuple | Parses `at`, `as`, `onlayer`, `zorder`, and `behind` clauses [renpy/parser.py:125-190]() |
| `parse_with(l, node)` | `list[ast.Node]` | Wraps a node with `ast.With` nodes if a `with` clause follows [renpy/parser.py:193-208]() |
| `parse_menu(stmtl, loc, arguments)` | `ast.Menu` | Parses a full `menu:` block including captions and choices [renpy/parser.py:211-233]() |

### Statement Dispatch

The top-level parser function iterates over logical lines in a block and dispatches to per-statement handlers based on the leading keyword. Creator-defined statements registered via `renpy.register_statement` are integrated at this dispatch step.

**Title: Parser and Lexer Code Entities Interaction Diagram**

```mermaid
flowchart TD
    subgraph "renpy.lexer"
        LL[list_logical_lines]
        GL[group_logical_lines]
        LX[Lexer]
        PE[ParseError]
    end

    subgraph "renpy.parser"
        PIN[parse_image_name]
        PIS[parse_image_specifier]
        PW[parse_with]
        PM[parse_menu]
    end

    subgraph "renpy.ast"
        NWith[ast.With]
        NMenu[ast.Menu]
        NSay[ast.Say]
    end

    LL --> GL
    GL --> LX
    LX --> PIN
    LX --> PIS
    LX --> PM
    PW --> NWith
    PM --> NMenu
    LX -.->|"raises"| PE
```

Sources: [renpy/parser.py:31-56](), [renpy/parser.py:62-233]()

---

## Script Editing (`renpy/scriptedit.py`)

The `scriptedit` module maintains a live map of source lines and supports runtime modification of both on-disk `.rpy` files and the in-memory AST. Its primary consumers are the **Interactive Director** (`renpy/common/00director.rpy`) and the **"Add From to Calls"** tool.

### The `lines` Registry

`renpy.scriptedit.lines` is a module-level collection mapping source positions to line text. It is populated during script load and cleared at the start of each game run when `config.clear_lines` is `True` [renpy/main.py:98-100]():

```python
if renpy.config.clear_lines:
    renpy.scriptedit.lines.clear()
```

### Edit Functions

| Function | Description |
|----------|-------------|
| `insert_line_before(filename, line, text)` | Inserts a line of Ren'Py source before the given source line, both on disk and in `lines` |
| `remove_line(filename, line)` | Removes the source line at the given position from disk and `lines` |
| `add_to_ast_before(filename, line, node)` | Inserts an AST `Node` into the live AST before the node corresponding to the given source line |

`insert_line_before` and `remove_line` write to the `.rpy` file on disk. `add_to_ast_before` patches only the in-memory `Script` AST and takes effect immediately without a reload.

**Title: Script Editing Module Interactions**

```mermaid
flowchart LR
    subgraph "Interactive Director"
        DIR["renpy/common/00director.rpy"]
    end

    subgraph "Add From Utility"
        AF["renpy/add_from.py"]
    end

    subgraph "Script Editing Engine"
        ILB["scriptedit.insert_line_before"]
        RL["scriptedit.remove_line"]
        AAB["scriptedit.add_to_ast_before"]
        LINES["scriptedit.lines"]
    end

    subgraph "AST and Files"
        AST["renpy.ast.Node"]
        RPY[".rpy files"]
    end

    DIR --> ILB
    DIR --> RL
    DIR --> AAB
    AF --> ILB
    ILB --> RPY
    ILB --> LINES
    RL --> RPY
    RL --> LINES
    AAB --> AST
```

Sources: [renpy/scriptedit.py:1-21](), [renpy/main.py:98-100]()

---

## The `add_from` Utility (`renpy/add_from.py`)

`renpy/add_from.py` implements the **"Add From to Calls"** developer feature. In Ren'Py, `call` statements may include a `from` clause that assigns a unique label to the call site. This label is required for deterministic rollback and reliable save/load behavior across script edits.

The module operates in two phases:
1. **Tracking phase** — during normal execution, it identifies `call` AST nodes that lack a `from` clause.
2. **Insertion phase** — on developer request, it generates unique labels and inserts them into the source file via `scriptedit.insert_line_before`.

| Function | Description | Citations |
|----------|-------------|---|
| `clear()` | Resets the pending set; called at each game start | [renpy/main.py:96]() |

Sources: [renpy/add_from.py:1-21](), [renpy/main.py:96]()

---

## Module Dependency Summary

**Title: Lexer, Parser, and ScriptEdit Dependency Graph**

```mermaid
flowchart TD
    LS["renpy.lexersupport"]
    LX["renpy.lexer.Lexer"]
    PA["renpy.parser"]
    SC["renpy.script.Script"]
    AS["renpy.ast.Node"]
    SE["renpy.scriptedit"]
    AF["renpy.add_from"]
    DIR["renpy.common.00director"]

    LS --> LX
    LX --> PA
    PA --> AS
    SC --> PA
    SC --> AS
    SE --> AS
    AF --> SE
    DIR --> SE
    DIR --> AF
```

Sources: [renpy/lexer.py:34-38](), [renpy/parser.py:31-37](), [renpy/script.py:96-122]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/_shaders.rpym](renpy/common/_shaders.rpym)
- [renpy/gl2/gl2draw.pxd](renpy/gl2/gl2draw.pxd)
- [renpy/gl2/gl2draw.pyx](renpy/gl2/gl2draw.pyx)
- [renpy/gl2/gl2shader.pxd](renpy/gl2/gl2shader.pxd)
- [renpy/gl2/gl2shader.pyx](renpy/gl2/gl2shader.pyx)
- [renpy/gl2/gl2shadercache.py](renpy/gl2/gl2shadercache.py)
- [renpy/gl2/gl2statecache.pxd](renpy/gl2/gl2statecache.pxd)
- [renpy/gl2/gl2statecache.pyx](renpy/gl2/gl2statecache.pyx)
- [renpy/gl2/gl2texture.pxd](renpy/gl2/gl2texture.pxd)
- [renpy/gl2/gl2texture.pyx](renpy/gl2/gl2texture.pyx)
- [renpy/gl2/gl2uniform.pxd](renpy/gl2/gl2uniform.pxd)
- [renpy/gl2/gl2uniform.pyx](renpy/gl2/gl2uniform.pyx)
- [renpy/text/shader.py](renpy/text/shader.py)

</details>



## Purpose and Scope

This parent section covers all subsystems responsible for converting Ren'Py displayables into hardware-accelerated pixels on screen. This includes the OpenGL rendering pipeline, the text layout and styling system, the core display and interaction loop, image composition and displayables, video playback, 3D transformations, and Live2D/GLTF integration.

For script execution and AST evaluation that produce displayables, see [Core Engine](#2). For audio management, see [Audio System](#4). For user interface styling and screens, see [User Interface](#5).

---

## System Architecture

Ren'Py's rendering engine is **model-based**. Displayables first evaluate into a tree of `Render` objects `[renpy/gl2/gl2draw.pyx:50-53]()`, which are subsequently compiled or converted into `GL2Model` instances. Each model combines triangle geometry (`Mesh`), textures (`GLTexture`), a list of shader part names `[renpy/gl2/gl2shadercache.py:34-36]()`, and uniform variables `[renpy/gl2/gl2uniform.pyx:37-51]()` that are submitted to the GPU via a compiled `Program` `[renpy/gl2/gl2shader.pxd:28-50]()`.

```mermaid
graph TD
    A["Displayable tree\n(renpy/display/displayable.py)"] --> B["Render tree\n(renpy/display/render.pyx)"]
    B --> C["GL2Draw\n(renpy/gl2/gl2draw.pyx:142)"]
    C --> D["TextureLoader\n(renpy/gl2/gl2texture.pyx:77)"]
    C --> E["ShaderCache\n(renpy/gl2/gl2shadercache.py)"]
    C --> F["GL2DrawingContext\n(renpy/gl2/gl2draw.pxd:120)"]
    D --> G["GLTexture\n(renpy/gl2/gl2texture.pxd:56)"]
    F --> H["GL2Model\n(renpy/gl2/gl2model.pyx)"]
    H --> I["Mesh / Mesh2 / Mesh3\n(renpy/gl2/gl2mesh.pxd)"]
    H --> J["Program\n(renpy/gl2/gl2shader.pxd:28)"]
    E --> J
    J --> K["OpenGL GPU"]
    G --> K
```

Sources: `[renpy/gl2/gl2draw.pyx:142-227]()`, `[renpy/gl2/gl2texture.pyx:77-120]`, `[renpy/gl2/gl2shader.pxd:28-50]()`

---

## Rendering Subsystems

### 3.1 — OpenGL Rendering Pipeline
The OpenGL pipeline manages the underlying graphics context, shader compilation, framebuffers, and geometry submission. `GL2Draw` controls the window, DPI scaling, and framebuffer objects (FBOs) `[renpy/gl2/gl2draw.pyx:142-192]()`, while `TextureLoader` handles surface uploads and texture tiling `[renpy/gl2/gl2texture.pyx:77-120]()`. Shaders are dynamically assembled from modular parts via `ShaderCache` and compiled into `Program` objects `[renpy/gl2/gl2shader.pxd:28-50]()`. State changes are minimized using `GLStateCache` `[renpy/gl2/gl2statecache.pxd:29-107]()`.

For full details, see [OpenGL Rendering Pipeline](#3.1).

### 3.2 — Text Rendering
Text rendering transforms string data and text tags into layout segments, glyph meshes, and specialized text shaders. It handles font discovery via `get_font`, FreeType/HarfBuzz integration for complex shaping, bitmap fonts (SFont, BMFont), and slow-text progression. Shaders like `TextShader` `[renpy/text/shader.py:121-194]()` apply custom per-character effects and animations.

For full details, see [Text Rendering](#3.2).

### 3.3 — Display Core and Render Pipeline
The display core coordinates the interaction loop, layer lists, and redraw scheduling via the `Interface` class and `Render` objects. Displayables form a hierarchical tree where each node calculates its bounding box, children layout, and rendering operations. Render caching avoids redundant subtree re-evaluation across frames.

For full details, see [Display Core and Render Pipeline](#3.3).

### 3.4 — Image Composition and Displayables
This subsystem governs complex image displayables like `LayeredImage`, caching mechanisms (`im.Cache`, `CacheEntry`), particle systems, and core layout and imagelike displayables (`Solid`, `Image`, etc.). It bridges high-level displayable logic with the underlying texture loading pipeline.

For full details, see [Image Composition and Displayables](#3.4).

### 3.5 — Video Playback
Video rendering is driven by the `Movie` displayable, integrating frame extraction (`movie_start`, `movie_stop`, `get_movie_texture`) with side masks, oversampling, group textures, keep-last-frame behaviors, custom play callbacks, and hardware-accelerated YUV-to-RGB conversion shaders (`renpy.movie_yuv`) `[renpy/common/_shaders.rpym:35-52]()`.

For full details, see [Video Playback](#3.5).

### 3.6 — 3D Stage, Matrix Transforms, and Perspective
Ren'Py provides a 3D stage subsystem supporting camera statements, perspective projection (`config.perspective`, `zpos`/`zzoom`), 3D transformation matrices (`TransformMatrix` subclasses), and color manipulation matrices (`ColorMatrix` subclasses) for advanced spatial and color staging.

For full details, see [3D Stage, Matrix Transforms, and Perspective](#3.6).

### 3.7 — Live2D Integration and GLTF Model Loading
This subsystem integrates Live2D Cubism models (`Live2D` displayable, `Live2DModel`, motions, expressions, physics, SDK installation) alongside 3D GLTF model loading through the Assimp model loader backend.

For full details, see [Live2D Integration and GLTF Model Loading](#3.7).

---
Sources: `[renpy/gl2/gl2draw.pyx:142-192]()`, `[renpy/gl2/gl2texture.pyx:77-120]`, `[renpy/gl2/gl2shader.pxd:28-50]()`, `[renpy/gl2/gl2statecache.pxd:29-107]()`, `[renpy/text/shader.py:121-194]()`, `[renpy/common/_shaders.rpym:35-52]()`

---

# Page: OpenGL Rendering Pipeline

# OpenGL Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/_shaders.rpym](renpy/common/_shaders.rpym)
- [renpy/gl2/gl2draw.pxd](renpy/gl2/gl2draw.pxd)
- [renpy/gl2/gl2draw.pyx](renpy/gl2/gl2draw.pyx)
- [renpy/gl2/gl2mesh.pxd](renpy/gl2/gl2mesh.pxd)
- [renpy/gl2/gl2mesh.pyx](renpy/gl2/gl2mesh.pyx)
- [renpy/gl2/gl2mesh2.pxd](renpy/gl2/gl2mesh2.pxd)
- [renpy/gl2/gl2mesh2.pyx](renpy/gl2/gl2mesh2.pyx)
- [renpy/gl2/gl2mesh3.pxd](renpy/gl2/gl2mesh3.pxd)
- [renpy/gl2/gl2mesh3.pyx](renpy/gl2/gl2mesh3.pyx)
- [renpy/gl2/gl2model.pxd](renpy/gl2/gl2model.pxd)
- [renpy/gl2/gl2model.pyx](renpy/gl2/gl2model.pyx)
- [renpy/gl2/gl2polygon.pxd](renpy/gl2/gl2polygon.pxd)
- [renpy/gl2/gl2polygon.pyx](renpy/gl2/gl2polygon.pyx)
- [renpy/gl2/gl2shader.pxd](renpy/gl2/gl2shader.pxd)
- [renpy/gl2/gl2shader.pyx](renpy/gl2/gl2shader.pyx)
- [renpy/gl2/gl2shadercache.py](renpy/gl2/gl2shadercache.py)
- [renpy/gl2/gl2statecache.pxd](renpy/gl2/gl2statecache.pxd)
- [renpy/gl2/gl2statecache.pyx](renpy/gl2/gl2statecache.pyx)
- [renpy/gl2/gl2texture.pxd](renpy/gl2/gl2texture.pxd)
- [renpy/gl2/gl2texture.pyx](renpy/gl2/gl2texture.pyx)
- [renpy/gl2/gl2uniform.pxd](renpy/gl2/gl2uniform.pxd)
- [renpy/gl2/gl2uniform.pyx](renpy/gl2/gl2uniform.pyx)
- [renpy/text/shader.py](renpy/text/shader.py)
- [scripts/run-headless.sh](scripts/run-headless.sh)
- [testcases/game/tests/global.rpy](testcases/game/tests/global.rpy)
- [testcases/game/tests/test_shaders.rpy](testcases/game/tests/test_shaders.rpy)
- [testcases/game/tests/test_textshaders.rpy](testcases/game/tests/test_textshaders.rpy)
- [unittests/test_test_input.py](unittests/test_test_input.py)
- [unittests/test_test_window.py](unittests/test_test_window.py)

</details>



This document covers Ren'Py's OpenGL rendering backend (`GL2Draw`) and its software renderer fallback (`SWDraw` and Clipper). The GL2 system handles texture management, shader compilation, matrix transformations, and drawing operations for modern graphics hardware. The `SWDraw` system provides a pure-CPU fallback when OpenGL is unavailable.

For details on model-based rendering concepts exposed to game creators, see [sphinx/source/model.rst:1-658](). For the display core and `Render` object, see page 3.3.

Sources: [renpy/gl2/gl2draw.pyx:87-143](), [renpy/display/swdraw.py:649-670]()

## Architecture Overview

The OpenGL rendering system consists of several interconnected components. The software renderer (`SWDraw`) is a fallback that shares the same interface.

**Core GL2 System Components**

```mermaid
graph TB
    GL2Draw["GL2Draw\n(gl2draw.pyx)\n.texture_loader, .shader_cache, .fbo"]
    
    TextureLoader["TextureLoader\n(gl2texture.pyx)\n.allocated, .free_list, .texture_load_queue"]
    ShaderCache["ShaderCache\n(gl2shadercache.py)\n.cache, .get(partnames)"]
    
    GL2DrawingContext["GL2DrawingContext\n(gl2draw.pxd)\n.uniforms, .properties, .shaders\n.model_matrix, .clip_polygon"]
    
    GL2Draw --> TextureLoader
    GL2Draw --> ShaderCache
    GL2Draw -.->|"creates per draw"| GL2DrawingContext
    
    subgraph "Texture Pipeline"
        GLTexture["GLTexture extends GL2Model\n(gl2texture.pyx)\n.number, .loaded, .loader"]
        Texture["Texture\n(gl2texture.pyx)\nPython subclass of GLTexture"]
        TextureLoader -->|"allocates"| GLTexture
        GLTexture --> Texture
    end
    
    subgraph "Shader Pipeline"
        Program["Program\n(gl2shader.pyx)\n.program, .attributes, .uniform_setters"]
        ShaderPart["ShaderPart\n(gl2shadercache.py)\n.vertex_parts, .fragment_parts\n.vertex_variables"]
        ShaderCache -->|"assembles + compiles"| Program
        ShaderCache -->|"reads"| ShaderPart
    end
    
    subgraph "Geometry and Model"
        GL2Model["GL2Model\n(gl2model.pyx)\n.mesh, .shaders, .uniforms\n.tex0-.tex3"]
        Mesh2["Mesh2\n(gl2mesh2.pyx)\n2D points (x,y)"]
        Mesh3["Mesh3\n(gl2mesh3.pyx)\n3D points (x,y,z)"]
        GL2Model --> Mesh2
        GL2Model --> Mesh3
    end
```

Sources: [renpy/gl2/gl2draw.pyx:87-143](), [renpy/gl2/gl2texture.pyx:61-103](), [renpy/gl2/gl2shadercache.py:270-295](), [renpy/gl2/gl2draw.pxd:106-153](), [renpy/gl2/gl2model.pyx:29-63]()

**GL2 Rendering Pipeline Flow**

```mermaid
graph LR
    RenderTree["Render Tree\n(Render objects + GL2Model leaves)"]
    
    LoadTextures["GL2Draw.load_all_textures()\nSurface -> GLTexture\nRender -> render_to_texture"]
    
    FBOSetup["GL2Draw.change_fbo()\nSelect FBO target"]

    DrawRender["draw_render()\nRecursive tree walk\nvia GL2DrawingContext.draw_one()"]
    
    DrawModel["GL2DrawingContext.draw_model()\nShaderCache.get(shaders)\nProgram.draw()"]
    
    GPU["glDrawElements()\nFBO / Screen"]
    
    RenderTree --> LoadTextures
    LoadTextures --> FBOSetup
    FBOSetup --> DrawRender
    DrawRender --> DrawModel
    DrawModel --> GPU
```

Sources: [renpy/gl2/gl2draw.pyx:989-1054](), [renpy/gl2/gl2draw.pyx:1056-1132](), [renpy/gl2/gl2shader.pyx:324-389]()

## GL2Draw Class

`GL2Draw` is the primary interface for OpenGL rendering operations. It manages the OpenGL context, coordinates rendering, and handles platform-specific differences. It is instantiated with a renderer name (`"gl2"`, `"gles2"`, or `"angle2"`).

### Initialization and Context Management

The renderer supports multiple OpenGL variants selected at init time:

| Renderer Name | Profile | Platform |
|---|---|---|
| `gl2` | `GL_CONTEXT_PROFILE_COMPATIBILITY`, version 2.0 | Desktop |
| `gles2` | `GL_CONTEXT_PROFILE_ES`, version 3.0 | Mobile, Web |
| `angle2` | DirectX-backed ANGLE | Windows |

Key initialization methods:

- `init()` [renpy/gl2/gl2draw.pyx:351-524]() — Opens window, loads OpenGL functions via `renpy.uguu.gl.load()`, creates `ShaderCache` and `TextureLoader`, calls `on_resize()`.
- `select_gl_attributes()` [renpy/gl2/gl2draw.pyx:268-304]() — Sets `pygame` GL context attributes (color depth, swap control, GLES vs desktop profile).
- `on_resize()` [renpy/gl2/gl2draw.pyx:526-641]() — Recomputes `virtual_box`, `physical_box`, `drawable_viewport`, `virt_to_draw`/`draw_to_virt` matrices, and calls `init_fbo()`.

Sources: [renpy/gl2/gl2draw.pyx:268-641]()

### FBO Management

`GL2Draw` manages multiple framebuffer objects. `change_fbo()` [renpy/gl2/gl2draw.pxd:103]() binds the target FBO, tracking `current_fbo` to avoid redundant `glBindFramebuffer` calls.

**GL2Draw FBO Architecture**

```mermaid
graph TB
    GL2Draw["GL2Draw\n.default_fbo, .fbo, .fbo_1px\n.current_fbo\n.change_fbo(fbo)"]

    DefaultFBO["default_fbo\nWindow-provided framebuffer\nFinal screen output"]
    MainFBO["fbo\nOff-screen RGBA8 renderbuffer\nSize: max(virtual, drawable) + 64px border"]
    TestFBO["fbo_1px\n1x1 RGBA8 renderbuffer\nPixel sampling / color testing"]

    ColorRB["color_renderbuffer\nGL_RGBA8\nattached to fbo"]
    DepthRB["depth_renderbuffer\nGL_DEPTH_COMPONENT\noptional, requires config.depth_size"]

    ColorRB1px["color_renderbuffer_1px\n1x1 GL_RGBA8"]

    GL2Draw --> DefaultFBO
    GL2Draw --> MainFBO
    GL2Draw --> TestFBO
    MainFBO --> ColorRB
    MainFBO --> DepthRB
    TestFBO --> ColorRB1px
```

| Field | Purpose | Size |
|---|---|---|
| `default_fbo` | Window surface, final display | Window drawable size |
| `fbo` | Off-screen render target for RTT operations | Up to `GL_MAX_RENDERBUFFER_SIZE` |
| `fbo_1px` | 1×1 pixel color sampling | 1×1 |
| `color_renderbuffer` | RGBA8 color attachment for `fbo` | Same as `fbo` |
| `depth_renderbuffer` | Depth attachment for `fbo` | Same as `fbo`, only when `config.depth_size` set |

`init_fbo()` [renpy/gl2/gl2draw.pyx:745-862]() creates all FBOs and renderbuffers. `quit_fbo()` [renpy/gl2/gl2draw.pyx:865-881]() deletes them. During `on_resize()`, FBOs are destroyed and recreated.

Sources: [renpy/gl2/gl2draw.pyx:745-862](), [renpy/gl2/gl2draw.pxd:73-103]()

## Texture Management System

### TextureLoader

`TextureLoader` manages GPU texture memory allocation, deferred loading, and cleanup. It is owned by `GL2Draw` as `texture_loader`.

**TextureLoader lifecycle and data flow**

```mermaid
graph TB
    TextureLoader["TextureLoader\n(gl2texture.pyx)\n.allocated: set\n.free_list: list\n.total_texture_size\n.texture_load_queue: WeakSet\n.max_texture_width/height"]

    LoadSurface["load_surface(surf, properties)\nSurface -> GLTexture\nor tiled Render if too large"]
    RenderToTexture["render_to_texture(what, properties)\nRender -> GLTexture via FBO + glCopyTexImage2D"]
    Cleanup["cleanup()\nProcesses free_list\nCalls glDeleteTextures"]
    ReadyOne["ready_one_texture()\nLoads one texture from\ntexture_load_queue per call"]

    TextureLoader --> LoadSurface
    TextureLoader --> RenderToTexture
    TextureLoader --> Cleanup
    TextureLoader --> ReadyOne

    LoadSurface -->|"queues in"| TextureLoad["texture_load_queue\nWeakSet of GLTexture"]
    Cleanup -->|"drains"| FreeList["free_list\nGL texture numbers to delete"]
```

Key methods:

| Method | Description |
|---|---|
| `load_surface(surf, properties)` | Converts a pygame `Surface` into a `GLTexture`. Tiles automatically if surface exceeds `max_texture_width/height`. |
| `render_to_texture(what, properties)` | Renders a `Render` object to a `GLTexture` using the off-screen FBO. |
| `cleanup()` | Deletes textures in `free_list` via `glDeleteTextures`. Called once per frame after `flip()`. |
| `ready_one_texture()` | Pops one item from `texture_load_queue` and calls `tex.load()`. Used to spread loading across frames. |
| `texture_axis(length, limit, border)` | Splits an axis into tile spans for oversized surfaces. |

Sources: [renpy/gl2/gl2texture.pyx:61-255](), [renpy/gl2/gl2texture.pxd:27-53]()

### GLTexture

`GLTexture` extends `GL2Model` and represents an individual GPU texture object. The `Texture` class is a plain Python subclass of `GLTexture` to ensure `__del__` works correctly with Python's GC.

Key fields (from [renpy/gl2/gl2texture.pxd:55-96]()):

| Field | Type | Description |
|---|---|---|
| `number` | `GLuint` | OpenGL texture name (0 if not yet loaded) |
| `loaded` | `bint` | Whether the texture has been uploaded to GPU |
| `surface` | `object` | Pending pygame surface for deferred upload |
| `loader` | `TextureLoader` | Parent loader that owns this texture |
| `texture_width/height` | `int` | Actual GPU texture dimensions (may differ from logical size) |
| `wrap_s/wrap_t` | `GLint` | `GL_CLAMP_TO_EDGE` by default |
| `min_filter/mag_filter` | `GLint` | `GL_LINEAR` or `GL_LINEAR_MIPMAP_NEAREST` with mipmaps |
| `anisotropy` | `GLfloat` | Set from `loader.max_anisotropy` |

Loading paths:

- `from_surface(surface, properties)` [renpy/gl2/gl2texture.pyx:336-350]() — Stores surface and adds to `texture_load_queue` for deferred upload.
- `from_render(what, properties)` [renpy/gl2/gl2texture.pyx:352-431]() — Renders `what` into the off-screen FBO and copies the result into a new texture via `glCopyTexImage2D`.
- `load_gltexture()` [renpy/gl2/gl2texture.pyx:437-524]() — Uploads a non-premultiplied surface: creates a temp texture, draws it through the `renpy.ftl` shader to premultiply alpha, then copies to final texture.
- `load_gltexture_premultiplied()` [renpy/gl2/gl2texture.pyx:526-583]() — Direct upload path for already premultiplied surfaces.
- `allocate_texture()` [renpy/gl2/gl2texture.pyx:585-643]() — Pre-allocates all mipmap levels for a texture to reduce driver stalls.
- `mipmap_texture()` [renpy/gl2/gl2texture.pyx:647-668]() — Calls `glGenerateMipmap()` to build the mipmap chain.

The `__del__` method [renpy/gl2/gl2texture.pyx:687-697]() appends `number` to `loader.free_list`, which `cleanup()` processes on the next frame.

Sources: [renpy/gl2/gl2texture.pyx:256-728](), [renpy/gl2/gl2texture.pxd:55-96]()

## Mesh Types and Geometry

### Mesh, Mesh2, Mesh3, and AttributeLayout

The mesh hierarchy holds vertex geometry and per-vertex attribute data that is uploaded to the GPU.

**Mesh class hierarchy and layouts**

```mermaid
graph TB
    Mesh["Mesh\n(gl2mesh.pyx)\nBase class\n.points, .triangles\n.point_data, .attribute\n.triangle, .layout"]

    Mesh2["Mesh2\n(gl2mesh2.pyx)\nPoint2 structs (x,y)\n.point_size = 2\ncrop(Polygon)"]
    Mesh3["Mesh3\n(gl2mesh3.pyx)\nPoint3 structs (x,y,z)\n.point_size = 3\ncrop(Polygon)"]

    AttrLayout["AttributeLayout\n(gl2mesh.pyx)\n.offset: dict\n.stride: int\nadd_attribute(name, length)"]

    Mesh --> Mesh2
    Mesh --> Mesh3
    Mesh --> AttrLayout

    SolidLayout["SOLID_LAYOUT\nstride=0\nno attributes"]
    TextureLayout["TEXTURE_LAYOUT\na_tex_coord (2 floats)"]
    ModelNLayout["MODEL_N_LAYOUT\na_tex_coord + a_normal (5 floats)"]
    ModelNTLayout["MODEL_NT_LAYOUT\n+ a_tangent + a_bitangent (11 floats)"]
    TextLayout["TEXT_LAYOUT\na_tex_coord + a_text_center\n+ time/index/rect attrs (15 floats)"]

    AttrLayout --- SolidLayout
    AttrLayout --- TextureLayout
    AttrLayout --- ModelNLayout
    AttrLayout --- ModelNTLayout
    AttrLayout --- TextLayout
```

| Layout Constant | Stride | Attributes | Used By |
|---|---|---|---|
| `SOLID_LAYOUT` | 0 | — | `Solid` displayable |
| `TEXTURE_LAYOUT` | 2 | `a_tex_coord` | Images, textures |
| `MODEL_N_LAYOUT` | 5 | `a_tex_coord`, `a_normal` | 3D models with normals |
| `MODEL_NT_LAYOUT` | 11 | + `a_tangent`, `a_bitangent` | 3D models with tangents |
| `TEXT_LAYOUT` | 15 | `a_tex_coord` + text animation attrs | Text rendering |

**Common Mesh2 factory methods** (all in [renpy/gl2/gl2mesh2.pyx:104-247]()):

- `Mesh2.rectangle(pl, pb, pr, pt)` — 4-point solid rectangle, `SOLID_LAYOUT`
- `Mesh2.texture_rectangle(pl, pb, pr, pt, tl, tb, tr, tt)` — 4-point textured rectangle with UV coords
- `Mesh2.texture_grid_mesh(width, height, ...)` — W×H grid with two triangles per cell, used for `mesh` transform property
- `Mesh2.text_mesh(glyphs)` — Pre-allocated mesh for `glyphs` glyph quads using `TEXT_LAYOUT`

**Mesh3** is identical in structure to `Mesh2` but uses 3-component `Point3(x, y, z)` for 3D geometry.

Sources: [renpy/gl2/gl2mesh.pyx:30-75](), [renpy/gl2/gl2mesh.pxd:24-70](), [renpy/gl2/gl2mesh2.pyx:31-247](), [renpy/gl2/gl2mesh3.pyx:31-139]()

## GL2Model

`GL2Model` is the leaf node of the render tree — the unit that gets drawn to the GPU. `GL2DrawingContext.draw_model()` is called when the render tree walk reaches a `GL2Model`.

Fields (from [renpy/gl2/gl2model.pxd:25-55]()):

| Field | Type | Description |
|---|---|---|
| `width, height` | `int` | Logical dimensions of the model |
| `mesh` | `Mesh` | Geometry data (a `Mesh2` or `Mesh3`) |
| `shaders` | `tuple` | Shader part names, e.g. `("renpy.texture",)` |
| `uniforms` | `dict` or `None` | Per-model uniform values |
| `properties` | `dict` or `None` | GL properties (`blend_func`, `color_mask`, etc.) |
| `forward` | `Matrix` | Transform from screen to mesh coordinates |
| `reverse` | `Matrix` | Transform from mesh to screen coordinates |
| `tex0`–`tex3` | `GL2Model` or `None` | Up to four texture slots |

`GLTexture` is a subclass of `GL2Model`, meaning a texture is itself a renderable model with a `TEXTURE_LAYOUT` mesh. When a `Render` with `mesh=True` is processed in `load_all_textures()`, its children are rendered to `GLTexture` objects which are assigned to the model's texture slots.

`GL2Model.load()` [renpy/gl2/gl2model.pyx:64-76]() loads all bound textures.

Sources: [renpy/gl2/gl2model.pyx:29-76](), [renpy/gl2/gl2model.pxd:25-55]()

## Shader System and ShaderCache

### ShaderCache and Program Compilation

**ShaderCache and Program compilation flow**

```mermaid
graph TB
    ShaderParts["ShaderPart registry\nshader_part dict\n(gl2shadercache.py)\n.vertex_parts, .fragment_parts\n.vertex_variables, .fragment_variables"]

    Filter["ShaderCache.get(partnames)\nDeduplicate partnames\nRemove parts prefixed with '-'"]
    Compose["source(variables, parts, functions)\nCombine by priority order\nEmit GLSL #version header"]

    VertexSource["Vertex shader GLSL\n#version 120 or #version 100 (GLES)"]
    FragmentSource["Fragment shader GLSL\n+ precision highp on GLES"]

    Program["Program\n(gl2shader.pyx)\n.program (GLuint)\n.attributes\n.uniform_setters"]

    CacheFile["cache/shaders.txt\nPersistent list of partname tuples\nLoaded at startup via ShaderCache.load()"]

    ShaderParts --> Filter
    Filter --> Compose
    Compose --> VertexSource
    Compose --> FragmentSource
    VertexSource --> Program
    FragmentSource --> Program
    Program -->|"written by save()"| CacheFile
    CacheFile -->|"precompiled by load()"| Program
```

`register_shader(name, **kwargs)` [renpy/gl2/gl2shadercache.py:33-69]() creates a `ShaderPart` and registers it in `shader_part`. Shader part names must match `[\w\.]+`. Parts prefixed with `-` in a partnames tuple cancel the corresponding positive part.

`ShaderCache` manages compiling, caching, and loading shader binaries via `supports_program_binaries()` [renpy/gl2/gl2shader.pyx:49-69]().

Sources: [renpy/gl2/gl2shadercache.py:270-457](), [renpy/gl2/gl2shader.pyx:49-323]()

### Program Class

`Program` holds a compiled OpenGL program and the machinery to set uniforms and attributes before a draw call.

Key methods:

- `load()` [renpy/gl2/gl2shader.pyx:271-322]() — Calls `glCreateProgram`, attaches and links vertex and fragment shaders, then calls `find_variables()` to build `uniform_setters` and `attributes` lists.
- `find_variables(source, seen_uniforms, samplers)` [renpy/gl2/gl2shader.pyx:199-232]() — Parses each line of GLSL source as a `Variable`, resolves uniform/attribute locations, and creates the appropriate `Setter` or `Attribute` object.
- `load_shader(shader_type, source)` [renpy/gl2/gl2shader.pyx:234-269]() — Compiles a single vertex or fragment shader; logs errors and raises `ShaderError` on failure.
- `draw(context, model, mesh)` [renpy/gl2/gl2shader.pyx:324-389]() — Calls `glUseProgram`, sets all vertex attribute pointers, runs all `uniform_setters`, applies GL properties (`color_mask`, `blend_func`), then calls `glDrawElements(GL_TRIANGLES, ...)`.

Sources: [renpy/gl2/gl2shader.pyx:182-422](), [renpy/gl2/gl2shader.pxd:24-41]()

## GL2DrawingContext

`GL2DrawingContext` holds the accumulated rendering state as the `draw_render()` function walks the `Render` tree. A new child context is created via `child_context()` [renpy/gl2/gl2draw.pxd:154]() when descending into a child render node.

**GL2DrawingContext fields and matrix space**

```mermaid
graph LR
    MeshSpace["Mesh / Model Space\na_position coordinates"]
    WorldSpace["World Space\nscene coordinates"]
    ViewSpace["View Space\ncamera coordinates"]
    ClipSpace["NDC Clip Space\ngl_Position output"]

    model_matrix["model_matrix\n(accumulated from Render.forward)"]
    view_matrix["view_matrix\n(set by perspective transform)"]
    projection_matrix["projection_matrix\n(screen or perspective projection)"]
    projectionview_matrix["projectionview_matrix\nprojection * view\n(cached composite)"]

    MeshSpace -->|"model_matrix"| WorldSpace
    WorldSpace -->|"view_matrix"| ViewSpace
    ViewSpace -->|"projection_matrix"| ClipSpace
    view_matrix --> projectionview_matrix
    projection_matrix --> projectionview_matrix
```

Fields from [renpy/gl2/gl2draw.pxd:106-153]():

| Field | Type | Description |
|---|---|---|
| `width, height` | `float` | Drawable dimensions of the current render target |
| `projection_matrix` | `Matrix` | Camera → clip space |
| `view_matrix` | `Matrix` | World → camera space (identity unless `perspective` is used) |
| `model_matrix` | `Matrix` | Mesh → world space (accumulated from `Render` transforms) |
| `projectionview_matrix` | `Matrix` | Cached `projection * view` |
| `clip_polygon` | `Polygon` | Current scissor region in drawable coordinates |
| `shaders` | `tuple` | Accumulated shader part names from ancestor `Render`s |
| `uniforms` | `dict` | Accumulated uniform values |
| `properties` | `dict` | GL properties (`blend_func`, `color_mask`, `cull_face`) |
| `pixel_perfect` | `bint` | Whether pixel-perfect alignment is eligible |
| `has_depth` | `bint` | Whether depth testing is enabled |
| `cull_face` | `object` | `None`, `"cw"`, or `"ccw"` |

Key methods:

- `draw_one(what)` — Recursively processes a `Render` or `GL2Model`. Accumulates transforms, shaders, uniforms, and properties as it descends.
- `draw_model(model)` — Terminal step: calls `ShaderCache.get()` with the merged shader list, then calls `Program.draw(context, model, mesh)`.
- `correct_pixel_perfect()` — Snaps the model matrix to integer pixel offsets when `pixel_perfect` is eligible.

Sources: [renpy/gl2/gl2draw.pxd:106-164]()

## Uniforms and Setter Classes

### Uniform Management System

Each uniform in a compiled shader is handled by a `Setter` subclass that wraps a specific `glUniform*` call. Setters are created by `generate_uniform_setter()` [renpy/gl2/gl2uniform.pyx:500-569]() during `Program.load()`.

| Setter Class | GLSL Type | OpenGL Call |
|---|---|---|
| `FloatSetter` | `float` | `glUniform1f` |
| `Vec2Setter` | `vec2` | `glUniform2f` |
| `Vec3Setter` | `vec3` | `glUniform3f` |
| `Vec4Setter` | `vec4` | `glUniform4f` |
| `IntSetter` | `int`, `bool` | `glUniform1i` |
| `Mat4Setter` | `mat4` | `glUniformMatrix4fv` |
| `FloatArraySetter` | `float[]` | `glUniform1fv` |
| `Sampler2DSetter` | `sampler2D` | `glActiveTexture` + `glBindTexture` |

Array types (`float[]`, `vec2[]`, etc.) use `ArraySetter` subclasses that call `to_float_array()` or `to_int_array()` to flatten Python lists.

Each `Setter` holds a `Getter` that knows how to retrieve the value for that uniform from the `GL2DrawingContext` or `GL2Model`. Common getter classes include `ContextGetter` (reads from `context.uniforms`), `ModelGetter`, `ProjectionGetter`, and `TextureGetter`.

Matrix uniform getters include `ModelGetter`, `ViewGetter`, `ProjectionGetter`, `ProjectionViewGetter`, and `TransformMatrixGetter`. Suffix variants (`__inverse`, `__transpose`, `__inverse_transpose`) are generated dynamically by `generate_uniform_setter()` [renpy/gl2/gl2uniform.pyx:500-569]().

Sources: [renpy/gl2/gl2uniform.pyx:36-290](), [renpy/gl2/gl2uniform.pxd:27-56](), [renpy/gl2/gl2uniform.pyx:404-436](), [renpy/gl2/gl2uniform.pyx:500-569]()

## Software Renderer Fallback (SWDraw and Clipper)

When OpenGL is unavailable or disabled via configuration, Ren'Py falls back to the software rendering engine implemented via `SWDraw` and the software clipper (`Clipper`).

- **SWDraw**: Implements the same draw interface as `GL2Draw`, processing `Render` objects entirely on the CPU using pygame surfaces and blitting operations.
- **Clipper**: Handles arbitrary polygonal clipping and pixel-level operations in software mode to support alpha masks, cropping, and complex layer compositions without GPU acceleration.

Sources: [renpy/display/swdraw.py:649-670]()

## Drawing and Rendering

### GL2Draw Rendering Process

The `GL2Draw.draw_screen()` method orchestrates the complete rendering pipeline:

```mermaid
graph TD
    DrawScreen["draw_screen()<br/>Main rendering entry point"]
    
    LoadTextures["load_all_textures()<br/>Walk render tree, create GLTextures"]
    
    FBOSetup["change_fbo()<br/>Select target framebuffer"]
    ViewportSetup["glViewport()<br/>Set rendering viewport"]
    
    ClearOps["glClearColor(), glClear()<br/>Clear color/depth buffers"]
    
    MatrixSetup["Matrix.cscreen_projection()<br/>Setup transform matrices"]
    
    BlendSetup["glEnable(GL_BLEND)<br/>glBlendFunc() premultiplied alpha"]
    
    DrawRender["draw_render()<br/>Recursive render tree traversal"]
    
    Flip["flip()<br/>pygame.display.flip()"]
    
    Cleanup["texture_loader.cleanup()<br/>Release unused textures"]
    
    DrawScreen --> LoadTextures
    LoadTextures --> FBOSetup
    FBOSetup --> ViewportSetup
    ViewportSetup --> ClearOps
    ClearOps --> MatrixSetup
    MatrixSetup --> BlendSetup
    BlendSetup --> DrawRender
    DrawRender --> Flip
    Flip --> Cleanup
```

**Sources**: [renpy/gl2/gl2draw.pyx:989-1046](), [renpy/gl2/gl2draw.pyx:1047-1132](), [renpy/gl2/gl2draw.pyx:955-987]()

### Performance Optimizations

The rendering system includes several optimizations:

- **Texture Memory Management**: Automatic texture cleanup and size tracking
- **Shader Caching**: Persistent shader compilation cache
- **Fast Redraw**: Frame pacing for smooth animation
- **Pixel Buffer Objects**: Efficient texture uploads on supported hardware

**Sources**: [renpy/gl2/gl2draw.pyx:876-918](), [renpy/gl2/gl2texture.pyx:482-495]()

---

# Page: Text Rendering

# Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/gl2/gl2functions.py](renpy/gl2/gl2functions.py)
- [renpy/substitutions.py](renpy/substitutions.py)
- [renpy/text/emoji_trie.py](renpy/text/emoji_trie.py)
- [renpy/text/extras.py](renpy/text/extras.py)
- [renpy/text/font.py](renpy/text/font.py)
- [renpy/text/ftfont.pyx](renpy/text/ftfont.pyx)
- [renpy/text/hbfont.pyx](renpy/text/hbfont.pyx)
- [renpy/text/linebreak.pxi](renpy/text/linebreak.pxi)
- [renpy/text/text.py](renpy/text/text.py)
- [renpy/text/textsupport.pxd](renpy/text/textsupport.pxd)
- [renpy/text/textsupport.pyx](renpy/text/textsupport.pyx)
- [renpy/text/texwrap.pyx](renpy/text/texwrap.pyx)
- [scripts/generate_matrix_functions.py](scripts/generate_matrix_functions.py)
- [scripts/uguu/generate_required_functions.py](scripts/uguu/generate_required_functions.py)
- [scripts/unicode/LineBreak.txt](scripts/unicode/LineBreak.txt)
- [scripts/unicode/emoji-test.txt](scripts/unicode/emoji-test.txt)
- [scripts/unicode/generate_linebreak.py](scripts/unicode/generate_linebreak.py)
- [sphinx/source/text.rst](sphinx/source/text.rst)

</details>



This document covers Ren'Py's text rendering system, which handles the processing, layout, and display of text content. This includes font management, glyph positioning, line breaking, text styling, and integration with the OpenGL rendering backend.

The primary entry point is the `Text` displayable defined in `[renpy/text/text.py]().` It is used directly by the say statement, the screen language `text` widget, and other dialogue-related systems. For OpenGL rendering implementation details, see page 3.1.

## Text Processing Pipeline

The text rendering system follows a multi-stage pipeline that transforms raw text strings into rendered displayables. The `Layout.__init__()` method drives the full pipeline (`[renpy/text/text.py:664-985]()`).

**Text Processing Pipeline**

```mermaid
graph TB
    A["RawTextString"] --> B["substitute() + translate_string()"]
    B --> C["TranslatedAndInterpolatedString"]
    C --> D["textsupport.tokenize()"]
    D --> E["TAG / TEXT / PARAGRAPH tokens"]
    E --> F["Layout.segment()"]
    F --> G["TextSegment, str pairs per paragraph"]
    G --> H["TextSegment.glyphs() via font.get_font()"]
    H --> I["Glyph[] lists"]
    I --> J["annotate_unicode() / annotate_western()"]
    J --> K["linebreak_tex() or linebreak_greedy()"]
    K --> L["place_horizontal() + place_vertical()"]
    L --> M["Line[] list with positioned Glyphs"]
    M --> N["assign_times() for slow text"]
    N --> O["FTFont.draw() / HBFont.draw() to Surface"]
    O --> P["load_texture()"]
    P --> Q["TextMeshDisplayable.render()"]
```

Key stages:

1. **Substitution** — `[renpy.substitutions.substitute()]()` handles `[variable]` interpolation and `[renpy.translation.translate_string()]()` applies the active language (`[renpy/substitutions.py:309-364]()`).
2. **Tokenization** — `[textsupport.tokenize()]()` splits the string into `TAG`, `TEXT`, and `PARAGRAPH` tokens (`[renpy/text/textsupport.pyx:115-203]()`).
3. **Segmentation** — `[Layout.segment()]()` converts token sequences into `(TextSegment, str)` pairs, applying style changes from tags.
4. **Glyph generation** — Each `[TextSegment.glyphs()]()` calls `[font.get_font()]()` then the font's `.glyphs()` method to produce `Glyph` objects.
5. **Line breaking** — Glyphs are annotated for break opportunities and split by the greedy or Knuth-Plass algorithm.
6. **Placement** — `[place_horizontal()]()` and `[place_vertical()]()` assign final `x`/`y` coordinates; `[assign_times()]()` stamps slow-text display times.
7. **Rendering** — Font backends draw glyphs onto a `pygame.Surface`, which is uploaded as a texture via `load_texture()`. Shader-enabled text uses `[TextMeshDisplayable]()`.

Sources: `[renpy/text/text.py:664-985]()`, `[renpy/text/textsupport.pyx:115-203]()`, `[renpy/substitutions.py:309-364]()`

## Core Text System Components

**Module and Class Relationships**

```mermaid
graph TB
    subgraph "renpy/text/text.py"
        Text["Text"] --> Layout["Layout"]
        Layout --> TextSegment["TextSegment"]
        Layout --> SpaceSegment["SpaceSegment"]
        Layout --> DisplayableSegment["DisplayableSegment"]
        Layout --> FlagSegment["FlagSegment"]
        Layout --> DrawInfo["DrawInfo"]
        Layout --> Blit["Blit"]
        TextMeshDisplayable["TextMeshDisplayable"]
    end

    subgraph "renpy/text/textsupport.pyx"
        Glyph["Glyph"]
        Line["Line"]
    end

    subgraph "renpy/text/font.py"
        GetFont["get_font()"]
        FontGroup["FontGroup"]
        ImageFont["ImageFont"]
        SFont["SFont"]
        BMFont["BMFont"]
        MudgeFont["MudgeFont"]
    end

    subgraph "renpy/text/ftfont.pyx"
        FTFace["FTFace"]
        FTFont["FTFont"]
    end

    subgraph "renpy/text/hbfont.pyx"
        HBFace["HBFace"]
        HBFont["HBFont"]
    end

    TextSegment --> GetFont
    GetFont --> FTFont
    GetFont --> HBFont
    GetFont --> ImageFont
    FTFont --> Glyph
    HBFont --> Glyph
    ImageFont --> Glyph
    Layout --> Line
    Layout --> TextMeshDisplayable
```

Sources: `[renpy/text/text.py:241-661]()`, `[renpy/text/font.py:73-416]`, `[renpy/text/textsupport.pxd:39-133]()`

### Segment Types

Each segment type is responsible for generating `Glyph` objects and drawing to a `pygame.Surface`. The `[Layout.segment()]()` method produces a list of `(segment, glyph_list)` pairs (`[renpy/text/text.py:241-661]()`).

| Class | File | Purpose |
|---|---|---|
| `TextSegment` | `[renpy/text/text.py]()` | A run of text with uniform style properties (font, color, size, etc.). Core segment type. |
| `SpaceSegment` | `[renpy/text/text.py]()` | Explicit horizontal or vertical whitespace from `{space}` and `{vspace}` tags. |
| `DisplayableSegment` | `[renpy/text/text.py]()` | Inline displayable embedded in text via `{image=...}` or similar tags. |
| `FlagSegment` | `[renpy/text/text.py]()` | Zero-width marker used to delimit `{_start}` and `{_end}` segments for slow text control. |

`[TextSegment.take_style()]()` reads style properties from the style system into the segment. `[TextSegment.subsegment()]()` handles `FontGroup` objects by splitting the segment across multiple fonts (`[renpy/text/text.py:241-661]()`).

Sources: `[renpy/text/text.py:241-661]()`

## Font Management Architecture

The font system supports multiple font backends and implements comprehensive caching. The main entry point is `[font.get_font()]()` in `[renpy/text/font.py]()`.

**Font Loading and Caching**

```mermaid
graph TB
    subgraph "renpy/text/font.py"
        GF["get_font()"] --> FC["font_cache"]
        GF --> IF["image_fonts"]
        GF --> LF["load_face()"]
        LF --> FaC["face_cache"]
        FaC --> FTFace["FTFace"]
        FaC --> HBFace["HBFace"]
        FTFace --> FTFont["FTFont"]
        HBFace --> HBFont["HBFont"]
        IF --> SFont["SFont"]
        IF --> BMFont["BMFont"]
        IF --> MudgeFont["MudgeFont"]
        FG["FontGroup.segment()"] --> GF
    end
```

`[get_font()]()` accepts `shaper` as a parameter; when it is `"harfbuzz"`, an `HBFace`/`HBFont` pair is used instead of `FTFace`/`FTFont`. The `font_cache` is keyed on the full set of parameters (filename, size, bold, italic, outline, antialias, vertical, hinting, oversample, shaper, instance, axis, features) (`[renpy/text/font.py:448-771]()`).

### Image-Based Fonts

Image fonts are registered via `register_sfont()`, `register_mudgefont()`, or `register_bmfont()` and stored in the `image_fonts` dict keyed by `(name, size, bold, italics)`. All three inherit from `ImageFont` which implements a uniform `glyphs()` / `draw()` / `bounds()` interface (`[renpy/text/font.py:73-165]()`).

| Class | Format | Registration Function |
|---|---|---|
| `SFont` | Sprite-strip PNG with color-key separators | `register_sfont()` |
| `MudgeFont` | PNG + MudgeFont XML descriptor | `register_mudgefont()` |
| `BMFont` | AngelCode BMFont `.fnt` + page images | `register_bmfont()` |

`ScaledImageFont` wraps any `ImageFont` and scales all metrics and character surfaces by a given factor (`[renpy/text/font.py]()`).

### Font Groups

`FontGroup` (in `[renpy/text/font.py]()`) allows combining multiple font files by Unicode range. `[FontGroup.segment()]()` splits a string into `(font_filename, substring)` pairs. `[TextSegment.subsegment()]()` uses this to produce child `TextSegment` objects with individual font filenames (`[renpy/text/font.py:448-771]()`).

Sources: `[renpy/text/font.py:448-771]()`, `[renpy/text/ftfont.pyx:171-394]()`, `[renpy/text/hbfont.pyx:393-499]()`

## Glyph Layout and Positioning System

### The `Glyph` Object

`Glyph` is a Cython class defined in `[renpy/text/textsupport.pxd]()`. It is the central data structure passed between the font backends, layout functions, and rendering code (`[renpy/text/textsupport.pxd:39-112]()`).

| Field | Type | Description |
|---|---|---|
| `x`, `y` | `int` | Final placed position on the render surface |
| `character` | `unsigned int` | Unicode codepoint |
| `variation` | `unsigned int` | Unicode variation selector (0 if none) |
| `ascent`, `descent`, `line_spacing` | `int` | Font vertical metrics |
| `width` | `float` | Visual width of the glyph |
| `advance` | `float` | Horizontal advance to next glyph |
| `split` | `split_t` | Line-breaking state: `SPLIT_NONE`, `SPLIT_BEFORE`, `SPLIT_INSTEAD`, `SPLIT_IGNORE` |
| `ruby` | `ruby_t` | Ruby annotation: `RUBY_NONE`, `RUBY_BOTTOM`, `RUBY_TOP`, `RUBY_ALT` |
| `time` | `float` | Slow-text display timestamp in seconds |
| `hyperlink` | `short` | Hyperlink ID (0 if none) |
| `shader` | `object` | `TextShader` instance assigned to this glyph, or `None` |
| `index` | `int` | Sequential display order index |

Sources: `[renpy/text/textsupport.pxd:39-112]()`, `[renpy/text/textsupport.pyx:36-55]()`

### Layout Algorithms

The layout engine converts text into positioned glyphs through several algorithmic stages:

| Component | Location | Purpose |
|---|---|---|
| `annotate_western()` | `[renpy/text/textsupport.pyx]()` | Marks break opportunities for space-delimited text |
| `annotate_unicode()` | `[renpy/text/textsupport.pyx]()` | UAX #14 Unicode line breaking; supports CJK levels `loose/normal/strict` |
| `annotate_anywhere()` | `[renpy/text/textsupport.pyx]()` | Allows breaks at every character |
| `linebreak_greedy()` | `[renpy/text/textsupport.pyx]()` | Simple greedy line splitter; fast, suitable for NVL mode |
| `linebreak_tex()` | `[renpy/text/texwrap.pyx]()` | Knuth-Plass optimal line breaking via `WordWrapper` |
| `linebreak_nobreak()` | `[renpy/text/textsupport.pyx]()` | Suppresses all line breaks |
| `place_horizontal()` | `[renpy/text/textsupport.pyx]()` | Assigns `glyph.x`; handles first/rest indents |
| `place_vertical()` | `[renpy/text/textsupport.pyx]()` | Assigns `glyph.y`; handles line spacing, leading, ruby leading |
| `align_and_justify()` | `[renpy/text/textsupport.pyx]()` | Applies `text_align` and `justify` adjustments to final lines |
| `place_ruby()` | `[renpy/text/textsupport.pyx]()` | Positions ruby-annotated glyphs above their base glyphs |

**Line Breaking and Placement Flow**

```mermaid
graph LR
    subgraph "Annotation"
        G["Glyph[]"] --> AW["annotate_western()"]
        G --> AU["annotate_unicode()"]
        G --> AA["annotate_anywhere()"]
    end

    subgraph "Breaking"
        AW --> LT["linebreak_tex()"]
        AU --> LT
        AU --> LG["linebreak_greedy()"]
        AA --> LG
    end

    subgraph "Placement"
        LT --> PH["place_horizontal()"]
        LG --> PH
        PH --> PV["place_vertical()"]
        PV --> AJ["align_and_justify()"]
    end

    subgraph "Output"
        AJ --> L["Line[]"]
        L --> AT["assign_times()"]
    end
```

The `language` style property controls which annotation function is used. The `layout` style property selects between `tex` (Knuth-Plass), `greedy`, `subtitle`, and `nobreak` algorithms (`[renpy/text/text.py:856-886]()`).

Sources: `[renpy/text/textsupport.pyx:293-796]()`, `[renpy/text/texwrap.pyx:50-243]`, `[renpy/text/text.py:856-886]()`

### Slow Text and Time Assignment

`[textsupport.assign_times()]` iterates over the glyph list for each segment and stamps each `Glyph.time` with a floating-point timestamp in seconds. The timestamp is computed from `cps` (characters per second) accumulated over segments (`[renpy/text/textsupport.pyx:836-950]()`).

The `Layout` constructor tracks:
- `start_segment` / `end_segment` — marked by `{_start}` and `{_end}` tags; glyphs before start are assigned `time = -3600` (always visible) and glyphs after end are assigned `time = current_gt` (never visible during normal typeout).
- `max_time` — the timestamp of the last glyph, used by the `Text` displayable to schedule redraws (`[renpy/text/text.py:888-905]()`).

`[TextSegment.assign_times()]()` delegates to `[textsupport.assign_times()]()`, while `[SpaceSegment.assign_times()]()` and `[DisplayableSegment.assign_times()]()` apply a one-character delay if `cps != 0` (`[renpy/text/text.py:1115-1124]()`).

Sources: `[renpy/text/text.py:888-905]()`, `[renpy/text/textsupport.pyx:836-950]()`, `[renpy/text/text.py:1115-1124]()`

## Text Features and Styling

### Text Tags

Text tags are processed by `[textsupport.tokenize()]()` into `TAG` tokens and then interpreted during `[Layout.segment()]()`. The `text_tags` dict in `[renpy/text/extras.py]()` registers all built-in tags and whether they require a closing tag (`[renpy/text/extras.py:35-66]()`).

**Built-in tags by category:**

| Category | Tags |
|---|---|
| Inline style | `b`, `i`, `u`, `s`, `plain`, `color`, `outlinecolor`, `size`, `font`, `k`, `alpha` |
| Layout | `space`, `vspace` |
| Inline content | `image` |
| Hyperlink | `a` |
| Ruby | `rt`, `rb`, `art` |
| Slow text control | `cps`, `fast`, `done`, `nw`, `w`, `p` |
| Accessibility | `alt`, `noalt` |
| Advanced typography | `shader`, `feature`, `instance`, `axis` |
| Style reference | `{=stylename}` (empty tag name, style property override) |

Custom tags are registered via `renpy.config.custom_text_tags` (paired tags) and `renpy.config.self_closing_custom_text_tags`. `[Text.apply_custom_tags()]()` processes them before segmentation (`[sphinx/source/text.rst:193-532]()`).

Sources: `[renpy/text/extras.py:35-66]()`, `[sphinx/source/text.rst:193-532]()`

### Variable Interpolation

`[renpy.substitutions.substitute()]()` is called before tokenization. It invokes `translate_string()` for the active language, then `interpolate()` to expand `[expression]` patterns. Conversion flags (`!q`, `!t`, `!u`, `!l`, `!c`, `!f`, `!i`) are handled by `convert()` (`[renpy/substitutions.py:309-364]()`).

Sources: `[renpy/substitutions.py:309-364]()`, `[renpy/substitutions.py:264-306]()`

### Ruby Text

Ruby text (furigana) is supported via `{rt}`, `{rb}`, and `{art}` tags, or with lenticular bracket syntax (`【base｜ruby】`) processed by `[textsupport.lenticular_bracket_ruby()]()`. Glyphs in ruby runs are annotated with `ruby_t` values (`RUBY_TOP`, `RUBY_BOTTOM`, `RUBY_ALT`) by `mark_ruby_top()`, `mark_ruby_bottom()`, and `mark_altruby_top()` in `textsupport`. Final positions are assigned by `[textsupport.place_ruby()]()` (`[renpy/text/textsupport.pyx:206-290]()`).

Sources: `[renpy/text/textsupport.pyx:206-290]()`, `[renpy/text/text.py:393-403]()`, `[renpy/text/text.py:987-995]()`

### Advanced Typography

**Text Feature and Shaping Flow**

```mermaid
graph TB
    subgraph "HarfBuzz path"
        S1["TextSegment.glyphs()"] --> HBF["HBFont.glyphs()"]
        HBF --> HBS["hb_shape()"]
        HBS --> HBG["Glyph[]"]
        HBF --> VF["Variable font coords"]
        HBS --> OT["OpenType features"]
    end

    subgraph "FreeType path"
        S2["TextSegment.glyphs()"] --> FTF["FTFont.glyphs()"]
        FTF --> FTK["FT_Get_Kerning"]
        FTF --> FTG["Glyph[]"]
    end

    subgraph "Text Shader path"
        SG["Glyph.shader"] --> TS["get_textshader_set()"]
        TS --> CMD["create_mesh_displayable()"]
        CMD --> TMD["TextMeshDisplayable"]
    end
```

- **HarfBuzz** (`[renpy/text/hbfont.pyx]()`) — activated by the `shaper` style property. Provides full OpenType shaping, ligatures, kerning, and variable font axis support. `HBFace` caches variation metadata including named instances and axes (`[renpy/text/hbfont.pyx:502-831]()`).
- **FreeType** (`[renpy/text/ftfont.pyx]()`) — default shaper. Handles bold embolden via `FT_Bitmap_Embolden`, italic via shear matrix, and outlines via `FT_Stroker` (`[renpy/text/ftfont.pyx:233-544]()`).
- **Text shaders** — assigned per-glyph via the `{shader}` tag or `config.default_textshader`. `[textsupport.get_textshader_set()]()` collects active shaders; `[Layout.create_mesh_displayable()]()` produces a `TextMeshDisplayable` per shader (`[renpy/text/text.py:997-1103]()`).

Sources: `[renpy/text/hbfont.pyx:502-831]()`, `[renpy/text/ftfont.pyx:233-544]()`, `[renpy/text/text.py:997-1103]()`

## Integration with Rendering Backend

The text system produces output compatible with Ren'Py's OpenGL rendering pipeline (`[renpy/text/text.py:74-139]()`):

```mermaid
graph TB
    subgraph "Text Output Generation"
        Layout["Layout"] --> Textures["Font Textures"]
        Layout --> Meshes["GL2 Meshes"]
        Layout --> Shaders["Text Shaders"]
    end
    
    subgraph "TextMeshDisplayable"
        TMD["TextMeshDisplayable"] --> Render["render()"]
        Render --> RenderObject["Render"]
        RenderObject --> AddShader["add_shader()"]
        RenderObject --> AddUniform["add_uniform()"]
        RenderObject --> BlitTexture["blit textures"]
    end
    
    subgraph "GL2 Integration"
        RenderObject --> GL2Draw["GL2 Drawing"]
        Meshes --> GL2Mesh["GL2 Mesh Objects"]
        Textures --> GL2Texture["GL2 Texture Objects"]
        Shaders --> GL2Shader["GL2 Shader Objects"]
    end
```

**Rendering Integration**

The layout system generates textures containing rendered glyphs and meshes defining their positions, which are passed to the GL2 rendering system through `TextMeshDisplayable` objects (`[renpy/text/text.py:1027-1092]()`).

Sources: `[renpy/text/text.py:74-139]()`, `[renpy/text/text.py:1027-1092]()`

## Text Rendering Performance Optimization

The system implements several performance optimizations:

| Optimization | Implementation | Purpose |
|--------------|----------------|---------|
| Font Caching | `font_cache`, `face_cache` | Avoid repeated font loading (`[renpy/text/font.py:694-708]()`) |
| Glyph Caching | `glyph_cache` in FTFont | Cache rendered glyph bitmaps (`[renpy/text/ftfont.pyx:396-544]()`) |
| Layout Splitting | `splits_from` parameter | Reuse layout calculations (`[renpy/text/text.py:676-679]()`) |
| Texture Pooling | Texture reuse in Layout | Minimize texture allocations |
| Mesh Optimization | Crop and remap in render() | Efficient GPU data |

The caching system operates at multiple levels, from high-level font objects down to individual glyph bitmaps, significantly reducing computational overhead for repeated text rendering operations.

Sources: `[renpy/text/font.py:694-708]()`, `[renpy/text/ftfont.pyx:396-544]()`, `[renpy/text/text.py:676-679]()`

---

# Page: Display Core and Render Pipeline

# Display Core and Render Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/character.py](renpy/character.py)
- [renpy/common/00compat.rpy](renpy/common/00compat.rpy)
- [renpy/compat/pickle.py](renpy/compat/pickle.py)
- [renpy/config.py](renpy/config.py)
- [renpy/display/anim.py](renpy/display/anim.py)
- [renpy/display/behavior.py](renpy/display/behavior.py)
- [renpy/display/core.py](renpy/display/core.py)
- [renpy/display/im.py](renpy/display/im.py)
- [renpy/display/image.py](renpy/display/image.py)
- [renpy/display/layout.py](renpy/display/layout.py)
- [renpy/display/module.py](renpy/display/module.py)
- [renpy/display/pgrender.py](renpy/display/pgrender.py)
- [renpy/display/presplash.py](renpy/display/presplash.py)
- [renpy/display/render.pxd](renpy/display/render.pxd)
- [renpy/display/render.pyx](renpy/display/render.pyx)
- [renpy/display/scale.py](renpy/display/scale.py)
- [renpy/display/scenelists.py](renpy/display/scenelists.py)
- [renpy/display/swdraw.py](renpy/display/swdraw.py)
- [renpy/display/transition.py](renpy/display/transition.py)
- [renpy/display/viewport.py](renpy/display/viewport.py)
- [renpy/loader.py](renpy/loader.py)
- [sphinx/source/changelog.rst](sphinx/source/changelog.rst)
- [sphinx/source/config.rst](sphinx/source/config.rst)
- [sphinx/source/incompatible.rst](sphinx/source/incompatible.rst)

</details>



## Purpose and Scope

This page covers the central display coordination layer of Ren'Py: the `Interface` class and its interaction loop, the layer/scene list system, the `Displayable` base type, the `Render` object and its caching model, and the abstract `Renderer` interface that connects to the GPU backend.

For the GPU-specific rendering implementation (shaders, meshes, textures), see [OpenGL Rendering Pipeline](#3.1). For text layout, see [Text Rendering](#3.2). For the displayable library (images, layouts, transitions), see [Image Composition and Displayables](#3.4).

---

## System Components

**Component → Code Entity Map**

```mermaid
graph TD
    IF["Interface\nrenpy/display/core.py"]
    SL["SceneLists\nrenpy/display/scenelists.py"]
    RL["Render\nrenpy/display/render.pyx"]
    DP["Displayable\nrenpy/display/displayable.py"]
    RD["Renderer (abstract)\nrenpy/display/core.py"]
    GL["GL2Draw\nrenpy/gl2/gl2draw.py"]
    SW["SWDraw\nrenpy/display/swdraw.py"]

    IF -->|"owns"| SL
    IF -->|"drives"| RD
    IF -->|"calls render()"| RL
    SL -->|"stores entries of"| DP
    DP -->|"produces"| RL
    RD -->|"implemented by"| GL
    RD -->|"implemented by"| SW
    RL -->|"passed to"| RD
```

Sources: [renpy/display/core.py:274-490](), [renpy/display/render.pyx:1-100](), [renpy/__init__.py:384-500]()

---

## The `Interface` Class

`Interface` ([renpy/display/core.py:495-]()) is the singleton that owns the entire display subsystem. It is instantiated once and stored as both `renpy.game.interface` and `renpy.display.interface`.

### Key State Fields

| Field | Type | Purpose |
|---|---|---|
| `old_scene` | `dict[layer, Render]` | Last rendered scene per layer |
| `transition` | `dict[layer, transition]` | Pending transition per layer |
| `ongoing_transition` | `dict[layer, transition]` | Active (uninstantiated) transitions |
| `instantiated_transition` | `dict[layer, transition]` | Transitions called with old/new displayables |
| `transition_time` | `dict[layer, float]` | Start time of each active transition |
| `transition_from` | `dict[layer, Render]` | What each transition is animating from |
| `layer_properties` | `dict[layer, dict]` | Positioning/clipping for each layer |
| `frame_time` | `float` | Timestamp of current frame start |
| `frame_duration` | `float` | Duration of last frame (seconds) |
| `force_redraw` | `bool` | Force redraw on next loop pass |
| `restart_interaction` | `bool` | Restart the current interaction |

### Startup Sequence

`Interface.__init__()` initializes data structures and registers itself. `Interface.start()` ([renpy/display/core.py:885-]()) then:

1. Kills the presplash
2. Initializes audio (`renpy.audio.audio.init()`)
3. Initializes pygame display/mouse
4. Calls `renpy.display.render.render_ready()` to initialize the render cache
5. Calls `Interface.set_mode()` to create the renderer

Sources: [renpy/display/core.py:546-795](), [renpy/display/core.py:885-980]()

---

## The Interaction Loop

`Interface.interact()` is the top-level entry point called by the script execution layer for every user-facing pause. It drives `Interface.interact_core()`, which runs the per-frame loop.

**Interaction Loop Flow**

```mermaid
flowchart TD
    A["Interface.interact()"] --> B["Setup overlays\nconfig.overlay_functions"]
    B --> C["Interface.interact_core()"]
    C --> D{"needs_redraw?"}
    D -->|yes| E["render() displayable tree"]
    E --> F["Renderer.draw_screen(surftree)"]
    F --> G["Renderer.flip / present"]
    D -->|no| H{"can_block?"}
    H -->|yes| I["pygame.event.wait()"]
    H -->|no| J["pygame.event.poll()"]
    I --> K["Dispatch event to focused displayable"]
    J --> K
    K --> L{"EndInteraction raised?"}
    L -->|yes| M["Return value to script"]
    L -->|no| N{"restart_interaction?"}
    N -->|yes| C
    N -->|no| D
```

### Custom Pygame Events

Four custom event types are registered in `core.py`:

| Event | Registration | Purpose |
|---|---|---|
| `TIMEEVENT` | `pygame.event.register("TIMEEVENT")` | Fires when a scheduled timeout expires |
| `PERIODIC` | `pygame.event.register("PERIODIC")` | Fires every `PERIODIC_INTERVAL` (50 ms) |
| `REDRAW` | `pygame.event.register("REDRAW")` | Fires when a displayable requests a redraw |
| `EVENTNAME` | `pygame.event.register("EVENTNAME")` | Fires for logical keymap events |

[renpy/display/core.py:55-63]()

### Ending an Interaction

Two exceptions control interaction flow:

- `IgnoreEvent` ([renpy/display/core.py:210-215]()) — raised inside an `event()` method to consume an event without returning a value.
- `EndInteraction(value)` ([renpy/display/core.py:217-225]()) — raised inside a `render()` or `event()` method to immediately end the interaction and return `value` to the script.

Sources: [renpy/display/core.py:55-151](), [renpy/display/core.py:210-225]()

---

## Layer System

Layers are named groups of displayables that are composited in a fixed order. They are configured in `renpy/config.py` and managed by `SceneLists`.

### Default Layer Stack (bottom to top)

```mermaid
graph BT
    BL["bottom_layers\n(e.g. 'bottom')"]
    ML["layers\n'master', 'transient', 'screens', 'overlay'"]
    TL["top_layers\n(e.g. 'top')"]

    BL --> ML --> TL
```

### Layer Configuration Variables

| Variable | Default | Description |
|---|---|---|
| `config.layers` | `["master", "transient", "screens", "overlay"]` | Main layers, in z-order |
| `config.top_layers` | `["top"]` | Drawn above all, no transitions |
| `config.bottom_layers` | `["bottom"]` | Drawn below all, no transitions |
| `config.transient_layers` | `["transient"]` | Cleared each interaction |
| `config.overlay_layers` | `["overlay"]` | Cleared when overlays recompute |
| `config.context_clear_layers` | `["screens", "top", "bottom"]` | Cleared on context change |
| `config.sticky_layers` | `["master"]` | Tag-sticky layers |
| `config.detached_layers` | `[]` | Not auto-added to scene |
| `config.layer_clipping` | `{}` | Per-layer clip rectangles `(x, y, w, h)` |

[renpy/config.py:161-188](), [renpy/display/core.py:634-651]()

### SceneLists

`SceneLists` ([renpy/display/scenelists.py]()) belongs to the current execution `Context`. Each layer holds a list of `SceneListEntry` objects, each containing:

- A `Displayable` instance
- Tag, zorder
- Show time and animation time (used for `st`/`at` passed to `render()`)

`Interface.layer_properties` maps each layer name to a style property dict controlling its position and clipping in the final composite.

Sources: [renpy/display/core.py:37-40](), [renpy/config.py:161-188]()

---

## Displayable

`Displayable` ([renpy/display/displayable.py]()) is the abstract base for everything that can be shown on screen. All visual elements — images, text, buttons, transforms, transitions — subclass it.

### Core Methods

| Method | Signature | Description |
|---|---|---|
| `render` | `(width, height, st, at) → Render` | Produce a `Render` for this displayable |
| `event` | `(ev, x, y, st) → value \| None` | Handle a pygame event; return value ends interaction |
| `visit` | `() → list[Displayable]` | Return child displayables (for prediction/GC) |
| `get_placement` | `() → tuple` | Return `(xpos, ypos, xanchor, yanchor, xoffset, yoffset, subpixel)` |

The `st` ("show time") and `at` ("animation time") parameters are floating-point seconds measured from when the displayable was first shown. Animation timers are tracked per-`SceneListEntry`.

Sources: [renpy/display/displayable.py:1-100]()

---

## The Render Object

`Render` ([renpy/display/render.pyx]()) is the output of `Displayable.render()`. It is a tree node that combines a size declaration with a list of positioned child renders.

### Structure

```mermaid
classDiagram
    class Render {
        +int width
        +int height
        +list children
        +list depends_on_list
        +object layer_name
        +object forward
        +object reverse
        +list focuses
        +blit(surf, pos, focus, main)
        +subsurface(rect, focus)
        +add_focus(d, arg, x, y, w, h)
        +get_size()
    }
```

[renpy/display/render.pxd:1-100]()

### Key Operations

| Method | Description |
|---|---|
| `blit(surf, (x, y), focus=True, main=True)` | Attach a child `Render` at position `(x, y)` |
| `subsurface(rect, focus=False)` | Return a new `Render` clipped to `rect` |
| `add_focus(d, arg, x, y, w, h, mx, my, mask)` | Register a focusable region pointing to displayable `d` |
| `get_size()` | Return `(width, height)` |

`children` is a list of `(child_render, xoffset, yoffset)` tuples. The renderer traverses this tree recursively to produce the final image.

`forward` and `reverse` are transformation matrices applied when this render is drawn, used by `Transform` displayables for rotation, scale, etc.

`depends_on_list` tracks which other renders this one depends on. It is used by the garbage collector (`mark_sweep`) to determine render liveness.

Sources: [renpy/display/render.pyx:1-100](), [renpy/display/render.pxd:1-100]()

---

## Render Caching

Ren'Py caches `Render` objects so that unchanged displayables are not re-rendered every frame.

**Render cache and invalidation flow**

```mermaid
flowchart LR
    A["render(d, w, h, st, at)"] --> B{"render_cache\nlookup\n(id(d), w, h, st, at)"}
    B -->|"hit"| C["return cached Render"]
    B -->|"miss"| D["d.render(w, h, st, at)"]
    D --> E["store in render_cache"]
    E --> C

    F["invalidate(d)"] --> G["remove all entries\nwith id(d) from\nrender_cache"]
    H["mark_sweep()"] --> I["GC unreachable\nRender objects"]
```

### Cache Key

```
(id(displayable), width, height, st, at)
```

The `id()` of the displayable object is used (not a content hash), so two equal-but-distinct displayable instances get separate cache entries.

### Invalidation

- `renpy.display.render.invalidate(d)` ([renpy/display/render.pyx:100-150]()) removes all cache entries whose key contains `id(d)`. Called automatically when a displayable's visual state changes (e.g., `Container.add()`, `Container._clear()`).
- `renpy.display.render.mark_sweep()` is called during module reload and memory cleanup to garbage-collect `Render` objects that are no longer part of the visible tree.

`screen_render` holds a reference to the most recently drawn root render, keeping the tree alive between frames.

Sources: [renpy/display/render.pyx:45-121](), [renpy/display/layout.py:212-218]()

---

## Redraw Scheduling

Displayables request future redraws through two functions in `renpy.display.render`:

| Function | Signature | Behavior |
|---|---|---|
| `redraw(d, delay)` | `(Displayable, float)` | Posts a `REDRAW` event after `delay` seconds. `delay=0` redraws on the next frame. |
| `invalidate(d)` | `(Displayable,)` | Removes cached renders for `d` and forces a redraw on the next pass. |

`redraw()` is used by animated displayables (e.g., `ATLTransformBase`, `Movie`) to schedule the next animation frame. The event loop in `interact_core()` handles the `REDRAW` event by setting `needs_redraw = True`.

Sources: [renpy/display/render.pyx:50-52]()

---

## The Renderer Interface

`Renderer` ([renpy/display/core.py:274-490]()) is an abstract base class documenting the interface that both `GL2Draw` and `SWDraw` must implement.

**Renderer contract → concrete implementations**

```mermaid
graph LR
    R["Renderer\nrenpy/display/core.py"] -->|"GL"| GL["GL2Draw\nrenpy/gl2/gl2draw.py"]
    R -->|"software fallback"| SW["SWDraw\nrenpy/display/swdraw.py"]
    IF["Interface"] -->|"renpy.display.draw"| R
```

### Required Methods

| Method | Description |
|---|---|
| `init(virtual_size)` | Create window and renderer context |
| `quit()` | Tear down renderer |
| `update(force=False)` | Handle resize/fullscreen changes |
| `draw_screen(surftree, flip=True)` | Draw root `Render` to the display |
| `render_to_texture(what, alpha)` | Convert a `Render` tree to a GPU texture |
| `screenshot(surftree)` | Return a `pygame.Surface` screenshot |
| `load_texture(surf, transient=False)` | Upload a surface to GPU memory |
| `kill_textures()` | Free all GPU textures |
| `translate_point(x, y)` | Physical → virtual coordinate transform |
| `untranslate_point(x, y)` | Virtual → physical coordinate transform |
| `is_pixel_opaque(what, x, y)` | Check if a pixel in a Render tree is non-transparent |
| `should_redraw(needs_redraw, first_pass, can_block)` | Decide whether to redraw this frame |

The active renderer is available at runtime as `renpy.display.draw`.

`RendererInfo` ([renpy/display/core.py:263-272]()) is a `TypedDict` returned by `Renderer.info`, containing fields like `renderer` (name string), `resizable`, `additive`, `models`, and optional GPU metadata (`gpu_vendor`, `gpu_name`, `gpu_driver_version`).

Sources: [renpy/display/core.py:263-490]()

---

## Frame Timing

The engine exposes a warped time base to support the `RENPY_TIMEWARP` environment variable.

| Function | Location | Returns |
|---|---|---|
| `get_time()` | `renpy/display/core.py:181-182` | Warped wall-clock time (seconds) |
| `init_time()` | `renpy/display/core.py:169-178` | Resets `time_base` and `time_mult` |

`Interface.frame_time` is set at the start of each draw operation. `Interface.frame_duration` is the duration of the previous frame (initialized to `1/60` seconds). Both are used by ATL and other animated displayables to compute smooth animation.

`Interface.maximum_framerate_time` holds the wall-clock time until which the engine runs at its maximum framerate (`config.framerate`, default 100 fps). This is extended whenever user input occurs or a transition begins, ensuring smooth animation at critical moments.

`PERIODIC_INTERVAL = 50` ms — the `PERIODIC` event fires at approximately 20 Hz and is used by `config.periodic_callbacks` and audio systems.

Sources: [renpy/display/core.py:154-183](), [renpy/display/core.py:546-560]()

---

## Summary: Full Render Pipeline

```mermaid
sequenceDiagram
    participant Script as "Script Execution"
    participant IF as "Interface\n(core.py)"
    participant SL as "SceneLists\n(scenelists.py)"
    participant RF as "render()\n(render.pyx)"
    participant DP as "Displayable\n(displayable.py)"
    participant RC as "render_cache\n(render.pyx)"
    participant DR as "Renderer\n(gl2draw.py)"

    Script->>IF: interact()
    IF->>SL: get scene for each layer
    IF->>RF: render(root, w, h, st, at)
    RF->>RC: lookup (id(d), w, h, st, at)
    alt cache miss
        RC-->>RF: not found
        RF->>DP: d.render(w, h, st, at)
        DP->>RF: render(child, ...)
        DP-->>RF: Render (with blit children)
        RF->>RC: store result
    end
    RC-->>RF: Render
    RF-->>IF: surftree (root Render)
    IF->>DR: draw_screen(surftree)
    DR-->>IF: frame presented
```

Sources: [renpy/display/core.py:495-980](), [renpy/display/render.pyx:1-200](), [renpy/display/render.pxd:1-100]()

---

# Page: Image Composition and Displayables

# Image Composition and Displayables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/000window.rpy](renpy/common/000window.rpy)
- [renpy/common/00layeredimage_ren.py](renpy/common/00layeredimage_ren.py)
- [renpy/common/00placeholder.rpy](renpy/common/00placeholder.rpy)
- [renpy/display/im.py](renpy/display/im.py)
- [renpy/display/image.py](renpy/display/image.py)
- [renpy/display/module.py](renpy/display/module.py)
- [renpy/display/particle.py](renpy/display/particle.py)
- [renpy/display/pgrender.py](renpy/display/pgrender.py)
- [renpy/display/render.pxd](renpy/display/render.pxd)
- [renpy/display/render.pyx](renpy/display/render.pyx)
- [renpy/display/scale.py](renpy/display/scale.py)
- [renpy/display/swdraw.py](renpy/display/swdraw.py)
- [renpy/display/viewport.py](renpy/display/viewport.py)
- [renpy/loader.py](renpy/loader.py)
- [sphinx/source/cds.rst](sphinx/source/cds.rst)
- [sphinx/source/dialogue.rst](sphinx/source/dialogue.rst)
- [sphinx/source/language_basics.rst](sphinx/source/language_basics.rst)
- [sphinx/source/layeredimage.rst](sphinx/source/layeredimage.rst)
- [sphinx/source/menus.rst](sphinx/source/menus.rst)
- [sphinx/source/persistent.rst](sphinx/source/persistent.rst)
- [sphinx/source/python.rst](sphinx/source/python.rst)
- [sphinx/source/save_load_rollback.rst](sphinx/source/save_load_rollback.rst)
- [sphinx/source/screen_python.rst](sphinx/source/screen_python.rst)
- [sphinx/source/statement_equivalents.rst](sphinx/source/statement_equivalents.rst)
- [sphinx/source/style.rst](sphinx/source/style.rst)
- [sphinx/source/voice.rst](sphinx/source/voice.rst)

</details>



This page covers four closely related subsystems:
1. The **image cache** (`im.Cache`, `CacheEntry`, `ImageBase`) — decoding, parallel loading, storing, and evicting image data.
2. **Core displayable types** from `renpy/display/layout.py` and `renpy/display/imagelike.py` — the building blocks for compositing visual scenes.
3. The **LayeredImage system** (`layeredimage` statement, `Attribute`, `Condition`, `Always`, `LayeredImageProxy`, `format_function`, `When` parsing) — high-level sprite composition from layered parts.
4. **Particle systems and sprite managers** (`renpy/display/particle.py`) — high-performance sprite and particle animation handling via `SpriteManager`.

---

## Image Cache

### `CacheEntry` and `Cache`

The image cache is defined in `renpy/display/im.py`. The global singleton is managed by `renpy.display.im`.

`CacheEntry` [renpy/display/im.py:44-73]() holds one cached result:

| Field | Type | Description |
|-------|------|-------------|
| `what` | `ImageBase` | The cache key — the manipulator object that produced this entry |
| `surf` | `Surface \| None` | Decoded `pygame.Surface` (may be discarded after texturing) |
| `width`, `height` | `int` | Pixel dimensions of `surf` |
| `texture` | `Any \| None` | GPU texture handle set by the renderer |
| `bounds` | `tuple[int, int, int, int]` | Visible rectangle within the surface |
| `time` | `int` | Last-accessed tick; used for LRU eviction |

`size()` [renpy/display/im.py:67-74]() estimates memory in pixels, multiplied by a factor that accounts for mipmaps and whether raw surfaces are also kept (`config.cache_surfaces`).

`Cache` [renpy/display/im.py:77-137]() manages the full lifecycle, incorporating worker pools for parallel image decoding (`decode_pool`) [renpy/display/im.py:122-124]() and background preloading threads [renpy/display/im.py:115-119]().

#### Cache Lifecycle Sequence

```mermaid
sequenceDiagram
    participant D as "Displayable"
    participant C as "im.Cache"
    participant PT as "Preload Thread (preload_thread_main)"
    participant R as "Renderer"

    D->>C: "get(im)"
    alt "cache hit"
        C-->>D: "CacheEntry (surf or texture)"
    else "cache miss"
        C->>C: "im.load() -> pygame.Surface"
        C->>C: "Insert CacheEntry; update cache_size"
        C-->>D: "CacheEntry"
    end

    D->>C: "preload(im)"
    C->>PT: "append to preloads"
    PT->>C: "im.load() -> Surface (background thread)"
    PT->>R: "load_texture(surf)"
    C->>C: "Evict LRU entries if cache_size > cache_limit"
```

Sources: [renpy/display/im.py:44-137]()

---

### `ImageBase` and Image Manipulators

`ImageBase` is the abstract base class for all image manipulators. Concrete subclasses must implement `load()` returning a `pygame.Surface`, and be hashable and equality-comparable.

| Class | Description |
|-------|-------------|
| `im.Image` | Loads from a filename or an existing `pygame.Surface` |
| `im.Scale` | Scales to an explicit `(width, height)` |
| `im.FactorScale` | Scales by a floating-point factor |
| `im.Crop` | Crops to a rectangle `(x, y, w, h)` |
| `im.Flip` | Flips horizontally and/or vertically |
| `im.Composite` | Composites multiple `ImageBase` objects at given positions |
| `im.MatrixColor` | Applies a 5×5 color transformation matrix |

Sources: [renpy/display/im.py:1-110]()

---

## Core Displayable Types

### Layout Displayables (`renpy/display/layout.py`)

#### `Null`
An empty transparent box. Accepts `width` and `height` keyword arguments [renpy/display/layout.py:65-92]().

#### `Container`
Base class for multi-child displayables. Maintains ordered `children` lists and `offsets` computed during `render()` calls [renpy/display/layout.py:95-291]().

#### `Fixed`, `HBox`, `VBox`, and `Grid`
- **Fixed**: Overlapping layout where children position themselves via individual style properties.
- **HBox / VBox**: Stacks children horizontally or vertically with spacing and margins.
- **Grid**: Divides space into a `cols × rows` table [renpy/display/layout.py:410-500]().

Sources: [renpy/display/layout.py:65-500]()

---

### Imagelike Displayables (`renpy/display/imagelike.py`)

| Class | Description |
|-------|-------------|
| `Solid` | A solid rectangle of a given `Color`. |
| `Frame` | A 9-patch scalable displayable for UI elements and dialogue boxes. |
| `AlphaMask` | Renders `child` using the alpha channel of `mask`. |
| `AlphaBlend` | Blends `old` and `new` using a `mask` displayable alpha channel. |

Sources: [renpy/display/imagelike.py]()

---

## LayeredImage System

Defined in `renpy/display/image.py` and supported by parser logic in `renpy/common/00layeredimage_ren.py`, the LayeredImage system builds composite sprites from attributes, conditions, and layers.

### Attribute, Condition, and When Expressions

The `When` abstract base class and its subclasses parse and evaluate attribute expressions inside layered images [renpy/common/00layeredimage_ren.py:140-228]().

| Class | Description |
|-------|-------------|
| `WhenOr` | Evaluates logical OR between attribute expressions [renpy/common/00layeredimage_ren.py:159-175]() |
| `WhenAnd` | Evaluates logical AND between attribute expressions [renpy/common/00layeredimage_ren.py:177-193]() |
| `WhenNot` | Negates an underlying attribute check [renpy/common/00layeredimage_ren.py:195-210]() |
| `WhenAttribute` | Checks if a specific attribute is present in the active set [renpy/common/00layeredimage_ren.py:212-228]() |

**LayeredImage Component Class Relationships**

```mermaid
classDiagram
    class LayeredImage {
        +name: tuple
        +attributes: list
        +format_function: callable
        +attribute_function: callable
        +_choose_attributes(tag, attrs, optional)
    }
    class When {
        <<abstract>>
        +check(attributes) bool
    }
    class WhenOr {
        +left: When
        +right: When
    }
    class WhenAnd {
        +left: When
        +right: When
    }
    class WhenNot {
        +when: When
    }
    class WhenAttribute {
        +attribute: str
    }

    When <|-- WhenOr
    When <|-- WhenAnd
    When <|-- WhenNot
    When <|-- WhenAttribute
    LayeredImage --> When : "guards attributes"
```

Sources: [renpy/common/00layeredimage_ren.py:140-228](), [sphinx/source/layeredimage.rst]()

---

## Particle Systems and Sprite Managers

Particle and high-performance sprite animations are handled by `SpriteManager` in `renpy/display/particle.py`.

### Key Classes

| Class | Description |
|-------|-------------|
| `SpriteManager` | A container displayable managing a large collection of `Sprite` objects with minimal overhead [renpy/display/particle.py:182-204]() |
| `Sprite` | Represents an individual managed sprite holding coordinates, z-order, and a child displayable [renpy/display/particle.py:98-134]() |
| `SpriteCache` | Caches displayable renders per unique child object to avoid redundant layout passes [renpy/display/particle.py:69-96]() |

### Distribution Functions
The particle module provides helper distribution functions for random particle parameter generation:
- `linear` [renpy/display/particle.py:41-43]()
- `gaussian` [renpy/display/particle.py:46-51]()
- `arcsine` [renpy/display/particle.py:54-60]()

Sources: [renpy/display/particle.py:33-204]()

---

## Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `config.image_cache_size` | `None` | Cache size in virtual screens |
| `config.image_cache_size_mb` | `400` | Cache size limit in megabytes [renpy/config.py:100-101]() |
| `config.preload_threads` | `0` | Parallel decode thread count [renpy/config.py:105-106]() |
| `config.dynamic_images` | `True` | Enable runtime `DynamicImage` resolution [renpy/config.py:692-693]() |

Sources: [renpy/config.py:97-119]()

---

# Page: Video Playback

# Video Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/audio/audio.py](renpy/audio/audio.py)
- [renpy/audio/filter.pxd](renpy/audio/filter.pxd)
- [renpy/audio/filter.pyx](renpy/audio/filter.pyx)
- [renpy/audio/music.py](renpy/audio/music.py)
- [renpy/audio/renpysound.pyx](renpy/audio/renpysound.pyx)
- [renpy/audio/sound.py](renpy/audio/sound.py)
- [renpy/audio/webaudio.py](renpy/audio/webaudio.py)
- [renpy/common/_audio.js](renpy/common/_audio.js)
- [renpy/common/_audio_filter.js](renpy/common/_audio_filter.js)
- [renpy/display/video.py](renpy/display/video.py)
- [sphinx/source/movie.rst](sphinx/source/movie.rst)

</details>



This page documents Ren'Py's video playback architecture, covering the `Movie` displayable, channel lifecycle control functions (`movie_start`, `movie_stop`), texture extraction and masking (`get_movie_texture`), oversampling, group textures, keep-last-frame behavior, custom play callbacks, and fullscreen cutscenes. For image composition, see [Image Composition and Displayables](#3.4). For audio integration, see [Channel Management and Playback](#4.1).

## Overview and Video Architecture

Ren'Py uses FFmpeg (integrated via native Cython and C bindings) to decode video and audio streams. Video playback is tied closely to the audio channel system, where a dedicated audio channel (by default named `"movie"`) manages stream synchronization, timing, and decoding. 

The video subsystem coordinates state between script execution, audio channels, and the OpenGL rendering pipeline via `renpy.display.video` [renpy/display/video.py:1-255]().

```mermaid
graph TB
    subgraph "Script & Display Space"
        Script["Ren'Py Script / SL2"] -->|"Show / Cutscene"| MovieClass["Movie class"]
        MovieClass -->|"play()"| MoviePlay["Movie.play()"]
    end

    subgraph "Video Subsystem (video.py)"
        MoviePlay -->|"movie_start()"| MovieStart["renpy.display.video.movie_start()"]
        MovieStart -->|"audio.music.play()"| MusicPlay["renpy.audio.music.play()"]
        Interacting["interact()"] -->|"poll"| GetTexture["get_movie_texture()"]
    end

    subgraph "Backend & Audio Engine"
        MusicPlay -->|"RPS_play"| RenpySound["renpy.audio.renpysound"]
        RenpySound -->|"FFmpeg / ffmedia"| FFmpegDecode["FFmpeg Decoder"]
        GetTexture -->|"read_video_yuv() / read_video()"| FFmpegDecode
    end
```

Sources: [renpy/display/video.py:50-95](), [renpy/display/video.py:158-219](), [renpy/audio/music.py:36-154]()

## Movie Lifecycle Management

Video playback is controlled through global functions in `renpy.display.video` that wrap around audio channel operations.

### Starting and Stopping Movies

- `movie_stop(clear=True, only_fullscreen=False)`: Stops the currently playing movie on the `"movie"` channel [renpy/display/video.py:50-60](). If `only_fullscreen` is True, it only halts playback when the video is in fullscreen mode.
- `movie_start(filename, size=None, loops=0)`: Initiates video playback on the `"movie"` channel [renpy/display/video.py:61-84](). It configures loop counts (`-1` for infinite looping) and delegates to `renpy.audio.music.play()`.
- `movie_start_fullscreen(filename, size=None, loops=0)`: Handles oversampled filename resolution before starting fullscreen playback [renpy/display/video.py:85-95]().

### Interaction and Fullscreen Detection

During each frame interaction, `renpy.display.video.interact()` evaluates whether a movie should occupy the entire screen or be rendered inside a `Movie` displayable [renpy/display/video.py:132-156](). If the `"movie"` channel is active but no `Movie` displayable claims it during the render phase, the global `fullscreen` flag is set to `True`, triggering a fullscreen overlay.

```mermaid
graph TB
    interact["renpy.display.video.interact()"] --> check_playing{"music.get_playing('movie')?"}
    check_playing -->|No| set_false["fullscreen = False"]
    check_playing -->|Yes| check_displayable{"Active displayable_channels?"}
    
    check_displayable -->|Yes| movie_disp["fullscreen = False<br/>(Rendered via Movie displayable)"]
    check_displayable -->|No| movie_full["fullscreen = True<br/>(Fullscreen Cutscene)"]
```

Sources: [renpy/display/video.py:122-156]()

## The Movie Displayable

The `Movie` displayable allows videos to be embedded anywhere displayables are accepted—such as screen backgrounds, UI buttons, or animated sprites.

### Key Parameters of `Movie`

- `play`: The filename of the video to play, or an audio channel name if sharing an existing stream.
- `mask`: A secondary video file used as an alpha transparency mask (white = opaque, black = transparent).
- `side_mask`: When `True`, indicates that the video frame contains a side-by-side layout where the left half is the color plane and the right half is the alpha mask.
- `size`: Explicit dimensions for the displayable (defaulting to `(400, 300)`).
- `keep_last_frame`: When `True`, preserves and displays the final frame of the video after playback finishes instead of clearing or reverting.
- `play_callback`: A custom callback function invoked to control video start/stop behavior in place of the default `movie_start`.
- `group`: Allows multiple movie displayables to share textures across group members.

### Implementation and Render Flow

When `Movie.render()` executes, it requests the current video texture via `get_movie_texture()`, applies any required alpha munge operations for side masks or separate mask channels, and returns a `Render` object containing the generated OpenGL texture [sphinx/source/movie.rst:1-116]().

Sources: [sphinx/source/movie.rst:1-116](), [renpy/display/video.py:158-255]()

## Texture Acquisition and Rendering Pipeline

The core function responsible for extracting decoded frames from the audio/video backend is `get_movie_texture(channel, mask_channel=None, side_mask=False, mipmap=None)` [renpy/display/video.py:158-219]().

### Processing Steps in `get_movie_texture`

1. **Active Check**: Verifies if the channel is currently playing via `renpy.audio.music.get_playing(channel)` [renpy/display/video.py:159-160]().
2. **YUV Optimization**: On desktop platforms, if no side mask or separate mask channel is requested, Ren'Py attempts to read YUV 4:2:0 planar frames directly (`c.read_video_yuv()`) and load them via `gl2texture.load_yuv420_frame()`, bypassing RGB surface conversion [renpy/display/video.py:171-182]().
3. **Surface Read & Masking**: If RGB surfaces are used, `c.read_video()` fetches the frame. If `side_mask=True`, the surface is split horizontally into color and alpha subsurfaces. If `mask_channel` is provided, the mask surface is fetched from the secondary channel [renpy/display/video.py:183-200]().
4. **Alpha Munge**: Combines the color surface and mask surface using `renpy.display.module.alpha_munge()` [renpy/display/video.py:202-208]().
5. **Texture Upload**: Uploads the resulting surface to the GPU using `renpy.display.draw.load_texture()` and caches it in `texture[channel]` [renpy/display/video.py:209-218]().

```mermaid
graph TB
    get_texture["get_movie_texture(channel)"] --> playing{"Music playing?"}
    playing -->|No| return_none["Return None, False"]
    playing -->|Yes| emscripten_chk{"renpy.emscripten?"}
    
    emscripten_chk -->|Yes| web_path["get_movie_texture_web()"]
    emscripten_chk -->|No| yuv_chk{"Side mask / mask channel?"}
    
    yuv_chk -->|None| try_yuv["c.read_video_yuv()"]
    try_yuv -->|Success| load_yuv["gl2texture.load_yuv420_frame()"]
    try_yuv -->|None| read_rgb["c.read_video()"]
    
    yuv_chk -->|Active| read_rgb
    read_rgb --> mask_handling{"side_mask or mask_channel?"}
    
    mask_handling -->|side_mask| split_surf["Subsurface Split (Color + Mask)"]
    mask_handling -->|mask_channel| read_mask_chan["mc.read_video()"]
    mask_handling -->|None| upload_tex["draw.load_texture(surf)"]
    
    split_surf --> alpha_munge["alpha_munge()"]
    read_mask_chan --> alpha_munge
    alpha_munge --> upload_tex
```

Sources: [renpy/display/video.py:158-219]()

## Fullscreen Cutscenes

Fullscreen cutscenes are invoked via `renpy.movie_cutscene(filename, loops=0, stop_music=True)` [sphinx/source/movie.rst:57-66](). 

- **Oversampling**: Fullscreen movie helpers automatically search for oversampled asset variants matching the current display resolution scaling factors using `find_oversampled_filename()` [renpy/display/video.py:85-95]().
- **Interaction Loop**: During a cutscene, Ren'Py enters a dedicated interaction loop where clicks or keypresses can dismiss the cutscene early unless configured otherwise.
- **Audio Handling**: When `stop_music=True`, background audio tracks are paused or stopped while the cutscene channel takes precedence.

Sources: [sphinx/source/movie.rst:57-66](), [renpy/display/video.py:85-95]()

---

# Page: 3D Stage, Matrix Transforms, and Perspective

# 3D Stage, Matrix Transforms, and Perspective

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/color.py](renpy/color.py)
- [renpy/common/00matrixcolor.rpy](renpy/common/00matrixcolor.rpy)
- [renpy/common/00matrixtransform.rpy](renpy/common/00matrixtransform.rpy)
- [renpy/common/00mousedisplayable.rpy](renpy/common/00mousedisplayable.rpy)
- [renpy/display/matrix.pxd](renpy/display/matrix.pxd)
- [renpy/display/matrix.pyx](renpy/display/matrix.pyx)
- [renpy/display/matrix_functions.pxi](renpy/display/matrix_functions.pxi)
- [sphinx/source/3dstage.rst](sphinx/source/3dstage.rst)
- [sphinx/source/credits.rst](sphinx/source/credits.rst)
- [sphinx/source/matrixcolor.rst](sphinx/source/matrixcolor.rst)
- [sphinx/source/sponsors.html](sphinx/source/sponsors.html)
- [testcases/game/tests/test_transforms.rpy](testcases/game/tests/test_transforms.rpy)

</details>



## Purpose and Scope

This page documents Ren'Py's 3D Stage system, which enables perspective projection and 3D positioning on layers, the `matrixtransform` property with its `TransformMatrix` subclasses, and the `matrixcolor` property with its `ColorMatrix` subclasses. It covers the underlying low-level `Matrix` implementation in Cython (`renpy/display/matrix.pyx` [renpy/display/matrix.pyx:1-190]()), Python matrix wrappers (`renpy/common/00matrixtransform.rpy` [renpy/common/00matrixtransform.rpy:25-81](), `renpy/common/00matrixcolor.rpy` [renpy/common/00matrixcolor.rpy:24-142]()), and the rendering pipeline integration.

---

## Coordinate System and Camera Perspective

### Coordinate System

The 3D Stage extends Ren'Py's 2D coordinate system by introducing a Z axis facing toward the viewer [sphinx/source/3dstage.rst:25-30]():
- **X axis**: Increases to the right.
- **Y axis**: Increases downward.
- **Z axis**: Increases toward the viewer (positive values bring displayables closer and make them larger; negative values push them away and make them smaller).

Rotation conventions follow the right-hand rule [sphinx/source/3dstage.rst:34-38]():
- Rotating around **Z**: X moves toward Y.
- Rotating around **X**: Y moves toward Z.
- Rotating around **Y**: Z moves toward X.

Sources: [sphinx/source/3dstage.rst:1-42]()

### Camera and Perspective Configuration

The initial placement of the camera is controlled by `gui.init()` parameters, combining width, height, and field of view (`fov` defaulting to 75) to compute a default `z` distance (`z11`) [sphinx/source/3dstage.rst:44-57](). Ren'Py places the camera at `(width / 2, height / 2, z)` looking down the -Z axis [sphinx/source/3dstage.rst:59-60]().

```python
config.perspective = (100, z, 100000)
```

The three components represent `(near, z11, far)` clip planes [sphinx/source/3dstage.rst:67-76](). Objects closer than `near` or farther than `far` are clipped by the GPU.

Sources: [sphinx/source/3dstage.rst:43-78]()

---

## 3D Stage Properties and Displayables

To use the 3D stage on a layer, the `camera` statement enables perspective projection [sphinx/source/3dstage.rst:82-99]()`:

```renpy
camera:
    perspective True
```

Displayables can be manipulated in 3D space using transform properties:
- `zpos`: Sets the Z position of the displayable [sphinx/source/3dstage.rst:109-121]().
- `zzoom`: When `True`, scales the displayable inversely to its perspective shrinkage under negative `zpos`, keeping background sizes consistent [sphinx/source/3dstage.rst:144-150]().
- `gl_depth`: Enables GPU depth sorting (`gl_depth True`) to handle overlapping displayables correctly [sphinx/source/3dstage.rst:188-202]().

Sources: [sphinx/source/3dstage.rst:79-203]()

---

## Rendering Architecture and Matrix Kinds

The rendering engine processes transformations through distinct matrix kinds defined in the render pipeline [renpy/display/render.pxd:25-27]():
- `MATRIX_VIEW` (0): Applied by camera transforms (`perspective` set).
- `MATRIX_MODEL` (1): Applied by displayable transforms.
- `MATRIX_PROJECTION` (2): Applied for perspective projection.

### Natural Language to Code Entity Map: 3D Rendering Pipeline

```mermaid
flowchart TD
    CameraStmt["camera statement (Script AST)"] --> SceneLists["scene_lists.camera_transform[layer] (Transform)"]
    SceneLists --> RenderTransform["RenderTransform (accelerator.pyx)"]

    subgraph CodeSpace ["Code Entity Space"]
        RenderTransform --> CameraOps["camera_matrix_operations() (accelerator.pyx)"]
        RenderTransform --> SizeZoomRotate["size_zoom_rotate() (accelerator.pyx)"]
        CameraOps --> MatrixView["MATRIX_VIEW (render.pxd)"]
        SizeZoomRotate --> MatrixModel["MATRIX_MODEL (render.pxd)"]
        MatrixView --> RenderObj["Render (render.pyx)"]
        MatrixModel --> RenderObj
        RenderObj --> GL2Draw["GL2Draw (gl2draw.py)"]
    end

    Sources: [sphinx/source/3dstage.rst:82-99](), [renpy/display/accelerator.pyx:75-150](), [renpy/display/render.pxd:25-27](), [renpy/display/render.pyx:556-570]()
```

Sources: [renpy/display/accelerator.pyx:75-800](), [renpy/display/render.pyx:556-570](), [renpy/display/render.pxd:25-27]()

---

## Matrix Transforms (`TransformMatrix`)

The `matrixtransform` property accepts a raw `Matrix` object or a `TransformMatrix` subclass, applied in model space before the camera view transform.

### Low-Level `Matrix` Class

Implemented in Cython [renpy/display/matrix.pyx:47-190](), `Matrix` represents a 4×4 floating-point matrix with memory layout pointer `m = &self.xdx` [renpy/display/matrix.pyx:103-104]() and transformation helper functions in [renpy/display/matrix_functions.pxi:3-108]():
- `Matrix.offset(x, y, z)` [renpy/display/matrix_functions.pxi:15-28]()
- `Matrix.rotate(x, y, z)` [renpy/display/matrix_functions.pxi:30-52]()
- `Matrix.scale(x, y, z)` [renpy/display/matrix_functions.pxi:55-64]()
- `Matrix.perspective(w, h, n, p, f)` [renpy/display/matrix_functions.pxi:67-80]()

### `TransformMatrix` Hierarchy

`TransformMatrix` and its subclasses wrap matrix generation functions to support ATL interpolation [renpy/common/00matrixtransform.rpy:28-81]():

```mermaid
classDiagram
    class "_BaseMatrix" {
        +value
        +__call__(other, done)
        +__mul__(other)
    }
    class "TransformMatrix" {
        +function : staticmethod
        +nargs : int
        +args : tuple
        +__call__(other, done)
    }
    class "OffsetMatrix" {
        +nargs = 3
        +function = Matrix.offset
    }
    class "RotateMatrix" {
        +nargs = 3
        +function = Matrix.rotate
    }
    class "ScaleMatrix" {
        +nargs = 3
        +function = Matrix.scale
    }

    "_BaseMatrix" <|-- "TransformMatrix"
    "TransformMatrix" <|-- "OffsetMatrix"
    "TransformMatrix" <|-- "RotateMatrix"
    "TransformMatrix" <|-- "ScaleMatrix"

    Sources: [renpy/common/00matrixtransform.rpy:28-81]()
```

Sources: [renpy/common/00matrixtransform.rpy:25-81](), [renpy/display/matrix.pyx:47-190]()

---

## Color Matrices (`ColorMatrix`) and Premultiplied Alpha

The `matrixcolor` property modifies colors by applying a 4×4 transformation matrix to premultiplied RGBA color channels [sphinx/source/matrixcolor.rst:4-63]().

### Premultiplied Alpha Mechanism
Ren'Py multiplies red, green, and blue channels by the alpha channel upon loading textures onto the GPU (e.g., 50% opaque red is stored as `(0.5, 0.0, 0.0, 0.5)`) [sphinx/source/matrixcolor.rst:8-23](). This prevents dark borders and artifacts during scaling operations [sphinx/source/matrixcolor.rst:24-37]().

### `ColorMatrix` Hierarchy

`ColorMatrix` subclasses encapsulate parameterized color transformations [sphinx/source/matrixcolor.rst:82-110]() and integrate with ATL interpolation via `__call__(other, done)` [renpy/common/00matrixcolor.rpy:39-58]().

### Natural Language to Code Entity Map: ColorMatrix Subsystem

```mermaid
flowchart TD
    ATL["show eileen happy: matrixcolor TintMatrix('#f00')"] --> Transform["TransformState (transform.py)"]
    
    subgraph ColorMatrixCode ["ColorMatrix Code Entity Space"]
        Transform --> BaseMatrix["_BaseMatrix.__call__() (00matrixcolor.rpy)"]
        BaseMatrix --> TintMatrix["TintMatrix.__call__() (00matrixcolor.rpy)"]
        TintMatrix --> MatrixC["Matrix object (matrix.pyx)"]
        MatrixC --> GPU["GPU Uniform / Shader (gl2draw.py)"]
    end

    Sources: [sphinx/source/matrixcolor.rst:82-154](), [renpy/common/00matrixcolor.rpy:27-142](), [renpy/display/matrix.pyx:47-190]()
```

Sources: [sphinx/source/matrixcolor.rst:1-171](), [renpy/common/00matrixcolor.rpy:27-142]()

---

## ATL Integration and Interpolation

Both `matrixtransform` and `matrixcolor` participate in ATL animation [sphinx/source/matrixcolor.rst:90-99](). When interpolating between keyframes, `_BaseMatrix.__call__(other, done)` handles partial completion (`done` from `0.0` to `1.0`) by blending parameter values or interpolating via `SplineMatrix` [renpy/common/00matrixcolor.rpy:39-114](). If interrupted, matrix states preserve their current effective value (`origin_value`) to ensure smooth directional reversals without snapping to previous targets [renpy/common/00matrixcolor.rpy:46-53](), as tested in [testcases/game/tests/test_transforms.rpy:56-102]().

Sources: [renpy/common/00matrixcolor.rpy:27-114](), [testcases/game/tests/test_transforms.rpy:56-102]()

---

# Page: Live2D Integration and GLTF Model Loading

# Live2D Integration and GLTF Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/gl2/assimp.pyx](renpy/gl2/assimp.pyx)
- [renpy/gl2/gl2physics.pxd](renpy/gl2/gl2physics.pxd)
- [renpy/gl2/gl2physics.pyx](renpy/gl2/gl2physics.pyx)
- [renpy/gl2/live2d.py](renpy/gl2/live2d.py)
- [renpy/gl2/live2dcsm.pxi](renpy/gl2/live2dcsm.pxi)
- [renpy/gl2/live2dmodel.pyx](renpy/gl2/live2dmodel.pyx)
- [renpy/gl2/live2dmotion.py](renpy/gl2/live2dmotion.py)
- [renpy/gl2/live2dphysics.py](renpy/gl2/live2dphysics.py)
- [sphinx/source/live2d.rst](sphinx/source/live2d.rst)
- [src/assimpapi.pxd](src/assimpapi.pxd)
- [src/assimpio.c](src/assimpio.c)
- [src/assimpio.h](src/assimpio.h)
- [testcases/game/Box.glb](testcases/game/Box.glb)

</details>



## Purpose and Scope

This page documents two animated and 3D model display systems in Ren'Py's GL2 rendering backend:

- **Live2D Cubism integration** — displays 2D character models driven by the Cubism SDK, supporting motions, expressions, and parameter blending. Implemented in [`renpy/gl2/live2d.py`](), [`renpy/gl2/live2dmodel.pyx`](), and [`renpy/gl2/live2dmotion.py`]().
- **GLTF model loading via Assimp** — loads and renders 3D models through the Open Asset Importer library. Implemented in [`renpy/gl2/assimp.pyx`](), with a C++ I/O bridge in [`src/assimpio.cc`]() / [`src/assimpio.h`]().

Both systems produce `Render` objects and integrate with the GL2 shader/mesh pipeline. For the display tree and how displayables are shown, see [3.3](). For the build system that compiles these Cython modules, see [7.2]().

Sources: [`renpy/gl2/live2d.py`](), [`renpy/gl2/assimp.pyx`](), [`src/assimpio.cc`]()

---

## Live2D Cubism Integration

Live2D Cubism animates 2D character art by deforming per-layer meshes according to named parameters. Ren'Py reads `.model3.json`, `.motion3.json`, and `.exp3.json` files produced by the Live2D editor, drives parameter values via the CSM C API, and renders the resulting drawables as textured meshes.

### SDK Installation

The Cubism SDK is a third-party binary that must be installed separately. The launcher handles installation via labels in [`launcher/game/install.rpy`]():

- **Native SDK** (`CubismSdkForNative-[45]-*.zip`): `install_live2d` [launcher/game/install.rpy:82-99]() extracts platform shared libraries.
- **Web SDK** (`CubismSdkForWeb-5-*.zip`): `install_live2d_web` [launcher/game/install.rpy:101-109]() extracts `live2dcubismcore.js`.

| Platform | Library File | Destination |
|----------|-------------|-------------|
| Linux x86_64 | `libLive2DCubismCore.so` | `lib/py3-linux-x86_64/` |
| Windows x86_64 | `Live2DCubismCore.dll` | `lib/py3-windows-x86_64/` |
| macOS | `libLive2DCubismCore.dylib` | `lib/py3-mac-universal/` |
| Linux ARMv7 | `libLive2DCubismCore.so` | `lib/py3-linux-armv7l/` |
| Android ARM/ARM64/x86_64 | `libLive2DCubismCore.so` | `rapt/prototype/.../jniLibs/` |
| Web | `live2dcubismcore.js` | `lib/web/` |

> iOS requires manually copying static libraries into the iOS project. Android x86_64 (including emulators and Chrome OS) is not supported by Live2D.

Sources: [`launcher/game/install.rpy:82-109`]()

### Initialization Sequence

Three functions in [`renpy/gl2/live2d.py`]() manage initialization:

- **`onetime_init()`** [renpy/gl2/live2d.py:50-89](): Loads the platform shared library via `live2dmodel.load(dll)`. Runs once per process. On web, checks that the WASM module has been injected by `web_init()`.
- **`web_init()`** [renpy/gl2/live2d.py:92-127](): Reads `lib/web/live2dcubismcore.js`, injects it into the browser page via `emscripten.run_script`, and polls until `window.live2d_csm.asm` becomes ready.
- **`init()`** [renpy/gl2/live2d.py:133-221](): Called lazily on first `Live2DCommon` creation. Calls `onetime_init()`, registers the four GLSL shaders via `register_shader`, sets `did_init = True`.
- **`reset()`** [renpy/gl2/live2d.py:223-232](): Clears `did_init` and `common_cache` on script reload.
- **`reset_states()`** [renpy/gl2/live2d.py:234-240](): Clears the `states` dict when the game restarts.

**`has_live2d()`** is the public API to probe whether Live2D can initialize on the current platform — it calls `init()` and returns `True` or `False`.

Sources: [`renpy/gl2/live2d.py:50-240`]()

---

### Class Architecture

Diagram: Live2D Core Classes
```mermaid
classDiagram
    direction TB
    class Live2D
    class Live2DCommon
    class Live2DModel
    class Live2DExpression
    class Live2DState
    class Motion
    class NullMotion
    Live2D --> Live2DCommon : "common"
    Live2DCommon --> Live2DModel : "model"
    Live2DCommon --> Motion : "motions"
    Live2DCommon --> NullMotion : "still"
    Live2DCommon --> Live2DExpression : "expressions"
    Live2D --> Live2DState : "states"
```
Sources: [`renpy/gl2/live2d.py:248-508`](), [`renpy/gl2/live2dmodel.pyx:144-208`](), [`renpy/gl2/live2dmotion.py:212-306`]()

---

### Live2DCommon: Shared Per-File Data

`Live2DCommon` [renpy/gl2/live2d.py:248-459]() loads everything that is shared by all `Live2D` instances referencing the same model file. It is cached in the module-level `common_cache` dict keyed by `(filename, default_fade)`.

Construction steps:
1. Parses the `.model3.json` file.
2. Creates a `Live2DModel` from the `.moc3` binary referenced in `FileReferences.Moc`.
3. Loads each texture listed in `FileReferences.Textures` using `renpy.easy.displayable` wrapped in `renpy.display.im.unoptimized_texture`.
4. Scans the filesystem for `.motion3.json` and `.exp3.json` files; supplements with entries from `FileReferences.Motions` and `FileReferences.Expressions`.
5. Creates `Motion` objects and populates `self.motions`; creates `Live2DExpression` objects and populates `self.expressions`.
6. Populates `model.parameter_groups` and `model.opacity_groups` from the `Groups` section.

Motion and expression names are lowercased and stripped of the model-name prefix if present.

Sources: [`renpy/gl2/live2d.py:248-459`]()

---

### Live2DModel: Cython CSM Wrapper

`Live2DModel` [renpy/gl2/live2dmodel.pyx:144-208]() is a Cython extension type that wraps the Cubism C API.

**Initialization** [renpy/gl2/live2dmodel.pyx:220-302]():
1. Reads the `.moc3` binary via `renpy.loader.load`.
2. Allocates aligned memory via `AlignedMemory` using `csmAlignofMoc`.
3. Calls `csmReviveMocInPlace` to create the `csmMoc*`.
4. Allocates model memory and calls `csmInitializeModelInPlace` to get a `csmModel*`.
5. Queries all CSM data pointers: parameter ids/values/min/max/defaults, part ids/opacities, and all drawable arrays.

**Parameter blending** uses a "remaining weight" system. Each `Parameter` object tracks `remaining` (starts at 1.0). `set_parameter(name, value, weight)` applies up to `min(weight, remaining)` and decrements `remaining`. `finish_parameters()` applies defaults for any remaining weight after all motion data has been written. `blend_parameter(name, blend, value, weight)` blends using `"Add"`, `"Multiply"`, or `"Overwrite"` modes.

**`render(textures, zoom)`** [renpy/gl2/live2dmodel.pyx:403-601]():
1. Calls `csmUpdateModel`.
2. Iterates drawables: constructs a `Mesh2` by copying vertex positions and UVs from CSM data arrays.
3. Creates a `Render` with `live2d.flip_texture` + `live2d.colors` shaders and the drawable's texture.
4. Handles blend function flags and masks.
5. Sorts renders by draw orders and composites into the root `Render`.

Sources: [`renpy/gl2/live2dmodel.pyx:144-601`]()

---

### Live2DState: Motion Fading State

`Live2DState` [renpy/gl2/live2d.py:466-508]() is stored in the global `states = collections.defaultdict(Live2DState)`, keyed by a 4-tuple `(layer, tag, filename, index)` assigned to each `Live2D` instance.

| Field | Type | Purpose |
|-------|------|---------|
| `old` / `new` | `Live2D\|None` | The previous and current displayable for this slot |
| `old_base_time` / `new_base_time` | `float\|None` | Wall-clock time when each displayable started |
| `expressions` | `list[(name, shown_time)]` | Currently active expressions |
| `old_expressions` | `list[(name, shown_time, hidden_time)]` | Fading-out expressions |

`update_states()` [renpy/gl2/live2d.py:518-605]() is called once per interact. It walks scene lists and updates each `Live2DState.old`/`new` pair.

Sources: [`renpy/gl2/live2d.py:466-605`]()

---

### Motion System

`Motion` [renpy/gl2/live2dmotion.py:212-292]() parses a `.motion3.json` file and builds curve segments per `(target, id)` key.

**Curve segment types:**
- `Linear` (`0`): Linear interpolation.
- `Bezier` (`1`): Cubic Bézier curve.
- `Step` (`2`): Holds `y0`.
- `InvStep` (`3`): Immediately uses `y1`.

`Motion.get()` evaluates curves at time `st` and applies per-curve fade-in/fade-out weighting. `Motion.wait()` returns the minimum redraw delay across active curve segments.

Sources: [`renpy/gl2/live2dmotion.py:212-306`]()

---

### Rendering Pipeline

Diagram: Live2D Render Call Sequence
```mermaid
flowchart TD
    A["Live2D.render"] --> B["ensure_name"]
    B --> C["Determine fade"]
    C --> D["model.reset_parameters"]
    D --> E["Live2D.update"]
    E --> F{"fade enabled?"}
    F -- "yes" --> G["state.old.update"]
    F -- "no" --> H["model.finish_parameters"]
    G --> H
    H --> I["Live2D.update_expressions"]
    I --> J["common.update_function"]
    J --> K["Schedule redraw"]
    K --> L["render_for_texture"]
    L --> M["model.render"]
    M --> N["Assemble Render"]
```
Sources: [`renpy/gl2/live2d.py:1046-1132`](), [`renpy/gl2/live2dmodel.pyx:403-601`]()

---

### Expression Blending

`update_expressions(st)` [renpy/gl2/live2d.py:972-1032]() drives fade-in and fade-out of exclusive and nonexclusive expressions, calling `model.blend_parameter` with computed weights.

Sources: [`renpy/gl2/live2d.py:972-1032`]()

---

## GLTF Model Loading via Assimp

`GLTFModel` loads 3D models using the Open Asset Importer library, bridging Ren'Py's virtual filesystem via a custom `IOSystem`.

### Class Architecture

Diagram: GLTF and Assimp Classes
```mermaid
classDiagram
    direction TB
    class GLTFModel
    class Loader
    class RenpyIOSystem
    class RenpyIOStream
    class ModelData
    class MeshInfo
    class BlitInfo
    GLTFModel --> ModelData : "cache"
    GLTFModel --> Loader : "singleton"
    Loader --> RenpyIOSystem : "SetIOHandler"
    RenpyIOSystem --> RenpyIOStream : "Open"
    RenpyIOStream --> SDL_RWops : "wraps"
    Loader --> ModelData : "fills"
    ModelData --> BlitInfo : "blit_info"
    BlitInfo --> MeshInfo : "mesh_info"
```
Sources: [`renpy/gl2/assimp.pyx:713-750`](), [`src/assimpio.cc:1-115`]()

---

### Loading Pipeline

A global `loader` instance and `loader_lock` serialize all model loads [renpy/gl2/assimp.pyx:707-711](). `Loader.load` invokes `importer.ReadFile` with realtime quality flags, extracts embedded textures, traverses the scene graph, and builds `Mesh3` and `BlitInfo` structures.

Sources: [`renpy/gl2/assimp.pyx:387-445`](), [`renpy/gl2/assimp.pyx:584-705`]()

---

### RenpyIOSystem: Virtual Filesystem Bridge

`RenpyIOSystem` (implemented in [`src/assimpio.cc:52-72`]()) subclasses `assimp::IOSystem` to route file I/O through Ren'Py's loader. `RenpyIOStream` wraps an `SDL_IOStream*` [src/assimpio.cc:44-52]().

Sources: [`src/assimpio.cc:1-115`]()

---

### Coordinate System Transform

Assimp uses a right-handed coordinate system. The base matrix applied during node loading converts to Ren'Py's coordinate system [renpy/gl2/assimp.pyx:426-428]():
```python
m = Matrix.scale(-1, -1, -1) * Matrix.rotate(0, 180, 0) * Matrix.scale(zoom, zoom, zoom)
```

Sources: [`renpy/gl2/assimp.pyx:420-445`]()

---

### Material, Texture Uniforms, and Mesh Layout

`Loader.get_texture_uniforms` and `Loader.get_material_uniforms` map Assimp material properties and textures to GLSL uniforms. `load_mesh` builds `Mesh3` objects with either `MODEL_N_LAYOUT` or `MODEL_NT_LAYOUT` vertex attributes depending on tangent configuration [renpy/gl2/assimp.pyx:612-705]().

Sources: [`renpy/gl2/assimp.pyx:105-128`](), [`renpy/gl2/assimp.pyx:505-705`]()

---

### Build Integration

`renpy.gl2.live2dmodel` is conditionally compiled when `CUBISM` is available [`setup.py:104-105`](); `renpy.gl2.assimp` is compiled when `assimp` is present via pkg-config [`setup.py:107`].

Sources: [`setup.py:50-107`]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/audio/audio.py](renpy/audio/audio.py)
- [renpy/audio/filter.pxd](renpy/audio/filter.pxd)
- [renpy/audio/filter.pyx](renpy/audio/filter.pyx)
- [renpy/audio/music.py](renpy/audio/music.py)
- [renpy/audio/renpysound.pyx](renpy/audio/renpysound.pyx)
- [renpy/audio/sound.py](renpy/audio/sound.py)
- [renpy/audio/webaudio.py](renpy/audio/webaudio.py)
- [renpy/common/_audio.js](renpy/common/_audio.js)
- [renpy/common/_audio_filter.js](renpy/common/_audio_filter.js)
- [renpy/display/video.py](renpy/display/video.py)
- [sphinx/source/movie.rst](sphinx/source/movie.rst)

</details>



## Purpose and Scope

The Audio System manages all audio, voice, and video-synchronized sound playback within Ren'Py. It provides a robust, channel-based mixing architecture supporting multi-channel audio streams, real-time volume scaling, panning, fade transitions, queue management, and audio filtering. The system seamlessly abstracts platform differences, routing calls through desktop backends (SDL and FFmpeg) or web backends (WebAudio API and Emscripten bindings) [renpy/audio/audio.py:22-103](), [renpy/audio/renpysound.pyx:23-47]().

As a parent page, this document provides a high-level architectural overview of Ren'Py's audio infrastructure. For deep technical details, implementations, and API references, please refer to the following child pages:
- For channel setup, queue operations, and backend bindings, see [Channel Management and Playback](#4.1).
- For filter definitions, signal chains, and effect nodes, see [Audio Filters](#4.2).

Sources: [renpy/audio/audio.py:22-103](), [renpy/audio/renpysound.pyx:23-47]()

---

## System Architecture

The audio system bridges high-level script execution with low-level platform sound drivers through several modular layers:

```mermaid
graph TB
    subgraph "HighLevelAPI [renpy/audio/]"
        MusicModule["music.py<br/>renpy.audio.music"]
        SoundModule["sound.py<br/>renpy.audio.sound"]
    end
    
    subgraph "CoreLayer [renpy/audio/audio.py]"
        AudioClass["Channel<br/>class"]
        ContextClass["MusicContext<br/>class"]
        QueueClass["QueueEntry<br/>class"]
    end
    
    subgraph "BackendLayer"
        RenpySound["renpysound.pyx<br/>Desktop Backend"]
        WebAudio["webaudio.py<br/>Web Backend"]
    end
    
    subgraph "PlatformNative"
        SDLStream["SDL_IOStream<br/>renpy/pygame/iostream.pyx"]
        JSAudioAPI["_audio.js<br/>renpyAudio"]
    end
    
    MusicModule --> AudioClass
    SoundModule --> MusicModule
    AudioClass --> ContextClass
    AudioClass --> QueueClass
    AudioClass --> RenpySound
    AudioClass --> WebAudio
    RenpySound --> SDLStream
    WebAudio --> JSAudioAPI
```

**Architecture Overview**

Sources: [renpy/audio/music.py:22-46](), [renpy/audio/sound.py:22-46](), [renpy/audio/audio.py:133-214](), [renpy/audio/renpysound.pyx:55-80](), [renpy/audio/webaudio.py:30-43]()

---

## 4.1. Channel Management and Playback

Ren'Py organizes audio playback around named channels (such as `"music"`, `"sound"`, and `"voice"`). Each channel operates independently with its own queue of audio files, loop settings, volume modifiers, and rollback-aware states (`MusicContext`) [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:227-388](). Channels can be registered via `register_channel()` or configured automatically through `config.auto_channels` [renpy/audio/audio.py:884-1033](). Playback functions like `play()`, `queue()`, and `stop()` coordinate state transitions, handle synchronization flags such as `synchro_start`, and interface with underlying platform implementations [renpy/audio/music.py:36-196]().

Platform abstraction is achieved by routing commands either through the Cython/SDL desktop backend (`renpysound.pyx` and `renpysound_core.h`) or the Emscripten/WebAudio JavaScript bridge (`webaudio.py` and `_audio.js`) [renpy/audio/renpysound.pyx:58-96](), [renpy/audio/webaudio.py:37-129](). Video integration handles frame synchronizations and audio extraction for movie displayables [renpy/display/video.py:158-218]().

For comprehensive details on channel registration, the `Channel` class, playback methods, the `webaudio` module, FFmpeg/SDL integration, and `synchro_start`, see [Channel Management and Playback](#4.1).

```mermaid
graph LR
    UserCall["renpy.music.play()"] --> ChannelObj["Channel.enqueue()"]
    ChannelObj --> CheckBackend{Platform?}
    CheckBackend -->|Desktop| DesktopBackend["renpysound.play()<br/>renpy/audio/renpysound.pyx"]
    CheckBackend -->|Web| WebBackend["webaudio.play()<br/>renpy/audio/webaudio.py"]
    DesktopBackend --> SDL["SDL_IOStream<br/>renpy/pygame/iostream.pyx"]
    WebBackend --> JS["renpyAudio<br/>renpy/common/_audio.js"]
```

**Playback Routing Diagram**

Sources: [renpy/audio/music.py:36-154](), [renpy/audio/audio.py:227-388](), [renpy/audio/renpysound.pyx:118-163](), [renpy/audio/webaudio.py:133-204]()

---

## 4.2. Audio Filters

Audio filters allow real-time digital signal processing on audio channels, introducing effects like equalization, delays, comb filtering, crossfading, and reverberation [renpy/audio/filter.pyx:143-587](), [renpy/common/_audio_filter.js:130-265](). Filters operate on interleaved float sample buffers via the `AudioFilter` base class and its specialized subclasses, or map directly to WebAudio graph nodes (`BiquadFilterNode`, `DelayNode`, `GainNode`) in browser builds [renpy/audio/filter.pyx:42-141](), [renpy/common/_audio_filter.js:159-224]().

The `set_audio_filter()` API allows filters to be applied immediately or queued for subsequent tracks, utilizing an internal `Crossfade` mechanism to prevent audio popping artifacts during transitions [renpy/audio/music.py:659-694](), [renpy/audio/audio.py:729-756](). Multiple filters can be chained sequentially or mixed in parallel [renpy/audio/filter.pyx:194-213](), [renpy/common/_audio_filter.js:173-200]().

For deep technical coverage of the `AudioFilter` class, built-in filter types, filter application mechanics, JavaScript filter bridging, and filter chaining, see [Audio Filters](#4.2).

```mermaid
graph LR
    PythonFilter["AudioFilter<br/>renpy/audio/filter.pyx"] --> FilterList["FilterList<br/>renpy/audio/filter.pyx"]
    FilterList --> Sequence["Sequence / Biquad<br/>renpy/audio/filter.pyx"]
    PythonFilter --> JSBridge["renpyAudio.connectFilter<br/>renpy/common/_audio_filter.js"]
    JSBridge --> WebNodes["BiquadFilterNode / GainNode<br/>renpy/common/_audio_filter.js"]
```

**Filter Processing Architecture**

Sources: [renpy/audio/filter.pyx:102-141](), [renpy/audio/filter.pyx:162-213](), [renpy/common/_audio_filter.js:52-94](), [renpy/common/_audio_filter.js:159-172]()

---

## Summary and Configuration

The audio system is configured through engine variables like `config.sound`, `config.sound_sample_rate`, `config.fadeout_audio`, and `config.auto_channels` [renpy/audio/audio.py:1004-1096](). It integrates deeply with Ren'Py's rollback mechanism via `MusicContext` [renpy/audio/audio.py:149-214]() and the save/load pipeline.

Sources: [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:1004-1096]()

---

# Page: Channel Management and Playback

# Channel Management and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/audio/audio.py](renpy/audio/audio.py)
- [renpy/audio/filter.pxd](renpy/audio/filter.pxd)
- [renpy/audio/filter.pyx](renpy/audio/filter.pyx)
- [renpy/audio/music.py](renpy/audio/music.py)
- [renpy/audio/renpysound.pyx](renpy/audio/renpysound.pyx)
- [renpy/audio/sound.py](renpy/audio/sound.py)
- [renpy/audio/webaudio.py](renpy/audio/webaudio.py)
- [renpy/common/_audio.js](renpy/common/_audio.js)
- [renpy/common/_audio_filter.js](renpy/common/_audio_filter.js)
- [renpy/display/video.py](renpy/display/video.py)
- [sphinx/source/audio.rst](sphinx/source/audio.rst)
- [sphinx/source/movie.rst](sphinx/source/movie.rst)
- [src/ffmedia.c](src/ffmedia.c)
- [src/renpysound_core.c](src/renpysound_core.c)
- [src/renpysound_core.h](src/renpysound_core.h)
- [testcases/game/tests/test_audio_queue.rpy](testcases/game/tests/test_audio_queue.rpy)
- [unittests/audio/seek.opus](unittests/audio/seek.opus)
- [unittests/audio/tone.opus](unittests/audio/tone.opus)
- [unittests/test_audio_queue.py](unittests/test_audio_queue.py)
- [unittests/test_prism_tts.py](unittests/test_prism_tts.py)

</details>



This page documents Ren'Py's audio channel system: how channels are defined and registered via `register_channel`, the runtime state managed by the `Channel` class and `MusicContext`, playback commands (`play`, `queue`, `stop`, `dequeue`), volume and pan adjustments (`set_volume`, `set_pan`), `synchro_start`, the web audio module (`webaudio.py`), and the native `ffmedia` and `renpysound` integration layer.

For audio filters, see [Audio Filters](#4.2).

---

## 1. System Overview and Architecture

The audio architecture bridges high-level script execution and statements to native platform audio streams or the browser's Web Audio API. 

```mermaid
flowchart TD
    Script["Script Statements\n(play, queue, stop)"] --> MusicModule["renpy.music / renpy.sound\n(renpy/audio/music.py)"]
    MusicModule --> AudioLayer["Audio Management Layer\n(renpy/audio/audio.py)"]
    AudioLayer --> ChannelCls["Channel & MusicContext\n(renpy/audio/audio.py)"]
    ChannelCls --> BackendRouter["Backend Selector\n(renpysound.pyx vs webaudio.py)"]
    BackendRouter --> CCore["C Native Core\n(src/renpysound_core.c & src/ffmedia.c)"]
    BackendRouter --> JSWeb["Web Audio Bridge\n(renpy/common/_audio.js)"]
```

Sources: [renpy/audio/audio.py:1-50](), [renpy/audio/music.py:1-35](), [renpy/audio/renpysound.pyx:1-50](), [renpy/audio/webaudio.py:1-45]()

| Layer | Code Entity / Module | Role |
|---|---|---|
| Public Script API | `renpy/audio/music.py`, `renpy/audio/sound.py` | Exposes `play()`, `queue()`, `stop()`, `set_volume()`, etc. |
| Channel & State | `renpy.audio.audio.Channel`, `renpy.audio.audio.MusicContext` | Manages queues, files, loops, pan, and rollback integration. |
| Cython Backend | `renpy.audio.renpysound` (`renpysound.pyx`) | Python-to-C bindings targeting `renpysound_core.h`. |
| Native Decoding | `src/renpysound_core.c`, `src/ffmedia.c` | FFmpeg/SDL-based decoding, resampling, and stream mixing. |
| Web Audio Backend | `renpy.audio.webaudio` (`webaudio.py`) | Proxies renpysound calls to Web Audio API via `renpy/common/_audio.js`. |

---

## 2. Channel Registration and Configuration

Channels are independent, named audio streams. Ren'Py defines standard channels at startup (`music`, `sound`, `voice`, `movie`), and games can register custom channels during the init phase [sphinx/source/audio.rst:21-40]().

### `register_channel`

Defined in [renpy/audio/audio.py:884-988](), `register_channel` creates a new `Channel` instance and registers it globally:

```python
register_channel(name, mixer=None, loop=None, stop_on_mute=True,
                 tight=False, file_prefix="", file_suffix="",
                 buffer_queue=True, movie=False, framedrop=True,
                 synchro_start=None)
```

- `name`: String identifier for the channel.
- `mixer`: Mixer name controlling volume scaling. If omitted, defaults to `name`.
- `loop`: Boolean default for track looping.
- `tight`: When `True`, fadeouts span into the next queued sound.
- `movie`: Enables video decoding support on the channel.

### `get_channel` and Auto-Channels

[renpy/audio/audio.py:999-1038]() retrieves channels by name, supporting dynamic sub-channels defined via `config.auto_channels`.

Sources: [renpy/audio/audio.py:877-1038](), [sphinx/source/audio.rst:21-40]()

---

## 3. The `Channel` Class and `MusicContext`

The core runtime state of an audio stream is divided between the `Channel` class and `MusicContext`.

```mermaid
classDiagram
    class Channel {
        +str name
        +int _number
        +str mixer
        +float chan_volume
        +list queue
        +list loop
        +bool playing
        +bool synchro_start
        +get_context() MusicContext
        +copy_context() MusicContext
        +enqueue(...)
        +dequeue(even_tight)
        +fadeout(secs)
        +periodic()
        +set_volume(volume)
        +set_pan(pan, delay)
    }

    class MusicContext {
        +float pan
        +float secondary_volume
        +list last_filenames
        +bool last_tight
        +bool pause
        +AudioFilter audio_filter
        +copy() MusicContext
    }

    class QueueEntry {
        +str filename
        +float fadein
        +bool tight
        +bool loop
        +float relative_volume
        +AudioFilter audio_filter
    }

    Channel "1" --> "1" MusicContext : "rollback state"
    Channel "1" --> "many" QueueEntry : "queue"
```

Sources: [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:227-360]()

`MusicContext` inherits from `renpy.revertable.RevertableObject` [renpy/audio/audio.py:164](), allowing audio states (pan, secondary volume, paused flag, active filters) to participate seamlessly in Ren'Py rollback.

---

## 4. Audio File Specification Syntax and `AudioData`

Filenames passed to `play` or `queue` can be prefixed with angle brackets to specify inline parameters [renpy/audio/audio.py:389-466]():

```
<from 5.0 to 20.0 loop 2.0> track.ogg
```

- `from <t>` / `to <t>`: Set playback start and end times in seconds.
- `loop <t>`: Loop back point.
- `volume <v>`: Relative volume multiplier.

Additionally, `AudioData` wraps raw `bytes` in a `str`-compatible subclass so binary audio data can be played directly [renpy/audio/audio.py:105-131]():

```python
define audio.custom = AudioData(bRIFF..., 'sample.wav')
play sound custom
```

Sources: [renpy/audio/audio.py:90-131](), [renpy/audio/audio.py:389-466]()

---

## 5. Public Playback API

The public API is exposed primarily through `renpy.music` ([renpy/audio/music.py:36-171]()) and `renpy.sound`:

- `music.play(filenames, channel="music", loop=None, fadeout=None, synchro_start=None, fadein=0, tight=None, if_changed=False, relative_volume=1.0)`: Stops current playback, clears the queue, and plays the specified files.
- `music.queue(filenames, channel="music", loop=None, clear_queue=True, fadein=0, tight=None, relative_volume=1.0)`: Appends files to the channel queue.
- `music.stop(channel="music", fadeout=None)`: Fades out and stops the channel.
- `music.dequeue(channel="music", even_tight=False)`: Clears pending queued tracks.

Sources: [renpy/audio/music.py:36-331]()

---

## 6. Volume and Pan Control

Total channel volume is calculated multiplicatively:
$$\text{actual\_volume} = \text{chan\_volume} \times \text{mixer\_volume} \times \text{main\_volume}$$

- `music.set_volume(volume, delay=0, channel="music")` [renpy/audio/music.py:476-500]() adjusts the secondary volume with an optional fade delay.
- `music.set_pan(pan, delay=0, channel="music")` [renpy/audio/music.py:504-528]() configures stereo panning from `-1.0` (left) to `1.0` (right).

Both settings update `MusicContext` and record a timestamp serial (`get_serial()`) for deferred application during periodic ticks [renpy/audio/audio.py:68-75]().

Sources: [renpy/audio/audio.py:68-75](), [renpy/audio/music.py:476-528]()

---

## 7. Synchro Start

When multiple channels require synchronized playback start, `synchro_start=True` defers playback initiation:

1. A channel marked with `synchro_start` enters a waiting state upon `play()` [renpy/audio/audio.py:758-792]().
2. The periodic handler (`renpysound.periodic()` / `_audio.js`) monitors all pending synchro channels.
3. Once all participating streams report readiness (`media_is_ready`), they are unpaused simultaneously.

Sources: [renpy/audio/audio.py:758-792](), [sphinx/source/audio.rst:169-170]()

---

## 8. Periodic Thread and Playback Loop

A background thread invokes `periodic_pass()` [renpy/audio/audio.py:1045-1230]() at approximately 20 Hz. 

```mermaid
flowchart TD
    Thread["periodic_thread_main\n(20Hz Timer Thread)"] --> Pass["periodic_pass()\n(audio.py)"]
    Pass --> BackendPeriodic["renpysound.periodic()\nor webaudio.periodic()"]
    Pass --> ChannelPeriodic["Channel.periodic()\n(per channel)"]
    ChannelPeriodic --> UpdateVol["Update Actual Volume\n(renpysound.set_volume)"]
    ChannelPeriodic --> FeedQueue["Feed QueueEntry to Backend\n(renpysound.play / queue)"]
```

Sources: [renpy/audio/audio.py:1045-1230]()

`Channel.periodic()` [renpy/audio/audio.py:468-655]() synchronizes Python-side channel queues with C backend state, manages fading, and triggers completion callbacks when queues empty.

---

## 9. Native Integration: `renpysound` and `ffmedia`

The compiled Cython module `renpy.audio.renpysound` (`renpysound.pyx`) exposes low-level C functions defined in `renpysound_core.h`:

- `RPS_play` / `RPS_queue` / `RPS_stop`: Manage media lifecycle via SDL IOStreams.
- `RPS_set_volume` / `RPS_set_pan` / `RPS_set_secondary_volume`: Control audio parameters in real-time.
- `ffmedia.c`: Integrates FFmpeg (`libavcodec`, `libavformat`, `libswresample`, `libswscale`) to decode container formats (Opus, Vorbis, MP3, FLAC, WAV, WebM, etc.) and stream video frames to SDL surfaces [src/ffmedia.c:1-40]().

Sources: [renpy/audio/renpysound.pyx:1-104](), [src/renpysound_core.c:1-85](), [src/ffmedia.c:1-50]()

---

## 10. Web Audio Module and JavaScript Bridge

When running under Emscripten (`renpy.emscripten`), `renpy.audio.webaudio` [renpy/audio/webaudio.py:1-70]() intercepts audio calls and proxies them to JavaScript functions in `renpy/common/_audio.js` [renpy/common/_audio.js:1-85]().

```mermaid
flowchart TD
    PyAudio["renpy.audio.webaudio.play()"] --> Emscripten["emscripten.run_script()\n(JSON arguments)"]
    Emscripten --> JSBridge["renpyAudio.queue() / play()\n(renpy/common/_audio.js)"]
    JSBridge --> WebAudioCtx["AudioContext graph\n(Source -> Panner -> Gains -> Destination)"]
```

Sources: [renpy/audio/webaudio.py:37-60](), [renpy/common/_audio.js:44-81]()

---

## 11. Initialization and Teardown

- `audio.init()` [renpy/audio/audio.py:1052-1132]`: Initializes sound buffers, sets up mixer volumes from preferences, and starts the periodic background thread.
- `audio.quit()` [renpy/audio/audio.py:1146-1176]`: Stops the periodic thread, fades out active channels, and releases backend resources.

Sources: [renpy/audio/audio.py:1052-1176]()

---

# Page: Audio Filters

# Audio Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/audio/audio.py](renpy/audio/audio.py)
- [renpy/audio/filter.pxd](renpy/audio/filter.pxd)
- [renpy/audio/filter.pyx](renpy/audio/filter.pyx)
- [renpy/audio/music.py](renpy/audio/music.py)
- [renpy/audio/renpysound.pyx](renpy/audio/renpysound.pyx)
- [renpy/audio/sound.py](renpy/audio/sound.py)
- [renpy/audio/webaudio.py](renpy/audio/webaudio.py)
- [renpy/common/_audio.js](renpy/common/_audio.js)
- [renpy/common/_audio_filter.js](renpy/common/_audio_filter.js)
- [renpy/display/video.py](renpy/display/video.py)
- [sphinx/source/movie.rst](sphinx/source/movie.rst)

</details>



This page covers the audio filter subsystem: the `AudioFilter` base class and all built-in filter types in `renpy/audio/filter.pyx`, the `set_audio_filter` API, how filters integrate with channel playback, and the JavaScript bridge used on web (Emscripten/WebAssembly) deployments.

For channel registration, queue management, and general playback, see [Channel Management and Playback](#4.1).

---

## Overview

Audio filters transform the PCM sample stream of a channel at playback time. They can add effects such as reverb, echo, EQ, and gain control. The system has two parallel implementations:

- **Native (Cython/C):** `renpy/audio/filter.pyx` — filters run as C-level code called from the audio mixing thread.
- **Web (JavaScript):** `renpy/common/_audio_filter.js` — filters are translated to Web Audio API node graphs.

Pipeline Integration Diagram
```mermaid
flowchart LR
    A["AudioFile"] --> B["renpysound_core.c"]
    B --> C["RPS_apply_audio_filter"]
    C --> D["AudioFilter.apply"]
    D --> E["MixedOutput"]
    style C font-style:italic
```
Sources: [renpy/audio/filter.pyx:94-131](), [renpy/audio/renpysound.pyx:94-99]()

---

## `AudioFilter` Base Class

`AudioFilter` in `renpy/audio/filter.pyx` is a Cython `cdef class`. All filter classes inherit from it.

| Method | Signature | Notes |
|--------|-----------|-------|
| `prepare` | `prepare(samplerate: int)` | Called before playback begins. Must propagate to all child filters. Safe to call multiple times. |
| `apply` | `cdef SampleBuffer* apply(self, SampleBuffer* samples)` | C-level only. Processes a buffer of samples and returns a new or recycled buffer. |
| `__dealloc__` | — | Calls `renpysound.deallocate_audio_filter(self)` to release associated JS-side counterpart resources on web. |
| `__repr__` | — | Reconstructs a readable representation using `__reduce__()[1]`. |

Sources: [renpy/audio/filter.pyx:102-141]()

### `SampleBuffer`

`SampleBuffer` is the C struct that carries data between filter stages. Sample `i` of subchannel `j` is stored at `samples[i * subchannels + j]`.

| Field | Type | Description |
|-------|------|-------------|
| `subchannels` | `int` | Number of audio channels, typically 2 |
| `allocated_length` | `int` | Allocated capacity in samples |
| `length` | `int` | Number of samples in use |
| `samples` | `float*` | Interleaved PCM samples |
| `next` | `SampleBuffer*` | Pool free-list link |

Buffers are pooled in `free_buffers[SUBCHANNELS+1]` to avoid repeated heap allocations on the hot audio path.

Sources: [renpy/audio/filter.pyx:42-99]()

---

## Built-in Filter Types

Class Hierarchy Diagram
```mermaid
classDiagram
    class AudioFilter {
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
        +__dealloc__()
        +__repr__()
    }
    class Null {
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Sequence {
        -FilterList filters
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Biquad {
        +kind: str
        +frequency: float
        +q: float
        +gain: float
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Crossfade {
        +filter1: AudioFilter
        +filter2: AudioFilter
        +duration: float
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Mix {
        -FilterList filters
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Multiply {
        +factor: float
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Delay {
        +delay: float
        +prepare(samplerate)
        +apply(SampleBuffer) SampleBuffer
    }
    class Comb {
        +delay: float
        +multiplier: float
        +wet: float
    }
    class WetDry {
        +wet: float
        +dry: float
    }
    class Reverb
    AudioFilter <|-- Null
    AudioFilter <|-- Sequence
    AudioFilter <|-- Biquad
    AudioFilter <|-- Crossfade
    AudioFilter <|-- Mix
    AudioFilter <|-- Multiply
    AudioFilter <|-- Delay
    AudioFilter <|-- Comb
    AudioFilter <|-- WetDry
    AudioFilter <|-- Reverb
```
Sources: [renpy/audio/filter.pyx:143-160](), [renpy/audio/filter.pyx:194-236](), [renpy/audio/filter.pyx:238-441](), [renpy/audio/filter.pyx:589-](), [renpy/common/_audio_filter.js:130-265]()

### Structural Filters

| Class | Description | Key Parameters |
|-------|-------------|----------------|
| `Null` | Passthrough — copies input to output unchanged | — |
| `Sequence` | Applies filters in series | `*filters` |
| `Mix` | Passes input through multiple filters in parallel and merges outputs | `*filters` |
| `Multiply` | Scales all samples by a constant factor | `factor: float` |

Sources: [renpy/audio/filter.pyx:143-160](), [renpy/audio/filter.pyx:194-235]()

### Delay and Echo Filters

| Class | Description | Key Parameters |
|-------|-------------|----------------|
| `Delay` | Delays audio by a fixed time (seconds) | `delay: float` |
| `Comb` | Feedback delay loop; basis for reverb-like effects | `delay`, `child: AudioFilter`, `multiplier`, `wet` |
| `WetDry` | Blends a processed signal (wet) with the unprocessed input (dry) | `child: AudioFilter`, `wet`, `dry` |
| `Reverb` | Simulated reverb built on top of comb/delay primitives | — |

Sources: [renpy/audio/filter.pyx:238-441]()

### Frequency Shaping (Biquad-backed)

These factory functions return a configured `Biquad` instance. `Biquad` implements second-order IIR difference equations.

| Factory | `Biquad` kind | Parameters | Description |
|---------|---------------|------------|-------------|
| `Lowpass` | `"lowpass"` | `frequency=350`, `q=1.0` | 12 dB/octave low-pass |
| `Highpass` | `"highpass"` | `frequency=350`, `q=1.0` | 12 dB/octave high-pass |
| `Bandpass` | `"bandpass"` | `frequency=350`, `q=1.0` | Constant skirt-gain bandpass |
| `Lowshelf` | `"lowshelf"` | `frequency=350`, `gain=0` | Boost/cut all freqs below cutoff |
| `Highshelf` | `"highshelf"` | `frequency=350`, `gain=0` | Boost/cut all freqs above cutoff |
| `Peaking` | `"peaking"` | `frequency=350`, `q=1.0`, `gain=0` | Boost/cut around a center frequency |
| `Notch` | `"notch"` | `frequency=350`, `q=1.0` | Suppress a band of frequencies |
| `Allpass` | `"allpass"` | `frequency=350`, `q=1.0` | Phase shift without amplitude change |

Sources: [renpy/audio/filter.pyx:238-441](), [renpy/audio/filter.pyx:443-586]()

---

## Filter Chaining

`to_audio_filter(value)` normalizes inputs, converting Python lists into `Sequence` containers or passing through an existing `AudioFilter`. `renpy.music.set_audio_filter` calls this prior to channel assignment.

```python
# These are equivalent:
renpy.music.set_audio_filter("music", [af.Reverb(0.5), af.Lowpass(440)])
renpy.music.set_audio_filter("music", af.Sequence(af.Reverb(0.5), af.Lowpass(440)))
```

Sources: [renpy/audio/filter.pyx:194-235](), [renpy/audio/music.py:659-694]()

---

## Setting Filters on Channels

The public API entry point is `renpy.music.set_audio_filter` in `renpy/audio/music.py`.

```python
renpy.music.set_audio_filter(channel, audio_filter, replace=False, duration=0.016)
```

Set Audio Filter Call Flow
```mermaid
sequenceDiagram
    participant Script as "Game Script"
    participant musicpy as "renpy.music"
    participant filterpy as "renpy.audio.filter"
    participant Channel as "Channel"
    participant MusicContext as "MusicContext"
    participant renpysound as "renpysound.pyx"

    Script->>musicpy: "set_audio_filter(channel, af, replace, duration)"
    musicpy->>filterpy: "to_audio_filter(af)"
    musicpy->>Channel: "set_audio_filter(af, replace, duration)"
    Channel->>filterpy: "Crossfade(old_raw_af, new_af, duration)"
    Channel->>MusicContext: "audio_filter = crossfade_af"
    Channel->>MusicContext: "raw_audio_filter = new_af"
    Channel->>renpysound: "replace_audio_filter(num, crossfade_af, primary)"
```
Sources: [renpy/audio/music.py:659-694](), [renpy/audio/audio.py:729-756]()

### Filter Storage and Silence Padding

Two filter references are maintained in `MusicContext` and `Channel`:
- `raw_audio_filter`: The filter provided by the caller, without `Crossfade` wrapping.
- `audio_filter`: The `Crossfade`-wrapped filter applied to audio data during transitions.

When an audio filter is active and the last queued sound finishes, Ren'Py automatically appends silence so that delay and reverb tails drain properly.

Sources: [renpy/audio/audio.py:149-214](), [renpy/audio/audio.py:729-756]()

---

## Filter Lifecycle

Filter Object Lifecycle State Diagram
```mermaid
stateDiagram-v2
    [*] --> Created: "AudioFilter() constructor"
    Created --> Serialized: "load_audio_filter() [web]"
    Created --> Prepared: "prepare(sample_rate)"
    Serialized --> Prepared: "prepare(sample_rate)"
    Prepared --> Applying: "RPS_apply_audio_filter"
    Applying --> Applying: "per-buffer calls"
    Applying --> Deallocating: "Python GC / __dealloc__"
    Deallocating --> [*]: "deallocate_audio_filter()"
```
Sources: [renpy/audio/filter.pyx:102-131](), [renpy/audio/renpysound.pyx:115-163](), [renpy/audio/webaudio.py:441-495]()

---

## Web Audio Bridge

On Emscripten/WebAssembly deployments (`renpy.emscripten`), the browser's Web Audio API manages audio graph processing. Python filter objects serialize to JavaScript and map to Web Audio node graphs.

Python-to-JavaScript Filter Bridge Diagram
```mermaid
flowchart TB
    PY["AudioFilter"] -->|"audio_filter_constructor"| STR["JS constructor string"]
    STR -->|"emscripten.run_script"| MAP["afidToFilter[afid]"]
    MAP -->|"renpyAudio.getFilter"| JSF["JS filter object"]
    JSF -->|"renpyAudio.connectFilter"| WEBAUDIO["Web Audio API nodes"]
    PY -->|"__dealloc__"| DEL["renpyAudio.deallocateFilter(afid)"]
    DEL --> MAP
```
Sources: [renpy/audio/webaudio.py:406-495](), [renpy/common/_audio_filter.js:23-48](), [renpy/common/_audio_filter.js:52-94]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/game/gui.rpy](gui/game/gui.rpy)
- [gui/game/guisupport.rpy](gui/game/guisupport.rpy)
- [gui/game/libs/libs.txt](gui/game/libs/libs.txt)
- [gui/game/options.rpy](gui/game/options.rpy)
- [gui/game/script.rpy](gui/game/script.rpy)
- [launcher/game/gui7.rpy](launcher/game/gui7.rpy)
- [launcher/game/gui7/__init__.py](launcher/game/gui7/__init__.py)
- [launcher/game/gui7/code.py](launcher/game/gui7/code.py)
- [launcher/game/gui7/images.py](launcher/game/gui7/images.py)
- [launcher/game/gui7/parameters.py](launcher/game/gui7/parameters.py)
- [renpy/common/00gui.rpy](renpy/common/00gui.rpy)
- [renpy/display/imagelike.py](renpy/display/imagelike.py)

</details>



This page is the parent section covering Ren'Py's user interface layer, which mediates between script execution and the rendering system. It oversees visual presentation, configuration variables, player input processing, dialogue rendering modes, and screen definitions.

As a parent page, this section provides a high-level architectural overview of the five primary UI subsystems. For deep technical details, implementations, and API references, consult the respective child pages:
- [GUI Configuration and Styles](#5.1)
- [Input Handling](#5.2)
- [Preferences and Accessibility](#5.3)
- [Character and Dialogue System](#5.4)
- [Screen Definitions and Actions](#5.5)

---

## Architecture and Subsystem Overview

The UI layer coordinates input events, preference states, character dialogue flow, and layout screens before passing final renderable trees to the display core.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Script["Game Script\n(say, menu, input statements)"]
        PlayerInput["Hardware Input\n(Keyboard, Mouse, Gamepad)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Chars["Character System\n(ADVCharacter, NVLCharacter, BubbleCharacter)"]
        Special["Special Screens\n(say, choice, input, nvl)\n(`screens.rpy`)"]
        Styles["Style System\n(Style class, style statements)"]
        GUIConfig["GUI Configuration\n(`gui.init`, `gui.rebuild`, `00gui.rpy`)"]
        InputHandler["Input Handling\n(`config.keymap`, `config.pad_bindings`)"]
        Prefs["Preferences & Accessibility\n(`Preferences` class, `_preferences`, `Preference`)"]
        Actions["Screen Actions\n(Action class hierarchy, BarValue, InputValue)"]
    end

    Script --> Chars
    Chars --> Special
    Special --> Styles
    Styles <--> GUIConfig

    PlayerInput --> InputHandler
    InputHandler --> Actions
    Actions --> Prefs
    Actions --> State["Game State & Screens"]
```
Sources: [gui/game/gui.rpy:7-12](), [renpy/common/00gui.rpy:32-61](), [gui/game/options.rpy:102-112]()

---

## 5.1 GUI Configuration and Styles

The graphical user interface layout and theme parameters are established via `gui.init()` during the initialization phase (`init offset = -2`) [gui/game/gui.rpy:7-12](). The function `gui.init(width, height)` resets styles, configures screen dimensions, and sets up perspective matrices for 3D stage rendering [renpy/common/00gui.rpy:32-61]().

Visual styling is managed through the style system (`Style` instances and style statements), which maps properties like colors, fonts, and borders onto displayables such as `Frame` [renpy/display/imagelike.py:145-206](), `Solid` [renpy/display/imagelike.py:34-96](), and text blocks. The `gui` namespace variables defined in `gui.rpy` feed directly into helper functions (`gui.text_properties`, `gui.button_properties`) to establish cascading defaults across all screens.

For details on `gui.init`, style inheritance, indexed styles, skin themes, and `00gui.rpy` defaults, see [GUI Configuration and Styles](#5.1).

```mermaid
graph TD
    GUIInit["gui.init(width, height)\n`renpy/common/00gui.rpy`"] --> SetConfig["Configure `config.screen_width`\nand `config.perspective`"]
    SetConfig --> ResetStyles["`renpy.call_in_new_context('_style_reset')`"]
    ResetStyles --> StyleSys["Style System & `style` statements"]
    StyleSys --> GUIVars["GUI Variables (`gui.rpy`)"]
    GUIVars --> Widgets["UI Widgets (Buttons, Frames, Text)"]
```
Sources: [gui/game/gui.rpy:7-12](), [renpy/common/00gui.rpy:32-61](), [renpy/display/imagelike.py:145-206]()

---

## 5.2 Input Handling

Input handling bridges raw hardware signals (keyboard keys, mouse movements, gamepad axes, and touch events) to named actions and screen elements. The mapping is controlled centrally via `config.keymap` and `config.pad_bindings`.

Keysym strings specify keyboard and mouse events, while controller support leverages SDL2 gamepad bindings and legacy joystick structures. On mobile platforms, the engine integrates Input Method Editors (IME) and an on-screen touch keyboard.

For details on keysym formats, gamepad controller support, and touch keyboards, see [Input Handling](#5.2).

```mermaid
graph TD
    Raw["Hardware Events\n(Keyboard, Mouse, Gamepad, Touch)"] --> Keymap["`config.keymap` / `config.pad_bindings`"]
    Keymap --> EventLookup["Named Event Dispatch"]
    EventLookup --> ScreenFocus["Active Screen Focus & Key Displayables"]
    ScreenFocus --> ActionCall["Action Execution (`__call__`)"]
```
Sources: [launcher/game/gui7/code.py:102-219]()

---

## 5.3 Preferences and Accessibility

Player settings and accessibility options are centralized in the `_preferences` object, managed by the `Preferences` class. The `Preference` action allows interface controls (such as sliders, toggle buttons, and check boxes) to read and write preferences like text speed (`text_cps`), auto-forward delay (`afm_time`), and audio mixer volumes [gui/game/options.rpy:121-134]().

Accessibility features built into this subsystem include self-voicing (text-to-speech screen reading), font transformations, high-contrast modes, mono audio mixing, and display renderer selection screens.

For details on the `Preferences` class, `_preferences`, accessibility features, and audio/voice integration, see [Preferences and Accessibility](#5.3).

```mermaid
graph TD
    PlayerAction["Player Interaction\n(`Preference` Action)"] --> PrefsObj["`_preferences` Object\n(`Preferences` Class)"]
    PrefsObj --> AudioSettings["Audio Mixers & Voice System"]
    PrefsObj --> VisualSettings["Text Speed & Font Transforms"]
    PrefsObj --> Accessibility["Accessibility\n(Self-Voicing, High Contrast, Mono Audio)"]
```
Sources: [gui/game/options.rpy:121-134](), [renpy/common/00gui.rpy:177-218]()

---

## 5.4 Character and Dialogue System

Dialogue presentation is driven by character objects instantiated from the `Character` base class. Specialized subclasses handle distinct layout paradigms: `ADVFactory`/`ADVCharacter` for standard visual novel text progression, `NVLCharacter` for full-screen multi-line text logs, and `BubbleCharacter` for comic-style speech bubbles.

Window management statements (`window show`, `window hide`, `window auto`) and `config.window` settings control the visibility and transition animations of the dialogue window during script execution [gui/game/options.rpy:102-120]().

For details on character classes, bubble positioning, window management, and `config.empty_window`, see [Character and Dialogue System](#5.4).

```mermaid
graph TD
    ScriptSay["Script `say` Statement\n`e \"Hello\"`"] --> CharClass["`Character` Base Class\n(`ADVCharacter`, `NVLCharacter`, `BubbleCharacter`)"]
    CharClass --> WindowMgmt["Window Management\n(`config.window`, `window auto`)"]
    WindowMgmt --> SayScreen["`screen say(who, what)`"]
    SayScreen --> RenderEngine["Display Core Render Pipeline"]
```
Sources: [gui/game/script.rpy:6](), [gui/game/options.rpy:102-120]()

---

## 5.5 Screen Definitions and Actions

Ren'Py's screen language compiles user interfaces into active displayable hierarchies. Built-in screens (`say`, `input`, `choice`, `nvl`, `main_menu`, `confirm`, `notify`) provide core engine interactivity.

Interactive widgets communicate state changes via action objects implementing the `Action` interface (such as `SetPreference` [renpy/common/00gui.rpy:177-218](), `TogglePreference`, `ShowMenu`, and `FileAction`). Specialized wrappers like `BarValue` and `InputValue` bridge sliders and text entry boxes to game variables, while the `Gallery` class manages unlockable image review screens.

For details on built-in screens, action classes, `BarValue`, `InputValue`, and `Gallery`, see [Screen Definitions and Actions](#5.5).

```mermaid
graph TD
    ScreenDecl["Screen Definitions\n(SL2 AST Nodes)"] --> BuiltIns["Built-in Screens\n(`say`, `choice`, `input`, `confirm`)"]
    BuiltIns --> Widgets["Widgets (Button, Bar, Input)"]
    Widgets --> Values["Value Wrappers\n(`BarValue`, `InputValue`)"]
    Widgets --> Actions["Action Objects\n(`Action` subclass hierarchy)"]
    Actions --> Store["Store Variables & Preferences"]
```
Sources: [renpy/common/00gui.rpy:177-218](), [gui/game/screens.rpy:98-122]()

---

# Page: GUI Configuration and Styles

# GUI Configuration and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/game/gui.rpy](gui/game/gui.rpy)
- [gui/game/guisupport.rpy](gui/game/guisupport.rpy)
- [gui/game/libs/libs.txt](gui/game/libs/libs.txt)
- [gui/game/options.rpy](gui/game/options.rpy)
- [gui/game/script.rpy](gui/game/script.rpy)
- [launcher/game/archiver.rpy](launcher/game/archiver.rpy)
- [launcher/game/choose_theme.rpy](launcher/game/choose_theme.rpy)
- [launcher/game/download.rpy](launcher/game/download.rpy)
- [launcher/game/gui7.rpy](launcher/game/gui7.rpy)
- [launcher/game/gui7/__init__.py](launcher/game/gui7/__init__.py)
- [launcher/game/gui7/code.py](launcher/game/gui7/code.py)
- [launcher/game/gui7/images.py](launcher/game/gui7/images.py)
- [launcher/game/gui7/parameters.py](launcher/game/gui7/parameters.py)
- [launcher/game/theme_data.rpy](launcher/game/theme_data.rpy)
- [launcher/game/webserver.py](launcher/game/webserver.py)
- [launcher/skin/skin.rpy](launcher/skin/skin.rpy)
- [launcher/skin/skin_background.jpg](launcher/skin/skin_background.jpg)
- [renpy/common/00gui.rpy](renpy/common/00gui.rpy)
- [renpy/common/00mixers.rpy](renpy/common/00mixers.rpy)
- [renpy/common/00stylepreferences.rpy](renpy/common/00stylepreferences.rpy)
- [renpy/common/00themes.rpy](renpy/common/00themes.rpy)
- [renpy/display/imagelike.py](renpy/display/imagelike.py)
- [renpy/style.pxd](renpy/style.pxd)
- [renpy/style.pyx](renpy/style.pyx)
- [scripts/rt/augustina.rpy](scripts/rt/augustina.rpy)
- [scripts/rt/script.rpy](scripts/rt/script.rpy)
- [sphinx/source/gui.rst](sphinx/source/gui.rst)
- [sphinx/source/gui/history.png](sphinx/source/gui/history.png)
- [sphinx/source/oshs/game/gui.rpy](sphinx/source/oshs/game/gui.rpy)
- [sphinx/source/oshs/game/gui/namebox.png](sphinx/source/oshs/game/gui/namebox.png)
- [sphinx/source/oshs/game/gui/nvl.png](sphinx/source/oshs/game/gui/nvl.png)
- [sphinx/source/oshs/game/options.rpy](sphinx/source/oshs/game/options.rpy)
- [sphinx/source/oshs/game/screens.rpy](sphinx/source/oshs/game/screens.rpy)
- [sphinx/source/oshs/game/script.rpy](sphinx/source/oshs/game/script.rpy)
- [sphinx/source/skins.rst](sphinx/source/skins.rst)
- [sphinx/source/translation.rst](sphinx/source/translation.rst)

</details>



## Purpose and Scope

This page covers the `gui` module (`renpy/common/00gui.rpy`), the GUI configuration variable file (`gui/game/gui.rpy`), the style system (`style` statement, `Style` class, inheritance, indexed styles, and property prefixes), and the default style hierarchy established in `renpy/common/_errorhandling.rpym` and `renpy/common/00style.rpy` [renpy/common/00gui.rpy:22-110](), [gui/game/gui.rpy:1-187](), [renpy/style.pyx:56-146]().

For how built-in screens use these styles and what actions/values they expose, see [Screen Definitions and Actions](#5.5). For character and dialogue window management, see [Character and Dialogue System](#5.4). For input handling via keymaps, see [Input Handling](#5.2).

Sources: [renpy/common/00gui.rpy:22-110](), [gui/game/gui.rpy:1-187](), [renpy/style.pyx:56-146]()

---

## Two-Layer Model

The GUI system operates in two distinct layers:

1. **Style system** — A general-purpose mechanism for controlling how displayables look, using the `Style` class and `style` statements (`renpy/style.pyx`).
2. **`gui` module** — A higher-level configuration layer that defines named variables and helper functions (`renpy/common/00gui.rpy`), allowing the default game UI to be customized without directly writing style statements.

The layers connect through helper functions (`gui.text_properties`, `gui.button_properties`) defined in `renpy/common/00gui.rpy` that convert `gui` variables into style property dicts applied in screens (`gui/game/screens.rpy`).

### GUI System Overview
```mermaid
flowchart LR
    A["gui/game/gui.rpy\n(define gui.* variables)"] --> B["renpy/common/00gui.rpy\ngui.text_properties()\ngui.button_properties()"]
    B --> C["gui/game/screens.rpy\n(style statements)"]
    C --> D["renpy/style.pyx\nStyle objects (style.default, style.button)"]
    D --> E["renpy/display/displayable.Displayable\n(rendered output)"]
```
Sources: [renpy/common/00gui.rpy:257-420](), [gui/game/gui.rpy:1-15](), [renpy/style.pyx:56-146]()

---

## Initialization: `gui.init`

`gui.init(width, height, fov=75)` is defined in the `gui` namespace at `init -1150` in `renpy/common/00gui.rpy` [renpy/common/00gui.rpy:22-56](). It is called at the top of `gui/game/gui.rpy`, which uses `init offset = -2` [gui/game/gui.rpy:5-12]():

```python
init offset = -2
init python:
    gui.init(1280, 720)
```

`gui.init` performs configuration initialization:
- Sets `config.screen_width` and `config.screen_height` [renpy/common/00gui.rpy:51-52]()
- Computes 3D perspective from `fov` into `config.perspective` [renpy/common/00gui.rpy:54-56]()
- Calls `layout.defaults()` and `renpy.call_in_new_context("_style_reset")` [renpy/common/00gui.rpy:58-60]()
- Sets `config.defer_styles = True` [renpy/common/00gui.rpy:63]()
- Updates `_preferences.virtual_size` [renpy/common/00gui.rpy:70]()
- Initializes persistent GUI preferences [renpy/common/00gui.rpy:75-79]()

Sources: [renpy/common/00gui.rpy:22-79](), [gui/game/gui.rpy:5-12]()

---

## Initialization Order

The diagram below shows the sequence of style and GUI initialization steps across the init phase, linking module files and initialization offsets.

### GUI and Style Initialization Sequence
```mermaid
sequenceDiagram
    participant E as "_errorhandling.rpym"
    participant S as "00style.rpy (init -1800)"
    participant G as "renpy/common/00gui.rpy (init -1150)"
    participant UG as "gui/game/gui.rpy (init -2)"
    participant US as "gui/game/screens.rpy (init -1)"

    E->>E: "style._default = Style(None)"
    S->>S: "style.default = Style(None)"
    G->>G: "gui.init(width, height)"
    UG->>G: "gui.init(1280, 720)"
    G->>G: "config.screen_width/height, layout.defaults()"
    UG->>UG: "define gui.accent_color, gui.text_size, ..."
    US->>US: "style default: properties gui.text_properties()"
    US->>US: "style button: properties gui.button_properties()"
```
Sources: [renpy/common/_errorhandling.rpym:27-44](), [renpy/common/00style.rpy:25-36](), [renpy/common/00gui.rpy:22-80](), [gui/game/gui.rpy:1-15]()

---

## GUI Configuration Variables

`gui/game/gui.rpy` contains `define` statements for all visual parameters [gui/game/gui.rpy:19-187](). These use `define` so they are re-evaluated on each rebuild.

### Colors
- `gui.accent_color`: Primary accent color (`#00b8c3`) [gui/game/gui.rpy:29]()
- `gui.idle_color`: Unselected, unfocused text buttons (`#888888`) [gui/game/gui.rpy:32]()
- `gui.idle_small_color`: Small text variant (`#aaaaaa`) [gui/game/gui.rpy:36]()
- `gui.hover_color`: Focused elements (`Color(gui.accent_color).tint(.6)`) [gui/game/gui.rpy:39]()
- `gui.selected_color`: Currently active button (`#ffffff`) [gui/game/gui.rpy:43]()
- `gui.insensitive_color`: Non-interactive elements [gui/game/gui.rpy:46]()

### Fonts and Sizes
- `gui.text_font`, `gui.name_text_font`, `gui.interface_text_font` [gui/game/gui.rpy:61-67]()
- `gui.text_size`, `gui.name_text_size`, `gui.interface_text_size`, `gui.label_text_size` [gui/game/gui.rpy:70-79]()

Sources: [gui/game/gui.rpy:22-187]()

---

## GUI Helper Functions

Defined in `renpy/common/00gui.rpy`, these functions translate `gui` variables into property dicts for use in `style` statements.

### `gui.text_properties(kind=None, accent=False)`
Looks up variables of the form `gui.{kind}_text_font`, `gui.{kind}_text_size`, `gui.{kind}_text_color`, returning a style property dict [renpy/common/00gui.rpy:257-300]().

### `gui.button_properties(kind)`
Looks up `gui.{kind}_width`, `gui.{kind}_height`, `gui.{kind}_borders`, and `gui.{kind}_tile`, returning `xsize`, `ysize`, `padding`, and `background` [renpy/common/00gui.rpy:301-350]().

### GUI Variable to Style Property Flow
```mermaid
flowchart LR
    subgraph "renpy/common/00gui.rpy"
        tp["gui.text_properties(kind)"]
        bp["gui.button_properties(kind)"]
    end

    subgraph "renpy/style.pyx"
        sd["style.default\nfont, size, color"]
        sb["style.button\nxsize, padding, background"]
    end

    tp --> sd
    bp --> sb
```
Sources: [renpy/common/00gui.rpy:257-350](), [renpy/style.pyx:56-146]()

---

## Platform Variants: `gui.variant`

`gui.variant` is a decorator defined in `renpy/common/00gui.rpy` that registers a function to run when a particular platform variant is active [renpy/common/00gui.rpy:84-110](). Variant functions are stored in `gui.variant_functions` as `(variant_name, function)` pairs [renpy/common/00gui.rpy:81-104](). On each call to `gui.rebuild()`, registered variant functions whose variant is active are re-called [renpy/common/00gui.rpy:111-139]().

Sources: [renpy/common/00gui.rpy:81-139]()

---

## GUI Preferences

A persistent GUI preference system is built into the `gui` module, stored in `persistent._gui_preference` and `persistent._gui_preference_default` [renpy/common/00gui.rpy:140-175]().

- `gui.preference(name, default=...)`: Reads or initializes the preference value [renpy/common/00gui.rpy:144-174]()
- `gui.SetPreference(name, value, rebuild=True)`: Action setting preference and rebuilding GUI [renpy/common/00gui.rpy:177-210]()
- `gui.TogglePreference(name, a, b, rebuild=True)`: Action toggling preference values [renpy/common/00gui.rpy:211-254]()

Sources: [renpy/common/00gui.rpy:140-254]()

---

## The Style System

### The `style` Statement and `Style` Class
The `style` statement declares or modifies a named style. `Style` is a Python class defined in `renpy/style.pyx`. Styles are stored in the global `styles` dictionary (`renpy.style.styles`) [renpy/style.pyx:59-61](). Functions like `get_style(name)` and `get_or_create_style(name)` manage style hierarchy creation and inheritance [renpy/style.pyx:62-127]().

### Style Inheritance Hierarchy
```mermaid
graph TD
    root["Style(None)\n(renpy/style.pyx)"] --> default["style.default"]
    root --> empty["style.empty"]
    default --> text["style.text"]
    default --> button["style.button"]
    default --> window["style.window"]
    button --> choice_button["style.choice_button"]
```
Sources: [renpy/style.pyx:56-146](), [renpy/common/00style.rpy:25-90]()

### Style States and Property Prefixes
Displayables support five states: `insensitive`, `idle`, `hover`, `selected_idle`, and `selected_hover`. Property prefixes such as `hover_`, `selected_`, and `insensitive_` allow defining state-specific property values [renpy/style.pyx:1-245]().

Sources: [renpy/style.pyx:1-245]()

---

## Default Styles in `_errorhandling.rpym`

`renpy/common/_errorhandling.rpym` and `renpy/common/00style.rpy` establish root style values. `style._default` defines property defaults, while `style.default` inherits from root settings [renpy/common/_errorhandling.rpym:27-44](), [renpy/common/00style.rpy:25-36]().

Sources: [renpy/common/_errorhandling.rpym:27-44](), [renpy/common/00style.rpy:25-36]()

---

# Page: Input Handling

# Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/00action_audio.rpy](renpy/common/00action_audio.rpy)
- [renpy/common/00action_control.rpy](renpy/common/00action_control.rpy)
- [renpy/common/00action_file.rpy](renpy/common/00action_file.rpy)
- [renpy/common/00action_menu.rpy](renpy/common/00action_menu.rpy)
- [renpy/common/00action_other.rpy](renpy/common/00action_other.rpy)
- [renpy/common/00console.rpy](renpy/common/00console.rpy)
- [renpy/common/00director.rpy](renpy/common/00director.rpy)
- [renpy/common/00gamemenu.rpy](renpy/common/00gamemenu.rpy)
- [renpy/common/00gamepad.rpy](renpy/common/00gamepad.rpy)
- [renpy/common/00gltest.rpy](renpy/common/00gltest.rpy)
- [renpy/common/00iap.rpy](renpy/common/00iap.rpy)
- [renpy/common/00icon.rpy](renpy/common/00icon.rpy)
- [renpy/common/00iconbutton.rpy](renpy/common/00iconbutton.rpy)
- [renpy/common/00ime.rpy](renpy/common/00ime.rpy)
- [renpy/common/00keymap.rpy](renpy/common/00keymap.rpy)
- [renpy/common/00layout.rpy](renpy/common/00layout.rpy)
- [renpy/common/00style.rpy](renpy/common/00style.rpy)
- [renpy/common/00sync.rpy](renpy/common/00sync.rpy)
- [renpy/common/00touchkeyboard.rpy](renpy/common/00touchkeyboard.rpy)
- [renpy/common/_developer/inspector.rpym](renpy/common/_developer/inspector.rpym)
- [renpy/common/_errorhandling.rpym](renpy/common/_errorhandling.rpym)
- [renpy/common/_layout/screen_yesno_prompt.rpym](renpy/common/_layout/screen_yesno_prompt.rpym)
- [renpy/display/controller.py](renpy/display/controller.py)
- [renpy/display/focus.py](renpy/display/focus.py)
- [renpy/display/ime.py](renpy/display/ime.py)
- [renpy/display/joystick.py](renpy/display/joystick.py)
- [renpy/error.py](renpy/error.py)
- [renpy/pygame/event.pyx](renpy/pygame/event.pyx)
- [renpy/scriptedit.py](renpy/scriptedit.py)
- [renpy/sl2/slproperties.py](renpy/sl2/slproperties.py)
- [sphinx/source/input.rst](sphinx/source/input.rst)
- [sphinx/source/keymap.rst](sphinx/source/keymap.rst)
- [sphinx/source/multiple.rst](sphinx/source/multiple.rst)
- [sphinx/source/screen_special.rst](sphinx/source/screen_special.rst)
- [sphinx/source/style_properties.rst](sphinx/source/style_properties.rst)
- [sphinx/source/thequestion.txt](sphinx/source/thequestion.txt)
- [tutorial/game/01director_support.rpy](tutorial/game/01director_support.rpy)
- [tutorial/game/tutorial_director.rpym](tutorial/game/tutorial_director.rpym)
- [unittests/test_ime.py](unittests/test_ime.py)

</details>



## Purpose and Scope

This document details Ren'Py's input handling architecture, covering hardware event translation, `config.keymap`, keysym formatting, gamepad controller bindings (`config.pad_bindings`), legacy joystick support, Input Method Editor (IME) integration, and on-screen touch keyboards. 

For interactive UI elements like buttons, bars, and viewports that consume these translated events, see [Screen Definitions and Actions](#5.5). For dialogue text input mechanics, see [Character and Dialogue System](#5.4).

---

## System Overview & Event Architecture

Ren'Py captures low-level operating system events via Pygame/SDL, maps them into descriptive keysym strings, looks them up in configuration maps (`config.keymap` and `config.pad_bindings`), and dispatches them to global handlers or focused displayables.

```mermaid
graph TB
    subgraph "Hardware Layer"
        HW1["SDL3 / Pygame Event Stream"]
        HW2["Gamepad / Joystick State"]
    end

    subgraph "renpy/display/core.py"
        EV["Event Processing Loop<br/>renpy.display.core"]
    end

    subgraph "Translation & Dispatch"
        KS["Keysym & Modifier Evaluator<br/>00keymap.rpy"]
        GP["Gamepad Bindings Evaluator<br/>00gamepad.rpy"]
        IM["IME Text Preprocessor<br/>00ime.rpy / ime.py"]
    end

    subgraph "Target Subsystems"
        KM["store.config.keymap"]
        PB["store.config.pad_bindings"]
        TK["Touch Keyboard Dispatcher<br/>00touchkeyboard.rpy"]
        FC["Focus & Widget Dispatch<br/>focus.py"]
    end

    HW1 --> EV
    HW2 --> EV
    EV --> KS
    EV --> GP
    EV --> IM
    KS --> KM
    GP --> PB
    IM --> TK
    KM --> FC
    PB --> FC
```

**Sources:** [renpy/common/00keymap.rpy:35-160](), [renpy/display/focus.py:89-188]()

---

## Keymap Configuration

### The config.keymap Dictionary

The `config.keymap` dictionary maps semantic event names to lists of keysyms. It acts as an indirection layer separating physical hardware inputs from engine actions.

| Event Category | Example Event Names | Description |
|----------------|---------------------|-------------|
| **Global Commands** | `rollback`, `screenshot`, `toggle_fullscreen`, `game_menu` | Always active system controls |
| **Dialogue Control** | `dismiss`, `rollforward`, `dismiss_unfocused` | Text advancement and navigation |
| **UI Focus** | `focus_left`, `focus_right`, `focus_up`, `focus_down` | Keyboard spatial focus routing |
| **Button Interaction** | `button_select`, `button_alternate`, `button_ignore` | Button activation logic |
| **Text Input** | `input_backspace`, `input_enter`, `input_copy`, `input_paste` | Text editing bindings |
| **Viewports & Bars** | `viewport_wheelup`, `bar_left`, `bar_right` | Scrolling and value slider adjustments |

**Default Keymap Structure:**

```mermaid
graph LR
    subgraph "store.config.keymap"
        A[""dismiss""]
        B[""focus_left""]
        C[""rollback""]
        D[""game_menu""]
    end

    subgraph "Keysym Lists"
        A --> A1["["K_RETURN", "K_SPACE", "K_KP_ENTER", "K_SELECT", "mouseup_1"]"]
        B --> B1["["anyrepeat_K_LEFT", "anyrepeat_KP_LEFT"]"]
        C --> C1["["anyrepeat_K_PAGEUP", "anyrepeat_KP_PAGEUP", "K_AC_BACK", "mousedown_4"]"]
        D --> D1["["K_ESCAPE", "K_MENU", "K_PAUSE", "mouseup_3"]"]
    end
```

**Sources:** [renpy/common/00keymap.rpy:35-160](), [sphinx/source/keymap.rst:6-88]()

### Keysym Format and Modifiers

Keysyms are strings representing specific input triggers. Ren'Py supports mouse buttons, keyboard characters, and Pygame symbolic constants (`K_*`).

* **Mouse Keysyms**: Format `mousedown_#` or `mouseup_#` where `#` ranges from 1 to 5 (1=left, 2=middle, 3=right, 4=wheel up, 5=wheel down) [sphinx/source/keymap.rst:17-23]().
* **Character Keysyms**: Literal strings like `"a"`, `"A"`, `"7"`, `"?"` (case-sensitive) [sphinx/source/keymap.rst:25-30]().
* **Symbolic Keysyms**: Pygame key constants such as `"K_RETURN"`, `"K_BACKSPACE"`, `"K_F1"` [sphinx/source/keymap.rst:32-35]().

Modifiers can be prepended to keysyms, separated by underscores:
* `alt_`, `meta_`, `ctrl_`, `osctrl_`, `shift_`, `noshift_`, `caps_`, `nocaps_`, `num_`, `nonum_`, `anymod_` [sphinx/source/keymap.rst:37-65]()
* `keydown_`, `keyup_`, `repeat_`, `anyrepeat_` [sphinx/source/keymap.rst:67-75]()

**Sources:** [sphinx/source/keymap.rst:14-79]()

---

## Gamepad Controller Support

### Gamepad Event Binding (`config.pad_bindings`)

Gamepad controller input is managed via `config.pad_bindings`, which maps SDL controller states to Ren'Py event names. 

```mermaid
graph TB
    subgraph "SDL Controller API"
        GC1["Axis Motion / Joysticks"]
        GC2["Button Presses / Releases"]
    end

    subgraph "renpy/common/00gamepad.rpy"
        GP_EVAL["Gamepad Event Poller & Translator"]
    end

    subgraph "Mapping Configuration"
        PB["store.config.pad_bindings"]
    end

    subgraph "Target Events"
        EV1["focus_left / bar_left"]
        EV2["dismiss / button_select"]
        EV3["rollback / rollforward"]
        EV4["game_menu"]
    end

    GC1 --> GP_EVAL
    GC2 --> GP_EVAL
    GP_EVAL --> PB
    PB --> EV1
    PB --> EV2
    PB --> EV3
    PB --> EV4
```

**Sources:** [renpy/common/00gamepad.rpy:1-100](), [renpy/display/controller.py:1-150]()

### Gamepad Event Naming Conventions

Gamepad events follow structured naming conventions:
* **Buttons**: `pad_<button>_press` and `pad_<button>_release` (e.g., `pad_a_press`, `pad_start_press`)
* **Axes**: `pad_<axis>_pos`, `pad_<axis>_neg`, and `pad_<axis>_zero` (e.g., `pad_leftx_pos`, `pad_lefttrigger_pos`)
* **Repeats**: Prefixed with `repeat_` (e.g., `repeat_pad_dpleft_press`)

**Sources:** [renpy/common/00gamepad.rpy:1-120]()

---

## Joystick Legacy Support

For older or non-standard hardware that does not expose the modern SDL Game Controller mapping API, Ren'Py includes legacy joystick handling via `renpy/display/joystick.py`.

```mermaid
graph LR
    subgraph "Legacy Hardware"
        JS_HW["Raw Joystick / Pad Hardware"]
    end

    subgraph "renpy/display/joystick.py"
        JS_MOD["Joystick Module<br/>Axis/Hat/Button Polling"]
    end

    subgraph "Engine Integration"
        JS_EV["Pygame JOYAXISMOTION<br/>JOYBUTTONDOWN Events"]
    end

    JS_HW --> JS_MOD
    JS_MOD --> JS_EV
    JS_EV --> EV["renpy.display.core"]
```

**Sources:** [renpy/display/joystick.py:1-59]()

---

## Input Method Editor (IME) Integration

For languages requiring complex character composition (such as Japanese, Chinese, and Korean), Ren'Py integrates an Input Method Editor (IME) through `renpy/common/00ime.rpy` and `renpy/display/ime.py`.

```mermaid
graph TB
    subgraph "OS IME Subsystem"
        OS_IME["Platform Composition Window<br/>SDL_TEXTEDITING / SDL_TEXTINPUT"]
    end

    subgraph "renpy/display/ime.py"
        IME_MGR["IME Manager<br/>Composition String & Cursor Tracking"]
    end

    subgraph "renpy/common/00ime.rpy"
        IME_SCR["IME Overlay & Candidate UI"]
    end

    subgraph "Input Widget"
        INP["Input Displayable"]
    end

    OS_IME --> IME_MGR
    IME_MGR --> IME_SCR
    IME_SCR --> INP
```

**Sources:** [renpy/common/00ime.rpy:1-75](), [renpy/display/ime.py:1-137]()

---

## Touch Keyboard

On mobile devices and touch-enabled platforms, Ren'Py provides an on-screen touch keyboard implemented in `renpy/common/00touchkeyboard.rpy`.

```mermaid
graph LR
    subgraph "Touch Interaction"
        TI["Screen Tap / Focus on Input Widget"]
    end

    subgraph "renpy/common/00touchkeyboard.rpy"
        TK_MOD["Touch Keyboard Displayable<br/>Layout & Key Generation"]
    end

    subgraph "Text Target"
        TW["Active Input Buffer"]
    end

    TI --> TK_MOD
    TK_MOD --> TW
```

**Sources:** [renpy/common/00touchkeyboard.rpy:1-150]()

---

## Developer and Debug Input

When `config.developer` is enabled, additional keybindings become active for debugging, script reloading, and inspection:

| Event Name | Default Keysyms | Handler Function | Purpose |
|------------|-----------------|------------------|---------|
| `console` | `shift_K_o`, `alt_shift_K_o` | `_console.enter` | Opens the interactive debug console |
| `launch_editor` | `shift_K_e` | `_launch_editor` | Launches text editor at current statement |
| `reload_game` | `alt_K_r`, `shift_K_r` | `_reload_game` | Reloads game scripts from disk |
| `inspector` | `alt_noshift_K_i`, `shift_K_i` | Inspector overlay | Inspects hovered displayable properties |
| `developer` | `alt_K_d`, `shift_K_d` | `_developer` | Opens developer tools menu |

**Sources:** [renpy/common/00keymap.rpy:45-56](), [renpy/common/00keymap.rpy:141-158](), [renpy/common/00console.rpy:10-15]()

---

# Page: Preferences and Accessibility

# Preferences and Accessibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/00accessibility.rpy](renpy/common/00accessibility.rpy)
- [renpy/common/00defaults.rpy](renpy/common/00defaults.rpy)
- [renpy/common/00preferences.rpy](renpy/common/00preferences.rpy)
- [renpy/common/00voice.rpy](renpy/common/00voice.rpy)
- [renpy/display/tts.py](renpy/display/tts.py)
- [renpy/preferences.py](renpy/preferences.py)
- [sphinx/source/preferences.rst](sphinx/source/preferences.rst)
- [sphinx/source/self_voicing.rst](sphinx/source/self_voicing.rst)

</details>



This page documents the preferences data model, the `Preference` action factory, the voice system, self-voicing/TTS (including Prism screen reader integration), font-level accessibility features, and the renderer selection screen. For the built-in preferences screen layout and bar/button actions used to build UIs, see [Screen Definitions and Actions](#5.5). For audio channel management and mixer internals, see [Channel Management and Playback](#4.1). For input keybindings, see [Input Handling](#5.2).

---

## Preferences Data Model

### `Preference` Metadata and `Preferences` Class

The preferences system is split across two files with distinct architectural roles:

- [`renpy/preferences.py`]() defines the **data layer**: the `Preference` metadata descriptor class and the `Preferences` runtime container class.
- [`renpy/common/00preferences.rpy`]() defines the **action layer**: the `Preference()` function that serves as an action factory for screens.

**`Preference` (metadata object)** — [`renpy/preferences.py:97-107`]()

Each user-facing preference is registered by instantiating `Preference(name, default, types)`. All instances are automatically appended to the module-level `all_preferences` list. This list drives `Preferences.__version__`, initialization, reset routines, and type validation.

**`Preferences` (runtime container)** — [`renpy/preferences.py:235-399`]()

Stores all preference values as instance attributes. Created once at module load as `renpy.game.preferences` and aliased to `_preferences` in the script namespace.

| Method | Purpose |
|---|---|
| `init()` | Sets any missing attribute to `copy.copy(p.default)` [`renpy/preferences.py:235-399`]() |
| `reset()` | Resets all attributes to defaults [`renpy/preferences.py:235-399`]() |
| `check()` | Validates types; resets invalid fields to defaults [`renpy/preferences.py:235-399`]() |
| `after_upgrade(version)` | Calls `init()` after a save-file version upgrade [`renpy/preferences.py:235-399`]() |
| `set_volume(mixer, volume)` | Sets raw linear volume; clears mute if nonzero [`renpy/preferences.py:235-399`]() |
| `get_volume(mixer)` | Returns raw linear volume (0.0 if muted) [`renpy/preferences.py:235-399`]() |
| `set_mixer(mixer, volume)` / `get_mixer` | dB-scale volume management [`renpy/preferences.py:235-399`]() |
| `set_mute(mixer, mute)` / `get_mute` | Mutes/unmutes a mixer channel [`renpy/preferences.py:235-399`]() |
| `init_mixers()` | Populates `volumes`/`mute` for all mixers with default values [`renpy/preferences.py:235-399`]() |

### Full Preference Fields

[`renpy/preferences.py:110-233`]()

| Field | Default | Type(s) | Notes |
|---|---|---|---|
| `fullscreen` | `False` | `bool` | Display mode |
| `skip_unseen` | `False` | `bool` | Skip behavior |
| `text_cps` | `0` | `int, float` | Text speed (0 = instant) |
| `afm_time` | `0` | `int, float` | Auto-forward time |
| `afm_enable` | `False` | `bool` | Auto-forward enabled |
| `using_afm_enable` | `False` | `bool` | Config flag for AFM |
| `voice_sustain` | `False` | `bool` | Voice sustain across interactions |
| `mouse_move` | `True` | `bool` | Automatic mouse move to focused buttons |
| `show_empty_window` | `True` | `bool` | Allow empty window statements |
| `wait_voice` | `True` | `bool` | AFM waits for voice |
| `afm_after_click` | `False` | `bool` | Continue AFM after click |
| `transitions` | `2` | `int` | Transition level (0=none, 2=all) |
| `video_image_fallback` | `False` | `bool` | Video sprite fallback behavior |
| `skip_after_choices` | `False` | `bool` | Skip resumption after choices |
| `volumes` | `{}` | `dict` | Mixer name to float volume mapping |
| `mute` | `{}` | `dict` | Mixer name to bool mute mapping |
| `joymap` | `{}` | `dict` | Joystick mappings |
| `physical_size` | `None` | `tuple, None` | Window physical dimension |
| `virtual_size` | `None` | `tuple, None` | Virtual screen dimension |
| `renderer` | `"auto"` | `str` | Graphics renderer selector |
| `performance_test` | `True` | `bool` | Startup performance test flag |
| `language` | `None` | `str, None` | Current translation language |
| `self_voicing` | `False` | `bool, str, None` | Self-voicing state (`True`, `"clipboard"`, `"debug"`) |
| `self_voicing_volume_drop` | `0.5` | `float` | Non-voice audio ducking amount |
| `emphasize_audio` | `False` | `bool` | Audio channel emphasis |
| `pad_enabled` | `True` | `bool, str` | Gamepad support flag |
| `mobile_rollback_side` | `"disable"` | `str` | Mobile screen tap rollback side |
| `desktop_rollback_side` | `"disable"` | `str` | Desktop rollback trigger side |
| `gl_npot` | `True` | `bool` | Non-power-of-two texture flag |
| `gl_powersave` | `True` | `bool` | Frame redraw throttling |
| `gl_framerate` | `None` | `int, None` | Target framerate |
| `gl_tearing` | `False` | `bool` | Tearing vs frameskip |
| `mono_audio` | `False` | `bool` | Forces stereo downmix to mono |

**Diagram: Natural Language to Code Entity Space - Preferences Model**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
    NL_PREF["'Fullscreen' Preference Button"]
    NL_VOL["'Music Volume' Slider"]
    NL_TTS["'Self-Voicing' Toggle"]
    end

    subgraph CodeEntity["Code Entity Space"]
    CE_FACTORY["Preference(name, value)\n renpy/common/00preferences.rpy"]
    CE_CONTAINER["Preferences class\n renpy/preferences.py"]
    CE_FIELD["_preferences.fullscreen\n _preferences.set_volume()"]
    end

    NL_PREF --> CE_FACTORY
    NL_VOL --> CE_FACTORY
    NL_TTS --> CE_FACTORY
    CE_FACTORY --> CE_CONTAINER
    CE_CONTAINER --> CE_FIELD
```

Sources: [`renpy/preferences.py:97-233`](), [`renpy/common/00preferences.rpy:94-158`]()

---

## Default Preferences

[`renpy/common/00defaults.rpy`]() defines configuration variables that govern initial preference values on first run:

| Config Variable | Corresponding Preference Target |
|---|---|
| `config.default_fullscreen` | `_preferences.fullscreen` [`renpy/common/00defaults.rpy:26-81`]() |
| `config.default_text_cps` | `_preferences.text_cps` [`renpy/common/00defaults.rpy:30-84`]() |
| `config.default_afm_time` | `_preferences.afm_time` [`renpy/common/00defaults.rpy:33-87`]() |
| `config.default_afm_enable` | `_preferences.afm_enable` / `using_afm_enable` [`renpy/common/00defaults.rpy:36-109`]() |
| `config.default_language` | `_preferences.language` [`renpy/common/00defaults.rpy:39-96`]() |
| `config.default_wait_for_voice` | `_preferences.wait_voice` [`renpy/common/00defaults.rpy:42-100`]() |
| `config.default_voice_sustain` | `_preferences.voice_sustain` [`renpy/common/00defaults.rpy:45-103`]() |
| `config.default_mouse_move` | `_preferences.mouse_move` [`renpy/common/00defaults.rpy:48-106`]() |
| `config.default_show_empty_window` | `_preferences.show_empty_window` [`renpy/common/00defaults.rpy:51-112`]() |
| `config.default_emphasize_audio` | `_preferences.emphasize_audio` [`renpy/common/00defaults.rpy:54-115`]() |
| `config.default_music_volume` | `_preferences.set_volume('music', ...)` [`renpy/common/00defaults.rpy:57-118`]() |
| `config.default_sfx_volume` | `_preferences.set_volume('sfx', ...)` [`renpy/common/00defaults.rpy:60-121`]() |
| `config.default_voice_volume` | `_preferences.set_volume('voice', ...)` [`renpy/common/00defaults.rpy:63-124`]() |

Volume conversions use the `_vol(n)` helper function [`renpy/common/00defaults.rpy:65-74`](), which handles quadratic volumes or decibel-range scaling depending on `config.quadratic_volumes`. `_apply_default_preferences()` [`renpy/common/00defaults.rpy:75-133`]() checks `persistent._set_preferences` to execute defaults only upon initial game launch.

Sources: [`renpy/common/00defaults.rpy:22-145`]()

---

## The `Preference` Action Factory

`Preference(name, value=None, range=None)` — [`renpy/common/00preferences.rpy:94-563`]() — is decorated with `@renpy.pure` and returns appropriate screen actions or values. Both `name` and `value` are normalized to lowercase.

### Key Helper Classes

- **`__DisplayAction`** — [`renpy/common/00preferences.rpy:25-65`]() — Computes and sets scaled physical window sizes via `renpy.set_physical_size()`.
- **`_DisplayReset`** — [`renpy/common/00preferences.rpy:83-92`]() — Triggers renderer resets by setting `renpy.display.interface.display_reset = True`.
- **`__ResetPreferences`** — [`renpy/common/00defaults.rpy:68-77`]() — Resets all preferences and re-executes default statements.

Sources: [`renpy/common/00preferences.rpy:22-158`]()

---

## Voice System

The voice system manages dialogue voice acting tracks independently of music and sound effects channels.

### Architecture & Key Functions

- `voice(filename, tag=None)` — [`renpy/common/00voice.rpy:87-117`]() — Formats and queues voice playback via `config.voice_filename_format`.
- `voice_sustain()` — [`renpy/common/00voice.rpy:120-131`]() — Sustains the active voice across interaction boundaries.
- `voice_replay()` / `voice_can_replay()` — [`renpy/common/00voice.rpy:133-152`] — Replays the last played voice clip.
- `VoiceInfo` — [`renpy/common/00voice.rpy:329-388`]() — Represents metadata for the current voice line.
- `voice_interact()` — [`renpy/common/00voice.rpy:450-521`]() — Invoked on every interaction via `config.start_interact_callbacks` to trigger playback.

**Diagram: Voice Subsystem Data Flow**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
    NL_VOICE["voice 'e_1001.ogg'"]
    NL_SUSTAIN["$ voice_sustain()"]
    end

    subgraph CodeEntity["Code Entity Space"]
    CE_VOICE["voice(filename, tag)\n renpy/common/00voice.rpy"]
    CE_INFO["VoiceInfo class\n renpy/common/00voice.rpy"]
    CE_INTERACT["voice_interact()\n config.start_interact_callbacks"]
    CE_SOUND["renpy.sound.play(..., channel='voice')"]
    end

    NL_VOICE --> CE_VOICE
    NL_SUSTAIN --> CE_VOICE
    CE_VOICE --> CE_INFO
    CE_INFO --> CE_INTERACT
    CE_INTERACT --> CE_SOUND
```

Sources: [`renpy/common/00voice.rpy:87-521`]()

---

## Self-Voicing and Text-to-Speech

Self-voicing leverages operating system speech synthesizers or external screen readers to read game text aloud. Implemented in [`renpy/display/tts.py`]().

### Screen Reader and Prism Integration

Ren'Py integrates with active screen readers (NVDA, JAWS, VoiceOver, Orca) via the **Prism library** [`sphinx/source/self_voicing.rst:48-59`]. 
- **Screen Reader Mode (`Shift+V`)**: Communicates directly with screen readers, routing announcements to speech and refreshable braille displays simultaneously.
- **Clipboard Mode (`Shift+C`)**: Copies voiced text to the clipboard [`sphinx/source/self_voicing.rst:60-68`].
- **Debug Mode (`Shift+Alt+V`)**: Displays spoken text on-screen [`sphinx/source/self_voicing.rst:69-74`].
- **Ctypes Backend**: [`renpy/display/tts.py:48-192`]() defines `_PrismConfig`, `_CtypesBackend`, and `_CtypesContext` to bind and manage Prism native libraries via `ctypes`.

### Key TTS Functions

| Function / Class | Purpose |
|---|---|
| `speak(s, translate, force)` | Public speech API [`renpy/display/tts.py`]() |
| `tts(s)` | Queues text strings for speech output [`renpy/display/tts.py`]() |
| `tick()` | Frame callback processing `tts_queue` via `config.tts_function` [`renpy/display/tts.py`]() |
| `alt(what, ...)` | Descriptive text narrator helper [`renpy/common/00accessibility.rpy:46-58`]() |

Sources: [`renpy/display/tts.py:1-202`ing](), [`sphinx/source/self_voicing.rst:1-165`]()

---

## Accessibility Features

### Font Transforms

Font transforms substitute standard fonts with accessibility-optimized alternatives like OpenDyslexic or DejaVu Sans [`renpy/common/00accessibility.rpy:73-124`].
- `_font_transform(font, base_font, charset)` — [`renpy/common/00accessibility.rpy:78-97`]() — Builds a `FontGroup` mapping Unicode ranges to specialized fonts, cached in `__font_transform_cache`.

### High Contrast & Mono Audio

- **High Contrast**: `_preferences.high_contrast = True` [`renpy/preferences.py:202`]() forces high contrast text rendering.
- **Mono Audio**: `_preferences.mono_audio = True` [`renpy/preferences.py:229`]() downmixes stereo output to mono for single-ear accessibility.

Sources: [`renpy/common/00accessibility.rpy:73-133`ing](), [`renpy/preferences.py:190-232`]()

---

## Renderer Selection Screen

[`renpy/common/00gltest.rpy`]() provides renderer configuration screens and performance testing.
- `_choose_renderer` screen [`renpy/common/00gltest.rpy:49-186`]() lets users select between Auto, GL2, ANGLE2, and GLES2 backends.
- `_gl_performance_test()` — [`renpy/common/00gltest.rpy:284-335`]() — runs startup benchmarks to detect software rendering fallbacks.

Sources: [`renpy/common/00gltest.rpy:28-335`]()

---

# Page: Character and Dialogue System

# Character and Dialogue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/character.py](renpy/character.py)
- [renpy/common/00compat.rpy](renpy/common/00compat.rpy)
- [renpy/common/00library.rpy](renpy/common/00library.rpy)
- [renpy/common/00nvl_mode.rpy](renpy/common/00nvl_mode.rpy)
- [renpy/common/00speechbubble.rpy](renpy/common/00speechbubble.rpy)
- [renpy/common/_developer/developer.rpym](renpy/common/_developer/developer.rpym)
- [renpy/config.py](renpy/config.py)
- [renpy/defaultstore.py](renpy/defaultstore.py)
- [renpy/display/anim.py](renpy/display/anim.py)
- [renpy/display/behavior.py](renpy/display/behavior.py)
- [renpy/display/core.py](renpy/display/core.py)
- [renpy/display/layout.py](renpy/display/layout.py)
- [renpy/display/transition.py](renpy/display/transition.py)
- [renpy/warp.py](renpy/warp.py)
- [sphinx/source/bubble.rst](sphinx/source/bubble.rst)
- [sphinx/source/changelog.rst](sphinx/source/changelog.rst)
- [sphinx/source/config.rst](sphinx/source/config.rst)
- [sphinx/source/developer_tools.rst](sphinx/source/developer_tools.rst)
- [sphinx/source/incompatible.rst](sphinx/source/incompatible.rst)
- [sphinx/source/nvl_mode.rst](sphinx/source/nvl_mode.rst)
- [sphinx/source/store_variables.rst](sphinx/source/store_variables.rst)

</details>



The Character and Dialogue system manages the creation, configuration, parsing, and display of character dialogue and narration in Ren'Py visual novels. This system handles the `Character` base class and its specialized variants (`ADVCharacter`, `NVLCharacter`, `BubbleCharacter`), dialogue text processing with specialized text tags (`{p}`, `{w}`, `{nw}`, `{fast}`), window management statements (`window show`, `window hide`, `window auto`), and `config.empty_window` behavior.

---

## 1. System Architecture & Code Mapping

The Character and Dialogue system bridges script-level dialogue execution with the rendering pipeline (`renpy/display/core.py`) and screen language system (`renpy/display/screen.py`). 

```mermaid
graph TD
    subgraph "Natural Language & Script Space"
        ScriptSay["Script Dialogue Statement<br/>('e \"Hello, world!\"')"]
        ScriptWindow["Window Statements<br/>('window show / hide / auto')"]
    end

    subgraph "Python Code Entity Space"
        CharacterClass["Character Class<br/>renpy/character.py"]
        ADVChar["ADVCharacter<br/>renpy/character.py"]
        NVLChar["NVLCharacter<br/>renpy/character.py"]
        BubbleChar["BubbleCharacter<br/>renpy/common/00speechbubble.rpy"]
        
        DialogueTags["DialogueTextTags<br/>renpy/character.py:98-205"]
        Callbacks["Callbacks Class<br/>renpy/character.py:41-96"]
        
        EmptyWindow["config.empty_window<br/>renpy/common/00library.rpy:139-182"]
        SayBehavior["SayBehavior<br/>renpy/display/behavior.py"]
    end

    ScriptSay --> CharacterClass
    CharacterClass --> ADVChar
    CharacterClass --> NVLChar
    CharacterClass --> BubbleChar
    CharacterClass --> DialogueTags
    CharacterClass --> Callbacks
    
    ScriptWindow --> EmptyWindow
    EmptyWindow --> ADVChar
    EmptyWindow --> NVLChar
    
    ADVChar --> SayBehavior
    NVLChar --> SayBehavior

    style CharacterClass fill:#none
    style DialogueTags fill:#none
    style EmptyWindow fill:#none
```
**Sources**: [renpy/character.py:1-205](), [renpy/common/00library.rpy:139-182](), [renpy/display/behavior.py:670-800]()

---

## 2. Character Base Class and Subclasses

In Ren'Py, the speaking entity is instantiated as a Python object representing a character. The core class hierarchy handles ADV, NVL, and speech bubble presentation modes.

### The `Character` Base Class
Defined in `renpy/character.py`, the `Character` class (often aliased or instantiated as `ADVCharacter`) stores configuration such as the character's display name, image tag, voice tag, window styles, prefix/suffix text, and callbacks [renpy/character.py:600-1000](). When a character object is called in script via `e "Hello"`, it invokes `__call__`, which packages the dialogue string, evaluates formatting arguments, runs pre-say callbacks, and passes control to `renpy.exports.say()`.

### `ADVCharacter` vs `NVLCharacter` vs `BubbleCharacter`
* **`ADVCharacter`**: The standard Adventure-style character display model. Dialogue is shown sequentially in a lower message window box defined by the `say` screen.
* **`NVLCharacter`**: The Novel-style character model. Dialogue accumulates vertically on screen in a scrolling text buffer managed by NVL mode functions (`renpy/common/00nvl_mode.rpy`).
* **`BubbleCharacter`**: A subclass designed for comic/speech-bubble dialogue placement, integrating with the speech bubble editor and dynamic positioning (`renpy/common/00speechbubble.rpy`).

```mermaid
graph LR
    subgraph "Code Hierarchy"
        Object["object"] --> Character["Character<br/>renpy/character.py"]
        Character --> ADVChar["ADVCharacter<br/>(Default ADV Mode)"]
        Character --> NVLChar["NVLCharacter<br/>(NVL Scrolling Mode)"]
        Character --> BubbleChar["BubbleCharacter<br/>renpy/common/00speechbubble.rpy"]
    end

    style Character fill:#none
    style ADVChar fill:#none
    style NVLChar fill:#none
    style BubbleChar fill:#none
```
**Sources**: [renpy/character.py:600-1100](), [renpy/common/00nvl_mode.rpy:1-100](), [renpy/common/00speechbubble.rpy:1-80]()

---

## 3. Dialogue Text Processing and Specialized Tags

Before text reaches the text rendering engine, dialogue strings pass through `DialogueTextTags`, which extracts control tags specific to dialogue timing and pausing [renpy/character.py:98-205]().

### Supported Dialogue Tags
* `{p}`: Pauses dialogue execution until player input, optionally taking a duration value (e.g., `{p=1.5}`) [renpy/character.py:147-153]().
* `{w}`: Waits for player input without clearing text, supporting duration parameters [renpy/character.py:147-153]().
* `{nw}`: No-wait tag; allows dialogue to advance automatically or chain without pausing for input [renpy/character.py:154-162]().
* `{fast}`: Clears all text processed prior to the tag and resets the start position for slow text and pauses [renpy/character.py:163-172]().
* `{done}`: Marks completion limits within segment displays [renpy/character.py:174-177]().

```mermaid
sequenceDiagram
    participant Script as "Script Dialogue"
    participant TextTags as "DialogueTextTags<br/>renpy/character.py:98"
    participant Regex as "TAG_RE Matcher<br/>renpy/character.py:36"
    participant Renderer as "Text Layout / Display"

    Script->>TextTags: Input string with {p}, {w}, {nw}, {fast}
    TextTags->>Regex: Scan for dialogue control tags
    Regex-->>TextTags: Extract pause_start, pause_delay, no_wait, fast flags
    TextTags-->>Renderer: Cleaned text + pause timing arrays
```
**Sources**: [renpy/character.py:35-205]()

---

## 4. Dialogue Display Pipeline and User Interaction

When a character speaks, the interaction loop coordinates between screen definitions, text rendering, and input handlers.

```mermaid
graph TD
    subgraph "Execution & Display Flow"
        CallChar["Character.__call__()<br/>renpy/character.py"] --> ParseTags["DialogueTextTags(what)<br/>renpy/character.py:98"]
        ParseTags --> ShowDisplaySay["show_display_say()<br/>renpy/character.py:323"]
        ShowDisplaySay --> ComputeProps["compute_widget_properties()<br/>renpy/character.py:270"]
        ComputeProps --> ShowScreen["renpy.show_screen('say')<br/>renpy/display/screen.py"]
        ShowScreen --> SayBehavior["SayBehavior.event()<br/>renpy/display/behavior.py:670"]
        SayBehavior --> CTC["CTCPauseHolder / Dismiss<br/>renpy/character.py:201"]
    end

    style CallChar fill:#none
    style ShowDisplaySay fill:#none
    style SayBehavior fill:#none
```
**Sources**: [renpy/character.py:201-400](), [renpy/display/behavior.py:670-800]()

---

## 5. Window Management Statements and `config.empty_window`

Ren'Py supports automated and manual management of the dialogue window frame via script statements (`window show`, `window hide`, `window auto`) and configuration callbacks.

### Window Management Statements
* `window show`: Forces the dialogue window to remain visible across interactions, even during non-dialogue statements (such as `image` or `python` statements).
* `window hide`: Explicitly hides the dialogue window.
* `window auto`: Enables automatic window management based on upcoming script statements (showing the window during `say` statements and hiding it during transitions or non-dialogue display statements).

### `config.empty_window`
When the dialogue window is shown via `window show` or `window auto` during a non-say statement (or when evaluating empty states), Ren'Py invokes `config.empty_window`. By default, this is bound to `_default_empty_window` in `renpy/common/00library.rpy` [renpy/common/00library.rpy:139-182]().

```python
init -1700 python:
    def _default_empty_window():
        who = None
        multiple = None
        try:
            scry = renpy.scry()
            window_hide = renpy.get_statement_name() == "window hide"

            if (scry.say or scry.menu_with_caption or store._window_next) and not window_hide:
                who = None
                for i in range(20):
                    if scry.say:
                        who = scry.who
                        multiple = scry.multiple
                        break
                    scry = scry.next()
                    if scry is None:
                        break
            else:
                who = _last_say_who
                who = renpy.eval_who(who)
        except Exception:
            pass

        if who is None:
            who = narrator

        if isinstance(who, NVLCharacter):
            nvl_show_core()
        elif not isinstance(store.narrator, NVLCharacter):
            store.narrator.empty_window(multiple=multiple)
        else:
            store._narrator.empty_window(multiple=multiple)

    config.empty_window = _default_empty_window
```
*Above: Implementation structure of `config.empty_window` default handler [renpy/common/00library.rpy:139-182]().*

**Sources**: [renpy/common/00library.rpy:139-182]()

---

## 6. Character Callbacks and Customization

Characters accept callback hooks via the `callback` argument, executed through the `Callbacks` container class [renpy/character.py:41-96](). These callbacks receive parameters detailing the dialogue state (`start`, `end`, `what`, `type`, `interact`) to enable custom audio triggers, lip-flap animations, or analytics logging during text display.

**Sources**: [renpy/character.py:41-96]()

---

# Page: Screen Definitions and Actions

# Screen Definitions and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/game/screens.rpy](gui/game/screens.rpy)
- [launcher/game/itch.rpy](launcher/game/itch.rpy)
- [renpy/common/00action_audio.rpy](renpy/common/00action_audio.rpy)
- [renpy/common/00action_control.rpy](renpy/common/00action_control.rpy)
- [renpy/common/00action_data.rpy](renpy/common/00action_data.rpy)
- [renpy/common/00action_file.rpy](renpy/common/00action_file.rpy)
- [renpy/common/00action_menu.rpy](renpy/common/00action_menu.rpy)
- [renpy/common/00action_other.rpy](renpy/common/00action_other.rpy)
- [renpy/common/00barvalues.rpy](renpy/common/00barvalues.rpy)
- [renpy/common/00gallery.rpy](renpy/common/00gallery.rpy)
- [renpy/common/00gamemenu.rpy](renpy/common/00gamemenu.rpy)
- [renpy/common/00inputvalues.rpy](renpy/common/00inputvalues.rpy)
- [renpy/common/00layout.rpy](renpy/common/00layout.rpy)
- [renpy/common/_layout/screen_yesno_prompt.rpym](renpy/common/_layout/screen_yesno_prompt.rpym)
- [renpy/display/focus.py](renpy/display/focus.py)
- [renpy/parameter.py](renpy/parameter.py)
- [sphinx/source/multiple.rst](sphinx/source/multiple.rst)
- [sphinx/source/screen_actions.rst](sphinx/source/screen_actions.rst)
- [sphinx/source/screen_special.rst](sphinx/source/screen_special.rst)
- [sphinx/source/thequestion.txt](sphinx/source/thequestion.txt)
- [testcases/game/mygallery.rpy](testcases/game/mygallery.rpy)
- [the_question/game/options.rpy](the_question/game/options.rpy)
- [the_question/game/screens.rpy](the_question/game/screens.rpy)
- [the_question/project.json](the_question/project.json)
- [tutorial/game/options.rpy](tutorial/game/options.rpy)
- [tutorial/game/screens.rpy](tutorial/game/screens.rpy)
- [tutorial/project.json](tutorial/project.json)

</details>



## Purpose and Scope

This page documents the built-in special screens that form Ren'Py's default user interface, the data action classes that connect screens to game state, the `BarValue` and `InputValue` classes that drive bar and input widgets, and the `Gallery` class for unlockable image collections.

For the Screen Language (SL2) parser and AST compilation, see [Screen Language](#2.2). For the `gui.*` configuration variables and the style system, see [GUI Configuration and Styles](#5.1). For save/load-specific file actions (`FileAction`, `FilePage`, etc.), see [Save and Load System](#6.1). For the `Character` and dialogue system that triggers the `say` and `nvl` screens, see [Character and Dialogue System](#5.4). For `Preference` actions and accessibility, see [Preferences and Accessibility](#5.3).

---

## Built-in Special Screens

Special screens are invoked by name at defined points in the engine's interaction flow. They are defined in `gui/game/screens.rpy` (the GUI template shipped with new projects). The engine matches them by name only; creators can redefine them entirely.

**Diagram: Special Screen Names to Code Definitions**

```mermaid
flowchart LR
    sayStmt["say statement"] --> sayDef["screen say(who, what)\ngui/game/screens.rpy"]
    inputFn["renpy.input()"] --> inputDef["screen input(prompt)\ngui/game/screens.rpy"]
    menuStmt["menu statement"] --> choiceDef["screen choice(items)\ngui/game/screens.rpy"]
    overlayList["config.overlay_screens"] --> qmDef["screen quick_menu()\ngui/game/screens.rpy"]
    engineStart["Engine startup"] --> mainDef["screen main_menu()\ngui/game/screens.rpy"]
    showMenuSave["ShowMenu('save')"] --> saveDef["screen save() -> file_slots(title)\ngui/game/screens.rpy"]
    showMenuPrefs["ShowMenu('preferences')"] --> prefsDef["screen preferences()\ngui/game/screens.rpy"]
    showMenuHistory["ShowMenu('history')"] --> histDef["screen history()\ngui/game/screens.rpy"]
    confirmFn["renpy.confirm()"] --> confirmDef["screen confirm(message, yes_action, no_action)\ngui/game/screens.rpy"]
    notifyFn["renpy.notify()"] --> notifyDef["screen notify(message)\ngui/game/screens.rpy"]
    nvlChar["NVLCharacter say"] --> nvlDef["screen nvl(dialogue, items)\ngui/game/screens.rpy"]
```
Sources: [gui/game/screens.rpy:98-116](), [gui/game/screens.rpy:174-186](), [gui/game/screens.rpy:207-212](), [gui/game/screens.rpy:238-264](), [gui/game/screens.rpy:352-378](), [sphinx/source/screen_special.rst:40-231]()

---

### In-Game Screens

#### `say` Screen

**Signature:** `screen say(who, what)`

The engine requires a `text` displayable with `id "what"` to exist in this screen; it uses this ID to manage the slow-text cursor, NOT advancement state, and `{w}` tag pausing. Optional IDs `"who"` and `"window"` allow `Character` style properties to be applied from the character object. The `namebox` window ID is conventionally registered via `config.character_id_prefixes`.

| Required ID | Purpose |
|---|---|
| `"what"` | Dialogue text; mandatory |
| `"who"` | Character name text; used to apply `Character` style |
| `"window"` | Dialogue window; used to apply `Character` window style |
| `"namebox"` | Name box container; registered in `config.character_id_prefixes` |

A `SideImage()` displayable is shown conditionally when `not renpy.variant("small")`.

Sources: [gui/game/screens.rpy:98-116](), [gui/game/screens.rpy:119-122]()

#### `input` Screen

**Signature:** `screen input(prompt)`

Must create an `input` displayable with `id "input"`. The engine passes keyword arguments from `renpy.input()` to this displayable through the ID mechanism. The `prompt` parameter is displayed as a preceding text displayable.

Sources: [gui/game/screens.rpy:174-196]()

#### `choice` Screen

**Signature:** `screen choice(items)`

`items` is a list of objects provided by the `menu` statement. Each item has:
- `.caption` — display string for the button
- `.action` — action executed when the button is activated

Sources: [gui/game/screens.rpy:207-212]()

#### `quick_menu` Screen

**Signature:** `screen quick_menu()`

Registered into `config.overlay_screens` so it appears as a persistent overlay during gameplay. Gated by the `quick_menu` store variable (defaulted to `True`). Provides `Rollback()`, `Skip()`, `QuickSave()`, `QuickLoad()`, `ShowMenu(...)`, and `Preference(...)` buttons.

Sources: [gui/game/screens.rpy:238-264]()

---

### Menu Framework Screens

#### `navigation` Screen

**Signature:** `screen navigation()`

Included via `use navigation` from both `main_menu` and `game_menu`. Conditionally shows `Start()`, `History`, `Save`, `Load`, `Preferences`, `EndReplay()`, `MainMenu()`, `About`, `Help`, and `Quit()` buttons depending on `main_menu`, `_in_replay`, and `renpy.variant()`.

Sources: [gui/game/screens.rpy:290-343]()

#### `main_menu` Screen

**Signature:** `screen main_menu()`

Uses `tag menu` to replace any other menu screen. Adds the `gui.main_menu_background` image, an overlay frame, and includes the `navigation` screen. Conditionally shows `config.name` and `config.version` text when `gui.show_name` is true.

Sources: [gui/game/screens.rpy:352-406]()

#### `game_menu` Screen

**Signature:** `screen game_menu(title, scroll=None, yinitial=0.0, spacing=0)`

A composable wrapper screen that all game menu subscreens use via `use game_menu(title):`. Provides the background, navigation frame, and a content frame. Child content is `transclude`d into the content frame. The `scroll` parameter controls the content frame's container:

| `scroll` value | Container |
|---|---|
| `None` | Direct `transclude` (no scrolling) |
| `"viewport"` | `viewport` with vertical scrollbars wrapping a `vbox` |
| `"vpgrid"` | `vpgrid` with vertical scrollbars |

Sources: [gui/game/screens.rpy:417-538]()

---

### Save/Load Screens

`screen save()` and `screen load()` both delegate to `screen file_slots(title)`. The `file_slots` screen uses `FilePageNameInputValue` for the editable page name field, and `FileAction(slot)` for save/load/delete per slot. Slot metadata is displayed using `FileScreenshot`, `FileTime`, and `FileSaveName`. Page navigation uses `FilePagePrevious()`, `FilePageNext()`, and `FilePage(n)`.

Sources: [renpy/common/00action_file.rpy:187-225](), [gui/game/screens.rpy:588-723]()

---

### `preferences` Screen

Organizes player settings into groups:

- **Radio buttons** (`Preference("display", "window")`, `Preference("display", "fullscreen")`) using `style_prefix "radio"`
- **Check buttons** (`Preference("skip", "toggle")`, `Preference("after choices", "toggle")`) using `style_prefix "check"`
- **Sliders** (`bar value Preference("text speed")`, `bar value Preference("music volume")`) using `style_prefix "slider"`

Platform visibility is controlled by `renpy.variant("pc")`, `renpy.variant("web")`, and `renpy.mobile`.

Sources: [gui/game/screens.rpy:733-881]()

---

### `history` Screen

Iterates `_history_list`, a list of history objects with `.who`, `.what`, and `.who_args` fields. Uses `renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)` to strip unsafe tags. The `gui.history_allow_tags` set defaults to `{"alt", "noalt", "rt", "rb", "art"}`. Set `predict False` on this screen to avoid slow prediction with large histories.

Sources: [gui/game/screens.rpy:893-933]()

---

### `confirm` Screen

**Signature:** `screen confirm(message, yes_action, no_action)`

Uses `modal True` to block input to underlying screens. Binds `"game_menu"` key to `no_action`. `zorder 200` keeps it above other screens.

Sources: [tutorial/game/screens.rpy:1176-1206]()

### `notify` Screen

**Signature:** `screen notify(message)`

Fades in using a `notify_appear` ATL transform, then hides itself after 3.25 seconds via a `timer` displayable. `zorder 100`.

Sources: [tutorial/game/screens.rpy:1295-1324]()

### `nvl` Screen

**Signature:** `screen nvl(dialogue, items=None)`

`dialogue` is the list of NVL entries, each with `.who`, `.what`, `.who_args`. `items` is a list of menu items for NVL menus. Uses `vpgrid` when `gui.nvl_height` is set (fixed-height rows), otherwise a scrollable `vbox`.

Sources: [tutorial/game/screens.rpy:1334-1344]()

---

## Screen Data Actions

Defined in `renpy/common/00action_data.rpy`. The system uses a mixin pattern: *Accessor* mixins define how to read and write a target; *Manager* mixins define what the new value should be. Concrete action classes inherit from one Accessor and one Manager.

**Diagram: Data Action Mixin Composition (00action_data.rpy)**

```mermaid
flowchart TD
    subgraph Accessors["Accessors (read/write target)"]
        Field["Field\n(object, field)"]
        Variable["Variable\n(store variable name)"]
        ScreenVariable["ScreenVariable\n(screen var name)"]
        LocalVariable["LocalVariable\n(local screen var)"]
        Dict["Dict\n(dict, key)"]
    end

    subgraph Managers["Managers (value logic)"]
        Set["Set\n(value=)"]
        Toggle["Toggle\n(bool flip or value/default)"]
        Cycle["Cycle\n(values=[...])"]
        Increment["Increment\n(amount=1)"]
    end

    Field --> SetField["SetField"]
    Field --> ToggleField["ToggleField"]
    Field --> CycleField["CycleField"]
    Field --> IncrementField["IncrementField"]

    Variable --> SetVariable["SetVariable"]
    Variable --> ToggleVariable["ToggleVariable"]
    Variable --> CycleVariable["CycleVariable"]
    Variable --> IncrementVariable["IncrementVariable"]

    ScreenVariable --> SetScreenVariable["SetScreenVariable"]
    ScreenVariable --> ToggleScreenVariable["ToggleScreenVariable"]
    ScreenVariable --> CycleScreenVariable["CycleScreenVariable"]
    ScreenVariable --> IncrementScreenVariable["IncrementScreenVariable"]

    LocalVariable --> SetLocalVariable["SetLocalVariable"]
    LocalVariable --> ToggleLocalVariable["ToggleLocalVariable"]
    LocalVariable --> CycleLocalVariable["CycleLocalVariable"]
    LocalVariable --> IncrementLocalVariable["IncrementLocalVariable"]

    Dict --> SetDict["SetDict"]
    Dict --> ToggleDict["ToggleDict"]
    Dict --> CycleDict["CycleDict"]
    Dict --> IncrementDict["IncrementDict"]
```
Sources: [renpy/common/00action_other.rpy:25-176]()

### Data Action Matrix

| | `Set` | `Toggle` | `Cycle` | `Increment` |
|---|---|---|---|---|
| **Variable** | `SetVariable` | `ToggleVariable` | `CycleVariable` | `IncrementVariable` |
| **ScreenVariable** | `SetScreenVariable` | `ToggleScreenVariable` | `CycleScreenVariable` | `IncrementScreenVariable` |
| **LocalVariable** | `SetLocalVariable` | `ToggleLocalVariable` | `CycleLocalVariable` | `IncrementLocalVariable` |
| **Field** | `SetField` | `ToggleField` | `CycleField` | `IncrementField` |
| **Dict** | `SetDict` | `ToggleDict` | `CycleDict` | `IncrementDict` |

**Accessor target semantics:**

| Accessor | Target | `name` format |
|---|---|---|
| `Variable` | Default store variable | Simple name `"points"` or dotted `"hero.strength"`, `"persistent.seen"` |
| `ScreenVariable` | Top-level calling screen's variable namespace | Variable name string |
| `LocalVariable` | Immediately enclosing `use`d screen's variable namespace | Variable name string |
| `Field` | Attribute on a Python object | `(object, "field_name")` |
| `Dict` | Key in a dict or index in a list | `(dict_or_list, key_or_index)` |

**`ScreenVariable` vs `LocalVariable`:** In a `use`d screen, `SetScreenVariable` targets the outermost screen's namespace; `SetLocalVariable` targets the `use`d screen's own namespace. Use `LocalVariable` for variables declared with `default` inside a `use`d screen block.

Sources: [renpy/common/00action_other.rpy:25-176](), [sphinx/source/screen_actions.rst:34-90]()

### Set Collection Actions

Three standalone actions operate on Python sets:

| Action | Constructor | Behavior |
|---|---|---|
| `AddToSet` | `(set, value)` | Adds `value` to `set` |
| `RemoveFromSet` | `(set, value)` | Removes `value` from `set` |
| `ToggleSetMembership` | `(set, value)` | Adds or removes; `get_selected()` reflects membership |

Sources: [sphinx/source/screen_actions.rst:90-120]()

---

## BarValue Implementations

Defined in `renpy/common/00barvalues.rpy`. A `BarValue` subclass is passed as the `value` property of a `bar`, `vbar`, or `hotbar` displayable. It must implement `get_adjustment()` returning a `ui.adjustment` object. Optional overrides: `periodic(st)` for time-driven updates, `replaces(other)` for state continuity across interactions, `get_style()` for bar style name resolution.

**Diagram: BarValue Class Hierarchy (00barvalues.rpy)**

```mermaid
classDiagram
    class BarValue {
        +get_adjustment()
        +periodic(st)
        +replaces(other)
        +get_style()
    }
    class StaticValue {
        +value
        +range
    }
    class AnimatedValue {
        +value
        +range
        +delay
        +old_value
        +start_time
    }
    class CallableValue {
        +_callable
        +range
        +delay
        +adjustment
    }
    class GenericValue["__GenericValue"] {
        +range
        +offset
        +step
        +force_step
        +max_is_zero
        +action
        +changed(value)
        +get_value()
        +set_value(value)
    }
    class DictValue {
        +dict
        +key
    }
    class FieldValue {
        +object
        +field
    }
    class VariableValue {
        +variable
    }
    class ScreenVariableValue {
        +variable
    }
    class LocalVariableValue {
        +variable
    }
    BarValue <|-- StaticValue
    BarValue <|-- AnimatedValue
    BarValue <|-- CallableValue
    BarValue <|-- GenericValue
    GenericValue <|-- DictValue
    GenericValue <|-- FieldValue
    FieldValue <|-- VariableValue
    GenericValue <|-- ScreenVariableValue
    ScreenVariableValue <|-- LocalVariableValue
```
Sources: [renpy/common/00barvalues.rpy:25-210]()

### BarValue Reference

| Class | Constructor Key Args | Adjustable | Description |
|---|---|---|---|
| `StaticValue` | `value`, `range` | No | Displays a fixed value |
| `AnimatedValue` | `value`, `range`, `delay`, `old_value` | No | Interpolates from `old_value` to `value` over `delay` seconds |
| `CallableValue` | `_callable`, `range`, `delay` | No | Calls `_callable()` every `delay` seconds |
| `DictValue` | `dict`, `key`, `range` | Yes | Reads/writes `dict[key]` |
| `FieldValue` | `object`, `field`, `range` | Yes | Reads/writes `getattr(object, field)` |
| `VariableValue` | `variable`, `range` | Yes | Reads/writes a store variable by dotted name string |
| `ScreenVariableValue` | `variable`, `range` | Yes | Reads/writes a screen variable by name |
| `LocalVariableValue` | `variable`, `range` | Yes | Reads/writes a local screen variable by name |

The `__GenericValue` base (parent of `DictValue`, `FieldValue`, `ScreenVariableValue`) accepts additional parameters:

| Parameter | Default | Effect |
|---|---|---|
| `max_is_zero` | `False` | Inverts scale so the displayed "zero" maps to the actual maximum |
| `offset` | `0` | Shifts the stored value; `min`/`max` kwargs set `offset` and `range` together |
| `step` | auto | Arrow-key step size; defaults to `range/10` |
| `force_step` | `False` | Rounds the value to a step multiple on change |
| `action` | `None` | Additional action called after the value changes |

Sources: [renpy/common/00barvalues.rpy:166-210]()

---

## InputValue Implementations

Defined in `renpy/common/00inputvalues.rpy`. An `InputValue` subclass is passed as the `value` property of an `input` displayable. It provides the current text value and manages edit state (editable vs. read-only). Every `InputValue` exposes three action factory methods: `Enable()`, `Disable()`, and `Toggle()`, which return `_InputValueAction` instances.

### `_InputValueAction`

An internal `Action` subclass wrapping the enable/disable/toggle operations. It uses `identity_fields = ["input_value"]` for equality comparison.

Sources: [renpy/common/00inputvalues.rpy:24-50]()

### Built-in InputValue Classes

| Class | Binds to | Constructor |
|---|---|---|
| `FieldInputValue` | A field on an object | `(object, field, default=None, returnable=False)` |
| `VariableInputValue` | A store variable name | `(variable, default=None, returnable=False)` |
| `ScreenVariableInputValue` | A screen variable name | `(variable, default=None, returnable=False)` |
| `FilePageNameInputValue` | The current save page name | `(pattern, auto, quick)` |

**`FilePageNameInputValue`** is used in `file_slots` to make the page name label an editable field. `pattern` is a format string for numbered pages (e.g., `_("Page {}")`); `auto` and `quick` are labels for the automatic and quick-save pages.

Sources: [renpy/common/00inputvalues.rpy:24-200](), [gui/game/screens.rpy:604-625]()

---

## Gallery Class

Defined in `renpy/common/00gallery.rpy`. `Gallery` manages a collection of named *buttons*, each containing one or more *images* (sets of displayables) with associated unlock conditions.

**Diagram: Gallery Internal Data Model (00gallery.rpy)**

```mermaid
classDiagram
    class Gallery {
        +transition
        +enter_transition
        +intra_transition
        +exit_transition
        +locked_button
        +hover_border
        +idle_border
        +unlocked_advance bool
        +navigation bool
        +span_buttons bool
        +slideshow_delay
        +slideshow bool
        +image_screen str
        +buttons dict
        +button_list list
        +button(name)
        +image(*displayables, **properties)
        +transform(*transforms)
        +unlock(*images)
        +condition(expression)
        +allprior()
        +unlock_image(*images)
        +Action(name)
        +make_button(name, unlocked, locked, ...)
        +show(index)
    }
    class GalleryButton["__GalleryButton"] {
        +gallery
        +index
        +images list
        +conditions list
        +check_unlock()
    }
    class GalleryImage["__GalleryImage"] {
        +gallery
        +displayables list
        +transforms list
        +conditions list
        +movie bool
        +show_properties dict
        +check_unlock(all_prior)
        +show(locked, index, count, first)
    }
    class GalleryUnlockCondition["__GalleryUnlockCondition"] {
        +images list
        +check(all_prior)
    }
    class GalleryArbitraryCondition["__GalleryArbitraryCondition"] {
        +condition str
        +check(all_prior)
    }
    class GalleryAllPriorCondition["__GalleryAllPriorCondition"] {
        +check(all_prior)
    }
    class GalleryAction["__GalleryAction"] {
        +gallery
        +index
        +__call__()
    }
    class GalleryToggleSlideshow["__GalleryToggleSlideshow"] {
        +gallery
        +__call__()
        +get_selected()
    }
    Gallery "1" --> "*" GalleryButton : "button_list"
    GalleryButton "1" --> "*" GalleryImage : "images"
    GalleryImage "1" --> "*" GalleryUnlockCondition : "conditions"
    GalleryImage "1" --> "*" GalleryArbitraryCondition : "conditions"
    GalleryImage "1" --> "*" GalleryAllPriorCondition : "conditions"
    GalleryButton "1" --> "*" GalleryUnlockCondition : "conditions"
    Gallery --> GalleryAction : "Action(name)"
    Gallery --> GalleryToggleSlideshow : "ToggleSlideshow()"
```
Sources: [renpy/common/00gallery.rpy:22-172]()

### Gallery Setup API

Calls to `Gallery` methods follow a sequential builder pattern. After `button(name)`, subsequent `image()`, `unlock()`, `condition()`, and `allprior()` calls attach to the most recently created button or image.

| Method | Attaches to | Description |
|---|---|---|
| `button(name)` | New `__GalleryButton` | Creates a named button and sets it as the current target |
| `image(*displayables, **props)` | Current button → new `__GalleryImage` | Adds a multi-displayable image; `movie=True` hides it during transitions |
| `transform(*transforms)` | Last `__GalleryImage` | Sets per-displayable transforms; `None` entries use `config.default_transform` |
| `unlock(*images)` | Current button or image | Adds `__GalleryUnlockCondition` requiring all named images to be seen |
| `condition(expression)` | Current button or image | Adds `__GalleryArbitraryCondition`; `expression` must be a string |
| `allprior()` | Current button or image | Adds `__GalleryAllPriorCondition` |
| `unlock_image(*images, **props)` | Current button | Calls `image()` then `unlock()` with the same args |
| `Action(name)` | — | Returns `__GalleryAction` that calls `show()` in a new context |
| `make_button(name, unlocked, locked, ...)` | — | Returns a `Button` displayable with hover/idle border and action |

Sources: [renpy/common/00gallery.rpy:123-172]()

### Unlock Conditions

All conditions for a `__GalleryImage` are checked sequentially. All must return `True` for the image to be considered unlocked.

| Class | `check(all_prior)` logic |
|---|---|
| `__GalleryUnlockCondition` | Returns `True` if all listed images pass `renpy.seen_image()` |
| `__GalleryArbitraryCondition` | Evaluates the stored Python expression string via `eval()` |
| `__GalleryAllPriorCondition` | Returns the `all_prior` argument (set by `show()` based on preceding images) |

Sources: [renpy/common/00gallery.rpy:24-50](), [renpy/common/00gallery.rpy:75-84]()

### Gallery Display

The `image_screen` attribute (default `"_gallery"`) names the screen used to render each image. The screen receives keyword arguments: `locked`, `displayables`, `index`, `count`, `gallery`. A default `_gallery` screen is defined at the bottom of `renpy/common/00gallery.rpy`. Set `gallery.image_screen = "my_screen"` to use a custom display screen per-gallery.

Sources: [renpy/common/00gallery.rpy:86-120]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/distribute_gui.rpy](launcher/game/distribute_gui.rpy)
- [launcher/game/installer.py](launcher/game/installer.py)
- [launcher/game/wavedash.rpy](launcher/game/wavedash.rpy)
- [pyproject.toml](pyproject.toml)
- [renpy/common/00updater.rpy](renpy/common/00updater.rpy)
- [renpy/loadsave.py](renpy/loadsave.py)
- [renpy/persistent.py](renpy/persistent.py)
- [renpy/savelocation.py](renpy/savelocation.py)
- [renpy/savetoken.py](renpy/savetoken.py)

</details>



This page serves as the parent section covering Ren'Py's data management subsystems: save and load orchestration, asset loading from archives and remote sources, internationalization and translation processing, and persistent data storage across sessions. 

For detailed technical references, refer to the respective child pages:
- [Save and Load System](#6.1)
- [Asset Loading and Archives](#6.2)
- [Translation System](#6.3)
- [Persistent Data and Revertable Objects](#6.4)

## Architecture Overview

The data management architecture coordinates game state persistence, resource loading, localization lookup, and session-persistent flags. The primary modules handle file serialization (`renpy/loadsave.py`), archive extraction and scanning (`renpy/loader.py`), persistent state management (`renpy/persistent.py`), and storage backend routing (`renpy/savelocation.py`).

### Data Management Subsystem Routing

```mermaid
graph TB
    subgraph DataManagementCodeSpace["Code Entity Space"]
        LS["renpy.loadsave<br/>save(), load(), SaveRecord"]
        SL["renpy.savelocation<br/>FileLocation, MultiLocation"]
        LD["renpy.loader<br/>load(), loadable(), ArchiveHandlers"]
        PS["renpy.persistent<br/>Persistent, find_changes()"]
        TK["renpy.savetoken<br/>sign_data(), verify_data()"]
    end

    subgraph SystemSpace["Natural Language Space"]
        SaveSys["Save & Load Pipeline"]
        StoreLoc["Storage Backends"]
        AssetMgr["Asset Loader & RPA Archives"]
        PersState["Persistent State & Preferences"]
        SecTok["Cryptographic Signatures"]
    end

    SaveSys --> LS
    StoreLoc --> SL
    AssetMgr --> LD
    PersState --> PS
    SecTok --> TK

    LS --> SL
    LS --> TK
    PS --> SL
```

Sources: [renpy/loadsave.py:1-199](), [renpy/savelocation.py:106-234](), [renpy/persistent.py:38-226](), [renpy/savetoken.py:81-122]()

---

## 6.1 Save and Load System

The save and load system serializes game execution states, variable stores, and rollback logs into compressed archive slots, validated via cryptographic tokens.

For complete details on save records, slot scanning, and file location handlers, see [Save and Load System](#6.1).

```mermaid
graph TB
    subgraph SaveLoadCodeSpace["Code Entity Space"]
        SaveFn["renpy.loadsave.save()"]
        RecCls["renpy.loadsave.SaveRecord"]
        LocCls["renpy.savelocation.FileLocation"]
        TokMod["renpy.savetoken.sign_data()"]
    end

    SaveFn --> RecCls
    RecCls --> TokMod
    RecCls --> LocCls
```

Sources: [renpy/loadsave.py:73-199](), [renpy/savelocation.py:106-222](), [renpy/savetoken.py:81-96]()

---

## 6.2 Asset Loading and Archives

The asset loading pipeline provides uniform file access across loose disk files, RPA archives, Android APK assets, and web progressive downloads.

For complete details on archive handlers, file open callbacks, and web remote asset resolution, see [Asset Loading and Archives](#6.2).

```mermaid
graph TB
    subgraph AssetCodeSpace["Code Entity Space"]
        LoadFn["renpy.loader.load()"]
        LoadableFn["renpy.loader.loadable()"]
        Handlers["renpy.loader.ArchiveHandlers"]
    end

    LoadFn --> Handlers
    LoadableFn --> Handlers
```

Sources: [renpy/loader.py:107-228]()

---

## 6.3 Translation System

The translation subsystem manages string translation mapping, script translation blocks, and language switching mechanics during runtime.

For complete details on script translation parsing, `ScriptTranslator`, `StringTranslator`, and export generation, see [Translation System](#6.3).

Sources: [renpy/persistent.py:54-56]()

---

## 6.4 Persistent Data and Revertable Objects

Persistent data management handles variables and configuration states that persist across different game launches, utilizing specialized revertable collections integrated with the rollback and save engines.

For complete details on the `Persistent` class, `MultiPersistent`, and revertable collection wrappers (`RevertableList`, `RevertableDict`, `RevertableSet`), see [Persistent Data and Revertable Objects](#6.4).

```mermaid
graph TB
    subgraph PersistentCodeSpace["Code Entity Space"]
        PersCls["renpy.persistent.Persistent"]
        FindChg["renpy.persistent.find_changes()"]
        SafeDp["renpy.persistent.safe_deepcopy()"]
    end

    PersCls --> FindChg
    FindChg --> SafeDp
```

Sources: [renpy/persistent.py:38-216]()

---

# Page: Save and Load System

# Save and Load System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/distribute_gui.rpy](launcher/game/distribute_gui.rpy)
- [launcher/game/installer.py](launcher/game/installer.py)
- [launcher/game/wavedash.rpy](launcher/game/wavedash.rpy)
- [pyproject.toml](pyproject.toml)
- [renpy/common/00action_audio.rpy](renpy/common/00action_audio.rpy)
- [renpy/common/00action_control.rpy](renpy/common/00action_control.rpy)
- [renpy/common/00action_file.rpy](renpy/common/00action_file.rpy)
- [renpy/common/00action_menu.rpy](renpy/common/00action_menu.rpy)
- [renpy/common/00action_other.rpy](renpy/common/00action_other.rpy)
- [renpy/common/00gamemenu.rpy](renpy/common/00gamemenu.rpy)
- [renpy/common/00layout.rpy](renpy/common/00layout.rpy)
- [renpy/common/00updater.rpy](renpy/common/00updater.rpy)
- [renpy/common/_layout/screen_yesno_prompt.rpym](renpy/common/_layout/screen_yesno_prompt.rpym)
- [renpy/display/focus.py](renpy/display/focus.py)
- [renpy/loadsave.py](renpy/loadsave.py)
- [renpy/persistent.py](renpy/persistent.py)
- [renpy/savelocation.py](renpy/savelocation.py)
- [renpy/savetoken.py](renpy/savetoken.py)
- [sphinx/source/multiple.rst](sphinx/source/multiple.rst)
- [sphinx/source/screen_special.rst](sphinx/source/screen_special.rst)
- [sphinx/source/thequestion.txt](sphinx/source/thequestion.txt)

</details>



The Save and Load System manages game state persistence in Ren'Py, enabling players to record their progress into structured save files and restore them later. This system handles high-level save/load invocation, zip-based packaging via `SaveRecord`, underlying disk and multi-directory abstractions (`FileLocation` and `MultiLocation`), directory scanning, focus preservation, and screen-level actions.

## Purpose and Scope

The core save and load mechanisms reside primarily in `renpy/loadsave.py` and `renpy/savelocation.py`, supported by action definitions in `renpy/common/00action_file.rpy` and focus utilities in `renpy/display/focus.py`. This document details the architectural flow from script-level or action-level function calls down to file system operations and metadata extraction.

Sources: `[renpy/loadsave.py:22-45]()`, `[renpy/savelocation.py:22-26]()`

## Core Save/Load Functions and SaveRecord Structure

When a save is triggered via `renpy.save()`, Ren'Py freezes the execution rollback log, creates an uncompressed `SaveRecord` instance, and delegates file writing to the active save location `[renpy/loadsave.py:131-199]()`.

```mermaid
graph TB
    subgraph "Natural Language & Entry"
        SaveCall["renpy.save()"]
        LoadCall["renpy.load()"]
    end
    
    subgraph "Code Entities"
        FreezeLog["renpy.game.log.freeze()"]
        Record["SaveRecord"]
        WriteFile["SaveRecord.write_file()"]
        ZipContainer["zipfile.ZipFile"]
        LoadImpl["renpy.load()"]
    end
    
    SaveCall --> FreezeLog
    FreezeLog --> Record
    Record --> WriteFile
    WriteFile --> ZipContainer
    
    LoadCall --> LoadImpl
```
Sources: `[renpy/loadsave.py:73-130]`, `[renpy/loadsave.py:131-199]()`

The `SaveRecord` class encapsulates the uncompressed components of a save file before writing them out as a standard ZIP container (`[renpy/loadsave.py:73-130]()`):
- `screenshot`: Binary PNG data representing the game view at save time.
- `extra_info`: A string stored as metadata (e.g., `_save_name`) `[renpy/loadsave.py:80-84]()`.
- `json`: Serialized JSON metadata containing runtime version and timestamps `[renpy/loadsave.py:80-84]()`.
- `log`: Pickled game state roots and rollback log `[renpy/loadsave.py:80-84]()`.

The `write_file(filename)` method writes these components into `filename` via `zipfile.ZipFile` with `zipfile.ZIP_DEFLATED`, appending cryptographic signatures generated by `renpy.savetoken.sign_data()` `[renpy/loadsave.py:88-129]()`.

Sources: `[renpy/loadsave.py:73-130]`, `[renpy/loadsave.py:131-199]()`

## Storage Architecture: FileLocation and MultiLocation

Save files are managed through save location objects that interface between Ren'Py and the underlying storage medium (`[renpy/savelocation.py:22-26]()`).

```mermaid
graph TB
    subgraph "Storage Managers"
        FileLoc["FileLocation"]
        MultiLoc["MultiLocation"]
    end
    
    subgraph "Code Methods"
        ScanMethod["scan()"]
        SaveMethod["save(slotname, record)"]
        FilenameMethod["filename(slotname)"]
        SyncMethod["sync()"]
    end
    
    FileLoc --> ScanMethod
    FileLoc --> SaveMethod
    FileLoc --> FilenameMethod
    FileLoc --> SyncMethod
    
    MultiLoc --> FileLoc
```
Sources: `[renpy/savelocation.py:106-234]()`

`FileLocation` manages a directory on disk (`[renpy/savelocation.py:106-113]()`):
- Initializes the directory via `os.makedirs()` and checks write permissions using a test file `[renpy/savelocation.py:115-134]()`.
- Maintains a mapping of slot names to file modification times (`mtimes`) `[renpy/savelocation.py:135-136]()`.
- `scan()` inspects the directory for added, modified, or removed save files, synchronizing cache states and clearing stale slots (`[renpy/savelocation.py:161-207]()`).
- `save(slotname, record)` delegates to `record.write_file()` and triggers filesystem synchronization (`[renpy/savelocation.py:208-222]()`).

`MultiLocation` wraps multiple location instances to aggregate save slots across primary and fallback storage directories.

Sources: `[renpy/savelocation.py:106-234]()`

## Focus Management During Saves

During interface interactions and save menus, focus is tracked via `renpy.display.focus` (`[renpy/display/focus.py:22-36]()`). Captured focus items (such as tooltips or hovered widgets) are stored in `focus_storage` (`[renpy/display/focus.py:36-62]()`). 

Captured focuses are intentionally ephemeral and are **not** persisted into save files or rollback logs (`[renpy/display/focus.py:47-47]()`). This ensures that UI hover states do not corrupt restored game contexts or reference destroyed displayable instances upon loading.

Sources: `[renpy/display/focus.py:36-87]()`

## Save/Load Screen Actions

Screen language actions defined in `renpy/common/00action_file.rpy` provide high-level hooks for buttons and interface elements to interact with the save/load system (`[renpy/common/00action_file.rpy:111-229]()`).

```mermaid
graph TB
    subgraph "Screen Actions"
        FileLoadable["FileLoadable"]
        FileUsedSlots["FileUsedSlots"]
        FileCurrentPage["FileCurrentPage"]
        ContinueAction["Continue"]
    end
    
    subgraph "Backend Calls"
        CanLoad["renpy.can_load()"]
        ListSlots["renpy.list_slots()"]
        NewestSlot["renpy.newest_slot()"]
        LoadFn["renpy.load()"]
    end
    
    FileLoadable --> CanLoad
    FileUsedSlots --> ListSlots
    ContinueAction --> NewestSlot
    ContinueAction --> LoadFn
```
Sources: `[renpy/common/00action_file.rpy:164-229]()`

Key action helper functions include:
- `FileCurrentPage()`: Returns the active save page string from persistent data (`[renpy/common/00action_file.rpy:187-195]()`).
- `FileUsedSlots(page, highest_first)`: Scans a save page using regular expression patterns via `renpy.list_slots()` to return a sorted list of populated file slots (`[renpy/common/00action_file.rpy:196-224]()`).
- `FileLoadable(name, page, slot)`: Checks whether a specific save slot exists and can be loaded (`[renpy/common/00action_file.rpy:226-229]()`).
- `Continue`: Locates the newest save slot via `renpy.newest_slot()` and invokes `renpy.load()` to resume progression from the main menu (`[renpy/common/00action_menu.rpy:143-180]()`).

Sources: `[renpy/common/00action_file.rpy:111-229]()`, `[renpy/common/00action_menu.rpy:143-180]()`

---

# Page: Asset Loading and Archives

# Asset Loading and Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribute.py](distribute.py)
- [launcher/game/distribute.rpy](launcher/game/distribute.rpy)
- [launcher/game/install.rpy](launcher/game/install.rpy)
- [launcher/game/options.rpy](launcher/game/options.rpy)
- [launcher/game/package_formats.rpy](launcher/game/package_formats.rpy)
- [launcher/game/web.rpy](launcher/game/web.rpy)
- [renpy.py](renpy.py)
- [renpy/common/000statements.rpy](renpy/common/000statements.rpy)
- [renpy/common/00build.rpy](renpy/common/00build.rpy)
- [renpy/display/im.py](renpy/display/im.py)
- [renpy/display/image.py](renpy/display/image.py)
- [renpy/display/module.py](renpy/display/module.py)
- [renpy/display/pgrender.py](renpy/display/pgrender.py)
- [renpy/display/render.pxd](renpy/display/render.pxd)
- [renpy/display/render.pyx](renpy/display/render.pyx)
- [renpy/display/scale.py](renpy/display/scale.py)
- [renpy/display/swdraw.py](renpy/display/swdraw.py)
- [renpy/display/viewport.py](renpy/display/viewport.py)
- [renpy/loader.py](renpy/loader.py)
- [renpy/webloader.py](renpy/webloader.py)
- [sphinx/source/build.rst](sphinx/source/build.rst)

</details>



The asset loading system manages file discovery, loading, and caching from multiple sources including local filesystems, RPA archives, Android APKs, and remote web resources. The system is implemented in `renpy/loader.py` and provides a unified interface for accessing assets regardless of their storage location.

For save data management, see [Save and Load System](6.1). For translation file handling, see [Translation System](6.3).

## Core Architecture

The asset loading system centers around the `load()` function at `[renpy/loader.py:693-709]()`, which implements a callback-based loading pipeline. The system maintains several key global data structures defined in `[renpy/loader.py]()`:

- **File indexes**: `game_files` (line 309), `common_files` (line 306), and `arc_files` (line 303) lists containing discovered assets.
- **Cache maps**: `loadable_cache` (line 312) and `lower_map` (line 107) for performance optimization.
- **Archive registry**: `archives` (line 104) list with loaded RPA file indexes.
- **Callback system**: `file_open_callbacks` (line 521) list for extensible loading sources.
- **Remote files**: `remote_files` (line 315) dict for web progressive download tracking.

Sources: `[renpy/loader.py:104-112]`, `[renpy/loader.py:303-315]`, `[renpy/loader.py:521-521]`, `[renpy/loader.py:693-709]()`

---

## Scan Phase and File Discovery

The scan phase bootstraps file discovery across local directories, archives, APKs, and web remote files. This is coordinated by `index_files()` and `scandirfiles()`.

### Code Entity Bridge: Scan and Indexing Phase
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:Bootstrap"
    Boot["BootstrapAndIndexing"]
    end

    subgraph "CodeEntitySpace:renpy/loader.py"
    IndexFiles["index_files()"]
    ScanDirFiles["scandirfiles()"]
    IndexArchives["index_archives()"]
    FindApks["find_apks()"]
    ScandirCallbacks["scandirfiles_callbacks"]
    AddFile["add(dn, fn, files, seen)"]
    GameFiles["game_files[]"]
    CommonFiles["common_files[]"]
    ArcFiles["arc_files[]"]
    Tree["tree{}"]
    LowerMap["lower_map{}"]
    end

    Boot --> IndexFiles
    IndexFiles --> ScanDirFiles
    IndexFiles --> IndexArchives
    ScanDirFiles --> ScandirCallbacks
    ScandirCallbacks --> AddFile
    AddFile --> GameFiles
    AddFile --> CommonFiles
    AddFile --> ArcFiles
    AddFile --> Tree
    IndexFiles --> LowerMap
    IndexFiles --> FindApks
```
Sources: `[renpy/loader.py:235-257]`, `[renpy/loader.py:328-371]`, `[renpy/loader.py:259-283]`, `[renpy/loader.py:69-101]()`

The `scandirfiles()` function at `[renpy/loader.py:328-371]()` iterates through `scandirfiles_callbacks` to aggregate files into `game_files`, `common_files`, and `arc_files`, while building the hierarchical `tree` lookup structure.

Sources: `[renpy/loader.py:328-371]()`

---

## File Loading Pipeline

The asset loading process follows a structured callback pipeline that attempts multiple sources in priority order:

### Code Entity Bridge: File Loading Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace:AssetLoading"
    LoadReq["LoadRequest"]
    end

    subgraph "CodeEntitySpace:renpy/loader.py"
    Load["load(name, directory, tl)"]
    GetPrefixes["get_prefixes(directory, tl)"]
    LoadCore["load_core(fn)"]
    CbOpen["file_open_callbacks[]"]
    CbFile["load_from_file_open_callback()"]
    CbFS["load_from_filesystem()"]
    CbArc["load_from_archive()"]
    CbAPK["load_from_apk()"]
    CbRemote["load_from_remote_file()"]
    Transfn["transfn(name)"]
    OpenIO["open_file(fn, 'rb')"]
    end

    LoadReq --> Load
    Load --> GetPrefixes
    GetPrefixes --> LoadCore
    LoadCore --> CbOpen
    CbOpen --> CbFile
    CbFile --> CbFS
    CbFS --> CbArc
    CbArc --> CbAPK
    CbAPK --> CbRemote
    CbFS --> Transfn
    Transfn --> OpenIO
```
Sources: `[renpy/loader.py:521-650]`, `[renpy/loader.py:666-709]`, `[renpy/loader.py:779-797]()`

The `load()` function at `[renpy/loader.py:693-709]()` builds search paths using `get_prefixes()` at `[renpy/loader.py:666-690]()`, then `load_core()` iterates through `file_open_callbacks` (defined at `[renpy/loader.py:521]`) until a callback returns a valid file-like stream.

Sources: `[renpy/loader.py:521-521]`, `[renpy/loader.py:666-690]`, `[renpy/loader.py:693-709]()`

---

## RPA Archive System

Ren'Py supports three RPA archive formats through handler classes defined in `[renpy/loader.py]()`:

| Handler Class | Line | Header Signature | Archive Format | Index Structure |
|---------------|------|------------------|----------------|-----------------|
| `RPAv3ArchiveHandler` | 137-182 | `b"RPA-3.0 "` | XOR obfuscation with key + offset | `{filename: [(offset^key, dlen^key, start_bytes)]}` |
| `RPAv2ArchiveHandler` | 184-210 | `b"RPA-2.0 "` | Zlib compressed index | `{filename: [(offset, dlen)]}` |  
| `RPAv1ArchiveHandler` | 212-233 | `b"\x78\x9c"` | Legacy format | Direct zlib-compressed pickle |

### Archive Index Loading Flow

```mermaid
graph TD
    IndexArchives["index_archives()<br/>line 259"] --> ArcFiles["arc_files[]<br/>line 303"]
    ArcFiles --> Sort["arc_files.sort()<br/>line 264"]
    Sort --> Open["open(fn, 'rb')"]
    Open --> Peek["f.read(peek)<br/>Read header bytes"]
    Peek --> Match["Match header in handlers"]
    Match --> ReadIndex["handler.read_index(f)<br/>line 153"]
    
    subgraph "RPAv3 read_index() line 153"
        ParseHeader["Parse 40-byte header<br/>offset + key"] --> SeekIndex["f.seek(offset)"]
        SeekIndex --> Decompress["zlib.decompress(f.read())"]
        Decompress --> Unpickle["loads(decompressed)"]
        Unpickle --> Deobfuscate["XOR offset^key, dlen^key"]
    end

    ReadIndex --> ParseHeader
    Deobfuscate --> Archives["archives[]<br/>line 104"]
```
Sources: `[renpy/loader.py:137-233]`, `[renpy/loader.py:259-283]()`

When `load_from_archive()` at `[renpy/loader.py:571-608]()` locates a file in an archive index, it leverages `RWopsIO` to stream bytes directly from the archive container.

Sources: `[renpy/loader.py:571-608]()`

---

## Web Progressive Loading & APK Asset Loading

### Web Remote File Loading
On web platforms, progressive download is managed via `renpy/webloader.py` and file descriptors registered in `remote_files` (line 315). When `load_from_remote_file()` at `[renpy/loader.py:636-644]()` encounters a virtual remote file, it raises a `DownloadNeeded` exception triggering an asynchronous `XMLHttpRequest` via `renpy.webloader`.

```mermaid
graph TD
    LoadRemote["load_from_remote_file(name)<br/>line 636"] --> CheckRemote["Check remote_files{}<br/>line 315"]
    CheckRemote --> RaiseDownload["raise DownloadNeeded(relpath, rtype, size)<br/>renpy/webloader.py:156"]
    RaiseDownload --> Enqueue["enqueue(relpath, rtype)<br/>renpy/webloader.py:178"]
    Enqueue --> Queue["queue[]"]
    Queue --> Process["process_downloaded_resources()<br/>line 204"]
    Process --> Complete["Download Complete -> Flush Cache"]
```
Sources: `[renpy/loader.py:636-644]`, `[renpy/webloader.py:156-201]()`

### APK Asset Loading
On Android deployments, `find_apks()` at `[renpy/loader.py:69-101]()` detects package APKs (`game_apks`, `split_apks`) and registers `android.apk.APK` handlers. `load_from_apk()` at `[renpy/loader.py:614-633]()` searches these mounted APK asset directories (`assets/x-game/`, `assets/renpy/common/`) to load game scripts and media files directly from APK containers.

Sources: `[renpy/loader.py:69-101]`, `[renpy/loader.py:614-633]()`

---

## File Existence and Caching

The system provides efficient file existence checking through `loadable()` and `loadable_core()`.

```mermaid
graph TD
    Loadable["loadable(name, tl=True, directory=None)<br/>line 750"] --> LoadableCore["loadable_core(prefix + name)<br/>line 712"]
    LoadableCore --> LowerMap["lower_map.get()<br/>line 717"]
    LowerMap --> CacheCheck["loadable_cache.get()<br/>line 719"]
    CacheCheck -->|Miss| Sources["Check Transfn, APK, Archives, Remote"]
    Sources --> UpdateCache["loadable_cache[name] = result<br/>line 724"]
    UpdateCache --> Return["Return True/False"]
    CacheCheck -->|Hit| Return
```
Sources: `[renpy/loader.py:712-760]()`

- **Case-Insensitive Mapping**: `lower_map` (`[renpy/loader.py:107]()`) maps normalized lowercase names to exact case variants.
- **Loadable Cache**: `loadable_cache` caches existence results to minimize disk I/O overhead during game execution.
- **File Hashing**: `get_hash()` (`[renpy/loader.py:803-831]()`) computes Adler-32 checksums for cache invalidation and updates.

Sources: `[renpy/loader.py:107-107]`, `[renpy/loader.py:712-760]`, `[renpy/loader.py:803-831]()`

---

## Configuration Integration

Asset loading behavior is configured via namespace variables in `config`:

| Variable | Purpose | Default |
|----------|---------|---------|
| `config.searchpath` | Directories to search for assets | `["game", "common"]` |
| `config.search_prefixes` | Prefixes for localized assets | `[""]` |
| `config.force_archives` | Prefer archives over filesystem | `False` |
| `config.file_open_callback` | Custom file opening hook | `None` |
| `config.loadable_callback` | Custom existence check | `None` |

Sources: `[renpy/loader.py:533-536]`, `[renpy/loader.py:655-679]`, `[renpy/loader.py:742-744]()`

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/add_file.rpy](launcher/game/add_file.rpy)
- [launcher/game/tl/russian/common.rpy](launcher/game/tl/russian/common.rpy)
- [launcher/game/tl/russian/developer.rpy](launcher/game/tl/russian/developer.rpy)
- [launcher/game/tl/russian/error.rpy](launcher/game/tl/russian/error.rpy)
- [launcher/game/tl/russian/gui.rpy](launcher/game/tl/russian/gui.rpy)
- [launcher/game/tl/russian/launcher.rpy](launcher/game/tl/russian/launcher.rpy)
- [launcher/game/tl/russian/obsolete.rpy](launcher/game/tl/russian/obsolete.rpy)
- [launcher/game/tl/russian/options.rpy](launcher/game/tl/russian/options.rpy)
- [launcher/game/tl/russian/screens.rpy](launcher/game/tl/russian/screens.rpy)
- [launcher/game/tl/russian/script.rpym](launcher/game/tl/russian/script.rpym)
- [launcher/game/tl/spanish/common.rpy](launcher/game/tl/spanish/common.rpy)
- [launcher/game/tl/spanish/developer.rpy](launcher/game/tl/spanish/developer.rpy)
- [launcher/game/tl/spanish/error.rpy](launcher/game/tl/spanish/error.rpy)
- [launcher/game/tl/spanish/gui.rpy](launcher/game/tl/spanish/gui.rpy)
- [launcher/game/tl/spanish/launcher.rpy](launcher/game/tl/spanish/launcher.rpy)
- [launcher/game/tl/spanish/obsolete.rpy](launcher/game/tl/spanish/obsolete.rpy)
- [launcher/game/tl/spanish/options.rpy](launcher/game/tl/spanish/options.rpy)
- [launcher/game/tl/spanish/screens.rpy](launcher/game/tl/spanish/screens.rpy)
- [launcher/game/tl/spanish/script.rpym](launcher/game/tl/spanish/script.rpym)
- [launcher/game/translations.rpy](launcher/game/translations.rpy)
- [renpy/minstore.py](renpy/minstore.py)
- [renpy/pyanalysis.py](renpy/pyanalysis.py)
- [renpy/revertable.py](renpy/revertable.py)
- [renpy/translation/__init__.py](renpy/translation/__init__.py)
- [renpy/translation/dialogue.py](renpy/translation/dialogue.py)
- [renpy/translation/extract.py](renpy/translation/extract.py)
- [renpy/translation/generation.py](renpy/translation/generation.py)
- [renpy/translation/merge.py](renpy/translation/merge.py)
- [renpy/translation/scanstrings.py](renpy/translation/scanstrings.py)
- [tutorial/game/tl/spanish/indepth_character.rpy](tutorial/game/tl/spanish/indepth_character.rpy)
- [tutorial/game/tl/spanish/indepth_displayables.rpy](tutorial/game/tl/spanish/indepth_displayables.rpy)
- [tutorial/game/tl/spanish/indepth_minigame.rpy](tutorial/game/tl/spanish/indepth_minigame.rpy)
- [tutorial/game/tl/spanish/indepth_style.rpy](tutorial/game/tl/spanish/indepth_style.rpy)
- [tutorial/game/tl/spanish/indepth_text.rpy](tutorial/game/tl/spanish/indepth_text.rpy)
- [tutorial/game/tl/spanish/indepth_transitions.rpy](tutorial/game/tl/spanish/indepth_transitions.rpy)
- [tutorial/game/tl/spanish/screens.rpy](tutorial/game/tl/spanish/screens.rpy)
- [tutorial/game/tl/spanish/script.rpy](tutorial/game/tl/spanish/script.rpy)
- [tutorial/game/tl/spanish/tutorial_atl.rpy](tutorial/game/tl/spanish/tutorial_atl.rpy)
- [tutorial/game/tl/spanish/tutorial_screen_displayables.rpy](tutorial/game/tl/spanish/tutorial_screen_displayables.rpy)
- [tutorial/game/tl/spanish/tutorial_screens.rpy](tutorial/game/tl/spanish/tutorial_screens.rpy)

</details>



The Translation System provides internationalization (i18n) and localization (l10n) support for Ren'Py games. It manages translatable dialogue, UI strings, language-specific code execution, extraction/merging toolchains, launcher translation interfaces, and bundled translations.

For asset loading and distribution, see [Asset Loading and Archives](#6.2). For character dialogue management, see [Character and Dialogue System](#5.4).

## System Architecture

The translation system operates through two primary subsystems: script translation for dialogue and translatable game content, and string translation for UI text and arbitrary strings.

```mermaid
graph TD
    subgraph "TranslationCore"
        ST["ScriptTranslator<br/>renpy/translation/__init__.py"]
        STL["StringTranslator<br/>per-language"]
    end
    
    subgraph "ScriptTranslation"
        DTrans["default_translates<br/>dict"]
        LTrans["language_translates<br/>dict"]
        TBlocks["translate blocks<br/>AST nodes"]
    end
    
    subgraph "StringTranslation" 
        SDict["translations<br/>dict[str, str]"]
        SLoc["translation_loc<br/>dict"]
        UStrs["unknown<br/>list"]
    end
    
    subgraph "LanguageManagement"
        LC["change_language()<br/>renpy/translation/__init__.py"]
        LL["lookup_translate()<br/>renpy/translation/__init__.py"]
        LI["language init<br/>blocks"]
    end
    
    subgraph "GenerationTools"
        Gen["generation.py<br/>translate command"]
        Scan["scanstrings.py<br/>string scanning"]
        Ext["extract.py<br/>extract command"]
        Mer["merge.py<br/>merge command"]
    end
    
    ST --> DTrans
    ST --> LTrans
    ST --> STL
    STL --> SDict
    STL --> SLoc
    STL --> UStrs
    
    LC --> ST
    LL --> ST
    LL --> STL
    
    Gen --> ST
    Scan --> Gen
    Ext --> STL
    Mer --> STL
```

**Translation System Architecture**

The `ScriptTranslator` class serves as the central coordinator, maintaining mappings of translation identifiers to translation nodes and managing `StringTranslator` instances for each language [renpy/translation/__init__.py:66-104]().

Key `ScriptTranslator` methods:

| Method | Purpose |
|--------|---------|
| `take_translates(nodes)` | Ingests translation nodes from a parsed script file [renpy/translation/__init__.py:120-186]() |
| `chain_translates()` | Links language-specific translate blocks into the AST execution chain [renpy/translation/__init__.py:188-275]() |
| `lookup_translate(identifier, alternate)` | Returns the appropriate AST node for the current language |
| `get_translate_info(identifier, language)` | Returns a `TranslateInfo` object [renpy/translation/__init__.py:41-63]() |
| `count_translates()` | Returns total number of dialogue blocks [renpy/translation/__init__.py:113-118]() |

Sources: [renpy/translation/__init__.py:66-275](), [renpy/translation/__init__.py:518-587]()

---

## Script Translation

Script translation handles dialogue, menu options, and other translatable game statements by assigning unique identifiers and maintaining language-specific versions.

```mermaid
graph LR
    subgraph "ScriptParsing"
        AST["AST Nodes<br/>Say, Menu, etc."]
        Rest["Restructurer<br/>renpy/translation/__init__.py"]
        TNodes["Translate Nodes<br/>TranslateSay"]
    end
    
    subgraph "TranslationStorage"
        DefT["default_translates<br/>identifier -> node"]
        LangT["language_translates<br/>(identifier, lang) -> node"]
    end
    
    subgraph "RuntimeLookup"
        Lookup["lookup_translate()<br/>identifier, language"]
        Node["Translation Node<br/>AST execution"]
    end
    
    AST --> Rest
    Rest --> TNodes
    TNodes --> DefT
    TNodes --> LangT
    
    Lookup --> DefT
    Lookup --> LangT
    Lookup --> Node
```

**Script Translation Flow**

The `Restructurer` class processes the AST during script compilation, wrapping translatable statements in `Translate` nodes and assigning MD5-based identifiers.

### Translation Identifiers

Translation identifiers are generated using MD5 hashes of the translatable content combined with contextual information:

| Component | Purpose | Example |
|-----------|---------|---------|
| Label context | Provides namespace | `start_` |
| Content hash | MD5 of say statement text (first 8 hex digits) | `3b4c7d8f` |
| Collision suffix | Handles duplicate hashes | `_1`, `_2` |

The identifier generation process is handled by `Restructurer.unique_identifier` and `Restructurer.create_translate`. A say statement's explicit `id` clause overrides the generated identifier.

Sources: [renpy/translation/__init__.py:317-335](), [renpy/translation/__init__.py:337-382]()

### TranslateInfo

`TranslateInfo` [renpy/translation/__init__.py:41-63]() is a data class returned by `ScriptTranslator.get_translate_info()` and `renpy.get_translation_info()`. It provides read access to metadata about a specific translation:

| Attribute | Type | Description |
|-----------|------|-------------|
| `language` | `str \| None` | Language of the translation, or `None` for default |
| `identifier` | `str` | Translation identifier |
| `filename` | `str` | Source file containing the translation node |
| `linenumber` | `int` | Line number of the translation node |
| `source` | `list[str]` | List of `get_code()` results for each statement in the block |

Sources: [renpy/translation/__init__.py:41-63](), [renpy/translation/__init__.py:895-947]()

### Translation Node Types

Each node type serves specific translation needs:
- `TranslateSay`: Optimized for single dialogue lines [renpy/translation/__init__.py:52-54]()
- `Translate`: General container for multiple statements [renpy/translation/__init__.py:164-182]()
- `TranslateBlock`/`TranslateEarlyBlock`: Language initialization code [renpy/translation/__init__.py:89-96]()
- `TranslatePython`: Language-specific Python execution [renpy/translation/__init__.py:97-100]()

Sources: [renpy/translation/__init__.py:120-186](), [renpy/translation/__init__.py:384-418]()

---

## String Translation

String translation provides runtime translation of UI text and arbitrary strings through the `_()` function and related mechanisms.

```mermaid
graph TD
    subgraph "StringSources"
        UI["UI Strings<br/>_('text')"]
        Scan["Scanned Strings<br/>scanstrings.py"]
        Add["Additional Strings<br/>callbacks"]
    end
    
    subgraph "StringTranslator"
        Trans["translations<br/>dict[str, str]"]
        Loc["translation_loc<br/>source tracking"]
        Unk["unknown<br/>missing translations"]
    end
    
    subgraph "TranslationProcess"
        Lookup["translate()<br/>method"]
        Tags["Tag Processing<br/>{#...} removal"]
        Output["Translated String"]
    end
    
    UI --> Trans
    Scan --> Trans
    Add --> Trans
    
    Lookup --> Trans
    Lookup --> Tags
    Tags --> Output
    
    Trans --> Loc
    Trans --> Unk
```

**String Translation Process**

The `StringTranslator` class maintains a dictionary mapping original strings to translated versions, with source location tracking for development tools.

### String Collection

Translatable strings are identified through multiple mechanisms:

| Function | Pattern | Behavior |
|----------|---------|----------|
| `_()` | `_("text")` | Returns string unchanged; marks it for extraction. Translated lazily when displayed by text displayables [renpy/minstore.py:90-98]() |
| `__()` | `__("text")` | Alias for `translate_string`; immediately translates into current language at call time [renpy/minstore.py:101]() |
| `___()` | `___("text")` | Immediately translates with text interpolation using caller's local scope [renpy/minstore.py:102]() |
| `_p()` | `_p("text")` | Paragraph-reformats a multi-line string and marks it as translatable [renpy/minstore.py:105-136]() |
| AST scanning | `get_translation_strings()` | Automatic extraction from AST nodes during script compilation |

Sources: [renpy/translation/scanstrings.py:33-41](), [renpy/minstore.py:90-136]()

### encode_say_string

`encode_say_string(s)` [renpy/translation/__init__.py:277-287]() converts a Python string into the format used by Ren'Py `say` statements in generated `.rpy` files. It escapes backslashes, newlines, double quotes, and runs of spaces, wrapping the result in double quotes.

Sources: [renpy/translation/__init__.py:277-287]()

---

## Language Management

Language switching involves executing language-specific initialization code and updating the runtime translation context.

```mermaid
graph TD
    subgraph "LanguageSwitchProcess"
        Switch["change_language()<br/>renpy/translation/__init__.py"]
        Backup["Style Backup<br/>style.backup()"]
        Clean["Store Cleaning<br/>translate_clean_stores"]
        Init["Language Init<br/>python/blocks"]
        Rebuild["Style Rebuild<br/>style.rebuild()"]
    end
    
    subgraph "TranslationBlocks"
        TPy["TranslatePython<br/>code execution"]
        TEarly["TranslateEarlyBlock<br/>pre-init"]
        TBlock["TranslateBlock<br/>post-init"]
        Callbacks["Language Callbacks<br/>config callbacks"]
    end
    
    subgraph "RuntimeContext"
        Ctx["Game Context<br/>contexts[-1]"]
        TID["translate_identifier<br/>current block"]
        TLang["translate_language<br/>active language"]
    end
    
    Switch --> Backup
    Switch --> Clean
    Switch --> Init
    Switch --> Rebuild
    
    Init --> TPy
    Init --> TEarly  
    Init --> TBlock
    Init --> Callbacks
    
    Switch --> Ctx
    Ctx --> TID
    Ctx --> TLang
```

**Language Management Process**

### Language Initialization Order

The translation system supports initialization ordering executed inside `change_language`:
1. `TranslatePython` blocks
2. `TranslateEarlyBlock` (new context)
3. `config.language_callbacks`
4. Deferred styles
5. `TranslateBlock` (new context)

After initialization, `change_language` calls `renpy.exports.free_memory()`, `renpy.style.rebuild()`, and `renpy.display.tts.init()`. If the language changed, `renpy.exports.block_rollback()` is invoked [renpy/translation/__init__.py:711-861]().

Sources: [renpy/translation/__init__.py:711-861]()

---

## Translation File Generation, Extraction, and Merging

Translation files are generated, extracted, and merged via automated scripts in `renpy/translation/generation.py`, `renpy/translation/extract.py`, and `renpy/translation/merge.py`.

```mermaid
graph TD
    subgraph "GenerationTools"
        Gen["generation.py<br/>write_translates()"]
        Ext["extract.py<br/>DialogueFile"]
        Mer["merge.py<br/>JSON merge"]
    end
    
    subgraph "FileCache"
        Open["open_tl_file()<br/>tl_file_cache"]
        Write["Write rpy / Todo"]
    end
    
    Gen --> Open
    Open --> Write
    Ext --> Write
    Mer --> Write
```

**Generation and Merging Pipeline**

- **Generation (`generation.py`)**: Traverses `translator.file_translates` and writes missing translation blocks to `game/tl/<language>/<file>.rpy` using cached file handles in `open_tl_file()` [renpy/translation/generation.py:86-215]().
- **Extraction (`extract.py`)**: Extracts dialogue and translatable strings into tab-delimited files (`.tab`) or JSON for external translation tools [renpy/translation/dialogue.py:171-249]().
- **Merging (`merge.py`)**: Merges external JSON/tab-delimited translations back into `.rpy` files.

Sources: [renpy/translation/generation.py:86-215](), [renpy/translation/dialogue.py:171-249]()

---

## Launcher Translation UI and Bundled Translations

The Ren'Py launcher features a built-in translation UI defined in `launcher/game/translations.rpy` that allows developers to manage translation languages, generate translation files, extract strings, and merge translations.

```mermaid
graph TD
    subgraph "LauncherTranslationUI"
        Screen["translate screen<br/>launcher/game/translations.rpy"]
        LangInput["translate_language input<br/>FieldInputValue"]
        GenBtn["Generate Translations<br/>Jump generate_translations"]
        ExtBtn["Extract String Translations<br/>Jump extract_strings"]
        MerBtn["Merge String Translations<br/>Jump merge_strings"]
    end
    
    subgraph "BundledTranslations"
        Spanish["launcher/game/tl/spanish/<br/>launcher.rpy, common.rpy"]
        Russian["launcher/game/tl/russian/<br/>launcher.rpy, common.rpy, screens.rpy"]
    end
    
    Screen --> LangInput
    Screen --> GenBtn
    Screen --> ExtBtn
    Screen --> MerBtn
    
    GenBtn --> Spanish
    GenBtn --> Russian
```

**Launcher Translation UI & Bundled Localization**

### Launcher UI (`launcher/game/translations.rpy`)
The `translate` screen provides input fields for `persistent.translate_language` restricted by `interface.TRANSLATE_LETTERS`, along with action buttons to trigger translation generation, string extraction, string merging, and default interface updates [launcher/game/translations.rpy:78-212]().

### Bundled Launcher and Tutorial Translations
Ren'Py bundles comprehensive translations for the launcher and tutorial projects under `launcher/game/tl/` and `tutorial/game/tl/` for languages such as Spanish (`spanish/launcher.rpy` [launcher/game/tl/spanish/launcher.rpy:1-120](), `spanish/common.rpy` [launcher/game/tl/spanish/common.rpy:1-108]()) and Russian (`russian/launcher.rpy` [launcher/game/tl/russian/launcher.rpy:1-120](), `russian/common.rpy` [launcher/game/tl/russian/common.rpy:1-120](), `russian/screens.rpy` [launcher/game/tl/russian/screens.rpy:1-120]()). These files supply localized strings for buttons, launcher menus, date/time formatting, and interactive tutorial dialogues.

Sources: [launcher/game/translations.rpy:39-212](), [launcher/game/tl/spanish/launcher.rpy:1-120](), [launcher/game/tl/spanish/common.rpy:1-108](), [launcher/game/tl/russian/launcher.rpy:1-120](), [launcher/game/tl/russian/common.rpy:1-120](), [launcher/game/tl/russian/screens.rpy:1-120]()

---

# Page: Persistent Data and Revertable Objects

# Persistent Data and Revertable Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/add_file.rpy](launcher/game/add_file.rpy)
- [launcher/game/distribute_gui.rpy](launcher/game/distribute_gui.rpy)
- [launcher/game/installer.py](launcher/game/installer.py)
- [launcher/game/translations.rpy](launcher/game/translations.rpy)
- [launcher/game/wavedash.rpy](launcher/game/wavedash.rpy)
- [pyproject.toml](pyproject.toml)
- [renpy/common/00updater.rpy](renpy/common/00updater.rpy)
- [renpy/loadsave.py](renpy/loadsave.py)
- [renpy/minstore.py](renpy/minstore.py)
- [renpy/persistent.py](renpy/persistent.py)
- [renpy/pyanalysis.py](renpy/pyanalysis.py)
- [renpy/revertable.py](renpy/revertable.py)
- [renpy/rollback.py](renpy/rollback.py)
- [renpy/savelocation.py](renpy/savelocation.py)
- [renpy/savetoken.py](renpy/savetoken.py)
- [renpy/translation/__init__.py](renpy/translation/__init__.py)
- [renpy/translation/dialogue.py](renpy/translation/dialogue.py)
- [renpy/translation/extract.py](renpy/translation/extract.py)
- [renpy/translation/generation.py](renpy/translation/generation.py)
- [renpy/translation/merge.py](renpy/translation/merge.py)
- [renpy/translation/scanstrings.py](renpy/translation/scanstrings.py)

</details>



This page covers two distinct but related data management systems in Ren'Py: the **persistent data store** (data that survives across game sessions and save files) and **revertable containers** (data structures that participate in the rollback system). For information about the save/load file format and slot management, see [6.1](). For context on how the rollback log manages game state, see [2.1]().

---

## Persistent Data

The persistent store gives games a place to record information that outlives any single playthrough—unlocked endings, seen scenes, preferences, and custom game-wide flags. It is serialized independently from save files and merged across concurrent game instances.

### The `Persistent` Class

Defined in `renpy/persistent.py` [renpy/persistent.py:38-149](), `Persistent` is a plain Python object whose attributes are the fields of the persistent store. The globally accessible instance is `renpy.game.persistent` [renpy/persistent.py:150](), exposed in scripts as the `persistent` variable.

Key design points:

| Behavior | Implementation |
|---|---|
| Undefined attributes return `None` | `__getattr__` returns `None` for missing keys [renpy/persistent.py:68-72]() |
| Prevents `__dunder__` attribute access | Raises `AttributeError` for dunder names [renpy/persistent.py:69-70]() |
| Serialized via pickle | `__getstate__` / `__setstate__` use `self.__dict__` directly [renpy/persistent.py:61-65]() |
| Initialized/updated via `_update()` | Creates default sub-objects like `_preferences`, `_seen_ever`, etc. [renpy/persistent.py:104-147]() |

**Built-in persistent fields:**

| Field | Type | Purpose |
|---|---|---|
| `_preferences` | `Preferences` | Player settings object [renpy/persistent.py:39-40]() |
| `_seen_ever` | `dict[Any, bool]` | Tracks visited statements/labels [renpy/persistent.py:42-43]() |
| `_seen_images` | `dict[tuple, bool]` | Tracks images shown to the player [renpy/persistent.py:45-46]() |
| `_chosen` | `dict[tuple, bool]` | Tracks menu choices made [renpy/persistent.py:48-49]() |
| `_seen_audio` | `dict[str, bool]` | Tracks audio files played [renpy/persistent.py:51-52]() |
| `_seen_translates` | `set` | Tracks seen translation identifiers [renpy/persistent.py:54-55]() |
| `_changed` | `dict[str, float]` | Maps field names to last-change timestamps [renpy/persistent.py:136-143]() |
| `_version` | `str` | `config.version` at object creation [renpy/persistent.py:58]() |

Sources: [renpy/persistent.py:38-149]()

---

### Persistent Object Lifecycle

**Diagram: Persistent Data Flow**

```mermaid
flowchart TD
    Init["renpy.persistent.init"] --> LoadDisk["load from persistent.new / persistent"]
    LoadDisk --> PersistentObj["renpy.game.persistent Persistent"]
    PersistentObj --> BackupDict["backup dict field to safe_deepcopy"]
    PersistentObj --> ChangedDict["persistent._changed field to timestamp"]

    Script["Script execution sets persistent.x"] --> PersistentObj

    FindChanges["find_changes"] --> BackupDict
    FindChanges --> |"new != old"| ChangedDict
    FindChanges --> |"returns True if changed"| SavePersist["save"]
    SavePersist --> |"zlib + pickle + sign"| DiskFile["savedir/persistent.new then rename to persistent"]

    DiskFile --> LoadPersist["load filename"]
    LoadPersist --> |"other Persistent instance"| Merge["merge other"]
    Merge --> ChangedDict
    Merge --> Registry["registry field to merge_func"]
    Registry --> MergedField["merged field value stored back into persistent"]
    MergedField --> BackupDict

    CheckUpdate["check_update called each interaction"] --> |"newer mtime found"| Merge
```
Sources: [renpy/persistent.py:153-216]()

---

### Change Detection

`find_changes()` [renpy/persistent.py:184-216]() compares each field in `renpy.game.persistent.__dict__` against its entry in the module-level `backup` dict. Comparison uses `==`; if the values differ, the field timestamp in `persistent._changed` is updated and `backup[field]` is replaced with a deep copy via `safe_deepcopy`.

`safe_deepcopy()` [renpy/persistent.py:153-176]() calls `copy.deepcopy` and then verifies the copy equals the original. If equality fails (broken `__eq__`), in developer mode it raises an exception; in release mode it silently keeps the original.

Sources: [renpy/persistent.py:153-216]()

---

### Merging Persistent Data

When multiple game instances run concurrently (e.g., multiple windows, or mobile OS resumption), each can write its own persistent file. `update()` loads newer persistent files from disk and calls `merge()` on each.

`merge()` resolves conflicts field-by-field using the `_changed` timestamps:
1. If both objects changed a field, the one with the **more recent timestamp** wins.
2. The winning value is `old` and the losing value is `new` (passed to the registered merge function).
3. The result is written back to `renpy.game.persistent` and `backup`.

**Registering custom merge behavior:**
`register_persistent()` lets games define per-field merge logic. The function receives `(old, new, current)` and returns the merged value.

Sources: [renpy/persistent.py:38-149]()

---

### Saving Persistent Data

`save()` serializes `renpy.game.persistent` using `renpy.compat.pickle.dumps`, compresses with `zlib.compress`, appends an ECDSA signature via `renpy.savetoken.sign_data`, then writes to the save location.

Loading reverses this: `load()` decompresses, verifies the signature with `renpy.savetoken.check_persistent`, unpickles, and calls `persistent._update()` to fill in any missing fields.

Sources: [renpy/persistent.py:38-149](), [renpy/loadsave.py:131-199]()

---

## MultiPersistent

`MultiPersistent(name, save_on_quit=False)` returns a `_MultiPersistent` object that stores data in a platform-specific shared directory, making it accessible across multiple Ren'Py games.

**Platform file locations:**
| Platform | Directories searched |
|---|---|
| Windows | `~/RenPy/Persistent`, `%APPDATA%/RenPy/persistent` |
| macOS | `~/.renpy/persistent`, `~/Library/RenPy/persistent` |
| Linux | `~/.renpy/persistent` |
| Android / iOS | Same as `config.savedir` |
| Custom | `$RENPY_MULTIPERSISTENT` env var |

The function must be called during the init phase. The `_filename`, `_name`, and `_save_on_quit` attributes are excluded from pickle via `__getstate__`.

Sources: [renpy/persistent.py:38-149]()

---

## Revertable Containers

Rollback requires that changes to Python containers be undoable. Ren'Py provides drop-in replacements for `list`, `dict`, and `set` that log mutations to the rollback system.

### Classes

All three classes are defined in `renpy/revertable.py`:
- **`RevertableList`** — subclass of `list`; overrides all mutation methods (`append`, `__setitem__`, `pop`, etc.) to record changes in the rollback log.
- **`RevertableDict`** — subclass of `dict`; overrides `__setitem__`, `__delitem__`, `clear`, `update`, `pop`, `popitem`, `setdefault`.
- **`RevertableSet`** — subclass of `set`; overrides `add`, `remove`, `discard`, `clear`, `update`, and set arithmetic operators.

These classes are subclasses of their built-in counterparts, so `isinstance(x, list)` returns `True` for a `RevertableList`. However, `type(x) is list` will return `False`.

To work around `isinstance` checks in external code that needs the raw built-in types, `minstore.py` exposes:
```python
python_list = _list = list
python_dict = _dict = dict
python_set = _set = set
```
Sources: [renpy/minstore.py:32-35]()

---

### Store Injection

**Diagram: Revertable Container Injection**

```mermaid
flowchart LR
    subgraph "renpy/minstore.py"
        MS_list["__renpy__list__"]
        MS_dict["__renpy__dict__"]
        MS_set["__renpy__set__"]
        MS_plist["python_list"]
        MS_pdict["python_dict"]
        MS_pset["python_set"]
    end

    subgraph "store"
        S_list["list"]
        S_dict["dict"]
        S_set["set"]
        S_plist["python_list"]
        S_pdict["python_dict"]
        S_pset["python_set"]
    end

    MS_list --> S_list
    MS_dict --> S_dict
    MS_set --> S_set
    MS_plist --> S_plist
    MS_pdict --> S_pdict
    MS_pset --> S_pset

    subgraph "renpy/revertable.py"
        RL["RevertableList"]
        RD["RevertableDict"]
        RS["RevertableSet"]
        MF["mutate_flag"]
    end

    RL --> MS_list
    RD --> MS_dict
    RS --> MS_set
```
Sources: [renpy/minstore.py:39-56](), [renpy/revertable.py]()

When a `.rpy` script contains `x = [1, 2, 3]`, the `list` name resolves to `RevertableList`, so the resulting object participates in rollback. Code in `.py` files is not transformed and uses built-in types.

Sources: [renpy/minstore.py:39-56]()

---

### `mutate_flag` and Save Safety

`renpy.revertable.mutate_flag` is a module-level boolean. It is set to `True` whenever any revertable container is mutated. The autosave path uses this to detect concurrent game-state changes during the background save thread:
1. `mutate_flag` is reset to `False` before serialization begins [renpy/loadsave.py:170-172]().
2. The game log is serialized (pickled) to a `BytesIO` buffer [renpy/loadsave.py:178-180]().
3. After serialization, if `mutate_flag` is `True` again, the save was racing a mutation and a `SaveAbort` exception is raised [renpy/loadsave.py:50-51]().
4. This prevents writing a corrupted save file that mixed old and new state.

Sources: [renpy/loadsave.py:131-199](), [renpy/revertable.py]()

---

## Integration with Save/Load and Rollback

**Diagram: Revertable Objects in Save and Rollback**

```mermaid
flowchart TD
    subgraph "renpy/rollback.py"
        RBLog["RollbackLog renpy.game.log"]
        Freeze["RollbackLog.freeze"]
        Unfreeze["RollbackLog.unfreeze"]
    end

    subgraph "renpy/revertable.py"
        RL2["RevertableList"]
        RD2["RevertableDict"]
        RS2["RevertableSet"]
        MF2["mutate_flag"]
    end

    subgraph "renpy/loadsave.py"
        SaveFn["save"]
        LoadFn["load"]
        SA["SaveAbort"]
    end

    RL2 --> |"records mutations in"| RBLog
    RD2 --> |"records mutations in"| RBLog
    RS2 --> |"records mutations in"| RBLog

    RL2 --> |"sets"| MF2
    RD2 --> |"sets"| MF2
    RS2 --> |"sets"| MF2

    SaveFn --> Freeze
    Freeze --> |"pickle roots log"| DiskSave["savefile zip"]
    MF2 --> |"True during pickle raise"| SA

    LoadFn --> |"unpickle"| Unfreeze
```
Sources: [renpy/loadsave.py:131-199](), [renpy/rollback.py](), [renpy/revertable.py]()

When loading a save, the pickled `(roots, log)` tuple is deserialized and `log.unfreeze(roots)` restores the interpreter state. The `roots` dict contains entries for each named store. Because `RevertableList/Dict/Set` are subclasses of their built-in counterparts, the pickle protocol handles them without special treatment.

Sources: [renpy/loadsave.py:131-199](), [renpy/rollback.py]()

---

## Relationship Summary

**Diagram: Persistent vs Revertable vs Save File**

```mermaid
flowchart LR
    subgraph "SessionScoped"
        Store["store variables"]
        RL3["RevertableList Dict Set"]
        RBLog2["RollbackLog renpy.game.log"]
        SaveFile["save zip file"]

        Store --> RL3
        RL3 --> RBLog2
        RBLog2 --> SaveFile
    end

    subgraph "CrossSession"
        PObj["renpy.game.persistent Persistent"]
        BackupD["backup dict"]
        Disk2["savedir/persistent"]
        PObj --> BackupD
        BackupD --> |"find_changes"| PObj
        PObj --> |"save"| Disk2
        Disk2 --> |"load + merge"| PObj
    end
```
Sources: [renpy/persistent.py](), [renpy/revertable.py](), [renpy/loadsave.py](), [renpy/minstore.py]()

| Concept | Class / Module | Scope | Serialization |
|---|---|---|---|
| Game-session state | `store.*`, `RevertableList/Dict/Set` | Single save slot | Pickle via `RollbackLog.freeze` [renpy/loadsave.py:173-180]() |
| Cross-session data | `Persistent` (`renpy.game.persistent`) | All save slots for one game | zlib + pickle + ECDSA signature [renpy/persistent.py:38-149]() |
| Cross-game data | `_MultiPersistent` | All games on the machine | Pickle, no compression [renpy/persistent.py:534-649]() |
| Rollback tracking | `RevertableList/Dict/Set`, `mutate_flag` | In-memory only | Embedded in rollback log [renpy/revertable.py]() |

Sources: [renpy/persistent.py](), [renpy/revertable.py](), [renpy/loadsave.py](), [renpy/minstore.py]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/ability.rpy](launcher/game/ability.rpy)
- [launcher/game/editor.rpy](launcher/game/editor.rpy)
- [launcher/game/front_page.rpy](launcher/game/front_page.rpy)
- [launcher/game/images/folder.svg](launcher/game/images/folder.svg)
- [launcher/game/interface.rpy](launcher/game/interface.rpy)
- [launcher/game/navigation.rpy](launcher/game/navigation.rpy)
- [launcher/game/new_project.rpy](launcher/game/new_project.rpy)
- [launcher/game/preferences.rpy](launcher/game/preferences.rpy)
- [launcher/game/project.rpy](launcher/game/project.rpy)
- [launcher/game/style.rpy](launcher/game/style.rpy)
- [launcher/game/updater.rpy](launcher/game/updater.rpy)
- [launcher/game/util.rpy](launcher/game/util.rpy)
- [renpy/common/_layout/screen_main_menu.rpym](renpy/common/_layout/screen_main_menu.rpym)
- [renpy/lint.py](renpy/lint.py)
- [sphinx/source/launcher.rst](sphinx/source/launcher.rst)

</details>



This section covers Ren'Py's development tools system: project management, building and distribution, error handling and debugging, automated testing, documentation generation, update and security mechanisms, and in-app purchases/cloud sync. The ecosystem is primarily powered by the Ren'Py launcher—a standalone Ren'Py game located in `launcher/game/`—alongside built-in engine subsystems, testing frameworks, and build pipelines.

For information about the core engine systems that power game execution, see [Core Engine](#2). For details about the rendering and display systems, see [Rendering System](#3).

## Subsystem Map

The following subsections are covered by child pages:

| Section | Title | Primary Files |
|---------|-------|---------------|
| [Launcher and Project Management](#7.1) | Launcher and Project Management | `launcher/game/project.rpy`, `launcher/game/front_page.rpy`, `launcher/game/editor.rpy` |
| [Build and Distribution System](#7.2) | Build and Distribution System | `launcher/game/distribute.rpy`, `launcher/game/android.rpy`, `launcher/game/ios.rpy` |
| [Error Handling and Debugging](#7.3) | Error Handling and Debugging | `renpy/errorhandling.py`, `renpy/common/_developer/developer.rpym`, `renpy/lint.py` |
| [Testing Framework](#7.4) | Testing Framework | `renpy/test/`, `unittests/`, `testcases/` |
| [Documentation Generation](#7.5) | Documentation Generation | `renpy/doc.py`, `sphinx/` |
| [Updater and Security](#7.6) | Updater and Security | `renpy/updater.py`, `renpy/ecsign.py`, `launcher/game/updater.rpy` |
| [In-App Purchases, Achievements, and Cloud Sync](#7.7) | In-App Purchases, Achievements, and Cloud Sync | `renpy/iap.py`, `renpy/_sync.rpy` |

## Overview

The development tools architecture bridges script authoring, asset packaging, runtime debugging, and deployment. The launcher runs as a standard Ren'Py game that interacts with project structures via `project.rpy` [launcher/game/project.rpy:1-1127]() and interfaces with external compilers and distribution targets.

```mermaid
graph TB
    Launcher["Launcher Application\n(launcher/game/)"]
    ProjectMgr["ProjectManager & Project\n(project.rpy:61-574)"]
    BuildSys["Build & Distribution\n(distribute.rpy, android.rpy, ios.rpy)"]
    DebugTools["Error Handling & Debug\n(_errorhandling, developer.rpym)"]
    TestFramework["Testing Framework\n(renpy/test/)"]
    DocGen["Documentation Pipeline\n(renpy/doc.py, sphinx/)"]
    Security["Updater & Security\n(renpy/updater.py, ecsign.py)"]

    Launcher --> ProjectMgr
    Launcher --> BuildSys
    Launcher --> DebugTools
    Launcher --> TestFramework
    Launcher --> DocGen
    Launcher --> Security
```

Sources: [launcher/game/project.rpy:1-1127](), [launcher/game/front_page.rpy:1-315]()

---

## 7.1 Launcher and Project Management

The launcher provides project discovery, creation, configuration, and editor integration. The core management logic is centered around the `Project` and `ProjectManager` classes (`launcher/game/project.rpy`), which scan project directories, read and write `project.json` metadata files, and manage temporary build artifacts [launcher/game/project.rpy:61-574]().

The user interface relies on screens like `front_page` (`launcher/game/front_page.rpy`) to list projects and present action panels for launching, editing files, navigating script structure (`navigation.rpy`), and configuring preferences (`preferences.rpy`) [launcher/game/front_page.rpy:32-315](), [launcher/game/preferences.rpy:105-204](), [launcher/game/navigation.rpy:163-295](). Editor integration (`launcher/game/editor.rpy`) scans for `*.edit.py` handlers to support Visual Studio Code and external text editors [launcher/game/editor.rpy:48-100]().

For details, see [Launcher and Project Management](#7.1).

Sources: [launcher/game/project.rpy:61-574](), [launcher/game/front_page.rpy:32-315](), [launcher/game/preferences.rpy:105-204](), [launcher/game/editor.rpy:48-100](), [sphinx/source/launcher.rst:1-38]()

---

## 7.2 Build and Distribution System

Ren'Py includes a comprehensive build and packaging pipeline managed by the `Distributor` class and specialized scripts for desktop, mobile, and web targets. The mobile pipelines (`android.rpy` and `ios.rpy`) coordinate with external toolchains like RAPT and RENIOS via `mobilebuild.rpy` [launcher/game/android.rpy:107-295](), [launcher/game/ios.rpy:43-240]().

The build configuration uses `build` namespace commands within `options.rpy` to classify files, create archive (`.rpa`) files, and package distributions for itch.io and other platforms. Cython compilation scripts (`setup.py`, `setuplib.py`) compile performance-critical components.

For details, see [Build and Distribution System](#7.2).

Sources: [launcher/game/android.rpy:107-295](), [launcher/game/ios.rpy:43-240]()

---

## 7.3 Error Handling and Debugging

Runtime error handling (`renpy/errorhandling.py`) intercepts exceptions, generates traceback logs, and presents debug screens. The developer menu (`renpy/common/_developer/developer.rpym`) provides runtime debugging utilities such as the variable viewer, image inspector, interactive director, and script reloading (Shift+R) [renpy/lint.py:36-56]().

Additionally, static analysis tool (`renpy/lint.py`) scans scripts for uninitialized variables, missing image files, invalid jump targets, and undefined labels, reporting potential problems to `lint.txt`.

For details, see [Error Handling and Debugging](#7.3).

Sources: [renpy/lint.py:36-247]()

---

## 7.4 Testing Framework

Ren'Py features an automated testing framework (`renpy/test/`) consisting of a `TestCase` and `TestSuite` execution model, custom test AST nodes, a test parser, and input simulation helpers for mouse, keyboard, and focus management. 

This framework integrates with the `testcases/` project and the `unittests/` pytest suite to ensure regression testing across engine versions.

For details, see [Testing Framework](#7.4).

---

## 7.5 Documentation Generation

The documentation pipeline (`renpy/doc.py` and the `sphinx/` directory) automatically parses Ren'Py scripts, docstrings, configuration variables, and shader definitions to build the HTML manual. 

It coordinates with script orchestration (`script.rpy`), keyword assembly (`sphinx/source/keywords.py`), and shader documentation generators (`shaderdoc`).

For details, see [Documentation Generation](#7.5).

---

## 7.6 Updater and Security

The updater subsystem (`renpy/updater.py` and `launcher/game/updater.rpy`) manages SDK and game updates via an update state machine, downloading `updates.json` manifests, verifying ECDSA signatures (`renpy.ecsign`), and handling package unpacking and restarts [launcher/game/updater.rpy:22-183]().

Security utilities also manage token verification and cryptographic signing for save files and update channels.

For details, see [Updater and Security](#7.6).

Sources: [launcher/game/updater.rpy:22-183]()

---

## 7.7 In-App Purchases, Achievements, and Cloud Sync

Ren'Py provides cross-platform monetization and synchronization layers. The IAP module (`renpy/iap.py`) handles registration, purchases, and restoration across store backends.

Achievement management integrates with Steam and platform-specific backends, while the Ren'Py Save Sync system (`renpy/_sync.rpy`) handles cloud synchronization using secure hashes, sync IDs, and upload/download endpoints.

For details, see [In-App Purchases, Achievements, and Cloud Sync](#7.7).

---

# Page: Launcher and Project Management

# Launcher and Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/Atom.edit.py](launcher/Atom.edit.py)
- [launcher/VSCodium (System).edit.py](launcher/VSCodium (System).edit.py)
- [launcher/Visual Studio Code (System).edit.py](launcher/Visual Studio Code (System).edit.py)
- [launcher/Visual Studio Code.edit.py](launcher/Visual Studio Code.edit.py)
- [launcher/game/ability.rpy](launcher/game/ability.rpy)
- [launcher/game/android.rpy](launcher/game/android.rpy)
- [launcher/game/androidstrings.rpy](launcher/game/androidstrings.rpy)
- [launcher/game/change_icon.py](launcher/game/change_icon.py)
- [launcher/game/choose_directory.rpy](launcher/game/choose_directory.rpy)
- [launcher/game/consolecommand.rpy](launcher/game/consolecommand.rpy)
- [launcher/game/editor.rpy](launcher/game/editor.rpy)
- [launcher/game/front_page.rpy](launcher/game/front_page.rpy)
- [launcher/game/images/folder.svg](launcher/game/images/folder.svg)
- [launcher/game/interface.rpy](launcher/game/interface.rpy)
- [launcher/game/ios.rpy](launcher/game/ios.rpy)
- [launcher/game/mobilebuild.rpy](launcher/game/mobilebuild.rpy)
- [launcher/game/navigation.rpy](launcher/game/navigation.rpy)
- [launcher/game/new_project.rpy](launcher/game/new_project.rpy)
- [launcher/game/preferences.rpy](launcher/game/preferences.rpy)
- [launcher/game/project.rpy](launcher/game/project.rpy)
- [launcher/game/style.rpy](launcher/game/style.rpy)
- [launcher/game/tail.rpy](launcher/game/tail.rpy)
- [launcher/game/updater.rpy](launcher/game/updater.rpy)
- [launcher/game/util.rpy](launcher/game/util.rpy)
- [renpy/common/_layout/screen_main_menu.rpym](renpy/common/_layout/screen_main_menu.rpym)
- [renpy/lint.py](renpy/lint.py)
- [renpy/text/bidi.pyx](renpy/text/bidi.pyx)
- [renpy/tfd.pyx](renpy/tfd.pyx)
- [scripts/copy_vscode_edit_py.sh](scripts/copy_vscode_edit_py.sh)
- [sphinx/source/android.rst](sphinx/source/android.rst)
- [sphinx/source/conditional.rst](sphinx/source/conditional.rst)
- [sphinx/source/display_problems.rst](sphinx/source/display_problems.rst)
- [sphinx/source/iap.rst](sphinx/source/iap.rst)
- [sphinx/source/ios.rst](sphinx/source/ios.rst)
- [sphinx/source/label.rst](sphinx/source/label.rst)
- [sphinx/source/launcher.rst](sphinx/source/launcher.rst)
- [sphinx/source/reserved.rst](sphinx/source/reserved.rst)
- [sphinx/source/splashscreen_presplash.rst](sphinx/source/splashscreen_presplash.rst)
- [the_question/android.json](the_question/android.json)
- [unittests/test_tfd.py](unittests/test_tfd.py)

</details>



The Ren'Py Launcher is the graphical application that developers use to create, manage, and launch Ren'Py projects. Located in `launcher/game/`, the launcher provides project discovery, organization, metadata management, editor integration, and access to build tools for multiple platforms.

The launcher is itself a Ren'Py application that uses the engine's screen language, action system, and persistent storage to provide a cohesive development environment. It integrates with external editors (Visual Studio Code, Atom, etc.), manages project hierarchies through folders, and coordinates with platform-specific build systems (Android via RAPT, iOS via RENIOS, and Web).

Sources: [launcher/game/front_page.rpy:32-100](), [launcher/game/project.rpy:27-881]()

## Launcher Architecture and Components

The launcher application consists of several interconnected systems coordinating through Python modules and Ren'Py screens.

Title: Launcher Component Architecture Mapping

```mermaid
graph TB
    FrontPage["FrontPageScreen<br/>front_page.rpy"]
    ProjectMgr["ProjectManager<br/>launcher/game/project.rpy"]
    EditorModule["editor Module<br/>launcher/game/editor.rpy"]
    InterfaceModule["interface Module<br/>launcher/game/interface.rpy"]
    PreferencesScreen["PreferencesScreen<br/>launcher/game/preferences.rpy"]
    
    FrontPage -->|queries| ProjectMgr
    FrontPage -->|triggers| EditorModule
    FrontPage -->|renders| InterfaceModule
    FrontPage -->|updates| PreferencesScreen
    
    ProjectMgr -->|manages| ProjectClass["Project<br/>launcher/game/project.rpy"]
    ProjectMgr -->|organizes| FolderClass["ProjectFolder<br/>launcher/game/project.rpy"]
    
    EditorModule -->|scans| EditorFiles["EditorInfo<br/>*.edit.py"]
    InterfaceModule -->|displays| UIComponents["common Screen<br/>bottom_info Screen"]
    PreferencesScreen -->|persists| PersistentData["persistent<br/>cross-session storage"]
```

Sources: [launcher/game/front_page.rpy:32-100](), [launcher/game/project.rpy:27-881](), [launcher/game/editor.rpy:27-100](), [launcher/game/interface.rpy:24-142](), [launcher/game/preferences.rpy:95-137]()

## Project Management Classes

The core data structures managing projects are defined in `launcher/game/project.rpy`.

Title: Project Management Class Hierarchy

```mermaid
classDiagram
    class ProjectManager {
        +str projects_directory
        +List~Project~ projects
        +List~Project~ templates
        +List~ProjectFolder~ folders
        +Set~str~ scanned
        +scan() void
        +scan_directory(d) void
        +scan_directory_direct(ppath, name) void
        +get(name) Project
        +get_tutorial() Project
    }
    
    class Project {
        +str path
        +str name
        +str display_name
        +str gamedir
        +dict data
        +dict dump
        +str tmp
        +load_data() void
        +save_data() void
        +launch(args, wait, env) void
        +update_dump(force, gui, compile) void
        +get_dump_filename() str
        +make_tmp() void
    }
    
    class ProjectFolder {
        +str name
        +List~Project~ projects
        +bool hidden
        +add(p) void
    }
    
    ProjectManager "1" *-- "*" Project : manages
    ProjectManager "1" *-- "*" ProjectFolder : organizes
    ProjectFolder "1" *-- "*" Project : contains
```

Sources: [launcher/game/project.rpy:61-572](), [launcher/game/project.rpy:574-880]()

The `ProjectManager` singleton coordinates project discovery. Individual `Project` instances encapsulate all project-specific metadata and operations, while `ProjectFolder` instances handle nested directory groupings.

Sources: [launcher/game/project.rpy:61-881]()

## Project Discovery and Scanning

Project discovery is driven by `ProjectManager.scan()`, which scans `persistent.projects_directory` and `config.renpy_base` for valid project directories.

Title: Project Discovery Workflow

```mermaid
flowchart TD
    Start["ProjectManager.scan()"] --> CheckProjDir{"projects_directory exists?"}
    CheckProjDir -->|Yes| ScanProjDir["scan_directory(projects_directory)"]
    CheckProjDir -->|No| ScanBase["scan_directory(config.renpy_base)"]
    ScanProjDir --> ScanBase
    
    ScanBase --> ListDirs["listdir() each subdirectory"]
    ListDirs --> CheckGameDir{"has_game(path)?"}
    
    CheckGameDir -->|Yes| CreateProject["Create Project instance"]
    CheckGameDir -->|No| CheckSubfolders["find_folder_projects()"]
    
    CreateProject --> ClassifyType{"project type?"}
    ClassifyType -->|normal| AddToProjects["projects.append()"]
    ClassifyType -->|template| AddToTemplates["templates.append()"]
    ClassifyType -->|hidden| SkipProject["Skip project"]
    
    CheckSubfolders --> CreateFolder["ProjectFolder"]
    CreateFolder --> AddFolderProjects["Add projects to folder"]
    
    AddToProjects --> SortResults["Sort projects and folders"]
    AddToTemplates --> SortResults
    AddFolderProjects --> SortResults
    SkipProject --> SortResults
    
    SortResults --> End["Complete scan"]
```

Sources: [launcher/game/project.rpy:547-794]()

Projects are recognized by the presence of a `game` subdirectory or by being explicitly listed in a `projects.txt` file located in the projects directory.

Sources: [launcher/game/project.rpy:88-93](), [launcher/game/preferences.rpy:56-73]()

## Project Data Management

Each project maintains configuration state in `project.json` at its root directory. This file is loaded via `Project.load_data()` and saved via `Project.save_data()`.

Title: Project Configuration and Dump Structure

```mermaid
graph TD
    ProjectJson["project.json<br/>Project.data"] --> BuildUpdate["build_update: bool"]
    ProjectJson --> Packages["packages: List[str]"]
    ProjectJson --> AddFrom["add_from: bool"]
    ProjectJson --> ForceRecompile["force_recompile: bool"]
    ProjectJson --> AndroidBuild["android_build: str"]
    ProjectJson --> DisplayName["display_name: str"]
    
    NavigationJson["navigation.json<br/>Project.dump"] --> LocationData["location: dict<br/>labels, screens, definitions"]
    NavigationJson --> BuildMeta["build: dict<br/>options.rpy metadata"]
    NavigationJson --> ScreenSize["size: List[int]<br/>width, height"]
```

Sources: [launcher/game/project.rpy:125-179](), [launcher/game/project.rpy:419-457]()

The `navigation.json` dump file is generated by invoking the project with `--json-dump`, parsing the engine's internal AST analysis to populate `Project.dump`.

Sources: [launcher/game/project.rpy:117-124](), [launcher/game/project.rpy:308-318]()

## Project Operations and Launch Subsystems

`Project` instances provide execution capabilities through subprocess management.

- **`Project.launch(args, wait, env)`**: Executes the project via `subprocess.Popen`, injecting `--json-dump`, environment variables (`RENPY_LAUNCHER_LANGUAGE`), and handling console redirection on macOS.
- **`Project.launch_console_command(args)`**: Invokes console utilities (such as automated tests) inside a persistent terminal window.

Sources: [launcher/game/project.rpy:263-404]()

## Mobile Platform Integration

The launcher integrates with external packaging tools for Android (`rapt`) and iOS (`renios`) through specialized UI screens and build routines.

Title: Mobile Build and Distribution Code Entities

```mermaid
graph TB
    FrontPageUI["front_page_project<br/>front_page.rpy"] --> AndroidPanel["screen android<br/>android.rpy"]
    FrontPageUI --> IOSPanel["screen ios<br/>ios.rpy"]
    
    AndroidPanel --> AndroidState["AndroidState()<br/>android.rpy"]
    AndroidState --> AndroidBuild["AndroidBuild Action<br/>android.rpy"]
    AndroidBuild --> RAPTBuild["rapt.build.build()<br/>rapt/build.py"]
    
    IOSPanel --> IOSState["IOSState()<br/>ios.rpy"]
    IOSState --> IOSCreate["ios_create()<br/>ios.rpy"]
    IOSCreate --> ReniosCreate["renios.create.create_project()<br/>renios/create.py"]
    IOSCreate --> IOSPopulate["ios_populate()<br/>ios.rpy"]
    IOSPopulate --> Distributor["distribute.Distributor<br/>renpy/distribute.py"]
```

Sources: [launcher/game/android.rpy:107-166](), [launcher/game/ios.rpy:64-194](), [launcher/game/mobilebuild.rpy:25-269]()

- **Android (`android.rpy`)**: Uses `rapt` libraries to check SDK presence, manage signing keys (`rapt.keys`), configure `android.json`, and invoke Gradle builds (`rapt.build`).
- **iOS (`ios.rpy`)**: Uses `renios` libraries to generate and update Xcode projects (`renios.create`), populating them with asset packs via `distribute.Distributor`.

Sources: [launcher/game/android.rpy:71-126](), [launcher/game/ios.rpy:43-156]()

## Editor Integration and Preferences

The `editor` module (`launcher/game/editor.rpy`) scans for installed text editors by looking for `*.edit.py` files in `config.renpy_base` and `persistent.projects_directory`.

Sources: [launcher/game/editor.rpy:27-100]()

- **`editor.scan_all()`**: Discovers editor configuration descriptors.
- **`editor.Edit(path)`**: Opens a project file using the selected editor handler.
- **`PreferencesScreen` (`preferences.rpy`)**: Manages launcher-wide preferences such as language, text editor choice, project directories, and update channels.

Sources: [launcher/game/editor.rpy:75-100](), [launcher/game/preferences.rpy:95-204]()

---

# Page: Build and Distribution System

# Build and Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [add.py](add.py)
- [distribute.py](distribute.py)
- [launcher/game/distribute.rpy](launcher/game/distribute.rpy)
- [launcher/game/install.rpy](launcher/game/install.rpy)
- [launcher/game/options.rpy](launcher/game/options.rpy)
- [launcher/game/package_formats.rpy](launcher/game/package_formats.rpy)
- [launcher/game/web.rpy](launcher/game/web.rpy)
- [renpy.py](renpy.py)
- [renpy/common/000statements.rpy](renpy/common/000statements.rpy)
- [renpy/common/00build.rpy](renpy/common/00build.rpy)
- [renpy/pygame/time.pyx](renpy/pygame/time.pyx)
- [renpy/versions.py](renpy/versions.py)
- [renpy/webloader.py](renpy/webloader.py)
- [run.ps1](run.ps1)
- [scripts/add_all.sh](scripts/add_all.sh)
- [scripts/checksums.py](scripts/checksums.py)
- [scripts/distribute_all.sh](scripts/distribute_all.sh)
- [scripts/generate_pyi.py](scripts/generate_pyi.py)
- [scripts/mac/.gitignore](scripts/mac/.gitignore)
- [scripts/mac/entitlements.plist](scripts/mac/entitlements.plist)
- [scripts/mac/mac_dmg_client.sh](scripts/mac/mac_dmg_client.sh)
- [scripts/mac/mac_dmg_server.sh](scripts/mac/mac_dmg_server.sh)
- [scripts/mac/mac_sign_client.sh](scripts/mac/mac_sign_client.sh)
- [scripts/mac/mac_sign_server.sh](scripts/mac/mac_sign_server.sh)
- [scripts/mac/wait_notarization.py](scripts/mac/wait_notarization.py)
- [scripts/setuplib.py](scripts/setuplib.py)
- [setup.py](setup.py)
- [sphinx/source/_static/custom.css](sphinx/source/_static/custom.css)
- [sphinx/source/_templates/layout.html](sphinx/source/_templates/layout.html)
- [sphinx/source/build.rst](sphinx/source/build.rst)
- [sphinx/source/conf.py](sphinx/source/conf.py)
- [sphinx/source/navbar-logo.png](sphinx/source/navbar-logo.png)
- [sphinx/source/web.rst](sphinx/source/web.rst)
- [the_question/game/script.rpy](the_question/game/script.rpy)
- [unittests/test_setuplib.py](unittests/test_setuplib.py)

</details>



This page documents Ren'Py's build and distribution system, which packages games for multiple platforms (Windows, Mac, Linux, Android, iOS, Web). The system handles file classification, archive creation, platform-specific packaging, code signing, version management, Cython compilation via `setup.py`, release automation scripts, and update generation. The build process is orchestrated by the `Distributor` class in `launcher/game/distribute.rpy`, while engine packaging is managed by `distribute.py`.

For related information, see [Launcher and Project Management](#7.1) for the UI that triggers builds, and [Error Handling and Debugging](#7.3) for build error handling.

## System Overview

The build and distribution system consists of several integrated layers:
1. **Configuration Layer**: User and default settings defined in the `build` namespace (`renpy/common/00build.rpy`).
2. **Orchestration Layer**: The `Distributor` class (`launcher/game/distribute.rpy`) and root distribution script (`distribute.py`).
3. **Compilation Toolchain**: Cython compilation modules (`setup.py` and `scripts/setuplib.py`).
4. **Output and Packaging Layer**: Platform package formatters (`launcher/game/package_formats.rpy`) and web progressive download handlers (`launcher/game/web.rpy`).

```mermaid
graph TD
    subgraph "Configuration Layer [renpy/common/00build.rpy:25-653]()"
        BuildNamespace["build namespace<br/>00build.rpy"] --> Patterns["File Classification<br/>Patterns"]
        BuildNamespace --> Archives["Archive Definitions<br/>build.archive()"]
        BuildNamespace --> PackageDefs["Package Definitions<br/>build.package()"]
    end
    
    subgraph "Orchestration Layer [launcher/game/distribute.rpy:505-777]()"
        LauncherUI["Launcher UI"] --> Distributor["Distributor.__init__()<br/>distribute.rpy:510"]
        Distributor --> ScanClassify["scan_and_classify()<br/>distribute.rpy:794"]
        ScanClassify --> ArchiveFiles["archive_files()<br/>distribute.rpy:978"]
        ArchiveFiles --> MakePackage["make_package()<br/>distribute.rpy:749"]
    end
    
    subgraph "Compilation & Output Layer [setup.py:35-174]()"
        SetupPy["setup.py & setuplib.py"] --> CythonCompile["cython() extension build"]
        MakePackage --> ZipPackage["ZipPackage<br/>package_formats.rpy:54"]
        MakePackage --> TarPackage["TarPackage<br/>package_formats.rpy:116"]
        MakePackage --> DirectoryPackage["DirectoryPackage<br/>package_formats.rpy:201"]
        MakePackage --> RPUPackage["RPUPackage<br/>package_formats.rpy:278"]
    end
    
    BuildNamespace --> Distributor
    PackageDefs --> MakePackage
```

**Build and Distribution System Architecture**

Sources: [launcher/game/distribute.rpy:505-777](), [renpy/common/00build.rpy:25-653](), [setup.py:35-174](), [launcher/game/package_formats.rpy:22-389]()

## Build Configuration and Namespace

Game developers configure the build system through variables and functions in the `build` namespace, typically initialized in `options.rpy` and controlled by `[renpy/common/00build.rpy]()`.

**Core Configuration Variables**

| Variable | Description | Default |
|----------|-------------|---------|
| `build.name` | Base name for the game | `None` |
| `build.directory_name` | Name of distribution directories | `"{name}-{version}"` |
| `build.executable_name` | Name of game executables | `build.name` |
| `build.version` | Version string for packages | `config.version` |
| `build.include_update` | Enable updater support | `False` |
| `build.destination` | Output directory path | `"{directory_name}-dists"` |

**Pattern-Based File Classification**

Files are classified using glob patterns via `build.classify(pattern, file_list)` [renpy/common/00build.rpy:143-149](). Patterns support:
- `*` - matches any characters except `/` [sphinx/source/build.rst:124-125]()
- `**` - matches any characters including `/` [sphinx/source/build.rst:126-127]()
- `[abc]` - matches character set

```python
# Example from options.rpy / 00build.rpy
build.classify("game/**.rpy", "all")
build.classify("game/**.png", "archive")
build.classify("**.txt", None)  # Exclude
```

**Pre-defined File Lists**: `all`, `windows`, `linux`, `mac`, `android`, `ios`, `renpy` [renpy/common/00build.rpy:136-153]().

Sources: [renpy/common/00build.rpy:25-62](), [renpy/common/00build.rpy:143-156](), [sphinx/source/build.rst:116-168]()

## Version Management

Version data and build identification are handled across `[renpy/versions.py]()` and `[distribute.py]()`. Ren'Py uses semantic versioning combined with git commit counts or release branch identifiers.

```mermaid
graph TD
    subgraph "Version Resolution [renpy/versions.py:203-211]()"
    GetVersion["get_version()"] --> GetVC["get_vc_version()<br/>Check vc_version.py"]
    GetVC -->|Exists| ReturnVC["Return VersionDict"]
    GetVC -->|None| GetGit["get_git_version()<br/>git rev-parse / log"]
    GetGit --> ReturnGit["Return VersionDict"]
    end

    subgraph "Distribute CLI [distribute.py:88-161]()"
    MainDist["distribute.py main()"] --> GenerateVC["generate_vc_version()"]
    GenerateVC --> ParseArgs["Parse CLI args (--nightly, --version)"]
    ParseArgs --> SetEnv["Set RENPY_BUILD_VERSION"]
    end
```

**Version Management Flow**

The `VersionDict` dictionary structure defined in `[renpy/versions.py:59-78]()` contains fields such as `semver`, `version`, `name`, `branch`, `official`, `nightly`, and `dirty`. The `distribute.py` script enforces that builds run with proper optimization and matching version numbers [distribute.py:116-160]().

Sources: [renpy/versions.py:31-211](), [distribute.py:88-161]()

## Cython Compilation: setup.py and setuplib.py

Ren'Py compiles its performance-critical modules, audio backends, SDL3 bindings, and rendering shaders using Cython via `[setup.py]()` and helper utilities in `[scripts/setuplib.py]().`

```mermaid
graph TD
    subgraph "Compilation Pipeline [setup.py:35-41]()"
    SetupMain["setup.py main()"] --> InitSetuplib["setuplib.init()"]
    InitSetuplib --> BuildLock["_build_lock(tmp/.cython.lock)"]
    BuildLock --> BuildFunc["_build()"]
    end

    subgraph "Extension Builders [setup.py:53-157]()"
    BuildFunc --> GenStyles["generate_styles.generate()"]
    GenStyles --> CythonCore["cython(_renpy, src/core.c)"]
    BuildFunc --> CythonPygame["cython(renpy.pygame.*)"]
    BuildFunc --> CythonAudio["cython(renpy.audio.renpysound, src/renpysound_core.c)"]
    BuildFunc --> CythonGL2["cython(renpy.gl2.*)"]
    CythonAudio --> SetuplibSetup["setuplib.setup(renpy, version)<br/>setup.py:170"]
    end
```

**Cython Build Architecture**

The `[setup.py]()` script configures compilation flags, optional dependencies like Live2D Cubism (`CUBISM` environment variable) [setup.py:137-144]() and Assimp (`src/assimpio.c`) [setup.py:145-150](), and invokes `setuplib.setup()` [setup.py:170]().

Sources: [setup.py:1-174]()

## Web Builds and Progressive Downloads

Web builds generated via `[launcher/game/web.rpy]()` package games for RenPyWeb (Emscripten). The `ProgressiveFilter` class handles asset streaming and thumbnail generation for web deployment.

```mermaid
graph TD
    subgraph "Web Progressive Filtering [launcher/game/web.rpy:41-95]()"
    ProgFilter["ProgressiveFilter.filter()"] --> CheckVariant{variant == 'web'}
    CheckVariant -->|Yes| CheckExt["Inspect extension (.png, .mp3, .ogv)"]
    CheckExt -->|Image| GenThumb["Queue thumbnail & placeholder<br/>web.rpy:64"]
    CheckExt -->|Music/Voice| QueueRemote["Add to remote_files<br/>web.rpy:71"]
    CheckExt -->|Video| ExcludeVideo["Mark remote video<br/>web.rpy:81"]
    end

    subgraph "Finalization [launcher/game/web.rpy:97-124]()"
    Finalize["ProgressiveFilter.finalize()"] --> WritePlaceholders["Write _placeholders/* to game.zip"]
    WritePlaceholders --> WriteRemoteTxt["Write game/renpyweb_remote_files.txt"]
    end
```

**Web Build Flow**

Sources: [launcher/game/web.rpy:41-124]()

## Release Scripts and Mac Signing

Release automation scripts under root and `scripts/mac/` handle version incrementing, code signing, DMG creation, and notarization.
- `[add.py]()`: Manages script lines and utility additions across the repository.
- `[scripts/mac/mac_sign_client.sh]()` and `mac_sign_server.sh`: Coordinate macOS app bundle signing using developer credentials.
- `[scripts/mac/wait_notarization.py]`: Polls Apple's notarization service for build clearance.

Sources: [add.py](), [scripts/mac/mac_sign_client.sh](), [scripts/mac/wait_notarization.py]()

## Itch.io Upload and Distribution Integration

The distribution system integrates with platform tools such as Itch.io (via Butler) and Steam [launcher/game/distribute.rpy:692-777](). Markets packages contain platform-specific bundles and metadata required for store upload channels without requiring direct local execution [sphinx/source/build.rst:30-34]().

Sources: [launcher/game/distribute.rpy:692-777](), [sphinx/source/build.rst:30-34]()

---

# Page: Error Handling and Debugging

# Error Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/arguments.py](renpy/arguments.py)
- [renpy/common/00console.rpy](renpy/common/00console.rpy)
- [renpy/common/00keymap.rpy](renpy/common/00keymap.rpy)
- [renpy/common/00library.rpy](renpy/common/00library.rpy)
- [renpy/common/00nvl_mode.rpy](renpy/common/00nvl_mode.rpy)
- [renpy/common/00speechbubble.rpy](renpy/common/00speechbubble.rpy)
- [renpy/common/00style.rpy](renpy/common/00style.rpy)
- [renpy/common/_developer/developer.rpym](renpy/common/_developer/developer.rpym)
- [renpy/common/_errorhandling.rpym](renpy/common/_errorhandling.rpym)
- [renpy/defaultstore.py](renpy/defaultstore.py)
- [renpy/display/error.py](renpy/display/error.py)
- [renpy/dump.py](renpy/dump.py)
- [renpy/editor.py](renpy/editor.py)
- [renpy/error.py](renpy/error.py)
- [renpy/log.py](renpy/log.py)
- [renpy/memory.py](renpy/memory.py)
- [renpy/sl2/slproperties.py](renpy/sl2/slproperties.py)
- [renpy/warp.py](renpy/warp.py)
- [sphinx/source/bubble.rst](sphinx/source/bubble.rst)
- [sphinx/source/developer_tools.rst](sphinx/source/developer_tools.rst)
- [sphinx/source/keymap.rst](sphinx/source/keymap.rst)
- [sphinx/source/nvl_mode.rst](sphinx/source/nvl_mode.rst)
- [sphinx/source/store_variables.rst](sphinx/source/store_variables.rst)
- [sphinx/source/style_properties.rst](sphinx/source/style_properties.rst)

</details>



This page documents Ren'Py's runtime error handling system, the interactive debug console, and the suite of developer tools available during game development. It covers the infrastructure that formats and presents exceptions to the user, tools for inspecting game state, memory profiling, logging, and the Interactive Director.

For information about the build and distribution pipeline, see page [Build and Distribution System](#7.2). For the automated testing framework, see page [Testing Framework](#7.4). For the lexer's `ParseError` as it relates to script parsing, see page [Lexer, Parser, and Script Editing](#2.5).

---

## Error Handling Infrastructure

### Core Abstractions (`renpy/error.py`)

The formatting of exceptions is built around an abstract class hierarchy.

**`ExceptionPrintContext`** [renpy/error.py:71-200]() is an abstract base class that defines how exceptions are rendered. Subclasses implement rendering for specific targets (plain text, Ren'Py markup, etc.).

| Abstract Method | Purpose |
|---|---|
| `location(filename, lineno, name)` | Emit a stack frame's file and line location |
| `source_carets(line, carets)` | Emit the source line with optional error markers |
| `string(text)` | Emit a plain string fragment |
| `final_exception_line(exc_type, text)` | Emit the final `ExceptionType: message` line |
| `getvalue()` | Return the completed formatted output |

The `filter_private` flag on `ExceptionPrintContext` controls whether Ren'Py internal frames are filtered from the output. The `should_filter()` method [renpy/error.py:82-103]() suppresses frames from `renpy/common/`, `game/libs/`, all `.py` files, and `<...>` virtual files when filtering is active.

**`TextIOExceptionPrintContext`** [renpy/error.py]() is the concrete text implementation that writes to a `TextIO` stream.

**`TracebackException`** [renpy/error.py]() wraps Python exception objects and implements `format()` and `format_exception_only()` methods that accept an `ExceptionPrintContext` and drive the rendering pipeline.

**`HasReportTraceback`** [renpy/error.py:46-62]() is a protocol that displayables and other objects can implement to produce custom frame summaries when they appear in a traceback (via `report_traceback(name, last, frame)`).

Sources: [renpy/error.py:46-200]()

---

### Ren'Py Markup Renderer (`renpy/common/_errorhandling.rpym`)

`_ExceptionPrintContext` [renpy/common/_errorhandling.rpym:497-558]() is a subclass of `TextIOExceptionPrintContext` that renders exception output as Ren'Py text markup rather than plain text.

Key behaviors:

- **`location()`** generates a clickable hyperlink using the `edit:line:filename` protocol:
  `{a=edit:42:game/script.rpy}File "game/script.rpy", line 42{/a}, in my_label`
  Clicking these links calls `renpy.launch_editor()`.

- **`source_carets()`** colorizes the source line based on the `carets` string. Characters marked `^` are rendered in bright red (`#e00000`); characters marked `~` are rendered in red (`#800000`). Consecutive characters with the same marker are grouped into a single color span.

- **`_escape_limit()`** truncates strings longer than 400 characters (keeping 200 from each end) and escapes `{` for Ren'Py markup.

Two wrapper functions produce formatted traceback strings:

| Function | `filter_private` | Use |
|---|---|---|
| `__simple_traceback()` | `True` | Shows only user script frames |
| `__full_traceback()` | `False` | Shows all frames |

**`__format_parse_errors()`** [renpy/common/_errorhandling.rpym:569-631]() transforms a list of `ParseError.message` strings into a scrollable viewport-safe string. It inserts `{a=edit:...}` hyperlinks on the file/line header lines and replaces caret lines (`^^^^^`) with inline bold colored text highlighting the affected substring.

Sources: [renpy/common/_errorhandling.rpym:497-631]()

---

### The `_exception` Screen

The `screen _exception` [renpy/common/_errorhandling.rpym:783-870]() is the modal screen shown when a runtime error occurs. It is `zorder 1090` on `config.interface_layer`.

**Screen layout:**

```
┌─────────────────────────────────────────┐
│ "An exception has occurred."  [version] │
├─────────────────────────────────────────┤
│ exception_info (from renpy.game)        │
│ [simple traceback — filtered]           │
│ Full traceback:                         │
│ [full traceback — unfiltered]           │
├─────────────────────────────────────────┤
│ [Rollback] [Ignore] [Reload]            │
│ [Console]  [Quit]                       │
│ [Open]  [Copy BBCode]  [Copy Markdown]  │
└─────────────────────────────────────────┘
```

The bottom row of file-action buttons is defined in the `screen _exception_actions(traceback_fn, tt, *args)` [renpy/common/_errorhandling.rpym:755-769]() screen, which can be overridden by games.

The four boolean flags in the `_errorhandling` namespace [renpy/common/_errorhandling.rpym:776-780]() control which recovery actions are shown:

```python
python early in _errorhandling:
    rollback = True
    ignore   = True
    reload   = True
    console  = True
```

Setting any to `False` hides that button from the exception screen.

**Supporting actions:**

| Class | Purpose |
|---|---|
| `_EditFile(filename, line)` | Calls `renpy.launch_editor()` with the given file and line |
| `_CopyFile(filename, template)` | Copies file content wrapped in a format string to the clipboard |
| `__EnterConsole` | Calls `_console.enter` to open the debug console |
| `__ErrorQuit` | Raises `QuitException(status=1)` without calling the quit label |

Sources: [renpy/common/_errorhandling.rpym:755-870]()

---

### Parse Errors (`renpy/lexer.py`)

**`ParseError`** [renpy/lexer.py:39-120]() extends `SyntaxError` and is raised by the lexer and parser for script syntax errors.

The `message` property [renpy/lexer.py:61-116]() produces a fully-formatted error string including:
- `File "...", line N: message`
- The source line with leading whitespace stripped
- A caret line (`^^^`) indicating the exact column range, computed via `normalize_renpy_line_offset()` from `renpy/error.py`

`ParseError.defer(queue)` [renpy/lexer.py:118-119]() adds the error message to `renpy.parser.deferred_parse_errors[queue]`, used for errors that may be suppressed by compatibility shims.

The `Lexer.catch_error()` context manager [renpy/lexer.py:840-850]() catches `ParseError` instances and appends their `.message` to `renpy.parser.parse_errors` for batch reporting.

Sources: [renpy/lexer.py:39-120](), [renpy/lexer.py:840-850]()

---

### Exception Handling Flow

Diagram: Exception Rendering and Parsing Flow
```mermaid
flowchart TD
    A["Runtime exception"] --> B["TracebackException\n(renpy/error.py)"]
    B -->|"format(ctx)"| C["_ExceptionPrintContext\n(_errorhandling.rpym)"]
    C -->|"location()"| D["edit:line:file hyperlink\n(Ren'Py markup)"]
    C -->|"source_carets()"| E["Colorized source line\nbright-red / red markup"]
    C -->|"getvalue()"| F["Markup string"]
    F --> G["screen _exception\n(_errorhandling.rpym)"]
    G --> H1["__simple_traceback\nfilter_private=True"]
    G --> H2["__full_traceback\nfilter_private=False"]
    G --> I["Recovery actions:\nRollback / Ignore / Reload / Console / Quit"]
    P["ParseError\n(renpy/lexer.py)"] -->|"message property"| J["__format_parse_errors\n(_errorhandling.rpym)"]
    J --> G
```
Sources: [renpy/error.py:71-200](), [renpy/common/_errorhandling.rpym:497-870](), [renpy/lexer.py:39-120]()

---

## Debug Console

### Architecture

The debug console lives in the `_console` namespace, declared in `renpy/common/00console.rpy`. The central object is `console`, an instance of `DebugConsole`.

**`DebugConsole`** [renpy/common/00console.rpy:519-800]():

| Attribute / Method | Type / Description |
|---|---|
| `history` | `BoundedList` of `ConsoleHistoryEntry`; capped by `config.console_history_size` and `config.console_history_lines` |
| `line_history` | `BoundedList` of command-line lists for up/down recall |
| `interact()` | One interaction cycle: shows the console screen, reads a line, handles multi-line continuation |
| `run(lines)` | Executes the entered command(s) |
| `start()` | Appends an initial welcome message entry |
| `backup()` | Persists history to `persistent._console_history` and `persistent._console_line_history` |
| `older()` / `newer()` | Navigate `line_history` |
| `can_renpy()` | Returns `True` when `renpy.game.context().rollback` is set |
| `show_stdio()` | Drains `stdio_lines` into `history` entries |

**`ConsoleHistoryEntry`** [renpy/common/00console.rpy:428-456](): stores `command` (string), `result` (string or None), `is_error` (bool), and `lines` (line count for bounded eviction).

**`BoundedList`** [renpy/common/00console.rpy:406-426](): a list that evicts the oldest entry when `size` is exceeded, with an optional secondary `lines` limit.

**`PrettyRepr`** [renpy/common/00console.rpy:141-400](): extends `reprlib.Repr` with custom rendering for Ren'Py types (`RevertableList`, `RevertableDict`, `RevertableSet`, `Matrix`) and multi-line indented output for large collections. Two instances are used:
- `aRepr` — for console history output (`maxstring=60`)
- `traced_aRepr` — for the watch overlay (`maxstring=30`)

Sources: [renpy/common/00console.rpy:141-800]()

---

### Command Execution Flow

Diagram: Command Execution Flow
```mermaid
flowchart TD
    A["User input (lines list)"] --> B{"Single line?\nFirst word in\nconfig.console_commands?"}
    B -->|"Yes"| C["Call registered command function\n(config.console_commands)"]
    B -->|"No"| D{"can_renpy()\nTrue?"}
    D -->|"Yes"| E["Try parse as\nRen'Py statement"]
    E -->|"Success"| F["Run via renpy script context\nScriptErrorHandler installed"]
    E -->|"ParseError"| G["Try Python eval()"]
    D -->|"No"| G
    G -->|"Success"| H["Display repr(result)\nusing aRepr"]
    G -->|"SyntaxError"| I["Try Python exec()"]
    I -->|"Success"| J["No output (side effects only)"]
    I -->|"Exception"| K["Display formatted traceback\nusing _ExceptionPrintContext"]
    F -->|"Exception"| K
```

**`ScriptErrorHandler`** [renpy/common/00console.rpy:500-516]() is installed as `renpy.game.context().exception_handler` when running Ren'Py statements. On error, it captures the exception into the current `ConsoleHistoryEntry`, unwinds the call stack to the console's depth, and jumps to `_console`.

Sources: [renpy/common/00console.rpy:500-650]()

---

### Stdout/Stderr Capture

`stdout_line()` and `stderr_line()` [renpy/common/00console.rpy:477-497]() are registered as callbacks on `config.stdout_callbacks` and `config.stderr_callbacks`. They append `(is_error, line)` tuples to `stdio_lines` (a module-level list) when the console or developer mode is active. `DebugConsole.show_stdio()` drains this list into history entries before each interaction.

Sources: [renpy/common/00console.rpy:477-497]()

---

### Built-in Commands

Commands are registered in `config.console_commands` using the `@command` decorator inside the `_console` namespace.

| Command | Effect |
|---|---|
| `help` | Prints a help summary |
| `quit` | Calls `renpy.quit()` |
| `save [slot]` | Saves the current game |
| `load <slot>` | Loads a save slot |
| `jump <label>` | Jumps to a Ren'Py label |
| `reload` | Reloads the game script |
| `watch <expr>` | Adds an expression to the watch overlay |
| `unwatch <expr>` | Removes an expression from the watch overlay |
| `unwatch_all` | Clears all watched expressions |
| `short` / `long` | Toggles truncation of console output |
| `escape` / `unescape` | Toggles `\\uXXXX` encoding of non-ASCII in output |

Custom commands can be added via `config.console_commands["name"] = func` where `func` takes a `Lexer` and returns a result string or None.

**Expression watching:** The `watch` command adds entries to `TracedExpressionsList` [renpy/common/00console.rpy:403-404](). These are re-evaluated each frame and displayed in the `screen _console_trace` overlay (top-right corner) using `traced_aRepr`.

Sources: [renpy/common/00console.rpy:403-404]()

---

### Configuration Variables

| Variable | Default | Purpose |
|---|---|---|
| `config.console` | `False` | Enable console without `config.developer` |
| `config.console_history_size` | `100` | Maximum history entries |
| `config.console_history_lines` | `1000` | Maximum total lines across history |
| `config.console_commands` | `{}` | Dict of custom command functions |
| `config.console_callback` | `None` | Pre-execution hook: `callback(lines) -> lines` |
| `persistent._console_short` | `True` | Truncate long output |
| `persistent._console_traced_short` | `True` | Truncate watch overlay values |
| `persistent._console_unicode_escaping` | `False` | Escape non-ASCII in output |

Sources: [renpy/common/00console.rpy:106-125]()

---

### Console Data Flow Diagram

Diagram: Console Entity and Data Flow
```mermaid
classDiagram
    class DebugConsole {
        +history: BoundedList
        +line_history: BoundedList
        +lines: list
        +interact()
        +run(lines)
        +show_stdio()
        +backup()
        +can_renpy() bool
    }
    class ConsoleHistoryEntry {
        +command: str
        +result: str
        +is_error: bool
        +lines: int
        +update_lines()
    }
    class BoundedList {
        +size: int
        +lines: int
        +append(value)
        +clear()
    }
    class TracedExpressionsList {
        +NoRollback
    }
    class ScriptErrorHandler {
        +target_depth: int
        +__call__(traceback_exception)
    }
    class PrettyRepr {
        +maxstring: int
        +repr_RevertableList()
        +repr_RevertableDict()
        +repr_Matrix()
    }
    DebugConsole --> BoundedList : "history"
    DebugConsole --> BoundedList : "line_history"
    BoundedList --> ConsoleHistoryEntry : "stores"
    DebugConsole --> TracedExpressionsList : "watch list"
    DebugConsole --> ScriptErrorHandler : "installs on context"
    DebugConsole --> PrettyRepr : "aRepr / traced_aRepr"
```
Sources: [renpy/common/00console.rpy:126-900]()

---

## Developer Screen and Tools

The `screen _developer` [renpy/common/_developer/developer.rpym:27-96]() is a modal menu (`zorder 1051`) that acts as a launchpad for all developer tools. It is only loaded when `config.developer` is `True` (triggered by `init 1700` in `renpy/common/00library.rpy`).

---

### Variable Viewer and Persistent Viewer

**`label _variable_viewer`** [renpy/common/_developer/developer.rpym:220-265]() iterates all store dictionaries in `renpy.python.store_dicts`, collects every variable that has appeared in `ever_been_changed`, and displays them as `name = repr(value)` pairs using `reprlib.Repr(maxstring=120)`.

- Variables starting with `_` (but not `__`) and `__00` are excluded.
- Deleted variables show `"deleted"` and can be toggled on/off.
- The screen is `screen _variable_viewer(title, all_entries, deleted_entries)` [renpy/common/_developer/developer.rpym:174-217]().

**`label _persistent_viewer`** [renpy/common/_developer/developer.rpym:269-298]() does the same for `persistent.__dict__`, showing all persistent variables.

Sources: [renpy/common/_developer/developer.rpym:174-298]()

---

### Image Load Log

**`screen _image_load_log`** [renpy/common/_developer/developer.rpym:524-570]() is a draggable overlay (`zorder 1500`) toggled by `K_F4`. It displays:

- The 5 most recently loaded images from `renpy.get_image_load_log(5)`
- Current GPU texture memory: `renpy.get_texture_size()` → `(bytes, count)`
- Image cache occupancy: `renpy.display.im.cache.get_current_size(2)` as a percentage of `renpy.display.im.cache.cache_limit`

Sources: [renpy/common/_developer/developer.rpym:524-570]()

---

### Image Attributes

**`screen _image_attributes`** [renpy/common/_developer/developer.rpym:98-163]() iterates `renpy.display.scenelists.ordered_layers` and for each layer shows:

- Hidden tags: `renpy.get_hidden_tags(layer)`
- Showing tags: `renpy.get_showing_tags(layer, sort=True)`
- Active transforms: `renpy.layer_has_transforms(layer)` (show layer, camera, config.layer_transforms)
- Per-tag attributes: `renpy.get_attributes(name, layer=layer)`

Sources: [renpy/common/_developer/developer.rpym:98-163]()

---

### Image Inspector

**`screen _inspector`** and **`screen _full_inspector`** in `renpy/common/_developer/inspector.rpym` display the tree of displayables under the mouse cursor. The `inspector` keymap binding triggers the partial view; `full_inspector` triggers the complete tree.

Sources: [renpy/common/00keymap.rpy:48-49]()

---

### Image Location Picker

**`label _image_location_picker`** [renpy/common/_developer/developer.rpym:464-498]() lets the developer browse all image files (`renpy.list_files()`) and open them in an interactive viewer. The viewer uses an `areapicker` displayable to let the user click a point or drag a rectangle; the result is copied to the clipboard as `(x, y)` or `(x, y, w, h)`.

Sources: [renpy/common/_developer/developer.rpym:464-498]()

---

### Filename and Line Display

**`screen _filename_and_line`** is a small overlay showing the current script filename and line number. It is toggled from the developer menu.

Sources: [renpy/common/_developer/developer.rpym:81-86]()

---

### Missing Image Placeholders

When `config.developer` is `True`, three callbacks are installed [renpy/common/_developer/developer.rpym:305-339]() for missing images:

| Callback | Behavior |
|---|---|
| `config.missing_show` | Returns a `Placeholder("bg")` or `Placeholder()` depending on whether the layer is empty |
| `config.missing_hide` | Returns `True` to silently suppress the error |
| `config.missing_scene` | Returns `True` to silently suppress the error |

These prevent crashes on missing images during development while making them visually obvious.

Sources: [renpy/common/_developer/developer.rpym:305-339]()

---

### Memory Profiling and Logging

Ren'Py includes memory profiling utilities via the `renpy.memory` module and file logging via `renpy.log`.

- **Memory Profile (`K_F7`)**: Triggers `_memory_profile()` which calls `renpy.memory.diff_memory()` to log object count differences and memory allocations to help track down leaks or retain cycles.
- **Logging (`renpy/log.py`)**: The `log.open(name, append, developer, flush)` function returns a `LogFile` instance that handles safe writes, automatic platform/version stamps, and flushing.

Sources: [renpy/common/00keymap.rpy:159](), [renpy/log.py:42-203]()

---

### Developer Tools Architecture

Diagram: Developer Tools Entity Relationship
```mermaid
flowchart TD
    kbd1["shift_K_d / alt_K_d"] -->|"_developer() action"| devscreen["screen _developer\n(developer.rpym)"]
    kbd2["shift_K_o / alt_shift_K_o"] -->|"_console.enter"| console["DebugConsole\n(00console.rpy)"]
    kbd3["shift_K_i"] -->|"inspector keymap"| inspector["screen _inspector\n(inspector.rpym)"]
    kbd4["K_F4"] -->|"image_load_log keymap"| loadlog["screen _image_load_log\n(developer.rpym)"]
    kbd5["noshift_K_d"] -->|"director.Start()"| director["Interactive Director\n(00director.rpy)"]
    kbd6["shift_K_e"] -->|"_launch_editor()"| editor["External editor\nrenpy.launch_editor()"]
    kbd7["K_F3"] -->|"ToggleScreen"| perf["screen _performance"]

    devscreen --> console
    devscreen --> director
    devscreen --> varview["label _variable_viewer\n(developer.rpym)"]
    devscreen --> persview["label _persistent_viewer\n(developer.rpym)"]
    devscreen --> imgpick["label _image_location_picker\n(developer.rpym)"]
    devscreen --> imgattr["screen _image_attributes\n(developer.rpym)"]
    devscreen --> fnline["screen _filename_and_line\n(developer.rpym)"]
    devscreen --> loadlog
    devscreen --> transinfo["screen _translation_info"]
```
Sources: [renpy/common/_developer/developer.rpym:27-570](), [renpy/common/00keymap.rpy:35-163](), [renpy/common/00console.rpy:519-700]()

---

## Interactive Director

The Interactive Director is loaded as the `_developer/director` module and exposes the `director` namespace. It intercepts Ren'Py script execution to allow live editing of show, scene, play, stop, voice, and other statements.

Key entry points:

| Symbol | Description |
|---|---|
| `director.Start()` | Action that activates the director; also bound to the `director` keymap (`noshift_K_d`) |
| `director.ToggleShown()` | Action for the speech bubble editor (distinct from the director itself) |

When active, the director presents a HUD overlay. After the developer modifies a statement through the HUD, the director calls `scriptedit` functions to write the change back to the source `.rpy` file on disk, then triggers a script reload. This makes script changes persist across sessions.

The director is active only when `config.developer` is `True`.

Sources: [renpy/common/00director.rpy:1-100](), [renpy/common/_developer/developer.rpym:44-46]()

---

## Developer Keyboard Shortcuts Reference

All bindings are defined in `renpy/common/00keymap.rpy` and wired to handler functions in the keymap dictionary.

| Action Name | Default Keys | Handler / Purpose |
|---|---|---|
| `developer` | `shift_K_d`, `alt_K_d` | Shows `screen _developer` |
| `console` | `shift_K_o`, `alt_shift_K_o` | `_console.enter` |
| `inspector` | `shift_K_i`, `alt_noshift_K_i` | Shows `screen _inspector` |
| `full_inspector` | `alt_shift_K_i` | Shows `screen _full_inspector` |
| `reload_game` | `shift_K_r`, `alt_K_r` | Force-reloads or autoreloads game script |
| `launch_editor` | `shift_K_e` | `renpy.launch_editor()` at current line |
| `image_load_log` | `K_F4` | Toggles `screen _image_load_log` |
| `performance` | `K_F3` | Toggles `screen _performance` |
| `profile_once` | `K_F8` | One render-frame profile |
| `memory_profile` | `K_F7` | `renpy.memory.diff_memory()` |
| `progress_screen` | `K_F2`, `alt_shift_K_p` | Toggles `screen _progress` |
| `director` | `noshift_K_d` | `director.Start()` |
| `bubble_editor` | `shift_K_b`, `alt_K_b` | `bubble.ToggleShown()` |

Sources: [renpy/common/00keymap.rpy:35-163]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/testcases.rpy](launcher/game/testcases.rpy)
- [renpy/asynctask.py](renpy/asynctask.py)
- [renpy/test/testast.py](renpy/test/testast.py)
- [renpy/test/testexecution.py](renpy/test/testexecution.py)
- [renpy/test/testfilter.py](renpy/test/testfilter.py)
- [renpy/test/testfocus.py](renpy/test/testfocus.py)
- [renpy/test/testkey.py](renpy/test/testkey.py)
- [renpy/test/testmouse.py](renpy/test/testmouse.py)
- [renpy/test/testparser.py](renpy/test/testparser.py)
- [renpy/test/testreporter.py](renpy/test/testreporter.py)
- [renpy/test/testsettings.py](renpy/test/testsettings.py)
- [renpy/test/types.py](renpy/test/types.py)
- [scripts/run-headless.sh](scripts/run-headless.sh)
- [sphinx/source/environment_variables.rst](sphinx/source/environment_variables.rst)
- [sphinx/source/testcases.rst](sphinx/source/testcases.rst)
- [testcases/game/tests/global.rpy](testcases/game/tests/global.rpy)
- [testcases/game/tests/test_generator_tasks.rpy](testcases/game/tests/test_generator_tasks.rpy)
- [testcases/game/tests/test_particle.rpy](testcases/game/tests/test_particle.rpy)
- [testcases/game/tests/test_shaders.rpy](testcases/game/tests/test_shaders.rpy)
- [testcases/game/tests/test_testcase.rpy](testcases/game/tests/test_testcase.rpy)
- [testcases/game/tests/test_textshaders.rpy](testcases/game/tests/test_textshaders.rpy)
- [the_question/game/testcases.rpy](the_question/game/testcases.rpy)
- [tutorial/game/testcases.rpy](tutorial/game/testcases.rpy)
- [unittests/__init__.py](unittests/__init__.py)
- [unittests/renpy_test_support.py](unittests/renpy_test_support.py)
- [unittests/test_asynctask.py](unittests/test_asynctask.py)
- [unittests/test_particle.py](unittests/test_particle.py)
- [unittests/test_persistent_tasks.py](unittests/test_persistent_tasks.py)
- [unittests/test_prediction.py](unittests/test_prediction.py)
- [unittests/test_renpy_test_support.py](unittests/test_renpy_test_support.py)
- [unittests/test_savelocation_background.py](unittests/test_savelocation_background.py)
- [unittests/test_test_input.py](unittests/test_test_input.py)
- [unittests/test_test_window.py](unittests/test_test_window.py)
- [unittests/test_warp.py](unittests/test_warp.py)

</details>



This page documents Ren'Py's automated testing framework, located under `renpy/test/` [renpy/test/testast.py:1-50](). It covers the test script language (`testcase` and `testsuite` statements) [sphinx/source/testcases.rst:9-10](), the AST node hierarchy [renpy/test/testast.py:55-140](), the parser [renpy/test/testparser.py:31-46](), the execution loop and phase controller [renpy/test/testexecution.py:530-626](), input simulation utilities [renpy/test/testfocus.py:1-30](), and the outcome reporting system [renpy/test/testreporter.py:46-122](). It also covers the `testcases/` sample test project and the `unittests/` pytest suite. For general error handling and developer debugging tools, see [Error Handling and Debugging](#7.3). For the launcher's "Run Testcases" button integration, see [Launcher and Project Management](#7.1).

---

## Overview

The testing framework allows game authors to write declarative test scripts directly in `.rpy` files (`testcases.rpy`) [sphinx/source/testcases.rst:5-10](). These scripts are parsed into an AST, then executed frame-by-frame alongside the normal game loop [renpy/test/testexecution.py:66-93](). Tests simulate user input (mouse clicks, key presses) [renpy/test/testmouse.py:31-116](), inspect screen state and focus regions [renpy/test/testfocus.py:30-48](), assert conditions [sphinx/source/testcases.rst:78-87](), and report results [renpy/test/testreporter.py:46-122](). The system supports headless execution, test filtering, parameterization, and lifecycle hooks [sphinx/source/testcases.rst:65-88]().

**Module Layout:**

| File | Role |
|---|---|
| `renpy/test/testast.py` | AST node classes (`Node`, `TestCase`, `TestSuite`, `Block`) |
| `renpy/test/testparser.py` | Statement parser, `ParseTrie`, `@test_statement` |
| `renpy/test/testexecution.py` | Execution engine, `NodeExecutor`, `TestPhaseController` |
| `renpy/test/testfocus.py` | Focus resolution, `find_focus`, `find_position` |
| `renpy/test/testmouse.py` | Mouse event injection, click/move/scroll |
| `renpy/test/testkey.py` | Keyboard event injection, keysym translation |
| `renpy/test/testreporter.py` | Outcome tracking, `BaseOutcome`, `TestSuiteOutcome` |
| `renpy/test/testsettings.py` | Runtime settings (`_test` dataclass) |
| `renpy/test/types.py` | Shared type aliases, exceptions (`RenpyTestException`, etc.) |

Sources: [renpy/test/testast.py:1-50](), [renpy/test/testexecution.py:1-50](), [renpy/test/testparser.py:1-50]()

---

## Module Dependency Diagram

**Diagram: Module relationships in `renpy/test/` bridging script parsing to execution and reporting**

```mermaid
graph TD
    testparser["testparser.py\n(test_statements, parse_block)"] --> testast["testast.py\n(Node, TestCase, TestSuite, ...)"]
    testexecution["testexecution.py\n(NodeExecutor, TestPhaseController)"] --> testast
    testexecution --> testreporter["testreporter.py\n(BaseOutcome, reporter)"]
    testexecution --> testsettings["testsettings.py\n(_test: TestSettings)"]
    testast --> testfocus["testfocus.py\n(find_focus, find_position)"]
    testast --> testmouse["testmouse.py\n(click_mouse, move_mouse)"]
    testast --> testkey["testkey.py\n(down, up, queue_keysym)"]
    testast --> types["types.py\n(RenpyTestException, HookType, ...)"]
    testreporter --> testast
    testexecution --> types
```

Sources: [renpy/test/testast.py:27-41](), [renpy/test/testexecution.py:27-34](), [renpy/test/testreporter.py:30-34]()

---

## Test Script Language

Test scripts are written in `.rpy` files using two top-level statements: `testcase` and `testsuite` [sphinx/source/testcases.rst:9-10](). They are parsed by the Ren'Py lexer via the `test_statement` decorator in `renpy/test/testparser.py` [renpy/test/testparser.py:34-46]().

### `testcase` Statement

Defines a named, executable test case. The body contains test actions, flow control, and assertions [sphinx/source/testcases.rst:71-87]().

```renpy
testcase my_test:
    description "Tests the main menu."
    enabled True
    only False
    xfail False
    parameter x = [1, 2, 3]

    click "Start"
    advance until screen "choice"
    click "Yes."
```

**Properties:**

| Property | Type | Default | Description |
|---|---|---|---|
| `description` | string | `""` | Description shown in the test report |
| `enabled` | bool expr | `True` | If `False`, the test case is skipped |
| `only` | bool expr | `False` | If `True`, only tests with `only True` run |
| `xfail` | bool expr | `False` | If `True`, failures are reported as `XFAILED` |
| `parameter` | `name = [values]` | none | Runs the test once per value (Cartesian product if multiple) |

Sources: [sphinx/source/testcases.rst:46-93](), [renpy/test/testparser.py:492-521]()

### `testsuite` Statement

Groups test cases and sub-suites [sphinx/source/testcases.rst:9-10](). Supports all `testcase` properties plus lifecycle hooks (`setup`, `before testcase`, `after testcase`, `before testsuite`, `after testsuite`, `teardown`) [tutorial/game/testcases.rpy:4-37]().

```renpy
testsuite my_suite:
    setup:
        run Jump("start")

    before testcase:
        $ _test.timeout = 5.0

    after testcase:
        run MainMenu(confirm=False)

    teardown:
        exit

    testcase case_a:
        click "Button A"
```

**Hooks:**

| Hook | When it runs |
|---|---|
| `setup` | Once before any subtests in the suite |
| `before testsuite` | Before each child testsuite execution |
| `before testcase` | Before each child testcase execution |
| `after testcase` | After each child testcase (guaranteed, even on failure) |
| `after testsuite` | After each child testsuite (guaranteed, even on failure) |
| `teardown` | Once after all subtests complete (guaranteed, even on failure) |

Sources: [sphinx/source/testcases.rst:107-156](), [renpy/test/testparser.py:374-488](), [tutorial/game/testcases.rpy:4-37]()

### Parameterized Tests

Multiple `parameter` lines produce a Cartesian product of test runs [testcases/game/tests/test_testcase.rpy:96-104](). Tuple patterns unpack multiple variables per run [testcases/game/tests/test_testcase.rpy:75-76]().

Sources: [renpy/test/testast.py:296-312](), [testcases/game/tests/test_testcase.rpy:70-104]()

---

## AST Node Hierarchy

Every test statement compiles to a subclass of `Node` defined in `renpy/test/testast.py` [renpy/test/testast.py:55-140]().

**Diagram: AST class hierarchy connecting `renpy.test.testast` classes**

```mermaid
classDiagram
    class Node {
        +filename
        +linenumber
        +next: Node
        +done: bool
        +ready() bool
        +start() NodeState
        +execute(state, t) NodeState
        +chain(next)
    }
    class Block {
        +block: list~Node~
        +name: str
    }
    class BaseTestBlock {
        +parent: TestSuite
        +xfail_expr: str
    }
    class TestCase {
        +description: str
        +enabled: bool
        +parameters: list
    }
    class TestSuite {
        +subtests: list~TestCase~
        +setup: TestHook
        +teardown: TestHook
    }
    class Selector {
        +element
    }
    class Click {
        +selector: Selector
        +position: str
    }
    class Advance {
        +node: Node
    }

    Node <|-- Block
    Block <|-- BaseTestBlock
    BaseTestBlock <|-- TestCase
    TestCase <|-- TestSuite
    Node <|-- Selector
    Selector <|-- Click
    Node <|-- Advance
```

Sources: [renpy/test/testast.py:55-146](), [renpy/test/testast.py:183-518]()

### Node Execution Contract

Each `Node` subclass implements three core methods [renpy/test/testast.py:102-132]():
- `ready()`: Returns `True` when execution preconditions are met [renpy/test/testast.py:102-106]().
- `start()`: Called once when the node begins execution; returns initial `NodeState` [renpy/test/testast.py:108-115]().
- `execute(state, t)`: Called each frame during rendering. Returning `None` indicates completion and advances to `self.next` [renpy/test/testast.py:117-131]().

Sources: [renpy/test/testast.py:102-137]()

---

## Parser

The parser in `renpy/test/testparser.py` uses Ren'Py's `Lexer` and `ParseTrie` to decode test script grammar [renpy/test/testparser.py:26-46](). The `@test_statement` decorator maps keyword prefixes to handler functions [renpy/test/testparser.py:34-46]().

Key parser functions include `parse_block`, `parse_hook`, `parse_selector`, `parse_condition`, and `parse_until` [renpy/test/testparser.py:596-866]().

Sources: [renpy/test/testparser.py:30-50](), [renpy/test/testparser.py:596-866]()

---

## Execution Engine

### Global State (`testexecution.py`)

Test execution is coordinated by global variables in `renpy/test/testexecution.py`: `testcases`, `suite_stack`, `scope_stack`, `reached_labels`, `node_executor`, and `phase_controller` [renpy/test/testexecution.py:37-45]().

The game loop calls `execute()` periodically during frames when tests are active [renpy/test/testexecution.py:66-93]().

Sources: [renpy/test/testexecution.py:35-96]()

### `TestPhaseController` and `NodeExecutor`

`NodeExecutor` drives individual statement execution frame-by-frame, raising a `RenpyTestTimeoutError` if a node stalls longer than `_test.timeout` [renpy/test/testexecution.py:504-508](). `TestPhaseController` implements the finite state machine driving setup, testcase execution, hooks, parameter cycling, and teardown phases [renpy/test/testexecution.py:530-626]().

Sources: [renpy/test/testexecution.py:399-626]()

---

## Selectors and Input Simulation

### Selectors (`testfocus.py`)

Selectors locate interactive displayables or screen widgets [renpy/test/testfocus.py:30-48](). `find_focus()` searches `renpy.display.focus.focus_list` matching TTS alt-text patterns [renpy/test/testfocus.py:30-48](). `find_position()` resolves displayables to virtual screen coordinates `(x, y)` for simulated mouse placement [renpy/test/testfocus.py:74-149]().

Sources: [renpy/test/testfocus.py:30-189]()

### Mouse and Keyboard Simulation (`testmouse.py`, `testkey.py`)

- `renpy/test/testmouse.py`: Posts synthetic pygame events (`MOUSEMOTION`, `MOUSEBUTTONDOWN`, `MOUSEBUTTONUP`) flagged with `test=True` [renpy/test/testmouse.py:31-116]().
- `renpy/test/testkey.py`: Maps keysyms (e.g. `"K_RETURN"`, `"K_BACKSPACE"`) to pygame keycodes and unicode values, injecting `KEYDOWN` and `KEYUP` events [renpy/test/testkey.py:276-357]().

Sources: [renpy/test/testmouse.py:31-116](), [renpy/test/testkey.py:276-357]()

---

## Test Settings, Reporting, and Test Suites

The `_test` object (`TestSettings` dataclass in `renpy/test/testsettings.py`) controls timeouts, frame rates, and screenshot overwrites [renpy/test/testsettings.py:48-80](). `renpy/test/testreporter.py` tracks test outcomes (`PASSED`, `FAILED`, `XFAILED`, `SKIPPED`) across test suites and test cases [renpy/test/testreporter.py:46-122]().

Projects like `testcases/` [testcases/game/tests/test_testcase.rpy:1-10]() and `tutorial/game/testcases.rpy` [tutorial/game/testcases.rpy:1-40]() provide comprehensive test suites validating engine features, GUI elements, shaders, and text handling.

Sources: [renpy/test/testsettings.py:48-80](), [renpy/test/testreporter.py:46-122](), [testcases/game/tests/test_testcase.rpy:1-10]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/00textshader_ren.py](renpy/common/00textshader_ren.py)
- [sphinx/game/doc.py](sphinx/game/doc.py)
- [sphinx/game/script.rpy](sphinx/game/script.rpy)
- [sphinx/game/shaderdoc.py](sphinx/game/shaderdoc.py)
- [sphinx/source/index.rst](sphinx/source/index.rst)
- [sphinx/source/keywords.py](sphinx/source/keywords.py)
- [sphinx/source/model.rst](sphinx/source/model.rst)
- [sphinx/source/other.rst](sphinx/source/other.rst)
- [sphinx/source/renpydoc.py](sphinx/source/renpydoc.py)
- [sphinx/source/shader_parts.rst](sphinx/source/shader_parts.rst)
- [sphinx/source/textshaders.rst](sphinx/source/textshaders.rst)
- [testcases/game/test_textshaders.rpy](testcases/game/test_textshaders.rpy)
- [tutorial/game/keywords.py](tutorial/game/keywords.py)

</details>



This page documents the toolchain Ren'Py uses to generate its Sphinx-based reference documentation. It covers the orchestration script, the docstring scanner that populates RST include files, the keyword/property list generator, and the shader documentation generator.

This system is separate from the translator or runtime help features. For information about the translation system, see [Translation System](#6.3). For the testing framework, see [Testing Framework](#7.4).

Sources: [sphinx/game/script.rpy:1-60](), [sphinx/game/doc.py:1-546]()

---

## Purpose and Scope

The documentation generation system is a set of Python scripts that run *inside a Ren'Py process* at a very high `init` priority, inspect the live Ren'Py module tree, extract docstrings and metadata, and write RST include files consumed by Sphinx. It also generates two identical `keywords.py` files — one used by the Sphinx theme for syntax highlighting and one used by the in-game tutorial.

The system is only activated when `config.generating_documentation = True` is set.

Sources: [sphinx/game/script.rpy:1-60]()

---

## High-Level Pipeline

**Documentation Generation Pipeline**

```mermaid
flowchart TD
    A["sphinx/game/script.rpy\n(init 1000000 python)"] --> B["shaderdoc.shaders()"]
    A --> C["shaderdoc.textshaders()"]
    A --> D["doc.scan_section() x15"]
    D --> E["doc.scan() per object"]
    E --> F["line_buffer dict\n(section -> lines)"]
    F --> G["doc.write_line_buffer()\n-> sphinx/source/inc/*"]
    A --> H["doc.write_keywords()\n-> sphinx/source/keywords.py\n-> tutorial/game/keywords.py"]
    A --> I["doc.scan_docs()\nbuilds name_kind map"]
    I --> J["doc.write_reserved()\n-> inc/reserved_builtins\n-> inc/reserved_renpy"]
    I --> K["doc.write_pure_const()\n-> inc/pure_vars\n-> inc/const_vars"]
    A --> L["doc.write_easings()\n-> inc/easings"]
    A --> M["doc.write_tq()\n-> source/thequestion.rst"]
    B --> N["inc/shadervertexpriorities\ninc/shaderfragmentpriorities\ninc/shadersource"]
    C --> O["inc/builtintextshaders"]
    A --> P["raise SystemExit"]
```

Sources: [sphinx/game/script.rpy:1-60]()

---

## Entry Point: `script.rpy`

[sphinx/game/script.rpy:1-60]() is a Ren'Py script file that acts as the sole entry point for documentation generation. It is not a normal game script — it sets `config.generating_documentation = True` in `python early` and executes the full documentation pipeline at priority `1000000`, then calls `raise SystemExit` to terminate.

Key behaviors:

| Line | Action |
|------|--------|
| 2 | Sets `config.generating_documentation = True` |
| 4 | Runs at `init 1000000` — after all engine initialization |
| 17–18 | Calls `shaderdoc.shaders()` and `shaderdoc.textshaders()` |
| 20–37 | Calls `doc.scan_section()` for 15 namespace prefixes |
| 39–40 | Flushes `line_buffer` to disk; generates `keywords.py` |
| 42–48 | Generates reserved names, pure/const vars, and easings tables |
| 52 | Calls `doc.check_dups()` to abort on duplicate entries |
| 58 | Calls `renpy_json.main()` for JSON API export |
| 60 | `raise SystemExit` — terminates the Ren'Py process |

The `srcdir` is resolved at runtime: if CWD is the repo root and `sphinx/` exists, `srcdir` is set to `sphinx/source`; otherwise it defaults to `source`. `incdir` is always `srcdir + '/inc'`.

Sources: [sphinx/game/script.rpy:1-60]()

---

## `doc.py` — Docstring Scanner

[sphinx/game/doc.py:1-546]() contains all scanning and writing logic.

### Core Data Structures

| Name | Type | Purpose |
|------|------|---------|
| `line_buffer` | `defaultdict(list)` | Maps section name → list of RST lines |
| `documented` | `defaultdict(list)` | Maps `id(o)` → list of names it was documented under |
| `documented_list` | `list` | Holds live references to all documented objects |
| `name_kind` | `defaultdict(str)` | Maps symbol name → RST directive type (`function`, `class`, `var`) |
| `actions` | `set` | Collects names of `Action` subclasses |

Sources: [sphinx/game/doc.py:1-546]()

### Docstring Format

The scanner in `scan()` recognizes three special directives inside docstrings:

```
:doc: <section> [type]
:args: (arg1, arg2, ...)
:name: <name>
```

- `:doc: section` — required; controls which `inc/` file receives this entry. `type` overrides the auto-detected type (`function`, `class`, `method`, `action`).
- `:args:` — overrides the signature Ren'Py would extract via `inspect.signature`.
- `:name:` — causes `scan()` to skip the object if the caller's name does not match.

If a docstring begins with `WordChars(` (the pattern for Cython-generated signatures), the first paragraph is stripped and used as the argument string instead.

`Action` subclasses are identified via `issubclass(o, renpy.store.Action)` and are forced to type `function` after adding the name to `actions`.

Sources: [sphinx/game/doc.py:250-393]()

### `scan()` and `scan_section()`

**Object Scanning Flow**

```mermaid
flowchart TD
    SS["scan_section(prefix, obj)"] --> DIR["dir(obj)"]
    DIR --> SCAN["scan(prefix+name, attr)"]
    SCAN --> DOC["getdoc(o)"]
    DOC --> NODOC{"doc present?"}
    NODOC -- "No" --> SKIP["return"]
    NODOC -- "Yes" --> PARSE["parse :doc:/:args:/:name: markers"]
    PARSE --> NOSEC{"section found?"}
    NOSEC -- "No" --> SKIP
    NOSEC -- "Yes" --> ARGS["resolve args via inspect.signature"]
    ARGS --> LB["append to line_buffer[section]"]
    LB --> CLASS{"isclass(o)?"}
    CLASS -- "Yes" --> RECURSE["recurse scan() over dir(o)"]
    CLASS -- "No" --> DONE["append to documented_list"]
```

Sources: [sphinx/game/doc.py:250-393]()

The `scan_section()` function [sphinx/game/doc.py:396-402]() iterates `dir(o)` and calls `scan(prefix + n, getattr(o, n))` for each member. The calls in `script.rpy` cover all public Ren'Py namespaces:

| Prefix | Module |
|--------|--------|
| `""` | `renpy.store` |
| `"renpy."` | `renpy` |
| `"renpy.music."` | `renpy.music` |
| `"renpy.audio.filter."` | `renpy.audio.filter` |
| `"theme."` | `theme` |
| `"layout."` | `layout` |
| `"define."` | `define` |
| `"ui."` | `ui` |
| `"im."` | `im` |
| `"im.matrix."` | `im.matrix` |
| `"build."` | `build` |
| `"updater."` | `updater` |
| `"iap."` | `iap` |
| `"achievement."` | `achievement` |
| `"gui."` | `gui` |
| `"layeredimage."` | `layeredimage` |
| `"Matrix."` | `Matrix` |
| `"achievement.steam."` | `_renpysteam` |

Sources: [sphinx/game/script.rpy:20-37](), [sphinx/game/doc.py:396-402]()

### `write_line_buffer()`

[sphinx/game/doc.py:405-429]() iterates `line_buffer` and writes each section's accumulated RST lines to a file at `incdir/<section>`. It skips writing if the file content is unchanged (to avoid spurious rebuilds).

These files are consumed by Sphinx via `.. include:: inc/<section>` directives inside `.rst` source files.

Sources: [sphinx/game/doc.py:405-429]()

### Other Write Functions

| Function | Output file | Content |
|----------|-------------|---------|
| `write_reserved(module, dest, ignore_builtins)` | `inc/reserved_builtins`, `inc/reserved_renpy` | Bullet list of public names |
| `write_pure_const(incdir)` | `inc/pure_vars`, `inc/const_vars` | From `renpy.pyanalysis.pure_functions` / `constants` |
| `write_easings(ns, incdir)` | `inc/easings` | CSV table mapping Ren'Py ease names to easings.net names |
| `write_tq(srcdir)` | `source/thequestion.rst` | Rendered example script from `the_question/game/` |
| `scan_docs(srcdir, incdir)` | (populates `name_kind`) | Reads `.rst` and `inc/` files to build cross-reference type map |
| `check_dups()` | (stderr) | Aborts with exit code 1 if any object was documented twice |

Sources: [sphinx/game/doc.py:405-546]()

---

## Keyword Generation

### `write_keywords()`

[sphinx/game/doc.py:187-218]() generates the `keywords.py` files. It assembles the keyword list from five sources:

```mermaid
flowchart LR
    A["Python stdlib keyword.kwlist"] --> UNION["kwlist set union"]
    B["script_keywords()\nrenpy.parser.statements trie"] --> UNION
    C["sl2_keywords()\nrenpy.sl2.slparser.statements"] --> UNION
    D["ATL_KEYWORDS\n(string constant in doc.py)"] --> UNION
    E["SCRIPT_KEYWORDS + SL2_KEYWORDS\n+ LI_KEYWORDS\n(string constants in doc.py)"] --> UNION
    UNION --> SORTED["sorted kwlist"]
    SORTED --> KWPY["sphinx/source/keywords.py"]
    KWPY --> COPY["shutil.copy\n-> tutorial/game/keywords.py"]
```

Sources: [sphinx/game/doc.py:25-218]()

### `script_keywords()`

[sphinx/game/doc.py:76-90]() traverses the `renpy.parser.statements` trie by iterating `trie.words` recursively. This directly extracts all registered Ren'Py statement keywords. The word `"layer"` is removed from the result (it is a context-sensitive keyword, not a standalone statement).

Sources: [sphinx/game/doc.py:76-90]()

### `sl2_keywords()`

[sphinx/game/doc.py:96-106]() iterates `renpy.sl2.slparser.statements` (a dict-like container of registered SL2 statement names). The names `"icon"` and `"iconbutton"` are excluded.

Sources: [sphinx/game/doc.py:96-106]()

### Expanded Properties

`expanded_sl2_properties()` [sphinx/game/doc.py:154-176]() iterates `renpy.sl2.slparser.properties`, combining each `(prefix, style)` key with `STYLE_PREFIXES` to emit all fully-qualified property names (e.g. `activate_bold`, `hover_bold`, etc.).

`sl2_regexps()` [sphinx/game/doc.py:109-151]() generates compact regex patterns by grouping properties that share the same prefix and style flag, reducing the number of patterns needed for syntax highlighting.

Sources: [sphinx/game/doc.py:109-176]()

### Output Structure of `keywords.py`

Both `sphinx/source/keywords.py` and `tutorial/game/keywords.py` are identical auto-generated files. Their content:

| Variable | Type | Description |
|----------|------|-------------|
| `keywords` | `list[str]` | Sorted list of all keywords |
| `keyword_regex` | `str` | Single regex `a\|b\|c\|...` joining escaped keywords |
| `properties` | `list[str]` | Fully-expanded SL2 property names (excluding keywords) |
| `property_regexes` | `list[str]` | Compact grouped regexes for property highlighting |
| `style_property_regex` | `str` | Regex for style properties from `renpy.style.all_properties` |
| `atl_property_regex` | `str` | Regex for ATL properties from `renpy.atl.PROPERTIES` |

The tutorial copy is written via `shutil.copy` at the end of `write_keywords()` [sphinx/game/doc.py:218](), so both files are always byte-for-byte identical.

Sources: [sphinx/game/doc.py:187-218](), [sphinx/source/keywords.py:1-270](), [tutorial/game/keywords.py:1-270]()

---

## `shaderdoc.py` — Shader Documentation

[sphinx/game/shaderdoc.py:1-126]() generates documentation for two shader categories.

### `shaders(incdir)`

[sphinx/game/shaderdoc.py:9-84]() reads `renpy.gl2.gl2shadercache.shader_part`, sorts parts by name, and writes three include files:

| Output file | Content |
|-------------|---------|
| `inc/shadervertexpriorities` | Ordered list of vertex part priorities with RST cross-reference links |
| `inc/shaderfragmentpriorities` | Ordered list of fragment part priorities with RST cross-reference links |
| `inc/shadersource` | Full source listing: variables, vertex shader GLSL, fragment shader GLSL for each part |

Each shader part is listed under an RST anchor `.. _shader-<name>:` and formatted with its `raw_variables`, `vertex_parts`, and `fragment_parts`. The special part `renpy.ftl` is skipped.

These files are consumed by [sphinx/source/shader_parts.rst:24-45]().

Sources: [sphinx/game/shaderdoc.py:9-84](), [sphinx/source/shader_parts.rst:24-45]()

### `textshaders(incdir)`

[sphinx/game/shaderdoc.py:86-126]() reads `renpy.config.textshaders` (populated by calls to `renpy.register_textshader()`) and writes `inc/builtintextshaders`. For each shader:

1. The `doc` field from the registered shader is extracted and dedented.
2. Uniform names of the form `` `u_textshader_<name>_<field>` `` in the doc text are replaced with short `` `u__<field>` = <default_value> `` forms.
3. An RST `.. textshader:: <name>` directive block is written with the processed doc text.
4. If `include_default` is `False`, a warning line is appended.

The text shader `doc` strings come from `renpy.register_textshader()` calls in [renpy/common/00textshader_ren.py:41-333]() and similar files.

**Shader Documentation Data Flow**

```mermaid
flowchart TD
    REG["renpy.register_textshader(name, doc=...)\nin 00textshader_ren.py"] --> CFG["renpy.config.textshaders dict"]
    CFG --> TDOC["shaderdoc.textshaders()"]
    TDOC --> BTS["inc/builtintextshaders\n(.. textshader:: directives)"]

    PARTS["renpy.gl2.gl2shadercache.shader_part dict"] --> SDOC["shaderdoc.shaders()"]
    SDOC --> SVP["inc/shadervertexpriorities"]
    SDOC --> SFP["inc/shaderfragmentpriorities"]
    SDOC --> SS["inc/shadersource"]

    SVP --> RST["sphinx/source/shader_parts.rst"]
    SFP --> RST
    SS --> RST
```

Sources: [sphinx/game/shaderdoc.py:86-126](), [renpy/common/00textshader_ren.py:41-333]()

---

## Output File Map

The following table summarizes all generated artifacts:

| Generated file | Written by | Consumed by |
|----------------|-----------|-------------|
| `sphinx/source/inc/<section>` | `doc.write_line_buffer()` | Per-topic `.rst` files via `.. include::` |
| `sphinx/source/inc/reserved_builtins` | `doc.write_reserved()` | `reserved.rst` |
| `sphinx/source/inc/reserved_renpy` | `doc.write_reserved()` | `reserved.rst` |
| `sphinx/source/inc/pure_vars` | `doc.write_pure_const()` | `other.rst` |
| `sphinx/source/inc/const_vars` | `doc.write_pure_const()` | `other.rst` |
| `sphinx/source/inc/easings` | `doc.write_easings()` | `transitions.rst` |
| `sphinx/source/inc/console_commands` | `script.rpy` (inline) | `developer_tools.rst` |
| `sphinx/source/inc/shadervertexpriorities` | `shaderdoc.shaders()` | `shader_parts.rst` |
| `sphinx/source/inc/shaderfragmentpriorities` | `shaderdoc.shaders()` | `shader_parts.rst` |
| `sphinx/source/inc/shadersource` | `shaderdoc.shaders()` | `shader_parts.rst` |
| `sphinx/source/inc/builtintextshaders` | `shaderdoc.textshaders()` | `textshaders.rst` |
| `sphinx/source/keywords.py` | `doc.write_keywords()` | Sphinx syntax highlighting extension |
| `tutorial/game/keywords.py` | `doc.write_keywords()` (via `shutil.copy`) | Tutorial game syntax highlighting |
| `sphinx/source/thequestion.rst` | `doc.write_tq()` | `index.rst` |

Sources: [sphinx/game/script.rpy:1-60](), [sphinx/game/doc.py:187-546](), [sphinx/game/shaderdoc.py:1-126]()

---

## Duplicate Detection

`check_dups()` [sphinx/game/doc.py:544-546]() iterates `documented` and checks if any `id(o)` maps to two or more names. If duplicates are found, all pairs are printed and the process exits with code 1. This prevents the same Python object (e.g., an aliased function) from producing two RST entries in the same section.

Sources: [sphinx/game/doc.py:544-546]()

---

# Page: Updater and Security

# Updater and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launcher/game/distribute_gui.rpy](launcher/game/distribute_gui.rpy)
- [launcher/game/installer.py](launcher/game/installer.py)
- [launcher/game/wavedash.rpy](launcher/game/wavedash.rpy)
- [pyproject.toml](pyproject.toml)
- [renpy/common/00achievement.rpy](renpy/common/00achievement.rpy)
- [renpy/common/00steam.rpy](renpy/common/00steam.rpy)
- [renpy/common/00updater.rpy](renpy/common/00updater.rpy)
- [renpy/loadsave.py](renpy/loadsave.py)
- [renpy/persistent.py](renpy/persistent.py)
- [renpy/savelocation.py](renpy/savelocation.py)
- [renpy/savetoken.py](renpy/savetoken.py)
- [renpy/update/__init__.py](renpy/update/__init__.py)
- [renpy/update/common.py](renpy/update/common.py)
- [renpy/update/deferred.py](renpy/update/deferred.py)
- [renpy/update/download.py](renpy/update/download.py)
- [renpy/update/generate.py](renpy/update/generate.py)
- [renpy/update/update.py](renpy/update/update.py)
- [sphinx/.gitignore](sphinx/.gitignore)
- [sphinx/Makefile](sphinx/Makefile)
- [sphinx/game/renpy_json.py](sphinx/game/renpy_json.py)
- [sphinx/source/achievement.rst](sphinx/source/achievement.rst)
- [sphinx/source/fill-translator-credits.py](sphinx/source/fill-translator-credits.py)
- [sphinx/source/gesture.rst](sphinx/source/gesture.rst)
- [sphinx/source/namespaces.rst](sphinx/source/namespaces.rst)
- [sphinx/source/updater.rst](sphinx/source/updater.rst)

</details>



This page covers the in-game update delivery system, the ECDSA cryptographic signing module (`renpy.ecsign`), the save-file security token system (`savetoken.py`), and the launcher installer utilities. These components share a common dependency on the `renpy.ecsign` Cython extension for asymmetric signature operations.

For information about the build and distribution system that produces the update artifacts consumed here, see [Build and Distribution System](#7.2). For information about in-app purchases and cloud sync, see [In-App Purchases, Achievements, and Cloud Sync](#7.7).

---

## Updater System

The updater is implemented entirely in `renpy/common/00updater.rpy` as a Python-in-Ren'Py module initialized at priority `-1500` [renpy/common/00updater.rpy:23-23](). It runs in a background thread and communicates state back to a Ren'Py screen via public fields on the `Updater` object.

### Updater Class and State Machine

The `Updater` class in `renpy/common/00updater.rpy` is a `threading.Thread` subclass [renpy/common/00updater.rpy:80-80](). Its state machine drives the UI display and the sequence of operations.

**State Machine Diagram**

```mermaid
stateDiagram-v2
    stateCHECKING["CHECKING"]
    stateUPDATE_NOT_AVAILABLE["UPDATE_NOT_AVAILABLE"]
    stateUPDATE_AVAILABLE["UPDATE_AVAILABLE"]
    statePREPARING["PREPARING"]
    stateDOWNLOADING["DOWNLOADING"]
    stateUNPACKING["UNPACKING"]
    stateFINISHING["FINISHING"]
    stateDONE["DONE"]
    stateDONE_NO_RESTART["DONE_NO_RESTART"]
    stateCANCELLED["CANCELLED"]
    stateERROR["ERROR"]

    [*] --> stateCHECKING
    stateCHECKING --> stateUPDATE_NOT_AVAILABLE : "no modules to update"
    stateCHECKING --> stateUPDATE_AVAILABLE : "confirm=True, modules found"
    stateCHECKING --> statePREPARING : "confirm=False"
    stateUPDATE_AVAILABLE --> statePREPARING : ".proceed() called"
    stateUPDATE_AVAILABLE --> stateCANCELLED : ".cancel() called"
    statePREPARING --> stateDOWNLOADING : "(RPU: rpu_update init)"
    stateDOWNLOADING --> stateUNPACKING
    stateUNPACKING --> stateFINISHING
    stateFINISHING --> stateDONE : "restart=True"
    stateFINISHING --> stateDONE_NO_RESTART : "restart=False"
    stateDONE --> [*] : ".proceed() calls renpy.quit(relaunch=True)"
    stateDONE_NO_RESTART --> [*] : ".proceed() returns True"
    stateCANCELLED --> [*]
    stateERROR --> [*]
```

The `Updater` exposes these fields for screen consumption:

| Field | Type | Purpose |
|---|---|---|
| `state` | `str` | One of the state constants above |
| `message` | `str\|None` | Error message in `ERROR` state |
| `progress` | `float\|None` | 0.0–1.0 during active operations |
| `can_cancel` | `bool` | Whether `.cancel()` is effective |
| `can_proceed` | `bool` | Whether `.proceed()` is effective |
| `download_total` / `download_done` | `int\|None` | Byte counts during download |
| `write_total` / `write_done` | `int\|None` | Byte counts during write phase |

Sources: [renpy/common/00updater.rpy:80-220]()

### Entry Points

**`update(url, ...)`** [renpy/common/00updater.rpy:1032-1127]()

The primary function to call from game script. Creates an `Updater` thread, starts a repeating timer calling `u.periodic()`, then calls `renpy.call_screen(screen, u=u)`. The default screen name is `"updater"`.

Key parameters:

| Parameter | Default | Description |
|---|---|---|
| `url` | required | URL of the `updates.json` file |
| `base` | `config.basedir` | Root directory to update |
| `force` | `False` | Force update even if versions match |
| `public_key` | `None` | Path to RSA public key PEM (legacy) |
| `simulate` | `None` | `"available"`, `"not_available"`, or `"error"` for UI testing |
| `add` | `[]` | List of DLC package names to add |
| `restart` | `True` | `True`, `False`, or `"utter"` |
| `confirm` | `True` | Prompt user before applying |
| `allow_empty` | `False` | Allow update when no `current.json` exists |
| `done_pause` | `True` | Wait for user input after completion |

**`Update` action** [renpy/common/00updater.rpy:1132-1145]()

A `renpy.pure` `Action` subclass that wraps `update()` for use in screen buttons. Stores all arguments and calls `renpy.invoke_in_new_context(update, ...)` when activated.

**`UpdateVersion(url, check_interval=21600, ...)`** [renpy/common/00updater.rpy:1151-1175]()

Checks for a new version without applying it. Launches a background `Updater(check_only=True, ...)` thread and returns the cached version string from `persistent._update_version[url]`. The check is rate-limited to once per session and once per `check_interval` seconds.

Sources: [renpy/common/00updater.rpy:1032-1175]()

### Persistent State

Two persistent variables track update state across sessions:

- `persistent._update_version` — map from URL to the last known version string (or `None` if up-to-date)
- `persistent._update_last_checked` — map from URL to the last UNIX timestamp the URL was polled

Sources: [renpy/common/00updater.rpy:63-70]()

### Update Execution Flow

**File and Data Flow Diagram**

```mermaid
sequenceDiagram
    participant screen as "updater screen"
    participant Updater as "Updater.run()"
    participant disk as "update/ directory"
    participant server as "remote server"

    Updater->>disk: "load_state(): read current.json"
    Updater->>disk: "test_write(): check permissions"
    Updater->>server: "check_updates(): GET updates.json"
    Updater->>server: "check_updates(): GET updates.ecdsa"
    Updater->>disk: "save updates.json"
    Updater->>Updater: "check_versions(): compare versions"
    Updater->>screen: "state = UPDATE_AVAILABLE"
    screen->>Updater: ".proceed()"
    Updater->>server: "fetch_files_rpu(): GET rpu files"
    Updater->>Updater: "Update.init() computes diff"
    Updater->>server: "Update.update() downloads blocks"
    Updater->>disk: "Update.update() writes files"
    Updater->>disk: "save_state(): write current.json"
    Updater->>disk: "write version.json"
    Updater->>screen: "state = DONE"
```

#### `load_state()` [renpy/common/00updater.rpy:752-767]()

Reads `update/current.json` from the base directory. This file is a JSON object mapping package names to their current file-list state and version metadata. If the file is absent and `allow_empty=True`, starts with an empty state.

#### `check_updates()` [renpy/common/00updater.rpy:783-876]()

Downloads `updates.json` from the server URL. Applies signature verification before parsing. See [Signature Verification](#signature-verification) below. After verification, parses JSON into `self.updates`.

#### `check_versions()` [renpy/common/00updater.rpy:892-929]()

Compares `self.current_state` (from `current.json`) against `self.updates` (from server). Builds `self.modules` — the list of package names requiring update. If `add` packages were specified, those are used instead.

#### `rpu_update()` [renpy/common/00updater.rpy:464-555]()

Handles the RPU (Ren'Py Update) format:

1. Loads current file lists via `FileList.from_current_json()` from `renpy.update.common`
2. Calls `fetch_files_rpu()` to download and verify the remote file list for each module
3. Creates a `renpy.update.update.Update` object with a `progress_callback`
4. Calls `Update.init()` to compute which blocks need downloading
5. Prompts the user if `confirm=True`
6. Calls `Update.update()` to apply the delta
7. Writes updated `current.json` and `version.json`

`fetch_files_rpu()` [renpy/common/00updater.rpy:410-433]() downloads the file list at `updates[module]["rpu_url"]`, verifies it against `updates[module]["rpu_digest"]` (SHA-256), decompresses with `zlib`, and deserializes as a `FileList`.

Sources: [renpy/common/00updater.rpy:328-555](), [renpy/common/00updater.rpy:752-929]()

### Signature Verification

The `check_updates()` method resolves a key file in this priority order:

1. `update/key.pem` — installed by the update/downloader app
2. `config.basedir/public_key.pem` — bundled with a downloader app
3. `config.basedir/update/key.pem` — bundled with the game itself

If a key file is found, ECDSA verification is performed:
- Downloads `updates.ecdsa` (adjacent to `updates.json`)
- Reads 64-byte signature blocks in sequence
- Calls `renpy.ecsign.verify_data(updates_json, verifying_key, signature)`
- Any passing signature sets `verified = True`

Legacy RSA verification is also supported if a `public_key` parameter was provided. If `require_verified` is `True` but `verified` is `False`, `UpdateError` is raised.

Sources: [renpy/common/00updater.rpy:783-876]()

---

## ECDSA Module: `renpy.ecsign`

The `renpy.ecsign` Cython extension provides ECDSA P-256 signing and verification. It is used by the updater, save token system, and launcher installer. The Python API is defined in `renpy/ecsign.pyx` [renpy/ecsign.pyx:50-154]() and declared in `renpy/ecsign.pyi` [renpy/ecsign.pyi:22-76]().

### Architecture

```mermaid
graph TD
    ecsign_pyx["renpy/ecsign.pyx"] --> ec_sign_core_h["src/ec_sign_core.h"]
    ec_sign_core_h --> ec_sign_core_c["src/ec_sign_core.c"]
    ec_sign_core_h --> ec_sign_core_web_c["src/ec_sign_core_web.c"]
    ec_sign_core_c --> openssl["OpenSSL EVP API"]
    ec_sign_core_web_c --> webcrypto["WebCrypto subtle API"]
```

The C implementation is selected at compile time: `ec_sign_core.c` uses OpenSSL's `EVP_*` API on desktop and mobile platforms; `ec_sign_core_web.c` uses `EM_ASYNC_JS` wrappers around `crypto.subtle` for Emscripten/web builds.

Sources: [src/Setup:10-10](), [src/ec_sign_core.h:1-37]()

### Python API

All keys are passed as raw DER-encoded `bytes`. Signatures are always 64 bytes (raw R\|\|S encoding, not DER-wrapped).

| Function | Signature | Description |
|---|---|---|
| `generate_private_key()` | `() → bytes\|None` | Generates a new P-256 private key in DER (PKCS\#8) format |
| `get_public_key_from_private(private_key)` | `(bytes) → bytes\|None` | Extracts the SubjectPublicKeyInfo (SPKI) DER from a private key |
| `sign_data(data, private_key)` | `(bytes, bytes) → bytes` | ECDSA-SHA1 signature; returns 64-byte raw R\|\|S |
| `verify_data(data, public_key, sign)` | `(bytes, bytes, bytes) → bool` | Verifies a 64-byte ECDSA-SHA1 signature |
| `validate_private_key(private_key)` | `(bytes) → bool` | True if bytes are a valid private key |
| `validate_public_key(public_key)` | `(bytes) → bool` | True if bytes are a valid public key |
| `pem_to_der(pem)` | `(bytes\|str) → bytes` | Strips PEM armor and base64-decodes to DER |
| `der_to_pem(der, name)` | `(bytes, str) → bytes` | Wraps DER in PEM armor with header `-----BEGIN {name} KEY-----` |

Sources: [renpy/ecsign.pyx:50-154](), [renpy/ecsign.pyi:22-76]()

### C-level Functions

The Cython layer calls these C functions declared in `ec_sign_core.h`:

| C Function | Description |
|---|---|
| `ECSign(priv_key_der, key_len, data, data_len, signature, 64)` | Signs data; writes 64-byte raw signature |
| `ECVerify(pub_key_der, key_len, data, data_len, signature, 64)` | Verifies a 64-byte signature |
| `ECGeneratePrivateKey(&priv_key_der, &priv_len)` | Generates P-256 PKCS\#8 private key |
| `ECGetPublicKeyFromPrivate(priv_der, priv_len, &pub_der, &pub_len)` | Extracts SPKI public key |
| `ECValidateKey(public, key_der, key_len)` | Validates a key (0=private, 1=public) |

The desktop implementation in `ec_sign_core.c` converts the raw R\|\|S format to/from DER-encoded signatures for use with `EVP_DigestSign*` / `EVP_DigestVerify*` [src/ec_sign_core.c:279-279]().

Sources: [src/ec_sign_core.h:29-35](), [src/ec_sign_core.c:52-128]()

---

## Save Token System: `renpy/savetoken.py`

The save token system protects players from loading save files that were created outside their normal game installation, reducing the risk from malicious save files. It signs save data with a per-installation ECDSA key and prompts the user when loading a save signed by an unknown key.

### Component Map

```mermaid
graph TD
    init_tokens["init_tokens()"] --> create_token["create_token(filename)"]
    init_tokens --> load_tokens["load_tokens(keys_fn)"]
    init_tokens --> upgrade_all_savefiles["upgrade_all_savefiles()"]
    loadsave["renpy.loadsave"] --> sign_data_st["sign_data(data)"]
    loadsave --> check_load["check_load(log, signatures)"]
    loadsave --> check_persistent["check_persistent(data, signatures)"]
    sign_data_st --> ecsign_sign["renpy.ecsign.sign_data()"]
    check_load --> verify_data_st["verify_data(data, signatures)"]
    verify_data_st --> ecsign_verify["renpy.ecsign.verify_data()"]
    create_token --> ecsign_gen["renpy.ecsign.generate_private_key()"]
```

Sources: [renpy/savetoken.py:81-193]()

### Key Storage Format

Keys are stored in a text file at `<token_dir>/security_keys.txt`. Each line has one of these formats:

```
signing-key    <base64(private_key_der)>  <base64(public_key_der)>
verifying-key  <base64(public_key_der)>
signature      <base64(public_key_der)>   <base64(signature_bytes)>
```

The `encode_line()` and `decode_line()` functions in `renpy/savetoken.py` handle this format [renpy/savetoken.py:46-78]().

### Initialization: `init_tokens()` [renpy/savetoken.py:285-346]()

Called from `init()` at game startup:

1. Resolves `token_dir` via `renpy.__main__.path_to_saves(gamedir, "tokens")`
2. Loads `security_keys.txt` via `load_tokens()` if it exists
3. If no signing keys exist, generates a new key pair via `create_token()` and reloads
4. Appends any keys from `renpy.config.save_token_keys` to `verifying_keys`
5. Sets `should_upgrade = True` if the current game has not yet been flagged in `upgraded.txt`

### Save and Load Hooks

**`sign_data(data)`** [renpy/savetoken.py:81-94]()

Signs the save `log` bytes with all `signing_keys`. Returns a multi-line string of `signature` lines, each containing the corresponding public key and the ECDSA signature.

**`check_load(log, signatures)`** [renpy/savetoken.py:134-178]()

Called when loading a save file. If signature verification fails:
1. Prompts user with `gui.UNKNOWN_TOKEN`
2. Optionally prompts user with `gui.TRUST_TOKEN` to add the unknown key to `security_keys.txt`
3. Returns `False` if user declines

On Emscripten, the web sandbox bypasses this check.

**`check_persistent(data, signatures)`** [renpy/savetoken.py:181-192]()

Similar check for persistent data. Always passes if `should_upgrade` is `True`.

### Save Upgrade Process

`upgrade_all_savefiles()` iterates all saves from `renpy.loadsave.location.list_files()` and calls `upgrade_savefile(fn)` on each, appending a `signatures` entry to the zip archive [renpy/savetoken.py:237-256](). It records completion in `upgraded.txt` to avoid redundant work on subsequent launches.

Sources: [renpy/savetoken.py:81-256]()

---

## Launcher Installer Module: `launcher/game/installer.py`

The installer module provides utilities for the Ren'Py launcher to download and apply packages. It is used exclusively within the launcher process.

### Path System

All paths pass through `_path(filename)` [launcher/game/installer.py:78-106](), which resolves special prefixes:

| Prefix | Resolves to |
|---|---|
| `temp:` | `<renpy_base>/tmp/installer/<rest>` |
| `backup:` | `<renpy_base>/tmp/installer/backups/<basename>.<timestamp>` |
| `renpy:` | `<renpy_base>/<rest>` |
| *(none)* | `<target>/<filename>` |

`set_target(directory)` [launcher/game/installer.py:65-75]() sets the working directory and cleans stale temp files older than 3 days.

### Key Functions

| Function | Description |
|---|---|
| `download(url, filename, hash=None)` | Downloads URL to a path; verifies SHA-256 hash if provided; reports progress via `interface.processing()` [launcher/game/installer.py:174-220]() |
| `unpack(archive, destination)` | Extracts `.zip` or `.tar.*` archives |
| `remove(filename)` | Moves file to backup before deletion |
| `run(*args, **kwargs)` | Executes a subprocess in `target` directory |
| `manifest(url, renpy=False, insecure=False)` | Downloads and executes a manifest script |
| `local_manifest(filename, renpy=False)` | Executes a local manifest script |

### Manifest Signature Verification

`manifest()` [launcher/game/installer.py:441-481]() verifies manifest scripts before executing them:

1. Downloads `<url>` to `temp:manifest.py`
2. Downloads `<url>.sig` to `temp:manifest.py.sig`
3. Loads `renpy_ecdsa_public.pem` from Ren'Py's game files
4. Calls `renpy.ecsign.pem_to_der()` to decode the key
5. Calls `renpy.ecsign.verify_data(manifest, key, sig)` — aborts if verification fails
6. Calls `exec(manifest, {}, {})` in a clean namespace

Sources: [launcher/game/installer.py:441-481]()

---

## Cross-Component Relationships

```mermaid
graph LR
    updater["00updater.rpy"] -- "verify updates.json" --> ecsign["renpy.ecsign"]
    savetoken["savetoken.py"] -- "sign/verify saves" --> ecsign
    installer_py["installer.py"] -- "verify manifest" --> ecsign
    distribute_gui["distribute_gui.rpy"] -- "generate update.pem" --> ecsign
    ecsign -- "calls" --> ec_sign_core["ec_sign_core.c / .web.c"]
    updater -- "reads/writes" --> current_json["update/current.json"]
    updater -- "downloads" --> updates_json["updates.json + updates.ecdsa"]
    savetoken -- "reads/writes" --> security_keys["security_keys.txt"]
```

Sources: [renpy/common/00updater.rpy:820-831](), [renpy/savetoken.py:30-31](), [launcher/game/installer.py:453-453](), [launcher/game/distribute_gui.rpy:275-279]()

---

# Page: In-App Purchases, Achievements, and Cloud Sync

# In-App Purchases, Achievements, and Cloud Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/common/00achievement.rpy](renpy/common/00achievement.rpy)
- [renpy/common/00director.rpy](renpy/common/00director.rpy)
- [renpy/common/00gamepad.rpy](renpy/common/00gamepad.rpy)
- [renpy/common/00gltest.rpy](renpy/common/00gltest.rpy)
- [renpy/common/00iap.rpy](renpy/common/00iap.rpy)
- [renpy/common/00icon.rpy](renpy/common/00icon.rpy)
- [renpy/common/00iconbutton.rpy](renpy/common/00iconbutton.rpy)
- [renpy/common/00steam.rpy](renpy/common/00steam.rpy)
- [renpy/common/00sync.rpy](renpy/common/00sync.rpy)
- [renpy/common/00touchkeyboard.rpy](renpy/common/00touchkeyboard.rpy)
- [renpy/common/_developer/inspector.rpym](renpy/common/_developer/inspector.rpym)
- [renpy/display/controller.py](renpy/display/controller.py)
- [renpy/display/joystick.py](renpy/display/joystick.py)
- [renpy/scriptedit.py](renpy/scriptedit.py)
- [sphinx/.gitignore](sphinx/.gitignore)
- [sphinx/Makefile](sphinx/Makefile)
- [sphinx/game/renpy_json.py](sphinx/game/renpy_json.py)
- [sphinx/source/achievement.rst](sphinx/source/achievement.rst)
- [sphinx/source/fill-translator-credits.py](sphinx/source/fill-translator-credits.py)
- [sphinx/source/gesture.rst](sphinx/source/gesture.rst)
- [sphinx/source/namespaces.rst](sphinx/source/namespaces.rst)
- [sphinx/source/updater.rst](sphinx/source/updater.rst)
- [tutorial/game/01director_support.rpy](tutorial/game/01director_support.rpy)
- [tutorial/game/tutorial_director.rpym](tutorial/game/tutorial_director.rpym)

</details>



This page documents three distinct cross-platform and integration subsystems bundled with Ren'Py:

- **In-App Purchases (IAP)** — the `iap` store module for registering products and processing purchases on Android and iOS [renpy/common/00iap.rpy]().
- **Achievements and Backends** — the `achievement` store module and the Steam integration (`_renpysteam`) for tracking user milestones [renpy/common/00achievement.rpy](), [renpy/common/00steam.rpy]().
- **Ren'Py Save Sync** — the `_sync` module for transferring save files between devices via an encrypted remote server [renpy/common/00sync.rpy]().

For persistent data storage considerations, see [Persistent Data and Revertable Objects](#6.4). For the save/load mechanics that Sync interacts with, see [Save and Load System](#6.1).

---

## In-App Purchases

### Overview

The IAP system is implemented entirely in `renpy/common/00iap.rpy`, inside an `init -1500 python in iap:` block. It provides a platform-agnostic API for registering purchasable products and delegating store operations to a platform-specific backend.

All purchase state is persisted in `persistent._iap_purchases`, a dictionary mapping product identifiers to booleans.

### Core Classes

#### `Product`

A data container holding per-product metadata.

| Field | Type | Description |
|---|---|---|
| `product` | `str` | High-level name used in game code |
| `identifier` | `str` | Internal stable identifier (e.g. `"com.domain.game.dlc"`) |
| `google` | `str` | Google Play SKU |
| `amazon` | `str` | Amazon Appstore SKU |
| `ios` | `str` | Apple App Store product ID |
| `price` | `str \| None` | Localized price string, filled lazily by `get_price()` |
| `consumable` | `bool` | True if the product can be purchased multiple times |

Sources: [renpy/common/00iap.rpy:31-47]()

#### Backend Classes

Three classes implement the same interface. The active one is stored in the module-level variable `backend`.

**IAP Backend Interface**

| Method | Description |
|---|---|
| `get_store_name()` | Returns `"play"`, `"amazon"`, `"ios"`, or `None` |
| `purchase(p, interact)` | Initiates a purchase flow |
| `restore_purchases(interact)` | Syncs purchase history from the store server |
| `has_purchased(p)` | Queries the store for purchase status |
| `consume(p)` | Consumes a consumable purchase |
| `is_deferred(p)` | Returns True if purchase awaits parental approval |
| `get_price(p)` | Returns a localized price string |
| `init()` | Called once after backend selection to restore purchases |
| `request_review()` | Triggers an in-app review prompt |

**Backend Selection Code-Entity Mapping Diagram**

```mermaid
flowchart TD
    A["iap.init()"] --> B{"renpy.renpy.android?"}
    B -- Yes --> C["init_android()"]
    C --> D["jnius.autoclass('org.renpy.iap.Store')"]
    D --> E{"store.getStoreName()"}
    E -- play / amazon --> F["AndroidBackend(store, store_name)"]
    E -- none --> G["NoneBackend()"]
    B -- No --> H{"renpy.renpy.ios?"}
    H -- Yes --> I["IOSBackend()"]
    I --> J["pyobjus IAPHelper.alloc().init()"]
    H -- No --> G
    F --> K["backend"]
    I --> K
    G --> K
```
Sources: [renpy/common/00iap.rpy:600-657]()

---

#### `NoneBackend`

The default backend. All methods return `False` or `None`. Active on desktop and any unsupported platform [renpy/common/00iap.rpy:49-121]().

---

#### `AndroidBackend`

Wraps a Java `org.renpy.iap.Store` object obtained through `jnius`. Constructed by `init_android()` [renpy/common/00iap.rpy:123-207]().

- Uses `store.addSKU()` / `store.addConsumableSKU()` during construction to register all products.
- `purchase()` calls `store.beginPurchase(identifier)` then blocks via `wait_for_result()`.
- `restore_purchases()` calls `store.updatePrices()` then `store.restorePurchases()`.
- `consume()` writes `persistent._iap_purchases[p.identifier] = False` after a successful consume, allowing the product to be re-purchased.

Sources: [renpy/common/00iap.rpy:123-207]()

---

### Public API Functions

All functions live in the `iap` store namespace:

- `iap.register(product, identifier, amazon, google, ios, consumable)` [renpy/common/00iap.rpy:332-376]()
- `iap.init()` [renpy/common/00iap.rpy:616-657]()
- `iap.purchase(product, interact=True)` [renpy/common/00iap.rpy:427-458]()
- `iap.restore(interact=True)`
- `iap.has_purchased(product)` [renpy/common/00iap.rpy:509-529]()
- `iap.is_deferred(product)`
- `iap.get_price(product)`

---

## Achievement System and Backends

### Overview

The achievement system provides an abstraction layer allowing games to record milestones via a persistent storage backend or external platforms like Steam. It is implemented in `renpy/common/00achievement.rpy` and `renpy/common/00steam.rpy`.

### Core Classes: `achievement.Backend`

All achievement backends inherit from `achievement.Backend`, ensuring forward compatibility when new methods are added [renpy/common/00achievement.rpy:32-71]().

- `register(name, **kwargs)`: Registers an achievement with optional metadata (`stat_max`, `stat_modulo`, `steam`).
- `grant(name)`: Grants the achievement if not already unlocked.
- `clear(name)` / `clear_all()`: Resets achievement status.
- `progress(name, complete)`: Reports progressive stats towards stat-based achievements.
- `has(name)`: Returns `True` if unlocked.

#### `PersistentBackend`

The default backend that stores unlocked achievements in `persistent._achievements` (a set) and progress in `persistent._achievement_progress` (a dictionary) [renpy/common/00achievement.rpy:72-125]().

Sources: [renpy/common/00achievement.rpy:32-156]()

### Steam Integration (`_renpysteam`)

When running under Steam, `00steam.rpy` integrates with the Steamworks SDK via `steamapi` using ctypes [renpy/common/00steam.rpy:31-194]().

**Steam Achievement and Stat Functions:**

| Function | Description |
|---|---|
| `_renpysteam.list_achievements()` | Returns a list of achievement name strings from Steam [renpy/common/00steam.rpy:67-81]() |
| `_renpysteam.get_achievement(name)` | Queries Steam for the grant state of `name` (True, False, or None) [renpy/common/00steam.rpy:84-101]() |
| `_renpysteam.grant_achievement(name)` | Sets an achievement on Steam [renpy/common/00steam.rpy:103-112]() |
| `_renpysteam.clear_achievement(name)` | Clears an achievement on Steam [renpy/common/00steam.rpy:114-123]() |
| `_renpysteam.store_stats()` | Pushes local stats and achievement changes to the Steam server [renpy/common/00steam.rpy:57-65]() |
| `_renpysteam.get_int_stat(name)` / `set_int_stat(name, val)` | Integer statistics accessors [renpy/common/00steam.rpy:166-193]() |

Sources: [renpy/common/00steam.rpy:31-194]()

---

## Ren'Py Save Sync

### Overview

The Sync system is implemented in `renpy/common/00sync.rpy` inside `init -1100 python in _sync:`. It allows players to transfer saves between devices by uploading an encrypted ZIP archive to a central server and retrieving it with a short sync ID code.

### Configuration and Setup

- `config.has_sync`: Defaults to `True` (unless `config.savedir` is unset) [renpy/common/00sync.rpy:40-41]().
- `config.sync_server`: Defaults to `"https://sync.renpy.org"` [renpy/common/00sync.rpy:43-44]().
- At `init 1100`, `config.savedir + "/sync"` is added to `config.extra_savedirs`, enabling the save loader to scan synchronized saves [renpy/common/00sync.rpy:75-81]().

Sources: [renpy/common/00sync.rpy:38-81]()

### Sync ID and Key Derivation

- **Sync ID Format**: An 11-character string (`XXXXX-XXXXX`) using base-36 digits (`0-9`, `A-Z`) [renpy/common/00sync.rpy:90-136]().
- **Key & Hash Derivation**: `key_and_hash(sync_id)` combines the sync ID with `config.save_directory` and passes it through **10,000 rounds of SHA-256** to derive a 32-byte encryption key, and another 10,000 rounds to derive the server request hash [renpy/common/00sync.rpy:152-172]().

Sources: [renpy/common/00sync.rpy:90-172]()

### Upload and Download Flows

**Cloud Sync Code-Entity Mapping Diagram**

```mermaid
flowchart TD
    subgraph "Actions (_sync)"
        AS["UploadSync.__call__()"] --> AU["_sync.upload()"]
        DS["DownloadSync.__call__()"] --> DU["_sync.download()"]
    end
    subgraph "Crypto & ID"
        AU --> GI["_sync.get_sync_id()"]
        AU --> KH["_sync.key_and_hash()"]
        DU --> KH
        KH --> ENC["renpy.encryption.secretbox_encrypt / _decrypt"]
    end
    subgraph "Transport"
        AU --> PUT["renpy.fetch(url, method='PUT', data=content)"]
        DU --> GET["renpy.fetch(url, method='GET')"]
    end
    subgraph "Storage"
        PUT --> SRV[("Ren'Py Sync Server")]
        GET --> SRV
        DU --> LOC["renpy.loadsave.location (config.savedir/sync/)"]
    end
```
Sources: [renpy/common/00sync.rpy:46-73](), [renpy/common/00sync.rpy:152-172](), [renpy/common/00sync.rpy:190-207]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/character.py](renpy/character.py)
- [renpy/common/00compat.rpy](renpy/common/00compat.rpy)
- [renpy/common/00textshader_ren.py](renpy/common/00textshader_ren.py)
- [renpy/config.py](renpy/config.py)
- [renpy/display/anim.py](renpy/display/anim.py)
- [renpy/display/behavior.py](renpy/display/behavior.py)
- [renpy/display/core.py](renpy/display/core.py)
- [renpy/display/layout.py](renpy/display/layout.py)
- [renpy/display/transition.py](renpy/display/transition.py)
- [renpy/execution.py](renpy/execution.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/python.py](renpy/python.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)
- [sphinx/game/doc.py](sphinx/game/doc.py)
- [sphinx/game/script.rpy](sphinx/game/script.rpy)
- [sphinx/game/shaderdoc.py](sphinx/game/shaderdoc.py)
- [sphinx/source/changelog.rst](sphinx/source/changelog.rst)
- [sphinx/source/config.rst](sphinx/source/config.rst)
- [sphinx/source/incompatible.rst](sphinx/source/incompatible.rst)
- [sphinx/source/index.rst](sphinx/source/index.rst)
- [sphinx/source/keywords.py](sphinx/source/keywords.py)
- [sphinx/source/model.rst](sphinx/source/model.rst)
- [sphinx/source/renpydoc.py](sphinx/source/renpydoc.py)
- [sphinx/source/shader_parts.rst](sphinx/source/shader_parts.rst)
- [sphinx/source/textshaders.rst](sphinx/source/textshaders.rst)
- [testcases/game/test_textshaders.rpy](testcases/game/test_textshaders.rpy)
- [tutorial/game/keywords.py](tutorial/game/keywords.py)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, technical jargon, architectural abbreviations, and domain concepts used throughout the Ren'Py visual novel engine repository (`https://github.com/renpy/renpy`). Each entry provides precise technical descriptions, operational context, and pointers to key implementation files and classes.

---

## Core Execution and Scripting Concepts

### Context
An execution environment instance that encapsulates the current instruction pointer, call stack, local variables, and active scene lists. Ren'Py creates a new context when entering separate execution flows, such as main menus, replays, or sub-contexts (`[renpy/main.py:108-116]()`).
- **Class/File**: `Context` in `[renpy/execution.py]()`

### Store
The Python namespace system where game variables reside. Stores support automatic tracking of modifications for rollback and save game serialization. Game script variables (e.g., `define score = 0`) are bound inside store modules.
- **Class/File**: `StoreModule` and `StoreDict` in `[renpy/python.py:78-186]()`

### Namemap
A internal dictionary mapping label names, screen names, and custom identifiers to their corresponding abstract syntax tree (AST) nodes within the compiled script database.
- **Class/File**: `Script` in `[renpy/script.py]()`

### Rollback
The state-reversal mechanism that allows players to step backward in game history. It records differential changes to stores, display state, and audio channels using a specialized log.
- **Class/File**: `RollbackLog` in `[renpy/python.py:105]()` and `[renpy/rollback.py]()`

```mermaid
graph TD
    A["Context"] -->|Manages| B["ScriptExecutionStack"]
    A -->|Contains| C["SceneLists"]
    D["StoreDict"] -->|LogsChanges| E["RollbackLog"]
    F["Script"] -->|Maintains| G["Namemap"]
```
*Sources: `[renpy/main.py:108-116]()`, `[renpy/python.py:78-186]()`, `[renpy/script.py]()`, `[renpy/execution.py]()`*

---

## Rendering and Display Concepts

### Displayable
The fundamental abstract base class for all visual objects that can be measured, rendered, and interact with input events in Ren'Py. Examples include images, text, containers, and transforms.
- **Class/File**: `Displayable` in `[renpy/display/displayable.py]()` (imported in `[renpy/display/core.py:38]()`)

### Interaction
A complete execution cycle initiated by the engine to process input events, evaluate animations, layout displayables, update the render tree, and draw a single frame to the screen.
- **Class/File**: Managed by `Interface` in `[renpy/display/interface.py]()`

### SL2 (Screen Language 2)
The declarative user interface definition language and its associated compiler/analyzer pipeline. It compiles screen definitions into optimized AST nodes that execute within the render loop.
- **Module/File**: `[renpy/sl2/]()` and `[renpy/display/screen.py:73]()`

### ATL (Animation and Transformation Language)
A specialized domain-specific language integrated into Ren'Py for orchestrating property interpolations, timelines, warpers, and state transformations on displayables.
- **Module/File**: `[renpy/display/atl.py]()`

### Scene Lists
The data structure responsible for tracking all displayables currently active across different visual layers (`master`, `transient`, `screens`, `overlay`, etc.).
- **Class/File**: `SceneLists` in `[renpy/display/scenelists.py]()` (referenced in `[renpy/display/core.py:39]()`)

### Oversampling
A technique where image assets are loaded at a higher resolution than their logical layout size to maintain crispness on high-DPI or retina displays.
- **Module/File**: `[renpy/display/im.py]()` and `[sphinx/source/changelog.rst:55]()`

### Warper
A mathematical function or curve definition used by ATL and transitions to control the rate of change over time during property interpolation (e.g., `ease`, `linear`, `accelerate`).
- **Module/File**: `[renpy/display/anim.py]()`

### Mesh
The vertex and index geometry buffer structure utilized by the OpenGL 2 rendering pipeline to deform, rotate, or project displayables in 2D and 3D space.
- **Module/File**: `[renpy/display/gl2/gl2mesh.py]()`

### Shader Part
A modular GLSL code snippet that defines specific rendering operations or effects. Shader parts are dynamically combined and compiled into complete shader programs.
- **Function/File**: `renpy.register_shader` in `[sphinx/source/changelog.rst:28()` and `[renpy/display/shader.py]()`

```mermaid
graph TD
    A["Displayable"] -->|RendersTo| B["RenderTree"]
    C["SceneLists"] -->|Holds| A
    D["SL2Screen"] -->|EvaluatesTo| A
    E["ATLTransform"] -->|Animates| A
    B -->|DrawnBy| F["GL2Draw"]
```
*Sources: `[renpy/display/displayable.py]()`, `[renpy/display/core.py:38-39]()`, `[renpy/display/screen.py:73]()`, `[renpy/display/atl.py]()`*

---

## Data Management and Distribution Formats

### RPA (Ren'Py Archive)
The proprietary archive file format used to bundle game assets (images, audio, scripts) into single or multi-part packed files for distribution and fast loading.
- **Module/File**: `[renpy/loader.py]()`

### RPU (Ren'Py Update)
The package format and protocol used by the built-in auto-updater system to download and apply patches or full updates to a running Ren'Py application.
- **Class/File**: `Updater` in `[renpy/updater.py]()`

### Mixer
An audio subsystem container that groups multiple audio channels (e.g., `music`, `sound`, `voice`) to allow collective volume adjustment and master controls.
- **Module/File**: `[renpy/audio/audio.py]()`

### Self-Voicing
An accessibility subsystem that utilizes operating system text-to-speech (TTS) engines to read dialogue, button labels, and interface text aloud to visually impaired users.
- **Config/File**: `preferences.tts_voice` and `preferences.tts_speed` in `[sphinx/source/changelog.rst:112-116]()`

```mermaid
graph TD
    A["RPAArchive"] -->|UnpackedBy| B["LoaderModule"]
    B -->|ProvidesFilesTo| C["AssetCache"]
    D["RPUUpdatePackage"] -->|AppliedBy| E["Updater"]
    F["Mixer"] -->|Controls| G["Channel"]
    H["SelfVoicingSubsystem"] -->|OutputsTextVia| I["TTSVoiceEngine"]
```
*Sources: `[renpy/loader.py]()`, `[renpy/updater.py]()`, `[renpy/audio/audio.py]()`, `[sphinx/source/changelog.rst:112-116]()`*