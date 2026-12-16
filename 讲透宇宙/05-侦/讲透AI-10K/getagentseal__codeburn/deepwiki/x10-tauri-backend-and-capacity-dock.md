<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Tauri Backend and Capacity Dock · fetched 2026-11-19 -->

# Tauri Backend and Capacity Dock

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar-windows.yml](.github/workflows/release-menubar-windows.yml)
- [.github/workflows/windows-menubar-ci.yml](.github/workflows/windows-menubar-ci.yml)
- [windows/DEVELOPMENT.md](windows/DEVELOPMENT.md)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src-tauri/src/refresh.rs](windows/src-tauri/src/refresh.rs)
- [windows/src-tauri/src/session.rs](windows/src-tauri/src/session.rs)
- [windows/src-tauri/src/telemetry.rs](windows/src-tauri/src/telemetry.rs)
- [windows/src-tauri/src/tray_status.rs](windows/src-tauri/src/tray_status.rs)
- [windows/src-tauri/src/update.rs](windows/src-tauri/src/update.rs)
- [windows/src-tauri/wix/uninstall-cleanup.wxs](windows/src-tauri/wix/uninstall-cleanup.wxs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/Settings.tsx](windows/src/Settings.tsx)
- [windows/src/components/CLIUpdateBanner.tsx](windows/src/components/CLIUpdateBanner.tsx)
- [windows/src/components/TelemetryNotice.tsx](windows/src/components/TelemetryNotice.tsx)
- [windows/src/components/UpdateBadge.tsx](windows/src/components/UpdateBadge.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/lib/refresh.ts](windows/src/lib/refresh.ts)
- [windows/src/lib/telemetry.ts](windows/src/lib/telemetry.ts)
- [windows/src/lib/update.ts](windows/src/lib/update.ts)
- [windows/src/settings/AboutPane.tsx](windows/src/settings/AboutPane.tsx)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)
- [windows/src/settings/controls.tsx](windows/src/settings/controls.tsx)

</details>



This page documents the architecture and implementation of the Windows Tauri backend and the Capacity Dock within the CodeBurn project (`windows/src-tauri/` and `windows/src/`). It covers the application entrypoint, `AppState`, single-instance handling via `SecondLaunch`, Tauri IPC commands, the math and win32 interaction model of `dock.rs`, client-side dock geometry and preference syncing, and background support subsystems like updates and telemetry.

---

## 1. Tauri Application Entrypoint and State Management

The Tauri backend initializes through the `run` entrypoint in `windows/src-tauri/src/lib.rs` [windows/src-tauri/src/lib.rs:105](). It registers plugins for single-instance checks (`tauri_plugin_single_instance`), process execution (`tauri_plugin_shell`), and URL handling (`tauri_plugin_opener`) [windows/src-tauri/src/lib.rs:108-128]().

### Single-Instance and `SecondLaunch`
To prevent multiple background tray/dock instances, the `tauri_plugin_single_instance` plugin intercepts subsequent launches and passes their command-line arguments to the running primary instance [windows/src-tauri/src/lib.rs:107](). 

The `SecondLaunch` enum defines the control actions triggered by secondary executions:
- `SecondLaunch::ShowPopover`: Brings up the main floating popover window [windows/src-tauri/src/lib.rs:81-83].
- `SecondLaunch::Quit`: Immediately exits the application [windows/src-tauri/src/lib.rs:84].
- `SecondLaunch::ReloadSettings`: Re-reads configuration files from disk when modified externally [windows/src-tauri/src/lib.rs:85-88].

`parse_second_launch` scans the argument slice for control flags (`--quit`, `--reload-settings`) [windows/src-tauri/src/lib.rs:92-102]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[run] --> B[tauri_plugin_single_instance]
        B --> C[parse_second_launch]
        C -->|"--quit"| D[SecondLaunch::Quit]
        C -->|"--reload-settings"| E[SecondLaunch::ReloadSettings]
        C -->|Default| F[SecondLaunch::ShowPopover]
        D --> G[app.exit]
        E --> H[reload_settings]
        F --> I[show_popover]
    end
```
*Sources: [windows/src-tauri/src/lib.rs:80-140]()*

### `AppState` Structure
Managed application state is stored in `AppState`, wrapping thread-safe primitives accessed across Tauri command handlers and background Tokio tasks [windows/src-tauri/src/lib.rs:65-74]():
- `cli`: A `Mutex<CodeburnCli>` handle controlling CLI binary spawning [windows/src-tauri/src/lib.rs:66]().
- `config`: A `Mutex<CurrencyConfig>` instance mapping currency configurations [windows/src-tauri/src/lib.rs:67]().
- `fx`: An `FxCache` handling Frankfurter foreign exchange lookups [windows/src-tauri/src/lib.rs:68]().
- `plan`: A `PlanClient` managing Claude OAuth subscriptions [windows/src-tauri/src/lib.rs:69]().
- `glance`: A `glance::GlanceCache` holding state slices for the Capacity Dock [windows/src-tauri/src/lib.rs:70-74]().

```
Sources: [windows/src-tauri/src/lib.rs:65-148]()
```

---

## 2. Tauri Commands and Background Subsystems

The backend exposes Tauri commands that power the React frontend across several modular files in `windows/src-tauri/src/`:

- **`refresh.rs`**: Manages data fetching cadences from the `codeburn` CLI binary, adjusting intervals depending on whether the popover is active or hidden.
- **`tray_status.rs`**: Updates notification area tray icons and constructs status payloads matching the macOS menubar specifications.
- **`session.rs`**: Tracks session activity states, sleep/wake transitions, and unattended idle lock states [windows/src/lib/quota.ts:166-168]().
- **`settings.rs`**: Reads and writes configuration data safely using file locks (`flock`) on `~/.config/codeburn/config.json`.
- **`usage_guard.rs`**: Enforces user-defined spend limits and quota thresholds.

```
Sources: [windows/src-tauri/src/lib.rs:5-25](), [windows/DEVELOPMENT.md:150-155]()
```

---

## 3. Capacity Dock Geometry and Window Management (`dock.rs`)

The Capacity Dock on Windows is implemented in `windows/src-tauri/src/dock.rs`. It creates a transparent, always-on-top Tauri webview window positioned along a screen edge [windows/src-tauri/src/dock.rs:1-12]().

### Geometry and Scaling
Scaled metrics are calculated via `Metrics::for_scale`, clamping between `MIN_SCALE` (0.6) and `MAX_SCALE` (1.2) [windows/src-tauri/src/dock.rs:33-77](). All calculated values are rounded to whole pixels to prevent continuous layout invalidation overhead inside WebView2:

```rust
pub struct Metrics {
    pub rail_width: i32,
    pub horizontal_rail_width: i32,
    pub row_height: i32,
    pub row_spacing: i32,
    pub rail_along_pad: i32,
    pub flare_compensation: i32,
    pub detail_width: i32,
    pub detail_max_height: i32,
    pub detail_overhang: i32,
}
```
*Sources: [windows/src-tauri/src/dock.rs:41-77]*

### Pointer Tracking and Click-Through
Because the dock window dimensions encompass both the slim quota rail and the expanded hover bubble, pointer tracking uses Win32 `user32` cursor polling [windows/src-tauri/src/dock.rs:6-12](). 

Polling frequency dynamically adapts based on proximity to the window bounds to balance responsiveness with CPU consumption [windows/src-tauri/src/dock.rs:97-106]():
- **`POLL_NEAR_MS` (16ms)**: Active when the cursor is within `POLL_NEAR_DISTANCE` (120px) of the rail.
- **`POLL_MID_MS` (40ms)**: Active within the mid-distance band (`600px`).
- **`POLL_FAR_MS` (120ms)**: Idling rate when the cursor is far from the dock.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A[dock.rs] --> B[Metrics::for_scale]
        A --> C[Cursor Polling Loop]
        C -->|"< 120px"| D[POLL_NEAR_MS: 16ms]
        C -->|"120px - 600px"| E[POLL_MID_MS: 40ms]
        C -->|"> 600px"| F[POLL_FAR_MS: 120ms]
        C --> G[SetWindowRgn / Click-Through]
    end
```
*Sources: [windows/src-tauri/src/dock.rs:63-107]()*

```
Sources: [windows/src-tauri/src/dock.rs:1-110]()
```

---

## 4. Capacity Dock Frontend and Preferences

The React frontend for the dock resides in `windows/src/Dock.tsx`, utilizing pure geometry utilities from `windows/src/dockGeometry.ts` and preference stores from `windows/src/lib/dockPrefs.ts`.

### Preferences and Auto-Seeding
`DockPrefs` handles configuration persistence including scale, theme (`graphite` vs `glass`), gauge shapes (`circle` vs `squircle`), and visible provider lists [windows/src/lib/dockPrefs.ts:35-47](). 

If `manualSelection` is false, `autoSeed` automatically populates the active provider array based on connected telemetry streams up to `DOCK_MAX_AUTO_PROVIDERS` (5) [windows/src/lib/dockPrefs.ts:129-141]().

```typescript
export type DockPrefs = {
  enabled: boolean
  preferred: string | null
  scale: number
  theme: DockTheme
  gaugeShape: DockGaugeShape
  providers: string[]
  manualSelection: boolean
}
```
*Sources: [windows/src/lib/dockPrefs.ts:35-47]*

### UI Animation and Rendering
`windows/src/Dock.tsx` implements custom hooks like `useEased` and `useTimers` to mirror macOS physics curves (e.g., cubic-bezier timing functions defined in `windows/src/dock.css`) [windows/src/Dock.tsx:124-179](). The `Ring` component builds SVG progress gauges mapped to quota percentages and severity color tokens [windows/src/Dock.tsx:181-213]().

```
Sources: [windows/src/Dock.tsx:1-213](), [windows/src/dockGeometry.ts:1-94](), [windows/src/lib/dockPrefs.ts:1-155]()
```

---

## 5. Maintenance Subsystems: Updates and Telemetry

### Update Engine (`update.rs`)
`windows/src-tauri/src/update.rs` polls GitHub releases (`https://api.github.com/repos/getagentseal/codeburn/releases`) to detect newer MSI packages or CLI versions [windows/src-tauri/src/update.rs:31-32](). 

- **Store-Managed Detection**: If running inside a Microsoft Store package, automated updates are disabled (`storeManaged = true`), deferring updates entirely to the Store runtime [windows/src-tauri/src/update.rs:14-16]().
- **Manual Installation**: Due to lack of code-signing certificates for standalone MSIs, updates direct users to release pages or terminal commands (`npm update -g codeburn`) [windows/src-tauri/src/update.rs:8-13, 48]().

### Telemetry (`telemetry.rs`)
Consent-gated anonymous telemetry mirrors the Electron telemetry subsystem, staging usage events and dispatching batched HTTPS payloads once user opt-in is confirmed [windows/DEVELOPMENT.md:29]().

```
Sources: [windows/src-tauri/src/update.rs:1-115](), [windows/DEVELOPMENT.md:28-30]()
```

---

