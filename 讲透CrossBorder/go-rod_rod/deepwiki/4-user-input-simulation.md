<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 4 User Input Simulation · fetched 2026-11-17 -->

# User Input Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples_test.go](examples_test.go)
- [input.go](input.go)
- [page_eval.go](page_eval.go)
- [page_eval_test.go](page_eval_test.go)
- [utils.go](utils.go)

</details>



## Purpose and Scope

This document provides an overview of Rod's input simulation capabilities, which enable programmatic control of keyboard, mouse, and touch interactions with web pages. Input simulation is essential for browser automation, allowing scripts to interact with web applications as if a real user were controlling them.

Rod provides three distinct input simulation systems, each accessible through the `Page` object:
- **Keyboard** - For typing text, pressing keys, and simulating keyboard shortcuts
- **Mouse** - For moving the cursor, clicking, scrolling, and drag operations
- **Touch** - For simulating touch screen interactions on mobile devices

For detailed documentation on each input type, see:
- [Keyboard Input](#4.1) - Key presses, text input, and keyboard shortcuts
- [Mouse Input](#4.2) - Cursor movement, clicks, and scrolling
- [Touch Input](#4.3) - Touch points, gestures, and taps

For information about injecting text without simulating keystrokes, see [Page Object](#3.2).

## Architecture Overview

All input simulation objects are initialized as properties of the `Page` object and remain bound to that page's main frame throughout their lifecycle. Each input type maintains its own state and communicates with the browser through the Chrome DevTools Protocol (CDP).

**Diagram: Input Simulation Architecture**

```mermaid
graph TB
    subgraph "Page Object"
        Page["Page<br/>page.go"]
        Keyboard["Keyboard<br/>page.Keyboard"]
        Mouse["Mouse<br/>page.Mouse"]
        Touch["Touch<br/>page.Touch"]
    end
    
    subgraph "State Management"
        KBState["Pressed Keys Map<br/>map[input.Key]struct{}"]
        MouseState["Mouse Position<br/>proto.Point<br/>Buttons Pressed<br/>[]InputMouseButton"]
        TouchState["Stateless<br/>Points tracked by CDP"]
    end
    
    subgraph "CDP Protocol Layer"
        InputDispatch["proto.InputDispatch*"]
        KeyEvent["InputDispatchKeyEvent"]
        MouseEvent["InputDispatchMouseEvent"]
        TouchEvent["InputDispatchTouchEvent"]
        InsertText["InputInsertText"]
    end
    
    subgraph "Browser Process"
        CDPEndpoint["Chrome DevTools Protocol"]
        BrowserInput["Browser Input System"]
    end
    
    Page --> Keyboard
    Page --> Mouse
    Page --> Touch
    
    Keyboard --> KBState
    Mouse --> MouseState
    Touch --> TouchState
    
    Keyboard --> KeyEvent
    Keyboard --> InsertText
    Mouse --> MouseEvent
    Touch --> TouchEvent
    
    KeyEvent --> InputDispatch
    MouseEvent --> InputDispatch
    TouchEvent --> InputDispatch
    InsertText --> InputDispatch
    
    InputDispatch --> CDPEndpoint
    CDPEndpoint --> BrowserInput
    
    style Page fill:#e1f5ff
    style Keyboard fill:#ffe1e1
    style Mouse fill:#e1ffe1
    style Touch fill:#fff5e1
```

Sources: [input.go:1-458](), [examples_test.go:24-63]()

### Initialization

Each input controller is initialized when a `Page` object is created. The initialization establishes the necessary state tracking structures:

| Input Type | Initialization Method | State Initialized |
|------------|----------------------|-------------------|
| Keyboard | `newKeyboard()` | Empty pressed keys map |
| Mouse | `newMouse()` | Position (0,0), empty buttons array, random trace ID |
| Touch | `newTouch()` | No state (stateless) |

Sources: [input.go:23-26](), [input.go:207-210](), [input.go:398-401]()

## Input Processing Flow

All input operations follow a consistent pattern: state validation, CDP command construction, execution, and state update. The flow includes integration with browser features like slow motion and tracing.

**Diagram: Input Action Processing Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Input as "Input Controller<br/>(Keyboard/Mouse/Touch)"
    participant State as "State Manager"
    participant Browser as "Browser"
    participant CDP as "CDP Client"
    participant Chrome as "Chrome Browser"
    
    User->>Input: Call input method<br/>(e.g., Press, Click, Tap)
    Input->>State: Lock state
    Input->>Input: Validate operation
    Input->>Browser: trySlowMotion()
    Browser-->>Input: Wait if enabled
    Input->>Input: Build CDP command
    Note over Input: Include modifiers<br/>from Keyboard state
    Input->>CDP: Call CDP method<br/>(proto.InputDispatch*)
    CDP->>Chrome: Send JSON-RPC
    Chrome-->>CDP: Response
    CDP-->>Input: Result
    Input->>State: Update state<br/>(position, pressed keys, etc)
    Input->>State: Unlock state
    Input->>Input: tryTrace() if enabled
    Input-->>User: Return error or nil
```

Sources: [input.go:45-86](), [input.go:220-251](), [input.go:404-457]()

### Modifier Keys and State Synchronization

The keyboard maintains a map of currently pressed modifier keys (Ctrl, Alt, Shift, Meta) which is consulted by all input types when dispatching events. This ensures that keyboard modifiers correctly affect mouse and touch events.

**Example Flow: Mouse Click with Ctrl Held**

```mermaid
graph LR
    A["User Code<br/>Keyboard.Press(Ctrl)"] --> B["Keyboard State<br/>pressed[Ctrl] = true"]
    B --> C["User Code<br/>Mouse.Click(Left, 1)"]
    C --> D["Mouse.Click reads<br/>Keyboard.getModifiers()"]
    D --> E["CDP Command<br/>Modifiers: Ctrl bit set"]
    E --> F["Browser receives<br/>Ctrl+Click event"]
    
    style B fill:#ffe1e1
    style D fill:#ffe1e1
```

Sources: [input.go:28-40](), [input.go:381-390](), [input.go:228-238]()

## State Management

### Keyboard State

The keyboard tracks which keys are currently pressed to prevent double-press errors and correctly calculate modifier bits. The `pressed` map is consulted on every keyboard operation.

**Key State Transitions:**

| Operation | State Change | CDP Event Type |
|-----------|--------------|----------------|
| `Press(key)` | Add key to `pressed` map | `KeyDown` |
| `Release(key)` | Remove key from `pressed` map | `KeyUp` |
| `Type(key)` | Press then immediately release | `KeyDown` + `KeyUp` |

Sources: [input.go:45-86]()

### Mouse State

The mouse tracks its current position and which buttons are pressed. Position is stored as a `proto.Point` and updated only after successful CDP calls to maintain consistency.

**Mouse State Fields:**

```
pos: proto.Point         // Current cursor position (x, y)
buttons: []proto.InputMouseButton  // Currently pressed buttons in press order
id: string              // Random ID for trace visualization
```

Sources: [input.go:194-205](), [input.go:213-217]()

### Touch State

Touch events are stateless in Rod's implementation. Each touch point is identified by its `proto.InputTouchPoint.ID` field, and the browser maintains the association between IDs and touch state across Start/Move/End events.

Sources: [input.go:392-443]()

## Integration with Browser Features

### Slow Motion

When `Browser.SlowMotion()` is enabled, each input action pauses before execution. This is implemented through `trySlowMotion()` calls at the beginning of input operations.

Sources: [input.go:47](), [input.go:226](), [input.go:294](), [input.go:382](), [input.go:447]()

### Visual Tracing

Input operations can be traced for debugging. The mouse controller includes special logic to render a visual cursor on the page when tracing is enabled.

Sources: [input.go:46](), [input.go:59](), [input.go:186](), [input.go:243-248](), [input.go:293](), [input.go:446]()

## Common Usage Patterns

### Basic Keyboard Input

The most common pattern is to use `Type()` for individual keys or `InsertText()` for longer text:

```
// Type individual keys
page.Keyboard.Type(input.Enter)

// Insert text (like paste)
page.InsertText("Hello, World!")
```

Sources: [input.go:73-86](), [input.go:185-191](), [examples_test.go:35-38]()

### Keyboard Shortcuts

For complex key combinations, use `KeyActions` to build sequences:

```
// Ctrl+Enter
page.KeyActions().Press(input.ControlLeft).Type(input.Enter).Do()
```

Sources: [input.go:105-182](), [examples_test.go:295]()

### Mouse Movement and Clicking

Mouse operations typically involve moving to a position then clicking:

```
// Move to position
mouse.MoveTo(proto.Point{X: 100, Y: 200})

// Click left button
mouse.Click(proto.InputMouseButtonLeft, 1)

// Scroll
mouse.Scroll(0, -100, 3)  // Scroll up 100 pixels in 3 steps
```

Sources: [input.go:220-322](), [input.go:381-390]()

### Touch Gestures

Touch interactions use explicit Start/Move/End sequences:

```
// Simple tap
touch.Tap(100, 200)

// Custom gesture
touch.Start(&proto.InputTouchPoint{X: 100, Y: 100, ID: 1})
touch.Move(&proto.InputTouchPoint{X: 100, Y: 200, ID: 1})
touch.End()
```

Sources: [input.go:404-457]()

## Input Types Comparison

| Feature | Keyboard | Mouse | Touch |
|---------|----------|-------|-------|
| State Tracking | Pressed keys map | Position + buttons | None (CDP managed) |
| Main Frame Only | Yes | Yes | Yes |
| Modifier Support | Provides to others | Consumes from Keyboard | Consumes from Keyboard |
| Click Count | N/A | Supported | N/A |
| Multi-point | N/A | Single cursor | Multiple touch points |
| CDP Domain | Input | Input | Input |

Sources: [input.go:1-458]()

## Relationship to Element Input

While this page covers low-level input simulation through the `Page` object, most user code interacts with elements through higher-level methods like `Element.Input()`, `Element.Click()`, and `Element.Tap()`. These methods internally use the same input controllers but add element-specific logic like scrolling into view and waiting for interactability.

For element-level input operations, see [Element Object](#3.3).

Sources: [examples_test.go:38](), [examples_test.go:97](), [examples_test.go:294-295]()

## See Also

- [Keyboard Input](#4.1) - Detailed documentation on keyboard simulation
- [Mouse Input](#4.2) - Detailed documentation on mouse simulation  
- [Touch Input](#4.3) - Detailed documentation on touch simulation
- [Page Object](#3.2) - Page-level operations including `InsertText`
- [Element Object](#3.3) - Element-specific input methods
- [CDP Communication](#8) - Understanding the underlying protocol layer

---

