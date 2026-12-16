<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page SDL Backends · fetched 2026-11-12 -->

# SDL Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_glfw.cpp
- backends/imgui_impl_glfw.h
- backends/imgui_impl_osx.mm
- backends/imgui_impl_sdl2.cpp
- backends/imgui_impl_sdl2.h
- backends/imgui_impl_sdl3.cpp
- backends/imgui_impl_sdl3.h
- backends/imgui_impl_win32.cpp
- backends/imgui_impl_win32.h
- examples/imgui_examples.sln

</details>



## Purpose and Scope

The SDL2 and SDL3 platform backends ([backends/imgui_impl_sdl2.cpp](), [backends/imgui_impl_sdl3.cpp]()) provide window management, input handling, and OS integration for Dear ImGui. These backends translate SDL events into ImGui input events and manage platform resources like mouse cursors, clipboard, and IME. They must be paired with a renderer backend (OpenGL, Vulkan, DirectX, Metal, SDL_Renderer, SDL_GPU).

SDL is a cross-platform library supporting Windows, Linux, macOS, iOS, Android, and Emscripten. SDL3 is the next-generation version with improved APIs and better platform support compared to SDL2.

**Implemented Features:**
- Clipboard support (SDL 2.0.5+) [backends/imgui_impl_sdl2.cpp:7]()
- Mouse input with source discrimination (Mouse/TouchScreen) [backends/imgui_impl_sdl2.cpp:8](), [backends/imgui_impl_sdl3.cpp:7]()
- Keyboard input via `io.AddKeyEvent()` API [backends/imgui_impl_sdl2.cpp:9](), [backends/imgui_impl_sdl3.cpp:8]()
- Gamepad support with configurable modes [backends/imgui_impl_sdl2.cpp:10](), [backends/imgui_impl_sdl3.cpp:9]()
- Mouse cursor shape and visibility [backends/imgui_impl_sdl2.cpp:11](), [backends/imgui_impl_sdl3.cpp:10]()
- IME support (basic in SDL2, enhanced in SDL3) [backends/imgui_impl_sdl2.cpp:12](), [backends/imgui_impl_sdl3.cpp:11]()

Sources: [backends/imgui_impl_sdl2.cpp:1-20](), [backends/imgui_impl_sdl3.cpp:1-19]()

---

## Backend Architecture

### Component Overview and Data Flow

**Backend Component Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        App["main()"]
    end
    
    subgraph "SDL Backend Layer"
        BackendData["ImGui_ImplSDL2_Data /<br/>ImGui_ImplSDL3_Data"]
        ProcessEvent["ImGui_ImplSDL2_ProcessEvent() /<br/>ImGui_ImplSDL3_ProcessEvent()"]
        NewFrame["ImGui_ImplSDL2_NewFrame() /<br/>ImGui_ImplSDL3_NewFrame()"]
        Init["ImGui_ImplSDL2_InitForOpenGL() /<br/>ImGui_ImplSDL3_InitForOpenGL()"]
        UpdateGamepads["ImGui_ImplSDL2_UpdateGamepads() /<br/>ImGui_ImplSDL3_UpdateGamepads()"]
        UpdateMouseCursor["ImGui_ImplSDL2_UpdateMouseCursor() /<br/>ImGui_ImplSDL3_UpdateMouseCursor()"]
    end
    
    subgraph "ImGui Core"
        ImGuiIO["ImGuiIO"]
        AddKeyEvent["io.AddKeyEvent()"]
        AddMousePosEvent["io.AddMousePosEvent()"]
        AddMouseButtonEvent["io.AddMouseButtonEvent()"]
        GetMouseCursor["ImGui::GetMouseCursor()"]
    end
    
    subgraph "SDL Library"
        SDL_PollEvent["SDL_PollEvent()"]
        SDL_Window["SDL_Window*"]
        SDL_Gamepad["SDL_Gamepad* /<br/>SDL_GameController*"]
        SDL_SetCursor["SDL_SetCursor()"]
        SDL_GetClipboardText["SDL_GetClipboardText()"]
    end
    
    App -->|"1. Initialize"| Init
    Init --> BackendData
    Init --> ImGuiIO
    
    App -->|"2. Poll Events"| SDL_PollEvent
    SDL_PollEvent -->|"SDL_Event*"| ProcessEvent
    ProcessEvent --> AddKeyEvent
    ProcessEvent --> AddMousePosEvent
    ProcessEvent --> AddMouseButtonEvent
    
    App -->|"3. New Frame"| NewFrame
    NewFrame --> ImGuiIO
    NewFrame --> UpdateGamepads
    NewFrame --> UpdateMouseCursor
    UpdateGamepads --> SDL_Gamepad
    UpdateMouseCursor --> GetMouseCursor
    UpdateMouseCursor --> SDL_SetCursor
    
    BackendData --> SDL_Window
    BackendData --> SDL_GetClipboardText
```

Sources: [backends/imgui_impl_sdl2.cpp:142-166, 375-483, 640-831](), [backends/imgui_impl_sdl3.cpp:107-136, 380-483, 634-850]()

---

## Backend Data Structures

### Backend Data Structures

**ImGui_ImplSDL2_Data Structure**

```mermaid
classDiagram
    class ImGui_ImplSDL2_Data {
        +SDL_Window* Window
        +Uint32 WindowID
        +SDL_Renderer* Renderer
        +Uint64 Time
        +char* ClipboardTextData
        +char BackendPlatformName[48]
        +Uint32 MouseWindowID
        +int MouseButtonsDown
        +SDL_Cursor* MouseCursors[ImGuiMouseCursor_COUNT]
        +SDL_Cursor* MouseLastCursor
        +int MouseLastLeaveFrame
        +bool MouseCanUseGlobalState
        +ImGui_ImplSDL2_MouseCaptureMode MouseCaptureMode
        +ImVector~_SDL_GameController*~ Gamepads
        +ImGui_ImplSDL2_GamepadMode GamepadMode
        +bool WantUpdateGamepadsList
    }
```

**ImGui_ImplSDL3_Data Structure**

```mermaid
classDiagram
    class ImGui_ImplSDL3_Data {
        +SDL_Window* Window
        +SDL_WindowID WindowID
        +SDL_Renderer* Renderer
        +Uint64 Time
        +char* ClipboardTextData
        +char BackendPlatformName[48]
        +SDL_Window* ImeWindow
        +ImGuiPlatformImeData ImeData
        +bool ImeDirty
        +Uint32 MouseWindowID
        +int MouseButtonsDown
        +SDL_Cursor* MouseCursors[ImGuiMouseCursor_COUNT]
        +SDL_Cursor* MouseLastCursor
        +int MousePendingLeaveFrame
        +bool MouseCanUseGlobalState
        +ImGui_ImplSDL3_MouseCaptureMode MouseCaptureMode
        +ImVector~SDL_Gamepad*~ Gamepads
        +ImGui_ImplSDL3_GamepadMode GamepadMode
        +bool WantUpdateGamepadsList
    }
```

**Key Differences:**
- SDL3 uses `SDL_WindowID` for viewport handles; SDL2 stores window pointer directly [backends/imgui_impl_sdl2.cpp:143](), [backends/imgui_impl_sdl3.cpp:108]()
- SDL3 has IME tracking: `ImeWindow`, `ImeData`, `ImeDirty` fields [backends/imgui_impl_sdl3.cpp:112-114]()
- SDL3 uses `SDL_Gamepad*`; SDL2 uses `_SDL_GameController*` [backends/imgui_impl_sdl2.cpp:27](), [backends/imgui_impl_sdl3.cpp:27]()
- SDL3 uses `MousePendingLeaveFrame`; SDL2 uses `MouseLastLeaveFrame` [backends/imgui_impl_sdl2.cpp:158](), [backends/imgui_impl_sdl3.cpp:128]()
- Both have `MouseCaptureMode` enum for X11 debugger support [backends/imgui_impl_sdl2.h:54](), [backends/imgui_impl_sdl3.h:51]()

Sources: [backends/imgui_impl_sdl2.cpp:142-166](), [backends/imgui_impl_sdl3.cpp:107-136]()

---

## Initialization Functions

### SDL2 Initialization API

| Function | Purpose | Renderer Backend |
|----------|---------|------------------|
| `ImGui_ImplSDL2_InitForOpenGL()` | Initialize for OpenGL/OpenGL ES | OpenGL2/OpenGL3 |
| `ImGui_ImplSDL2_InitForVulkan()` | Initialize for Vulkan | Vulkan |
| `ImGui_ImplSDL2_InitForD3D()` | Initialize for Direct3D | DX9/DX10/DX11/DX12 |
| `ImGui_ImplSDL2_InitForMetal()` | Initialize for Metal | Metal |
| `ImGui_ImplSDL2_InitForSDLRenderer()` | Initialize for SDL_Renderer | SDL_Renderer2 |
| `ImGui_ImplSDL2_InitForOther()` | Initialize for custom renderer | Custom |

Sources: [backends/imgui_impl_sdl2.h:31-36]()

### SDL3 Initialization API

| Function | Purpose | Renderer Backend |
|----------|---------|------------------|
| `ImGui_ImplSDL3_InitForOpenGL()` | Initialize for OpenGL/OpenGL ES | OpenGL2/OpenGL3 |
| `ImGui_ImplSDL3_InitForVulkan()` | Initialize for Vulkan | Vulkan |
| `ImGui_ImplSDL3_InitForD3D()` | Initialize for Direct3D | DX9/DX10/DX11/DX12 |
| `ImGui_ImplSDL3_InitForMetal()` | Initialize for Metal | Metal |
| `ImGui_ImplSDL3_InitForSDLRenderer()` | Initialize for SDL_Renderer | SDL_Renderer3 |
| `ImGui_ImplSDL3_InitForSDLGPU()` | Initialize for SDL_GPU | SDL_GPU |
| `ImGui_ImplSDL3_InitForOther()` | Initialize for custom renderer | Custom |

Sources: [backends/imgui_impl_sdl3.h:31-37]()

### Initialization Sequence

**ImGui_ImplSDL2_Init / ImGui_ImplSDL3_Init Flow**

```mermaid
sequenceDiagram
    participant App as Application
    participant Init as ImGui_ImplSDL2_Init() /<br/>ImGui_ImplSDL3_Init()
    participant BD as ImGui_ImplSDL2_Data /<br/>ImGui_ImplSDL3_Data
    participant IO as ImGuiIO
    participant PlatformIO as ImGuiPlatformIO
    participant SDL as SDL Functions
    
    App->>Init: SDL_Window*, SDL_Renderer*
    Init->>BD: IM_NEW(ImGui_ImplSDL_Data)()
    Init->>BD: bd->Window = window
    Init->>BD: bd->WindowID = SDL_GetWindowID(window)
    Init->>IO: io.BackendPlatformName = "imgui_impl_sdl2/3"
    Init->>IO: io.BackendFlags = ImGuiBackendFlags_HasMouseCursors | ImGuiBackendFlags_HasSetMousePos
    Init->>PlatformIO: platform_io.Platform_GetClipboardTextFn = ImGui_ImplSDL_GetClipboardText
    Init->>PlatformIO: platform_io.Platform_SetClipboardTextFn = ImGui_ImplSDL_SetClipboardText
    Init->>PlatformIO: platform_io.Platform_SetImeDataFn = ImGui_ImplSDL_PlatformSetImeData
    Init->>PlatformIO: platform_io.Platform_OpenInShellFn = SDL_OpenURL
    Init->>SDL: SDL_CreateSystemCursor() for each ImGuiMouseCursor
    Init->>BD: Store cursors in bd->MouseCursors[]
    Init->>BD: bd->GamepadMode = ImGui_ImplSDL_GamepadMode_AutoFirst
    Init->>BD: Check SDL_GetCurrentVideoDriver() for global mouse support
    Init->>BD: bd->MouseCanUseGlobalState = (driver in whitelist)
    Init->>BD: bd->MouseCaptureMode = (x11 ? EnabledAfterDrag : Enabled)
```

**Backend Capability Flags:**
- `ImGuiBackendFlags_HasMouseCursors` - Backend can change cursor shape via SDL [backends/imgui_impl_sdl2.cpp:507](), [backends/imgui_impl_sdl3.cpp:507]()
- `ImGuiBackendFlags_HasSetMousePos` - Backend can set mouse position via SDL [backends/imgui_impl_sdl2.cpp:508](), [backends/imgui_impl_sdl3.cpp:508]()
- `ImGuiBackendFlags_HasGamepad` - Dynamically updated per-frame when gamepad connected [backends/imgui_impl_sdl2.cpp:860](), [backends/imgui_impl_sdl3.cpp:876]()

Sources: [backends/imgui_impl_sdl2.cpp:481-638](), [backends/imgui_impl_sdl3.cpp:496-607]()

---

## Event Processing

### Event Type Translation Map

**SDL Event Types to ImGui Input Functions**

```mermaid
graph LR
    subgraph "SDL Events"
        MOUSE_MOTION["SDL_MOUSEMOTION /<br/>SDL_EVENT_MOUSE_MOTION"]
        MOUSE_BUTTON_DOWN["SDL_MOUSEBUTTONDOWN /<br/>SDL_EVENT_MOUSE_BUTTON_DOWN"]
        MOUSE_BUTTON_UP["SDL_MOUSEBUTTONUP /<br/>SDL_EVENT_MOUSE_BUTTON_UP"]
        MOUSE_WHEEL["SDL_MOUSEWHEEL /<br/>SDL_EVENT_MOUSE_WHEEL"]
        KEY_DOWN["SDL_KEYDOWN /<br/>SDL_EVENT_KEY_DOWN"]
        KEY_UP["SDL_KEYUP /<br/>SDL_EVENT_KEY_UP"]
        TEXT_INPUT["SDL_TEXTINPUT /<br/>SDL_EVENT_TEXT_INPUT"]
        WINDOW_ENTER["SDL_WINDOWEVENT_ENTER /<br/>SDL_EVENT_WINDOW_MOUSE_ENTER"]
        WINDOW_LEAVE["SDL_WINDOWEVENT_LEAVE /<br/>SDL_EVENT_WINDOW_MOUSE_LEAVE"]
        WINDOW_FOCUS_GAINED["SDL_WINDOWEVENT_FOCUS_GAINED /<br/>SDL_EVENT_WINDOW_FOCUS_GAINED"]
        WINDOW_FOCUS_LOST["SDL_WINDOWEVENT_FOCUS_LOST /<br/>SDL_EVENT_WINDOW_FOCUS_LOST"]
        GAMEPAD_ADDED["SDL_CONTROLLERDEVICEADDED /<br/>SDL_EVENT_GAMEPAD_ADDED"]
        GAMEPAD_REMOVED["SDL_CONTROLLERDEVICEREMOVED /<br/>SDL_EVENT_GAMEPAD_REMOVED"]
    end
    
    subgraph "ImGuiIO Functions"
        AddMousePosEvent["io.AddMousePosEvent(x, y)"]
        AddMouseButtonEvent["io.AddMouseButtonEvent(button, down)"]
        AddMouseWheelEvent["io.AddMouseWheelEvent(wheel_x, wheel_y)"]
        AddMouseSourceEvent["io.AddMouseSourceEvent(source)"]
        AddKeyEvent["io.AddKeyEvent(ImGuiKey, down)"]
        AddInputCharactersUTF8["io.AddInputCharactersUTF8(text)"]
        AddFocusEvent["io.AddFocusEvent(focused)"]
    end
    
    subgraph "Backend State"
        MouseWindowID["bd->MouseWindowID"]
        MousePendingLeaveFrame["bd->MousePendingLeaveFrame /<br/>bd->MouseLastLeaveFrame"]
        MouseButtonsDown["bd->MouseButtonsDown"]
        WantUpdateGamepadsList["bd->WantUpdateGamepadsList = true"]
    end
    
    MOUSE_MOTION --> AddMousePosEvent
    MOUSE_MOTION --> AddMouseSourceEvent
    MOUSE_BUTTON_DOWN --> AddMouseButtonEvent
    MOUSE_BUTTON_DOWN --> AddMouseSourceEvent
    MOUSE_BUTTON_DOWN --> MouseButtonsDown
    MOUSE_BUTTON_UP --> AddMouseButtonEvent
    MOUSE_BUTTON_UP --> MouseButtonsDown
    MOUSE_WHEEL --> AddMouseWheelEvent
    KEY_DOWN --> AddKeyEvent
    KEY_UP --> AddKeyEvent
    TEXT_INPUT --> AddInputCharactersUTF8
    WINDOW_ENTER --> MouseWindowID
    WINDOW_LEAVE --> MousePendingLeaveFrame
    WINDOW_LEAVE --> AddMousePosInvalid["io.AddMousePosEvent(-FLT_MAX, -FLT_MAX)"]
    WINDOW_FOCUS_GAINED --> AddFocusEvent
    WINDOW_FOCUS_LOST --> AddFocusEvent
    GAMEPAD_ADDED --> WantUpdateGamepadsList
    GAMEPAD_REMOVED --> WantUpdateGamepadsList
```

### Event Processing Function

The `ImGui_ImplSDL2_ProcessEvent()` / `ImGui_ImplSDL3_ProcessEvent()` function is the central event handler:

**ImGui_ImplSDL2_ProcessEvent Implementation:**
- Switches on `event->type` [backends/imgui_impl_sdl2.cpp:375]()
- SDL2 uses `SDL_WINDOWEVENT` with sub-type in `event.window.event` [backends/imgui_impl_sdl2.cpp:440]()
- Calls `ImGui_ImplSDL2_UpdateKeyModifiers()` before key events [backends/imgui_impl_sdl2.cpp:389]()
- Updates `bd->MouseButtonsDown` bitmask on button events [backends/imgui_impl_sdl2.cpp:409-410]()
- Returns `true` if event was handled (for `io.WantCaptureMouse`/`io.WantCaptureKeyboard`) [backends/imgui_impl_sdl2.cpp:482]()

**ImGui_ImplSDL3_ProcessEvent Implementation:**
- Switches on `event->type` (SDL3 uses individual event types) [backends/imgui_impl_sdl3.cpp:380]()
- Calls `ImGui_ImplSDL3_GetViewportForWindowID()` to filter events by window [backends/imgui_impl_sdl3.cpp:382]()
- Calls `ImGui_ImplSDL3_UpdateKeyModifiers()` before key events [backends/imgui_impl_sdl3.cpp:394]()
- Updates `bd->MouseButtonsDown` bitmask on button events [backends/imgui_impl_sdl3.cpp:414-415]()
- Returns `false` if event is for different window (multi-window support) [backends/imgui_impl_sdl3.cpp:384]()

Sources: [backends/imgui_impl_sdl2.cpp:375-483, 629-638](), [backends/imgui_impl_sdl3.cpp:380-483]()

---

## Keyboard Input Mapping

### Key Translation

Both backends provide `ImGui_ImplSDL2_KeyEventToImGuiKey()` [backends/imgui_impl_sdl2.cpp:210]() and `ImGui_ImplSDL3_KeyEventToImGuiKey()` [backends/imgui_impl_sdl3.cpp:216]() functions to translate SDL keycodes/scancodes to `ImGuiKey` values.

```mermaid
graph TB
    subgraph "SDL Key Input"
        SDL_Keycode["SDL_Keycode<br/>(SDLK_A, SDLK_RETURN, etc)"]
        SDL_Scancode["SDL_Scancode<br/>(SDL_SCANCODE_A, etc)"]
    end
    
    subgraph "Translation Function"
        KeyTranslate["ImGui_ImplSDL_KeyEventToImGuiKey()"]
        PrimarySwitch["Primary switch on keycode"]
        FallbackSwitch["Fallback switch on scancode<br/>(for OEM keys)"]
    end
    
    subgraph "ImGui Key Enum"
        ImGuiKey["ImGuiKey<br/>(ImGuiKey_A, ImGuiKey_Enter, etc)"]
        ImGuiKey_Alphanumeric["Alphanumeric keys"]
        ImGuiKey_Special["Special keys (arrows, function keys)"]
        ImGuiKey_Modifiers["Modifier keys (Ctrl, Shift, Alt, Super)"]
        ImGuiKey_OEM["OEM keys via scancode<br/>(brackets, semicolon, etc)"]
    end
    
    SDL_Keycode --> PrimarySwitch
    SDL_Scancode --> FallbackSwitch
    PrimarySwitch --> ImGuiKey_Alphanumeric
    PrimarySwitch --> ImGuiKey_Special
    PrimarySwitch --> ImGuiKey_Modifiers
    FallbackSwitch --> ImGuiKey_OEM
    
    ImGuiKey_Alphanumeric --> ImGuiKey
    ImGuiKey_Special --> ImGuiKey
    ImGuiKey_Modifiers --> ImGuiKey
    ImGuiKey_OEM --> ImGuiKey
```

**Keypad Key Handling:**
- SDL3 removed `SDLK_KP_*` keycodes, so SDL3 backend checks `SDL_SCANCODE_KP_*` first [backends/imgui_impl_sdl3.cpp:52]()
- SDL2 has both keycodes and scancodes for keypad keys [backends/imgui_impl_sdl2.cpp:210-363]()

**OEM Key Mapping:**
Both backends fall back to scancodes for OEM keys when keycode doesn't match:
- `SDL_SCANCODE_GRAVE` → `ImGuiKey_GraveAccent` [backends/imgui_impl_sdl2.cpp:330](), [backends/imgui_impl_sdl3.cpp:332]()
- `SDL_SCANCODE_MINUS` → `ImGuiKey_Minus` [backends/imgui_impl_sdl2.cpp:331](), [backends/imgui_impl_sdl3.cpp:333]()
- `SDL_SCANCODE_EQUALS` → `ImGuiKey_Equal` [backends/imgui_impl_sdl2.cpp:332](), [backends/imgui_impl_sdl3.cpp:334]()
- `SDL_SCANCODE_LEFTBRACKET` → `ImGuiKey_LeftBracket` [backends/imgui_impl_sdl2.cpp:333](), [backends/imgui_impl_sdl3.cpp:335]()
- `SDL_SCANCODE_RIGHTBRACKET` → `ImGuiKey_RightBracket` [backends/imgui_impl_sdl2.cpp:334](), [backends/imgui_impl_sdl3.cpp:336]()
- `SDL_SCANCODE_NONUSBACKSLASH` → `ImGuiKey_Oem102` [backends/imgui_impl_sdl2.cpp:335](), [backends/imgui_impl_sdl3.cpp:337]()
- `SDL_SCANCODE_BACKSLASH` → `ImGuiKey_Backslash` [backends/imgui_impl_sdl2.cpp:336](), [backends/imgui_impl_sdl3.cpp:338]()
- `SDL_SCANCODE_SEMICOLON` → `ImGuiKey_Semicolon` [backends/imgui_impl_sdl2.cpp:337](), [backends/imgui_impl_sdl3.cpp:339]()
- `SDL_SCANCODE_APOSTROPHE` → `ImGuiKey_Apostrophe` [backends/imgui_impl_sdl2.cpp:338](), [backends/imgui_impl_sdl3.cpp:340]()
- `SDL_SCANCODE_COMMA` → `ImGuiKey_Comma` [backends/imgui_impl_sdl2.cpp:339](), [backends/imgui_impl_sdl3.cpp:341]()
- `SDL_SCANCODE_PERIOD` → `ImGuiKey_Period` [backends/imgui_impl_sdl2.cpp:340](), [backends/imgui_impl_sdl3.cpp:342]()
- `SDL_SCANCODE_SLASH` → `ImGuiKey_Slash` [backends/imgui_impl_sdl2.cpp:341](), [backends/imgui_impl_sdl3.cpp:343]()

Sources: [backends/imgui_impl_sdl2.cpp:210-363](), [backends/imgui_impl_sdl3.cpp:216-365]()

---

## Mouse Input Handling

### Mouse Position Tracking

```mermaid
graph TB
    subgraph "SDL Mouse Events"
        SDL_MOTION["SDL_MOUSEMOTION /<br/>SDL_EVENT_MOUSE_MOTION"]
        SDL_GLOBAL["SDL_GetGlobalMouseState()"]
        SDL_WINDOW_ENTER["SDL_WINDOWEVENT_ENTER /<br/>SDL_EVENT_WINDOW_MOUSE_ENTER"]
        SDL_WINDOW_LEAVE["SDL_WINDOWEVENT_LEAVE /<br/>SDL_EVENT_WINDOW_MOUSE_LEAVE"]
    end
    
    subgraph "Backend State"
        MouseWindowID["bd->MouseWindowID"]
        LastValidMousePos["bd->LastValidMousePos"]
        MousePendingLeaveFrame["bd->MousePendingLeaveFrame"]
        MouseCanUseGlobalState["bd->MouseCanUseGlobalState"]
    end
    
    subgraph "ImGui Mouse State"
        AddMousePosEvent["io.AddMousePosEvent(x, y)"]
        AddMousePosInvalid["io.AddMousePosEvent(-FLT_MAX, -FLT_MAX)"]
    end
    
    SDL_MOTION -->|"Update"| AddMousePosEvent
    SDL_MOTION -->|"Save"| LastValidMousePos
    
    SDL_WINDOW_ENTER -->|"Set"| MouseWindowID
    SDL_WINDOW_ENTER -->|"Restore"| LastValidMousePos
    SDL_WINDOW_ENTER -->|"Clear (SDL2)"| MousePendingLeaveFrame
    
    SDL_WINDOW_LEAVE -->|"Clear"| MouseWindowID
    SDL_WINDOW_LEAVE -->|"Set delay (SDL3)"| MousePendingLeaveFrame
    SDL_WINDOW_LEAVE -->|"Send"| AddMousePosInvalid
    
    MouseCanUseGlobalState -->|"If true"| SDL_GLOBAL
    SDL_GLOBAL -->|"Fallback position"| AddMousePosEvent
```

**Mouse Capture Mode (SDL2 / SDL3):**
The backends provide `ImGui_ImplSDL2_SetMouseCaptureMode()` [backends/imgui_impl_sdl2.h:55]() / `ImGui_ImplSDL3_SetMouseCaptureMode()` [backends/imgui_impl_sdl3.h:52]():
- `ImGui_ImplSDL_MouseCaptureMode_Enabled` - Always use `SDL_CaptureMouse()` (default for most platforms) [backends/imgui_impl_sdl2.h:54](), [backends/imgui_impl_sdl3.h:51]()
- `ImGui_ImplSDL_MouseCaptureMode_EnabledAfterDrag` - Only capture after drag starts (default for X11) [backends/imgui_impl_sdl2.h:54](), [backends/imgui_impl_sdl3.h:51]()
- `ImGui_ImplSDL_MouseCaptureMode_Disabled` - Never capture mouse (for debugging on X11) [backends/imgui_impl_sdl2.h:54](), [backends/imgui_impl_sdl3.h:51]()

Only whitelisted video drivers support capture: windows, cocoa, x11, DIVE, VMAN. [backends/imgui_impl_sdl2.cpp:516-528](), [backends/imgui_impl_sdl3.cpp:514-524]()

**Mouse Leave Event Handling:**
- SDL2: Processes leave immediately in `bd->MouseLastLeaveFrame` [backends/imgui_impl_sdl2.cpp:700]()
- SDL3: Delays by one frame in `bd->MousePendingLeaveFrame` to work around window detachment timing issues [backends/imgui_impl_sdl3.cpp:708]()

**Mouse Source Detection:**
Both backends check `event.motion.which == SDL_TOUCH_MOUSEID` to distinguish:
- `ImGuiMouseSource_Mouse` - Regular mouse (default) [backends/imgui_impl_sdl2.cpp:660](), [backends/imgui_impl_sdl3.cpp:664]()
- `ImGuiMouseSource_TouchScreen` - Touch input detected [backends/imgui_impl_sdl2.cpp:660](), [backends/imgui_impl_sdl3.cpp:664]()

Sources: [backends/imgui_impl_sdl2.cpp:157-158, 516-542, 641-842](), [backends/imgui_impl_sdl3.cpp:128, 521-532, 645-861]()

---

## Mouse Cursor Management

### Cursor Creation and Selection

```mermaid
graph TB
    subgraph "Initialization"
        CreateCursors["Create SDL_SystemCursor<br/>for each ImGuiMouseCursor"]
        StoreCursors["Store in bd->MouseCursors array"]
    end
    
    subgraph "Per-Frame Update"
        GetMouseCursor["ImGui::GetMouseCursor()"]
        CheckChange["Compare with bd->MouseLastCursor"]
        SDL_ShowCursor["SDL_ShowCursor() / SDL_SetCursor()"]
    end
    
    subgraph "Cursor Types"
        Arrow["ImGuiMouseCursor_Arrow<br/>→ SDL_SYSTEM_CURSOR_DEFAULT"]
        TextInput["ImGuiMouseCursor_TextInput<br/>→ SDL_SYSTEM_CURSOR_TEXT"]
        ResizeAll["ImGuiMouseCursor_ResizeAll<br/>→ SDL_SYSTEM_CURSOR_MOVE"]
        ResizeNS["ImGuiMouseCursor_ResizeNS<br/>→ SDL_SYSTEM_CURSOR_NS_RESIZE"]
        ResizeEW["ImGuiMouseCursor_ResizeEW<br/>→ SDL_SYSTEM_CURSOR_EW_RESIZE"]
        ResizeNESW["ImGuiMouseCursor_ResizeNESW<br/>→ SDL_SYSTEM_CURSOR_NESW_RESIZE"]
        ResizeNWSE["ImGuiMouseCursor_NWSE<br/>→ SDL_SYSTEM_CURSOR_NWSE_RESIZE"]
        Hand["ImGuiMouseCursor_Hand<br/>→ SDL_SYSTEM_CURSOR_POINTER"]
        Wait["ImGuiMouseCursor_Wait<br/>→ SDL_SYSTEM_CURSOR_WAIT"]
        Progress["ImGuiMouseCursor_Progress<br/>→ SDL_SYSTEM_CURSOR_PROGRESS"]
        NotAllowed["ImGuiMouseCursor_NotAllowed<br/>→ SDL_SYSTEM_CURSOR_NOT_ALLOWED"]
    end
    
    CreateCursors --> StoreCursors
    
    GetMouseCursor --> CheckChange
    CheckChange -->|"Changed"| SDL_ShowCursor
    
    SDL_ShowCursor --> Arrow
    SDL_ShowCursor --> TextInput
    SDL_ShowCursor --> ResizeAll
    SDL_ShowCursor --> ResizeNS
    SDL_ShowCursor --> ResizeEW
    SDL_ShowCursor --> ResizeNESW
    SDL_ShowCursor --> ResizeNWSE
    SDL_ShowCursor --> Hand
    SDL_ShowCursor --> Wait
    SDL_ShowCursor --> Progress
    SDL_ShowCursor --> NotAllowed
```

**Cursor Update Optimization:**
Both backends cache `bd->MouseLastCursor` and only call SDL cursor functions when cursor changes, avoiding repeated `SDL_SetCursor()` calls which can be expensive (especially on macOS with SDL 2.0.22+). [backends/imgui_impl_sdl2.cpp:785-786](), [backends/imgui_impl_sdl3.cpp:793-794]()

**Hidden Cursor Handling:**
- When `io.MouseDrawCursor == true` or `cursor == ImGuiMouseCursor_None`:
  - SDL2: `SDL_ShowCursor(SDL_DISABLE)` [backends/imgui_impl_sdl2.cpp:790]()
  - SDL3: `SDL_HideCursor()` [backends/imgui_impl_sdl3.cpp:798]()
- When showing cursor:
  - SDL2: `SDL_ShowCursor(SDL_ENABLE)` then `SDL_SetCursor()` [backends/imgui_impl_sdl2.cpp:795-796]()
  - SDL3: `SDL_SetCursor()` then `SDL_ShowCursor()` [backends/imgui_impl_sdl3.cpp:803-804]()

Sources: [backends/imgui_impl_sdl2.cpp:544-555, 785-806](), [backends/imgui_impl_sdl3.cpp:545-555, 793-815]()

---

## Gamepad Support

### Gamepad Mode Configuration

Both backends support three gamepad modes via `ImGui_ImplSDL2_SetGamepadMode()` [backends/imgui_impl_sdl2.h:48]() / `ImGui_ImplSDL3_SetGamepadMode()` [backends/imgui_impl_sdl3.h:45]():

| Mode | Description |
|------|-------------|
| `ImGui_ImplSDL_GamepadMode_AutoFirst` | Automatically use first connected gamepad (default) |
| `ImGui_ImplSDL_GamepadMode_AutoAll` | Merge input from all connected gamepads |
| `ImGui_ImplSDL_GamepadMode_Manual` | Application manually passes gamepad pointers |

Sources: [backends/imgui_impl_sdl2.h:47-48](), [backends/imgui_impl_sdl3.h:44-45]()

### Gamepad Update Flow

```mermaid
sequenceDiagram
    participant NewFrame as ImGui_ImplSDL_NewFrame()
    participant Update as UpdateGamepads()
    participant SDL as SDL_Gamepad / SDL_GameController
    participant IO as ImGuiIO
    
    NewFrame->>Update: Called every frame
    
    alt WantUpdateGamepadsList == true
        Update->>SDL: SDL_GetGamepads() / SDL_GameControllers()
        SDL-->>Update: Array of gamepad handles
        Update->>Update: Store in bd->Gamepads vector
        Update->>Update: WantUpdateGamepadsList = false
    end
    
    alt GamepadMode == AutoFirst or AutoAll
        loop For each gamepad
            Update->>SDL: SDL_GetGamepadState() / SDL_GameControllerGetButton()
            SDL-->>Update: Button/axis state
            Update->>IO: io.AddKeyEvent(ImGuiKey_Gamepad*)
            Update->>IO: io.AddKeyAnalogEvent(ImGuiKey_Gamepad*)
        end
    end
    
    Update->>IO: Set/Clear ImGuiBackendFlags_HasGamepad
```

Sources: [backends/imgui_impl_sdl2.cpp:831-941](), [backends/imgui_impl_sdl3.cpp:850-890]()

### Gamepad Button/Axis Mapping

**SDL2 Mapping (SDL_GameController):**
```
SDL_CONTROLLER_BUTTON_A           → ImGuiKey_GamepadFaceDown
SDL_CONTROLLER_BUTTON_B           → ImGuiKey_GamepadFaceRight
SDL_CONTROLLER_BUTTON_X           → ImGuiKey_GamepadFaceLeft
SDL_CONTROLLER_BUTTON_Y           → ImGuiKey_GamepadFaceUp
SDL_CONTROLLER_BUTTON_DPAD_LEFT   → ImGuiKey_GamepadDpadLeft
SDL_CONTROLLER_BUTTON_DPAD_RIGHT  → ImGuiKey_GamepadDpadRight
SDL_CONTROLLER_BUTTON_DPAD_UP     → ImGuiKey_GamepadDpadUp
SDL_CONTROLLER_BUTTON_DPAD_DOWN   → ImGuiKey_GamepadDpadDown
SDL_CONTROLLER_BUTTON_LEFTSHOULDER → ImGuiKey_GamepadL1
SDL_CONTROLLER_BUTTON_RIGHTSHOULDER → ImGuiKey_GamepadR1
SDL_CONTROLLER_BUTTON_LEFTSTICK   → ImGuiKey_GamepadL3
SDL_CONTROLLER_BUTTON_RIGHTSTICK  → ImGuiKey_GamepadR3
SDL_CONTROLLER_BUTTON_START       → ImGuiKey_GamepadStart
SDL_CONTROLLER_BUTTON_BACK        → ImGuiKey_GamepadBack

SDL_CONTROLLER_AXIS_LEFTX/LEFTY   → ImGuiKey_GamepadLStick*
SDL_CONTROLLER_AXIS_RIGHTX/RIGHTY → ImGuiKey_GamepadRStick*
SDL_CONTROLLER_AXIS_TRIGGERLEFT   → ImGuiKey_GamepadL2
SDL_CONTROLLER_AXIS_TRIGGERRIGHT  → ImGuiKey_GamepadR2
```
Sources: [backends/imgui_impl_sdl2.cpp:870-910]()

**SDL3 Mapping (SDL_Gamepad):**
SDL3 uses similar mapping but with renamed SDL constants:
```
SDL_GAMEPAD_BUTTON_SOUTH  → ImGuiKey_GamepadFaceDown
SDL_GAMEPAD_BUTTON_EAST   → ImGuiKey_GamepadFaceRight
SDL_GAMEPAD_BUTTON_WEST   → ImGuiKey_GamepadFaceLeft
SDL_GAMEPAD_BUTTON_NORTH  → ImGuiKey_GamepadFaceUp
(etc.)
```
Sources: [backends/imgui_impl_sdl3.cpp:886-890]()

**Analog Value Normalization:**
Analog sticks and triggers are normalized to [0.0, 1.0] range with deadzone handling. The backends check for values > 0.1 before considering the input active. [backends/imgui_impl_sdl2.cpp:912-913](), [backends/imgui_impl_sdl3.cpp:890]()

Sources: [backends/imgui_impl_sdl2.cpp:831-941](), [backends/imgui_impl_sdl3.cpp:850-890]()

---

## IME (Input Method Editor) Support

### SDL2 IME

SDL2 provides basic IME support through `SDL_SetTextInputRect()`:

```mermaid
graph LR
    subgraph "ImGui Core"
        PlatformSetImeData["platform_io.Platform_SetImeDataFn"]
        ImeData["ImGuiPlatformImeData"]
    end
    
    subgraph "SDL2 Backend"
        SDL2_SetIme["ImGui_ImplSDL2_PlatformSetImeData()"]
    end
    
    subgraph "SDL2 Library"
        SDL_SetTextInputRect["SDL_SetTextInputRect()"]
    end
    
    PlatformSetImeData -->|"Called by ImGui"| SDL2_SetIme
    SDL2_SetIme -->|"data->WantVisible"| SDL_SetTextInputRect
    ImeData -->|"InputPos, InputLineHeight"| SDL2_SetIme
    SDL_SetTextInputRect -->|"Position IME window"| SDL2_Library["SDL2 shows IME window at position"]
```

**Note:** SDL2 requires `SDL_SetHint(SDL_HINT_IME_SHOW_UI, "1")` before window creation to enable native IME UI. [backends/imgui_impl_sdl2.cpp:12]()

Sources: [backends/imgui_impl_sdl2.cpp:191-202]()

### SDL3 IME

SDL3 has improved IME support with `SDL_StartTextInput()` / `SDL_StopTextInput()` lifecycle management:

```mermaid
sequenceDiagram
    participant Core as ImGui Core
    participant Backend as SDL3 Backend
    participant SDL as SDL3 Library
    
    Core->>Backend: Platform_SetImeDataFn(data)
    Backend->>Backend: Store in bd->ImeData
    Backend->>Backend: Set bd->ImeDirty = true
    
    Note over Backend: Later in frame...
    Backend->>Backend: ImGui_ImplSDL3_UpdateIme()
    
    alt IME should stop
        Backend->>SDL: SDL_StopTextInput(bd->ImeWindow)
        Backend->>Backend: bd->ImeWindow = nullptr
    end
    
    alt IME should start or update
        Backend->>SDL: SDL_GetKeyboardFocus()
        SDL-->>Backend: SDL_Window* window
        
        alt WantVisible == true
            Backend->>SDL: SDL_SetTextInputArea(window, rect)
        end
        
        alt Not already active
            Backend->>SDL: SDL_StartTextInput(window)
            Backend->>Backend: bd->ImeWindow = window
        end
    end
```

**WantTextInput Support:**
SDL3 backend honors `ImGuiPlatformImeData->WantTextInput` to call `SDL_StartTextInput()` even when IME is not visible, supporting text input without visible IME popup. [backends/imgui_impl_sdl3.cpp:31]()

**Per-Window Tracking:**
SDL3 backend tracks which window has IME active (`bd->ImeWindow`) and properly stops/restarts IME when keyboard focus changes windows. [backends/imgui_impl_sdl3.cpp:112]()

Sources: [backends/imgui_impl_sdl3.cpp:169-207]()

---

## Clipboard Support

Both backends implement clipboard functions via SDL's clipboard API:

```mermaid
graph TB
    subgraph "ImGui Core"
        GetClipboard["platform_io.Platform_GetClipboardTextFn"]
        SetClipboard["platform_io.Platform_SetClipboardTextFn"]
    end
    
    subgraph "SDL Backend"
        GetImpl["ImGui_ImplSDL_GetClipboardText()"]
        SetImpl["ImGui_ImplSDL_SetClipboardText()"]
        ClipboardCache["bd->ClipboardTextData"]
    end
    
    subgraph "SDL API"
        SDL_GetClipboardText["SDL_GetClipboardText()"]
        SDL_SetClipboardText["SDL_SetClipboardText()"]
        SDL_free["SDL_free()"]
    end
    
    GetClipboard --> GetImpl
    GetImpl -->|"Free previous"| ClipboardCache
    GetImpl --> SDL_GetClipboardText
    SDL_GetClipboardText -->|"Allocates string"| ClipboardCache
    ClipboardCache -->|"Return pointer"| GetImpl
    
    SetClipboard --> SetImpl
    SetImpl --> SDL_SetClipboardText
```

**Memory Management:**
- SDL2: `SDL_GetClipboardText()` returns allocated memory that must be freed with `SDL_free()` [backends/imgui_impl_sdl2.cpp:179]()
- SDL3: Same memory management model [backends/imgui_impl_sdl3.cpp:152]()
- Backend caches the pointer in `bd->ClipboardTextData` and frees it on next call or shutdown [backends/imgui_impl_sdl2.cpp:145](), [backends/imgui_impl_sdl3.cpp:110]()

**SDL_free Requirement:**
Both backends must use `SDL_free()` (not standard `free()`) because SDL may use custom memory allocators. [backends/imgui_impl_sdl2.cpp:179](), [backends/imgui_impl_sdl3.cpp:152]()

Sources: [backends/imgui_impl_sdl2.cpp:176-188](), [backends/imgui_impl_sdl3.cpp:149-161]()

---

## Platform Handlers

Both backends register platform-specific functions in `ImGuiPlatformIO`:

| Handler | SDL2/SDL3 Function | Purpose |
|---------|-------------------|---------|
| `Platform_GetClipboardTextFn` | `ImGui_ImplSDL_GetClipboardText()` | Read clipboard text |
| `Platform_SetClipboardTextFn` | `ImGui_ImplSDL_SetClipboardText()` | Write clipboard text |
| `Platform_SetImeDataFn` | `ImGui_ImplSDL_PlatformSetImeData()` | Position IME window |
| `Platform_OpenInShellFn` | `SDL_OpenURL()` | Open URL in browser |

**SDL_OpenURL:**
Both backends use `SDL_OpenURL()` (SDL 2.0.14+ / SDL3) to implement `Platform_OpenInShellFn`, allowing `ImGui::SetClipboardText()` with special URL syntax to open browsers. [backends/imgui_impl_sdl2.cpp:40](), [backends/imgui_impl_sdl3.cpp:39]()

Sources: [backends/imgui_impl_sdl2.cpp:567-578](), [backends/imgui_impl_sdl3.cpp:526-530]()

---

## Key Differences Between SDL2 and SDL3

### API Changes

| Feature | SDL2 | SDL3 |
|---------|------|------|
| **Event enum prefix** | `SDL_*` (e.g., `SDL_MOUSEMOTION`) | `SDL_EVENT_*` (e.g., `SDL_EVENT_MOUSE_MOTION`) [backends/imgui_impl_sdl3.cpp:55]() |
| **Window events** | `SDL_WINDOWEVENT` with `event.window.event` | Individual event types (e.g., `SDL_EVENT_WINDOW_FOCUS_GAINED`) [backends/imgui_impl_sdl3.cpp:55]() |
| **Gamepad API** | `SDL_GameController*` | `SDL_Gamepad*` [backends/imgui_impl_sdl3.cpp:42]() |
| **Cursor API** | `SDL_ShowCursor(SDL_ENABLE/DISABLE)` | `SDL_ShowCursor() / SDL_HideCursor()` [backends/imgui_impl_sdl3.cpp:56]() |
| **Window ID** | `Uint32 SDL_GetWindowID(SDL_Window*)` | Same, but preferred over window pointers [backends/imgui_impl_sdl3.cpp:47]() |
| **Time** | `Uint64` for ticks | Same |
| **IME** | `SDL_SetTextInputRect()` only | `SDL_StartTextInput() / SDL_StopTextInput() + SDL_SetTextInputArea()` [backends/imgui_impl_sdl3.cpp:53-54]() |
| **Keypad keycodes** | Individual `SDLK_KP_*` codes | Removed; use scancodes [backends/imgui_impl_sdl3.cpp:52]() |
| **Display scale** | `SDL_GetDisplayDPI()` calculation | `SDL_GetDisplayContentScale()` (direct) [backends/imgui_impl_sdl3.cpp:29]() |

### Behavioral Differences

**Window ID Storage:**
- SDL2: Backend stores `SDL_Window*` pointer directly [backends/imgui_impl_sdl2.cpp:142]()
- SDL3: Backend prefers storing `SDL_WindowID` (Uint32) in viewport handles for better multi-window support [backends/imgui_impl_sdl3.cpp:47]()

**IME Lifecycle:**
- SDL2: Simple `SDL_SetTextInputRect()` call when IME is visible [backends/imgui_impl_sdl2.cpp:198]()
- SDL3: Full lifecycle with `SDL_StartTextInput()` / `SDL_StopTextInput()` and per-window tracking [backends/imgui_impl_sdl3.cpp:190-207]()

**Mouse Leave Handling:**
- SDL2: Processes leave event immediately [backends/imgui_impl_sdl2.cpp:700]()
- SDL3: Delays leave event by one frame (`MousePendingLeaveFrame`) to work around potential timing issues [backends/imgui_impl_sdl3.cpp:708]()

**Keypad Key Mapping:**
- SDL2: Checks keycode first [backends/imgui_impl_sdl2.cpp:210]()
- SDL3: Must check scancode first since keypad keycodes were removed [backends/imgui_impl_sdl3.cpp:216]()

**Content Scale:**
- SDL2: Calculate from DPI using `ImGui_ImplSDL2_GetContentScaleForDisplay()` [backends/imgui_impl_sdl2.cpp:942]()
- SDL3: Direct `SDL_GetDisplayContentScale()` call [backends/imgui_impl_sdl3.cpp:29]()

### Migration Considerations

When migrating from SDL2 to SDL3:

1. **Update event handling:** Change event type names from `SDL_*` to `SDL_EVENT_*` [backends/imgui_impl_sdl3.cpp:55]()
2. **Update window events:** Replace `SDL_WINDOWEVENT` switch with individual event types [backends/imgui_impl_sdl3.cpp:55]()
3. **Update gamepad API:** Change `SDL_GameController*` to `SDL_Gamepad*` and update function names [backends/imgui_impl_sdl3.cpp:42]()
4. **Update cursor API:** Replace `SDL_ShowCursor(SDL_ENABLE/DISABLE)` with `SDL_ShowCursor() / SDL_HideCursor()` [backends/imgui_impl_sdl3.cpp:56]()
5. **Update IME handling:** Add `SDL_StartTextInput() / SDL_StopTextInput()` lifecycle if needed [backends/imgui_impl_sdl3.cpp:53-54]()
6. **Update keycode handling:** For keypad keys, check scancodes first [backends/imgui_impl_sdl3.cpp:52]()
7. **Update DPI/scaling:** Use `SDL_GetDisplayContentScale()` instead of DPI calculations [backends/imgui_impl_sdl3.cpp:29]()

Sources: [backends/imgui_impl_sdl2.cpp](), [backends/imgui_impl_sdl3.cpp]()

---

## Integration Example Pattern

### Typical Application Structure

```mermaid
sequenceDiagram
    participant App as main()
    participant SDL as SDL
    participant Platform as ImGui_ImplSDL3
    participant Renderer as Renderer Backend
    participant ImGui as ImGui::*
    
    App->>SDL: SDL_Init()
    App->>SDL: SDL_CreateWindow()
    App->>SDL: Create graphics context
    App->>ImGui: ImGui::CreateContext()
    App->>Platform: ImGui_ImplSDL3_InitForOpenGL()
    App->>Renderer: ImGui_ImplOpenGL3_Init()
    
    loop Main Loop
        App->>SDL: SDL_PollEvent(&event)
        SDL-->>App: SDL_Event
        App->>Platform: ImGui_ImplSDL3_ProcessEvent(&event)
        
        App->>Renderer: ImGui_Impl*_NewFrame()
        App->>Platform: ImGui_ImplSDL3_NewFrame()
        App->>ImGui: ImGui::NewFrame()
        
        App->>ImGui: ImGui::Begin/End/Widgets...
        
        App->>ImGui: ImGui::Render()
        ImGui-->>App: ImDrawData*
        App->>Renderer: ImGui_Impl*_RenderDrawData(draw_data)
        App->>SDL: SDL_GL_SwapWindow() or equivalent
    end
    
    App->>Renderer: ImGui_Impl*_Shutdown()
    App->>Platform: ImGui_ImplSDL3_Shutdown()
    App->>ImGui: ImGui::DestroyContext()
    App->>SDL: Cleanup SDL resources
```

**Key Points:**
1. Initialize SDL before ImGui
2. Create Dear ImGui context before backend initialization
3. Initialize platform backend, then renderer backend
4. In event loop: process events → NewFrame → build UI → Render
5. Call NewFrame in order: renderer, platform, then ImGui
6. Shutdown in reverse order: renderer, platform, then ImGui context

Sources: [examples/imgui_examples.sln:32](), [examples/imgui_examples.sln:24]()

---

## Content Scale and DPI Handling

### DPI and Content Scale Helpers

**SDL2: ImGui_ImplSDL2_GetContentScaleForDisplay()**

```mermaid
graph TB
    GetScale["ImGui_ImplSDL2_GetContentScaleForDisplay(display_index)"]
    CheckPlatform["Check platform"]
    Emscripten["Emscripten/Android/iOS"]
    SDL_GetDisplayDPI["SDL_GetDisplayDPI(display_index, &ddpi, NULL, NULL)"]
    Calculate["scale = ddpi / 96.0f"]
    ReturnOne["return 1.0f"]
    ReturnScale["return scale"]
    
    GetScale --> CheckPlatform
    CheckPlatform -->|"Special platforms"| Emscripten
    CheckPlatform -->|"Other platforms"| SDL_GetDisplayDPI
    Emscripten --> ReturnOne
    SDL_GetDisplayDPI -->|"SDL_GetDisplayDPI() == 0"| Calculate
    Calculate --> ReturnScale
    SDL_GetDisplayDPI -->|"Failed"| ReturnOne
```
Sources: [backends/imgui_impl_sdl2.cpp:942-962]()

**SDL3: Direct Content Scale**

SDL3 provides `SDL_GetDisplayContentScale(SDL_DisplayID)` which returns the content scale factor directly. No DPI calculation needed. [backends/imgui_impl_sdl3.cpp:29]()

**Platform Behavior:**
- **Emscripten/Android/iOS:** Return 1.0f (platforms handle scaling internally) [backends/imgui_impl_sdl2.cpp:32](), [backends/imgui_impl_sdl3.cpp:62]()
- **macOS:** SDL3 uses `SDL_GetWindowDisplayScale()` for per-window scale (more reliable during resolution changes) [backends/imgui_impl_sdl3.cpp:29]()
- **Wayland:** Always returns 1.0 (Wayland limitation) [backends/imgui_impl_sdl2.cpp:31]()
- **X11:** Framebuffer scale always 1.0 [backends/imgui_impl_glfw.cpp:39]()
- **Windows:** Returns system DPI scale [backends/imgui_impl_win32.cpp:63]()

**Usage:**
```cpp
// SDL2
float scale = ImGui_ImplSDL2_GetContentScaleForDisplay(display_index);

// SDL3  
SDL_DisplayID display = SDL_GetPrimaryDisplay();
float scale = SDL_GetDisplayContentScale(display);

// Apply scale
ImGuiStyle& style = ImGui::GetStyle();
style.ScaleAllSizes(scale);
style.FontScaleDpi = scale;
```

Sources: [backends/imgui_impl_sdl2.cpp:942-962](), [backends/imgui_impl_sdl3.h:42-43]()

---

## Backend Flags and Capabilities

Both backends set the following flags in `io.BackendFlags`:

| Flag | When Set | Purpose |
|------|----------|---------|
| `ImGuiBackendFlags_HasMouseCursors` | Always (initialization) | Backend can change mouse cursor shape [backends/imgui_impl_sdl2.cpp:507](), [backends/imgui_impl_sdl3.cpp:507]() |
| `ImGuiBackendFlags_HasSetMousePos` | Always (initialization) | Backend can honor `io.WantSetMousePos` [backends/imgui_impl_sdl2.cpp:508](), [backends/imgui_impl_sdl3.cpp:508]() |
| `ImGuiBackendFlags_HasGamepad` | Dynamically (per-frame) | At least one gamepad is connected and readable [backends/imgui_impl_sdl2.cpp:860](), [backends/imgui_impl_sdl3.cpp:876]() |

**Dynamic Gamepad Flag:**
The `ImGuiBackendFlags_HasGamepad` flag is set/cleared every frame in `ImGui_ImplSDL_UpdateGamepads()` based on whether any gamepads are connected and responding. [backends/imgui_impl_sdl2.cpp:860-863](), [backends/imgui_impl_sdl3.cpp:876-881]()

Sources: [backends/imgui_impl_sdl2.cpp:507-509, 860-863](), [backends/imgui_impl_sdl3.cpp:507-508, 876-881]()

---

## Platform-Specific Considerations

### Global Mouse State Whitelist

Both backends maintain a whitelist of video drivers that support `SDL_GetGlobalMouseState()` and `SDL_CaptureMouse()`:

**Supported drivers:**
- `windows` [backends/imgui_impl_sdl2.cpp:520](), [backends/imgui_impl_sdl3.cpp:518]()
- `cocoa` [backends/imgui_impl_sdl2.cpp:521](), [backends/imgui_impl_sdl3.cpp:519]()
- `x11` [backends/imgui_impl_sdl2.cpp:522](), [backends/imgui_impl_sdl3.cpp:520]()
- `DIVE` (OS/2) [backends/imgui_impl_sdl2.cpp:523](), [backends/imgui_impl_sdl3.cpp:521]()
- `VMAN` (QNX) [backends/imgui_impl_sdl2.cpp:524](), [backends/imgui_impl_sdl3.cpp:522]()

**Unsupported platforms:**
- `wayland` - No global mouse state [backends/imgui_impl_sdl2.cpp:31]()
- `rpi` - Raspberry Pi [backends/imgui_impl_sdl2.cpp:525](), [backends/imgui_impl_sdl3.cpp:523]()
- `android` - Touch-only [backends/imgui_impl_sdl2.cpp:32](), [backends/imgui_impl_sdl3.cpp:62]()
- `emscripten` - Web platform limitations [backends/imgui_impl_sdl2.cpp:42](), [backends/imgui_impl_sdl3.cpp:41]()
- `iOS` - Touch-only [backends/imgui_impl_sdl2.cpp:62](), [backends/imgui_impl_sdl3.cpp:62]()
- `amigaos4` - Legacy platform [backends/imgui_impl_sdl2.cpp:526](), [backends/imgui_impl_sdl3.cpp:524]()

When `bd->MouseCanUseGlobalState` is false, the backend relies only on SDL event-based mouse tracking. [backends/imgui_impl_sdl2.cpp:528](), [backends/imgui_impl_sdl3.cpp:524]()

Sources: [backends/imgui_impl_sdl2.cpp:516-528](), [backends/imgui_impl_sdl3.cpp:514-524]()

### Platform Hints

**SDL2 Hints:**
```cpp
SDL_SetHint(SDL_HINT_IME_SHOW_UI, "1");           // Enable IME UI
SDL_SetHint(SDL_HINT_MOUSE_FOCUS_CLICKTHROUGH, "1"); // Allow focus-gaining click
SDL_SetHint(SDL_HINT_MOUSE_AUTO_CAPTURE, "0");   // Disable auto-capture
```
Sources: [backends/imgui_impl_sdl2.cpp:12, 554-578]()

**SDL3 Hints:**
```cpp
SDL_SetHint(SDL_HINT_MOUSE_FOCUS_CLICKTHROUGH, "1");
SDL_SetHint(SDL_HINT_MOUSE_AUTO_CAPTURE, "0");
```
Sources: [backends/imgui_impl_sdl3.cpp:549-566]()

These hints should be set before `SDL_CreateWindow()` for proper behavior.

Sources: [backends/imgui_impl_sdl2.cpp:554-578](), [backends/imgui_impl_sdl3.cpp:549-566]()

---

## Multi-Context Support

Both backends support multiple Dear ImGui contexts, though this is not well-tested:

**Implementation:**
- Backend data stored in `io.BackendPlatformUserData` [backends/imgui_impl_sdl2.cpp:169](), [backends/imgui_impl_sdl3.cpp:139]()
- Each context has its own `ImGui_ImplSDL_Data` structure [backends/imgui_impl_sdl2.cpp:169](), [backends/imgui_impl_sdl3.cpp:139]()
- Shared resources (mouse cursors, gamepads) may have issues with multi-context

**Recommendation:**
Use docking branch with multi-viewport (single ImGui context + multiple windows) instead of multiple ImGui contexts.

**Context Retrieval:**
```cpp
static ImGui_ImplSDL_Data* ImGui_ImplSDL_GetBackendData()
{
    return ImGui::GetCurrentContext() 
        ? (ImGui_ImplSDL_Data*)ImGui::GetIO().BackendPlatformUserData 
        : nullptr;
}
```
Sources: [backends/imgui_impl_sdl2.cpp:166-173](), [backends/imgui_impl_sdl3.cpp:136-143]()

Sources: [backends/imgui_impl_sdl2.cpp:166-173](), [backends/imgui_impl_sdl3.cpp:136-143]()

---

