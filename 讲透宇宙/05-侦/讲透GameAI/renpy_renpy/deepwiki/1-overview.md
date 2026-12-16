<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 1 Overview · fetched 2026-11-12 -->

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

