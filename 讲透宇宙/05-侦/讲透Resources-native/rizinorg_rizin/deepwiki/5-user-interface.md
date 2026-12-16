<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rizin · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librz/cons/canvas_line.c](librz/cons/canvas_line.c)
- [librz/cons/cons.c](librz/cons/cons.c)
- [librz/cons/cutf8.c](librz/cons/cutf8.c)
- [librz/cons/dietline.c](librz/cons/dietline.c)
- [librz/cons/grep.c](librz/cons/grep.c)
- [librz/cons/hud.c](librz/cons/hud.c)
- [librz/cons/input.c](librz/cons/input.c)
- [librz/cons/line.c](librz/cons/line.c)
- [librz/core/agraph.c](librz/core/agraph.c)
- [librz/core/cmd/cmd_interactive.c](librz/core/cmd/cmd_interactive.c)
- [librz/core/cmd/cmd_interactive_panel.c](librz/core/cmd/cmd_interactive_panel.c)
- [librz/core/cmd/cmd_magic.c](librz/core/cmd/cmd_magic.c)
- [librz/core/cmd_descs/cmd_interactive.yaml](librz/core/cmd_descs/cmd_interactive.yaml)
- [librz/core/cmd_descs/cmd_interactive_panel.yaml](librz/core/cmd_descs/cmd_interactive_panel.yaml)
- [librz/include/rz_cons.h](librz/include/rz_cons.h)
- [librz/util/str_trim.c](librz/util/str_trim.c)
- [test/db/cmd/cmd_interactive_modes](test/db/cmd/cmd_interactive_modes)
- [test/db/cmd/cmd_visual](test/db/cmd/cmd_visual)
- [test/db/cmd/feat_grep](test/db/cmd/feat_grep)
- [test/unit/test_cons.c](test/unit/test_cons.c)

</details>



The Rizin User Interface system provides various interactive modes for analyzing binaries, including console-based interfaces, visual modes, and graph visualization. This page documents the core UI components and how they work together. For information about specific commands available in the visual modes, see [Console Interface](#5.1) and [Graph Visualization](#5.2).

## Console Architecture

The Rizin console system provides a foundation for all text-based interactions. It handles terminal management, input/output operations, color rendering, and manages visual modes.

```mermaid
flowchart TD
    subgraph "Console System"
        RzCons["RzCons Singleton"]
        RzConsContext["RzConsContext"]
        RzConsCanvas["RzConsCanvas"]
        RzConsGrep["RzConsGrep"]
        RzConsBuffer["Console Buffer"]
        
        RzCons --> RzConsContext
        RzCons --> RzConsCanvas
        RzConsContext --> RzConsGrep
        RzConsContext --> RzConsBuffer
    end
    
    subgraph "Line Editing"
        RzLine["RzLine"]
        RzLineBuffer["RzLineBuffer"]
        RzLineCompletion["Tab Completion"]
        RzLineHistory["Command History"]
        RzLineNSCompletion["Namespace Completion"]
        
        RzLine --> RzLineBuffer
        RzLine --> RzLineCompletion
        RzLine --> RzLineHistory
        RzLine --> RzLineNSCompletion
    end
    
    subgraph "Input/Output"
        InputHandling["Input Handling"]
        OutputFormat["Output Formatting"]
        ColorSystem["Color System"]
        Grep["Grep/Filter"]
        
        InputHandling --> RzCons
        RzCons --> OutputFormat
        OutputFormat --> ColorSystem
        OutputFormat --> Grep
    end
    
    RzCons --> RzLine
```

Sources: [librz/cons/cons.c:583-662](). [librz/cons/rz_cons.h:518-593]().

## Console Subsystem

The console subsystem is implemented through a singleton pattern with the `RzCons` structure, accessible via `rz_cons_singleton()`. It manages terminal state, handles input and output, provides color support, and enables screen control.

### Core Components

```mermaid
classDiagram
    class RzCons {
        +context: RzConsContext*
        +input: RzConsInputContext*
        +lines: int
        +rows: int
        +columns: int
        +break_lines: bool
        +mouse: int
        +vtmode: RzVirtTermMode
        +line: RzLine*
        +enable_highlight: bool
        +echo: bool
        +newline: bool
        +flush: bool
        +use_utf8: bool
        +grep_color: bool
    }
    
    class RzConsContext {
        +grep: RzConsGrep
        +buffer: char*
        +buffer_len: size_t
        +buffer_sz: size_t
        +color_mode: int
        +cpal: RzConsPalette
        +pal: RzConsPrintablePalette
        +breaked: bool
        +cmd_depth: int
        +is_interactive: bool
    }
    
    class RzConsCanvas {
        +w: int
        +h: int
        +x: int
        +y: int
        +b: char**
        +attrs: HtUP*
        +color: int
        +linemode: int
    }
    
    RzCons --> "1" RzConsContext : contains
    RzCons --> "1" RzLine : contains
    RzCons ..> RzConsCanvas : creates
```

Sources: [librz/cons/cons.c:19-23](). [librz/include/rz_cons.h:470-592]().

### Terminal I/O

The console system abstracts terminal input/output operations, providing:

1. Output functions:
   - `rz_cons_print()` - Print text
   - `rz_cons_printf()` - Formatted print
   - `rz_cons_flush()` - Flush output buffer

2. Input functions:
   - `rz_cons_readchar()` - Read a single character
   - `rz_cons_any_key()` - Wait for any key press
   - `rz_cons_arrow_to_hjkl()` - Convert arrow keys to vi-like movement keys

3. Screen control:
   - `rz_cons_clear()` - Clear screen
   - `rz_cons_gotoxy()` - Move cursor to position
   - `rz_cons_show_cursor()` - Toggle cursor visibility

Sources: [librz/cons/cons.c:150-181](). [librz/cons/input.c:14-314]().

## Line Editing

The line editing functionality is provided by "dietline", a lightweight alternative to GNU readline. It handles command input, history navigation, command completion, and keyboard shortcuts.

```mermaid
flowchart LR
    subgraph "RzLine System"
        RzLine["RzLine"]
        RzLineBuffer["Buffer"]
        History["History Management"]
        Completion["Tab Completion"]
        UndoRedo["Undo/Redo"]
        Clipboard["Clipboard"]
        KeyHandler["Key Handler"]
        
        RzLine --> RzLineBuffer
        RzLine --> History
        RzLine --> Completion
        RzLine --> UndoRedo
        RzLine --> Clipboard
        RzLine --> KeyHandler
    end
    
    subgraph "Key Functions"
        MoveCursor["Cursor Movement"]
        EditCommands["Edit Commands"]
        HistoryNav["History Navigation"]
        CompletionTrigger["Completion Trigger"]
        
        KeyHandler --> MoveCursor
        KeyHandler --> EditCommands
        KeyHandler --> HistoryNav
        KeyHandler --> CompletionTrigger
    end
    
    CompletionTrigger --> Completion
    HistoryNav --> History
```

Sources: [librz/cons/dietline.c:31-116](). [librz/cons/line.c:22-54]().

### Command History

The line editing system maintains command history, allowing users to navigate previous commands with up/down keys. History can be saved to and loaded from files.

Key functions:
- `rz_line_hist_add()` - Add a command to history
- `rz_line_hist_up()` - Navigate to previous command
- `rz_line_hist_down()` - Navigate to next command
- `rz_line_hist_save()` - Save history to file
- `rz_line_hist_load()` - Load history from file

Sources: [librz/cons/dietline.c:584-712]().

### Tab Completion

Tab completion helps users by suggesting command completions. It supports:

1. Command completion
2. File path completion
3. Flag name completion
4. Custom completions for specific contexts

The completion system uses two approaches:
- Classic completion (`RzLineCompletion`)
- Namespace-aware completion (`RzLineNSCompletion`)

Sources: [librz/cons/dietline.c:714-276](). [librz/cons/line.c:77-116]().

## Visual Modes

Rizin offers multiple visual modes for interaction:

1. Standard Visual Mode (`V`) - Scrollable disassembly view with multiple visualization options
2. Panel Mode (`v`) - Split screen with multiple views
3. Graph Mode (`VV`) - Function graphs visualization

```mermaid
flowchart TD
    subgraph "Visual Modes"
        V["Standard Visual (V)"]
        v["Panel Mode (v)"]
        VV["Graph Mode (VV)"]
    end
    
    subgraph "Visual Mode Features"
        Disasm["Disassembly View"]
        Hex["Hex View"]
        Debug["Debug View"]
        Graph["Graph View"]
        Config["Configuration Editor"]
    end
    
    V --> Disasm
    V --> Hex
    V --> Debug
    V --> Config
    
    v --> MultiPanel["Multiple Panels"]
    MultiPanel --> Disasm
    MultiPanel --> Hex
    MultiPanel --> Debug
    MultiPanel --> Graph
    
    VV --> FunctionGraph["Function Graph"]
    
    subgraph "Input Handling"
        KeyNavigation["Keyboard Navigation"]
        MouseHandling["Mouse Events"]
        Commands["Command Execution"]
    end
    
    V --> KeyNavigation
    v --> KeyNavigation
    VV --> KeyNavigation
    V --> MouseHandling
    v --> MouseHandling
    VV --> MouseHandling
    V --> Commands
    v --> Commands
    VV --> Commands
```

Sources: [librz/core/cmd/cmd_interactive.c:12-56](). [librz/core/cmd_descs/cmd_interactive.yaml:1-56]().

### Visual Commands

The visual modes support various commands for navigation and interaction. These commands are registered through the command system but handled differently in visual mode.

Common key bindings:
- `hjkl` - Move around (vi-like navigation)
- `p/P` - Cycle through different print modes
- `V` - Function graph view
- `!` - Enter panel mode
- `q` - Quit visual mode

Sources: [librz/core/cmd_descs/cmd_interactive.yaml:3-77](). [test/db/cmd/cmd_visual:1-77]().

## Graph Visualization

The graph visualization system renders function graphs using ASCII/Unicode characters in the terminal.

```mermaid
flowchart TD
    subgraph "Graph System Components"
        RzAGraph["RzAGraph"]
        RzANode["RzANode"]
        RzGraphNode["RzGraphNode"]
        RzConsCanvas["RzConsCanvas"]
        Layouts["Layout Algorithms"]
    end
    
    RzAGraph --> RzANode
    RzANode --> RzGraphNode
    RzAGraph --> RzConsCanvas
    RzAGraph --> Layouts
    
    subgraph "Layout Process"
        RemoveCycles["Remove Cycles"]
        AssignLayers["Assign Layers"]
        MinimizeCrossings["Minimize Crossings"]
        PlaceDummies["Place Dummy Nodes"]
        PlaceNodes["Place Nodes"]
    end
    
    Layouts --> RemoveCycles
    RemoveCycles --> AssignLayers
    AssignLayers --> MinimizeCrossings
    MinimizeCrossings --> PlaceDummies
    PlaceDummies --> PlaceNodes
    
    subgraph "Rendering"
        DrawNodes["Draw Nodes"]
        DrawEdges["Draw Edges"]
        DrawLabels["Draw Labels"]
    end
    
    RzConsCanvas --> DrawNodes
    RzConsCanvas --> DrawEdges
    RzConsCanvas --> DrawLabels
```

Sources: [librz/core/agraph.c:60-129](). [librz/core/agraph.c:637-810]().

### Canvas System

The canvas system provides a virtual drawing surface for graph visualization:

```mermaid
classDiagram
    class RzConsCanvas {
        +w: int
        +h: int
        +x: int
        +y: int
        +b: char**
        +attrs: HtUP*
        +color: int
        +linemode: int
    }
    
    class RzCanvasLineStyle {
        +color: int
        +symbol: int
        +dot_style: int
    }
    
    RzConsCanvas --> RzCanvasLineStyle : uses
    
    class CanvasMethods {
        +rz_cons_canvas_new()
        +rz_cons_canvas_free()
        +rz_cons_canvas_write()
        +rz_cons_canvas_line()
        +rz_cons_canvas_box()
        +rz_cons_canvas_gotoxy()
        +rz_cons_canvas_fill()
    }
    
    CanvasMethods --> RzConsCanvas : operates_on
```

Key functions for canvas manipulation:
- `rz_cons_canvas_new()` - Create a new canvas
- `rz_cons_canvas_write()` - Write text to canvas
- `rz_cons_canvas_line()` - Draw a line on canvas
- `rz_cons_canvas_box()` - Draw a box on canvas

Sources: [librz/include/rz_cons.h:354-369](). [librz/core/agraph.c:103-106]().

## Input Handling

Rizin's input handling system processes keyboard and mouse input, supports escape sequences, and translates control keys.

### Keyboard Input

The keyboard input system handles:
1. Regular character input
2. Function keys and special keys
3. Escape sequences
4. Control key combinations

Key functions:
- `rz_cons_readchar()` - Read a single character
- `rz_cons_arrow_to_hjkl()` - Translate arrow keys to vi-like keys
- `rz_cons_controlz()` - Handle Ctrl+Z

Sources: [librz/cons/input.c:14-314]().

### Mouse Support

Rizin supports mouse input for clicking, scrolling, and selection:

```mermaid
flowchart TD
    subgraph "Mouse Events"
        MouseClick["Click Events"]
        MouseScroll["Scroll Events"]
        MouseDrag["Drag Events"]
    end
    
    subgraph "Mouse Processing"
        ParseEvent["Parse Event"]
        SetClick["Set Click Position"]
        TriggerAction["Trigger Action"]
    end
    
    MouseEvents["Mouse Input"] --> ParseEvent
    ParseEvent --> MouseClick
    ParseEvent --> MouseScroll
    ParseEvent --> MouseDrag
    
    MouseClick --> SetClick
    MouseScroll --> SetClick
    MouseDrag --> SetClick
    
    SetClick --> TriggerAction
```

The mouse system supports:
- Left/right clicks
- Wheel scrolling
- Click and drag
- Position tracking

Sources: [librz/cons/input.c:30-71](). [librz/include/rz_cons.h:505-516]().

## Output Processing

Rizin provides powerful output processing features including filtering (grep-like functionality), formatting, and coloring.

### Grep-like Filtering

The grep system allows filtering command output using syntax similar to Unix grep:

```mermaid
flowchart TD
    subgraph "Grep Features"
        BasicGrep["Pattern Matching"]
        LineSelect["Line Selection"]
        ColumnSelect["Column Selection"]
        Count["Count Matches"]
        Negate["Negate Matches"]
        Sort["Sort Output"]
    end
    
    CommandOutput["Command Output"] --> ParseGrepExpr["Parse Grep Expression"]
    ParseGrepExpr --> FilterOutput["Filter Output"]
    FilterOutput --> DisplayResult["Display Result"]
    
    ParseGrepExpr --> BasicGrep
    ParseGrepExpr --> LineSelect
    ParseGrepExpr --> ColumnSelect
    ParseGrepExpr --> Count
    ParseGrepExpr --> Negate
    ParseGrepExpr --> Sort
```

Grep syntax examples:
- `~pattern` - Show lines matching pattern
- `~!pattern` - Show lines not matching pattern
- `~[n]` - Show nth column
- `~:n` - Show only line n
- `~..` - Less-like pager
- `~?` - Count matching lines

Sources: [librz/cons/grep.c:71-349](). [test/db/cmd/feat_grep:1-50]().

### Color System

Rizin provides color support for syntax highlighting and UI elements:

```mermaid
classDiagram
    class RzColor {
        +attr: ut8
        +r: ut8
        +g: ut8
        +b: ut8
        +r2: ut8
        +g2: ut8
        +b2: ut8
        +id16: st8
    }
    
    class RzConsPalette {
        +comment: RzColor
        +userdefined: RzColor
        +reg: RzColor
        +num: RzColor
        +call: RzColor
        +jump: RzColor
        +offset: RzColor
        +graph_box: RzColor
        +graph_true: RzColor
        +graph_false: RzColor
        +...many more colors
    }
    
    class ColorModes {
        +COLOR_MODE_DISABLED
        +COLOR_MODE_16
        +COLOR_MODE_256
        +COLOR_MODE_16M
    }
    
    RzConsPalette --> "many" RzColor : contains
    RzConsContext --> "1" RzConsPalette : contains
    RzConsContext --> "1" ColorModes : uses
```

The color system supports:
- 16-color mode
- 256-color mode
- True color (16M colors)
- Background colors
- Bold, italic, underline attributes

Sources: [librz/include/rz_cons.h:182-269](). [librz/cons/cons.c:183-215]().

## Configuration Options

Rizin's UI can be customized through various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `scr.color` | Enable/disable colors | true |
| `scr.interactive` | Interactive mode | true |
| `scr.prompt` | Show prompt | true |
| `scr.utf8` | Use UTF-8 characters | true |
| `scr.utf8.curvy` | Use curved corners | false |
| `scr.wheel` | Mouse wheel support | true |
| `scr.pager` | External pager program | "" |
| `scr.rows` | Terminal rows | auto |
| `scr.columns` | Terminal columns | auto |
| `scr.html` | HTML output | false |

Sources: [librz/cons/cons.c:593-662](). [test/unit/test_cons.c:6-122]().

## Visual Mode Navigation

Both standard visual mode and panel mode share common navigation controls:

| Key | Function |
|-----|----------|
| `hjkl` | Move left, down, up, right |
| `HJKL` | Move faster or select in cursor mode |
| `0` | Go to beginning of current function |
| `g` | Go to specified address |
| `G` | Go to end of file |
| `p/P` | Rotate through print modes |
| `/` | Search |
| `n/N` | Go to next/previous search hit |
| `Tab` | Follow jump/call |
| `q` | Quit visual mode |

Sources: [test/db/cmd/cmd_visual:37-77](). [librz/core/cmd_descs/cmd_interactive.yaml:19-56]().

## Integration with Core

The UI subsystem integrates with the core functionality of Rizin:

```mermaid
flowchart TB
    subgraph "UI Components"
        Console["Console (RzCons)"]
        Line["Line Editing (RzLine)"]
        Canvas["Canvas (RzConsCanvas)"]
        Visual["Visual Modes"]
    end
    
    subgraph "Core Components"
        Core["Core (RzCore)"]
        Command["Command System"]
        Analysis["Analysis"]
        IO["IO System"]
    end
    
    Console --> Core
    Line --> Command
    Visual --> Analysis
    Canvas --> Analysis
    Core --> Console
    Command --> Console
    Analysis --> Visual
```

The core passes visual commands to the UI subsystem, which interacts with the current analysis data and renders it appropriately.

Sources: [librz/core/cmd/cmd_interactive.c:12-24](). [librz/core/cmd/cmd_interactive_panel.c:12-28]().

---

