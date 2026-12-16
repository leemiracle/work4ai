<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Capacity Dock (macOS) · fetched 2026-11-19 -->

# Capacity Dock (macOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/capacity-dock.jpg](assets/capacity-dock.jpg)
- [mac/Sources/CodeBurnMenubar/CapacityDockController.swift](mac/Sources/CodeBurnMenubar/CapacityDockController.swift)
- [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift](mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift)
- [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift](mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift)
- [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift](mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockGlanceTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPointerUpdateCoalescerTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockPresentationTests.swift)
- [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift](mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift)
- [src/context-tree.ts](src/context-tree.ts)
- [src/live-sessions.ts](src/live-sessions.ts)

</details>



The Capacity Dock is an interactive, floating companion widget in the macOS menubar application (`CodeBurnMenubar`) that provides real-time visibility into AI provider quotas, active session counts, today's usage stats, and granular detail popovers (glances). It operates as an uncompromised native macOS panel overlay (`CapacityDockPanel`) driven by Swift and SwiftUI, interacting closely with the local `AppStore` and background service bridges.

Sources: [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:1-48](), [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:1-56]()

---

## 1. Controller Architecture & Lifecycle (`CapacityDockController`)

`CapacityDockController` is the primary `@MainActor` coordinator for the dock [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:4-5]. It manages two distinct floating panels: the primary vertical/horizontal **rail panel** (`railPanel`) containing provider gauge rings, and the secondary **detail panel** (`detailPanel`) displaying the glance popover [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:10-11].

The controller listens to system notifications, preferences changes, display resizing, and screen wake states to trigger geometry re-layout:

*   **Preferences Observation**: Registers for `.capacityDockPreferencesDidChange` notifications via `NotificationCenter` to hot-reload sizing, theme, edge placement, and enabled states [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:52-58].
*   **Screen & Wake Handling**: Observes `NSApplication.didChangeScreenParametersNotification` and `NSWorkspace.screensDidWakeNotification` to reposition dock panels when displays are connected, disconnected, or awakened [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:59-72].
*   **Accessibility & Motion**: Tracks `NSWorkspace.accessibilityDisplayShouldReduceMotion` to immediately stop ongoing motion animations when "Reduce Motion" is enabled in system settings [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:73-91].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Preferences Changed"] --> B["System Screen Wake"]
        B --> C["Accessibility Reduce Motion"]
    end

    subgraph "Code Entity Space"
        D["CapacityDockController.swift"] --> E["preferencesDidChange()"]
        D --> F["reposition()"]
        D --> G["accessibilityDisplayOptionsDidChangeNotification"]
    end

    A -.-> D
    B -.-> D
    C -.-> D
```
Sources: [mac/Sources/CodeBurnMenubar/CapacityDockController.swift:4-94]()

---

## 2. UI Metrics, Layout Geometry, and Performance (`CapacityDockView`)

To prevent the idle CPU usage spikes common in SwiftUI apps due to floating-point layout disagreements, every dimension in the dock is strictly quantized to whole integer points [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:49-56].

### Integral Point Alignment (`CapacityDockMetrics`)
Fractional scaling (such as scaling 88 points by 85%) produces floating-point bounds like `74.8`. SwiftUI's layout engine can perpetually disagree with the pixel-aligned window frame on every pass, driving idle CPU utilization to 5–7% [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:49-56]. `CapacityDockMetrics` solves this via the `points()` helper:

```swift
private static func points(_ base: CGFloat, _ scale: CGFloat) -> CGFloat {
    max(1, (base * scale).rounded())
}
```
Sources: [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:54-56](), [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:58-71]()

### Glance Popover Sighting (`detailHeight`)
The glance popover's height is strictly computed rather than dynamically fitted, summing explicit block heights (header, sessions, today stats, windows, notice banners, and connection action buttons) multiplied by the current display scale [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:81-116].

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Glance Popover Height Calculation"] --> S2["Header & Window Rows"]
        S2 --> S3["Today & Live Sessions Blocks"]
        S3 --> S4["Connection Status & Notice Banners"]
    end

    subgraph "Code Entity Space"
        E1["CapacityDockMetrics.swift"] --> E2["detailHeight(...)"]
        E2 --> E3["CapacityDockGlance.headersHeight"]
        E2 --> E4["CapacityDockConnectionAction.resolve()"]
    end

    S1 -.-> E1
```
Sources: [mac/Sources/CodeBurnMenubar/Views/CapacityDockView.swift:81-116]()

---

## 3. Preferences and Provider Catalog Mapping (`CapacityDockPreferences`)

The dock uses a robust value type model (`CapacityDockProvider`) rather than a rigid enum to represent providers, allowing seamless integration with the dynamic CodeBurn audited provider catalog [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:3-10].

### Multi-Row Provider Aggregation
Certain user-facing accounts span multiple rows in the CLI status payload. `CapacityDockProvider` maps single dock tiles to multiple CLI provider IDs so that aggregated quotas and usage numbers remain accurate [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:63-78]:

*   **Cursor**: Maps to both `cursor` (editor) and `cursor-agent` under a single subscription [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:68-69].
*   **Factory / Droid**: Maps the user tile to the underlying `droid` CLI record [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:70-72].
*   **ClinePass**: Sums usage across both `cline` (extension) and `cline-cli` [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:73-76].

Sources: [mac/Sources/CodeBurnMenubar/Data/CapacityDockPreferences.swift:3-90]()

---

## 4. Pointer Update Coalescing and Monitoring (`CapacityDockPointerUpdateCoalescer`)

Hover detection, expansion triggers, and edge-docking interactions require smooth pointer tracking without overwhelming the runloop with high-frequency monitor events and polling fallbacks [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:1-5].

### `CapacityDockPointerUpdateCoalescer`
This struct coalesces pointer samples from event monitors and fallback pollers into at most one update per main-runloop turn [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:3-5]. Repeated coordinates or redundant poll duplicate points are suppressed:

*   `.scheduleDrain`: Scheduled when a novel pointer coordinate arrives while no drain is pending [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:8]().
*   `.coalesced`: Returned when subsequent coordinates arrive before the scheduled drain executes, updating the `pendingPoint` [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:9]().
*   `.duplicate`: Returned if the point matches `latestPoint` exactly [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:10]().

### `CapacityDockPointerMonitoringSession`
Manages generation tokens (`UInt`) to ensure that asynchronous callbacks or delayed drains queued by a stopped monitor cannot publish into a later session or contaminate current state [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:52-95].

Sources: [mac/Sources/CodeBurnMenubar/CapacityDockPointerUpdateCoalescer.swift:1-95]()

---

## 5. Glance Data and Today Integration

When hovering over a provider tile on the dock rail, the glance detail view requests today's usage metrics specific to that provider (`store.capacityDockToday(for: provider)`) rather than displaying machine-wide aggregates [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:5-84]. 

Unit test suites validate that multi-row providers correctly aggregate token counts (input and output tokens, active session counts, and invocation call totals) across all associated payload identifiers [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:85-161].

Sources: [mac/Tests/CodeBurnMenubarTests/CapacityDockTodayTests.swift:1-162]()

---

