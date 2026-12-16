<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 5 Drawing and Tool System · fetched 2026-11-12 -->

# Drawing and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/crash/write_document.h
- src/app/tools/controller.h
- src/app/tools/controllers.h
- src/app/tools/intertwine.cpp
- src/app/tools/intertwine.h
- src/app/tools/intertwiners.h
- src/app/tools/tool_loop.h
- src/app/tools/tool_loop_manager.cpp
- src/app/tools/tool_loop_manager.h
- src/app/ui/editor/delayed_mouse_move.cpp
- src/app/ui/editor/delayed_mouse_move.h
- src/app/ui/editor/drawing_state.cpp
- src/app/ui/editor/drawing_state.h
- src/app/ui/editor/tool_loop_impl.cpp
- src/app/ui/editor/tool_loop_impl.h
- src/doc/algo.cpp
- src/doc/algo.h
- src/doc/image_io.cpp
- src/doc/image_io.h

</details>



The Drawing and Tool System in Aseprite provides the core functionality for painting, drawing shapes, and modifying pixels. It implements a modular architecture where tools are composed of pluggable components (Controller, Intertwine, PointShape, Ink) that work together through the ToolLoop interface to transform user input into pixel modifications.

This page provides an overview of the drawing system architecture. Detailed information about specific subsystems can be found in:
- [Tool Loop System (5.1)](#5.1) - ToolLoop interface and ToolLoopManager orchestration
- [Tool Components (5.2)](#5.2) - Controller, Intertwine, PointShape, and Ink components
- [Drawing Algorithms (5.3)](#5.3) - Low-level line, ellipse, and shape algorithms
- [Brush System (5.4)](#5.4) - Brush management and custom brushes
- [Pixel Movement and Transformation (5.5)](#5.5) - Selection transformation system
- [Selection and Clipboard (5.6)](#5.6) - Selection tools and clipboard operations

## Architecture Overview

The drawing system uses a strategy pattern where tools are decomposed into four main components: Controller (interprets input), Intertwine (connects points), PointShape (defines brush shape), and Ink (blends pixels). These components are orchestrated by `ToolLoopManager` through the `ToolLoop` interface.

**Tool Execution Flow: User Input to Pixel Modification**

```mermaid
graph TB
    UserInput["User Input<br/>(Mouse Movement)"]
    DrawingState["DrawingState"]
    ToolLoopManager["ToolLoopManager"]
    ToolLoop["ToolLoop<br/>(ToolLoopImpl)"]
    
    subgraph "Tool Components"
        Controller["Controller<br/>(e.g. FreehandController,<br/>TwoPointsController)"]
        Intertwine["Intertwine<br/>(e.g. IntertwineAsLines,<br/>IntertwineAsPixelPerfect)"]
        PointShape["PointShape<br/>(e.g. BrushPointShape,<br/>FloodFillPointShape)"]
        Ink["Ink<br/>(e.g. PaintInk,<br/>EraserInk)"]
    end
    
    ExpandCelCanvas["ExpandCelCanvas<br/>(getSrcImage,<br/>getDstImage)"]
    ImageModification["Image Pixel<br/>Modification"]
    
    UserInput -->|"pointer"| DrawingState
    DrawingState -->|"movement()"| ToolLoopManager
    ToolLoopManager -->|"uses"| ToolLoop
    
    ToolLoop -->|"getController()"| Controller
    Controller -->|"Stroke points"| ToolLoopManager
    ToolLoopManager -->|"getIntertwine()"| Intertwine
    Intertwine -->|"joinStroke()/<br/>fillStroke()"| PointShape
    PointShape -->|"transformPoint()"| Ink
    Ink -->|"inkHline()"| ExpandCelCanvas
    ExpandCelCanvas --> ImageModification
```

Sources: [src/app/ui/editor/drawing_state.cpp:62-78](), [src/app/tools/tool_loop_manager.cpp:43-83](), [src/app/ui/editor/tool_loop_impl.cpp:86-282]()

## Key Classes and Interfaces

### ToolLoop Interface

The `ToolLoop` interface ([src/app/tools/tool_loop.h:69-272]()) is the central abstraction that provides all information and operations needed during a tool operation. It gives access to:
- Document/Sprite/Layer/Frame being modified
- Source and destination images for the operation
- Tool components (Ink, Controller, Intertwine, PointShape)
- Tool settings (opacity, tolerance, colors, brush)
- Commit/rollback operations

**ToolLoop Implementation Classes**

| Class | Purpose | Location |
|-------|---------|----------|
| `ToolLoopImpl` | Main implementation for drawing operations | [src/app/ui/editor/tool_loop_impl.cpp:591-765]() |
| `SelectionToolLoopImpl` | Specialized for selection tools | [src/app/ui/editor/tool_loop_impl.cpp:770-857]() |
| `PreviewToolLoopImpl` | For UI preview operations | [src/app/ui/editor/tool_loop_impl.cpp:1035-1083]() |

### ToolLoopManager

`ToolLoopManager` ([src/app/tools/tool_loop_manager.h:45-106]()) orchestrates the tool execution lifecycle:

1. **prepareLoop()** - Initializes tool components
2. **pressButton()** - Handles mouse button press, starts stroke
3. **movement()** - Processes mouse movement, updates stroke
4. **releaseButton()** - Handles button release, finalizes stroke
5. **end()** - Commits or rolls back the operation

The manager maintains the `Stroke` (sequence of points) and delegates to tool components to process it.

Sources: [src/app/tools/tool_loop_manager.cpp:43-71](), [src/app/tools/tool_loop_manager.cpp:73-141]()

### Tool Components

Each tool is composed of four pluggable components that define its behavior:

**Component Responsibilities**

```mermaid
graph LR
    Stroke["User Stroke<br/>(sequence of points)"]
    
    Controller["Controller<br/>interprets input"]
    Intertwine["Intertwine<br/>connects points"]
    PointShape["PointShape<br/>applies brush shape"]
    Ink["Ink<br/>blends pixels"]
    
    Stroke -->|"raw points"| Controller
    Controller -->|"transformed stroke"| Intertwine
    Intertwine -->|"interpolated points"| PointShape
    PointShape -->|"affected pixels"| Ink
    Ink -->|"final colors"| Image["Modified Image"]
```

**Component Implementations by Type**

| Component | Examples | Purpose |
|-----------|----------|---------|
| **Controller** | `FreehandController`, `TwoPointsController`, `OnePointController` | Interprets mouse input into point sequences |
| **Intertwine** | `IntertwineAsLines`, `IntertwineAsPixelPerfect`, `IntertwineAsRectangles` | Connects stroke points into continuous paths |
| **PointShape** | `BrushPointShape`, `FloodFillPointShape`, `TilePointShape` | Defines affected pixel area at each point |
| **Ink** | `PaintInk`, `EraserInk`, `SelectionInk`, `ShadingInk` | Determines how pixels are modified |

Sources: [src/app/tools/controller.h:24-66](), [src/app/tools/intertwine.h:24-63](), [src/app/tools/point_shapes.h](), [src/app/tools/inks.h]()

## Tool Execution Lifecycle

When a user draws with a tool, the system follows a precise sequence of operations:

**Tool Operation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant DrawingState
    participant ToolLoopManager
    participant Controller
    participant Intertwine
    participant PointShape
    participant Ink
    participant DstImage
    
    Note over User,DstImage: 1. Initialization
    User->>DrawingState: Mouse Down
    DrawingState->>ToolLoopManager: prepareLoop(pointer)
    ToolLoopManager->>Controller: prepareController()
    ToolLoopManager->>Intertwine: prepareIntertwine()
    ToolLoopManager->>PointShape: preparePointShape()
    ToolLoopManager->>Ink: prepareInk()
    
    Note over User,DstImage: 2. First Point
    DrawingState->>ToolLoopManager: pressButton(pointer)
    ToolLoopManager->>Controller: pressButton(stroke, pt)
    Controller->>ToolLoopManager: Add point to stroke
    ToolLoopManager->>ToolLoopManager: doLoopStep(false)
    
    Note over User,DstImage: 3. Mouse Movement
    User->>DrawingState: Mouse Move
    DrawingState->>ToolLoopManager: movement(pointer)
    ToolLoopManager->>Controller: movement(stroke, pt)
    Controller->>ToolLoopManager: Update stroke
    ToolLoopManager->>ToolLoopManager: doLoopStep(false)
    
    Note over ToolLoopManager,DstImage: Inside doLoopStep()
    ToolLoopManager->>Controller: getStrokeToInterwine()
    Controller->>ToolLoopManager: Return stroke subset
    ToolLoopManager->>Intertwine: joinStroke(stroke)
    Intertwine->>PointShape: transformPoint(pt)
    PointShape->>Ink: inkHline(x1, y, x2)
    Ink->>DstImage: Write pixels
    
    Note over User,DstImage: 4. Release
    User->>DrawingState: Mouse Up
    DrawingState->>ToolLoopManager: releaseButton(pointer)
    ToolLoopManager->>Controller: releaseButton(stroke, pt)
    ToolLoopManager->>ToolLoopManager: doLoopStep(true)
    DrawingState->>ToolLoopManager: end()
    ToolLoopManager->>DrawingState: commit or rollback
```

Sources: [src/app/ui/editor/drawing_state.cpp:81-123](), [src/app/tools/tool_loop_manager.cpp:73-141](), [src/app/tools/tool_loop_manager.cpp:212-295]()

### Step-by-Step Breakdown

1. **Preparation Phase** ([src/app/tools/tool_loop_manager.cpp:73-83]())
   - Tool loop manager prepares all components
   - Ink, Controller, Intertwine, and PointShape are initialized
   - Initial stroke is created

2. **Point Collection** ([src/app/tools/tool_loop_manager.cpp:94-141]())
   - Controller interprets each mouse event into `Stroke::Pt` points
   - Points include position, size, angle, pressure, and gradient values
   - Different controllers produce different point sequences (e.g., freehand vs. line)

3. **Point Interpolation** ([src/app/tools/intertwine.cpp:25-161]())
   - Intertwine connects stroke points into a continuous path
   - `IntertwineAsLines` uses line algorithms to fill gaps between points
   - `IntertwineAsPixelPerfect` removes corners for smoother strokes

4. **Shape Application** ([src/app/tools/point_shapes.h]())
   - PointShape determines which pixels are affected at each stroke point
   - `BrushPointShape` applies the brush pattern
   - `FloodFillPointShape` fills contiguous regions

5. **Pixel Blending** ([src/app/tools/inks.h]())
   - Ink determines final pixel colors using the selected blending mode
   - `PaintInk` applies colors with opacity
   - `EraserInk` removes pixels
   - Ink operates on horizontal spans (hlines) for efficiency

Sources: [src/app/tools/tool_loop_manager.cpp:73-295](), [src/app/tools/intertwine.cpp:1-161]()

## Drawing Context: ExpandCelCanvas

The `ExpandCelCanvas` class ([src/app/util/expand_cel_canvas.h]()) provides a temporary drawing surface for tools. It manages source and destination images, handles cel boundaries, and supports preview modes.

**ExpandCelCanvas Responsibilities**

```mermaid
graph TB
    ToolLoop["ToolLoop"]
    ExpandCelCanvas["ExpandCelCanvas"]
    
    subgraph "Managed Images"
        SrcCanvas["Source Canvas<br/>(read-only reference)"]
        DstCanvas["Destination Canvas<br/>(modified by tools)"]
        OriginalCel["Original Cel Image"]
    end
    
    subgraph "Operations"
        Validate["validateSrcImage()<br/>validateDstImage()"]
        Invalidate["invalidateDstImage()"]
        CopyValid["copyValidDstToSrcImage()"]
        Commit["commit()"]
        Rollback["rollback()"]
    end
    
    ToolLoop -->|"getSrcImage()"| ExpandCelCanvas
    ToolLoop -->|"getDstImage()"| ExpandCelCanvas
    ExpandCelCanvas --> SrcCanvas
    ExpandCelCanvas --> DstCanvas
    ExpandCelCanvas --> OriginalCel
    
    ExpandCelCanvas --> Validate
    ExpandCelCanvas --> Invalidate
    ExpandCelCanvas --> CopyValid
    ExpandCelCanvas --> Commit
    ExpandCelCanvas --> Rollback
```

Key operations:
- **validateSrcImage()** - Copies pixels from the original cel to the source canvas for a region
- **validateDstImage()** - Ensures destination canvas matches source for a region before drawing
- **invalidateDstImage()** - Marks destination region as needing refresh (for Last trace policy tools)
- **copyValidDstToSrcImage()** - Copies painted pixels to source (for Overlap trace policy)
- **commit()** - Applies destination changes to the original cel
- **rollback()** - Discards all changes

Sources: [src/app/util/expand_cel_canvas.h](), [src/app/ui/editor/tool_loop_impl.cpp:606-656]()

## Trace Policies

Trace policies determine how successive tool strokes accumulate:

| Trace Policy | Behavior | Used By |
|--------------|----------|---------|
| `TracePolicy::Accumulate` | Each stroke adds to previous strokes | Freehand tools (Pencil, Brush) |
| `TracePolicy::Last` | Only the last stroke is visible | Shape tools (Line, Rectangle, Ellipse) |
| `TracePolicy::Overlap` | Strokes blend with themselves | Jumble, Spray tools |

**Implementation in doLoopStep()**

```mermaid
graph TD
    Start["doLoopStep(lastStep)"]
    GetStroke["Get stroke from controller"]
    
    CheckPolicy{"Trace Policy?"}
    
    Last["TracePolicy::Last"]
    InvalidateDst["invalidateDstImage()<br/>(clear previous)"]
    
    Overlap["TracePolicy::Overlap"]
    
    Accumulate["TracePolicy::Accumulate"]
    
    ValidateDst["validateDstImage()<br/>(ensure clean canvas)"]
    ApplyStroke["Apply stroke via Intertwine"]
    
    CheckOverlap{"Is Overlap?"}
    CopyDstToSrc["copyValidDstToSrcImage()<br/>(accumulate for next stroke)"]
    
    UpdateDirty["updateDirtyArea()"]
    End["End"]
    
    Start --> GetStroke
    GetStroke --> CheckPolicy
    
    CheckPolicy -->|"Last"| Last
    CheckPolicy -->|"Overlap"| Overlap
    CheckPolicy -->|"Accumulate"| Accumulate
    
    Last --> InvalidateDst
    InvalidateDst --> ValidateDst
    
    Overlap --> ValidateDst
    Accumulate --> ValidateDst
    
    ValidateDst --> ApplyStroke
    ApplyStroke --> CheckOverlap
    
    CheckOverlap -->|"Yes"| CopyDstToSrc
    CheckOverlap -->|"No"| UpdateDirty
    CopyDstToSrc --> UpdateDirty
    UpdateDirty --> End
```

Sources: [src/app/tools/tool_loop_manager.cpp:212-295](), [src/app/tools/trace_policy.h]()

## Component Examples

### Controller Examples

Controllers convert raw mouse input into stroke points with different behaviors:

**FreehandController** ([src/app/tools/controllers.h:55-106]())
- Directly maps each mouse position to a stroke point
- Returns only the last two points to `ToolLoopManager` (since previous points are already painted)
- Used by: Pencil, Brush, Eraser tools

**TwoPointsController** ([src/app/tools/controllers.h:109-315]())
- Maintains two points: start and end
- Supports modifiers: Square Aspect (snap to angle), From Center, Rotate Shape
- Updates second point on mouse movement
- Used by: Line, Rectangle, Ellipse tools

**OnePointController** ([src/app/tools/controllers.h:369-399]())
- Single-point operation (no dragging)
- Does not snap to grid
- Used by: Magic Wand, Paint Bucket tools

Sources: [src/app/tools/controllers.h:55-399]()

### Intertwine Examples

Intertwiners connect stroke points into continuous paths:

**IntertwineAsLines** ([src/app/tools/intertwiners.h:83-166]())
- Connects points using line algorithms (`algo_line_perfect` or `algo_line_continuous`)
- Supports filled shapes via polygon fill
- Discards first point in freehand tools to avoid double-painting
- Used by: Pencil, Line, Polygon tools

**IntertwineAsPixelPerfect** ([src/app/tools/intertwiners.h:446-763]())
- Removes corner points to create smooth L-shaped strokes
- Maintains history of affected areas to restore when points are removed
- Special handling for line brushes to avoid gaps
- Used by: Pencil tool with Pixel Perfect mode

**IntertwineAsRectangles** ([src/app/tools/intertwiners.h:168-296]())
- Draws rectangle outlines or filled rectangles
- Supports rotation via `getShapeAngle()`
- Used by: Rectangle tool

Sources: [src/app/tools/intertwiners.h:83-763]()

### PointShape and Ink Interaction

**Brush Application Flow**

```mermaid
graph TB
    StrokePt["Stroke Point<br/>(x, y, size, angle, pressure)"]
    PointShape["PointShape::transformPoint()"]
    
    CheckSymmetry{"Has Symmetry?"}
    ApplySymmetry["Generate symmetric points"]
    
    GetBrush["Get brush pattern"]
    IteratePixels["Iterate over brush pixels"]
    
    InkHline["Ink::inkHline(x1, y, x2)"]
    BlendPixels["Blend pixels with opacity"]
    WriteDst["Write to destination image"]
    
    StrokePt --> PointShape
    PointShape --> CheckSymmetry
    
    CheckSymmetry -->|"Yes"| ApplySymmetry
    CheckSymmetry -->|"No"| GetBrush
    ApplySymmetry --> GetBrush
    
    GetBrush --> IteratePixels
    IteratePixels --> InkHline
    InkHline --> BlendPixels
    BlendPixels --> WriteDst
```

Sources: [src/app/tools/point_shapes.h](), [src/app/tools/intertwine.cpp:58-122]()

## Tool Configuration and Parameters

Tool behavior is configured through `ToolLoopParams` ([src/app/ui/editor/tool_loop_impl.h:31-52]()) and preferences:

**Tool Parameters**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `tool` | Active tool selection | Determines which tool to execute |
| `ink` | Tool's default or user-selected ink | Defines pixel blending mode |
| `controller` | Tool's default or modified by Shift+click | Interprets input (freehand vs. line, etc.) |
| `brush` | Active brush from ContextBar | Defines shape and size |
| `fg`/`bg` colors | ColorBar | Primary and secondary colors |
| `opacity` | Tool preferences | Transparency level (0-255) |
| `tolerance` | Tool preferences | Flood fill tolerance |
| `contiguous` | Tool preferences | Whether flood fill respects boundaries |
| `freehandAlgorithm` | Tool preferences | Default, Pixel Perfect, or Dots mode |

Sources: [src/app/ui/editor/tool_loop_impl.h:31-52](), [src/app/ui/editor/tool_loop_impl.cpp:72-81]()

## Dynamics and Stabilization

Modern stylus input provides pressure and velocity data that can modulate brush properties:

**Dynamic Modulation** ([src/app/tools/tool_loop_manager.cpp:390-464]())
- **Pressure**: Modulates size, angle, or gradient based on stylus pressure
- **Velocity**: Modulates properties based on mouse/stylus speed
- **Thresholds**: Min/max pressure and velocity thresholds filter sensor noise

**Mouse Stabilization** ([src/app/tools/tool_loop_manager.cpp:170-189]())
- Smooths jittery mouse input by averaging positions
- Configurable stabilizer factor (higher = more smoothing)
- Can be disabled for precise pixel control

Sources: [src/app/tools/tool_loop_manager.cpp:170-189](), [src/app/tools/tool_loop_manager.cpp:390-464](), [src/app/tools/dynamics.h]()

## Symmetry Support

Tools can paint symmetrically across axes:

**Symmetry Generation** ([src/app/tools/intertwine.cpp:64-82]())

```mermaid
graph LR
    MainStroke["Main Stroke<br/>(user input)"]
    Symmetry["Symmetry::generateStrokes()"]
    
    subgraph "Generated Strokes"
        S1["Original Stroke"]
        S2["Horizontal Reflection"]
        S3["Vertical Reflection"]
        S4["Diagonal Reflection"]
    end
    
    Paint["Paint all strokes"]
    
    MainStroke --> Symmetry
    Symmetry --> S1
    Symmetry --> S2
    Symmetry --> S3
    Symmetry --> S4
    
    S1 --> Paint
    S2 --> Paint
    S3 --> Paint
    S4 --> Paint
```

The `Symmetry` class ([src/app/tools/symmetry.h]()) transforms the main stroke into multiple reflected strokes based on user-configured axes.

Sources: [src/app/tools/symmetry.h](), [src/app/tools/intertwine.cpp:64-82]()

## Drawing Algorithms

Low-level algorithms handle geometric primitives. See [Drawing Algorithms (5.3)](#5.3) for details.

**Key Algorithms**

| Algorithm | Purpose | Location |
|-----------|---------|----------|
| `algo_line_perfect` | Predictable line rasterization for grid alignment | [src/doc/algo.cpp:23-65]() |
| `algo_line_continuous` | Smooth lines for freehand drawing | [src/doc/algo.cpp:122-144]() |
| `algo_ellipse` | Ellipse outline drawing | [src/doc/algo.cpp:230-298]() |
| `algo_ellipsefill` | Filled ellipse drawing | [src/doc/algo.cpp:300-352]() |
| `algo_spline` | Bezier curve rasterization | [src/doc/algo.cpp]() |

Sources: [src/doc/algo.h:19-99](), [src/doc/algo.cpp:23-352]()

## Integration with Document System

Tool operations are wrapped in transactions for undo/redo support:

**Transaction Flow**

```mermaid
graph TB
    CreateToolLoop["create_tool_loop()"]
    ToolLoopImpl["ToolLoopImpl constructor"]
    CreateTx["Create Tx transaction"]
    CreateExpandCel["Create ExpandCelCanvas"]
    
    UserDrawing["User draws..."]
    ModifyDstImage["Modify destination image"]
    
    Commit{"Commit or Cancel?"}
    
    CommitPath["ToolLoopImpl::commit()"]
    ExpandCelCommit["ExpandCelCanvas::commit()"]
    TxCommit["Tx::commit()"]
    DocUndo["Add to DocUndo"]
    
    RollbackPath["ToolLoopImpl::rollback()"]
    ExpandCelRollback["ExpandCelCanvas::rollback()"]
    
    CreateToolLoop --> ToolLoopImpl
    ToolLoopImpl --> CreateTx
    ToolLoopImpl --> CreateExpandCel
    
    CreateExpandCel --> UserDrawing
    UserDrawing --> ModifyDstImage
    ModifyDstImage --> Commit
    
    Commit -->|"Commit"| CommitPath
    Commit -->|"Cancel"| RollbackPath
    
    CommitPath --> ExpandCelCommit
    ExpandCelCommit --> TxCommit
    TxCommit --> DocUndo
    
    RollbackPath --> ExpandCelRollback
```

Sources: [src/app/ui/editor/tool_loop_impl.cpp:669-724](), [src/app/tx.h]()

## Summary

The Aseprite editing system provides a flexible and extensible framework for manipulating pixel art. Its state-based design allows for specialized handling of different editing operations, while the tool loop system provides a consistent interface for all tools. The integration of components like inks, controllers, intertwines, and point shapes enables a wide variety of editing behaviors.

The system's modular architecture makes it possible to add new tools, inks, and editing behaviors without changing the core mechanisms, which has allowed Aseprite to evolve its editing capabilities over time.

---

