<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · extra page Windows Shell Surfaces and Cursor Overlay · fetched 2026-11-13 -->

# Windows Shell Surfaces and Cursor Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/windows/Cargo.toml](crates/windows/Cargo.toml)
- [crates/windows/src/system/cursor_overlay/cursor_image.rs](crates/windows/src/system/cursor_overlay/cursor_image.rs)
- [crates/windows/src/system/cursor_overlay/cursor_image_tests.rs](crates/windows/src/system/cursor_overlay/cursor_image_tests.rs)
- [crates/windows/src/system/cursor_overlay/geometry.rs](crates/windows/src/system/cursor_overlay/geometry.rs)
- [crates/windows/src/system/cursor_overlay/mod.rs](crates/windows/src/system/cursor_overlay/mod.rs)
- [crates/windows/src/system/cursor_overlay/monitors.rs](crates/windows/src/system/cursor_overlay/monitors.rs)
- [crates/windows/src/system/cursor_overlay/monitors_tests.rs](crates/windows/src/system/cursor_overlay/monitors_tests.rs)
- [crates/windows/src/system/cursor_overlay/presentation.rs](crates/windows/src/system/cursor_overlay/presentation.rs)
- [crates/windows/src/system/cursor_overlay/render.rs](crates/windows/src/system/cursor_overlay/render.rs)
- [crates/windows/src/system/cursor_overlay/surface_host.rs](crates/windows/src/system/cursor_overlay/surface_host.rs)
- [crates/windows/src/system/cursor_overlay/window.rs](crates/windows/src/system/cursor_overlay/window.rs)
- [skills/agent-desktop-windows/references/shell-and-overlay.md](skills/agent-desktop-windows/references/shell-and-overlay.md)

</details>



## Purpose and Scope

This page documents the Windows-specific implementation details for OS shell surfaces (such as the Start menu, taskbar, system tray, and Action Center), the notification subsystem, and the detached cursor overlay renderer (`SurfaceHost`) managed by `agent-desktop-windows`. It covers how shell windows are raised and inspected via UI Automation (UIA), how the detached cursor renderer communicates over local pipes, and how frames are composed, layered, and presented using Win32 GDI and layered windows.

---

## 1. Windows Shell Surfaces and Notification Integration

The Windows platform adapter handles system-level shell surfaces that fall outside standard application window inventories. Surfaces are exposed via commands such as `open-system-surface --surface <kind>` and read via `snapshot --surface <kind>`.

### Shell Surface Kinds

The supported shell surface kinds and their behaviors are defined in shell reference documentation:
- `start-menu`: Invoked via virtual key equivalents or shell automation. Prior to Windows 11, it presents a search overlay rooted at a `SearchTextBox`.
- `taskbar`: Promoted notification area items and taskbar elements.
- `system-tray`: Promoted notification-area items.
- `system-tray-overflow`: Overflow flyout items. Requires raising the flyout first via `open-system-surface --surface system-tray-overflow` to satisfy occlusion checks.
- `action-center`: Houses quick actions and notifications. Replaces deprecated quick-settings.

Strict headless execution refuses system surface commands with `POLICY_DENIED` unless global `--headed` is specified. Window handles use the format `w-<hwnd>`.

### Notification Subsystem

Notifications are read and driven through UI Automation targeting the Action Center. The reader keys on specific landmark `AutomationId` values:
- `MainListView`: Present when notifications are available.
- Empty-state shape: Present when the center has zero notifications.
- `ClearAllButton`: Top-level control to clear notifications.

Read operations require the Action Center to be open. Under strict headless configurations, reading closed centers triggers `POLICY_DENIED`, whereas `--headed` automatically raises the center and restores desktop state afterward.

```
+-----------------------------------------------------------------+
| Natural Language Space: Action Center & Shell Surface Operations|
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Code Entity Space: UIA Landmarks & Shell Commands               |
| - open-system-surface [--surface <kind>]                        |
| - list-notifications / dismiss-notification                     |
| - UIA AutomationId: "MainListView", "ClearAllButton"            |
+-----------------------------------------------------------------+
```

Sources: `skills/agent-desktop-windows/references/shell-and-overlay.md:1-77`

---

## 2. Cursor Overlay Architecture and `SurfaceHost`

The Windows cursor overlay is implemented as a detached child process of the CLI binary that outlives individual short-lived CLI invocations. Communication occurs over a local control transport pipe.

### The `SurfaceHost` Lifecycle

The renderer state is managed by `SurfaceHost`, which samples a monotonic clock rather than counting frames to track motion trajectory (`CursorMotion`). Control processing is split into two phases to optimize responsiveness:

1. **`apply`**: Executes synchronously before answering the control sender. It adopts visual styles, updates captions, and repositions the cursor via travel logic so that the cursor is already at its destination when an action dispatches [crates/windows/src/system/cursor_overlay/surface_host.rs:72-105]().
2. **`settle`**: Executes asynchronously *after* the sender has been answered and the connection released. It handles non-blocking flourish animations, such as easing in the label card or rendering click ripples, while allowing subsequent control commands to be read concurrently [crates/windows/src/system/cursor_overlay/surface_host.rs:114-135]().

```mermaid
graph TD
    A["CursorOverlayControl"] -->|Dispatched| B["SurfaceHost::apply"]
    B -->|Adopt Style & Label| C["Cursor Travel / Position Update"]
    B -->|Acknowledge Sender| D["Client Action Unblocked"]
    D --> E["SurfaceHost::settle"]
    E -->|Asynchronous| F["Card Reveal & Click Ripple Effects"]
```
*Figure 1: Two-phase control processing in `SurfaceHost` bridging request acknowledgement and asynchronous flourish rendering.*

Sources: `crates/windows/src/system/cursor_overlay/mod.rs:1-51]`, `crates/windows/src/system/cursor_overlay/surface_host.rs:1-157]()`

---

## 3. Rendering Pipeline, Geometry, and `OverlayWindow`

The overlay relies on a specialized Win32 window (`OverlayWindow`) and a pure composition engine (`render::compose`) that produces alpha-blended buffers without requiring direct desktop interaction during layout tests.

### Window Extended Styles

`OverlayWindow::create` initializes a topmost, click-through, non-activating window using extended styles [crates/windows/src/system/cursor_overlay/window.rs:62-101]():
- `WS_EX_LAYERED`: Enables alpha-blended updates via `UpdateLayeredWindow`.
- `WS_EX_TRANSPARENT`: Guarantees click-through behavior (input events pass through the window to applications beneath).
- `WS_EX_TOOLWINDOW`: Prevents appearance in taskbar alt-tab menus.
- `WS_EX_NOACTIVATE`: Ensures the window never steals focus when created, shown, painted, or moved.
- `WS_EX_TOPMOST`: Keeps the overlay above standard windows.

### Frame Composition

The composition engine (`crates/windows/src/system/cursor_overlay/render.rs`) computes bounding boxes and draws UI elements into a transparent backing `Surface`:

| Module / Struct | File Path | Role |
| :--- | :--- | :--- |
| `SurfaceHost` | `crates/windows/src/system/cursor_overlay/surface_host.rs` | Coordinates renderer state, motion phases, and session end watches. |
| `OverlayWindow` | `crates/windows/src/system/cursor_overlay/window.rs` | Encapsulates Win32 window creation, message pumping, and `UpdateLayeredWindow` calls. |
| `Frame` & `Composed` | `crates/windows/src/system/cursor_overlay/render.rs` | Resolves tip position, styles, ripples, highlights, and label boxes into pixel surfaces. |
| `geometry` | `crates/windows/src/system/cursor_overlay/geometry.rs` | Provides pure coordinate calculations for glyphs, bubbles, and highlights. |

```
+-----------------------------------------------------------------+
| Natural Language Space: Detached Overlay Window & Presentation  |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Code Entity Space: Win32 Integration & Composition              |
| - OverlayWindow::create() (WS_EX_LAYERED, WS_EX_TRANSPARENT)    |
| - render::compose(frame: &Frame<'_>) -> Composed                |
| - window::OverlayWindow::present(...)                           |
+-----------------------------------------------------------------+
```

Sources: `crates/windows/src/system/cursor_overlay/window.rs:1-174]`, `crates/windows/src/system/cursor_overlay/render.rs:1-136]()`

---

## 4. Monitors and Display Topology

Monitor topology and positioning are handled in `crates/windows/src/system/cursor_overlay/monitors.rs`. To allow unit testing of mixed-DPI or multi-monitor arrangements that cannot be physically observed on single-monitor runner rigs, monitor selection is decoupled from Win32 API calls via the `OverlayMonitor` struct.

### Key Functions

- `monitor_for_point(monitors: &[OverlayMonitor], point: &Point) -> Option<&OverlayMonitor>`: Determines which monitor contains a given physical pixel coordinate. If a point falls in the gap between non-adjacent monitors, it selects the nearest monitor deterministically based on squared distance to the monitor center [crates/windows/src/system/cursor_overlay/monitors.rs:33-51]().
- `resting_point(monitors: &[OverlayMonitor]) -> Option<Point>`: Computes the midpoint of the primary monitor's work area, serving as the initial resting coordinate for the cursor overlay before any action places it [crates/windows/src/system/cursor_overlay/monitors.rs:55-64]().

Sources: `crates/windows/src/system/cursor_overlay/monitors.rs:1-78]`, `crates/windows/src/system/cursor_overlay/monitors_tests.rs:1-115]()`

---

## 5. Cursor Image Pipeline and Caching

Custom cursor images (PNG files supplied via configuration) are decoded and cached per-thread to avoid redundant disk reads and decoding overhead.

### Caching and Premultiplication

- **`FileStamp`**: Tracks file length and modification time (`(u64, Option<SystemTime>)`) to invalidate cached decodes whenever the underlying PNG file is replaced or modified [crates/windows/src/system/cursor_overlay/cursor_image.rs:25-52]().
- **Premultiplied BGRA**: Decoded PNG pixels are converted into premultiplied BGRA format so that raster composition performs source-over alpha blending efficiently [crates/windows/src/system/cursor_overlay/cursor_image.rs:108-165]().
- **Error Resilience**: If a PNG file fails to decode (e.g., corrupted data or partial write), the failure is not permanently cached; subsequent render frames retry decoding once the file stamp changes [crates/windows/src/system/cursor_overlay/cursor_image_tests.rs:93-104]().

Sources: `crates/windows/src/system/cursor_overlay/cursor_image.rs:1-170]`, `crates/windows/src/system/cursor_overlay/cursor_image_tests.rs:1-105]()`

---

