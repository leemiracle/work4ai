<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 5 iOS Physical Device Support · fetched 2026-11-19 -->

# iOS Physical Device Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ios.ts](src/ios.ts)

</details>



## Purpose and Scope

This document provides an overview of the architecture, requirements, and components that enable `mobile-mcp` to control physical iOS devices. It covers device discovery, connection establishment, and the integration of external tools (`go-ios` CLI and `WebDriverAgent`) required for iOS device automation.

For detailed implementation of the `IosRobot` class, see [IosRobot Implementation](#5.1). For `go-ios` CLI integration details, see [go-ios Integration](#5.2). For `WebDriverAgent` setup and usage on physical devices, see [WebDriverAgent for Physical Devices](#5.3). For networking requirements on modern iOS versions, see [iOS Tunnel Requirements](#5.4).

**Sources:** [src/ios.ts:1-243]()

---

## Architecture Overview

Physical iOS device support in `mobile-mcp` employs a dual-tool architecture where device management operations use the `go-ios` CLI, while UI automation operations use `WebDriverAgent` over HTTP. This separation is necessary because iOS devices do not expose the same direct control interfaces that simulators provide through `xcrun simctl`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["'Tap the Login button'"]
        UserQuery["'List my apps'"]
    end

    subgraph "Code Entity Space: src/ios.ts"
        IosRobot["class IosRobot"]
        IosManager["class IosManager"]
        wdaFunc["wda() factory method"]
        iosFunc["ios() CLI wrapper"]
    end

    subgraph "External Tooling"
        GoIos["go-ios CLI (ios)"]
        WDA["WebDriverAgent (WDA)"]
    end

    UserIntent --> IosRobot
    UserQuery --> IosRobot
    
    IosRobot --> wdaFunc
    IosRobot --> iosFunc
    
    wdaFunc --> WDA
    iosFunc --> GoIos
    
    IosManager -- "discovers" --> IosRobot
```

**Diagram: Mapping User Intent to iOS Code Entities**

The `IosManager` class handles device enumeration by invoking `go-ios` to list connected devices [src/ios.ts:245-267](). The `IosRobot` class implements the `Robot` interface and delegates operations to either `go-ios` (for app lifecycle management) or `WebDriverAgent` (for UI interactions) [src/ios.ts:43-243]().

**Sources:** [src/ios.ts:43-267](), [src/ios.ts:34-41]()

---

## Requirements

### Software Requirements

| Component | Code Reference | Purpose |
|-----------|----------------|---------|
| `go-ios` CLI | `getGoIosPath()` [src/ios.ts:34-41]() | Device communication and app management |
| `WebDriverAgent` | `class WebDriverAgent` [src/ios.ts:4]() | UI automation via W3C WebDriver protocol |
| iOS Tunnel | `isTunnelRequired()` [src/ios.ts:105-109]() | Network bridge for WDA on iOS 17+ |

### Network Requirements

| Port | Constant | Purpose |
|------|----------|---------|
| `60105` | `IOS_TUNNEL_PORT` [src/ios.ts:9]() | iOS tunnel endpoint (iOS 17+ required) |
| `8100` | `WDA_PORT` [src/ios.ts:8]() | Port forwarding target for `WebDriverAgent` |

**Sources:** [src/ios.ts:8-9](), [src/ios.ts:34-41](), [src/ios.ts:105-109]()

---

## Operational Model

The `IosRobot` class divides responsibilities between `go-ios` CLI and `WebDriverAgent` based on the operation type.

### Operation Delegation Table

| Operation Category | Tool Used | IosRobot Method | Underlying Implementation |
|-------------------|-----------|-----------------|---------------------------|
| App Management | `go-ios` | `listApps()` | `ios("apps", "--list")` [src/ios.ts:126-139]() |
| Lifecycle | `go-ios` | `launchApp()` | `ios("launch", pkg)` [src/ios.ts:141-153]() |
| UI Interaction | `WDA` | `tap()` | `wda.tap(x, y)` [src/ios.ts:200-203]() |
| Screen Content | `WDA` | `getElementsOnScreen()` | `wda.getElementsOnScreen()` [src/ios.ts:215-218]() |
| System Input | `WDA` | `pressButton()` | `wda.pressButton(button)` [src/ios.ts:195-198]() |

**Sources:** [src/ios.ts:126-218]()

---

## Port Forwarding and Tunneling

Physical iOS devices require network tunneling to expose `WebDriverAgent`'s HTTP server to the host machine. The `IosRobot` performs a multi-stage validation before allowing WDA operations.

```mermaid
sequenceDiagram
    participant Robot as IosRobot
    participant Net as node:net (Socket)
    participant WDA as WebDriverAgent Client

    Robot->>Robot: wda() called
    Robot->>Robot: getIosVersion()
    
    alt iOS Version >= 17
        Robot->>Robot: assertTunnelRunning()
        Robot->>Net: isListeningOnPort(60105)
        Net-->>Robot: true/false
    end

    Robot->>Net: isListeningOnPort(8100)
    Net-->>Robot: true/false

    Robot->>WDA: wda.isRunning()
    WDA-->>Robot: HTTP Status 200
    
    Note over Robot: Robot ready for UI commands
```

**Diagram: WDA Connection Validation Flow**

The `wda()` factory method [src/ios.ts:78-93]() ensures the environment is ready by:
1. Checking if a tunnel is required via `isTunnelRequired()` [src/ios.ts:105-109]().
2. Verifying the tunnel port (60105) is active [src/ios.ts:62-64]().
3. Verifying the WDA forwarding port (8100) is active [src/ios.ts:66-68]().
4. Confirming the WDA server responds to status requests [src/ios.ts:88-90]().

**Sources:** [src/ios.ts:48-93](), [src/ios.ts:105-109]()

---

## iOS Version Considerations

iOS 17 introduced significant changes to device communication protocols. `IosRobot` detects the version using the `ios info` command [src/ios.ts:99-103]() and adjusts its requirements accordingly.

*   **iOS < 17**: Standard port forwarding for WDA is typically sufficient.
*   **iOS 17+**: Requires an active tunnel process (on port 60105) to bridge communication between the host and the device's secure communication layer [src/ios.ts:105-109]().

For details on setting up this tunnel, see [iOS Tunnel Requirements](#5.4).

**Sources:** [src/ios.ts:99-109]()

---

## Error Handling

The implementation uses `ActionableError` to provide descriptive feedback when physical device prerequisites are missing. For example, if the tunnel is required but not detected, `assertTunnelRunning()` throws an error with a link to setup instructions [src/ios.ts:70-76](). Similar checks exist for `go-ios` installation and WDA availability [src/ios.ts:82-90]().

**Sources:** [src/ios.ts:70-90](), [src/ios.ts:169-170]()

---

