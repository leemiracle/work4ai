<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page macOS Backend · fetched 2026-11-12 -->

# macOS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_glfw.cpp
- backends/imgui_impl_glfw.h
- backends/imgui_impl_osx.h
- backends/imgui_impl_osx.mm
- backends/imgui_impl_sdl2.cpp
- backends/imgui_impl_sdl3.cpp
- backends/imgui_impl_win32.cpp
- examples/example_apple_metal/main.mm
- examples/example_apple_opengl2/main.mm

</details>



## Purpose and Scope

The macOS backend ([backends/imgui_impl_osx.mm]()) provides platform integration for Dear ImGui on macOS using native Cocoa APIs. This backend handles OS-level concerns including window event processing, keyboard and mouse input, gamepad support via the GameController framework, cursor management, clipboard operations, and IME (Input Method Editor) for international text input.

This backend must be paired with a renderer backend (OpenGL2/3, Vulkan, Metal, etc.). For renderer integration, see [Renderer Backends](#3.3). For other platform backends like GLFW or SDL on macOS, see [GLFW Backend](#3.2.1) and [SDL Backends](#3.2.2). The GLFW and SDL backends are more actively maintained and recommended for portable applications.

**Note:** This backend requires linking with the GameController framework (`-framework GameController`).

Sources: [backends/imgui_impl_osx.mm:1-20]()

## Backend Architecture

### Component Structure

The macOS backend is implemented as an Objective-C++ module with three primary components:

```mermaid
graph TB
    subgraph "macOS Backend Components"
        Data["ImGui_ImplOSX_Data<br/>Backend state storage"]
        Responder["KeyEventResponder<br/>NSView + NSTextInputClient<br/>Text input handling"]
        Observer["ImGuiObserver<br/>NSObject<br/>Focus event handling"]
    end
    
    subgraph "macOS Frameworks"
        Cocoa["Cocoa.framework<br/>NSWindow, NSView, NSCursor"]
        Carbon["Carbon.framework<br/>Keyboard codes (kVK_*)"]
        GC["GameController.framework<br/>GCController support"]
    end
    
    subgraph "ImGui Core"
        IO["ImGuiIO<br/>Input events"]
        PlatformIO["ImGuiPlatformIO<br/>Platform handlers"]
        Context["ImGuiContext"]
    end
    
    Data --> IO
    Data --> PlatformIO
    Responder --> IO
    Observer --> IO
    
    Data -.uses.-> Cocoa
    Responder -.uses.-> Cocoa
    Data -.uses.-> Carbon
    Data -.uses.-> GC
    
    style Data fill:#f9f9f9
    style Responder fill:#f9f9f9
    style Observer fill:#f9f9f9
```

**ImGui_ImplOSX_Data Structure:**
- `CFTimeInterval Time` - Frame timing
- `NSCursor* MouseCursors[ImGuiMouseCursor_COUNT]` - System cursor cache
- `bool MouseCursorHidden` - Cursor visibility state
- `ImGuiObserver* Observer` - Application focus observer
- `KeyEventResponder* KeyEventResponder` - Text input responder
- `NSTextInputContext* InputContext` - IME context
- `id Monitor` - Keyboard event monitor
- `NSWindow* Window` - Associated window reference

Sources: [backends/imgui_impl_osx.mm:84-96](), [backends/imgui_impl_osx.mm:25-28]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Backend as imgui_impl_osx
    participant CoreImGui as ImGui Core
    participant Cocoa as Cocoa APIs
    
    App->>Backend: ImGui_ImplOSX_Init(view)
    Backend->>CoreImGui: GetIO()
    Backend->>Backend: Create ImGui_ImplOSX_Data
    Backend->>Backend: Set io.BackendPlatformName
    Backend->>Backend: Set backend flags
    Note over Backend: ImGuiBackendFlags_HasMouseCursors<br/>ImGuiBackendFlags_HasSetMousePos
    
    Backend->>Backend: Create KeyEventResponder
    Backend->>Cocoa: Create NSTextInputContext
    Backend->>Backend: Create ImGuiObserver
    Backend->>Cocoa: Register NSNotificationCenter observers
    Note over Backend: NSApplicationDidBecomeActiveNotification<br/>NSApplicationDidResignActiveNotification
    
    Backend->>Cocoa: addLocalMonitorForEventsMatchingMask
    Note over Backend: Monitor NSEventMaskKeyUp for CMD+Tab handling
    
    Backend->>Backend: Initialize mouse cursors
    Backend->>Cocoa: Create NSCursor instances
    Note over Backend: Arrow, IBeam, Crosshair, Hand,<br/>Resize cursors, NotAllowed, etc.
    
    Backend->>CoreImGui: Set platform handlers
    Note over Backend: Platform_SetClipboardTextFn<br/>Platform_GetClipboardTextFn<br/>Platform_SetImeDataFn
    
    Backend->>Backend: Add tracking area to view
    Backend-->>App: Return success
```

Sources: [backends/imgui_impl_osx.mm:456-589](), [backends/imgui_impl_osx.mm:398-420]()

## Initialization and Lifecycle

### Initialization Functions

The backend provides initialization functions for different renderer types:

| Function | Renderer Type | Description |
|----------|--------------|-------------|
| `ImGui_ImplOSX_Init(NSView*)` | Any | Generic initialization for all renderers |
| `ImGui_ImplOSX_InitForOpenGL(NSView*)` | OpenGL | Calls generic Init |
| `ImGui_ImplOSX_InitForMetal(NSView*)` | Metal | Calls generic Init |

All initialization paths converge to the main `ImGui_ImplOSX_Init()` function which:

1. Creates `ImGui_ImplOSX_Data` backend state
2. Sets `io.BackendPlatformName = "imgui_impl_osx"`
3. Enables `ImGuiBackendFlags_HasMouseCursors` and `ImGuiBackendFlags_HasSetMousePos`
4. Creates `KeyEventResponder` NSView subclass for text input
5. Creates `ImGuiObserver` for focus notifications
6. Registers keyboard event monitor for Command+Tab handling
7. Initializes mouse cursor cache
8. Sets platform handler callbacks
9. Adds tracking area to the provided view

Sources: [backends/imgui_impl_osx.mm:456-489](), [backends/imgui_impl_osx.mm:591-612]()

### Shutdown Sequence

```mermaid
graph LR
    Shutdown["ImGui_ImplOSX_Shutdown()"] --> RemoveObserver["Remove notification observer"]
    RemoveObserver --> RemoveMonitor["Remove event monitor"]
    RemoveMonitor --> DestroyResponder["Release KeyEventResponder"]
    DestroyResponder --> DestroyCursors["Release mouse cursors"]
    DestroyCursors --> ClearPlatformIO["Call platform_io.ClearPlatformHandlers()"]
    ClearPlatformIO --> DeleteData["Delete ImGui_ImplOSX_Data"]
    DeleteData --> ClearIO["Clear io.BackendUserData"]
```

Sources: [backends/imgui_impl_osx.mm:614-645]()

### Frame Loop Integration

Each frame requires calling `ImGui_ImplOSX_NewFrame()`:

```mermaid
sequenceDiagram
    participant App
    participant Backend as imgui_impl_osx
    participant CoreImGui as ImGui Core
    
    App->>Backend: ImGui_ImplOSX_NewFrame()
    Backend->>Backend: Update delta time
    Note over Backend: Use GetMachAbsoluteTimeInSeconds()
    Backend->>Backend: Update display size
    Backend->>CoreImGui: io.DisplaySize = view.bounds.size
    Backend->>CoreImGui: io.DisplayFramebufferScale
    Backend->>Backend: Update gamepad state
    Note over Backend: Poll GCController.controllers
    Backend->>CoreImGui: io.AddKeyEvent() for buttons
    Backend->>CoreImGui: io.AddKeyAnalogEvent() for analog
    Backend->>Backend: Update mouse cursor
    Backend->>Backend: Set NSCursor based on ImGui::GetMouseCursor()
    Backend-->>App: Ready for ImGui::NewFrame()
```

Sources: [backends/imgui_impl_osx.mm:647-714]()

## Event Handling System

### Event Processing Architecture

The backend handles macOS events through `ImGui_ImplOSX_HandleEvent()`, which should be called from the application's NSView event handlers:

```mermaid
graph TB
    NSView["NSView Event Handlers"] --> HandleEvent["ImGui_ImplOSX_HandleEvent()"]
    
    HandleEvent --> CheckWindow["Check event.window == view.window"]
    CheckWindow -->|Different window| ReturnFalse["Return false"]
    CheckWindow -->|Same window| ParseType["Parse NSEventType"]
    
    ParseType --> MouseEvent["Mouse Events"]
    ParseType --> ScrollEvent["Scroll Events"]
    ParseType --> KeyEvent["Key Events"]
    ParseType --> FlagsChanged["Flags Changed"]
    
    MouseEvent --> AddMouseEvent["io.AddMouseSourceEvent()<br/>io.AddMouseButtonEvent()"]
    ScrollEvent --> AddScrollEvent["io.AddMouseWheelEvent()"]
    KeyEvent --> TranslateKey["ImGui_ImplOSX_KeyCodeToImGuiKey()"]
    TranslateKey --> AddKeyEvent["io.AddKeyEvent()"]
    FlagsChanged --> UpdateMods["Update modifier keys<br/>ImGuiMod_Ctrl/Shift/Alt/Super"]
    
    AddMouseEvent --> ReturnTrue["Return true (handled)"]
    AddScrollEvent --> ReturnTrue
    AddKeyEvent --> ReturnTrue
    UpdateMods --> ReturnTrue
```

### Event Type Mapping

| NSEventType | ImGui Action | Key Function |
|------------|-------------|--------------|
| `NSEventTypeMouseMoved` | `io.AddMousePosEvent()` | Mouse position tracking |
| `NSEventTypeLeftMouseDown` | `io.AddMouseButtonEvent(0, true)` | Left button press |
| `NSEventTypeRightMouseDown` | `io.AddMouseButtonEvent(1, true)` | Right button press |
| `NSEventTypeOtherMouseDown` | `io.AddMouseButtonEvent(2, true)` | Middle button press |
| `NSEventTypeScrollWheel` | `io.AddMouseWheelEvent()` | Scroll wheel |
| `NSEventTypeKeyDown` | `io.AddKeyEvent(key, true)` | Key press |
| `NSEventTypeKeyUp` | `io.AddKeyEvent(key, false)` | Key release |
| `NSEventTypeFlagsChanged` | Update modifier key states | Modifier tracking |

Sources: [backends/imgui_impl_osx.mm:716-838](), [backends/imgui_impl_osx.mm:247-251]()

## Keyboard Input System

### Key Code Translation

The backend translates Carbon framework keyboard codes (`kVK_*`) to `ImGuiKey` values:

```mermaid
graph LR
    subgraph "macOS Key Events"
        NSEvent["NSEvent<br/>keyCode property"]
    end
    
    NSEvent --> Translator["ImGui_ImplOSX_KeyCodeToImGuiKey()"]
    
    Translator --> Letters["kVK_ANSI_A-Z<br/>→ ImGuiKey_A-Z"]
    Translator --> Numbers["kVK_ANSI_0-9<br/>→ ImGuiKey_0-9"]
    Translator --> FunctionKeys["kVK_F1-F20<br/>→ ImGuiKey_F1-F20"]
    Translator --> Modifiers["kVK_Control/Shift/Option/Command<br/>→ ImGuiKey_LeftCtrl/Shift/Alt/Super"]
    Translator --> Special["kVK_ANSI_* symbols<br/>→ ImGuiKey_Apostrophe/Comma/etc"]
    Translator --> Keypad["kVK_ANSI_Keypad*<br/>→ ImGuiKey_Keypad0-9/etc"]
    
    Letters --> ImGuiKey["ImGuiKey enum"]
    Numbers --> ImGuiKey
    FunctionKeys --> ImGuiKey
    Modifiers --> ImGuiKey
    Special --> ImGuiKey
    Keypad --> ImGuiKey
```

**Key mapping examples:**
- `kVK_ANSI_A` (0) → `ImGuiKey_A`
- `kVK_ANSI_Equal` (24) → `ImGuiKey_Equal`
- `kVK_Control` (59) → `ImGuiKey_LeftCtrl`
- `kVK_ANSI_Keypad0` (82) → `ImGuiKey_Keypad0`
- `kVK_F1` (122) → `ImGuiKey_F1`

Sources: [backends/imgui_impl_osx.mm:272-393]()

### Text Input and IME Support

The `KeyEventResponder` class implements `NSTextInputClient` protocol for advanced text input:

```mermaid
sequenceDiagram
    participant macOS as macOS Input Manager
    participant Responder as KeyEventResponder
    participant ImGui as ImGui Core
    
    macOS->>Responder: keyDown:(NSEvent*)
    Responder->>Responder: ImGui_ImplOSX_HandleEvent()
    Responder->>Responder: interpretKeyEvents:
    Note over Responder,macOS: Invokes macOS text input manager
    
    macOS->>Responder: insertText:replacementRange:
    Responder->>ImGui: io.AddInputCharactersUTF8()
    
    macOS->>Responder: firstRectForCharacterRange:
    Responder-->>macOS: Return _imeRect (composition window position)
    
    Note over Responder: Other NSTextInputClient methods:<br/>hasMarkedText, markedRange,<br/>setMarkedText, etc.
```

**IME Position Update Flow:**
1. Application calls `ImGui_ImplOSX_NewFrame()`
2. Core ImGui updates `io.PlatformImeData`
3. Platform callback `ImGui_ImplOSX_PlatformSetImeData()` invoked
4. `KeyEventResponder` updates `_imeRect` position
5. macOS displays composition window at correct location

Sources: [backends/imgui_impl_osx.mm:128-244](), [backends/imgui_impl_osx.mm:422-454]()

## Mouse Input System

### Mouse Button and Position Tracking

```mermaid
graph TB
    NSMouseEvent["NSEvent (Mouse)"] --> CheckSource["Check tablet point type"]
    
    CheckSource --> Pen["NSPointingDeviceTypePen<br/>→ ImGuiMouseSource_Pen"]
    CheckSource --> Eraser["NSPointingDeviceTypeEraser<br/>→ ImGuiMouseSource_Pen"]
    CheckSource --> Mouse["Default<br/>→ ImGuiMouseSource_Mouse"]
    
    Pen --> AddSource["io.AddMouseSourceEvent()"]
    Eraser --> AddSource
    Mouse --> AddSource
    
    AddSource --> GetPosition["Get event.locationInWindow"]
    GetPosition --> ConvertCoords["Convert to view coordinates"]
    ConvertCoords --> FlipY["Flip Y coordinate<br/>(macOS origin is bottom-left)"]
    FlipY --> SendPos["io.AddMousePosEvent()"]
    
    NSMouseEvent --> GetButton["Determine button<br/>0=Left, 1=Right, 2=Middle"]
    GetButton --> SendButton["io.AddMouseButtonEvent()"]
```

**Mouse Position Conversion:**
```objective-c
NSPoint point_in_window = event.locationInWindow;
NSPoint point_in_view = [view convertPoint:point_in_window fromView:nil];
float pos_x = point_in_view.x;
float pos_y = view.bounds.size.height - point_in_view.y; // Flip Y
```

Sources: [backends/imgui_impl_osx.mm:716-838](), specifically mouse event handling sections

### Scroll Wheel Handling

The backend handles both precise (trackpad) and non-precise (mouse wheel) scroll events:

| Event Property | Handling |
|---------------|----------|
| `hasPreciseScrollingDeltas == YES` | Use `scrollingDeltaX/Y` directly |
| `hasPreciseScrollingDeltas == NO` | Use `scrollingDeltaX/Y * 0.1` (scale down) |

This ensures smooth scrolling with trackpads and appropriate speed with mouse wheels.

Sources: [backends/imgui_impl_osx.mm:804-825]()

## Gamepad Support

### GameController Framework Integration

The backend uses Apple's GameController framework to support game controllers:

```mermaid
graph TB
    NewFrame["ImGui_ImplOSX_NewFrame()"] --> CheckControllers["GCController.controllers"]
    
    CheckControllers -->|Empty| NoGamepad["Clear ImGuiBackendFlags_HasGamepad"]
    CheckControllers -->|Has controllers| GetFirst["Get first controller"]
    
    GetFirst --> CheckExtended["Check extendedGamepad"]
    CheckExtended -->|nil| NoGamepad
    CheckExtended -->|Valid| SetFlag["Set ImGuiBackendFlags_HasGamepad"]
    
    SetFlag --> MapButtons["Map button inputs"]
    SetFlag --> MapThumbs["Map thumbstick inputs"]
    
    MapButtons --> DPad["dpad → ImGuiKey_GamepadDpad*"]
    MapButtons --> FaceButtons["buttonA/B/X/Y → ImGuiKey_GamepadFace*"]
    MapButtons --> Shoulders["shoulderL/R → ImGuiKey_GamepadL1/R1"]
    MapButtons --> Menu["buttonMenu/Options → ImGuiKey_GamepadStart/Back"]
    
    MapThumbs --> LeftStick["leftThumbstick → ImGuiKey_GamepadLStick*"]
    MapThumbs --> RightStick["rightThumbstick → ImGuiKey_GamepadRStick*"]
    MapThumbs --> Triggers["leftTrigger/rightTrigger → ImGuiKey_GamepadL2/R2"]
```

**Button Mapping Table:**

| GCController Button | ImGuiKey |
|---------------------|----------|
| `dpad.up` | `ImGuiKey_GamepadDpadUp` |
| `dpad.down` | `ImGuiKey_GamepadDpadDown` |
| `dpad.left` | `ImGuiKey_GamepadDpadLeft` |
| `dpad.right` | `ImGuiKey_GamepadDpadRight` |
| `buttonA` | `ImGuiKey_GamepadFaceDown` |
| `buttonB` | `ImGuiKey_GamepadFaceRight` |
| `buttonX` | `ImGuiKey_GamepadFaceLeft` |
| `buttonY` | `ImGuiKey_GamepadFaceUp` |
| `leftShoulder` | `ImGuiKey_GamepadL1` |
| `rightShoulder` | `ImGuiKey_GamepadR1` |
| `leftTrigger` | `ImGuiKey_GamepadL2` |
| `rightTrigger` | `ImGuiKey_GamepadR2` |
| `leftThumbstickButton` | `ImGuiKey_GamepadL3` |
| `rightThumbstickButton` | `ImGuiKey_GamepadR3` |
| `buttonMenu` | `ImGuiKey_GamepadStart` |
| `buttonOptions` | `ImGuiKey_GamepadBack` |

**Analog Input Processing:**
- Thumbstick values are split into 4 directional keys (Up/Down/Left/Right)
- Values are passed through `io.AddKeyAnalogEvent()` for analog precision
- Triggers provide analog values from 0.0 to 1.0

Sources: [backends/imgui_impl_osx.mm:176-245]() (UpdateGamepads function)

## Cursor Management

### System Cursor Types

The backend maintains a cache of `NSCursor` objects for each `ImGuiMouseCursor` type:

```mermaid
graph LR
    ImGuiCursor["ImGuiMouseCursor enum"] --> CreateCursors["Create NSCursor cache"]
    
    CreateCursors --> Standard["Standard cursors"]
    CreateCursors --> Private["Private/undocumented cursors"]
    
    Standard --> Arrow["Arrow → arrowCursor"]
    Standard --> Text["TextInput → IBeamCursor"]
    Standard --> Hand["Hand → pointingHandCursor"]
    Standard --> NotAllowed["NotAllowed → operationNotAllowedCursor"]
    Standard --> Wait["Wait → busyButClickableCursor"]
    Standard --> Progress["Progress → busyButClickableCursor"]
    
    Private --> ResizeNS["ResizeNS → _windowResizeNorthSouthCursor"]
    Private --> ResizeEW["ResizeEW → _windowResizeEastWestCursor"]
    Private --> ResizeNESW["ResizeNESW → _windowResizeNorthEastSouthWestCursor"]
    Private --> ResizeNWSE["ResizeNWSE → _windowResizeNorthWestSouthEastCursor"]
```

**Cursor Update Flow:**
1. `ImGui_ImplOSX_NewFrame()` calls `ImGui::GetMouseCursor()`
2. If cursor changed, update via `ImGui_ImplOSX_UpdateMouseCursor()`
3. Check `io.ConfigFlags & ImGuiConfigFlags_NoMouseCursorChange`
4. If `ImGuiMouseCursor_None` or `io.MouseDrawCursor`, hide cursor
5. Otherwise, set appropriate `NSCursor` from cache

**Private Cursor APIs:**
The backend uses undocumented NSCursor methods for resize cursors:
```objective-c
+ (id)_windowResizeNorthWestSouthEastCursor;
+ (id)_windowResizeNorthEastSouthWestCursor;
+ (id)_windowResizeNorthSouthCursor;
+ (id)busyButClickableCursor; // Used for Wait and Progress
+ (id)_windowResizeEastWestCursor;
```

These are declared via Objective-C categories at [backends/imgui_impl_osx.mm:108-114]().

Sources: [backends/imgui_impl_osx.mm:108-114](), [backends/imgui_impl_osx.mm:491-532](), [backends/imgui_impl_osx.mm:647-714]()

## Integration Pattern

### Typical Usage Example

```mermaid
sequenceDiagram
    participant App as Application
    participant OSXBackend as imgui_impl_osx
    participant Renderer as Renderer Backend
    participant ImGui as ImGui Core
    
    Note over App: Application Start
    App->>ImGui: ImGui::CreateContext()
    App->>OSXBackend: ImGui_ImplOSX_Init(view)
    App->>Renderer: ImGui_ImplXXX_Init(...)
    
    Note over App: Main Loop
    loop Every Frame
        App->>App: Process NSEvents
        Note over App: Call ImGui_ImplOSX_HandleEvent()<br/>for each event
        App->>OSXBackend: ImGui_ImplOSX_NewFrame()
        App->>Renderer: ImGui_ImplXXX_NewFrame()
        App->>ImGui: ImGui::NewFrame()
        
        App->>App: Build UI
        Note over App: ImGui::Button(), Text(), etc.
        
        App->>ImGui: ImGui::Render()
        App->>Renderer: ImGui_ImplXXX_RenderDrawData()
    end
    
    Note over App: Shutdown
    App->>Renderer: ImGui_ImplXXX_Shutdown()
    App->>OSXBackend: ImGui_ImplOSX_Shutdown()
    App->>ImGui: ImGui::DestroyContext()
```

### NSView Integration Requirements

The application must:

1. **Create NSView subclass** that forwards events to `ImGui_ImplOSX_HandleEvent()`
2. **Add tracking area** to receive mouse enter/leave events
3. **Make KeyEventResponder first responder** for text input
4. **Call NewFrame** before ImGui::NewFrame()
5. **Handle window lifecycle** properly

**Minimal NSView event forwarding:**
```objective-c
- (void)mouseDown:(NSEvent *)event {
    ImGui_ImplOSX_HandleEvent(event, self);
}

- (void)keyDown:(NSEvent *)event {
    ImGui_ImplOSX_HandleEvent(event, self);
}

// Similar for other event types...
```

Sources: [backends/imgui_impl_osx.mm:1-20]() (usage comments)

## Platform-Specific Features

### Focus Event Handling

The `ImGuiObserver` monitors application activation:

| Notification | ImGui Action |
|--------------|--------------|
| `NSApplicationDidBecomeActiveNotification` | `io.AddFocusEvent(true)` |
| `NSApplicationDidResignActiveNotification` | `io.AddFocusEvent(false)` |

This ensures ImGui properly handles focus-sensitive behavior like clearing input states when the application loses focus.

Sources: [backends/imgui_impl_osx.mm:246-268]()

### Command+Tab Workaround

macOS doesn't always send key-up events for keys held during Command+Tab. The backend installs a local event monitor:

```mermaid
graph LR
    Monitor["NSEvent local monitor"] --> KeyUp["NSEventTypeKeyUp"]
    KeyUp --> CheckKey["Check if key is pressed in ImGui"]
    CheckKey -->|Still pressed| SendKeyUp["io.AddKeyEvent(key, false)"]
    CheckKey -->|Already released| Ignore["Ignore"]
```

This prevents keys from getting "stuck" in the pressed state after Command+Tab.

Sources: [backends/imgui_impl_osx.mm:563-578]()

### Display Scale Handling

The backend reports display scale via `io.DisplayFramebufferScale`:
- On Retina displays: `2.0` (or higher)
- On standard displays: `1.0`

This is queried from `NSWindow.backingScaleFactor` or `NSScreen.backingScaleFactor`.

Sources: [backends/imgui_impl_osx.mm:670-678]()

## Known Limitations

Based on the changelog and implementation:

1.  **Not Well Tested**: The macOS backend is explicitly noted as "not well tested" - GLFW or SDL backends are preferred for portable applications [backends/imgui_impl_osx.mm:3]().
2.  **Private API Usage**: Relies on undocumented NSCursor methods for some resize cursors [backends/imgui_impl_osx.mm:108-114]().
3.  **Single Window**: The `ImGui_ImplOSX_HandleEvent()` function explicitly filters events to only process those for the window containing the initialized view, which implies a single-window focus for event handling [backends/imgui_impl_osx.mm:34]().
4.  **Gamepad Framework**: Requires macOS 10.11+ for full gamepad features, with degraded support on older versions (see `APPLE_HAS_*` macros at [backends/imgui_impl_osx.mm:76-78]()).

Sources: [backends/imgui_impl_osx.mm:1-4](), [backends/imgui_impl_osx.mm:30-74]()

---

