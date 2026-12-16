<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 6 User Interface and Visualization · fetched 2026-11-16 -->

# User Interface and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/bin/format/elf/gres.c](libr/bin/format/elf/gres.c)
- [libr/cons/cons.c](libr/cons/cons.c)
- [libr/cons/dietline.c](libr/cons/dietline.c)
- [libr/cons/grep.c](libr/cons/grep.c)
- [libr/cons/hud.c](libr/cons/hud.c)
- [libr/cons/input.c](libr/cons/input.c)
- [libr/cons/pal.c](libr/cons/pal.c)
- [libr/cons/rgb.c](libr/cons/rgb.c)
- [libr/core/agraph.c](libr/core/agraph.c)
- [libr/core/canal.c](libr/core/canal.c)
- [libr/core/cconfig.c](libr/core/cconfig.c)
- [libr/core/cmd.c](libr/core/cmd.c)
- [libr/core/cmd_anal.inc.c](libr/core/cmd_anal.inc.c)
- [libr/core/cmd_eval.inc.c](libr/core/cmd_eval.inc.c)
- [libr/core/cmd_help.inc.c](libr/core/cmd_help.inc.c)
- [libr/core/cmd_print.inc.c](libr/core/cmd_print.inc.c)
- [libr/core/cmd_write.inc.c](libr/core/cmd_write.inc.c)
- [libr/core/core.c](libr/core/core.c)
- [libr/core/disasm.c](libr/core/disasm.c)
- [libr/core/panels.c](libr/core/panels.c)
- [libr/core/visual.c](libr/core/visual.c)
- [libr/core/vmenus.c](libr/core/vmenus.c)
- [libr/include/r_cons.h](libr/include/r_cons.h)
- [libr/include/r_core.h](libr/include/r_core.h)
- [libr/include/r_util/r_print.h](libr/include/r_util/r_print.h)
- [libr/util/print.c](libr/util/print.c)
- [test/db/cmd/cmd_ec](test/db/cmd/cmd_ec)
- [test/db/cmd/cmd_eval](test/db/cmd/cmd_eval)
- [test/db/cmd/cons_grep](test/db/cmd/cons_grep)
- [test/unit/test_bin.c](test/unit/test_bin.c)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



## Purpose and Scope

This document describes radare2's interactive user interface systems and visualization capabilities. It covers the console output system (`RCons`), visual modes for interactive binary inspection, panels-based multi-view interfaces, graph visualization for control flow analysis, output formatting systems, and interactive input handling. For information about command processing and dispatch, see [Command Processing and Dispatch System](#2.2). For details on configuration management, see [Configuration System (RConfig)](#2.3).

## High-Level UI Architecture

The user interface in radare2 is built on a layered architecture with the console system (`RCons`) at its foundation, supporting various interactive modes and visualization systems on top.

**UI Component Architecture**

```mermaid
graph TB
    subgraph "Interactive Modes"
        Visual["Visual Mode<br/>RCoreVisual<br/>Single-buffer display"]
        Panels["Panels Mode<br/>RPanels<br/>Multi-panel layout"]
        Graph["Graph Mode<br/>RAGraph<br/>Control flow graphs"]
    end
    
    subgraph "Console System - RCons"
        Buffer["Output Buffer<br/>cons->context->buffer<br/>cons_palloc()"]
        Grep["Grep Filter<br/>RConsGrep<br/>~, ~{}, ~!"]
        Pager["Interactive Pager<br/>r_cons_less_str()<br/>More-like interface"]
        ColorPal["Color Palette<br/>RConsPalette<br/>Theme system"]
    end
    
    subgraph "Rendering Systems"
        DisasmRender["Disassembly Renderer<br/>RDisasmState<br/>ds_* functions"]
        PrintCmds["Print Commands<br/>px, pd, pC*<br/>Format handlers"]
        Graph2["Graph Renderer<br/>agf, agft<br/>ASCII art"]
    end
    
    subgraph "Input Systems"
        DietLine["Command Line<br/>RLine (dietline.c)<br/>History, completion"]
        HUD["HUD Selector<br/>r_cons_hud()<br/>Interactive menus"]
        Mouse["Mouse Support<br/>r_cons_enable_mouse()"]
    end
    
    Visual --> Buffer
    Panels --> Buffer
    Graph --> Buffer
    
    Buffer --> Grep
    Grep --> Pager
    Pager --> ColorPal
    
    DisasmRender --> Buffer
    PrintCmds --> Buffer
    Graph2 --> Buffer
    
    DietLine --> Visual
    DietLine --> Panels
    HUD --> Visual
    HUD --> Panels
    Mouse --> Visual
    Mouse --> Panels
    
    ColorPal --> DisasmRender
    ColorPal --> PrintCmds
    ColorPal --> Graph2
```
Sources: [libr/cons/cons.c:1-100](), [libr/core/visual.c:1-50](), [libr/core/panels.c:1-50](), [libr/include/r_cons.h:1-100]()

## Console System (RCons)

`RCons` is the foundational output and interaction layer. It manages output buffering, color rendering, filtering, paging, and input handling.

### Console Context and State

The console maintains state through `RConsContext`, which supports stacking contexts for nested command execution and filtering. The context stores the output buffer, grep state, and palette.

```mermaid
graph LR
    subgraph "RCons_Entity_Space"
        RCons["RCons<br/>Global singleton"]
        Context["RConsContext*<br/>context"]
        Line["RLine*<br/>line"]
    end
    
    subgraph "RConsContext_Members"
        Buffer["char* buffer<br/>Accumulator"]
        BufLen["size_t buffer_len"]
        BufSz["size_t buffer_sz"]
        Grep["RConsGrep grep<br/>Filter state"]
        Pal["RConsPalette pal<br/>Color theme"]
        ColorMode["int color_mode"]
        ColorLimit["int color_limit"]
    end
    
    RCons --> Context
    RCons --> Line
    Context --> Buffer
    Context --> BufLen
    Context --> BufSz
    Context --> Grep
    Context --> Pal
    Context --> ColorMode
    Context --> ColorLimit
```
Sources: [libr/include/r_cons.h:238-330](), [libr/cons/cons.c:194-224]()

### Output Buffering and Flushing

Console output follows a buffer-accumulate-filter-flush pattern. The `cons_palloc` function ensures the buffer has sufficient space, often using exponential growth [libr/cons/cons.c:71-106]().

| Function | Purpose |
|----------|---------|
| `cons_palloc(cons, moar)` | Allocates/expands output buffer [libr/cons/cons.c:71-106]() |
| `r_cons_printf()` | Appends formatted text to buffer |
| `r_cons_flush()` | Outputs buffer to terminal and clears it |
| `count_display_lines()` | Calculates lines for paging based on terminal size [libr/cons/cons.c:40-67]() |

Sources: [libr/cons/cons.c:40-106]()

### Console Break Handling

Radare2 implements Ctrl+C handling through a break stack. `r_cons_context_break` sets the `breaked` flag in the current context [libr/cons/cons.c:21]().

Sources: [libr/cons/cons.c:19-26](), [libr/include/r_cons.h:198-205]()

## Visual Mode System

Visual mode provides an interactive, cursor-based interface. It is managed via the `RCoreVisual` structure [libr/include/r_core.h:240-290]().

### Visual Mode State Machine

Visual mode cycles through several predefined formats using the `p`/`P` keys, which update `printidx` [libr/core/visual.c:7-8]().

| Mode | Format Array | Example Commands |
|------|-------------|------------------|
| Single column | `printfmtSingle` | `"xc"`, `"afsQ;pd $r"` [libr/core/visual.c:105-111]() |
| Column mode | `printfmtColumns` | `"pCx"`, `"pCd $r-1"` [libr/core/visual.c:113-119]() |
| Hex variants | `printHexFormats` | `"px"`, `"pxa"`, `"pxh"` [libr/core/visual.c:128-136]() |

Sources: [libr/core/visual.c:105-147](), [libr/include/r_core.h:240-290]()

### Visual Mode Cursor System

The cursor system allows byte-level navigation and modification. The `setcursor` function toggles the interactive cursor and sets the `R_PRINT_FLAGS_CURSOR` flag in `RPrint` [libr/core/visual.c:203-216]().

Sources: [libr/core/visual.c:203-216](), [libr/include/r_core.h:219-220]()

## Panels Mode System

Panels mode (`RPanels`) provides a tiled windowing system within the terminal, managed by `r_core_panels_root` [libr/core/panels.c:116-177]().

### Panel Structure

Panels are organized into an `RPanels` container. Each panel has a `model` (logic/command) and a `view` (geometry). The `RPanelsRoot` orchestrates multiple layouts and caches [libr/core/panels.c:118-142]().

```mermaid
graph TB
    subgraph "RPanels_Code_Entities"
        RPanelsRoot["RPanelsRoot<br/>libr/core/panels.c"]
        RPanels["RPanels<br/>libr/include/r_util/r_panels.h"]
        RPanel["RPanel<br/>Individual Tile"]
        RPanelModel["RPanelModel<br/>model (Cmd, Title)"]
        RPanelView["RPanelView<br/>view (Pos)"]
    end
    
    RPanelsRoot --> RPanels
    RPanels --> RPanel
    RPanel --> RPanelModel
    RPanel --> RPanelView
```
Sources: [libr/core/panels.c:35-45](), [libr/core/panels.c:116-125]()

### Layout Management

Panels can be saved and loaded from JSON configurations using `r_core_panels_save` and `r_core_panels_load`. Layouts include panel titles, commands, and geometry coordinates [libr/core/panels.c:19-58](), [libr/core/panels.c:60-114]().

Sources: [libr/core/panels.c:19-114]()

## Graph Visualization System

The graph system renders control flow graphs (CFGs) using the `RAGraph` structure. Analysis commands like `ag` draw graphs in various formats including ASCII art, JSON, DOT, and GML [libr/core/cmd_anal.inc.c:42](), [libr/include/r_core.h:69-75]().

Sources: [libr/core/cmd_anal.inc.c:42](), [libr/include/r_core.h:10-15](), [libr/include/r_core.h:69-75]()

## Disassembly Rendering System

The disassembly renderer (`RDisasmState`) coordinates the presentation of instructions, metadata, and visual aids like flow lines.

### RDisasmState Configuration

The `r_disasm_state_t` structure (defined in [libr/core/disasm.c:79-336]()) contains extensive flags for customizing output:
- `show_bytes`: Display instruction hex [libr/core/disasm.c:161]()
- `show_color`: Enable ANSI colors [libr/core/disasm.c:85]()
- `show_lines`: Draw flow arrows [libr/core/disasm.c:105]()
- `show_emu`: Show ESIL emulation results [libr/core/disasm.c:134]()

Sources: [libr/core/disasm.c:79-336]()

## Color Management and Themes

Radare2 uses a palette system (`RConsPalette`) to map abstract syntax (like `call`, `jmp`, `num`) to specific colors [libr/include/r_cons.h:165-241]().

### Palette and Themes

The palette is initialized via `r_cons_pal_init` [libr/cons/cons.c:220](). It supports different color modes determined by the `TERM` environment variable [libr/cons/cons.c:166-192]():
- `COLOR_MODE_DISABLED`: No color
- `COLOR_MODE_16`: Standard ANSI
- `COLOR_MODE_16M`: Truecolor (24-bit)

Sources: [libr/include/r_cons.h:165-321](), [libr/cons/cons.c:166-192]()

## Print Commands and Formatters

The `p` command family provides diverse ways to visualize data.

| Command | Description | Source |
|---------|-------------|--------|
| `px` | Hexadecimal dump honoring `hex.cols` | [libr/core/cmd_print.inc.c:70]() |
| `pd` | Disassembly | [libr/core/cmd.c:42]() |
| `pf` | Formatted print for structures | [libr/core/cmd_print.inc.c:6]() |
| `p8` | 8-bit hexpair list of bytes | [libr/core/cmd_print.inc.c:59-71]() |
| `pc` | Print as code (C, Python, JSON, etc.) | [libr/core/cmd_print.inc.c:95-123]() |

Sources: [libr/core/cmd_print.inc.c:1-174]()

## Child Pages
- [Visual Modes and Panels](#6.1) — Detailed documentation of `RCoreVisual` and `RPanels`.
- [Graph Visualization](#6.2) — Deep dive into `RAGraph` and ASCII CFGs.
- [Print Commands and Formatters](#6.3) — Comprehensive list of `RPrint` utilities.
- [Color Management and Themes](#6.4) — Theme customization and `RConsPalette` details.

---

