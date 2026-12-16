<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page Mobile and Other Platform Backends · fetched 2026-11-12 -->

# Mobile and Other Platform Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_android.cpp
- backends/imgui_impl_android.h
- backends/imgui_impl_glut.cpp
- backends/imgui_impl_glut.h
- backends/imgui_impl_null.cpp
- backends/imgui_impl_null.h
- backends/imgui_impl_qnx.cpp
- backends/imgui_impl_qnx.h
- examples/example_null/build_win32.bat
- examples/example_null/example_null.vcxproj
- examples/example_null/example_null.vcxproj.filters
- examples/example_null/main.cpp
- examples/example_qnx_opengl3/main.cpp

</details>



This page documents platform backends for mobile platforms (Android, QNX) and alternative desktop frameworks (GLUT, Allegro5) that are not covered in the main platform backend pages. These backends provide input handling, window management, and OS integration for their respective platforms.

For desktop platform backends (GLFW, SDL, Win32), see [Platform Backends](#3.2). For macOS-specific implementation, see [macOS Backend](#3.2.4).

## Overview

Dear ImGui includes platform backends for:
- **Android**: Native Android application support via NDK
- **GLUT/FreeGLUT**: Legacy desktop windowing library (marked obsolete)
- **Allegro5**: Cross-platform game development library (combined platform + renderer)
- **QNX**: QNX Screen platform backend
- **Null**: Headless backend with no input or graphics output

These backends follow the standard Dear ImGui backend pattern: they handle platform-specific input events and feed them to `ImGuiIO`, allowing the core library to remain platform-agnostic.

**Sources:** [backends/imgui_impl_android.cpp:1-38](), [backends/imgui_impl_glut.cpp:1-36](), [backends/imgui_impl_qnx.cpp:1-18](), [backends/imgui_impl_null.cpp:1-15]()

## Android Platform Backend

The Android backend (`imgui_impl_android`) provides platform integration for Android native applications using the Android NDK. It must be paired with a renderer backend (typically OpenGL 3 or Vulkan).

### Initialization and Lifecycle

```mermaid
graph TB
    App["Android Application"]
    Window["ANativeWindow*"]
    Init["ImGui_ImplAndroid_Init()"]
    NewFrame["ImGui_ImplAndroid_NewFrame()"]
    HandleInput["ImGui_ImplAndroid_HandleInputEvent()"]
    Shutdown["ImGui_ImplAndroid_Shutdown()"]
    
    App -->|"Provides"| Window
    Window -->|"Parameter to"| Init
    Init -->|"Sets up backend"| BackendData["Backend State<br/>g_Window, g_Time"]
    
    App -->|"Each frame"| NewFrame
    NewFrame -->|"Updates io.DisplaySize<br/>io.DeltaTime"| ImGuiIO
    
    App -->|"On input event"| HandleInput
    HandleInput -->|"Converts AInputEvent"| ImGuiIO["ImGuiIO Events"]
    
    App -->|"On exit"| Shutdown
    
    style Init fill:#f9f9f9
    style NewFrame fill:#f9f9f9
    style HandleInput fill:#f9f9f9
```

**Sources:** [backends/imgui_impl_android.cpp:245-277]()

### Input Event Processing

The Android backend processes input through `ImGui_ImplAndroid_HandleInputEvent()`, which converts native Android input events to ImGui events:

| Android Input Type | Processing Function | ImGui Events Generated |
|-------------------|---------------------|------------------------|
| `AINPUT_EVENT_TYPE_KEY` | Key event handler | `io.AddKeyEvent()` |
| `AINPUT_EVENT_TYPE_MOTION` | Motion event handler | `io.AddMousePosEvent()`, `io.AddMouseButtonEvent()`, `io.AddMouseSourceEvent()` |

The backend distinguishes between Mouse, TouchScreen, and Pen input sources:

```mermaid
graph LR
    AInputEvent["AInputEvent"]
    GetSource["AMotionEvent_getSource()"]
    ToolType["AMotionEvent_getToolType()"]
    
    AInputEvent --> GetSource
    GetSource -->|"AINPUT_SOURCE_MOUSE"| Mouse["ImGuiMouseSource_Mouse"]
    GetSource -->|"AINPUT_SOURCE_TOUCHSCREEN"| Touch["ImGuiMouseSource_TouchScreen"]
    GetSource -->|"Other"| ToolType
    ToolType -->|"AMOTION_EVENT_TOOL_TYPE_STYLUS"| Pen["ImGuiMouseSource_Pen"]
    ToolType -->|"Default"| DefaultMouse["ImGuiMouseSource_Mouse"]
    
    Mouse --> AddMouseSourceEvent["io.AddMouseSourceEvent()"]
    Touch --> AddMouseSourceEvent
    Pen --> AddMouseSourceEvent
    DefaultMouse --> AddMouseSourceEvent
```

**Sources:** [backends/imgui_impl_android.cpp:159-243]()

### Key Code Mapping

Android key codes (`AKEYCODE_*`) are mapped to `ImGuiKey` enum values through `ImGui_ImplAndroid_KeyCodeToImGuiKey()`:

| Key Category | Android Codes | ImGui Keys |
|-------------|---------------|------------|
| Navigation | `AKEYCODE_DPAD_LEFT/RIGHT/UP/DOWN` | `ImGuiKey_LeftArrow`, `ImGuiKey_RightArrow`, etc. |
| Editing | `AKEYCODE_DEL`, `AKEYCODE_FORWARD_DEL` | `ImGuiKey_Backspace`, `ImGuiKey_Delete` |
| Alphanumeric | `AKEYCODE_A` - `AKEYCODE_Z`, `AKEYCODE_0` - `AKEYCODE_9` | `ImGuiKey_A` - `ImGuiKey_Z`, `ImGuiKey_0` - `ImGuiKey_9` |
| Modifiers | `AKEYCODE_CTRL_LEFT`, `AKEYCODE_SHIFT_LEFT`, etc. | `ImGuiKey_LeftCtrl`, `ImGuiKey_LeftShift`, etc. |
| Function Keys | `AKEYCODE_F1` - `AKEYCODE_F12` | `ImGuiKey_F1` - `ImGuiKey_F12` |
| Numpad | `AKEYCODE_NUMPAD_0` - `AKEYCODE_NUMPAD_9` | `ImGuiKey_Keypad0` - `ImGuiKey_Keypad9` |

**Sources:** [backends/imgui_impl_android.cpp:46-157]()

### Backend Data Structure

```mermaid
graph TB
    subgraph "Global State"
        g_Time["g_Time<br/>double<br/>Current timestamp"]
        g_Window["g_Window<br/>ANativeWindow*<br/>Window handle"]
        g_LogTag["g_LogTag<br/>char[]<br/>'ImGuiExample'"]
    end
    
    ImGui_ImplAndroid_Init -->|"Stores"| g_Window
    ImGui_ImplAndroid_NewFrame -->|"Updates"| g_Time
    ImGui_ImplAndroid_HandleInputEvent -->|"Uses"| g_Window
```

**Sources:** [backends/imgui_impl_android.cpp:42-44]()

### Feature Support and Limitations

| Feature | Status | Notes |
|---------|--------|-------|
| Keyboard | ✅ Supported | Full `ImGuiKey` range via `io.AddKeyEvent()` |
| Mouse/Touch | ✅ Supported | Discriminates Mouse/TouchScreen/Pen via `io.AddMouseSourceEvent()` |
| Multi-touch | ✅ Supported | Touch events mapped to mouse events |
| Clipboard | ❌ Not supported | Android doesn't provide simple clipboard API |
| Gamepad | ❌ Not supported | Not implemented |
| Mouse cursor | ❌ Not supported | Not possible on Android |
| IME | ⚠️ Partial | Application must handle on-screen keyboard (see issue #3446) |
| Unicode input | ⚠️ Partial | Application must pass Unicode characters (see issue #3446) |

**Important Note:** The Android backend is less feature-complete than SDL or GLFW backends. For production Android applications, consider using `imgui_impl_sdl2`/`imgui_impl_sdl3` with SDL's Android support, which provides more complete functionality.

**Sources:** [backends/imgui_impl_android.cpp:4-14]()

## GLUT/FreeGLUT Backend (Deprecated)

The GLUT backend (`imgui_impl_glut`) provides platform integration for GLUT and FreeGLUT libraries. **This backend is marked as obsolete** and should only be used for legacy applications or educational purposes.

### Deprecation Notice

The backend source files contain prominent warnings:

```
!!! GLUT/FreeGLUT IS OBSOLETE PREHISTORIC SOFTWARE. Using GLUT is not recommended unless you really miss the 90's. !!!
!!! If someone or something is teaching you GLUT today, you are being abused. Please show some resistance. !!!
!!! Nowadays, prefer using GLFW or SDL instead!
```

For new projects, use [GLFW Backend](#3.2.1) or [SDL Backends](#3.2.2) instead.

**Sources:** [backends/imgui_impl_glut.cpp:4-6]()

### Initialization and Callback System

GLUT uses a callback-based architecture where the application registers handler functions with the GLUT library:

```mermaid
graph TB
    App["Application"]
    Init["ImGui_ImplGLUT_Init()"]
    InstallFuncs["ImGui_ImplGLUT_InstallFuncs()"]
    GLUT["GLUT Library"]
    
    App -->|"1. Initialize"| Init
    Init -->|"Sets up"| BackendState["g_Time"]
    
    App -->|"2. Install callbacks"| InstallFuncs
    InstallFuncs -->|"glutReshapeFunc()"| ReshapeCallback["ImGui_ImplGLUT_ReshapeFunc"]
    InstallFuncs -->|"glutMotionFunc()"| MotionCallback["ImGui_ImplGLUT_MotionFunc"]
    InstallFuncs -->|"glutMouseFunc()"| MouseCallback["ImGui_ImplGLUT_MouseFunc"]
    InstallFuncs -->|"glutMouseWheelFunc()"| WheelCallback["ImGui_ImplGLUT_MouseWheelFunc"]
    InstallFuncs -->|"glutKeyboardFunc()"| KeyboardCallback["ImGui_ImplGLUT_KeyboardFunc"]
    InstallFuncs -->|"glutKeyboardUpFunc()"| KeyboardUpCallback["ImGui_ImplGLUT_KeyboardUpFunc"]
    InstallFuncs -->|"glutSpecialFunc()"| SpecialCallback["ImGui_ImplGLUT_SpecialFunc"]
    InstallFuncs -->|"glutSpecialUpFunc()"| SpecialUpCallback["ImGui_ImplGLUT_SpecialUpFunc"]
    
    GLUT -->|"Calls on events"| ReshapeCallback
    GLUT -->|"Calls on events"| MotionCallback
    GLUT -->|"Calls on events"| MouseCallback
    
    ReshapeCallback -->|"Updates"| io_DisplaySize["io.DisplaySize"]
    MotionCallback -->|"Updates"| io_MousePos["io.AddMousePosEvent()"]
    MouseCallback -->|"Updates"| io_MouseButtons["io.AddMouseButtonEvent()"]
```

**Sources:** [backends/imgui_impl_glut.cpp:167-221]()

### Callback Functions

The backend provides both automatic callback installation and manual registration:

| GLUT Callback | ImGui Function | Purpose |
|--------------|----------------|---------|
| `glutReshapeFunc()` | `ImGui_ImplGLUT_ReshapeFunc()` | Window resize events |
| `glutMotionFunc()` / `glutPassiveMotionFunc()` | `ImGui_ImplGLUT_MotionFunc()` | Mouse movement |
| `glutMouseFunc()` | `ImGui_ImplGLUT_MouseFunc()` | Mouse button events |
| `glutMouseWheelFunc()` | `ImGui_ImplGLUT_MouseWheelFunc()` | Mouse wheel scrolling (vertical only) |
| `glutKeyboardFunc()` / `glutKeyboardUpFunc()` | `ImGui_ImplGLUT_KeyboardFunc()` / `ImGui_ImplGLUT_KeyboardUpFunc()` | Character input |
| `glutSpecialFunc()` / `glutSpecialUpFunc()` | `ImGui_ImplGLUT_SpecialFunc()` / `ImGui_ImplGLUT_SpecialUpFunc()` | Special keys (arrows, function keys) |

**Sources:** [backends/imgui_impl_glut.cpp:223-309](), [backends/imgui_impl_glut.h:36-45]()

### Key Mapping Limitations

GLUT has two separate key systems, requiring special handling:

```mermaid
graph TB
    subgraph "Regular Keys (0-255)"
        RegularKeys["glutKeyboardFunc()<br/>unsigned char c"]
        RegularKeys -->|"'a'-'z', '0'-'9'"| Alphanumeric["ImGuiKey_A - ImGuiKey_Z<br/>ImGuiKey_0 - ImGuiKey_9"]
        RegularKeys -->|"Special chars"| Punctuation["ImGuiKey_Comma<br/>ImGuiKey_Period, etc."]
        RegularKeys -->|"Control chars"| Control["Tab, Enter, Escape"]
    end
    
    subgraph "Special Keys (256+)"
        SpecialKeys["glutSpecialFunc()<br/>int key + 256"]
        SpecialKeys --> Arrows["ImGuiKey_LeftArrow<br/>ImGuiKey_RightArrow, etc."]
        SpecialKeys --> FunctionKeys["ImGuiKey_F1 - ImGuiKey_F12"]
        SpecialKeys --> Navigation["ImGuiKey_Home<br/>ImGuiKey_End<br/>ImGuiKey_Insert"]
        SpecialKeys --> Modifiers["ImGuiKey_LeftCtrl<br/>ImGuiKey_LeftShift, etc."]
    end
    
    Alphanumeric --> ImGui_ImplGLUT_KeyToImGuiKey
    Punctuation --> ImGui_ImplGLUT_KeyToImGuiKey
    Control --> ImGui_ImplGLUT_KeyToImGuiKey
    Arrows --> ImGui_ImplGLUT_KeyToImGuiKey
    FunctionKeys --> ImGui_ImplGLUT_KeyToImGuiKey
    Navigation --> ImGui_ImplGLUT_KeyToImGuiKey
    Modifiers --> ImGui_ImplGLUT_KeyToImGuiKey
    
    ImGui_ImplGLUT_KeyToImGuiKey["ImGui_ImplGLUT_KeyToImGuiKey()<br/>Maps 0-511 range"]
```

**Key mapping issues:**
- GLUT cannot distinguish Backspace from Ctrl+H (both return code 8)
- GLUT cannot distinguish Tab from Ctrl+I (both return code 9)
- Limited modifier key detection
- No way to detect some keys (CapsLock, ScrollLock, PrintScreen, Pause)

**Sources:** [backends/imgui_impl_glut.cpp:53-165]()

### Feature Support Matrix

| Feature | Status | Notes |
|---------|--------|-------|
| Keyboard | ⚠️ Partial | Cannot distinguish some key combinations |
| Mouse | ✅ Basic | Position and 3 buttons, no extra buttons |
| Mouse wheel | ⚠️ Vertical only | No horizontal scrolling support |
| Clipboard | ❌ Not supported | GLUT doesn't provide clipboard API |
| Mouse cursor | ❌ Not supported | No cursor shape/visibility control |
| Gamepad | ❌ Not supported | GLUT has no gamepad support |

**Sources:** [backends/imgui_impl_glut.cpp:10-15]()

## Allegro5 Combined Backend

The Allegro5 backend (`imgui_impl_allegro5`) is unique: it provides **both platform and renderer functionality** in a single backend. This makes it simpler to integrate for Allegro5 applications but couples the platform and rendering layers.

### Architecture: Combined Platform + Renderer

```mermaid
graph TB
    subgraph "Application Layer"
        App["Allegro5 Application"]
        Display["ALLEGRO_DISPLAY*"]
        EventQueue["ALLEGRO_EVENT_QUEUE*"]
    end
    
    subgraph "ImGui_ImplAllegro5 Backend"
        Init["ImGui_ImplAllegro5_Init()"]
        NewFrame["ImGui_ImplAllegro5_NewFrame()"]
        ProcessEvent["ImGui_ImplAllegro5_ProcessEvent()"]
        RenderDrawData["ImGui_ImplAllegro5_RenderDrawData()"]
        
        subgraph "Backend Data"
            bd_Display["bd->Display"]
            bd_Texture["bd->Texture<br/>ALLEGRO_BITMAP*"]
            bd_Time["bd->Time"]
            bd_Cursors["bd->MouseCursors[]"]
            bd_VertexDecl["bd->VertexDecl<br/>ALLEGRO_VERTEX_DECL*"]
            bd_BufVertices["bd->BufVertices"]
            bd_BufIndices["bd->BufIndices"]
        end
        
        Init -->|"Creates"| bd_Display
        Init -->|"Creates"| bd_Cursors
        Init -->|"Creates"| bd_VertexDecl
        
        ProcessEvent -->|"Platform: Converts"| EventToImGui["ALLEGRO_EVENT → ImGuiIO"]
        NewFrame -->|"Platform: Updates"| TimeAndDisplay["io.DeltaTime<br/>io.DisplaySize"]
        RenderDrawData -->|"Renderer: Draws"| AllegroAPI["al_draw_indexed_prim()<br/>al_draw_prim()"]
    end
    
    App --> Init
    App --> NewFrame
    App --> ProcessEvent
    App --> RenderDrawData
    
    Display --> Init
    EventQueue --> ProcessEvent
    
    style Init fill:#f9f9f9
    style ProcessEvent fill:#f9f9f9
    style RenderDrawData fill:#f9f9f9
```

**Sources:** [backends/imgui_impl_allegro5.cpp:98-112](), [backends/imgui_impl_allegro5.cpp:348-425]()

### Initialization Flow

The initialization sequence differs from pure platform backends:

```mermaid
sequenceDiagram
    participant App as Application
    participant ImGui as ImGui Core
    participant Allegro5 as ImGui_ImplAllegro5
    participant AL as Allegro5 Library
    
    App->>ImGui: ImGui::CreateContext()
    App->>Allegro5: ImGui_ImplAllegro5_Init(display, event_queue)
    
    Allegro5->>ImGui: Set io.BackendPlatformName = "imgui_impl_allegro5"
    Allegro5->>ImGui: Set io.BackendRendererName = "imgui_impl_allegro5"
    Allegro5->>ImGui: Set io.BackendFlags |= HasMouseCursors
    Allegro5->>ImGui: Set io.BackendFlags |= RendererHasTextures
    
    Allegro5->>AL: al_create_vertex_decl()
    Note over Allegro5: Create vertex declaration<br/>for ImDrawVertAllegro
    
    loop For each cursor type
        Allegro5->>AL: al_create_system_cursor()
    end
    Note over Allegro5: Create mouse cursors:<br/>Arrow, TextInput, ResizeAll, etc.
    
    Allegro5->>ImGui: platform_io.Platform_GetClipboardTextFn
    Allegro5->>ImGui: platform_io.Platform_SetClipboardTextFn
    Allegro5->>ImGui: platform_io.Renderer_CreateTexturesFn
    Allegro5->>ImGui: platform_io.Renderer_DestroyTexturesFn
    Allegro5->>ImGui: platform_io.Renderer_UpdateTexturesFn
```

**Sources:** [backends/imgui_impl_allegro5.cpp:348-425]()

### Event Processing

Allegro5 uses an event queue system. The backend processes various event types:

| Allegro5 Event | Handler | ImGui Events Generated |
|---------------|---------|------------------------|
| `ALLEGRO_EVENT_MOUSE_AXES` | Motion handler | `io.AddMousePosEvent()`, `io.AddMouseWheelEvent()` |
| `ALLEGRO_EVENT_MOUSE_BUTTON_DOWN/UP` | Button handler | `io.AddMouseButtonEvent()` |
| `ALLEGRO_EVENT_TOUCH_MOVE` | Touch handler | `io.AddMousePosEvent()`, `io.AddMouseSourceEvent(TouchScreen)` |
| `ALLEGRO_EVENT_KEY_DOWN/UP` | Key handler | `io.AddKeyEvent()` |
| `ALLEGRO_EVENT_KEY_CHAR` | Char handler | `io.AddInputCharacter()` |
| `ALLEGRO_EVENT_DISPLAY_RESIZE` | Resize handler | `io.DisplaySize` update |
| `ALLEGRO_EVENT_DISPLAY_SWITCH_IN/OUT` | Focus handler | `io.AddFocusEvent()` |

**Sources:** [backends/imgui_impl_allegro5.cpp:427-547]()

### Rendering Pipeline

The rendering process converts ImGui draw data to Allegro5 primitives:

```mermaid
graph TB
    DrawData["ImDrawData"]
    RenderFunc["ImGui_ImplAllegro5_RenderDrawData()"]
    UpdateTextures["Update Textures<br/>if Status != OK"]
    
    DrawData -->|"Input"| RenderFunc
    RenderFunc --> UpdateTextures
    UpdateTextures -->|"ImGui_ImplAllegro5_UpdateTexture()"| TextureUpdate
    
    RenderFunc --> SetupState["ImGui_ImplAllegro5_SetupRenderState()"]
    SetupState --> SetBlending["al_set_separate_blender()"]
    SetupState --> SetTransform["al_orthographic_transform()"]
    
    RenderFunc --> LoopCmdLists["For each ImDrawList"]
    
    LoopCmdLists --> ConvertVertices["Convert ImDrawVert<br/>to ImDrawVertAllegro"]
    Note1["DRAW_VERT_IMGUI_TO_ALLEGRO<br/>Converts ImU32 color to ALLEGRO_COLOR"]
    ConvertVertices -.-> Note1
    
    LoopCmdLists --> ConvertIndices["Convert 16-bit indices<br/>to 32-bit if needed"]
    
    LoopCmdLists --> LoopCmds["For each ImDrawCmd"]
    LoopCmds --> Callback{UserCallback?}
    Callback -->|"Yes"| CallUser["Call UserCallback"]
    Callback -->|"No"| DrawPrim["al_draw_indexed_prim()"]
    
    DrawPrim --> AllegroAPI["Allegro5 Rendering"]
    
    style RenderFunc fill:#f9f9f9
    style SetupState fill:#f9f9f9
```

**Sources:** [backends/imgui_impl_allegro5.cpp:140-240]()

### Texture Management

Allegro5 backend supports dynamic texture updates (v1.92+ feature):

```mermaid
graph TB
    ImTextureData["ImTextureData"]
    Status{Status?}
    
    ImTextureData --> Status
    Status -->|"WantCreate"| CreateTexture["al_create_bitmap()<br/>al_lock_bitmap()<br/>Copy pixels<br/>al_unlock_bitmap()"]
    Status -->|"WantUpdate"| UpdateTexture["al_lock_bitmap()<br/>ALLEGRO_LOCK_WRITEONLY<br/>Copy pixels<br/>al_unlock_bitmap()"]
    Status -->|"WantDestroy"| DestroyTexture["al_destroy_bitmap()"]
    Status -->|"OK"| NoAction["No action needed"]
    
    CreateTexture --> SetOK["Status = ImTextureStatus_OK"]
    UpdateTexture --> SetOK
    DestroyTexture --> SetDeleted["Status = ImTextureStatus_Deleted"]
    
    SetOK --> StoreHandle["TexID = (void*)ALLEGRO_BITMAP*"]
```

**Important:** Allegro5's `al_lock_bitmap()` with `ALLEGRO_LOCK_WRITEONLY` requires all texels to be rewritten, even for partial updates. The backend handles this correctly.

**Sources:** [backends/imgui_impl_allegro5.cpp:242-310]()

### Vertex Format Conversion

Allegro5 requires a specific vertex format, different from ImGui's default:

```mermaid
graph LR
    subgraph "ImGui Format: ImDrawVert"
        ImGui_pos["pos: ImVec2"]
        ImGui_uv["uv: ImVec2"]
        ImGui_col["col: ImU32<br/>(packed RGBA)"]
    end
    
    subgraph "Allegro5 Format: ImDrawVertAllegro"
        Allegro_pos["pos: ImVec2"]
        Allegro_uv["uv: ImVec2"]
        Allegro_col["col: ALLEGRO_COLOR<br/>(4 floats)"]
    end
    
    ImGui_pos -->|"Direct copy"| Allegro_pos
    ImGui_uv -->|"Direct copy"| Allegro_uv
    ImGui_col -->|"al_map_rgba()<br/>Unpack to floats"| Allegro_col
    
    Note["Conversion happens per-vertex<br/>in BufVertices buffer"]
```

**Sources:** [backends/imgui_impl_allegro5.cpp:84-95](), [backends/imgui_impl_allegro5.cpp:168-176]()

### Clipboard Support

Allegro5 provides clipboard functionality (version 5.1.12+):

| Function | Allegro5 API | Notes |
|----------|-------------|-------|
| Get clipboard | `al_get_clipboard_text()` | Returns allocated string, must be freed |
| Set clipboard | `al_set_clipboard_text()` | Copies string to clipboard |
| Has clipboard | `al_clipboard_has_text()` | Checks if clipboard contains text |

**Sources:** [backends/imgui_impl_allegro5.cpp:312-332](), [backends/imgui_impl_allegro5.cpp:76]()

### Mouse Cursor Management

The backend supports all ImGui cursor types:

| ImGui Cursor | Allegro5 System Cursor |
|-------------|------------------------|
| `ImGuiMouseCursor_Arrow` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_DEFAULT` |
| `ImGuiMouseCursor_TextInput` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_EDIT` |
| `ImGuiMouseCursor_ResizeAll` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_MOVE` |
| `ImGuiMouseCursor_ResizeNS` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_RESIZE_N` |
| `ImGuiMouseCursor_ResizeEW` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_RESIZE_E` |
| `ImGuiMouseCursor_ResizeNESW` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_RESIZE_NE` |
| `ImGuiMouseCursor_ResizeNWSE` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_RESIZE_NW` |
| `ImGuiMouseCursor_Hand` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_LINK` |
| `ImGuiMouseCursor_Wait` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_BUSY` |
| `ImGuiMouseCursor_Progress` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_PROGRESS` |
| `ImGuiMouseCursor_NotAllowed` | `ALLEGRO_SYSTEM_MOUSE_CURSOR_UNAVAILABLE` |

The backend avoids calling `al_set_mouse_cursor()` repeatedly to prevent resource leaks on X11.

**Sources:** [backends/imgui_impl_allegro5.cpp:549-571](), [backends/imgui_impl_allegro5.cpp:383-394]()

### Dynamic Display Change

Allegro5 applications can change the active display at runtime using `ImGui_ImplAllegro5_SetDisplay()`:

```mermaid
graph LR
    CurrentDisplay["Current ALLEGRO_DISPLAY*"]
    SetDisplay["ImGui_ImplAllegro5_SetDisplay()"]
    NewDisplay["New ALLEGRO_DISPLAY*"]
    
    CurrentDisplay -->|"Call"| SetDisplay
    SetDisplay -->|"Updates bd->Display"| NewDisplay
    SetDisplay -->|"Recreates textures"| InvalidateTextures["ImGui_ImplAllegro5_InvalidateDeviceObjects()<br/>ImGui_ImplAllegro5_CreateDeviceObjects()"]
```

**Sources:** [backends/imgui_impl_allegro5.cpp:573-585]()

### Feature Support Summary

| Feature | Status | Notes |
|---------|--------|-------|
| Platform: Keyboard | ✅ Full support | Complete ImGuiKey range |
| Platform: Mouse | ✅ Full support | Position, buttons, wheel |
| Platform: Touch | ✅ Supported | Touch events → mouse events |
| Platform: Clipboard | ✅ Supported | Requires Allegro 5.1.12+ |
| Platform: Mouse cursor | ✅ Supported | All cursor shapes |
| Platform: Gamepad | ❌ Not supported | Not implemented |
| Renderer: Texture binding | ✅ Supported | Uses `ALLEGRO_BITMAP*` as `ImTextureID` |
| Renderer: Dynamic textures | ✅ Supported | Font atlas updates (v1.92+) |
| Renderer: Performance | ⚠️ Suboptimal | Must unindex buffers, convert vertex format |

**Sources:** [backends/imgui_impl_allegro5.cpp:4-12]()

## QNX Screen Backend

The QNX Screen backend (`imgui_impl_qnx`) provides platform integration for applications running on QNX using the `screen` library. It must be paired with a renderer backend (e.g., OpenGL ES 3, Vulkan).

### Initialization and Event Processing

The QNX backend requires the application to provide the `screen_context_t` and `screen_window_t` during initialization. Event polling is also handled by the application, which then passes `screen_event_t` objects to `ImGui_ImplQNX_ProcessEvent()`.

```mermaid
graph TD
    App["QNX Application"]
    ScreenContext["screen_context_t"]
    ScreenWindow["screen_window_t"]
    Init["ImGui_ImplQNX_Init(context, window)"]
    PollEvents["screen_get_event()"]
    ProcessEvent["ImGui_ImplQNX_ProcessEvent(event)"]
    NewFrame["ImGui_ImplQNX_NewFrame()"]

    App -->|"Provides"| ScreenContext
    App -->|"Provides"| ScreenWindow
    ScreenContext,ScreenWindow -->|"Parameters to"| Init
    Init -->|"Sets up backend"| ImGui_ImplQNX_Data["Backend State"]

    App -->|"Main loop"| PollEvents
    PollEvents -->|"Returns event"| ProcessEvent
    ProcessEvent -->|"Converts QNX event"| ImGuiIO["ImGuiIO Events"]

    App -->|"Each frame"| NewFrame
    NewFrame -->|"Updates io.DisplaySize<br/>io.DeltaTime"| ImGuiIO

    style Init fill:#f9f9f9
    style ProcessEvent fill:#f9f9f9
    style NewFrame fill:#f9f9f9
```

**Sources:** [backends/imgui_impl_qnx.h:29-33](), [backends/imgui_impl_qnx.cpp:29-45](), [examples/example_qnx_opengl3/main.cpp:104-111]()

### Key Code Mapping

QNX key codes (`KEYCODE_*`) are mapped to `ImGuiKey` enum values by `ImGui_ImplQNX_KeyCodeToImGuiKey()`. This includes standard alphanumeric keys, navigation keys, and modifier keys.

```mermaid
graph TD
    QNXKeyCode["QNX KEYCODE_*"] --> ImGui_ImplQNX_KeyCodeToImGuiKey["ImGui_ImplQNX_KeyCodeToImGuiKey(int key_code)"]
    ImGui_ImplQNX_KeyCodeToImGuiKey --> ImGuiKey["ImGuiKey_*"]

    subgraph "Examples"
        KEYCODE_TAB --> ImGuiKey_Tab
        KEYCODE_LEFT --> ImGuiKey_LeftArrow
        KEYCODE_0 --> ImGuiKey_0
        KEYCODE_A --> ImGuiKey_A
        KEYCODE_LEFT_CTRL --> ImGuiKey_LeftCtrl
    end
```

**Sources:** [backends/imgui_impl_qnx.cpp:63-150]()

### Feature Support and Limitations

| Feature | Status | Notes |
|---------|--------|-------|
| Keyboard | ✅ Supported | Uses `io.AddKeyEvent()` and native QNX key symbols. |
| Mouse | ✅ Supported | Handles position, three buttons, and horizontal/vertical wheels. |
| Touch | ✅ Supported | Maps the first active touch contact to the primary mouse button. |
| Focus/Window Size | ✅ Supported | Updates `io.DisplaySize` and `io.AddFocusEvent()`. |
| Clipboard | ❌ Not supported | Not implemented. |
| Gamepad | ❌ Not supported | Not implemented. |
| Mouse cursor | ❌ Not supported | `ImGuiBackendFlags_HasMouseCursors` is not set. |
| Multi-viewport | ❌ Not supported | Not implemented. |

**Sources:** [backends/imgui_impl_qnx.cpp:4-13]()

## Null Backend

The null backend (`imgui_impl_null`) is a special-purpose backend designed for headless operation. It provides no actual input or graphics output, making it useful for testing, benchmarking, or scenarios where Dear ImGui is used purely for its layout and data processing capabilities without a visual interface.

### Purpose and Usage

The null backend is typically used for:
- **Building and linking tests**: Verifying that Dear ImGui can compile and link without external dependencies.
- **Headless processing**: Using ImGui's layout engine to calculate widget positions or process data without rendering.
- **Benchmarking**: Measuring ImGui's CPU performance without GPU overhead.

The example `examples/example_null/main.cpp` demonstrates its use, creating a context and running a few frames without any actual display or input.

**Sources:** [backends/imgui_impl_null.cpp:1-3](), [examples/example_null/main.cpp:1-3]()

### Initialization and Frame Lifecycle

The null backend consists of two parts: `ImGui_ImplNullPlatform` for platform aspects and `ImGui_ImplNullRender` for rendering aspects. Both are "null" implementations.

```mermaid
graph TD
    App["Application"]
    CreateContext["ImGui::CreateContext()"]
    InitNull["ImGui_ImplNull_Init()"]
    PlatformInit["ImGui_ImplNullPlatform_Init()"]
    RenderInit["ImGui_ImplNullRender_Init()"]
    NewFrame["ImGui::NewFrame()"]
    PlatformNewFrame["ImGui_ImplNullPlatform_NewFrame()"]
    RenderNewFrame["ImGui_ImplNullRender_NewFrame()"]
    Render["ImGui::Render()"]
    RenderDrawData["ImGui_ImplNullRender_RenderDrawData()"]
    ShutdownNull["ImGui_ImplNull_Shutdown()"]
    DestroyContext["ImGui::DestroyContext()"]

    App --> CreateContext
    CreateContext --> InitNull
    InitNull --> PlatformInit
    InitNull --> RenderInit

    subgraph "Frame Loop"
        App --> PlatformNewFrame
        App --> RenderNewFrame
        App --> NewFrame
        NewFrame --> Render
        Render --> RenderDrawData
    end

    App --> ShutdownNull
    ShutdownNull --> RenderShutdown["ImGui_ImplNullRender_Shutdown()"]
    ShutdownNull --> PlatformShutdown["ImGui_ImplNullPlatform_Shutdown()"]
    ShutdownNull --> DestroyContext

    style InitNull fill:#f9f9f9
    style PlatformInit fill:#f9f9f9
    style RenderInit fill:#f9f9f9
    style PlatformNewFrame fill:#f9f9f9
    style RenderNewFrame fill:#f9f9f9
    style RenderDrawData fill:#f9f9f9
    style ShutdownNull fill:#f9f9f9
    style RenderShutdown fill:#f9f9f9
    style PlatformShutdown fill:#f9f9f9
```

**Sources:** [backends/imgui_impl_null.cpp:25-42](), [examples/example_null/main.cpp:16-36]()

### Backend Flags and Behavior

- `ImGui_ImplNullPlatform_Init()` sets `io.BackendFlags |= ImGuiBackendFlags_HasMouseCursors;` [backends/imgui_impl_null.cpp:44-48]()
- `ImGui_ImplNullPlatform_NewFrame()` sets a fixed `io.DisplaySize` (1920x1080) and `io.DeltaTime` (1/60s). [backends/imgui_impl_null.cpp:57-61]()
- `ImGui_ImplNullRender_Init()` sets `io.BackendFlags |= ImGuiBackendFlags_RendererHasVtxOffset;` and `io.BackendFlags |= ImGuiBackendFlags_RendererHasTextures;` [backends/imgui_impl_null.cpp:64-69]()
- `ImGui_ImplNullRender_RenderDrawData()` iterates through `draw_data->Textures` and updates their status to `ImTextureStatus_OK` or `ImTextureStatus_Destroyed` without performing actual GPU operations. [backends/imgui_impl_null.cpp:94-99]()

Essentially, the null backend simulates a basic environment for ImGui to run, but all operations related to actual display or input are no-ops.

**Sources:** [backends/imgui_impl_null.cpp:44-48](), [backends/imgui_impl_null.cpp:57-61](), [backends/imgui_impl_null.cpp:64-69](), [backends/imgui_impl_null.cpp:94-99]()

## Backend Comparison

### Feature Matrix

| Feature | Android | GLUT | Allegro5 | QNX | Null |
|---------|---------|------|----------|-----|------|
| **Input** | | | | | |
| Keyboard | ✅ Full | ⚠️ Partial | ✅ Full | ✅ Full | ❌ None |
| Mouse | ✅ Full | ⚠️ Basic | ✅ Full | ✅ Full | ❌ None |
| Touch | ✅ Multi-touch | ❌ No | ✅ Single-touch | ✅ Single-touch | ❌ None |
| Gamepad | ❌ No | ❌ No | ❌ No | ❌ No | ❌ None |
| **Platform** | | | | | |
| Clipboard | ❌ No | ❌ No | ✅ Yes (5.1.12+) | ❌ No | ❌ No |
| Mouse cursor | ❌ N/A | ❌ No | ✅ Yes | ❌ No | ❌ No |
| IME | ⚠️ Manual | ❌ No | ❌ No | ❌ No | ❌ No |
| **Backend Type** | Platform only | Platform only | Platform + Renderer | Platform only | Platform + Renderer (headless) |
| **Status** | Active | Deprecated | Active | Active | Active |
| **Typical Renderer** | OpenGL 3 | OpenGL 2 | Built-in | OpenGL ES 3 | None |

**Sources:** [backends/imgui_impl_android.cpp:4-14](), [backends/imgui_impl_glut.cpp:8-15](), [backends/imgui_impl_allegro5.cpp:4-12](), [backends/imgui_impl_qnx.cpp:4-13](), [backends/imgui_impl_null.cpp:1-3]()

### Initialization Pattern Comparison

```mermaid
graph TB
    subgraph "Android Pattern"
        A_Init["ImGui_ImplAndroid_Init(ANativeWindow*)"]
        A_Renderer["+ ImGui_ImplOpenGL3_Init()"]
        A_Loop["Frame Loop:<br/>NewFrame() → Render → OpenGL3_RenderDrawData()"]
        
        A_Init --> A_Renderer
        A_Renderer --> A_Loop
    end
    
    subgraph "GLUT Pattern"
        G_Init["ImGui_ImplGLUT_Init()"]
        G_Install["ImGui_ImplGLUT_InstallFuncs()"]
        G_Renderer["+ ImGui_ImplOpenGL2_Init()"]
        G_Loop["Frame Loop:<br/>NewFrame() → Render → OpenGL2_RenderDrawData()"]
        
        G_Init --> G_Install
        G_Install --> G_Renderer
        G_Renderer --> G_Loop
    end
    
    subgraph "Allegro5 Pattern"
        AL_Init["ImGui_ImplAllegro5_Init(display, queue)"]
        AL_Loop["Frame Loop:<br/>ProcessEvent() → NewFrame() → Render<br/>→ Allegro5_RenderDrawData()"]
        
        AL_Init --> AL_Loop
    end

    subgraph "QNX Pattern"
        Q_Init["ImGui_ImplQNX_Init(context, window)"]
        Q_Renderer["+ ImGui_ImplOpenGL3_Init()"]
        Q_Loop["Frame Loop:<br/>ProcessEvent() → NewFrame() → Render → OpenGL3_RenderDrawData()"]

        Q_Init --> Q_Renderer
        Q_Renderer --> Q_Loop
    end

    subgraph "Null Pattern"
        N_Init["ImGui_ImplNull_Init()"]
        N_Loop["Frame Loop:<br/>NullPlatform_NewFrame() → NullRender_NewFrame() → NewFrame() → Render() → NullRender_RenderDrawData()"]

        N_Init --> N_Loop
    end
    
    style A_Init fill:#f9f9f9
    style G_Init fill:#f9f9f9
    style AL_Init fill:#f9f9f9
    style Q_Init fill:#f9f9f9
    style N_Init fill:#f9f9f9
```

**Key Differences:**
- **Android, QNX**: Require separate renderer backend.
- **GLUT**: Requires callback installation + separate renderer backend.
- **Allegro5**: All-in-one platform + renderer.
- **Null**: All-in-one headless platform + renderer.

**Sources:** [backends/imgui_impl_android.cpp:245-277](), [backends/imgui_impl_glut.cpp:167-221](), [backends/imgui_impl_allegro5.cpp:348-425](), [backends/imgui_impl_qnx.h:29-33](), [backends/imgui_impl_null.cpp:25-42]()

## Integration Guidelines

### When to Use Each Backend

**Android (`imgui_impl_android`)**:
- Use for: Native Android NDK applications.
- Consider instead: SDL2/SDL3 backends provide better feature support.
- Pair with: `imgui_impl_opengl3` or `imgui_impl_vulkan`.
- Example: [examples/example_android_opengl3/]()

**GLUT (`imgui_impl_glut`)**:
- Use for: Legacy applications, educational purposes only.
- Consider instead: GLFW or SDL for any new project.
- Pair with: `imgui_impl_opengl2`.
- Example: [examples/example_glut_opengl2/]()

**Allegro5 (`imgui_impl_allegro5`)**:
- Use for: Allegro5 game development projects.
- Advantage: Single backend for platform + rendering.
- Pair with: None (self-contained).
- Example: [examples/example_allegro5/]()

**QNX (`imgui_impl_qnx`)**:
- Use for: Applications targeting QNX Screen.
- Pair with: `imgui_impl_opengl3` (for OpenGL ES 3).
- Example: [examples/example_qnx_opengl3/]()

**Null (`imgui_impl_null`)**:
- Use for: Headless testing, benchmarking, or non-visual data processing.
- Pair with: None (self-contained, no actual rendering).
- Example: [examples/example_null/main.cpp]()

### Common Integration Pattern

All backends (except Null, which is headless) follow the same basic integration pattern:

```mermaid
sequenceDiagram
    participant App
    participant Backend
    participant ImGui
    participant Renderer
    
    Note over App,Renderer: Initialization
    App->>ImGui: ImGui::CreateContext()
    App->>Backend: ImGui_ImplXXX_Init()
    App->>Renderer: ImGui_ImplRenderer_Init()
    
    loop Frame Loop
        Note over App,Renderer: Input Phase
        App->>Backend: Process events/NewFrame()
        Backend->>ImGui: Update io.* (events, time, display)
        
        Note over App,Renderer: Build Phase
        App->>ImGui: ImGui::NewFrame()
        App->>ImGui: ImGui::Button(), Text(), etc.
        App->>ImGui: ImGui::Render()
        
        Note over App,Renderer: Render Phase
        App->>ImGui: ImGui::GetDrawData()
        App->>Renderer: ImGui_ImplRenderer_RenderDrawData()
        App->>App: Present frame
    end
    
    Note over App,Renderer: Shutdown
    App->>Renderer: ImGui_ImplRenderer_Shutdown()
    App->>Backend: ImGui_ImplXXX_Shutdown()
    App->>ImGui: ImGui::DestroyContext()
```

**Sources:** Common pattern across all backends

### Platform-Specific Considerations

**Android:**
- Must handle on-screen keyboard manually (issue #3446).
- Unicode input requires application-level implementation.
- No clipboard support.
- Touch input automatically maps to mouse events.
- Consider battery life when choosing update frequency.

**GLUT:**
- Cannot use with modern OpenGL (core profile).
- Limited to OpenGL 2.x compatibility profile.
- Missing many modern platform features.
- Callback-based architecture (less flexible than polling).

**Allegro5:**
- Event queue must be created and managed by application.
- All events processed through single `ProcessEvent()` function.
- Texture format conversion has performance cost.
- Display changes require texture recreation.

**QNX:**
- Application is responsible for creating and managing `screen_context_t` and `screen_window_t`.
- Application must poll `screen_event_t` and pass them to `ImGui_ImplQNX_ProcessEvent()`.
- No clipboard or mouse cursor support.

**Null:**
- No actual display or input.
- `io.DisplaySize` and `io.DeltaTime` are hardcoded.
- Texture operations are simulated.

**Sources:** [backends/imgui_impl_android.cpp:11-14](), [backends/imgui_impl_glut.cpp:4-6](), [backends/imgui_impl_allegro5.cpp:11](), [backends/imgui_impl_qnx.cpp:9-13](), [backends/imgui_impl_null.cpp:57-61](), [backends/imgui_impl_null.cpp:94-99]()

---

