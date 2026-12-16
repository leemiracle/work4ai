<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/ui/app.py](amoco/ui/app.py)
- [amoco/ui/render.py](amoco/ui/render.py)
- [amoco/ui/views.py](amoco/ui/views.py)

</details>



The User Interface subsystem (`amoco.ui`) provides an engine-agnostic presentation framework for the amoco binary analysis framework. It decouples high-level binary analysis data structures (such as code blocks, memory maps, emulation traces, and binary structures) from specific rendering backends by standardizing their representation into tokenized variable-length tables (`vltable`). These tables can then be styled and rendered via terminal formatters, `rich`, `textual`, or `Qt6` graphical interfaces.

For details on specific UI components, see the child pages:
- [Views and Token Rendering](#6.1)
- [CLI, Server and App Entrypoints](#6.2)
- [Graphics Engines: Qt, rich, textual](#6.3)

---

## UI Architecture and Data Flow

The following diagram illustrates how amoco objects flow through the UI subsystem, from high-level views to tokenized tables and out to various rendering engines.

```mermaid
graph TD
    A["AmocoObject"] -->|Wrapped by| B["View amoco/ui/views.py"]
    B -->|Calls _vltable| C["vltable amoco/ui/render.py"]
    C -->|Token Rows| D["tokenrow amoco/ui/render.py"]
    D -->|Rendered by| E["Graphics Engine amoco/ui/graphics"]
    E -->|Target| F["Terminal / Pygments"]
    E -->|Target| G["Rich / Textual"]
    E -->|Target| H["Qt6 Windows"]
```
*Sources: [amoco/ui/views.py:41-108](), [amoco/ui/render.py:69-155]()*

---

## 6.1 Views and Token Rendering

Views (`amoco/ui/views.py`) represent amoco elements as positionable, boxed objects bound to a configured graphics engine [amoco/ui/views.py:41-48](). Subclasses such as `StructView` and `dataView` specialize the `_vltable` method to format structure fields [amoco/ui/views.py:112-150]() or byte arrays [amoco/ui/views.py:155-207](). 

Token rendering relies on `vltable` and `tokenrow` constructs [amoco/ui/render.py:69-116]() which integrate with `pygments` tokens [amoco/ui/render.py:27-28]() to handle spacing, column sizing, and searching.

For full details, see [Views and Token Rendering](#6.1).

*Sources: [amoco/ui/views.py:41-207](), [amoco/ui/render.py:69-116]()*

---

## 6.2 CLI, Server and App Entrypoints

Amoco provides a Click-based command-line interface (`amoco/ui/app.py`) invoked via the `amoco` console script [amoco/ui/app.py:8-25](). It supports subcommands like `load_program`, `bin_info`, and `emul_program` [amoco/ui/app.py:20-25](), and handles interactive console spawning using either IPython or standard CPython `code.InteractiveConsole` [amoco/ui/app.py:51-99](). Interactive session management and daemons are handled via `srv.py`.

For full details, see [CLI, Server and App Entrypoints](#6.2).

*Sources: [amoco/ui/app.py:8-130]()*

---

## 6.3 Graphics Engines: Qt, rich, textual

The graphics abstraction layer (`amoco.ui.graphics`) dispatches views to appropriate GUI or TUI backends. This includes `Qt6` window implementations (`graphwin`, `taskwin`, `hexview`, `binfmtview`, `structview`), custom color models/brushes, and modern terminal UI engines powered by `rich` and `textual`.

For full details, see [Graphics Engines: Qt, rich, textual](#6.3).

*Sources: [amoco/ui/views.py:34-36]()*

---

