# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Llama/Info.plist](Llama/Info.plist)
- [Llama/LlamaApp.swift](Llama/LlamaApp.swift)
- [contributing.md](contributing.md)

</details>



Llama is a native macOS menu bar application designed to provide a 100% local, zero-configuration interface for running Large Language Models (LLMs) via `llama.cpp`. It serves as a bridge between the raw `llama-server` binary and the macOS desktop environment, offering automated model management, hardware-optimized configurations, and a standard OpenAI-compatible API at `http://localhost:8080/v1` [Llama/LlamaApp.swift:7-25]().

### Core Philosophy
The codebase follows strict engineering principles outlined in `contributing.md`: keeping implementations simple, avoiding over-engineering, and refusing to abstract prematurely until patterns are proven stable [contributing.md:19-23](). The app maintains a small memory and binary footprint, leveraging standard storage patterns by utilizing the Hugging Face cache directory to ensure interoperability with other `llama.cpp` tools.

---

### System Architecture

The application is structured around a central `AppDelegate` that coordinates independent controllers and managers during the boot sequence [Llama/LlamaApp.swift:27-176](). Communication across subsystems relies on notification-driven patterns and centralized managers.

**System Logic Flow**
```mermaid
graph TD
    User[""User / API Client""] -- "HTTP Request / UI Click" --> App[""LlamaApp""]
    
    subgraph "Application Layer"
        App -- "Event Bus" --> MC[""MenuController""]
        App -- "Lifecycle" --> AD[""AppDelegate""]
        AD -- "Initialize" --> MM[""ModelManager""]
    end

    subgraph "Process Layer"
        MM -- "Spawns / Manages" --> LS[""LlamaServer""]
        LS -- "Executes" --> CP[""llama-server Child Process""]
    end

    subgraph "Storage Layer"
        CP -- "Loads .gguf" --> HFC[""Hugging Face Cache""]
        MM -- "Scans" --> HFC
    end
    
    Sources[""Sources: [Llama/LlamaApp.swift:27-176]()""]
```

---

### Key Concepts

#### 1. Application Lifecycle & UI
Llama operates as a menu bar accessory app (`NSApplication.setActivationPolicy(.accessory)`), omitting a traditional Dock icon [Llama/LlamaApp.swift:115-116](). The entry point `LlamaApp` sets up `AppDelegate`, which handles migration tasks (`RenameMigration`), model override seeding (`UserModelOverrides`), Sentry error reporting, Sparkle updates, and network guards [Llama/LlamaApp.swift:66-158]().

For details, see [Application Lifecycle & Entry Point](#1.2).

#### 2. Model & Server Management
`ModelManager` acts as the central orchestrator for model discovery and Hugging Face interactions [Llama/LlamaApp.swift:147](). It pairs with `LlamaServer` and `LlamaInstallManager` to ensure binaries are staged and the server runs in Router Mode [Llama/LlamaApp.swift:163-164]().

#### 3. Deep Linking and Automation
Llama registers custom URL schemes via `Info.plist` and handles `llama://` events through `DeeplinkHandler` [Llama/LlamaApp.swift:33-64](), [Llama/Info.plist:9-20](). AppleScript support is also declared using `Llama.sdef` [Llama/Info.plist:5-8]().

**Entity Mapping: Intent to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        InstallIntent["""Install this model""]
        UpdateIntent["""Check for updates""]
        SettingsIntent["""Change port""]
    end

    subgraph "Code Entity Space"
        InstallIntent --> DH[""DeeplinkHandler.shared.handle(url:)""]
        UpdateIntent --> SPU[""SPUStandardUpdaterController""]
        SettingsIntent --> US[""UserSettings""]
    end

    DH --> MM[""ModelManager""]
    SPU --> AD[""AppDelegate""]
    
    Sources[""Sources: [Llama/LlamaApp.swift:50-64](), [Llama/LlamaApp.swift:150-152](), [Llama/Info.plist:5-20]()""]
```

---

### Navigation

The wiki is organized into the following child pages and core architectural sections:

*   **[Getting Started & Configuration](#1.1)**: Instructions for building the project in Xcode, app configurations, `Info.plist` settings, and developer defaults keys [Llama/Info.plist:1-30](), [contributing.md:1-23]().
*   **[Application Lifecycle & Entry Point](#1.2)**: Detailed breakdown of `LlamaApp`, `AppDelegate` boot sequence, activation policies, Sparkle, Sentry, and `RenameMigration` [Llama/LlamaApp.swift:7-178]().
*   **[AppleScript & Automation Commands](#1.3)**: Scripting definitions (`Llama.sdef`) and command implementations [Llama/Info.plist:5-8]().
*   **Core Architecture**: Subsystems covering process management (`LlamaServer`), Hugging Face cache integration, and engine binaries.
*   **Model Data Layer**: Data structures (`Model`), memory budgeting tiers, and the catalog system.
*   **User Interface**: Menu bar controllers, SwiftUI row views, settings windows, and the request builder playground.
*   **Common Utilities**: Formatting helpers, system memory utilities, and event bus mechanisms.

**Sources:**
- [Llama/LlamaApp.swift:7-179]()
- [Llama/Info.plist:1-30]()
- [contributing.md:1-23]()

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Llama.xcodeproj/project.pbxproj](Llama.xcodeproj/project.pbxproj)
- [Llama.xcodeproj/project.xcworkspace/contents.xcworkspacedata](Llama.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [Llama/Info.plist](Llama/Info.plist)
- [Llama/System/LaunchAtLogin.swift](Llama/System/LaunchAtLogin.swift)
- [contributing.md](contributing.md)

</details>



This page provides technical details on building, running, and configuring the Llama macOS application. It covers the project structure, persistence mechanisms via macOS defaults, Info.plist configurations, the lifecycle of system-level integrations like launch-at-login, and the contributing guidelines.

## Project Structure & Building

The project is a native macOS application built using Swift and SwiftUI, targeting macOS 14.0 and later. It leverages `PBXFileSystemSynchronizedRootGroup` in the Xcode project to maintain a direct mapping between the disk folder structure and the Xcode project hierarchy [Llama.xcodeproj/project.pbxproj:29-37]().

### Key Dependencies
The project uses Swift Package Manager (SPM) for its core dependencies:
*   **Sparkle**: Manages the auto-update mechanism [Llama.xcodeproj/project.pbxproj:120-120]().
*   **Sentry**: Used for crash reporting and error tracking [Llama.xcodeproj/project.pbxproj:121-121]().

### Build Requirements
*   **Xcode**: Version 16.0+ is recommended [Llama.xcodeproj/project.pbxproj:102-103]().
*   **Architectures**: The app builds for Apple Silicon and Intel, though performance is optimized for Apple Silicon via `llama.cpp`.

**Sources:** [Llama.xcodeproj/project.pbxproj:1-131]()

## Info.plist Configuration

The application's `Info.plist` configures critical runtime attributes, including AppleScript integration, custom URL schemes for deep linking, and Sparkle update feeds [Llama/Info.plist:1-30]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `NSAppleScriptEnabled` | Boolean (`true`) | Enables AppleScript scripting support [Llama/Info.plist:5-6](). |
| `OSAScriptingDefinition` | String (`Llama.sdef`) | Points to the Scripting Definition file for automation [Llama/Info.plist:7-8](). |
| `CFBundleURLTypes` | Array | Defines custom URL schemes (`$(URL_SCHEME)` and `$(URL_SCHEME_ALT)`) under `app.llama.install` for handling installation links [Llama/Info.plist:9-20](). |
| `SUFeedURL` | String | Sparkle appcast feed URL pointing to Hugging Face (`https://huggingface.co/llama-macos/appcast.xml`) [Llama/Info.plist:21-22](). |
| `SUPublicEDKey` | String | Ed25519 public key used by Sparkle for signature verification of app updates [Llama/Info.plist:23-24](). |
| `SUEnableAutomaticChecks` | Boolean (`true`) | Enables automatic background checks for updates [Llama/Info.plist:25-26](). |
| `SUScheduledCheckInterval` | Integer (`7200`) | Interval in seconds (2 hours) between scheduled update checks [Llama/Info.plist:27-29](). |

**Sources:** [Llama/Info.plist:1-30]()

## Configuration via macOS Defaults

The application uses `UserDefaults` for persistence. While most settings are available in the UI, several advanced or experimental configurations can be tuned via preferences or command-line `defaults` keys.

### Launch-at-Login Implementation

The application implements launch-at-login using the modern `ServiceManagement` framework (`SMAppService`) [Llama/System/LaunchAtLogin.swift:2-6]().

### Initialization Logic
The app attempts to enable launch-at-login by default on the very first run to ensure the menu bar utility is always available [Llama/System/LaunchAtLogin.swift:9-14]().
1.  **Check Flag**: It checks `UserSettings.hasSetDefaultLaunchAtLogin` [Llama/System/LaunchAtLogin.swift:20-20]().
2.  **Register**: If false, it calls `SMAppService.mainApp.register()` [Llama/System/LaunchAtLogin.swift:29-29]().
3.  **Persist**: It sets `hasSetDefaultLaunchAtLogin = true` immediately, even if registration fails, to prevent repeated OS prompts or "login item added" notifications on every launch [Llama/System/LaunchAtLogin.swift:21-21]().

**Launch-at-Login Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""First Launch Check""]
    end

    subgraph "Code Entity Space (LaunchAtLogin.swift)"
        A --> B["LaunchAtLogin.enableOnFirstLaunch()"]
        B -- "Checks" --> C["UserSettings.hasSetDefaultLaunchAtLogin"]
        C -- "False" --> D["SMAppService.mainApp.register()"]
        D -- "Mutates" --> E["UserSettings.hasSetDefaultLaunchAtLogin = true"]
    end
```

**Sources:** [Llama/System/LaunchAtLogin.swift:1-38]()

## Contributing Guide

The project maintains strict engineering principles to keep the codebase clean, fast, and minimal [contributing.md:19-23]().

### Engineering Principles
*   **Keep it simple** — every addition must justify its weight [contributing.md:21-21]().
*   **Don't over-engineer** — solve the problem at hand, not hypothetical future ones [contributing.md:22-22]().
*   **Don't abstract prematurely** — don't abstract until patterns are proven stable [contributing.md:23-23]().

### Contribution Process
*   **Issues**: Use GitHub Issues for bug reports [contributing.md:1-3]().
*   **Discussions**: Use GitHub Discussions for feature requests and ideas [contributing.md:5-7]().
*   **Pull Requests**: Don't create PRs unless explicitly requested. Open an issue first, with the exception of simple bug fixes (one file, obvious correctness, no architectural decisions) [contributing.md:13-17]().

**Contribution Workflow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A[""Bug Report""]
        B[""Feature Idea""]
        C[""Code Contribution""]
    end

    subgraph "GitHub Entities"
        A --> A1["GitHub Issues"]
        B --> B1["GitHub Discussions"]
        C --> C1["Issue Tracker"]
        
        B1 -- "Selected for Dev" --> A1
        A1 -- "Approved" --> D["Pull Request"]
    end
```

**Sources:** [contributing.md:1-23]()

---

# Page: Application Lifecycle & Entry Point

# Application Lifecycle & Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Notifications.swift](Llama/Common/Notifications.swift)
- [Llama/GlobalInput/ShowGlobalInputCommand.swift](Llama/GlobalInput/ShowGlobalInputCommand.swift)
- [Llama/LlamaApp.swift](Llama/LlamaApp.swift)
- [Llama/System/RenameMigration.swift](Llama/System/RenameMigration.swift)

</details>



This page details the startup sequence and lifecycle management of the Llama for macOS application. It covers the transition from the `@main` entry point [Llama/LlamaApp.swift:7-8]() to a fully initialized background service, including legacy data migration (`RenameMigration`), error reporting setup (`SentrySDK`), auto-updates (`Sparkle`), and the notification-driven architecture that coordinates its subsystems.

---

## Entry Point: `LlamaApp` and `AppDelegate`

The application entry point is defined in `LlamaApp.swift` [Llama/LlamaApp.swift:7](). The app is structured as a **menu bar-only accessory**, meaning it does not have a standard window-based lifecycle and does not appear in the macOS Dock by default [Llama/LlamaApp.swift:11-12]().

### `LlamaApp` (`@main`)
The `LlamaApp` struct uses the `@main` attribute to designate the program entry point [Llama/LlamaApp.swift:7-8](). It instantiates `AppDelegate` using the `@NSApplicationDelegateAdaptor` property wrapper [Llama/LlamaApp.swift:9](). The app `body` defines an empty `Settings` scene with a command group replacement for `.appSettings`, hooking up the system-wide settings menu item and keyboard shortcut (`⌘,`) to `SettingsWindowController.shared.showSettings()` [Llama/LlamaApp.swift:13-24]().

### The Boot Sequence
The `AppDelegate` class manages the transition from process launch to a ready state across two main lifecycle delegates:

1.  **`applicationWillFinishLaunching`**: Registers an `NSAppleEventManager` event handler for `kInternetEventClass` / `kAEGetURL` to capture `llama://` deeplinks. This is required because cold-launch URL events arrive before full application setup completes; events are buffered into `pendingURLs` until bootstrapping finishes [Llama/LlamaApp.swift:33-48]().
2.  **`applicationDidFinishLaunching`**: Executes the core boot tasks in a strict chronological order [Llama/LlamaApp.swift:66-176]():
    *   **`RenameMigration.runIfNeeded()`**: Carries pre-rename (`LlamaBarn`) settings and staging directories into the new identity [Llama/LlamaApp.swift:70]().
    *   **`UserModelOverrides.seedTemplateIfNeeded()`**: Drops a commented template at `~/.config/llama/models.user.ini` [Llama/LlamaApp.swift:75]().
    *   **`NSView.swizzleDebugBehavior()`**: Enables visual debugging if `LB_DEBUG_UI` is active [Llama/LlamaApp.swift:78]().
    *   **`SentrySDK.start`**: Initializes error reporting for release builds [Llama/LlamaApp.swift:80-111]().
    *   **Activation Policy**: Sets `NSApp.setActivationPolicy(.accessory)` to remove the app from the Dock [Llama/LlamaApp.swift:115-116]().
    *   **Launch-at-Login**: Opts into launch-at-login on first launch via `LaunchAtLogin.enableOnFirstLaunch()` [Llama/LlamaApp.swift:118-120]().
    *   **Sparkle Updater**: Configures `SPUStandardUpdaterController` with custom user-agent stringing matching `AppInfo.userAgent` [Llama/LlamaApp.swift:122-141]().
    *   **Model Cache Scan**: Synchronously scans the model cache via `ModelManager.shared.scanNow()` before the server reads `models.ini` [Llama/LlamaApp.swift:143-147]().
    *   **Menu & Network Security**: Instantiates `MenuController` and starts `NetworkExposureGuard` [Llama/LlamaApp.swift:149-157]().
    *   **Global Input & Server**: Starts `GlobalInputController` and calls `LlamaInstallManager.shared.startServerWhenReady()` [Llama/LlamaApp.swift:159-164]().
    *   **Deeplink Drain**: Flushes `pendingURLs` through `DeeplinkHandler.shared.handle(url:)` [Llama/LlamaApp.swift:166-173]().

### Boot Sequence Diagram
The following diagram illustrates the flow from process start to the ready state, identifying the key classes and methods involved.

"App Startup Flow"
```mermaid
sequenceDiagram
    participant OS as "NSApplication"
    participant App as "LlamaApp (@main)"
    participant Delegate as "AppDelegate"
    participant Migrator as "RenameMigration"
    participant MM as "ModelManager"
    participant Server as "LlamaInstallManager"

    OS->>App: "Launch Process"
    App->>Delegate: "applicationWillFinishLaunching"
    Delegate->>OS: "setEventHandler(handleGetURLEvent)"
    OS->>Delegate: "applicationDidFinishLaunching"
    Delegate->>Migrator: "runIfNeeded()"
    Note over Migrator: "Migrates UserDefaults & .partial dirs"
    Delegate->>OS: "setActivationPolicy(.accessory)"
    Delegate->>MM: "scanNow()"
    Delegate->>Server: "startServerWhenReady()"
    Delegate->>Delegate: "Drain pendingURLs -> DeeplinkHandler"
```
Sources: [Llama/LlamaApp.swift:7-176](), [Llama/System/RenameMigration.swift:26-46]()

---

## Rename Migration (`RenameMigration`)

Llama for macOS underwent a rebranding from its original identity (`LlamaBarn`). Because macOS namespaces `UserDefaults` and local storage containers by bundle identifier (`app.llamabarn.LlamaBarn[.dev]` vs `app.llama.Llama[.dev]`), `RenameMigration` runs at startup to prevent data loss [Llama/System/RenameMigration.swift:4-16]().

*   **`UserDefaults` Migration**: Iterates over all persistent keys in the old domain and copies them into the new domain if they do not already exist, preserving Sparkle state, window frames, and token settings [Llama/System/RenameMigration.swift:63-73]().
*   **Disk Staging Migration**: Moves the `.llamabarn-partial` staging directory to `.llama-partial` inside the Hugging Face cache directory to ensure paused or in-flight downloads survive the update [Llama/System/RenameMigration.swift:84-99]().

Sources: [Llama/System/RenameMigration.swift:1-100]()

---

## Error Reporting & Sentry Integration

In release builds, Sentry is initialized with tailored options to filter out non-actionable background noise and duplicate network traces [Llama/LlamaApp.swift:81-111]().

| Configuration Property | Implementation Detail |
| :--- | :--- |
| **Release Gate** | Sentry only activates when `#if !DEBUG` is satisfied [Llama/LlamaApp.swift:81](). |
| **Release & Environment** | Sets `releaseName` to `AppInfo.shortVersion` and environment to `"production"` or `"internal"` [Llama/LlamaApp.swift:86-87](). |
| **HTTP Auto-Capture Disabled** | `enableCaptureFailedRequests` is set to `false` because `ModelManager` manually reports Hugging Face failures with rich context (`modelId`, `url`), avoiding range-request retry noise [Llama/LlamaApp.swift:89-94](). |
| **Error Filtering (`beforeSend`)** | Drops common network cancellation errors (`NSURLErrorCancelled`, `NSURLErrorNotConnectedToInternet`, `NSURLErrorNetworkConnectionLost`) to preserve error reporting quotas [Llama/LlamaApp.swift:96-109](). |

Sources: [Llama/LlamaApp.swift:80-111]()

---

## Notification-Driven Architecture

The application relies heavily on `NotificationCenter` to decouple UI components from backend subsystems. 

### Key Notifications (`Notification.Name`)
*   `LBServerStateDidChange`: Posted when the `llama-server` process state changes [Llama/Common/Notifications.swift:4]().
*   `LBModelDownloadsDidChange` / `LBModelDownloadDidFail` / `LBModelDownloadDidComplete`: Track download lifecycle, weights verification, and cache promotion [Llama/Common/Notifications.swift:5-11]().
*   `LBModelStatusDidChange`: Notifies status alterations for installed models [Llama/Common/Notifications.swift:12]().
*   `LBShowMenuHint`: Carries a `message` in `userInfo` to surface speech-bubble hints on the status bar icon [Llama/Common/Notifications.swift:13-16]().
*   `LBCLIInstallStateDidChange`: Surfaces binary installation or CLI setup banners [Llama/Common/Notifications.swift:17-19]().
*   `LBGlobalInputShortcutDidChange`: Triggers hotkey re-registration without restarting [Llama/Common/Notifications.swift:20-22]().
*   `LBOpenMenu`: Programmatically pops open the status bar menu [Llama/Common/Notifications.swift:23-25]().

### Notification-Driven Architecture Diagram
The following diagram maps out how system events and controllers communicate via the notification bus.

"Notification Bus and Component Routing"
```mermaid
graph TD
    subgraph "Core Subsystems"
        MM["ModelManager"]
        LS["LlamaServer"]
    end

    subgraph "Event Bus"
        NC["NotificationCenter"]
    end

    subgraph "UI & Controllers"
        MC["MenuController"]
        GIC["GlobalInputController"]
        SIG["ShowGlobalInputCommand"]
    end

    MM -- "LBModelDownloadsDidChange" --> NC
    LS -- "LBServerStateDidChange" --> NC
    NC --> MC
    SIG -- "GlobalInputController.shared.show()" --> GIC
    NC -- "LBOpenMenu" --> MC
```
Sources: [Llama/Common/Notifications.swift:1-26](), [Llama/LlamaApp.swift:149-162](), [Llama/GlobalInput/ShowGlobalInputCommand.swift:11-18]()

---

## Global Input & AppleScript Integration

External automation tools can drive the application via AppleScript commands defined in `Llama.sdef`.

*   **`ShowGlobalInputCommand`**: Inherits from `NSScriptCommand` and handles the `"show global input"` command by dispatching `GlobalInputController.shared.show()` on the main queue [Llama/GlobalInput/ShowGlobalInputCommand.swift:11-18](). This enables users to invoke the quick-capture panel from launchers like Raycast, Keyboard Maestro, or Shortcuts without taking over global keyboard shortcuts [Llama/GlobalInput/ShowGlobalInputCommand.swift:4-8]().

Sources: [Llama/GlobalInput/ShowGlobalInputCommand.swift:1-18]()

---

# Page: AppleScript & Automation Commands

# AppleScript & Automation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Notifications.swift](Llama/Common/Notifications.swift)
- [Llama/GlobalInput/ShowGlobalInputCommand.swift](Llama/GlobalInput/ShowGlobalInputCommand.swift)
- [Llama/Llama.sdef](Llama/Llama.sdef)
- [Llama/Menu/ShowMenuCommand.swift](Llama/Menu/ShowMenuCommand.swift)
- [Llama/Settings/ShowSettingsCommand.swift](Llama/Settings/ShowSettingsCommand.swift)

</details>



This page documents the AppleScript automation interface of Llama for macOS. The application exposes an AppleScript dictionary (`Llama.sdef`) and custom `NSScriptCommand` handlers that allow external automation tools (such as Raycast, Keyboard Maestro, Apple Shortcuts, and standard `osascript` scripts) to drive core user interface flows like opening settings panes, triggering the menu bar menu, or displaying the global input capture panel.

Sources: `[Llama/Llama.sdef:1-18]()`, `[Llama/Settings/ShowSettingsCommand.swift:1-31]()`

---

## Scripting Definition (`Llama.sdef`)

The scripting definition file `Llama/Llama.sdef` declares the application's automation dictionary under the suite name `Llama Suite` with suite code `LBrn` [Llama/Llama.sdef:3-4](). 

It defines three primary commands:
1. `show settings`: Opens the settings window, optionally navigating to a specific tab [Llama/Llama.sdef:5-10]().
2. `show menu`: Programmatically opens the status bar menu [Llama/Llama.sdef:11-13]().
3. `show global input`: Opens the global input capture panel [Llama/Llama.sdef:14-16]().

### Scripting Dictionary Summary

| Command Name | AppleEvent Code (`code`) | Cocoa Class Binding | Parameters & Types | Description |
| :--- | :--- | :--- | :--- | :--- |
| `show settings` | `LBrnSett` | `Llama.ShowSettingsCommand` | `tab` (`text`, optional, code `LBtb`) | Open settings window, optionally selecting a sidebar tab [Llama/Llama.sdef:5-10]() |
| `show menu` | `LBrnShMn` | `Llama.ShowMenuCommand` | None | Open the menu bar status item menu [Llama/Llama.sdef:11-13]() |
| `show global input` | `LBrnGinp` | `Llama.ShowGlobalInputCommand` | None | Open the global input capture panel (`CapturePanel`) [Llama/Llama.sdef:14-16]() |

Sources: `[Llama/Llama.sdef:1-18]()`

---

## Natural Language to Code Entity Mapping

The following diagram bridges the natural language scripting space (AppleScript / user commands) to the underlying Objective-C/Swift automation bridging layer and concrete code entities.

```mermaid
graph TD
  NL1[""tell application "Llama" to show settings tab "Network"""] --> SDEF1[""Llama.sdef (command: show settings)""]
  NL2[""tell application "Llama" to show menu""] --> SDEF2[""Llama.sdef (command: show menu)""]
  NL3[""tell application "Llama" to show global input""] --> SDEF3[""Llama.sdef (command: show global input)""]

  SDEF1 --> SC1[""ShowSettingsCommand.swift (Llama.ShowSettingsCommand)""]
  SDEF2 --> SC2[""ShowMenuCommand.swift (Llama.ShowMenuCommand)""]
  SDEF3 --> SC3[""ShowGlobalInputCommand.swift (Llama.ShowGlobalInputCommand)""]

  SC1 --> TC1[""SettingsWindowController.shared.showSettings(tab:)""]
  SC2 --> TC2[""NotificationCenter.default.post(name: .LBOpenMenu)""]
  SC3 --> TC3[""GlobalInputController.shared.show()""]

  TC1 --> UI1[""SettingsWindow""]
  TC2 --> UI2[""MenuController.openMenu()""]
  TC3 --> UI3[""CapturePanel""]
```

Sources: `[Llama/Llama.sdef:1-18]()`, `[Llama/Settings/ShowSettingsCommand.swift:1-31]()`, `[Llama/Menu/ShowMenuCommand.swift:1-26]`, `[Llama/GlobalInput/ShowGlobalInputCommand.swift:1-18]()`

---

## Command Implementation Architecture

All scripting commands inherit from Cocoa's `NSScriptCommand` [Llama/Settings/ShowSettingsCommand.swift:10](), `[Llama/Menu/ShowMenuCommand.swift:15]()`, `[Llama/GlobalInput/ShowGlobalInputCommand.swift:11]()`. When an AppleScript event arrives, the scripting runtime instantiates the designated handler class and invokes `performDefaultImplementation()`.

Because AppleScript events may execute off the main thread or within specialized event-handling contexts, command implementations extract evaluated arguments *before* switching execution contexts, then dispatch UI mutations onto the main queue via `DispatchQueue.main.async` [Llama/Settings/ShowSettingsCommand.swift:11-29]()`.

Sources: `[Llama/Settings/ShowSettingsCommand.swift:1-31]`, `[Llama/Menu/ShowMenuCommand.swift:1-25]()`, `[Llama/GlobalInput/ShowGlobalInputCommand.swift:1-18]()`

---

## Command Details

### ShowSettingsCommand

`ShowSettingsCommand` handles the `show settings` command [Llama/Settings/ShowSettingsCommand.swift:10](). It inspects the optional `tab` parameter string, maps it to a `SettingsTab` enum value via `SettingsTab.init(sidebarName:)`, and passes it to `SettingsWindowController` [Llama/Settings/ShowSettingsCommand.swift:14-28]().

```mermaid
graph TD
  Start[""performDefaultImplementation()""] --> ReadArgs[""evaluatedArguments["tab"] as? String""]
  ReadArgs --> CheckNil{"tab argument present?"}
  CheckNil -- Yes --> MapTab[""SettingsTab.init(sidebarName: name)""]
  CheckNil -- No --> DispatchMain[""DispatchQueue.main.async""]
  MapTab --> CheckValid{"Mapping successful?"}
  CheckValid -- No --> SetError[""scriptErrorNumber = errAEEventFailed""]
  CheckValid -- Yes --> DispatchMain
  SetError --> ReturnNil[""return nil""]
  DispatchMain --> ShowWin[""SettingsWindowController.shared.showSettings(tab: tab)""]
  ShowWin --> ReturnNil
```

If an unrecognized tab name is passed, the command rejects the request by assigning `errAEEventFailed` to `scriptErrorNumber` and setting an explicit `scriptErrorString`, preventing silent failures [Llama/Settings/ShowSettingsCommand.swift:18-24]().

Sources: `[Llama/Settings/ShowSettingsCommand.swift:1-31]()`

### ShowMenuCommand

`ShowMenuCommand` handles the `show menu` command [Llama/Menu/ShowMenuCommand.swift:15](). 

* **Deterministic UI Opening**: Clicking status items via external automation (such as `System Events`) toggles menu state unpredictably. `ShowMenuCommand` posts the `.LBOpenMenu` notification on the main thread, which invokes `MenuController.openMenu()` safely [Llama/Menu/ShowMenuCommand.swift:17-23](), `[Llama/Common/Notifications.swift:25]()`.
* **Execution Loop Constraint**: There is no companion `hide menu` command. When a status bar menu is open, Cocoa runs a modal event loop that does not process incoming Apple events. Consequently, any command sent while the menu is open will block until the user closes the menu (via `Escape` or clicking outside) or the sending process times out [Llama/Menu/ShowMenuCommand.swift:11-14]().

Sources: `[Llama/Menu/ShowMenuCommand.swift:1-25]()`, `[Llama/Common/Notifications.swift:1-26]()`

### ShowGlobalInputCommand

`ShowGlobalInputCommand` handles the `show global input` command [Llama/GlobalInput/ShowGlobalInputCommand.swift:3-11](). 

It takes no parameters and immediately dispatches a request to `GlobalInputController.shared.show()` on the main queue [Llama/GlobalInput/ShowGlobalInputCommand.swift:10-17](). This allows external application launchers (such as Raycast or Keyboard Maestro) to trigger the capture panel directly without competing with the built-in global `⌥Space` hotkey [Llama/GlobalInput/ShowGlobalInputCommand.swift:6-8]().

Sources: `[Llama/GlobalInput/ShowGlobalInputCommand.swift:1-18]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Notifications.swift](Llama/Common/Notifications.swift)
- [Llama/Downloads/ModelManager.swift](Llama/Downloads/ModelManager.swift)
- [Llama/GlobalInput/ShowGlobalInputCommand.swift](Llama/GlobalInput/ShowGlobalInputCommand.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)

</details>



The Llama for macOS architecture is designed to bridge the gap between a high-performance C++ inference engine (`llama.cpp`) and a native macOS user experience. It operates as a coordinated system of long-running background processes, asynchronous download pipelines, and a notification-driven UI layer.

### System Overview

The application is structured around four primary pillars that manage the lifecycle of the local AI environment:

1.  **Process Management**: Supervising the `llama-server` binary (`LlamaServer`) [Llama/Server/LlamaServer.swift:30-32]().
2.  **Model Lifecycle**: Orchestrating downloads and disk management (`ModelManager`) [Llama/Downloads/ModelManager.swift:19-21]().
3.  **Storage & Metadata**: Handling the Hugging Face (HF) cache structure and GGUF parsing.
4.  **Binary Management**: Ensuring the correct engine binaries are installed and compatible.

The interaction between these components is primarily decoupled through a central **Notification Event Bus** (`NotificationCenter`) [Llama/Common/Notifications.swift:3-26](), allowing the UI to remain responsive while heavy operations occur in the background.

### Component Interaction Diagram

This diagram illustrates how code entities interact to move a model from a remote repository to a running local inference server.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User clicks 'Download'"]
        Status["'Server Running'"]
    end

    subgraph "Code Entity Space"
        MM["ModelManager"]
        LS["LlamaServer"]
        HFC["HFCache"]
        API["LlamaServerAPI"]
        NS["NotificationCenter"]
        
        User --> MM
        MM -- "1. Initiates Download" --> HFC
        HFC -- "2. Scans/Promotes Blobs" --> MM
        MM -- "3. Updates models.ini" --> LS
        LS -- "4. Spawns llama-server" --> Process["llama-server (Child Process)"]
        LS -- "5. Health Checks" --> API
        API -- "GET /models" --> Process
        Process -- "Status Update" --> API
        API -- "Update State" --> LS
        LS -- "Post .LBServerStateDidChange" --> NS
        NS -- "Trigger UI Refresh" --> Menu["MenuController"]
    end
```
**Sources:**
- `Llama/Server/LlamaServer.swift:30-32` (`LlamaServer` definition)
- `Llama/Downloads/ModelManager.swift:19-21` (`ModelManager` definition)
- `Llama/Common/Notifications.swift:3-26` (Notification definitions)

---

### Event & Notification Flow Diagram

This second bridge diagram associates system-level state updates with the concrete notification and controller entities that propagate them across the app.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLUser["State or configuration change occurs"]
    end

    subgraph "Code Entity Space"
        MM["ModelManager"]
        LS["LlamaServer"]
        NC["NotificationCenter"]
        MC["MenuController"]
        
        MM -- "Posts .LBModelDownloadsDidChange" --> NC
        LS -- "Posts .LBServerStateDidChange" --> NC
        NC -- "Delivers notification" --> MC
        MC -- "Triggers UI refresh" --> UI["Status Bar Menu"]
    end
```
**Sources:**
- `Llama/Common/Notifications.swift:3-26` (Notification Center extensions and event names)

---

### Major Subsystems

#### LlamaServer: Process Management
The `LlamaServer` class acts as a supervisor for the `llama-server` child process [Llama/Server/LlamaServer.swift:30-32](). It manages the server's lifecycle, ensuring it runs in "router mode" to support dynamic model loading and unloading without restarting the process [Llama/Server/LlamaServer.swift:24-28](). It handles port allocation, health monitoring via `LlamaServerAPI`, and standard output/error redirection for logging.

For details, see [LlamaServer: Process Management](#2.1).

#### Model Manager & Download Pipeline
`ModelManager` is the central orchestrator for all model-related actions [Llama/Downloads/ModelManager.swift:19-21](). It tracks `activeDownloads`, `pausedDownloads`, and `downloadedModels` [Llama/Downloads/ModelManager.swift:22-60](). It utilizes a `NWPathMonitor` to provide network resiliency, automatically pausing and resuming downloads based on connectivity [Llama/Downloads/ModelManager.swift:78-116]().

For details, see [Model Manager & Download Pipeline](#2.2).

#### Hugging Face Cache & GGUF Integration
The system leverages a standard Hugging Face Hub cache layout to store models. The `HFCache` utility scans this directory for valid GGUF files and associated "sidecar" files like multimodal projectors (`mmproj`). It is responsible for the atomic promotion of downloaded blobs into the final snapshot directory structure.

For details, see [Hugging Face Cache & GGUF Integration](#2.3).

#### Engine Binary Management
The application manages the `llama-server` binaries independently of the app bundle to allow for updates and architecture-specific optimizations. This subsystem handles version checking against a `floorVersion` and manages the installation of required CLI tools.

For details, see [Engine Binary Management](#2.4).

---

### Notification Event Bus
Communication between the background managers and the UI is handled via `NotificationCenter` extensions [Llama/Common/Notifications.swift:3-26](). This ensures that the `MenuController` or settings views can react to state changes without tight coupling.

| Notification Name | Triggering Event |
| :--- | :--- |
| `.LBServerStateDidChange` | Server starts, stops, or encounters a launch error [Llama/Common/Notifications.swift:4](). |
| `.LBModelDownloadsDidChange` | Progress updates for active model downloads [Llama/Common/Notifications.swift:5](). |
| `.LBModelDownloadedListDidChange` | Installed model set changes on disk [Llama/Common/Notifications.swift:6](). |
| `.LBUserSettingsDidChange` | User modifies port, network bind, or other preferences [Llama/Common/Notifications.swift:7](). |
| `.LBModelDownloadDidFail` | Download encounters an unrecoverable failure [Llama/Common/Notifications.swift:8](). |
| `.LBModelDownloadDidComplete` | Weights are verified and promoted to the HF cache [Llama/Common/Notifications.swift:11](). |
| `.LBModelStatusDidChange` | Model status changes (e.g. loading/unloading) [Llama/Common/Notifications.swift:12](). |

**Sources:**
- `Llama/Common/Notifications.swift:3-26` (Full list of architectural notifications)
- `Llama/Server/LlamaServer.swift:30-32` (`LlamaServer` implementation)
- `Llama/Downloads/ModelManager.swift:19-21` (`ModelManager` implementation)

---

# Page: LlamaServer: Process Management

# LlamaServer: Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/LoadFailureView.swift](Llama/Menu/LoadFailureView.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)
- [Llama/Server/LlamaServerAPI.swift](Llama/Server/LlamaServerAPI.swift)

</details>



The `LlamaServer` class is the central orchestrator for the `llama-server` process lifecycle. Unlike standard CLI wrappers that restart the process for every configuration change, `LlamaServer` maintains a persistent process in **router mode**. This allows the application to host a stable WebUI and API endpoint while dynamically loading and unloading models in-place `[Llama/Server/LlamaServer.swift:22-28]`.

## Scoping & Child Pages

This is a parent page providing a high-level overview of process management, API communication, and port reclamation. For specific deep dives into subsystem components, refer to the following child pages:
- **Networking & Exposure Modes**: For details on bind address resolution, `TailscaleInterface`, `LocalNetwork`, `NetworkExposureGuard`, network security implications, and QR code sharing, see [Networking & Exposure Modes](#2.1.1).
- **`models.ini`, User Overrides & Aliases**: For details on generated configuration files (`models.ini` vs `models.user.ini`), `UserModelOverrides` (suspend/resume logic on preset rejection), and `ModelAliases`, see [models.ini, User Overrides & Aliases](#2.1.2).

---

### 1. Process Lifecycle & Router Mode

The server runs continuously. It is initialized at application launch via `ensureCLIThenStartServer` in `LlamaApp` and remains active even when no model is loaded `[Llama/Server/LlamaServer.swift:22-28]`. 

Key characteristics of the server process include:
- **Router Mode**: The server runs with model routing enabled, allowing dynamic model loading and unloading via API calls without restarting the underlying binary `[Llama/Server/LlamaServer.swift:22-28]`.
- **Singleton Architecture**: Access is centralized through `LlamaServer.shared` `[Llama/Server/LlamaServer.swift:29-32]`.
- **Port Management**: Defaults to port `9931`, or respects the user's custom port override `[Llama/Server/LlamaServer.swift:34-41]`.

Title: Server Lifecycle and API Interaction
```mermaid
sequenceDiagram
    participant App as "LlamaApp"
    participant Server as "LlamaServer"
    participant API as "LlamaServerAPI"
    participant Process as "Process"

    App->>Server: "ensureCLIThenStartServer()"
    Server->>Server: "isPortAvailable()"
    Server->>Process: "launch(LaunchSpec)"
    loop Health Polling
        Server->>API: "fetchModelStatuses()"
        API-->>Server: "ModelLoadState"
    end
```
Sources: `[Llama/Server/LlamaServer.swift:22-42]`, `[Llama/Server/LlamaServerAPI.swift:45-62]()`

---

### 2. Networking & Launch Configuration

`LlamaServer` constructs a `LaunchSpec` containing command-line arguments and environment variables for the binary. It resolves bind addresses dynamically, falling back to loopback (`127.0.0.1`) if a configured network interface (such as a VPN or Tailscale interface) is unavailable at launch time `[Llama/Server/LlamaServer.swift:78-86]`. Similarly, custom WebUI directories are validated for an `index.html` file before being passed to the engine `[Llama/Server/LlamaServer.swift:97-111]`.

For full details on network bind address resolution, `TailscaleInterface`, `LocalNetwork`, and network exposure settings, see [Networking & Exposure Modes](#2.1.1).

Sources: `[Llama/Server/LlamaServer.swift:78-111]()`

---

### 3. Port Reclamation & Process Safety

To prevent "Port in use" errors during rapid restarts or abnormal app terminations, `LlamaServer` implements preemptive port checking:
- **Port Probing**: `isPortAvailable(_:)` binds a temporary socket to check if the target port is free without utilizing `SO_REUSEADDR`, ensuring conflicts are detected prior to process launch `[Llama/Server/LlamaServer.swift:47-64]`.
- **Effective Binding**: `effectiveBindAddress` checks if configured non-loopback IPs are present on local interfaces, preventing binding failures when network topologies change `[Llama/Server/LlamaServer.swift:78-86]`.

Sources: `[Llama/Server/LlamaServer.swift:47-86]()`

---

### 4. Model Load/Unload & `LlamaServerAPI`

Communication with the running `llama-server` process is handled by `LlamaServerAPI`, which issues HTTP requests to endpoints like `models/load`, `models/unload`, and `models` `[Llama/Server/LlamaServerAPI.swift:20-62]`.

- **`loadModel(id:)`**: Posts a JSON payload containing the model identifier to load a specific GGUF model in-place `[Llama/Server/LlamaServerAPI.swift:27-29]`.
- **`unloadModel(id:)`**: Posts to `models/unload` to free VRAM while keeping the server process active `[Llama/Server/LlamaServerAPI.swift:33-35]`.
- **`fetchModelStatuses()`**: Decodes `ModelsResponse` to track per-model states (`ModelLoadState`), recognizing `.loaded`, `.loading`, `.sleeping`, `.unloaded`, and `.failed` statuses `[Llama/Server/LlamaServerAPI.swift:48-62]`. When a model load fails, `LoadFailureView` surfaces guidance to the user based on engine version compatibility `[Llama/Menu/LoadFailureView.swift:15-60]`.

Title: Code Entity Mapping for Server and API Subsystems
```mermaid
graph TD
    subgraph ProcessManagement["Process Management Space"]
        LS["LlamaServer"]
        LS -->|reads| US["UserSettings"]
        LS -->|evaluates| Host["effectiveBindAddress"]
    end

    subgraph CommunicationSpace["API & Client Space"]
        API["LlamaServerAPI"]
        API -->|posts| Load["loadModel(id:)"]
        API -->|posts| Unload["unloadModel(id:)"]
        API -->|gets| Status["fetchModelStatuses()"]
    end

    LS -->|invokes| API
    Status -->|parses| State["ModelLoadState"]
```
Sources: `[Llama/Server/LlamaServer.swift:47-86]`, `[Llama/Server/LlamaServerAPI.swift:20-62]`, `[Llama/Menu/LoadFailureView.swift:15-60]()`

---

### 5. Configuration and Model Aliases

`LlamaServer` relies on configuration files to map model identifiers to disk paths. For details on how `models.ini` and `models.user.ini` are generated, how `UserModelOverrides` handles preset rejection recovery, and how model aliases are managed in the UI, see [models.ini, User Overrides & Aliases](#2.1.2).

Sources: `[Llama/Server/LlamaServer.swift:1-154]()`

---

# Page: Networking & Exposure Modes

# Networking & Exposure Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/QRCode.swift](Llama/Common/QRCode.swift)
- [Llama/Server/LocalNetwork.swift](Llama/Server/LocalNetwork.swift)
- [Llama/Server/NetworkExposureGuard.swift](Llama/Server/NetworkExposureGuard.swift)
- [Llama/Server/NetworkIdentity.swift](Llama/Server/NetworkIdentity.swift)
- [Llama/Server/TailscaleInterface.swift](Llama/Server/TailscaleInterface.swift)

</details>



## Purpose and Scope
This document covers the networking subsystem responsible for bind address resolution, network exposure guards, identity fingerprinting, and device-to-device sharing mechanics in the Llama for macOS application. Because the underlying process (`llama-server`) lacks an authentication layer [Llama/Server/TailscaleInterface.swift:1-11](), the application implements strict safety boundaries via interface classification, network identity verification, and automatic exposure withdrawal when the machine changes physical or virtual networks [Llama/Server/NetworkExposureGuard.swift:7-15]().

---

## 1. Network Discovery & Fact Extraction (`LocalNetwork`)
The `LocalNetwork` enum provides read-only inspection of the host Mac's networking state. It avoids hardcoded interface names (such as the legacy assumption of `en0`) by querying macOS dynamic store properties and active interface flags [Llama/Server/LocalNetwork.swift:4-28]().

*   `routerAddress()`: Queries `SCDynamicStore` for `State:/Network/Global/IPv4` to resolve the default gateway IPv4 address [Llama/Server/LocalNetwork.swift:9-20]().
*   `primaryInterfaceName()`: Extracts the primary interface carrying the default route from dynamic store properties [Llama/Server/LocalNetwork.swift:26-28]().
*   `ipv4Addresses()`: Iterates over system interfaces using `getifaddrs`, filtering for active (`IFF_UP`), non-loopback (`!IFF_LOOPBACK`) IPv4 (`AF_INET`) sockets and translating them via `getnameinfo` [Llama/Server/LocalNetwork.swift:49-93]().
*   `ipAddress()`: Resolves a preferred IPv4 address, prioritizing the interface bound to the default route and falling back to a sorted stable pick if no default route exists [Llama/Server/LocalNetwork.swift:37-45]().

```mermaid
graph TD
    A["LocalNetwork.ipAddress()"] --> B["LocalNetwork.ipv4Addresses()"]
    B --> C["getifaddrs()"]
    C --> D["Filter AF_INET & IFF_UP & !IFF_LOOPBACK"]
    D --> E["getnameinfo()"]
    A --> F["LocalNetwork.primaryInterfaceName()"]
    F --> G["SCDynamicStoreCopyValue State:/Network/Global/IPv4"]
    E & G --> H["Select Primary or Sorted Fallback IP"]

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    end
```
Sources: `[Llama/Server/LocalNetwork.swift:1-94]()`

---

## 2. Tailscale Overlay Binding (`TailscaleInterface`)
To allow remote access from other devices without exposing the server to untrusted local Wi-Fi networks, the app supports binding exclusively to a Tailscale overlay interface [Llama/Server/TailscaleInterface.swift:5-11](). 

*   `isTailscaleAddress(_:)`: Validates whether an IP address belongs to the CGNAT range assigned by Tailscale (`100.64.0.0/10`) [Llama/Server/TailscaleInterface.swift:23-28]().
*   `address()`: Scans active interfaces for a `utun` prefix coupled with a valid Tailscale CGNAT address, ensuring the server never accidentally binds to a provider's carrier-grade NAT [Llama/Server/TailscaleInterface.swift:37-43]().
*   `isCurrentAddress(_:)`: Verifies whether a previously configured bind address matches the live tailnet configuration [Llama/Server/TailscaleInterface.swift:47-49]().

Sources: `[Llama/Server/TailscaleInterface.swift:1-50]()`

---

## 3. Network Identity & Fingerprinting (`NetworkIdentity`)
Because local network exposure grants access to any client on the current subnet, the app fingerprints the connected network to verify that the user's implicit trust does not automatically travel to arbitrary public or corporate networks [Llama/Server/NetworkIdentity.swift:4-16]().

*   `currentFingerprint()`: Combines the default gateway IP with its hardware (MAC) address, preventing collisions where different networks share identical gateway subnets (e.g., `192.168.1.1`) [Llama/Server/NetworkIdentity.swift:26-36]().
*   `hardwareAddress(for:)`: Queries the kernel's routing table via `sysctl` (`CTL_NET`, `PF_ROUTE`, `RTF_LLINFO`) to inspect the ARP cache for the target gateway's physical MAC address (`sockaddr_dl`) [Llama/Server/NetworkIdentity.swift:38-86]().

```mermaid
graph TD
    A["NetworkIdentity.currentFingerprint()"] --> B["LocalNetwork.routerAddress()"]
    B --> C["NetworkIdentity.hardwareAddress()"]
    C --> D["sysctl NET_RT_FLAGS RTF_LLINFO"]
    D --> E["Parse rt_msghdr & sockaddr_inarp"]
    E --> F["Match Gateway IP"]
    F --> G["Extract sockaddr_dl MAC Address"]
    G --> H["Return RouterIP|MAC Fingerprint"]

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    end
```
Sources: `[Llama/Server/NetworkIdentity.swift:1-87]()`

---

## 4. Exposure Protection & Dynamic Guard (`NetworkExposureGuard`)
The `@MainActor` `NetworkExposureGuard` monitors path connectivity via `NWPathMonitor` to automatically revoke unauthenticated network exposure when the host machine changes locations [Llama/Server/NetworkExposureGuard.swift:16-35]().

*   **Path Change Handling**: Triggers an asynchronous check 3 seconds after a path update to allow ARP entries to settle [Llama/Server/NetworkExposureGuard.swift:21-29]().
*   **Stale Tailscale Withdrawal**: If network access is configured as `.tailscale` but the stored address no longer matches live tailnet interfaces, exposure is turned off and a notification hint is posted [Llama/Server/NetworkExposureGuard.swift:51-62]().
*   **Local Network Fingerprint Check**: For `.localNetwork` exposure, compares the current network fingerprint against the granted fingerprint recorded when exposure was enabled. If they mismatch, network access is safely dropped to `.off` [Llama/Server/NetworkExposureGuard.swift:64-93]().

```mermaid
graph TD
    A["NWPathMonitor.pathUpdateHandler"] --> B["DispatchAfter 3s Link Settle"]
    B --> C["NetworkExposureGuard.check()"]
    C --> D["withdrawStaleTailscaleBind()"]
    D --> E{"UserSettings.networkAccess == .localNetwork?"}
    E -- Yes --> F["Compare currentFingerprint vs exposeToNetworkFingerprint"]
    F --> G{"Fingerprints Match?"}
    G -- No --> H["Set UserSettings.networkAccess = .off"]
    H --> Post["Post .LBShowMenuHint Notification"]
    G -- Yes --> I["Maintain Exposure State"]
    E -- No --> I

    subgraph "Sources"
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style Post fill:none
    style I fill:none
    end
```
Sources: `[Llama/Server/NetworkExposureGuard.swift:1-94](), [Llama/Server/TailscaleInterface.swift:1-50](), [Llama/Server/NetworkIdentity.swift:1-87]()`

---

## 5. QR Code Sharing (`QRCode`)
To simplify connecting external devices (such as mobile phones) to the running model server, the application generates scannable QR codes representing the server endpoint URI [Llama/Common/QRCode.swift:5-10]().

*   `image(for:size:dark:scale:)`: Uses CoreImage’s `CIFilter.qrCodeGenerator()` with medium error correction (`"M"`) to encode the target URL [Llama/Common/QRCode.swift:30-36]().
*   **Color Processing**: Applies `CIFilter.falseColor()` to dynamically adapt module contrast against light or dark UI surfaces without embedding a solid white background [Llama/Common/QRCode.swift:53-61]().
*   **Cropping and Scaling**: Strips the built-in quiet zone (`cropped(to:)`) and scales the rasterized output to match Retina display scale factors (`size * scale`) for sharp edge rendering [Llama/Common/QRCode.swift:67-82]().

Sources: `[Llama/Common/QRCode.swift:1-84]()`

---

## Security Implications of Exposure Modes
The application implements three primary exposure states with distinct security profiles:

1.  **Loopback (`127.0.0.1` / `localhost`)**: The server is only accessible from the local Mac. Zero external attack surface.
2.  **Tailscale (`100.64.0.0/10`)**: The server binds to the secure overlay network interface. Traffic is encrypted and authenticated at the tailnet layer, allowing remote access from authorized devices without requiring application-level credentials [Llama/Server/TailscaleInterface.swift:5-11]().
3.  **Local Network (`0.0.0.0` or local subnet IP)**: Binds to local interfaces, allowing any device on the physical subnet to query the model server. Secured dynamically via `NetworkExposureGuard` to ensure accidental exposure does not persist when changing physical locations [Llama/Server/NetworkExposureGuard.swift:7-15]().

---

# Page: models.ini, User Overrides & Aliases

# models.ini, User Overrides & Aliases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Models/ModelIdParser.swift](Llama/Models/ModelIdParser.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)
- [Llama/Server/ModelAliases.swift](Llama/Server/ModelAliases.swift)
- [Llama/Server/UserModelOverrides.swift](Llama/Server/UserModelOverrides.swift)
- [Llama/Settings/AliasesSettingsView.swift](Llama/Settings/AliasesSettingsView.swift)

</details>



The purpose and scope of this subsystem are to manage the configuration bridge between the auto-generated `models.ini` required by `llama-server`, user-provided overrides (`models.user.ini`), and stable API model routing via `ModelAliases`. Because `models.ini` is completely regenerated from a cache scan on every app launch, user customizations require an persistent escape hatch that survives restarts while integrating cleanly with memory budgeting and process management.

---

## 1. Configuration File Architecture: `models.ini` vs. `models.user.ini`

The app builds a dynamic configuration file (`models.ini`) upon scanning the local model cache. Because hand-written modifications directly inside `models.ini` are lost during this regeneration cycle, the application introduces a sibling persistence file named `models.user.ini` located in the user's home configuration directory [Llama/Server/UserModelOverrides.swift:4-37]().

### Precedence and Merging Strategy
Precedence between the generated configuration and user overrides is strictly flat: any key present in `models.user.ini` overrides the app-generated value, including safety-critical parameters such as context size (`ctx-size`) [Llama/Server/UserModelOverrides.swift:11-15](). This design avoids silent no-ops, ensuring that if a user specifies an incompatible parameter, the resulting server error is explicit and self-inflicted rather than masked by internal heuristics.

```
[Natural Language Space]                    [Code Entity Space]
User Configuration Edit          -------->  UserModelOverrides.configDir (~/.config/llama)
Generated Cache Scan             -------->  LlamaServer initialization pipeline
Flat Key-Value Precedence        -------->  UserModelOverrides.Section / UserModelOverrides.current
```

**Sources:**
- `Llama/Server/UserModelOverrides.swift:4-37`

---

## 2. User Overrides & Preset Rejection Recovery (`UserModelOverrides`)

The `UserModelOverrides` enum coordinates parsing, template seeding, and runtime recovery when the `llama-server` process rejects a malformed configuration file [Llama/Server/UserModelOverrides.swift:16-161]().

### Template Seeding and Structure
When `models.user.ini` is absent, the app automatically seeds a commented template containing usage examples and documentation via `seedTemplateIfNeeded()` [Llama/Server/UserModelOverrides.swift:89-114](). The internal `Section` struct tracks key-value pairs while preserving line order to support manual diffing and hand-editing [Llama/Server/UserModelOverrides.swift:39-71]().

```swift
// Example internal representation of an override section
struct Section {
  var name: String
  var pairs: [(key: String, value: String)]
  mutating func set(_ key: String, _ value: String)
  mutating func remove(_ key: String)
  func serialized() -> String
}
```[Llama/Server/UserModelOverrides.swift:44-71]()

### Preset Rejection Mechanics
Because `llama-server` treats an unrecognized configuration option as fatal for the entire preset file, a single user typo can prevent all models from loading [Llama/Server/UserModelOverrides.swift:157-161](). When a preset rejection occurs, the server temporarily suspends overrides, strips or isolates the failing key, and retries the launch sequence.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserEditsConfigFile"] --> B["LaunchServerWithOverrides"]
    end
    subgraph "CodeEntitySpace"
        B --> C["LlamaServer.startProcess"]
        C --> D{"DetectPresetRejection"}
        D -- "Yes" --> E["UserModelOverrides.suspendOverrides"]
        D -- "No" --> F["ServerRunningNormally"]
        E --> C
    end
```

**Sources:**
- `Llama/Server/UserModelOverrides.swift:16-161`

---

## 3. Model Aliases and Validation (`ModelAliases`, `AliasesSettingsView`)

Model aliases allow API clients to pass a stable string (e.g. `"code"` or `"chat"`) as the `"model"` parameter in requests, which the router maps dynamically to a specific GGUF file on the host machine [Llama/Server/ModelAliases.swift:4-14](). Because mapping choices depend on local hardware constraints (such as available VRAM/RAM), aliases are stored locally within `UserSettings.modelAliases` and are never synced across machines [Llama/Server/ModelAliases.swift:8-10]().

### Validation Rules and Constraints
To prevent ambiguity and parsing errors within `llama-server`, alias names are strictly validated against specific structural constraints [Llama/Server/ModelAliases.swift:33-64]():
- Must consist exclusively of lowercase letters, digits, dots (`.`), underscores (`_`), or dashes (`-`) [Llama/Server/ModelAliases.swift:40]().
- Cannot collide with existing model IDs, generated section names, or other active aliases [Llama/Server/ModelAliases.swift:53-62]().

### Conflict Resolution Pipeline
If a user introduces a conflicting alias via `models.user.ini`, `ModelAliases.removeConflicts(from:)` scans all active sections, strips offending values, and logs errors to prevent server crash loops [Llama/Server/ModelAliases.swift:83-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserAddsAliasInSettings"] --> B["ValidateAliasString"]
    end
    subgraph "CodeEntitySpace"
        B --> C["ModelAliases.validationError"]
        C --> D["UserSettings.modelAliases"]
        D --> E["ModelAliases.apply(to:)"]
        E --> F["ModelAliases.removeConflicts"]
    end
```

### UI Integration
The user interface is exposed through `AliasesSettingsView`, which provides interactive pickers (`ModelPicker`) for installed models, dynamic warnings for uninstalled backing models, and modal sheets (`AddAliasSheet`) for creating new mappings [Llama/Settings/AliasesSettingsView.swift:13-185]().

**Sources:**
- `Llama/Server/ModelAliases.swift:1-125`
- `Llama/Settings/AliasesSettingsView.swift:13-185`

---

## 4. Summary of Key Code Entities

| Entity Name | File Path | Primary Role |
| :--- | :--- | :--- |
| `UserModelOverrides` | `Llama/Server/UserModelOverrides.swift` | Manages `models.user.ini` parsing, template seeding, and override suspension. |
| `ModelAliases` | `Llama/Server/ModelAliases.swift` | Validates, injects, and resolves alias keys for model routing. |
| `AliasesSettingsView` | `Llama/Settings/AliasesSettingsView.swift` | SwiftUI settings tab for managing model aliases and bindings. |
| `ModelIdParser` | `Llama/Models/ModelIdParser.swift` | Decomposes model IDs into displayable components, orgs, parameters, and quants. |
| `LlamaServer` | `Llama/Server/LlamaServer.swift` | Manages binary process lifecycle, port availability, and bind addresses. |

**Sources:**
- `Llama/Server/UserModelOverrides.swift:1-161`
- `Llama/Server/ModelAliases.swift:1-125`
- `Llama/Settings/AliasesSettingsView.swift:1-185`
- `Llama/Models/ModelIdParser.swift:1-146`
- `Llama/Server/LlamaServer.swift:1-154`

---

# Page: Model Manager & Download Pipeline

# Model Manager & Download Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/ModalPresentation.swift](Llama/Common/ModalPresentation.swift)
- [Llama/Deeplinks/LlamaURL.swift](Llama/Deeplinks/LlamaURL.swift)
- [Llama/Downloads/ActiveDownload.swift](Llama/Downloads/ActiveDownload.swift)
- [Llama/Downloads/DownloadError.swift](Llama/Downloads/DownloadError.swift)
- [Llama/Downloads/HFDownloadPlan.swift](Llama/Downloads/HFDownloadPlan.swift)
- [Llama/Downloads/ModelManager+Transfer.swift](Llama/Downloads/ModelManager+Transfer.swift)
- [Llama/Downloads/ModelManager.swift](Llama/Downloads/ModelManager.swift)
- [Llama/Downloads/PartialWriter.swift](Llama/Downloads/PartialWriter.swift)
- [Llama/HF/HFAuth.swift](Llama/HF/HFAuth.swift)
- [Llama/Menu/ModelActionHandler.swift](Llama/Menu/ModelActionHandler.swift)
- [Llama/Menu/NavigationItems.swift](Llama/Menu/NavigationItems.swift)
- [Llama/Menu/Theme.swift](Llama/Menu/Theme.swift)
- [Llama/Server/MemProfile.swift](Llama/Server/MemProfile.swift)

</details>



The `ModelManager` serves as the central orchestrator for the model lifecycle within Llama for macOS. It manages model discovery, initiates and monitors multi-file downloads, handles network resiliency, integrates with Hugging Face authentication (`HFAuth`), and generates the `models.ini` configuration required by the `llama-server` backend.

Sources: [Llama/Downloads/ModelManager.swift:17-84](), [Llama/Downloads/ActiveDownload.swift:22-38](), [Llama/Downloads/PartialWriter.swift:14-63]()

## Architecture & Key Entities

`ModelManager` acts as a bridge between remote Hugging Face repositories and the local `HFCache`. It maintains a thread-safe registry of active, paused, and installed models while utilizing specialized background types to handle file writing and stream progression.

| Class/Struct | Role | Code Entity |
| :--- | :--- | :--- |
| `ModelManager` | Main orchestrator managing state, retries, and `URLSession` delegation. | `[Llama/Downloads/ModelManager.swift:19-84]()` |
| `ActiveDownload` | Tracks progress, transfer rates, and task identifiers for in-flight multi-file downloads. | `[Llama/Downloads/ActiveDownload.swift:22-38]()` |
| `PausedDownload` | Persists interrupted download state, allowing row resurrection and resumption across app restarts. | `[Llama/Downloads/ActiveDownload.swift:6-14]()` |
| `PartialWriter` | Handles streaming writes to `.partial` file handles and computes running `SHA256` digests on the fly. | `[Llama/Downloads/PartialWriter.swift:40-65]()` |
| `WriterTable` | A thread-safe container guarding `PartialWriter` instances on a dedicated background serial queue. | `[Llama/Downloads/PartialWriter.swift:14-24]()` |
| `HFDownloadPlan` | Metadata (commit hash, blob hashes) resolved from Hugging Face prior to download initiation. | `[Llama/Downloads/HFDownloadPlan.swift:5-14]()` |

Sources: [Llama/Downloads/ModelManager.swift:17-84](), [Llama/Downloads/ActiveDownload.swift:6-38](), [Llama/Downloads/PartialWriter.swift:14-65]()

## Download Initiation & Streaming Pipeline

The download pipeline separates metadata resolution from actual payload streaming. When a user or deeplink triggers a download via `ModelActionHandler`, `ModelManager` validates prerequisites (`DownloadError`, disk space, memory compatibility) before invoking `downloadModel(_:)`.

### Natural Language to Code Entity Space: Download Initiation Flow

```mermaid
graph TD
    User["User clicks Download"] --> MAH["ModelActionHandler.performPrimaryAction(model)"]
    MAH --> StartDL["ModelActionHandler.startDownload(model)"]
    StartDL --> MM_DM["ModelManager.downloadModel(model)"]
    MM_DM --> CheckDisk["Disk & Compatibility Validation"]
    CheckDisk --> HF_Res["HFRepoResolver.resolve(model)"]
    HF_Res --> Plan["HFDownloadPlan (commit, blobHashes)"]
    Plan --> MM_Init["ActiveDownload & PartialWriter Initialization"]
    MM_Init --> Task["URLSessionDataTask.resume()"]
```
Sources: [Llama/Menu/ModelActionHandler.swift:14-53](), [Llama/Downloads/ModelManager.swift:148-245](), [Llama/Downloads/ActiveDownload.swift:22-91]()

### Streaming with `PartialWriter` and `URLSessionDataDelegate`

Rather than letting `URLSession` manage file output blindly, `ModelManager` conforms to `URLSessionDataDelegate` and runs on a dedicated background `OperationQueue`:
1. **Direct File Streaming**: `PartialWriter` writes chunks directly to `.partial` files using `FileHandle` operations [Llama/Downloads/ModelManager+Transfer.swift:101-113]().
2. **On-the-Fly Hashing**: As data chunks arrive, `PartialWriter.hasher` updates a running `SHA256` digest, avoiding a costly post-download verification pass [Llama/Downloads/ModelManager+Transfer.swift:105]().
3. **Range Request and 416 Handling**: Supports HTTP `Range` headers for resumption. A `416 Range Not Satisfiable` status immediately triggers task finalization [Llama/Downloads/ModelManager+Transfer.swift:39-45]().
4. **Thread Isolation**: All delegate callbacks access writers strictly through `WriterTable.sync`, preventing data races between background I/O threads and the `@MainActor` `ModelManager` [Llama/Downloads/PartialWriter.swift:14-24]().

Sources: [Llama/Downloads/ModelManager.swift:91-117](), [Llama/Downloads/ModelManager+Transfer.swift:18-132](), [Llama/Downloads/PartialWriter.swift:14-65]()

## Authentication & Hugging Face Integration (`HFAuth`)

For gated models or authenticated downloads, `HFAuth` provides both OAuth ("Sign in with Hugging Face" via `ASWebAuthenticationSession` with PKCE) and legacy token fallback [Llama/HF/HFAuth.swift:20-82]().

- **Token Retrieval**: `HFAuth.token()` checks for a signed-in `HFAccount` token or falls back to `UserSettings.hfToken`, automatically refreshing tokens if they are nearing expiration [Llama/HF/HFAuth.swift:74-82]().
- **OAuth Scopes**: Requests only the `gated-repos openid profile` scopes to maintain minimal permissions while granting access to gated weights [Llama/HF/HFAuth.swift:48-49]().

Sources: [Llama/HF/HFAuth.swift:20-82]()

## Network Resiliency & `NWPathMonitor`

`ModelManager` includes robust networking safeguards to handle transient connectivity loss, sleep-wake cycles, and flaky Wi-Fi connections.

### Connectivity-Driven Resiliency Flow

```mermaid
graph TD
    Monitor["NWPathMonitor.pathUpdateHandler"] --> CheckStatus{{"path.status == .satisfied?"}}
    CheckStatus -- "Offline -> Online Edge" --> Resume["handlePathUpdate(satisfied: true)"]
    Resume --> Filter["Filter pausedDownloads where resumeOnReconnect == true"]
    Filter --> Trigger["Restart downloadModel(paused.model)"]
    CheckStatus -- "Other Transitions" --> Ignore["Ignore Transition"]
```
Sources: [Llama/Downloads/ModelManager.swift:110-144]()

- **NWPathMonitor Integration**: Watches network path states continuously. When a transient error occurs offline, tasks are parked as `PausedDownload` entries with `resumeOnReconnect = true` rather than failing outright [Llama/Downloads/ModelManager.swift:72-83](), [Llama/Downloads/ActiveDownload.swift:6-14]().
- **Auto-Reconnect**: On an offline-to-online network edge, `handlePathUpdate` automatically triggers resumption for qualifying paused downloads [Llama/Downloads/ModelManager.swift:123-144]().
- **Exponential Backoff**: Active tasks maintain retry attempt counters in `ActiveDownload.retryAttempts`, doubling backoff intervals (2s, 4s, 8s) up to `maxRetryAttempts` [Llama/Downloads/ModelManager.swift:67-70](), [Llama/Downloads/ActiveDownload.swift:33-36]().

Sources: [Llama/Downloads/ModelManager.swift:67-144](), [Llama/Downloads/ActiveDownload.swift:6-36]()

## Model Lifecycle & Server Integration

Beyond downloading, `ModelManager` coordinates local discovery, validation, deletion, memory profiling, and server synchronization.

### Memory Profiling & Compatibility Checks
- **Disk Validation**: Before initiating transfers, `DiskSpace.availableBytes` is validated against model requirements, throwing `DownloadError.notEnoughDiskSpace` if insufficient [Llama/Downloads/DownloadError.swift:4-31]().
- **Memory Profiling**: `MemProfileRunner` executes `llama fit-params` probes at multiple context sizes (e.g., 4k and 128k) to fit an affine memory footprint model (`mem(ctx) = a + b·ctx`), caching results in `MemProfile` [Llama/Server/MemProfile.swift:15-105]().

### models.ini Generation
`ModelManager` maintains the manifest file required by `llama-server`:
1. **Trigger**: Any state change in installed or removed models invokes `refreshDownloadedModels()` [Llama/Downloads/ModelManager.swift:510-539]().
2. **Manifest Construction**: Resolves absolute file paths into `resolvedPaths` and writes the `models.ini` configuration file [Llama/Downloads/ModelManager.swift:25-28]().
3. **Server Notification**: Immediately notifies the running backend process by invoking `LlamaServerAPI.reloadModels()` [Llama/Downloads/ModelManager.swift:537-538](), [Llama/Server/LlamaServerAPI.swift:35-37]().

Sources: [Llama/Downloads/ModelManager.swift:148-539](), [Llama/Server/MemProfile.swift:15-105](), [Llama/Downloads/DownloadError.swift:4-31]()

## Key Functions Reference

| Function | Description | Citation |
| :--- | :--- | :--- |
| `downloadModel(_:)` | Validates compatibility, fetches HF metadata, and launches download tasks. | `[Llama/Downloads/ModelManager.swift:148-245]()` |
| `pauseModelDownload(_:)` | Cancels active `URLSession` tasks and converts active downloads into paused state. | `[Llama/Downloads/ModelManager.swift:425-450]()` |
| `cancelModelDownload(_:)` | Discards in-flight or paused downloads along with their `.partial` files from disk. | `[Llama/Downloads/ModelManager.swift:452-472]()` |
| `deleteDownloadedModel(_:)` | Removes installed model blobs and refreshes local file indices. | `[Llama/Downloads/ModelManager.swift:474-508]()` |
| `refreshProgress(modelId:)` | Aggregates bytes written across active tasks to throttle and update UI progress. | `[Llama/Downloads/ModelManager.swift:391-424]()` |

Sources: [Llama/Downloads/ModelManager.swift:148-539]()

---

# Page: Hugging Face Cache & GGUF Integration

# Hugging Face Cache & GGUF Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/HF/GGUFMetadata.swift](Llama/HF/GGUFMetadata.swift)
- [Llama/HF/HFCache.swift](Llama/HF/HFCache.swift)
- [Llama/HF/HFRepoParser.swift](Llama/HF/HFRepoParser.swift)
- [Llama/HF/HFRequest.swift](Llama/HF/HFRequest.swift)

</details>



This page details how the application integrates with the standard Hugging Face Hub cache layout, handles request construction, parses binary GGUF headers, and manages shard grouping and path resolution using `HFCache`, `GGUFMetadata`, `HFRequest`, and `HFRepoParser`.

Sources: [Llama/HF/HFCache.swift:1-161](), [Llama/HF/GGUFMetadata.swift:1-110](), [Llama/HF/HFRequest.swift:1-21](), [Llama/HF/HFRepoParser.swift:1-118]()

## Hugging Face Hub Cache Layout

The application adheres to the standard HF Hub directory structure (`models--{org}--{repo}`) to share storage with other compatible tools and perform atomic file operations. The cache relies on three core subdirectories per repository (`blobs`, `refs`, `snapshots`), augmented by a staging directory (`.llama-partial`) for active downloads.

```mermaid
graph TD
    subgraph "HF_Cache_Root"
        RepoDir["models--{org}--{repo}"]
        PartialRoot[".llama-partial"]
    end

    RepoDir --> BlobsDir["blobs/"]
    RepoDir --> RefsDir["refs/"]
    RepoDir --> SnapDir["snapshots/"]

    BlobsDir --> BlobFile["{sha256}"]
    RefsDir --> MainRef["main"]
    SnapDir --> CommitDir["{commit}/"]
    
    CommitDir --> GGUFLink["filename.gguf"]
    GGUFLink -.->|points to| BlobFile

    PartialRoot --> ModelStaging["{modelId}/"]
    ModelStaging --> PartialFile["filename.gguf.partial"]
    ModelStaging --> Placeholder[".model.json"]

    style RepoDir stroke-dasharray: 5 5
    style PartialRoot stroke-dasharray: 5 5
```

The `HFCache` enum provides pure path helper functions to translate between URL structures and filesystem locations:
- `HFCache.repoDirName(from:)`: Parses a download URL to extract `"models--{org}--{repo}"` [Llama/HF/HFCache.swift:33-42]().
- `HFCache.repoId(from:)`: Extracts the `org/name` repository identifier [Llama/HF/HFCache.swift:48-52]().
- `HFCache.repoRelativePath(from:)`: Obtains the repo-relative path past `resolve/{branch}/` [Llama/HF/HFCache.swift:59-66]().
- `HFCache.partialDir(cacheDir:modelId:)` and `HFCache.partialPath(cacheDir:modelId:filename:)`: Manage staging paths under `.llama-partial` [Llama/HF/HFCache.swift:71-81]().

Sources: [Llama/HF/HFCache.swift:5-81]()

## HF Requests & Authentication

Network requests targeting Hugging Face are consolidated within `HFRequest` to ensure consistent headers, user agent enforcement, and secure token propagation.

```mermaid
sequenceDiagram
    participant C as Caller
    participant R as HFRequest
    participant U as URLRequest

    C->>R: make(url, token: token)
    R->>U: init(url: url)
    R->>U: setValue(AppInfo.userAgent, forHTTPHeaderField: "User-Agent")
    alt Host matches huggingface.co and token is present
        R->>U: setValue("Bearer token", forHTTPHeaderField: "Authorization")
    end
    R-->>C: return URLRequest
```

The `HFRequest.make(_:token:)` method validates that the request host matches `huggingface.co` or a subdomain (`.huggingface.co`) before attaching the bearer token, preventing credential leakage to third-party endpoints [Llama/HF/HFRequest.swift:9-20]().

Sources: [Llama/HF/HFRequest.swift:1-21]()

## Shard Grouping & Repository Parsing

Models partitioned across multiple files (such as sharded GGUFs) are analyzed using `HFRepoParser`. This utility handles split-shard patterns (`-NNNNN-of-NNNNN.gguf`) and extracts repository components and quantization levels.

- `HFRepoParser.parse(repoDir:)`: Splits `models--{org}--{repo}` strings into tuples of `(org, repo)` [Llama/HF/HFRepoParser.swift:10-22]().
- `HFRepoParser.parseQuant(filename:)`: Extracts normalization tags like `Q4_K_M` from regular or sharded filenames [Llama/HF/HFRepoParser.swift:27-56]().
- `HFRepoParser.isSplitShard(_:)`, `HFRepoParser.isFirstShard(_:)`, `HFRepoParser.shardTotal(_:)`: Identify split files and determine whether a given shard acts as the primary entry point [Llama/HF/HFRepoParser.swift:58-92]().

Sources: [Llama/HF/HFRepoParser.swift:1-118]()

## GGUF Metadata Parser

The `GGUFMetadata` parser performs fail-soft, memory-mapped inspections of GGUF key-value headers to extract architectural parameters without loading full model weights.

```mermaid
graph TD
    Start[GGUFMetadata.hasEmbeddedMTPHead / contextLength] --> Init[GGUFMetadata.intValue]
    Init --> MapData["Data(contentsOf: path, options: .alwaysMapped)"]
    MapData --> Cursor["Cursor traversal over KV header"]
    Cursor --> Match{Key Suffix Match?}
    Match -- Yes --> ReadVal["Read typed integer/bool"]
    Match -- No --> Skip["Skip value bytes"]
    ReadVal --> Result[Return Parsed Optional]
    Skip --> Cursor
```

Key inspection capabilities provided by `GGUFMetadata`:
- `GGUFMetadata.hasEmbeddedMTPHead(path:)`: Inspects suffix `.nextn_predict_layers` to detect built-in multi-token prediction heads [Llama/HF/GGUFMetadata.swift:24-31]().
- `GGUFMetadata.contextLength(path:)`: Reads `.context_length` using a load-bearing leading dot to exclude sibling keys like `.rope.scaling.original_context_length` [Llama/HF/GGUFMetadata.swift:50-52]().
- `GGUFMetadata.isDecisionModel(path:)` & `GGUFMetadata.decisionType(path:)`: Checks for scoring endpoints via `.decision.type` [Llama/HF/GGUFMetadata.swift:60-74]().
- `GGUFMetadata.isEmbeddingModel(path:)`: Evaluates `.pooling_type` ranges [Llama/HF/GGUFMetadata.swift:82-84]().
- `GGUFMetadata.projectorInputs(path:)`: Reads vision and audio encoder flags (`clip.has_vision_encoder`, `clip.has_audio_encoder`) for sidecars [Llama/HF/GGUFMetadata.swift:103-108]().

Sources: [Llama/HF/GGUFMetadata.swift:1-110]()

## Atomic Blob Promotion & Partials

Downloads stage inside the `.llama-partial` directory. `HFCache` handles cleanup and promotion lifecycle tasks:
- `HFCache.removePartials(cacheDir:modelId:)`: Safely removes partial staging folders and empty parent org directories using POSIX `rmdir` checks [Llama/HF/HFCache.swift:85-99]().
- `HFCache.partialBytes(cacheDir:modelId:)`: Recursively enumerates partial files to compute total staged download sizes [Llama/HF/HFCache.swift:107-128]().
- `HFCache.scanPlaceholders(cacheDir:)`: Recovers `.model.json` serialized placeholders across sessions to rebuild paused download queues [Llama/HF/HFCache.swift:134-158]().

Sources: [Llama/HF/HFCache.swift:83-161]()

---

# Page: Engine Binary Management

# Engine Binary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Engine/LlamaBinaries.swift](Llama/Engine/LlamaBinaries.swift)
- [Llama/Engine/LlamaInstallManager.swift](Llama/Engine/LlamaInstallManager.swift)
- [Llama/Engine/LlamaInstaller.swift](Llama/Engine/LlamaInstaller.swift)
- [Llama/Engine/LlamaVersion.swift](Llama/Engine/LlamaVersion.swift)
- [Llama/Menu/CLISetupView.swift](Llama/Menu/CLISetupView.swift)

</details>



## Purpose and Scope
This page details the engine binary management subsystem of Llama for macOS. It covers how the unified `llama` CLI executable (`llama.cpp`) is resolved, version-checked, installed, staged, and promoted across managed and unmanaged installation paths, along with version parsing and the UI notification banner.

---

## Binary Resolution & Classification

The `LlamaBinaries` enum resolves the `llama` executable used by the application and classifies its update origin [Llama/Engine/LlamaBinaries.swift:4-17](). 

### Lookup Order and Origins
1. **Unmanaged CLI Copy (`install.sh`)**: Checks `~/.local/bin/llama` [Llama/Engine/LlamaBinaries.swift:8-10,62-63](). If it is a real file (not a symlink) and its version is at or above `targetVersion`, it is used as-is [Llama/Engine/LlamaBinaries.swift:99-110]().
2. **Homebrew / External**: Probes unmanaged directories (`/opt/homebrew/bin`, `/usr/local/bin`) [Llama/Engine/LlamaBinaries.swift:11-12,65-67](). If present and at or above `floorVersion`, it is used as-is [Llama/Engine/LlamaBinaries.swift:74-83]().
3. **Managed Path**: Falls back to the app's own binary located at `~/.llama-app/llama`, which the app maintains at `targetVersion` [Llama/Engine/LlamaBinaries.swift:13-17,56-57]().

The origin of the binary is categorized into three states via `LlamaBinaries.Origin`: `.managed`, `.brew`, or `.external` [Llama/Engine/LlamaBinaries.swift:89]().

### Version Thresholds
`LlamaBinaries` defines two strict version boundaries:
* `targetVersion`: The pinned build the app installs and keeps updated (`b12110`) [Llama/Engine/LlamaBinaries.swift:69-72]().
* `floorVersion`: The minimum build accepted from an unmanaged install (`b11930`) [Llama/Engine/LlamaBinaries.swift:74-83]().

Sources: [Llama/Engine/LlamaBinaries.swift:4-110]()

---

## Version Parsing

The `LlamaVersion` struct parses build numbers from both legacy and modern `llama version` command outputs [Llama/Engine/LlamaVersion.swift:3-16]().

### Parser Formats
* **Newer Format (`version: 0.5.0-dev (build 11200, commit ...)`)**: Extracted by searching for `(build ` and taking subsequent digits [Llama/Engine/LlamaVersion.swift:13-15,20-25]().
* **Older Format (`b9370-aa50b2c2a`)**: Strips optional leading `b` or `B` tokens and parses the numeric component [Llama/Engine/LlamaVersion.swift:12,28-38]().

Comparison and sorting between `LlamaVersion` instances are performed strictly on the integer `build` property [Llama/Engine/LlamaVersion.swift:6,44]().

Sources: [Llama/Engine/LlamaVersion.swift:3-46]()

---

## Installation Orchestration & Staging

The `@MainActor` class `LlamaInstallManager` manages binary readiness and coordinates background downloads through `LlamaInstaller` [Llama/Engine/LlamaInstallManager.swift:12-14]().

### State Machine
`LlamaInstallManager` exposes an observable `State` enum:
* `.idle`: A usable binary is present or no action is required [Llama/Engine/LlamaInstallManager.swift:18-21]().
* `.installing`: An active installation or download is in progress [Llama/Engine/LlamaInstallManager.swift:21-22]().
* `.failed(message)`: Installation failed with a user-facing description [Llama/Engine/LlamaInstallManager.swift:23-25]().

### Readiness and Background Staging Pipeline
When `startServerWhenReady()` is invoked, `ensureReady()` performs the following sequence [Llama/Engine/LlamaInstallManager.swift:61-86]():
1. Calls `LlamaInstaller.promoteStaged(target:)` off the main actor to check and promote any staged binary from a previous session [Llama/Engine/LlamaInstallManager.swift:78-85]().
2. Resolves the active binary; if missing, triggers `install()` [Llama/Engine/LlamaInstallManager.swift:87]().
3. For `.managed` origins, if `currentVersion != targetVersion`, it triggers a non-blocking background download via `stageTargetVersion()` [Llama/Engine/LlamaInstallManager.swift:96-106](). If no model is active, `applyStagedNow()` restarts the server immediately; otherwise, the swap waits for the next app launch [Llama/Engine/LlamaInstallManager.swift:125-132]().

Sources: [Llama/Engine/LlamaInstallManager.swift:12-151]()

---

## Binary Installation Implementation

`LlamaInstaller` handles low-level HTTP fetching, hardware detection, decompression, and atomic replacement [Llama/Engine/LlamaInstaller.swift:17-25]().

### Hardware Mapping & Compression Helper
* **Metal Configuration**: `metalConfig()` queries `machdep.cpu.brand_string` via `sysctlbyname` to categorize Apple Silicon hardware into configuration buckets (`m1` through `m5`, or `a18`) [Llama/Engine/LlamaInstaller.swift:119-135]().
* **`unzstd` Helper**: Because macOS lacks native `zstd` support, `ensureUnzstd(version:)` fetches and caches a standalone `unzstd` binary next to the installation path [Llama/Engine/LlamaInstaller.swift:11-13,139-144]().

### Atomic Promotion & Swapping
Compressed `.zst` binaries are downloaded, decompressed via `unzstd` into a temporary file within `installDir`, and atomically moved into place using POSIX `rename(2)` [Llama/Engine/LlamaInstaller.swift:83-92,148-160](). Background updates target `stagedPath`, whereas immediate installations write directly to `llamaPath` and update the terminal symlink at `pathEntry` [Llama/Engine/LlamaInstaller.swift:31-45,77-92]().

Sources: [Llama/Engine/LlamaInstaller.swift:17-160]()

---

## CLISetupView Banner

`CLISetupView` is a custom menu `ItemView` that surfaces the state of `LlamaInstallManager` in the status bar menu [Llama/Menu/CLISetupView.swift:4-6](). When `.installing`, it displays a progress title and description [Llama/Menu/CLISetupView.swift:23-29](). When `.failed`, it renders an error message paired with a interactive "Retry" link that calls `LlamaInstallManager.shared.startServerWhenReady()` [Llama/Menu/CLISetupView.swift:30-35,51-75]().

Sources: [Llama/Menu/CLISetupView.swift:4-76]()

---

## Implementation Diagrams

### Diagram: Binary Resolution and Policy Verification
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resolve Engine Binary"]
        B["Verify Version Policies"]
    end

    subgraph "Code Entity Space"
        A --> C["LlamaBinaries.resolve()"]
        C --> D{Origin Check}
        D -- "install.sh copy / Homebrew" --> E["LlamaBinaries.floorVersion / targetVersion"]
        D -- "Fallback" --> F["LlamaBinaries.managedPath"]

        B --> G["LlamaInstallManager.ensureReady()"]
        G --> H["LlamaInstaller.promoteStaged()"]
        H --> I["LlamaBinaries.readVersion()"]
        I --> J["LlamaVersion(parsing:)"]
        J --> K{Match targetVersion?}
        K -- "No" --> L["LlamaInstallManager.stageTargetVersion()"]
        K -- "Yes" --> M["State = .idle"]
    end
```
Sources: [Llama/Engine/LlamaBinaries.swift:4-110](), [Llama/Engine/LlamaInstallManager.swift:61-115](), [Llama/Engine/LlamaVersion.swift:17-39]()

### Diagram: Installation and Promotion Sequence
```mermaid
sequenceDiagram
    participant LIM as "LlamaInstallManager"
    participant LI as "LlamaInstaller"
    participant CPU as "sysctlbyname"
    participant HF as "HuggingFaceBucket"
    participant FS as "FileManager"

    LIM->>LI: "install(version: staged:)"
    LI->>CPU: "metalConfig()"
    CPU-->>LI: "brand string (e.g. m3)"
    LI->>FS: "ensureUnzstd()"
    LI->>HF: "Download llama-app.zst"
    LI->>FS: "decompress(zst, dest)"
    Note over LI,FS: "Atomic rename via POSIX rename(2)"
    LI-->>LIM: "Installation Complete"
    LIM->>LI: "promoteStaged(target:)"
    LI->>FS: "readVersion(stagedPath)"
    LI->>FS: "rename(stagedPath, managedPath)"
```
Sources: [Llama/Engine/LlamaInstallManager.swift:78-141](), [Llama/Engine/LlamaInstaller.swift:77-115]()

---

# Page: Model Data Layer

# Model Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/ExpandedModelDetailsView.swift](Llama/Menu/ExpandedModelDetailsView.swift)
- [Llama/Menu/SeparatorView.swift](Llama/Menu/SeparatorView.swift)
- [Llama/Models/Model+Compatibility.swift](Llama/Models/Model+Compatibility.swift)
- [Llama/Models/Model.swift](Llama/Models/Model.swift)
- [Llama/Models/ResolvedPaths.swift](Llama/Models/ResolvedPaths.swift)

</details>



The Model Data Layer provides a unified representation of AI models throughout their lifecycle—from discovery in a remote catalog to local installation and runtime execution. It handles the complexities of Hugging Face repository structures, GGUF file sharding, and hardware-specific memory constraints.

### Architectural Positioning

The data layer bridges the gap between raw file system entities (managed by `HFCache`) and high-level UI components. It ensures that a model identified via a `llama://` deeplink is treated identically to one scanned from the local disk.

Title: "Model Data Layer Architecture"
```mermaid
graph TD
    subgraph "Natural Language & Remote Space"
        URL["llama://deeplink"]
        Catalog["Catalog.fetchFeatured"]
    end

    subgraph "Code Entity Space (Model Data Layer)"
        Model["Model Struct"]
        ModelIdParser["ModelIdParser"]
        ResolvedPaths["ResolvedPaths"]
        ContextTier["ContextTier Enum"]
    end

    subgraph "Physical Space"
        GGUF["GGUF Files (main/shards)"]
        Sidecars["Sidecars (mmproj/mtp)"]
        HFCacheDir["HF Repo Directory"]
    end

    URL -->|Resolves to| Model
    Catalog -->|Populates| Model
    Model -->|Decomposed by| ModelIdParser
    Model -->|Points to| ResolvedPaths
    ResolvedPaths -->|Maps to| GGUF
    ResolvedPaths -->|Maps to| Sidecars
    ResolvedPaths -->|References| HFCacheDir
```
**Sources:** [Llama/Models/Model.swift:3-11](), [Llama/Models/ResolvedPaths.swift:3-5]()

---

### Model Identity & Data Structure
The primary entity is the `Model` struct [Llama/Models/Model.swift:7](). It serves as a stable descriptor that persists across the application.

*   **Stable Identity**: Models are identified by a `{org}/{repo}:{TAG}` format, which aligns with the `llama-server` `-hf` shorthand [Llama/Models/Model.swift:8-12]().
*   **Memory Profiling**: The struct tracks `residentBytes` (actual weight memory) and `ctxBytesPer1kTokens` (KV-cache footprint) to enable precise compatibility checks [Llama/Models/Model.swift:21-28]().
*   **Sidecar Tracking**: It manages associations with vision projectors (`mmprojUrl`) and Multi-Token Prediction heads (`draftUrl`) [Llama/Models/Model.swift:33-41]().

For a deep dive into ID decomposition, schema evolution, and sidecar tracking, see **[Model Identity & Data Structure](#3.1)**.

**Sources:** [Llama/Models/Model.swift:7-46](), [Llama/Models/Model.swift:80-82]()

---

### Memory Compatibility & Context Tiers
Before a model is loaded, the system evaluates if it fits within the device's hardware limits. This involves calculating the working set against the available system memory budget.

| Component | Description |
| :--- | :--- |
| **Context Tiers** | Discrete steps used to bucket context lengths and memory scaling [Llama/Menu/ExpandedModelDetailsView.swift:13-16](). |
| **Memory Budgeting** | Logic that accounts for `osFloorMb` and `fitSlackMb` to prevent system instability [Llama/Models/Model+Compatibility.swift:15-24](). |
| **Hardware Inversion** | A system for generating user-friendly messaging when a model exceeds available RAM. |

For details on how compatibility and memory budgeting are calculated, see **[Memory Compatibility & Context Tiers](#3.2)**.

**Sources:** [Llama/Models/Model+Compatibility.swift:15-60](), [Llama/Menu/ExpandedModelDetailsView.swift:13-28]()

---

### Catalog & Deeplink System
The data layer is populated through two primary external interfaces: the curated remote catalog and the `llama://` protocol handler.

Title: "Deeplink Resolution Flow"
```mermaid
sequenceDiagram
    participant U as User
    participant DH as DeeplinkHandler
    participant R as HFRepoResolver
    participant M as Model Struct

    U->>DH: Click llama:// link
    DH->>R: Resolve {org}/{repo}
    R->>R: Query HF API for GGUFs
    R->>R: Select best Quantization
    R->>M: Instantiate Model(id, urls, ...)
    M-->>U: Display in Download Queue
```
**Sources:** [Llama/Models/Model.swift:29-32](), [Llama/Models/ResolvedPaths.swift:37-45]()

*   **Remote Catalog**: Fetches featured models and organizes them into a hierarchy of Family, Size, and Build.
*   **Deeplink Resolution**: Handles the `llama://` scheme to resolve Hugging Face repositories into downloadable `Model` objects.
*   **Quantization Selection**: Logic to automatically pick the optimal `.gguf` file based on the user's hardware.

For details on the remote catalog, URL scheme handling, and state transitions, see **[Catalog & Deeplink System](#3.3)**.

**Sources:** [Llama/Models/Model.swift:29-35](), [Llama/Models/ResolvedPaths.swift:37-53]()

---

# Page: Model Identity & Data Structure

# Model Identity & Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Deeplinks/DeeplinkHandler.swift](Llama/Deeplinks/DeeplinkHandler.swift)
- [Llama/Models/DraftHead.swift](Llama/Models/DraftHead.swift)
- [Llama/Models/Model+Placeholder.swift](Llama/Models/Model+Placeholder.swift)
- [Llama/Models/Model.swift](Llama/Models/Model.swift)
- [Llama/Models/SimulatedModels.swift](Llama/Models/SimulatedModels.swift)

</details>



The `Model` struct is the primary data entity representing an AI model within the application. It serves as a unified representation for both installed models (discovered via Hugging Face cache scans) and installable placeholders (derived from deeplink resolutions) [Llama/Models/Model.swift:3-7](). 

---

## Purpose & Scope

This page documents how models are represented in memory, identified across distinct lifecycle states, and tracked via auxiliary files. It covers the `Model` struct schema, stable ID formatting (`makeId` and `idBase`), sidecar tracking including speculative-decoding `DraftHead` types, pre-download placeholders (`Model+Placeholder`), and debugging fixtures (`SimulatedModels`).

Sources: [Llama/Models/Model.swift:3-7](), [Llama/Models/DraftHead.swift:1-11](), [Llama/Models/SimulatedModels.swift:1-31]()

---

## The Model Struct & Core Fields

The `Model` struct stores metadata parsed from repository directory names and GGUF filenames. It conforms to `Identifiable` and `Codable` [Llama/Models/Model.swift:7-12]().

### Core Field Schema

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `String` | Stable model identifier: verbatim `{org}/{repo}:{TAG}` matching `llama-server`'s `-hf` shorthand [Llama/Models/Model.swift:8-12](). |
| `ctxWindow` | `Int` | Maximum context length in tokens (default `131,072`) [Llama/Models/Model.swift:13-15, 64](). |
| `fileSize` | `Int64` | Total bytes on disk for main weights, shards, and projectors [Llama/Models/Model.swift:16-17](). |
| `ctxBytesPer1kTokens` | `Int` | Estimated KV-cache footprint for 1k tokens (`0` = pending, `-1` = failed, `>0` = measured) [Llama/Models/Model.swift:18-20](). |
| `residentBytes` | `Int` | Measured resident weight memory from `MemProfile`. Falls back to `fileSize * overheadMultiplier` when `0` [Llama/Models/Model.swift:21-25](). |
| `downloadUrl` | `URL` | Remote main GGUF URL (set to `file://` for sideloaded local scans) [Llama/Models/Model.swift:26-29](). |
| `additionalParts` | `[URL]?` | Shard URLs for multi-part GGUFs (e.g., `00002-of-00003.gguf`) [Llama/Models/Model.swift:30-32](). |
| `mmprojUrl` | `URL?` | Vision projection sidecar URL (`mmproj.gguf`) [Llama/Models/Model.swift:33-35](). |
| `draftUrl` | `URL?` | Speculative decoding draft head sidecar URL (`dflash-….gguf` or `mtp-….gguf`) [Llama/Models/Model.swift:36-41](). |
| `scannedDraftHead` | `DraftHead?` | Draft head found on disk during cache scan (embedded MTP or quant-matched sidecar) [Llama/Models/Model.swift:42-47](). |
| `scannedMediaInputs` | `MediaInputs?` | Media inputs read from projector header by cache scan [Llama/Models/Model.swift:48-53](). |
| `kind` | `ModelKind` | Serving category (`.chat`, decision, or embedding) [Llama/Models/Model.swift:54-60](). |

### Robust Codable Decoding
To maintain backwards compatibility with older app versions, the custom `init(from decoder:)` decoder gracefully handles missing or legacy keys. For instance, legacy placeholders storing sidecars under `mtpUrl` are mapped onto `draftUrl`, and optional new fields default safely if absent [Llama/Models/Model.swift:94-115]().

Sources: [Llama/Models/Model.swift:7-115]()

---

## Model Identity System (`makeId` & `idBase`)

Identity is centered around a stable `id` string that matches `llama-server`'s `-hf` shorthand without lowercasing, dropping organizations, or stripping `-GGUF` suffixes [Llama/Models/Model.swift:8-12, 122-127]().

*   **`makeId(org:repo:tag:)`**: Combines the org, repo, and quant tag into the canonical stable identifier string (`"{org}/{repo}:{TAG}"`) [Llama/Models/Model.swift:128-130]().
*   **`makeId(orgSlashRepo:tag:)`**: Overload accepting a combined `{org}/{repo}` string, typically parsed from deeplinks [Llama/Models/Model.swift:132-135]().

Sources: [Llama/Models/Model.swift:122-135]()

---

## Sidecar Tracking & `DraftHead`

Models track auxiliary files via dedicated URL properties and the `DraftHead` enumeration.

### Auxiliary Sidecars
*   **`mmprojUrl`**: Tracks vision projector files. Attached during deeplink resolution or discovered during cache scans [Llama/Models/Model.swift:33-35, 50-52]().
*   **`draftUrl`**: Tracks pre-download or explicitly supplied speculative decoding sidecars [Llama/Models/Model.swift:36-41]().

### The `DraftHead` Enum
`DraftHead` represents speculative-decoding heads that draft tokens cheaply for verification by `llama-server` [Llama/Models/Model.swift:42-47](), [Llama/Models/DraftHead.swift:3-10]().

*   **Cases**: `.mtp` (Multi-Token Prediction) and `.dflash` (Block-Diffusion Drafting) [Llama/Models/DraftHead.swift:11-15]().
*   **Preference Order**: `DraftHead.preferenceOrder` prioritizes `.dflash` over `.mtp` (`[.dflash, .mtp]`) due to benchmark performance advantages [Llama/Models/DraftHead.swift:17-21]().
*   **Sidecar Prefixes & Server Parameters**:
    *   `sidecarPrefix`: Maps `.mtp` to `"mtp-"` and `.dflash` to `"dflash-"` [Llama/Models/DraftHead.swift:26-31]().
    *   `specType`: Maps to server CLI arguments `"draft-mtp"` or `"draft-dflash"` [Llama/Models/DraftHead.swift:43-49]().
    *   `draftNMax`: Caps max drafted tokens per step (`3` for MTP, `7` for DFlash) [Llama/Models/DraftHead.swift:55-60]().

Sources: [Llama/Models/Model.swift:33-53](), [Llama/Models/DraftHead.swift:3-69]()

---

## Pre-Download Placeholders & Simulated Models

### Pre-Download Placeholders (`Model+Placeholder.swift`)
When an installation is triggered via a `llama://` deeplink or the UI catalog, `Model.placeholderForDownload(modelId:mainUrl:additionalParts:mmprojUrl:draftUrl:fileSize:)` constructs an initial `Model` entry [Llama/Deeplinks/DeeplinkHandler.swift:81-87](), [Llama/Models/Model+Placeholder.swift:10-26](). This mirrors post-install cache entries with `ctxBytesPer1kTokens = 0` so list rendering and progress tracking function seamlessly before files hit disk [Llama/Models/Model+Placeholder.swift:5-9]().

### Debug Simulation (`SimulatedModels.swift`)
For development and UI testing without downloading weights, `SimulatedModels` provides a hand-curated array of model instances (`SimulatedModels.all`) [Llama/Models/SimulatedModels.swift:8-16, 37-104](). When `simulateModels` user default is active (`defaults write app.llama.Llama.dev simulateModels -bool YES`), `ModelManager` bypasses cache scans and injects these simulated fixtures [Llama/Models/SimulatedModels.swift:17-31]().

Sources: [Llama/Deeplinks/DeeplinkHandler.swift:81-87](), [Llama/Models/Model+Placeholder.swift:1-27](), [Llama/Models/SimulatedModels.swift:1-131]()

---

## Data Flow: Model Identity Convergence

The following diagram bridges the Natural Language / Remote URL space to internal code entities during model discovery and placeholder initialization.

**Model Identity Convergence Flow**
```mermaid
graph TD
    subgraph "Natural Language and Remote Space"
        URL["llama://install?repo=org/repo&quant=Q4_K_M"]
        HF["HF Hub Directory: models--org--repo"]
    end

    subgraph "Code Entity Space"
        LURL["LlamaURL.parse()"]
        Resolver["HFRepoResolver.resolve()"]
        Cache["HFCache.scan()"]
        
        M_PH["Model.placeholderForDownload()"]
        M_SCAN["HFCache.buildSideloadedEntry()"]
        
        ID_GEN["Model.makeId()"]
        M_STRUCT["Model Struct Instance"]
    end

    URL --> LURL
    LURL --> Resolver
    Resolver --> M_PH
    HF --> Cache
    Cache --> M_SCAN
    
    M_PH --> ID_GEN
    M_SCAN --> ID_GEN
    ID_GEN --> M_STRUCT
```
Sources: [Llama/Deeplinks/DeeplinkHandler.swift:21-87](), [Llama/Models/Model+Placeholder.swift:10-26](), [Llama/Models/Model.swift:122-135]()

---

# Page: Memory Compatibility & Context Tiers

# Memory Compatibility & Context Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/ExpandedModelDetailsView.swift](Llama/Menu/ExpandedModelDetailsView.swift)
- [Llama/Menu/SeparatorView.swift](Llama/Menu/SeparatorView.swift)
- [Llama/Models/ContextTier.swift](Llama/Models/ContextTier.swift)
- [Llama/Models/Model+Compatibility.swift](Llama/Models/Model+Compatibility.swift)
- [Llama/Models/ResolvedPaths.swift](Llama/Models/ResolvedPaths.swift)
- [Llama/System/SystemMemory.swift](Llama/System/SystemMemory.swift)

</details>



The memory budgeting system determines whether a model can safely execute on the host hardware without triggering excessive paging or causing system instability. It calculates a dynamic budget by evaluating both Metal's GPU working set and physical RAM constraints, then measures models against this budget across discrete context length tiers.

Sources: `[Llama/Models/Model+Compatibility.swift:1-153]()`, `[Llama/System/SystemMemory.swift:1-55]()`

## Memory Budgeting Logic

The application evaluates `deviceMemoryBudgetMb` [Llama/Models/Model+Compatibility.swift:53-60]() by bounding two independent resource constraints: the GPU working set and physical RAM minus an operating system floor.

### Key Budget Constants and Components
*   **`workingSet`**: Retrieved via `MTLCreateSystemDefaultDevice().recommendedMaxWorkingSetSize` [Llama/System/SystemMemory.swift:21-43](), exposed as `SystemMemory.gpuWorkingSetMb` [Llama/System/SystemMemory.swift:46-46](). Apple sets this dynamically (~75% of RAM on smaller Macs, up to 84% on large configurations).
*   **`fitSlackMb`**: A `1024` MB margin held back from the GPU working set to absorb allocation rounding errors and transient spikes during model loading [Llama/Models/Model+Compatibility.swift:15-15]().
*   **`osFloorMb`**: A `4096` MB absolute floor of physical RAM reserved for macOS and other desktop applications [Llama/Models/Model+Compatibility.swift:23-23]().
*   **`useFullWorkingSet`**: An advanced user setting that bypasses `fitSlackMb`, allowing the GPU limb to consume the entire recommended working set [Llama/Models/Model+Compatibility.swift:43-58]().

### Budget Calculation Flow
The property `deviceMemoryBudgetMb` computes the final budget as follows [Llama/Models/Model+Compatibility.swift:53-60]():
1.  **RAM Limb**: `physicalMb - osFloorMb`
2.  **GPU Limb**: `UserSettings.useFullWorkingSet ? workingSetMb : workingSetMb - fitSlackMb`
3.  **Result**: `max(min(gpuLimbMb, ramLimbMb), 0)`

On constrained 8 GB Macs, the `osFloorMb` naturally becomes the binding limit because exceeding ~4 GB of model memory wedges the machine [Llama/Models/Model+Compatibility.swift:49-52]().

```mermaid
graph TD
    sys_ram["SystemMemory.memoryMb"] --> ram_limb["RAM Limb: physicalMb - osFloorMb"]
    sys_gpu["SystemMemory.gpuWorkingSetMb"] --> gpu_limb["GPU Limb: workingSetMb - fitSlackMb"]
    
    os_floor["Model.osFloorMb (4096)"] --> ram_limb
    slack["Model.fitSlackMb (1024)"] --> gpu_limb
    
    ram_limb --> budget["Model.deviceMemoryBudgetMb"]
    gpu_limb --> budget
    
    budget --> fit_target["Model.fitTargetMb"]
```
*Figure 1: Natural Language to Code Mapping for Budget Resolution.*

Sources: `[Llama/Models/Model+Compatibility.swift:1-68]()`, `[Llama/System/SystemMemory.swift:1-55]()`

## Context Tiers & Runtime Memory Estimation

Models are evaluated across standard context tiers defined in the `ContextTier` enumeration [Llama/Models/ContextTier.swift:5-32](). 

### `ContextTier` Enum
The enum defines discrete token lengths from `k4` (4,096 tokens) up to `k256` (262,144 tokens) [Llama/Models/ContextTier.swift:5-13](). Standard selectable UI tiers span up to `k128` [Llama/Models/ContextTier.swift:31-31]().

| Tier Case | Raw Value (Tokens) | Short Label | Use Case |
| :--- | :--- | :--- | :--- |
| `ContextTier.k4` | 4,096 | `"4k"` | Default chat, scripts [Llama/Models/ContextTier.swift:6]() |
| `ContextTier.k8` | 8,192 | `"8k"` | Extended context [Llama/Models/ContextTier.swift:7]() |
| `ContextTier.k16` | 16,384 | `"16k"` | Intermediate documents [Llama/Models/ContextTier.swift:8]() |
| `ContextTier.k32` | 32,768 | `"32k"` | Complex agents [Llama/Models/ContextTier.swift:9]() |
| `ContextTier.k64` | 65,536 | `"64k"` | Large context analysis [Llama/Models/ContextTier.swift:10]() |
| `ContextTier.k128` | 131,072 | `"128k"` | Codebases [Llama/Models/ContextTier.swift:11]() |
| `ContextTier.k256` | 262,144 | `"256k"` | Maximum tier [Llama/Models/ContextTier.swift:12]() |

### Runtime Memory Usage Calculation
The function `runtimeMemoryUsageMb(ctxWindowTokens:)` calculates total predicted memory consumption for any given tier [Llama/Models/Model+Compatibility.swift:92-102]():

$$\text{Total MB} = \text{weightMemoryMb} + \left( \frac{\text{ctxBytesPer1kTokens} \times \text{ctxWindowTokens}}{1,000 \times 1,048,576} \right)$$

*   **Weight Memory**: Prefers `residentBytes` measured by the `MemProfile` probe. If unavailable (e.g., pre-download placeholders), it falls back to `fileSize * weightOverheadMultiplier` (where `weightOverheadMultiplier = 1.05`) [Llama/Models/Model+Compatibility.swift:25-27, 115-121]().

Sources: `[Llama/Models/ContextTier.swift:1-32]()`, `[Llama/Models/Model+Compatibility.swift:92-121]()`

## MemProfile Probing & Compatibility Checks

Compatibility is verified via `isCompatible(ctxWindowTokens:)` and `compatibilityInfo(ctxWindowTokens:)` [Llama/Models/Model+Compatibility.swift:80-90, 124-126](). 

### Validation Rules
1.  **Minimum Window Check**: Models must support at least `compatibilityCtxWindowTokens` (4,096 tokens) [Llama/Models/Model+Compatibility.swift:9-12, 127-132]().
2.  **Native Maximum Check**: If the requested context tier exceeds the model's native `ctxWindow`, it is marked incompatible [Llama/Models/Model+Compatibility.swift:134-141]().
3.  **Budget Check**: The calculated `runtimeMemoryUsageMb` must not exceed `deviceMemoryBudgetMb`.

### Hardware Inversion Messaging
When a model exceeds the memory budget, `incompatibilitySummary()` performs "hardware inversion" — calculating what class of Mac would be required to run it and outputting actionable UI copy (e.g. requiring `16GB+ RAM`) [Llama/Models/Model+Compatibility.swift:86-90, 147-153]().

Sources: `[Llama/Models/Model+Compatibility.swift:80-153]()`

## UI Implementation: ExpandedModelDetailsView

The context length section is managed by `ExpandedModelDetailsView`, which renders a segmented picker pairing each tier label with its projected memory cost [Llama/Menu/ExpandedModelDetailsView.swift:5-28]().

```mermaid
graph LR
    subgraph "UI Component: ExpandedModelDetailsView"
        picker["NSStackView Picker Container"]
        seg["Segment Containers"]
        label["NSTextField (Tier Label)"]
        cost["NSTextField (Memory Cost)"]
    end

    subgraph "Code Entities"
        tiers["ContextTier.standardTiers"]
        calc["runtimeMemoryUsageMb()"]
        compat["Model.isCompatible()"]
        prefs["UserSettings.setEffectiveCtxTier()"]
    end

    picker -- "Iterates over" --> tiers
    seg -- "Displays output of" --> calc
    seg -- "Validates via" --> compat
    picker -- "Updates user pref" --> prefs
```
*Figure 2: UI-to-Code Mapping for ExpandedModelDetailsView Context Picker.*

### Picker States & Fallbacks
*   **Non-chat models**: Renders a fixed input limit line instead of a dynamic tier picker [Llama/Menu/ExpandedModelDetailsView.swift:111-141]().
*   **Estimation state**: Displays `"Estimating memory requirements..."` while `ctxBytesPer1kTokens == 0` [Llama/Menu/ExpandedModelDetailsView.swift:142-143]().
*   **User overrides**: Bypasses the picker if a manual `ctx-size` is enforced in `models.user.ini` [Llama/Models/Model+Compatibility.swift:121](), displaying an override message [Llama/Menu/ExpandedModelDetailsView.swift:147-155]().

Sources: `[Llama/Menu/ExpandedModelDetailsView.swift:1-155]`, `[Llama/Models/Model+Compatibility.swift:1-121]()`

## Summary of Constants

| Constant Name | Value | Code Pointer | Purpose |
| :--- | :--- | :--- | :--- |
| `compatibilityCtxWindowTokens` | `4,096` | `[Llama/Models/Model+Compatibility.swift:9-9]()` | Baseline context window required for compatibility evaluation. |
| `fitSlackMb` | `1,024 MB` | `[Llama/Models/Model+Compatibility.swift:15-15]()` | Margin held back in GPU working set for transient allocations. |
| `osFloorMb` | `4,096 MB` | `[Llama/Models/Model+Compatibility.swift:23-23]()` | Minimum physical RAM reserved for macOS operations. |
| `weightOverheadMultiplier` | `1.05` | `[Llama/Models/Model+Compatibility.swift:27-27]()` | 5% overhead multiplier applied to file size without a MemProfile. |

Sources: `[Llama/Models/Model+Compatibility.swift:1-30]()`

---

# Page: Catalog & Deeplink System

# Catalog & Deeplink System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/AppInfo.swift](Llama/AppInfo.swift)
- [Llama/Catalog/Catalog.swift](Llama/Catalog/Catalog.swift)
- [Llama/Deeplinks/DeeplinkHandler.swift](Llama/Deeplinks/DeeplinkHandler.swift)
- [Llama/Deeplinks/HFRepoResolver.swift](Llama/Deeplinks/HFRepoResolver.swift)
- [Llama/HF/GGUFQuant.swift](Llama/HF/GGUFQuant.swift)
- [Llama/HF/SidecarPicker.swift](Llama/HF/SidecarPicker.swift)
- [Llama/Menu/CatalogItemView.swift](Llama/Menu/CatalogItemView.swift)
- [Llama/Models/Model+Placeholder.swift](Llama/Models/Model+Placeholder.swift)
- [Llama/Models/SimulatedModels.swift](Llama/Models/SimulatedModels.swift)

</details>



The **Catalog & Deeplink System** provides the mechanism for users to discover and install models either through the in-app "Discover" section or via external `llama://` URLs. The system is designed to be lightweight, environment-agnostic, and highly resilient to network failures, integrating remote metadata parsing with local hardware budgeting.

---

## Remote Catalog

The application no longer ships with a hard-coded list of models. Instead, curation lives on the web at `llama.app`, which publishes a JSON endpoint consumed by the app to populate the "Discover" section [Llama/Catalog/Catalog.swift:6-11](). Outbound requests include a stable user-agent string derived from `AppInfo.userAgent` to ensure proper tracking and authentication compatibility [Llama/Catalog/Catalog.swift:104](), [Llama/AppInfo.swift:22-27]().

### Data Hierarchy
The catalog follows a three-tier hierarchy to represent remote model offerings:
1.  **Family**: A named release line (e.g., "Gemma 4") holding shared metadata and featured flags [Llama/Catalog/Catalog.swift:66-77]().
2.  **Size**: A parameter tier within a family (e.g., "Gemma 4 E4B") defining memory caps, vision/audio capabilities, and newcomer recommendations (`goodFirstModel`) [Llama/Catalog/Catalog.swift:50-64]().
3.  **Build**: A specific downloadable quantization of a size. It contains the Hugging Face repository path (`{org}/{repo}`) and estimated size label [Llama/Catalog/Catalog.swift:41-45]().

### Quantization Auto-Selection
The app performs mechanical (non-curatorial) selection to find the best build for the user's hardware:
*   **Budgeting**: The system queries `Model.deviceMemoryBudgetMb` [Llama/Catalog/Catalog.swift:116]().
*   **Resolution**: For each size, the app filters for builds where the estimated weight fits within the device budget [Llama/Catalog/Catalog.swift:134-143]().
*   **Best Fit**: It selects the highest-precision quant (the largest build within budget). Full-precision or top-listed builds win whenever they fit; lower quants are strictly fallbacks [Llama/Catalog/Catalog.swift:137-139]().

**Diagram: Catalog Resolution Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FeaturedFamily: 'Gemma'"] --> B["SizeTier: '4B'"]
        B --> C1["Build: Q8_0 (8GB)"]
        B --> C2["Build: Q4_K_M (5GB)"]
    end

    subgraph "CodeEntitySpace"
        D["Catalog.fetchFeatured()"] -- "HTTP GET (AppInfo.userAgent)" --> E["Catalog.endpoint"]
        E -- "JSON Decode" --> F["[Catalog.Family]"]
        F -- "filter(featured == true)" --> G["Featured Families"]
        G -- "picks(for:budgetMb:)" --> H["Catalog.Suggestion"]
        
        H -- "repo + quant" --> I["CatalogItemView"]
        I -- "onInstall closure" --> J["DeeplinkHandler.install()"]
    end

    C1 -. "Memory Check (deviceMemoryBudgetMb)" .-> H
    C2 -. "Fallback Selection" .-> H
```
Sources: [Llama/Catalog/Catalog.swift:25-30](), [Llama/Catalog/Catalog.swift:100-130](), [Llama/Catalog/Catalog.swift:134-143](), [Llama/Menu/CatalogItemView.swift:8-10](), [Llama/AppInfo.swift:22-27]()

---

## Deeplink System & URL Scheme

The `llama://` URL scheme allows external websites (like Hugging Face or the web catalog) to trigger model installations directly within the app.

### URL Scheme & Parsing
The app processes incoming Uniform Type Identifiers and custom schemes via `DeeplinkHandler`. Incoming URLs are parsed into a `LlamaURL` abstraction that extracts verbs (such as `.install`) and parameter payloads like repository identifiers and explicit quant labels [Llama/Deeplinks/DeeplinkHandler.swift:21-32]().

### Resolution Pipeline (`HFRepoResolver`)
When a deeplink or catalog installation is initiated, `HFRepoResolver.resolve` queries the live Hugging Face API to construct a concrete file set [Llama/Deeplinks/HFRepoResolver.swift:98-102]():
1.  **Upfront Validation**: Malformed explicit quants are rejected early via `GGUFQuant.parseLabel` [Llama/Deeplinks/HFRepoResolver.swift:106-108]().
2.  **Sibling Discovery**: Fetches repository siblings using the configured Hugging Face token (`HFAuth.token`) [Llama/Deeplinks/HFRepoResolver.swift:110]().
3.  **Main File Selection**: Selects the primary GGUF based on explicit quant matching or automated fallback heuristics constrained by `Model.deviceMemoryBudgetMb` [Llama/Deeplinks/HFRepoResolver.swift:118-121]().
4.  **Sidecar & Shard Expansion**: Expands sharded parts (`-00002-of-NNNNN.gguf`), resolves vision project sidecars (`mmproj`), and quant-matched speculative draft heads (`mtp-`, `dflash-`) via `SidecarPicker` [Llama/Deeplinks/HFRepoResolver.swift:124-126](), [Llama/HF/SidecarPicker.swift:48-70]().
5.  **Placeholder Creation**: Produces a `HFRepoResolver.Resolved` record, which is converted into a pre-download `Model` entity via `Model.placeholderForDownload` [Llama/Deeplinks/HFRepoResolver.swift:145-152](), [Llama/Models/Model+Placeholder.swift:10-26]().

**Diagram: Deeplink to Model Conversion**
```mermaid
graph LR
    subgraph "ExternalSpace"
        URL["llama://install?repo=ggml-org/Llama-3&quant=Q4_K_M"]
    end

    subgraph "DeeplinkDomain"
        DH["DeeplinkHandler.handle()"]
        HFR["HFRepoResolver.resolve()"]
        SP["SidecarPicker.bestSibling()"]
    end

    subgraph "ModelDomain"
        MP["Model.placeholderForDownload()"]
        MM["ModelManager.shared.downloadModel()"]
    end

    URL --> DH
    DH -- "repo, quant, token" --> HFR
    HFR -- "Expand Shards & mmproj/draft" --> SP
    SP -- "HFRepoResolver.Resolved" --> MP
    MP -- "Model (Placeholder)" --> MM
```
Sources: [Llama/Deeplinks/DeeplinkHandler.swift:21-32](), [Llama/Deeplinks/HFRepoResolver.swift:98-153](), [Llama/HF/SidecarPicker.swift:48-70](), [Llama/Models/Model+Placeholder.swift:10-26]()

---

## Quantization & Sidecar Selection Policies

Quantization parsing (`GGUFQuant`) maintains strict parity with `huggingface.js` to ensure round-trip compatibility between web UI emissions and Swift matching [Llama/HF/GGUFQuant.swift:10-19](). 

*   **Labels vs Tags**: A *label* retains HF prefixes (such as Unsloth's `UD-`) for filename/parameter matching, while a *tag* is canonicalized to `llama.cpp` naming conventions (`Q4_K_XL`) used in model identifiers [Llama/HF/GGUFQuant.swift:7-10](), [Llama/HF/GGUFQuant.swift:129-138]().
*   **Sidecar Rules**: `SidecarPicker` implements upstream `llama.cpp` sibling resolution (`find_best_sibling`), ensuring directory containment rules and quant-bit proximity determine the best `mmproj` or draft head (`mtp-`, `dflash-`) attachment [Llama/HF/SidecarPicker.swift:48-126]().

Sources: [Llama/HF/GGUFQuant.swift:1-152](), [Llama/HF/SidecarPicker.swift:1-133]()

---

## Error Handling & User Feedback

When resolution or download operations fail, `DeeplinkHandler` and `HFRepoResolver` categorize errors into user-actionable states (`HFRepoResolver.ResolveError`) [Llama/Deeplinks/HFRepoResolver.swift:41-94](). 

*   **Error Recovery**: Gated repositories prompt users to supply an HF token via Settings [Llama/Deeplinks/HFRepoResolver.swift:59-60](), [Llama/Deeplinks/HFRepoResolver.swift:76-77](). Oversized models provide detailed memory requirement breakdowns in recovery suggestions [Llama/Deeplinks/HFRepoResolver.swift:49-51](), [Llama/Deeplinks/HFRepoResolver.swift:80-89]().
*   **Notifications**: Background deeplink actions post `.LBShowMenuHint` notifications to present non-intrusive speech bubbles near the status bar icon if the menu is closed [Llama/Deeplinks/DeeplinkHandler.swift:29](), [Llama/Deeplinks/DeeplinkHandler.swift:104-107](). Foreground alerts use `ModalPresentation.showAlert` combined with `NSApp.activate(ignoringOtherApps: true)` to ensure correct presentation in accessory activation modes [Llama/Deeplinks/DeeplinkHandler.swift:109-114]().

Sources: [Llama/Deeplinks/HFRepoResolver.swift:41-94](), [Llama/Deeplinks/DeeplinkHandler.swift:29](), [Llama/Deeplinks/DeeplinkHandler.swift:104-115]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/MenuController.swift](Llama/Menu/MenuController.swift)
- [Llama/Settings/SettingsWindow.swift](Llama/Settings/SettingsWindow.swift)
- [Llama/Settings/UserSettings.swift](Llama/Settings/UserSettings.swift)
- [readme.md](readme.md)

</details>



The Llama for macOS user interface is designed to feel like a native utility, adhering to macOS human interface guidelines while providing deep control over local LLM execution. The architecture is split across multiple primary surfaces: a status bar menu for model management, a dedicated settings window for configuration, a floating global input panel for quick interactions, and an interactive API request builder playground.

### UI Architecture Overview

The UI layer follows a hybrid approach, utilizing **AppKit** for window management, status item rendering, and menu bar integration to ensure proper system behavior (such as non-activating panels and persistent menu items), while leveraging **SwiftUI** for complex view logic, forms, and layout structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UIMenu["Status Bar Menu"]
        UISettings["Settings Window"]
        UIPanel["Global Input Panel"]
        UIPlayground["API Request Builder Playground"]
    end

    subgraph "Code Entity Space"
        MC["MenuController\n[Llama/Menu/MenuController.swift:7-11]"]
        SWC["SettingsWindowController\n[Llama/Settings/SettingsWindow.swift:8-100]"]
        GIC["GlobalInputController\n[Llama/GlobalInput/GlobalInputController.swift]"]
        RB["RequestBuilder\n[Llama/Playground/RequestBuilder.swift]"]
    end

    UIMenu --> MC
    UISettings --> SWC
    UIPanel --> GIC
    UIPlayground --> RB

    subgraph "View Layout Layers"
        MC -->|Manages| Menu["NSMenu (AppKit)"]
        SWC -->|Hosts| SV["SettingsView / SettingsSidebar (SwiftUI)"]
        GIC -->|Hosts| CV["CaptureView / CapturePanel (SwiftUI/AppKit)"]
    end
```
**Sources:** [Llama/Menu/MenuController.swift:7-11](), [Llama/Settings/SettingsWindow.swift:8-100]()

---

### Status Bar Menu (#4.1)

The `MenuController` [Llama/Menu/MenuController.swift:7-11]() serves as the primary entry point for the application. It manages an `NSStatusItem` [Llama/Menu/MenuController.swift:8-8]() and dynamically constructs an `NSMenu` based on the state of the `ModelManager` and `LlamaServer`. 

The status bar icon reflects server states (idle, loading, loaded) via alpha transparency [Llama/Menu/MenuController.swift:150-154]() and features dynamic badging for active downloads or unseen completions [Llama/Menu/MenuController.swift:156-160](). It supports progressive disclosure, collapsing long lists of installed models and offering a drill-down into detailed model pages via `selectedModelId` [Llama/Menu/MenuController.swift:16-19]().

For details on menu construction, notification-driven rebuilds, header/footer views, and navigation state, see **[Status Bar Menu](#4.1)**.

**Sources:** [Llama/Menu/MenuController.swift:7-160]()

---

### Model Row Views (#4.2)

Individual items within the status bar menu and model lists are rendered using specialized AppKit and SwiftUI views that handle complex interactions, metadata display, progress feedback, and action states.

| Component | Responsibility |
| :--- | :--- |
| `ModelItemView` | Renders installed models with state-driven layouts, trailing glyph grammar, and cancel transitions. |
| `CatalogItemView` | Renders suggested models from the remote catalog for one-click discovery. |
| `ExpandedModelDetailsView` | Provides context-tier selection and advanced model parameters. |
| `IconView` | Manages chip states, icon assets, and fill layer animations. |

For details on gesture conflicts, layout states, and error view handling, see **[Model Row Views](#4.2)**.

**Sources:** [Llama/Menu/MenuController.swift:7-11]()

---

### Layout, Theme & Shared UI Primitives (#4.3)

Visual consistency across the application is maintained by a centralized theme system and layout primitives. The theme engine provides dynamic colors tuned to match native macOS system menus, typography helpers for primary and secondary labels, and SF Symbol utilities.

Shared UI primitives include standardized item view base classes, section headers, separator views, disclosure rows, and layout constants designed to fit neatly inside compact AppKit popups and menus.

For details on theme variables, constants, and debugging extensions, see **[Layout, Theme & Shared UI Primitives](#4.3)**.

**Sources:** [Llama/Menu/MenuController.swift:7-11]()

---

### Settings Window (#4.4)

The settings interface is managed by `SettingsWindowController` [Llama/Settings/SettingsWindow.swift:8-10]() using a split-view layout with a sidebar and dedicated tab panels (General, Network, Chat, Aliases, and Advanced). 

The controller manages window activation policies (`NSApp.setActivationPolicy` transitions between `.regular` when open and `.accessory` when closed) [Llama/Settings/SettingsWindow.swift:79-99](). Preferences are persisted via `UserSettings` [Llama/Settings/UserSettings.swift:3-4](), supporting options like network binding modes, auto-launch behavior, and custom server arguments.

For details on form bindings, syntax-highlighted server command sheets, and token configuration, see **[Settings Window](#4.4)**.

**Sources:** [Llama/Settings/SettingsWindow.swift:3-100](), [Llama/Settings/UserSettings.swift:3-10]()

---

### Global Input Panel (#4.5)

The Global Input Panel provides a Spotlight-style interface (`CapturePanel` and `CaptureView`) for quick text generation and model interaction across full-screen macOS apps without stealing application focus.

```mermaid
graph LR
    subgraph "Orchestration"
        GIC["GlobalInputController"]
        CP["CapturePanel (NSPanel)"]
        CV["CaptureView (SwiftUI)"]
    end

    GIC -->|Initializes| CP
    CP -->|Hosts| CV
    CV -->|Triggers| Action["ModelActionHandler"]
    Action -->|Submits to| WebUI["WebUI / Local API Server"]
```

The panel uses global hotkey registration (`GlobalHotkey`) and dynamic height reporting to adapt as users switch model targets or enter prompt cards.

For details on hotkey listeners, shortcut recorders, and the WebUI submission flow, see **[Global Input Panel](#4.5)**.

**Sources:** [Llama/Settings/UserSettings.swift:140-159]()

---

### API Request Builder Playground (#4.6)

The Request Builder playground allows developers and power users to test model endpoints interactively. It stages a local HTML interface (`RequestBuilder.html`), injects `LLAMA_CONFIG` parameters, and dynamically constructs payloads for OpenAI-compatible Chat, Responses, and Anthropic API formats.

It also generates code snippets in multiple languages (`curl`, Python, JavaScript) and handles agent-mode CORS caveats alongside `SafariWebApp` launching.

For details on payload generation and playground staging, see **[API Request Builder Playground](#4.6)**.

**Sources:** [readme.md:38-57]()

---

# Page: Status Bar Menu

# Status Bar Menu

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/FooterView.swift](Llama/Menu/FooterView.swift)
- [Llama/Menu/HeaderView.swift](Llama/Menu/HeaderView.swift)
- [Llama/Menu/HintPopover.swift](Llama/Menu/HintPopover.swift)
- [Llama/Menu/ItemView.swift](Llama/Menu/ItemView.swift)
- [Llama/Menu/MenuController.swift](Llama/Menu/MenuController.swift)
- [Llama/System/SafariWebApp.swift](Llama/System/SafariWebApp.swift)

</details>



## Purpose and Scope
This page details the implementation of the **Status Bar Menu** subsystem in Llama for macOS. It covers the `MenuController` architecture, menu construction pipelines, notification-driven state synchronization, status icon badging (`badgedTemplate`), progressive disclosure for installed models, model page drill-downs, header/footer components, speech-bubble hints (`HintPopover`), and web chat routing via `SafariWebApp`.

---

## MenuController Architecture & Lifecycle

`MenuController` is a `@MainActor`-bound class implementing `NSMenuDelegate` that coordinates the status item (`NSStatusItem`), background notification observers, and dynamic menu generation [Llama/Menu/MenuController.swift:6-7](). 

### State Properties and Observers
`MenuController` tracks multiple operational flags to manage menu interactions and rendering states without persisting volatile UI preferences across launches [Llama/Menu/MenuController.swift:16-70]():
- `selectedModelId`: Identifies the installed model whose drill-down detail page currently replaces the main model list [Llama/Menu/MenuController.swift:19]().
- `isInstalledListExpanded`: Tracks whether the Installed section shows all cached models or a collapsed subset [Llama/Menu/MenuController.swift:23]().
- `discoverSuggestions`: Holds remote catalog suggestions fetched asynchronously from `Catalog.fetchFeatured()` [Llama/Menu/MenuController.swift:38-41]().
- `hasUnseenCompletion`: Marks background downloads that finished while the menu was closed, driving the checkmark badge [Llama/Menu/MenuController.swift:57]().
- `appliedIcon`: Caches the last applied `(symbol, dim)` tuple to avoid redundant icon redraws on high-frequency progress ticks [Llama/Menu/MenuController.swift:66]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    A["MenuController.init"] --> B["MenuController.configureStatusItem"]
    A --> C["MenuController.setupObservers"]
    A --> D["MenuController.loadDiscoverSuggestions"]
    E["MenuController.openMenu"] --> F["MenuController.performOpenMenu"]
    end

    subgraph "Natural Language Space"
    H1["App Launch & Boot"] --> H2["Initialize Status Item & NSMenu"]
    H2 --> H3["Register Notification Observers"]
    H3 --> H4["Fetch Featured Catalog Items"]
    end

    H1 -.-> A
    H4 -.-> D
```
**Sources:** [Llama/Menu/MenuController.swift:6-80]()

---

## Status Bar Icon & Badging (`badgedTemplate`)

The status bar icon reflects server activity, load status, and background download completion via transparency and SF Symbol badging [Llama/Menu/MenuController.swift:151-169]().

### Opacity and Badge Rules
1. **Opacity (`statusIconDimAlpha`)**: Resolves to `1.0` when any model is loaded (`server.isAnyModelLoaded`), `0.7` while loading (`server.isAnyModelLoading`), and `0.4` when idle [Llama/Menu/MenuController.swift:150-154]().
2. **Badging (`statusBadgeSymbol`)**: Active downloads (`arrow.down`) take priority over unseen completions (`checkmark` via `hasUnseenCompletion`) [Llama/Menu/MenuController.swift:158-160]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    S1["MenuController.statusIconDimAlpha"] --> S3["MenuController.updateStatusIcon"]
    S2["MenuController.statusBadgeSymbol"] --> S3
    S3 --> S4["NSStatusItem.button?.image"]
    end

    subgraph "Natural Language Space"
    N1["Server Load State"] --> N2["Compute Alpha (0.4 - 1.0)"]
    N2 --> N4["Render Badged Template Icon"]
    N3["Download / Completion State"] --> N3A["Checkmark or Down Arrow"]
    N3A --> N4
    end

    N2 -.-> S1
    N3A -.-> S2
```
**Sources:** [Llama/Menu/MenuController.swift:150-169]()

---

## Navigation, Progressive Disclosure & Model Page Drill-Down

The menu layout organizes items into logical sections that adapt to user interaction and data updates.

### Progressive Disclosure & Drill-down Mechanics
- **Installed Section**: Displays local models. If the list exceeds the default collapsed threshold, a `DisclosureRow` lets users expand the list [Llama/Menu/MenuController.swift:21-23]().
- **Model Page Drill-Down**: Selecting an installed model assigns its identifier to `selectedModelId`, causing the menu construction pipeline to render the detailed configuration view instead of the primary list [Llama/Menu/MenuController.swift:17-19]().
- **Cleanup on Close**: Both `selectedModelId` and `isInstalledListExpanded` reset when the menu closes, ensuring every fresh open starts at the root state [Llama/Menu/MenuController.swift:18-22]().

```mermaid
sequenceDiagram
    participant U as User
    participant MC as MenuController
    participant MM as ModelManager
    participant LS as LlamaServer

    U->>MC: Click Status Item (menuWillOpen)
    MC->>MC: Set isMenuOpen = true, clear hasUnseenCompletion
    U->>MC: Select Model Row
    MC->>MC: selectedModelId = model.id
    MC->>MC: rebuildMenuIfPossible()
    Note over MC: Menu switches to Model Page drill-down
    U->>MC: Click Back / Close Menu (menuDidClose)
    MC->>MC: Reset selectedModelId = nil, isInstalledListExpanded = false
```
**Sources:** [Llama/Menu/MenuController.swift:16-24]()

---

## HeaderView, FooterView & HintPopover

The menu uses specialized custom views subclassing `ItemView` [Llama/Menu/ItemView.swift:9-10]() to manage layout, hover states, and action dispatching.

### HeaderView
`HeaderView` displays the app title, endpoint status dot (`StatusDotView`), bind address, copy button, QR code toggle, and the chat link [Llama/Menu/HeaderView.swift:29-54](). When the server encounters binding errors, `HeaderView` swaps the chat link for a retry action label [Llama/Menu/HeaderView.swift:118-126]().

### FooterView
`FooterView` contains the app version identifier, active `llama.cpp` binary version and origin marker (`.managed`, `.brew`, or `.external`), check-for-updates trigger, settings access, and quit handler [Llama/Menu/FooterView.swift:3-100](). Buttons are rendered via the custom `FooterButton` subclass to handle borders and subtle highlight backgrounds manually [FooterButton] [Llama/Menu/FooterView.swift:114-146]().

### HintPopover
`HintPopover` provides temporary speech-bubble feedback anchored to the status bar icon (e.g., the initial `"Hello, I'm Llama"` greeting) [Llama/Menu/HintPopover.swift:3-10](). It automatically dismisses when the menu opens or when a global mouse click occurs outside its window bounds [Llama/Menu/HintPopover.swift:66-94]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    IV["ItemView"] --> HV["HeaderView"]
    IV --> FV["FooterView"]
    HP["HintPopover"] --> SI["NSStatusItem"]
    FV --> FB["FooterButton"]
    end

    subgraph "Natural Language Space"
    N1["Base Interactive Row"] --> N2["Header with Endpoint & Chat Action"]
    N1 --> N3["Footer with Version & Settings"]
    N4["Speech Bubble Notification"] --> N5["Anchored to Status Item"]
    end

    N1 -.-> IV
    N2 -.-> HV
    N3 -.-> FV
    N4 -.-> HP
```
**Sources:** [Llama/Menu/HeaderView.swift:29-54](), [Llama/Menu/FooterView.swift:3-146](), [Llama/Menu/HintPopover.swift:3-10](), [Llama/Menu/ItemView.swift:9-10]()

---

## WebUI & SafariWebApp Integration

To prevent chat links from defaulting to standard browser tabs when a dedicated Safari Web App (`Add to Dock`) has been installed, `SafariWebApp` inspects local application bundles and orchestrates targeted launches [Llama/System/SafariWebApp.swift:5-15]().

### Resolution and Delivery Flow
1. **App Detection**: Scans `~/Applications` for bundles matching the Safari Web App prefix (`com.apple.Safari.WebApp.`) and verifies start-URL matching [Llama/System/SafariWebApp.swift:22-124]().
2. **Foreground Activation**: Launches or activates the target web app bundle asynchronously via `NSWorkspace.shared.openApplication` [Llama/System/SafariWebApp.swift:133-140]().
3. **Query Delivery**: If the link includes query parameters (such as a model selection or prefilled prompt), it delivers the URL via open-URL workspace events so the web app navigates directly [Llama/System/SafariWebApp.swift:63-80]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    SW["SafariWebApp.open"] --> SA["SafariWebApp.installedApp"]
    SA --> SB["FileManager.default.contentsOfDirectory"]
    SW --> SC["NSWorkspace.shared.openApplication"]
    SW --> SD["NSWorkspace.shared.open"]
    end

    subgraph "Natural Language Space"
    L1["User Clicks Open Chat"] --> L2["Check for Installed Safari Web App"]
    L2 -- "Found" --> L3["Launch Web App & Deliver Query URL"]
    L2 -- "Not Found" --> L4["Fallback to Default Browser"]
    end

    L1 -.-> SW
    L3 -.-> SC
    L4 -.-> SD
```
**Sources:** [Llama/System/SafariWebApp.swift:5-124]()

---

# Page: Model Row Views

# Model Row Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/ActionItemView.swift](Llama/Menu/ActionItemView.swift)
- [Llama/Menu/BrowseModelsRow.swift](Llama/Menu/BrowseModelsRow.swift)
- [Llama/Menu/DisclosureRow.swift](Llama/Menu/DisclosureRow.swift)
- [Llama/Menu/EmptyInstalledRow.swift](Llama/Menu/EmptyInstalledRow.swift)
- [Llama/Menu/IconView.swift](Llama/Menu/IconView.swift)
- [Llama/Menu/Layout.swift](Llama/Menu/Layout.swift)
- [Llama/Menu/ModelItemView.swift](Llama/Menu/ModelItemView.swift)
- [Llama/Menu/ModelPageHeaderView.swift](Llama/Menu/ModelPageHeaderView.swift)

</details>



Model Row Views encompass the specialized `NSView` subclasses used to render interactive and informational items within the application's status bar menu and model detail pages. These views manage complex visual states, including download progress animations, gesture conflict resolution, inline action confirmations, and dynamic layout adjustments based on model metadata.

## ModelItemView

`ModelItemView` is the primary interactive component for installed or downloading models. It implements a state-driven layout that adapts to four primary visual states: **Downloading**, **Installed**, **Loading**, and **Running** [Llama/Menu/ModelItemView.swift:4-9]().

### Trailing Glyph Grammar
The view employs a specific grammar for trailing icons to communicate the outcome of a row click [Llama/Menu/ModelItemView.swift:11-18]():
*   **Installed Models**: Display a `chevron.right` [Llama/Menu/ModelItemView.swift:128-131](). Clicking navigates to the model's detail page.
*   **Downloading Models**: Display a `pause.circle` or `play.circle` [Llama/Menu/ModelItemView.swift:138-143](). Clicking toggles the download state.
*   **Cancel Action**: A hover-only "X" (`xmark`) glyph slides in to the left of the persistent state glyph [Llama/Menu/ModelItemView.swift:20-23](). This prevents the primary glyph column from shifting horizontally when the cancel button appears.

### Gesture Conflict Resolution
Because the entire row is a click target, but specialized actions like "Cancel" require distinct triggers, `ModelItemView` inherits from `ItemView` and implements `NSGestureRecognizerDelegate` to resolve pointer and click conflicts across subviews [Llama/Menu/ModelItemView.swift:24]().

```mermaid
graph TD
    A["ModelItemView.init"] --> B["Configure iconView"]
    A --> C["Configure cancelImageView"]
    A --> D["Configure chevronImageView / pausePlayImageView"]
    B --> E["setupLayout()"]
    C --> E
    D --> E
    E --> F["setupGestures()"]
```
Sources:
* [Llama/Menu/ModelItemView.swift:4-33]()
* [Llama/Menu/ModelItemView.swift:118-146]()

## IconView

`IconView` is a 28pt circular container that serves as the visual anchor for model rows, maintaining a 16pt centered icon [Llama/Menu/IconView.swift:3-4](). It handles state transitions from partial downloads to active server execution.

### Fill Layer Animation & Chip States
Progress is visualized by a `CALayer` named `fillLayer` that rises from the bottom of the circle [Llama/Menu/IconView.swift:34-35](). 
*   **Downloading**: The model icon's alpha is reduced to `0.45` [Llama/Menu/IconView.swift:22](). The `fillLayer` height scales proportionally with `downloadFraction` [Llama/Menu/IconView.swift:119-124]().
*   **Completion**: As `downloadFraction` reaches 1.0, the fill layer covers the entire circle, seamlessly integrating into the installed look [Llama/Menu/IconView.swift:8-14]().
*   **Active/Loading**: When a model is running, the background switches to `.controlAccentColor` and the icon tints to white [Llama/Menu/IconView.swift:158-160](). If loading, an `NSProgressIndicator` spinner replaces the icon [Llama/Menu/IconView.swift:152-154]().

Sources:
* [Llama/Menu/IconView.swift:3-35]()
* [Llama/Menu/IconView.swift:110-124]()
* [Llama/Menu/IconView.swift:143-162]()

## CatalogItemView

`CatalogItemView` renders suggestions in the "Discover" section. Unlike `ModelItemView`, it represents remote catalog entries not yet present in the local cache. It utilizes shared layout metrics and title formatting utilities to maintain visual harmony with installed items.

Sources:
* [Llama/Menu/CatalogItemView.swift]()

## ExpandedModelDetailsView

This view provides the context length tier picker on the model detail page, allowing users to select between different `ContextTier` levels while reflecting projected memory impacts dynamically [Llama/Menu/ExpandedModelDetailsView.swift:4-8](). It validates device memory budgets and updates local `UserSettings` on selection [Llama/Menu/ExpandedModelDetailsView.swift:7-8]().

Sources:
* [Llama/Menu/ExpandedModelDetailsView.swift:4-8]()

## ActionItemView

`ActionItemView` provides standardized rows for model-specific operations like "Chat", "Copy ID", and "Delete" [Llama/Menu/ActionItemView.swift:3-7]().

### Inline Confirmation Flow
To prevent accidental destructive actions, the view supports a two-step confirmation sequence [Llama/Menu/ActionItemView.swift:17-21]():
1.  **First Click**: Arms the row, swapping the label to `confirmTitle` (e.g., "Confirm Delete") [Llama/Menu/ActionItemView.swift:110-112]().
2.  **Second Click**: Executes the `onAction` closure [Llama/Menu/ActionItemView.swift:100-102]().
3.  **Auto-Disarm**: Automatically disarms and reverts to the original label if the user moves the pointer away or after a 3-second timeout window [Llama/Menu/ActionItemView.swift:113-131]().

Sources:
* [Llama/Menu/ActionItemView.swift:3-31]()
* [Llama/Menu/ActionItemView.swift:93-131]()

## ModelPageHeaderView

`ModelPageHeaderView` forms the title banner for model drill-down pages, showing the model name at `15pt semibold` scale alongside a live `statusDot` [Llama/Menu/ModelPageHeaderView.swift:4-13]().

*   **Status Dot Logic**: The dot is green if `server.isActive(model:)` is true, dimmed if `server.isLoading(model:)` is true, and hidden otherwise [Llama/Menu/ModelPageHeaderView.swift:79-87]().
*   **Static Nature**: `highlightEnabled` is overridden to `false` since the header is purely informational [Llama/Menu/ModelPageHeaderView.swift:55]().

Sources:
* [Llama/Menu/ModelPageHeaderView.swift:4-56]()
* [Llama/Menu/ModelPageHeaderView.swift:77-93]()

## Supplementary Row Views

The menu layout incorporates specialized utility rows to handle edge cases and secondary navigation:
*   **EmptyInstalledRow**: Occupies a 40pt row footprint with a dashed rounded outline (`CAShapeLayer`) and centered placeholder text ("No models yet") when the installed list is empty [Llama/Menu/EmptyInstalledRow.swift:3-10]().
*   **BrowseModelsRow**: Links to the web catalog using a grid icon (`square.grid.2x2`) and a trailing `arrow.up.forward` navigation glyph [Llama/Menu/BrowseModelsRow.swift:3-15]().
*   **DisclosureRow**: Provides a flush-left toggle (e.g., "Show more") with directional chevrons to collapse or expand long lists [Llama/Menu/DisclosureRow.swift:3-8]().

Sources:
* [Llama/Menu/EmptyInstalledRow.swift:3-10]()
* [Llama/Menu/BrowseModelsRow.swift:3-15]()
* [Llama/Menu/DisclosureRow.swift:3-8]()

## Visual Architecture Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""The model list row""]
        N2[""The progress circle""]
        N3[""The action button""]
    end

    subgraph "CodeEntitySpace"
        N1 --- C1["ModelItemView"]
        N2 --- C2["IconView"]
        N3 --- C3["ActionItemView"]
        
        C1 -->|contains| C2
        C1 -->|delegatesAction| M1["ModelActionHandler"]
        C2 -->|animatesFill| L1["fillLayer: CALayer"]
        C3 -->|managesConfirm| W1["disarmWorkItem: DispatchWorkItem"]
    end
```
Sources:
* [Llama/Menu/ModelItemView.swift:24]()
* [Llama/Menu/IconView.swift:34]()
* [Llama/Menu/ActionItemView.swift:23]()

---

# Page: Layout, Theme & Shared UI Primitives

# Layout, Theme & Shared UI Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Assets.xcassets/ModelLogos/meta.imageset/Contents.json](Llama/Assets.xcassets/ModelLogos/meta.imageset/Contents.json)
- [Llama/Assets.xcassets/ModelLogos/meta.imageset/meta.svg](Llama/Assets.xcassets/ModelLogos/meta.imageset/meta.svg)
- [Llama/Common/ModalPresentation.swift](Llama/Common/ModalPresentation.swift)
- [Llama/Common/ModelLogos.swift](Llama/Common/ModelLogos.swift)
- [Llama/Downloads/PartialWriter.swift](Llama/Downloads/PartialWriter.swift)
- [Llama/Menu/BrowseModelsRow.swift](Llama/Menu/BrowseModelsRow.swift)
- [Llama/Menu/DisclosureRow.swift](Llama/Menu/DisclosureRow.swift)
- [Llama/Menu/IconView.swift](Llama/Menu/IconView.swift)
- [Llama/Menu/Layout.swift](Llama/Menu/Layout.swift)
- [Llama/Menu/ModelActionHandler.swift](Llama/Menu/ModelActionHandler.swift)
- [Llama/Menu/NSView+Debug.swift](Llama/Menu/NSView+Debug.swift)
- [Llama/Menu/NavigationItems.swift](Llama/Menu/NavigationItems.swift)
- [Llama/Menu/SectionHeaderView.swift](Llama/Menu/SectionHeaderView.swift)
- [Llama/Menu/Theme.swift](Llama/Menu/Theme.swift)
- [Llama/Server/MemProfile.swift](Llama/Server/MemProfile.swift)

</details>



This page documents the foundational UI systems of Llama for macOS. It covers the centralized styling engine (`Theme`), layout orchestration (`Layout`), reusable primitives (`ItemView`, `IconView`, `SectionHeaderView`, `SeparatorView`, `DisclosureRow`, `BrowseModelsRow`), brand logo resolution (`ModelLogos`), and debugging extensions (`NSView+Debug`).

---

## Theme System

The `Theme` system provides a centralized source of truth for colors, fonts, and UI styling, ensuring consistency across the application while respecting macOS system appearances (Light/Dark mode) [Llama/Menu/Theme.swift:3-4]().

### Dynamic Colors
Instead of relying solely on system semantic colors, the app uses a custom `NSColor.dynamic` helper to provide predictable contrast across different backgrounds, such as highlighted menu rows [Llama/Menu/Theme.swift:9-51]().

| Color Constant | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `textPrimary` | Main content (e.g., model names) | 85% opacity Black/White [Llama/Menu/Theme.swift:9-12]() |
| `textSecondary` | Metadata and secondary labels | 45% opacity Black/White [Llama/Menu/Theme.swift:17-20]() |
| `textTertiary` | Dimmed metadata (e.g., tag segments) | 32% opacity Black/White [Llama/Menu/Theme.swift:24-27]() |
| `subtleBackground` | Visual grouping and highlights | 6% Black (Light) / 11% White (Dark) [Llama/Menu/Theme.swift:36-39]() |
| `pillTrack` | Background for segmented pickers | Tuned to match native button bezels [Llama/Menu/Theme.swift:57-60]() |
| `success` | Checkmarks and success states | Custom green for better light-mode contrast [Llama/Menu/Theme.swift:71-74]() |

Sources: [Llama/Menu/Theme.swift:1-88]()

### Typography & Label Factories
The `Theme` enum includes factories for creating pre-styled `NSTextField` labels to prevent duplication of font and color logic [Llama/Menu/Theme.swift:90-119]().

*   **`primaryLabel`**: 13pt system font with `textPrimary` color [Llama/Menu/Theme.swift:96-98]().
*   **`secondaryLabel`**: 11pt system font with `textPrimary` color [Llama/Menu/Theme.swift:102-104]().
*   **`tertiaryLabel`**: 11pt system font with `textSecondary` color [Llama/Menu/Theme.swift:108-110]().
*   **`secondaryTabular`**: 11pt monospaced digits, used for live-updating numeric readouts (e.g., download speed) to prevent layout jitter [Llama/Menu/Theme.swift:83-86]().

Additionally, `noTighteningParagraphStyle` disables letter-spacing tightening before truncation in attributed strings, overriding NSTextField defaults [Llama/Menu/Theme.swift:135-140]().

Sources: [Llama/Menu/Theme.swift:77-141]()

### SF Symbol & Asset Helpers
The system provides a `symbolImage(_:)` helper that attempts to resolve a name first as a system SF Symbol and then as a custom asset from the catalog [Llama/Menu/Theme.swift:151-153]().

Sources: [Llama/Menu/Theme.swift:143-158]()

---

## Layout Orchestration & Constants

The `Layout` utility manages shared constants and dynamic sizing for the status bar menu and custom rows [Llama/Menu/Layout.swift:3-4]().

### Dynamic Menu Width
The menu width is not fixed; it adjusts dynamically to fit the longest installed model title [Llama/Menu/Layout.swift:4-37]().

1.  **`baseMenuWidth` (300pt)**: The default starting width [Llama/Menu/Layout.swift:11]().
2.  **`maxMenuWidth` (400pt)**: A hard cap to prevent extremely long model IDs from stretching the menu across the screen [Llama/Menu/Layout.swift:14]().
3.  **`fitMenuWidth(toTitles:)`**: Measures provided `NSAttributedString` titles using a dummy `NSTextField` to account for cell padding and attachments, then sets the global `menuWidth` [Llama/Menu/Layout.swift:20-37]().

### Layout Constants & Helpers
| Constant / Helper | Value / Signature | Description |
| :--- | :--- | :--- |
| `outerHorizontalPadding` | 5pt | Space from menu edge to item background [Llama/Menu/Layout.swift:39]() |
| `innerHorizontalPadding` | 8pt | Space from background edge to internal content [Llama/Menu/Layout.swift:41]() |
| `verticalPadding` | 4pt | Vertical spacing within rows [Llama/Menu/Layout.swift:43]() |
| `uiIconSize` | 16pt | Size for standard glyphs (chevrons, cancel buttons) [Llama/Menu/Layout.swift:47]() |
| `iconViewSize` | 28pt | Size for circular model icon container [Llama/Menu/Layout.swift:49]() |
| `constrainToIconSize` | `(_ view: NSView, size: CGFloat)` | Constraints view to fixed width/height to prevent layout compression [Llama/Menu/Layout.swift:63-66]() |

Sources: [Llama/Menu/Layout.swift:1-67]()

### NSView & NSMenuItem Extensions
Common Auto Layout and styling tasks are abstracted into view extensions:
*   **`pinToSuperview`**: Activates constraints to all four edges with optional padding [Llama/Menu/Layout.swift:96-117]().
*   **`setHighlight`**: Applies the standard `subtleBackground` color and `cornerRadius` to a view's layer [Llama/Menu/Layout.swift:87-92]().
*   **`flexibleSpacer`**: Returns a view with low horizontal hugging priority to push other content to the edges [Llama/Menu/Layout.swift:79-83]().
*   **`NSMenuItem.viewItem`**: Wraps any `NSView` into a disabled `NSMenuItem` for custom rendering [Llama/Menu/Layout.swift:120-131]().

Sources: [Llama/Menu/Layout.swift:69-131]()

---

## Shared UI Primitives & Row Components

### IconView
`IconView` is a 28pt circular container that manages complex state transitions for model icons [Llama/Menu/IconView.swift:3-18]().

*   **Active State**: Blue background with a white icon [Llama/Menu/IconView.swift:158-160]().
*   **Loading State**: Hides the icon and displays an `NSProgressIndicator` spinner [Llama/Menu/IconView.swift:134-141]().
*   **Downloading State**: The icon is faded (`downloadingIconAlpha` = 0.45), and a `fillLayer` rises from the bottom based on `downloadFraction` [Llama/Menu/IconView.swift:110-124]().

Sources: [Llama/Menu/IconView.swift:1-160]()

### Specialized Rows (`BrowseModelsRow`, `DisclosureRow`)
*   **`BrowseModelsRow`**: A standalone row linking to the web catalog. Borrows model row grammar with a grid icon, two-line text, and an up-forward arrow glyph [Llama/Menu/BrowseModelsRow.swift:15-81]().
*   **`DisclosureRow`**: A flush-left row that toggles a collapsed list open or closed (e.g., "Show 14 more"), featuring a chevron that rotates based on the expanded state [Llama/Menu/DisclosureRow.swift:8-41]().

Sources: [Llama/Menu/BrowseModelsRow.swift:1-81](), [Llama/Menu/DisclosureRow.swift:1-41]()

---

## Assets & Debug Extensions

### ModelLogos
`ModelLogos` maps model family or brand names to logo assets in `Assets.xcassets/ModelLogos` [Llama/Common/ModelLogos.swift:3-7](). Without a curated catalog, the brand is inferred via keyword matching against strings parsed from model IDs or catalog entries [Llama/Common/ModelLogos.swift:8-41]().

Sources: [Llama/Common/ModelLogos.swift:1-42]()

### NSView+Debug Extensions
Debugging extensions facilitate visual hierarchy inspection and layout debugging in development builds.

Sources: [Llama/Menu/NSView+Debug.swift:1-20]()

---

## Data Flow & Entity Mapping

### Layout Measurement Flow
This diagram bridges natural language requirements to code entities involved in dynamic menu width calculations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MenuRebuildTrigger"] --> B["MeasureModelTitles"]
    end

    subgraph "CodeEntitySpace"
        B --> C["MenuController.rebuildMenu()"]
        C --> D["Layout.fitMenuWidth(toTitles:)"]
        D --> E["Theme.primaryLabel()"]
        D --> F["Layout.menuWidth"]
        F --> G["Layout.contentWidth"]
    end
```
Sources: [Llama/Menu/Layout.swift:9-37](), [Llama/Menu/Layout.swift:53-55]()

### Icon State Transitions
Associates visual states with internal properties of `IconView`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["IdleState"] --> V1["IconView"]
        S2["LoadingState"] --> V2["isLoading=true"]
        S3["DownloadingState"] --> V3["downloadFraction!=nil"]
        S4["ActiveState"] --> V4["isActive=true"]
    end

    subgraph "CodeEntitySpace"
        V1 --> I1["IconView.refresh()"]
        V2 --> I2["IconView.setLoading(_:)"]
        V3 --> I3["IconView.updateFillProgress()"]
        V4 --> I4["IconView.refresh()"]
    end
```
Sources: [Llama/Menu/IconView.swift:38-58](), [Llama/Menu/IconView.swift:110-124](), [Llama/Menu/IconView.swift:134-160]()

---

# Page: Settings Window

# Settings Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Models/ModelIdParser.swift](Llama/Models/ModelIdParser.swift)
- [Llama/Server/ModelAliases.swift](Llama/Server/ModelAliases.swift)
- [Llama/Server/UserModelOverrides.swift](Llama/Server/UserModelOverrides.swift)
- [Llama/Settings/AliasesSettingsView.swift](Llama/Settings/AliasesSettingsView.swift)
- [Llama/Settings/PressableStyle.swift](Llama/Settings/PressableStyle.swift)
- [Llama/Settings/ServerCommandHighlighter.swift](Llama/Settings/ServerCommandHighlighter.swift)
- [Llama/Settings/SettingsWindow.swift](Llama/Settings/SettingsWindow.swift)
- [Llama/Settings/UserSettings.swift](Llama/Settings/UserSettings.swift)
- [readme.md](readme.md)

</details>



The Settings Window provides a centralized interface for configuring the `Llama-macOS` application. It manages everything from model execution behavior (sleep idle time, agent mode) to system integration (launch at login, global hotkeys), API aliases, and advanced server configurations.

## 1. Window Management & Lifecycle

The settings window is managed by `SettingsWindowController`, an `@MainActor` class that bridges SwiftUI content with AppKit window management [Llama/Settings/SettingsWindow.swift:7-8](). This approach ensures the window behaves correctly for a menu-bar-only application, handling the transition between `NSApplication.ActivationPolicy.accessory` (no dock icon) and `.regular` (dock icon visible when settings are open) [Llama/Settings/SettingsWindow.swift:79-81, 98-100]().

### NSSplitViewController and Sidebar Layout
`SettingsWindowController` uses an AppKit `NSSplitViewController` rather than SwiftUI's `NavigationSplitView` to render a full-height sidebar that runs up under the titlebar with the traffic lights sitting on it, mirroring macOS System Settings [Llama/Settings/SettingsWindow.swift:45-52](). 
- **Sidebar Item**: Non-collapsible with a fixed width of `170` points, hosting `SettingsSidebar` [Llama/Settings/SettingsWindow.swift:34-38]().
- **Detail Item**: Hosts `SettingsView` [Llama/Settings/SettingsWindow.swift:41-42]().
- **Toolbar Integration**: An empty `NSToolbar` with an `NSTrackingSeparatorToolbarItem` links the sidebar divider to the titlebar area, ensuring visual continuity [Llassa/Settings/SettingsWindow.swift:63-71, 105-127]().

### Activation Flow
The following diagram illustrates the transition from a background menu app to a foreground settings window.

**Settings Activation Lifecycle**
```mermaid
sequenceDiagram
    participant App as "NSApp"
    participant SWC as "SettingsWindowController"
    participant Win as "NSWindow"
    participant View as "SettingsView"

    Note over SWC: "Listens for showSettings()"
    SWC->>App: "setActivationPolicy(.regular)"
    alt Window not created
        SWC->>View: "init()"
        SWC->>Win: "init(contentViewController: svc)"
        SWC->>Win: "center()"
    end
    SWC->>Win: "makeKeyAndOrderFront()"
    SWC->>App: "activate(ignoringOtherApps: true)"
    
    Note over Win: "User closes window"
    Win->>SWC: "windowWillClose()"
    SWC->>App: "setActivationPolicy(.accessory)"
```
Sources: [Llama/Settings/SettingsWindow.swift:24-101]()

---

## 2. Settings View & Configuration Tabs

`SettingsView` hosts structured SwiftUI forms corresponding to different sidebar tabs (General, Network, Chat, Aliases, Advanced) [Llama/Settings/SettingsWindow.swift:41](). 

### Key UI Primitives
- **`SettingRow`**: A custom layout component stacking a `title` and `description` in a leading column, with a top-aligned trailing control in a right column [Llama/Settings/SettingsWindow.swift:135-154]().
- **`SettingCaution`**: A conditional yellow warning glyph with secondary text used to alert users when a setting interacts negatively with another configuration [Llama/Settings/SettingsWindow.swift:172-180]().

Sources: [Llama/Settings/SettingsWindow.swift:135-180]()

---

## 3. UserSettings Persistence & Notification Bus

`UserSettings` acts as a centralized access point for simple persisted preferences backed by `UserDefaults.standard` [Llama/Settings/UserSettings.swift:3-60]().

### Key Persisted Properties
- **`hasSeenWelcome`**: Tracks whether the user has seen the welcome popover [Llama/Settings/UserSettings.swift:40, 62-69]().
- **`lastUsedModelId`**: Tracks recency of model execution via `modelLastUsedDates` dictionary [Llama/Settings/UserSettings.swift:52, 76-98]().
- **`globalInputShortcut`**: Stores Carbon key codes and modifiers for global capture panels, posting `.LBGlobalInputShortcutDidChange` upon change [Llama/Settings/UserSettings.swift:54, 140-159]().
- **`modelAliases`**: Persists user-defined API model mappings [Llama/Settings/UserSettings.swift:56, AliasesSettingsView.swift:14]().

### Data Flow: UI to Code Entities
The following diagram maps UI interactions to underlying configuration storage and system services.

**UI to Logic Mapping**
```mermaid
graph LR
    subgraph "UI Space (SettingsView)"
        T1["Toggle: Launch at Login"]
        P1["PillPicker: Sleep Idle"]
        S1["ShortcutRecorder: Global Input"]
        B1["Button: HF Cache Path"]
    end

    subgraph "Code Entity Space"
        LAL["LaunchAtLogin.setEnabled()"]
        US_SIT["UserSettings.sleepIdleTime"]
        US_GIS["UserSettings.globalInputShortcut"]
        US_HFC["UserSettings.hfCacheDirectory"]
        LS["LlamaServer"]
    end

    T1 --> LAL
    P1 --> US_SIT
    S1 --> US_GIS
    B1 --> US_HFC
    US_SIT -.-> LS
    US_HFC -.-> LS
```
Sources: [Llama/Settings/UserSettings.swift:4-160](), [Llama/Settings/SettingsWindow.swift:7-101]()

---

## 4. Sheets, Command Highlighting & Styles

### Server Command Highlighting
The advanced section previews the exact shell command used to launch `llama-server`. `ServerCommandHighlighter` provides appearance-adaptive syntax highlighting (`ServerCommandHighlighter.Colors`), tokenizing command strings into colored attributes for flags, env vars, subcommands, paths, and values [Llama/Settings/ServerCommandHighlighter.swift:6-148]().

### PressableStyle
`PressableStyle` is the app-wide button style for chrome-less clickables (text links, pill segments, icon buttons). It dims the label to `0.75` opacity on mouse-down to provide tactile feedback [Llama/Settings/PressableStyle.swift:8-17]().

Sources: [Llama/Settings/ServerCommandHighlighter.swift:6-148](), [Llama/Settings/PressableStyle.swift:8-17]()

---

## 5. Aliases Subsystem

The **Aliases** tab (`AliasesSettingsView`) allows users to map portable custom names (e.g., `"code"`, `"chat"`) to specific installed model IDs [Llama/Settings/AliasesSettingsView.swift:13-27]().

- **Validation**: `ModelAliases.validationError(for:replacing:)` ensures alias names contain only lowercase letters, digits, dots, dashes, or underscores, and do not collide with existing model names or user overrides [Llama/Server/ModelAliases.swift:33-64]().
- **Persistence**: Saved via `UserSettings.modelAliases`, which formats `--alias` arguments for `models.ini` [Llama/Settings/AliasesSettingsView.swift:129-132](), [Llama/Server/ModelAliases.swift:25-31]().

Sources: [Llama/Settings/AliasesSettingsView.swift:13-133](), [Llama/Server/ModelAliases.swift:11-125]()

---

# Page: Global Input Panel

# Global Input Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Assets.xcassets/MenuIcon.imageset/Contents.json](Llama/Assets.xcassets/MenuIcon.imageset/Contents.json)
- [Llama/Assets.xcassets/MenuIcon.imageset/MenuIcon.svg](Llama/Assets.xcassets/MenuIcon.imageset/MenuIcon.svg)
- [Llama/GlobalInput/CapturePanel.swift](Llama/GlobalInput/CapturePanel.swift)
- [Llama/GlobalInput/CaptureView.swift](Llama/GlobalInput/CaptureView.swift)
- [Llama/GlobalInput/GlobalHotkey.swift](Llama/GlobalInput/GlobalHotkey.swift)
- [Llama/GlobalInput/GlobalInputController.swift](Llama/GlobalInput/GlobalInputController.swift)
- [Llama/Settings/ShortcutRecorder.swift](Llama/Settings/ShortcutRecorder.swift)

</details>



The **Global Input Panel** provides a system-wide, Spotlight-style interface for capturing prompts and routing them to the local LLM. It is orchestrated by the `GlobalInputController` and leverages a specialized `NSPanel` to ensure a non-disruptive, overlay user experience.

## Orchestration and Lifecycle (`GlobalInputController`)

The `GlobalInputController` acts as the singleton central manager for the global input feature [Llama/GlobalInput/GlobalInputController.swift:12-14](). It handles global hotkey registration, panel lifecycle management, and prompt submission [Llama/GlobalInput/GlobalInputController.swift:12-16]().

### Presentation and Sorting Logic
When invoked via hotkey or script, `GlobalInputController.present()` prepares the model list:
1. **Model Discovery**: Fetches downloaded chat models (`Self.chatModels`) [Llama/GlobalInput/GlobalInputController.swift:71]() and parses them via `ModelIdParser` [Llama/GlobalInput/GlobalInputController.swift:77-83]().
2. **Recency Sorting**: Orders models by `UserSettings.modelLastUsed(for:)` so frequently used models appear first [Llama/GlobalInput/GlobalInputController.swift:90-94]().
3. **Panel Positioning**: Anchors the panel horizontally centered and aligned in the upper third of the main screen (`visibleFrame.height * 0.78`), matching standard launcher behaviors [Llama/GlobalInput/GlobalInputController.swift:149-156]().

### Natural Language Space to Code Entity Space: Hotkey Invocation

| Natural Language Concept | Code Entity Space |
| :--- | :--- |
| **System-wide Shortcut Registration** | `GlobalHotkey` [Llama/GlobalInput/GlobalHotkey.swift:15]() |
| **Hotkey Combo Binding** | `GlobalHotkey.Combo` [Llama/GlobalInput/GlobalHotkey.swift:18]() |
| **Main Feature Orchestrator** | `GlobalInputController` [Llama/GlobalInput/GlobalInputController.swift:12]() |
| **Floating Overlay Panel** | `CapturePanel` [Llama/GlobalInput/CapturePanel.swift:13]() |

```mermaid
sequenceDiagram
    participant OS as "macOS (Carbon Event Dispatcher)"
    participant GH as "GlobalHotkey"
    participant GIC as "GlobalInputController"
    participant CP as "CapturePanel"

    OS->>GH: "kEventHotKeyPressed"
    GH->>GIC: "handler()"
    GIC->>GIC: "toggle()"
    GIC->>GIC: "present()"
    GIC->>CP: "makeKeyAndOrderFront()"
    CP->>CP: "canBecomeKey = true"
```
**Sources:** [Llama/GlobalInput/GlobalInputController.swift:12-107](), [Llama/GlobalInput/GlobalHotkey.swift:15-106](), [Llama/GlobalInput/CapturePanel.swift:13-41]()

---

## CapturePanel (`NSPanel`)

`CapturePanel` is a subclass of `NSPanel` designed to mimic a transient system launcher [Llama/GlobalInput/CapturePanel.swift:13]().

| Property | Configuration | Purpose |
| :--- | :--- | :--- |
| `styleMask` | `[.borderless, .nonactivatingPanel]` | Prevents Llama from stealing app activation focus when invoked [Llama/GlobalInput/CapturePanel.swift:22](). |
| `level` | `.floating` | Keeps the panel above standard windows [Llama/GlobalInput/CapturePanel.swift:28](). |
| `collectionBehavior` | `[.canJoinAllSpaces, .fullScreenAuxiliary]` | Allows the panel to follow users into full-screen apps and across spaces [Llama/GlobalInput/CapturePanel.swift:29](). |
| `backgroundColor` | `.clear` / `isOpaque = false` | Enables custom translucent SwiftUI card rendering [Llama/GlobalInput/CapturePanel.swift:32-33](). |

The panel automatically dismisses itself upon losing key status (`resignKey()`) or receiving a cancel operation (`cancelOperation(_:)`) [Llama/GlobalInput/CapturePanel.swift:45-53]().

**Sources:** [Llama/GlobalInput/CapturePanel.swift:13-54]()

---

## CaptureView and Model Selector Cards (`CaptureView`)

`CaptureView` renders the SwiftUI user interface inside the `CapturePanel` using two distinct stacked cards [Llama/GlobalInput/CaptureView.swift:26, 81]().

### 1. Input Card
Always visible, containing the prompt text field (`TextField`) and the model footer chip (`footerChip`) indicating the current target model [Llama/GlobalInput/CaptureView.swift:84-110]().

### 2. Selector Card
Toggled via `⌘K`, it exposes a filter text field and a scrollable model list (`CaptureModel`) with arrow-key navigation (`onKeyPress`) and Esc-key handling to close the picker [Llama/GlobalInput/CaptureView.swift:114-148]().

### Natural Language Space to Code Entity Space: SwiftUI Layout Hierarchy

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CV["CaptureView"] --> IC["Input Card (VStack)"]
        CV --> SC["Selector Card (VStack)"]
        IC --> TF["TextField (prompt)"]
        IC --> FC["footerChip (currentModel)"]
        SC --> FF["filterField (TextField)"]
        SC --> ML["modelList (List)"]
        CV -- "onHeightChange" --> GIC["GlobalInputController"]
        GIC -- "resize()" --> CP["CapturePanel"]
    end
```
**Sources:** [Llama/GlobalInput/CaptureView.swift:26-148](), [Llama/GlobalInput/GlobalInputController.swift:128-163]()

---

## Global Hotkey Registration & ShortcutRecorder

System-wide hotkeys are managed via Carbon's `RegisterEventHotKey` API, avoiding the need for heavy package dependencies or Accessibility permissions [Llama/GlobalInput/GlobalHotkey.swift:6-11]().

### Implementation Details (`GlobalHotkey`)
* **Carbon Dispatch**: A single event handler catches `kEventHotKeyPressed` and routes to the appropriate instance using an `EventHotKeyID` lookup [Llama/GlobalInput/GlobalHotkey.swift:52-73]().
* **Weak References**: Instances are stored in a weak reference registry dictionary (`[UInt32: WeakRef]`) to prevent strong retain cycles and ensure proper unregistration during `deinit` [Llama/GlobalInput/GlobalHotkey.swift:34-42, 101-105]().

### Shortcut Recorder (`ShortcutRecorder`)
The settings interface uses `ShortcutRecorder` to capture user key combinations [Llama/Settings/ShortcutRecorder.swift:98](). It uses a local event monitor (`NSEvent.addLocalMonitorForEvents`) to intercept key presses and translates AppKit modifiers into Carbon-compatible modifier flags (`GlobalHotkey.Combo`) [Llama/Settings/ShortcutRecorder.swift:23-31, 147]().

**Sources:** [Llama/GlobalInput/GlobalHotkey.swift:15-106](), [Llama/Settings/ShortcutRecorder.swift:7-148]()

---

# Page: API Request Builder Playground

# API Request Builder Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Menu/HeaderView.swift](Llama/Menu/HeaderView.swift)
- [Llama/Menu/ItemView.swift](Llama/Menu/ItemView.swift)
- [Llama/Snippets/RequestBuilder.html](Llama/Snippets/RequestBuilder.html)
- [Llama/Snippets/RequestBuilder.swift](Llama/Snippets/RequestBuilder.swift)
- [Llama/System/SafariWebApp.swift](Llama/System/SafariWebApp.swift)

</details>



## Purpose and Scope

The API Request Builder Playground provides a web-based interface for composing, inspecting, and executing API requests against the local `llama-server` instance [Llama/Snippets/RequestBuilder.swift:4-17](). It enables developers to experiment with thinking parameters, streaming, structured outputs, vision/images, and tool calling, while instantly viewing live-updating code snippets for `curl`, Python, and JavaScript [Llama/Snippets/RequestBuilder.swift:4-6](). This page covers the staging architecture, `LLAMA_CONFIG` injection, CORS constraints under agent mode, and browser/Safari Web App routing.

Sources: `[Llama/Snippets/RequestBuilder.swift:4-17](), [Llama/Snippets/RequestBuilder.html:1-6]()`

---

## Staging Implementation and Configuration Injection

Because the request builder functions as a self-contained web page rather than an embedded native window, it is bundled as a static resource (`RequestBuilder.html`) and staged dynamically to disk before launching in the default browser [Llama/Snippets/RequestBuilder.swift:13-17]().

```
+------------------------------------+
| RequestBuilder                     | (RequestBuilder.swift)
| - stagePage(modelId:)              |
+------------------------------------+
                  |
                  v  Reads bundle resource
+------------------------------------+
| BundleResource                     | (RequestBuilder.html)
| - HTML/CSS/JS Playground Interface |
+------------------------------------+
                  |
                  v  Injects window.LLAMA_CONFIG
+------------------------------------+
| ServerConfig                       | (LlamaServer)
| - resolvedHost, port               |
+------------------------------------+
                  |
                  v  Writes file atomically
+------------------------------------+
| StagedOutput                       | (stagedPageURL)
| - ~/Library/Caches/.../            |
|   llama-build-request.html         |
+------------------------------------+
```

*Figure 1: Natural language to code entity mapping of the `RequestBuilder.stagePage` pipeline.*

To prevent accumulating transient files across repeated opens, the staged page targets a stable path in the temporary directory (`llama-build-request.html`), allowing the browser to reload an existing tab rather than opening a new one [RequestBuilder.swift:20-26](). 

The `stagePage(modelId:)` function performs the following sequence:
1. Locates and reads `RequestBuilder.html` from `Bundle.main` [RequestBuilder.swift:39-44]().
2. Resolves the server base URL using `LlamaServer.resolvedHost` and `LlamaServer.port` [RequestBuilder.swift:46]().
3. Serializes the configuration dictionary (`baseUrl` and `model`) into JSON to prevent injection vulnerabilities from model identifiers containing quotes [RequestBuilder.swift:47-51]().
4. Injects `window.LLAMA_CONFIG = { ... };` directly into the first `<script>` tag of the HTML document [RequestBuilder.swift:53-61]().
5. Writes the resulting string atomically to `stagedPageURL` [RequestBuilder.swift:63-68]().

Sources: `[Llama/Snippets/RequestBuilder.swift:20-71]()`

---

## Payload Building and Snippet Generation

The playground interface (`RequestBuilder.html`) provides interactive controls divided into structured sections [RequestBuilder.html:83-87](). It dynamically constructs request payloads conforming to OpenAI, Anthropic, or custom completion endpoint schemas depending on user selections [RequestBuilder.html:145-151]().

| Component / Section | Code / UI Element | Role & Wire Format Behavior |
|-------------------|-------------------|-----------------------------|
| **Endpoint Segments** | `.seg` [RequestBuilder.html:117-123]() | Switches between OpenAI-compatible chat completion, raw completion, and Anthropic message formats. |
| **Parameter Toggles** | `.toggle` [RequestBuilder.html:125-142]() | Dynamically enables/disables model-specific options (e.g., thinking budgets, image inputs, structured JSON schemas). |
| **Code Output View** | `.output` [RequestBuilder.html:87]() | Renders live syntax-highlighted code snippets for `curl`, Python (`openai` SDK / `requests`), and JavaScript (`fetch` / `@anthropic-ai/sdk`). |

When options are incompatible with a selected model, rows are dimmed and disabled with explanatory hints rather than hidden, preventing UI layout shifts and preserving feature discoverability [RequestBuilder.html:138-142]().

Sources: `[Llama/Snippets/RequestBuilder.html:83-151](), [Llama/Snippets/RequestBuilder.swift:4-6]()`

---

## Execution, CORS, and Agent Mode Caveats

Because the staged playground is opened via a `file://` URL, its execution origin is treated by browsers as opaque (`null`) [RequestBuilder.swift:31-34](). 

* **Default CORS Behavior**: Under default settings, `llama-server` accepts cross-origin requests from any origin, including the `null` origin sent by local files. This allows the playground to successfully fetch model lists and execute live test requests directly against the server [RequestBuilder.swift:31-35]().
* **Agent Mode Caveats**: When the application runs in agent mode (`--agent`), upstream restrictions narrow allowed CORS origins strictly to `localhost` (`--cors-origins localhost`) [RequestBuilder.swift:35-37](). Because a `file://` URL has an opaque `null` origin rather than `localhost`, direct API execution and model discovery fail inside the browser. In this state, the playground interface displays a warning message, though snippet copying remains fully functional [RequestBuilder.swift:35-37]().

Sources: `[Llama/Snippets/RequestBuilder.swift:31-37]()`

---

## Browser Integration and Safari Web App Launching

Interactions that launch external URLs or web views from menu items utilize shared utility methods defined in `ItemView` and `SafariWebApp` [ItemView.swift:93-116](), [SafariWebApp.swift:15-82]().

```
+------------------------------------+
| ItemView                           | (ItemView.swift)
| - openChat(_:)                     |
+------------------------------------+
                  |
                  v  Queries installed apps
+------------------------------------+
| SafariWebApp                       | (SafariWebApp.swift)
| - installedApp(for:)               |
+------------------------------------+
      |                              |
      | (App Found)                  | (No App Found)
      v                              v
+-----------------------+   +-----------------------+
| NSWorkspace           |   | DefaultBrowser        |
| - openApplication()   |   | - NSWorkspace.open()  |
+-----------------------+   +-----------------------+
```

*Figure 2: Natural language to code entity mapping of the chat and playground opening flow.*

When a user clicks a chat or playground link in the status bar menu, `ItemView` intercepts the action and manages menu dismissal [ItemView.swift:93-129](). Specifically:
* `openInBrowser(_:)` opens URLs asynchronously via `NSWorkspace.shared.open` to prevent main-thread hangs during cold browser launches, then immediately dismisses the menu without fade animations [ItemView.swift:97-105, 127-129]().
* `openChat(_:)` delegates to `SafariWebApp.open(_:)` to check if a Safari Web App ("Add to Dock", Safari 17+) is pinned to the server instance [ItemView.swift:110-116](), [SafariWebApp.swift:5-14](). If an installed web app matches the server host and port, it launches the application bundle and delivers URL queries (such as model selection parameters) as open-URL events [SafariWebApp.swift:54-82](). Otherwise, it falls back gracefully to `openInBrowser(_:)` [ItemView.swift:113-115](), [SafariWebApp.swift:66-68]().

Sources: `[Llama/Menu/ItemView.swift:93-129](), [Llama/System/SafariWebApp.swift:5-82]()`

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Formatters.swift](Llama/Common/Formatters.swift)
- [Llama/System/SystemMemory.swift](Llama/System/SystemMemory.swift)

</details>



The **Common Utilities** layer provides a shared foundation of formatting logic, system abstractions, and event bus definitions used throughout the Llama-macOS codebase. These utilities ensure consistency in how data is presented to the user and how different subsystems communicate.

### Overview of Utility Categories

The codebase divides utilities into two primary domains:

1.  **Presentation & Parsing**: Logic for converting raw model identifiers and byte counts into human-readable strings and UI "chips."
2.  **System & Environment**: Wrappers for macOS-specific APIs, memory management, and the application-wide notification bus.

### Data Flow: From Model ID to UI
The following diagram illustrates how raw model data is processed by the `ModelIdParser` and `Format` utilities before being rendered in the UI.

**Model Identity Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        A["'Unsloth Llama 3 8B Q4_K_M'"]
    end

    subgraph "Code Entity Space"
        B["Model ID String"] --> C["ModelIdParser.parse(_:)"]
        C --> D["Parsed Struct"]
        D --> E["Format.modelName(_:...)"]
        E --> F["NSAttributedString"]
        
        subgraph "Entities in [Llama/Models/ModelIdParser.swift:15-136]()"
            C
            D
        end
        
        subgraph "Entities in [Llama/Common/Formatters.swift:4-147]()"
            E
            G["Format.ChipStyle"]
        end
    end

    F --> A
```
Sources: [Llama/Common/Formatters.swift:4-147](), [Llama/Models/ModelIdParser.swift:15-136]()

---

### Memory Query and Hardware Abstraction Pipeline
The following diagram illustrates how natural-language hardware expectations map to concrete system calls and properties in `SystemMemory`.

**Memory Budgeting & Hardware Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (System Requirements)"
        NM["'Physical RAM & GPU Working Set'"]
    end

    subgraph "Code Entity Space"
        NM --> SM["SystemMemory"]
        SM --> SYS["sysctlbyname hw.memsize"]
        SM --> MTL["MTLCreateSystemDefaultDevice()"]
        MTL --> GWS["gpuWorkingSetBytes"]
        GWS --> MB["SystemMemory.gpuWorkingSetMb"]
        
        subgraph "Entities in [Llama/System/SystemMemory.swift:5-55]()"
            SM
            SYS
            MTL
            GWS
            MB
        end
    end
```
Sources: [Llama/System/SystemMemory.swift:5-55]()

---

### Core Utility Components

#### 1. Formatters & Parsing
The `Format` enum and `ModelIdParser` handle the visual identity of models. The parser decomposes standard Hugging Face identifiers into components like `org`, `name`, `params`, and `quant` [Llama/Models/ModelIdParser.swift:18-36](). The formatter then renders these as `NSAttributedString` objects, utilizing custom `ChipStyle` enums to draw metadata badges (e.g., squared boxes for parameter counts and rounded pills for quantization levels) [Llama/Common/Formatters.swift:85-88]().

*   **Key Logic**: Includes binary vs. decimal unit scaling. For example, `Format.tokens` uses binary units (1k = 1024) [Llama/Common/Formatters.swift:31-35](), while `Format.gigabytes` uses decimal units (1 GB = 1e9 bytes) to match network download conventions [Llama/Common/Formatters.swift:11-14]().
*   **For details, see [Formatters & Model ID Parser](#5.1).**
Sources: [Llama/Common/Formatters.swift:4-147](), [Llama/Models/ModelIdParser.swift:15-136]()

#### 2. System Utilities & Event Bus
System utilities provide access to hardware-level information and application-wide events. This includes monitoring GPU working sets via `SystemMemory.gpuWorkingSetMb`, physical RAM availability, and disk space [Llama/System/SystemMemory.swift:45-54](). 

*   **Notification Bus**: The `Notification.Name` extension defines the application's event-driven communication protocol. Major events include `LBServerStateDidChange`, `LBModelDownloadsDidChange`, and `LBShowGlobalInput` [Llama/Common/Notifications.swift:4-26]().
*   **Logging**: A centralized `Logging` enum defines the subsystem identifier used for OSLog, branching between production and development environments [Llama/Common/Logging.swift:3-9]().
*   **For details, see [System Utilities](#5.2).**
Sources: [Llama/System/SystemMemory.swift:5-55](), [Llama/Common/Notifications.swift:3-26](), [Llama/Common/Logging.swift:3-9]()

### Notification Inter-connectivity
This diagram shows how the `Notification.Name` extensions act as the glue between independent subsystems.

**Notification Event Bus**
```mermaid
graph LR
    subgraph "Subsystems"
        SVR["LlamaServer"]
        DL["ModelManager"]
        UI["MenuController"]
        INP["GlobalInputController"]
    end

    subgraph "Event Bus [Llama/Common/Notifications.swift:3-26]()"
        N1["LBServerStateDidChange"]
        N2["LBModelDownloadsDidChange"]
        N3["LBShowGlobalInput"]
        N4["LBModelDownloadDidComplete"]
    end

    SVR -- posts --> N1
    DL -- posts --> N2
    DL -- posts --> N4
    N1 -- triggers --> UI
    N2 -- triggers --> UI
    N4 -- triggers --> UI
    N3 -- triggers --> INP
```
Sources: [Llama/Common/Notifications.swift:3-26]()

---

### Child Pages
- **[Formatters & Model ID Parser](#5.1)**: Deep dive into string manipulation, unit scaling, and metadata chip rendering logic.
- **[System Utilities](#5.2)**: Detailed documentation on hardware monitoring, file system helpers, and the global notification registry.

---

# Page: Formatters & Model ID Parser

# Formatters & Model ID Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Formatters.swift](Llama/Common/Formatters.swift)
- [Llama/Models/ModelIdParser.swift](Llama/Models/ModelIdParser.swift)
- [Llama/Server/ModelAliases.swift](Llama/Server/ModelAliases.swift)
- [Llama/Server/UserModelOverrides.swift](Llama/Server/UserModelOverrides.swift)
- [Llama/Settings/AliasesSettingsView.swift](Llama/Settings/AliasesSettingsView.swift)

</details>



The `Format` utility and `ModelIdParser` subsystem provide standardized data transformation layers for converting raw model identifiers, byte counts, token lengths, and memory metrics into human-readable UI elements across menus, lists, and settings views [Llama/Common/Formatters.swift:4-76](), [Llama/Models/ModelIdParser.swift:3-15]().

## Model ID Parser

`ModelIdParser` decomposes a model identifier string structured as `{org}/{repo}:{TAG}` into a strongly typed `Parsed` representation [Llama/Models/ModelIdParser.swift:3-18](). This design mirrors the `llama.cpp` WebUI's `parseModelId` implementation to ensure visual consistency between the macOS client and the browser-based WebUI interface [Llama/Models/ModelIdParser.swift:3-8]().

### Decomposition Logic
The parser extracts five distinct components from the raw identifier string:
1. **Org**: The repository owner prefix (e.g., `"unsloth"`). If the extracted organization matches `defaultOrg` (`"ggml-org"`), `displayOrg` evaluates to `nil`, suppressing the prefix in the UI for clean presentation of canonical catalog models [Llama/Models/ModelIdParser.swift:19-21, 38-46, 52-52]().
2. **Name**: Repository name segments preceding the parameter count pivot, rejoined with hyphens (e.g., `"gemma-3"`) [Llama/Models/ModelIdParser.swift:22-25]().
3. **Params**: The parameter scale segment (e.g., `"7B"`, `"270M"`). Supports specialized MoE combined parameter notations like `"35B-A3B"` and effective-parameter prefixes (`"E2B"`, `"E4B"`) [Llama/Models/ModelIdParser.swift:26-28, 58-65, 120-131]().
4. **Quant**: The quantization tag following the colon delimiter (e.g., `"Q4_K_M"`). The fallback tag `"unknown"` is normalized to `nil` to prevent displaying error-like chips for unlabeled GGUF files [Llama/Models/ModelIdParser.swift:29-32, 97-104]().
5. **Tags**: Trailing repo descriptors appearing after the parameter segment (e.g., `"it"`, `"instruct"`) [Llama/Models/ModelIdParser.swift:33-36, 139-144]().

### Collision Detection & Display Keys
The `displayKey(_:)` method computes a collision-detection string containing the visible display components (`displayOrg`, `name`, `params`, `quant`) [Llama/Models/ModelIdParser.swift:73-77](). UI components query this key to determine whether multiple installed models share identical rendered titles; if a collision occurs, the UI forces the inclusion of `tags` to differentiate them [Llama/Settings/AliasesSettingsView.swift:162-165]().

### Data Flow: ID String to Parsed Struct
The following diagram illustrates the transformation pipeline from natural language strings to typed code entities within `ModelIdParser`.

**Model ID Parsing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        RAW["'unsloth/gemma-2-9b-it:Q4_K_M'"]
    end

    subgraph "Code Entity Space (ModelIdParser)"
        PARSE["ModelIdParser.parse()"]
        SPLIT_COLON["Split by ':'"]
        SPLIT_SLASH["Split by '/'"]
        REGEX_PARAMS["paramsRe / activatedParamsRe"]
        FILTER_GGUF["filter ignoredSegments (GGUF/GGML)"]
        
        STRUCT["ModelIdParser.Parsed"]
    end

    RAW --> PARSE
    PARSE --> SPLIT_COLON
    SPLIT_COLON --> SPLIT_SLASH
    SPLIT_SLASH --> FILTER_GGUF
    FILTER_GGUF --> REGEX_PARAMS
    REGEX_PARAMS --> STRUCT

    STRUCT -- "org" --> ORG["'unsloth'"]
    STRUCT -- "name" --> NAME["'gemma-2'"]
    STRUCT -- "params" --> PRM["'9B'"]
    STRUCT -- "quant" --> QNT["'Q4_K_M'"]
    STRUCT -- "tags" --> TGS["['it']"]
```
Sources: [Llama/Models/ModelIdParser.swift:15-146]()

---

## Metadata Chip Rendering

Model parameters and quantization tags are rendered as inline metadata chips attached to model titles [Llama/Common/Formatters.swift:103-105](). The `Format` enum manages chip styling via `ChipStyle` to establish visual hierarchy [Llama/Common/Formatters.swift:85-88]().

| Style | Purpose | Visual Implementation |
| :--- | :--- | :--- |
| **Squared** | Headline facts (e.g., Parameter count) | Outlined 1px hairline border with rounded corners (`4 * scale`), providing the sharpest visual weight [Llama/Common/Formatters.swift:85-89, 121-129](). |
| **Rounded** | Build qualifiers (e.g., Quantization) | Filled pill shape using `Theme.Colors.subtleBackground`, visually receding behind squared chips [Llama/Common/Formatters.swift:85-89, 130-135](). |

### Scaling and Pixel Alignment
* **Proportional Scaling**: Chip geometries are tuned against a 13pt list baseline and scaled via `metadataScale(forNameFont:)` when rendered in larger text contexts such as the 15pt model page title [Llama/Common/Formatters.swift:99-108]().
* **Pixel Snapping**: A `snapBias` adjustment (`-0.25pt` when `scale > 1`) corrects for device pixel grid discrepancies on scaled-up drawing contexts [Llama/Common/Formatters.swift:136-147]().

Sources: [Llama/Common/Formatters.swift:70-147]()

---

## Unit Scale Conventions

The `Format` utility implements strict unit conventions tailored to the context in which values are consumed (network traffic, memory budgeting, or token context lengths) [Llama/Common/Formatters.swift:4-67]().

### Byte Formatting (Decimal Base)
Used for network downloads and disk utilization. Calculations apply decimal gigabytes where **1 GB = 1,000,000,000 bytes** to align with download readouts and network provider UI conventions [Llama/Common/Formatters.swift:5-14]().
* `bytesAdaptive(_:)`: Dynamically switches between megabytes (`MB`) for values under 1 GB and decimal gigabytes (`GB`) at or above 1 GB, ensuring active download readouts update smoothly without sitting near `0.0 GB` [Llama/Common/Formatters.swift:21-27]().

### Memory Formatting (Binary Base)
Used for RAM and VRAM allocation reporting. Applies binary megabytes where **1 GB = 1024 MB** to match macOS Activity Monitor reporting [Llama/Common/Formatters.swift:59-67]().
* `memory(mb:)`: Converts raw megabyte integers into gigabyte strings with one decimal precision, omitting decimal zeros (e.g., `"4 GB"` instead of `"4.0 GB"`) [Llama/Common/Formatters.swift:64-67, 71-76]().

### Token Formatting (Binary Base)
Used for context window lengths representing memory allocation [Llama/Common/Formatters.swift:29-34]().
* `tokens(_:)`: Formats token counts using binary units (**1k = 1024**). Values exceeding 1,048,576 render as millions (`m`), while counts >= 10,240 or >= 1,024 render as kilotokens (`k`) [Llama/Common/Formatters.swift:35-45]().
* `ctxOverride(_:)`: Parses raw configuration strings from `models.user.ini` and reformats them through `tokens(_:)` for UI presentation [Llama/Common/Formatters.swift:47-57]().

### Unit Conversion Data Flow
The following diagram maps raw system metric inputs to their respective formatter functions and output string representations.

**Unit Conversion Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space (Raw Inputs)"
        B["Bytes (Int64)"]
        MB["Megabytes (UInt64)"]
        TK["Tokens (Int)"]
    end

    subgraph "Code Entity Space (Format Functions)"
        F_GB["Format.gigabytes()"]
        F_AD["Format.bytesAdaptive()"]
        F_MEM["Format.memory()"]
        F_TOK["Format.tokens()"]
    end

    subgraph "Code Entity Space (Formatted Outputs)"
        DEC["Decimal GB (1e9)"]
        BIN_GB["Binary GB (1024^3)"]
        BIN_K["Binary k (1024)"]
    end

    B --> F_GB
    B --> F_AD
    F_GB --> DEC
    F_AD --> DEC
    
    MB --> F_MEM
    F_MEM --> BIN_GB
    
    TK --> F_TOK
    F_TOK --> BIN_K
```
Sources: [Llama/Common/Formatters.swift:4-67]()

---

# Page: System Utilities

# System Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Common/Clipboard.swift](Llama/Common/Clipboard.swift)
- [Llama/Common/FileManager+Size.swift](Llama/Common/FileManager+Size.swift)
- [Llama/Common/Logging.swift](Llama/Common/Logging.swift)
- [Llama/Common/Notifications.swift](Llama/Common/Notifications.swift)
- [Llama/GlobalInput/ShowGlobalInputCommand.swift](Llama/GlobalInput/ShowGlobalInputCommand.swift)
- [Llama/System/DiskSpace.swift](Llama/System/DiskSpace.swift)
- [Llama/System/SystemMemory.swift](Llama/System/SystemMemory.swift)

</details>



System Utilities provide a collection of low-level helpers for hardware resource detection, filesystem operations, logging, clipboard handling, modal presentation, and cross-subsystem messaging via the notification event bus. These utilities abstract complex system calls into ergonomic APIs used across the application.

---

### Hardware Resource Detection

The application monitors two primary resource constraints: RAM (for model fitting) and Disk Space (for download feasibility).

#### System Memory (`SystemMemory`)
`SystemMemory` handles the detection of physical RAM and the Metal GPU working set. The latter is critical because `llama.cpp` fits models against the GPU's recommended memory limit rather than total physical RAM.

*   **Physical RAM**: Retrieved via `sysctlbyname` using the `hw.memsize` key [Llama/System/SystemMemory.swift:9-19]().
*   **GPU Working Set**: Determined via `MTLCreateSystemDefaultDevice().recommendedMaxWorkingSetSize` [Llama/System/SystemMemory.swift:32-43](). On Apple Silicon, this is typically ~75% of physical RAM for smaller capacities and up to ~84% for larger tiers [Llama/System/SystemMemory.swift:24-27]().
*   **Simulation**: Both values can be overridden using the `BARN_SIMULATE_MEM_GB` environment variable for testing model fitting logic on lower-spec hardware [Llama/System/SystemMemory.swift:10-14](), [Llama/System/SystemMemory.swift:38-40]().

```mermaid
graph LR
    subgraph "System Layer"
        SYS["sysctl hw.memsize"]
        MTL["MTLDevice recommendedMaxWorkingSetSize"]
    end

    subgraph "SystemMemory"
        PM["SystemMemory.memoryBytes"]
        GW["SystemMemory.gpuWorkingSetBytes"]
    end

    subgraph "Application Logic"
        MB["Model Compatibility Logic"]
        UI["Settings and Menu Display"]
    end

    SYS --> PM
    MTL --> GW
    PM --> UI
    GW --> MB
    GW --> UI
```
Sources: [Llama/System/SystemMemory.swift:1-55]()

#### Disk Space (`DiskSpace`)
`DiskSpace` provides volume-level capacity checks. It prioritizes `volumeAvailableCapacityForImportantUsageKey`, which reflects the space available after macOS purges caches, providing a more accurate measure for large model downloads [Llama/System/DiskSpace.swift:7-16]().

Sources: [Llama/System/DiskSpace.swift:1-22]()

---

### File & Data Helpers

| Utility | Functionality | Source |
| :--- | :--- | :--- |
| `FileManager+Size` | Extension providing `fileSize(atPath:)` to retrieve byte counts without resolving symlinks. | [Llama/Common/FileManager+Size.swift:3-11]() |
| `Clipboard` | Wraps `NSPasteboard.general` to provide a single-call `copy(_:)` method that clears existing content before setting new strings. | [Llama/Common/Clipboard.swift:5-12]() |
| `Logging` | Defines the global `subsystem` identifier, switching between `app.llama.Llama` and `app.llama.Llama.dev` based on build configuration. | [Llama/Common/Logging.swift:3-9]() |

Sources: 
* [Llama/Common/FileManager+Size.swift:1-11]()
* [Llama/Common/Clipboard.swift:1-12]()
* [Llama/Common/Logging.swift:1-9]()

---

### Modal Presentation & Hang Detection

`ModalPresentation` is a specialized wrapper for `NSAlert.runModal()`. It solves a conflict with Sentry's app-hang detection on macOS by tracking modal states via an `NSLock`-protected counter, preventing nested run loop blocks from being misidentified as hangs.

Sources:
* [Llama/Common/ModalPresentation.swift:1-55]()

---

### Event Bus Reference (`Notification.Name`)

The application uses `NotificationCenter.default` as a decoupled event bus for cross-subsystem communication. All notification names are defined as extensions on `Notification.Name` [Llama/Common/Notifications.swift:3-26]().

| Notification Name | Description | Source |
| :--- | :--- | :--- |
| `LBServerStateDidChange` | Posted when the llama server changes execution states. | [Llama/Common/Notifications.swift:4-4]() |
| `LBModelDownloadsDidChange` | Posted when active model downloads update progress or status. | [Llama/Common/Notifications.swift:5-5]() |
| `LBModelDownloadedListDidChange` | Posted when the set of downloaded models changes (add/delete). | [Llama/Common/Notifications.swift:6-6]() |
| `LBUserSettingsDidChange` | Posted when user preferences or settings are modified. | [Llama/Common/Notifications.swift:7-7]() |
| `LBModelDownloadDidFail` | Posted when a model download encounters an unrecoverable error. | [Llama/Common/Notifications.swift:8-8]() |
| `LBModelDownloadDidComplete` | Posted when model weights verify and promote into the HF cache. | [Llama/Common/Notifications.swift:9-11]() |
| `LBModelStatusDidChange` | Posted when a model's load or run status changes. | [Llama/Common/Notifications.swift:12-12]() |
| `LBShowMenuHint` | Carries a text hint in `userInfo["message"]` for status bar speech bubbles. | [Llama/Common/Notifications.swift:13-16]() |
| `LBCLIInstallStateDidChange` | Posted when app-owned CLI installation state changes. | [Llama/Common/Notifications.swift:17-19]() |
| `LBGlobalInputShortcutDidChange` | Posted when the global-input hotkey configuration updates. | [Llama/Common/Notifications.swift:20-22]() |
| `LBOpenMenu` | Forces the status-bar menu to programmatically open. | [Llama/Common/Notifications.swift:23-25]() |

Sources: [Llama/Common/Notifications.swift:3-26]()

#### Natural Language to Code Entity Mapping

The following diagram illustrates how external triggers and user intents translate into code execution paths and notification dispatches across the event bus.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User triggers global input or link"]
        B["Model download finishes"]
        C["Server state changes"]
    end

    subgraph "Code Entity Space"
        A --> D["ShowGlobalInputCommand.performDefaultImplementation()"]
        D --> E["GlobalInputController.show()"]
        
        B --> F["ModelManager download completion"]
        F --> G["NotificationCenter.post(Notification.Name.LBModelDownloadDidComplete)"]
        G --> H["MenuController (Observer)"]
        
        C --> I["LlamaServer state machine"]
        I --> J["NotificationCenter.post(Notification.Name.LBServerStateDidChange)"]
        J --> K["MenuHeaderView (Observer)"]
    end
```
Sources:
* [Llama/GlobalInput/ShowGlobalInputCommand.swift:11-18]()
* [Llama/Common/Notifications.swift:3-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Llama/Downloads/ModelManager.swift](Llama/Downloads/ModelManager.swift)
- [Llama/Engine/LlamaBinaries.swift](Llama/Engine/LlamaBinaries.swift)
- [Llama/Engine/LlamaInstallManager.swift](Llama/Engine/LlamaInstallManager.swift)
- [Llama/Engine/LlamaVersion.swift](Llama/Engine/LlamaVersion.swift)
- [Llama/HF/HFCache.swift](Llama/HF/HFCache.swift)
- [Llama/Server/LlamaServer.swift](Llama/Server/LlamaServer.swift)

</details>



This page defines the technical terms, abbreviations, and domain-specific concepts used throughout the Llama-macOS codebase. It serves as a reference for the relationship between high-level LLM concepts and their specific implementations in Swift and `llama.cpp`.

## Core System Entities

### Model ID
A stable, unique string identifying a model across the entire system. It follows the grammar `{org}/{repo}:{TAG}`, which mirrors the `llama-server` `-hf` shorthand [Llama/Models/Model.swift:8-11](). The ID is decomposed for display purposes (e.g., hiding the default `ggml-org` prefix) but remains the primary key for lookups and server requests [Llama/Models/ModelIdParser.swift:15-20]().

### LlamaServer
The process manager for the `llama-server` binary. It operates in **Router Mode**, meaning the process is started once at app launch (`ensureCLIThenStartServer`) and stays alive even when no model is loaded to host the web UI and serve incoming requests [Llama/Server/LlamaServer.swift:22-28](). It manages port reclamation, effective bind addresses, custom web UI directories, and health monitoring [Llama/Server/LlamaServer.swift:34-111]().

### Model Manager
The central orchestrator for the model lifecycle (`ModelManager`). It handles discovery of local files, download initiation (`downloadModel`), pause/resume mechanics, retries, and network path monitoring via `NWPathMonitor` [Llama/Downloads/ModelManager.swift:18-83]().

### Managed Binary
An application-managed `llama` executable stored at `~/.llama-app/llama` [Llama/Engine/LlamaBinaries.swift:13-17](), [Llama/Engine/LlamaBinaries.swift:56-57](). The app automatically provisions and updates it to a pinned `targetVersion` [Llama/Engine/LlamaBinaries.swift:69-72](), while respecting unmanaged user installs (such as Homebrew or explicit PATH entries) as long as they meet a minimum `floorVersion` [Llama/Engine/LlamaBinaries.swift:7-12](), [Llama/Engine/LlamaBinaries.swift:74-83]().

---

## Memory & Compatibility Terms

The application uses a sophisticated budgeting system to ensure models fit within macOS hardware constraints without wedging the system.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Working Set** | The portion of RAM Metal/macOS recommends for GPU tasks. | [Llama/Models/Model+Compatibility.swift:33-35]() |
| **OS Floor** | A reserved ~4GB of physical RAM kept free for macOS and other apps. | [Llama/Models/Model+Compatibility.swift:23-23]() |
| **Fit Slack** | A ~1GB buffer used to account for memory estimation errors. | [Llama/Models/Model+Compatibility.swift:15-15]() |
| **Resident Bytes** | The actual measured memory used by model weights (critical for MoE). | [Llama/Models/Model.swift:24-28]() |
| **Context Tier** | A predefined token limit (e.g., 4k, 32k, 128k) with associated memory costs. | [Llama/Menu/ExpandedModelDetailsView.swift:75-79]() |

### Memory Budget Data Flow
The following diagram illustrates how the system determines if a model is "Compatible" with the user's Mac.

**Memory Compatibility Logic**
```mermaid
graph TD
    subgraph "Hardware Inputs"
        RAM["SystemMemory.memoryMb"]
        GPU["SystemMemory.gpuWorkingSetMb"]
    end

    subgraph "Constraints [Model+Compatibility.swift]"
        Floor["osFloorMb (4GB)"]
        Slack["fitSlackMb (1GB)"]
    end

    subgraph "Budget Calculation"
        RAMLimb["RAM Limb = RAM - Floor"]
        GPULimb["GPU Limb = GPU - Slack"]
        Budget["deviceMemoryBudgetMb = min(RAMLimb, GPULimb)"]
    end

    subgraph "Model Stats [Model.swift]"
        Weights["residentBytes"]
        KV["ctxBytesPer1kTokens"]
    end

    Budget --> CompCheck{"isCompatible?"}
    Weights --> CompCheck
    KV --> CompCheck
    CompCheck -- "Yes" --> UI_Green["Show Install/Run"]
    CompCheck -- "No" --> UI_Red["Show IncompatibilitySummary"]
```
**Sources:** [Llama/Models/Model+Compatibility.swift:53-60](), [Llama/Models/Model.swift:23-28](), [Llama/Models/Model+Compatibility.swift:80-90]()

---

## Hugging Face & Storage

### HF Cache
The standard directory layout used by Hugging Face Hub (`~/.cache/huggingface/hub/`) [Llama/HF/HFCache.swift:5-18]().
*   **Blobs:** Actual model files named by their SHA256 content hash [Llama/HF/HFCache.swift:9-12]().
*   **Snapshots:** Directories containing symlinks pointing to blobs, organized by commit hash [Llama/HF/HFCache.swift:15-17]().
*   **Partial Directory:** A hidden folder (`.llama-partial`) where downloads are staged before being atomically promoted to `blobs` [Llama/HF/HFCache.swift:23-27](), [Llama/HF/HFCache.swift:68-81](). Each staged download also drops a `.model.json` placeholder to rehydrate paused download rows across app launches [Llama/HF/HFCache.swift:134-142]().

### Sidecars & Additional Weights
*   **mmproj:** Vision projection weights required by multi-modal vision-language models [Llama/Models/Model.swift:36-38]().
*   **MTP / Draft Head:** Multi-token-prediction draft heads used for speculative decoding acceleration [Llama/Models/Model.swift:39-43]().

---

## Engine & Lifecycle Concepts

### Preset Rejection
A recovery state triggered when a server load operation fails due to incompatible arguments or flags. When a preset rejection occurs, user overrides (`UserModelOverrides`) can suspend or adjust parameters to allow successful execution [Llama/Server/LlamaServer.swift]().

### LlamaInstallManager
The component responsible for ensuring a usable binary is available at launch, driving `LlamaInstaller`, managing installation state (`.idle`, `.installing`, `.failed`), and handling background target version staging [Llama/Engine/LlamaInstallManager.swift:4-32](), [Llama/Engine/LlamaInstallManager.swift:133-151]().

### LlamaVersion
A structure representing a `llama.cpp` build number (e.g., `b12110`) that parses both older tag formats and newer version command outputs to compare versions monotonically [Llama/Engine/LlamaVersion.swift:3-39]().

---

## User Interface Concepts

### ItemView
The base class for rows in the status bar menu, handling layout constraints, hover states, and gesture coordination [Llama/Menu/CatalogItemView.swift:8-8]().

### Global Input Panel
A Spotlight-style non-activating panel (`CapturePanel`) driven by `GlobalInputController` that provides quick chat interaction and model selection via `CaptureView` [Llama/GlobalInput/CaptureView.swift:6-26]().

### Code-to-UI Mapping
This diagram bridges the UI components seen by the user to the classes and logic that drive them.

**Status Bar Menu Architecture**
```mermaid
graph TD
    subgraph "UI Layer [AppKit/SwiftUI]"
        StatusBar["NSStatusBarButton"]
        Menu["MenuController"]
        Row["ModelItemView"]
        Details["ExpandedModelDetailsView"]
    end

    subgraph "Data Transformation [Formatters.swift]"
        Parser["ModelIdParser.parse(id)"]
        ChipGen["Format.chip(text, style)"]
    end

    subgraph "Core Data [Model.swift]"
        M_Entity["Model Struct"]
    end

    StatusBar -- "Triggers" --> Menu
    Menu -- "Populates with" --> Row
    Row -- "Expanded State" --> Details
    Row -- "Uses for labels" --> Parser
    Parser -- "Generates" --> ChipGen
    M_Entity -- "Backs" --> Row
```
**Sources:** [Llama/Menu/CatalogItemView.swift:8-15](), [Llama/Common/Formatters.swift:91-105](), [Llama/Models/ModelIdParser.swift:79-85](), [Llama/Menu/ExpandedModelDetailsView.swift:9-11]()

---

## Technical Abbreviations

*   **GGUF:** The binary format for LLM weights used by `llama.cpp` [Llama/Models/Model.swift:1-30]().
*   **KV Cache:** Key-Value cache; memory used to store conversation history during inference [Llama/Models/Model.swift:21-23]().
*   **MoE:** Mixture of Experts; a model architecture where only a subset of weights (experts) are active at once [Llama/Models/Model.swift:26-28]().
*   **Quant:** Short for Quantization; the process of reducing weight precision (e.g., Q4_K_M) to save memory [Llama/Models/ModelIdParser.swift:29-32]().
*   **MTP:** Multi-Token Prediction [Llama/Models/Model.swift:39-43]().

**Sources:** [Llama/Server/LlamaServer.swift:1-111](), [Llama/Engine/LlamaBinaries.swift:4-90](), [Llama/Downloads/ModelManager.swift:7-83](), [Llama/HF/HFCache.swift:5-142](), [Llama/Engine/LlamaInstallManager.swift:4-151](), [Llama/Engine/LlamaVersion.swift:3-39]()