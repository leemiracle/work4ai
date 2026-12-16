<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 8 Glossary · fetched 2026-11-12 -->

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