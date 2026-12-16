<!-- source: DeepWiki mcp.deepwiki.com · repo cheat-engine/cheat-engine · page 7 Visualization Tools · fetched 2026-11-16 -->

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cheat Engine/bin/autorun/pseudocodediagram.lua](Cheat Engine/bin/autorun/pseudocodediagram.lua)
- [Cheat Engine/diagram.pas](Cheat Engine/diagram.pas)
- [Cheat Engine/diagramblock.pas](Cheat Engine/diagramblock.pas)
- [Cheat Engine/diagramlink.pas](Cheat Engine/diagramlink.pas)
- [Cheat Engine/diagramtypes.pas](Cheat Engine/diagramtypes.pas)
- [Cheat Engine/luadiagram.pas](Cheat Engine/luadiagram.pas)
- [Cheat Engine/luadiagramblock.pas](Cheat Engine/luadiagramblock.pas)
- [Cheat Engine/textrender.pas](Cheat Engine/textrender.pas)

</details>



This document covers Cheat Engine's visualization and diagramming capabilities, which provide interactive graphical representations of code flow, execution paths, and memory structures. The system centers around pseudocode diagrams that visualize disassembled code as connected blocks with execution flow links.

For information about the Structure Dissector's memory structure visualization, see [Structure Dissector](#2.3). For debugging and tracing features that feed data into these visualizations, see [Tracer](#4.2).

## Architecture Overview

The visualization system is built around a core diagramming framework with specialized components for creating pseudocode flow diagrams. The system supports both traditional canvas rendering and OpenGL-accelerated graphics.

### Core Components

```mermaid
graph TB
    subgraph "Lua Layer"
        PCD["pseudocodediagram.lua<br/>Main diagram logic"]
        LDB["LuaDiagramBlock<br/>Block bindings"]
        LD["LuaDiagram<br/>Diagram bindings"]
    end
    
    subgraph "Core Classes"
        TD["TDiagram<br/>Main canvas"]
        TDB["TDiagramBlock<br/>Individual blocks"]
        TDL["TDiagramLink<br/>Connections"]
        DC["TDiagramConfig<br/>Configuration"]
    end
    
    subgraph "Rendering"
        TR["TextRender<br/>Formatted text"]
        Canvas["Canvas/OpenGL<br/>Graphics backend"]
    end
    
    subgraph "Data Sources"
        Tracer["Tracer data"]
        Ultimap["Ultimap data"]
        Disasm["Disassembler"]
    end
    
    PCD --> TD
    PCD --> TDB
    PCD --> TDL
    LDB --> TDB
    LD --> TD
    
    TD --> TDB
    TD --> TDL
    TD --> DC
    TDB --> TR
    TDL --> TR
    TR --> Canvas
    
    PCD --> Tracer
    PCD --> Ultimap
    PCD --> Disasm
```

Sources: [Cheat Engine/bin/autorun/pseudocodediagram.lua:1-1200](), [Cheat Engine/diagram.pas:20-204](), [Cheat Engine/diagramblock.pas:22-147](), [Cheat Engine/diagramlink.pas:18-117]()

### Component Relationships

```mermaid
classDiagram
    class TDiagram {
        +createBlock() TDiagramBlock
        +addConnection() TDiagramLink
        +render()
        +saveToStream()
        +loadFromStream()
        -blocks TList
        -links TList
    }
    
    class TDiagramBlock {
        +render()
        +getConnectPosition() TPoint
        +isInside() boolean
        -data TStringList
        -x, y, width, height integer
    }
    
    class TDiagramLink {
        +render()
        +isOverLine() boolean
        +createPoint()
        -origin TDiagramBlockSideDescriptor
        -destination TDiagramBlockSideDescriptor
        -points array of TPoint
    }
    
    class TDiagramConfig {
        +LineThickness integer
        +LineColor TColor
        +ArrowStyles TArrowStyles
        +zoom single
        +scrollx, scrolly integer
    }
    
    TDiagram --> TDiagramBlock : manages
    TDiagram --> TDiagramLink : manages
    TDiagram --> TDiagramConfig : uses
    TDiagramLink --> TDiagramBlock : connects
```

Sources: [Cheat Engine/diagram.pas:20-204](), [Cheat Engine/diagramblock.pas:22-147](), [Cheat Engine/diagramlink.pas:18-117](), [Cheat Engine/diagramtypes.pas:17-49]()

## Pseudocode Diagrams

The pseudocode diagram system is the primary visualization tool, implemented in `pseudocodediagram.lua`. It creates interactive flow charts of disassembled code where each basic block is represented as a diagram block with assembly instructions.

### Diagram Creation and Management

The system provides functions to create and manage diagrams:

```mermaid
flowchart TD
    Start["createDiagramForm()"] --> Form["TForm with TDiagram"]
    Form --> Menu["createMenu()"]
    Form --> Popup["createDiagramPopupMenu()"]
    Form --> Diagram["createDiagramDiagram()"]
    
    Diagram --> Blocks["createDiagramBlocks()"]
    Blocks --> Links["createDiagramLinks()"]
    
    subgraph "Block Creation"
        Blocks --> Parse["Parse code blocks"]
        Parse --> Disasm["disassembleDecoratedInstruction()"]
        Disasm --> Style["Apply diagramstyle formatting"]
    end
    
    subgraph "Link Creation"
        Links --> Flow["Analyze control flow"]
        Flow --> Connect["createDiagramLink()"]
        Connect --> Routes["Calculate routing"]
    end
```

Sources: [Cheat Engine/bin/autorun/pseudocodediagram.lua:76-83](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:270-599](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:1037-1126]()

### Styling Configuration

The `diagramstyle` global table controls visual appearance:

| Property | Purpose | Default Value |
|----------|---------|---------------|
| `instruction_registerstyle` | Register highlighting | `'[31;1m'` (red+bold) |
| `instruction_hexstyle` | Hex value highlighting | `'[34;1m'` (blue+bold) |
| `instruction_symbolstyle` | Symbol highlighting | `'[32;1m'` (green+bold) |
| `block_backgroundcolor` | Block background | `0x00FFFFFF` (white) |
| `diagram_backgroundcolor` | Canvas background | `0x0099FFCC` (light green) |
| `link_defaultcolor` | Link color | `0x00FF00FF` (fuchsia) |
| `zoom_min` / `zoom_max` | Zoom limits | `0.25` / `16.0` |

Sources: [Cheat Engine/bin/autorun/pseudocodediagram.lua:11-34]()

### Execution Path Visualization

The system can overlay execution data from various sources to show "heat maps" of code execution:

```mermaid
graph LR
    subgraph "Data Sources"
        TF["Tracer Form<br/>Sequential execution"]
        UF["Ultimap Form<br/>Frequency data"]
        CF["Code Filter<br/>Coverage data"]
    end
    
    subgraph "Processing"
        STP["showTracerPath()"]
        SUP["showUltimap2Path()"]
        SCP["showCodeFilterPath()"]
    end
    
    subgraph "Visualization"
        BH["Block heat colors"]
        LH["Link heat colors"]
        CC["calculateInbetweenColor()"]
    end
    
    TF --> STP
    UF --> SUP
    CF --> SCP
    
    STP --> BH
    STP --> LH
    SUP --> BH
    SCP --> BH
    
    BH --> CC
    LH --> CC
```

Sources: [Cheat Engine/bin/autorun/pseudocodediagram.lua:118-232](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:234-263](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:85-115]()

## Diagram Components

### TDiagram - Main Canvas

The `TDiagram` class provides the primary drawing surface and interaction handling:

**Key Properties:**
- `ScrollX`/`ScrollY`: Canvas scroll position
- `Zoom`: Magnification factor (0.25 to 16.0)
- `BlockCount`/`LinkCount`: Number of managed components
- `UseOpenGL`: Hardware acceleration toggle

**Mouse Interaction:**
- Drag blocks and resize handles
- Create plot points on links
- Pan canvas by dragging empty space
- Zoom with Ctrl+mouse wheel

Sources: [Cheat Engine/diagram.pas:159-204](), [Cheat Engine/diagram.pas:682-967]()

### TDiagramBlock - Code Blocks

Blocks represent code sections with optional headers and formatted body text:

**Structure:**
- **Header**: Function/symbol name with optional styling
- **Body**: Assembly instructions with syntax highlighting
- **Properties**: Position, size, colors, auto-sizing

**Text Formatting:**
The `textrender.pas` module supports ANSI escape sequences for rich text:
- Colors: 8-bit and 24-bit color modes
- Styles: Bold, italic, underline, strikethrough
- Custom fonts: Consolas, Courier, Terminal, etc.

Sources: [Cheat Engine/diagramblock.pas:22-147](), [Cheat Engine/textrender.pas:552-668]()

### TDiagramLink - Flow Connections

Links connect blocks to show control flow with customizable routing:

**Features:**
- **Arrow Styles**: Origin, destination, center, points
- **Plot Points**: Custom waypoints for routing around obstacles  
- **Line Properties**: Color, thickness, style
- **Interaction**: Click detection, point manipulation

**Side Descriptors:**
Links attach to specific sides of blocks using `TDiagramBlockSideDescriptor`:
- `block`: Target block reference
- `side`: Attachment side (top, bottom, left, right, corners)
- `sideposition`: Offset from center of side

Sources: [Cheat Engine/diagramlink.pas:18-117](), [Cheat Engine/diagramblock.pas:14-18]()

## Lua Integration

The visualization system exposes a comprehensive Lua API for programmatic diagram creation and manipulation.

### Core Functions

| Function | Purpose |
|----------|---------|
| `createDiagram(owner)` | Create new diagram instance |
| `diagram.createBlock()` | Add block to diagram |
| `diagram.addConnection(origin, dest)` | Connect blocks |
| `diagram.saveAsImage(filename)` | Export to PNG |
| `diagram.loadFromFile(filename)` | Load saved diagram |

### Block Manipulation

```lua
-- Create and configure a block
local block = diagram.createBlock()
block.Caption = "Function Entry"
block.X = 100
block.Y = 200
block.AutoSize = true
block.Strings.add("mov eax, ebx")
block.Strings.add("call sub_401000")

-- Set custom colors
block.BackgroundColor = 0xFFFFE0  -- Light yellow
block.TextColor = 0x000080       -- Dark blue
```

### Connection Creation

```lua
-- Simple block-to-block connection
local link = diagram.addConnection(block1, block2)

-- Detailed side specification
local origin = {
    Block = block1,
    Side = dbsBottom,
    Position = 10
}
local dest = {
    Block = block2, 
    Side = dbsTop,
    Position = -5
}
local link = diagram.addConnection(origin, dest)

-- Customize link appearance
link.LineColor = 0xFF0000    -- Red
link.LineThickness = 3
link.ArrowStyles = "[asDestination]"
```

Sources: [Cheat Engine/luadiagram.pas:272-295](), [Cheat Engine/luadiagram.pas:96-132](), [Cheat Engine/luadiagramblock.pas:63-109]()

## File Formats and Persistence

### Diagram Files (.CEDIAG)

The system saves diagrams in a custom binary format containing:

1. **Diagram structure** (via `TDiagram.saveToStream`)
2. **Sorted address list** (for block ordering)
3. **Block metadata** (start/stop addresses, jump targets)

**File Structure:**
```
[Diagram stream data]
[Address list count (DWORD)]
[Address list entries (QWORD each)]
[Block count (DWORD)]
[Block data for each block:
  - Start address (QWORD)
  - Stop address (QWORD) 
  - Jump targets
  - Properties]
```

### Image Export

Diagrams can be exported as PNG images using `saveAsImage()`, which renders the entire diagram to a bitmap regardless of current zoom/scroll position.

Sources: [Cheat Engine/bin/autorun/pseudocodediagram.lua:284-351](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:358-419](), [Cheat Engine/bin/autorun/pseudocodediagram.lua:421-434]()

---

