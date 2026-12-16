<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 4 Platform Implementations · fetched 2026-11-16 -->

# Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/contracts/src/client-system.ts](packages/contracts/src/client-system.ts)
- [packages/contracts/src/device-rotation.ts](packages/contracts/src/device-rotation.ts)
- [packages/contracts/src/facades/device.ts](packages/contracts/src/facades/device.ts)
- [packages/contracts/src/platform-runtime-operations.ts](packages/contracts/src/platform-runtime-operations.ts)
- [packages/contracts/src/platform-runtime-unavailable.test.ts](packages/contracts/src/platform-runtime-unavailable.test.ts)
- [packages/contracts/src/platform-runtime-unavailable.ts](packages/contracts/src/platform-runtime-unavailable.ts)
- [packages/contracts/src/telephony-input.test.ts](packages/contracts/src/telephony-input.test.ts)
- [packages/contracts/src/telephony-input.ts](packages/contracts/src/telephony-input.ts)
- [packages/contracts/src/telephony-runtime.ts](packages/contracts/src/telephony-runtime.ts)
- [packages/platform-android/src/runtime.test.ts](packages/platform-android/src/runtime.test.ts)
- [packages/platform-android/src/runtime.ts](packages/platform-android/src/runtime.ts)
- [packages/platform-apple/src/runtime.test.ts](packages/platform-apple/src/runtime.test.ts)
- [packages/platform-apple/src/runtime.ts](packages/platform-apple/src/runtime.ts)
- [packages/platform-harmonyos/src/runtime.test.ts](packages/platform-harmonyos/src/runtime.test.ts)
- [packages/platform-harmonyos/src/runtime.ts](packages/platform-harmonyos/src/runtime.ts)
- [packages/platform-linux/src/runtime.test.ts](packages/platform-linux/src/runtime.test.ts)
- [packages/platform-linux/src/runtime.ts](packages/platform-linux/src/runtime.ts)
- [packages/platform-vega/src/runtime.test.ts](packages/platform-vega/src/runtime.test.ts)
- [packages/platform-vega/src/runtime.ts](packages/platform-vega/src/runtime.ts)
- [packages/platform-web/src/runtime.test.ts](packages/platform-web/src/runtime.test.ts)
- [packages/platform-web/src/runtime.ts](packages/platform-web/src/runtime.ts)
- [packages/provider-limrun/src/app-log-runtime.test.ts](packages/provider-limrun/src/app-log-runtime.test.ts)
- [packages/provider-limrun/src/app-log-runtime.ts](packages/provider-limrun/src/app-log-runtime.ts)
- [packages/provider-limrun/src/interaction-operations.ts](packages/provider-limrun/src/interaction-operations.ts)
- [packages/provider-webdriver/src/platform-runtime.test.ts](packages/provider-webdriver/src/platform-runtime.test.ts)
- [packages/provider-webdriver/src/platform-runtime.ts](packages/provider-webdriver/src/platform-runtime.ts)
- [packages/session-journal/src/__tests__/session-event-action.test.ts](packages/session-journal/src/__tests__/session-event-action.test.ts)
- [packages/session-journal/src/session-event-action-presentation.ts](packages/session-journal/src/session-event-action-presentation.ts)
- [src/commands/system/index.test.ts](src/commands/system/index.test.ts)
- [src/commands/system/index.ts](src/commands/system/index.ts)
- [src/commands/system/output.ts](src/commands/system/output.ts)
- [src/mcp/__tests__/command-tools-system-schemas.test.ts](src/mcp/__tests__/command-tools-system-schemas.test.ts)
- [src/platform-runtime-gateway.test.ts](src/platform-runtime-gateway.test.ts)
- [src/platform-runtime-gateway.ts](src/platform-runtime-gateway.ts)

</details>



`agent-device` provides a unified automation interface across multiple platforms and providers. The architecture abstracts platform-specific interactions through request-bound platform runtimes (`PlatformRuntimeOperations`), which bridge high-level daemon requests to platform-native automation backends such as `simctl`/`devicectl` for Apple, `adb` for Android, AT-SPI2 for Linux, CDP for Web, `hdc` for HarmonyOS, and runtimes for Amazon Vega OS/TV [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/platform-android/src/runtime.ts:1-70](), [packages/platform-web/src/runtime.ts:1-67]().

For details on each specific platform and its runtime mechanics, see the child pages:
- iOS and macOS Platform ([iOS and macOS Platform](#4.1))
- Android Platform ([Android Platform](#4.2))
- Linux, Web, HarmonyOS, and Vega Platforms ([Linux, Web, HarmonyOS, and Vega Platforms](#4.3))
- Native Helpers ([Native Helpers (macOS, Android APKs, Snapshot Bridge)](#4.4))
- Platform Runtime Gateway and Host Kit ([Platform Runtime Gateway and Host Kit](#4.5))

---

## Overview of Supported Platforms

The platform architecture standardizes capabilities through a set of uniform runtime operation contracts (`PlatformRuntimeOperations`) managed by platform-specific owners (`PlatformRuntimeOwner`) [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/contracts/src/platform-runtime.ts:34-47](). 

The table below outlines the primary platform families, their supported targets, and their execution backends:

| Platform Family | Target Kinds | Primary Tooling / Backend | Runtime Module / Owner |
| :--- | :--- | :--- | :--- |
| **Apple** (`apple`) | Mobile, TV, Desktop, Watch, Vision | `simctl`, `devicectl`, XCTest runner, Accessibility APIs | `createApplePlatformRuntime` [packages/platform-apple/src/runtime.ts]() |
| **Android** (`android`) | Mobile, TV, Foldable | `adb`, UIAutomator, helper APKs | `createAndroidPlatformRuntime` [packages/platform-android/src/runtime.ts:1-70]() |
| **Web** (`web`) | Browser / Desktop | Chrome DevTools Protocol (`agent-browser`) | `createWebPlatformRuntime` [packages/platform-web/src/runtime.ts:1-68]() |
| **Linux** (`linux`) | Desktop | AT-SPI2 D-Bus accessibility bridge | `createLinuxPlatformRuntime` [packages/platform-linux/src/runtime.ts]() |
| **HarmonyOS** (`harmonyos`) | Mobile, TV | `hdc` (HarmonyOS Device Connector) | `createHarmonyOSPlatformRuntime` [packages/platform-harmonyos/src/runtime.ts]() |
| **Vega / TV** (`vega`) | TV / Embedded | Vega OS remote protocols and runtimes | `createVegaPlatformRuntime` [packages/platform-vega/src/runtime.ts]() |

Sources: [packages/contracts/src/platform-runtime-operations.ts:64-95](), [packages/platform-android/src/runtime.ts:1-70](), [packages/platform-web/src/runtime.ts:1-68]()

---

## Platform Runtime Gateway

The platform gateway (`createComposedPlatformRuntimeGateway`) dynamically resolves and loads the appropriate platform runtime module based on device parameters and capabilities [src/platform-runtime-gateway.ts](). It ensures lazy initialization of platform drivers, verifying whether operations are available via local toolchains or provider runtimes [src/platform-runtime-gateway.test.ts:30-127]().

```mermaid
graph TD
  subgraph "Gateway Space"
    Gateway["createComposedPlatformRuntimeGateway (src/platform-runtime-gateway.ts)"]
    Inspect["inspectFacts(device)"]
    Bind["bind(intent, scope)"]
  end

  subgraph "Code Entity Space"
    AppleRuntime["createApplePlatformRuntime (packages/platform-apple/src/runtime.ts)"]
    AndroidRuntime["createAndroidPlatformRuntime (packages/platform-android/src/runtime.ts)"]
    WebRuntime["createWebPlatformRuntime (packages/platform-web/src/runtime.ts)"]
    WebDriverOwner["createWebDriverPlatformRuntimeOwner (packages/provider-webdriver/src/platform-runtime.ts)"]
  end

  Gateway --> Inspect
  Gateway --> Bind
  Inspect -- "platform: apple" --> AppleRuntime
  Inspect -- "platform: android" --> AndroidRuntime
  Inspect -- "platform: web" --> WebRuntime
  Inspect -- "provider mode" --> WebDriverOwner
```
Sources: [src/platform-runtime-gateway.ts](), [src/platform-runtime-gateway.test.ts:30-127](), [packages/provider-webdriver/src/platform-runtime.ts:1-51]()

---

## Capability Admittance and Unavailability

Each platform runtime explicitly declares its operation facts (`RuntimeFacts`), classifying every supported or unsupported action (e.g., screenshot capture, gesture execution, text input, navigation) with reasons such as `unsupported-platform-leaf`, `unsupported-device-kind`, or `unsupported-provider-mode` [packages/contracts/src/platform-runtime-unavailable.ts:35-79](), [packages/platform-android/src/runtime.ts:71-138](), [packages/platform-web/src/runtime.ts:68-140]().

```mermaid
graph LR
  subgraph "Natural Language Space"
    CheckCap["'Is screen recording supported on this target?'"]
  end

  subgraph "Code Entity Space"
    RuntimeFacts["RuntimeFacts (packages/contracts/src/platform-runtime.ts)"]
    AndroidFacts["androidRuntimeFacts (packages/platform-android/src/runtime.ts)"]
    WebFacts["webLifecycleFacts (packages/platform-web/src/runtime.ts)"]
    Unavailable["unavailableFact (packages/contracts/src/platform-runtime-unavailable.ts)"]
  end

  CheckCap --> RuntimeFacts
  RuntimeFacts --> AndroidFacts
  RuntimeFacts --> WebFacts
  AndroidFacts --> Unavailable
  WebFacts --> Unavailable
```
Sources: [packages/contracts/src/platform-runtime.ts:34-47](), [packages/contracts/src/platform-runtime-unavailable.ts:35-79](), [packages/platform-android/src/runtime.ts:71-138](), [packages/platform-web/src/runtime.ts:68-140]()

---

## Child Page References

- For iOS and macOS automation details, see [iOS and macOS Platform](#4.1).
- For Android ADB transport and execution details, see [Android Platform](#4.2).
- For Linux, Web, HarmonyOS, and Vega platforms, see [Linux, Web, HarmonyOS, and Vega Platforms](#4.3).
- For native helpers (`macos-helper`, snapshot APKs), see [Native Helpers (macOS, Android APKs, Snapshot Bridge)](#4.4).
- For the platform runtime gateway and host primitives, see [Platform Runtime Gateway and Host Kit](#4.5).

---

