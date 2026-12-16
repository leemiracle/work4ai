<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · extra page Tables, Objects and Drawing Commands · fetched 2026-11-16 -->

# Tables, Objects and Drawing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/caret.rs](crates/engine/src/cmd/caret.rs)
- [crates/engine/src/cmd/draw.rs](crates/engine/src/cmd/draw.rs)
- [crates/engine/src/cmd/draw/tests.rs](crates/engine/src/cmd/draw/tests.rs)
- [crates/engine/src/cmd/find_pattern.rs](crates/engine/src/cmd/find_pattern.rs)
- [crates/engine/src/cmd/ink_shape.rs](crates/engine/src/cmd/ink_shape.rs)
- [crates/engine/src/cmd/ink_shape/tests.rs](crates/engine/src/cmd/ink_shape/tests.rs)
- [crates/engine/src/cmd/insert.rs](crates/engine/src/cmd/insert.rs)
- [crates/engine/src/cmd/objects.rs](crates/engine/src/cmd/objects.rs)
- [crates/engine/src/cmd/outline.rs](crates/engine/src/cmd/outline.rs)
- [crates/engine/src/cmd/table/cells.rs](crates/engine/src/cmd/table/cells.rs)
- [crates/engine/src/cmd/table/clear.rs](crates/engine/src/cmd/table/clear.rs)
- [crates/engine/src/cmd/table/convert.rs](crates/engine/src/cmd/table/convert.rs)
- [crates/engine/src/cmd/table/layout.rs](crates/engine/src/cmd/table/layout.rs)
- [crates/engine/src/cmd/table/select.rs](crates/engine/src/cmd/table/select.rs)
- [crates/engine/src/cmd/table/structure.rs](crates/engine/src/cmd/table/structure.rs)
- [crates/engine/src/cmd/table_draw.rs](crates/engine/src/cmd/table_draw.rs)
- [crates/engine/src/cmd/table_mouse.rs](crates/engine/src/cmd/table_mouse.rs)
- [crates/engine/src/cmd/table_mouse/tests.rs](crates/engine/src/cmd/table_mouse/tests.rs)
- [crates/engine/src/cmd/table_resize.rs](crates/engine/src/cmd/table_resize.rs)
- [crates/engine/src/cmd/table_resize/tests.rs](crates/engine/src/cmd/table_resize/tests.rs)
- [crates/ui-egui/src/frame.rs](crates/ui-egui/src/frame.rs)
- [crates/ui-egui/src/objects.rs](crates/ui-egui/src/objects.rs)
- [crates/ui-egui/src/objects/tests.rs](crates/ui-egui/src/objects/tests.rs)
- [crates/ui-egui/src/ruler_tabs.rs](crates/ui-egui/src/ruler_tabs.rs)
- [crates/ui-egui/src/table_mouse.rs](crates/ui-egui/src/table_mouse.rs)
- [crates/ui-egui/src/table_mouse/tests.rs](crates/ui-egui/src/table_mouse/tests.rs)
- [crates/ui-egui/src/table_resize.rs](crates/ui-egui/src/table_resize.rs)
- [crates/ui-egui/src/table_resize/tests.rs](crates/ui-egui/src/table_resize/tests.rs)
- [crates/ui-egui/src/table_ruler.rs](crates/ui-egui/src/table_ruler.rs)

</details>



## Purpose and Scope
This page details the technical implementation, data structures, and command dispatch plumbing for tables, embedded objects, shapes, drawing commands, ink strokes, charts, and WordArt within the WordCraft architecture. It covers crates `wordcraft-engine` (command processing, table plans, object arrangement, draw states) and `wordcraft-ui-egui` (canvas interaction, mouse dragging, resize handles, and UI rendering hooks).

---

## 1. Table Structure, Resize, Mouse and Draw Plumbing

Table layout and manipulation span engine command specs and UI canvas event handlers. The engine computes structural changes, column/row resize plans, and selection bounds, while the UI converts raw pointer movements into command payloads.

### Table Resize Engine Mechanics
Table resizing behavior is centralized in `[crates/engine/src/cmd/table_resize.rs:1-148]()`. When a user drags a border or the bottom-right resize handle, the engine evaluates a `ResizeTarget` structure which contains the drawn grid lines (`cols`), drawn rows (`rows`), and the specific `Edge` being manipulated:

* `Edge::Column(usize)`: Repositions a vertical grid line, governed by a `Share` strategy (`Share::Neighbour`, `Share::LeftOnly`, or `Share::Proportional`) (`[crates/engine/src/cmd/table_resize.rs:38-67]()`).
* `Edge::Row(usize)`: Adjusts the minimum height or height rule of a specific row (`[crates/engine/src/cmd/table_resize.rs:43]()`).
* `Edge::Corner`: Scales all columns and rows proportionally from the bottom-right handle (`[crates/engine/src/cmd/table_resize.rs:44]()`).

The `Plan` struct computes the delta adjustments for cell widths, row heights, and table indents before committing an undoable command step (`[crates/engine/src/cmd/table_resize.rs:98-111]()`).

### Table Mouse Interactions and Selections
Interactive table features—such as column selection bars above columns, row selection bars left of rows, cell border detection, insert buttons (`+` triggers), and floating table move handles—are handled in `[crates/engine/src/cmd/table_mouse.rs:1-131]()`. 

The core coordinate mapping classifies hits into a `Spot` enum:
* `Spot::Column(usize)`
* `Spot::Row(usize)`
* `Spot::Cell(usize, usize)`
* `Spot::InsertRow(usize)` / `Spot::InsertColumn(usize)`
* `Spot::Handle` (for moving tables as floating objects)

### UI Table Interactivity and Dragging
The UI integration layer (`[crates/ui-egui/src/table_resize.rs:1-150]()` and `[crates/ui-egui/src/table_mouse.rs:1-145]()`) manages live cursor updates, dashed preview rendering during drags, and conversion of screen coordinates to page coordinates using `page_scale()` (`[crates/ui-egui/src/table_resize.rs:78-82]()`). Releasing the pointer dispatches `table.resizeDrag`, `table.selectAt`, `table.insertAt`, or `table.moveDrag` commands.

```mermaid
title "Natural Language Space to Code Entity Space: Table Mouse & Resize Pipeline"
graph TD
  UserGesture["User Drags Table Border / Handle"] --> UIEguiTableResize["crates/ui-egui/src/table_resize.rs: pointer()"]
  UIEguiTableResize --> EngineResizeTarget["crates/engine/src/cmd/table_resize.rs: resize_target()"]
  EngineResizeTarget --> ComputePlan["ResizeTarget::plan(dx, dy, Share) -> Plan"]
  ComputePlan --> RunEngineCommand["WordApp::run_keeper_view('table.resizeDrag', params)"]
  
  UserClickSpot["User Clicks Selection/Insert Spot"] --> UIEguiTableMouse["crates/ui-egui/src/table_mouse.rs: pointer()"]
  UIEguiTableMouse --> EngineTableMouseTarget["crates/engine/src/cmd/table_mouse.rs: target_at()"]
  EngineTableMouseTarget --> DispatchCmd["WordApp::run_keeper_view('table.selectAt' | 'table.insertAt')"]
```
*Sources: `[crates/engine/src/cmd/table_resize.rs:1-148]`, `[crates/engine/src/cmd/table_mouse.rs:1-131]`, `[crates/ui-egui/src/table_resize.rs:1-150]`, `[crates/ui-egui/src/table_mouse.rs:1-145]()`*

---

## 2. Insert Commands and Object Management

The Insert tab and object manipulation commands handle the creation, embedding, and arrangement of graphics, shapes, pictures, icons, text boxes, and hyperlinks.

### Insert Command Specifications
Command specifications for the Insert tab are defined in `[crates/engine/src/cmd/insert.rs:1-102]`:
* `insert.table`: Creates a table given rows, columns, and an optional style (`[crates/engine/src/cmd/insert.rs:41]()`).
* `insert.picture`: Embeds bitmap data or paths with sizing and alt text (`[crates/engine/src/cmd/insert.rs:42]()`).
* `insert.icon`: Injects vector icons from the internal library (`[crates/engine/src/cmd/insert.rs:43-44]()`).
* `insert.shape`: Instantiates drawing shapes (`rectangle`, `ellipse`, `connector`, etc.) with styling parameters (`[crates/engine/src/cmd/insert.rs:45-46]()`).
* `insert.textBox`: Inserts a floating or inline text frame, validated against nesting restrictions (`[crates/engine/src/cmd/insert.rs:47-53]()`).
* `insert.link` / `insert.bookmark`: Manages cross-references and URL hyperlinks (`[crates/engine/src/cmd/insert.rs:54-65]()`).

### Object Selection and Canvas Manipulation
Object-level adjustments (formatting, arrangement, grouping, and coordinate bounds) are implemented in `[crates/engine/src/cmd/objects.rs:1-43]()`. 

On the UI canvas side (`[crates/ui-egui/src/objects.rs:1-145]()`), `ObjectDrag` tracks active dragging operations for floating elements:
* Moving shapes snaps them to alignment guides (`[crates/ui-egui/src/objects.rs:18]`).
* Connectors track endpoint glues (`[crates/ui-egui/src/objects.rs:20-21]`).
* Charts and SmartArt objects are restricted to `size_only` operations to prevent raw geometric distortion where models are absent (`[crates/ui-egui/src/objects.rs:130-143]()`).

```mermaid
title "Natural Language Space to Code Entity Space: Object Commands & Canvas Interaction Flow"
graph TD
  InsertCmd["Insert Command Request (insert.shape / insert.picture)"] --> EngineInsert["crates/engine/src/cmd/insert.rs: specs()"]
  EngineInsert --> DocStore["wordcraft_doc Document Model Storage"]
  
  CanvasClick["User Clicks Canvas Object"] --> UIEguiObjects["crates/ui-egui/src/objects.rs: selected()"]
  UIEguiObjects --> EngineObjectSelection["crates/engine/src/cmd/objects.rs: object_selection()"]
  
  DragGesture["Drag Resize / Move Handle"] --> ObjectDragStruct["crates/ui-egui/src/objects.rs: ObjectDrag"]
  ObjectDragStruct --> ArrangeCommands["crates/engine/src/cmd/objects.rs (arrange / bounds / rotation)"]
```
*Sources: `[crates/engine/src/cmd/insert.rs:1-102]`, `[crates/engine/src/cmd/objects.rs:1-44]`, `[crates/ui-egui/src/objects.rs:1-145]()`*

---

## 3. Drawing, Shapes, Ink, Charts and WordArt Plumbing

The drawing and ink subsystems allow freeform annotations, shape recognition, lasso selections, and rich graphical embeds.

### Draw Modes and Pen Settings
Ink and drawing functionality are anchored in `[crates/engine/src/cmd/draw.rs:1-182]()`. The session tracks `DrawState`, containing:
* `DrawMode`: Toggles between `Select`, `Lasso`, `Eraser`, and `Pen(InkTool)` (`[crates/engine/src/cmd/draw.rs:30-42]()`).
* `PenSettings`: Configures RGB color and line width in points for pens, pencils, and highlighters (`[crates/engine/src/cmd/draw.rs:55-67]()`).
* `CustomPen`: Gallery persistence for user-created pens (`[crates/engine/src/cmd/draw.rs:71-78]()`).
* `LassoSelection`: Tracks strokes and drawings enclosed by lasso selection paths (`[crates/engine/src/cmd/draw.rs:123-128]()`).

### Ink-to-Shape and Recognition Plumbing
Freeform strokes (`Freeform`) can be converted into standard geometric shapes (`ShapeKind`) through the recognizer module (`[crates/engine/src/cmd/draw.rs:25]()`). Strokes are evaluated for geometric signatures (rectangles, ellipses, triangles, arrows) and replaced via atomic undoable document operations.

### Charts and WordArt Plumbing
Charts and WordArt are represented inside the document model via specialized graphic attributes (`InlineObject::Graphic { graphic, .. }`). As defined in layout interaction checks (`[crates/ui-egui/src/objects.rs:137-143]()`), these complex objects support sizing handles and container updates, delegating full rendering and serialization to downstream OPC and rendering pipelines.

```mermaid
title "Ink and Drawing Architecture Flow"
graph TD
  DrawTabInput["Draw Tab / Ink Tool Selection"] --> DrawStateUpdate["crates/engine/src/cmd/draw.rs: DrawState"]
  DrawStateUpdate --> ActiveModeCheck{DrawMode}
  
  ActiveModeCheck -->|Pen| RecordStroke["Append Freeform Stroke to Paragraph Anchor"]
  ActiveModeCheck -->|Eraser| EraseStroke["Remove Hit Ink Strokes"]
  ActiveModeCheck -->|Lasso| LassoSelect["Populate LassoSelection Items"]
  
  LassoSelect --> InkToShapeConvert["cmd::ink_shape: recognise() -> ShapeKind"]
  InkToShapeConvert --> DocumentCommit["Commit Document Mutation (Undoable Step)"]
```
*Sources: `[crates/engine/src/cmd/draw.rs:1-182]`, `[crates/ui-egui/src/objects.rs:130-143]()`*

---

