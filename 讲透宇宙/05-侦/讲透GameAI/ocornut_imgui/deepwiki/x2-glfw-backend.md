<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page GLFW Backend · fetched 2026-11-12 -->

# GLFW Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_glfw.cpp
- backends/imgui_impl_glfw.h
- backends/imgui_impl_osx.mm
- backends/imgui_impl_sdl2.cpp
- backends/imgui_impl_sdl3.cpp
- backends/imgui_impl_win32.cpp

</details>



## Purpose and Scope

The GLFW Backend (`imgui_impl_glfw.cpp/h`) is a platform backend that integrates Dear ImGui with GLFW (Graphics Library Framework), a cross-platform library for handling windows, input events, and OpenGL/Vulkan context creation. This backend handles OS-level concerns such as window management, keyboard/mouse/gamepad input, and clipboard operations.

The GLFW backend must be paired with a renderer backend (e.g., OpenGL, Vulkan, Metal, WebGPU) to form a complete integration. For information about renderer backends, see [Renderer Backends](#3.3). For example applications using GLFW, see [GLFW Examples](#5.2).

**Requirements:** GLFW 3.0+ (GLFW 3.3+/3.4+ recommended for full feature support)

Sources: [backends/imgui_impl_glfw.cpp:1-5](), [backends/imgui_impl_glfw.h:1-5]()

## Implemented Features

| Feature | Status | Notes |
|---------|--------|-------|
| Clipboard support | ✓ | Full support |
| Mouse support | ✓ | Can discriminate Mouse/TouchScreen/Pen (Windows only) |
| Keyboard support | ✓ | Using `io.AddKeyEvent()` API with `ImGuiKey` values |
| Gamepad support | ✓ | Enable with `io.ConfigFlags \|= ImGuiConfigFlags_NavEnableGamepad` |
| Mouse cursor shape/visibility | ✓ | Requires GLFW 3.1+; resizing cursors require GLFW 3.4+ |
| Multiple ImGui contexts | ✓ | Supported |
| Touch event discrimination | ⚠ | Only accurate on Windows. GLFW doesn't provide a way to identify touch inputs from mouse inputs, we cannot call `io.AddMouseSourceEvent()` to identify the source. We provide a Windows-specific workaround. |
| Wait/Progress cursors | ✗ | Missing `ImGuiMouseCursor_Wait` and `ImGuiMouseCursor_Progress` cursors. |

Sources: [backends/imgui_impl_glfw.cpp:6-15](), [backends/imgui_impl_glfw.h:6-15]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Dear ImGui Core"
        ImGuiCtx["ImGuiContext"]
        ImGuiIO["ImGuiIO"]
        DrawData["ImDrawData"]
    end
    
    subgraph "GLFW Backend (Platform)"
        InitFuncs["Init Functions<br/>ImGui_ImplGlfw_InitForXXX()"]
        NewFrame["ImGui_ImplGlfw_NewFrame()"]
        BackendData["ImGui_ImplGlfw_Data"]
        CallbackFuncs["Callback Functions<br/>MouseButtonCallback<br/>KeyCallback<br/>ScrollCallback<br/>etc."]
        InputTranslation["Input Translation<br/>KeyToImGuiKey()<br/>UpdateKeyModifiers()"]
    end
    
    subgraph "GLFW Library"
        GLFWWindow["GLFWwindow*"]
        GLFWCallbacks["GLFW Callbacks<br/>glfwSetMouseButtonCallback<br/>glfwSetKeyCallback<br/>etc."]
        GLFWInput["GLFW Input APIs<br/>glfwGetKey()<br/>glfwGetMouseButton()<br/>glfwGetGamepadState()"]
    end
    
    subgraph "Renderer Backend"
        RendererInit["ImGui_ImplXXX_Init()"]
        RendererRender["ImGui_ImplXXX_RenderDrawData()"]
    end
    
    App --> ImGuiCtx
    App --> InitFuncs
    App --> RendererInit
    
    InitFuncs --> BackendData
    InitFuncs --> ImGuiIO
    InitFuncs --> GLFWCallbacks
    
    NewFrame --> ImGuiIO
    NewFrame --> GLFWInput
    NewFrame --> BackendData
    
    GLFWCallbacks --> CallbackFuncs
    CallbackFuncs --> InputTranslation
    InputTranslation --> ImGuiIO
    
    DrawData --> RendererRender
    
    GLFWWindow --> GLFWCallbacks
    GLFWWindow --> GLFWInput
```

**GLFW Backend in the ImGui Integration Pattern**

The GLFW backend sits between GLFW (the windowing/input library) and Dear ImGui core. It translates GLFW-specific input events and window state into ImGui's platform-agnostic input API (`io.AddKeyEvent()`, `io.AddMouseButtonEvent()`, etc.). The backend does not handle rendering; that responsibility belongs to a separate renderer backend.

Sources: [backends/imgui_impl_glfw.cpp:100-102](), [backends/imgui_impl_glfw.h:25-37]()

## Backend Data Structure

```mermaid
classDiagram
    class ImGui_ImplGlfw_Data {
        +ImGuiContext* Context
        +GLFWwindow* Window
        +GlfwClientApi ClientApi
        +double Time
        +GLFWwindow* MouseWindow
        +GLFWcursor* MouseCursors[ImGuiMouseCursor_COUNT]
        +GLFWcursor* LastMouseCursor
        +ImVec2 LastValidMousePos
        +bool IsWayland
        +bool InstalledCallbacks
        +bool CallbacksChainForAllWindows
        +char BackendPlatformName[32]
        +GLFWwindowfocusfun PrevUserCallbackWindowFocus
        +GLFWcursorposfun PrevUserCallbackCursorPos
        +GLFWcursorenterfun PrevUserCallbackCursorEnter
        +GLFWmousebuttonfun PrevUserCallbackMousebutton
        +GLFWscrollfun PrevUserCallbackScroll
        +GLFWkeyfun PrevUserCallbackKey
        +GLFWcharfun PrevUserCallbackChar
        +GLFWmonitorfun PrevUserCallbackMonitor
        +WNDPROC PrevWndProc
    }
    
    class ImGui_ImplGlfw_WindowToContext {
        +GLFWwindow* Window
        +ImGuiContext* Context
    }
    
    ImGui_ImplGlfw_Data --> ImGui_ImplGlfw_WindowToContext : uses for multi-context
```

**Backend State Management**

The `ImGui_ImplGlfw_Data` structure maintains all backend-specific state. It is stored in `io.BackendPlatformUserData` and retrieved via `ImGui_ImplGlfw_GetBackendData()`. This design allows multiple Dear ImGui contexts to coexist (though this is not well-tested).

For multi-context support, the backend maintains a `g_ContextMap` vector that maps `GLFWwindow*` to `ImGuiContext*`, since GLFW provides only a single user pointer per window.

Sources: [backends/imgui_impl_glfw.cpp:199-233](), [backends/imgui_impl_glfw.cpp:185-189](), [backends/imgui_impl_glfw.cpp:243-253]()

## Initialization and Lifecycle

```mermaid
sequenceDiagram
    participant App as Application
    participant GLFW as GLFW Library
    participant Backend as GLFW Backend
    participant Core as ImGui Core
    
    App->>GLFW: glfwInit()
    App->>GLFW: glfwCreateWindow()
    
    App->>Core: ImGui::CreateContext()
    
    rect rgb(245, 245, 245)
        Note over App,Core: Initialization
        App->>Backend: ImGui_ImplGlfw_InitForOpenGL(window, true)
        Backend->>Core: Setup io.BackendPlatformName
        Backend->>Core: Set io.BackendFlags
        Backend->>Backend: Create ImGui_ImplGlfw_Data
        Backend->>Core: Store in io.BackendPlatformUserData
        Backend->>Backend: Detect platform (Wayland/X11)
        Backend->>GLFW: Create mouse cursors (glfwCreateCursor)
        Backend->>GLFW: glfwSetWindowFocusCallback (if install_callbacks=true)
        Backend->>GLFW: glfwSetCursorPosCallback (if install_callbacks=true)
        Backend->>GLFW: glfwSetMouseButtonCallback (if install_callbacks=true)
        Backend->>GLFW: glfwSetScrollCallback (if install_callbacks=true)
        Backend->>GLFW: glfwSetKeyCallback (if install_callbacks=true)
        Backend->>GLFW: glfwSetCharCallback (if install_callbacks=true)
        Backend->>Backend: Store previous user callbacks
    end
    
    rect rgb(245, 245, 245)
        Note over App,Core: Per-Frame (Loop)
        GLFW->>App: GLFW events
        App->>GLFW: glfwPollEvents()
        GLFW->>Backend: Callback functions
        Backend->>Core: io.AddKeyEvent(), io.AddMouseButtonEvent(), etc.
        App->>Backend: ImGui_ImplGlfw_NewFrame()
        Backend->>Core: Update io.DisplaySize, io.DeltaTime
        Backend->>GLFW: Query gamepad state (glfwGetGamepadState)
        Backend->>Core: io.AddKeyAnalogEvent() for gamepad
        Backend->>GLFW: Update cursor (glfwSetCursor)
    end
    
    rect rgb(245, 245, 245)
        Note over App,Core: Shutdown
        App->>Backend: ImGui_ImplGlfw_Shutdown()
        Backend->>GLFW: Restore previous callbacks
        Backend->>GLFW: Destroy mouse cursors
        Backend->>Core: Clear io.BackendPlatformUserData
        App->>Core: ImGui::DestroyContext()
    end
```

**Initialization Functions**

The backend provides three initialization functions for different graphics APIs:

- `ImGui_ImplGlfw_InitForOpenGL(GLFWwindow*, bool install_callbacks)` - For OpenGL contexts
- `ImGui_ImplGlfw_InitForVulkan(GLFWwindow*, bool install_callbacks)` - For Vulkan
- `ImGui_ImplGlfw_InitForOther(GLFWwindow*, bool install_callbacks)` - For other renderers (Metal, WebGPU)

The `install_callbacks` parameter controls whether the backend automatically installs GLFW callbacks. When `true`, the backend chains user callbacks; when `false`, the application must forward events manually.

Sources: [backends/imgui_impl_glfw.cpp:1109](), [backends/imgui_impl_glfw.h:33-35]()

## Input Event Processing

```mermaid
graph LR
    subgraph "GLFW Events"
        KeyEvent["Key Press/Release"]
        MouseMove["Mouse Movement"]
        MouseButton["Mouse Button"]
        Scroll["Mouse Wheel"]
        WindowFocus["Window Focus"]
        CursorEnter["Cursor Enter/Leave"]
        CharInput["Character Input"]
    end
    
    subgraph "GLFW Callbacks"
        KeyCallback["ImGui_ImplGlfw_KeyCallback"]
        CursorPosCallback["ImGui_ImplGlfw_CursorPosCallback"]
        MouseButtonCallback["ImGui_ImplGlfw_MouseButtonCallback"]
        ScrollCallback["ImGui_ImplGlfw_ScrollCallback"]
        WindowFocusCallback["ImGui_ImplGlfw_WindowFocusCallback"]
        CursorEnterCallback["ImGui_ImplGlfw_CursorEnterCallback"]
        CharCallback["ImGui_ImplGlfw_CharCallback"]
    end
    
    subgraph "Translation Layer"
        KeyToImGuiKey["ImGui_ImplGlfw_KeyToImGuiKey()"]
        UpdateKeyMods["ImGui_ImplGlfw_UpdateKeyModifiers()"]
        TranslateKey["ImGui_ImplGlfw_TranslateUntranslatedKey()"]
    end
    
    subgraph "ImGui Input Queue"
        AddKeyEvent["io.AddKeyEvent()"]
        AddMousePosEvent["io.AddMousePosEvent()"]
        AddMouseButtonEvent["io.AddMouseButtonEvent()"]
        AddMouseWheelEvent["io.AddMouseWheelEvent()"]
        AddFocusEvent["io.AddFocusEvent()"]
        AddInputChar["io.AddInputCharacter()"]
    end
    
    KeyEvent --> KeyCallback
    MouseMove --> CursorPosCallback
    MouseButton --> MouseButtonCallback
    Scroll --> ScrollCallback
    WindowFocus --> WindowFocusCallback
    CursorEnter --> CursorEnterCallback
    CharInput --> CharCallback
    
    KeyCallback --> TranslateKey
    TranslateKey --> KeyToImGuiKey
    KeyCallback --> UpdateKeyMods
    KeyToImGuiKey --> AddKeyEvent
    UpdateKeyMods --> AddKeyEvent
    
    CursorPosCallback --> AddMousePosEvent
    MouseButtonCallback --> UpdateKeyMods
    MouseButtonCallback --> AddMouseButtonEvent
    ScrollCallback --> AddMouseWheelEvent
    WindowFocusCallback --> AddFocusEvent
    CursorEnterCallback --> AddMousePosEvent
    CharCallback --> AddInputChar
```

**Key Translation**

The backend translates GLFW key codes to ImGui key codes using `ImGui_ImplGlfw_KeyToImGuiKey()`. This function handles the full range of keys including:
- Standard alphanumeric keys (A-Z, 0-9)
- Function keys (F1-F24)
- Navigation keys (arrows, home, end, page up/down)
- Modifier keys (Ctrl, Shift, Alt, Super)
- Keypad keys
- Special keys (tab, enter, escape, etc.)

Additionally, `ImGui_ImplGlfw_TranslateUntranslatedKey()` handles GLFW's "untranslation" behavior, converting untranslated key codes back to their translated forms to support lettered shortcuts properly.

Sources: [backends/imgui_impl_glfw.cpp:275-402](), [backends/imgui_impl_glfw.cpp:447-478](), [backends/imgui_impl_glfw.cpp:480-497]()

**Modifier Key Handling**

Modifier keys are handled specially due to platform quirks. On X11, GLFW doesn't include the currently pressed/released modifier in the `mods` flags, so the backend directly queries key states via `glfwGetKey()` in `ImGui_ImplGlfw_UpdateKeyModifiers()`.

Sources: [backends/imgui_impl_glfw.cpp:404-412]()

**Mouse Input**

Mouse events are processed through multiple callbacks:
- `ImGui_ImplGlfw_CursorPosCallback()` - Updates mouse position
- `ImGui_ImplGlfw_MouseButtonCallback()` - Handles button clicks
- `ImGui_ImplGlfw_ScrollCallback()` - Handles scroll wheel
- `ImGui_ImplGlfw_CursorEnterCallback()` - Tracks when cursor enters/leaves window

The backend handles a workaround for X11 spurious leave/enter events by backing up and restoring mouse position.

Sources: [backends/imgui_impl_glfw.cpp:419-429](), [backends/imgui_impl_glfw.cpp:431-444](), [backends/imgui_impl_glfw.cpp:509-540]()

**Windows-Specific Touch/Pen Detection**

On Windows, the backend installs a custom `WndProc` hook to distinguish mouse events from touch/pen input using `GetMessageExtraInfo()`. This information is passed to `io.AddMouseSourceEvent()`.

Sources: [backends/imgui_impl_glfw.cpp:576-606]()

## Callback Chaining Mechanism

```mermaid
graph TB
    subgraph "Application Callbacks"
        UserCallback["User's Original Callback<br/>(if any)"]
    end
    
    subgraph "Backend Callback"
        ImGuiCallback["ImGui_ImplGlfw_XXXCallback"]
        ChainCheck["ImGui_ImplGlfw_ShouldChainCallback()"]
        ImGuiProcessing["Process for ImGui<br/>(AddKeyEvent, etc.)"]
    end
    
    subgraph "GLFW"
        GLFWEvent["GLFW Event"]
        GLFWDispatch["GLFW Callback Dispatch"]
    end
    
    GLFWEvent --> GLFWDispatch
    GLFWDispatch --> ImGuiCallback
    ImGuiCallback --> ChainCheck
    ChainCheck -->|"If should chain"| UserCallback
    ImGuiCallback --> ImGuiProcessing
    
    style ChainCheck fill:#f9f9f9
    style ImGuiProcessing fill:#f9f9f9
```

**Callback Installation**

The backend can automatically install GLFW callbacks via `ImGui_ImplGlfw_InstallCallbacks()`, which:
1. Saves the user's previously installed callbacks in `bd->PrevUserCallbackXXX` fields
2. Installs ImGui's callbacks using `glfwSetXXXCallback()`
3. Sets `bd->InstalledCallbacks = true`

The backend's callbacks will chain-call the user's previous callbacks if:
- `bd->CallbacksChainForAllWindows == true`, OR
- The event is for `bd->Window` (the main window)

This chaining behavior can be controlled with `ImGui_ImplGlfw_SetCallbacksChainForAllWindows()`.

Callbacks can be uninstalled via `ImGui_ImplGlfw_RestoreCallbacks()`, which restores the original user callbacks.

Sources: [backends/imgui_impl_glfw.cpp:608-623](), [backends/imgui_impl_glfw.cpp:625-647](), [backends/imgui_impl_glfw.cpp:414-417](), [backends/imgui_impl_glfw.cpp:1109]()

**Manual Callback Forwarding**

If `install_callbacks=false` during initialization, the application must manually forward GLFW events to the backend by calling:
- `ImGui_ImplGlfw_WindowFocusCallback()`
- `ImGui_ImplGlfw_CursorEnterCallback()`
- `ImGui_ImplGlfw_CursorPosCallback()`
- `ImGui_ImplGlfw_MouseButtonCallback()`
- `ImGui_ImplGlfw_ScrollCallback()`
- `ImGui_ImplGlfw_KeyCallback()`
- `ImGui_ImplGlfw_CharCallback()`
- `ImGui_ImplGlfw_MonitorCallback()`

Sources: [backends/imgui_impl_glfw.h:46-63]()

## Frame Update Loop

```mermaid
sequenceDiagram
    participant App as Application
    participant Backend as ImGui_ImplGlfw_NewFrame()
    participant GLFW as GLFW APIs
    participant IO as ImGuiIO
    
    App->>GLFW: glfwPollEvents() / glfwWaitEvents()
    Note over GLFW: Triggers callbacks that update io
    
    App->>Backend: ImGui_ImplGlfw_NewFrame()
    
    Backend->>GLFW: glfwGetWindowSize(bd->Window)
    Backend->>IO: io.DisplaySize = window_size
    
    Backend->>GLFW: glfwGetFramebufferSize(bd->Window)
    Backend->>IO: io.DisplayFramebufferScale = fb_size / window_size
    
    Backend->>GLFW: glfwGetTime()
    Backend->>IO: io.DeltaTime = current_time - bd->Time
    Backend->>Backend: bd->Time = current_time
    
    Backend->>Backend: ImGui_ImplGlfw_UpdateMouseData()
    Backend->>GLFW: glfwGetWindowAttrib(GLFW_FOCUSED)
    Backend->>GLFW: glfwGetCursorPos() (if needed)
    Backend->>IO: io.AddMousePosEvent() (if position changed)
    
    Backend->>GLFW: glfwGetInputMode(GLFW_CURSOR)
    Note over Backend: Check if cursor is disabled
    
    Backend->>Backend: ImGui_ImplGlfw_UpdateMouseCursor()
    Backend->>GLFW: glfwSetCursor(cursor) (if changed)
    Backend->>GLFW: glfwSetInputMode(GLFW_CURSOR, GLFW_CURSOR_HIDDEN/NORMAL)
    
    Backend->>Backend: ImGui_ImplGlfw_UpdateGamepads()
    Backend->>GLFW: glfwGetGamepadState()
    Backend->>IO: io.AddKeyAnalogEvent() for each gamepad axis
    Backend->>IO: io.AddKeyEvent() for each gamepad button
```

**ImGui_ImplGlfw_NewFrame() Responsibilities**

This function is called once per frame before `ImGui::NewFrame()` and performs several critical updates:

1.  **Display Size**: Queries window and framebuffer size to set `io.DisplaySize` and `io.DisplayFramebufferScale`
2.  **Delta Time**: Calculates frame time using `glfwGetTime()`
3.  **Mouse Position**: Updates mouse position for the focused window (fallback when not captured/hovered)
4.  **Mouse Cursor**: Updates cursor shape and visibility based on `ImGui::GetMouseCursor()` and `io.MouseDrawCursor`
5.  **Gamepad State**: Polls gamepad input via `glfwGetGamepadState()` (GLFW 3.3+)

Sources: [backends/imgui_impl_glfw.cpp:1109]()

## Platform-Specific Features

### Wayland and X11 Detection

The backend detects whether it's running on Wayland or X11 at initialization time via `ImGui_ImplGlfw_IsWayland()`. This affects:
- Content scale reporting (always 1.0 on Wayland, always 1.0 for framebuffer on X11)
- Mouse cursor behavior

Sources: [backends/imgui_impl_glfw.cpp:256-272]()

### DPI and Content Scale

Helper functions for DPI-aware applications:
- `ImGui_ImplGlfw_GetContentScaleForWindow(GLFWwindow*)` - Returns content scale for a window (uses `glfwGetWindowContentScale()`)
- `ImGui_ImplGlfw_GetContentScaleForMonitor(GLFWmonitor*)` - Returns content scale for a monitor (uses `glfwGetMonitorContentScale()`)

These functions return 1.0f on Emscripten, Android, and macOS (where scale is already baked into coordinates).

Sources: [backends/imgui_impl_glfw.cpp:1109](), [backends/imgui_impl_glfw.h:67-68]()

### Emscripten/WebAssembly Support

For Emscripten, the backend provides:
- `ImGui_ImplGlfw_InstallEmscriptenCallbacks()` - Registers canvas selector and installs custom wheel event handler
- Custom wheel event handling via `ImGui_ImplEmscripten_WheelCallback()` to get accurate scroll values (GLFW's emulation is imprecise)

Two Emscripten GLFW implementations are supported:
1.  Embedded GLFW 3.2.1 (syntax: `-sUSE_GLFW=3`) - Limited features, broken joystick
2.  Contrib GLFW 3.4.0 (syntax: `--use-port=contrib.glfw3`) - Full-featured, fixes joystick

Sources: [backends/imgui_impl_glfw.cpp:25-28](), [backends/imgui_impl_glfw.cpp:557-574](), [backends/imgui_impl_glfw.h:40-43]()

### Clipboard Integration

Clipboard operations are handled via `ImGuiPlatformIO` function pointers, set during initialization to use GLFW's clipboard functions:
- `platform_io.Platform_GetClipboardTextFn` → `glfwGetClipboardString()`
- `platform_io.Platform_SetClipboardTextFn` → `glfwSetClipboardString()`

Sources: [backends/imgui_impl_glfw.cpp:1109]()

### Sleep Helper

`ImGui_ImplGlfw_Sleep(int milliseconds)` is provided as a utility function since GLFW doesn't provide a sleep function. It uses platform-specific APIs (`Sleep()` on Windows, `usleep()` on Unix).

Sources: [backends/imgui_impl_glfw.cpp:1109](), [backends/imgui_impl_glfw.h:66]()

## Multi-Context Support

```mermaid
graph TB
    subgraph "Global State"
        ContextMap["g_ContextMap<br/>ImVector of WindowToContext"]
    end
    
    subgraph "Window 1"
        W1["GLFWwindow* window1"]
        W1Data["ImGui_ImplGlfw_Data<br/>(in io1.BackendPlatformUserData)"]
        Ctx1["ImGuiContext* ctx1"]
    end
    
    subgraph "Window 2"
        W2["GLFWwindow* window2"]
        W2Data["ImGui_ImplGlfw_Data<br/>(in io2.BackendPlatformUserData)"]
        Ctx2["ImGuiContext* ctx2"]
    end
    
    subgraph "Callback Dispatch"
        GLFWCallback["GLFW Callback<br/>(receives GLFWwindow*)"]
        LookupCtx["ImGui_ImplGlfw_ContextMap_Get()"]
        GetBackendData["ImGui_ImplGlfw_GetBackendData(window)"]
        ProcessEvent["Process Event with Correct Context"]
    end
    
    ContextMap -->|"Maps window1"| Ctx1
    ContextMap -->|"Maps window2"| Ctx2
    
    W1 --> W1Data
    W2 --> W2Data
    W1Data --> Ctx1
    W2Data --> Ctx2
    
    GLFWCallback --> LookupCtx
    LookupCtx --> ContextMap
    LookupCtx --> GetBackendData
    GetBackendData --> ProcessEvent
```

**Multi-Context Architecture**

The backend supports multiple Dear ImGui contexts with multiple GLFW windows, though this is not well-tested and the docking branch with multi-viewports is strongly preferred.

Key mechanisms:
1.  **Context Mapping**: `g_ContextMap` maps `GLFWwindow*` to `ImGuiContext*` since GLFW only provides one user pointer per window
2.  **Context Lookup**: Callbacks use `ImGui_ImplGlfw_ContextMap_Get(window)` to find the correct context
3.  **Backend Data Retrieval**: `ImGui_ImplGlfw_GetBackendData(window)` retrieves backend data for any window

**Limitations**:
- Shared resources (mouse cursor shape, gamepad) are not properly isolated between contexts
- Requires manual callback registration with `install_callbacks=false` and careful context switching

Sources: [backends/imgui_impl_glfw.cpp:181-189](), [backends/imgui_impl_glfw.cpp:235-253]()

## API Reference

### Initialization and Shutdown

| Function | Purpose |
|----------|---------|
| `ImGui_ImplGlfw_InitForOpenGL(GLFWwindow*, bool)` | Initialize for OpenGL renderer |
| `ImGui_ImplGlfw_InitForVulkan(GLFWwindow*, bool)` | Initialize for Vulkan renderer |
| `ImGui_ImplGlfw_InitForOther(GLFWwindow*, bool)` | Initialize for Metal/WebGPU/other renderers |
| `ImGui_ImplGlfw_Shutdown()` | Cleanup backend resources |

The `bool install_callbacks` parameter determines whether to automatically install GLFW callbacks (recommended: `true`).

Sources: [backends/imgui_impl_glfw.h:33-36]()

### Frame Management

| Function | Purpose |
|----------|---------|
| `ImGui_ImplGlfw_NewFrame()` | Prepare for new frame (call before `ImGui::NewFrame()`) |

Sources: [backends/imgui_impl_glfw.h:37]()

### Callback Management

| Function | Purpose |
|----------|---------|
| `ImGui_ImplGlfw_InstallCallbacks(GLFWwindow*)` | Install GLFW callbacks and chain user callbacks |
| `ImGui_ImplGlfw_RestoreCallbacks(GLFWwindow*)` | Restore original user callbacks |
| `ImGui_ImplGlfw_SetCallbacksChainForAllWindows(bool)` | Control callback chaining for all windows vs main window only |

Sources: [backends/imgui_impl_glfw.h:48-53]()

### Individual Callbacks (for manual forwarding)

| Function | GLFW Equivalent |
|----------|-----------------|
| `ImGui_ImplGlfw_WindowFocusCallback()` | `glfwSetWindowFocusCallback()` |
| `ImGui_ImplGlfw_CursorEnterCallback()` | `glfwSetCursorEnterCallback()` |
| `ImGui_ImplGlfw_CursorPosCallback()` | `glfwSetCursorPosCallback()` |
| `ImGui_ImplGlfw_MouseButtonCallback()` | `glfwSetMouseButtonCallback()` |
| `ImGui_ImplGlfw_ScrollCallback()` | `glfwSetScrollCallback()` |
| `ImGui_ImplGlfw_KeyCallback()` | `glfwSetKeyCallback()` |
| `ImGui_ImplGlfw_CharCallback()` | `glfwSetCharCallback()` |
| `ImGui_ImplGlfw_MonitorCallback()` | `glfwSetMonitorCallback()` |

Sources: [backends/imgui_impl_glfw.h:56-63]()

### Utility Functions

| Function | Purpose |
|----------|---------|
| `ImGui_ImplGlfw_Sleep(int milliseconds)` | Cross-platform sleep utility |
| `ImGui_ImplGlfw_GetContentScaleForWindow(GLFWwindow*)` | Get window DPI scale |
| `ImGui_ImplGlfw_GetContentScaleForMonitor(GLFWmonitor*)` | Get monitor DPI scale |

Sources: [backends/imgui_impl_glfw.h:66-68]()

### Emscripten-Specific

| Function | Purpose |
|----------|---------|
| `ImGui_ImplGlfw_InstallEmscriptenCallbacks(GLFWwindow*, const char*)` | Setup Emscripten canvas and install wheel handler |

Sources: [backends/imgui_impl_glfw.h:41]()

## Version Requirements and Feature Matrix

| GLFW Version | Features Available |
|--------------|-------------------|
| 3.0 | Basic support (minimum requirement as of 2025-11-06) |
| 3.1+ | Mouse cursor creation (`glfwCreateCursor`) |
| 3.2+ | `glfwGetKeyName()` for untranslated key handling |
| 3.3+ | Per-monitor DPI (`glfwGetMonitorContentScale`), Gamepad API (`glfwGetGamepadState`), Error handling (`glfwGetError`) |
| 3.4+ | Resizing cursors (NESW, NWSE, ALL), Platform detection (`glfwGetPlatform`) |

Version detection macros:
- `GLFW_HAS_CREATECURSOR` - Cursor creation support
- `GLFW_HAS_PER_MONITOR_DPI` - DPI awareness
- `GLFW_HAS_NEW_CURSORS` - Resizing cursors
- `GLFW_HAS_GAMEPAD_API` - Gamepad support
- `GLFW_HAS_GETKEYNAME` - Key name retrieval
- `GLFW_HAS_GETERROR` - Error query
- `GLFW_HAS_GETPLATFORM` - Platform detection

Sources: [backends/imgui_impl_glfw.cpp:167-179]()

---

