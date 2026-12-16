<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 7 Visualization System · fetched 2026-11-16 -->

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/analogsignal.cpp](pv/views/trace/analogsignal.cpp)
- [pv/views/trace/analogsignal.hpp](pv/views/trace/analogsignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)
- [pv/views/trace/logicsignal.cpp](pv/views/trace/logicsignal.cpp)
- [pv/views/trace/logicsignal.hpp](pv/views/trace/logicsignal.hpp)
- [pv/views/trace/signal.cpp](pv/views/trace/signal.cpp)
- [pv/views/trace/signal.hpp](pv/views/trace/signal.hpp)
- [pv/views/trace/trace.cpp](pv/views/trace/trace.cpp)
- [pv/views/trace/trace.hpp](pv/views/trace/trace.hpp)
- [pv/views/trace/view.cpp](pv/views/trace/view.cpp)
- [pv/views/trace/view.hpp](pv/views/trace/view.hpp)
- [pv/views/viewbase.cpp](pv/views/viewbase.cpp)
- [pv/views/viewbase.hpp](pv/views/viewbase.hpp)

</details>



## Purpose and Scope

The Visualization System is responsible for rendering signal data and protocol decoder annotations to the screen in PulseView. This document covers the view architecture, signal rendering pipeline, and coordinate transformations that enable real-time display of logic analyzer and oscilloscope data.

For information about the data layer that feeds this visualization system, see [Data Layer](#5). For details about protocol decoding that produces annotations to visualize, see [Protocol Decoding](#6). For UI components like toolbars and dialogs, see [User Interface Components](#8).

## View Architecture

PulseView uses a layered architecture for visualization, with `View` as the central orchestrator managing multiple sub-components.

### View Hierarchy

```mermaid
graph TD
    VB["ViewBase<br/>(abstract base)"]
    V["View<br/>trace view"]
    VP["Viewport<br/>signal canvas"]
    R["Ruler<br/>time scale"]
    H["Header<br/>signal names"]
    SA["CustomScrollArea<br/>scroll container"]
    SP["QSplitter<br/>layout manager"]
    
    VB -->|inherits| V
    V -->|owns| VP
    V -->|owns| R
    V -->|owns| H
    V -->|owns| SA
    V -->|owns| SP
    SA -->|contains| VP
    SP -->|manages| H
    SP -->|manages| SA
```

**Sources:** [pv/views/trace/view.hpp:83-565](), [pv/views/viewbase.hpp:66-143]()

### Key View Components

| Component | Class | Purpose |
|-----------|-------|---------|
| View | `pv::views::trace::View` | Main trace view, coordinates rendering and user interaction |
| Viewport | `pv::views::trace::Viewport` | Canvas widget where signals are painted |
| Ruler | `pv::views::trace::Ruler` | Displays time scale with tick marks |
| Header | `pv::views::trace::Header` | Shows signal names and labels |
| CustomScrollArea | `CustomScrollArea` | Scroll container for viewport |

**Sources:** [pv/views/trace/view.hpp:104-156](), [pv/views/trace/view.cpp:127-175]()

### View Initialization

The `View` class initializes its components in a specific layout:

```mermaid
graph LR
    SP["QSplitter"]
    HC["header_container<br/>(QWidget)"]
    TC["trace_container<br/>(QWidget)"]
    H["Header"]
    R["Ruler"]
    SA["CustomScrollArea"]
    VP["Viewport"]
    
    SP -->|left pane| HC
    SP -->|right pane| TC
    HC -->|contains| H
    TC -->|VBoxLayout| R
    TC -->|VBoxLayout| SA
    SA -->|viewport| VP
```

**Sources:** [pv/views/trace/view.cpp:136-174]()

## Trace Rendering Architecture

### Trace Class Hierarchy

All visual elements that span horizontally across the view inherit from the `Trace` class:

```mermaid
classDiagram
    TraceTreeItem <|-- Trace
    Trace <|-- Signal
    Signal <|-- LogicSignal
    LogicSignal <|-- AnalogSignal
    Trace <|-- DecodeTrace
    
    class Trace {
        +base_ SignalBase
        +segment_display_mode_
        +current_segment_
        +paint_back()
        +paint_mid()
        +paint_fore()
        +paint_label()
        +v_extents()
    }
    
    class Signal {
        +session_ Session
        +enabled()
        +set_name()
    }
    
    class LogicSignal {
        +signal_height_
        +paint_mid()
        +get_logic_segment_to_paint()
    }
    
    class AnalogSignal {
        +scale_
        +pos_vdivs_
        +neg_vdivs_
        +paint_trace()
        +paint_envelope()
        +paint_grid()
    }
    
    class DecodeTrace {
        +decode_signal_ DecodeSignal
        +rows_ DecodeTraceRow
        +draw_annotations()
        +draw_annotation()
    }
```

**Sources:** [pv/views/trace/trace.hpp:63-157](), [pv/views/trace/logicsignal.hpp:56-149](), [pv/views/trace/analogsignal.hpp:46-201](), [pv/views/trace/decodetrace.hpp:118-335]()

### Three-Phase Rendering Pipeline

Each trace renders in three phases during the paint cycle:

| Phase | Method | Purpose |
|-------|--------|---------|
| Background | `paint_back()` | Paint backgrounds, axes, grids |
| Mid-layer | `paint_mid()` | Paint signal waveforms and annotations |
| Foreground | `paint_fore()` | Paint labels, markers, overlays |

**Sources:** [pv/views/trace/trace.hpp:108-128](), [pv/views/trace/view.cpp:283]()

```mermaid
sequenceDiagram
    participant V as View
    participant VP as Viewport
    participant T as Trace
    participant LS as LogicSignal
    participant AS as AnalogSignal
    participant DT as DecodeTrace
    
    V->>VP: paint event
    VP->>T: paint_back(p, pp)
    T->>T: paint_axis()
    VP->>LS: paint_mid(p, pp)
    LS->>LS: get_logic_segment_to_paint()
    LS->>LS: paint edges and levels
    VP->>AS: paint_mid(p, pp)
    AS->>AS: paint_grid()
    AS->>AS: paint_trace() or paint_envelope()
    VP->>DT: paint_mid(p, pp)
    DT->>DT: draw_annotations()
    VP->>T: paint_fore(p, pp)
    T->>T: paint_label()
    T->>T: paint_hover_marker()
```

**Sources:** [pv/views/trace/view.cpp:277-354]()

## LogicSignal Rendering

`LogicSignal` renders digital (logic) waveforms with edge transitions.

### Rendering Strategy

LogicSignal uses subsampled edges for efficient rendering:

```mermaid
graph TD
    LSD["LogicSegment::get_subsampled_edges()"]
    PMI["paint_mid()"]
    EDGE["Draw edge transitions"]
    SAMP["Draw sampling points"]
    HIGH["Draw high areas (optional)"]
    
    PMI -->|samples_per_pixel| LSD
    LSD -->|vector of edges| EDGE
    EDGE --> SAMP
    EDGE --> HIGH
```

**Key rendering parameters:**
- `Oversampling = 2.0f` - oversampling factor for edge detection
- Sampling points shown when `samples_per_pixel < 0.25`
- High areas filled when `fill_high_areas_` is enabled

**Sources:** [pv/views/trace/logicsignal.cpp:153-291](), [pv/views/trace/logicsignal.hpp:61]()

### Edge Detection and Rendering

The edge rendering process:

1. Get subsampled edges from `LogicSegment` [pv/views/trace/logicsignal.cpp:194-196]()
2. Convert sample positions to pixel coordinates
3. Draw vertical lines at transitions [pv/views/trace/logicsignal.cpp:228-235]()
4. Optionally fill high regions [pv/views/trace/logicsignal.cpp:237-260]()
5. Draw sampling points if zoom is sufficient [pv/views/trace/logicsignal.cpp:204-211]()

**Sources:** [pv/views/trace/logicsignal.cpp:153-291]()

## AnalogSignal Rendering

`AnalogSignal` renders analog waveforms with two rendering modes based on zoom level.

### Dual Rendering Mode

```mermaid
graph TD
    PMI["paint_mid()"]
    CHK{samples_per_pixel < EnvelopeThreshold?}
    TRACE["paint_trace()<br/>individual samples"]
    ENV["paint_envelope()<br/>min/max envelopes"]
    GRID["paint_grid()<br/>voltage divisions"]
    
    PMI --> GRID
    PMI --> CHK
    CHK -->|yes, zoomed in| TRACE
    CHK -->|no, zoomed out| ENV
```

**Key Constants:**
- `EnvelopeThreshold = 64.0f` - threshold for switching rendering modes
- `TracePaintBlockSize = 1024 * 1024` - block size for trace painting

**Sources:** [pv/views/trace/analogsignal.cpp:89-90](), [pv/views/trace/analogsignal.cpp:249-294]()

### Trace Mode (Zoomed In)

When zoomed in, individual samples are rendered as connected points:

1. Fetch sample blocks from `AnalogSegment` [pv/views/trace/analogsignal.cpp:420-423]()
2. Convert samples to pixel coordinates [pv/views/trace/analogsignal.cpp:438-441]()
3. Draw polyline connecting samples [pv/views/trace/analogsignal.cpp:468-469]()
4. Optionally draw sampling point rectangles [pv/views/trace/analogsignal.cpp:448-463]()

**Sources:** [pv/views/trace/analogsignal.cpp:390-486]()

### Envelope Mode (Zoomed Out)

When zoomed out, min/max envelopes provide fast rendering:

1. Get envelope section from segment [pv/views/trace/analogsignal.cpp:500]()
2. Draw rectangles representing min/max range [pv/views/trace/analogsignal.cpp:511-528]()
3. Overlap adjacent samples to avoid gaps [pv/views/trace/analogsignal.cpp:519-520]()

**Sources:** [pv/views/trace/analogsignal.cpp:488-535]()

### Grid and Scale Display

AnalogSignal displays a voltage grid with major and minor divisions:

```mermaid
graph LR
    GRID["paint_grid()"]
    MAJ["Draw major divisions<br/>GridMajorColor"]
    MIN["Draw minor divisions<br/>GridMinorColor"]
    POS["Positive vdivs<br/>above centerline"]
    NEG["Negative vdivs<br/>below centerline"]
    
    GRID --> MAJ
    GRID --> MIN
    MAJ --> POS
    MAJ --> NEG
    MIN --> POS
    MIN --> NEG
```

The grid is drawn at intervals determined by `pos_vdivs_`, `neg_vdivs_`, and `div_height_`.

**Sources:** [pv/views/trace/analogsignal.cpp:340-388]()

## DecodeTrace Rendering

`DecodeTrace` visualizes protocol decoder annotations as colored regions with text labels.

### Annotation Rendering Architecture

```mermaid
graph TD
    PMI["paint_mid()"]
    GET["get_annotation_subset()<br/>from DecodeSignal"]
    DRAW["draw_annotations()"]
    BLOCK["draw_annotation_block()<br/>multiple annotations"]
    SINGLE["draw_annotation()<br/>single annotation"]
    RANGE["draw_range()<br/>time span"]
    INST["draw_instant()<br/>instant event"]
    
    PMI --> GET
    GET --> DRAW
    DRAW -->|many close annotations| BLOCK
    DRAW -->|sparse annotations| SINGLE
    SINGLE -->|has duration| RANGE
    SINGLE -->|point event| INST
```

**Sources:** [pv/views/trace/decodetrace.cpp:283-354](), [pv/views/trace/decodetrace.cpp:717-800]()

### Annotation Grouping Strategy

Annotations are grouped into blocks when they're close together in screen space:

1. Iterate through annotations in sample range [pv/views/trace/decodetrace.cpp:735]()
2. Check if annotation is wide enough for label [pv/views/trace/decodetrace.cpp:749-758]()
3. Check if gap to previous annotation exceeds 1 pixel [pv/views/trace/decodetrace.cpp:761]()
4. Either start new block or continue current block [pv/views/trace/decodetrace.cpp:762-792]()
5. Draw accumulated blocks [pv/views/trace/decodetrace.cpp:763-767]()

**Sources:** [pv/views/trace/decodetrace.cpp:717-800]()

### Annotation Drawing Types

| Drawing Method | When Used | Visual Representation |
|----------------|-----------|----------------------|
| `draw_instant()` | `start_sample == end_sample` | Circle with text |
| `draw_range()` | Normal duration | Hexagonal region with text |
| `draw_annotation_block()` | Multiple close annotations | Rectangle with pattern fill |

**Sources:** [pv/views/trace/decodetrace.cpp:802-925]()

### Row Expansion and Visibility

DecodeTrace supports expandable rows for detailed decoder views:

```mermaid
stateDiagram-v2
    [*] --> Collapsed
    Collapsed --> Expanding: user clicks marker
    Expanding --> Expanded: animation complete
    Expanded --> Collapsing: user clicks marker
    Collapsing --> Collapsed: animation complete
    
    note right of Expanding
        animation_step increases
        anim_height interpolated
    end note
    
    note right of Collapsing
        animation_step decreases
        anim_height interpolated
    end note
```

The `DecodeTraceRow` structure tracks row state including `expanded`, `expanding`, `collapsing`, and `animation_step`.

**Sources:** [pv/views/trace/decodetrace.hpp:87-103](), [pv/views/trace/decodetrace.cpp:669-714]()

## Coordinate Systems and Transformations

### ViewItemPaintParams

The `ViewItemPaintParams` structure provides coordinate transformation parameters for rendering:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pixels_offset()` | double | Horizontal pixel offset |
| `scale()` | double | Time scale (seconds per pixel) |
| `offset()` | Timestamp | Time offset of left edge |
| `left()` | int | Left edge in widget coordinates |
| `right()` | int | Right edge in widget coordinates |

**Sources:** Used throughout [pv/views/trace/logicsignal.cpp:181-186](), [pv/views/trace/analogsignal.cpp:265-271](), [pv/views/trace/decodetrace.cpp:295]()

### Sample to Pixel Conversion

The standard formula for converting sample positions to screen pixels:

```
pixel_x = (sample_number / samples_per_pixel) - pixels_offset + left_edge
```

Where:
- `samples_per_pixel = samplerate * scale`
- `pixels_offset = pp.pixels_offset()`
- `left_edge = pp.left()`

**Sources:** [pv/views/trace/logicsignal.cpp:184-186](), [pv/views/trace/analogsignal.cpp:269-271]()

### Scale and Zoom Management

The `View` class manages zoom and panning:

```mermaid
graph TD
    ZOOM["zoom(steps, offset)"]
    SETZOOM["set_zoom(scale, offset)"]
    SETSCALE["set_scale(scale)"]
    SETOFF["set_offset(offset)"]
    CALC["calculate_tick_spacing()"]
    UPDATE["update_scroll()"]
    
    ZOOM --> SETZOOM
    SETZOOM --> SETSCALE
    SETZOOM --> SETOFF
    SETSCALE --> CALC
    SETSCALE --> UPDATE
    SETOFF --> UPDATE
```

**Zoom Scale Constraints:**
- `MaxScale = 1e9` (1 second per pixel)
- `MinScale = 1e-14` (very small time scale)

**Sources:** [pv/views/trace/view.hpp:94-95](), [pv/views/trace/view.cpp:824-832]()

## Segment Display Modes

PulseView supports multiple segment display modes for viewing captured data:

```mermaid
graph TD
    MODE{Segment Display Mode}
    LAST["ShowLastSegmentOnly<br/>Display newest segment"]
    LASTCOMP["ShowLastCompleteSegmentOnly<br/>Display last complete"]
    SINGLE["ShowSingleSegmentOnly<br/>User selectable segment"]
    ALL["ShowAllSegments<br/>Overlay all segments"]
    ACCUM["ShowAccumulatedIntensity<br/>Intensity-graded overlay"]
    
    MODE --> LAST
    MODE --> LASTCOMP
    MODE --> SINGLE
    MODE --> ALL
    MODE --> ACCUM
```

The mode is set via `View::set_segment_display_mode()` and propagated to all traces via `Trace::set_segment_display_mode()`.

**Sources:** [pv/views/trace/trace.hpp:70-81](), [pv/views/trace/view.cpp:778-822]()

## Performance Optimizations

### Viewport Update Throttling

View updates are throttled to prevent excessive redraws:

- Maximum update rate: `MaxTraceUpdateRate = 1 Hz` for DecodeTrace
- Updates queued via `delayed_trace_updater_` timer
- Prevents UI freezing during heavy decode operations

**Sources:** [pv/views/trace/decodetrace.cpp:94](), [pv/views/trace/decodetrace.cpp:209-212]()

### Render Region Clipping

Rendering is optimized by only drawing visible regions:

1. Calculate visible sample range from viewport coordinates [pv/views/trace/decodetrace.cpp:295]()
2. Request only relevant annotations from `DecodeSignal` [pv/views/trace/decodetrace.cpp:317-318]()
3. Skip drawing for off-screen annotations [pv/views/trace/decodetrace.cpp:815-816]()

**Sources:** [pv/views/trace/decodetrace.cpp:283-354]()

### Drawing Padding

A padding constant allows smooth scrolling by rendering slightly beyond viewport:

- `DrawPadding = 100` pixels
- Used in bounds checking: `(start > right + DrawPadding) || (end < left - DrawPadding)`

**Sources:** [pv/views/trace/decodetrace.cpp:92](), [pv/views/trace/decodetrace.cpp:815-816]()

---

