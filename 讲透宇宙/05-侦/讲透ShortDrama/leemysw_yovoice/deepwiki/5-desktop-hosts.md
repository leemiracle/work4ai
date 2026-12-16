<!-- source: DeepWiki mcp.deepwiki.com · repo leemysw/yovoice · page 5 Desktop Hosts · fetched 2026-11-12 -->

# Desktop Hosts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift
- desktop/macos/Sources/VoiceWorkbenchMac/main.swift
- desktop/windows/VoiceWorkbench/LocalService.cs
- desktop/windows/VoiceWorkbench/MainWindow.xaml.cs
- web/src/features/settings/storage-settings.tsx

</details>



This page provides a high-level overview of the native macOS and Windows desktop shells that wrap the `yovoice-service` Go backend and the React web user interface. These native shells provide window management, local process supervision, system tray integration, auto-updates, and native menus while delegating all application logic and state management to the local backend service.

For detailed technical documentation, refer to the child pages:
- [macOS Host](#5.1)
- [Windows Host](#5.2)
- [Packaging, Icons and Installers](#5.3)

---

## Architecture and Process Topology

The desktop hosts operate by spawning and supervising a local instance of the Go service (`yovoice-service` or `yovoice-service.exe`) upon launch, communicating with it over a loopback HTTP connection secured by a runtime-generated authentication token.

```mermaid
graph TD
    subgraph "Native Shell"
    A["AppDelegate / MainWindow"] -->|Spawns| B["LocalService / Process"]
    A -->|Renders UI| C["WKWebView / WebView2"]
    end
    subgraph "Go Backend Service"
    B -->|REST/SSE| D["yovoice-service"]
    D -->|Manages| E["audiocpp_server"]
    end
    C -->|Loopback HTTP + Token| D

    classDef default stroke:#000,fill:none;
```
*Figure 1: Desktop Host Process Topology bridging native shells and the Go service backend.*

> **Sources:**
> - `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:6-72`
> - `desktop/windows/VoiceWorkbench/LocalService.cs:9-113`

---

## 5.1 macOS Host

The macOS host is implemented using Swift, AppKit, and `WKWebView` (`desktop/macos/Sources/VoiceWorkbenchMac/main.swift`). It manages single-instance application activation, native menus, window state restoration, localization support via `HostL10n`, and an automated background update checker (`AppUpdater`).

```mermaid
graph TD
    subgraph "macOS Host Code Entities"
    M[main.swift] -->|Delegates to| A["AppDelegate"]
    A -->|Manages Window & Menu| W["NSWindow & NSMenu"]
    A -->|Loads UI Strings| L["HostL10n"]
    A -->|Spawns Backend| P["Process"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: macOS Host components and entry points.*

For deep technical details on the AppKit lifecycle, data root resolution, IPC bridge messaging, and Sparkle-based or direct auto-updates, see [macOS Host](#5.1).

> **Sources:**
> - `desktop/macos/Sources/VoiceWorkbenchMac/main.swift:1-72`
> - `desktop/macos/Sources/VoiceWorkbenchMac/HostL10n.swift:20-53`

---

## 5.2 Windows Host

The Windows host is built on WPF and WebView2 (`desktop/windows/VoiceWorkbench/MainWindow.xaml.cs`). It coordinates with a `LocalService` supervisor (`desktop/windows/VoiceWorkbench/LocalService.cs`) to manage the Go service process, handle data root directory validation and recovery, persist window placement, and provide system tray integration with custom context menus and balloon tips.

```mermaid
graph TD
    subgraph "Windows Host Code Entities"
    MW["MainWindow.xaml.cs"] -->|Controls Lifecycle| LS["LocalService"]
    MW -->|Hosts UI| WV["WebView2CompositionControl"]
    LS -->|Validates Path| DR["DetermineDataRoot"]
    MW -->|Notifies User| TI["NotifyIcon"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Windows Host process supervision and UI integration.*

For details on draft recovery during unexpected shutdowns, Inno Setup integration, and local RPC routing, see [Windows Host](#5.2).

> **Sources:**
> - `desktop/windows/VoiceWorkbench/MainWindow.xaml.cs:13-60`
> - `desktop/windows/VoiceWorkbench/LocalService.cs:10-92`

---

## 5.3 Packaging, Icons and Installers

Cross-platform distribution requires specialized packaging scripts, code signing configurations, icon generation pipelines, and installer definitions (such as Inno Setup scripts for Windows and disk image bundling for macOS). These scripts ensure that binaries like `audiocpp_server` and `yovoice-service` are bundled correctly alongside the React web assets (`web/src/`).

For details on build scripts, code-signing workflows, and automated smoke checks, see [Packaging, Icons and Installers](#5.3).

> **Sources:**
> - `desktop/windows/VoiceWorkbench/LocalService.cs:37-112`
> - `web/src/features/settings/storage-settings.tsx:41-72`

---

