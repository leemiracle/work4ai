<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Windows Message Processing · fetched 2026-11-12 -->

# Windows Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



## Purpose and Scope

This page documents how SDL3's Windows video backend translates Win32 window messages into SDL events. The central subject is `WIN_WindowProc` in [src/video/windows/SDL_windowsevents.c](), which is registered as the `WNDPROC` for all SDL-managed windows. Supporting topics include the message pump, timestamp conversion, input source detection, focus handling, and the raw input integration.

For the raw input subsystem (WM_INPUT / `GetRawInputBuffer`), see [6.2.2]().  
For DPI awareness and WM_DPICHANGED handling, see [6.2.3]().  
For the overall Windows driver architecture, see [6.2]().

---

## High-Level Flow

Every window created by SDL on Windows registers `WIN_WindowProc` as its window procedure. Windows delivers messages to this function via two paths:

1.  **Message pump path**: `WIN_PumpEvents` calls `PeekMessage`/`DispatchMessage`, which invokes `WIN_WindowProc` for each queued message [src/video/windows/SDL_windowsevents.c:2436-2508]().
2.  **Direct synchronous path**: Some Win32 API calls (e.g., `SetWindowPos`, `ShowWindow`) trigger immediate `SendMessage` calls that bypass the queue.

**Diagram: Message Processing Architecture**

```mermaid
flowchart TD
    OSQueue["Windows Message Queue\n(per-thread)"]
    Pump["WIN_PumpEvents"]
    SetMsgTick["WIN_SetMessageTick\n(message_tick = msg.time)"]
    Proc["WIN_WindowProc\n(hwnd, msg, wParam, lParam)"]
    RawThread["WIN_RawInputThread\n(dedicated thread)"]
    RawBuffer["GetRawInputBuffer"]
    RawMouse["WIN_HandleRawMouseInput"]
    RawKB["WIN_HandleRawKeyboardInput"]
    SDLQueue["SDL_PushEvent\n(SDL Event Queue)"]

    OSQueue --> Pump
    Pump --> SetMsgTick
    SetMsgTick --> Proc
    Proc -->|"SDL_SendMouseMotion\nSDL_SendMouseButton\nSDL_SendWindowEvent"| SDLQueue
    
    RawThread --> RawBuffer
    RawBuffer -->|"RIM_TYPEMOUSE"| RawMouse
    RawBuffer -->|"RIM_TYPEKEYBOARD"| RawKB
    RawMouse --> SDLQueue
    RawKB --> SDLQueue
    
    Pump -.->|"called after message loop"| RawBuffer
```

Sources: [src/video/windows/SDL_windowsevents.c:2436-2508](), [src/video/windows/SDL_windowsevents.c:152-156](), [src/video/windows/SDL_windowsevents.c:1093-1100](), [src/video/windows/SDL_windowsrawinput.c:148-200]()

---

## Key Data Structures

Two structs carry all per-window and per-session state needed during message processing.

### `SDL_WindowData`

Defined in [src/video/windows/SDL_windowswindow.h:62-108](), this struct is attached to every `SDL_Window` and is retrieved inside `WIN_WindowProc` by calling `WIN_GetWindowDataFromHWND`.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `hwnd` | `HWND` | Win32 window handle [src/video/windows/SDL_windowswindow.h:65]() |
| `hdc` | `HDC` | Device context [src/video/windows/SDL_windowswindow.h:67]() |
| `wndproc` | `WNDPROC` | Saved original wndproc for external windows [src/video/windows/SDL_windowswindow.h:72]() |
| `keyboard_hook` | `HHOOK` | Low-level keyboard hook handle [src/video/windows/SDL_windowswindow.h:73]() |
| `mouse_button_flags` | `WPARAM` | Last known mouse button state [src/video/windows/SDL_windowswindow.h:74]() |
| `last_pointer_update` | `LPARAM` | Used to deduplicate pointer events [src/video/windows/SDL_windowswindow.h:75]() |
| `focus_click_pending` | `Uint8` | Bitmask of buttons to suppress during focus gain [src/video/windows/SDL_windowswindow.h:81]() |
| `in_window_deactivation` | `bool` | Prevents re-entrant focus processing [src/video/windows/SDL_windowswindow.h:85]() |
| `in_modal_loop` | `int` | Depth counter for modal resize/move loops [src/video/windows/SDL_windowswindow.h:89]() |
| `hint_erase_background_mode` | `SDL_WindowEraseBackgroundMode` | Controls WM_ERASEBKGND behavior [src/video/windows/SDL_windowswindow.h:98]() |
| `mouse_tracked` | `bool` | Whether `TrackMouseEvent` is active [src/video/windows/SDL_windowswindow.h:95]() |

### `SDL_VideoData`

Defined in [src/video/windows/SDL_windowsvideo.h:515-665](), this struct holds global driver state including raw input buffers, IME state, and dynamically loaded API function pointers.

Sources: [src/video/windows/SDL_windowswindow.h:62-108](), [src/video/windows/SDL_windowsvideo.h:515-665]()

---

## WIN_WindowProc

`WIN_WindowProc` is the `WNDPROC` callback implemented in [src/video/windows/SDL_windowsevents.c:1093](). It is registered during window creation in `WIN_CreateWindow` [src/video/windows/SDL_windowswindow.c:575]().

The function begins by retrieving the associated `SDL_WindowData` using `WIN_GetWindowDataFromHWND(hwnd)` [src/video/windows/SDL_windowsevents.c:1100](). If the data is not found, the message is forwarded to `DefWindowProc`.

**Diagram: WIN_WindowProc Message Categories**

```mermaid
flowchart TD
    WP["WIN_WindowProc\n(hwnd, msg, wParam, lParam)"]
    GetData["WIN_GetWindowDataFromHWND(hwnd)"]
    
    WP --> GetData
    GetData -->|"data == NULL"| DefWin["DefWindowProc"]
    GetData -->|"data found"| Switch["switch(msg)"]
    
    Switch --> KB["Keyboard Messages\nWM_KEYDOWN, WM_KEYUP\nWM_SYSKEYDOWN, WM_SYSKEYUP\nWM_CHAR, WM_UNICHAR"]
    Switch --> Mouse["Mouse Messages\nWM_MOUSEMOVE\nWM_LBUTTONDOWN/UP\nWM_RBUTTONDOWN/UP\nWM_MBUTTONDOWN/UP\nWM_XBUTTONDOWN/UP\nWM_MOUSEWHEEL\nWM_MOUSEHWHEEL\nWM_MOUSELEAVE"]
    Switch --> Touch["Touch & Pen\nWM_TOUCH\nWM_POINTERDOWN\nWM_POINTERUP\nWM_POINTERUPDATE\nWM_POINTERENTER\nWM_POINTERLEAVE"]
    Switch --> WinState["Window State\nWM_SIZE, WM_MOVE\nWM_ACTIVATE\nWM_SETFOCUS, WM_KILLFOCUS\nWM_SHOWWINDOW\nWM_CLOSE, WM_DESTROY\nWM_ENTERSIZEMOVE\nWM_EXITSIZEMOVE"]
    Switch --> Sys["System\nWM_SYSCOMMAND\nWM_ERASEBKGND\nWM_NCCALCSIZE\nWM_DPICHANGED\nWM_DROPFILES\nWM_DEVICECHANGE\nWM_GETMINMAXINFO"]
```

Sources: [src/video/windows/SDL_windowsevents.c:1093-2350](), [src/video/windows/SDL_windowswindow.c:575]()

---

## Message Categories

### Keyboard Messages

#### WM_KEYDOWN / WM_KEYUP / WM_SYSKEYDOWN / WM_SYSKEYUP

These messages are translated to SDL scancodes by `WindowsScanCodeToSDLScanCode` [src/video/windows/SDL_windowsevents.c:199-241]().

1.  **Scan Code Extraction**: Extracts scan code from `lParam` bits 16-23 [src/video/windows/SDL_windowsevents.c:204]().
2.  **Extended Flags**: Handles `KF_EXTENDED` (bit 24) to identify extended keys like Right Alt or Right Control [src/video/windows/SDL_windowsevents.c:213-215]().
3.  **Multimedia Keys**: For keys without scan codes, uses `MapVirtualKey` with `MAPVK_VK_TO_VSC_EX` [src/video/windows/SDL_windowsevents.c:225]().
4.  **Table Lookup**: Maps the resulting Windows scan code to `SDL_Scancode` via `windows_scancode_table` [src/video/windows/SDL_windowsevents.c:237]().

#### WM_CHAR / WM_UNICHAR

These messages deliver Unicode text. SDL accumulates surrogate pairs using `data->high_surrogate` [src/video/windows/SDL_windowsevents.c:1525-1560]() before sending text to `SDL_SendKeyboardText`.

Sources: [src/video/windows/SDL_windowsevents.c:199-241](), [src/video/windows/SDL_windowsevents.c:1475-1570]()

### Mouse Messages

#### WM_MOUSEMOVE

Extracts cursor position from `lParam` using `GET_X_LPARAM` and `GET_Y_LPARAM` [src/video/windows/SDL_windowsevents.c:1644-1645]().

1.  **Source Detection**: Uses `GetMouseMessageSource` to distinguish between physical mouse, touch, and pen [src/video/windows/SDL_windowsevents.c:431-446]().
2.  **Reconciliation**: Calls `WIN_CheckWParamMouseButtons` to ensure SDL's internal button state matches the Win32 `wParam` bitmask [src/video/windows/SDL_windowsevents.c:1658]().
3.  **Tracking**: If the mouse isn't tracked, calls `TrackMouseEvent` to ensure a `WM_MOUSELEAVE` is generated [src/video/windows/SDL_windowsevents.c:1673-1681]().

#### WM_MOUSEWHEEL / WM_MOUSEHWHEEL

Wheel deltas are extracted from `HIWORD(wParam)` and normalized by `WHEEL_DELTA` [src/video/windows/SDL_windowsevents.c:1861-1891]().

Sources: [src/video/windows/SDL_windowsevents.c:1644-1900](), [src/video/windows/SDL_windowsevents.c:431-446](), [src/video/windows/SDL_windowsevents.c:272-286]()

---

## Window State and Focus

### Focus Handling (WIN_UpdateFocus)

`WIN_UpdateFocus` [src/video/windows/SDL_windowsevents.c:324-394]() is called from `WM_ACTIVATE` [src/video/windows/SDL_windowsevents.c:2103]().

*   **Focus Gain**: Sets keyboard focus, updates clip cursor [src/video/windows/SDL_windowsevents.c:358-369](), and synchronizes modifier keys like Caps Lock using `GetKeyState` [src/video/windows/SDL_windowsevents.c:375-377]().
*   **Focus Loss**: Releases keyboard focus and unclips the cursor [src/video/windows/SDL_windowsevents.c:381-393]().

### Modal Loops

Windows enters a modal loop during window dragging or resizing. `WM_ENTERSIZEMOVE` [src/video/windows/SDL_windowsevents.c:1294]() increments `data->in_modal_loop`, which suppresses certain event processing until `WM_EXITSIZEMOVE` [src/video/windows/SDL_windowsevents.c:1302]() is received.

Sources: [src/video/windows/SDL_windowsevents.c:324-394](), [src/video/windows/SDL_windowsevents.c:1294-1319]()

---

## Timestamp Conversion

SDL converts the 32-bit millisecond timestamp from `GetMessageTime()` into a 64-bit nanosecond timestamp using `WIN_GetEventTimestamp` [src/video/windows/SDL_windowsevents.c:157-187]().

1.  **Initial Offset**: On the first message, it calculates `timestamp_offset = now_ns - message_tick_ns` [src/video/windows/SDL_windowsevents.c:173]().
2.  **Wrap Handling**: It detects when the 32-bit Windows tick wraps around (~49 days) and adjusts the offset by `0x100000000` milliseconds [src/video/windows/SDL_windowsevents.c:175-179]().

Sources: [src/video/windows/SDL_windowsevents.c:157-187]()

---

## Message Pump

### WIN_PumpEvents

The main entry point for event processing is `WIN_PumpEvents` [src/video/windows/SDL_windowsevents.c:2436-2508]().

1.  **Enable Check**: Respects `g_WindowsEnableMessageLoop` hint [src/video/windows/SDL_windowsevents.c:2443]().
2.  **Message Loop**: Calls `PeekMessage`, `TranslateMessage`, and `DispatchMessage` [src/video/windows/SDL_windowsevents.c:2448-2498]().
3.  **Raw Input**: After the loop, calls `WIN_PollRawInput` if enabled [src/video/windows/SDL_windowsevents.c:2502-2505]().

Sources: [src/video/windows/SDL_windowsevents.c:2436-2508](), [src/video/windows/SDL_windowsvideo.c:141-176]()

---

