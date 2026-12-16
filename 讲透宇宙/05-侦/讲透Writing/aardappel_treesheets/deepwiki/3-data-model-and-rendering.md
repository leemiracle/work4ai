<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 3 Data Model and Rendering · fetched 2026-11-12 -->

# Data Model and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cell.h
- src/document.h
- src/evaluator.h
- src/grid.h
- src/main.cpp
- src/system.h
- src/text.h

</details>



This page provides a comprehensive overview of TreeSheets' hierarchical data structures and the rendering system that displays them. The document covers the core Cell/Grid architecture, text formatting, the evaluation system, selection tracking, and the multi-phase rendering pipeline that transforms the data model into pixels on screen.

For detailed information about specific subsystems, see:
- [Grid and Cell Architecture](#3.1) — Recursive Grid-Cell data model and hierarchical organization.
- [Text and Formatting](#3.2) — Text class, styled text support, and rich formatting.
- [Evaluation System](#3.3) — Formula evaluation engine and cell types.
- [Selection System](#3.4) — Selection class and cursor management.
- [Rendering Pipeline](#3.5) — Rendering process from layout to paint.
- [Layout Calculation](#3.6) — Explain the layout algorithms and hierarchical resolution.
- [Image Management](#3.7) — Global image list and deduplication.
- [Undo and Redo System](#3.8) — Undo/redo architecture and state restoration.

---

## Overview

TreeSheets implements a hierarchical spreadsheet using a recursive data model where cells can contain both text and grids of sub-cells. The rendering system uses a two-phase approach: layout calculation determines sizes and positions, followed by rendering which draws the visual output.

**Core Data Structures:**

| Class | File | Purpose |
|-------|------|---------|
| `Cell` | [src/cell.h:22]() | Container for text, grid, formatting, and parent reference |
| `Grid` | [src/grid.h:1]() | 2D array of cells with layout metadata |
| `Text` | [src/text.h:1]() | String content, styling bits, images, and text operations |
| `Document` | [src/document.h:11]() | Main document controller, owns the root cell and undo history |
| `Evaluator` | [src/evaluator.h:22]() | Executes formulas and operations on cell data |

Sources: [src/cell.h:22-43](), [src/grid.h:1-19](), [src/text.h:1-9](), [src/document.h:11-45](), [src/evaluator.h:22-25]()

---

## Cell and Grid Recursive Structure

### Data Model Architecture

```mermaid
graph TD
    Document["Document<br/>(owns root Cell)"]
    RootCell["Cell (root)<br/>parent = nullptr<br/>text: Text<br/>grid: Grid*"]
    RootGrid["Grid<br/>xs=3, ys=2<br/>cells: vector&lt;unique_ptr&lt;Cell&gt;&gt;"]
    
    Cell00["Cell[0,0]<br/>text='Header'<br/>grid=nullptr"]
    Cell10["Cell[1,0]<br/>text='Item 1'<br/>grid: Grid*"]
    Cell20["Cell[2,0]<br/>text='Item 2'<br/>grid=nullptr"]
    Cell01["Cell[0,1]<br/>text='Total'<br/>grid=nullptr"]
    Cell11["Cell[1,1]<br/>celltype=CT_CODE<br/>text='+'<br/>grid=nullptr"]
    Cell21["Cell[2,1]<br/>text='100'<br/>grid=nullptr"]
    
    SubGrid["Grid (in Cell[1,0])<br/>xs=2, ys=1<br/>cells: vector&lt;unique_ptr&lt;Cell&gt;&gt;"]
    SubCell0["Cell[0,0]<br/>text='A'"]
    SubCell1["Cell[1,0]<br/>text='B'"]
    
    Document --> RootCell
    RootCell --> RootGrid
    RootGrid --> Cell00
    RootGrid --> Cell10
    RootGrid --> Cell20
    RootGrid --> Cell01
    RootGrid --> Cell11
    RootGrid --> Cell21
    
    Cell10 --> SubGrid
    SubGrid --> SubCell0
    SubGrid --> SubCell1
    
    Cell00 -.parent.-> RootCell
    Cell10 -.parent.-> RootCell
    SubCell0 -.parent.-> Cell10
    SubCell1 -.parent.-> Cell10
```

**Recursive Cell/Grid Structure**

The data model forms a tree where:
- Each `Cell` optionally points to a `Grid` via `Cell::grid` [src/cell.h:35]().
- Each `Grid` owns a 2D array of `Cell` objects via `Grid::cells` [src/grid.h:5]().
- Each `Cell` points to its parent via `Cell::parent` [src/cell.h:23]().
- The root `Cell` is managed by `Document::root` [src/document.h:13]().

This enables arbitrary nesting depth with efficient navigation both up (via parent pointers) and down (via grid arrays).

Sources: [src/cell.h:22-35](), [src/grid.h:1-5](), [src/document.h:13-13]()

### Cell Class Members

```mermaid
classDiagram
    class Cell {
        +Cell* parent
        +Text text
        +Grid* grid
        +int sx, sy, ox, oy
        +int celltype
        +uint cellcolor
        +uint actualcellcolor
        +bool tiny
        +bool verticaltextandgrid
        +wxUint8 drawstyle
        +Layout(doc, dc, depth, maxcolwidth, forcetiny)
        +Render(doc, bx, by, dc, depth, ...)
    }
    
    class Grid {
        +Cell* cell
        +vector~unique_ptr~Cell~~ cells
        +vector~int~ colwidths
        +int xs, ys
        +int bordercolor
        +bool folded
        +Layout(doc, dc, depth, sx, sy, ...)
        +Render(doc, bx, by, dc, depth, ...)
        +C(x, y) Cell*
    }
    
    class Text {
        +Cell* cell
        +wxString t
        +Image* image
        +int relsize
        +int stylebits
        +TextSize(dc, sx, sy, ...)
        +Render(doc, bx, by, depth, dc, ...)
    }
    
    Cell --> Grid : "grid pointer"
    Cell --> Text : "text member"
    Grid --> Cell : "cells vector"
    Text --> Cell : "back pointer"
```

**Key Members:**

- **Position/Size**: `ox`, `oy` (offsets), `sx`, `sy` (dimensions) [src/cell.h:24-27]().
- **Content**: `text` (Text struct), `grid` (Grid pointer for sub-cells) [src/cell.h:34-35]().
- **Navigation**: `parent` (containing Cell) [src/cell.h:23]().
- **Appearance**: `cellcolor`, `actualcellcolor`, `drawstyle` (DS_GRID, DS_BLOBSHIER, DS_BLOBLINE) [src/cell.h:36-41]().
- **Type**: `celltype` (CT_DATA, CT_CODE, CT_VARD, CT_VARU, CT_VIEWH, CT_VIEWV) [src/cell.h:9]().

Sources: [src/cell.h:9-42](), [src/grid.h:1-18](), [src/text.h:1-7]()

---

## Text and Styling System

### Text Structure

The `Text` class holds string content and formatting:

```mermaid
graph LR
    Text["Text"]
    String["wxString t<br/>'Hello World'"]
    RelSize["int relsize<br/>-2 to +5"]
    StyleBits["int stylebits<br/>STYLE_BOLD | STYLE_ITALIC"]
    Image["Image* image<br/>(optional)"]
    
    Text --> String
    Text --> RelSize
    Text --> StyleBits
    Text --> Image
```

**Style Bits:**
Style bits are used to track rich text formatting, such as `STYLE_BOLD`, `STYLE_ITALIC`, `STYLE_FIXED`, `STYLE_UNDERLINE`, and `STYLE_STRIKETHRU` [src/main.cpp:267-273]().

**Relative Size:**
- Base text size is managed globally via `g_deftextsize` [src/system.h:92]().
- `relsize` is adjusted based on zoom depth and user input via `Text::RelSize` [src/text.h:88-91]().

Sources: [src/text.h:1-9](), [src/text.h:88-91](), [src/system.h:92](), [src/main.cpp:267-273]()

---

## Cell Types and Evaluation

### Cell Type Enumeration

```mermaid
graph TD
    CellTypes["Cell Types<br/>(celltype enum)"]
    
    CT_DATA["CT_DATA (0)<br/>Plain data cell"]
    CT_CODE["CT_CODE (1)<br/>Operation cell"]
    CT_VARD["CT_VARD (2)<br/>Variable assign"]
    CT_VIEWH["CT_VIEWH (3)<br/>Horizontal View"]
    CT_VARU["CT_VARU (4)<br/>Variable read"]
    CT_VIEWV["CT_VIEWV (5)<br/>Vertical View"]
    
    CellTypes --> CT_DATA
    CellTypes --> CT_CODE
    CellTypes --> CT_VARD
    CellTypes --> CT_VIEWH
    CellTypes --> CT_VARU
    CellTypes --> CT_VIEWV
```

**Color Coding in Render:** [src/cell.h:138-145]()
- `CT_VARD`: Red (0xFF8080)
- `CT_VARU`: Light red (0xFFA0A0)
- `CT_VIEWH/CT_VIEWV`: Green (0x80FF80)
- `CT_CODE`: Blue (0x8080FF)
- `CT_DATA`: User-specified `cellcolor`

Sources: [src/cell.h:9-14](), [src/cell.h:138-145]()

### Evaluator Operations

The `Evaluator` class processes cells based on their content and type. It maintains native operations in `OperationMap ops` and variables in `VariableMap vars` [src/evaluator.h:23-24]().

**Evaluation Flow:**
1. `Evaluator::InferCellType` determines if text represents an operation [src/evaluator.h:74-80]().
2. `Evaluator::Execute` runs the logic associated with an `Operation` [src/evaluator.h:112-163]().
3. Results are returned as new `Cell` objects or modified in-place.

Sources: [src/evaluator.h:1-163]()

---

## Selection System

The `Selection` class tracks the active area of the document.

**Selection Components:** [src/document.h:14-17]()
- `selected`: The current primary selection.
- `hover`: The cell currently under the mouse.
- `begindrag`: The starting point of a drag operation.

The selection can be a single cell, a range of cells, or a text cursor within a cell. Navigation and selection management are handled via `Document::SetSelect` and `Document::InitCellSelect` [src/document.h:105-114]().

Sources: [src/document.h:14-17](), [src/document.h:105-114]()

---

## Rendering Pipeline

### Two-Phase Rendering

```mermaid
sequenceDiagram
    participant Doc as Document
    participant Cell as Cell/Grid
    participant DC as wxDC
    
    Note over Doc,DC: Phase 1: Layout
    Doc->>Cell: Layout(dc, depth, maxcolwidth, forcetiny)
    Cell->>Cell: Calculate text size via Text::TextSize()
    opt Has Grid
        Cell->>Cell: grid->Layout(dc, depth, sx, sy, ...)
    end
    
    Note over Doc,DC: Phase 2: Render
    Doc->>Cell: Render(dc, bx, by, depth, ...)
    Cell->>DC: Draw background via DrawRectangle()
    Cell->>Cell: text.Render(dc, bx, by, ...)
    opt Has Grid
        Cell->>Cell: grid->Render(dc, bx, by, ...)
        loop Each cell in grid
            Cell->>Cell: Recursive Render()
        end
    end
```

**Layout Phase** ([src/cell.h:88-133](), [src/grid.h:118-162]()):
1. Text size calculation via `Text::TextSize()` [src/text.h:159-179]().
2. Image size query via `treesheets::System::ImageSize()` [src/cell.h:93]().
3. Recursive grid layout via `Grid::Layout()` [src/grid.h:118-162]().
4. Store results in `sx`, `sy` (dimensions) and `ox`, `oy` (offsets).

**Render Phase** ([src/cell.h:135-185](), [src/grid.h:164-176]()):
1. Determine `actualcellcolor` based on `celltype` [src/cell.h:138-145]().
2. Draw background via `DrawRectangle()` [src/cell.h:161]().
3. Render text content via `Text::Render()` [src/text.h:187-232]().
4. Recursively render sub-grids via `Grid::Render()` [src/grid.h:164-176]().

Sources: [src/cell.h:88-185](), [src/grid.h:118-176](), [src/text.h:159-232]()

---

## Memory and State Management

### Undo and Redo System

TreeSheets uses a snapshot-based undo system. The `UndoItem` structure stores a clone of a cell and the selection state at that time [src/document.h:1-9]().

- `undolist`: Stack of previous states [src/document.h:32]().
- `redolist`: Stack of undone states available for redo [src/document.h:33]().

Sources: [src/document.h:1-33]()

### Image Management

Images are stored in a global `imagelist` within the `System` singleton [src/system.h:18](). Cells reference these images via pointers [src/text.h:3](). During saving in `Document::SaveDB`, the document performs reference counting via `RefreshImageRefCount` to only persist images actually in use [src/document.h:174-185]().

Sources: [src/system.h:18-18](), [src/text.h:3-3](), [src/document.h:174-185]()

---

