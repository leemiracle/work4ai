<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · extra page Alerts and System Modals (Apple) · fetched 2026-11-16 -->

# Alerts and System Modals (Apple)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AlertObservation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+AlertObservation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertButtonChoiceTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertObservationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertObservationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+AlertTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SelectorMatchPolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SelectorMatchPolicyTests.swift)
- [contracts/fixtures/ios-alert-button-choice.json](contracts/fixtures/ios-alert-button-choice.json)
- [packages/contracts/src/alert-contract.test.ts](packages/contracts/src/alert-contract.test.ts)
- [packages/contracts/src/alert-contract.ts](packages/contracts/src/alert-contract.ts)
- [packages/platform-android/src/__tests__/alert-detection.test.ts](packages/platform-android/src/__tests__/alert-detection.test.ts)
- [packages/platform-apple/src/alert.ts](packages/platform-apple/src/alert.ts)
- [packages/platform-apple/src/launch-confirmation.test.ts](packages/platform-apple/src/launch-confirmation.test.ts)
- [packages/platform-apple/src/launch-confirmation.ts](packages/platform-apple/src/launch-confirmation.ts)
- [packages/platform-apple/src/lifecycle.fixtures.ts](packages/platform-apple/src/lifecycle.fixtures.ts)
- [packages/platform-apple/src/lifecycle.test.ts](packages/platform-apple/src/lifecycle.test.ts)
- [packages/platform-apple/src/open-policy.ts](packages/platform-apple/src/open-policy.ts)
- [packages/provider-limrun/src/interaction-operations.test.ts](packages/provider-limrun/src/interaction-operations.test.ts)
- [packages/provider-limrun/src/ios.ts](packages/provider-limrun/src/ios.ts)
- [src/commands/capture/alert.ts](src/commands/capture/alert.ts)
- [website/docs/docs/limrun.md](website/docs/docs/limrun.md)

</details>



This leaf page details the technical implementation of alert detection, button choice selection contracts, blocking system modal resolution, and launch confirmation mechanics across Apple platforms (`iOS`, `iPadOS`, `tvOS`, `visionOS`, and `macOS`) within `agent-device`. 

---

## 1. Alert Detection and Representation Architecture

The Apple XCUITest runner handles system and application alerts through `RunnerAlert` structures managed inside `RunnerTests+Alert.swift` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:1-15](). The resolver scans active applications for modal indicators using `resolveAlert` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:30-61]().

The discovery pipeline categorizes alerts into three distinct sources defined by `RunnerAlertSource` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:4-8]():
- `blockingSystemModal`: System-level barriers blocking automation (e.g., connectivity or biometric prompts).
- `appAlert`: In-app modal dialogs captured via `app.alerts.allElementsBoundByIndex` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:54]().
- `dismissPopup`: Popover containers or custom cancelable elements matched via popup markers (`dismiss popup`) [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:57]().

```mermaid
graph TD
  A["Client Request: agent-device alert"] --> B["Command Definition: alertCommandFacet\n(src/commands/capture/alert.ts)"]
  B --> C["XCTest Runner Seam: resolveAlert()\n(RunnerTests+Alert.swift)"]
  C --> D{"Check Source"}
  D -->|System Level| E["resolveBlockingSystemModal()\n(RunnerTests+Alert.swift)"]
  D -->|App Modal| F["app.alerts.allElementsBoundByIndex\n(RunnerTests+Alert.swift)"]
  D -->|Dismiss Popup| G["firstDismissPopupWindow()\n(RunnerTests+Alert.swift)"]
  E --> H["Construct RunnerAlert"]
  F --> H
  G --> H
  H --> I["Evaluate via RunnerAlertButtonChoice\n(RunnerAlertButtonChoice.swift)"]

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
```

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:1-61](), [src/commands/capture/alert.ts:46-57]()

---

## 2. Button Choice Contract and Safety Rules

To avoid unintended authorizations (addressing bug `#3627` where localized prompts could trigger accidental affirmative clicks), `agent-device` enforces a strict label preference evaluation model via `RunnerAlertButtonChoice` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:17-43]() and the shared `alert-contract.ts` [packages/contracts/src/alert-contract.ts:114-148]().

### Preference Tables
- **Accept Preferences**: Includes regular expressions matching `allow while using app`, `ok`, `continue`, `confirm`, `done`, and one-time grants (`allow once`, `only this time`) [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:18-23]().
- **Dismiss Preferences**: Includes patterns matching `cancel`, `deny`, `don't allow`, `not now`, `dismiss`, and `ask app not to track` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:24-27]().

When executing an `accept` or `dismiss` operation, `buttonIndex(for:action:popupMarkerSurface:)` iterates through preference patterns. If multiple matching elements have equal rank, or if no known decline label matches during a `dismiss` command, the runner refuses to tap, returning `ALERT_BUTTON_NOT_FOUND` (`details.runnerErrorCode`) to prevent guessing on localized or unknown strings [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:29-37]().

```mermaid
graph TD
  A["Action Input: alert accept/dismiss"] --> B["RunnerAlertButtonChoice.buttonIndex()\n(RunnerAlertButtonChoice.swift)"]
  B --> C{"Action Type?"}
  C -->|Accept| D["Evaluate ACCEPT_LABEL_PREFERENCES\n(RunnerAlertButtonChoice.swift)"]
  C -->|Dismiss| E["Evaluate DISMISS_LABEL_PREFERENCES\n(RunnerAlertButtonChoice.swift)"]
  D --> F{"Match Found?"}
  E --> G{"Match Found?"}
  F -->|Yes| H["Return Matching Button Index"]
  F -->|No| I["Refuse: ALERT_BUTTON_NOT_FOUND\n(alert-contract.ts)"]
  G -->|Yes| H
  G -->|No| J{"Popup Marker Surface?"}
  J -->|Yes| K["Pick Last Actionable Element"]
  J -->|No| I

  style A fill:none,stroke:#000,stroke-width:1px
  style B fill:none,stroke:#000,stroke-width:1px
  style C fill:none,stroke:#000,stroke-width:1px
  style D fill:none,stroke:#000,stroke-width:1px
  style E fill:none,stroke:#000,stroke-width:1px
  style F fill:none,stroke:#000,stroke-width:1px
  style G fill:none,stroke:#000,stroke-width:1px
  style H fill:none,stroke:#000,stroke-width:1px
  style I fill:none,stroke:#000,stroke-width:1px
  style J fill:none,stroke:#000,stroke-width:1px
  style K fill:none,stroke:#000,stroke-width:1px
```

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAlertButtonChoice.swift:1-43](), [packages/contracts/src/alert-contract.ts:1-148]()

---

## 3. Blocking System Modal Resolution

Before inspecting application-level alerts, non-macOS Apple targets invoke `resolveBlockingSystemModal` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:36-45](). This step checks for system-level overlays, permissions dialogs spawned by system daemons, or AccessorySetupKit pickers that intercept target application focus.

If a blocking modal is detected, it is wrapped as a `RunnerAlert` with `.blockingSystemModal` source attribution [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:4-5, 37-40](). If absent, resolution proceeds to standard application alert queries [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:42-60]().

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Alert.swift:30-61]()

---

## 4. Apple Launch Confirmation Pipeline

Application launch workflows on Apple platforms rely on pre-warming mechanisms and state verification checks to confirm that target apps transition successfully from cold states without hanging on unhandled startup modals.

As tested in `lifecycle.test.ts` and managed via platform runtime components, application lifecycle operations coordinate pre-warm runners, health checks, and state resets [packages/platform-apple/src/lifecycle.test.ts:16-59]() to guarantee that target binaries are active before command execution begins.

Sources: [packages/platform-apple/src/lifecycle.test.ts:1-60]()

---

