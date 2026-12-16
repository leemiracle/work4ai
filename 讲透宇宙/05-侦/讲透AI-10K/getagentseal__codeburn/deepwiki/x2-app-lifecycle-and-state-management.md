<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page App Lifecycle and State Management · fetched 2026-11-19 -->

# App Lifecycle and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mac/Sources/CodeBurnMenubar/AppStore.swift](mac/Sources/CodeBurnMenubar/AppStore.swift)
- [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift](mac/Sources/CodeBurnMenubar/CodeBurnApp.swift)
- [mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift](mac/Sources/CodeBurnMenubar/Data/CodeBurnCacheDirectory.swift)
- [mac/Sources/CodeBurnMenubar/Data/DataClient.swift](mac/Sources/CodeBurnMenubar/Data/DataClient.swift)
- [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift](mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift)
- [mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift](mac/Sources/CodeBurnMenubar/Data/ServeConnection.swift)
- [mac/Sources/CodeBurnMenubar/Data/UsageRefreshCadence.swift](mac/Sources/CodeBurnMenubar/Data/UsageRefreshCadence.swift)
- [mac/Sources/CodeBurnMenubar/RefreshCadence.swift](mac/Sources/CodeBurnMenubar/RefreshCadence.swift)
- [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift](mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift](mac/Sources/CodeBurnMenubar/Views/HeatmapSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/HeroSection.swift](mac/Sources/CodeBurnMenubar/Views/HeroSection.swift)
- [mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift](mac/Sources/CodeBurnMenubar/Views/MenuBarContent.swift)
- [mac/Sources/CodeBurnMenubar/Views/SettingsView.swift](mac/Sources/CodeBurnMenubar/Views/SettingsView.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshConcurrencyTests.swift)
- [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift](mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CodeburnCLIPathTests.swift](mac/Tests/CodeBurnMenubarTests/CodeburnCLIPathTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift](mac/Tests/CodeBurnMenubarTests/ContributionHeatmapTests.swift)
- [mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift](mac/Tests/CodeBurnMenubarTests/DataClientProcessTests.swift)
- [mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift](mac/Tests/CodeBurnMenubarTests/MenubarStatusCacheTests.swift)
- [mac/Tests/CodeBurnMenubarTests/RefreshCadenceTests.swift](mac/Tests/CodeBurnMenubarTests/RefreshCadenceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift](mac/Tests/CodeBurnMenubarTests/ServeConnectionTests.swift)
- [mac/Tests/CodeBurnMenubarTests/UsageDataChangeGuardTests.swift](mac/Tests/CodeBurnMenubarTests/UsageDataChangeGuardTests.swift)

</details>



The CodeBurn macOS menubar application operates as a high-frequency observer of local AI development activity. It manages a complex lifecycle involving background polling, sleep/wake power management, and a reactive state container (`AppStore`) that synchronizes with the `codeburn` CLI via subprocesses and resident serve connections.

## CodeBurnApp and AppDelegate

The application entry point is `CodeBurnApp`, which utilizes `@NSApplicationDelegateAdaptor` to bind the `AppDelegate` lifecycle [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:37-39](). The app is configured as an `.accessory` application type, meaning it runs without a Dock icon or main window, existing exclusively as an NSStatusItem in the system menubar.

### Lifecycle Management and Sleep/Wake Handling
To balance real-time cost tracking with battery conservation, the application manages process termination and power transitions explicitly:
*   **Termination Prevention**: It disables sudden termination via `ProcessInfo.processInfo.disableSuddenTermination()` during startup [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:135-136]().
*   **App Nap Optimization**: Unlike legacy versions, the app does *not* hold a permanent activity assertion over its entire lifetime. Holding a permanent assertion opted out of App Nap entirely, causing high CPU usage on battery and when displays were turned off [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:137-143](). Instead, short `.background` activity assertions are held only while an active fetch is in flight.
*   **Display Sleep Awareness**: `AppDelegate` tracks whether displays are asleep. When displays are asleep, periodic background refresh ticks skip spawning Node processes entirely, as the menubar is invisible and fetches would waste resources [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:66-69]().
*   **Cleanup**: `applicationWillTerminate(_:)` reaps active subprocesses via `ServeChildRegistry.shared.reapAll()` and shuts down the resident connection `ServeConnection.shared.shutdown()` [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:90-95]().

**Startup and Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant OS as "macOS"
    participant App as "CodeBurnApp"
    participant Del as "AppDelegate"
    participant Conn as "ServeConnection"
    participant Store as "AppStore"

    OS->>App: "Launch"
    App->>Del: "applicationDidFinishLaunching"
    activate Del
    Del->>Del: "ProcessInfo.automaticTerminationSupportEnabled = false"
    Del->>Conn: "ensureStarted()"
    Del->>Store: "refreshQuietly() / refresh()"
    Del->>Del: "startRefreshLoop()"
    deactivate Del
    Note over Del,OS: "Display sleep / Wake notifications adjust polling"
```
Sources: [mac/Sources/CodeBurnMenubar/CodeBurnApp.swift:37-148]()

---

## AppStore and PayloadCacheKey State Management

The `AppStore` class is a `@MainActor`-isolated, `@Observable` state container [mac/Sources/CodeBurnMenubar/AppStore.swift:48-50]() that coordinates UI selections and caches data payloads fetched from the CLI.

### PayloadCacheKey Definition
To support rapid switching between different scopes, periods, providers, days, and Claude configuration sources without unnecessary re-fetches, payloads are keyed using the `PayloadCacheKey` structure [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46]().

```swift
struct PayloadCacheKey: Hashable {
    let scope: MenubarScope
    let period: Period
    let provider: ProviderFilter
    let day: String?
    let days: Set<String>
    let claudeConfigSourceId: String?
    // ...
}
```

This struct normalizes single-day versus multi-day selections into a unified cache key, ensuring that metrics like daily heatmaps and model breakdowns retrieve the exact query parameter representation used by `DataClient.statusSubcommand` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:104-137]().

### Caching Rules and TTL
*   **Cache TTL**: Cached payloads are considered fresh for `cacheTTLSeconds = 30` [mac/Sources/CodeBurnMenubar/AppStore.swift:4]().
*   **Contradiction Checking**: When scoped payloads (e.g., a specific provider filter) return zero cost while the all-provider summary indicates active spend, `AppStore` detects the contradiction (`providerPayloadContradictsAllForTesting`) and forces an interactive refresh rather than displaying stale or zeroed metrics [mac/Tests/CodeBurnMenubarTests/AppStoreRefreshRecoveryTests.swift:95-128]().

**State Management and Caching Architecture**
```mermaid
graph TD
    subgraph "Reactive State Container"
        STORE["AppStore (@Observable)"]
        KEY["PayloadCacheKey (scope, period, provider, day, days)"]
        STORE --> |"keys cache by"| KEY
    end

    subgraph "Data Client Layer"
        DC["DataClient.fetch()"]
        SC["ServeConnection.shared.request()"]
        CLI["codeburn CLI subprocess"]
        DC --> |"prefers resident"| SC
        SC --> |"fallback spawn"| CLI
    end

    UI["SwiftUI Views (MenuBarContent.swift)"] --> |"observes"| STORE
    STORE --> |"requests payload"| DC
```
Sources: [mac/Sources/CodeBurnMenubar/AppStore.swift:18-46](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-168]()

---

## Data Acquisition, CLI Bridge, and Security

The menubar communicates with the underlying Node.js CLI via `DataClient` [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-66](). To protect against shell injection and environment path issues, command execution is strictly sandboxed.

### Subcommand Routing and Path Resolution
*   **No Shell Interpretation**: `CodeburnCLI` constructs process arguments directly (`Process.executableURL = URL(fileURLWithPath: "/usr/bin/env")`), eliminating shell-injection vulnerabilities [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:7]().
*   **PATH Augmentation**: GUI-launched macOS apps inherit a minimal default `PATH`. `CodeburnCLI.userNodePaths` automatically discovers Node installations across Volta, nvm, npm-global, asdf, mise shims, and Nix profiles (`/etc/profiles/per-user/`, `~/.nix-profile`) to ensure the `codeburn` CLI and `node` runtime can always be located [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:17-73]().
*   **Concurrency Limiting**: `DataClient` uses an internal `spawnLimiter` (`maxConcurrentSpawns = 6`) to prevent wake-bursts from spawning dozens of concurrent Node processes [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:9](), [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:147]().

Sources: [mac/Sources/CodeBurnMenubar/Data/DataClient.swift:49-168](), [mac/Sources/CodeBurnMenubar/Security/CodeburnCLI.swift:7-138]()

---

## Status Cache and Cold-Start Backstop

To prevent empty UI states on application startup before the first background poll completes, the menubar utilizes `MenubarStatusCache` [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-15]().

*   **Persistence**: Upon every successful data fetch, the app writes the serialized `MenubarPayload` to `~/.cache/codeburn/menubar-status.json` with strict file permissions (`0o600`) [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:40-43]().
*   **Fallback Hydration**: On application relaunch, `MenubarStatusCache.readBadgePayload` reads back the cached JSON and file modification time (`mtime`), providing immediate metric visibility while asynchronous refresh tasks execute [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:26-38]().

Sources: [mac/Sources/CodeBurnMenubar/Data/MenubarStatusCache.swift:7-44]()

---

