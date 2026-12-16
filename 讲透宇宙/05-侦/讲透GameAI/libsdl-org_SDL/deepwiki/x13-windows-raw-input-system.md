<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Windows Raw Input System · fetched 2026-11-12 -->

# Windows Raw Input System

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

This document describes SDL's Windows Raw Input system, which provides high-frequency, low-latency input processing through a dedicated thread using the Win32 Raw Input API. This system handles mouse and keyboard input independently from the standard Windows message pump, enabling high-precision input and multi-device tracking.

For general Windows event processing and the message loop, see Windows Message Processing. For higher-level input handling and event generation, see Input Systems.

---

## Overview

The Windows Raw Input system is an optional input path that bypasses the standard Windows message queue to receive input events directly from HID devices. This provides several benefits:

- **Lower Latency**: Events are processed on a dedicated high-priority thread.
- **Higher Frequency**: Polling can occur more frequently than the window message loop (supporting 8kHz+ mice).
- **Consistent Timing**: Better timestamp accuracy through dedicated polling and interpolation.
- **Raw Data Access**: Access to unprocessed relative mouse motion without Windows pointer acceleration curves.

The system is enabled via SDL hints and operates independently for mouse and keyboard input.

**Sources**: [src/video/windows/SDL_windowsrawinput.c:35-40](), [src/video/windows/SDL_windowsvideo.c:145-172]()

---

## System Architecture

The diagram below shows the flow from hint configuration to the dedicated thread and eventual event dispatching.

### Input Flow and Entity Mapping

```mermaid
graph TB
    subgraph "Application Layer"
        App["SDL Application"]
        Hints["SDL Hints<br/>SDL_HINT_WINDOWS_RAW_KEYBOARD<br/>SDL_HINT_WINDOWS_RAW_MOUSE"]
    end
    
    subgraph "SDL Video Device (SDL_windowsvideo.c)"
        VideoData["SDL_VideoData (internal)"]
        HintCallbacks["Hint Callbacks<br/>UpdateWindowsRawKeyboard<br/>UpdateWindowsRawMouseNoLegacy"]
    end
    
    subgraph "Raw Input Thread (SDL_windowsrawinput.c)"
        ThreadData["RawInputThreadData<br/>flags, ready_event, signal_event"]
        RawInputThread["WIN_RawInputThread<br/>THREAD_PRIORITY_TIME_CRITICAL"]
        MessageWindow["Message-Only Window<br/>HWND_MESSAGE"]
        DeviceReg["RegisterRawInputDevices"]
    end
    
    subgraph "Input Processing (SDL_windowsevents.c)"
        PollRawInput["WIN_PollRawInput<br/>GetRawInputBuffer"]
        HandleMouse["WIN_HandleRawMouseInput<br/>RAWMOUSE processing"]
        HandleKeyboard["WIN_HandleRawKeyboardInput<br/>RAWKEYBOARD processing"]
    end
    
    subgraph "Event System"
        SendMouse["SDL_SendMouseMotion<br/>SDL_SendMouseButton"]
        SendKeyboard["SDL_SendKeyboardKey"]
    end
    
    App --> Hints
    Hints --> HintCallbacks
    HintCallbacks --> VideoData
    VideoData --> ThreadData
    ThreadData --> RawInputThread
    RawInputThread --> MessageWindow
    RawInputThread --> DeviceReg
    RawInputThread --> PollRawInput
    PollRawInput --> HandleMouse
    PollRawInput --> HandleKeyboard
    HandleMouse --> SendMouse
    HandleKeyboard --> SendKeyboard
```

**Sources**: [src/video/windows/SDL_windowsrawinput.c:41-50](), [src/video/windows/SDL_windowsrawinput.c:148-172](), [src/video/windows/SDL_windowsevents.c:12228-12318]()

---

## Thread Architecture

The raw input system runs on a dedicated thread named `SDLRawInput`. This thread is created when raw input is enabled and runs at `THREAD_PRIORITY_TIME_CRITICAL` to minimize input latency.

### Thread Lifecycle

The thread uses `MsgWaitForMultipleObjects` to sleep efficiently while waiting for either system messages (`QS_RAWINPUT`) or a signal to update configuration or quit.

```mermaid
stateDiagram-v2
    [*] --> Initializing: WIN_SetRawInputEnabled
    Initializing --> CreateWindow: CreateWindowEx(HWND_MESSAGE)
    CreateWindow --> Register: RegisterRawInputDevices
    Register --> Running: SetEvent(ready_event)
    Running --> Iterate: IterateRawInputThread
    Iterate --> Wait: MsgWaitForMultipleObjects
    Wait --> Poll: WIN_PollRawInput (on QS_RAWINPUT)
    Wait --> Update: UpdateRawInputDeviceFlags (on signal_event)
    Update --> Iterate
    Poll --> Iterate
    Iterate --> Cleanup: done flag set
    Cleanup --> [*]
```

**Key Data Structure**: `RawInputThreadData` in `SDL_windowsrawinput.c` manages the lifecycle and synchronization.

| Field | Type | Purpose |
|-------|------|---------|
| `done` | `bool` | Signals thread to exit. |
| `flags` | `SDL_AtomicU32` | Atomic storage for `ENABLE_RAW_MOUSE_INPUT`, `ENABLE_RAW_KEYBOARD_INPUT`, etc. |
| `ready_event` | `HANDLE` | Signaled when the thread has finished initialization. |
| `signal_event` | `HANDLE` | Signaled by the main thread to wake the raw input thread for flag updates. |
| `thread` | `HANDLE` | The Win32 thread handle. |

**Sources**: [src/video/windows/SDL_windowsrawinput.c:41-85](), [src/video/windows/SDL_windowsrawinput.c:148-172]()

---

## Device Registration

Raw input devices are registered using the `RegisterRawInputDevices` API within `UpdateRawInputDeviceFlags`. SDL targets the "Generic Desktop" usage page (`USB_USAGEPAGE_GENERIC_DESKTOP`).

### Registration Configuration

| Device Type | Usage | Flags Used |
|-------------|-------|------------|
| **Mouse** | `USB_USAGE_GENERIC_MOUSE` | `RIDEV_NOLEGACY` (if requested), `RIDEV_REMOVE` |
| **Keyboard** | `USB_USAGE_GENERIC_KEYBOARD` | `RIDEV_NOHOTKEYS`, `RIDEV_INPUTSINK`, `RIDEV_REMOVE` |

When `RIDEV_INPUTSINK` is used, the application receives keyboard input even when the window does not have focus.

**Sources**: [src/video/windows/SDL_windowsrawinput.c:87-146]()

---

## Input Polling and Buffer Processing

`WIN_PollRawInput` (defined in `SDL_windowsevents.c`) is the core function responsible for draining the system's raw input buffer.

### Buffer Management

The system maintains a dynamic buffer to store `RAWINPUT` structures.
- **Initial Size**: Managed by `SDL_VideoData->rawinput_size`.
- **Expansion**: If `GetRawInputBuffer` returns `ERROR_INSUFFICIENT_BUFFER`, the buffer grows by `RAWINPUT_BUFFER_SIZE_INCREMENT`.
- **WOW64 Adjustment**: On 64-bit Windows, 32-bit processes must account for an 8-byte padding in `RAWINPUTHEADER` when using `NEXTRAWINPUTBLOCK`.

**Sources**: [src/video/windows/SDL_windowsevents.c:144-146](), [src/video/windows/SDL_windowsevents.c:12228-12265]()

### Timestamp Interpolation

To maintain smooth motion for high-polling-rate devices, SDL interpolates timestamps across a batch of raw input packets.

```mermaid
graph TD
    StartPoll["Start Poll (poll_start)"]
    GetBuffer["GetRawInputBuffer"]
    CountEvents["Count mouse events in batch"]
    CalcDelta["Delta = poll_finish - poll_start"]
    Loop["For each event"]
    Interpolate["Time = poll_finish - (Delta * (Total - Current) / Total)"]
    Send["SDL_SendMouseMotion(Time, ...)"]
    
    StartPoll --> GetBuffer
    GetBuffer --> CountEvents
    CountEvents --> CalcDelta
    CalcDelta --> Loop
    Loop --> Interpolate
    Interpolate --> Send
    Send --> Loop
```

**Sources**: [src/video/windows/SDL_windowsevents.c:12267-12310]()

---

## Input Handling

### Mouse Input (`WIN_HandleRawMouseInput`)

Processes the `RAWMOUSE` structure.
- **Relative Motion**: Uses `lLastX` and `lLastY`.
- **Absolute Motion**: Handles `MOUSE_MOVE_ABSOLUTE` by scaling coordinates.
- **Buttons**: Maps `RI_MOUSE_*_BUTTON_*` flags to SDL buttons.
- **Wheel**: Processes `RI_MOUSE_WHEEL` and `RI_MOUSE_HWHEEL` data.
- **RDP Support**: Includes logic to handle the "Wobble Cursor" and motion filtering required for Remote Desktop sessions.

**Sources**: [src/video/windows/SDL_windowsevents.c:11985-12158]()

### Keyboard Input (`WIN_HandleRawKeyboardInput`)

Processes the `RAWKEYBOARD` structure.
- **Scancode Mapping**: Uses `MakeCode` and `Flags` (specifically `RI_KEY_E0` and `RI_KEY_E1`) to look up the `SDL_Scancode` in `windows_scancode_table`.
- **Key State**: Distinguishes between `RI_KEY_MAKE` (Down) and `RI_KEY_BREAK` (Up).
- **Prefixes**: Handles complex sequences like the `Pause` key (which generates an `E1` prefix).

**Sources**: [src/video/windows/SDL_windowsevents.c:12160-12226]()

---

## Configuration and Hints

The system behavior is modified via SDL Hints, which are processed in `SDL_windowsvideo.c`.

| Hint | Internal Function | Purpose |
|------|-------------------|---------|
| `SDL_HINT_WINDOWS_RAW_KEYBOARD` | `UpdateWindowsRawKeyboard` | Enables/disables raw keyboard processing. |
| `SDL_HINT_WINDOWS_RAW_KEYBOARD_NOHOTKEYS` | `UpdateWindowsRawKeyboardNoHotkeys` | Sets `RIDEV_NOHOTKEYS` flag. |
| `SDL_HINT_WINDOWS_RAW_KEYBOARD_INPUTSINK` | `UpdateWindowsRawKeyboardInputsink` | Sets `RIDEV_INPUTSINK` flag. |
| `SDL_HINT_WINDOWS_RAW_MOUSE_NO_LEGACY` | `UpdateWindowsRawMouseNoLegacy` | Sets `RIDEV_NOLEGACY` flag for mouse. |

**Sources**: [src/video/windows/SDL_windowsvideo.c:145-171]()

---

