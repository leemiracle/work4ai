<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 2 UI Framework · fetched 2026-11-12 -->

# UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



The Aseprite UI Framework is a custom widget toolkit built specifically for pixel art editing workflows. It provides the foundation for all user interface elements, handling event processing, rendering, widget management, and visual styling. The framework is implemented entirely in the `src/ui/` directory and forms the base layer upon which application-specific UI components are built.

The UI Framework consists of several interconnected subsystems documented in detail on the following pages:
- **Event Loop and Message System** ([2.1](#2.1)): Message generation, dispatch, and the event processing cycle
- **Widget Hierarchy and Lifecycle** ([2.2](#2.2)): Widget parent-child relationships, focus, and garbage collection  
- **Rendering System** ([2.3](#2.3)): Graphics context, dirty rectangles, and display flipping
- **Theming and Styling** ([2.4](#2.4)): Theme XML, Style composition, and widget appearance
- **Keyboard Shortcuts and Input** ([2.5](#2.5)): Keyboard shortcut system and input handling

## Core Architecture

The UI Framework is centered around three fundamental concepts: the `Manager` (event coordinator), `Widget` hierarchy (UI component tree), and message-based event processing.

### Core Components Diagram

```mermaid
graph TB
    subgraph "ui::Manager"
        Manager["ui::Manager<br/>(kManagerWidget)"]
        EventLoop["Event Loop<br/>run(), generateMessages()"]
        Dispatch["Message Dispatch<br/>dispatchMessages(), pumpQueue()"]
        FocusMgr["Focus/Mouse/Capture<br/>setFocus(), setMouse(), setCapture()"]
    end
    
    subgraph "Widget Hierarchy"
        Widget["ui::Widget<br/>(base class)"]
        Window["ui::Window<br/>(kWindowWidget)"]
        Button["ui::Button<br/>(kButtonWidget)"]
        Entry["ui::Entry<br/>(kEntryWidget)"]
        View["ui::View<br/>(kViewWidget)"]
        OtherWidgets["Menu, CheckBox, Label, Box..."]
    end
    
    subgraph "Display & Rendering"
        Display["ui::Display"]
        NativeWindow["os::Window<br/>(native window)"]
        Graphics["ui::Graphics"]
        Surface["os::Surface<br/>(back buffer)"]
    end
    
    subgraph "Message System"
        Message["ui::Message<br/>(base class)"]
        MouseMessage["ui::MouseMessage"]
        KeyMessage["ui::KeyMessage"]
        PaintMessage["ui::PaintMessage"]
        TimerMessage["ui::TimerMessage"]
    end
    
    Manager -->|"contains"| Display
    Manager -->|"sends to"| Message
    Message -->|"delivered to"| Widget
    Widget -->|"parent-child"| Widget
    Widget -->|"subclass"| Window
    Widget -->|"subclass"| Button
    Widget -->|"subclass"| Entry
    Widget -->|"subclass"| View
    Widget -->|"subclass"| OtherWidgets
    Window -->|"can own"| Display
    Display -->|"wraps"| NativeWindow
    Widget -->|"draws via"| Graphics
    Graphics -->|"renders to"| Surface
    Message -->|"subclass"| MouseMessage
    Message -->|"subclass"| KeyMessage
    Message -->|"subclass"| PaintMessage
    Message -->|"subclass"| TimerMessage
```

Sources: [src/ui/manager.h:34-241](), [src/ui/widget.h:49-488](), [src/ui/window.h:24-149](), [src/ui/message.h:31-334](), [src/ui/display.h]()

### ui::Manager - The Event Coordinator

The `ui::Manager` class is the root of the widget hierarchy and coordinates all UI operations. It inherits from `Widget` and serves multiple critical roles:

**Key Responsibilities:**
- **Event Loop**: Runs the main UI loop via `run()` and `MessageLoop`
- **Message Generation**: Converts OS events to UI messages via `generateMessagesFromOSEvents()`
- **Message Dispatch**: Distributes messages to widgets via `dispatchMessages()` and `pumpQueue()`
- **Input State**: Tracks `focus_widget`, `mouse_widget`, and `capture_widget` globals
- **Display Management**: Owns the primary `Display` and coordinates multiple displays
- **Garbage Collection**: Defers widget deletion via `addToGarbage()` and `collectGarbage()`

The Manager implements a three-phase event cycle:
1. **Event Collection**: Poll OS events and generate messages (`generateMessages()`)
2. **Message Dispatch**: Deliver messages to target widgets (`dispatchMessages()`)
3. **Rendering**: Flush dirty regions and flip displays (`flushRedraw()`, `flipAllDisplays()`)

Sources: [src/ui/manager.h:34-241](), [src/ui/manager.cpp:192-289](), [src/ui/manager.cpp:300-376](), [src/ui/manager.cpp:853-882]()

### ui::Widget - The Base UI Component

`ui::Widget` is the abstract base class for all UI elements. Every visible component inherits from Widget and participates in the parent-child hierarchy.

**Core Widget Properties:**
- `m_type`: Widget type identifier (e.g., `kButtonWidget`, `kWindowWidget`)
- `m_flags`: State flags from [src/ui/base.h]() (HIDDEN, SELECTED, DISABLED, HAS_FOCUS, etc.)
- `m_bounds`: Position and size in parent coordinates
- `m_parent`: Parent widget pointer
- `m_children`: List of child widgets
- `m_theme`: Theme for visual styling
- `m_updateRegion`: Dirty region for repainting

**Key Widget Methods:**
- `addChild()` / `removeChild()`: Manage child widgets
- `setBounds()`: Set position/size, triggers `onResize()`
- `invalidate()`: Mark widget as needing repaint
- `onProcessMessage()`: Virtual method for handling messages
- `onPaint()`: Virtual method for rendering

Widgets are managed through reference counting and the Manager's garbage collection system to prevent use-after-free issues.

Sources: [src/ui/widget.h:49-488](), [src/ui/widget.cpp:69-118](), [src/ui/base.h:14-54]()

### ui::Window - Top-Level Containers

`ui::Window` represents top-level UI containers that can either share the main display or own their own native window.

**Window Types:**
- `DesktopWindow`: The main application window
- `WithTitleBar`: Modal dialogs with title bar and close button  
- `WithoutTitleBar`: Borderless popup windows

**Key Features:**
- Can own a `Display` (wrapping an `os::Window`) or share the Manager's display
- Supports moving, resizing (via `m_isMoveable`, `m_isSizeable`)
- Hit testing for window chrome (title bar, resize borders)
- Foreground/background window management

When `get_multiple_displays()` is true, windows can create their own native OS windows for multi-window workflows.

Sources: [src/ui/window.h:24-149](), [src/ui/window.cpp:108-186](), [src/ui/system.cpp:192-200]()

### ui::Display - Screen Surface Wrapper

`ui::Display` wraps an `os::Window` native window and manages the rendering surface:

**Responsibilities:**
- Wraps `os::Window` for native window management
- Tracks the contained widget (usually a `Window`)
- Manages display scaling and GPU acceleration
- Accumulates invalid regions for efficient repainting
- Flips the back buffer to the screen

Each Display maintains a reference to its native window and can be queried from the native window via `os::Window::userData<Display>()`.

Sources: [src/ui/manager.cpp:292-298](), [src/ui/manager.cpp:327-346]()

## Message-Based Event Processing

The UI Framework uses a message-based architecture where all events (mouse, keyboard, paint, etc.) are represented as `Message` objects that flow through the system.

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant OS as os::EventQueue
    participant Manager as ui::Manager
    participant Queue as msg_queue
    participant Widget as ui::Widget
    
    Note over OS,Widget: Phase 1: Event Collection
    OS->>Manager: os::Event (MouseMove, KeyDown, etc.)
    Manager->>Manager: generateMessagesFromOSEvents()
    Manager->>Queue: enqueueMessage(new MouseMessage)
    
    Note over OS,Widget: Phase 2: Message Dispatch
    Manager->>Manager: dispatchMessages()
    Manager->>Manager: pumpQueue()
    Manager->>Queue: Iterate messages
    Queue->>Widget: sendMessage(msg)
    Widget->>Widget: onProcessMessage(msg)
    Widget->>Widget: invalidate() if needed
    
    Note over OS,Widget: Phase 3: Rendering
    Manager->>Manager: flushRedraw()
    Manager->>Widget: Generate PaintMessages
    Widget->>Widget: onPaint(Graphics*)
    Manager->>Manager: flipAllDisplays()
```

Sources: [src/ui/manager.cpp:348-376](), [src/ui/manager.cpp:411-619](), [src/ui/manager.cpp:853-882]()

### Message Types

The message system includes several specialized message classes in [src/ui/message.h]():

| Message Type | Class | Purpose |
|--------------|-------|---------|
| `kMouseDownMessage` | `MouseMessage` | Mouse button pressed |
| `kMouseUpMessage` | `MouseMessage` | Mouse button released |
| `kMouseMoveMessage` | `MouseMessage` | Mouse cursor moved |
| `kMouseWheelMessage` | `MouseMessage` | Mouse wheel scrolled |
| `kKeyDownMessage` | `KeyMessage` | Key pressed |
| `kKeyUpMessage` | `KeyMessage` | Key released |
| `kPaintMessage` | `PaintMessage` | Widget needs repainting |
| `kTimerMessage` | `TimerMessage` | Timer elapsed |
| `kFocusEnterMessage` | `FocusMessage` | Widget gained focus |
| `kFocusLeaveMessage` | `FocusMessage` | Widget lost focus |

Messages can propagate through the widget hierarchy via `setPropagateToChildren()` and `setPropagateToParent()` flags.

Sources: [src/ui/message.h:15-334](), [src/ui/message_type.h:15-66]()

## Widget State and Input Management

The Manager maintains three global widget pointers that control input routing:

### Input State Diagram

```mermaid
stateDiagram-v2
    [*] --> NoFocus: Application starts
    NoFocus --> WidgetFocused: setFocus(widget)
    WidgetFocused --> NoFocus: freeFocus()
    WidgetFocused --> OtherFocus: setFocus(other)
    
    state WidgetFocused {
        [*] --> FocusStop: Widget has FOCUS_STOP
        FocusStop --> [*]: HAS_FOCUS enabled
    }
    
    note right of WidgetFocused
        focus_widget global
        Receives keyboard events
    end note
    
    [*] --> NoMouse: Mouse outside window
    NoMouse --> MouseOver: Mouse enters widget
    MouseOver --> NoMouse: Mouse leaves widget
    MouseOver --> Captured: captureMouse()
    Captured --> MouseOver: releaseMouse()
    
    state Captured {
        [*] --> CaptureLocked: HAS_CAPTURE flag set
        CaptureLocked --> [*]: capture_widget receives all mouse events
    }
```

**focus_widget**: The widget receiving keyboard input. Set via `Manager::setFocus()`. Widgets must have the `FOCUS_STOP` flag to receive focus. When focus changes, `kFocusLeaveMessage` and `kFocusEnterMessage` are sent with the `HAS_FOCUS` flag updated accordingly.

**mouse_widget**: The widget under the mouse cursor. Automatically updated as the mouse moves via `Manager::updateMouseWidgets()`. The widget receives `kMouseEnterMessage` and `kMouseLeaveMessage` with the `HAS_MOUSE` flag.

**capture_widget**: The widget that has captured mouse input. Set via `Manager::setCapture()`. While captured, all mouse events go to this widget regardless of cursor position. Common for drag operations and button clicks.

Sources: [src/ui/manager.cpp:942-1169](), [src/ui/base.h:15-38]()

## Common Widget Types

The UI Framework provides many built-in widget types for common UI patterns:

### Built-In Widget Classes

| Widget Class | Type Constant | Purpose |
|--------------|---------------|---------|
| `ui::Manager` | `kManagerWidget` | Root widget, event coordinator |
| `ui::Window` | `kWindowWidget` | Top-level container with optional title bar |
| `ui::Button` | `kButtonWidget` | Clickable button |
| `ui::CheckBox` | `kCheckWidget` | Toggle checkbox |
| `ui::RadioButton` | `kRadioWidget` | Mutually exclusive radio button |
| `ui::Entry` | `kEntryWidget` | Text input field |
| `ui::Label` | `kLabelWidget` | Static text display |
| `ui::Box` | `kBoxWidget` | Layout container (horizontal/vertical) |
| `ui::View` | `kViewWidget` | Scrollable viewport |
| `ui::Menu` | `kMenuWidget` | Menu container |
| `ui::MenuItem` | `kMenuItemWidget` | Individual menu item |
| `ui::Separator` | `kSeparatorWidget` | Visual separator line |

Widget types are defined in [src/ui/widget_type.h]() and used for type identification and theme lookup.

Sources: [src/ui/button.h:26-88](), [src/ui/menu.h:27-173](), [src/ui/window.h:24-149]()

## Layout System

The layout system in Aseprite handles the positioning and sizing of widgets within their parent containers. Key concepts:

- Each widget has bounds (position and size)
- Widgets can contain child widgets
- Layout is typically managed by the parent widget
- Several layout mechanisms are available (Box, Grid, etc.)

Widgets provide methods for layout management:
- setBounds/getBounds: Set/get the widget position and size
- setMinSize/setMaxSize: Set size constraints
- clientBounds: Get the area available for child widgets
- layout(): Recalculate layout for a widget and its children

Sources: [src/ui/widget.cpp:774-824](). [src/ui/widget.cpp:719-764]().

## Common UI Components

### Entry

The Entry widget provides text input functionality:
- Text editing with cursor navigation
- Selection support
- Copy/paste support
- Customizable appearance

Sources: [src/ui/entry.cpp:46-82](). [src/ui/entry.cpp:256-498]().

### Tabs

The Tabs widget manages multiple tab views:
- Support for adding/removing tabs
- Tab selection
- Drag-and-drop tab reordering
- Customizable tab appearance

Sources: [src/app/ui/tabs.cpp:48-243](). [src/app/ui/tabs.cpp:458-535]().

### MainWindow

The MainWindow is the primary application window that hosts all major UI components:
- Menubar, toolbars, and status bar
- Workspace for document views
- Timeline and other specialized panels

The MainWindow coordinates the overall layout of the application interface.

Sources: [src/app/ui/main_window.cpp:85-168](). [src/app/ui/main_window.cpp:106-168]().

## Graphics and Rendering

The UI system uses the Graphics class for rendering UI elements. Key features:

- Drawing primitives (lines, rectangles, text)
- Image rendering
- Clipping
- Coordinate transformation
- Double buffering for smooth rendering

The render pipeline:
1. Manager identifies dirty regions
2. PaintMessages are generated for widgets in dirty regions
3. Widgets receive onPaint events and render using Graphics
4. Double-buffered rendering prevents flickering
5. The display is flipped to show the updated UI

```mermaid
sequenceDiagram
    participant Manager
    participant Widget
    participant Graphics
    participant Surface as OS::Surface
    participant Display
    
    Manager->>Manager: flushRedraw()
    Manager->>Widget: sendPaintMessages()
    Widget->>Widget: onPaint(PaintEvent)
    Widget->>Graphics: drawRect/Text/etc.
    Graphics->>Surface: renderPrimitives
    Manager->>Manager: flipAllDisplays()
    Manager->>Display: flipDisplay()
    Display->>Surface: flip()
```

Sources: [src/ui/graphics.cpp:42-86](). [src/ui/graphics.cpp:125-245](). [src/ui/manager.cpp:853-882]().

## Multi-Display Support

Aseprite's UI system supports multiple displays, allowing windows to be detached into separate OS windows:

- Windows can have their own Display or share the main display
- Each Display wraps an os::Window for native window management
- Manager coordinates multiple displays and handles event routing

Sources: [src/ui/manager.cpp:190-210](). [src/ui/system.cpp:73-118]().

## Scaling and HiDPI Support

The UI system includes comprehensive support for scaling to accommodate high-DPI displays:

- UI scaling factor (guiscale) for interface elements
- Screen scaling for native window content
- Dynamic scaling adjustment
- Automatic scaling of graphics and text

Sources: [src/ui/manager.cpp:327-345](). [src/ui/scale.h](). [src/app/ui/skin/skin_theme.cpp:435-520]().

## Conclusion

The UI System in Aseprite provides a flexible, themable widget toolkit designed specifically for the needs of a pixel art editor. It follows established UI design patterns while incorporating specialized features for graphics editing. The hierarchical widget system, coupled with the message-based event handling and theme customization, creates a foundation for building complex interfaces that remain maintainable and extensible.

Sources: [src/ui/manager.cpp](). [src/ui/widget.cpp](). [src/ui/theme.cpp](). [src/app/ui/skin/skin_theme.cpp]().

---

