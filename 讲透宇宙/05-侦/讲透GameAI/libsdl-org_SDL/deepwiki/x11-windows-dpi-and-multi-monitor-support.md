<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · extra page Windows DPI and Multi-Monitor Support · fetched 2026-11-12 -->

# Windows DPI and Multi-Monitor Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core/windows/SDL_hid.c
- src/core/windows/SDL_hid.h
- src/video/cocoa/SDL_cocoametalview.m
- src/video/cocoa/SDL_cocoamodes.m
- src/video/uikit/SDL_uikitevents.m
- src/video/uikit/SDL_uikitmetalview.m
- src/video/uikit/SDL_uikitmodes.m
- src/video/uikit/SDL_uikitvideo.m
- src/video/uikit/SDL_uikitviewcontroller.h
- src/video/uikit/SDL_uikitviewcontroller.m
- src/video/uikit/SDL_uikitwindow.h
- src/video/uikit/SDL_uikitwindow.m
- src/video/windows/SDL_windowsevents.c
- src/video/windows/SDL_windowsevents.h
- src/video/windows/SDL_windowsmodes.c
- src/video/windows/SDL_windowsrawinput.c
- src/video/windows/SDL_windowsrawinput.h
- src/video/windows/SDL_windowsvideo.c
- src/video/windows/SDL_windowsvideo.h
- src/video/windows/SDL_windowswindow.c
- src/video/windows/SDL_windowswindow.h

</details>



This page documents SDL's per-monitor DPI awareness system on Windows, including how DPI awareness is declared, how DPI-dependent window frame sizes are computed, how `WM_DPICHANGED` is handled, and how multi-monitor display enumeration works via Win32 and DXGI APIs.

For the Win32 message loop and how `WM_DPICHANGED` is dispatched through `WIN_WindowProc`, see [6.2.1](). For how SDL_Renderer backends use the display geometry produced here, see [3.1]().

---

## DPI Awareness Modes

SDL must declare its process DPI awareness before creating any windows. `WIN_InitDPIAwareness()` in [src/video/windows/SDL_windowsvideo.c:571-584]() reads the `SDL_WINDOWS_DPI_AWARENESS` hint and delegates to the appropriate declaration function.

| Hint value | Function | Win32 context constant |
|---|---|---|
| `permonitorv2` *(default)* | `WIN_DeclareDPIAwarePerMonitorV2` | `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2` |
| `permonitor` | `WIN_DeclareDPIAwarePerMonitor` | `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE` |
| `system` | `WIN_DeclareDPIAwareSystem` | `DPI_AWARENESS_CONTEXT_SYSTEM_AWARE` |
| `unaware` | `WIN_DeclareDPIAwareUnaware` | `DPI_AWARENESS_CONTEXT_UNAWARE` |

Each function has OS version fallbacks:

- `SetProcessDpiAwarenessContext` — Windows 10 1607+ (preferred path) [src/video/windows/SDL_windowsvideo.c:461-464]().
- `SetProcessDpiAwareness` from `SHCORE.DLL` — Windows 8.1 fallback [src/video/windows/SDL_windowsvideo.c:486-489]().
- `SetProcessDPIAware` from `USER32.DLL` — Windows Vista fallback [src/video/windows/SDL_windowsvideo.c:492-494]().

Per-monitor V2 is the default because it enables automatic non-client area (title bar, borders) DPI scaling and per-window DPI queries, which V1 lacks. A code comment in `WIN_DeclareDPIAwarePerMonitorV2` notes that `SetThreadDpiAwarenessContext` is explicitly avoided here because it does not correctly affect OpenGL rendering [src/video/windows/SDL_windowsvideo.c:466-473]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:454-584]()

---

## Dynamic API Loading

Because DPI-related APIs span multiple Windows versions, SDL dynamically loads all function pointers at device creation in `WIN_CreateDevice()` and stores them in `SDL_VideoData`.

**DPI function pointer loading — `WIN_CreateDevice()`**

```mermaid
flowchart TD
    WCD["WIN_CreateDevice()"]
    WCD --> U32["SDL_LoadObject(\"USER32.DLL\")"]
    WCD --> SHC["SDL_LoadObject(\"SHCORE.DLL\")"]
    WCD --> DXG["SDL_LoadObject(\"DXGI.DLL\")"]

    U32 --> A1["SDL_VideoData.SetProcessDpiAwarenessContext"]
    U32 --> A2["SDL_VideoData.SetThreadDpiAwarenessContext"]
    U32 --> A3["SDL_VideoData.GetThreadDpiAwarenessContext"]
    U32 --> A4["SDL_VideoData.GetAwarenessFromDpiAwarenessContext"]
    U32 --> A5["SDL_VideoData.AdjustWindowRectExForDpi"]
    U32 --> A6["SDL_VideoData.GetDpiForWindow"]
    U32 --> A7["SDL_VideoData.EnableNonClientDpiScaling"]
    U32 --> A8["SDL_VideoData.GetDisplayConfigBufferSizes"]
    U32 --> A9["SDL_VideoData.QueryDisplayConfig"]
    U32 --> A10["SDL_VideoData.DisplayConfigGetDeviceInfo"]
    SHC --> B1["SDL_VideoData.GetDpiForMonitor"]
    SHC --> B2["SDL_VideoData.SetProcessDpiAwareness"]
    DXG --> C1["SDL_VideoData.pDXGIFactory (IDXGIFactory*)"]
```

Any function pointer that fails to load is left `NULL`. All call sites check for `NULL` before calling [src/video/windows/SDL_windowsvideo.c:248-312]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:248-312](), [src/video/windows/SDL_windowsvideo.h:515-640]()

---

## Per-Monitor V2 Awareness Check

`WIN_IsPerMonitorV2DPIAware()` is called throughout the window and display code to switch between DPI-aware and legacy code paths. It uses `GetThreadDpiAwarenessContext()` and `AreDpiAwarenessContextsEqual()` to compare the active context against `DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2` [src/video/windows/SDL_windowsvideo.c:546-568]().

The `HIGHDPI_DEBUG` preprocessor macro enables verbose logging for all DPI-related paths [src/video/windows/SDL_windowsvideo.c:134](), [src/video/windows/SDL_windowsevents.c:62](), [src/video/windows/SDL_windowswindow.c:59]().

**Sources:** [src/video/windows/SDL_windowsvideo.c:546-568]()

---

## DPI-Aware Window Frame Calculations

Under per-monitor V2, the border and title bar are sized relative to the window's current DPI, not the system DPI. This means `AdjustWindowRectEx` gives incorrect frame sizes; `AdjustWindowRectExForDpi` must be used instead.

Two functions in [src/video/windows/SDL_windowswindow.c]() handle this:

**`WIN_AdjustWindowRectWithStyle()`** [src/video/windows/SDL_windowswindow.c:172-255]()

Takes an `SDL_Window` and its desired client-area dimensions and returns the full outer window rect (including frame) in Windows screen coordinates. It uses `SDL_VideoData->AdjustWindowRectExForDpi` if available [src/video/windows/SDL_windowswindow.c:215-217]().

**`WIN_AdjustWindowRectForHWND()`** [src/video/windows/SDL_windowswindow.c:274-307]()

Same logic but accepts a raw `HWND`. Used when adjusting an external window whose `SDL_Window` wrapper may not exist yet.

**Window rect computation flow**

```mermaid
flowchart TD
    A["WIN_AdjustWindowRectWithStyle() or WIN_AdjustWindowRectForHWND()"]
    A --> B{"WIN_IsPerMonitorV2DPIAware?"}
    B -- "yes" --> C["GetDpiForWindow(hwnd)"]
    C --> D["SDL_VideoData.AdjustWindowRectExForDpi(rect, style, menu, styleEx, dpi)"]
    B -- "no" --> E["AdjustWindowRectEx(rect, style, menu, styleEx)"]
    D --> F["SetWindowPos(hwnd, ...)"]
    E --> F
```

**Sources:** [src/video/windows/SDL_windowswindow.c:172-307]()

---

## WM_DPICHANGED Handling

`WM_DPICHANGED` (defined as `0x02E0` in [src/video/windows/SDL_windowsevents.c:115-117]()) is sent by Windows when a window moves to a monitor with a different DPI. SDL handles it in `WIN_WindowProc` in [src/video/windows/SDL_windowsevents.c]().

The message parameters are:

| Parameter | Content |
|---|---|
| `WPARAM` low word | New X DPI |
| `WPARAM` high word | New Y DPI (always equals X on modern Windows) |
| `LPARAM` | Pointer to `RECT` — suggested window position and size at the new DPI |

SDL uses the suggested `RECT` from `LPARAM` to reposition the window without user-visible flicker. It then fires `SDL_EVENT_WINDOW_DISPLAY_SCALE_CHANGED` so applications can re-query the content scale via `SDL_GetDisplayContentScale`.

`WM_GETDPISCALEDSIZE` (`0x02E4`) is also defined [src/video/windows/SDL_windowsevents.c:118-120](); Windows sends this before `WM_DPICHANGED` to ask the application for its preferred size at the new DPI before issuing the resize.

**Sources:** [src/video/windows/SDL_windowsevents.c:107-120]()

---

## Multi-Monitor Display Enumeration

Display enumeration is implemented in [src/video/windows/SDL_windowsmodes.c]().

### Content Scale per Monitor

`WIN_GetContentScale()` [src/video/windows/SDL_windowsmodes.c:251-275]() returns a monitor's content scale as `effective_dpi / 96.0f`. The query order is:

1. `SDL_VideoData.GetDpiForMonitor(hMonitor, MDT_EFFECTIVE_DPI, ...)` — Windows 8.1+.
2. `GetDeviceCaps(GetDC(NULL), LOGPIXELSX)` — Windows 8.0 and earlier (system-wide DPI only).
3. Hardcoded `USER_DEFAULT_SCREEN_DPI` (96) as a safe default [src/video/windows/SDL_windowsvideo.h:65-67]().

### Refresh Rate Precision via DXGI

`WIN_GetRefreshRate()` [src/video/windows/SDL_windowsmodes.c:214-248]() improves upon the integer `dmDisplayFrequency` field. When an `IDXGIOutput` is available, it calls `IDXGIOutput_FindClosestMatchingMode` to retrieve the exact rational numerator/denominator [src/video/windows/SDL_windowsmodes.c:237-240]().

`WIN_GetDXGIOutput()` [src/video/windows/SDL_windowsmodes.c:117-151]() walks the DXGI hierarchy using `SDL_VideoData.pDXGIFactory` to find the `IDXGIOutput` whose `DXGI_OUTPUT_DESC.DeviceName` matches the GDI device name from `EnumDisplayDevicesW`.

### Friendly Monitor Names

`WIN_GetDisplayNameVista()` [src/video/windows/SDL_windowsmodes.c:315-392]() resolves EDID monitor names by calling `SDL_VideoData.QueryDisplayConfig(QDC_ONLY_ACTIVE_PATHS, ...)` and then `SDL_VideoData.DisplayConfigGetDeviceInfo` with type `DISPLAYCONFIG_DEVICE_INFO_GET_TARGET_NAME`.

**Display enumeration pipeline**

```mermaid
flowchart TD
    RefD["WIN_RefreshDisplays()"]
    RefD --> EDD["EnumDisplayDevicesW()"]
    EDD --> AddD["WIN_AddDisplay(MONITORINFOEXW, hMonitor)"]

    AddD --> GDM["WIN_GetDisplayMode(ENUM_CURRENT_SETTINGS)"]
    AddD --> GCS["WIN_GetContentScale(hMonitor)"]
    AddD --> GDN["WIN_GetDisplayNameVista(deviceName)"]
    AddD --> GDO["WIN_GetDXGIOutput(DeviceName)"]

    GCS --> GDPM["SDL_VideoData.GetDpiForMonitor(MDT_EFFECTIVE_DPI)"]
    GDN --> QDC["SDL_VideoData.QueryDisplayConfig + DisplayConfigGetDeviceInfo"]
    GDO --> DXGI["IDXGIFactory_EnumAdapters + IDXGIAdapter_EnumOutputs"]

    GDM --> GRR["WIN_GetRefreshRate(dxgi_output, devmode)"]
    GRR --> FCCM["IDXGIOutput_FindClosestMatchingMode"]

    AddD --> GModes["WIN_GetDisplayModes()"]
    GModes --> EnumW["EnumDisplaySettingsW(index++)"]
```

**Sources:** [src/video/windows/SDL_windowsmodes.c:117-392]()

---

## HDR and Color Space Properties

SDL queries HDR metadata per monitor using DXGI 1.6, conditional on `HAVE_DXGI1_6_H`.

**`WIN_GetMonitorDESC1()`** [src/video/windows/SDL_windowsmodes.c:394-440]()

Walks all adapters and outputs, queries each `IDXGIOutput` for `IDXGIOutput6`, and calls `IDXGIOutput6_GetDesc1`. Returns the `DXGI_OUTPUT_DESC1` struct which contains `ColorSpace` and luminance limits.

**`WIN_GetHDRProperties()`** [src/video/windows/SDL_windowsmodes.c:540-568]()

Checks `DXGI_OUTPUT_DESC1.ColorSpace` for `DXGI_COLOR_SPACE_RGB_FULL_G2084_NONE_P2020` (PQ/HDR10). If present, populates `SDL_HDROutputProperties` and delegates SDR white level to `WIN_GetSDRWhitePoint()`.

**`WIN_GetSDRWhitePoint()`** [src/video/windows/SDL_windowsmodes.c:512-538]()

Uses `SDL_VideoData.DisplayConfigGetDeviceInfo` with the type id `DISPLAYCONFIG_DEVICE_INFO_GET_SDR_WHITE_LEVEL` (11) to read `SDRWhiteLevel`, dividing by 1000.0f to obtain a normalized float [src/video/windows/SDL_windowsmodes.c:535-536]().

**Sources:** [src/video/windows/SDL_windowsmodes.c:394-568]()

---

## Key Data Structures

| Structure | File | Role |
|---|---|---|
| `SDL_VideoData` | `SDL_windowsvideo.h` | Holds all DPI/DisplayConfig function pointers, `pDXGIFactory`, and library handles [src/video/windows/SDL_windowsvideo.h:385-434]() |
| `SDL_WindowData` | `SDL_windowswindow.h` | Per-window HWND, HDC, and window adjustment state [src/video/windows/SDL_windowswindow.h:62-108]() |
| `SDL_DisplayModeData` | `SDL_windowsmodes.c` | Wraps the raw `DEVMODEW` for each enumerated display mode [src/video/windows/SDL_windowsmodes.c:46-49]() |
| `DISPLAYCONFIG_PATH_INFO` | `SDL_windowsvideo.h` | Full display path info structure (inline for older SDKs) [src/video/windows/SDL_windowsvideo.h:141-146]() |

**Sources:** [src/video/windows/SDL_windowsvideo.h:141-434](), [src/video/windows/SDL_windowswindow.h:62-108](), [src/video/windows/SDL_windowsmodes.c:46-49]()

---

## Key Functions Reference

| Function | File | Purpose |
|---|---|---|
| `WIN_InitDPIAwareness` | `SDL_windowsvideo.c` | Reads hint and sets process DPI awareness [src/video/windows/SDL_windowsvideo.c:571-584]() |
| `WIN_DeclareDPIAwarePerMonitorV2` | `SDL_windowsvideo.c` | Declares per-monitor V2 awareness with OS fallback [src/video/windows/SDL_windowsvideo.c:454-477]() |
| `WIN_IsPerMonitorV2DPIAware` | `SDL_windowsvideo.c` | Returns true when the active context is per-monitor V2 [src/video/windows/SDL_windowsvideo.c:546-568]() |
| `WIN_GetContentScale` | `SDL_windowsmodes.c` | Computes `effective_dpi / 96.0f` for an `HMONITOR` [src/video/windows/SDL_windowsmodes.c:251-275]() |
| `WIN_GetRefreshRate` | `SDL_windowsmodes.c` | Returns precise refresh rate using `IDXGIOutput` [src/video/windows/SDL_windowsmodes.c:214-248]() |
| `WIN_GetHDRProperties` | `SDL_windowsmodes.c` | Reads HDR metadata via `IDXGIOutput6_GetDesc1` [src/video/windows/SDL_windowsmodes.c:540-568]() |
| `WIN_AdjustWindowRectWithStyle` | `SDL_windowswindow.c` | Converts client rect to outer rect with DPI-correct frame [src/video/windows/SDL_windowswindow.c:172-255]() |

**Sources:** [src/video/windows/SDL_windowsvideo.c:454-584](), [src/video/windows/SDL_windowsmodes.c:117-568](), [src/video/windows/SDL_windowswindow.c:172-255]()

---

