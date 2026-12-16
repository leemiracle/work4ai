<!-- source: DeepWiki mcp.deepwiki.com · repo ronitsingh10/FineTune · page 6 Application Lifecycle · fetched 2026-11-19 -->

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [FineTune/FineTuneApp.swift](FineTune/FineTuneApp.swift)

</details>



This document describes the complete lifecycle of the FineTune application, from initial launch through component initialization to graceful termination. It also covers the automated build and release process using GitHub Actions. For detailed information about specific components mentioned during initialization, see [AudioEngine](#3.1), [Settings & Persistence](#3.4), and [Monitoring Services](#4).

---

## Application Startup

### Entry Point and Initialization Sequence

The FineTune application uses SwiftUI's `@main` attribute to designate `FineTuneApp` as the entry point. The initialization follows a carefully ordered dependency chain to ensure components are available when needed.

```mermaid
sequenceDiagram
    participant System as "macOS System"
    participant App as "FineTuneApp"
    participant Settings as "SettingsManager"
    participant Engine as "AudioEngine"
    participant NotifCenter as "UNUserNotificationCenter"
    participant NSNotif as "NotificationCenter"

    System->>App: "Launch application"
    
    Note over App: "init() called"
    
    App->>Settings: "SettingsManager()"
    activate Settings
    Settings-->>App: "settings instance"
    deactivate Settings
    
    App->>Engine: "AudioEngine(settingsManager: settings)"
    activate Engine
    
    Note over Engine: "Creates VolumeState"
    Note over Engine: "Creates AudioProcessMonitor"
    Note over Engine: "Creates AudioDeviceMonitor"
    Note over Engine: "Creates DeviceVolumeMonitor"
    Note over Engine: "Task @MainActor async init"
    
    Engine-->>App: "engine instance"
    deactivate Engine
    
    App->>NotifCenter: "requestAuthorization(options: [.alert])"
    NotifCenter-->>App: "granted/error"
    
    App->>NSNotif: "addObserver(willTerminateNotification)"
    Note over App: "Registers termination handler"
    
    Note over App: "body computed, UI rendered"
    App->>System: "FluidMenuBarExtra shown"
```

**Initialization Order Rationale**

| Step | Component | Reason |
|------|-----------|--------|
| 1 | `SettingsManager` | Must exist before `AudioEngine` to provide persisted configuration |
| 2 | `AudioEngine` | Creates monitoring services and initializes asynchronously on `@MainActor` |
| 3 | Notification Authorization | Requested early but non-blocking; used for device disconnect alerts |
| 4 | Termination Observer | Ensures `flushSync()` called even if debounced saves pending |

Sources: [FineTune/FineTuneApp.swift:25-49]()

---

### Dependency Injection Pattern

The application uses constructor-based dependency injection to pass the `SettingsManager` instance through the component hierarchy:

```mermaid
graph TB
    App["FineTuneApp<br/>@main struct"]
    Settings["SettingsManager<br/>@Observable @MainActor"]
    Engine["AudioEngine<br/>@Observable @MainActor"]
    UI["MenuBarPopupView"]
    DVM["DeviceVolumeMonitor"]
    
    App -->|"creates first"| Settings
    App -->|"passes settings to"| Engine
    App -->|"passes engine to"| UI
    App -->|"passes engine.deviceVolumeMonitor to"| UI
    
    Engine -->|"owns reference"| Settings
    Engine -->|"owns reference"| DVM
    
    UI -->|"binds to via @Bindable"| Engine
    UI -->|"binds to via @Bindable"| DVM
```

The `AudioEngine` is stored as `@State private var audioEngine` [FineTune/FineTuneApp.swift:11](), making it a stable reference across view updates. The UI layer receives both the `AudioEngine` and its `DeviceVolumeMonitor` for binding [FineTune/FineTuneApp.swift:16-19]().

Sources: [FineTune/FineTuneApp.swift:11-28]()

---

### AudioEngine Asynchronous Initialization

When `AudioEngine` is constructed, it begins an asynchronous initialization sequence on the `@MainActor`:

```mermaid
flowchart TD
    Init["AudioEngine.init()"]
    
    VS["Create VolumeState"]
    APM["Create AudioProcessMonitor"]
    ADM["Create AudioDeviceMonitor"]
    DVM["Create DeviceVolumeMonitor"]
    
    Task["Task { @MainActor in ... }"]
    
    StartAPM["audioProcessMonitor.start()"]
    StartADM["audioDeviceMonitor.start()"]
    StartDVM["deviceVolumeMonitor.start()"]
    
    SetupCB["Setup callbacks:<br/>onVolumeChanged<br/>onMuteChanged<br/>onAppsChanged<br/>onDeviceDisconnected"]
    
    ApplySettings["applyPersistedSettings()"]
    
    Init --> VS
    VS --> APM
    APM --> ADM
    ADM --> DVM
    DVM --> Task
    
    Task --> StartAPM
    StartAPM --> StartADM
    StartADM --> StartDVM
    StartDVM --> SetupCB
    SetupCB --> ApplySettings
```

**Critical Ordering**: The device monitor must start before the volume monitor (`audioDeviceMonitor.start()` then `deviceVolumeMonitor.start()`) to prevent race conditions where the volume monitor attempts to query devices that haven't been discovered yet.

The `applyPersistedSettings()` method is called after all monitors are active. It iterates through currently active applications and applies saved configurations (volume, mute, device routing, EQ settings) by creating `ProcessTapController` instances.

Sources: Referenced from high-level architecture documentation and monitoring service initialization patterns.

---

### Settings Application on Startup

The `applyPersistedSettings()` method bridges persisted application-level settings to runtime process-level state:

```mermaid
flowchart TD
    Start["applyPersistedSettings()"]
    Loop["For each AudioApp in apps"]
    
    CheckApplied{"appliedPIDs.contains(app.pid)?"}
    LoadDevice["Load device routing from<br/>settingsManager.appDeviceRouting"]
    
    HasDevice{"Has saved device?"}
    EnsureTap["ensureTapExists(app, device)"]
    
    CreateTap["Create ProcessTapController"]
    LoadVol["Load volume/mute/EQ from<br/>settingsManager using app.bundleID"]
    
    ApplyVol["setVolume, setMute, setEQSettings"]
    MarkApplied["Add pid to appliedPIDs"]
    
    End["End"]
    
    Start --> Loop
    Loop --> CheckApplied
    CheckApplied -->|"Yes"| Loop
    CheckApplied -->|"No"| LoadDevice
    LoadDevice --> HasDevice
    HasDevice -->|"Yes"| EnsureTap
    HasDevice -->|"No"| Loop
    EnsureTap --> CreateTap
    CreateTap --> LoadVol
    LoadVol --> ApplyVol
    ApplyVol --> MarkApplied
    MarkApplied --> Loop
    Loop --> End
```

The `appliedPIDs` set tracks which processes have had their settings applied to prevent duplicate initialization. The dual-keyed architecture means settings are loaded by `bundleID` but applied to specific `pid` instances.

Sources: Referenced from state management documentation and AudioEngine initialization patterns.

---

## Runtime Phase

Once initialization completes, the application enters its runtime phase where it continuously monitors system state and responds to changes:

| Monitor | Triggers | Response |
|---------|----------|----------|
| `AudioProcessMonitor` | App launched/terminated | Create or destroy `ProcessTapController` via `onAppsChanged` callback |
| `AudioDeviceMonitor` | Device connected/disconnected | Update `outputDevices` array, trigger `onDeviceDisconnected` |
| `DeviceVolumeMonitor` | Volume/mute change on device | Update `AudioDevice.volume`/`isMuted`, propagate via `onVolumeChanged`/`onMuteChanged` |

The `AudioEngine` also performs periodic cleanup with a 500ms grace period, allowing applications that restart quickly to reuse their existing `ProcessTapController` rather than incurring the overhead of full teardown and recreation.

Sources: Referenced from monitoring services and AudioEngine management patterns.

---

## Application Termination

### Graceful Shutdown Sequence

When the user quits FineTune (Cmd+Q or Quit from menu bar) or macOS terminates the application, a registered observer ensures clean shutdown:

```mermaid
sequenceDiagram
    participant User
    participant System as "macOS System"
    participant NSNotif as "NotificationCenter"
    participant Observer as "Termination Observer"
    participant Settings as "SettingsManager"
    participant Engine as "AudioEngine"
    participant Taps as "ProcessTapController instances"
    
    User->>System: "Quit application"
    System->>NSNotif: "willTerminateNotification"
    NSNotif->>Observer: "Closure called with [settings] capture"
    
    Observer->>Settings: "flushSync()"
    activate Settings
    Note over Settings: "Write pending changes<br/>to settings.json"
    Settings-->>Observer: "Sync complete"
    deactivate Settings
    
    Note over System: "Application dealloc"
    System->>Engine: "deinit called (eventually)"
    
    Engine->>Taps: "Invalidate all taps"
    Note over Taps: "Stop audio processing<br/>Remove Core Audio listeners"
    
    System->>System: "Process exits"
```

**Critical: Settings Flush**

The termination observer is registered with a capture list containing the `SettingsManager` instance [FineTune/FineTuneApp.swift:42-48]():

```swift
NotificationCenter.default.addObserver(
    forName: NSApplication.willTerminateNotification,
    object: nil,
    queue: .main
) { [settings] _ in
    settings.flushSync()
}
```

This ensures that any debounced writes (which normally wait 500ms) are immediately written to disk, preventing data loss. Without this, volume/mute/EQ changes made in the last 500ms before quit would be lost.

Sources: [FineTune/FineTuneApp.swift:41-49]()

---

### Cleanup Responsibilities

| Component | Cleanup Action | Mechanism |
|-----------|---------------|-----------|
| `SettingsManager` | Flush pending writes to `settings.json` | `flushSync()` called by termination observer |
| `AudioEngine` | Stop monitors, invalidate all taps | `deinit` (automatic) |
| `ProcessTapController` | Stop audio processing, remove HAL listeners | `invalidate()` called by `AudioEngine` |
| `AudioDeviceMonitor` | Remove property listeners | `stop()` method |
| `DeviceVolumeMonitor` | Remove property listeners | `stop()` method |

The cleanup is designed to be fail-safe: if the application crashes, the most recent `settings.json` write (within the last 500ms) is already on disk, and no system-level resources are leaked since Core Audio automatically releases HAL resources when the process terminates.

Sources: Referenced from cleanup patterns in component documentation.

---

## Build and Release Workflow

### Automated Release Pipeline

FineTune uses GitHub Actions to automate the entire build, sign, notarize, and release process. The workflow is triggered on version tags (`v*`):

```mermaid
flowchart TD
    Push["Push tag: v1.2.3"]
    Checkout["Checkout code"]
    SetupXcode["Setup Xcode (latest stable)"]
    SetupNode["Setup Node.js 20"]
    InstallDeps["brew install graphicsmagick imagemagick"]
    
    ImportCert["Import Apple signing certificate"]
    UpdatePlist["Update ExportOptions.plist with Team ID"]
    
    BuildArchive["xcodebuild archive"]
    ExportArchive["xcodebuild -exportArchive"]
    VerifySign["codesign -dv verify"]
    
    CreateDMG["npx create-dmg"]
    SignDMG["codesign DMG with Developer ID"]
    
    NotarizeDMG["xcrun notarytool submit --wait"]
    StapleDMG["xcrun stapler staple"]
    ValidateStaple["xcrun stapler validate"]
    
    CreateRelease["Create GitHub Release with DMG"]
    
    Push --> Checkout
    Checkout --> SetupXcode
    SetupXcode --> SetupNode
    SetupNode --> InstallDeps
    InstallDeps --> ImportCert
    ImportCert --> UpdatePlist
    UpdatePlist --> BuildArchive
    BuildArchive --> ExportArchive
    ExportArchive --> VerifySign
    VerifySign --> CreateDMG
    CreateDMG --> SignDMG
    SignDMG --> NotarizeDMG
    NotarizeDMG --> StapleDMG
    StapleDMG --> ValidateStaple
    ValidateStaple --> CreateRelease
```

Sources: [.github/workflows/release.yml:1-142]()

---

### Certificate and Keychain Management

The workflow uses GitHub Secrets to securely manage Apple Developer certificates:

| Secret | Purpose |
|--------|---------|
| `APPLE_CERTIFICATE_BASE64` | Base64-encoded PKCS#12 certificate file |
| `APPLE_CERTIFICATE_PASSWORD` | Password for the PKCS#12 file |
| `KEYCHAIN_PASSWORD` | Password for temporary build keychain |
| `APPLE_TEAM_ID` | Developer Team ID for code signing |
| `CERT_IDENTITY` | "Developer ID Application: ..." identity string |
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_ID_PASSWORD` | App-specific password for notarization |

The certificate import process [.github/workflows/release.yml:31-62]():
1. Creates a temporary keychain (`$RUNNER_TEMP/build.keychain`)
2. Decodes and imports the certificate
3. Configures key partition list to allow `codesign` access
4. Prepends the keychain to the search list to ensure it's found first

Sources: [.github/workflows/release.yml:31-62]()

---

### Build and Export Process

The build process consists of two Xcode commands:

**Archive Step** [.github/workflows/release.yml:70-79]():
```bash
xcodebuild -project FineTune.xcodeproj \
  -scheme FineTune \
  -configuration Release \
  -archivePath build/FineTune.xcarchive \
  archive \
  DEVELOPMENT_TEAM="$APPLE_TEAM_ID"
```

**Export Step** [.github/workflows/release.yml:81-86]():
```bash
xcodebuild -exportArchive \
  -archivePath build/FineTune.xcarchive \
  -exportPath build/ \
  -exportOptionsPlist ExportOptions.plist
```

The `ExportOptions.plist` specifies the export method (`developer-id`) and signing configuration. The workflow dynamically injects the `APPLE_TEAM_ID` into this file before use [.github/workflows/release.yml:63-68]().

Sources: [.github/workflows/release.yml:70-90]()

---

### DMG Creation and Signing

The workflow creates a user-friendly DMG installer using the `create-dmg` npm package:

**DMG Creation** [.github/workflows/release.yml:91-105]():
- Runs `npx create-dmg build/FineTune.app build/ --overwrite`
- Automatically creates Applications folder symlink for drag-to-install
- Renames the output to include version from git tag: `FineTune-1.2.3.dmg`

**DMG Signing** [.github/workflows/release.yml:106-114]():
```bash
codesign --force --sign "$CERT_IDENTITY" "build/$DMG_NAME"
codesign -dv --verbose=2 "build/$DMG_NAME"
```

The DMG itself must be signed with the Developer ID to pass Gatekeeper on macOS systems where users have downloaded it from the internet.

Sources: [.github/workflows/release.yml:91-114]()

---

### Notarization and Stapling

Apple notarization is required for distribution outside the Mac App Store:

**Notarization Submission** [.github/workflows/release.yml:116-134]():
```bash
xcrun notarytool submit "build/$DMG_NAME" \
  --apple-id "$APPLE_ID" \
  --password "$APPLE_ID_PASSWORD" \
  --team-id "$APPLE_TEAM_ID" \
  --wait
```

The `--wait` flag makes the command synchronous, blocking until Apple's notarization servers complete analysis (typically 1-5 minutes).

**Stapling** [.github/workflows/release.yml:129-133]():
```bash
xcrun stapler staple "build/$DMG_NAME"
xcrun stapler validate "build/$DMG_NAME"
```

Stapling attaches the notarization ticket to the DMG file itself, allowing it to be verified even on systems without internet connectivity.

Sources: [.github/workflows/release.yml:116-134]()

---

### GitHub Release Creation

The final step uploads the signed and notarized DMG to GitHub Releases:

```yaml
- name: Create GitHub Release
  uses: softprops/action-gh-release@v1
  with:
    files: build/FineTune-*.dmg
    generate_release_notes: true
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The `generate_release_notes: true` option automatically creates release notes from commit messages and pull requests merged since the previous tag. The DMG is uploaded as a release asset, making it available for direct download.

Sources: [.github/workflows/release.yml:135-141]()

---

## Summary

The FineTune application lifecycle is characterized by:

1. **Ordered Initialization**: Dependency chain ensures components are available when needed
2. **Asynchronous AudioEngine Setup**: Non-blocking initialization on `@MainActor` with critical ordering of monitor startup
3. **Settings Application**: Bridges bundle-ID-based persistence to PID-based runtime state
4. **Graceful Termination**: Termination observer ensures debounced settings are flushed to disk
5. **Automated Release**: GitHub Actions workflow handles all aspects of building, signing, notarizing, and publishing distributable DMG files

This architecture ensures reliable startup, clean shutdown, and professional distribution of the macOS application.

---

