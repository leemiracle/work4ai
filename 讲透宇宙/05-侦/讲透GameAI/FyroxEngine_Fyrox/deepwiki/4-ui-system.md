<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 4 UI System · fetched 2026-11-12 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/plugins/inspector/editors/spritesheet/mod.rs
- fyrox-material/src/shader/standard/widget.shader
- fyrox-ui/src/bit.rs
- fyrox-ui/src/border.rs
- fyrox-ui/src/build.rs
- fyrox-ui/src/control.rs
- fyrox-ui/src/draw.rs
- fyrox-ui/src/formatted_text.rs
- fyrox-ui/src/formatted_text/run.rs
- fyrox-ui/src/inspector/editors/color.rs
- fyrox-ui/src/inspector/editors/numeric.rs
- fyrox-ui/src/inspector/editors/quat.rs
- fyrox-ui/src/inspector/editors/range.rs
- fyrox-ui/src/inspector/editors/rect.rs
- fyrox-ui/src/inspector/editors/texture_slice.rs
- fyrox-ui/src/inspector/editors/vec.rs
- fyrox-ui/src/lib.rs
- fyrox-ui/src/message.rs
- fyrox-ui/src/nine_patch.rs
- fyrox-ui/src/numeric.rs
- fyrox-ui/src/progress_bar.rs
- fyrox-ui/src/range.rs
- fyrox-ui/src/rect.rs
- fyrox-ui/src/text.rs
- fyrox-ui/src/text_box.rs
- fyrox-ui/src/vec.rs
- fyrox-ui/src/widget.rs

</details>



The `fyrox-ui` crate is a standalone, retained-mode, graphics-API-agnostic UI library with 35+ built-in widgets, a two-pass layout system, and HiDPI support. It serves as the foundation for both in-game interfaces and the Fyrox editor. The crate is intentionally OS- and renderer-independent; it produces a list of drawing commands (`DrawingContext`) that the engine's renderer consumes, and it accepts OS events via `OsEvent` values fed by the host application.

Sources: [fyrox-ui/src/lib.rs:21-38](), [fyrox-ui/src/lib.rs:159-191]()

## Core Concepts

The UI system is built around three fundamental principles that distinguish it from immediate-mode UIs.

### Retained Mode

Widgets are created once and stored in a `WidgetPool` (a generational `Pool<UiNode, WidgetContainer>`). They persist across frames with their full state intact. Layout recalculation only occurs when a `LayoutEvent` is posted by a widget that has changed.

Sources: [fyrox-ui/src/lib.rs:29-37](), [fyrox-ui/src/lib.rs:678](), [fyrox-ui/src/lib.rs:611-618]()

### Node-Based Hierarchy

Every UI element is a `UiNode`, which wraps a `Box<dyn Control>`. Nodes form a parent-child tree rooted at a `Canvas` (the `root_canvas` field of `UserInterface`). The `Widget` base struct embedded in every control stores the `parent` handle and the `children` handle list.

**Widget Hierarchy in Code**

```mermaid
graph TD
    rc["root_canvas: Handle<UiNode>"] --> c1["Canvas"]
    c1 --> w1["Window (UiNode)"]
    c1 --> w2["Window (UiNode)"]
    w1 --> p1["StackPanel (UiNode)"]
    p1 --> b1["Button (UiNode)"]
    p1 --> tb["TextBox (UiNode)"]
    w2 --> g1["Grid (UiNode)"]
    g1 --> img["Image (UiNode)"]
```

Sources: [fyrox-ui/src/lib.rs:40-57](), [fyrox-ui/src/lib.rs:699](), [fyrox-ui/src/widget.rs:594-597]()

### Message-Based Communication

State changes and events are communicated via `UiMessage` values queued through an `mpsc` channel. There are no callbacks. External code calls `ui.poll_message()` each frame to drain the queue. Widgets communicate internally by calling `ui.send_message(...)`. This design keeps business logic entirely outside the widget tree.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant UI as "UserInterface"
    participant W as "dyn Control (Widget)"

    App->>UI: "send_message(UiMessage { destination, data, direction: ToWidget })"
    UI->>W: "handle_routed_message(&mut UiMessage)"
    W->>UI: "send_message(UiMessage { direction: FromWidget })"
    UI-->>App: "poll_message() -> Some(UiMessage)"
```

Sources: [fyrox-ui/src/lib.rs:58-77](), [fyrox-ui/src/message.rs:138-210](), [fyrox-ui/src/control.rs:157-200]()

## Architecture Overview

**Primary Types and Their Relationships**

```mermaid
graph TD
    UI["UserInterface (struct)"] --> nodes["nodes: WidgetPool\n= Pool<UiNode, WidgetContainer>"]
    UI --> dc["drawing_context: DrawingContext"]
    UI --> sender["sender: Sender<UiMessage>"]
    UI --> receiver["receiver: Receiver<UiMessage>"]
    UI --> style["style: StyleResource"]
    UI --> root["root_canvas: Handle<UiNode>"]
    UI --> methods["methods_registry: WidgetMethodsRegistry"]
    UI --> le["layout_events_sender: Sender<LayoutEvent>"]

    nodes --> uinode["UiNode (newtype)"]
    uinode --> ctrl["Box<dyn Control>"]
    ctrl --> widget["Widget (base struct, via Deref)"]
    ctrl --> specific["specific widget fields\n(Button, TextBox, Grid, ...)"]

    widget --> parent["parent: Handle<UiNode>"]
    widget --> children["children: Vec<Handle<UiNode>>"]
    widget --> layout["layout / visual / transform fields"]
```

Sources: [fyrox-ui/src/lib.rs:692-745](), [fyrox-ui/src/widget.rs:543-668](), [fyrox-ui/src/control.rs:44-77]()

### `UserInterface`

`UserInterface` is the root struct that owns the entire widget tree. Key responsibilities:

| Field | Type | Role |
|-------|------|------|
| `nodes` | `WidgetPool` | Generational pool of all `UiNode`s |
| `drawing_context` | `DrawingContext` | Accumulated draw commands for the renderer |
| `sender` / `receiver` | `mpsc` channel | Internal message queue |
| `layout_events_sender` | `Sender<LayoutEvent>` | Signals from widgets when layout is dirty |
| `root_canvas` | `Handle<UiNode>` | Root of the widget hierarchy |
| `style` | `StyleResource` | Default style applied to all widgets |
| `render_target` | `Option<TextureResource>` | Optional off-screen render target |
| `render_mode` | `RenderMode` | `EveryFrame` or `OnChanges` |
| `keyboard_focus_node` | `Handle<UiNode>` | Currently focused widget |
| `picking_stack` | `Vec<RestrictionEntry>` | Modal/popup input restriction stack |

The `UiContainer` struct (a `Pool<UserInterface>`) allows multiple independent UIs to be managed simultaneously (e.g., game UI vs. editor UI).

Sources: [fyrox-ui/src/lib.rs:692-745](), [fyrox-ui/src/lib.rs:681-689](), [fyrox-ui/src/lib.rs:911-960]()

### `Widget` and the `Control` Trait

Every widget type embeds a `Widget` struct as its first field and implements `Deref<Target=Widget>`. The `Control` trait is the interface that `UserInterface` calls for layout, drawing, and message handling:

| `Control` method | Called when |
|------------------|-------------|
| `measure_override` | Layout measurement pass |
| `arrange_override` | Layout arrangement pass |
| `draw` | Draw pass (produces commands into `DrawingContext`) |
| `post_draw` | Draw pass after children |
| `handle_routed_message` | A message is delivered to this widget |
| `preview_message` | A message is about to be delivered (preview, opt-in) |
| `handle_os_event` | OS event routing (opt-in via `handle_os_events` flag) |
| `update` | Per-frame update (opt-in via `need_update` flag) |
| `on_remove` | Called before the widget is destroyed |

Opt-in methods are tracked via `WidgetMethodsRegistry` to avoid iterating every widget on every frame.

Sources: [fyrox-ui/src/control.rs:157-350](), [fyrox-ui/src/widget.rs:543-668](), [fyrox-ui/src/lib.rs:635-669]()

### `RcUiNodeHandle`

`RcUiNodeHandle` is a reference-counted handle to a `UiNode`. When the last clone is dropped, it automatically sends a `WidgetMessage::Remove` to destroy the widget. It is used for shared resources such as context menus and tooltips that multiple widgets may reference.

Sources: [fyrox-ui/src/lib.rs:367-450]()

### `BuildContext`

Widget builders use `BuildContext` (a newtype around `&mut UserInterface`) to add nodes to the pool during construction. After the build phase, widgets must only be mutated via messages. Using `BuildContext` at runtime (outside builders) is explicitly discouraged.

Sources: [fyrox-ui/src/build.rs:35-100]()

## Message System

### `UiMessage` Structure

**`UiMessage` and its routing enums**

```mermaid
classDiagram
    class UiMessage {
        +handled: Cell~bool~
        +data: Box~dyn MessageData~
        +destination: Handle~UiNode~
        +direction: MessageDirection
        +routing_strategy: RoutingStrategy
        +delivery_mode: DeliveryMode
        +flags: u64
        +data~T~() Option~T~
        +reverse() UiMessage
    }

    class MessageDirection {
        <<enumeration>>
        ToWidget
        FromWidget
    }

    class RoutingStrategy {
        <<enumeration>>
        BubbleUp
        Direct
    }

    class DeliveryMode {
        <<enumeration>>
        FullCycle
        SyncOnly
    }

    UiMessage --> MessageDirection
    UiMessage --> RoutingStrategy
    UiMessage --> DeliveryMode
```

- `MessageDirection::ToWidget` — a request to change the widget's state.
- `MessageDirection::FromWidget` — the widget confirms a state change happened.  
  Widgets re-emit the same message reversed after processing, creating a feedback loop that listeners subscribe to.
- `DeliveryMode::SyncOnly` — the message is processed by widgets but never returned by `poll_message()`. Used when syncing UI state from data without creating response loops.

Sources: [fyrox-ui/src/message.rs:47-135](), [fyrox-ui/src/message.rs:184-211]()

### Message Routing

**Message delivery flow through the widget tree**

```mermaid
graph TD
    Q["Sender<UiMessage> (mpsc channel)"] --> UI["UserInterface processes queue"]
    UI --> Preview["preview_message() called on registered widgets\n(WidgetMethodsRegistry::preview_message set)"]
    Preview --> Deliver["handle_routed_message() on destination"]
    Deliver --> Strategy{"routing_strategy?"}
    Strategy -->|"BubbleUp"| Parent["handle_routed_message() on parent"]
    Parent --> Root{"reached root?"}
    Root -->|"No"| Parent
    Root -->|"Yes"| Poll["Available via poll_message()"]
    Strategy -->|"Direct"| Poll
    Poll -->|"DeliveryMode::FullCycle"| App["Application code polls UiMessage"]
    Poll -->|"DeliveryMode::SyncOnly"| Discard["Never returned to caller"]
```

Sources: [fyrox-ui/src/message.rs:111-135](), [fyrox-ui/src/lib.rs:70-79]()

### Common Message Enums

Each widget module defines its own message enum implementing `MessageData`:

| Enum | Module | Purpose |
|------|--------|---------|
| `WidgetMessage` | `widget` | Universal — resize, move, focus, drag, visibility, etc. |
| `ButtonMessage` | `button` | `Click` |
| `TextMessage` | `text` | Text content, font, wrap, alignment, shadow |
| `TextBoxMessage` | `text_box` | Caret, selection, commit mode, editable |
| `NumericUpDownMessage<T>` | `numeric` | Value, min, max, step, precision |
| `WindowMessage` | `window` | Open, close, move, resize, minimize |
| `ScrollBarMessage` | `scroll_bar` | Value changes |
| `ListViewMessage` | `list_view` | Selection changes |

The `WidgetMessage` enum alone covers over 40 variants handling all base interaction events (mouse, keyboard, drag-and-drop, z-order, alignment, transforms, tooltips, context menus).

Sources: [fyrox-ui/src/widget.rs:91-452](), [fyrox-ui/src/text.rs:47-75](), [fyrox-ui/src/text_box.rs:67-84](), [fyrox-ui/src/numeric.rs:107-124]()

## Widget System

### Widget Creation Pattern

Every widget is constructed via a builder struct (e.g., `ButtonBuilder`, `TextBoxBuilder`, `GridBuilder`). All builders accept a `WidgetBuilder` as their first argument to configure the common `Widget` base fields. The final `.build(&mut ctx)` call adds the widget to the `WidgetPool` and returns a typed `Handle`.

**Widget builder pattern**

```mermaid
graph LR
    WB["WidgetBuilder\n.with_name()\n.with_margin()\n.with_visibility()\netc."] --> SB["Widget-specific Builder\ne.g. ButtonBuilder\n.with_text()\n.with_content()"]
    SB --> BC["BuildContext\n(&mut UserInterface)"]
    BC --> H["Handle<SpecificWidgetType>"]
    H --> Pool["WidgetPool (nodes)"]
```

Sources: [fyrox-ui/src/build.rs:35-130](), [fyrox-ui/src/lib.rs:174-186]()

### Widget Categories

`fyrox-ui` ships 35+ widget types organized into three functional categories. Detailed coverage is in page [4.2]().

**Module-to-widget mapping**

```mermaid
graph TD
    Containers["Containers (layout)"] --> stack_panel["stack_panel::StackPanel"]
    Containers --> grid["grid::Grid"]
    Containers --> canvas["canvas::Canvas"]
    Containers --> wrap_panel["wrap_panel::WrapPanel"]
    Containers --> window["window::Window"]
    Containers --> scroll_viewer["scroll_viewer::ScrollViewer"]
    Containers --> tab_control["tab_control::TabControl"]
    Containers --> expander["expander::Expander"]
    Containers --> dock["dock::DockingManager"]
    Containers --> tree["tree::Tree"]
    Containers --> screen["screen::Screen"]

    Controls["Controls (interactive)"] --> button["button::Button"]
    Controls --> text_box["text_box::TextBox"]
    Controls --> check_box["check_box::CheckBox"]
    Controls --> scroll_bar["scroll_bar::ScrollBar"]
    Controls --> list_view["list_view::ListView"]
    Controls --> dropdown_list["dropdown_list::DropdownList"]
    Controls --> numeric["numeric::NumericUpDown<T>"]
    Controls --> curve["curve::CurveEditor"]
    Controls --> inspector["inspector::Inspector"]

    Visual["Visual (display)"] --> text["text::Text"]
    Visual --> image["image::Image"]
    Visual --> vector_image["vector_image::VectorImage"]
    Visual --> progress_bar["progress_bar::ProgressBar"]
    Visual --> border["border::Border"]
    Visual --> decorator["decorator::Decorator"]
```

Sources: [fyrox-ui/src/lib.rs:91-157]()

## Layout System

Layout runs in two passes driven by `UserInterface`. When a widget's layout-affecting property changes, the widget emits a `LayoutEvent::MeasurementInvalidated` or `LayoutEvent::ArrangementInvalidated` via `layout_events_sender`, causing a re-layout on the next update.

**Two-pass layout flow**

```mermaid
graph LR
    Dirty["LayoutEvent received\n(MeasurementInvalidated\nor ArrangementInvalidated)"] --> Measure["Measurement pass:\nui.measure_node(handle, available_size)\n→ Control::measure_override()"]
    Measure --> DS["Widget::desired_size set"]
    DS --> Arrange["Arrangement pass:\nui.arrange_node(handle, final_rect)\n→ Control::arrange_override()"]
    Arrange --> FP["Widget::actual_local_position\nand actual_size set"]
    FP --> Draw["Draw pass:\nControl::draw(&mut DrawingContext)"]
```

Each `Control::measure_override` recursively calls `ui.measure_node(child, ...)` on its children and returns the desired size. `Control::arrange_override` recursively calls `ui.arrange_node(child, final_rect)` and returns the actual size used.

Specialized container widgets implement their own layout logic:

| Widget | Layout strategy |
|--------|----------------|
| `StackPanel` | Linear sequence along `Orientation` axis |
| `Grid` | Row/column grid with `SizeMode::Strict`, `Stretch`, or `Auto` |
| `Canvas` | Absolute positioning via `Widget::desired_local_position` |
| `WrapPanel` | Linear with wrapping to next row/column |
| `ScrollPanel` | Infinite layout with a viewport offset |

Sources: [fyrox-ui/src/lib.rs:611-618](), [fyrox-ui/src/control.rs:180-350](), [fyrox-ui/src/widget.rs:1166-1295]()

## Common Patterns

### Application Main Loop

```mermaid
graph TD
    Init["UserInterface::new(screen_size)"] --> Build["Build widgets via\nWidgetBuilder / SpecificBuilder\n.build(&mut ui.build_ctx())"]
    Build --> Loop["Per-frame loop"]
    Loop --> OsEvents["Feed OS events:\nui.process_os_event(&OsEvent)"]
    OsEvents --> Update["ui.update(dt, window_size, dt, ...)"]
    Update --> Draw["Renderer consumes\nui.draw() -> &DrawingContext"]
    Draw --> Poll["while let Some(msg) = ui.poll_message()"]
    Poll --> React["Match msg.data::<MyMessage>()\nSend new messages back to UI"]
    React --> Loop
```

Sources: [fyrox-ui/src/lib.rs:159-191]()

### Widget Composition

Complex widgets are assembled from simpler ones inside their builder's `.build()` method using `BuildContext`. The composed child handles are stored in the parent widget's fields.

**Composition example (Button internals)**

```mermaid
graph TD
    Button["Button (struct)"] --> decorator["decorator: Handle<Decorator>"]
    decorator --> Decorator["Decorator (UiNode)"]
    Decorator --> Border["Border (UiNode)"]
    Border --> content["content: Handle<UiNode>\n(Text or any child)"]
```

Sources: [fyrox-ui/src/button.rs](), [fyrox-ui/src/border.rs](), [fyrox-ui/src/decorator.rs]()

### Shared Widget Resources

Context menus and tooltips are attached as `Option<RcUiNodeHandle>` on `Widget`. `RcUiNodeHandle` uses `Arc<Mutex<...>>` internally so a single popup widget can be shared across many items. Dropping the last `RcUiNodeHandle` automatically deletes the widget.

Sources: [fyrox-ui/src/lib.rs:367-450](), [fyrox-ui/src/widget.rs:633-636]()

## Styling

Widgets are styled via `Brush` values on `Widget::background` and `Widget::foreground` (both `InheritableVariable<StyledProperty<Brush>>`). The `StyleResource` (a shared `Style` map) provides theme-level defaults that widgets inherit when no explicit brush is set. A widget-level `style: Option<StyleResource>` field can override the global style for individual subtrees.

The `WidgetMessage::Style(StyleResource)` message broadcasts a new style to a widget and its subtree.

For text rendering, `FormattedText` handles font rasterization, `WrapMode` (`NoWrap`, `Letter`, `Word`), horizontal/vertical alignment, shadow effects, and optional BBCode-markup-driven `RunSet` for rich inline styles.

Sources: [fyrox-ui/src/widget.rs:568-617](), [fyrox-ui/src/formatted_text.rs:259-308](), [fyrox-ui/src/widget.rs:447]()

## Drawing Pipeline

`DrawingContext` accumulates `Command` records during the draw pass. Each `Command` contains:

- `clip_bounds` — scissor rectangle (screen space)
- `brush` — fill color or gradient
- `texture` — `CommandTexture::None`, `Texture(TextureResource)`, or `Font { font, height, page_index }`
- `triangles` — index range into a shared triangle buffer
- `material` — `MaterialResource` (defaults to `widget.shader`)
- `transform` — `Matrix3<f32>` applied at draw time

The widget shader is defined in `fyrox-material/src/shader/standard/widget.shader` and runs in the `Forward` pass only (GBuffer and shadow passes are disabled).

Sources: [fyrox-ui/src/draw.rs:130-144](), [fyrox-ui/src/draw.rs:62-70](), [fyrox-material/src/shader/standard/widget.shader:1-20]()

## Widget Reference Summary

Detailed widget documentation is in page [4.2](). A condensed reference:

### Container Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `StackPanel` | `stack_panel` | Linear sequence, `Orientation::Vertical/Horizontal` |
| `Grid` | `grid` | Row/column layout, `SizeMode` per row/column |
| `Canvas` | `canvas` | Absolute positioning, infinite bounds |
| `WrapPanel` | `wrap_panel` | Linear with line-wrap overflow |
| `Window` | `window` | Draggable, resizable, closeable panel |
| `TabControl` | `tab_control` | Tabbed panel switcher |
| `ScrollViewer` | `scroll_viewer` | `ScrollPanel` + two `ScrollBar`s |
| `ScrollPanel` | `scroll_panel` | Offset-based viewport |
| `Popup` | `popup` | Locks input to content while open |
| `Expander` | `expander` | Accordion-style collapsible section |
| `DockingManager` | `dock` | Dockable `Window`s |
| `Tree` | `tree` | Hierarchical expandable list |
| `Screen` | `screen` | Always fills screen bounds |

Sources: [fyrox-ui/src/lib.rs:91-119]()

### Control Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `Button` | `button` | Emits `ButtonMessage::Click` |
| `TextBox` | `text_box` | Editable text, `TextCommitMode`, character filters |
| `CheckBox` | `check_box` | Three-state toggle |
| `ScrollBar` | `scroll_bar` | Value slider with `min`/`max`/`step` |
| `NumericUpDown<T>` | `numeric` | Generic numeric field, increment buttons, drag |
| `DropdownList` | `dropdown_list` | Selection list in a `Popup` |
| `ListView` | `list_view` | Scrollable item list, selection |
| `CurveEditor` | `curve` | Parametric curve editing |
| `Inspector` | `inspector` | Auto-generated property editor |
| `FileBrowser` | `file_browser` | File system tree view |
| `BitField<T>` | `bit` | Visual bit-toggle for integer types |

Sources: [fyrox-ui/src/lib.rs:140-157]()

### Visual Widgets

| Widget struct | Module | Key behaviour |
|--------------|--------|--------------|
| `Text` | `text` | `FormattedText`-backed label, BBCode support |
| `Image` | `image` | `TextureResource` display |
| `VectorImage` | `vector_image` | Primitive shape rendering |
| `ProgressBar` | `progress_bar` | Fill bar `0.0..=1.0` |
| `Border` | `border` | Configurable stroke border around one child |
| `Decorator` | `decorator` | State-based brush switching (normal/hover/pressed) |
| `NinePatch` | `nine_patch` | Nine-slice texture scaling |

Sources: [fyrox-ui/src/lib.rs:121-135]()

## Integration with Fyrox Engine

The UI system integrates with the broader Fyrox Engine architecture:

```mermaid
graph TD
    subgraph "Fyrox Engine Integration"
        Engine["Fyrox Engine"] --> FyroxUI["UI System"]
        Engine --> Scene["Scene System"]
        Engine --> Rendering["Rendering System"]
        
        FyroxUI --> UINodes["UI Nodes"]
        FyroxUI --> DrawCommands["Draw Commands"]
        
        DrawCommands --> Rendering
        
        GameLogic["Game Logic"] --> FyroxUI
        EditorTools["Editor Tools"] --> FyroxUI
    end
```

Sources: [fyrox-ui/src/lib.rs:204-206](), [fyrox-graph/src/lib.rs:471-506]()

The UI system serves as both an in-game UI solution for games built with Fyrox and as the foundation for the engine's own editor tools.

---

