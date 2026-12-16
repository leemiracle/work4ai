<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page Win32 Backend · fetched 2026-11-12 -->

# Win32 Backend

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

The Win32 Backend (`imgui_impl_win32.cpp/h`) is a platform backend that provides Windows-specific windowing, input handling, and OS integration for Dear ImGui. It translates Windows messages (WM_* events) into Dear ImGui input events and manages platform-specific features like DPI awareness, mouse cursors, and clipboard access.

This backend handles **platform concerns only**—it must be paired with a renderer backend (DirectX 9/10/11/12, OpenGL, Vulkan) to draw the UI. For examples combining Win32 with various renderers, see [5.2.2](#5.2.2). For the broader backend architecture, see [Backend Architecture](#3.1).

**Key Features:**
- Native Win32 window message handling via `WndProc`
- Keyboard and mouse input with source discrimination (Mouse/TouchScreen/Pen)
- XInput-based gamepad support with dynamic DLL loading
- Per-monitor DPI awareness helpers
- Mouse cursor shape management
- Clipboard support (built into Dear ImGui core for Win32)

Sources: [backends/imgui_impl_win32.cpp:4-9]()

---

## Architecture Overview

The Win32 backend operates as an intermediary between Windows and Dear ImGui's input system. It installs itself into the application's message processing loop and translates Windows messages into Dear ImGui events.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application main()"]
        WndProc["Application WndProc"]
    end
    
    subgraph "Win32 Backend"
        Init["ImGui_ImplWin32_Init()"]
        NewFrame["ImGui_ImplWin32_NewFrame()"]
        MsgHandler["ImGui_ImplWin32_WndProc()"]
        BackendData["ImGui_ImplWin32_Data"]
    end
    
    subgraph "Input Processing"
        KeyHandler["ImGui_ImplWin32_KeyEventToImGuiKey()"]
        MouseUpdate["ImGui_ImplWin32_UpdateMouseData()"]
        GamepadUpdate["ImGui_ImplWin32_UpdateGamepads()"]
        KeyMods["ImGui_ImplWin32_UpdateKeyModifiers()"]
    end
    
    subgraph "Dear ImGui Core"
        IO["ImGuiIO"]
        AddKeyEvent["io.AddKeyEvent()"]
        AddMouseEvent["io.AddMouseButtonEvent()"]
        AddMousePos["io.AddMousePosEvent()"]
    end
    
    subgraph "Windows OS"
        WinMsgs["WM_KEYDOWN<br/>WM_MOUSEMOVE<br/>WM_LBUTTONDOWN<br/>WM_MOUSEWHEEL<br/>etc."]
        XInput["XInput DLL<br/>XInputGetState()"]
        QueryPerf["QueryPerformanceCounter()"]
    end
    
    App -->|"1. Initialize"| Init
    Init --> BackendData
    
    WinMsgs --> WndProc
    WndProc -->|"2. Forward messages"| MsgHandler
    
    MsgHandler --> KeyHandler
    MsgHandler --> KeyMods
    KeyHandler --> AddKeyEvent
    
    App -->|"3. Each frame"| NewFrame
    NewFrame --> MouseUpdate
    NewFrame --> GamepadUpdate
    NewFrame --> QueryPerf
    
    MouseUpdate --> AddMousePos
    GamepadUpdate --> XInput
    GamepadUpdate --> AddMouseEvent
    
    AddKeyEvent --> IO
    AddMouseEvent --> IO
    AddMousePos --> IO
```

Sources: [backends/imgui_impl_win32.cpp:1-430]()

---

## Backend Data Structure

All backend state is encapsulated in `ImGui_ImplWin32_Data`, stored in `io.BackendPlatformUserData`. This allows multiple Dear ImGui contexts to coexist (though not well-tested).

```mermaid
classDiagram
    class ImGui_ImplWin32_Data {
        +HWND hWnd
        +HWND MouseHwnd
        +int MouseTrackedArea
        +int MouseButtonsDown
        +INT64 Time
        +INT64 TicksPerSecond
        +ImGuiMouseCursor LastMouseCursor
        +UINT32 KeyboardCodePage
        +bool HasGamepad
        +bool WantUpdateHasGamepad
        +HMODULE XInputDLL
        +PFN_XInputGetCapabilities XInputGetCapabilities
        +PFN_XInputGetState XInputGetState
    }
    
    class ImGuiIO {
        +void* BackendPlatformUserData
        +const char* BackendPlatformName
        +ImGuiBackendFlags BackendFlags
        +ImVec2 DisplaySize
        +float DeltaTime
    }
    
    ImGuiIO --> ImGui_ImplWin32_Data : stores pointer
```

| Field | Purpose |
|-------|---------|
| `hWnd` | Main window handle |
| `MouseHwnd` | Window currently tracking mouse (for WM_MOUSELEAVE) |
| `MouseTrackedArea` | 0=not tracked, 1=client area, 2=non-client area |
| `MouseButtonsDown` | Bitmask of currently pressed mouse buttons |
| `Time`, `TicksPerSecond` | High-resolution timer for `io.DeltaTime` |
| `LastMouseCursor` | Cache to avoid redundant cursor changes |
| `KeyboardCodePage` | For MBCS (non-Unicode) window character conversion |
| `XInputDLL`, `XInputGetCapabilities`, `XInputGetState` | Dynamically loaded XInput functions |
| `HasGamepad`, `WantUpdateHasGamepad` | Gamepad availability tracking |

Sources: [backends/imgui_impl_win32.cpp:113-133]()

---

## Initialization and Shutdown

### Initialization

The backend provides two initialization variants:

```mermaid
graph LR
    App["Application"]
    InitGeneral["ImGui_ImplWin32_Init(hwnd)"]
    InitOpenGL["ImGui_ImplWin32_InitForOpenGL(hwnd)"]
    InitEx["ImGui_ImplWin32_InitEx(hwnd, platform_has_own_dc)"]
    
    App -->|"Most renderers"| InitGeneral
    App -->|"OpenGL only"| InitOpenGL
    InitGeneral --> InitEx
    InitOpenGL --> InitEx
    
    InitEx -->|"Creates"| BackendData["ImGui_ImplWin32_Data"]
    InitEx -->|"Loads"| XInputDLL["XInput DLL<br/>(xinput1_4.dll, etc.)"]
    InitEx -->|"Sets"| Flags["io.BackendFlags<br/>HasMouseCursors<br/>HasSetMousePos"]
```

**`ImGui_ImplWin32_Init(void* hwnd)`**  
Standard initialization for most renderers (DirectX, Vulkan). [backends/imgui_impl_win32.h:24]()

**`ImGui_ImplWin32_InitForOpenGL(void* hwnd)`**  
OpenGL-specific initialization. OpenGL requires windows with `CS_OWNDC` class style, so this passes `platform_has_own_dc=true` internally. [backends/imgui_impl_win32.h:25]()

**Initialization Steps:**
1. Allocate `ImGui_ImplWin32_Data` and store in `io.BackendPlatformUserData` [backends/imgui_impl_win32.cpp:172-174]()
2. Query `QueryPerformanceFrequency()` and `QueryPerformanceCounter()` for timing [backends/imgui_impl_win32.cpp:165-169]()
3. Set `io.BackendPlatformName = "imgui_impl_win32"` [backends/imgui_impl_win32.cpp:174]()
4. Set backend capability flags (`HasMouseCursors`, `HasSetMousePos`) [backends/imgui_impl_win32.cpp:175-176]()
5. Initialize keyboard code page for MBCS support [backends/imgui_impl_win32.cpp:182]()
6. Set `main_viewport->PlatformHandle` and `PlatformHandleRaw` to `HWND` [backends/imgui_impl_win32.cpp:185-186]()
7. Dynamically load XInput DLL (tries `xinput1_4.dll`, `xinput1_3.dll`, etc.) [backends/imgui_impl_win32.cpp:192-207]()

Sources: [backends/imgui_impl_win32.cpp:159-222]()

### Shutdown

**`ImGui_ImplWin32_Shutdown()`**  
1. Unload XInput DLL if loaded [backends/imgui_impl_win32.cpp:233-235]()
2. Clear backend name and flags [backends/imgui_impl_win32.cpp:237-239]()
3. Call `platform_io.ClearPlatformHandlers()` [backends/imgui_impl_win32.cpp:240]()
4. Delete backend data [backends/imgui_impl_win32.cpp:241]()

Sources: [backends/imgui_impl_win32.cpp:224-242]()

---

## Frame Lifecycle

Each frame, the application must call `ImGui_ImplWin32_NewFrame()` before calling `ImGui::NewFrame()`.

```mermaid
sequenceDiagram
    participant App as Application
    participant NewFrame as ImGui_ImplWin32_NewFrame()
    participant MouseData as UpdateMouseData()
    participant Workarounds as ProcessKeyEventsWorkarounds()
    participant Cursor as UpdateMouseCursor()
    participant Gamepad as UpdateGamepads()
    participant IO as ImGuiIO
    
    App->>NewFrame: Call each frame
    NewFrame->>IO: GetClientRect(hWnd)
    NewFrame->>IO: Set io.DisplaySize
    NewFrame->>IO: QueryPerformanceCounter()
    NewFrame->>IO: Set io.DeltaTime
    
    NewFrame->>MouseData: Update mouse position
    MouseData->>IO: io.AddMousePosEvent()
    
    NewFrame->>Workarounds: Fix Windows key issues
    Note over Workarounds: Handles stuck Shift/Win keys
    Workarounds->>IO: io.AddKeyEvent() if needed
    
    NewFrame->>Cursor: Update cursor shape
    Cursor->>IO: SetCursor() if changed
    
    NewFrame->>Gamepad: Update XInput state
    Gamepad->>IO: io.AddKeyEvent()<br/>io.AddKeyAnalogEvent()
```

**Key Operations in NewFrame:**

| Operation | Purpose | Code Reference |
|-----------|---------|----------------|
| Display Size | Update `io.DisplaySize` from window client rect | [backends/imgui_impl_win32.cpp:403-405]() |
| Delta Time | Calculate frame time using `QueryPerformanceCounter()` | [backends/imgui_impl_win32.cpp:408-411]() |
| Mouse Position | Update `io.MousePos` when focused but not captured | [backends/imgui_impl_win32.cpp:414]() |
| Key Workarounds | Handle Windows quirks (stuck Shift/Win keys) | [backends/imgui_impl_win32.cpp:417]() |
| Mouse Cursor | Update OS cursor if ImGui cursor changed | [backends/imgui_impl_win32.cpp:420-425]() |
| Gamepad | Poll XInput for gamepad state | [backends/imgui_impl_win32.cpp:428]() |

Sources: [backends/imgui_impl_win32.cpp:396-429]()

---

## Window Message Processing (WndProc)

The core of the Win32 backend is `ImGui_ImplWin32_WndProc()`, which processes Windows messages and converts them to Dear ImGui events.

### Integration Pattern

```mermaid
graph TB
    WinMain["WinMain()"]
    CreateWindow["CreateWindowEx()"]
    MsgLoop["Message Loop<br/>GetMessage()"]
    AppWndProc["Application WndProc"]
    ImGuiWndProc["ImGui_ImplWin32_WndProc()"]
    DefWndProc["DefWindowProc()"]
    
    WinMain --> CreateWindow
    CreateWindow --> MsgLoop
    MsgLoop --> AppWndProc
    AppWndProc -->|"1. Forward first"| ImGuiWndProc
    ImGuiWndProc -->|"Returns true if handled"| AppWndProc
    AppWndProc -->|"2. If not handled"| DefWndProc
```

**Typical Usage Pattern:**
```cpp
LRESULT WINAPI WndProc(HWND hWnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
    if (ImGui_ImplWin32_WndProc(hWnd, msg, wParam, lParam))
        return true;  // ImGui handled it
    
    // Application-specific handling
    switch (msg)
    {
        case WM_DESTROY:
            PostQuitMessage(0);
            return 0;
    }
    return DefWindowProc(hWnd, msg, wParam, lParam);
}
```

Sources: [backends/imgui_impl_win32.cpp:578-850]()

### Message Handling

```mermaid
graph TB
    WndProc["ImGui_ImplWin32_WndProc(hWnd, msg, wParam, lParam)"]
    
    KeyDown["WM_KEYDOWN<br/>WM_SYSKEYDOWN"]
    KeyUp["WM_KEYUP<br/>WM_SYSKEYUP"]
    Char["WM_CHAR<br/>WM_SYSCHAR"]
    ImeChar["WM_IME_CHAR<br/>WM_IME_COMPOSITION"]
    SetFocus["WM_SETFOCUS"]
    KillFocus["WM_KILLFOCUS"]
    InputLang["WM_INPUTLANGCHANGE"]
    
    MouseMove["WM_MOUSEMOVE<br/>WM_NCMOUSEMOVE"]
    MouseBtn["WM_LBUTTONDOWN<br/>WM_RBUTTONDOWN<br/>WM_MBUTTONDOWN<br/>etc."]
    MouseWheel["WM_MOUSEWHEEL<br/>WM_MOUSEHWHEEL"]
    MouseLeave["WM_MOUSELEAVE<br/>WM_NCMOUSELEAVE"]
    
    SetCursor["WM_SETCURSOR"]
    DeviceChange["WM_DEVICECHANGE"]
    
    WndProc --> KeyDown
    WndProc --> KeyUp
    WndProc --> Char
    WndProc --> ImeChar
    WndProc --> SetFocus
    WndProc --> KillFocus
    WndProc --> InputLang
    WndProc --> MouseMove
    WndProc --> MouseBtn
    WndProc --> MouseWheel
    WndProc --> MouseLeave
    WndProc --> SetCursor
    WndProc --> DeviceChange
    
    KeyDown -->|"ImGui_ImplWin32_KeyEventToImGuiKey()"| AddKeyEvent["io.AddKeyEvent(key, true)"]
    KeyUp --> AddKeyEvent2["io.AddKeyEvent(key, false)"]
    Char --> AddInputChar["io.AddInputCharacter()"]
    ImeChar --> AddInputCharUTF16["io.AddInputCharacterUTF16()"]
    
    SetFocus --> AddFocusEvent["io.AddFocusEvent(true)"]
    KillFocus --> AddFocusEvent2["io.AddFocusEvent(false)"]
    
    MouseMove --> AddMousePos["io.AddMousePosEvent(x, y)"]
    MouseBtn --> AddMouseBtn["io.AddMouseButtonEvent()"]
    MouseWheel --> AddMouseWheel["io.AddMouseWheelEvent()"]
    MouseLeave --> AddMouseLeave["io.AddMousePosEvent(-FLT_MAX, -FLT_MAX)"]
    
    DeviceChange --> WantUpdateHasGamepad["bd->WantUpdateHasGamepad = true"]
```

**Key Message Handlers:**

| Message | Handler | Purpose |
|---------|---------|---------|
| `WM_KEYDOWN` / `WM_SYSKEYDOWN` | [backends/imgui_impl_win32.cpp:673-726]() | Translate VK_* codes to `ImGuiKey`, call `io.AddKeyEvent()` |
| `WM_KEYUP` / `WM_SYSKEYUP` | [backends/imgui_impl_win32.cpp:728-747]() | Key release events, synthesize PrintScreen release |
| `WM_CHAR` / `WM_SYSCHAR` | [backends/imgui_impl_win32.cpp:749-766]() | Text input via `io.AddInputCharacter()` |
| `WM_IME_CHAR` / `WM_IME_COMPOSITION` | [backends/imgui_impl_win32.cpp:767-781]() | IME input for MBCS windows |
| `WM_SETFOCUS` / `WM_KILLFOCUS` | [backends/imgui_impl_win32.cpp:782-788]() | Application focus events |
| `WM_MOUSEMOVE` / `WM_NCMOUSEMOVE` | [backends/imgui_impl_win32.cpp:600-629]() | Mouse position updates with tracking area logic |
| `WM_LBUTTONDOWN` / `WM_RBUTTONDOWN` / etc. | [backends/imgui_impl_win32.cpp:630-658]() | Mouse button events, starts/stops capture |
| `WM_MOUSEWHEEL` / `WM_MOUSEHWHEEL` | [backends/imgui_impl_win32.cpp:659-671]() | Mouse wheel scrolling |
| `WM_DEVICECHANGE` | [backends/imgui_impl_win32.cpp:841-845]() | Triggers gamepad re-enumeration |

Sources: [backends/imgui_impl_win32.cpp:578-850]()

---

## Input Systems

### Keyboard Input

Keyboard events flow through two stages: key code translation and modifier tracking.

```mermaid
graph LR
    WM_KEYDOWN["WM_KEYDOWN<br/>wParam=VK_XXX<br/>lParam=scancode+flags"]
    
    UpdateMods["ImGui_ImplWin32_UpdateKeyModifiers()"]
    TranslateKey["ImGui_ImplWin32_KeyEventToImGuiKey()"]
    AddKey["io.AddKeyEvent(ImGuiKey, down)"]
    SetNative["io.SetKeyEventNativeData(key, vk, scancode)"]
    
    WM_KEYDOWN --> UpdateMods
    UpdateMods -->|"Check GetKeyState()"| ModEvents["io.AddKeyEvent(ImGuiMod_Ctrl)<br/>io.AddKeyEvent(ImGuiMod_Shift)<br/>io.AddKeyEvent(ImGuiMod_Alt)<br/>io.AddKeyEvent(ImGuiMod_Super)"]
    
    WM_KEYDOWN --> TranslateKey
    TranslateKey -->|"VK_* -> ImGuiKey_*"| AddKey
    AddKey --> SetNative
```

**`ImGui_ImplWin32_KeyEventToImGuiKey(WPARAM wParam, LPARAM lParam)`**  
Translates Virtual-Key codes (`VK_*`) to `ImGuiKey_*` enum values. Special handling for:
- **Keypad Enter:** Detected via `KF_EXTENDED` flag in `lParam` [backends/imgui_impl_win32.cpp:437-438]()
- **OEM keys:** Uses scancode-based mapping for keys like `-`, `=`, `[`, `]`, etc. [backends/imgui_impl_win32.cpp:440-580]()

**Modifier Tracking:**  
`ImGui_ImplWin32_UpdateKeyModifiers()` calls `GetKeyState()` to check Ctrl/Shift/Alt/Super state, avoiding issues with X11-style modifier reporting [backends/imgui_impl_win32.cpp:304-310]().

**Key Workarounds:**  
`ImGui_ImplWin32_ProcessKeyEventsWorkarounds()` handles Windows quirks:
- **Stuck Shift keys:** When both Shift keys are pressed, Windows may not send `WM_KEYUP` for the first released [backends/imgui_impl_win32.cpp:292-295]()
- **Stuck Win keys:** Win+V and similar shortcuts may not send `WM_KEYUP` [backends/imgui_impl_win32.cpp:298-301]()

Sources: [backends/imgui_impl_win32.cpp:282-310](), [backends/imgui_impl_win32.cpp:431-580](), [backends/imgui_impl_win32.cpp:673-726]()

### Mouse Input

Mouse handling tracks position, buttons, wheel, and source (Mouse/TouchScreen/Pen).

```mermaid
graph TB
    subgraph "Position Tracking"
        WM_MOUSEMOVE["WM_MOUSEMOVE"]
        WM_NCMOUSEMOVE["WM_NCMOUSEMOVE"]
        TrackMouseEvent["TrackMouseEvent()"]
        WM_MOUSELEAVE["WM_MOUSELEAVE"]
        
        WM_MOUSEMOVE --> TrackMouseEvent
        WM_NCMOUSEMOVE --> TrackMouseEvent
        TrackMouseEvent -->|"Request leave notifications"| WM_MOUSELEAVE
        
        WM_MOUSEMOVE --> AddMousePos1["io.AddMousePosEvent(x, y)"]
        WM_MOUSELEAVE --> AddMousePos2["io.AddMousePosEvent(-FLT_MAX, -FLT_MAX)"]
    end
    
    subgraph "Button Tracking"
        WM_LBUTTONDOWN["WM_LBUTTONDOWN<br/>WM_RBUTTONDOWN<br/>etc."]
        SetCapture["SetCapture(hWnd)"]
        WM_LBUTTONUP["WM_LBUTTONUP<br/>WM_RBUTTONUP<br/>etc."]
        ReleaseCapture["ReleaseCapture()"]
        
        WM_LBUTTONDOWN --> SetCapture
        WM_LBUTTONDOWN --> AddMouseButton1["io.AddMouseButtonEvent(btn, true)"]
        WM_LBUTTONUP --> ReleaseCapture
        WM_LBUTTONUP --> AddMouseButton2["io.AddMouseButtonEvent(btn, false)"]
    end
    
    subgraph "Source Discrimination"
        GetMessageExtraInfo["GetMessageExtraInfo()"]
        CheckPen["0xFFFFFF80 == 0xFF515700?"]
        CheckTouch["0xFFFFFF80 == 0xFF515780?"]
        
        WM_LBUTTONDOWN --> GetMessageExtraInfo
        GetMessageExtraInfo --> CheckPen
        CheckPen -->|"Yes"| SourcePen["io.AddMouseSourceEvent(Pen)"]
        CheckPen -->|"No"| CheckTouch
        CheckTouch -->|"Yes"| SourceTouch["io.AddMouseSourceEvent(TouchScreen)"]
        CheckTouch -->|"No"| SourceMouse["io.AddMouseSourceEvent(Mouse)"]
    end
```

**Mouse Capture:**  
When any mouse button is pressed, the backend calls `SetCapture(hWnd)` to ensure the window continues receiving mouse events even when the cursor leaves the client area [backends/imgui_impl_win32.cpp:643-644](). Released on button up [backends/imgui_impl_win32.cpp:653-654]().

**Tracking Areas:**  
`TrackMouseEvent()` is used to receive `WM_MOUSELEAVE` notifications for both client (area 1) and non-client (area 2) regions [backends/imgui_impl_win32.cpp:604-619]().

**Source Discrimination (Windows Only):**  
`GetMessageExtraInfo()` is checked to distinguish between Mouse, Pen (Wacom tablets), and TouchScreen inputs [backends/imgui_impl_win32.cpp:569-577]().

**Fallback Mouse Position:**  
`ImGui_ImplWin32_UpdateMouseData()` uses `GetCursorPos()` + `ScreenToClient()` to provide mouse position when the window is focused but not receiving `WM_MOUSEMOVE` (e.g., during drag operations) [backends/imgui_impl_win32.cpp:331-336]().

Sources: [backends/imgui_impl_win32.cpp:312-338](), [backends/imgui_impl_win32.cpp:569-577](), [backends/imgui_impl_win32.cpp:600-671]()

### Gamepad Support (XInput)

The Win32 backend uses XInput for gamepad input, dynamically loading the DLL to avoid hard dependencies.

```mermaid
graph TB
    subgraph "Initialization"
        Init["ImGui_ImplWin32_Init()"]
        LoadDLL["LoadLibraryA()"]
        GetProc["GetProcAddress()"]
        
        Init -->|"Try xinput1_4.dll"| LoadDLL
        LoadDLL -->|"Success"| GetProc
        GetProc -->|"Store function pointers"| XInputFuncs["XInputGetCapabilities<br/>XInputGetState"]
        LoadDLL -->|"Fail, try next"| LoadDLL2["Try xinput1_3.dll<br/>xinput9_1_0.dll<br/>xinput1_2.dll<br/>xinput1_1.dll"]
    end
    
    subgraph "Availability Tracking"
        WM_DEVICECHANGE["WM_DEVICECHANGE"]
        SetFlag["bd->WantUpdateHasGamepad = true"]
        UpdateGamepads["ImGui_ImplWin32_UpdateGamepads()"]
        CheckCaps["XInputGetCapabilities(0)"]
        
        WM_DEVICECHANGE --> SetFlag
        SetFlag -.->|"Next frame"| UpdateGamepads
        UpdateGamepads --> CheckCaps
        CheckCaps -->|"ERROR_SUCCESS"| HasGamepad["bd->HasGamepad = true"]
        CheckCaps -->|"Error"| NoGamepad["bd->HasGamepad = false"]
    end
    
    subgraph "Input Polling (Each Frame)"
        UpdateGamepads2["ImGui_ImplWin32_UpdateGamepads()"]
        GetState["XInputGetState(0, &state)"]
        MapButtons["MAP_BUTTON macros"]
        MapAnalog["MAP_ANALOG macros"]
        
        UpdateGamepads2 -->|"If HasGamepad"| GetState
        GetState --> MapButtons
        GetState --> MapAnalog
        MapButtons --> AddKeyEvent["io.AddKeyEvent(ImGuiKey_GamepadXXX)"]
        MapAnalog --> AddKeyAnalog["io.AddKeyAnalogEvent(ImGuiKey_GamepadXXX)"]
    end
```

**Dynamic Loading:**  
XInput DLLs are loaded in priority order to support different Windows versions [backends/imgui_impl_win32.cpp:192-207]():
1. `xinput1_4.dll` (Windows 8+)
2. `xinput1_3.dll` (DirectX SDK)
3. `xinput9_1_0.dll` (Windows Vista/7)
4. `xinput1_2.dll`, `xinput1_1.dll` (older DirectX SDK versions)

**Lazy Enumeration:**  
Calling `XInputGetState()` on disconnected gamepads is slow, so availability is only checked after `WM_DEVICECHANGE` events [backends/imgui_impl_win32.cpp:347-353]().

**Button/Analog Mapping:**  
Uses macro-based mapping to translate XInput state to ImGui keys [backends/imgui_impl_win32.cpp:362-390]():
- **Buttons:** `MAP_BUTTON(ImGuiKey_GamepadA, XINPUT_GAMEPAD_A)`
- **Analog:** `MAP_ANALOG(ImGuiKey_GamepadL2, gamepad.bLeftTrigger, threshold, 255)`

**Limitations:**  
- Only supports gamepad index 0 (first controller)
- Requires XInput DLL (not available on all Windows installations)
- Not supported when `IMGUI_IMPL_WIN32_DISABLE_GAMEPAD` is defined

Sources: [backends/imgui_impl_win32.cpp:96-100](), [backends/imgui_impl_win32.cpp:189-207](), [backends/imgui_impl_win32.cpp:340-394]()

---

## DPI Awareness

The Win32 backend provides helpers for per-monitor DPI awareness but does not automatically enable it. Applications must call `ImGui_ImplWin32_EnableDpiAwareness()` before creating windows.

```mermaid
graph LR
    App["Application Startup"]
    EnableDPI["ImGui_ImplWin32_EnableDpiAwareness()"]
    SetProcessDpiAwarenessContext["SetProcessDpiAwarenessContext()"]
    SetProcessDpiAwareness["SetProcessDpiAwareness()"]
    SetProcessDPIAware["SetProcessDPIAware()"]
    
    GetDpiForHwnd["ImGui_ImplWin32_GetDpiScaleForHwnd()"]
    GetDpiForMonitor["ImGui_ImplWin32_GetDpiScaleForMonitor()"]
    
    App -->|"Before CreateWindow"| EnableDPI
    EnableDPI -->|"Windows 10 v1607+" | SetProcessDpiAwarenessContext
    EnableDPI -->|"Windows 8.1+" | SetProcessDpiAwareness
    EnableDPI -->|"Windows Vista+" | SetProcessDPIAware
    
    App -->|"Get scale factor"| GetDpiForHwnd
    App -->|"Get scale factor"| GetDpiForMonitor
```

**Helper Functions:**

| Function | Purpose | Windows Version |
|----------|---------|-----------------|
| `ImGui_ImplWin32_EnableDpiAwareness()` | Enable per-monitor DPI awareness | Vista+ (best on 8.1+) |
| `ImGui_ImplWin32_GetDpiScaleForHwnd(HWND)` | Get DPI scale for a window (1.0 = 96 DPI) | 8.1+ |
| `ImGui_ImplWin32_GetDpiScaleForMonitor(HMONITOR)` | Get DPI scale for a monitor | 8.1+ |

**DPI Awareness Levels:**  
The `EnableDpiAwareness()` function attempts to set the best available mode [backends/imgui_impl_win32.cpp:852-884]():
1. **Windows 10 v1607+:** `SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2)`
2. **Windows 8.1+:** `SetProcessDpiAwareness(PROCESS_PER_MONITOR_DPI_AWARE)` via shcore.dll
3. **Windows Vista+:** `SetProcessDPIAware()` via user32.dll (system DPI awareness)

**Usage Pattern:**
```cpp
// In WinMain, before creating windows
ImGui_ImplWin32_EnableDpiAwareness();

// After window creation, scale UI based on DPI
HWND hwnd = CreateWindowEx(...);
float dpi_scale = ImGui_ImplWin32_GetDpiScaleForHwnd(hwnd);
ImGui::GetIO().FontGlobalScale = dpi_scale;
```

Sources: [backends/imgui_impl_win32.cpp:852-927](), [backends/imgui_impl_win32.cpp:24]()

---

## Mouse Cursor Management

The backend translates Dear ImGui cursor requests into Windows cursor shapes via `SetCursor()`.

```mermaid
graph TB
    GetMouseCursor["ImGui::GetMouseCursor()"]
    LastCursor["bd->LastMouseCursor"]
    Compare["Changed?"]
    UpdateMouseCursor["ImGui_ImplWin32_UpdateMouseCursor()"]
    SetCursor["SetCursor(win32_cursor)"]
    Hide["SetCursor(nullptr)"]
    
    GetMouseCursor --> Compare
    LastCursor --> Compare
    Compare -->|"Yes"| UpdateMouseCursor
    Compare -->|"No"| Skip["Skip (avoid overhead)"]
    
    UpdateMouseCursor -->|"io.MouseDrawCursor or ImGuiMouseCursor_None"| Hide
    UpdateMouseCursor -->|"Normal cursor"| SetCursor
    
    SetCursor --> Mapping["ImGuiMouseCursor_Arrow -> IDC_ARROW<br/>ImGuiMouseCursor_TextInput -> IDC_IBEAM<br/>ImGuiMouseCursor_ResizeAll -> IDC_SIZEALL<br/>ImGuiMouseCursor_ResizeNS -> IDC_SIZENS<br/>ImGuiMouseCursor_ResizeEW -> IDC_SIZEWE<br/>ImGuiMouseCursor_ResizeNESW -> IDC_SIZENESW<br/>ImGuiMouseCursor_ResizeNWSE -> IDC_SIZENWSE<br/>ImGuiMouseCursor_Hand -> IDC_HAND<br/>ImGuiMouseCursor_Wait -> IDC_WAIT<br/>ImGuiMouseCursor_Progress -> IDC_APPSTARTING<br/>ImGuiMouseCursor_NotAllowed -> IDC_NO"]
```

**Cursor Mapping:**

| ImGui Cursor | Win32 Cursor | Purpose |
|--------------|--------------|---------|
| `ImGuiMouseCursor_Arrow` | `IDC_ARROW` | Default arrow |
| `ImGuiMouseCursor_TextInput` | `IDC_IBEAM` | Text editing |
| `ImGuiMouseCursor_ResizeAll` | `IDC_SIZEALL` | Move/resize all directions |
| `ImGuiMouseCursor_ResizeNS` | `IDC_SIZENS` | Resize vertical |
| `ImGuiMouseCursor_ResizeEW` | `IDC_SIZEWE` | Resize horizontal |
| `ImGuiMouseCursor_ResizeNESW` | `IDC_SIZENESW` | Resize diagonal ↗↙ |
| `ImGuiMouseCursor_ResizeNWSE` | `IDC_SIZENWSE` | Resize diagonal ↖↘ |
| `ImGuiMouseCursor_Hand` | `IDC_HAND` | Link/clickable |
| `ImGuiMouseCursor_Wait` | `IDC_WAIT` | Busy (hourglass) |
| `ImGuiMouseCursor_Progress` | `IDC_APPSTARTING` | Background busy |
| `ImGuiMouseCursor_NotAllowed` | `IDC_NO` | Prohibited action |

**Optimization:**  
Cursor is only updated if it changed (`bd->LastMouseCursor != mouse_cursor`) to avoid performance overhead from repeated `SetCursor()` calls [backends/imgui_impl_win32.cpp:421-425]().

Sources: [backends/imgui_impl_win32.cpp:244-275](), [backends/imgui_impl_win32.cpp:420-425]()

---

## Integration Patterns

### Basic Integration

Minimal integration requires forwarding the window procedure and calling frame functions:

```mermaid
sequenceDiagram
    participant WinMain
    participant Backend
    participant ImGui
    participant Renderer
    
    WinMain->>Backend: ImGui_ImplWin32_Init(hwnd)
    WinMain->>Renderer: ImGui_ImplDX11_Init(device)
    WinMain->>ImGui: ImGui::CreateContext()
    
    loop Message Loop
        WinMain->>WinMain: GetMessage(&msg)
        WinMain->>Backend: ImGui_ImplWin32_WndProc(msg)
        Note over Backend: Translates WM_* to io.AddXXXEvent()
        
        WinMain->>Renderer: ImGui_ImplDX11_NewFrame()
        WinMain->>Backend: ImGui_ImplWin32_NewFrame()
        WinMain->>ImGui: ImGui::NewFrame()
        
        WinMain->>ImGui: Build UI (widgets)
        WinMain->>ImGui: ImGui::Render()
        
        WinMain->>Renderer: ImGui_ImplDX11_RenderDrawData()
    end
    
    WinMain->>Renderer: ImGui_ImplDX12_Shutdown()
    WinMain->>Backend: ImGui_ImplWin32_Shutdown()
    WinMain->>ImGui: ImGui::DestroyContext()
```

Sources: [examples/imgui_examples.sln:6-13]()

### Multi-Context Support

The backend stores data in `io.BackendPlatformUserData`, allowing multiple ImGui contexts (though not well-tested):

```cpp
// Create two contexts
ImGuiContext* ctx1 = ImGui::CreateContext();
ImGuiContext* ctx2 = ImGui::CreateContext();

// Init first context
ImGui::SetCurrentContext(ctx1);
ImGui_ImplWin32_Init(hwnd1);

// Init second context
ImGui::SetCurrentContext(ctx2);
ImGui_ImplWin32_Init(hwnd2);

// Switch contexts as needed
ImGui::SetCurrentContext(ctx1);
ImGui_ImplWin32_NewFrame();
// ... render ctx1 ...

ImGui::SetCurrentContext(ctx2);
ImGui_ImplWin32_NewFrame();
// ... render ctx2 ...
```

**Limitations:**  
- Mouse cursor and gamepad state are per-backend, not per-context
- Not thoroughly tested; prefer docking branch with multi-viewports instead

Sources: [backends/imgui_impl_win32.cpp:135-146]()

---

## Summary

The Win32 backend provides a complete Windows integration layer for Dear ImGui:

**Core Responsibilities:**
- Window message processing via `WndProc` injection
- High-resolution timing with `QueryPerformanceCounter()`
- Keyboard input with VK_* to ImGuiKey translation
- Mouse input with position, buttons, wheel, and source discrimination
- XInput gamepad support with dynamic DLL loading
- DPI awareness helpers
- Mouse cursor shape management

**Integration Requirements:**
1. Call `ImGui_ImplWin32_Init(hwnd)` after creating the window
2. Forward all messages through `ImGui_ImplWin32_WndProc()` in your `WndProc`
3. Call `ImGui_ImplWin32_NewFrame()` before `ImGui::NewFrame()` each frame
4. Pair with a renderer backend (DX9/10/11/12, OpenGL, Vulkan)

**Key Files:**
- [backends/imgui_impl_win32.h]() - Public API declarations
- [backends/imgui_impl_win32.cpp]() - Implementation (>900 lines)

For complete working examples, see [5.2.2](#5.2.2) (Win32 Examples).

Sources: [backends/imgui_impl_win32.cpp:1-927](), [backends/imgui_impl_win32.h:1-53]()

---

