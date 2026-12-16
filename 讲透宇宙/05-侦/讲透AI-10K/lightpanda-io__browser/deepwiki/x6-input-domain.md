<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · extra page Input Domain · fetched 2026-11-19 -->

# Input Domain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/actions.zig](src/browser/actions.zig)
- [src/browser/frame/user_input.zig](src/browser/frame/user_input.zig)
- [src/browser/webapi/WebDriver.zig](src/browser/webapi/WebDriver.zig)
- [src/browser/webapi/element/text_entry.zig](src/browser/webapi/element/text_entry.zig)
- [src/server/bidi/input.zig](src/server/bidi/input.zig)
- [src/server/cdp/domains/input.zig](src/server/cdp/domains/input.zig)

</details>



The Input domain provides keyboard, mouse, touch, and wheel event simulation via Chrome DevTools Protocol (CDP) commands, integrated with the browser's shared user input engine. It synthesizes user input events into the browser execution context, enabling automated interaction for headless browsing, testing, and AI agents.

The domain implementation spans from receiving CDP commands ([src/server/cdp/domains/input.zig]()), to mapping them onto the underlying user input simulation in the browser frame ([src/browser/frame/user_input.zig]()) and utility actions ([src/browser/actions.zig]()), leveraging the web API event system ([src/browser/webapi/event/]()) for event objects.

---

## Overview

The Input domain processes incoming CDP commands representing user input events and triggers corresponding synthetic events in the page's DOM. It supports keyboard, mouse, touch, and wheel event commands, forwarding these into the focused frame or page target as appropriate.

The domain uses a modular layered design:
- **CDP command parsing and routing** in the `input` domain implementation ([src/server/cdp/domains/input.zig]()).
- **User input simulation and event dispatch** within the browser's frame and page abstractions ([src/browser/frame/user_input.zig]()).
- **High-level input actions** like clicks, fills, and key presses in the action interface ([src/browser/actions.zig]()).
- **Event creation and propagation** by Web API event classes (KeyboardEvent, MouseEvent, PointerEvent, TouchEvent, WheelEvent) in the webapi event modules ([src/browser/webapi/event/]()).

Input events are dispatched as trusted events with appropriate bubbling and composed flags. The system maintains state such as hover targets and focus to deliver accurate event sequences.

Sources: [src/server/cdp/domains/input.zig:1-174](), [src/browser/frame/user_input.zig:1-1763](), [src/browser/actions.zig:1-186](), [src/browser/webapi/event/KeyboardEvent.zig:1-231]()

---

## Message Processing Flow

The entry function `processMessage(cmd: *CDP.Command)` is the main router of incoming Input domain commands. It converts the `cmd.input.action` string into an enum and dispatches to the matching handler function:

- `dispatchKeyEvent`
- `dispatchMouseEvent`
- `dispatchTouchEvent`
- `insertText`

Each handler processes the command parameters and triggers synthetic input events through the user_input engine, sending the CDP result early to maintain asynchronous protocol behavior.

```mermaid
flowchart TD
    CDPClient["CDP Client\nInput.* commands"]
    InputDomain["input.processMessage(cmd)"]
    DispatchKey["dispatchKeyEvent(cmd)"]
    DispatchMouse["dispatchMouseEvent(cmd)"]
    DispatchTouch["dispatchTouchEvent(cmd)"]
    InsertText["insertText(cmd)"]
    SendResult["cmd.sendResult(null, {})"]

    CDPClient --> InputDomain
    InputDomain -->|dispatchKeyEvent| DispatchKey
    InputDomain -->|dispatchMouseEvent| DispatchMouse
    InputDomain -->|dispatchTouchEvent| DispatchTouch
    InputDomain -->|insertText| InsertText

    DispatchKey --> SendResult
    DispatchMouse --> SendResult
    InsertText --> SendResult
    DispatchTouch --> SendResult
```

Sources: [src/server/cdp/domains/input.zig:22-174]()

---

## dispatchKeyEvent Command

The `dispatchKeyEvent` command synthesizes keyboard events into the focused frame as specified by CDP parameters.

### Parameter Parsing and Fields

`dispatchKeyEvent` expects these key parameters:

| Field      | Description                                       | Notes                        |
|------------|-------------------------------------------------|------------------------------|
| `type`     | One of `keyDown`, `keyUp`, `rawKeyDown`, `char` | Defines event semantic       |
| `key`      | Key value (e.g. "a", "Enter")                    | Used as KeyboardEvent.key   |
| `code`     | Physical key code string (optional)              | Keyboard code (e.g. "KeyA") |
| `modifiers`| 4-bit bitmask of alt(1), ctrl(2), meta(4), shift(8) | Translated to event modifiers |
| `text`     | Textual character input for insertion (optional) | Only used with keyDown & char|

The modifiers bitmask is decoded by `cdpModifiers()` into booleans indicating which modifiers are active.

### Event Construction and Dispatch

- A trusted `KeyboardEvent` is created using `KeyboardEvent.initTrusted()` with the mapped event type (`keydown` for `keyDown`, `keyup` for `keyUp`, `keypress` for `char`).
- The event is dispatched to the focused frame using the user input engine with `triggerKeyDown` or `triggerKeyUp`, including synthetic text insertion when applicable.
- Suppression logic is implemented to skip inserting duplicate characters from some sources.
- The `char` event triggers direct character typing on the focused element with `typeChar`.

```mermaid
flowchart LR
    cmd_params["Input.dispatchKeyEvent params"]
    parse["Parse and validate params"]
    send_result["cmd.sendResult(null, {})"]
    create_event["KeyboardEvent.initTrusted"]
    is_keydown{"params.type == keyDown or rawKeyDown?"}
    is_keyup{"params.type == keyUp?"}
    is_char{"params.type == char?"}
    trigger_keydown["triggerKeyDown(frame, event, text)"]
    trigger_keyup["triggerKeyUp(frame, event)"]
    type_char["typeChar(frame, element, event, text)"]

    cmd_params --> parse --> send_result
    send_result --> is_keydown
    is_keydown -- yes --> create_event --> trigger_keydown
    is_keydown -- no --> is_keyup
    is_keyup -- yes --> create_event --> trigger_keyup
    is_keyup -- no --> is_char
    is_char -- yes --> create_event --> type_char
```

Sources: [src/server/cdp/domains/input.zig:43-103](), [src/browser/frame/user_input.zig:1000-1100](), [src/browser/webapi/event/KeyboardEvent.zig:30-190]()

---

## dispatchMouseEvent Command

The `dispatchMouseEvent` command synthesizes mouse input such as mouse pressed, released, moved, and wheel events.

### Parameter Handling

The parsed parameters include:
- `x`, `y`: Mouse coordinates.
- `type`: One of `mousePressed`, `mouseReleased`, `mouseMoved`, `mouseWheel`.
- `button`: Mouse button, mapped to DOM MouseEvent.button.
- `clickCount`, `deltaX`, `deltaY`: Additional event details.

### Mouse Button Mapping

The incoming CDP mouse buttons map to DOM MouseEvent button indices:
- `.none` and `.left` → 0 (main button)
- `.middle` → 1 (auxiliary)
- `.right` → 2 (secondary)
- `.back` → 3 (fourth)
- `.forward` → 4 (fifth)

### Event Dispatch

- For `mousePressed` and `mouseReleased`, respective press/release triggers are forwarded to the user input engine functions `triggerMousePress` and `triggerMouseRelease`.
- For `mouseMoved` and `mouseWheel`, movement and scrolling handlers `triggerMouseMove` and `triggerMouseWheel` are called.
- These dispatch events update hover state and deliver pointer, mouse, and wheel events to the DOM.

```mermaid
flowchart LR
    cmd_params["Input.dispatchMouseEvent params"]
    parse["Parse and validate params"]
    send_result["cmd.sendResult(null, {})"]
    map_button["Map CDP button to DOM button"]
    event_type{"params.type?"}
    mouse_press["triggerMousePress(frame, x, y, button, clickCount)"]
    mouse_release["triggerMouseRelease(frame, x, y, button, clickCount)"]
    mouse_move["triggerMouseMove(frame, x, y)"]
    mouse_wheel["triggerMouseWheel(frame, x, y, deltaX, deltaY)"]

    cmd_params --> parse --> send_result
    send_result --> map_button --> event_type
    event_type -- mousePressed --> mouse_press
    event_type -- mouseReleased --> mouse_release
    event_type -- mouseMoved --> mouse_move
    event_type -- mouseWheel --> mouse_wheel
```

Sources: [src/server/cdp/domains/input.zig:106-157](), [src/browser/frame/user_input.zig:500-620]()

---

## dispatchTouchEvent Command

The `dispatchTouchEvent` command processes touch input events, supporting a single contact point as per implementation limitations.

### Parameters and Behavior

- Accepts a list of touch points (currently single-point only).
- Event types include `touchStart`, `touchMove`, `touchEnd`, and `touchCancel`.
- Modifiers like Ctrl, Shift, Alt, Meta are supported.
- Touch points create `Touch` objects and are wrapped into a `TouchEvent` instance.
- Events are delivered to the main frame triggering compatibility mouse hovering cascades.

The touch handling is more limited compared to mouse and keyboard and focuses on accurate synthesis of pointer and mouse compatibility events.

Sources: [src/server/cdp/domains/input.zig:158-339](), [src/browser/frame/user_input.zig:800-1000]()

---

## insertText Command

The `insertText` command inserts literal text at the current focus in the page.

### Execution Outline

- Extracts `text` parameter from CDP message.
- Finds the currently focused frame and calls the user input engine's `insertText`.
- This bypasses lower-level keyboard event simulation and types directly, allowing script-controlled text insertion.
- The command result is sent after insertion.

This is particularly useful for inputting text that may not map cleanly to keyboard events or for complex scripted input.

Sources: [src/server/cdp/domains/input.zig:110-121]()

---

## User Input Engine (src/browser/frame/user_input.zig)

This module is the core of user input simulation within frames. It handles:

- Mouse event sequences: press, release, move, hover updates.
- Keyboard event sequences: keyDown, keyUp, char insertion.
- Touch event synthesis with pointer and mouse compatibility.
- Wheel event dispatch.
- Focus and active element management.
- Updating page-wide input state like current hover target and modifiers.

### Key Concepts

- **HoverContext** tracks pointer hover coordinates, button states, and modifiers.
- Functions like `triggerKeyDown`, `triggerMousePress`, `triggerMouseMove`, and `typeChar` produce correct event chains with trusted `KeyboardEvent`, `MouseEvent`, and `PointerEvent` instances.
- The engine updates the input hover target to fire appropriate `mouseenter`, `mouseleave`, `mouseout`, and `mouseover` event boundaries.
- It also supports dispatching text input events, managing complex input state according to HTML and DOM specifications.

### Event Dispatch Flow Example (Mouse Press)

```mermaid
flowchart TD
    triggerMousePress["triggerMousePress(frame, x, y, button, clickCount)"]
    updateHover["updateHoverTarget(frame, new_element)"]
    dispatchPointerPress["dispatchPointerBoundary(..., 'pointerdown', ...)"]
    dispatchMousePress["dispatchMouseBoundary(..., 'mousedown', ...)"]
    applyActivation["Frame.user_input.triggerClick(frame, element)"]

    triggerMousePress --> updateHover --> dispatchPointerPress --> dispatchMousePress --> applyActivation
```

Sources: [src/browser/frame/user_input.zig:1-1763]()

---

## High-Level Actions (src/browser/actions.zig)

This module exposes convenient UI interaction primitives built on top of the user input engine:

- `click(node, frame)` — performs a full trusted click sequence on an element.
- `hover(node, frame)` — moves mouse hover to an element.
- `press(node, key, frame)` — simulates pressing and releasing a keyboard key.
- `fill(node, text, frame)` — fills form controls by focusing and inserting text.
- `setChecked(node, checked, frame)` — checks/unchecks checkboxes or radios with clicks.
- `selectOption(node, value, frame)` — selects `<option>`s in `<select>` elements.

These are used by higher-level protocol handlers like WebDriver to simulate user input in automation.

Sources: [src/browser/actions.zig:1-186]()

---

## Web API Event Classes

Synthetic input events use standard web API event classes:

| Event Type       | File                                    | Role                                       |
|------------------|-----------------------------------------|--------------------------------------------|
| KeyboardEvent    | [src/browser/webapi/event/KeyboardEvent.zig]() | Implements keyboard event with key and modifier info |
| MouseEvent       | [src/browser/webapi/event/MouseEvent.zig]()    | Implements mouse event with coordinates and button |
| PointerEvent     | [src/browser/webapi/event/PointerEvent.zig]()  | Extends mouse event with pointer-specific data |
| TouchEvent       | [src/browser/webapi/event/TouchEvent.zig]()    | Implements touch event with touch points    |
| WheelEvent       | [src/browser/webapi/event/WheelEvent.zig]()    | Implements wheel (scroll) event              |

### Event Inheritance Hierarchy

```mermaid
classDiagram
    class Event {
        +_type_string
        +_bubbles
        +_cancelable
    }
    class UIEvent {
        +_detail
        +_view (Window)
    }
    class MouseEvent {
        +_clientX
        +_clientY
        +_button
    }
    class PointerEvent {
        +_pointerId
        +_pointerType
        +_pressure
    }
    class KeyboardEvent {
        +_key
        +_code
        +_ctrlKey
        +_altKey
        +_shiftKey
        +_metaKey
    }

    Event <|-- UIEvent
    UIEvent <|-- MouseEvent
    UIEvent <|-- KeyboardEvent
    MouseEvent <|-- PointerEvent
```

Sources: [src/browser/webapi/event/Event.zig:1-120](), [src/browser/webapi/event/UIEvent.zig:20-50](), [src/browser/webapi/event/MouseEvent.zig:30-120](), [src/browser/webapi/event/PointerEvent.zig:25-90](), [src/browser/webapi/event/KeyboardEvent.zig:20-190]()

---

# Diagrams Bridging Natural Language to Code Entities

### 1. CDP Input Commands Routing to User Input Engine

```mermaid
flowchart TD
    Client["CDP Client sends Input.* commands"]
    processMessage["input.processMessage(cmd) [src/server/cdp/domains/input.zig:26-40]"]
    dispatchKeyEvent["dispatchKeyEvent(cmd) [src/server/cdp/domains/input.zig:43-103]"]
    dispatchMouseEvent["dispatchMouseEvent(cmd) [src/server/cdp/domains/input.zig:106-157]"]
    dispatchTouchEvent["dispatchTouchEvent(cmd) [src/server/cdp/domains/input.zig:160-339]"]
    insertTextCmd["insertText(cmd) [src/server/cdp/domains/input.zig:110-121]"]
    
    user_input["user_input module\n(frame/user_input.zig)"]
    actions["actions.zig\nHigh-level actions like click, press, fill"]
    
    Client --> processMessage
    processMessage --> dispatchKeyEvent --> user_input
    processMessage --> dispatchMouseEvent --> user_input
    processMessage --> dispatchTouchEvent --> user_input
    processMessage --> insertTextCmd --> user_input

    user_input --> actions
```

### 2. User Input Engine Event Dispatch Flow

```mermaid
flowchart LR
    user_input["user_input (frame/user_input.zig)"]
    KeyboardEvent["KeyboardEvent.initTrusted (webapi/event/KeyboardEvent.zig)"]
    MouseEvent["MouseEvent.initTrusted (webapi/event/MouseEvent.zig)"]
    PointerEvent["PointerEvent.initTrusted (webapi/event/PointerEvent.zig)"]
    TouchEvent["TouchEvent.initTrusted (webapi/event/TouchEvent.zig)"]
    EventManager["frame._event_manager.dispatch (event dispatch to DOM)"]
    
    user_input --> KeyboardEvent --> EventManager
    user_input --> MouseEvent --> EventManager
    user_input --> PointerEvent --> EventManager
    user_input --> TouchEvent --> EventManager
```

---

# Summary

The Input domain in Lightpanda is a comprehensive input simulation subsystem allowing external automation clients via CDP to inject synthetic keyboard, mouse, touch, and wheel input events into the browser. The multi-layered architecture parses CDP messages, converts them into rich Web API event objects, and dispatches them to the DOM, maintaining accurate user interaction semantics such as focus, hover, and event bubbling. High-level action functions provide convenient abstractions for common input tasks like clicking and filling form fields.

This design enables automated scripts, testing frameworks, and AI agents to interact with web pages programmatically with fidelity to real user interactions.

---

Sources:

- [src/server/cdp/domains/input.zig:1-174]()
- [src/browser/frame/user_input.zig:1-1763]()
- [src/browser/actions.zig:1-186]()
- [src/browser/webapi/event/KeyboardEvent.zig:1-231]()
- [src/browser/webapi/event/MouseEvent.zig:30-120]()
- [src/browser/webapi/event/PointerEvent.zig:25-90]()
- [src/browser/webapi/event/TouchEvent.zig:40-160]()
- [src/browser/webapi/event/WheelEvent.zig:30-90]()

---

