<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · page 5 Desktop Applications · fetched 2026-11-19 -->

# Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/electron/main.test.ts](app/electron/main.test.ts)
- [app/electron/main.ts](app/electron/main.ts)
- [app/electron/preload.ts](app/electron/preload.ts)
- [app/renderer/App.test.tsx](app/renderer/App.test.tsx)
- [app/renderer/App.tsx](app/renderer/App.tsx)
- [app/renderer/components/Onboarding.tsx](app/renderer/components/Onboarding.tsx)
- [app/renderer/lib/types.ts](app/renderer/lib/types.ts)
- [app/renderer/sections/Settings.test.tsx](app/renderer/sections/Settings.test.tsx)
- [app/renderer/sections/Settings.tsx](app/renderer/sections/Settings.tsx)
- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)
- [windows/src-tauri/src/dock.rs](windows/src-tauri/src/dock.rs)
- [windows/src-tauri/src/lib.rs](windows/src-tauri/src/lib.rs)
- [windows/src/Dock.tsx](windows/src/Dock.tsx)
- [windows/src/dock.css](windows/src/dock.css)
- [windows/src/dockGeometry.ts](windows/src/dockGeometry.ts)
- [windows/src/lib/dockPrefs.ts](windows/src/lib/dockPrefs.ts)
- [windows/src/lib/glance.ts](windows/src/lib/glance.ts)
- [windows/src/lib/quota.ts](windows/src/lib/quota.ts)
- [windows/src/settings/GeneralPane.tsx](windows/src/settings/GeneralPane.tsx)
- [windows/src/settings/ProviderPane.tsx](windows/src/settings/ProviderPane.tsx)

</details>



This page provides a high-level overview of the graphical user interface (GUI) surfaces supported by CodeBurn. CodeBurn offers several native and cross-platform desktop interfaces—ranging from an Electron-based multi-platform application (`app/`) to native platform shells like the macOS menubar app (`mac/`), the Windows Tauri tray application (`windows/`), and the GNOME Shell extension (`gnome/`). All GUI surfaces interact with the core engine through a shared CLI-bridge pattern, leveraging resident subprocesses and IPC protocols.

For deep technical details, see the child pages:
- [Electron Desktop App](#5.1)
- [macOS Menubar Application](#5.2)
- [Windows Tray Application (Tauri)](#5.3)
- [GNOME Shell Extension](#5.4)

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/CodeBurnApp.swift`, `windows/src-tauri/src/lib.rs`

---

## Shared CLI-Bridge Pattern

CodeBurn GUI surfaces do not duplicate business logic, cost calculation, or session parsing. Instead, they operate as thin clients that wrap the underlying TypeScript core via a shared CLI-bridge pattern. Depending on the surface, this communication occurs through Electron IPC handlers (`app/electron/main.ts`), Swift data clients (`mac/Sources/CodeBurnMenubar/Data/DataClient.swift`), or Tauri Rust command wrappers (`windows/src-tauri/src/lib.rs`).

To prevent command injection and ensure data integrity, all user parameters (such as periods, date ranges, and provider identifiers) are strictly validated before constructing CLI argument vectors (`argv`). Furthermore, GUIs maintain a resident background server connection (`ServeConnection.shared` on macOS, or persistent child management in Electron and Tauri) to avoid cold-start overhead on routine refresh ticks.

```mermaid
graph TD
    UI["GUI Renderer/View"] -->|"IPC / Tauri Command / Swift Client"| Bridge["CLI Bridge Layer"]
    Bridge -->|"Validated argv"| Validation["Input Sanitization & Validation"]
    Validation -->|"Spawn or Resident Pipe"| CoreCLI["CodeBurn CLI / src/serve.ts"]
    CoreCLI -->|"JSON Payload / MenubarPayload"| Bridge
    Bridge -->|"State Update"| UI

    subgraph Code_Entities
        UI
        Bridge["app/electron/main.ts / mac/.../DataClient.swift / windows/src-tauri/src/lib.rs"]
        Validation["vPeriod / vProvider / vRange"]
        CoreCLI["src/serve.ts"]
    end
```
*Diagram 1: The CodeBurn CLI-Bridge architecture bridging GUI intent to core execution.*

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/Data/DataClient.swift`, `windows/src-tauri/src/lib.rs`

---

## Desktop Surface Overview

CodeBurn tailors its desktop experience to each host operating system's native paradigm while maintaining a unified schema (`MenubarPayload`, `QuotaProvider`, etc.) across all clients.

```mermaid
graph TD
    DesktopApps["Desktop Applications"] --> Electron["Electron Cross-Platform App (app/)"]
    DesktopApps --> MacMenuBar["macOS Menubar Application (mac/)"]
    DesktopApps --> WinTauri["Windows Tray Application (windows/)"]
    DesktopApps --> GnomeExt["GNOME Shell Extension (gnome/)"]

    Electron --> ElectronMain["main.ts & preload.ts"]
    MacMenuBar --> MacStore["AppStore.swift & AppDelegate.swift"]
    WinTauri --> TauriLib["lib.rs & dock.rs"]
    GnomeExt --> GnomePanel["CodeBurnIndicator & dataClient"]

    subgraph Code_Entities
        ElectronMain["app/electron/main.ts"]
        MacStore["mac/Sources/CodeBurnMenubar/AppStore.swift"]
        TauriLib["windows/src-tauri/src/lib.rs"]
        GnomePanel["gnome/extension.js"]
    end
```
*Diagram 2: Mapping desktop GUI surfaces to their primary backend code entities.*

Sources: `app/electron/main.ts`, `mac/Sources/CodeBurnMenubar/AppStore.swift`, `windows/src-tauri/src/lib.rs`, `gnome/extension.js`

---

## 5.1 Electron Desktop App

The cross-platform Electron application (`app/`) provides a full-window dashboard experience built with React, Vite, and Tailwind CSS. It embeds the main process (`app/electron/main.ts`), a secure preload bridge (`app/electron/preload.ts`), and rich renderer sections (`app/renderer/App.tsx`).

For details, see [Electron Desktop App](#5.1).

Sources: `app/electron/main.ts`, `app/electron/preload.ts`, `app/renderer/App.tsx`

---

## 5.2 macOS Menubar Application

Built entirely in native Swift and SwiftUI, the macOS menubar application (`mac/`) runs as an accessory app (`CodeBurnApp.swift`) presenting a status item popover, trend charts (`HeatmapSection.swift`), a state store (`AppStore.swift`), and the macOS Capacity Dock (`mac/Sources/CodeBurnMenubar/Views/`).

For details, see [macOS Menubar Application](#5.2).

Sources: `mac/Sources/CodeBurnMenubar/CodeBurnApp.swift`, `mac/Sources/CodeBurnMenubar/AppStore.swift`, `mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift`

---

## 5.3 Windows Tray Application (Tauri)

The Windows desktop experience is powered by Tauri (`windows/`), utilizing a Rust backend (`windows/src-tauri/src/lib.rs`) and a React frontend (`windows/src/Dock.tsx`). It features a system tray integration, badge notifications, single-instance management (`SecondLaunch`), and the Windows-native Capacity Dock (`windows/src-tauri/src/dock.rs`).

For details, see [Windows Tray Application (Tauri)](#5.3).

Sources: `windows/src-tauri/src/lib.rs`, `windows/src-tauri/src/dock.rs`, `windows/src/Dock.tsx`

---

## 5.4 GNOME Shell Extension

For Linux GNOME environments, the extension (`gnome/`) provides a panel indicator (`CodeBurnIndicator`), a popup panel for quick usage inspection, a GSettings configuration schema, and a subprocess data client bridging directly to the local CodeBurn CLI.

For details, see [GNOME Shell Extension](#5.4).

Sources: `gnome/extension.js`, `gnome/prefs.js`, `gnome/install.sh`

---

