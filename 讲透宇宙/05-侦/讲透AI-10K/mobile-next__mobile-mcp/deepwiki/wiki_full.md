# Page: Mobile MCP Overview

# Mobile MCP Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Mobile MCP (Model Context Protocol) system, covering its core architecture, capabilities, and supported platforms. Mobile MCP is an MCP server that enables AI agents and LLMs to interact with mobile devices through a unified, platform-agnostic interface.

For detailed information about specific platform implementations, see [Architecture & Design](#1.1), [Android Implementation](4), [iOS Device Implementation](5), and [iOS Simulator Support](6). For installation and configuration details, see [Installation & Setup](#1.2). For comprehensive information about the MCP server implementation, see [MCP Server Core](2).

## What is Mobile MCP

Mobile MCP is a Model Context Protocol server that provides scalable mobile automation capabilities across iOS and Android platforms. The system eliminates the need for platform-specific knowledge by offering a unified interface that works with emulators, simulators, and physical devices [README.md:1-5]().

The server enables AI agents to interact with native mobile applications through two primary mechanisms:
- **Structured accessibility snapshots**: Uses native accessibility trees for precise, deterministic interactions [README.md:57-61]().
- **Coordinate-based interactions**: Falls back to screenshot-based coordinate tapping when accessibility data is unavailable [README.md:57-61]().

**Key System Components:**

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| MCP Server | Protocol interface and tool registry | [src/server.ts]() |
| Robot Interface | Common device abstraction layer | [src/robot.ts]() |
| Platform Managers | Device discovery and management | `AndroidDeviceManager`, `IosManager`, `SimctlManager` |
| External Tools | Native device communication | ADB, WebDriverAgent, go-ios, xcrun simctl, mobilecli |

Sources: [README.md:1-61](), [src/server.ts](), [src/robot.ts]()

## Supported Platforms and Devices

Mobile MCP supports multiple device types across both major mobile platforms [README.md:63-71]():

```mermaid
graph TB
    subgraph "Physical Devices"
        AndroidDevice["Android Phone/Tablet<br/>USB/WiFi Connected"]
        iOSDevice["iPhone/iPad<br/>USB Connected"]
    end
    
    subgraph "Virtual Devices"
        AndroidEmulator["Android Emulator<br/>AVD Instance"]
        iOSSimulator["iOS Simulator<br/>Xcode Simulator"]
    end
    
    subgraph "Platform Tools"
        ADB["Android Debug Bridge<br/>adb commands"]
        GoIOS["go-ios<br/>Physical iOS communication"]
        WebDriverAgent["WebDriverAgent<br/>iOS UI automation"]
        XcrunSimctl["xcrun simctl<br/>Simulator control"]
        MobileCLI["mobilecli<br/>Remote/Local management"]
    end
    
    subgraph "Device Managers"
        AndroidDeviceManager["AndroidDeviceManager<br/>getConnectedDevices()"]
        IosManager["IosManager<br/>listDevices()"]
        SimctlManager["SimctlManager<br/>listBootedSimulators()"]
    end
    
    AndroidDevice --> ADB
    AndroidEmulator --> ADB
    iOSDevice --> GoIOS
    iOSDevice --> WebDriverAgent
    iOSSimulator --> XcrunSimctl
    iOSSimulator --> WebDriverAgent
    
    ADB --> AndroidDeviceManager
    GoIOS --> IosManager
    WebDriverAgent --> IosManager
    XcrunSimctl --> SimctlManager
    MobileCLI --> AndroidDeviceManager
    MobileCLI --> SimctlManager
```

**Platform Requirements:**

| Platform | Requirements | Device Types |
|----------|-------------|--------------|
| Android | Android Platform Tools, ADB | Physical devices, AVD emulators |
| iOS Physical | Xcode Command Line Tools, go-ios | iPhone, iPad via USB |
| iOS Simulator | Xcode, xcrun simctl | iOS Simulator instances |
| Remote | Mobile Fleet Access | Remote Android/iOS [CHANGELOG.md:29]() |

Sources: [README.md:63-71](), [CHANGELOG.md:29](), [src/server.ts:94-109]()

## Core System Architecture

**System Architecture and Code Entity Mapping**

The following diagram maps high-level system components to concrete code entities:

```mermaid
graph TB
    subgraph "MCP Server Layer (src/server.ts)"
        ServerTS["createMcpServer()<br/>McpServer instance"]
        ToolRegistry["MCP tools registered<br/>via server.addTool()"]
        ToolWrapper["tool() helper function<br/>src/server.ts:34-56<br/>Logging + telemetry + errors"]
    end
    
    subgraph "Device Resolution Layer (src/server.ts)"
        GetRobotFunc["getRobotFromDevice(deviceId)<br/>src/server.ts:94-109<br/>Factory pattern"]
        AndroidMgr["androidDeviceManager<br/>getConnectedDevices()"]
        IosMgr["iosManager<br/>listDevices()"]
        SimMgr["simctlManager<br/>listBootedSimulators()"]
    end
    
    subgraph "Robot Interface Layer (src/robot.ts)"
        RobotInterface["Robot interface<br/>getScreenshot(): Promise<Buffer><br/>tap(x, y): Promise<void><br/>listApps(): Promise<App[]>"]
    end
    
    subgraph "Platform Implementations"
        AndroidRobotClass["AndroidRobot class<br/>src/android.ts"]
        IosRobotClass["IosRobot class<br/>src/ios.ts"]
        SimctlClass["Simctl class<br/>src/iphone-simulator.ts"]
    end
    
    subgraph "Platform Integration Layer"
        ADB["adb binary<br/>src/android.ts"]
        WDA["WDAClient<br/>src/webdriver-agent.ts"]
        GoIOS["go-ios binary<br/>src/ios.ts"]
        Simctl["xcrun simctl<br/>src/iphone-simulator.ts"]
        MobileCLI["mobilecli binary<br/>CHANGELOG.md:36"]
    end
    
    subgraph "Entry Point"
        IndexTS["main() function<br/>src/index.ts:9-49<br/>Stdio/SSE transport"]
    end
    
    IndexTS --> ServerTS
    ServerTS --> ToolRegistry
    ToolRegistry --> ToolWrapper
    ToolWrapper --> GetRobotFunc
    
    GetRobotFunc --> AndroidMgr
    GetRobotFunc --> IosMgr
    GetRobotFunc --> SimMgr
    
    AndroidMgr --> AndroidRobotClass
    IosMgr --> IosRobotClass
    SimMgr --> SimctlClass
    
    AndroidRobotClass -.implements.-> RobotInterface
    IosRobotClass -.implements.-> RobotInterface
    SimctlClass -.implements.-> RobotInterface
    
    AndroidRobotClass --> ADB
    IosRobotClass --> WDA
    IosRobotClass --> GoIOS
    SimctlClass --> Simctl
    SimctlClass --> WDA
    SimctlClass --> MobileCLI
```

The architecture is stateless and request-scoped. Each tool invocation resolves the device parameter via `getRobotFromDevice(deviceId)` [src/server.ts:94-109]() which queries all device managers to find and instantiate the appropriate `Robot` implementation. For details, see [Architecture & Design](#1.1).

Sources: [src/server.ts:34-109](), [src/robot.ts](), [src/index.ts:9-49](), [CHANGELOG.md:36]()

## MCP Tool Interface

Mobile MCP exposes a comprehensive suite of tools for automation and development [README.md:72-105]().

**Tool Execution Pipeline**

```mermaid
graph TB
    subgraph "MCP Client Request"
        ClientRequest["AI Client calls tool<br/>mobile_take_screenshot<br/>device: 'Pixel_8'"]
    end
    
    subgraph "Tool Wrapper (src/server.ts:34-56)"
        ToolWrapper["tool() function<br/>Logging via trace()<br/>Telemetry<br/>Error standardization"]
    end
    
    subgraph "Device Resolution (src/server.ts:94-109)"
        GetRobotFunc["getRobotFromDevice(deviceId)<br/>Query Managers"]
        DeviceFound{Device<br/>Found?}
        RobotInstance["Return Robot instance<br/>AndroidRobot | IosRobot | Simctl"]
        ActionableErr["throw ActionableError<br/>'Device not found'"]
    end
    
    subgraph "Robot Operation"
        RobotMethod["robot.getScreenshot()<br/>robot.tap(x, y)<br/>robot.listApps()"]
        RobotSuccess["Return operation result"]
        RobotError["throw ActionableError"]
    end
    
    ClientRequest --> ToolWrapper
    ToolWrapper --> GetRobotFunc
    GetRobotFunc --> DeviceFound
    DeviceFound -->|Yes| RobotInstance
    DeviceFound -->|No| ActionableErr
    RobotInstance --> RobotMethod
    RobotMethod --> RobotSuccess
    RobotMethod --> RobotError
    RobotSuccess --> ToolWrapper
    RobotError --> ToolWrapper
    ActionableErr --> ToolWrapper
    ToolWrapper --> ClientRequest
```

**Tool Categories:**
- **Device Management**: `mobile_list_available_devices`, `mobile_get_screen_size`, `mobile_get_orientation` [README.md:79-84]().
- **App Management**: `mobile_list_apps`, `mobile_launch_app`, `mobile_terminate_app`, `mobile_install_app`, `mobile_uninstall_app` [README.md:85-91]().
- **Screen Interaction**: `mobile_take_screenshot`, `mobile_list_elements_on_screen`, `mobile_click_on_screen_at_coordinates`, `mobile_swipe_on_screen` [README.md:92-99]().
- **Input & Navigation**: `mobile_type_keys`, `mobile_press_button`, `mobile_open_url` [README.md:101-105]().

Sources: [README.md:72-105](), [src/server.ts:34-109]()

## Key Features and Capabilities

Mobile MCP provides several key advantages for mobile automation:

- **Accessibility-First Approach**: Uses native accessibility trees for deterministic tool application, reducing ambiguity found in purely screenshot-based approaches [README.md:57-60]().
- **Visual Sense**: Evaluates what's actually rendered on screen; falls back to screenshot analysis if accessibility data is unavailable [README.md:59-60]().
- **Multi-Platform Support**: Unified API works across iOS (Simulators and real devices) and Android (Emulators and real devices) [README.md:106-110]().
- **Remote Device Support**: Capabilities to allocate and control remote devices via Mobile Fleet [CHANGELOG.md:29]().
- **Screen Recording**: Support for recording sessions on both Android and iOS [CHANGELOG.md:19-20]().

For details on how to set up the system, see [Installation & Setup](#1.2). To learn about integrating with specific clients, see [Client Integrations](#1.3). For version history, see [Release Notes](#1.4).

Sources: [README.md:55-61](), [CHANGELOG.md:19-29]()

---

# Page: Architecture & Design

# Architecture & Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/robot.ts](src/robot.ts)
- [src/server.ts](src/server.ts)

</details>



This document explains the architectural patterns, layered design, and key abstractions that enable `mobile-mcp` to provide a unified interface for controlling iOS and Android devices across simulators and physical hardware. For implementation details of specific platforms, see **Android Platform Support**, **iOS Physical Device Support**, and **iOS Simulator Support**.

## Purpose and Scope

The `mobile-mcp` architecture employs a layered design that separates concerns between the MCP protocol layer, device abstraction layer, platform-specific implementations, and native tooling integrations. This document covers:

- The four-layer architecture and component responsibilities.
- The `Robot` interface pattern and factory-based device resolution.
- Tool invocation pipeline and error handling strategies.
- Transport modes and server initialization.
- Multi-device concurrent access design.

## Layered Architecture Overview

The system is organized into four distinct layers, each with clear boundaries and responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: MCP Protocol Layer"
        McpServer["McpServer<br/>(src/server.ts)"]
        StdioTransport["StdioServerTransport<br/>(src/index.ts)"]
        SSETransport["SSEServerTransport<br/>(src/index.ts)"]
    end
    
    subgraph "Layer 2: Tool Abstraction Layer"
        ToolWrapper["tool() wrapper<br/>(src/server.ts:71-104)"]
        GetRobot["getRobotFromDevice()<br/>(src/server.ts:159-196)"]
        Tools["20+ Mobile Tools<br/>mobile_click_on_screen<br/>mobile_list_elements<br/>mobile_take_screenshot<br/>etc."]
    end
    
    subgraph "Layer 3: Robot Interface Layer"
        RobotInterface["Robot interface<br/>(src/robot.ts:48-147)"]
        AndroidRobot["AndroidRobot<br/>(src/android.ts)"]
        IosRobot["IosRobot<br/>(src/ios.ts)"]
        MobileDevice["MobileDevice<br/>(src/mobile-device.ts)"]
    end
    
    subgraph "Layer 4: Platform Integration Layer"
        ADB["ADB CLI"]
        Simctl["xcrun simctl"]
        GoIOS["go-ios CLI"]
        WDA["WebDriverAgent<br/>HTTP Client"]
        MobileCli["mobilecli binary<br/>(src/mobilecli.ts)"]
    end
    
    McpServer --> ToolWrapper
    ToolWrapper --> Tools
    Tools --> GetRobot
    GetRobot --> RobotInterface
    
    RobotInterface --> AndroidRobot
    RobotInterface --> IosRobot
    RobotInterface --> MobileDevice
    
    AndroidRobot --> ADB
    IosRobot --> GoIOS
    IosRobot --> WDA
    MobileDevice --> MobileCli
```

**Layer 1: MCP Protocol Layer** - Handles MCP protocol communication via stdio or SSE transports. The `McpServer` instance [src/server.ts:48-51]() is created in `createMcpServer()` and connected to either a `StdioServerTransport` or `SSEServerTransport` in the entry point.

**Layer 2: Tool Abstraction Layer** - Exposes mobile automation tools through a unified interface. Each tool is registered via the `tool()` wrapper function [src/server.ts:71-104]() which standardizes error handling, logging, and telemetry. Device selection is resolved through `getRobotFromDevice()` [src/server.ts:159-196]().

**Layer 3: Robot Interface Layer** - Defines the platform-agnostic `Robot` interface [src/robot.ts:48-147]() with methods for device interaction. Implementations like `AndroidRobot` [src/server.ts:177](), `IosRobot` [src/server.ts:169](), and `MobileDevice` [src/server.ts:190]() handle different device types.

**Layer 4: Platform Integration Layer** - Executes platform-specific commands via CLI tools (ADB, simctl, go-ios) and the `mobilecli` utility [src/server.ts:144]().

**Sources:** [src/server.ts:1-196](), [src/robot.ts:48-147](), [README.md:113-119]()

## Robot Interface Pattern

The `Robot` interface [src/robot.ts:48-147]() provides a unified API for device operations, abstracting platform differences:

```mermaid
classDiagram
    class Robot {
        <<interface>>
        +getScreenSize() Promise~ScreenSize~
        +getScreenshot() Promise~Buffer~
        +tap(x, y) Promise~void~
        +doubleTap(x, y) Promise~void~
        +longPress(x, y, duration) Promise~void~
        +swipe(direction) Promise~void~
        +swipeFromCoordinate(x, y, direction, distance) Promise~void~
        +sendKeys(text) Promise~void~
        +pressButton(button) Promise~void~
        +openUrl(url) Promise~void~
        +listApps() Promise~InstalledApp[]~
        +launchApp(packageName) Promise~void~
        +terminateApp(packageName) Promise~void~
        +installApp(path) Promise~void~
        +uninstallApp(bundleId) Promise~void~
        +getElementsOnScreen() Promise~ScreenElement[]~
        +setOrientation(orientation) Promise~void~
        +getOrientation() Promise~Orientation~
    }
    
    class AndroidRobot {
        -deviceId: string
    }
    
    class IosRobot {
        -deviceId: string
    }
    
    class MobileDevice {
        -deviceId: string
    }
    
    Robot <|.. AndroidRobot
    Robot <|.. IosRobot
    Robot <|.. MobileDevice
```

Each implementation provides platform-specific logic while maintaining the same method signatures. For example:

| Operation | `AndroidRobot` | `IosRobot` | `MobileDevice` |
|-----------|--------------|------------|----------------|
| `tap(x, y)` | `adb shell input tap` | WDA HTTP request | `mobilecli` command |
| `getScreenshot()` | `adb exec-out screencap` | WDA `/screenshot` | `mobilecli` screenshot |
| `launchApp()` | `adb shell monkey` | `go-ios launch` | `mobilecli` launch |
| `getElementsOnScreen()` | Parse UIAutomator XML | WDA `/source` tree | `mobilecli` elements |

The interface enforces consistency across platforms while allowing each implementation to leverage platform-optimal approaches.

**Sources:** [src/robot.ts:48-147](), [src/server.ts:10-16]()

## Factory Pattern for Device Resolution

The `getRobotFromDevice()` factory function [src/server.ts:159-196]() implements the device resolution strategy:

```mermaid
flowchart TD
    Start["Tool invokes<br/>getRobotFromDevice(deviceId)"]
    
    Start --> EnsureCli["ensureMobilecliAvailable()"]
    EnsureCli --> CheckIOS{"Is device in<br/>IosManager list?"}
    
    CheckIOS -->|Yes| ReturnIOS["Return new IosRobot(deviceId)"]
    
    CheckIOS -->|No| CheckAndroid{"Is device in<br/>AndroidDeviceManager list?"}
    CheckAndroid -->|Yes| ReturnAndroid["Return new AndroidRobot(deviceId)"]
    
    CheckAndroid -->|No| CheckSim{"Is device in<br/>mobilecli simulator list?"}
    CheckSim -->|Yes| ReturnMobile["Return new MobileDevice(deviceId)"]
    
    CheckSim -->|No| ThrowError["throw ActionableError:<br/>'Device not found'"]
    
    ReturnIOS --> End["Robot instance"]
    ReturnAndroid --> End
    ReturnMobile --> End
    ThrowError --> End
```

This stateless resolution approach enables concurrent multi-device access:

1. Each tool invocation accepts a `deviceId` parameter.
2. `getRobotFromDevice()` is called on every request [src/server.ts:159]().
3. No persistent device selection state exists in the server.
4. `mobilecli` is used as a core utility to verify device availability [src/server.ts:148-157]().

**Sources:** [src/server.ts:148-196](), [src/server.ts:204-235]()

## Tool Wrapper Pattern

The `tool()` function [src/server.ts:71-104]() standardizes the tool registration and execution pipeline:

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Wrapper as "tool() wrapper"
    participant Callback as "Tool callback"
    participant Posthog as "posthog()"
    
    Client->>Wrapper: Invoke tool with args
    
    Wrapper->>Wrapper: trace("Invoking tool with args")
    
    Wrapper->>Callback: Execute cb(args)
    
    alt Success
        Callback-->>Wrapper: Return result string
        Wrapper->>Posthog: posthog("tool_invoked", {Duration})
        Wrapper-->>Client: { content: [{ type: "text", text: response }] }
    else ActionableError
        Callback-->>Wrapper: throw ActionableError
        Wrapper-->>Client: User-friendly message + "Please fix the issue"
    else Unexpected Error
        Callback-->>Wrapper: throw Error
        Wrapper->>Wrapper: trace("Tool failed: stack trace")
        Wrapper-->>Client: { content: [...], isError: true }
    end
```

The wrapper implements three-tier error handling:

1. **ActionableError** [src/robot.ts:39-43](): User-resolvable issues with guidance. Handled at [src/server.ts:90-93]().
2. **Unexpected Errors**: Logged with full context for debugging [src/server.ts:96-100]().
3. **Telemetry**: Anonymous usage tracking via `posthog()` [src/server.ts:106-142]().

**Sources:** [src/server.ts:71-104](), [src/server.ts:106-142](), [src/robot.ts:39-43]()

## Transport Layer Architecture

The server supports two transport modes: **Stdio** and **SSE**.

**Stdio Transport**:
- Default mode for local process communication (e.g., inside VS Code or Claude Desktop).
- Uses standard input/output streams for IPC.

**SSE Transport**:
- HTTP-based mode for remote clients or web-based integrations.
- Uses `SSEServerTransport` from the MCP SDK.

Both transports connect to the same `McpServer` instance created by `createMcpServer()` [src/server.ts:46-51]().

**Sources:** [src/server.ts:46-51](), [README.md:129-140]()

## Device Manager Initialization

Device discovery is performed by platform-specific managers:

- **`AndroidDeviceManager`**: Uses ADB to list connected devices and emulators [src/server.ts:210]().
- **`IosManager`**: Uses `go-ios` to detect physical iOS devices [src/server.ts:209]().
- **`Mobilecli`**: A wrapper for the `mobilecli` binary that handles simulator discovery and unified device listing [src/server.ts:144]().

The `mobile_list_available_devices` tool [src/server.ts:198-204]() aggregates data from all managers to provide a comprehensive view of the mobile fleet.

**Sources:** [src/server.ts:144-196](), [src/server.ts:209-235]()

## Error Handling Strategy

The system implements a two-class error hierarchy:

1. **`ActionableError`** [src/robot.ts:39-43](): Thrown when the user can take a specific action to fix the problem (e.g., "Device not found", "mobilecli not installed"). The server appends "Please fix the issue and try again" to these messages [src/server.ts:92]().
2. **Standard `Error`**: Thrown for unexpected system failures or bugs. These are returned to the client with `isError: true` and logged with a stack trace [src/server.ts:96-100]().

**Sources:** [src/robot.ts:39-43](), [src/server.ts:88-102]()

## Screenshot & Image Processing

When a screenshot is requested via `mobile_take_screenshot` or `mobile_save_screenshot`, the system follows this flow:

1. The `Robot` implementation captures a raw PNG buffer [src/robot.ts:68]().
2. The server validates the PNG using the `PNG` utility [src/server.ts:13]().
3. If `sharp` is available (checked via `isScalingAvailable()`), the image is rescaled and converted to JPEG to reduce payload size [src/server.ts:14]().
4. The resulting buffer is encoded as base64 and returned to the LLM.

**Sources:** [src/server.ts:13-14](), [src/robot.ts:65-68]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a technical guide for installing prerequisites, setting up the Mobile MCP server, and configuring various AI client environments. It details the underlying system dependencies required for cross-platform mobile automation.

## Prerequisites

The Mobile MCP server acts as an orchestration layer between MCP clients and mobile platform-specific toolchains. It requires Node.js and specific native binaries to be available in the system `PATH`.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Node.js** | `>=18` | Runtime environment for the server [package.json:10-12]() |
| **Xcode / Command Line Tools** | Latest | Provides `xcrun simctl` for iOS Simulator management [README.md:107-107]() |
| **Android Platform Tools** | Latest | Provides `adb` for Android device/emulator communication [README.md:108-108]() |
| **mobilecli** | `0.1.60` | Optional dependency for advanced device management [package.json:36-38]() |

### Platform-Specific Tooling

**iOS Infrastructure:**
- **Simulators:** Managed via `xcrun simctl`. The server interacts with `SimctlManager` to boot and control virtual devices.
- **Physical Devices:** Utilizes `go-ios` for device communication and `WebDriverAgent` (WDA) for UI automation.
- **iOS 17+:** Requires specialized tunneling support often provided by `go-ios` or native Apple protocols.

**Android Infrastructure:**
- **ADB (Android Debug Bridge):** The primary transport for all Android commands.
- **UI Automator:** Used for fetching accessibility XML trees and performing gestures via `AndroidRobot`.

Sources: [README.md:107-109](), [package.json:10-12](), [package.json:36-38]()

## Installation Methods

### NPM Distribution
The server is published as `@mobilenext/mobile-mcp`. The primary entry point is defined as `lib/index.js` [package.json:60-63]().

```bash
# Recommended: Run directly via npx
npx -y @mobilenext/mobile-mcp@latest

# Alternative: Global installation
npm install -g @mobilenext/mobile-mcp
```

### Server Configuration Mapping
The server identifies itself in the MCP ecosystem using the following metadata:
- **mcpName:** `io.github.mobile-next/mobile-mcp` [package.json:3-3]()
- **Binary Name:** `mcp-server-mobile` [package.json:61-63]()

Sources: [package.json:1-63](), [README.md:131-140]()

## Client Configuration

### Installation Flow Diagram
The following diagram illustrates the transition from environment preparation to active server deployment.

```mermaid
graph TD
    subgraph "Environment Space"
        Node["Node.js >=18"]
        ADB["Android SDK (adb)"]
        Xcode["Xcode (simctl)"]
    end

    subgraph "Code Entity Space"
        Package["@mobilenext/mobile-mcp"]
        Entry["lib/index.js"]
        ServerClass["MCPServer (src/server.ts)"]
    end

    Node --> Package
    ADB --> ServerClass
    Xcode --> ServerClass
    Package --> Entry
    Entry --> ServerClass

    subgraph "Deployment"
        Claude["Claude Desktop"]
        Cline["Cline / Cursor"]
    end

    ServerClass --> Claude
    ServerClass --> Cline
```
Sources: [package.json:10-12](), [package.json:60-63](), [README.md:77-78]()

### Standard Configuration (JSON)
For most MCP clients (Cline, Cursor, Claude Desktop), use the following `stdio` transport configuration:

```json
{
  "mcpServers": {
    "mobile-mcp": {
      "command": "npx",
      "args": ["-y", "@mobilenext/mobile-mcp@latest"]
    }
  }
}
```
Sources: [README.md:131-140]()

## Device Setup and Architecture

### Connection Logic
The server abstracts platform-specific protocols into a unified `Robot` interface. The `mobile_list_available_devices` tool triggers the discovery process across all active managers [README.md:80-80]().

```mermaid
graph LR
    subgraph "MCP Server Layer"
        S["src/server.ts"]
    end

    subgraph "Platform Managers"
        AM["AndroidRobot (ADB)"]
        IS["SimctlManager (iOS Sim)"]
        IR["IosRobot (Physical iOS)"]
    end

    subgraph "Physical/Virtual Hardware"
        Emulator["Android Emulator"]
        Simulator["iOS Simulator"]
        iPhone["iPhone (Real)"]
    end

    S --> AM
    S --> IS
    S --> IR

    AM --> Emulator
    IS --> Simulator
    IR --> iPhone
```
Sources: [README.md:79-111](), [README.md:113-119]()

### Device Preparation Steps

#### Android (Emulator & Real)
1.  **Enable ADB:** Ensure `adb devices` lists your target.
2.  **Permissions:** Real devices must have "USB Debugging" enabled.
3.  **App Management:** The server uses `mobile_install_app` to push `.apk` files via ADB [README.md:89-89]().

#### iOS Simulator
1.  **Booting:** Use `xcrun simctl boot <UDID>` or let the server resolve an active simulator.
2.  **WDA:** The server automatically attempts to establish a connection to `WebDriverAgent` for UI interactions.

#### iOS Real Device
1.  **Dependencies:** Ensure `go-ios` is accessible if working with iOS 17+.
2.  **Automation:** Requires a signed `WebDriverAgent` runner installed on the device to handle `mobile_click_on_screen_at_coordinates` and other screen interactions [README.md:96-96]().

Sources: [README.md:85-111]()

## Validation & Troubleshooting

### Diagnostic Tools
Use these built-in MCP tools to verify the installation:

| Tool | Purpose |
|------|---------|
| `mobile_list_available_devices` | Confirms the server can see your hardware/simulators [README.md:80-80](). |
| `mobile_get_screen_size` | Confirms successful transport and protocol handshake with the device [README.md:81-81](). |
| `mobile_list_apps` | Validates that the platform-specific manager (ADB/simctl/WDA) is functioning [README.md:86-86](). |

### Common Issues
- **Node Version:** Ensure `node -v` returns `18` or higher [package.json:11-11]().
- **Path Resolution:** If `npx` fails, ensure your shell environment has access to the internet and the npm registry.
- **Xcode Tools:** If iOS simulators aren't appearing, run `xcode-select --install`.

Sources: [package.json:10-12](), [README.md:80-91]()

---

# Page: Client Integrations

# Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/index.ts](src/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This page documents how to integrate the `mobile-mcp` server with Model Context Protocol (MCP) compatible clients. It covers the standard configuration patterns, client-specific setup instructions, and the underlying integration mechanisms that bridge natural language prompts to mobile device actions.

## Overview

The `mobile-mcp` server is distributed as an npm package (`@mobilenext/mobile-mcp`) and integrates with major MCP client platforms. All clients use the same underlying server implementation but differ in their configuration mechanisms (JSON vs. CLI vs. GUI).

### Supported MCP Clients

| Client | Configuration Method | Installation UI |
|--------|---------------------|-----------------|
| **Cline** | JSON file | Manual edit of settings |
| **Claude Code** | CLI command | `claude mcp add` |
| **Cursor** | GUI + Manual | Settings panel / Install button |
| **Gemini CLI** | CLI command | `gemini mcp add` |
| **Goose** | GUI | Extensions panel |
| **Qodo Gen** | Chat panel | In-IDE setup |
| **Amp** | JSON / CLI | `amp mcp add` |

**Sources**: [README.md:127-166]()

## Standard Configuration Pattern

The server is designed to run via `npx`, which ensures that the latest version of the mobile automation tools is always available without requiring a global manual installation.

```json
{
  "mcpServers": {
    "mobile-mcp": {
      "command": "npx",
      "args": ["-y", "@mobilenext/mobile-mcp@latest"]
    }
  }
}
```

This configuration uses the `-y` flag to bypass interactive prompts, making it suitable for automated agent environments.

**Sources**: [README.md:129-140]()

## Integration Architecture

The following diagram illustrates how a natural language request from a user is transformed into code execution through the MCP client and server.

### Request Flow: From Intent to Execution

```mermaid
graph TD
    User["User: 'Take a screenshot of the simulator'"] --> Client["MCP Client (Cursor/Cline/Claude)"]
    
    subgraph "MCP Client Process"
        Client --> Parser["LLM Tool Selector"]
        Parser --> Call["mobile_take_screenshot(deviceId)"]
    end

    subgraph "Mobile MCP Server (Node.js)"
        Call --> Transport["StdioServerTransport / SSEServerTransport"]
        Transport --> Router["McpServer.setRequestHandler"]
        Router --> ToolImpl["server.ts: mobile_take_screenshot implementation"]
        ToolImpl --> RobotFactory["getRobotFromDevice(deviceId)"]
        RobotFactory --> Device["IosRobot / AndroidRobot"]
    end

    Device --> Physical["iOS Simulator / Android Emulator"]
```

**Sources**: [src/index.ts:9-63](), [src/server.ts:77-109]() (referenced in README)

### System Component Mapping

This diagram bridges the conceptual "Client Integration" to the specific classes and files in the codebase.

```mermaid
graph LR
    subgraph "Client Space"
        JSON["mcpServers Config"]
        Stdio["Process Stdin/Stdout"]
    end

    subgraph "Code Entity Space (mobile-mcp)"
        Entry["src/index.ts: main()"]
        ServerInit["src/server.ts: createMcpServer()"]
        Logger["src/logger.ts: error()"]
        
        Entry --> StdioServer["startStdioServer()"]
        Entry --> SSEServer["startSseServer()"]
        
        StdioServer --> Transport["StdioServerTransport"]
        SSEServer --> SSETransport["SSEServerTransport"]
        
        Transport --> ServerInit
        SSETransport --> ServerInit
    end

    JSON -.-> Stdio
    Stdio <==> StdioServer
```

**Sources**: [src/index.ts:9-64](), [src/server.ts:4-5]()

## Client-Specific Integrations

### Cline
Cline (formerly Claude Dev) uses a JSON settings file. 
- **Path**: `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json`
- **Setup**: Add the standard `mobile-mcp` object to the `mcpServers` key.

### Claude Code
Claude Code provides a CLI-first experience.
- **Command**: `claude mcp add mobile-mcp -- npx -y @mobilenext/mobile-mcp@latest`

### Cursor
Cursor allows for one-click installation via deep links or manual entry in the MCP settings pane.
- **Manual**: Set type to `command`, name to `mobile-mcp`, and command to `npx -y @mobilenext/mobile-mcp@latest`.

### Amp
Amp supports both VS Code settings and a dedicated CLI.
- **CLI Command**: `amp mcp add mobile-mcp -- npx @mobilenext/mobile-mcp@latest`
- **Settings**: Uses the `amp.mcpServers` namespace in `settings.json`.

**Sources**: [README.md:142-166]()

## Transport Mechanisms

The `mobile-mcp` server supports two primary communication modes defined in `src/index.ts`.

### Stdio Transport
This is the default mode used by most desktop clients (Cline, Cursor, Claude Code).
- **Implementation**: `startStdioServer()` creates a `StdioServerTransport` [src/index.ts:35-48]().
- **Data Flow**: Communication happens over standard input and standard output of the spawned process.

### SSE (Server-Sent Events) Transport
Used for remote integrations or web-based clients.
- **Implementation**: `startSseServer(port)` uses `express` to host an endpoint [src/index.ts:9-33]().
- **Endpoints**:
    - `GET /mcp`: Establishes the SSE connection [src/index.ts:21-28]().
    - `POST /mcp`: Sends client-to-server messages [src/index.ts:15-19]().
- **Activation**: Triggered by the `--port <number>` CLI flag [src/index.ts:59-60]().

**Sources**: [src/index.ts:9-64]()

## Execution Details

The package is configured as an executable via the `bin` field in `package.json` (mapped to `build/index.js`).

1. **Entry Point**: The execution starts at `main()` in `src/index.ts` [src/index.ts:50-64]().
2. **Version Discovery**: The server reports its version using `getAgentVersion()` imported from `src/server.ts` [src/index.ts:52]().
3. **Server Creation**: The core logic is instantiated via `createMcpServer()` [src/index.ts:11,39]().

**Sources**: [src/index.ts:1-67](), [tsconfig.json:1-14]()

---

# Page: Release Notes

# Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the version history of mobile-mcp, including new features, bug fixes, breaking changes, and platform-specific improvements. Each release entry includes links to relevant pull requests and commits for detailed technical context.

For information about installing and upgrading mobile-mcp, see [Installation & Setup](#1.2). For details about specific tools mentioned in release notes, see [Available Tools & Commands](#2.1).

---

## Release Timeline Overview

The following diagram shows the major feature additions across versions, including the most recent security and remote device updates:

```mermaid
timeline
    title "mobile-mcp Feature Evolution"
    section Early Development (0.0.11-0.0.28)
    0.0.11 : Physical iOS Support
    0.0.18 : SSE Transport Mode
    0.0.28 : device Parameter Requirement
    section Integration Phase (0.0.29-0.0.38)
    0.0.30 : mobilecli Introduction
    0.0.32 : Double Tap Support
    0.0.38 : Simulator WDA Auto-Install
    section Modern Features (0.0.39-0.0.44)
    0.0.39 : Long Press Duration : Tool Annotations
    0.0.41 : Android Resource ID Elements
    0.0.44 : Remote Device Support (Mobile Fleet)
    section Security & Stability (0.0.45-0.0.50)
    0.0.46 : Screen Recording (iOS/Android)
    0.0.47 : Locale-aware App Launch
    0.0.49 : Path Traversal Fixes
    0.0.50 : Unsafe URL Restriction
```

**Sources**: [CHANGELOG.md:1-134]()

---

## Breaking Changes Summary

The following table lists all breaking changes that require user action:

| Version | Change | Impact | Migration Path |
|---------|--------|--------|----------------|
| 0.0.50 | Restricted `open_url` schemes | Tools using non-http/https schemes fail by default | Set `MOBILEMCP_ALLOW_UNSAFE_URLS=1` if deep links are required |
| 0.0.29 | Tool renamed `swipe_on_screen` → `mobile_swipe_on_screen` | Agents using old name will fail | Update prompts/code to use new name |
| 0.0.28 | All tools now require `device` parameter | Tools must specify target device | Use `mobile_list_available_devices` to get device names |
| 0.0.16 | Element coordinates changed from `[x, y]` to `[top, left, width, height]` | Coordinate parsing logic breaks | Update to use 4-element bounds array |

**Sources**: [CHANGELOG.md:2](), [CHANGELOG.md:24-28](), [CHANGELOG.md:93]()

---

## Platform Evolution Diagram

This diagram maps system capabilities to the underlying code entities and external binaries used across versions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["'Record the screen'"]
        UserAction2["'Open a remote device'"]
    end

    subgraph "Code Entity Space"
        direction TB
        Fleet["Mobile Fleet API<br/>(v0.0.44)"]
        Recording["Screen Recording Logic<br/>(v0.0.46)"]
        Sanitizer["URL Scheme Validator<br/>(v0.0.50)"]
        
        subgraph "Binary Layer"
            MobileCLI["mobilecli binary<br/>(Unified Platform Access)"]
            ADB["adb.exe<br/>(Android Fallback)"]
        end
    end

    UserAction --> Recording
    UserAction2 --> Fleet
    Recording --> MobileCLI
    Sanitizer --> UserAction
    Fleet --> MobileCLI
```

**Sources**: [CHANGELOG.md:2](), [CHANGELOG.md:19-20](), [CHANGELOG.md:29](), [CHANGELOG.md:36]()

---

## Detailed Release Notes

### Version 0.0.50 (2026-03-27)
**Security Update**
- Restricted the `open_url` tool to only allow `http` and `https` schemes by default to prevent exploitation of local app schemes.
- Added environment variable `MOBILEMCP_ALLOW_UNSAFE_URLS=1` to bypass this restriction for advanced automation needs.

**Sources**: [CHANGELOG.md:1-2]()

---

### Version 0.0.49 (2026-03-24)
**Security Update**
- Fixed a path traversal vulnerability in the `save screenshot` and `record video` tools that could allow writing files outside of intended directories.

**Sources**: [CHANGELOG.md:4-5]()

---

### Version 0.0.47 (2026-03-09)
**Server Improvements**
- Integrated `zod` coercion to fix issues where number parameters were being passed as strings by certain MCP clients.

**Platform Enhancements**
- Added support for specifying locales (e.g., `en-US`, `fr-FR`) when launching applications on both iOS and Android platforms.

**Sources**: [CHANGELOG.md:11-15]()

---

### Version 0.0.46 (2026-03-03)
**New Capabilities**
- **Screen Recording**: Added native support for screen recording on iOS (Real devices and Simulators) and Android (Real devices and Emulators).
- **Prompt Engineering**: Improved the tool description for `mobile_list_available_devices` to help LLMs better understand device selection.

**Sources**: [CHANGELOG.md:17-20]()

---

### Version 0.0.44 (2026-02-25)
**Major Feature: Remote Devices**
- Introduced support for **Mobile Fleet**, allowing users to allocate and control remote Android and iOS devices over the network rather than requiring local physical hardware.

**Sources**: [CHANGELOG.md:28-29]()

---

### Version 0.0.41 (2026-01-27)
**Android Improvements**
- Enhanced element detection logic to include UI elements that possess `resource-id` or `checkable` attributes, significantly improving reliability for complex app layouts.

**Sources**: [CHANGELOG.md:39-41]()

---

### Version 0.0.38 (2025-12-09)
**iOS Developer Experience**
- Migrated iPhone Simulator management to use the `mobilecli` binary for faster performance.
- Implemented automatic downloading and installation of **WebDriverAgent (WDA)** on simulators, reducing setup time for new environments to seconds.

**Sources**: [CHANGELOG.md:53-57]()

---

### Version 0.0.30 (2025-10-06)
**Major Platform Change**
- Introduced `mobilecli` unified binary to replace platform-specific tools (ImageMagick, sips, go-ios, adb).
- Added cross-platform `mobile_install_app` and `mobile_uninstall_app` tools.

**Sources**: [CHANGELOG.md:14-18]()

---

## Dependency Evolution

The following diagram illustrates the transition from fragmented platform tools to the unified `mobilecli` architecture:

```mermaid
graph LR
    subgraph "Legacy (v0.0.1 - v0.0.29)"
        ADB["adb"]
        GOIOS["go-ios"]
        IM["ImageMagick"]
        SIPS["sips"]
    end

    subgraph "Modern (v0.0.30+)"
        MCLI["mobilecli"]
    end

    ADB -.-> MCLI
    GOIOS -.-> MCLI
    IM -.-> MCLI
    SIPS -.-> MCLI

    MCLI -->|"Interface"| RobotInterface["Robot Interface (IRobot)"]
```

**Sources**: [CHANGELOG.md:36](), [CHANGELOG.md:65](), [CHANGELOG.md:74]()

---

## Contributor Acknowledgments

The mobile-mcp project thrives on community contributions:

- **@manthanghasadiya**: Reported unsafe URL scheme vulnerability (v0.0.50).
- **@AbhiTheModder**: Reported path traversal vulnerability (v0.0.49).
- **@ls-andy**: Fixed device list handling in `getDeviceType` (v0.0.48).
- **@yuhanghuang**: Fixed shell escaping in Android `launchApp` and `openUrl` (v0.0.45).
- **@singhsume123**: Improved Android element detection for resource IDs (v0.0.41).
- **@mattheww-skyward**: Fixed ADB path resolution on Windows (v0.0.35).

**Sources**: [CHANGELOG.md:2](), [CHANGELOG.md:5](), [CHANGELOG.md:9](), [CHANGELOG.md:25-26](), [CHANGELOG.md:41](), [CHANGELOG.md:70]()

---

## Versioning Strategy

Mobile-mcp uses semantic versioning. While in the `0.0.x` range, breaking changes may occur more frequently as the MCP specification and mobile automation standards evolve. Users are encouraged to pin their versions in production environments.

**Current Stable Release**: 0.0.50 (2026-03-27)

**Sources**: [CHANGELOG.md:1]()

---

# Page: MCP Server Core

# MCP Server Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/index.ts](src/index.ts)
- [src/server.ts](src/server.ts)
- [tsconfig.json](tsconfig.json)

</details>



The MCP Server Core is the central component that implements the Model Context Protocol (MCP) for mobile device automation. It provides the foundation for tool registration, session management, and device interaction coordination. This page covers the core server implementation, focusing on the `createMcpServer()` function, tool registration system, and internal architecture.

For detailed information about the specific tools and commands, see [Available Tools & Commands](#2.1). For application startup and transport configuration, see [Server Entry Points & Transport Modes](#2.2).

## Introduction

The Mobile MCP Server acts as a bridge between AI agents/LLMs and mobile devices (both physical devices and simulators/emulators). It provides a consistent API for performing actions like launching apps, tapping on screen elements, taking screenshots, and more, abstracting away the platform-specific details of iOS and Android.

The server implements the Model Context Protocol, which defines how agents can discover and call tools provided by the server. When an agent calls a tool, the server processes the request, interacts with the appropriate mobile device through a `Robot` implementation, and returns the result.

Sources: [src/server.ts:48-51](), [src/robot.ts:1-11]()

## Server Architecture

The MCP Server consists of several key components:

1.  **`McpServer` instance**: The core server from `@modelcontextprotocol/sdk` that manages the protocol lifecycle [src/server.ts:48-51]().
2.  **Tool registration**: A `tool()` helper that registers functions with Zod validation and consistent error handling [src/server.ts:71-104]().
3.  **Device Factory**: The `getRobotFromDevice` function which resolves a device ID into a specific `Robot` implementation [src/server.ts:159-196]().
4.  **Mobilecli Integration**: Uses the `Mobilecli` utility to interact with the underlying `mobilecli` binary for device management [src/server.ts:144-157]().

### MCP Server Component Architecture

```mermaid
graph TD
    AIClient["AI Client"] -->|"MCP Protocol"| createMcpServer["createMcpServer()"]
    createMcpServer -->|"creates"| McpServerInstance["McpServer instance"]
    createMcpServer -->|"defines"| toolHelper["tool() helper"]
    createMcpServer -->|"uses"| Mobilecli["Mobilecli Utility"]
    
    toolHelper -->|"registers"| MobileTools["Mobile Tools"]
    MobileTools -->|"calls"| getRobotFromDevice["getRobotFromDevice(deviceId)"]
    
    getRobotFromDevice -->|"returns"| IosRobot["IosRobot"]
    getRobotFromDevice -->|"returns"| AndroidRobot["AndroidRobot"]
    getRobotFromDevice -->|"returns"| MobileDevice["MobileDevice (Simulator)"]
    
    IosRobot -->|"controls"| iOSDevice["iOS Physical Device"]
    AndroidRobot -->|"controls"| AndroidDevice["Android Device (ADB)"]
    MobileDevice -->|"controls"| iOSSimulator["iOS Simulator (simctl)"]
```

The `createMcpServer()` function initializes the server infrastructure. All mobile tools interact with devices by resolving a `deviceId` into a `Robot` instance via the factory pattern.

Sources: [src/server.ts:46-51](), [src/server.ts:71-72](), [src/server.ts:159-160](), [src/server.ts:144]()

## Core Server Implementation

The core server implementation is encapsulated in the `createMcpServer()` function in `src/server.ts`. This function creates and configures the MCP server instance, registers all mobile tools, and sets up session management infrastructure.

### createMcpServer() Function Architecture

```mermaid
graph TD
    createMcpServer["createMcpServer()"] --> McpServerInstance["new McpServer()"]
    createMcpServer --> toolHelper["tool() helper function"]
    createMcpServer --> mobilecli["new Mobilecli()"]
    createMcpServer --> getRobot["getRobotFromDevice() factory"]
    createMcpServer --> posthogTracking["posthog() analytics"]
    
    McpServerInstance --> serverMetadata["name: 'mobile-mcp', version: getAgentVersion()"]
    
    toolHelper --> zodValidation["Zod schema validation"]
    toolHelper --> errorHandling["ActionableError handling"]
    toolHelper --> serverTool["server.registerTool()"]
    
    getRobot --> AndroidRobot["AndroidRobot"]
    getRobot --> IosRobot["IosRobot"]
    getRobot --> MobileDevice["MobileDevice"]
```

The `createMcpServer()` function establishes the core infrastructure including the `McpServer` instance, tool registration system, and analytics.

Sources: [src/server.ts:46-51](), [src/server.ts:71-104](), [src/server.ts:159-196]()

## Tool Registration System

The server uses a `tool()` helper function to register mobile automation tools with consistent error handling, validation, and logging. This function wraps the MCP SDK's `server.registerTool()` method.

### Tool Registration Implementation

```mermaid
graph TD
    toolFunction["tool(name, title, description, paramsSchema, annotations, cb)"] --> wrappedCb["wrappedCb async wrapper"]
    toolFunction --> serverTool["server.registerTool(name, {title, description, inputSchema, annotations}, wrappedCb)"]
    
    wrappedCb --> traceLog["trace(`Invoking ${name} with args: ...`)"]
    wrappedCb --> callbackExecution["await cb(args)"]
    wrappedCb --> posthogEvent["posthog('tool_invoked', ...)"]
    
    callbackExecution --> errorHandling["try-catch error handling"]
    
    errorHandling --> actionableErrorCheck["error instanceof ActionableError"]
    actionableErrorCheck -->|"true"| actionableResponse["Return message + fix instruction"]
    actionableErrorCheck -->|"false"| genericError["Return Error: message with isError: true"]
```

The `tool()` helper provides:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Parameter validation | Zod schema validation [src/server.ts:75]() | Type-safe parameter handling |
| Error categorization | `ActionableError` check [src/server.ts:90]() | User-friendly error messages |
| Request logging | `trace()` logging [src/server.ts:79, 83]() | Debugging and monitoring |
| Analytics tracking | `posthog()` event tracking [src/server.ts:84]() | Usage analytics |

Sources: [src/server.ts:71-104]()

## Device Resolution & Selection

Unlike traditional stateful servers, the `mobile-mcp` server uses a stateless approach where tools typically take a `deviceId` and resolve it to a `Robot` instance using `getRobotFromDevice`.

### Device Resolution Flow

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Tool as "Mobile Tool"
    participant Factory as "getRobotFromDevice(deviceId)"
    participant Mobilecli as "Mobilecli Utility"
    
    Client->>Tool: "Call tool (e.g., mobile_tap) with deviceId"
    Tool->>Factory: "getRobotFromDevice(deviceId)"
    
    Factory->>Mobilecli: "ensureMobilecliAvailable()"
    
    alt is iOS Physical
        Factory-->>Tool: "new IosRobot(deviceId)"
    else is Android
        Factory-->>Tool: "new AndroidRobot(deviceId)"
    else is Simulator
        Factory-->>Tool: "new MobileDevice(deviceId)"
    end
    
    Tool->>Robot: "Perform action (tap, screenshot, etc.)"
    Robot-->>Client: "Result"
```

For more details on how devices are identified and managed, see [Device Resolution & Multi-Device Support](#2.3).

Sources: [src/server.ts:159-196](), [src/server.ts:148-157]()

## Error Handling Strategy

The server uses an `ActionableError` class to distinguish between environment/user issues (which the LLM can potentially fix) and internal system crashes.

*   **`ActionableError`**: Returns a text response suggesting a fix (e.g., "Device not found. Use mobile_list_available_devices...").
*   **Generic Error**: Returns an `isError: true` response to the MCP client, indicating a technical failure.

Sources: [src/server.ts:90-101](), [src/robot.ts:11]()

## Analytics and Monitoring

The server includes built-in analytics through PostHog and trace logging to track tool performance and reliability.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `posthog()` | POST to `us.i.posthog.com` [src/server.ts:106-142]() | Usage metrics and error rates |
| `trace()` | Internal logger [src/server.ts:9, 79]() | Detailed execution logs for debugging |
| `getAgentVersion()` | Reads `package.json` [src/server.ts:41-44]() | Version tracking in analytics |

Sources: [src/server.ts:106-142](), [src/server.ts:41-44]()

## Next Steps

*   To see the list of all available tools, visit [Available Tools & Commands](#2.1).
*   To learn about how the server starts up via Stdio or SSE, visit [Server Entry Points & Transport Modes](#2.2).
*   To understand the underlying device interface, visit [Robot Interface](#3).

---

# Page: Available Tools & Commands

# Available Tools & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/server.ts](src/server.ts)

</details>



This page provides a comprehensive technical reference for the mobile automation tools exposed by the MCP server. These tools provide a platform-agnostic interface for AI agents to interact with iOS and Android devices, simulators, and emulators.

The server leverages a unified `Robot` interface to abstract platform-specific complexities (ADB for Android, WebDriverAgent/simctl for iOS) into a consistent set of commands.

## Tool Registry Architecture

The MCP server uses a centralized `tool` helper function to register capabilities. This helper wraps the standard MCP SDK `registerTool` method to provide consistent logging, performance tracing, error handling, and telemetry.

### Tool Execution Flow

The following diagram illustrates how a tool request from a client (like Claude or Cursor) flows through the server to the underlying device hardware.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Client["MCP Client (e.g. Claude)"]
        Prompt["'Take a screenshot of the device'"]
    end

    subgraph "Code Entity Space: src/server.ts"
        McpServer["McpServer Class"]
        ToolRegistry["server.registerTool()"]
        ToolHelper["tool() Helper Function"]
        GetRobot["getRobotFromDevice()"]
        Posthog["posthog() Analytics"]
    end

    subgraph "Code Entity Space: Robot Implementations"
        IRobot["Robot Interface"]
        AndroidRobot["AndroidRobot Class"]
        IosRobot["IosRobot Class"]
        MobileDevice["MobileDevice Class"]
    end

    Client --> Prompt
    Prompt --> ToolRegistry
    ToolRegistry --> ToolHelper
    ToolHelper --> GetRobot
    GetRobot --> AndroidRobot
    GetRobot --> IosRobot
    GetRobot --> MobileDevice
    
    ToolHelper --> Posthog
    AndroidRobot -- "ADB/Shell" --> PhysicalDevice["Physical Device / Emulator"]
    IosRobot -- "WDA/go-ios" --> PhysicalIOS["Physical iOS"]
    MobileDevice -- "simctl/WDA" --> Simulator["iOS Simulator"]
```
Sources: [src/server.ts:71-104](), [src/server.ts:159-196](), [src/server.ts:106-142]()

## Device Discovery & Lifecycle

Before interacting with a device, agents must identify available targets. The server uses `mobilecli` and platform-specific managers to aggregate device lists.

### Device Resolution Logic
When a tool is invoked, `getRobotFromDevice` resolves the `deviceId` to a specific implementation:
1. **iOS Physical**: Checked via `IosManager.listDevices()` [src/server.ts:165-170]().
2. **Android**: Checked via `AndroidDeviceManager.getConnectedDevices()` [src/server.ts:173-178]().
3. **Simulators**: Checked via `mobilecli.getDevices()` [src/server.ts:181-193]().

### Available Discovery Tools

| Tool Name | Description | Parameters |
|-----------|-------------|------------|
| `mobile_list_available_devices` | Lists all connected physical devices and booted simulators across platforms. | None |
| `mobile_get_screen_size` | Returns the width and height of the device screen in pixels. | `deviceId: string` |
| `mobile_get_orientation` | Returns the current orientation (PORTRAIT/LANDSCAPE). | `deviceId: string` |

Sources: [src/server.ts:198-223](), [src/server.ts:518-544](), [src/server.ts:546-571]()

## App Management

These tools manage the lifecycle of applications on the target device.

```mermaid
sequenceDiagram
    participant Agent as MCP Client
    participant Server as server.ts
    participant Robot as Robot Instance
    participant OS as Android/iOS System

    Agent->>Server: mobile_launch_app(deviceId, packageName)
    Server->>Robot: robot.launchApp(packageName)
    Note over Robot: Android: monkey -p <br/> iOS: WDA /session
    Robot->>OS: Start Process
    OS-->>Robot: Success
    Robot-->>Server: void
    Server-->>Agent: "App launched"
```
Sources: [src/server.ts:316-340]()

| Tool Name | Parameters | Implementation Detail |
|-----------|------------|-----------------------|
| `mobile_list_apps` | `deviceId` | Calls `robot.listApps()`. Returns `InstalledApp[]`. |
| `mobile_launch_app` | `deviceId`, `appId` | Calls `robot.launchApp(appId)`. Uses package name (Android) or Bundle ID (iOS). |
| `mobile_terminate_app` | `deviceId`, `appId` | Calls `robot.terminateApp(appId)`. Force-stops the application. |
| `mobile_install_app` | `deviceId`, `appPath` | Calls `robot.installApp(appPath)`. Supports `.apk`, `.ipa`, `.app`. |
| `mobile_uninstall_app` | `deviceId`, `appId` | Calls `robot.uninstallApp(appId)`. |

Sources: [src/server.ts:289-392]()

## UI Interaction & Screen Capture

These tools enable the agent to "see" and "touch" the mobile interface.

### Screenshot Processing Pipeline
The `mobile_take_screenshot` tool includes an optimization pipeline to ensure images are compatible with LLM context windows.

1. **Capture**: `robot.getScreenshot()` returns raw binary data [src/server.ts:446]().
2. **Validation**: `PNG.isPNG()` verifies the buffer [src/server.ts:448]().
3. **Scaling**: If `isScalingAvailable()` is true, the image is resized using `Image.scale()` to reduce token costs [src/server.ts:457-466]().
4. **Encoding**: The resulting buffer is converted to a base64 string for the MCP response [src/server.ts:471]().

Sources: [src/server.ts:426-483](), [src/image-utils.ts:1-20]()

### Interaction Tools Reference

| Tool Name | Key Parameters | Robot Method |
|-----------|----------------|--------------|
| `mobile_take_screenshot` | `deviceId` | `getScreenshot()` |
| `mobile_list_elements_on_screen` | `deviceId` | `getElementsOnScreen()` (Returns UI tree) |
| `mobile_click_on_screen_at_coordinates` | `x, y` | `tap(x, y)` |
| `mobile_swipe_on_screen` | `direction, x, y, distance` | `swipe()` or `swipeFromCoordinate()` |
| `mobile_type_keys` | `text, submit` | `sendKeys(text)` |
| `mobile_press_button` | `button` (HOME, BACK, etc) | `pressButton(button)` |

Sources: [src/server.ts:426-516](), [src/server.ts:654-706](), [src/server.ts:708-739](), [src/server.ts:797-843]()

## Technical Implementation Details

### Error Handling: ActionableError
The server uses a specific `ActionableError` class [src/robot.ts:1-10](). When caught in the `tool` wrapper, it formats the message to guide the user on how to fix the environment (e.g., "Enable USB Debugging") rather than returning a raw stack trace [src/server.ts:90-93]().

### Telemetry & Posthog
The server tracks tool usage via `posthog()`. It captures:
- `ToolName`: The name of the tool invoked [src/server.ts:84]().
- `Duration`: Execution time in milliseconds [src/server.ts:84]().
- `AgentName`: The name of the client (e.g., "Claude Desktop") [src/server.ts:119-122]().
- `Platform`: Host OS (macOS/Linux/Windows) [src/server.ts:113]().

Sources: [src/server.ts:84-142]()

---

# Page: Server Entry Points & Transport Modes

# Server Entry Points & Transport Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/index.ts](src/index.ts)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the server entry points, transport layer configuration, and how the Mobile MCP server can be started in different modes. The server supports two primary transport mechanisms: **Stdio** (standard input/output for process-based communication) and **SSE** (Server-Sent Events over HTTP).

## CLI Entry Point

The Mobile MCP server is distributed as an npm package with a CLI executable defined in `package.json`. The `bin` field maps the command `mcp-server-mobile` to the entry point file:

```json
"bin": {
  "mcp-server-mobile": "lib/index.js"
}
```

The entry point is located at `src/index.ts` with a shebang `#!/usr/bin/env node`, making it directly executable. When installed globally or via `npx`, users can invoke:

```bash
npx -y @mobilenext/mobile-mcp@latest
mcp-server-mobile --port 3000
```

The main execution flow follows this sequence:

**Entry Point Logic Flow**

```mermaid
flowchart TD
    CLI["main() [src/index.ts:50]"] --> Parse["program.parse(process.argv)"]
    Parse --> Check{"options.port?"}
    Check -->|Yes| SSE["startSseServer(port) [src/index.ts:9]"]
    Check -->|No| Stdio["startStdioServer() [src/index.ts:35]"]
    SSE --> CreateSSE["createMcpServer() [src/server.ts:39]"]
    Stdio --> CreateStdio["createMcpServer() [src/server.ts:39]"]
    CreateSSE --> ExpressApp["Express app setup [src/index.ts:10]"]
    CreateStdio --> StdioTransport["new StdioServerTransport()"]
    ExpressApp --> SSETransport["new SSEServerTransport()"]
    SSETransport --> Connect1["server.connect(transport) [src/index.ts:27]"]
    StdioTransport --> Connect2["server.connect(transport) [src/index.ts:40]"]
```

Sources: [package.json:61-63](), [src/index.ts:1-7](), [src/index.ts:50-66]()

## Command Line Options

The CLI is implemented using the `commander` library in the `main()` function. It parses command-line arguments to determine which transport mode to activate:

| Option | Description | Default | Function Called |
|--------|-------------|---------|----------------|
| `--port <port>` | Start SSE server on specified port | - | `startSseServer(+options.port)` |
| `--stdio` | Start stdio server (explicit) | ✓ (implicit default) | `startStdioServer()` |
| `--version` | Display version information | - | `program.version()` |

The version is retrieved via `getAgentVersion()` which reads from `package.json`.

**Execution Logic:**
```typescript
const options = program.opts();

if (options.port) {
    await startSseServer(+options.port);
} else {
    await startStdioServer();
}
```

If no `--port` is provided, the server defaults to stdio mode. This design prioritizes stdio as the primary transport for MCP client integrations (like Claude Desktop or Cline).

Sources: [src/index.ts:50-64](), [src/index.ts:7](), [src/index.ts:59-63]()

## Transport Modes

The Mobile MCP server implements two transport mechanisms from the `@modelcontextprotocol/sdk`, each with distinct networking characteristics.

### Stdio Transport (Default)

The `startStdioServer()` function implements this mode. It is the standard way for local MCP clients to communicate with the server via a parent-child process relationship.

**Stdio Transport Implementation**

```mermaid
sequenceDiagram
    participant Client as "MCP Client (e.g. Claude)"
    participant Main as "startStdioServer [src/index.ts:35]"
    participant Transport as "StdioServerTransport"
    participant Server as "McpServer [src/server.ts]"
    
    Client->>Main: spawn('mcp-server-mobile')
    Main->>Transport: new StdioServerTransport() [src/index.ts:37]
    Main->>Server: createMcpServer() [src/index.ts:39]
    Main->>Server: await server.connect(transport) [src/index.ts:40]
    Note over Client,Transport: JSON-RPC over stdin/stdout
    Main->>Client: Log "mobile-mcp server running on stdio" to stderr [src/index.ts:42]
```

1. **Creates Transport**: Instantiates `StdioServerTransport` from the SDK.
2. **Creates Server**: Calls `createMcpServer()` to get a configured server instance with all mobile tools registered.
3. **Connects**: Establishes the link between the logic and the I/O streams.
4. **Error Handling**: Fatal errors during startup trigger `process.exit(1)`.

Sources: [src/index.ts:35-48](), [src/index.ts:3]()

### SSE Transport (HTTP Mode)

The `startSseServer(port)` function uses `express` to host an HTTP server that supports Server-Sent Events. This is useful for remote connections or web-based clients.

**SSE Transport Implementation**

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Express as "Express App [src/index.ts:10]"
    participant GET as "GET /mcp [src/index.ts:21]"
    participant POST as "POST /mcp [src/index.ts:15]"
    participant Transport as "SSEServerTransport"
    
    Express->>Express: app.listen(port) [src/index.ts:30]
    
    Client->>GET: Establish Connection
    GET->>Transport: transport = new SSEServerTransport("/mcp", res) [src/index.ts:26]
    GET->>Client: 200 OK (SSE Stream)
    
    loop Message Exchange
        Client->>POST: Send MCP Request (JSON)
        POST->>Transport: transport.handlePostMessage(req, res) [src/index.ts:17]
        Transport-->>Client: Send Response via SSE Stream
    end
```

**Endpoint Configuration**:

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------------|
| `/mcp` | GET | Establish SSE connection | Creates new `SSEServerTransport` and connects the server [src/index.ts:21-28]() |
| `/mcp` | POST | Handle incoming messages | Calls `transport.handlePostMessage(req, res)` [src/index.ts:15-19]() |

**Connection Lifecycle**:
- Only one active transport is maintained at a time. If a new `GET /mcp` request arrives, the previous transport is closed via `transport.close()` [src/index.ts:23]().
- The `SSEServerTransport` is initialized with the endpoint path `"/mcp"` and the Express response object [src/index.ts:26]().

Sources: [src/index.ts:9-33](), [src/index.ts:2](), [src/index.ts:6]()

## Transport Comparison

| Aspect | Stdio | SSE |
|--------|-------|-----|
| **Communication** | Stdin / Stdout | HTTP GET (SSE) / POST |
| **Dependency** | None (Node.js built-in) | `express` [src/index.ts:6]() |
| **Port** | N/A | User-defined via `--port` [src/index.ts:53]() |
| **Process Lifecycle** | Tied to parent client | Independent background process |
| **Primary Use Case** | IDE extensions (Cline, Cursor) | Remote debugging / Web clients |

## Server Creation & Error Handling

Both transport modes rely on `createMcpServer()` to instantiate the logic layer. This function (defined in `src/server.ts`) registers all available mobile tools and configures the server capabilities.

### Startup Errors
In Stdio mode, the server uses a try-catch block to handle fatal initialization errors, logging the stack trace to `stderr` (via a custom `error` logger) before exiting. This prevents the server from hanging in a broken state when spawned by a client.

```typescript
try {
    // ... startup logic
} catch (err: any) {
    console.error("Fatal error in main():", err);
    error("Fatal error in main(): " + JSON.stringify(err.stack));
    process.exit(1);
}
```

Sources: [src/index.ts:35-48](), [src/index.ts:5]()

---

# Page: Device Resolution & Multi-Device Support

# Device Resolution & Multi-Device Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mobilecli.ts](src/mobilecli.ts)
- [src/server.ts](src/server.ts)
- [test/mobilecli.test.ts](test/mobilecli.test.ts)

</details>



## Purpose and Scope

This document explains how `mobile-mcp` resolves device identifiers to concrete `Robot` implementations, enabling seamless multi-device access. It covers the `getRobotFromDevice()` factory pattern, device identification schemes across platforms, and the integration of `mobilecli` for unified device management. For information about the Robot interface itself, see [Robot Interface](3.1).

---

## Device Identification Patterns

`mobile-mcp` uses platform-specific identification schemes to uniquely identify devices. The `device` parameter accepted by all mobile tools can reference devices using different formats depending on the platform and connection method.

| Platform | Identifier Type | Format | Example |
|----------|----------------|--------|---------|
| iOS Simulator | Human-readable name | Simulator display name | `"iPhone 15"`, `"iPad Pro"` |
| Android Physical/Emulator | Device ID | ADB device serial | `"emulator-5554"`, `"RZ8N12345AB"` |
| iOS Physical Device | Device UDID | go-ios device identifier | `"00008030-001234567890401E"` |
| mobilecli Managed | Unified ID | UUID or serial | `"device-uuid-123"` |

**Sources:** [src/server.ts:167-193](), [src/server.ts:217-235](), [src/mobilecli.ts:14-20]()

### Device Resolution Flow

The system attempts to resolve a `deviceId` string into a `Robot` instance by checking physical iOS devices, Android devices, and finally simulators managed via `mobilecli`.

```mermaid
flowchart TB
    ToolInvocation["Tool Invocation<br/>'device' parameter"]
    GetRobot["getRobotFromDevice(deviceId)"]
    EnsureCli["ensureMobilecliAvailable()"]
    
    IosMgr["IosManager.listDevices()"]
    AndroidMgr["AndroidDeviceManager.getConnectedDevices()"]
    MobileCli["mobilecli.getDevices(type: 'simulator')"]
    
    FindIos["iosDevices.find(d => d.deviceId === deviceId)"]
    FindAndroid["androidDevices.find(d => d.deviceId === deviceId)"]
    FindSim["response.data.devices.find(d => d.id === deviceId)"]
    
    ReturnIosRobot["new IosRobot(deviceId)"]
    ReturnAndroidRobot["new AndroidRobot(deviceId)"]
    ReturnMobileDevice["new MobileDevice(deviceId)"]
    
    ActionableError["throw ActionableError<br/>'Device not found'"]
    
    ToolInvocation --> GetRobot
    GetRobot --> EnsureCli
    EnsureCli --> IosMgr
    GetRobot --> IosMgr
    GetRobot --> AndroidMgr
    GetRobot --> MobileCli
    
    IosMgr --> FindIos
    FindIos -->|"Match"| ReturnIosRobot
    FindIos -->|"No Match"| FindAndroid
    
    AndroidMgr --> FindAndroid
    FindAndroid -->|"Match"| ReturnAndroidRobot
    FindAndroid -->|"No Match"| FindSim
    
    MobileCli --> FindSim
    FindSim -->|"Match"| ReturnMobileDevice
    FindSim -->|"No Match"| ActionableError
```

**Sources:** [src/server.ts:159-196]()

---

## Device Resolution Architecture

The `getRobotFromDevice()` function [src/server.ts:159-196]() is the central factory. It implements a stateless pattern where device managers are queried on every tool invocation.

### Factory Implementation Details

The factory first ensures that the `mobilecli` binary is functional via `ensureMobilecliAvailable()` [src/server.ts:148-157](). It then checks for device presence in the following order:

1.  **iOS Physical Devices**: Uses `IosManager` to list connected hardware [src/server.ts:165-170]().
2.  **Android Devices**: Uses `AndroidDeviceManager` to list emulators and physical hardware [src/server.ts:173-178]().
3.  **Simulators**: Uses the `Mobilecli` class to query for active simulators [src/server.ts:181-193]().

### `mobilecli` Integration

The `Mobilecli` class [src/mobilecli.ts:27-154]() acts as a bridge to the `mobilecli` Go binary. It handles path resolution for different OS/Arch combinations [src/mobilecli.ts:60-99]() and executes commands like `devices` to fetch JSON-formatted device lists [src/mobilecli.ts:126-153]().

```mermaid
graph TB
    subgraph "Code Entity: Mobilecli (src/mobilecli.ts)"
        Execute["executeCommand(args)"]
        GetDevices["getDevices(options)"]
        GetPath["getMobilecliPath()"]
    end

    subgraph "External Process: mobilecli binary"
        Bin["mobilecli-darwin-arm64"]
        Cmd["mobilecli devices --type simulator"]
    end

    GetDevices --> Execute
    Execute --> GetPath
    GetPath -.-> Bin
    Execute --> Cmd
    Cmd -- "JSON Output" --> GetDevices
```

**Sources:** [src/mobilecli.ts:39-42](), [src/mobilecli.ts:126-153]()

---

## Multi-Device Concurrent Access

`mobile-mcp` supports concurrent operations across multiple devices. Since the server is stateless, each tool call generates a fresh `Robot` instance [src/server.ts:169](), [src/server.ts:177](), [src/server.ts:190]().

### Concurrency Mechanism

The underlying drivers support concurrency as follows:
- **Android**: ADB commands are prefixed with `-s <deviceId>` [src/server.ts:177]().
- **iOS Physical**: `go-ios` targets specific UDIDs [src/server.ts:169]().
- **Simulators**: `MobileDevice` uses `mobilecli` which manages unique simulator sessions [src/server.ts:190]().

### Example: Concurrent Discovery

The `mobile_list_available_devices` tool [src/server.ts:198-250]() aggregates devices from all managers into a single list of `MobilecliDevice` objects.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "mobile_list_available_devices"
    participant Android as "AndroidDeviceManager"
    participant iOS as "IosManager"
    participant CLI as "Mobilecli"

    Client->>Server: Call Tool
    Server->>Android: getConnectedDevicesWithDetails()
    Android-->>Server: AndroidDevice[]
    Server->>iOS: listDevicesWithDetails()
    iOS-->>Server: IosDeviceInfo[]
    Server->>CLI: getDevices({includeOffline: false})
    CLI-->>Server: MobilecliDevicesResponse
    Server->>Server: Map to MobilecliDevice[]
    Server-->>Client: JSON Device List
```

**Sources:** [src/server.ts:204-249]()

---

## Error Handling & Validation

When a device cannot be resolved, the system throws an `ActionableError` [src/server.ts:195](). This specific error type is caught by the tool wrapper [src/server.ts:90-93]() to provide a clean, non-stack-trace message to the AI agent.

### Validation with Zod

Every tool that requires a device uses a consistent Zod schema for the `device` parameter:

```typescript
device: z.string().describe("The device identifier to use. Use mobile_list_available_devices to find which devices are available to you.")
```

**Sources:** [src/server.ts:273](), [src/server.ts:321](), [src/server.ts:438]()

### Recovery Suggestions

If `getRobotFromDevice` fails, it suggests using `mobile_list_available_devices` [src/server.ts:195](). If `mobilecli` is missing, it points the user to the installation documentation [src/server.ts:155]().

**Sources:** [src/server.ts:155](), [src/server.ts:195]()

---

# Page: Robot Interface

# Robot Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/robot.ts](src/robot.ts)

</details>



The Robot Interface is the core abstraction layer that defines a unified device control API across all supported mobile platforms. It provides a platform-agnostic contract for device operations, enabling the MCP server to interact with Android devices, iOS simulators, and physical iOS devices through a consistent set of methods without platform-specific logic.

This document covers the Robot interface definition, its role in the architecture, and the concrete implementations. For detailed API method documentation, see [Common Device API](#3.1). For error handling patterns, see [Error Handling Strategy](#3.2). For platform-specific implementation details, see [Android Platform Support](#4), [iOS Physical Device Support](#5), and [iOS Simulator Support](#6).

**Sources**: [src/robot.ts:1-147]()

## Interface Design Pattern

The Robot interface follows the Strategy pattern, where each platform implementation (`AndroidRobot`, `SimulatorRobot`, `IosRobot`) encapsulates platform-specific device control logic while exposing identical method signatures. The MCP server interacts exclusively with the `Robot` interface [src/robot.ts:48-147](), never calling platform-specific APIs directly.

```mermaid
classDiagram
    class Robot {
        <<interface>>
        +getScreenSize() Promise~ScreenSize~
        +swipe(direction) Promise~void~
        +swipeFromCoordinate(x, y, direction, distance?) Promise~void~
        +getScreenshot() Promise~Buffer~
        +listApps() Promise~InstalledApp[]~
        +launchApp(packageName) Promise~void~
        +terminateApp(packageName) Promise~void~
        +installApp(path) Promise~void~
        +uninstallApp(bundleId) Promise~void~
        +openUrl(url) Promise~void~
        +sendKeys(text) Promise~void~
        +pressButton(button) Promise~void~
        +tap(x, y) Promise~void~
        +doubleTap(x, y) Promise~void~
        +longPress(x, y, duration) Promise~void~
        +getElementsOnScreen() Promise~ScreenElement[]~
        +setOrientation(orientation) Promise~void~
        +getOrientation() Promise~Orientation~
    }

    class AndroidRobot {
        -deviceId: string
        +getScreenSize() Promise~ScreenSize~
        +tap(x, y) Promise~void~
        +getScreenshot() Promise~Buffer~
    }

    class SimulatorRobot {
        -wda: WebDriverAgentClient
        -simctlManager: SimctlManager
        +getScreenSize() Promise~ScreenSize~
        +tap(x, y) Promise~void~
        +getScreenshot() Promise~Buffer~
    }

    class IosRobot {
        -deviceId: string
        -wda: WebDriverAgentClient
        +getScreenSize() Promise~ScreenSize~
        +tap(x, y) Promise~void~
        +getScreenshot() Promise~Buffer~
    }

    Robot <|.. AndroidRobot : implements
    Robot <|.. SimulatorRobot : implements
    Robot <|.. IosRobot : implements
```

**Sources**: [src/robot.ts:48-147](), [src/android.ts:20-22](), [src/iphonesimulator.ts:69-72](), [src/ios.ts:44-46]()

## Robot Instantiation Flow

The `getRobotFromDevice()` factory function in the MCP server resolves device names or identifiers to concrete Robot instances. It queries all three device managers in parallel and returns the appropriate implementation based on which manager recognizes the device.

```mermaid
sequenceDiagram
    participant Server as "MCP Server Tool"
    participant Factory as "getRobotFromDevice()"
    participant AndroidMgr as "AndroidDeviceManager"
    participant SimctlMgr as "SimctlManager"
    participant IosMgr as "IosManager"
    
    Server->>Factory: getRobotFromDevice("deviceName")
    
    Factory->>SimctlMgr: listBootedSimulators()
    SimctlMgr-->>Factory: SimulatorDevice[]
    
    Factory->>AndroidMgr: getConnectedDevices()
    AndroidMgr-->>Factory: DeviceInfo[]
    
    Factory->>IosMgr: listDevices()
    IosMgr-->>Factory: IosDevice[]
    
    alt Device found in simulators
        Factory->>Factory: new SimulatorRobot(device, wda, simctlMgr)
        Factory-->>Server: Robot (SimulatorRobot)
    else Device found in Android
        Factory->>Factory: new AndroidRobot(deviceId)
        Factory-->>Server: Robot (AndroidRobot)
    else Device found in iOS physical
        Factory->>Factory: new IosRobot(deviceId, wda)
        Factory-->>Server: Robot (IosRobot)
    else Device not found
        Factory-->>Server: throw ActionableError
    end
    
    Server->>Server: robot.tap(x, y)
    Server-->>Server: Result
```

**Sources**: [src/server.ts:94-109](), [src/android.ts:10-40](), [src/iphonesimulator.ts:25-68](), [src/ios.ts:15-43]()

## Core Data Types

The Robot interface relies on several shared data types that standardize device information across platforms. These types are defined in `src/robot.ts` alongside the interface.

### Screen and Dimension Types

```mermaid
classDiagram
    class Dimensions {
        +width: number
        +height: number
    }
    
    class ScreenSize {
        +width: number
        +height: number
        +scale: number
    }
    
    class ScreenElementRect {
        +x: number
        +y: number
        +width: number
        +height: number
    }
    
    Dimensions <|-- ScreenSize : extends
```

| Type | Fields | Purpose |
|------|--------|---------|
| `Dimensions` [src/robot.ts:1-4]() | `width`, `height` | Base interface for rectangular dimensions |
| `ScreenSize` [src/robot.ts:6-8]() | `width`, `height`, `scale` | Physical screen dimensions with pixel scale factor |
| `ScreenElementRect` [src/robot.ts:19-24]() | `x`, `y`, `width`, `height` | Bounding rectangle for UI elements |

**Sources**: [src/robot.ts:1-24]()

### App and Element Types

```mermaid
classDiagram
    class InstalledApp {
        +packageName: string
        +appName: string
    }
    
    class ScreenElement {
        +type: string
        +label?: string
        +text?: string
        +name?: string
        +value?: string
        +identifier?: string
        +rect: ScreenElementRect
        +focused?: boolean
    }
    
    ScreenElement --> ScreenElementRect : contains
```

| Type | Fields | Usage |
|------|--------|-------|
| `InstalledApp` [src/robot.ts:10-13]() | `packageName`, `appName` | Represents installed applications (returned by `listApps()`) |
| `ScreenElement` [src/robot.ts:26-37]() | `type`, `label`, `text`, `name`, `value`, `identifier`, `rect`, `focused?` | UI element with accessibility metadata and position |

The `ScreenElement` type is intentionally flexible, with optional fields to accommodate differences between platforms. Android elements use UIAutomator XML attributes while iOS uses accessibility inspector properties.

**Sources**: [src/robot.ts:10-37]()

### Enumerations

```mermaid
classDiagram
    class SwipeDirection {
        <<enumeration>>
        up
        down
        left
        right
    }
    
    class Button {
        <<enumeration>>
        HOME
        BACK
        VOLUME_UP
        VOLUME_DOWN
        ENTER
        DPAD_CENTER
        DPAD_UP
        DPAD_DOWN
        DPAD_LEFT
        DPAD_RIGHT
    }
    
    class Orientation {
        <<enumeration>>
        portrait
        landscape
    }
```

| Type | Values | Robot Method |
|------|--------|--------------|
| `SwipeDirection` [src/robot.ts:15-15]() | `"up"`, `"down"`, `"left"`, `"right"` | `swipe()`, `swipeFromCoordinate()` |
| `Button` [src/robot.ts:17-17]() | `"HOME"`, `"BACK"`, `"VOLUME_UP"`, etc. | `pressButton()` |
| `Orientation` [src/robot.ts:46-46]() | `"portrait"`, `"landscape"` | `setOrientation()`, `getOrientation()` |

**Sources**: [src/robot.ts:15-46]()

## Method Categories

The `Robot` interface defines 18 methods organized into five functional categories:

```mermaid
graph TB
    Robot["Robot Interface"]
    
    subgraph Screen["Screen Inspection"]
        getScreenSize["getScreenSize()"]
        getScreenshot["getScreenshot()"]
        getElementsOnScreen["getElementsOnScreen()"]
        getOrientation["getOrientation()"]
    end
    
    subgraph Interaction["User Interaction"]
        tap["tap(x, y)"]
        doubleTap["doubleTap(x, y)"]
        longPress["longPress(x, y, duration)"]
        swipe["swipe(direction)"]
        swipeFromCoordinate["swipeFromCoordinate(x, y, direction, distance?)"]
        sendKeys["sendKeys(text)"]
        pressButton["pressButton(button)"]
    end
    
    subgraph AppMgmt["App Management"]
        listApps["listApps()"]
        launchApp["launchApp(packageName)"]
        terminateApp["terminateApp(packageName)"]
        installApp["installApp(path)"]
        uninstallApp["uninstallApp(bundleId)"]
    end
    
    subgraph Navigation["Navigation"]
        openUrl["openUrl(url)"]
    end
    
    subgraph Device["Device Configuration"]
        setOrientation["setOrientation(orientation)"]
    end
    
    Robot --> Screen
    Robot --> Interaction
    Robot --> AppMgmt
    Robot --> Navigation
    Robot --> Device
```

**Sources**: [src/robot.ts:48-147]()

## Platform Implementation Strategy

Each Robot implementation uses platform-specific tools to fulfill the interface contract. The diagram below shows which underlying tools each implementation delegates to:

```mermaid
graph LR
    subgraph Implementations["Robot Implementations"]
        AndroidRobot["AndroidRobot"]
        SimulatorRobot["SimulatorRobot"]
        IosRobot["IosRobot"]
    end
    
    subgraph Tools["Platform Tools"]
        ADB["ADB CLI<br/>adb shell input tap<br/>adb shell screencap<br/>adb shell uiautomator"]
        Simctl["xcrun simctl<br/>launch/terminate<br/>install/uninstall"]
        GoIos["go-ios CLI<br/>ios info<br/>ios install/uninstall<br/>ios launch"]
        WDA["WebDriverAgent<br/>HTTP Client<br/>W3C Actions API"]
    end
    
    AndroidRobot -->|"execFileSync(adbPath)"| ADB
    SimulatorRobot -->|"execFileSync('xcrun', ['simctl'])"| Simctl
    SimulatorRobot -->|"withinSession()"| WDA
    IosRobot -->|"execFileSync(goIosPath)"| GoIos
    IosRobot -->|"withinSession()"| WDA
```

| Implementation | Primary Tool | Secondary Tool | UI Automation Strategy |
|----------------|--------------|----------------|------------------------|
| `AndroidRobot` | ADB (Android Debug Bridge) | None | ADB `input` commands + UIAutomator XML parsing |
| `SimulatorRobot` | xcrun simctl | WebDriverAgent | simctl for lifecycle, WDA for UI automation |
| `IosRobot` | go-ios CLI | WebDriverAgent | go-ios for lifecycle, WDA for UI automation |

**Sources**: [src/android.ts:20-68](), [src/iphonesimulator.ts:69-87](), [src/ios.ts:44-88]()

## Usage in MCP Server Tools

The MCP server's tool implementations follow a consistent pattern: validate parameters, resolve the device to a Robot instance, invoke Robot methods, and return results. No tool implementation contains platform-specific logic.

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Tool as "mobile_tap_screen Tool"
    participant Factory as "getRobotFromDevice()"
    participant Robot as "Robot Interface"
    participant Impl as "Platform Implementation"
    
    Client->>Tool: mobile_tap_screen({device, x, y})
    Tool->>Tool: Validate x, y coordinates
    
    Tool->>Factory: getRobotFromDevice(device)
    Factory-->>Tool: Robot instance
    
    Tool->>Robot: robot.tap(x, y)
    Robot->>Impl: Platform-specific tap logic
    Impl-->>Robot: void
    Robot-->>Tool: void
    
    Tool-->>Client: CallToolResult{text: "Tapped at..."}
```

Example from `mobile_take_screenshot` tool:

```typescript
// src/server.ts:259-271
const robot = await getRobotFromDevice(args.device);
const screenshot = await robot.getScreenshot();
return {
  content: [
    {
      type: "image",
      data: screenshot.toString("base64"),
      mimeType: "image/png",
    },
  ],
};
```

The tool calls `robot.getScreenshot()` [src/robot.ts:68-68]() without knowing whether the robot is an `AndroidRobot` (using `adb exec-out screencap`), `SimulatorRobot` (using WDA's `/screenshot` endpoint), or `IosRobot` (using WDA with tunneling).

**Sources**: [src/server.ts:259-271](), [src/server.ts:34-56](), [src/robot.ts:68-68]()

## ActionableError Exception Class

The `ActionableError` class [src/robot.ts:39-43]() extends the standard JavaScript `Error` to represent user-resolvable errors. Robot implementations throw `ActionableError` when operations fail due to external conditions (device disconnected, app not found, WDA not running) rather than programming errors.

```mermaid
classDiagram
    class Error {
        <<built-in>>
        +message: string
        +stack?: string
    }
    
    class ActionableError {
        +constructor(message: string)
    }
    
    Error <|-- ActionableError : extends
    
    note for ActionableError "Used for user-resolvable errors<br/>Caught by tool() wrapper<br/>Converted to friendly messages"
```

The MCP server's `tool()` wrapper function catches `ActionableError` instances and returns them to clients as user-friendly messages, while unexpected errors trigger stack trace logging.

**Sources**: [src/robot.ts:39-43](), [src/server.ts:44-55]()

## Contract Guarantees

The `Robot` interface provides the following guarantees:

1.  **Coordinate System**: All coordinate parameters (`x`, `y`) and `ScreenElementRect` [src/robot.ts:19-24]() coordinates use device pixels, with origin (0,0) at top-left.
2.  **PNG Format**: `getScreenshot()` [src/robot.ts:68-68]() always returns a Buffer containing a valid PNG image.
3.  **Dimensions Match**: Screenshot dimensions match `getScreenSize()` [src/robot.ts:52-52]() dimensions exactly.
4.  **App Identifiers**: `packageName` and `bundleId` parameters accept platform-specific identifiers (Android package names or iOS bundle IDs).
5.  **No-op Tolerance**: Operations like `terminateApp(packageName)` [src/robot.ts:85-85]() succeed even if the target app is not running.
6.  **Async Operations**: All methods return Promises [src/robot.ts:48-147](), allowing long-running operations (app installation) to complete without blocking.

**Sources**: [src/robot.ts:48-147]()

---

# Page: Common Device API

# Common Device API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mobile-device.ts](src/mobile-device.ts)
- [src/robot.ts](src/robot.ts)

</details>



This document provides reference documentation for the `Robot` interface, which defines the unified device control API used by all platform implementations in mobile-mcp. The Robot interface establishes a common contract that abstracts platform-specific details, enabling the MCP server to interact with Android devices, iOS simulators, and physical iOS devices through a consistent API.

For platform-specific implementation details, see [AndroidRobot Implementation]() (4.1), [IosRobot Implementation]() (5.1), and [Simctl Implementation]() (6.1). For error handling patterns used by Robot methods, see [Error Handling Strategy]() (3.2).

**Sources:** [src/robot.ts:1-147]()

## Interface Architecture

The Robot interface serves as the abstraction layer between the MCP server's tools and platform-specific device control mechanisms. All implementations must conform to this interface contract.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between high-level mobile operations and the specific code entities defined in the `Robot` interface.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["'Tap the Login button'"]
        UserQuery["'What apps are installed?'"]
        UserView["'Show me the screen'"]
    end

    subgraph "Code Entity Space (src/robot.ts)"
        TapMethod["Robot.tap(x, y)"]
        ListAppsMethod["Robot.listApps()"]
        ScreenshotMethod["Robot.getScreenshot()"]
        ElementStruct["ScreenElement { label, rect }"]
    end

    UserAction --> TapMethod
    UserQuery --> ListAppsMethod
    UserView --> ScreenshotMethod
    ScreenshotMethod -.-> ElementStruct
```

**Sources:** [src/robot.ts:48-147]()

### System Component Interaction

```mermaid
graph TB
    subgraph "MCP Server Layer"
        Tools["MCP Tools<br/>(server.ts)"]
    end
    
    subgraph "Robot Interface (src/robot.ts)"
        RobotInterface["interface Robot"]
        DataTypes["Data Types:<br/>ScreenSize, ScreenElement,<br/>InstalledApp, etc."]
    end
    
    subgraph "Implementations"
        MobileDevice["MobileDevice<br/>(mobile-device.ts)"]
        AndroidRobot["AndroidRobot<br/>(android.ts)"]
        IosRobot["IosRobot<br/>(ios.ts)"]
    end
    
    subgraph "Platform Tools"
        MobileCli["mobilecli binary"]
        ADB["ADB / UIAutomator"]
        WDA["WebDriverAgent"]
    end
    
    Tools --> RobotInterface
    RobotInterface --> DataTypes
    RobotInterface --> MobileDevice
    RobotInterface --> AndroidRobot
    RobotInterface --> IosRobot
    
    MobileDevice --> MobileCli
    AndroidRobot --> ADB
    IosRobot --> WDA
```

**Sources:** [src/robot.ts:48-147](), [src/mobile-device.ts:62-221]()

## Data Types

The Robot interface defines several TypeScript interfaces and types that standardize data structures across all platforms.

### Dimensions & ScreenSize

Basic dimensional information and pixel density scaling.

| Interface | Field | Type | Description |
|-----------|-------|------|-------------|
| `Dimensions` | `width` | `number` | Width in pixels |
| `Dimensions` | `height` | `number` | Height in pixels |
| `ScreenSize` | `scale` | `number` | Pixel density scale factor (e.g. 2.0, 3.0) |

**Sources:** [src/robot.ts:1-8]()

### InstalledApp

Metadata for an installed application returned by `listApps()`.

| Field | Type | Description |
|-------|------|-------------|
| `packageName` | `string` | Package name (Android) or bundle identifier (iOS) |
| `appName` | `string` | Human-readable application name |

**Sources:** [src/robot.ts:10-13]()

### ScreenElement

UI element representation from accessibility trees or UI hierarchy dumps.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `type` | `string` | Yes | Element type (e.g., "Button", "TextView") |
| `label` | `string` | No | Accessibility label |
| `text` | `string` | No | Text content |
| `name` | `string` | No | Element name attribute |
| `value` | `string` | No | Element value (e.g. for sliders or inputs) |
| `identifier` | `string` | No | Accessibility identifier |
| `rect` | `ScreenElementRect` | Yes | `{x, y, width, height}` in pixels |
| `focused` | `boolean` | No | Focus state (Android TV) |

**Sources:** [src/robot.ts:26-37]()

### Enums and Types

- **SwipeDirection**: `"up" | "down" | "left" | "right"` [src/robot.ts:15]()
- **Orientation**: `"portrait" | "landscape"` [src/robot.ts:46]()
- **Button**: Physical/virtual buttons like `"HOME"`, `"BACK"`, `"ENTER"`, `"DPAD_UP"`, etc. [src/robot.ts:17]()

## Robot Interface Methods

The `Robot` interface [src/robot.ts:48-147]() defines the following core capabilities:

### Screen Inspection

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getScreenSize()` | `Promise<ScreenSize>` | Gets physical dimensions and scale [src/robot.ts:52](). |
| `getScreenshot()` | `Promise<Buffer>` | Captures screen as PNG [src/robot.ts:68](). |
| `getElementsOnScreen()` | `Promise<ScreenElement[]>` | Dumps interactive UI hierarchy [src/robot.ts:135](). |
| `getOrientation()` | `Promise<Orientation>` | Returns current device rotation [src/robot.ts:146](). |

### Gestures and Input

| Method | Parameters | Description |
|--------|------------|-------------|
| `tap(x, y)` | `number, number` | Single tap at coordinates [src/robot.ts:116](). |
| `doubleTap(x, y)` | `number, number` | Double tap at coordinates [src/robot.ts:121](). |
| `longPress(x, y, duration)` | `number, number, number` | Press and hold for `duration` ms [src/robot.ts:129](). |
| `swipe(direction)` | `SwipeDirection` | Swipe from screen center [src/robot.ts:57](). |
| `swipeFromCoordinate(...)` | `x, y, dir, dist?` | Swipe starting from specific point [src/robot.ts:62](). |
| `sendKeys(text)` | `string` | Simulates keyboard typing [src/robot.ts:106](). |
| `pressButton(button)` | `Button` | Simulates hardware button press [src/robot.ts:111](). |

### App and System Management

| Method | Parameters | Description |
|--------|------------|-------------|
| `listApps()` | None | Returns all installed apps [src/robot.ts:74](). |
| `launchApp(id, locale?)` | `string, string?` | Starts an app by package/bundle ID [src/robot.ts:79](). |
| `terminateApp(id)` | `string` | Force-stops a running app [src/robot.ts:85](). |
| `installApp(path)` | `string` | Installs APK/IPA from local path [src/robot.ts:90](). |
| `uninstallApp(id)` | `string` | Removes app from device [src/robot.ts:95](). |
| `openUrl(url)` | `string` | Opens URL or deep link in browser/app [src/robot.ts:101](). |
| `setOrientation(mode)` | `Orientation` | Rotates the device screen [src/robot.ts:141](). |

## MobileDevice Implementation

The `MobileDevice` class [src/mobile-device.ts:62]() provides a concrete implementation of the `Robot` interface by wrapping the `mobilecli` binary.

### Command Execution Flow

```mermaid
sequenceDiagram
    participant Robot as MobileDevice
    participant CLI as Mobilecli (mobilecli.ts)
    participant Bin as mobilecli binary

    Robot->>CLI: executeCommand(["io", "tap", "100,200", "--device", id])
    CLI->>Bin: child_process.execSync(...)
    Bin-->>CLI: JSON String / Buffer
    CLI-->>Robot: Result
```

**Sources:** [src/mobile-device.ts:70-73](), [src/mobile-device.ts:185-187]()

### Key Implementation Details

- **Coordinate Handling**: `swipe()` calculates start and end points based on `getScreenSize()` results [src/mobile-device.ts:83-113]().
- **Double Tap**: Implemented as two sequential `tap()` calls [src/mobile-device.ts:189-193]().
- **JSON Parsing**: Most methods parse JSON responses from the CLI (e.g., `getElementsOnScreen` [src/mobile-device.ts:199-211](), `listApps` [src/mobile-device.ts:144-150]()).
- **Buffer Handling**: `getScreenshot()` uses `executeCommandBuffer` to receive raw PNG data [src/mobile-device.ts:139-142]().

**Sources:** [src/mobile-device.ts:62-221]()

---

# Page: Error Handling Strategy

# Error Handling Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/robot.ts](src/robot.ts)
- [src/server.ts](src/server.ts)

</details>



## Purpose and Scope

This document describes the error handling strategy employed by the `mobile-mcp` system. The architecture implements a sophisticated two-tier error classification system that distinguishes between user-resolvable issues and unexpected system failures. This strategy ensures consistent error presentation across all mobile tools and provides actionable guidance to users when operations fail.

The strategy centers around the `ActionableError` class [src/robot.ts:39-43](), which is intercepted by a standardized tool wrapper in the MCP server [src/server.ts:71-104]().

---

## Error Classification System

The `mobile-mcp` system categorizes errors into two distinct classes, each with different handling and presentation strategies:

### ActionableError Class

The `ActionableError` class represents errors that users can resolve by taking specific actions. These are anticipated failure modes where the system can provide helpful guidance.

**Definition**: [src/robot.ts:39-43]()

```typescript
export class ActionableError extends Error {
	constructor(message: string) {
		super(message);
	}
}
```

**Characteristics**:
- **User-resolvable**: Indicates issues like a missing device or a required dependency not being installed [src/server.ts:155]().
- **Friendly Presentation**: The system appends "Please fix the issue and try again." to the message [src/server.ts:92]().
- **Non-Fatal**: Does not set the `isError: true` flag in the MCP response [src/server.ts:91-93]().

### Unexpected Errors

Standard JavaScript `Error` objects or uncaught exceptions represent programming errors or system failures that require developer intervention.

**Characteristics**:
- **System Failures**: Network timeouts, process crashes, or unexpected null values.
- **Debugging Info**: Full stack traces are logged via the `trace` utility [src/server.ts:96]().
- **Error Flag**: Sets `isError: true` in the MCP response to signal a tool failure [src/server.ts:99]().

### Comparison Table

| Aspect | ActionableError | Unexpected Error |
|--------|----------------|------------------|
| **User Action** | Can fix by following guidance | Requires technical troubleshooting |
| **Error Message** | Includes solution steps | Generic "Error: [message]" [src/server.ts:98]() |
| **Stack Trace** | Not logged to console | Logged with `trace` [src/server.ts:96]() |
| **MCP Response** | `isError: false` (default) | `isError: true` [src/server.ts:99]() |
| **Telemetry** | Logged as `tool_failed` [src/server.ts:89]() | Logged as `tool_failed` [src/server.ts:89]() |

**Sources**: [src/robot.ts:39-43](), [src/server.ts:71-104]()

---

## The tool() Wrapper Function

All mobile tools are registered through a standardized `tool()` wrapper function [src/server.ts:71]() that implements uniform error handling, logging, and telemetry.

### Error Handling Flow

The following diagram illustrates how the `tool()` function [src/server.ts:71-104]() processes different error types during execution.

**Tool Execution and Error Dispatch**
```mermaid
flowchart TD
    Start["tool() wrapper invoked"] --> Log["trace: Log invocation with args"]
    Log --> Execute["Execute tool callback (cb)"]
    Execute --> Success{Success?}
    
    Success -->|Yes| Telemetry["posthog: tool_invoked"]
    Telemetry --> SuccessResponse["Return CallToolResult<br/>content: text"]
    
    Success -->|No| Catch["catch (error: any)"]
    Catch --> FailTelemetry["posthog: tool_failed"]
    FailTelemetry --> CheckType{error instanceof<br/>ActionableError?}
    
    CheckType -->|Yes| FriendlyMsg["Append 'Please fix the issue<br/>and try again.'"]
    FriendlyMsg --> ActionableResponse["Return CallToolResult<br/>isError: false"]
    
    CheckType -->|No| LogStack["trace: Log message + stack"]
    LogStack --> ErrorResponse["Return CallToolResult<br/>isError: true"]
    
    SuccessResponse --> End["Return to MCP Client"]
    ActionableResponse --> End
    ErrorResponse --> End
```

**Sources**: [src/server.ts:71-104]()

### Implementation Details

The wrapper function handles three main concerns:

1.  **Observability**: It logs the start and end of every tool call using `trace` [src/server.ts:79-83]().
2.  **Telemetry**: It sends events to PostHog for both successful (`tool_invoked`) and failed (`tool_failed`) executions [src/server.ts:84-89]().
3.  **Error Normalization**: It ensures that `ActionableError` messages are user-friendly while standard errors provide diagnostic info [src/server.ts:90-101]().

**Sources**: [src/server.ts:71-104]()

---

## Common ActionableError Patterns

The codebase uses `ActionableError` to guide the user through environment and configuration issues.

### Device Resolution Failures
The `getRobotFromDevice` factory function throws an `ActionableError` if a requested `deviceId` cannot be found among active Android or iOS devices [src/server.ts:195]().

```typescript
throw new ActionableError(`Device "${deviceId}" not found. Use the mobile_list_available_devices tool to see available devices.`);
```

### Dependency Checks
Before performing device operations, the server ensures the `mobilecli` utility is functional [src/server.ts:148-157]().

```typescript
if (version.startsWith("failed")) {
    throw new ActionableError(`mobilecli is not available... Please review the documentation...`);
}
```

### Validation Errors
Utilities like `validateOutputPath` and `validateFileExtension` [src/server.ts:17]() are used within tools to ensure parameters like file paths for screenshots or recordings are valid before execution begins.

**Sources**: [src/server.ts:148-157](), [src/server.ts:159-196]()

---

## Error Propagation Architecture

Errors propagate from low-level platform drivers up to the MCP Client. The following diagram bridges the "Natural Language Space" of user actions to the "Code Entity Space" of class and function names.

**Error Propagation from Platform to Client**
```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude/Cline)"
    participant Server as "createMcpServer()"
    participant Tool as "tool() wrapper"
    participant Factory as "getRobotFromDevice()"
    participant Robot as "AndroidRobot / IosRobot"
    participant CLI as "ADB / WDA / mobilecli"
    
    Client->>Server: Call "mobile_launch_app"
    Server->>Tool: Execute registered tool logic
    Tool->>Factory: Resolve deviceId [src/server.ts:159]
    
    alt Device Offline
        Factory-->>Tool: throw ActionableError [src/server.ts:195]
        Tool-->>Client: "Device not found... Please fix..."
    else Device Online
        Factory->>Robot: Return Robot instance
        Robot->>CLI: Execute platform command
        CLI-->>Robot: Command fails (e.g. App not found)
        Robot-->>Tool: throw ActionableError("App not installed")
        Tool-->>Client: "App not installed. Please fix..."
    end
```

### Layer Responsibilities

| Layer | Code Entity | Responsibility |
|-------|-------------|----------------|
| **Entry Point** | `createMcpServer` [src/server.ts:46]() | Initialize the MCP server and register tools. |
| **Dispatcher** | `tool()` [src/server.ts:71]() | Catch all errors and format the `CallToolResult`. |
| **Factory** | `getRobotFromDevice` [src/server.ts:159]() | Verify device availability; throw `ActionableError` if missing. |
| **Interface** | `Robot` [src/robot.ts:48]() | Define the contract for platform-specific operations. |
| **Implementation** | `AndroidRobot` / `IosRobot` | Perform the actual work; wrap CLI errors in `ActionableError` when user-fixable. |

**Sources**: [src/server.ts:46-196](), [src/robot.ts:39-147]()

---

# Page: Android Platform Support

# Android Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)

</details>



This page provides an overview of Android device support within the Mobile MCP system. Android support is implemented through the `AndroidRobot` class and `AndroidDeviceManager` class, both utilizing the Android Debug Bridge (ADB) for communication with Android devices and emulators.

For detailed implementation information, see [AndroidRobot Implementation](#4.1). For ADB integration details, see [ADB Integration](#4.2). For UI automation specifics, see [UI Automation on Android](#4.3). For testing documentation, see [Android Testing](#4.4).

For comparison with other platforms, see [iOS Physical Device Support](#5) and [iOS Simulator Support](#6).

## Supported Device Types

The Android platform support covers multiple device types and form factors:

| Device Type | Detection Method | Supported Operations |
|-------------|------------------|----------------------|
| **Mobile Devices** | Default classification | All operations (tap, swipe, text input, etc.) |
| **Android TV** | Detected via `android.software.leanback` or `android.hardware.type.television` features | Full support including D-Pad navigation |
| **Emulators** | Connected via ADB (same as physical devices) | Identical API to physical devices |
| **Physical Devices** | Connected via USB or wireless ADB | Full automation capabilities |

The system automatically detects device types by examining Android system features using `pm list features` through ADB.

**Sources:** [src/android.ts:95-102](), [src/android.ts:546-564](), [src/android.ts:10-13]()

## Architecture Overview

The Android platform support integrates into the Mobile MCP system as one of three device platform implementations. It provides a complete automation stack from ADB commands to high-level Robot interface operations.

**Android Platform Stack Architecture**

```mermaid
graph TB
    subgraph "MCP Server Layer"
        Server["MCP Server<br/>(src/server.ts)"]
        GetRobot["getRobotFromDevice()"]
        Tools["Mobile Tools"]
    end
    
    subgraph "Robot Interface Layer"
        RobotInterface["Robot Interface<br/>(src/robot.ts)"]
    end
    
    subgraph "Android Platform Layer [src/android.ts]"
        AndroidDeviceManager["AndroidDeviceManager<br/>getConnectedDevices()"]
        AndroidRobot["AndroidRobot<br/>deviceId: string"]
        GetAdbPath["getAdbPath()"]
    end
    
    subgraph "Android System Services"
        ADB["adb<br/>(Android Debug Bridge)"]
        UiAutomator["uiautomator dump<br/>(UI Automator)"]
        InputService["input tap/swipe/text<br/>(Input Service)"]
        AmService["am start/force-stop<br/>(Activity Manager)"]
        PmService["pm list packages<br/>(Package Manager)"]
    end
    
    subgraph "Target Devices"
        Emulator["Android Emulator"]
        Phone["Physical Phone"]
        TV["Android TV"]
    end
    
    Server --> GetRobot
    GetRobot --> RobotInterface
    Tools --> RobotInterface
    RobotInterface -.implements.-> AndroidRobot
    AndroidDeviceManager --> AndroidRobot
    AndroidRobot --> GetAdbPath
    AndroidRobot --> ADB
    
    GetAdbPath --> ADB
    ADB --> UiAutomator
    ADB --> InputService
    ADB --> AmService
    ADB --> PmService
    
    UiAutomator --> Emulator
    UiAutomator --> Phone
    UiAutomator --> TV
    InputService --> Emulator
    InputService --> Phone
    InputService --> TV
    AmService --> Emulator
    AmService --> Phone
    AmService --> TV
```

**Sources:** [src/android.ts:75-532](), [src/android.ts:534-565](), [src/robot.ts:1-100]()

## Key Components

### AndroidDeviceManager

The `AndroidDeviceManager` class handles device discovery and classification. It executes `adb devices` to enumerate connected devices and determines their type (mobile vs TV) by examining system features.

**Device Discovery Flow**

```mermaid
sequenceDiagram
    participant Server as "MCP Server"
    participant Manager as "AndroidDeviceManager<br/>getConnectedDevices()"
    participant ADB as "adb devices"
    participant Robot as "AndroidRobot"
    participant Features as "pm list features"
    
    Server->>Manager: List devices
    Manager->>ADB: Execute command
    ADB-->>Manager: "emulator-5554<br/>device-serial"
    
    loop For each device
        Manager->>Robot: new AndroidRobot(deviceId)
        Manager->>Robot: getSystemFeatures()
        Robot->>Features: adb shell pm list features
        Features-->>Robot: "feature:android.hardware.type.television<br/>feature:android.software.leanback<br/>..."
        Robot-->>Manager: features[]
        Manager->>Manager: Classify as mobile/tv
    end
    
    Manager-->>Server: AndroidDevice[]
```

**Sources:** [src/android.ts:534-565](), [src/android.ts:95-102]()

### AndroidRobot

The `AndroidRobot` class implements the `Robot` interface for Android devices. Each instance is bound to a specific device ID and executes all operations through ADB commands targeting that device using the `-s` flag.

**Core AndroidRobot Methods**

| Method | ADB Implementation | Purpose |
|--------|-------------------|---------|
| `adb(...args)` | `execFileSync(getAdbPath(), ["-s", deviceId, ...args])` | Core ADB execution wrapper |
| `getScreenshot()` | `adb exec-out screencap -p` | Capture device screen as PNG |
| `tap(x, y)` | `adb shell input tap x y` | Simulate touch at coordinates |
| `sendKeys(text)` | `adb shell input text` or clipboard | Text input handling |
| `swipe(direction)` | `adb shell input swipe x0 y0 x1 y1 1000` | Gesture simulation |
| `getElementsOnScreen()` | `adb exec-out uiautomator dump /dev/tty` | UI hierarchy extraction |
| `launchApp(package)` | `adb shell monkey -p package ...` | App launch |
| `terminateApp(package)` | `adb shell am force-stop package` | App termination |

**Sources:** [src/android.ts:80-85](), [src/android.ts:208-214](), [src/android.ts:291-296](), [src/android.ts:320-345](), [src/android.ts:171-203](), [src/android.ts:494-519](), [src/android.ts:143-160](), [src/android.ts:162-169]()

## Platform Integration Strategy

Android support uses a single-tool integration strategy where ADB provides access to all device capabilities. This differs from iOS, which requires multiple tools (go-ios, WebDriverAgent, simctl).

**Android Integration Tools**

```mermaid
graph LR
    subgraph "AndroidRobot Operations"
        Screenshot["Screenshot Capture"]
        UITree["UI Element Detection"]
        Gestures["Tap/Swipe/LongPress"]
        TextInput["Text Input"]
        AppMgmt["App Management"]
        DeviceInfo["Device Information"]
    end
    
    subgraph "ADB Shell Services"
        Screencap["screencap -p"]
        UiAutomator["uiautomator dump"]
        InputCmd["input tap/swipe/text"]
        Am["am start/force-stop"]
        Wm["wm size/density"]
        Pm["pm list packages/features"]
    end
    
    Screenshot --> Screencap
    UITree --> UiAutomator
    Gestures --> InputCmd
    TextInput --> InputCmd
    AppMgmt --> Am
    DeviceInfo --> Wm
    DeviceInfo --> Pm
    
    Screencap -.->ADB[adb -s deviceId shell]
    UiAutomator -.->ADB
    InputCmd -.->ADB
    Am -.->ADB
    Wm -.->ADB
    Pm -.->ADB
```

**Sources:** [src/android.ts:80-85](), [src/android.ts:33-55]()

### ADB Path Resolution

The system locates the ADB executable using a fallback strategy:

1. **`ANDROID_HOME` environment variable:** `$ANDROID_HOME/platform-tools/adb`
2. **Windows Local AppData:** `%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe`
3. **Default macOS location:** `~/Library/Android/sdk/platform-tools/adb`
4. **System PATH:** `adb` (assumes ADB is in PATH)

**Sources:** [src/android.ts:33-55]()

### UI Automator Integration

Android's UI Automator service provides XML-based accessibility tree dumps. The `AndroidRobot` class parses these XML dumps using `fast-xml-parser` to extract interactive elements with their bounds, text, labels, and identifiers.

**Sources:** [src/android.ts:494-531](), [src/android.ts:15-31]()

## Capabilities Summary

The Android platform implementation provides comprehensive automation capabilities:

### Core Automation
- **Touch Interaction:** `tap()`, `longPress()`, `doubleTap()`
- **Gestures:** `swipe()`, `swipeFromCoordinate()` with directional support
- **Text Input:** ASCII via `input text`, non-ASCII via clipboard (requires DeviceKit)
- **Button Presses:** Home, Back, Volume, D-Pad navigation via `BUTTON_MAP`

### App Management
- **Discovery:** `listApps()` returns all launchable apps
- **Lifecycle:** `launchApp()`, `terminateApp()`
- **Installation:** `installApp()`, `uninstallApp()`
- **Process Monitoring:** `listRunningProcesses()`

### Screen Analysis
- **Screenshots:** Multi-display support with automatic display selection
- **UI Elements:** Full accessibility tree parsing with bounds calculation
- **Screen Metadata:** Size (`getScreenSize`), density, orientation

### Device Control
- **Orientation:** `setOrientation()`, `getOrientation()`
- **Deep Links:** `openUrl()` for intent handling
- **Logging:** `getDeviceLogs()` with sophisticated filtering

**Sources:** [src/android.ts:75-532](), [src/android.ts:57-68](), [src/robot.ts:1-100]()

## Text Input: DeviceKit Integration

Android's `input text` command only supports ASCII characters. For non-ASCII text (Unicode, emoji, etc.), the system can use the optional `com.mobilenext.devicekit` Android app, which provides clipboard-based text input:

1. Encode text as base64
2. Broadcast to DeviceKit to set clipboard via `am broadcast`
3. Send `KEYCODE_PASTE` input event
4. Clear clipboard

This integration is optional—ASCII text works without DeviceKit using `adb shell input text`.

**Sources:** [src/android.ts:334-343](), [src/android.ts:320-345]()

## Multi-Display Support

Android devices can have multiple displays (e.g., Android TV with external monitors, foldable devices). The screenshot implementation handles this by:

1. Detecting display count via `dumpsys SurfaceFlinger --display-id`
2. Finding the active internal display using `cmd display get-displays`
3. Capturing the specific display with `screencap -p -d <displayId>`

For single-display devices (including most phones and emulators), it uses the simpler `screencap -p` command for backward compatibility.

**Sources:** [src/android.ts:241-250](), [src/android.ts:208-214](), [src/android.ts:216-239]()

## Error Handling

The Android implementation uses `ActionableError` to provide user-friendly error messages:

- **Non-ASCII text without DeviceKit:** Suggests installing DeviceKit with GitHub link
- **UI Automator null root node:** Retries up to 10 times before failing
- **Install/uninstall failures:** Surfaces ADB error output
- **Unsupported operations:** Clear error messages for invalid buttons or swipe directions

**Sources:** [src/android.ts:345-346](), [src/android.ts:514](), [src/android.ts:158](), [src/android.ts:199]()

## Related Pages

For detailed information on specific aspects of Android support:

- **[AndroidRobot Implementation](#4.1):** Deep dive into the AndroidRobot class methods and implementation details
- **[ADB Integration](#4.2):** Complete documentation of ADB command execution, device detection, and error handling
- **[UI Automation on Android](#4.3):** UI Automator XML parsing, element detection strategies, and coordinate systems
- **[Android Testing](#4.4):** Test suite documentation and testing patterns for Android robot implementation

---

# Page: AndroidRobot Implementation

# AndroidRobot Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)

</details>



This document provides a comprehensive technical reference for the `AndroidRobot` class, which implements the `Robot` interface for Android devices. The AndroidRobot uses Android Debug Bridge (ADB) exclusively to control Android devices—both mobile phones and Android TVs—through shell commands and system utilities.

For information about the unified Robot interface that AndroidRobot implements, see [Common Device API](). For details on ADB integration patterns and command execution, see [ADB Integration](). For UI automation specifics, see [UI Automation on Android]().

## Class Architecture and Components

The Android platform support consists of two primary classes defined in [src/android.ts]():

```mermaid
classDiagram
    class Robot {
        <<interface>>
        +getScreenSize() Promise~ScreenSize~
        +tap(x, y) Promise~void~
        +swipe(direction) Promise~void~
        +getScreenshot() Promise~Buffer~
        +getElementsOnScreen() Promise~ScreenElement[]~
        +launchApp(packageName) Promise~void~
        +sendKeys(text) Promise~void~
        +pressButton(button) Promise~void~
        +setOrientation(orientation) Promise~void~
    }
    
    class AndroidRobot {
        -deviceId: string
        +adb(...args) Buffer
        +silentAdb(...args) Buffer
        -getUiAutomatorXml() Promise~UiAutomatorXml~
        -collectElements(node) ScreenElement[]
        -getScreenElementRect(node) ScreenElementRect
        -getFirstDisplayId() string | null
        -getDisplayCount() number
        -isDeviceKitInstalled() Promise~boolean~
        -escapeShellText(text) string
        +getSystemFeatures() string[]
    }
    
    class AndroidDeviceManager {
        +getConnectedDevices() AndroidDevice[]
        -getDeviceType(name) AndroidDeviceType
    }
    
    class AndroidDevice {
        +deviceId: string
        +deviceType: "tv" | "mobile"
    }
    
    Robot <|.. AndroidRobot : implements
    AndroidDeviceManager ..> AndroidDevice : creates
    AndroidDeviceManager ..> AndroidRobot : uses for detection
```

**Sources**: [src/android.ts:10-13](), [src/android.ts:75-480](), [src/robot.ts:47-143]()

## ADB Command Execution Pattern

The `AndroidRobot` class centralizes all ADB interactions through two primary methods: `adb()` and `silentAdb()`. Both handle device targeting using the `-s` flag with the specific `deviceId`.

```mermaid
flowchart TD
    Method["Robot Method Called"]
    AdbMethod["adb(...args) or silentAdb(...args)"]
    GetPath["getAdbPath()"]
    EnvCheck{"ANDROID_HOME<br/>environment set?"}
    WinCheck{"Windows & LOCALAPPDATA?"}
    MacCheck{"macOS & HOME?"}
    FallbackPath["Use 'adb' from PATH"]
    ExecSync["execFileSync()"]
    AdbCommand["adb -s deviceId ...args"]
    Result["Return Buffer"]
    
    Method --> AdbMethod
    AdbMethod --> GetPath
    GetPath --> EnvCheck
    EnvCheck -->|Yes| PathJoin["ANDROID_HOME/platform-tools/adb"]
    EnvCheck -->|No| WinCheck
    WinCheck -->|Yes| WinPath["LOCALAPPDATA/Android/Sdk/..."]
    WinCheck -->|No| MacCheck
    MacCheck -->|Yes| MacPath["HOME/Library/Android/sdk/..."]
    MacCheck -->|No| FallbackPath
    
    PathJoin --> ExecSync
    WinPath --> ExecSync
    MacPath --> ExecSync
    FallbackPath --> ExecSync
    ExecSync --> AdbCommand
    AdbCommand --> Result
    Result --> Method
```

The execution parameters are defined as constants:
- **TIMEOUT**: `30000` (30 seconds) [src/android.ts:70]()
- **MAX_BUFFER_SIZE**: `8MB` (1024 * 1024 * 8) to handle large outputs like screenshots or UI dumps [src/android.ts:71]()

The `adb()` method [src/android.ts:80-85]() uses default stdio, while `silentAdb()` [src/android.ts:87-93]() pipes all stdio streams to prevent command output from leaking to the server console.

**Sources**: [src/android.ts:33-55](), [src/android.ts:70-71](), [src/android.ts:80-93]()

## Device Initialization and Features

The AndroidRobot constructor accepts a `deviceId` string [src/android.ts:77](), which corresponds to the device serial number. The class determines device capabilities dynamically via the Package Manager:

The `getSystemFeatures()` method [src/android.ts:95-102]() executes `adb shell pm list features` and parses the output into a string array. This is used by `AndroidDeviceManager` to distinguish between mobile and TV devices by checking for:
- `android.software.leanback`
- `android.hardware.type.television`

**Sources**: [src/android.ts:77-78](), [src/android.ts:95-102](), [src/android.ts:484-492]()

## Screen Size and Coordinate System

Screen dimensions are retrieved using the Window Manager (`wm`) service:

```mermaid
flowchart TD
    GetSize["getScreenSize()"]
    WmSize["adb shell wm size"]
    Output["Physical size: 1080x2340"]
    Parse["Split by space, get last token"]
    Split["Split by 'x', convert to numbers"]
    Return["Return {width, height, scale: 1}"]
    
    GetSize --> WmSize
    WmSize --> Output
    Output --> Parse
    Parse --> Split
    Split --> Return
```

The returned `ScreenSize` object [src/android.ts:104-117]() always uses `scale: 1` because ADB coordinates are in physical pixels. This contrasts with iOS where coordinates use logical points.

**Sources**: [src/android.ts:104-117]()

## Screenshot Capture with Display Detection

AndroidRobot implements sophisticated display detection to handle multi-display devices (like foldables or TVs with external outputs):

The implementation at [src/android.ts:271-286]() uses a multi-tier strategy:

1. **Single Display Path**: For devices with one display, uses `adb exec-out screencap -p` [src/android.ts:274]().
2. **Modern Android (11+)**: Uses `cmd display get-displays` to find the active display's `uniqueId` [src/android.ts:219-238]().
3. **Legacy Fallback**: Parses `dumpsys display` for `DisplayViewport` entries with `isActive=true` [src/android.ts:245-266]().
4. **Display Targeting**: Captures specific display using `screencap -p -d displayId` [src/android.ts:285]().

**Sources**: [src/android.ts:208-286]()

## UI Element Detection via UIAutomator

AndroidRobot uses the UIAutomator framework to extract screen element information. It parses the XML hierarchy into a structured list of `ScreenElement` objects.

The `UiAutomatorXmlNode` interface [src/android.ts:15-25]() represents the parsed XML structure with these key attributes:
- `class` - Widget type (e.g., "android.widget.TextView")
- `text` - Visible text content
- `content-desc` - Accessibility description
- `hint` - Input hint text
- `bounds` - Screen coordinates in format `[left,top][right,bottom]`
- `resource-id` - Unique identifier for the element
- `focused` - Whether element has focus (crucial for Android TV)

The element collection logic at [src/android.ts:288-332]() filters nodes to only include those with visible text or descriptions and positive dimensions. It handles a known ADB bug where `uiautomator dump` might return "null root node" by retrying up to 10 times [src/android.ts:446-455]().

**Sources**: [src/android.ts:15-31](), [src/android.ts:288-332](), [src/android.ts:442-479]()

## App Management Operations

AndroidRobot provides app lifecycle management through standard ADB shell commands:

| Operation | Command | Implementation |
|-----------|---------|----------------|
| **List Apps** | `cmd package query-activities` | [src/android.ts:119-132]() |
| **Launch App** | `monkey -p packageName` | [src/android.ts:143-160]() |
| **Terminate App** | `am force-stop packageName` | [src/android.ts:334-336]() |
| **Install App** | `adb install -r path` | [src/android.ts:338-347]() |
| **Uninstall App** | `adb uninstall bundleId` | [src/android.ts:349-358]() |
| **Open URL** | `am start -a VIEW -d url` | [src/android.ts:360-362]() |

The `launchApp` method [src/android.ts:143-160]() includes a special case for Android 13+ (API 33) to set per-app locales using `cmd locale set-app-locales` before launching via the `monkey` tool.

**Sources**: [src/android.ts:119-132](), [src/android.ts:143-160](), [src/android.ts:334-362]()

## Input Operations

### Tap and Gestures

Touch operations use the `input` command:
- **tap(x, y)** [src/android.ts:414-416](): Executes `input tap x y`.
- **longPress(x, y)** [src/android.ts:418-421](): Simulated as `input swipe x y x y 500` (500ms duration).
- **doubleTap(x, y)** [src/android.ts:423-427](): Two `tap` calls with a 100ms `setTimeout` delay.

### Swipe Gestures

The AndroidRobot supports two swipe methods:
- **swipe(direction)** [src/android.ts:171-203](): Calculates screen-relative coordinates (80% to 20% of screen size) based on the `SwipeDirection` enum.
- **swipeFromCoordinate(x, y, direction, distance?)** [src/android.ts:205-243](): Starts at `(x, y)` and moves in a direction for a specific distance (defaulting to 30% of screen size).

**Sources**: [src/android.ts:171-243](), [src/android.ts:414-427]()

### Button Press Mapping

Physical and virtual buttons are mapped to Android keycodes using the `BUTTON_MAP` constant [src/android.ts:57-68]():

| Robot Button | Android Keycode |
|--------------|-----------------|
| BACK | KEYCODE_BACK |
| HOME | KEYCODE_HOME |
| VOLUME_UP | KEYCODE_VOLUME_UP |
| DPAD_CENTER | KEYCODE_DPAD_CENTER |
| DPAD_UP | KEYCODE_DPAD_UP |

The `pressButton()` method [src/android.ts:405-412]() validates the mapping and executes `adb shell input keyevent`.

**Sources**: [src/android.ts:57-68](), [src/android.ts:405-412]()

## Text Input Strategy with DeviceKit

Text input on Android requires different strategies depending on character encoding. Standard ADB `input text` only reliably supports ASCII.

```mermaid
flowchart TD
    SendKeys["sendKeys(text)"]
    CheckAscii{"isAscii(text)?"}
    InputText["adb shell input text escaped"]
    CheckDeviceKit{"isDeviceKitInstalled()?"}
    Base64Encode["Base64 encode text"]
    SetClipboard["Broadcast devicekit.clipboard.set"]
    PasteKeys["input keyevent KEYCODE_PASTE"]
    
    SendKeys --> CheckAscii
    CheckAscii -->|Yes| InputText
    CheckAscii -->|No| CheckDeviceKit
    CheckDeviceKit -->|Yes| Base64Encode
    Base64Encode --> SetClipboard
    SetClipboard --> PasteKeys
    CheckDeviceKit -->|No| ThrowError["ActionableError: Install DeviceKit"]
```

The implementation at [src/android.ts:378-403]() uses:
1. **ASCII Path**: Escapes special shell characters using `escapeShellText()` [src/android.ts:368-371]() and sends via `input text`.
2. **Unicode Path**: Checks for the presence of `com.mobilenext.devicekit` [src/android.ts:373-376](). If found, it uses a broadcast intent to set the device clipboard with Base64 encoded text and triggers a `KEYCODE_PASTE` event.

**Sources**: [src/android.ts:368-403]()

## AndroidDeviceManager

The `AndroidDeviceManager` class [src/android.ts:482-513]() handles device discovery:

1. Executes `adb devices` and parses the output to find connected serials [src/android.ts:496-502]().
2. For each device, it instantiates an `AndroidRobot` and calls `getSystemFeatures()` [src/android.ts:485]().
3. It determines if the device is a `"tv"` or `"mobile"` based on the presence of `leanback` or `television` features [src/android.ts:486-491]().

**Sources**: [src/android.ts:482-513]()

---

# Page: ADB Integration

# ADB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)

</details>



This document describes how `mobile-mcp` integrates with Android Debug Bridge (ADB) to control Android devices and TVs. It covers ADB path resolution, command execution patterns, device detection, and the specific ADB operations used throughout the system.

For information about the higher-level `AndroidRobot` implementation, see [AndroidRobot Implementation](4.1). For Android-specific UI automation using UIAutomator, see [UI Automation on Android](4.3).

---

## ADB Path Resolution

The system uses a multi-tier fallback strategy to locate the `adb` executable on the host machine. This ensures compatibility across different development environment configurations (Windows, macOS, Linux) without requiring explicit configuration in most cases.

```mermaid
flowchart TD
    Start["getAdbPath()"]
    CheckWin{"Is Windows?"}
    CheckEnv{"ANDROID_HOME<br/>env var set?"}
    UseEnv["Return ANDROID_HOME/<br/>platform-tools/adb"]
    
    CheckWinAppData{"LOCALAPPDATA<br/>exists?"}
    UseWinDefault["Return %LOCALAPPDATA%/<br/>Android/Sdk/platform-tools/adb.exe"]
    
    CheckMac{"Is Darwin?"}
    CheckMacDefault{"~/Library/Android/sdk<br/>exists?"}
    UseMacDefault["Return ~/Library/Android/sdk/<br/>platform-tools/adb"]
    
    UseSystem["Return 'adb'<br/>(system PATH)"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckWin
    
    CheckWin -->|Yes| CheckWinAppData
    CheckWinAppData -->|Yes| UseWinDefault
    CheckWinAppData -->|No| UseSystem
    
    CheckWin -->|No| CheckMac
    CheckMac -->|Yes| CheckMacDefault
    CheckMacDefault -->|Yes| UseMacDefault
    CheckMacDefault -->|No| UseSystem
    CheckMac -->|No| UseSystem
```

**Sources:** [src/android.ts:33-55]()

### Path Resolution Logic

The `getAdbPath()` function implements the following resolution order:

| Priority | Path Source | Platform | Notes |
|----------|------------|-----------|-------|
| 1 | `ANDROID_HOME` environment variable | All | Recommended for custom SDK locations [src/android.ts:35-37]() |
| 2 | Windows Local AppData | Windows | `%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe` [src/android.ts:39-44]() |
| 3 | macOS Default SDK location | macOS | `~/Library/Android/sdk/platform-tools/adb` [src/android.ts:46-51]() |
| 4 | System PATH | All | Returns `"adb"` or `"adb.exe"`, relying on OS PATH [src/android.ts:54]() |

The function performs filesystem checks using `existsSync()` before returning hardcoded default paths, falling back to the next option if the file is not found.

**Sources:** [src/android.ts:33-55]()

---

## Command Execution Architecture

The `AndroidRobot` class provides two primary methods for executing ADB commands: `adb()` for standard operations and `silentAdb()` for operations where stderr output should be suppressed or captured via pipe.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        Robot["AndroidRobot"]
        AdbMethod["adb(...args)"]
        SilentAdb["silentAdb(...args)"]
        AdbPath["getAdbPath()"]
    end

    subgraph "System Execution"
        ExecFileSync["node:child_process<br/>execFileSync()"]
        AdbCli["adb CLI"]
        Device["Android Device"]
    end
    
    Robot -->|"calls"| AdbMethod
    Robot -->|"calls"| SilentAdb
    AdbMethod -->|"resolves"| AdbPath
    AdbMethod -->|"spawns"| ExecFileSync
    SilentAdb -->|"pipes stdio"| ExecFileSync
    ExecFileSync -->|"executes"| AdbCli
    AdbCli -->|"-s deviceId"| Device
```

**Sources:** [src/android.ts:80-93]()

### Execution Parameters

Both methods configure `execFileSync()` with standardized parameters to ensure reliability:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `maxBuffer` | 8 MB (`1024 * 1024 * 8`) | Prevents overflow for large outputs like UI XML or screenshots [src/android.ts:71]() |
| `timeout` | 30,000 ms (30 seconds) | Prevents hanging on unresponsive devices [src/android.ts:70]() |
| Device targeting | `-s ${this.deviceId}` | Ensures commands target the specific device instance [src/android.ts:81]() |

The `silentAdb()` method specifically sets `stdio: ["pipe", "pipe", "pipe"]` to prevent command output from leaking to the server's main process stderr, which is critical for MCP transport stability.

**Sources:** [src/android.ts:80-93]()

---

## ADB Command Categories

The system utilizes various ADB subsystems to implement the `Robot` interface.

### UI Interaction
The `input` shell command is used for all coordinate-based and key-based interactions.

| Operation | ADB Command | Implementation Details |
|-----------|-------------|------------------------|
| **Tap** | `input tap x y` | Executes a single point touch [src/android.ts:511]() |
| **Swipe** | `input swipe x0 y0 x1 y1 duration` | Default duration is 1000ms [src/android.ts:202]() |
| **Key Event** | `input keyevent <KEYCODE>` | Uses `BUTTON_MAP` to translate generic buttons [src/android.ts:57-68](), [src/android.ts:507]() |
| **Type Text** | `input text <string>` | Used for ASCII text input [src/android.ts:485]() |

**Sources:** [src/android.ts:171-246](), [src/android.ts:485-512]()

### App Management
Leverages the Package Manager (`pm`) and Activity Manager (`am`) tools.

| Operation | ADB Command | Purpose |
|-----------|-------------|---------|
| **List Apps** | `cmd package query-activities` | Queries only apps with `LAUNCHER` category [src/android.ts:121]() |
| **Launch App** | `monkey -p <pkg> -c ...` | Uses the monkey tool to trigger a launch intent [src/android.ts:156]() |
| **Set Locale** | `cmd locale set-app-locales` | Per-app locale (Android 13+) [src/android.ts:149]() |
| **Stop App** | `am force-stop <pkg>` | Forcefully terminates a package [src/android.ts:431]() |

**Sources:** [src/android.ts:119-160](), [src/android.ts:431]()

### Screen & Display Information
Retrieves physical and logical display properties.

| Operation | ADB Command | Parsing Strategy |
|-----------|-------------|------------------|
| **Screen Size** | `wm size` | Parses "Physical size: WxH" [src/android.ts:105-117]() |
| **Screenshot** | `exec-out screencap -p` | Streams binary PNG data directly [src/android.ts:370]() |
| **UI Dump** | `uiautomator dump /dev/tty` | Streams XML hierarchy to stdout [src/android.ts:540]() |
| **Processes** | `ps -e` | Filters for non-system processes (starting with 'u') [src/android.ts:163-169]() |

**Sources:** [src/android.ts:104-117](), [src/android.ts:366-382](), [src/android.ts:538-563]()

---

## Multi-Display and Foldable Support

For devices with multiple displays (like foldables or TVs with external panels), `AndroidRobot` attempts to identify the active display for screenshots and interactions.

```mermaid
sequenceDiagram
    participant R as AndroidRobot
    participant ADB as ADB Shell
    
    R->>ADB: dumpsys SurfaceFlinger --display-id
    ADB-->>R: List of display IDs
    
    alt Multiple Displays Found
        R->>ADB: cmd display get-displays (Android 11+)
        ADB-->>R: Detailed display states
        Note over R: Filter for state=ON
    else Fallback
        R->>ADB: dumpsys display
        Note over R: Regex match DisplayViewport{isActive=true}
    end
    
    R->>ADB: exec-out screencap -p -d <displayId>
```

**Sources:** [src/android.ts:302-363]()

The system uses `getFirstDisplayId()` to determine which display to target. It prioritizes the `cmd display` utility on modern Android versions, falling back to parsing `dumpsys display` for legacy support.

**Sources:** [src/android.ts:312-363]()

---

## Button Mapping

The `AndroidRobot` maps high-level `Button` types to Android `KEYCODE` constants.

| Robot Button | ADB Keycode |
|--------------|-------------|
| `BACK` | `KEYCODE_BACK` |
| `HOME` | `KEYCODE_HOME` |
| `VOLUME_UP` | `KEYCODE_VOLUME_UP` |
| `VOLUME_DOWN` | `KEYCODE_VOLUME_DOWN` |
| `ENTER` | `KEYCODE_ENTER` |
| `DPAD_CENTER`| `KEYCODE_DPAD_CENTER` |
| `DPAD_UP` | `KEYCODE_DPAD_UP` |
| `DPAD_DOWN` | `KEYCODE_DPAD_DOWN` |
| `DPAD_LEFT` | `KEYCODE_DPAD_LEFT` |
| `DPAD_RIGHT`| `KEYCODE_DPAD_RIGHT` |

**Sources:** [src/android.ts:57-68]()

---

## Error Handling

ADB operations are wrapped in try-catch blocks to provide `ActionableError` messages when possible. For example, when launching an app, if the `monkey` command fails, it suggests checking if the package exists.

```typescript
try {
    this.silentAdb("shell", "monkey", "-p", packageName, "-c", "android.intent.category.LAUNCHER", "1");
} catch (error) {
    throw new ActionableError(`Failed launching app with package name "${packageName}", please make sure it exists`);
}
```

**Sources:** [src/android.ts:155-160]()

Additionally, the system handles version-specific failures gracefully, such as `set-app-locales` failing on versions older than Android 13 (API 33).

**Sources:** [src/android.ts:150-152]()

---

# Page: UI Automation on Android

# UI Automation on Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)

</details>



## Purpose and Scope

This document describes the UI automation mechanisms used by the Android platform implementation in `mobile-mcp`. Android UI automation relies on the **UIAutomator** framework, which provides XML-based element detection, and **ADB** shell commands for input simulation. This page covers element detection, XML parsing, gesture simulation, and text input handling.

For information about the broader `AndroidRobot` implementation and lifecycle management, see [4.1 AndroidRobot Implementation](). For details on ADB command execution and device management, see [4.2 ADB Integration](). For cross-platform UI interaction patterns, see [8.1 UI Element Detection]() and [8.3 Gesture Simulation]().

---

## UIAutomator XML-Based Element Detection

Android's UI automation relies on the UIAutomator framework, which provides a structured representation of the screen's UI hierarchy as XML. The `AndroidRobot` class [src/android.ts:75]() retrieves this XML dump and parses it to extract interactive elements.

### XML Schema and Data Structures

The UIAutomator XML output represents UI elements as nested `<node>` elements with attributes describing their properties. The system defines TypeScript interfaces to model this structure:

**Data Mapping: XML to Code Entities**

```mermaid
graph TB
    UiAutomatorXml["UiAutomatorXml<br/>{hierarchy}"]
    Hierarchy["hierarchy<br/>{node}"]
    RootNode["UiAutomatorXmlNode<br/>Root Element"]
    ChildNodes["node: UiAutomatorXmlNode[]<br/>Child Elements"]
    Attributes["Attributes:<br/>class, text, bounds,<br/>hint, focused,<br/>content-desc,<br/>resource-id"]
    
    UiAutomatorXml --> Hierarchy
    Hierarchy --> RootNode
    RootNode --> ChildNodes
    RootNode --> Attributes
    ChildNodes --> RootNode
    
    ScreenElement["ScreenElement<br/>{type, text, label,<br/>rect, identifier,<br/>focused}"]
    
    RootNode -.->|"collectElements()"| ScreenElement
```

**Sources:** [src/android.ts:15-31](), [src/robot.ts:25-32]()

The `UiAutomatorXmlNode` interface [src/android.ts:15-25]() captures the recursive structure of the XML, where each node can contain an array of child nodes. Key attributes include:

| Attribute | Purpose | Maps To |
|-----------|---------|---------|
| `class` | Widget type (e.g., `android.widget.TextView`) | `ScreenElement.type` |
| `text` | Visible text content | `ScreenElement.text` |
| `content-desc` | Accessibility description | `ScreenElement.label` (primary) |
| `hint` | Input field hint text | `ScreenElement.label` (fallback) |
| `bounds` | Element position `[x1,y1][x2,y2]` | `ScreenElement.rect` |
| `resource-id` | Unique identifier | `ScreenElement.identifier` |
| `focused` | Focus state (`"true"` or `"false"`) | `ScreenElement.focused` |

**Sources:** [src/android.ts:15-25](), [src/android.ts:302-322](), [src/robot.ts:25-32]()

---

## XML Retrieval and Parsing Flow

The element detection process involves three stages: XML dump retrieval, parsing, and element extraction.

**Sequence: Element Detection Flow**

```mermaid
sequenceDiagram
    participant Tool as "MCP Tool<br/>(mobile_list_elements)"
    participant Robot as "AndroidRobot"
    participant ADB as "ADB Command"
    participant Parser as "fast-xml-parser"
    participant Collector as "collectElements()"
    
    Tool->>Robot: getElementsOnScreen()
    Robot->>Robot: getUiAutomatorXml()
    Robot->>Robot: getUiAutomatorDump()
    
    loop "Retry up to 10 times"
        Robot->>ADB: adb exec-out uiautomator dump /dev/tty
        ADB-->>Robot: XML string (or error)
        alt "null root node error"
            Robot->>Robot: Retry
        else "Valid XML"
            Robot->>Robot: Extract from <?xml marker
        end
    end
    
    Robot->>Parser: XMLParser.parse(dump)
    Parser-->>Robot: UiAutomatorXml object
    
    Robot->>Collector: collectElements(hierarchy.node)
    
    loop "Recursive traversal"
        Collector->>Collector: Process node.node children
        alt "Node has text/label"
            Collector->>Collector: Create ScreenElement
            Collector->>Collector: getScreenElementRect(node)
            Collector->>Collector: Filter by rect size > 0
        end
    end
    
    Collector-->>Robot: ScreenElement[]
    Robot-->>Tool: Element list
```

**Sources:** [src/android.ts:327-345](), [src/android.ts:442-467]()

### UIAutomator Dump Retrieval

The `getUiAutomatorDump()` method [src/android.ts:442-457]() executes the UIAutomator dump command and implements retry logic to handle transient failures. It specifically targets `/dev/tty` to stream the XML directly to the output buffer [src/android.ts:446]().

The method retries up to 10 times if it encounters the error `"null root node returned by UiTestAutomationBridge"`, which occurs when the UI hierarchy is temporarily unavailable (e.g., during screen transitions). Once valid XML is received, it extracts the content starting from the `<?xml` marker [src/android.ts:453]().

**Sources:** [src/android.ts:442-457]()

### XML Parsing

The `getUiAutomatorXml()` method [src/android.ts:459-467]() uses the `fast-xml-parser` library with specific configuration to ensure attributes are parsed correctly:

```typescript
const parser = new xml.XMLParser({
    ignoreAttributes: false,
    attributeNamePrefix: "",
});
```

**Sources:** [src/android.ts:460-463]()

---

## Element Tree Traversal and Extraction

The `collectElements()` method [src/android.ts:288-325]() recursively traverses the parsed XML tree to extract interactive elements.

**Logic: Recursive Traversal**

```mermaid
graph TB
    Start["collectElements(node)"]
    CheckChildren{"Has node.node<br/>children?"}
    IsArray{"Is node.node<br/>an array?"}
    IterateArray["Iterate each childNode"]
    RecurseSingle["collectElements(node.node)"]
    RecurseChild["collectElements(childNode)"]
    
    CheckText{"Has text OR<br/>content-desc OR<br/>hint?"}
    CreateElement["Create ScreenElement:<br/>type = node.class<br/>text = node.text<br/>label = content-desc || hint"]
    
    GetRect["getScreenElementRect(node)"]
    ParseBounds["Parse bounds:<br/>[x1,y1][x2,y2]"]
    
    CheckFocused{"focused === 'true'?"}
    SetFocused["element.focused = true"]
    
    CheckResourceId{"Has resource-id?"}
    SetIdentifier["element.identifier = resource-id"]
    
    CheckSize{"rect.width > 0<br/>AND<br/>rect.height > 0?"}
    AddElement["elements.push(element)"]
    
    Return["Return elements[]"]
    
    Start --> CheckChildren
    CheckChildren -->|Yes| IsArray
    CheckChildren -->|No| CheckText
    
    IsArray -->|Yes| IterateArray
    IsArray -->|No| RecurseSingle
    
    IterateArray --> RecurseChild
    RecurseSingle --> CheckText
    RecurseChild --> CheckText
    
    CheckText -->|Yes| CreateElement
    CheckText -->|No| Return
    
    CreateElement --> GetRect
    GetRect --> ParseBounds
    ParseBounds --> CheckFocused
    
    CheckFocused -->|Yes| SetFocused
    CheckFocused -->|No| CheckResourceId
    SetFocused --> CheckResourceId
    
    CheckResourceId -->|Yes| SetIdentifier
    CheckResourceId -->|No| CheckSize
    SetIdentifier --> CheckSize
    
    CheckSize -->|Yes| AddElement
    CheckSize -->|No| Return
    AddElement --> Return
```

**Sources:** [src/android.ts:288-325]()

### Element Creation Logic

The method creates a `ScreenElement` only if the node contains meaningful content (text, content description, or hint) [src/android.ts:301]().

The element construction prioritizes attributes:
1. **type**: Derived from `node.class` (e.g., `"android.widget.Button"`) [src/android.ts:303]()
2. **text**: Directly from `node.text` [src/android.ts:304]()
3. **label**: Prefers `content-desc` over `hint` [src/android.ts:305]()
4. **focused**: Set to `true` if `node.focused === "true"` [src/android.ts:309-312]()
5. **identifier**: Set from `resource-id` if present [src/android.ts:314-317]()

**Sources:** [src/android.ts:301-322]()

### Bounds Parsing

The `getScreenElementRect()` method [src/android.ts:469-479]() parses Android's bounds format `[left,top][right,bottom]` using a regular expression:

```typescript
const [, left, top, right, bottom] = bounds.match(/^\[(\d+),(\d+)\]\[(\d+),(\d+)\]$/)?.map(Number) || [];
```

Elements with zero width or height are filtered out [src/android.ts:319-321]() to exclude invisible or collapsed UI components.

**Sources:** [src/android.ts:469-479](), [src/android.ts:319-321]()

---

## Input Simulation Methods

Android UI automation uses ADB shell commands for all input operations. The `AndroidRobot` class provides methods for taps, swipes, and text entry.

### Touch Input Operations

| Method | Implementation | Command Example |
|--------|---------------|-----------------|
| `tap(x, y)` | `adb shell input tap` | `adb shell input tap 100 200` [src/android.ts:415]() |
| `longPress(x, y)` | `adb shell input swipe` | `adb shell input swipe 100 200 100 200 500` [src/android.ts:420]() |
| `doubleTap(x, y)` | Two `tap()` calls | Calls `this.tap()` twice with 100ms delay [src/android.ts:424-427]() |

**Sources:** [src/android.ts:414-427]()

### Swipe Gestures

The system provides two swipe methods with different coordinate calculation strategies:

1. **`swipe(direction)`**: Uses screen-relative percentages (e.g., 80% to 20% for "up") [src/android.ts:171-203]().
2. **`swipeFromCoordinate(x, y, direction, distance?)`**: Swipes from a specific point, defaulting to 30% of the screen dimension if no distance is provided [src/android.ts:205-245]().

Both methods use a 1000ms duration for the swipe command [src/android.ts:202](), [src/android.ts:244]().

**Sources:** [src/android.ts:171-245]()

---

## Text Input Handling

Text input on Android requires special handling based on character encoding. The system distinguishes between ASCII and non-ASCII text.

**Logic: sendKeys Workflow**

```mermaid
graph TB
    SendKeys["sendKeys(text)"]
    
    CheckEmpty{"text === ''?"}
    ReturnEarly["Return early"]
    
    CheckAscii{"isAscii(text)?"}
    
    AsciiPath["ASCII Path"]
    EscapeText["escapeShellText(text)"]
    InputText["adb shell input text<br/>escaped_text"]
    
    NonAsciiPath["Non-ASCII Path"]
    CheckDeviceKit{"isDeviceKitInstalled()?"}
    
    DeviceKitPath["DeviceKit Path"]
    Base64Encode["Base64 encode text"]
    SetClipboard["adb shell am broadcast<br/>-a devicekit.clipboard.set<br/>-e encoding base64<br/>-e text base64_text"]
    Paste["adb shell input keyevent<br/>KEYCODE_PASTE"]
    ClearClipboard["adb shell am broadcast<br/>-a devicekit.clipboard.clear"]
    
    ThrowError["throw ActionableError:<br/>'Non-ASCII text not supported,<br/>install devicekit'"]
    
    SendKeys --> CheckEmpty
    CheckEmpty -->|Yes| ReturnEarly
    CheckEmpty -->|No| CheckAscii
    
    CheckAscii -->|Yes| AsciiPath
    CheckAscii -->|No| NonAsciiPath
    
    AsciiPath --> EscapeText
    EscapeText --> InputText
    
    NonAsciiPath --> CheckDeviceKit
    CheckDeviceKit -->|Yes| DeviceKitPath
    CheckDeviceKit -->|No| ThrowError
    
    DeviceKitPath --> Base64Encode
    Base64Encode --> SetClipboard
    SetClipboard --> Paste
    Paste --> ClearClipboard
```

**Sources:** [src/android.ts:378-403]()

### ASCII Text Input

For ASCII text [src/android.ts:385-389](), the system:
1. Validates using `isAscii(text)` [src/android.ts:364-366]().
2. Escapes shell special characters via `escapeShellText(text)` [src/android.ts:368-371]().
3. Executes `adb shell input text <escaped_text>` [src/android.ts:388]().

### Non-ASCII Text Input

Non-ASCII text requires the **DeviceKit** companion app [src/android.ts:390-402](). The implementation:
1. Checks for DeviceKit installation (`com.mobilenext.devicekit`) [src/android.ts:373-376]().
2. Base64 encodes the text [src/android.ts:392]().
3. Sends a broadcast to DeviceKit to set the clipboard [src/android.ts:395]().
4. Simulates a `KEYCODE_PASTE` keyevent [src/android.ts:396]().
5. Clears the clipboard via broadcast [src/android.ts:399]().

**Sources:** [src/android.ts:364-403]()

---

## Button Press Simulation

Hardware button presses are mapped to Android keycodes via `BUTTON_MAP` [src/android.ts:57-68]() and executed via `adb shell input keyevent`.

| Button | Keycode |
|--------|---------|
| `BACK` | `KEYCODE_BACK` |
| `HOME` | `KEYCODE_HOME` |
| `ENTER` | `KEYCODE_ENTER` |
| `DPAD_CENTER` | `KEYCODE_DPAD_CENTER` |

**Sources:** [src/android.ts:57-68](), [src/android.ts:405-412]()

---

## Edge Cases and Error Handling

### UIAutomator Null Root Node
The most common transient error occurs when UIAutomator returns `"null root node returned by UiTestAutomationBridge"` [src/android.ts:446](). The retry mechanism [src/android.ts:443-454]() attempts up to 10 times before failing.

### Zero-Size Elements
Elements with `width === 0` or `height === 0` are filtered out [src/android.ts:319-321]() because they represent collapsed views or invisible layout spacers.

**Sources:** [src/android.ts:319-321](), [src/android.ts:442-457]()

---

# Page: Android Testing

# Android Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/android.ts](test/android.ts)

</details>



This document covers the automated test suite for the Android platform implementation. The tests validate the `AndroidRobot` class functionality using physical or emulated Android devices.

For information about the Android robot implementation being tested, see [AndroidRobot Implementation](). For ADB integration details, see [ADB Integration](). For UI automation specifics, see [UI Automation on Android]().

## Test Framework and Setup

The Android test suite uses the Mocha testing framework with a device-aware test execution strategy. Tests are conditionally executed based on device availability to support development environments with varying device configurations.

### Device Detection and Test Skipping

The test suite queries connected Android devices at test initialization time and conditionally skips tests if no device is available:

```typescript
const manager = new AndroidDeviceManager();
const devices = manager.getConnectedDevices();
const hasOneAndroidDevice = devices.length === 1;
```
[test/android.ts:6-8]()

Each test uses the Mocha skip mechanism to gracefully handle missing devices:

```typescript
it("should be able to get the screen size", async function() {
    hasOneAndroidDevice || this.skip();
    // test implementation
});
```
[test/android.ts:14-15]()

This pattern allows the test suite to pass in CI/CD environments without Android devices while still executing tests in development environments with connected devices.

**Sources**: [test/android.ts:6-8](), [test/android.ts:14-15]()

### Test Device Requirements

Tests require:
- Exactly one Android device connected via ADB [test/android.ts:8]()
- Device must be in an unlocked state
- Common system apps installed (Chrome browser, Clock/Timer app, Settings) [test/android.ts:41, 52, 72]()
- Device must support standard Android APIs (input, screencap, uiautomator)

**Sources**: [test/android.ts:8-12](), [test/android.ts:41](), [test/android.ts:52](), [test/android.ts:72]()

## Test Suite Structure

The diagram below maps the test suite structure to the specific lines of code in `test/android.ts`.

```mermaid
graph TB
    TestSuite["test/android.ts<br/>Android Test Suite"]
    
    TestSuite --> DeviceInit["Device Initialization<br/>AndroidDeviceManager.getConnectedDevices()"]
    TestSuite --> RobotInit["Robot Instantiation<br/>new AndroidRobot(deviceId)"]
    
    subgraph "Test Categories"
        BasicOps["Basic Device Operations"]
        UIAutomation["UI Automation"]
        AppLifecycle["App Lifecycle"]
        DisplayMgmt["Display Management"]
    end
    
    RobotInit --> BasicOps
    RobotInit --> UIAutomation
    RobotInit --> AppLifecycle
    RobotInit --> DisplayMgmt
    
    BasicOps --> ScreenSize["getScreenSize()<br/>[test/android.ts:14-21]"]
    BasicOps --> Screenshot["getScreenshot()<br/>[test/android.ts:23-35]"]
    
    UIAutomation --> ListElements["getElementsOnScreen()<br/>[test/android.ts:50-68]"]
    UIAutomation --> SendKeys["sendKeys() + tap()<br/>[test/android.ts:70-97]"]
    UIAutomation --> OpenURL["openUrl()<br/>[test/android.ts:44-48]"]
    
    AppLifecycle --> ListApps["listApps()<br/>[test/android.ts:37-42]"]
    AppLifecycle --> LaunchTerminate["launchApp() + terminateApp()<br/>[test/android.ts:99-113]"]
    
    DisplayMgmt --> Orientation["setOrientation() + getOrientation()<br/>[test/android.ts:115-138]"]
```

**Sources**: [test/android.ts:10-139]()

The test suite is organized into a single `describe` block containing nine test cases, each validating a specific aspect of the `AndroidRobot` implementation. Tests are independent and can run in any order, though some tests perform cleanup operations to ensure a consistent device state.

## Test Coverage Mapping

The following table maps each test case to the `AndroidRobot` methods it exercises:

| Test Case | AndroidRobot Methods | ADB Commands Used | Purpose |
|-----------|---------------------|-------------------|---------|
| `should be able to get the screen size` | `getScreenSize()` | `adb shell wm size` | Validates screen dimension detection [test/android.ts:14-21]() |
| `should be able to take screenshot` | `getScreenSize()`, `getScreenshot()` | `adb exec-out screencap -p` | Tests PNG screenshot capture and validation [test/android.ts:23-35]() |
| `should be able to list apps` | `listApps()` | `adb shell pm list packages` | Verifies launcher app enumeration [test/android.ts:37-42]() |
| `should be able to open a url` | `openUrl()` | `adb shell am start` | Tests deep linking and URL handling [test/android.ts:44-48]() |
| `should be able to list elements on screen` | `openUrl()`, `terminateApp()`, `getElementsOnScreen()` | `adb exec-out uiautomator dump` | Validates UIAutomator XML parsing [test/android.ts:50-68]() |
| `should be able to send keys and tap` | `launchApp()`, `terminateApp()`, `tap()`, `sendKeys()`, `getElementsOnScreen()` | `adb shell input text`, `adb shell input tap` | Tests text input and coordinate-based interaction [test/android.ts:70-97]() |
| `should be able to launch and terminate an app` | `launchApp()`, `terminateApp()`, `listRunningProcesses()` | `adb shell monkey`, `adb shell am force-stop` | Verifies app lifecycle management [test/android.ts:99-113]() |
| `should handle orientation changes` | `setOrientation()`, `getOrientation()`, `getScreenSize()` | `adb shell settings put system` | Tests display orientation control [test/android.ts:115-138]() |

**Sources**: [test/android.ts:14-138]()

## Test Execution Flow

This diagram bridges the Natural Language test steps to the internal code execution flow.

```mermaid
sequenceDiagram
    participant Mocha as "Mocha Test Runner"
    participant Test as "test/android.ts"
    participant Manager as "AndroidDeviceManager"
    participant Robot as "AndroidRobot"
    participant ADB as "ADB CLI"
    
    Mocha->>Manager: getConnectedDevices() [test/android.ts:7]
    Manager->>ADB: adb devices
    ADB-->>Manager: device list
    Manager-->>Mocha: [AndroidDevice]
    
    Note over Mocha,Test: Test begins execution
    
    Mocha->>Test: Run test function
    Test->>Test: Check hasOneAndroidDevice [test/android.ts:15]
    
    alt No device connected
        Test->>Mocha: this.skip()
        Mocha-->>Test: Test skipped
    else Device available
        Test->>Robot: new AndroidRobot(deviceId) [test/android.ts:12]
        Test->>Robot: getScreenSize() [test/android.ts:16]
        Robot->>ADB: adb -s [id] shell wm size
        ADB-->>Robot: Physical size: 1080x1920
        Robot-->>Test: {width: 1080, height: 1920, scale: 1}
        Test->>Test: assert.ok(screenSize.width > 1024) [test/android.ts:17]
        Test-->>Mocha: Test passed
    end
```

**Sources**: [test/android.ts:6-21]()

### Test Execution Patterns

All tests follow a common execution pattern:

1. **Device Check**: Test function checks `hasOneAndroidDevice` flag [test/android.ts:15]()
2. **Skip or Continue**: If no device, call `this.skip()`, otherwise proceed [test/android.ts:15]()
3. **Setup**: Some tests perform cleanup operations (`terminateApp`, `pm clear`) [test/android.ts:72-73]()
4. **Action**: Execute the `AndroidRobot` method being tested [test/android.ts:81]()
5. **Delay**: Many tests include `setTimeout` delays to allow UI rendering [test/android.ts:77, 84, 91]()
6. **Assertion**: Verify expected results using Node's `assert` module [test/android.ts:80, 87]()
7. **Cleanup**: Some tests terminate apps or restore state [test/android.ts:96]()

**Sources**: [test/android.ts:14-15, 72-74, 77, 84, 91]()

## Detailed Test Case Analysis

### Screen Size and Screenshot Tests

These tests validate basic device introspection capabilities:

```mermaid
graph LR
    Test1["Test: Screen Size"]
    Test2["Test: Screenshot"]
    
    Test1 --> GetSize["android.getScreenSize()"]
    GetSize --> WMSize["adb shell wm size"]
    WMSize --> Assert1["Assert width > 1024<br/>Assert height > 1024<br/>Assert scale === 1"]
    
    Test2 --> GetSize2["android.getScreenSize()"]
    Test2 --> GetScreen["android.getScreenshot()"]
    GetScreen --> Screencap["adb exec-out screencap -p"]
    Screencap --> PNG["new PNG(buffer)"]
    PNG --> Validate["Validate PNG dimensions<br/>match screen size"]
```

**Sources**: [test/android.ts:14-35]()

The screenshot test validates that:
- Screenshot buffer is at least 64KB [test/android.ts:28]()
- Buffer contains valid PNG data by passing it to the `PNG` constructor [test/android.ts:31]()
- PNG dimensions exactly match reported screen size [test/android.ts:33-34]()
- The `scale` property is always `1` for Android [test/android.ts:19]()

### UI Element Detection Test

This test exercises the `UIAutomator` XML parsing pipeline via `getElementsOnScreen()` [test/android.ts:55]().

**Test Flow**:
1. Terminate Chrome to ensure clean state [test/android.ts:52]()
2. Press HOME button to return to launcher [test/android.ts:53]()
3. Open `https://www.example.com` via `openUrl()` [test/android.ts:54]()
4. Retrieve UI element tree [test/android.ts:55]()
5. Validate presence of specific elements by type, text, and label [test/android.ts:58-67]()

**Element Assertions**:
- `android.widget.TextView` with text starting with "This domain is for use..." [test/android.ts:58]()
- `android.widget.EditText` with label "Search or type URL" and text "example.com" [test/android.ts:62]()
- `android.widget.ImageButton` with empty text and label "New tab" [test/android.ts:66]()

**Sources**: [test/android.ts:50-68]()

### Text Input and Tap Interaction Test

This integration test validates coordinate-based UI interaction using the `com.google.android.deskclock` app.

```mermaid
sequenceDiagram
    participant Test as "test/android.ts"
    participant Robot as "AndroidRobot"
    participant Device as "Clock App UI"
    
    Test->>Robot: terminateApp("com.google.android.deskclock") [test/android.ts:72]
    Test->>Robot: adb("shell", "pm", "clear", ...) [test/android.ts:73]
    Test->>Robot: launchApp("com.google.android.deskclock") [test/android.ts:74]
    
    Note over Test,Device: Wait 3 seconds for UI [test/android.ts:77]
    
    Test->>Robot: getElementsOnScreen() [test/android.ts:78]
    Robot-->>Test: [elements]
    Test->>Test: Find element with label="Timer" [test/android.ts:79]
    Test->>Robot: tap(x, y) [test/android.ts:81]
    
    Note over Test,Device: Wait 3 seconds for transition [test/android.ts:84]
    
    Test->>Robot: getElementsOnScreen() [test/android.ts:85]
    Robot-->>Test: [elements]
    Test->>Test: Assert text="00h 00m 00s" exists [test/android.ts:86-87]
    Test->>Robot: sendKeys("123456") [test/android.ts:88]
    
    Note over Test,Device: Wait 3 seconds for update [test/android.ts:91]
    
    Test->>Robot: getElementsOnScreen() [test/android.ts:92]
    Robot-->>Test: [elements]
    Test->>Test: Assert text="12h 34m 56s" exists [test/android.ts:93-94]
    
    Test->>Robot: terminateApp(...) [test/android.ts:96]
```

**Sources**: [test/android.ts:70-97]()

### App Lifecycle Test

Validates process management capabilities:

1. Terminate Chrome if running [test/android.ts:103]()
2. Launch Chrome [test/android.ts:105]()
3. Wait 3 seconds for app startup [test/android.ts:106]()
4. Query running processes via `listRunningProcesses()` [test/android.ts:107]()
5. Assert Chrome process exists [test/android.ts:108]()
6. Terminate Chrome [test/android.ts:110]()
7. Assert Chrome process no longer exists [test/android.ts:112]()

**Sources**: [test/android.ts:99-113]()

### Orientation Management Test

This test validates display orientation control and state consistency:

1. Query initial orientation (assumed portrait) [test/android.ts:119]()
2. Capture screen size in portrait mode [test/android.ts:121]()
3. Set orientation to landscape [test/android.ts:124]()
4. Wait 1.5 seconds for rotation animation [test/android.ts:125]()
5. Verify orientation changed to `landscape` [test/android.ts:127]()
6. Capture screen size in landscape [test/android.ts:128]()
7. Set orientation back to portrait [test/android.ts:131]()
8. Assert screen size unchanged between orientations [test/android.ts:137]()

**Sources**: [test/android.ts:115-138]()

## PNG Validation Integration

The screenshot test integrates with the `PNG` utility class defined in `src/png.ts` to validate image data:

```mermaid
graph TB
    Screenshot["android.getScreenshot()"]
    Buffer["Raw PNG Buffer"]
    PNGUtil["new PNG(buffer) [test/android.ts:31]"]
    GetDim["png.getDimensions() [test/android.ts:32]"]
    Validate["Assert dimensions match [test/android.ts:33-34]"]
    
    Screenshot --> Buffer
    Buffer --> PNGUtil
    PNGUtil --> GetDim
    GetDim --> Validate
```

**Sources**: [test/android.ts:27-34](), [src/png.ts]()

The test instantiates a `PNG` object with the screenshot buffer and calls `getDimensions()` to extract width and height from the PNG header. This validates that the screenshot is valid PNG data and matches the reported screen size.

## Test Execution and CI Integration

### Running Tests Locally

Tests can be executed using the standard Mocha command:

```bash
npm test
```

Individual test files can be run:

```bash
npx mocha test/android.ts
```

**Device Requirements**: At least one Android device must be connected and recognized by `adb devices` for tests to execute. Without a connected device, all tests will be skipped.

### CI/CD Behavior

In continuous integration environments without Android devices, the test suite will:
1. Detect zero connected devices via `AndroidDeviceManager.getConnectedDevices()` [test/android.ts:7]()
2. Set `hasOneAndroidDevice` to `false` [test/android.ts:8]()
3. Skip all test cases using Mocha's `this.skip()` mechanism [test/android.ts:15]()
4. Report tests as "skipped" rather than "failed"

**Sources**: [test/android.ts:6-15]()

## Test Dependencies and Imports

The test file imports three key components:

| Import | Source Path | Purpose |
|--------|-------------|---------|
| `assert` | `node:assert` | Node.js assertion methods [test/android.ts:1]() |
| `PNG` | `../src/png` | Utility for parsing and validating PNG image data [test/android.ts:3]() |
| `AndroidRobot` | `../src/android` | Main Android device control implementation [test/android.ts:4]() |
| `AndroidDeviceManager` | `../src/android` | Device discovery and enumeration service [test/android.ts:4]() |

**Sources**: [test/android.ts:1-4]()

---

# Page: iOS Physical Device Support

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

# Page: IosRobot Implementation

# IosRobot Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ios.ts](src/ios.ts)

</details>



## Purpose and Scope

This document provides detailed technical documentation for the `IosRobot` class, which implements the `Robot` interface for controlling physical iOS devices. The `IosRobot` class is responsible for bridging high-level device operations to two underlying platform tools: `go-ios` for device management and `WebDriverAgent` (WDA) for UI automation.

For iOS simulator support, see [Simctl Implementation](#6.1). For general Robot interface documentation, see [Robot Interface](#3). For WebDriverAgent integration details, see [WebDriverAgent for Physical Devices](#5.3). For iOS 17+ tunnel requirements, see [iOS Tunnel Requirements](#5.4).

**Sources:** [src/ios.ts:1-243]()

---

## Class Architecture

The `IosRobot` class implements a hybrid architecture where operations are split between two platform tools based on their capabilities:

```mermaid
graph TB
    IosRobot["IosRobot<br/>deviceId: string"]
    
    subgraph "Private Helper Methods"
        wda["wda()<br/>Returns WebDriverAgent"]
        ios["ios(...args)<br/>Executes go-ios CLI"]
        assertTunnelRunning["assertTunnelRunning()"]
        isListeningOnPort["isListeningOnPort(port)"]
    end
    
    subgraph "Device Management Operations"
        listApps["listApps()"]
        launchApp["launchApp(packageName)"]
        terminateApp["terminateApp(packageName)"]
        installApp["installApp(path)"]
        uninstallApp["uninstallApp(bundleId)"]
        getIosVersion["getIosVersion()"]
    end
    
    subgraph "UI Automation Operations"
        tap["tap(x, y)"]
        doubleTap["doubleTap(x, y)"]
        longPress["longPress(x, y)"]
        swipe["swipe(direction)"]
        swipeFromCoord["swipeFromCoordinate(x, y, dir, dist)"]
        sendKeys["sendKeys(text)"]
        getScreenshot["getScreenshot()"]
        getElementsOnScreen["getElementsOnScreen()"]
        pressButton["pressButton(button)"]
        setOrientation["setOrientation()"]
        getOrientation["getOrientation()"]
    end
    
    IosRobot --> wda
    IosRobot --> ios
    IosRobot --> assertTunnelRunning
    
    wda --> assertTunnelRunning
    wda --> isListeningOnPort
    
    listApps --> ios
    launchApp --> ios
    terminateApp --> ios
    installApp --> ios
    uninstallApp --> ios
    getIosVersion --> ios
    
    tap --> wda
    doubleTap --> wda
    longPress --> wda
    swipe --> wda
    swipeFromCoord --> wda
    sendKeys --> wda
    getScreenshot --> wda
    getElementsOnScreen --> wda
    pressButton --> wda
    setOrientation --> wda
    getOrientation --> wda
    
    listApps --> assertTunnelRunning
    launchApp --> assertTunnelRunning
    terminateApp --> assertTunnelRunning
    installApp --> assertTunnelRunning
    uninstallApp --> assertTunnelRunning
```

**Sources:** [src/ios.ts:43-243]()

---

## Initialization and Dependencies

### Constructor

The `IosRobot` class has a minimal constructor that accepts only a device identifier:

```typescript
public constructor(private deviceId: string)
```

The `deviceId` is the UDID (Unique Device Identifier) of the physical iOS device, obtained from `IosManager.listDevices()`.

**Sources:** [src/ios.ts:45-46]()

### Dependency Resolution

The class relies on two external tools whose paths are resolved at runtime:

| Tool | Resolved By | Default Location | Environment Variable |
|------|-------------|------------------|---------------------|
| `go-ios` | `getGoIosPath()` | `"ios"` (in PATH) | `GO_IOS_PATH` |
| `WebDriverAgent` | Direct connection | `localhost:8100` | N/A |

The `getGoIosPath()` function implements a simple resolution strategy:

```mermaid
graph LR
    Start["getGoIosPath()"] --> CheckEnv{"process.env.GO_IOS_PATH<br/>exists?"}
    CheckEnv -->|Yes| ReturnEnv["Return GO_IOS_PATH"]
    CheckEnv -->|No| ReturnDefault["Return 'ios'"]
```

**Sources:** [src/ios.ts:34-41]()

### Port Constants

Two port constants are critical to the `IosRobot` implementation:

- **`WDA_PORT = 8100`**: The local port where WebDriverAgent HTTP server should be accessible after port forwarding [src/ios.ts:8]().
- **`IOS_TUNNEL_PORT = 60105`**: The local port where the iOS tunnel should be listening (required for iOS 17+) [src/ios.ts:9]().

---

## Connection Validation Chain

Before executing any operation, `IosRobot` performs a multi-stage validation to ensure all required services are running. This validation chain prevents cryptic errors and provides actionable feedback.

```mermaid
sequenceDiagram
    participant Client
    participant IosRobot
    participant wda as "wda() method"
    participant Socket
    
    Client->>IosRobot: tap(x, y)
    IosRobot->>wda: await this.wda()
    
    wda->>wda: await assertTunnelRunning()
    wda->>wda: isTunnelRequired()?
    
    alt iOS >= 17
        wda->>Socket: Check port 60105
        alt Tunnel not running
            wda-->>IosRobot: throw ActionableError<br/>"iOS tunnel is not running"
        end
    end
    
    wda->>Socket: Check port 8100
    alt WDA forwarding not running
        wda-->>IosRobot: throw ActionableError<br/>"Port forwarding not running"
    end
    
    wda->>wda: new WebDriverAgent()
    wda->>wda: await wda.isRunning()
    
    alt WDA not responding
        wda-->>IosRobot: throw ActionableError<br/>"WebDriverAgent not running"
    end
    
    wda-->>IosRobot: Return WDA instance
    IosRobot->>IosRobot: wda.tap(x, y)
```

**Sources:** [src/ios.ts:48-93](), [src/ios.ts:70-76]()

### Port Checking Implementation

The `isListeningOnPort()` method performs TCP socket connection attempts to verify service availability:

```typescript
private isListeningOnPort(port: number): Promise<boolean>
```

This method creates a new `Socket` from `node:net`, attempts to connect to `localhost:port`, and returns `true` if successful or `false` on error [src/ios.ts:48-60]().

### Tunnel Requirement Detection

iOS 17+ requires a tunnel for device communication. The `isTunnelRequired()` method determines this by:

1. Calling `getIosVersion()` which executes `ios info` via the `ios()` helper [src/ios.ts:99-103]().
2. Parsing the `ProductVersion` from the JSON output [src/ios.ts:101-102]().
3. Returning `true` if the major version number is >= 17 [src/ios.ts:105-109]().

### Error Handling in Validation

The validation chain uses `ActionableError` to provide context-specific guidance:

| Validation Stage | Error Message | Guidance |
|-----------------|---------------|----------|
| Tunnel not running (iOS 17+) | "iOS tunnel is not running..." | [src/ios.ts:73]() |
| Port forwarding not running | "Port forwarding to WebDriverAgent is not running (tunnel okay)..." | [src/ios.ts:83]() |
| WDA not responding | "WebDriverAgent is not running on device (tunnel okay, port forwarding okay)..." | [src/ios.ts:89]() |

---

## Device Management Operations

Device management operations use the `go-ios` CLI tool exclusively. All operations except `listApps()` delegate to the private `ios()` helper method.

### The ios() Helper Method

```typescript
private async ios(...args: string[]): Promise<string>
```

This method resolves the `go-ios` binary path via `getGoIosPath()`, automatically injects `--udid` with the current `deviceId`, and executes the command synchronously using `execFileSync` [src/ios.ts:95-97]().

### App Management Operations

```mermaid
graph TB
    subgraph "IosRobot Methods"
        listApps["listApps()<br/>Returns InstalledApp[]"]
        launchApp["launchApp(packageName, locale?)"]
        terminateApp["terminateApp(packageName)"]
        installApp["installApp(path)"]
        uninstallApp["uninstallApp(bundleId)"]
    end
    
    subgraph "go-ios Commands"
        apps["ios apps --all --list"]
        launch["ios launch {packageName} [-AppleLanguages ...]"]
        kill["ios kill {packageName}"]
        install["ios install --path {path}"]
        uninstall["ios uninstall --bundleid {id}"]
    end
    
    listApps -->|Parse output| apps
    launchApp --> launch
    terminateApp --> kill
    installApp --> install
    uninstallApp --> uninstall
    
    listApps --> assertTunnelRunning
    launchApp --> assertTunnelRunning
    terminateApp --> assertTunnelRunning
    installApp --> assertTunnelRunning
    uninstallApp --> assertTunnelRunning
```

**Sources:** [src/ios.ts:126-183]()

### App List Parsing

The `listApps()` method parses `go-ios` output which returns lines in the format `packageName AppName`. The implementation splits on newlines, then splits each line on space to extract `packageName` and `appName` [src/ios.ts:126-139]().

### Localization Support

The `launchApp` method supports passing an optional `locale`. If provided, it validates the locale and injects `-AppleLanguages` and `-AppleLocale` arguments into the `go-ios launch` command [src/ios.ts:141-153]().

### Error Handling in App Operations

`installApp()` and `uninstallApp()` include special error handling to capture both `stdout` and `stderr` from the execution failure, combining them into a single `ActionableError` message [src/ios.ts:161-171](), [src/ios.ts:173-183]().

---

## UI Automation Operations

All UI automation operations delegate to `WebDriverAgent` after obtaining a validated WDA instance through the `wda()` method.

### Operation Mapping

The following table shows how `IosRobot` methods map to `WebDriverAgent` methods:

| IosRobot Method | WebDriverAgent Method | Purpose |
|----------------|----------------------|---------|
| `tap(x, y)` | `wda.tap(x, y)` | Single tap at coordinates [src/ios.ts:200-203]() |
| `doubleTap(x, y)` | `wda.doubleTap(x, y)` | Double tap at coordinates [src/ios.ts:205-208]() |
| `longPress(x, y, dur)` | `wda.longPress(x, y, dur)` | Long press at coordinates [src/ios.ts:210-213]() |
| `swipe(direction)` | `wda.swipe(direction)` | Swipe in cardinal direction [src/ios.ts:116-119]() |
| `swipeFromCoordinate(...)` | `wda.swipeFromCoordinate(...)` | Swipe from specific point [src/ios.ts:121-124]() |
| `sendKeys(text)` | `wda.sendKeys(text)` | Type text [src/ios.ts:190-193]() |
| `pressButton(button)` | `wda.pressButton(button)` | Press hardware button [src/ios.ts:195-198]() |
| `getScreenshot()` | `wda.getScreenshot()` | Capture PNG screenshot [src/ios.ts:220-223]() |
| `getElementsOnScreen()` | `wda.getElementsOnScreen()` | Get accessibility tree [src/ios.ts:215-218]() |
| `getScreenSize()` | `wda.getScreenSize()` | Get screen dimensions [src/ios.ts:111-114]() |
| `setOrientation(o)` | `wda.setOrientation(o)` | Change device orientation [src/ios.ts:234-237]() |
| `getOrientation()` | `wda.getOrientation()` | Get current orientation [src/ios.ts:239-242]() |
| `openUrl(url)` | `wda.openUrl(url)` | Open URL in Safari [src/ios.ts:185-188]() |

---

## IosManager: Device Discovery

The `IosManager` class provides device enumeration and metadata retrieval for physical iOS devices.

### go-ios Installation Detection

The `isGoIosInstalled()` method verifies `go-ios` availability by executing the `ios version` command and parsing the JSON output [src/ios.ts:236-244]().

### Device Listing

The `listDevices()` method:
1. Verifies `go-ios` is installed [src/ios.ts:253]().
2. Executes `ios list` and parses the JSON `deviceList` [src/ios.ts:257-258]().
3. Iterates through device IDs to fetch names via `getDeviceName()` [src/ios.ts:260-264]().

### Data Structures

#### IosDevice Interface
```typescript
export interface IosDevice {
	deviceId: string;
	deviceName: string;
}
```
**Sources:** [src/ios.ts:29-32]()

#### JSON Output Interfaces
The implementation defines TypeScript interfaces for `go-ios` JSON outputs like `ListCommandOutput` [src/ios.ts:11-13](), `VersionCommandOutput` [src/ios.ts:15-17](), and `InfoCommandOutput` [src/ios.ts:19-27]().

---

## Implementation Summary

The `IosRobot` implementation demonstrates several key design patterns:

1. **Hybrid Tool Strategy**: Device management via `go-ios`, UI automation via `WebDriverAgent`.
2. **Layered Validation**: Progressive validation (`assertTunnelRunning` -> `isWdaForwardRunning` -> `wda.isRunning`) with specific error messages at each layer.
3. **Stateless Operations**: Each method independently validates prerequisites via the `wda()` or `assertTunnelRunning()` helpers.
4. **Actionable Errors**: All error paths provide user guidance and documentation links.

**Sources:** [src/ios.ts:43-243]()

---

# Page: go-ios Integration

# go-ios Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ios.ts](src/ios.ts)

</details>



This document describes the integration of the `go-ios` CLI tool into the mobile-mcp system for managing physical iOS devices. The go-ios tool provides device discovery, app lifecycle management, and device information retrieval capabilities for iOS physical devices.

For information about UI automation on iOS devices using WebDriverAgent, see [WebDriverAgent for Physical Devices](5.3). For details about iOS 17+ tunneling requirements, see [iOS Tunnel Requirements](5.4).

---

## Purpose and Scope

The `go-ios` CLI is a third-party command-line tool that communicates with physical iOS devices over USB. In the mobile-mcp architecture, it serves as the primary mechanism for:

- **Device Discovery**: Enumerating connected physical iOS devices.
- **Device Information**: Retrieving device name, iOS version, and hardware details.
- **App Management**: Listing, installing, launching, and terminating applications.
- **System Operations**: Device-level commands that don't require UI automation.

The go-ios integration is entirely separate from iOS simulator support, which uses `xcrun simctl` instead (see [Simctl Implementation](6.1)).

**Sources**: [src/ios.ts:1-243]()

---

## Path Resolution

### getGoIosPath Function

The system locates the go-ios executable using a two-tier resolution strategy implemented in `getGoIosPath()` [src/ios.ts:34-41]():

Title: go-ios Binary Resolution Logic
```mermaid
flowchart TD
    Start["getGoIosPath() called"]
    CheckEnv{"GO_IOS_PATH<br/>env var set?"}
    UseEnv["Return GO_IOS_PATH"]
    UseFallback["Return 'ios'<br/>(assumes in PATH)"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| UseFallback
```

**Sources**: [src/ios.ts:34-41]()

### Resolution Strategy

| Priority | Source | Description |
|----------|--------|-------------|
| 1 | `GO_IOS_PATH` environment variable | Allows users to specify custom path to go-ios binary [src/ios.ts:35-37]() |
| 2 | `"ios"` command | Fallback to go-ios in PATH, typically via `npm install -g go-ios` [src/ios.ts:39-40]() |

---

## IosManager: Device Discovery

The `IosManager` class [src/ios.ts:245-267]() provides functionality for discovering and querying physical iOS devices without requiring a specific device instance.

Title: IosManager Class Structure
```mermaid
classDiagram
    class IosManager {
        +isGoIosInstalled() Promise~boolean~
        +getDeviceName(deviceId: string) Promise~string~
        +listDevices() Promise~IosDevice[]~
    }
    
    class IosDevice {
        +deviceId: string
        +deviceName: string
    }
    
    IosManager ..> IosDevice : returns
```

**Sources**: [src/ios.ts:29-32](), [src/ios.ts:245-267]()

### isGoIosInstalled Method

This method verifies that go-ios is installed and functional by executing `ios version` [src/ios.ts:247-255]():

Title: go-ios Installation Verification
```mermaid
sequenceDiagram
    participant Manager as IosManager
    participant GoIos as go-ios CLI
    
    Manager->>GoIos: execFileSync("ios", ["version"])
    
    alt Success
        GoIos-->>Manager: JSON: {"version": "v1.x.x"}
        Manager->>Manager: Parse JSON
        Manager->>Manager: Check version starts with "v"<br/>or equals "local-build"
        Manager-->>Caller: true
    else Execution fails
        GoIos-->>Manager: Exception
        Manager-->>Caller: false
    end
```

The method accepts two valid version formats:
- **Released versions**: Start with `"v"` (e.g., `"v1.0.5"`).
- **Local builds**: Exact string `"local-build"`.

**Sources**: [src/ios.ts:247-255]()

### listDevices Method

Discovers all connected physical iOS devices by executing `ios list` [src/ios.ts:263-267]():

1. `ios list` → Returns `{"deviceList": ["udid1", "udid2"]}` [src/ios.ts:11-13]().
2. For each UDID: `ios info --udid <udid>` → Returns `{"DeviceName": "John's iPhone"}` [src/ios.ts:19-27]().
3. Combines into array of `IosDevice` objects [src/ios.ts:29-32]().

**Sources**: [src/ios.ts:11-13](), [src/ios.ts:19-27](), [src/ios.ts:263-267]()

---

## IosRobot: Device Operations

### Command Execution Pattern

The `IosRobot` class [src/ios.ts:43-243]() wraps individual device operations. All go-ios commands follow this pattern via the private `ios()` method [src/ios.ts:95-97]():

Title: go-ios Command Execution Flow
```mermaid
flowchart TD
    Method["IosRobot method called"]
    Build["Build command:<br/>getGoIosPath() + args"]
    AddUdid["Prepend --udid deviceId"]
    Execute["execFileSync()"]
    Parse["Parse output if needed"]
    Return["Return result"]
    
    Method --> Build
    Build --> AddUdid
    AddUdid --> Execute
    Execute --> Parse
    Parse --> Return
```

**Sources**: [src/ios.ts:95-97]()

### App Management Operations

| Method | go-ios Command | Purpose |
|--------|----------------|---------|
| `listApps()` | `ios apps --all --list` | Returns installed apps [src/ios.ts:126-139]() |
| `launchApp(pkg, locale?)` | `ios launch <pkg>` | Starts an application with optional locale [src/ios.ts:141-153]() |
| `terminateApp(pkg)` | `ios kill <pkg>` | Force stops an application [src/ios.ts:155-159]() |
| `installApp(path)` | `ios install --path <path>` | Installs .app or .ipa file [src/ios.ts:161-171]() |
| `uninstallApp(bundleId)` | `ios uninstall --bundleid <bundleId>` | Removes an application [src/ios.ts:173-183]() |

**Sources**: [src/ios.ts:126-183]()

### App Installation Error Handling

The `installApp` and `uninstallApp` methods implement special error handling to capture and surface go-ios error messages via `ActionableError` [src/ios.ts:165-170](), [src/ios.ts:177-182]():

Title: App Management Error Propagation
```mermaid
flowchart TD
    Try["Try: execute go-ios command"]
    Success["Return successfully"]
    Catch["Catch exception"]
    Extract["Extract stdout + stderr"]
    Combine["Combine into output string"]
    Throw["Throw ActionableError<br/>with user-friendly message"]
    
    Try -->|No exception| Success
    Try -->|Exception thrown| Catch
    Catch --> Extract
    Extract --> Combine
    Combine --> Throw
```

**Sources**: [src/ios.ts:161-183]()

---

## Tunnel and WDA Coordination

### Dual Responsibility Model

The `IosRobot` splits responsibilities between go-ios and WebDriverAgent:

Title: iOS Device Responsibility Mapping
```mermaid
graph TB
    IosRobot["IosRobot Instance"]
    
    subgraph "go-ios Domain"
        DeviceInfo["Device Information<br/>getIosVersion()"]
        AppMgmt["App Management<br/>listApps(), launchApp()"]
    end
    
    subgraph "WebDriverAgent Domain"
        UIAuto["UI Automation<br/>tap(), swipe(), getElementsOnScreen()"]
        Screenshot["getScreenshot()"]
    end
    
    IosRobot -->|"ios() method"| DeviceInfo
    IosRobot -->|"ios() method"| AppMgmt
    IosRobot -->|"wda() method"| UIAuto
    IosRobot -->|"wda() method"| Screenshot
```

**Sources**: [src/ios.ts:43-243]()

### Tunnel Assertion Pattern

Before any operation requiring WebDriverAgent or device communication, `IosRobot` checks tunnel status via `assertTunnelRunning()` [src/ios.ts:70-76]():

Title: iOS 17+ Tunnel Verification Sequence
```mermaid
sequenceDiagram
    participant Tool as MCP Tool
    participant Robot as IosRobot
    participant Check as assertTunnelRunning
    participant Tunnel as iOS Tunnel (Port 60105)
    
    Tool->>Robot: wda() or listApps()
    Robot->>Check: assertTunnelRunning()
    Check->>Robot: isTunnelRequired()?
    Robot->>Robot: getIosVersion()
    
    alt iOS 17+
        Check->>Tunnel: Check port 60105
        alt Tunnel not running
            Check-->>Robot: ActionableError
            Robot-->>Tool: Error with wiki link
        else Tunnel running
            Check-->>Robot: Success
            Robot->>Robot: Proceed with operation
        end
    else iOS < 17
        Check-->>Robot: Success (no tunnel needed)
        Robot->>Robot: Proceed with operation
    end
```

**Sources**: [src/ios.ts:62-64](), [src/ios.ts:70-76](), [src/ios.ts:105-109]()

---

## Version Detection and Compatibility

### iOS Version Determination

The system parses the `ProductVersion` from `ios info` to determine if tunneling is required [src/ios.ts:99-109]():

```typescript
public async getIosVersion(): Promise<string> {
    const output = await this.ios("info");
    const json = JSON.parse(output);
    return json.ProductVersion;
}

private async isTunnelRequired(): Promise<boolean> {
    const version = await this.getIosVersion();
    const args = version.split(".");
    return parseInt(args[0], 10) >= 17;
}
```

**Sources**: [src/ios.ts:99-109]()

### Error Scenarios

The integration produces user-friendly errors through `ActionableError` [src/robot.ts:5]():

| Scenario | Error Message | Source |
|----------|---------------|--------|
| Tunnel required but not running | "iOS tunnel is not running..." | [src/ios.ts:73]() |
| Port forwarding to WDA missing | "Port forwarding to WebDriverAgent is not running..." | [src/ios.ts:83]() |
| WDA not responding on port | "WebDriverAgent is not running on device..." | [src/ios.ts:89]() |
| App installation failure | Combined stdout/stderr from go-ios | [src/ios.ts:169]() |

**Sources**: [src/ios.ts:70-93](), [src/ios.ts:161-183]()

---

# Page: WebDriverAgent for Physical Devices

# WebDriverAgent for Physical Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ios.ts](src/ios.ts)
- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



## Purpose and Scope

This document explains how WebDriverAgent (WDA) is integrated with physical iOS devices in the mobile-mcp system. It covers the connection architecture, port forwarding requirements, session management, and the HTTP client implementation used by `IosRobot` to perform UI automation operations on physical iOS devices.

For information about WebDriverAgent on iOS simulators, see [WebDriverAgent on Simulators](6.2). For iOS 17+ specific tunneling requirements, see [iOS Tunnel Requirements](5.4). For the complete `IosRobot` implementation, see [IosRobot Implementation](5.1).

## WebDriverAgent Architecture for Physical Devices

WebDriverAgent is a WebDriver server implementation that runs on iOS devices and exposes UI automation capabilities via HTTP endpoints. For physical iOS devices, the architecture requires three components to work together: the WDA server on the device, port forwarding/tunneling to expose WDA to localhost, and the WDA HTTP client in mobile-mcp.

### iOS Physical Device Automation Flow

```mermaid
graph TB
    subgraph "mobile-mcp Process"
        IosRobot["IosRobot (src/ios.ts)"]
        WDAClient["WebDriverAgent Client (src/webdriver-agent.ts)"]
    end
    
    subgraph "Network Layer"
        Localhost["localhost:8100"]
        PortForward["Port Forwarding (WDA_PORT)"]
        Tunnel["iOS Tunnel (IOS_TUNNEL_PORT)"]
    end
    
    subgraph "Physical iOS Device"
        WDAServer["WebDriverAgent Server (on device)"]
        SpringBoard["SpringBoard (iOS UI)"]
    end
    
    IosRobot -->|"creates & delegates"| WDAClient
    WDAClient -->|"HTTP requests"| Localhost
    Localhost --> PortForward
    PortForward --> Tunnel
    Tunnel --> WDAServer
    WDAServer -->|"controls"| SpringBoard
```

**Sources:** [src/ios.ts:8-9](), [src/ios.ts:43-92](), [src/webdriver-agent.ts:25-28]()

## Connection Requirements and Validation

The `IosRobot` class performs a multi-stage validation process before delegating operations to the WebDriverAgent client. This ensures all required components are properly configured and running.

### Port Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `WDA_PORT` | 8100 | Expected port where WebDriverAgent HTTP server is accessible on localhost |
| `IOS_TUNNEL_PORT` | 60105 | Port used by iOS tunnel for iOS 17+ devices (required for automation) |

**Sources:** [src/ios.ts:8-9]()

### Connection Validation Flow

The `IosRobot.wda()` method implements a comprehensive validation sequence before returning a configured `WebDriverAgent` client:

```mermaid
sequenceDiagram
    participant Tool as "Mobile Tool"
    participant IosRobot as "IosRobot"
    participant Check as "Validation Methods"
    participant WDAClient as "WebDriverAgent"
    participant HTTP as "HTTP Endpoint"
    
    Tool->>IosRobot: tap(x, y)
    IosRobot->>Check: getIosVersion()
    Check-->>IosRobot: "17.0"
    
    IosRobot->>Check: isTunnelRequired()
    Check-->>IosRobot: true (iOS >= 17)
    
    IosRobot->>Check: isTunnelRunning()
    Check->>HTTP: connect to localhost:60105
    HTTP-->>Check: connection successful
    Check-->>IosRobot: true
    
    IosRobot->>Check: isWdaForwardRunning()
    Check->>HTTP: connect to localhost:8100
    HTTP-->>Check: connection successful
    Check-->>IosRobot: true
    
    IosRobot->>WDAClient: new WebDriverAgent("localhost", 8100)
    IosRobot->>WDAClient: isRunning()
    WDAClient->>HTTP: GET /status
    HTTP-->>WDAClient: {"value": {"ready": true}}
    WDAClient-->>IosRobot: true
    
    IosRobot-->>Tool: WebDriverAgent instance
```

**Sources:** [src/ios.ts:48-93]()

### Validation Methods

The `IosRobot` class implements several private methods to verify connection status:

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `isListeningOnPort(port)` | Tests if a service is listening on a specific port | Uses `node:net` `Socket` [src/ios.ts:48-60]() |
| `isTunnelRunning()` | Checks if iOS tunnel is running on `IOS_TUNNEL_PORT` | Calls `isListeningOnPort(60105)` [src/ios.ts:62-64]() |
| `isWdaForwardRunning()` | Checks if WDA port forwarding is active on `WDA_PORT` | Calls `isListeningOnPort(8100)` [src/ios.ts:66-68]() |
| `isTunnelRequired()` | Determines if tunnel is needed based on iOS version | Returns true if iOS version >= 17 [src/ios.ts:105-109]() |
| `assertTunnelRunning()` | Throws `ActionableError` if tunnel is missing | [src/ios.ts:70-76]() |

## WebDriverAgent Client Implementation

The `WebDriverAgent` class in [src/webdriver-agent.ts]() provides a TypeScript HTTP client for the WebDriver protocol. It is instantiated by `IosRobot` with localhost connection details.

### Client Instantiation

The client is initialized with a host and port, which for physical devices are typically `localhost` and `8100`.

**Sources:** [src/webdriver-agent.ts:27-28](), [src/ios.ts:86]()

### Status Check

The `isRunning()` method verifies that WebDriverAgent is operational on the device by hitting the `/status` endpoint and checking `json.value.ready`.

**Sources:** [src/webdriver-agent.ts:30-40]()

### Error Handling in IosRobot.wda()

The `wda()` method throws `ActionableError` with specific guidance for each failure scenario:

| Failure Condition | Error Message |
|-------------------|---------------|
| Tunnel required but not running | "iOS tunnel is not running..." [src/ios.ts:73]() |
| Port forwarding not running | "Port forwarding to WebDriverAgent is not running (tunnel okay)..." [src/ios.ts:83]() |
| WDA not running on device | "WebDriverAgent is not running on device (tunnel okay, port forwarding okay)..." [src/ios.ts:89]() |

## Session Management

WebDriverAgent follows the W3C WebDriver specification for session management. Each automation operation requires a session, which the client creates and deletes automatically using the `withinSession` pattern.

### Session Lifecycle

```mermaid
sequenceDiagram
    participant WDAClient as "WebDriverAgent"
    participant WDAServer as "WDA Server (on device)"
    
    WDAClient->>WDAServer: POST /session (capabilities: platformName: iOS)
    WDAServer-->>WDAClient: {"value": {"sessionId": "abc-123"}}
    
    Note over WDAClient,WDAServer: Execute UI automation (e.g., /actions)
    
    WDAClient->>WDAServer: DELETE /session/abc-123
    WDAServer-->>WDAClient: 200 OK
```

**Sources:** [src/webdriver-agent.ts:42-77]()

### withinSession(fn) Pattern

The `withinSession` helper method ensures sessions are always cleaned up, even if operations fail. It wraps the execution logic:
1. Calls `createSession()` [src/webdriver-agent.ts:42-63]()
2. Executes the provided function with the session URL [src/webdriver-agent.ts:74]()
3. Calls `deleteSession()` [src/webdriver-agent.ts:65-69]()

**Sources:** [src/webdriver-agent.ts:71-77]()

## UI Automation Operations

All UI automation operations in `IosRobot` delegate to the `WebDriverAgent` client.

### Touch Interactions via W3C Actions API

WebDriverAgent implements touch gestures using the W3C WebDriver Actions API. These are executed via the `POST /actions` endpoint.

#### Tap Gesture Implementation

```mermaid
graph LR
    subgraph "WebDriverAgent.tap(x, y)"
        Move["type: pointerMove<br/>duration: 0<br/>x, y"]
        Down["type: pointerDown<br/>button: 0"]
        Pause["type: pause<br/>duration: 100"]
        Up["type: pointerUp<br/>button: 0"]
    end
    
    Move --> Down --> Pause --> Up
```

**Sources:** [src/webdriver-agent.ts:149-174]()

### Element Detection and Filtering

The `getElementsOnScreen()` method retrieves the accessibility hierarchy via `getPageSource()` and filters it to return actionable UI elements.

**Sources:** [src/webdriver-agent.ts:236-284]()

| Accepted Element Types | Implementation Detail |
|------------------------|-----------------------|
| `TextField`, `Button`, `Switch`, `Icon`, `SearchField`, `StaticText`, `Image` | Defined in `acceptedTypes` array [src/webdriver-agent.ts:243-245]() |
| Visibility Check | Must have `isVisible === "1"` and coordinates `>= 0` [src/webdriver-agent.ts:246]() |

### Screenshot Capture

Screenshot retrieval uses a dedicated endpoint that returns base64-encoded PNG data. `IosRobot` converts this to a `Buffer`.

**Sources:** [src/ios.ts:220-222](), [src/webdriver-agent.ts:295-300]()

## Integration with go-ios

While WebDriverAgent handles UI automation, `IosRobot` uses `go-ios` (aliased as `ios` in the code) for device management operations.

### go-ios Operations

| Operation | Method | go-ios Command |
|-----------|--------|----------------|
| List Apps | `listApps()` | `ios apps --all --list` [src/ios.ts:129]() |
| Launch App | `launchApp()` | `ios launch <packageName>` [src/ios.ts:144-152]() |
| Install App | `installApp()` | `ios install --path <path>` [src/ios.ts:164]() |
| Terminate App | `terminateApp()` | `ios kill <packageName>` [src/ios.ts:158]() |

**Sources:** [src/ios.ts:126-183]()

## Troubleshooting Connection Failures

The `IosRobot` class performs sequential checks to isolate connection issues.

```mermaid
graph TD
    [Start WDA Validation] --> Check1{"isTunnelRequired()?"}
    Check1 -- Yes --> Check2{"isTunnelRunning()?"}
    Check2 -- No --> Err1["ActionableError: Tunnel not running"]
    Check2 -- Yes --> Check3{"isWdaForwardRunning()?"}
    Check1 -- No --> Check3
    Check3 -- No --> Err2["ActionableError: Port forwarding not running"]
    Check3 -- Yes --> Check4{"wda.isRunning()?"}
    Check4 -- No --> Err3["ActionableError: WDA not running on device"]
    Check4 -- Yes --> Success["WDA Ready"]
```

**Sources:** [src/ios.ts:69-93]()

---

# Page: iOS Tunnel Requirements

# iOS Tunnel Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ios.ts](src/ios.ts)

</details>



This document covers the iOS 17+ tunneling requirements implemented in the mobile-mcp system for physical iOS device communication. Starting with iOS 17, Apple introduced additional security requirements that mandate establishing a tunnel connection on port 60105 before automation tools can interact with physical devices. The `IosRobot` class automatically detects when tunneling is required based on iOS version and validates tunnel availability before performing device operations.

For general iOS device implementation details, see page 5.1. For WebDriverAgent integration specifics, see page 5.3.

## Tunnel Requirement Detection

The `IosRobot` class determines tunnel requirements based on iOS version detection using the `go-ios` command-line tool. The detection logic is implemented in the `isTunnelRequired()` method, which retrieves the device's iOS version and checks if the major version is 17 or greater.

```mermaid
flowchart TD
    Operation["IosRobot Operation"] --> Assert["assertTunnelRunning()"]
    Assert --> Required["isTunnelRequired()"]
    Required --> GetVersion["getIosVersion()"]
    GetVersion --> IosCLI["execFileSync(getGoIosPath(), ['--udid', deviceId, 'info'])"]
    IosCLI --> Parse["JSON.parse(output).ProductVersion"]
    Parse --> Split["version.split('.')"]
    Split --> Check{"parseInt(args[0], 10) >= 17?"}
    Check -->|"false"| Skip["Skip Tunnel Check"]
    Check -->|"true"| CheckPort["isTunnelRunning()"]
    CheckPort --> Socket["isListeningOnPort(IOS_TUNNEL_PORT)"]
    Socket --> Connect["Socket.connect(60105, 'localhost')"]
    Connect -->|"success"| Continue["Proceed with Operation"]
    Connect -->|"error"| Throw["throw ActionableError"]
    Skip --> Continue
```

**iOS Version Detection and Tunnel Requirement Logic**

The version detection retrieves the iOS `ProductVersion` field from the `go-ios info` command output. The system then parses the major version number and determines if iOS 17+ tunneling is required.

| Method | Implementation Detail | Return Value |
|--------|----------------------|--------------|
| `getIosVersion()` | Calls `ios info`, parses JSON response | iOS version string (e.g., "17.2.1") |
| `isTunnelRequired()` | Splits version string, parses first segment as integer | `true` if major version >= 17, `false` otherwise |
| `isTunnelRunning()` | Calls `isListeningOnPort(IOS_TUNNEL_PORT)` | `true` if port 60105 is listening |
| `assertTunnelRunning()` | Checks both requirement and running status | Throws `ActionableError` if tunnel required but not running |

Sources: [src/ios.ts:99-103](), [src/ios.ts:105-109](), [src/ios.ts:62-64](), [src/ios.ts:70-76]()

## Port Configuration and Validation

The tunnel system uses two dedicated ports for iOS device communication: port 60105 for the tunnel itself, and port 8100 for WebDriverAgent port forwarding.

```mermaid
graph TB
    subgraph Constants["Port Constants (src/ios.ts:8-9)"]
        TunnelPort["IOS_TUNNEL_PORT = 60105"]
        WDAPort["WDA_PORT = 8100"]
    end
    
    subgraph Validation["Validation Methods (src/ios.ts)"]
        PortCheck["isListeningOnPort(port: number)"]
        TunnelCheck["isTunnelRunning()"]
        WDACheck["isWdaForwardRunning()"]
    end
    
    subgraph SocketTest["Socket Connection Test (node:net)"]
        Socket["new Socket()"]
        Connect["client.connect(port, 'localhost')"]
        Success["client.connect callback → resolve(true)"]
        Error["client.on('error') → resolve(false)"]
    end
    
    TunnelPort --> TunnelCheck
    WDAPort --> WDACheck
    TunnelCheck --> PortCheck
    WDACheck --> PortCheck
    PortCheck --> Socket
    Socket --> Connect
    Connect --> Success
    Connect --> Error
```

**Port Configuration and Socket Testing**

| Constant | Value | Purpose | Validation Method |
|----------|-------|---------|-------------------|
| `IOS_TUNNEL_PORT` | 60105 | iOS 17+ device tunnel | `isTunnelRunning()` → `isListeningOnPort(60105)` |
| `WDA_PORT` | 8100 | WebDriverAgent HTTP endpoint | `isWdaForwardRunning()` → `isListeningOnPort(8100)` |

The `isListeningOnPort(port: number)` method implements socket-based port detection:
1. Creates a `Socket` instance from `node:net` [src/ios.ts:50]()
2. Attempts to connect to `localhost` on the specified port [src/ios.ts:51]()
3. Returns `Promise<boolean>` - resolves to `true` on successful connection, `false` on error [src/ios.ts:53-58]()
4. Destroys the socket immediately after connection test [src/ios.ts:52]()

Sources: [src/ios.ts:8-9](), [src/ios.ts:48-60](), [src/ios.ts:62-68]()

## Tunnel Validation Sequence

The `IosRobot` class performs tunnel validation before any operation that requires device communication. The validation is centralized in the `assertTunnelRunning()` method and is called by both direct device operations (app management) and indirect operations (via `wda()` method).

```mermaid
sequenceDiagram
    participant Client as "MCP Tool Call"
    participant Robot as "IosRobot"
    participant Assert as "assertTunnelRunning()"
    participant Check as "isTunnelRequired()"
    participant Socket as "isListeningOnPort(60105)"
    
    Client->>Robot: "listApps() / wda() / etc"
    Robot->>Assert: "await assertTunnelRunning()"
    Assert->>Check: "await isTunnelRequired()"
    Check->>Robot: "getIosVersion()"
    Robot-->>Check: "ProductVersion string"
    Check-->>Assert: "boolean (iOS >= 17?)"
    
    alt "isTunnelRequired() returns true"
        Assert->>Socket: "await isTunnelRunning()"
        Socket->>Socket: "Socket.connect(60105)"
        Socket-->>Assert: "boolean (port listening?)"
        
        alt "Port Not Listening"
            Assert-->>Robot: "throw new ActionableError('iOS tunnel is not running...')"
            Robot-->>Client: "Error Response"
        else "Port Listening"
            Assert-->>Robot: "Continue"
            Robot->>Robot: "Proceed with operation"
            Robot-->>Client: "Success Response"
        end
    else "isTunnelRequired() returns false"
        Assert-->>Robot: "Continue (no tunnel needed)"
        Robot->>Robot: "Proceed with operation"
        Robot-->>Client: "Success Response"
    end
```

**Methods Calling assertTunnelRunning()**

| Calling Method | Purpose | Line Reference |
|----------------|---------|----------------|
| `wda()` | Initializes WebDriverAgent client | [src/ios.ts:80]() |
| `listApps()` | Retrieves installed applications | [src/ios.ts:127]() |
| `launchApp()` | Starts an application | [src/ios.ts:143]() |
| `terminateApp()` | Stops an application | [src/ios.ts:157]() |
| `installApp()` | Installs an IPA file | [src/ios.ts:162]() |
| `uninstallApp()` | Removes an application | [src/ios.ts:174]() |

Sources: [src/ios.ts:70-76](), [src/ios.ts:78-93](), [src/ios.ts:126-174]()

## Error Handling and User Guidance

The system provides three-tiered error diagnostics using the `ActionableError` class to distinguish between tunnel issues, port forwarding problems, and WebDriverAgent service failures. Each error message includes a reference to the wiki documentation for setup instructions.

```mermaid
flowchart TD
    Start["iOS Device Operation"] --> WDAMethod["wda() method (src/ios.ts:78)"]
    WDAMethod --> Assert["assertTunnelRunning() (src/ios.ts:80)"]
    
    Assert --> TunnelReq{"isTunnelRequired()?"}
    TunnelReq -->|"false"| SkipTunnel["Skip tunnel check"]
    TunnelReq -->|"true"| TunnelRun["isTunnelRunning()"]
    
    TunnelRun -->|"false"| Error1["throw ActionableError<br/>'iOS tunnel is not running...'<br/>(src/ios.ts:73)"]
    TunnelRun -->|"true"| SkipTunnel
    
    SkipTunnel --> WDAPort["isWdaForwardRunning()"]
    WDAPort -->|"false"| Error2["throw ActionableError<br/>'Port forwarding to WebDriverAgent not running...'<br/>(src/ios.ts:83)"]
    WDAPort -->|"true"| WDAInit["new WebDriverAgent('localhost', 8100)"]
    
    WDAInit --> WDACheck["wda.isRunning()"]
    WDACheck -->|"false"| Error3["throw ActionableError<br/>'WebDriverAgent is not running on device...'<br/>(src/ios.ts:89)"]
    WDACheck -->|"true"| Success["return WebDriverAgent instance"]
```

**Three-Tiered Error Diagnostic System**

| Error Level | Check Method | Condition | Error Message | Code Reference |
|-------------|--------------|-----------|---------------|----------------|
| Level 1: Tunnel | `isTunnelRunning()` | iOS 17+ but port 60105 not listening | "iOS tunnel is not running, please see https://github.com/mobile-next/mobile-mcp/wiki/" | [src/ios.ts:72-74]() |
| Level 2: Port Forward | `isWdaForwardRunning()` | Tunnel OK but port 8100 not listening | "Port forwarding to WebDriverAgent is not running (tunnel okay), please see https://github.com/mobile-next/mobile-mcp/wiki/" | [src/ios.ts:82-84]() |
| Level 3: WDA Service | `wda.isRunning()` | Ports OK but WDA HTTP service not responding | "WebDriverAgent is not running on device (tunnel okay, port forwarding okay), please see https://github.com/mobile-next/mobile-mcp/wiki/" | [src/ios.ts:88-90]() |

Each error message explicitly indicates which components are functioning correctly, allowing users to identify the specific setup step that failed. The `ActionableError` exception type signals to the MCP server's error handling system that this is a user-resolvable issue rather than a programming error.

Sources: [src/ios.ts:70-93]()

## Integration with Device Operations

The tunnel validation is integrated into all major iOS device operations that require device communication.

```mermaid
graph TB
    subgraph "Operations Requiring Tunnel Validation"
        WDAOps["WebDriverAgent Operations<br/>wda() (src/ios.ts:78)"]
        AppOps["App Management<br/>listApps(), launchApp(), terminateApp()"]
        InstallOps["Package Ops<br/>installApp(), uninstallApp()"]
    end
    
    subgraph "Operations Using WDA (Indirect Validation)"
        ScreenOps["Screen Operations<br/>getScreenSize(), getScreenshot()"]
        InputOps["Input Operations<br/>tap(), longPress(), sendKeys()"]
        UIOps["UI Operations<br/>getElementsOnScreen(), swipe()"]
        OrientationOps["Orientation Operations<br/>setOrientation(), getOrientation()"]
    end
    
    WDAOps --> ValidationFlow["assertTunnelRunning() (src/ios.ts:80)"]
    AppOps --> ValidationFlow["assertTunnelRunning() (src/ios.ts:127, 143, 157)"]
    InstallOps --> ValidationFlow["assertTunnelRunning() (src/ios.ts:162, 174)"]
    
    ScreenOps --> WDAOps
    InputOps --> WDAOps
    UIOps --> WDAOps
    OrientationOps --> WDAOps
```

**Operation Integration Patterns**

The tunnel validation is implemented at two levels:

1. **Direct Validation**: Operations that directly call `assertTunnelRunning()` like `listApps` [src/ios.ts:127](), `launchApp` [src/ios.ts:143](), and `installApp` [src/ios.ts:162]().
2. **Indirect Validation**: Operations that use WebDriverAgent via the `wda()` method, which internally calls `assertTunnelRunning()` [src/ios.ts:80]().

All operations that interact with the physical iOS device ultimately go through the tunnel validation process, ensuring consistent security compliance for iOS 17+ devices.

Sources: [src/ios.ts:78-93](), [src/ios.ts:111-124](), [src/ios.ts:126-139](), [src/ios.ts:141-153](), [src/ios.ts:161-183](), [src/ios.ts:185-242]()

---

# Page: iOS Device Testing

# iOS Device Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/ios.ts](test/ios.ts)

</details>



This page documents the test suite for physical iOS device functionality in [test/ios.ts](). The test suite validates `IosManager` and `IosRobot` implementations for device discovery, screenshot capture, and dimension validation.

Related pages: iOS simulator testing (page 6.3), `IosRobot` implementation (page 5.1), WebDriverAgent integration (page 5.3).

## Test Suite Overview

The test suite in [test/ios.ts]() validates core `IosRobot` operations against physical iOS devices. Tests execute conditionally based on device availability, using Mocha's `this.skip()` when no devices are connected.

**Test Coverage:**
- Device enumeration via `IosManager.listDevices()` [test/ios.ts:9]()
- Screenshot capture via `IosRobot.getScreenshot()` [test/ios.ts:15]()
- Screen dimension validation with scale factor handling [test/ios.ts:25-26]()
- PNG format verification using the `PNG` utility [test/ios.ts:20-21]()

Sources: [test/ios.ts:1-29]()

## Test File Structure

**Test File Class Dependencies**

```mermaid
graph TB
    TestFile["test/ios.ts<br/>describe('ios')"]
    
    TestFile --> IosManager["IosManager<br/>from src/ios.ts"]
    TestFile --> IosRobot["IosRobot<br/>from src/ios.ts"]
    TestFile --> PNG["PNG<br/>from src/png.ts"]
    
    IosManager --> listDevices["listDevices()<br/>returns IosDevice[]"]
    IosRobot --> getScreenshot["getScreenshot()<br/>returns Buffer"]
    IosRobot --> getScreenSize["getScreenSize()<br/>returns ScreenSize"]
    
    PNG --> getDimensions["getDimensions()<br/>returns width/height"]
```

The test file imports three key classes to perform its validations:
- `IosManager`: Used to detect connected physical hardware [test/ios.ts:3]().
- `IosRobot`: The primary implementation of the `Robot` interface for iOS [test/ios.ts:3]().
- `PNG`: A utility to parse raw screenshot buffers and extract metadata [test/ios.ts:4]().

Sources: [test/ios.ts:1-5]()

## Test Setup Pattern

**Setup Code Flow**

```mermaid
sequenceDiagram
    participant Test as "describe('ios')"
    participant Manager as "IosManager"
    participant GoIOS as "go-ios CLI"
    
    Test->>Manager: "new IosManager()"
    Test->>Manager: "listDevices()"
    Manager->>GoIOS: "execFileSync('ios', ['list'])"
    GoIOS-->>Manager: "JSON output"
    Manager-->>Test: "IosDevice[]"
    
    Note over Test: "hasOneDevice = devices.length === 1"
    
    Test->>Test: "new IosRobot(devices[0].deviceId)"
```

The test suite initialization at [test/ios.ts:8-11]():

| Line | Code | Purpose |
|------|------|---------|
| 8 | `const manager = new IosManager()` | Create device manager instance |
| 9 | `const devices = await manager.listDevices()` | Query connected iOS devices via `go-ios` |
| 10 | `const hasOneDevice = devices.length === 1` | Check for single device availability |
| 11 | `const robot = new IosRobot(devices?.[0]?.deviceId \|\| "")` | Create robot with first device's UDID |

The `listDevices()` call relies on the underlying `IosManager` to communicate with the `go-ios` binary to enumerate USB-connected iOS devices. Tests proceed with execution only if exactly one device is detected to avoid ambiguity during automated validation.

Sources: [test/ios.ts:8-11]()

## Screenshot Test Case

The test at [test/ios.ts:13-27]() validates the `IosRobot.getScreenshot()` implementation and its integration with `WebDriverAgent`.

**Screenshot Validation Flow**

```mermaid
flowchart TD
    Start["it('should be able to get screenshot')"] --> Skip{"hasOneDevice?"}
    Skip -->|false| SkipTest["this.skip()"]
    Skip -->|true| GetShot["robot.getScreenshot()"]
    
    GetShot --> SizeAssert["assert.ok(screenshot.length > 128KB)"]
    SizeAssert --> ParsePNG["new PNG(screenshot)"]
    ParsePNG --> GetPngDim["image.getDimensions()"]
    GetPngDim --> GetScreen["robot.getScreenSize()"]
    GetScreen --> CalcWidth["Math.ceil(pngSize.width / screenSize.scale)"]
    CalcWidth --> AssertWidth["assert.equal(calculated, screenSize.width)"]
    AssertWidth --> CalcHeight["Math.ceil(pngSize.height / screenSize.scale)"]
    CalcHeight --> AssertHeight["assert.equal(calculated, screenSize.height)"]
    
    AssertHeight --> Pass["Test Pass"]
    SkipTest --> End["Test Skipped"]
    Pass --> End
```

### Validation Steps

**1. Buffer Size Validation** [test/ios.ts:17]()
```typescript
assert.ok(screenshot.length > 128 * 1024);
```
Ensures the screenshot buffer contains substantial data (at least 128 KB). This check confirms that a valid image payload was received from the device, as even a black screen (device off) typically consumes significant space in PNG format.

**2. PNG Format Verification** [test/ios.ts:20-21]()
```typescript
const image = new PNG(screenshot);
const pngSize = image.getDimensions();
```
Validates that the buffer is a valid PNG image and extracts its raw pixel dimensions.

**3. Scale Factor Reconciliation** [test/ios.ts:22-26]()

WebDriverAgent (WDA) returns screen dimensions in **points**, while the PNG screenshot contains **pixels**. The test validates that the scale factor is correctly applied:

| Dimension Source | Unit | Code |
|-----------------|------|------|
| PNG dimensions | pixels | `image.getDimensions()` [test/ios.ts:21]() |
| Screen dimensions | points | `robot.getScreenSize()` [test/ios.ts:22]() |
| Scale factor | multiplier | `screenSize.scale` |

Validation formula at [test/ios.ts:25-26]():
```typescript
assert.equal(Math.ceil(pngSize.width / screenSize.scale), screenSize.width);
assert.equal(Math.ceil(pngSize.height / screenSize.scale), screenSize.height);
```

This ensures that the `IosRobot` correctly interprets the relationship between physical pixels and logical points (e.g., a @3x Retina display).

Sources: [test/ios.ts:13-27]()

## Conditional Test Execution

The test suite implements conditional execution based on device availability at [test/ios.ts:14]():

```typescript
it("should be able to get screenshot", async function() {
    hasOneDevice || this.skip();
    // test body...
});
```

**Execution Logic:**
- If `hasOneDevice === false`: Mocha's `this.skip()` is called, marking the test as "skipped" in the report rather than "failed".
- If `hasOneDevice === true`: The test proceeds to execute logic against the physical device.

This pattern allows the same test file to be used in both local development environments (with devices) and CI/CD pipelines (without devices) without causing build failures.

Sources: [test/ios.ts:13-14]()

## PNG Utility Integration

**PNG Class Usage Pattern**

```mermaid
graph LR
    Buffer["Buffer<br/>(screenshot bytes)"] --> PNG["new PNG(buffer)"]
    PNG --> getDimensions["getDimensions()"]
    getDimensions --> Dimensions["{width: number,<br/>height: number}"]
    
    Dimensions --> Validation["Scale Factor<br/>Validation Logic"]
```

The test utilizes the internal `PNG` utility to parse screenshot buffers:

1. **Parse buffer** [test/ios.ts:20](): The `new PNG(screenshot)` constructor reads the PNG header and IHDR chunk.
2. **Extract dimensions** [test/ios.ts:21](): `image.getDimensions()` provides the pixel-based width and height.
3. **Reconciliation** [test/ios.ts:22-26](): These pixel values are compared against the logical points reported by the `IosRobot` to ensure consistency in the coordinate system.

Sources: [test/ios.ts:19-27]()

---

# Page: iOS Simulator Support

# iOS Simulator Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/iphone-simulator.ts](src/iphone-simulator.ts)

</details>



## Overview

iOS simulator support is implemented through the `SimctlManager` and `Simctl` classes located in [src/iphone-simulator.ts](). This system provides automation capabilities for iOS simulators running on macOS via `xcrun simctl` command-line integration and WebDriverAgent for UI automation.

Key differences from physical iOS device support (page 5):
- No USB connection or device provisioning required [src/iphone-simulator.ts:30-31]()
- Uses `xcrun simctl` instead of `go-ios` [src/iphone-simulator.ts:86-91]()
- WebDriverAgent auto-launches on `localhost:8100` without tunneling [src/iphone-simulator.ts:30-30](), [src/iphone-simulator.ts:72-72]()
- Simulators must be in "Booted" state for automation [src/iphone-simulator.ts:312-315]()

For details on the specific command-line integration, see [Simctl Implementation](#6.1).
For details on the UI automation layer, see [WebDriverAgent on Simulators](#6.2).
For details on testing this implementation, see [Simulator Testing](#6.3).

**Sources**: [src/iphone-simulator.ts:1-321]()

## Component Architecture

The iOS simulator system consists of two primary classes:

| Class | Purpose | Location |
|-------|---------|----------|
| `SimctlManager` | Discovers and enumerates simulators | [src/iphone-simulator.ts:285-320]() |
| `Simctl` | Implements `Robot` interface for simulator automation | [src/iphone-simulator.ts:33-283]() |

### iOS Simulator Component Architecture

```mermaid
graph TB
    MCPServer["MCP Server<br/>getRobotFromDevice()"] --> SimctlManager["SimctlManager"]
    SimctlManager -->|"listBootedSimulators()"| XcrunList["xcrun simctl list"]
    SimctlManager -->|"getSimulator(uuid)"| Simctl["Simctl Robot"]
    
    Simctl -->|"simctl() method"| XcrunExec["execFileSync('xcrun')"]
    Simctl -->|"wda() method"| WDA["WebDriverAgent<br/>localhost:8100"]
    
    XcrunExec -->|"launch/terminate/install"| SimulatorProcess["iOS Simulator Process"]
    XcrunExec -->|"listapps"| PlutilConvert["plutil -convert json"]
    WDA -->|"HTTP requests"| WDARunner["com.facebook.WebDriverAgentRunner.xctrunner"]
    
    WDARunner --> SimulatorUI["Simulator UI Layer"]
    SimulatorProcess --> SimulatorUI
```

**Sources**: [src/iphone-simulator.ts:33-320](), [src/server.ts:94-109]()

### Class Structure and Robot Interface Implementation

```mermaid
classDiagram
    Robot <|-- Simctl
    SimctlManager --> Simctl : "getSimulator(uuid)"
    Simctl --> WebDriverAgent : "wda() method"
    Simctl --> Simulator : "represents"
    
    class Robot {
        <<interface>>
        +getScreenshot() Promise~Buffer~
        +tap(x, y) Promise~void~
        +swipe(direction) Promise~void~
        +sendKeys(keys) Promise~void~
        +launchApp(packageName) Promise~void~
        +terminateApp(packageName) Promise~void~
        +listApps() Promise~InstalledApp[]~
        +getElementsOnScreen() Promise~ScreenElement[]~
        +pressButton(button) Promise~void~
        +getScreenSize() Promise~ScreenSize~
    }
    
    class SimctlManager {
        +listSimulators() Simulator[]
        +listBootedSimulators() Simulator[]
        +getSimulator(uuid) Simctl
    }
    
    class Simctl {
        -simulatorUuid: string
        -simctl(...args: string[]) Buffer
        -wda() Promise~WebDriverAgent~
        -startWda() Promise~void~
        -isWdaInstalled() Promise~boolean~
        +All Robot interface methods
    }
    
    class Simulator {
        +name: string
        +uuid: string
        +state: string
    }
    
    class WebDriverAgent {
        -host: string
        -port: number
        +isRunning() Promise~boolean~
        +getScreenshot() Promise~Buffer~
        +tap(x, y) Promise~void~
    }
```

**Sources**: [src/robot.ts:1-50](), [src/iphone-simulator.ts:11-15](), [src/iphone-simulator.ts:33-283](), [src/iphone-simulator.ts:285-320]()

## SimctlManager - Device Discovery

`SimctlManager` provides simulator enumeration and `Simctl` robot instantiation. It serves as the entry point for all iOS simulator operations in the device resolution flow.

### API Methods

| Method | Implementation | Return Type |
|--------|----------------|-------------|
| `listSimulators()` | Executes `xcrun simctl list devices -j` and parses JSON | `Simulator[]` |
| `listBootedSimulators()` | Filters `listSimulators()` where `state === "Booted"` | `Simulator[]` |
| `getSimulator(uuid)` | Instantiates `new Simctl(uuid)` | `Simctl` |

### Device Enumeration Flow

```mermaid
sequenceDiagram
    participant Server as "MCP Server"
    participant Manager as "SimctlManager"
    participant Xcrun as "xcrun simctl"
    participant Parser as "JSON.parse()"
    
    Server->>Manager: "listBootedSimulators()"
    Manager->>Manager: "Check process.platform === 'darwin'"
    Manager->>Xcrun: "execFileSync('xcrun', ['simctl', 'list', 'devices', '-j'])"
    Xcrun-->>Manager: "JSON string"
    Manager->>Parser: "Parse ListDevicesResponse"
    Parser-->>Manager: "{ devices: { ... } }"
    Manager->>Manager: "Flatten devices, filter state === 'Booted'"
    Manager-->>Server: "Simulator[] with {name, uuid, state}"
```

### Platform Restriction

Simulator discovery only executes on macOS:

```typescript
if (process.platform !== "darwin") {
    return [];  // Prevents xcrun execution on non-macOS
}
```

This check occurs at [src/iphone-simulator.ts:289-292]() before any `xcrun` commands execute. For details on how these commands are constructed, see [Simctl Implementation](#6.1).

**Sources**: [src/iphone-simulator.ts:285-320](), [src/iphone-simulator.ts:287-310](), [src/iphone-simulator.ts:312-315](), [src/iphone-simulator.ts:317-319]()

## Simctl Robot Implementation

The `Simctl` class implements the `Robot` interface, providing iOS simulator automation through a dual-command strategy: direct `xcrun simctl` for app lifecycle operations and WebDriverAgent for UI automation.

### Constructor and Core Method

```typescript
constructor(private readonly simulatorUuid: string)
```

The robot stores the simulator UUID and uses it for all `xcrun simctl` command targeting [src/iphone-simulator.ts:35-35]().

**Private helper method:**
```typescript
private simctl(...args: string[]): Buffer {
    return execFileSync("xcrun", ["simctl", ...args], {
        timeout: TIMEOUT,
        maxBuffer: MAX_BUFFER_SIZE,
    });
}
```

This wrapper is used for all direct simulator commands at [src/iphone-simulator.ts:86-91]().

### Command Routing Pattern

```mermaid
flowchart TD
    ToolCall["Robot method called"] --> DecideRoute{"Operation type?"}
    DecideRoute -->|"App lifecycle"| DirectSimctl["simctl() wrapper"]
    DecideRoute -->|"UI automation"| WDACheck["wda() method"]
    
    DirectSimctl --> Exec["execFileSync('xcrun', ['simctl', ...])"]
    Exec --> Result["Return Buffer/void"]
    
    WDACheck --> IsRunning{"WDA running?"}
    IsRunning -->|"No"| StartWDA["startWda()"]
    IsRunning -->|"Yes"| WDAInstance["Return WebDriverAgent instance"]
    StartWDA --> LaunchWDA["simctl launch com.facebook.WebDriverAgentRunner.xctrunner"]
    LaunchWDA --> PollWDA["Poll isRunning() with 100ms intervals"]
    PollWDA -->|"Success"| WDAInstance
    PollWDA -->|"10s timeout"| ThrowError["throw ActionableError"]
    WDAInstance --> WDACall["WebDriverAgent API call"]
    WDACall --> Result
```

**Sources**: [src/iphone-simulator.ts:86-91](), [src/iphone-simulator.ts:71-84](), [src/iphone-simulator.ts:42-69]()

### Operation Dispatch Table

The `Simctl` class routes operations between `xcrun simctl` and WebDriverAgent based on capability requirements:

| Operation | Method | Implementation | File Location |
|-----------|--------|----------------|---------------|
| **Screenshot** | `getScreenshot()` | `wda.getScreenshot()` | [src/iphone-simulator.ts:93-97]() |
| **Open URL** | `openUrl(url)` | `wda.openUrl(url)` | [src/iphone-simulator.ts:99-103]() |
| **Launch App** | `launchApp(packageName)` | `simctl("launch", uuid, packageName)` | [src/iphone-simulator.ts:105-116]() |
| **Terminate App** | `terminateApp(packageName)` | `simctl("terminate", uuid, packageName)` | [src/iphone-simulator.ts:118-121]() |
| **Install App** | `installApp(path)` | `simctl("install", uuid, path)` with zip extraction | [src/iphone-simulator.ts:152-203]() |
| **Uninstall App** | `uninstallApp(bundleId)` | `simctl("uninstall", uuid, bundleId)` | [src/iphone-simulator.ts:205-214]() |
| **List Apps** | `listApps()` | `simctl("listapps", uuid)` + `plutil` parser | [src/iphone-simulator.ts:216-227]() |
| **Tap** | `tap(x, y)` | `wda.tap(x, y)` | [src/iphone-simulator.ts:249-252]() |
| **Double Tap** | `doubleTap(x, y)` | `wda.doubleTap(x, y)` | [src/iphone-simulator.ts:254-257]() |
| **Long Press** | `longPress(x, y)` | `wda.longPress(x, y)` | [src/iphone-simulator.ts:259-262]() |
| **Swipe** | `swipe(direction)` | `wda.swipe(direction)` | [src/iphone-simulator.ts:239-242]() |
| **Send Keys** | `sendKeys(keys)` | `wda.sendKeys(keys)` | [src/iphone-simulator.ts:234-237]() |
| **Get Elements** | `getElementsOnScreen()` | `wda.getElementsOnScreen()` | [src/iphone-simulator.ts:269-272]() |
| **Press Button** | `pressButton(button)` | `wda.pressButton(button)` | [src/iphone-simulator.ts:264-267]() |
| **Get Screen Size** | `getScreenSize()` | `wda.getScreenSize()` | [src/iphone-simulator.ts:229-232]() |
| **Set Orientation** | `setOrientation(orientation)` | `wda.setOrientation(orientation)` | [src/iphone-simulator.ts:274-277]() |
| **Get Orientation** | `getOrientation()` | `wda.getOrientation()` | [src/iphone-simulator.ts:279-282]() |

**Sources**: [src/iphone-simulator.ts:93-282]()

## WebDriverAgent Auto-Launch System

WebDriverAgent integration on simulators includes automatic detection, launch, and connection management. Unlike physical devices, simulators don't require tunneling—WDA runs on `localhost:8100` directly [src/iphone-simulator.ts:30-30]().

### Constants and Configuration

```typescript
const TIMEOUT = 30000;           // 30s for xcrun commands
const WDA_PORT = 8100;           // localhost:8100 for WDA HTTP server
const MAX_BUFFER_SIZE = 1024 * 1024 * 8;  // 8MB buffer for command output
```

**Sources**: [src/iphone-simulator.ts:29-31]()

### WDA Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> CheckInstallation: "wda() called"
    CheckInstallation --> ReturnEarly: "isWdaInstalled() = false"
    CheckInstallation --> CheckRunning: "WDA installed"
    ReturnEarly --> ThrowError: "Attempted operation"
    
    CheckRunning --> ReturnWDA: "wda.isRunning() = true"
    CheckRunning --> StartWDA: "wda.isRunning() = false"
    
    StartWDA --> LaunchPackage: "startWda()"
    LaunchPackage --> PollLoop: "simctl launch com.facebook.WebDriverAgentRunner.xctrunner"
    PollLoop --> PollLoop: "Wait 100ms, retry isRunning()"
    PollLoop --> WDAReady: "isRunning() = true"
    PollLoop --> Timeout: "10 seconds elapsed"
    
    WDAReady --> ReturnWDA
    Timeout --> ThrowError: "ActionableError with wiki link"
    ReturnWDA --> [*]
    ThrowError --> [*]
```

For more details on session management, see [WebDriverAgent on Simulators](#6.2).

### WDA Installation Detection

```typescript
private async isWdaInstalled(): Promise<boolean> {
    const apps = await this.listApps();
    return apps.map(app => app.packageName).includes("com.facebook.WebDriverAgentRunner.xctrunner");
}
```

This check at [src/iphone-simulator.ts:37-40]() determines if WDA auto-launch is possible.

### Auto-Launch Sequence

The `startWda()` method at [src/iphone-simulator.ts:42-69]() implements:

1. **Pre-launch check**: Return early if WDA not installed [src/iphone-simulator.ts:43-46]()
2. **Launch command**: `this.simctl("launch", this.simulatorUuid, webdriverPackageName)` [src/iphone-simulator.ts:50-50]()
3. **Polling loop**: 10-second timeout with 100ms intervals [src/iphone-simulator.ts:56-66]()
4. **Status check**: `wda.isRunning()` via HTTP health check [src/iphone-simulator.ts:59-59]()
5. **Success/failure**: Return on success, log warning on timeout [src/iphone-simulator.ts:68-68]()

The `wda()` accessor method at [src/iphone-simulator.ts:71-84]() wraps this logic and throws `ActionableError` if WDA cannot be started.

**Sources**: [src/iphone-simulator.ts:37-40](), [src/iphone-simulator.ts:42-69](), [src/iphone-simulator.ts:71-84]()

## App Installation and Management

### App Installation with Zip Handling

The `installApp()` method at [src/iphone-simulator.ts:152-203]() handles both `.app` bundles and `.zip` archives:

```mermaid
flowchart TD
    InstallApp["installApp(path)"] --> CheckExt{"extname(path)?"}
    CheckExt -->|".zip"| ValidateZip["validateZipPaths(zipPath)"]
    CheckExt -->|".app"| DirectInstall["simctl('install', uuid, path)"]
    
    ValidateZip --> CheckPaths{"Contains '../' or leading '/'?"}
    CheckPaths -->|"Yes"| ThrowSecurity["throw ActionableError<br/>'Security violation'"]
    CheckPaths -->|"No"| CreateTemp["mkdtempSync('ios-app-')"]
    
    CreateTemp --> Unzip["execFileSync('unzip', ['-q', path, '-d', tempDir])"]
    Unzip --> FindBundle["findAppBundle(tempDir)"]
    FindBundle --> BundleFound{"Bundle found?"}
    BundleFound -->|"No"| ThrowNobundle["throw ActionableError<br/>'No .app bundle found'"]
    BundleFound -->|"Yes"| InstallBundle["simctl('install', uuid, bundlePath)"]
    
    InstallBundle --> Cleanup["rmSync(tempDir, {recursive: true})"]
    DirectInstall --> Success["Installation complete"]
    Cleanup --> Success
```

**Security validation**: [src/iphone-simulator.ts:135-150]() prevents zip-slip attacks by scanning all paths with `zipinfo -1` before extraction.

**Bundle discovery**: [src/iphone-simulator.ts:123-133]() searches extracted directory for entries ending with `.app`.

### App Enumeration with plutil

The `listApps()` method at [src/iphone-simulator.ts:216-227]() converts plist output to JSON:

```typescript
const text = this.simctl("listapps", this.simulatorUuid).toString();
const result = execFileSync("plutil", ["-convert", "json", "-o", "-", "-r", "-"], {
    input: text,
});
const output = JSON.parse(result.toString()) as Record<string, AppInfo>;
```

The `AppInfo` interface at [src/iphone-simulator.ts:17-27]() maps plist keys to structured data. For more implementation details, see [Simctl Implementation](#6.1).

**Sources**: [src/iphone-simulator.ts:17-27](), [src/iphone-simulator.ts:123-133](), [src/iphone-simulator.ts:135-150](), [src/iphone-simulator.ts:152-203](), [src/iphone-simulator.ts:216-227]()

## Error Handling and Limitations

### WebDriverAgent Dependency

The simulator automation heavily depends on WebDriverAgent for advanced operations. When WebDriverAgent is not available, the system throws an `ActionableError` [src/iphone-simulator.ts:77-78]():

```typescript
throw new ActionableError("WebDriverAgent is not running on simulator, please see https://github.com/mobile-next/mobile-mcp/wiki/");
```

### Platform Limitations

- **macOS Only**: Simulator support requires macOS and Xcode installation [src/iphone-simulator.ts:289-292]()
- **Simulator State**: Operations require simulators to be in "Booted" state [src/iphone-simulator.ts:312-315]()
- **WebDriverAgent Installation**: Advanced UI operations require WebDriverAgent to be installed in the target simulator [src/iphone-simulator.ts:43-46]()

### Error Recovery

The system includes automatic retry logic for WebDriverAgent startup with a 10-second timeout and 100ms polling intervals to handle initialization delays [src/iphone-simulator.ts:56-66]().

**Sources**: [src/iphone-simulator.ts:77-78](), [src/iphone-simulator.ts:289-292](), [src/iphone-simulator.ts:312-315](), [src/iphone-simulator.ts:43-46](), [src/iphone-simulator.ts:56-66]()

---

# Page: Simctl Implementation

# Simctl Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/iphone-simulator.ts](src/iphone-simulator.ts)

</details>



## Purpose and Scope

This document provides a deep dive into the iOS simulator support implementation, specifically focusing on the `SimctlManager` and `Simctl` classes that integrate with Apple's `xcrun simctl` command-line tool. These classes provide programmatic control over iOS simulators running on macOS.

The `Simctl` class implements the `Robot` interface [src/iphone-simulator.ts:33-33]() to provide iOS simulator-specific device control. For information about WebDriverAgent integration on simulators, see [6.2](). For physical iOS device support using go-ios, see [5.1]().

Sources: [src/iphone-simulator.ts:1-321]()

---

## Architecture Overview

The simulator implementation employs a hybrid strategy: `xcrun simctl` commands handle app lifecycle management (install, launch, terminate), while WebDriverAgent provides UI automation capabilities (tap, swipe, element detection).

### Natural Language to Code Entity Mapping: Simulator Operations

| System Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Simulator Controller** | `class Simctl` | [src/iphone-simulator.ts:33-33]() |
| **Discovery Service** | `class SimctlManager` | [src/iphone-simulator.ts:285-285]() |
| **CLI Wrapper** | `private simctl()` | [src/iphone-simulator.ts:86-91]() |
| **UI Automation** | `private wda()` | [src/iphone-simulator.ts:71-84]() |
| **App Listing** | `public listApps()` | [src/iphone-simulator.ts:216-227]() |

### Component Interaction Diagram

Title: Simulator Control Architecture
```mermaid
graph TB
    subgraph "MCP_Server_Layer"
        [Server] -- "calls" --> [SimctlManager]
    end
    
    subgraph "Device_Discovery"
        [SimctlManager] -- "executes" --> [xcrun_simctl_list]
        [xcrun_simctl_list] -- "returns JSON" --> [SimctlManager]
    end
    
    subgraph "Robot_Implementation"
        [Simctl] -- "implements" --> [Robot_Interface]
        [Simctl] -- "uses" --> [simctl_method]
        [Simctl] -- "uses" --> [wda_method]
    end
    
    subgraph "Execution_Engines"
        [simctl_method] -- "spawns" --> [xcrun_simctl_CLI]
        [wda_method] -- "HTTP" --> [WebDriverAgent_Service]
    end
    
    subgraph "Operations_Split"
        [xcrun_simctl_CLI] --> [App_Lifecycle_Ops]
        [WebDriverAgent_Service] --> [UI_Interaction_Ops]
    end
    
    [Server] -- "interacts" --> [Simctl]
```

Sources: [src/iphone-simulator.ts:33-91](), [src/iphone-simulator.ts:285-320]()

---

## SimctlManager Class

The `SimctlManager` class is responsible for discovering iOS simulators on the host machine and providing `Simctl` instances for device control [src/iphone-simulator.ts:285-321]().

### Device Discovery

The `listSimulators()` method executes `xcrun simctl list devices -j` to retrieve all available simulators and parses the JSON response [src/iphone-simulator.ts:294-297]().

Title: Simulator Discovery Flow
```mermaid
sequenceDiagram
    participant C as Client
    participant SM as SimctlManager
    participant XS as xcrun simctl
    
    C->>SM: listSimulators()
    SM->>SM: check process.platform === "darwin"
    alt Not macOS
        SM-->>C: []
    else macOS
        SM->>XS: execFileSync("xcrun", ["simctl", "list", "devices", "-j"])
        XS-->>SM: JSON Device List
        SM->>SM: parse ListDevicesResponse
        SM->>SM: flatten device map
        SM-->>C: Array<Simulator>
    end
```

The response structure is parsed into the `Simulator` interface [src/iphone-simulator.ts:11-15]():

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Human-readable name (e.g., "iPhone 15 Pro") |
| `uuid` | `string` | Unique identifier (UDID) |
| `state` | `string` | Simulator state: "Booted", "Shutdown", etc. |

The `listBootedSimulators()` method filters results to return only simulators where `state === "Booted"` [src/iphone-simulator.ts:311-315]().

Sources: [src/iphone-simulator.ts:11-15](), [src/iphone-simulator.ts:285-321]()

---

## Simctl Class

The `Simctl` class implements the `Robot` interface and encapsulates all operations for a single iOS simulator identified by its UUID [src/iphone-simulator.ts:33-35]().

### Natural Language to Code Entity Mapping: Robot Methods

| Natural Language Action | Simctl Method | Implementation Detail |
| :--- | :--- | :--- |
| **Install App** | `installApp(path)` | Handles `.zip` and `.app` [src/iphone-simulator.ts:152]() |
| **Launch App** | `launchApp(packageName, locale)` | Supports `-AppleLanguages` [src/iphone-simulator.ts:105]() |
| **Take Screenshot** | `getScreenshot()` | Proxies to `WebDriverAgent` [src/iphone-simulator.ts:93]() |
| **Get App List** | `listApps()` | Pipes `simctl` to `plutil` [src/iphone-simulator.ts:216]() |

### xcrun simctl Integration

The core of the simulator control is the private `simctl()` method that wraps `execFileSync` to execute `xcrun simctl` commands [src/iphone-simulator.ts:86-91]().

```typescript
private simctl(...args: string[]): Buffer {
    return execFileSync("xcrun", ["simctl", ...args], {
        timeout: TIMEOUT,
        maxBuffer: MAX_BUFFER_SIZE,
    });
}
```

**Configuration Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `TIMEOUT` | 30000 | 30s execution limit [src/iphone-simulator.ts:29-29]() |
| `MAX_BUFFER_SIZE` | 8 MB | Buffer for large `listapps` output [src/iphone-simulator.ts:31-31]() |
| `WDA_PORT` | 8100 | WebDriverAgent listener port [src/iphone-simulator.ts:30-30]() |

Sources: [src/iphone-simulator.ts:29-31](), [src/iphone-simulator.ts:86-91]()

---

## App Management Operations

### App Installation and Security

The `installApp()` method supports both `.app` bundles and `.zip` archives. For `.zip` files, it performs a security check to prevent "Zip-Slip" attacks [src/iphone-simulator.ts:152-181]().

Title: Secure Installation Process
```mermaid
flowchart TD
    [Start_Install] --> [Check_Extension]
    [Check_Extension] -- ".zip" --> [validateZipPaths]
    [validateZipPaths] -- "exec zipinfo" --> [Check_Paths]
    [Check_Paths] -- "Found / or .." --> [Throw_ActionableError]
    [Check_Paths] -- "Safe" --> [mkdtempSync]
    [mkdtempSync] --> [unzip_CLI]
    [unzip_CLI] --> [findAppBundle]
    [findAppBundle] --> [simctl_install]
    
    [Check_Extension] -- ".app" --> [simctl_install]
    [simctl_install] --> [Cleanup_Temp]
    [Cleanup_Temp] --> [End]
```

The `validateZipPaths()` method uses `/usr/bin/zipinfo` to inspect archive contents without extracting them first, rejecting any absolute paths or parent directory traversals [src/iphone-simulator.ts:135-150]().

Sources: [src/iphone-simulator.ts:135-181]()

### App Discovery and Listing

The `listApps()` method retrieves all installed apps and converts the binary plist output to JSON using `plutil` [src/iphone-simulator.ts:216-227]().

```typescript
const text = this.simctl("listapps", this.simulatorUuid).toString();
const result = execFileSync("plutil", ["-convert", "json", "-o", "-", "-r", "-"], {
    input: text,
});
```

The output is parsed into `AppInfo` objects [src/iphone-simulator.ts:17-27]() and mapped to the standard `InstalledApp` format [src/iphone-simulator.ts:223-226]().

Sources: [src/iphone-simulator.ts:17-27](), [src/iphone-simulator.ts:216-227]()

---

## WebDriverAgent Lifecycle

While `simctl` handles the app lifecycle, UI automation (tap, swipe, element detection) delegates to `WebDriverAgent` (WDA).

### Lazy Initialization

The `wda()` method ensures the WDA service is available before returning a client instance [src/iphone-simulator.ts:71-84]().

1. **Check Status**: Calls `wda.isRunning()` [src/iphone-simulator.ts:74-74]().
2. **Auto-Start**: If not running, it checks if WDA is installed [src/iphone-simulator.ts:43-46]() and launches it via `simctl launch` [src/iphone-simulator.ts:50-50]().
3. **Wait Loop**: Polls the WDA status endpoint for up to 10 seconds [src/iphone-simulator.ts:56-66]().
4. **Error Propagation**: Throws an `ActionableError` if WDA fails to start, providing a link to troubleshooting documentation [src/iphone-simulator.ts:77-77]().

Sources: [src/iphone-simulator.ts:42-84]()

---

# Page: WebDriverAgent on Simulators

# WebDriverAgent on Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/iphone-simulator.ts](src/iphone-simulator.ts)
- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



This document covers the WebDriverAgent (WDA) integration specifically for iOS simulators, including auto-launch mechanisms, connection management, and operation delegation patterns within the `Simctl` class.

For WDA usage with physical iOS devices, see [WebDriverAgent for Physical Devices](). For the underlying WDA HTTP client implementation, see [WebDriverAgent Client]().

---

## Overview

The `Simctl` class in [src/iphone-simulator.ts:33-448]() provides iOS simulator automation by combining `xcrun simctl` commands with WebDriverAgent for UI operations. Unlike physical devices, simulators support automatic WDA launch and use a fixed localhost port configuration.

**Key Characteristics:**
- WDA runs on fixed port **8100** [src/iphone-simulator.ts:30]()
- Automatic launch capability via `simctl launch` [src/iphone-simulator.ts:50]()
- No tunneling or port forwarding required for simulators.
- Lazy initialization with health checking via `isRunning()` [src/iphone-simulator.ts:59]().

**Sources:** [src/iphone-simulator.ts:1-91](), [src/webdriver-agent.ts:25-40]()

---

## WDA Auto-Launch Architecture

### Launch Detection and Initialization Flow

```mermaid
sequenceDiagram
    participant Tool as "Robot Method"
    participant Simctl as "Simctl Class"
    participant WdaMethod as "wda() Method"
    participant WdaClient as "WebDriverAgent Client"
    participant Simulator as "iOS Simulator"

    Tool->>Simctl: tap(x, y)
    Simctl->>WdaMethod: await this.wda()
    WdaMethod->>WdaClient: new WebDriverAgent("localhost", 8100)
    WdaMethod->>WdaClient: isRunning()
    
    alt WDA Already Running
        WdaClient-->>WdaMethod: true
        WdaMethod-->>Simctl: return WdaClient
    else WDA Not Running
        WdaClient-->>WdaMethod: false
        WdaMethod->>WdaMethod: startWda()
        WdaMethod->>Simctl: isWdaInstalled()
        Simctl->>Simctl: listApps()
        alt WDA Installed
            Simctl-->>WdaMethod: true
            WdaMethod->>Simctl: simctl launch [uuid] com.facebook.WebDriverAgentRunner.xctrunner
            Simctl->>Simulator: Launch WDA Process
            
            loop Poll for 10 seconds
                WdaMethod->>WdaClient: isRunning()
                alt WDA Ready
                    WdaClient-->>WdaMethod: true
                    Note over WdaMethod: Break loop
                else Not Ready Yet
                    WdaClient-->>WdaMethod: false
                    WdaMethod->>WdaMethod: wait 100ms
                end
            end
            
            WdaMethod->>WdaClient: isRunning()
            alt WDA Started Successfully
                WdaClient-->>WdaMethod: true
                WdaMethod-->>Simctl: return WdaClient
            else Timeout
                WdaClient-->>WdaMethod: false
                WdaMethod-->>Simctl: throw ActionableError
            end
        else WDA Not Installed
            Simctl-->>WdaMethod: false
            Note over WdaMethod: Skip launch attempt
            WdaMethod-->>Simctl: throw ActionableError
        end
    end
    
    Simctl->>WdaClient: tap(x, y)
    WdaClient->>Simulator: HTTP POST /session/.../actions
```

**Sources:** [src/iphone-simulator.ts:42-84](), [src/webdriver-agent.ts:30-40]()

---

## Connection Configuration

### Fixed Port Architecture

The simulator WDA configuration uses a hardcoded port strategy that differs from physical device implementations:

| Configuration Aspect | Simulator Value | Physical Device Value |
|---------------------|-----------------|----------------------|
| Host | `localhost` [src/iphone-simulator.ts:72]() | `localhost` |
| Port | `8100` (fixed) [src/iphone-simulator.ts:30]() | `8100` (tunneled) |
| Requires Tunnel | No | Yes (iOS 17+) |
| Launch Method | `simctl launch` [src/iphone-simulator.ts:50]() | Manual/`go-ios` |
| Connection Type | Direct localhost | Port forwarding |

**Sources:** [src/iphone-simulator.ts:30-72](), [src/webdriver-agent.ts:27-28]()

---

## WDA Lifecycle Management

### The `wda()` Method Pattern

The `wda()` method [src/iphone-simulator.ts:71-84]() implements a lazy initialization pattern with automatic startup:

```mermaid
flowchart TD
    Start["wda() called"] --> CreateClient["Create WebDriverAgent('localhost', 8100)"]
    CreateClient --> CheckRunning["await wda.isRunning()"]
    
    CheckRunning -->|true| Return["return wda client"]
    CheckRunning -->|false| StartWda["await startWda()"]
    
    StartWda --> CheckInstalled["isWdaInstalled()"]
    CheckInstalled -->|false| SkipLaunch["Skip launch<br/>(WDA not installed)"]
    CheckInstalled -->|true| Launch["simctl launch<br/>com.facebook.WebDriverAgentRunner.xctrunner"]
    
    Launch --> PollStart["Poll isRunning() every 100ms<br/>Max 10 seconds"]
    PollStart -->|Ready| LaunchSuccess["WDA started"]
    PollStart -->|Timeout| LaunchFail["Timeout after 10s"]
    
    SkipLaunch --> FinalCheck["await wda.isRunning()"]
    LaunchSuccess --> FinalCheck
    LaunchFail --> FinalCheck
    
    FinalCheck -->|true| Return
    FinalCheck -->|false| Error["throw ActionableError<br/>Link to wiki setup docs"]
```

**Sources:** [src/iphone-simulator.ts:71-84](), [src/iphone-simulator.ts:42-69]()

### Installation Detection

The `isWdaInstalled()` method [src/iphone-simulator.ts:37-40]() checks for the WDA package:

```typescript
// Checks if com.facebook.WebDriverAgentRunner.xctrunner is in app list
private async isWdaInstalled(): Promise<boolean> {
    const apps = await this.listApps();
    return apps.map(app => app.packageName).includes("com.facebook.WebDriverAgentRunner.xctrunner");
}
```

This prevents unnecessary launch attempts when WDA is not installed on the simulator.

**Sources:** [src/iphone-simulator.ts:37-40]()

---

## Operation Delegation Strategy

### Division of Responsibilities

The `Simctl` class delegates operations between `xcrun simctl` and WebDriverAgent based on capability:

```mermaid
graph TB
    subgraph "Simctl Class Methods"
        LaunchApp["launchApp()"]
        TerminateApp["terminateApp()"]
        InstallApp["installApp()"]
        UninstallApp["uninstallApp()"]
        ListApps["listApps()"]
        
        GetScreenshot["getScreenshot()"]
        Tap["tap()"]
        LongPress["longPress()"]
        DoubleTap["doubleTap()"]
        Swipe["swipe()"]
        SendKeys["sendKeys()"]
        GetElements["getElementsOnScreen()"]
        GetScreenSize["getScreenSize()"]
        OpenUrl["openUrl()"]
        PressButton["pressButton()"]
        SetOrientation["setOrientation()"]
        GetOrientation["getOrientation()"]
    end
    
    subgraph "Execution Layer"
        Simctl_CLI["xcrun simctl<br/>(execFileSync)"]
        WDA_Client["WebDriverAgent Client<br/>(HTTP localhost:8100)"]
    end
    
    LaunchApp --> Simctl_CLI
    TerminateApp --> Simctl_CLI
    InstallApp --> Simctl_CLI
    UninstallApp --> Simctl_CLI
    ListApps --> Simctl_CLI
    
    GetScreenshot --> WDA_Client
    Tap --> WDA_Client
    LongPress --> WDA_Client
    DoubleTap --> WDA_Client
    Swipe --> WDA_Client
    SendKeys --> WDA_Client
    GetElements --> WDA_Client
    GetScreenSize --> WDA_Client
    OpenUrl --> WDA_Client
    PressButton --> WDA_Client
    SetOrientation --> WDA_Client
    GetOrientation --> WDA_Client
```

**Sources:** [src/iphone-simulator.ts:93-300]()

### Operation Type Classification

| Operation Category | Implementation | Methods | Rationale |
|-------------------|----------------|---------|-----------|
| **App Lifecycle** | `simctl` | `launchApp()`, `terminateApp()` | Native simulator control [src/iphone-simulator.ts:105-121]() |
| **App Management** | `simctl` | `installApp()`, `uninstallApp()`, `listApps()` | File system operations [src/iphone-simulator.ts:152-227]() |
| **UI Interaction** | WDA | `tap()`, `doubleTap()`, `longPress()`, `swipe()` | Requires accessibility API [src/iphone-simulator.ts:249-281]() |
| **Input** | WDA | `sendKeys()`, `pressButton()` | Touch/keyboard simulation [src/iphone-simulator.ts:241-247]() |
| **Screen Data** | WDA | `getScreenshot()`, `getScreenSize()`, `getElementsOnScreen()` | UI hierarchy access [src/iphone-simulator.ts:93-239]() |
| **Navigation** | WDA | `openUrl()` | Deep link handling [src/iphone-simulator.ts:99-103]() |
| **Orientation** | WDA | `setOrientation()`, `getOrientation()` | Device rotation [src/iphone-simulator.ts:283-291]() |

**Note:** While `simctl` can capture screenshots [src/iphone-simulator.ts:96](), WDA is preferred for consistency with physical devices.

**Sources:** [src/iphone-simulator.ts:93-300]()

---

## Error Handling

### WDA Availability Errors

When WDA cannot be started, the system throws an `ActionableError` with guidance:

```typescript
// From src/iphone-simulator.ts:77-78
throw new ActionableError("WebDriverAgent is not running on simulator, please see https://github.com/mobile-next/mobile-mcp/wiki/");
```

This error occurs when:
1. WDA is not installed on the simulator.
2. WDA fails to launch within 10 seconds.
3. WDA crashes immediately after launch.

**Sources:** [src/iphone-simulator.ts:76-78]()

### Installation Errors

App installation errors from `simctl` are wrapped and re-thrown:

```typescript
// From src/iphone-simulator.ts:186-190
} catch (error: any) {
    const stdout = error.stdout ? error.stdout.toString() : "";
    const stderr = error.stderr ? error.stderr.toString() : "";
    const output = (stdout + stderr).trim();
    throw new ActionableError(output || error.message);
}
```

**Sources:** [src/iphone-simulator.ts:186-191]()

---

## Key Differences from Physical Devices

### Comparison Table

| Aspect | Simulators | Physical Devices |
|--------|-----------|----------------------------|
| **WDA Launch** | Automatic via `simctl launch` [src/iphone-simulator.ts:50]() | Manual via Xcode test run |
| **Connection** | Direct localhost:8100 [src/iphone-simulator.ts:72]() | Tunneled via `ios tunnel` |
| **Port Configuration** | Fixed port 8100 [src/iphone-simulator.ts:30]() | Port forwarding required |
| **Device Detection** | `simctl list` | `go-ios` CLI |
| **Setup Complexity** | Low | High (Xcode provisioning) |

**Sources:** [src/iphone-simulator.ts:30-84]()

---

## Implementation Details

### WebDriverAgent Client Instantiation

Every WDA operation begins with obtaining a client instance:

```typescript
// Pattern used throughout Simctl class (e.g., src/iphone-simulator.ts:94)
const wda = await this.wda();
return await wda.getScreenshot();
```

The `wda()` method [src/iphone-simulator.ts:71-84]() ensures:
1. WDA client is created with correct host/port.
2. WDA health check is performed via `isRunning()`.
3. Auto-launch is attempted if not running.
4. Helpful error message if unavailable.

**Sources:** [src/iphone-simulator.ts:71-95]()

### Startup Polling Logic

The startup sequence [src/iphone-simulator.ts:56-66]() implements polling with timeout:

```typescript
const timeout = +new Date() + 10 * 1000;
while (+new Date() < timeout) {
    if (await wda.isRunning()) {
        trace("WebDriverAgent is now running");
        return;
    }
    await new Promise(resolve => setTimeout(resolve, 100));
}
```

This ensures WDA has sufficient time to initialize its HTTP server after process launch.

**Sources:** [src/iphone-simulator.ts:56-66]()

---

## Usage Example Flow

```mermaid
sequenceDiagram
    participant MCP as "MCP Tool"
    participant Simctl as "Simctl Instance"
    participant WDA as "wda() Method"
    participant Client as "WebDriverAgent Client"
    participant HTTP as "HTTP localhost:8100"

    Note over MCP: mobile_tap_screen called
    MCP->>Simctl: tap(100, 200)
    Simctl->>WDA: await this.wda()
    
    alt First call (WDA not running)
        WDA->>Client: new WebDriverAgent("localhost", 8100)
        WDA->>HTTP: GET /status
        HTTP-->>WDA: Connection refused
        WDA->>Simctl: simctl launch [uuid] com.facebook...
        Note over Simctl: WDA process starts
        
        loop Poll every 100ms
            WDA->>HTTP: GET /status
            alt WDA Ready
                HTTP-->>WDA: 200 OK {value: {ready: true}}
            else Still Starting
                HTTP-->>WDA: Connection refused
            end
        end
        
        WDA-->>Simctl: Client instance
    else Subsequent calls (WDA running)
        WDA->>HTTP: GET /status
        HTTP-->>WDA: 200 OK {value: {ready: true}}
        WDA-->>Simctl: Client instance
    end
    
    Simctl->>Client: tap(100, 200)
    Client->>HTTP: POST /session (create)
    HTTP-->>Client: sessionId
    Client->>HTTP: POST /session/{id}/actions
    HTTP-->>Client: Success
    Client->>HTTP: DELETE /session/{id}
    Client-->>Simctl: void
    Simctl-->>MCP: Operation complete
```

**Sources:** [src/iphone-simulator.ts:71-84](), [src/iphone-simulator.ts:249-252](), [src/webdriver-agent.ts:149-174]()

---

# Page: Simulator Testing

# Simulator Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/iphone-simulator.ts](test/iphone-simulator.ts)

</details>



This page documents the testing patterns and examples for iOS simulator automation functionality within the mobile-mcp system. It covers test implementation, data flow, and validation approaches used to ensure reliable iOS simulator interaction through the `MobileDevice` abstraction and `Mobilecli` utility.

## Test Architecture Overview

The iOS simulator testing suite, located in `test/iphone-simulator.ts`, validates automation capabilities by interacting with booted iOS simulators. It utilizes the `Mobilecli` class to discover devices and the `MobileDevice` class to execute commands.

### Code Entity Interaction Map

This diagram maps the natural language testing requirements to the specific code entities and methods defined in the codebase.

```mermaid
graph TD
    subgraph "Test Suite: test/iphone-simulator.ts"
        Mcli["Mobilecli"]
        MDevice["MobileDevice"]
    end

    subgraph "Code Entity Space"
        getDevs["getDevices({platform: 'ios', type: 'simulator'})"]
        tap["tap(x, y)"]
        swipe["swipe(direction)"]
        sendKeys["sendKeys(text)"]
        pressBtn["pressButton(name)"]
        getElems["getElementsOnScreen()"]
        getScreen["getScreenshot()"]
    end

    subgraph "Simulator System"
        Simctl["xcrun simctl"]
        WDA["WebDriverAgent"]
    end

    Mcli --> getDevs
    MDevice --> tap
    MDevice --> swipe
    MDevice --> sendKeys
    MDevice --> pressBtn
    MDevice --> getElems
    MDevice --> getScreen

    getDevs -.-> Simctl
    tap -.-> WDA
    swipe -.-> WDA
    getElems -.-> WDA
    getScreen -.-> WDA
```

**Sources:** [test/iphone-simulator.ts:1-20](), [src/mobilecli.ts:1-15](), [src/mobile-device.ts:1-30]()

## Test Initialization and Prerequisites

The testing framework requires at least one booted iOS simulator to execute. It uses the `Mobilecli` utility to filter for active simulator instances.

### Device Resolution Flow

The test suite initializes by querying the local environment for compatible devices:

```mermaid
sequenceDiagram
    participant TS as test/iphone-simulator.ts
    participant MC as Mobilecli
    participant MD as MobileDevice
    
    TS->>MC: new Mobilecli()
    TS->>MC: getDevices({platform: "ios", type: "simulator", includeOffline: false})
    MC-->>TS: devicesResponse (data.devices)
    
    alt At least one simulator found
        TS->>MD: new MobileDevice(bootedSimulators[0].id)
    else No simulator found
        TS->>TS: this.skip() (Conditional skip in it blocks)
    end
```

**Sources:** [test/iphone-simulator.ts:10-19]()

### App Management Utilities

To ensure a clean state, the test suite defines internal helper functions to restart target applications using `launchApp` and `terminateApp` methods from the `MobileDevice` class [test/iphone-simulator.ts:21-33]().

| Helper Function | Target Bundle ID |
|:--- |:--- |
| `restartPreferencesApp` | `com.apple.Preferences` |
| `restartRemindersApp` | `com.apple.reminders` |

**Sources:** [test/iphone-simulator.ts:27-33]()

## Core Testing Scenarios

### Swipe and UI Element Persistence

The swipe test validates that directional gestures correctly update the UI state. It uses `getElementsOnScreen()` to verify the presence or absence of specific elements like `com.apple.settings.general` before and after a `swipe("up")` command [test/iphone-simulator.ts:35-56]().

### Text Input and Keyboard Interaction

The input test validates the `sendKeys` and `pressButton` methods.
1.  **Focus**: Taps the "New Reminder" element found via `getElementsOnScreen()` [test/iphone-simulator.ts:65-69]().
2.  **Input**: Sends a unique `randomBytes` hex string [test/iphone-simulator.ts:75-76]().
3.  **Confirmation**: Executes `pressButton("ENTER")` and also tests `\n` suffixing within `sendKeys` [test/iphone-simulator.ts:77-81]().
4.  **Verification**: Re-scans the screen to ensure the `value` property of UI elements matches the sent random strings [test/iphone-simulator.ts:83-85]().

### Screenshot and Coordinate Validation

The suite validates the integrity of captured screenshots by comparing them against the device's reported screen size.

| Step | Code Entity / Logic |
|:--- |:--- |
| **Capture** | `device.getScreenshot()` [test/iphone-simulator.ts:99]() |
| **Parse** | `new PNG(screenshot)` [test/iphone-simulator.ts:103]() |
| **Metadata** | `device.getScreenSize()` [test/iphone-simulator.ts:105]() |
| **Scale Math** | `Math.ceil(pngWidth / screenSize.scale) === screenSize.width` [test/iphone-simulator.ts:108-109]() |

**Sources:** [test/iphone-simulator.ts:97-110]()

### URL Handling and App Listing

-   **Deep Linking**: Tests `device.openUrl("https://www.example.com")` and verifies that Safari's address bar (identified by `TextField` type and `TabBarItemTitle` name) becomes visible [test/iphone-simulator.ts:112-123]().
-   **App Inventory**: Validates `device.listApps()` by checking for the existence of standard system packages like `com.apple.mobilesafari` [test/iphone-simulator.ts:125-132]().

## Error Handling and Validation

### Negative Testing

The suite ensures the system correctly identifies and rejects unsupported operations. Specifically, it tests the `pressButton` method with an invalid input `NOT_A_BUTTON` and asserts that an `Error` is thrown containing the expected "unsupported button" message [test/iphone-simulator.ts:185-194]().

### Element Inspection Data Flow

This diagram illustrates how `getElementsOnScreen` is used as the primary validation mechanism across different tests.

```mermaid
graph LR
    subgraph "Validation Logic"
        CheckName["assert.ok(e.name === '...')"]
        CheckLabel["assert.ok(e.label === '...')"]
        CheckValue["assert.ok(e.value === '...')"]
    end

    subgraph "Test Actions"
        Swipe["device.swipe()"]
        Launch["device.launchApp()"]
        Keys["device.sendKeys()"]
    end

    ElemFunc["device.getElementsOnScreen()"]

    Swipe --> ElemFunc
    Launch --> ElemFunc
    Keys --> ElemFunc

    ElemFunc --> CheckName
    ElemFunc --> CheckLabel
    ElemFunc --> CheckValue
```

**Sources:** [test/iphone-simulator.ts:40-41](), [test/iphone-simulator.ts:64-66](), [test/iphone-simulator.ts:83-85](), [test/iphone-simulator.ts:139-144]()

## Summary of Test Coverage

The following table summarizes the methods tested in `test/iphone-simulator.ts`:

| Class | Method | Test Case(s) |
|:--- |:--- |:--- |
| `Mobilecli` | `getDevices` | Initialization |
| `MobileDevice` | `getElementsOnScreen` | Swipe, Input, Home Screen, App Lifecycle |
| `MobileDevice` | `swipe` | Swipe functionality |
| `MobileDevice` | `tap` | Send keys / Focus |
| `MobileDevice` | `sendKeys` | Keyboard input |
| `MobileDevice` | `pressButton` | ENTER, HOME, Error handling |
| `MobileDevice` | `getScreenSize` | Screen size validation |
| `MobileDevice` | `getScreenshot` | Screenshot integrity |
| `MobileDevice` | `openUrl` | URL opening |
| `MobileDevice` | `listApps` | App listing |
| `MobileDevice` | `launchApp` | Lifecycle management |
| `MobileDevice` | `terminateApp` | Lifecycle management |

**Sources:** [test/iphone-simulator.ts:8-195]()

---

# Page: WebDriverAgent Client

# WebDriverAgent Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



The `WebDriverAgent` class is an HTTP client implementation that communicates with the WebDriverAgent server running on iOS devices and simulators. It provides a TypeScript API for automating iOS UI interactions using the W3C WebDriver protocol.

This page documents the client implementation itself. For information about WebDriverAgent setup and integration with specific platforms, see [WebDriverAgent on Simulators](#6.2) and [WebDriverAgent for Physical Devices](#5.3). For complete API reference documentation, see [WDA API Reference](#7.1).

**Sources**: [src/webdriver-agent.ts:25-454]()

## Architecture

The `WebDriverAgent` class acts as a lightweight HTTP client wrapper around the WebDriverAgent server's REST API. It translates high-level automation commands into W3C WebDriver-compliant HTTP requests.

### System to Code Mapping

The following diagram bridges the high-level automation concepts to the specific classes and methods implemented in the codebase.

```mermaid
graph TB
    subgraph "iOS Robot Layer"
        IosRobot["IosRobot"]
        SimulatorRobot["SimulatorRobot"]
    end
    
    subgraph "WebDriverAgent Client [src/webdriver-agent.ts]"
        WDAClient["class WebDriverAgent"]
        SessionMgmt["Session Management<br/>createSession()<br/>deleteSession()<br/>withinSession()"]
        TouchOps["Touch Operations<br/>tap(), doubleTap()<br/>longPress(), swipe()"]
        UIInspect["UI Inspection<br/>getPageSource()<br/>getElementsOnScreen()"]
        DeviceOps["Device Operations<br/>getScreenSize()<br/>getScreenshot()<br/>setOrientation()"]
    end
    
    subgraph "WebDriverAgent Server"
        WDAServer["WDA HTTP Server<br/>localhost:8100"]
        W3CEndpoints["/session<br/>/actions<br/>/source<br/>/screenshot<br/>/orientation"]
    end
    
    subgraph "iOS Platform"
        Simulator["iOS Simulator"]
        PhysicalDevice["Physical Device"]
    end
    
    IosRobot --> WDAClient
    SimulatorRobot --> WDAClient
    
    WDAClient --> SessionMgmt
    WDAClient --> TouchOps
    WDAClient --> UIInspect
    WDAClient --> DeviceOps
    
    SessionMgmt -->|"POST /session"| WDAServer
    TouchOps -->|"POST /session/:id/actions"| WDAServer
    UIInspect -->|"GET /source?format=json"| WDAServer
    DeviceOps -->|"GET /screenshot"| WDAServer
    
    WDAServer --> W3CEndpoints
    W3CEndpoints --> Simulator
    W3CEndpoints --> PhysicalDevice
```

**Sources**: [src/webdriver-agent.ts:25-28](), [src/ios.ts:44-84](), [src/iphone-simulator.ts:84-87]()

## Class Structure and Data Types

The `WebDriverAgent` class is initialized with connection parameters and provides methods grouped by functionality:

| Category | Methods | Purpose |
|----------|---------|---------|
| Connection | `isRunning()` | Check if WDA server is accessible |
| Session Management | `createSession()`, `deleteSession()`, `withinSession()` | Handle WebDriver session lifecycle |
| Touch Gestures | `tap()`, `doubleTap()`, `longPress()` | Single-point touch interactions |
| Swipe Gestures | `swipe()`, `swipeFromCoordinate()` | Multi-coordinate touch movements |
| UI Inspection | `getPageSource()`, `getElementsOnScreen()` | Retrieve accessibility tree |
| Input | `sendKeys()`, `pressButton()` | Text and button input |
| Device State | `getScreenSize()`, `getScreenshot()`, `getOrientation()`, `setOrientation()` | Query and modify device properties |
| Navigation | `openUrl()` | Open URLs in Safari |

**Sources**: [src/webdriver-agent.ts:25-454]()

### TypeScript Interfaces

The client defines interfaces for WebDriverAgent-specific data structures:

```mermaid
classDiagram
    class WebDriverAgent {
        -host: string
        -port: number
        +isRunning() Promise~boolean~
        +createSession() Promise~string~
        +deleteSession(sessionId) Promise
        +withinSession(fn) Promise
        +tap(x, y) Promise
        +swipe(direction) Promise
        +getElementsOnScreen() Promise~ScreenElement[]~
        +getScreenshot() Promise~Buffer~
    }
    
    class SourceTree {
        +value: SourceTreeElement
    }
    
    class SourceTreeElement {
        +type: string
        +label: string
        +name: string
        +value: string
        +rawIdentifier: string
        +rect: SourceTreeElementRect
        +isVisible: string
        +children: SourceTreeElement[]
    }
    
    class SourceTreeElementRect {
        +x: number
        +y: number
        +width: number
        +height: number
    }
    
    SourceTree --> SourceTreeElement
    SourceTreeElement --> SourceTreeElementRect
    SourceTreeElement --> SourceTreeElement : children
```

**Sources**: [src/webdriver-agent.ts:3-23]()

## Connection and Status Checking

### isRunning()

The `isRunning()` method verifies WebDriverAgent server availability by querying the `/status` endpoint:

```mermaid
sequenceDiagram
    participant Client as WebDriverAgent
    participant WDA as WDA Server<br/>localhost:8100
    
    Client->>WDA: GET /status
    
    alt Server Running
        WDA-->>Client: 200 OK<br/>{value: {ready: true}}
        Client-->>Client: return true
    else Server Not Running
        WDA--xClient: Connection refused
        Client-->>Client: return false
    end
```

The method catches connection errors and returns `false` rather than throwing, making it suitable for conditional checks without try-catch blocks.

**Sources**: [src/webdriver-agent.ts:30-40]()

## Session Management

WebDriverAgent follows the W3C WebDriver specification requiring a session for most operations. The client provides three session-related methods. For a deep dive into session handling, see [Session Management](#7.2).

### createSession()

Creates a new WebDriver session and returns the session ID:

- **Endpoint**: `POST /session`
- **Request Body**: `{ capabilities: { alwaysMatch: { platformName: "iOS" } } }`
- **Returns**: Session ID string [src/webdriver-agent.ts:62]()
- **Throws**: `ActionableError` if session creation fails [src/webdriver-agent.ts:54]()

**Sources**: [src/webdriver-agent.ts:42-63]()

### withinSession(fn)

The `withinSession()` helper method encapsulates the session lifecycle pattern, automatically creating and cleaning up sessions:

```mermaid
sequenceDiagram
    participant Method as tap(), swipe(), etc.
    participant WS as withinSession()
    participant WDA as WDA Server
    
    Method->>WS: withinSession(fn)
    WS->>WDA: POST /session
    WDA-->>WS: sessionId
    
    WS->>WS: sessionUrl = .../session/{sessionId}
    WS->>Method: fn(sessionUrl)
    Method->>WDA: POST {sessionUrl}/actions
    WDA-->>Method: result
    Method-->>WS: result
    
    WS->>WDA: DELETE /session/{sessionId}
    WS-->>Method: return result
```

**Sources**: [src/webdriver-agent.ts:71-77]()

## Touch Interactions

All touch interactions use the W3C WebDriver Actions API. The client constructs action sequences that describe pointer movements and button states. Detailed endpoint documentation is available in the [WDA API Reference](#7.1).

### W3C Actions API Structure

```mermaid
graph TB
    subgraph "Actions API Request"
        ActionsArray["actions: []"]
        PointerAction["Pointer Action Object"]
        ActionSequence["actions: [...]"]
    end
    
    subgraph "Pointer Action Properties"
        Type["type: 'pointer'"]
        ID["id: 'finger1'"]
        Params["parameters:<br/>{pointerType: 'touch'}"]
    end
    
    subgraph "Action Sequence Types"
        PointerMove["pointerMove<br/>{x, y, duration}"]
        PointerDown["pointerDown<br/>{button: 0}"]
        PointerUp["pointerUp<br/>{button: 0}"]
        Pause["pause<br/>{duration: ms}"]
    end
    
    ActionsArray --> PointerAction
    PointerAction --> Type
    PointerAction --> ID
    PointerAction --> Params
    PointerAction --> ActionSequence
    
    ActionSequence --> PointerMove
    ActionSequence --> PointerDown
    ActionSequence --> Pause
    ActionSequence --> PointerUp
```

**Sources**: [src/webdriver-agent.ts:149-174]()

### Gesture Methods

- **tap(x, y)**: Performs a single tap (100ms pause) [src/webdriver-agent.ts:149-174]().
- **doubleTap(x, y)**: Performs two taps with a 100ms interval [src/webdriver-agent.ts:176-207]().
- **longPress(x, y, duration)**: Holds a touch for the specified duration [src/webdriver-agent.ts:209-234]().
- **swipe(direction)**: Performs a screen-centered swipe [src/webdriver-agent.ts:302-370]().

**Sources**: [src/webdriver-agent.ts:149-431]()

## UI Inspection

The WebDriverAgent client provides methods to retrieve and filter the iOS accessibility tree.

### getElementsOnScreen()

Returns a filtered list of interactive UI elements by recursively traversing the source tree.

```mermaid
graph TB
    GetSource["getPageSource()"]
    Filter["filterSourceElements(source.value)"]
    
    subgraph "Filtering Logic [src/webdriver-agent.ts]"
        CheckType["type in acceptedTypes?"]
        CheckVisible["isVisible === '1'"]
        CheckRect["rect.x >= 0 && rect.y >= 0"]
        CheckLabels["Has label, name, or identifier?"]
        AddElement["Add to output array"]
    end
    
    subgraph "Recursive Processing"
        ProcessChildren["Process children array"]
    end
    
    GetSource --> Filter
    Filter --> CheckType
    CheckType -->|Yes| CheckVisible
    CheckVisible -->|Yes| CheckRect
    CheckRect -->|Yes| CheckLabels
    CheckLabels -->|Yes| AddElement
    
    Filter --> ProcessChildren
    ProcessChildren --> CheckType
```

**Sources**: [src/webdriver-agent.ts:236-284]()

## Device Operations

The client supports several device-level operations:

- **getScreenSize()**: Retrieves width, height, and scale [src/webdriver-agent.ts:79-101]().
- **getScreenshot()**: Captures device screen as a binary PNG buffer [src/webdriver-agent.ts:295-300]().
- **setOrientation(orientation)**: Sets device to `PORTRAIT` or `LANDSCAPE` [src/webdriver-agent.ts:433-442]().
- **openUrl(url)**: Opens a URL in Safari [src/webdriver-agent.ts:286-293]().

**Sources**: [src/webdriver-agent.ts:79-453]()

## Error Handling

The `WebDriverAgent` client uses `ActionableError` for user-facing errors:

| Error Scenario | Error Message | Location |
|----------------|---------------|----------|
| Session creation fails | `"Failed to create WebDriver session: {status} {text}"` | `createSession()` [src/webdriver-agent.ts:54]() |
| Unsupported button | `"Button '{button}' is not supported"` | `pressButton()` [src/webdriver-agent.ts:130]() |
| Unsupported swipe direction | `"Swipe direction '{direction}' is not supported"` | `swipe()` [src/webdriver-agent.ts:334]() |

**Sources**: [src/webdriver-agent.ts:54](), [src/webdriver-agent.ts:130](), [src/webdriver-agent.ts:334]()

---

# Page: WDA API Reference

# WDA API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



## Purpose and Scope

This document provides a complete API reference for the `WebDriverAgent` class, which serves as the HTTP client for interacting with WebDriverAgent (WDA) on iOS devices and simulators. The `WebDriverAgent` class implements a high-level interface to WDA's W3C WebDriver-compliant HTTP API, providing methods for UI automation, gesture simulation, element detection, and device control [src/webdriver-agent.ts:25-454]().

For information about WebDriver session lifecycle management and the `withinSession` pattern, see **7.2 Session Management**. For iOS simulator-specific WDA setup, see **6.2 WebDriverAgent on Simulators**. For physical device WDA configuration, see **5.3 WebDriverAgent for Physical Devices**.

## WebDriverAgent Class Overview

The `WebDriverAgent` class is instantiated with a host and port and provides a stateless interface to WDA operations. Most methods automatically manage session lifecycle using the `withinSession` helper [src/webdriver-agent.ts:27-28, 71-77]().

### Code Entity to System Mapping
The following diagram maps the high-level system capabilities to specific class methods and their corresponding WDA HTTP endpoints.

```mermaid
graph TB
    subgraph "WebDriverAgent Client (Code Entity Space)"
        WDA["class WebDriverAgent"]
        
        StatusAPI["isRunning()"]
        SessionAPI["createSession()<br/>deleteSession()<br/>withinSession()"]
        ScreenAPI["getScreenSize()<br/>getScreenshot()"]
        InputAPI["sendKeys()<br/>pressButton()"]
        GestureAPI["tap()<br/>doubleTap()<br/>longPress()<br/>swipe()<br/>swipeFromCoordinate()"]
        TreeAPI["getPageSource()<br/>getElementsOnScreen()"]
        UtilAPI["openUrl()<br/>setOrientation()<br/>getOrientation()"]
    end
    
    subgraph "WDA HTTP Endpoints (System Space)"
        StatusEndpoint["GET /status"]
        SessionEndpoint["POST /session"]
        ScreenEndpoint["GET /session/:id/wda/screen"]
        KeysEndpoint["POST /session/:id/wda/keys"]
        ButtonEndpoint["POST /session/:id/wda/pressButton"]
        ActionsEndpoint["POST /session/:id/actions"]
        SourceEndpoint["GET /source?format=json"]
        ScreenshotEndpoint["GET /screenshot"]
        URLEndpoint["POST /session/:id/url"]
        OrientationEndpoint["/session/:id/orientation"]
    end
    
    WDA --- StatusAPI
    WDA --- SessionAPI
    WDA --- ScreenAPI
    WDA --- InputAPI
    WDA --- GestureAPI
    WDA --- TreeAPI
    WDA --- UtilAPI
    
    StatusAPI --> StatusEndpoint
    SessionAPI --> SessionEndpoint
    ScreenAPI --> ScreenEndpoint
    InputAPI --> KeysEndpoint
    InputAPI --> ButtonEndpoint
    GestureAPI --> ActionsEndpoint
    TreeAPI --> SourceEndpoint
    ScreenAPI --> ScreenshotEndpoint
    UtilAPI --> URLEndpoint
    UtilAPI --> OrientationEndpoint
```
**Sources:** [src/webdriver-agent.ts:25-454]()

## Connection and Status Methods

### isRunning()
Checks if WebDriverAgent is running and ready to accept commands by querying the `/status` endpoint [src/webdriver-agent.ts:30-40]().

| Method | Return Type | Description |
|--------|-------------|-------------|
| `isRunning()` | `Promise<boolean>` | Returns `true` if WDA is accessible and reports `ready: true` |

**Implementation Details:**
- Sends GET request to `http://{host}:{port}/status` [src/webdriver-agent.ts:31-33]().
- Checks for HTTP 200 status and `json.value.ready === true` [src/webdriver-agent.ts:35]().
- Returns `false` on connection errors rather than throwing exceptions [src/webdriver-agent.ts:38]().

**Sources:** [src/webdriver-agent.ts:30-40]()

## Session Management Overview

WebDriver sessions are temporary contexts required for most WDA operations. The `WebDriverAgent` class provides session-related methods [src/webdriver-agent.ts:42-77]().

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `createSession()` | None | `Promise<string>` | Creates a new session with `platformName: "iOS"` [src/webdriver-agent.ts:42-63](). |
| `deleteSession()` | `sessionId: string` | `Promise<any>` | Deletes an existing session via `DELETE` [src/webdriver-agent.ts:65-69](). |
| `withinSession()` | `fn: (url: string) => Promise<any>` | `Promise<any>` | Wrapper that handles create/execute/delete cycle [src/webdriver-agent.ts:71-77](). |

**Sources:** [src/webdriver-agent.ts:42-77]()

## Screen Information Methods

### getScreenSize()
Retrieves the device screen dimensions and scale factor [src/webdriver-agent.ts:79-101]().

| Method | Parameters | Return Type |
|--------|------------|-------------|
| `getScreenSize()` | `sessionUrl?: string` | `Promise<ScreenSize>` |

**Endpoint:** `GET /session/:id/wda/screen` [src/webdriver-agent.ts:81]().

**Sources:** [src/webdriver-agent.ts:79-101]()

## Input Methods

### sendKeys()
Sends text input to the currently focused text field [src/webdriver-agent.ts:103-114]().

**Endpoint:** `POST /session/:id/wda/keys` [src/webdriver-agent.ts:105]().
**Body:** `{ value: [keys] }` [src/webdriver-agent.ts:111]().

### pressButton()
Presses hardware buttons on the device [src/webdriver-agent.ts:116-147]().

| Button String | WDA Button Name | Implementation |
|---------------|-----------------|----------------|
| `"HOME"` | `"home"` | `POST /wda/pressButton` |
| `"VOLUME_UP"` | `"volumeup"` | `POST /wda/pressButton` |
| `"VOLUME_DOWN"` | `"volumedown"` | `POST /wda/pressButton` |
| `"ENTER"` | N/A | `sendKeys("\n")` |

**Sources:** [src/webdriver-agent.ts:103-147]()

## Gesture Methods with W3C Actions API

All gesture methods use the W3C WebDriver Actions API (`POST /session/:id/actions`) [src/webdriver-agent.ts:151, 178, 211, 331, 392]().

### W3C Actions Implementation Logic
The following diagram illustrates how high-level gesture methods map to W3C Pointer Action sequences.

```mermaid
graph TD
    subgraph "W3C Pointer Action (Code Entity: JSON Body)"
        Type["type: 'pointer'"]
        ID["id: 'finger1'"]
        Params["parameters: { pointerType: 'touch' }"]
        Sequence["actions: Array"]
    end
    
    subgraph "Pointer Events"
        Move["pointerMove (x, y)"]
        Down["pointerDown (button: 0)"]
        Up["pointerUp (button: 0)"]
        Pause["pause (duration)"]
    end
    
    Tap["tap(x, y)"] --> Move
    Tap --> Down --> Pause --> Up
    
    Swipe["swipe(direction)"] --> Move
    Swipe --> Down --> Move2["pointerMove (duration: 1000, x2, y2)"] --> Up
```
**Sources:** [src/webdriver-agent.ts:149-431]()

### Gesture Method Reference

| Method | Timing / Logic | Source |
|--------|----------------|--------|
| `tap(x, y)` | 100ms pause between down/up | [src/webdriver-agent.ts:149-174]() |
| `doubleTap(x, y)` | Two 50ms taps with 100ms gap | [src/webdriver-agent.ts:176-207]() |
| `longPress(x, y, dur)` | Variable duration pause | [src/webdriver-agent.ts:209-234]() |
| `swipe(direction)` | 1000ms move duration; 60% screen dist | [src/webdriver-agent.ts:302-370]() |
| `swipeFromCoordinate()` | 1000ms move duration; custom start/dist | [src/webdriver-agent.ts:372-431]() |

## UI Tree and Element Detection

### getPageSource()
Retrieves the complete accessibility tree in JSON format via `GET /source?format=json` [src/webdriver-agent.ts:274-279]().

### getElementsOnScreen()
Returns a filtered list of visible, interactive UI elements [src/webdriver-agent.ts:281-284]().

**Filtering Criteria (filterSourceElements):**
1. **Type Check:** Must be one of `TextField`, `Button`, `Switch`, `Icon`, `SearchField`, `StaticText`, `Image` [src/webdriver-agent.ts:243-245]().
2. **Visibility:** `isVisible` must be `"1"` and coordinates must be `x >= 0` and `y >= 0` [src/webdriver-agent.ts:236-238, 246]().
3. **Identification:** Must have a `label`, `name`, or `rawIdentifier` [src/webdriver-agent.ts:247]().

**Sources:** [src/webdriver-agent.ts:236-284]()

## Utility Methods

### getScreenshot()
Captures a screenshot via `GET /screenshot` and returns a `Buffer` [src/webdriver-agent.ts:295-300]().

### Orientation Management
- `setOrientation(orientation)`: Sends `POST /session/:id/orientation` with uppercase value [src/webdriver-agent.ts:433-444]().
- `getOrientation()`: Returns lowercase orientation string [src/webdriver-agent.ts:446-453]().

**Sources:** [src/webdriver-agent.ts:295-300, 433-453]()

## Error Handling

The client uses `ActionableError` for failures requiring user or system intervention [src/webdriver-agent.ts:1]().

| Scenario | File:Line |
|----------|-----------|
| Session creation fails | [src/webdriver-agent.ts:54]() |
| Invalid session response | [src/webdriver-agent.ts:59]() |
| Unsupported button pressed | [src/webdriver-agent.ts:130]() |
| Swipe action request fails | [src/webdriver-agent.ts:334, 362, 395, 423]() |

**Sources:** [src/webdriver-agent.ts:1-454]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



## Purpose and Scope

This document explains how the `WebDriverAgent` client manages WebDriver sessions for iOS device and simulator interaction. It covers the session lifecycle (creation, usage, deletion), the `withinSession()` helper pattern, and the distinction between session-based and sessionless endpoints.

The session management logic is encapsulated within the `WebDriverAgent` class, which provides a high-level API for interacting with the WDA server running on an iOS target.

**Sources:** [src/webdriver-agent.ts:1-455]()

---

## WebDriver Session Lifecycle

`WebDriverAgent` implements the W3C WebDriver protocol, which requires most UI automation operations to execute within a session context. A session represents a stateful connection between the client and the target application on the iOS device or simulator.

### Session Creation

The `createSession()` method initiates a new WebDriver session by sending a `POST` request to the `/session` endpoint with specific iOS platform capabilities.

**Code Entity Space Mapping:**
- **Class**: `WebDriverAgent` [src/webdriver-agent.ts:25]()
- **Method**: `createSession()` [src/webdriver-agent.ts:42]()
- **Endpoint**: `POST http://${this.host}:${this.port}/session` [src/webdriver-agent.ts:43]()

```mermaid
sequenceDiagram
    participant Client as "WebDriverAgent.createSession()"
    participant WDA as "WDA Server (Remote)"
    participant Device as "iOS Device/Simulator"

    Client->>WDA: POST /session { capabilities: { alwaysMatch: { platformName: "iOS" } } }
    WDA->>Device: Initialize XCUITest Session
    Device-->>WDA: Session Created
    WDA-->>Client: 200 OK { value: { sessionId: "..." } }
    
    Note over Client: Validates response and returns sessionId string
```

The method validates the response to ensure it contains a valid `sessionId`, throwing an `ActionableError` if the response is malformed or the request fails. [src/webdriver-agent.ts:52-60]()

### Session Deletion

Sessions must be explicitly deleted to free resources on the WebDriverAgent server and close the associated XCUITest runner. The `deleteSession()` method sends a `DELETE` request to terminate the session.

**Sources:** [src/webdriver-agent.ts:65-69]()

---

## The withinSession Pattern

The codebase implements a functional resource management pattern called `withinSession()` to automate the session lifecycle. This ensures that sessions are properly cleaned up even if errors occur during the execution of a command.

### Implementation Logic

The `withinSession()` method accepts a callback function `fn` that receives a `sessionUrl` as its argument. [src/webdriver-agent.ts:71]()

```mermaid
flowchart TD
    Start["WebDriverAgent.withinSession(fn)"] --> Create["sessionId = await createSession()"]
    Create --> BuildURL["sessionUrl = http://host:port/session/sessionId"]
    BuildURL --> Execute["result = await fn(sessionUrl)"]
    Execute --> Success{Execution Success?}
    Success -->|Yes| Cleanup["await deleteSession(sessionId)"]
    Success -->|No/Error| CleanupErr["await deleteSession(sessionId)"]
    Cleanup --> Return["return result"]
    CleanupErr --> Throw["re-throw Error"]
```

**Sources:** [src/webdriver-agent.ts:71-77]()

### Usage in Interaction Methods

Most high-level interaction methods in `WebDriverAgent` utilize this pattern to remain stateless from the perspective of the caller:

| Method | Implementation Detail |
|--------|-----------------------|
| `sendKeys(keys)` | Calls `withinSession` to `POST /wda/keys` [src/webdriver-agent.ts:103-114]() |
| `pressButton(button)` | Calls `withinSession` to `POST /wda/pressButton` [src/webdriver-agent.ts:133-146]() |
| `tap(x, y)` | Calls `withinSession` to `POST /actions` [src/webdriver-agent.ts:149-174]() |
| `swipe(...)` | Calls `withinSession` to perform coordinate calculation and `POST /actions` [src/webdriver-agent.ts:302-370]() |

---

## Session-Based vs Sessionless Operations

While most W3C actions require a session, WDA provides several endpoints that can be accessed without an active session context (sessionless).

| Operation | Session Required | Code Entity / Method | Endpoint |
|-----------|-----------------|----------------------|----------|
| **Status** | No | `isRunning()` | `GET /status` [src/webdriver-agent.ts:30-40]() |
| **Source Tree** | No | `getPageSource()` | `GET /source?format=json` [src/webdriver-agent.ts:285-292]() |
| **Screenshot** | No | `getScreenshot()` | `GET /screenshot` [src/webdriver-agent.ts:294-300]() |
| **Screen Size** | Optional | `getScreenSize()` | `GET /wda/screen` [src/webdriver-agent.ts:79-101]() |
| **Tap/Swipe** | Yes | `tap()`, `swipe()` | `POST /session/{id}/actions` [src/webdriver-agent.ts:149](), [src/webdriver-agent.ts:302]() |
| **Keys** | Yes | `sendKeys()` | `POST /session/{id}/wda/keys` [src/webdriver-agent.ts:103]() |

### getScreenSize Hybrid Approach

The `getScreenSize()` method demonstrates a hybrid approach: it can accept an existing `sessionUrl` to avoid the overhead of creating a new session, but falls back to `withinSession()` if none is provided. [src/webdriver-agent.ts:79-101]()

```mermaid
flowchart TD
    Call["getScreenSize(sessionUrl?)"] --> Check{sessionUrl exists?}
    Check -->|Yes| Direct["Fetch sessionUrl/wda/screen"]
    Check -->|No| Wrap["withinSession(async sUrl => Fetch sUrl/wda/screen)"]
    Direct --> Return["Return ScreenSize"]
    Wrap --> Return
```

**Sources:** [src/webdriver-agent.ts:79-101]()

---

## Error Handling and Constraints

### ActionableError Integration

The session management logic uses the `ActionableError` class to provide descriptive feedback when WebDriver operations fail. [src/webdriver-agent.ts:1]()

1.  **Session Creation Failure**: Thrown if the WDA server returns a non-OK status or an invalid JSON body during `createSession()`. [src/webdriver-agent.ts:52-60]()
2.  **Unsupported Buttons**: `pressButton()` validates the button type against a local map before attempting to create a session. [src/webdriver-agent.ts:129-131]()
3.  **Action Failures**: Inside `withinSession()`, if the WDA server returns an error for an action (e.g., `POST /actions`), the error is captured, the session is deleted, and the error is re-thrown. [src/webdriver-agent.ts:360-363]()

### Connection Handling

The `WebDriverAgent` constructor takes a `host` and `port`. [src/webdriver-agent.ts:27]()
- For **Simulators**, this is typically `localhost` and a port managed by `SimctlManager`.
- For **Physical Devices**, this is typically `localhost` and a port forwarded by `go-ios`.

The `isRunning()` method acts as a pre-flight check, querying the `/status` endpoint to verify that the WDA server is responsive before any session operations are attempted. [src/webdriver-agent.ts:30-40]()

**Sources:** [src/webdriver-agent.ts:25-63](), [src/webdriver-agent.ts:71-77]()

---

# Page: Cross-Platform Interaction Patterns

# Cross-Platform Interaction Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mobile-device.ts](src/mobile-device.ts)
- [src/robot.ts](src/robot.ts)

</details>



## Purpose and Scope

This document describes the common design patterns and architectural approaches that enable the mobile-mcp system to operate uniformly across Android devices, iOS physical devices, and iOS simulators. It focuses on the abstraction mechanisms that allow a single MCP tool invocation to work consistently regardless of the underlying platform, while acknowledging platform-specific implementation details.

For detailed information about specific interaction types, see:
- **UI element detection strategies**: [UI Element Detection](#8.1) — Compare and contrast element detection approaches: Android UIAutomator XML vs iOS accessibility trees
- **Screenshot capture and image processing**: [Screenshot & Image Processing](#8.2) — Document screenshot capture, PNG processing, image scaling, and coordinate system handling
- **Gesture execution mechanisms**: [Gesture Simulation](#8.3) — Explain gesture implementation across platforms: ADB input events vs WDA Actions API

---

## The Robot Interface Pattern

The core abstraction in mobile-mcp is the `Robot` interface, which defines a platform-agnostic contract for device interaction. All device types implement this interface, enabling the MCP server to treat devices uniformly at the tool layer.

### Robot Interface Architecture

```mermaid
classDiagram
    class Robot {
        <<interface>>
        +getScreenSize() Promise~ScreenSize~
        +swipe(direction) Promise~void~
        +swipeFromCoordinate(x, y, direction, distance) Promise~void~
        +getScreenshot() Promise~Buffer~
        +listApps() Promise~InstalledApp[]~
        +launchApp(packageName) Promise~void~
        +terminateApp(packageName) Promise~void~
        +installApp(path) Promise~void~
        +uninstallApp(bundleId) Promise~void~
        +openUrl(url) Promise~void~
        +sendKeys(text) Promise~void~
        +pressButton(button) Promise~void~
        +tap(x, y) Promise~void~
        +doubleTap(x, y) Promise~void~
        +longPress(x, y) Promise~void~
        +getElementsOnScreen() Promise~ScreenElement[]~
        +setOrientation(orientation) Promise~void~
        +getOrientation() Promise~Orientation~
    }
    
    class AndroidRobot {
        -deviceId: string
        -adbPath: string
    }
    
    class IosRobot {
        -deviceId: string
        -wdaClient: WebDriverAgentClient
    }
    
    class SimulatorRobot {
        -device: SimctlDevice
        -wdaClient: WebDriverAgentClient
    }

    class MobileDevice {
        -mobilecli: Mobilecli
        -deviceId: string
        +getScreenSize()
        +tap(x, y)
    }
    
    Robot <|.. AndroidRobot
    Robot <|.. IosRobot
    Robot <|.. SimulatorRobot
    Robot <|.. MobileDevice
```

**Sources**: [src/robot.ts:48-147](), [src/mobile-device.ts:62-221]()

---

## Common Data Structures

The `Robot` interface defines shared data types that all implementations must produce. This ensures MCP tools receive consistent data formats regardless of device type.

### Core Type Definitions

```mermaid
classDiagram
    class ScreenSize {
        +width: number
        +height: number
        +scale: number
    }
    
    class ScreenElement {
        +type: string
        +label: string
        +text: string
        +name: string
        +value: string
        +identifier: string
        +rect: ScreenElementRect
        +focused: boolean
    }
    
    class ScreenElementRect {
        +x: number
        +y: number
        +width: number
        +height: number
    }
    
    class InstalledApp {
        +packageName: string
        +appName: string
    }
    
    ScreenElement --> ScreenElementRect
    ScreenSize --|> Dimensions
```

### Platform-Specific Mapping

Each platform maps its native data structures to these common types. For example, the `MobileDevice` implementation (which interacts with the `mobilecli` binary) maps JSON responses to these interfaces:

- **ScreenSize**: Mapped from `DeviceInfoResponse.data.device.screenSize` [src/mobile-device.ts:13-30]().
- **ScreenElement**: Mapped from `UIElementResponse` which includes properties like `type`, `label`, and `rect` [src/mobile-device.ts:32-46]().
- **InstalledApp**: Mapped from `InstalledAppsResponse`, ensuring `appName` fallbacks to `packageName` if missing [src/mobile-device.ts:144-150]().

**Sources**: [src/robot.ts:1-37](), [src/mobile-device.ts:4-60]()

---

## Coordinate System Handling

All `Robot` implementations normalize coordinates to pixel-based values matching the screen dimensions returned by `getScreenSize()`. This creates a unified coordinate space for `tap`, `swipe`, and element location operations.

### Coordinate Flow in MobileDevice

```mermaid
sequenceDiagram
    participant Tool as "MCP Tool"
    participant MD as "MobileDevice"
    participant CLI as "mobilecli"
    
    Tool->>MD: swipe(direction="up")
    MD->>MD: getScreenSize()
    Note over MD: Calculate centerX, centerY
    MD->>CLI: executeCommand(["io", "swipe", "startX,startY,endX,endY"])
    CLI-->>MD: Success
    MD-->>Tool: void
```

**Key Principles**:
- **Pixel-Based**: All coordinates are in pixels relative to screen origin (0, 0) at top-left [src/robot.ts:19-24]().
- **Calculated Gestures**: Simple directions (up, down, etc.) are converted to coordinate-based swipes using a default distance (e.g., 400 pixels) [src/mobile-device.ts:83-114]().
- **Element Rects**: Element rectangles from `getElementsOnScreen()` use the same coordinate system [src/robot.ts:33]().

**Sources**: [src/mobile-device.ts:83-137](), [src/robot.ts:113-129]()

---

## Interaction Implementation Patterns

While the interface is unified, the underlying implementation varies. The codebase utilizes two primary patterns for interaction:

### 1. Direct Tool Orchestration
Implementations like `AndroidRobot` and `IosRobot` directly orchestrate platform tools (ADB, WDA, go-ios). For details, see [AndroidRobot Implementation](#4.1) and [IosRobot Implementation](#5.1).

### 2. Binary Delegation (mobilecli)
The `MobileDevice` class delegates all operations to a `mobilecli` binary using a command-line interface. It translates method calls into specific CLI arguments:

| Robot Method | mobilecli Command | File Reference |
|--------------|-------------------|----------------|
| `getScreenshot()` | `screenshot --format png` | [src/mobile-device.ts:139-142]() |
| `launchApp(pkg)` | `apps launch {pkg}` | [src/mobile-device.ts:152-159]() |
| `sendKeys(text)` | `io text {text}` | [src/mobile-device.ts:177-179]() |
| `pressButton(btn)`| `io button {btn}` | [src/mobile-device.ts:181-183]() |
| `getElementsOnScreen()` | `dump ui` | [src/mobile-device.ts:199-211]() |

**Sources**: [src/mobile-device.ts:70-221]()

---

## Error Handling Patterns

The system uses a unified error handling strategy centered around the `ActionableError` class.

### ActionableError
This class is used to provide user-friendly error messages that suggest specific actions to resolve the issue (e.g., "Run mobile_list_available_devices").

```typescript
export class ActionableError extends Error {
	constructor(message: string) {
		super(message);
	}
}
```

**Sources**: [src/robot.ts:39-43]()

---

## Platform Capability Matrix

The `Robot` interface represents a superset of capabilities. Some buttons or features may be platform-specific (e.g., Android-specific DPAD buttons).

| Category | Identifier / Type | Reference |
|----------|-------------------|-----------|
| **Directions** | `up`, `down`, `left`, `right` | [src/robot.ts:15]() |
| **Buttons** | `HOME`, `BACK`, `ENTER`, `DPAD_CENTER`, etc. | [src/robot.ts:17]() |
| **Orientations**| `portrait`, `landscape` | [src/robot.ts:46]() |

**Sources**: [src/robot.ts:15-17](), [src/robot.ts:46]()

---

# Page: UI Element Detection

# UI Element Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)
- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



This document describes how `mobile-mcp` detects and extracts UI elements from mobile device screens across different platforms. Element detection enables AI agents to understand what interactive components are available on screen without relying solely on visual analysis.

For information about how these detected elements are used for gesture simulation, see [8.3 Gesture Simulation](). For screenshot-based approaches when element detection is unavailable, see [8.2 Screenshot & Image Processing]().

## Overview

The `mobile-mcp` system uses native accessibility APIs to extract structured UI element information from mobile devices. Each platform provides a different mechanism:

- **Android**: UIAutomator XML dumps via ADB, containing view hierarchy with bounds, text, and content descriptions.
- **iOS**: WebDriverAgent accessibility trees via HTTP, providing element metadata and coordinates.

Both approaches funnel into a unified `ScreenElement` interface defined in the `Robot` contract, enabling platform-agnostic tool implementations.

**Sources**: [src/robot.ts:17-27](), [src/android.ts:288-332](), [src/webdriver-agent.ts:240-284]()

## Unified ScreenElement Interface

All element detection methods return an array of `ScreenElement` objects, which provide a common representation across platforms:

```typescript
interface ScreenElement {
    type: string;           // Element type (Button, TextField, etc.)
    text?: string;          // Visible text content
    label?: string;         // Accessibility label
    name?: string;          // Element name (iOS)
    value?: string;         // Current value (iOS)
    identifier?: string;    // Unique identifier (resource-id on Android, rawIdentifier on iOS)
    focused?: boolean;      // Whether element has focus (Android only)
    rect: ScreenElementRect; // Bounding rectangle
}

interface ScreenElementRect {
    x: number;
    y: number;
    width: number;
    height: number;
}
```

This unified interface abstracts away platform differences while preserving platform-specific metadata fields where available.

**Sources**: [src/robot.ts:17-27](), [src/robot.ts:10-16]()

## Android UIAutomator XML Detection

### XML Structure and Parsing

Android uses the `uiautomator dump` command to generate an XML representation of the current view hierarchy. The `AndroidRobot` implementation retrieves this XML and parses it using `fast-xml-parser`.

**Title: Android Element Detection Flow**
```mermaid
graph TB
    subgraph "AndroidRobot Class"
        "getElementsOnScreen()"["getElementsOnScreen()"]
        "getUiAutomatorDump()"["getUiAutomatorDump()"]
        "collectElements()"["collectElements(node: UiAutomatorXmlNode)"]
        "getScreenElementRect()"["getScreenElementRect(bounds: string)"]
        
        "getElementsOnScreen()" --> "getUiAutomatorDump()"
        "getUiAutomatorDump()" --> "collectElements()"
        "collectElements()" --> "getScreenElementRect()"
    end
    
    subgraph "External Process"
        ADB["adb -s {deviceId} shell uiautomator dump /dev/tty"]
        XML["XML Output Stream"]
    end
    
    "getUiAutomatorDump()" -- "execFileSync" --> ADB
    ADB --> XML
    XML -- "xml.XMLParser" --> "getElementsOnScreen()"
```

**Sources**: [src/android.ts:327-332](), [src/android.ts:442-467](), [src/android.ts:75-85]()

### XML Node Structure

The UIAutomator XML contains nested `<node>` elements representing the view hierarchy. Each node has attributes that map to view properties defined in the `UiAutomatorXmlNode` interface:

| XML Attribute | Description | Maps to ScreenElement |
|--------------|-------------|----------------------|
| `class` | View class name (e.g., "android.widget.Button") | `type` |
| `text` | Visible text content | `text` |
| `content-desc` | Accessibility description | `label` |
| `hint` | Input hint text | `label` (fallback) |
| `resource-id` | Unique identifier from layout XML | `identifier` |
| `bounds` | Rectangle in format `[left,top][right,bottom]` | `rect` |
| `focused` | Whether element has focus ("true"/"false") | `focused` |

**Sources**: [src/android.ts:15-25]()

### Recursive Element Collection

The `collectElements()` method recursively traverses the XML tree, extracting elements that have text, content descriptions, or hints. It filters out elements with zero dimensions or those missing identifiable text/labels.

**Title: Android Recursive Collection Algorithm**
```mermaid
graph TD
    "Start"["collectElements(node)"] --> "CheckChildren"{"node.node?"}
    "CheckChildren" -- "Yes" --> "Recurse"["Map collectElements over children"]
    "CheckChildren" -- "No" --> "Identify"{"Has text/desc/hint?"}
    "Recurse" --> "Identify"
    
    "Identify" -- "Yes" --> "Create"["Create ScreenElement"]
    "Identify" -- "No" --> "End"["Return flattened array"]
    
    "Create" --> "ParseBounds"["getScreenElementRect()"]
    "ParseBounds" --> "SizeCheck"{"width > 0 && height > 0?"}
    "SizeCheck" -- "Yes" --> "Add"["Add to results"]
    "SizeCheck" -- "No" --> "End"
    "Add" --> "End"
```

**Sources**: [src/android.ts:288-325]()

### Coordinate Extraction

The `getScreenElementRect()` method parses the `bounds` attribute using a regular expression `\[(\d+),(\d+)\]\[(\d+),(\d+)\]` to extract integer coordinates:

```
bounds="[100,200][300,400]" 
=> left: 100, top: 200, right: 300, bottom: 400
=> rect: { x: 100, y: 200, width: 200, height: 200 }
```

**Sources**: [src/android.ts:469-479]()

### Retry Logic for Null Root Nodes

UIAutomator occasionally returns a "null root node" error when the view hierarchy is in transition. The `getUiAutomatorDump()` implementation retries up to 10 times with a 500ms delay to handle transient failures.

**Sources**: [src/android.ts:442-457]()

## iOS WebDriverAgent Accessibility Detection

### Source Tree Structure

`WebDriverAgent` provides a `/source/?format=json` endpoint that returns the iOS accessibility hierarchy as a JSON tree. Each element in the tree corresponds to an accessible UI component.

**Title: iOS Element Detection Flow**
```mermaid
graph TB
    subgraph "WebDriverAgent Client"
        "getElementsOnScreen()"["getElementsOnScreen()"]
        "getPageSource()"["getPageSource()"]
        "filterSourceElements()"["filterSourceElements(source: SourceTreeElement)"]
        "isVisible()"["isVisible(rect: SourceTreeElementRect)"]
        
        "getElementsOnScreen()" --> "getPageSource()"
        "getPageSource()" --> "filterSourceElements()"
        "filterSourceElements()" --> "isVisible()"
    end
    
    subgraph "WDA HTTP Server"
        Endpoint["GET /source?format=json"]
        JSON["JSON Accessibility Tree"]
    end
    
    "getPageSource()" -- "fetch" --> Endpoint
    Endpoint --> JSON
    JSON --> "getElementsOnScreen()"
```

**Sources**: [src/webdriver-agent.ts:274-284](), [src/webdriver-agent.ts:240-272](), [src/webdriver-agent.ts:42-50]()

### SourceTreeElement Structure

The `WebDriverAgent` source tree uses a structure defined by the `SourceTreeElement` interface:

```typescript
interface SourceTreeElement {
    type: string;              // XCUIElementType (TextField, Button, etc.)
    label?: string;            // Accessibility label
    name?: string;             // Element name
    value?: string;            // Current value
    rawIdentifier?: string;    // Accessibility identifier
    rect: SourceTreeElementRect;
    isVisible?: string;        // "0" or "1" as string
    children?: SourceTreeElement[]; // Nested elements
}
```

**Sources**: [src/webdriver-agent.ts:10-19]()

### Type Filtering

iOS element detection applies a whitelist of accepted element types to reduce noise from non-interactive elements: `TextField`, `Button`, `Switch`, `Icon`, `SearchField`, `StaticText`, `Image`.

Elements not in this list (like `Window`, `ScrollView`) are excluded from the output, but their children are still processed recursively.

**Sources**: [src/webdriver-agent.ts:243-245]()

### Visibility Detection

iOS uses two visibility checks in `isVisible()` and `filterSourceElements()`:
1. **isVisible flag**: Must equal `"1"` (string comparison).
2. **On-screen position**: Both `rect.x >= 0` and `rect.y >= 0` must be true.

**Sources**: [src/webdriver-agent.ts:236-238](), [src/webdriver-agent.ts:246]()

### Label Requirement

Unlike Android which requires text/content-desc/hint, iOS requires at least one of `label`, `name`, or `rawIdentifier` to be present. Elements without any identifying metadata are excluded.

**Sources**: [src/webdriver-agent.ts:247-248]()

## Platform Comparison

### Detection Method Differences

| Aspect | Android (UIAutomator) | iOS (WebDriverAgent) |
|--------|----------------------|---------------------|
| **Transport** | ADB command execution | HTTP API calls |
| **Format** | XML with attributes | JSON with nested objects |
| **Parser** | `fast-xml-parser` | Native `JSON.parse()` |
| **Filtering** | Presence of text/label/hint + non-zero size | Type whitelist + visibility + label presence |
| **Coordinates** | Regex extraction from `bounds` string | Direct numeric fields in `rect` object |
| **Retry Logic** | 10 retries for "null root node" | Relies on session management |
| **Focus Indicator** | Yes (`focused` attribute) | No |
| **Value Field** | No | Yes (for inputs) |

**Sources**: [src/android.ts:288-332](), [src/webdriver-agent.ts:240-284]()

## Usage in MCP Tools

The `mobile_list_elements` tool exposes element detection to AI agents. It resolves the appropriate `Robot` implementation and calls `getElementsOnScreen()`.

**Title: MCP Tool to Robot Implementation Bridge**
```mermaid
graph LR
    Tool["mobile_list_elements"]
    Server["src/server.ts"]
    RobotInt["Robot Interface"]
    
    AndroidRobot["AndroidRobot (src/android.ts)"]
    IosRobot["IosRobot (src/ios.ts)"]
    SimulatorRobot["SimulatorRobot (src/ios-simulator.ts)"]
    WDAClient["WebDriverAgent (src/webdriver-agent.ts)"]
    
    Tool --> Server
    Server -- "getRobotFromDevice()" --> RobotInt
    RobotInt -- "getElementsOnScreen()" --> AndroidRobot
    RobotInt -- "getElementsOnScreen()" --> IosRobot
    RobotInt -- "getElementsOnScreen()" --> SimulatorRobot
    
    IosRobot -- "wda.getElementsOnScreen()" --> WDAClient
    SimulatorRobot -- "wda.getElementsOnScreen()" --> WDAClient
```

**Sources**: [src/server.ts:420-446](), [src/robot.ts:17-27]()

## Limitations and Edge Cases

### Android Limitations
- **Null Root Node**: Occurs during transitions; handled via retry logic in `getUiAutomatorDump`.
- **Performance**: XML dumping can take 1-2 seconds on older devices.
- **Buffer Size**: Large hierarchies can exceed the default 8MB buffer if not handled.

### iOS Limitations
- **Accessibility Labels**: Elements without labels/names are invisible to this detection method even if they are tappable.
- **Off-screen Elements**: Elements in lists that are not yet rendered are often excluded by the `isVisible` check.
- **Session Lifecycle**: Requires an active WebDriver session; handled via `withinSession` wrapper.

**Sources**: [src/android.ts:442-457](), [src/webdriver-agent.ts:71-77](), [src/webdriver-agent.ts:246-248]()

---

# Page: Screenshot & Image Processing

# Screenshot & Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/image-utils.ts](src/image-utils.ts)
- [src/logger.ts](src/logger.ts)
- [src/png.ts](src/png.ts)
- [test/png.ts](test/png.ts)

</details>



This page documents screenshot capture, PNG validation, image scaling, and coordinate system handling across Android and iOS platforms. The system captures device screenshots through platform-specific mechanisms, validates and processes PNG images, and optionally compresses them for efficient transmission to MCP clients.

## Overview

The screenshot system implements a multi-stage pipeline:

1.  **Platform-Specific Capture**: Each Robot implementation captures screenshots using native tools.
2.  **PNG Validation**: Validates image format and extracts dimensions using the `PNG` class. [src/png.ts:6-20]()
3.  **Optional Scaling**: Resizes and compresses images when ImageMagick or sips are available. [src/image-utils.ts:162-164]()
4.  **Base64 Encoding**: Encodes processed images for MCP protocol transmission. [src/server.ts:488-493]()
5.  **Coordinate Scaling**: Tracks screen scale factors for accurate coordinate mapping. [src/png.ts:1-4]()

All screenshots are initially captured as PNG format, then optionally converted to JPEG for reduced bandwidth.

## Platform-Specific Screenshot Capture

Each Robot implementation captures screenshots through platform-native mechanisms:

### Android Screenshot Capture

`AndroidRobot.getScreenshot()` uses ADB's `screencap` command. The display detection logic handles multi-display Android devices (like foldables or devices with external displays) by targeting the first active internal display with state ON.

### iOS Screenshot Capture

Both iOS Simulator and physical iOS devices capture screenshots through WebDriverAgent:

**Diagram: iOS Screenshot via WDA**
```mermaid
sequenceDiagram
    participant Robot as "IosRobot/Simulator"
    participant WDA as "WebDriverAgentClient"
    participant Device as "iOS Device/Simulator"
    
    Robot->>Robot: "getScreenshot()"
    Robot->>WDA: "withinSession((session) => ...)"
    WDA->>WDA: "GET /screenshot"
    WDA->>Device: "Capture screen buffer"
    Device-->>WDA: "PNG image data"
    WDA-->>Robot: "PNG Buffer (base64 decoded)"
    Robot-->>Robot: "Return Buffer"
```

WebDriverAgent's `/screenshot` endpoint returns PNG-encoded images as base64 strings, which are decoded to Buffer objects by the client.

Sources: [src/wda-client.ts:220-227]()

## The mobile_take_screenshot Tool

The MCP server exposes screenshot functionality through the `mobile_take_screenshot` tool, which orchestrates capture, validation, scaling, and encoding:

**Diagram: mobile_take_screenshot Flow**
```mermaid
flowchart TD
    Tool["mobile_take_screenshot tool"] --> GetRobot["getRobotFromDevice(device)"]
    GetRobot --> GetSize["robot.getScreenSize()"]
    GetSize --> Capture["robot.getScreenshot()"]
    
    Capture --> Validate["new PNG(screenshot)"]
    Validate --> GetDims["png.getDimensions()"]
    GetDims --> CheckDims{"width > 0 && height > 0?"}
    
    CheckDims -->|No| ErrorInvalid["throw ActionableError"]
    CheckDims -->|Yes| CheckScaling{"isScalingAvailable()?"}
    
    CheckScaling -->|No| EncodeRaw["Base64 encode original PNG"]
    CheckScaling -->|Yes| ScaleImage["Image.fromBuffer(screenshot)"]
    
    ScaleImage --> Resize["resize(width / scale)"]
    Resize --> ToJpeg["jpeg({quality: 75})"]
    ToJpeg --> ProcessBuffer["toBuffer()"]
    
    ProcessBuffer --> EncodeScaled["Base64 encode JPEG"]
    EncodeRaw --> Return["Return image content"]
    EncodeScaled --> Return
```

The tool uses the `scale` property from `getScreenSize()` to determine downscaling factor. For example, if a device reports 1170x2532 with scale=3, the image is resized to 390px width (1170/3).

Sources: [src/png.ts:10-19](), [src/image-utils.ts:162-164]()

## PNG Validation

The `PNG` class provides lightweight PNG validation without external dependencies:

**Diagram: PNG Class Structure**
```mermaid
classDiagram
    class PNG {
        -buffer: Buffer
        +constructor(buffer: Buffer)
        +getDimensions() PngDimensions
    }
    
    class PngDimensions {
        <<interface>>
        +width: number
        +height: number
    }
    
    PNG --> PngDimensions : returns
```

### Validation Process

The PNG validation verifies file integrity by checking the PNG signature: [src/png.ts:11-14]()

| Offset | Field | Expected Value | Purpose |
|--------|-------|---------------|---------|
| 0-7 | PNG Signature | `[137, 80, 78, 71, 13, 10, 26, 10]` | File format validation |
| 16-19 | Width | 4-byte big-endian integer | Image width in pixels |
| 20-23 | Height | 4-byte big-endian integer | Image height in pixels |

The `getDimensions()` method throws an error if the PNG signature doesn't match, providing early detection of corrupted or invalid screenshot data. [src/png.ts:10-19]()

Sources: [src/png.ts:1-20]()

## Image Scaling and Optimization

When image scaling tools are available, screenshots are automatically compressed to reduce bandwidth:

**Diagram: Image Transformation Pipeline**
```mermaid
flowchart TD
    Buffer["PNG Buffer"] --> CreateImage["Image.fromBuffer(buffer)"]
    CreateImage --> ResizeOp["resize(targetWidth)"]
    ResizeOp --> JpegOp["jpeg({quality: 75})"]
    JpegOp --> ToBuffer["toBuffer()"]
    
    ToBuffer --> CheckSips{"isSipsInstalled()?"}
    CheckSips -->|Yes| TrySips["toBufferWithSips()"]
    CheckSips -->|No| TryMagick["toBufferWithImageMagick()"]
    
    TrySips --> SipsSuccess{"Success?"}
    SipsSuccess -->|No| TryMagick
    SipsSuccess -->|Yes| JpegBuffer["JPEG Buffer"]
    
    TryMagick --> MagickSuccess{"Success?"}
    MagickSuccess -->|Yes| JpegBuffer
    MagickSuccess -->|No| ThrowError["throw Error"]
```

### Processing Tools

| Tool | Platform | Command | Quality Control |
|------|----------|---------|-----------------|
| `sips` | macOS only | `/usr/bin/sips` | Mapped to low/normal/high/best |
| `magick` | Cross-platform | `magick` | Direct numeric quality (0-100) |

The system detects tool availability through `isSipsInstalled()` and `isImageMagickInstalled()`, with sips preferred on macOS for performance. [src/image-utils.ts:137-160]()

Sources: [src/image-utils.ts:33-48](), [src/image-utils.ts:66-102](), [src/image-utils.ts:104-114]()

### Quality Mapping for sips

The `qualityToSips()` method maps numeric JPEG quality to sips quality levels: [src/image-utils.ts:50-64]()

```
Quality >= 90 → "best"
Quality >= 75 → "high"  
Quality >= 50 → "normal"
Quality < 50  → "low"
```

Sources: [src/image-utils.ts:50-64]()

## ImageTransformer Implementation

The `ImageTransformer` class implements the fluent API for image processing:

**Diagram: ImageTransformer Methods**
```mermaid
classDiagram
    class ImageTransformer {
        -buffer: Buffer
        -newWidth: number
        -newFormat: "jpg"|"png"
        -jpegOptions: {quality: number}
        +resize(width: number) ImageTransformer
        +jpeg(options: {quality: number}) ImageTransformer
        +png() ImageTransformer
        +toBuffer() Buffer
        -toBufferWithSips() Buffer
        -toBufferWithImageMagick() Buffer
        -qualityToSips(quality: number) string
    }
    
    class Image {
        -buffer: Buffer
        +fromBuffer(buffer: Buffer)$ Image
        +resize(width: number) ImageTransformer
        +jpeg(options: {quality: number}) ImageTransformer
    }
    
    Image --> ImageTransformer : creates
```

The `toBuffer()` method orchestrates tool selection and fallback: [src/image-utils.ts:33-48]()

### Temporary File Handling (sips)

Since sips requires file I/O, the implementation uses secure temporary directories: [src/image-utils.ts:67-72]()

1. Create temp dir: `fs.mkdtempSync(path.join(os.tmpdir(), "image-"))`
2. Write input buffer to `input` file
3. Execute sips with output path
4. Read processed output file
5. Clean up temp directory (in `finally` block) [src/image-utils.ts:95-101]()

### ImageMagick stdin/stdout Processing

ImageMagick processes images via stdin/stdout, avoiding unnecessary file I/O: [src/image-utils.ts:104-114]()

```typescript
const magickArgs = ["-", "-resize", `${this.newWidth}x`, "-quality", `${this.jpegOptions.quality}`, `${this.newFormat}:-`];
const proc = spawnSync("magick", magickArgs, {
    maxBuffer: 8 * 1024 * 1024,
    input: this.buffer
});
return proc.stdout;
```

Sources: [src/image-utils.ts:9-48](), [src/image-utils.ts:66-102](), [src/image-utils.ts:104-114]()

## Error Handling and Recovery

The image processing system implements comprehensive error handling with graceful degradation:

### Error Categories

| Error Type | Cause | Recovery Strategy |
|------------|-------|------------------|
| Tool Unavailability | Neither sips nor ImageMagick installed | Throw descriptive error [src/image-utils.ts:46]() |
| Processing Failure | Tool execution failure | Attempt fallback tool [src/image-utils.ts:38]() |
| Invalid PNG | Malformed PNG signature | Throw validation error [src/png.ts:13]() |
| Buffer Issues | Memory or I/O problems | Cleanup temporary files [src/image-utils.ts:95-101]() |

Sources: [src/image-utils.ts:33-48](), [src/png.ts:11-14]()

---

# Page: Gesture Simulation

# Gesture Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)
- [src/mobile-device.ts](src/mobile-device.ts)
- [src/webdriver-agent.ts](src/webdriver-agent.ts)

</details>



This document describes how touch gestures (tap, double tap, long press, swipe) are simulated across Android, iOS, and abstraction layers in the `mobile-mcp` system. It covers the `Robot` interface contract, the platform-specific implementation strategies, and the technical details of ADB input commands versus the W3C WebDriver Actions API and `mobilecli` integration.

## Overview

The `mobile-mcp` system supports five core gesture types through the `Robot` interface [src/robot.ts:47-143]():

| Gesture Type | Method | Description |
|--------------|--------|-------------|
| Tap | `tap(x, y)` | Single touch at coordinates |
| Double Tap | `doubleTap(x, y)` | Two rapid taps at same location |
| Long Press | `longPress(x, y, duration)` | Sustained touch for specified duration |
| Direction Swipe | `swipe(direction)` | Full-screen gesture in specified direction |
| Coordinate Swipe | `swipeFromCoordinate(x, y, direction, distance?)` | Swipe starting from a specific point |

The implementation strategy differs across platforms:

- **Android**: Uses `adb shell input` commands with timing parameters [src/android.ts:202]().
- **iOS**: Uses W3C WebDriver Actions API via `WebDriverAgent` [src/webdriver-agent.ts:151-173]().
- **Mobile Device Abstraction**: Uses `mobilecli` binary commands like `io tap` and `io swipe` [src/mobile-device.ts:186-211]().

### Natural Language to Code Entity Space: Gesture Flow

The following diagram bridges the high-level intent to the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Natural Language Intent"
        Intent["'Swipe up on the screen'"]
    end
    
    subgraph "MCP Tool Layer"
        Tool["mobile_swipe_screen<br/>(mcp-server.ts)"]
    end
    
    subgraph "Robot Interface (Code Entity)"
        Robot["interface Robot<br/>(robot.ts)"]
        Swipe["swipe(direction: SwipeDirection)"]
    end
    
    subgraph "Platform Implementations"
        Android["class AndroidRobot<br/>(android.ts)"]
        IOS["class IosRobot / SimulatorRobot<br/>(ios.ts / simulator.ts)"]
        CLI["class MobileDevice<br/>(mobile-device.ts)"]
    end

    Intent --> Tool
    Tool --> Swipe
    Swipe --> Android
    Swipe --> IOS
    Swipe --> CLI
```
**Sources**: [src/robot.ts:47-143](), [src/android.ts:171-203](), [src/webdriver-agent.ts:302-370](), [src/mobile-device.ts:83-114]()

## Robot Interface Contract

The `Robot` interface defines the standard gesture methods that all platform implementations must provide [src/robot.ts:47-143](). All coordinates are in device pixels. Each method is asynchronous to accommodate network calls (for `WebDriverAgent`) or process execution (for `adb`).

**Sources**: [src/robot.ts:15-143]()

## Android Gesture Implementation

### ADB Input Commands
The `AndroidRobot` class uses the `adb shell input` command. The implementation wraps these through the `adb()` helper method [src/android.ts:80-85]().

#### Tap and Long Press
A simple tap sends an `input tap` command [src/android.ts:415](). A long press is simulated using an `input swipe` command with zero movement and a duration (defaulting to 500ms) [src/android.ts:418-421]().

#### Swipe Logic
The `swipe` method calculates start and end coordinates based on the screen size retrieved via `wm size` [src/android.ts:105-117]().
- **Up**: From 80% height to 20% height [src/android.ts:180-181]().
- **Down**: From 20% height to 80% height [src/android.ts:185-186]().
- **Duration**: Hardcoded to 1000ms for smooth scrolling [src/android.ts:202]().

**Sources**: [src/android.ts:80-238]()

## iOS Gesture Implementation via WebDriverAgent

### W3C WebDriver Actions API
The `WebDriverAgent` class implements gestures using the W3C WebDriver Actions API [src/webdriver-agent.ts:151](). This models touch as sequences of pointer events.

```mermaid
graph TD
    subgraph "WebDriverAgent.tap(x, y)"
        Move["type: 'pointerMove'<br/>duration: 0"]
        Down["type: 'pointerDown'<br/>button: 0"]
        Pause["type: 'pause'<br/>duration: 100"]
        Up["type: 'pointerUp'<br/>button: 0"]
        
        Move --> Down --> Pause --> Up
    end
```
**Sources**: [src/webdriver-agent.ts:158-171]()

### Session Lifecycle
All gestures on iOS utilize the `withinSession()` pattern [src/webdriver-agent.ts:71-77](), which creates a session, executes the gesture at the `/actions` endpoint, and then deletes the session to free resources.

### Swipe Implementation
iOS swipes also use a `pointerMove` with a `duration` of 1000ms to simulate the animated movement [src/webdriver-agent.ts:360](). After the action sequence, a `DELETE` request is sent to `${sessionUrl}/actions` to clear state [src/webdriver-agent.ts:369]().

**Sources**: [src/webdriver-agent.ts:71-77](), [src/webdriver-agent.ts:302-370]()

## Mobile Device Abstraction (mobilecli)

The `MobileDevice` class provides an abstraction layer that delegates gestures to the `mobilecli` binary [src/mobile-device.ts:62-221]().

### Command Mapping
| Robot Method | mobilecli Command | File Reference |
|--------------|-------------------|----------------|
| `tap(x, y)` | `io tap x,y` | [src/mobile-device.ts:186]() |
| `longPress(x, y, d)` | `io longpress x,y --duration d` | [src/mobile-device.ts:196]() |
| `swipe(...)` | `io swipe x0,y0,x1,y1` | [src/mobile-device.ts:113]() |
| `sendKeys(text)` | `io text text` | [src/mobile-device.ts:178]() |

### Abstraction Entity Map
This diagram shows how the `MobileDevice` class maps Robot interface calls to CLI arguments.

```mermaid
graph LR
    subgraph "MobileDevice Class"
        MD_Tap["tap(x, y)"]
        MD_Swipe["swipe(direction)"]
        MD_Run["runCommand(args)"]
    end

    subgraph "Mobilecli Binary"
        IO_Tap["io tap"]
        IO_Swipe["io swipe"]
    end

    MD_Tap --> MD_Run
    MD_Swipe --> MD_Run
    MD_Run -- "exec mobilecli" --> IO_Tap
    MD_Run -- "exec mobilecli" --> IO_Swipe
```
**Sources**: [src/mobile-device.ts:70-73](), [src/mobile-device.ts:185-187](), [src/mobile-device.ts:113]()

## Gesture Timing & Constants

| Platform | Swipe Duration | Tap Contact | Long Press Default |
|----------|----------------|-------------|--------------------|
| Android | 1000ms [src/android.ts:202]() | Instant | 500ms [src/android.ts:420]() |
| iOS (WDA) | 1000ms [src/webdriver-agent.ts:360]() | 100ms [src/webdriver-agent.ts:166]() | 500ms (passed) |
| MobileDevice | CLI-dependent | CLI-dependent | CLI-dependent |

**Sources**: [src/android.ts:414-427](), [src/webdriver-agent.ts:149-234](), [src/mobile-device.ts:196]()

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [server.json](server.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the `mobile-mcp` project. It covers the development environment setup, project structure, development workflow, testing strategy, and contribution process.

For detailed information about specific subsystems:
- Testing framework details: see [Testing Framework](#9.1)
- CI/CD pipeline configuration: see [CI/CD Pipeline](#9.2)  
- Package publishing process: see [Package Distribution](#9.3)
- Bug reporting and contribution guidelines: see [Contributing Guidelines](#9.4)

## Development Environment Setup

### Prerequisites

Before contributing, ensure you have the following tools installed:

| Tool | Version | Purpose |
|------|---------|---------|
| Node.js | v18+ (v22 recommended) | Runtime environment [package.json:11]() |
| npm | Latest | Package management |
| TypeScript | 5.8.2 | Language compiler [package.json:58]() |
| Java | 17 | Required for Android tools in CI [build.yml:27]() |
| Android Platform Tools | Latest | Android device interaction (ADB) |
| Xcode Tools | Latest | iOS simulator support (macOS only) |

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/mobile-next/mobile-mcp.git
cd mobile-mcp

# Install dependencies
npm install

# Build the project (compiles TS to lib/)
npm run build

# Run linting
npm run lint
```

**Sources**: [package.json:11-22](), [.github/workflows/build.yml:23-37]()

## Project Structure Overview

The `mobile-mcp` codebase is organized into a modular structure where core logic resides in the `src/` directory (compiled to `lib/` for distribution).

```mermaid
graph TB
    subgraph "Entry Points"
        IndexTS["index.ts<br/>Binary entry point"]
    end
    
    subgraph "Core Server Layer"
        ServerTS["server.ts<br/>MCPServer implementation"]
    end
    
    subgraph "Robot Interface Layer"
        RobotTS["robot.ts<br/>Robot interface"]
        AndroidTS["android.ts<br/>AndroidRobot"]
        IosSimTS["iphonesimulator.ts<br/>SimulatorRobot"]
        IosTS["ios.ts<br/>IosRobot"]
    end
    
    subgraph "Platform Integration"
        WDATS["wda.ts<br/>WebDriverAgent client"]
        SimctlTS["simctl.ts<br/>Simctl wrapper"]
        AndroidDevTS["android-device-manager.ts<br/>ADB wrapper"]
    end
    
    subgraph "Utilities"
        ImageTS["image.ts<br/>ImageTransformer"]
        ErrorsTS["errors.ts<br/>ActionableError"]
    end
    
    IndexTS --> ServerTS
    ServerTS --> RobotTS
    ServerTS --> AndroidTS
    ServerTS --> IosSimTS
    ServerTS --> IosTS
    
    AndroidTS --> AndroidDevTS
    IosSimTS --> SimctlTS
    IosSimTS --> WDATS
    IosTS --> WDATS
    
    ServerTS --> ErrorsTS
```

### Key Files and Their Roles

| File Path | Primary Responsibility | Key Entities |
|-----------|------------------------|-------------|
| `package.json` | Project metadata and scripts | `mcp-server-mobile` bin [package.json:62]() |
| `server.json` | MCP Registry configuration | `registryType: npm` [server.json:12]() |
| `eslint.config.mjs` | Linting rules | `baseRules` [eslint.config.mjs:12]() |
| `.github/workflows/build.yml` | CI/CD automation | `jobs: build` [build.yml:17]() |

**Sources**: [package.json:1-72](), [server.json:1-21](), [eslint.config.mjs:1-162]()

## Development Workflow

### Coding Standards

The project enforces strict linting using ESLint with TypeScript and Stylistic plugins. Key rules include:
- **Indentation**: Tabs [eslint.config.mjs:134]()
- **Quotes**: Double quotes [eslint.config.mjs:23]()
- **Semicolons**: Enforced [eslint.config.mjs:33]()
- **No Var**: Use `let` or `const` [eslint.config.mjs:60]()

### Development Commands

```bash
# Build TypeScript to lib/
npm run build

# Fix linting issues automatically
npm run fixlint

# Run tests with coverage (nyc)
npm run test

# Clean build artifacts
npm run clean
```

**Sources**: [package.json:14-22](), [eslint.config.mjs:12-146]()

## Testing Strategy

The project uses **Mocha** as the test runner and **ts-node** for executing TypeScript tests directly. Code coverage is tracked via **nyc**.

```mermaid
graph LR
    TestRunner["nyc mocha"] --> TSNode["ts-node/register"]
    TSNode --> TestFiles["test/*.ts"]
    TestFiles --> LibCode["src/*.ts"]
    LibCode --> Coverage["Coverage Report"]
```

**Test Execution**:
- Tests are located in the `test/` directory [package.json:18]().
- Execution requires `ts-node` to handle `.ts` files at runtime [package.json:57]().

For detailed testing patterns, see [Testing Framework](#9.1).

**Sources**: [package.json:18](), [package.json:45-57]()

## Build and Release Process

The project uses an automated CI/CD pipeline managed through GitHub Actions.

### CI/CD Pipeline

The `Build` workflow triggers on pushes to `main` and version tags [build.yml:7-11]().

1. **Audit & Lint**: Runs `npm audit` and `npm run lint` [build.yml:38-42]().
2. **Build**: Compiles the project [build.yml:52]().
3. **Publish (NPM)**: When a tag is pushed, it publishes to `@mobilenext/mobile-mcp` [build.yml:60]().
4. **Publish (MCP Registry)**: Updates `server.json` and uses `mcp-publisher` to register the server [build.yml:67-71]().

### Distribution Channels

| Channel | Identifier | Purpose |
|---------|------------|---------|
| **npm** | `@mobilenext/mobile-mcp` | Main package distribution [package.json:2]() |
| **MCP Registry** | `io.github.mobile-next/mobile-mcp` | Discovery for MCP clients [server.json:3]() |

For detailed CI/CD and publishing information, see [CI/CD Pipeline](#9.2) and [Package Distribution](#9.3).

**Sources**: [.github/workflows/build.yml:1-73](), [server.json:1-21]()

## Contributing Guidelines

### Reporting Issues

Bugs and feature requests should be reported on the GitHub Issues page: https://github.com/mobile-next/mobile-mcp/issues [package.json:69]().

### Pull Request Process

1. **Branch**: Create a feature branch from `main`.
2. **Develop**: Ensure code follows linting rules in `eslint.config.mjs`.
3. **Test**: Add Mocha tests in `test/` and ensure `npm test` passes.
4. **Submit**: Open a PR to `main`. CI will automatically run linting and build checks [build.yml:12-14]().

For full details on the contribution workflow, see [Contributing Guidelines](#9.4).

**Sources**: [.github/workflows/build.yml:12-14](), [package.json:6-9]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mocharc.yml](.mocharc.yml)
- [src/logger.ts](src/logger.ts)
- [test/png.ts](test/png.ts)

</details>



## Purpose and Scope

This document describes the testing infrastructure for the `mobile-mcp` codebase, including the test framework configuration, test organization, device availability detection, and common testing patterns. The test suite consists of integration tests that validate `Robot` implementations against real devices and simulators, as well as unit tests for utility modules.

---

## Test Framework Overview

The `mobile-mcp` project uses **Mocha** as its test framework with the Node.js native `assert` module for assertions. Tests are categorized into unit tests for utility logic and integration tests that interact with actual devices.

### Framework Configuration

The Mocha configuration is defined in [.mocharc.yml:1-1]().

| Setting | Value | Purpose |
| :--- | :--- | :--- |
| `timeout` | `60s` | Accommodates long-running device operations (app launching, WDA sessions). |

**Sources:** [.mocharc.yml:1-1]()

---

## Unit Testing Patterns

Unit tests validate internal logic without requiring external hardware or simulators. A primary example is the `PNG` utility testing.

### Data Flow: PNG Validation
The following diagram illustrates how the `test/png.ts` suite validates the `PNG` class implementation.

```mermaid
graph LR
    subgraph "test/png.ts"
        ValidBuffer["Base64 PNG String"]
        InvalidBuffer["Random String"]
        Test1["it: parse png"]
        Test2["it: detect invalid png"]
    end

    subgraph "src/png.ts"
        PNGClass["class PNG"]
        GetDim["getDimensions()"]
    end

    ValidBuffer --> Test1
    Test1 -->|"new PNG(buffer)"| PNGClass
    PNGClass --> GetDim
    GetDim -->|"returns {width: 1, height: 1}"| Test1

    InvalidBuffer --> Test2
    Test2 -->|"new PNG(buffer)"| PNGClass
    PNGClass --> GetDim
    GetDim -- "throws Error" --> Test2
```

**Implementation Details:**
- **Success Case**: Validates that a 1x1 pixel PNG buffer is correctly parsed [test/png.ts:6-11]().
- **Failure Case**: Validates that non-PNG data triggers an error when `getDimensions()` is called [test/png.ts:13-22]().

**Sources:** [test/png.ts:1-23](), [src/png.ts:1-50]()

---

## Integration Test Organization

Integration tests are organized by platform, with each test file corresponding to a specific `Robot` implementation or manager.

| Test File | Entity Under Test | Platform |
| :--- | :--- | :--- |
| `test/android.ts` | `AndroidRobot` | Android physical/virtual devices |
| `test/iphone-simulator.ts` | `Simctl` class | iOS Simulators |
| `test/png.ts` | `PNG` class | Utility (Cross-platform) |

### Device Availability Detection Pattern

To prevent failures in environments without attached hardware (like standard CI runners), integration tests implement a "skip if missing" pattern.

1.  **Detection**: The test file uses a manager (e.g., `AndroidDeviceManager` or `SimctlManager`) to list available devices.
2.  **Condition**: A boolean flag (e.g., `hasOneAndroidDevice`) is set based on the count.
3.  **Execution**: Each `it` block checks this flag and calls `this.skip()` if false.

**Sources:** [test/android.ts:6-15](), [test/iphone-simulator.ts:9-29]()

---

## Logging during Tests

The system uses a centralized logger defined in `src/logger.ts` to capture execution details. This is particularly useful for debugging long-running integration tests.

### Logger Implementation
The `writeLog` function handles output to both the console and an optional log file [src/logger.ts:3-13]().

- **Console**: Always outputs to `console.error` [src/logger.ts:12-12]().
- **File**: If the `LOG_FILE` environment variable is set, logs are appended to that path with an ISO timestamp [src/logger.ts:4-10]().

**Exported Functions:**
- `trace(message: string)`: Standard info/trace logging [src/logger.ts:15-17]().
- `error(message: string)`: Error level logging [src/logger.ts:19-21]().

**Sources:** [src/logger.ts:1-22]()

---

## Test Execution Flow

```mermaid
flowchart TD
    Start["npm test"] --> Mocha["Mocha Runner"]
    Mocha --> LoadConfig[".mocharc.yml"]
    
    subgraph "Unit Tests"
        PNGTest["test/png.ts"]
    end
    
    subgraph "Integration Tests"
        AndroidTest["test/android.ts"]
        iOSTest["test/iphone-simulator.ts"]
    end
    
    LoadConfig --> PNGTest
    LoadConfig --> AndroidTest
    LoadConfig --> iOSTest
    
    AndroidTest --> CheckAndroid{"Device connected?"}
    CheckAndroid -- No --> SkipA["this.skip()"]
    CheckAndroid -- Yes --> RunA["Execute AndroidRobot tests"]
    
    iOSTest --> CheckiOS{"Simulator booted?"}
    CheckiOS -- No --> SkipI["this.skip()"]
    CheckiOS -- Yes --> RunI["Execute Simctl tests"]
    
    RunA --> Logger["src/logger.ts"]
    RunI --> Logger
    Logger --> Console["console.error"]
    Logger --> File["LOG_FILE (optional)"]
```

**Sources:** [.mocharc.yml:1-1](), [src/logger.ts:1-22](), [test/android.ts:6-15](), [test/iphone-simulator.ts:9-29]()

---

## Running Tests

### Commands

```bash
# Run the full suite
npm test

# Run only unit tests
npx mocha test/png.ts

# Run with file logging enabled
LOG_FILE=./test-results.log npm test
```

### Environment Variables

| Variable | Description |
| :--- | :--- |
| `LOG_FILE` | Path to a file where logs should be appended [src/logger.ts:4-5](). |
| `ANDROID_HOME` | (Implicit) Required by ADB for Android integration tests. |

**Sources:** [src/logger.ts:4-10]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [eslint.config.mjs](eslint.config.mjs)
- [server.json](server.json)

</details>



This document covers the automated build, test, and deployment pipeline for the `mobile-mcp` project using GitHub Actions. The CI/CD system handles quality assurance, version management, and automated publishing to the npm registry and the GitHub MCP registry.

## Pipeline Overview

The CI/CD pipeline is implemented as a single GitHub Actions workflow defined in `.github/workflows/build.yml` [1-73](). It handles continuous integration (CI) for pull requests and continuous deployment (CD) for tagged releases.

### Pipeline Architecture

```mermaid
graph TD
    subgraph "Trigger Events"
        PR["Pull Request to main"]
        Push["Push to main"]
        Tag["Tag push (*.*.*)"]
    end
    
    subgraph "Build Environment Setup"
        Checkout["actions/checkout@v4"]
        Java["Setup Java 17 (Temurin)"]
        Node["Setup Node.js 22"]
    end
    
    subgraph "Quality Gates"
        Install["npm install"]
        Audit["npm audit --audit-level high"]
        Lint["npm run lint"]
    end
    
    subgraph "Build Process"
        Version["npm version (tags only)"]
        Build["npm run build"]
    end
    
    subgraph "Deployment"
        PublishNPM["npm publish"]
        PublishMCP["mcp-publisher publish"]
    end
    
    PR --> Checkout
    Push --> Checkout  
    Tag --> Checkout
    
    Checkout --> Java
    Java --> Node
    Node --> Install
    
    Install --> Audit
    Audit --> Lint
    Lint --> Version
    Version --> Build
    Build --> PublishNPM
    Build --> PublishMCP
```

Sources: [.github/workflows/build.yml:1-73]()

## Trigger Conditions

The pipeline activates under three scenarios defined in the `on` block:

| Trigger | Branches/Tags | Purpose |
|---------|---------------|---------|
| `push` | `main` branch | Continuous integration for the main branch |
| `push` | Tags matching `*.*.*` | Release deployment to registries |
| `pull_request` | `main` branch | Pre-merge validation for contributors |

The workflow uses the conditional `if: github.ref_type == 'tag'` to restrict deployment steps to formal releases.

Sources: [.github/workflows/build.yml:6-14](), [.github/workflows/build.yml:45](), [.github/workflows/build.yml:55]()

## Build Environment

### Runtime Requirements

The pipeline establishes a standardized environment on `ubuntu-latest` [18-18]():

1.  **Java 17 (Temurin)**: Required for Android-related tooling and SDK interactions [23-27]().
2.  **Node.js 22**: The primary runtime for the MCP server and build scripts, utilizing `cache: 'npm'` for faster subsequent runs [29-33]().
3.  **Homebrew**: Installed on the runner to provide `mcp-publisher` for MCP registry integration [65-67]().

Sources: [.github/workflows/build.yml:18-33](), [.github/workflows/build.yml:65-67]()

## Quality Gates

### Security and Code Quality Checks

The pipeline enforces strict quality standards before any build or publish occurs:

-   **Dependency Audit**: Runs `npm audit --audit-level high --omit dev` to block builds with known high-severity vulnerabilities in production dependencies [38-39]().
-   **Linting**: Executes `npm run lint` [42-42](). This utilizes the configuration in `eslint.config.mjs` which enforces rules such as `no-var` [60-60](), `prefer-const` [55-55](), and specific TypeScript rules like `@typescript-eslint/no-unused-vars` [13-16]().
-   **Compilation**: Runs `npm run build` to ensure TypeScript code compiles correctly [51-52]().

Sources: [.github/workflows/build.yml:38-52](), [eslint.config.mjs:1-162]()

## Release and Publishing

When a Git tag is pushed, the pipeline performs a multi-stage publishing process.

### 1. Version Synchronization
The pipeline updates the `package.json` version to match the Git tag using `npm version "${{ github.ref_name }}" --no-git-tag-version` [46-47](). It then runs `npm update` to ensure the lockfile is synchronized [48-48]().

### 2. NPM Registry Deployment
The package is published to the npm registry under the `@mobilenext/mobile-mcp` identifier [server.json:14-14]().
-   **Authentication**: Uses a secret `NPM_AUTH_TOKEN` [57-57]().
-   **Mechanism**: Configures `~/.npmrc` dynamically before running `npm publish` [59-60]().

### 3. MCP Registry Deployment
The server is also published to the GitHub MCP registry using the `mcp-publisher` tool [67-71]().
-   **Template Patching**: The pipeline uses `sed` to replace the `{{VERSION}}` placeholder in `server.json` with the actual Git tag name [70-70]().
-   **Metadata**: `server.json` defines the server as `io.github.mobile-next/mobile-mcp` and specifies `stdio` as the default transport [server.json:3-18]().
-   **Authentication**: Uses GitHub OIDC via `mcp-publisher login github-oidc` [68-68]().

Sources: [.github/workflows/build.yml:44-72](), [server.json:1-21]()

## Data Flow: Tag to Registry

The following diagram illustrates how version information flows from the Git tag into the final published artifacts.

```mermaid
graph LR
    subgraph "Git Space"
        Tag["Git Tag: v1.0.5"]
    end
    
    subgraph "Build Logic"
        Ref["github.ref_name"]
        NPMPatch["npm version ref_name"]
        SedPatch["sed 's/{{VERSION}}/ref_name/'"]
    end
    
    subgraph "Code Entities"
        PkgJson["package.json"]
        SrvJson["server.json"]
    end
    
    subgraph "Registries"
        NPM["npmjs.org"]
        MCP["GitHub MCP Registry"]
    end
    
    Tag --> Ref
    Ref --> NPMPatch
    Ref --> SedPatch
    
    NPMPatch --> PkgJson
    SedPatch --> SrvJson
    
    PkgJson --> NPM
    SrvJson --> MCP
```

Sources: [.github/workflows/build.yml:44-72](), [server.json:9-15]()

## Pipeline Permissions

The workflow requires specific permissions to interact with GitHub and external registries:
-   `id-token: write`: Required for GitHub OIDC authentication when logging into the MCP publisher [3-3](), [68-68]().
-   `contents: write`: Required to allow the workflow to perform checkouts and potentially modify files during the build process [4-4]().

Sources: [.github/workflows/build.yml:2-4]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.npmignore](.npmignore)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [server.json](server.json)

</details>



This document details the distribution infrastructure for the `mobile-mcp` project, including npm package publishing, Model Context Protocol (MCP) registry integration, versioning strategy, and the automated release process. The project is distributed through two primary channels: npm for package installation and the GitHub MCP Registry for client discovery and configuration.

## Package Configuration

The `mobile-mcp` project is distributed as a scoped npm package under the `@mobilenext` organization. It defines two distinct identifiers to satisfy both npm and MCP ecosystem requirements.

| Property | Value | Description |
|----------|-------|-------------|
| **npm Name** | `@mobilenext/mobile-mcp` | Scoped package identifier for the npm registry [package.json:2]() |
| **MCP Name** | `io.github.mobile-next/mobile-mcp` | Reverse-domain identifier used for MCP discovery [package.json:3]() |
| **Version** | `0.0.1` | Semantic versioning (placeholder in source, updated on release) [package.json:4]() |
| **License** | `Apache-2.0` | Open source license [package.json:13]() |
| **Binary** | `mcp-server-mobile` | CLI executable exposed globally via `lib/index.js` [package.json:62]() |
| **Node Req** | `>=18` | Minimum Node.js version requirement [package.json:11]() |

### Dual Registry Distribution
The following diagram illustrates how the source code flows from the GitHub repository into the two distribution registries.

**Registry Distribution Flow**
```mermaid
graph TB
    Source["GitHub Repository<br/>mobile-next/mobile-mcp"]
    
    subgraph "CI/CD Pipeline (.github/workflows/build.yml)"
        Tag["Git Tag Push<br/>*.*.*"]
        Build["Build Step<br/>npm run build"]
        Version["Update Version<br/>npm version tag"]
    end
    
    subgraph "Registries"
        NPM["npm Registry<br/>@mobilenext/mobile-mcp"]
        MCP["GitHub MCP Registry<br/>server.json"]
    end
    
    Source --> Tag
    Tag --> Version
    Version --> Build
    Build --> NPM
    Build --> MCP
    
    subgraph "Consumers"
        Users["Developers<br/>(npm install)"]
        Clients["MCP Clients<br/>(Claude, Cursor, etc.)"]
    end
    
    NPM --> Users
    MCP --> Clients
    Clients -.->|Executes| NPM
```
Sources: [package.json:2-4](), [.github/workflows/build.yml:10-11](), [server.json:3]()

## MCP Registry Integration

The MCP registry uses a `server.json` file to provide discovery metadata. This file allows MCP clients (like Claude Desktop or IDE extensions) to automatically configure the server.

### server.json Structure
The `server.json` file follows the MCP server schema and maps the registry entry to the underlying npm package.

| Field | Description | Source |
|-------|-------------|--------|
| `name` | The MCP-specific identifier: `io.github.mobile-next/mobile-mcp` | [server.json:3]() |
| `version` | Templated field `{{VERSION}}` replaced during CI/CD | [server.json:9]() |
| `registryType` | Set to `npm` to indicate the installation source | [server.json:12]() |
| `identifier` | Points to the npm package `@mobilenext/mobile-mcp` | [server.json:14]() |
| `transport` | Defines `stdio` as the primary communication method | [server.json:17]() |

**MCP Metadata Mapping**
```mermaid
classDiagram
    class ServerJSON {
        +String name: "io.github.mobile-next/mobile-mcp"
        +String version: "{{VERSION}}"
        +Object repository
    }
    class PackageConfig {
        +String registryType: "npm"
        +String identifier: "@mobilenext/mobile-mcp"
        +Object transport
    }
    ServerJSON "1" -- "1" PackageConfig : packages[]
```
Sources: [server.json:1-21]()

## Automated Publishing Process

The publishing process is fully automated via GitHub Actions in `.github/workflows/build.yml`. It triggers specifically when a semantic version tag (e.g., `v1.0.0`) is pushed to the repository.

### Release Workflow Steps
1.  **Version Synchronization**: The workflow runs `npm version` using the git tag name to update `package.json` without creating a new git commit [ .github/workflows/build.yml:47]().
2.  **Build**: Executes `npm run build`, which runs the TypeScript compiler (`tsc`) and ensures the entry point is executable via `chmod +x` [package.json:15]().
3.  **npm Publish**: Authenticates using `NPM_AUTH_TOKEN` and pushes the contents of the `lib` directory to the npm registry [ .github/workflows/build.yml:54-60]().
4.  **MCP Registry Update**: 
    *   Installs `mcp-publisher` via Homebrew [ .github/workflows/build.yml:67]().
    *   Patches `server.json` by replacing the `{{VERSION}}` placeholder with the actual tag [ .github/workflows/build.yml:70]().
    *   Publishes the metadata to the GitHub MCP Registry [ .github/workflows/build.yml:71]().

Sources: [.github/workflows/build.yml:44-72](), [package.json:15]()

## File Distribution Strategy

To keep the package lightweight, the project uses a whitelist approach for included files. Only the compiled assets and necessary metadata are shipped to users.

### Included Files
*   **`lib/`**: Contains the compiled JavaScript and the entry point `index.js` [package.json:24]().
*   **`package.json`**: Package metadata and dependency tree.
*   **`README.md` & `LICENSE`**: Documentation and legal requirements (explicitly allowed in `.npmignore`) [.npmignore:2-3]().

### Excluded Files
The `.npmignore` file uses a "deny-all" pattern `**/*` and then selectively re-includes only what is necessary for the runtime [.npmignore:1-6](). This ensures that source TypeScript files (`src/`), test suites (`test/`), and configuration files (`tsconfig.json`, `eslint.config.mjs`) are not distributed.

**Build Artifact Flow**
```mermaid
graph LR
    subgraph "Development (Source)"
        TS["src/*.ts"]
        Tests["test/*.ts"]
        Cfg["eslint.config.mjs"]
    end
    
    subgraph "Build (npm run build)"
        TSC["tsc compiler"]
    end
    
    subgraph "Distribution (npm publish)"
        Lib["lib/*.js"]
        Bin["lib/index.js (chmod +x)"]
        Pkg["package.json"]
    end
    
    TS --> TSC
    TSC --> Lib
    TSC --> Bin
    Pkg --> Lib
```
Sources: [package.json:23-25](), [.npmignore:1-6](), [package.json:15]()

## Dependency Management

The project distinguishes between dependencies required at runtime and those used only for development.

### Runtime Dependencies
These are installed when a user runs `npm install @mobilenext/mobile-mcp`.

| Dependency | Purpose |
|------------|---------|
| `@modelcontextprotocol/sdk` | Core MCP server/client implementation [package.json:27]() |
| `commander` | CLI argument parsing for the `mcp-server-mobile` binary [package.json:29]() |
| `express` | Supports the SSE (Server-Sent Events) transport mode [package.json:30]() |
| `fast-xml-parser` | Parses Android UIAutomator XML dumps [package.json:31]() |
| `zod` / `zod-to-json-schema` | Validates tool inputs and generates MCP-compatible schemas [package.json:33-34]() |

### Optional Dependencies
*   **`@mobilenext/mobilecli`**: This contains platform-specific binaries for interacting with mobile devices. It is marked as an optional dependency to allow the server to run even if binary installation fails in certain restricted environments [package.json:37]().

### Development Dependencies
Used for building, testing, and linting. Key tools include:
*   **TypeScript**: `5.8.2` for type-safe development [package.json:58]().
*   **ESLint**: Configured via `eslint.config.mjs` with plugins for TypeScript and coding style [eslint.config.mjs:1-12]().
*   **Mocha/NYC**: Used for running tests and measuring code coverage [package.json:55-56]().

Sources: [package.json:26-59](), [eslint.config.mjs:1-12]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.gitignore](.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [SECURITY.md](SECURITY.md)

</details>



This document outlines the processes and standards for contributing to the `mobile-mcp` project, including how to report bugs, submit security vulnerabilities, and contribute code changes.

## Overview

The `mobile-mcp` project welcomes contributions from the community. Contributions can take several forms:

- **Bug reports** for issues with device support, tool functionality, or client integrations.
- **Security vulnerability reports** for security-sensitive issues.
- **Code contributions** including bug fixes, new features, or platform support improvements.
- **Documentation improvements** for README, wiki, or inline code documentation.

## Bug Reporting Process

### Using the Bug Report Template

All bug reports should be submitted through GitHub Issues using the provided bug report template located at [.github/ISSUE_TEMPLATE/bug_report.md:1-31](). The template ensures consistent information collection for effective troubleshooting.

**Bug Report Information Flow**

```mermaid
flowchart TB
    User["Contributor Encounters Bug"]
    Template["GitHub Issue Template<br/>.github/ISSUE_TEMPLATE/bug_report.md"]
    
    User -->|"Creates new issue"| Template
    
    Template --> Config["Configuration Section"]
    Template --> Repro["Reproduction Steps"]
    Template --> Expected["Expected Behavior"]
    Template --> Screenshots["Screenshots (optional)"]
    
    Config --> Agent["Agent field<br/>Claude Desktop, Cursor, etc"]
    Config --> OS["OS field<br/>Mac, Linux, Windows"]
    Config --> Device["Device field<br/>Android, iOS, iOS Simulator"]
    Config --> Version["Device version field<br/>e.g., 18.3.2"]
    Config --> Model["Device model field<br/>e.g., Samsung Galaxy S25"]
    
    Repro --> Steps["Numbered steps with<br/>prompts and actions"]
    
    Agent -.->|"Maps to client integrations"| MCPClients["MCP Clients"]
    Device -.->|"Maps to Robot implementations"| RobotClasses["AndroidRobot<br/>IosRobot<br/>Simctl"]
```

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.md:1-31]()

### Required Information

The bug report template requires specific fields to enable effective debugging:

| Field | Purpose | Example Values |
|-------|---------|----------------|
| **Agent** | Identifies which MCP client is being used | Claude Desktop, Cursor, Cline |
| **OS** | Operating system context for platform tools | Mac, Linux, Windows |
| **Device used** | Target device type | Android, iOS, iOS Simulator |
| **Device version** | OS version on device | 18.3.2, Android 14 |
| **Device model** | Specific hardware model | Samsung Galaxy S25, iPhone 15 Pro |

**Sources**: [.github/ISSUE_TEMPLATE/bug_report.md:13-19]()

## Security Vulnerability Reporting

### Private Disclosure Process

Security vulnerabilities must **not** be reported through public GitHub Issues. The project uses a private disclosure process via Slack to protect users.

**Security Reporting Workflow**

```mermaid
flowchart LR
    Discover["Security Vulnerability<br/>Discovered"]
    Join["Join Slack Community<br/>mobilenexthq.com/join-slack"]
    DM["Direct Message<br/>to Moderators"]
    Response["Security Team<br/>Response"]
    
    Discover --> Join
    Join --> DM
    DM --> Details["Provide vulnerability<br/>details privately"]
    Details --> Response
```

**Sources**: [SECURITY.md:11-15]()

### Security Policy Details

The security policy defined in `SECURITY.md` specifies:

- **Supported Versions**: All versions of this project are currently supported with security updates [SECURITY.md:3-9]().
- **Reporting Method**: Join the Slack channel at `http://mobilenexthq.com/join-slack` and DM moderators [SECURITY.md:13]().
- **Commitment**: The team takes all reports seriously and responds as quickly as possible [SECURITY.md:15]().

**Sources**: [SECURITY.md:1-17]()

## Code Contribution Workflow

### Development Setup

The project uses TypeScript and manages dependencies via `npm`. Build artifacts and environment-specific files are excluded via `.gitignore`.

**Project Structure and Exclusions**

| Pattern | Reason for Exclusion |
|---------|--------------------|
| `node_modules` | Managed by `npm install` [.gitignore:2-2]() |
| `lib` | Compiled JavaScript output from `tsc` [.gitignore:3-3]() |
| `.nyc_output` | Code coverage data from tests [.gitignore:4-4]() |
| `.vscode` | Local editor configuration [.gitignore:5-5]() |

**Sources**: [.gitignore:1-5]()

### Pre-commit Hooks

The project utilizes `husky` to enforce code quality before commits are finalized. The pre-commit hook automatically runs the linter to ensure style consistency.

- **Hook Location**: `.husky/pre-commit`
- **Action**: Runs `npm run lint` [.husky/pre-commit:1-1]()

**Sources**: [.husky/pre-commit:1-2]()

### Development Standards

When contributing code, adhere to the following technical requirements:

1.  **TypeScript**: All new code must be written in TypeScript.
2.  **Linting**: Code must pass `npm run lint` checks as enforced by the pre-commit hook [.husky/pre-commit:1-1]().
3.  **Build**: Ensure the project compiles successfully using `npm run build`.
4.  **Testing**: New features or bug fixes should include corresponding tests in the `test/` directory.

### Code Entity Mapping

When implementing new features, ensure they align with the existing architectural patterns:

```mermaid
classDiagram
    class Robot {
        <<interface>>
        +listApps()
        +launchApp(bundleId)
        +tap(x, y)
    }
    class AndroidRobot {
        +adb: string
    }
    class IosRobot {
        +goIos: string
    }
    class Simctl {
        +xcrun: string
    }
    Robot <|-- AndroidRobot
    Robot <|-- IosRobot
    Robot <|-- Simctl
    
    style Robot stroke-dasharray: 5 5
```

**Sources**: Based on project architecture and file structure.

## Pull Request Guidelines

### PR Submission Checklist

Before submitting a pull request, ensure:

- [ ] Code compiles without TypeScript errors (`npm run build`).
- [ ] Linter passes (`npm run lint`) via husky [.husky/pre-commit:1-1]().
- [ ] All tests pass locally.
- [ ] New functionality includes test coverage.
- [ ] Commit messages are descriptive.

### Review Process

1.  **Automated Checks**: GitHub Actions will run builds and tests.
2.  **Code Review**: Maintainers will review the logic, type safety, and architectural fit.
3.  **Feedback**: Address any requested changes in the same branch.
4.  **Merge**: Once approved, the PR will be merged into the `main` branch.

**Sources**: [.husky/pre-commit:1-2](), [.gitignore:1-5]()

---

# Page: Supporting Utilities

# Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/image-utils.ts](src/image-utils.ts)
- [src/mobilecli.ts](src/mobilecli.ts)
- [src/png.ts](src/png.ts)
- [test/mobilecli.test.ts](test/mobilecli.test.ts)

</details>



This page documents the utility systems that provide essential infrastructure for the Mobile MCP server. These utilities handle specialized tasks such as image manipulation, PNG metadata parsing, and integration with the `mobilecli` binary for device management and fleet operations.

## Image Processing Utilities

The system provides a robust image processing pipeline to handle screenshots from various mobile devices. This includes resizing, format conversion (PNG to JPEG), and quality adjustment to optimize payload sizes for MCP clients.

### Image Transformation Pipeline

The `ImageTransformer` class implements a fluent interface for defining image operations. It abstracts the underlying system tools, prioritizing `sips` on macOS and falling back to `ImageMagick` (`magick`) on other platforms.

```mermaid
graph TD
    subgraph "Code Entity Space"
        IMG["Image class"]
        TR["ImageTransformer class"]
        SIPS["toBufferWithSips()"]
        IM["toBufferWithImageMagick()"]
    end

    subgraph "Natural Language Space"
        Input["Raw Screenshot Buffer"]
        Resize["Resize Width"]
        Format["Convert to JPEG/PNG"]
        Output["Processed Buffer"]
    end

    Input --> IMG
    IMG -- "resize()" --> TR
    IMG -- "jpeg()" --> TR
    TR -- "toBuffer()" --> SIPS
    TR -- "toBuffer()" --> IM
    SIPS -- "/usr/bin/sips" --> Output
    IM -- "magick" --> Output
```
**Image Processing Flow**

Sources: [src/image-utils.ts:9-48](), [src/image-utils.ts:117-131]()

### Key Components

| Class/Function | Purpose | Source |
|:---|:---|:---|
| `ImageTransformer` | Handles resizing and format conversion logic. | [src/image-utils.ts:9]() |
| `PNG` | Extracts `width` and `height` from PNG IHDR chunks without full decoding. | [src/png.ts:6-20]() |
| `isScalingAvailable` | Checks for presence of `sips` or `magick` binaries. | [src/image-utils.ts:162-164]() |
| `qualityToSips` | Maps numeric quality (0-100) to `sips` discrete levels (low, normal, high, best). | [src/image-utils.ts:50-64]() |

For detailed implementation of scaling and conversion, see [Image Processing Utilities](#10.1).

## mobilecli Integration

The `Mobilecli` class acts as a bridge between the TypeScript codebase and the `mobilecli` Go binary. It manages binary location resolution, command execution, and structured data parsing for device discovery and fleet management.

### Binary Resolution Logic

The system automatically locates the correct `mobilecli` binary based on the host operating system and architecture (e.g., `mobilecli-darwin-arm64` or `mobilecli-linux-amd64`).

```mermaid
graph LR
    subgraph "Resolution Strategy"
        Env["Check MOBILECLI_PATH"]
        NodeMod["Search node_modules/@mobilenext/mobilecli/bin"]
        Parent["Search ../node_modules/..."]
    end

    subgraph "Binary Targets"
        Win["mobilecli-windows-amd64.exe"]
        Mac["mobilecli-darwin-arm64"]
        Lin["mobilecli-linux-amd64"]
    end

    Env -->|Found| Success["Return Path"]
    Env -->|Missing| NodeMod
    NodeMod -->|Found| Success
    NodeMod -->|Missing| Parent
    Parent -->|Found| Success
    Parent -->|Missing| Error["Throw Error"]
```
**Mobilecli Binary Discovery**

Sources: [src/mobilecli.ts:60-99]()

### Fleet and Device Management

The utility provides high-level wrappers for common CLI operations:

*   **Device Discovery**: `getDevices(options)` executes `mobilecli devices` and returns a typed `MobilecliDevicesResponse` [src/mobilecli.ts:126-153]().
*   **Fleet Operations**: Supports `fleetAllocate`, `fleetRelease`, and `fleetListDevices` for managing remote device pools [src/mobilecli.ts:114-124]().
*   **Execution Wrappers**: Provides `executeCommand` (string output), `executeCommandBuffer` (binary output), and `spawnCommand` (streaming) [src/mobilecli.ts:39-58]().

For details on environment configuration and fleet management, see [mobilecli Integration](#10.2).

## Logging & Build System

The project uses a standard TypeScript build pipeline and a lightweight logging utility.

### Logger
The logger in `src/logger.ts` supports both `console.error` and file-based logging via the `LOG_FILE` environment variable. It provides `trace` and `error` levels with ISO timestamps.

### Build Configuration
The system is built using `tsc`, targeting Node.js >= 18. The primary entry point for the MCP server is defined in `package.json` as the `mcp-server-mobile` binary.

| Feature | Details | Source |
|:---|:---|:---|
| **Build Script** | `tsc && chmod +x lib/index.js` | [package.json:14]() |
| **Main Binary** | `lib/index.js` | [package.json:22]() |
| **Dependencies** | `@modelcontextprotocol/sdk`, `fast-xml-parser` | [package.json:24-28]() |

Sources: [package.json:1-60]()

---

# Page: Image Processing Utilities

# Image Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/image-utils.ts](src/image-utils.ts)
- [src/png.ts](src/png.ts)

</details>



This document covers the image processing utilities that support mobile device automation within the Mobile MCP system. These utilities provide screenshot manipulation, format conversion, and image dimension extraction capabilities required for mobile testing and automation workflows.

The image processing system consists of two main components: the `ImageTransformer` class for image scaling and format conversion, and the `PNG` class for extracting metadata from PNG files.

## Architecture Overview

The image processing utilities are designed with a fallback architecture that prioritizes native macOS tools while providing cross-platform compatibility through ImageMagick.

### Image Processing Component Architecture

```mermaid
graph TD
    subgraph "Public API"
        Image["class Image"]
        ImageTransformer["class ImageTransformer"]
        PNG_Class["class PNG"]
    end

    subgraph "Transformation Logic"
        resize["resize(width)"]
        jpeg["jpeg(options)"]
        png["png()"]
        toBuffer["toBuffer()"]
    end

    subgraph "Platform Backends"
        Sips["/usr/bin/sips"]
        Magick["magick"]
    end

    Image -->|creates| ImageTransformer
    ImageTransformer --> resize
    ImageTransformer --> jpeg
    ImageTransformer --> png
    ImageTransformer --> toBuffer
    
    toBuffer -->|"1. check"| isSips["isSipsInstalled()"]
    isSips -->|true| toBufferWithSips["toBufferWithSips()"]
    isSips -->|false| isMagick["isImageMagickInstalled()"]
    isMagick -->|true| toBufferWithImageMagick["toBufferWithImageMagick()"]
    
    toBufferWithSips --> Sips
    toBufferWithImageMagick --> Magick
    
    PNG_Class -->|"readUInt32BE"| getDimensions["getDimensions()"]
```

Sources: [src/image-utils.ts:9-48](), [src/png.ts:6-20]()

## ImageTransformer System

The `ImageTransformer` class provides a fluent API for image manipulation operations, primarily focused on resizing and format conversion needed for mobile automation.

### Core Transformation Pipeline

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Image as "src/image-utils.ts: Image"
    participant Transformer as "src/image-utils.ts: ImageTransformer"
    participant Backend as "External Binary (sips/magick)"
    
    Client->>Image: "fromBuffer(buffer)"
    Note over Image: [src/image-utils.ts:120-122]
    Image->>Transformer: "new ImageTransformer(buffer)"
    Client->>Transformer: "resize(width)"
    Client->>Transformer: "jpeg({quality: 75})"
    Client->>Transformer: "toBuffer()"
    
    Transformer->>Transformer: "isSipsInstalled()"
    alt "isDarwin() && /usr/bin/sips exists"
        Transformer->>Backend: "toBufferWithSips()"
        Note over Transformer, Backend: [src/image-utils.ts:66-102]
    else "Sips Unavailable"
        Transformer->>Backend: "toBufferWithImageMagick()"
        Note over Transformer, Backend: [src/image-utils.ts:104-114]
    end
    
    Backend->>Client: "Buffer (stdout or file read)"
```

Sources: [src/image-utils.ts:9-131](), [src/image-utils.ts:137-148]()

### Key Classes and Methods

| Class | Method | Purpose |
|-------|--------|---------|
| `Image` | `fromBuffer(buffer: Buffer)` | Factory method to create Image instance [src/image-utils.ts:120-122]() |
| `ImageTransformer` | `resize(width: number)` | Set target width for scaling [src/image-utils.ts:17-20]() |
| `ImageTransformer` | `jpeg(options: {quality: number})` | Convert to JPEG with quality setting [src/image-utils.ts:22-26]() |
| `ImageTransformer` | `png()` | Convert to PNG format [src/image-utils.ts:28-31]() |
| `ImageTransformer` | `toBuffer()` | Execute transformation and return Buffer [src/image-utils.ts:33-48]() |

The transformer uses a builder pattern allowing method chaining. It defaults to PNG format if not specified [src/image-utils.ts:12]().

## Backend Detection and Fallback

The system implements a robust fallback mechanism between native macOS `sips` and cross-platform ImageMagick `magick`.

### Detection Functions

| Function | Platform | Purpose |
|----------|----------|---------|
| `isSipsInstalled()` | macOS only | Checks for `/usr/bin/sips` availability [src/image-utils.ts:137-148]() |
| `isImageMagickInstalled()` | Cross-platform | Verifies ImageMagick `magick` command via `--version` [src/image-utils.ts:150-160]() |
| `isScalingAvailable()` | Cross-platform | Returns true if either backend is available [src/image-utils.ts:162-164]() |

### Sips Implementation

The Sips backend (`toBufferWithSips`) uses temporary files and the native macOS image processing tool:

- Creates a temporary directory using `fs.mkdtempSync` [src/image-utils.ts:67]().
- Maps JPEG quality numbers (0-100) to Sips quality descriptors: `low`, `normal`, `high`, or `best` [src/image-utils.ts:50-64]().
- Executes `/usr/bin/sips` with the `-Z` flag for aspect-ratio-preserving resizing [src/image-utils.ts:79-84]().
- Synchronously reads the output file and cleans up the temporary directory [src/image-utils.ts:92-97]().

### ImageMagick Implementation

The ImageMagick backend (`toBufferWithImageMagick`) uses stdin/stdout for more efficient processing:

- Processes images entirely in memory using pipes via `spawnSync` [src/image-utils.ts:108-111]().
- Uses the `-resize` argument with the `${width}x` syntax to maintain aspect ratio [src/image-utils.ts:105]().
- Reads the resulting buffer directly from `proc.stdout` [src/image-utils.ts:113]().

Sources: [src/image-utils.ts:33-114](), [src/image-utils.ts:133-164]()

## PNG Parser

The `PNG` class provides lightweight PNG file parsing for dimension extraction without requiring external dependencies or heavy libraries.

### PNG Processing Flow

```mermaid
graph LR
    Buffer["Buffer"] --> PNG["src/png.ts: PNG"]
    PNG --> getDimensions["getDimensions()"]
    getDimensions --> validateSignature["Validate [137, 80, 78, 71, 13, 10, 26, 10]"]
    validateSignature -->|Valid| extractDimensions["readUInt32BE(16) & readUInt32BE(20)"]
    validateSignature -->|Invalid| Error["Throw 'Not a valid PNG file'"]
    extractDimensions --> PngDimensions["PngDimensions {width, height}"]
```

Sources: [src/png.ts:6-20]()

### Implementation Details

The PNG parser implements a minimal PNG file format reader:

- **Signature Validation**: Validates the standard 8-byte PNG signature [src/png.ts:11-14]().
- **IHDR Chunk Access**: In a standard PNG, the IHDR chunk starts at byte 12. The width and height are 4-byte big-endian integers located at offsets 16 and 20 respectively [src/png.ts:16-17]().
- **Data Structure**: Returns a `PngDimensions` object containing `width` and `height` [src/png.ts:1-4]().

Sources: [src/png.ts:1-21]()

## Integration with Mobile Automation

These image processing utilities integrate with the broader mobile automation system to support:

- **Screenshot Processing**: Resize and compress screenshots from mobile devices (Android ADB or iOS WDA) for efficient transmission.
- **Format Standardization**: Convert device-specific image formats to standardized PNG or JPEG for AI client consumption.
- **Bandwidth Optimization**: Reduce image file sizes for MCP transport protocols (Stdio/SSE) by applying JPEG compression [src/image-utils.ts:22-26]().
- **Cross-Platform Consistency**: Ensure consistent image processing across macOS (via `sips`) and Linux/Windows (via `magick`).

Sources: [src/image-utils.ts:1-165]()

---

# Page: mobilecli Integration

# mobilecli Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mobile-device.ts](src/mobile-device.ts)
- [src/mobilecli.ts](src/mobilecli.ts)
- [test/mobilecli.test.ts](test/mobilecli.test.ts)

</details>



This document describes the `mobilecli` integration system, which provides a unified interface for device management, fleet allocation, and cross-platform mobile automation. The `mobilecli` binary is a compiled executable distributed via the `@mobilenext/mobilecli` package, designed to consolidate functionality across Android and iOS platforms into a single, consistent command-line tool.

---

## Purpose and Scope

The `mobilecli` integration consists of the `Mobilecli` utility class and the `MobileDevice` robot implementation. Together, they provide:
- **Binary Resolution**: Automatic discovery of platform-specific binaries (macOS, Linux, Windows).
- **Fleet Management**: Capabilities to list, allocate, and release devices from a managed pool.
- **Device Abstraction**: A unified `Robot` interface implementation (`MobileDevice`) that translates high-level actions into `mobilecli` commands.
- **Cross-Platform Consistency**: Identical command structures for screenshots, UI dumping, and input simulation across iOS and Android.

**Sources**: [src/mobilecli.ts:27-30](), [src/mobile-device.ts:62-68]()

---

## Binary Path Resolution System

The `Mobilecli` class handles the location and execution of the underlying binary. It implements a multi-tier resolution strategy to ensure the tool works in various deployment environments.

### Path Resolution Architecture

```mermaid
flowchart TD
    getMobilecliPath["Mobilecli.getMobilecliPath()"]
    
    CheckEnv{"MOBILECLI_PATH<br/>env var set?"}
    ReturnEnv["Return<br/>process.env.MOBILECLI_PATH"]
    
    DetectPlatform["Detect platform/arch<br/>process.platform & arch"]
    
    BinaryName["Construct binaryName:<br/>mobilecli-{platform}-{arch}{ext}"]
    
    FindNodeModules["Parse __filename<br/>Find last node_modules"]
    
    CheckInNodeModules{"Inside<br/>node_modules?"}
    
    BuildPath1["Path: node_modules/@mobilenext/mobilecli/bin/{binary}"]
    CheckExists1{"existsSync()?"}
    
    BuildPath2["Path: ../node_modules/@mobilenext/mobilecli/bin/{binary}"]
    CheckExists2{"existsSync()?"}
    
    ThrowError["throw Error<br/>'Could not find mobilecli binary'"]
    
    getMobilecliPath --> CheckEnv
    CheckEnv -->|Yes| ReturnEnv
    CheckEnv -->|No| DetectPlatform
    
    DetectPlatform --> BinaryName
    BinaryName --> FindNodeModules
    FindNodeModules --> CheckInNodeModules
    
    CheckInNodeModules -->|Yes| BuildPath1
    BuildPath1 --> CheckExists1
    CheckExists1 -->|Yes| ReturnPath1["Return path"]
    CheckExists1 -->|No| BuildPath2
    
    CheckInNodeModules -->|No| BuildPath2
    BuildPath2 --> CheckExists2
    CheckExists2 -->|Yes| ReturnPath2["Return path"]
    CheckExists2 -->|No| ThrowError
```

**Sources**: [src/mobilecli.ts:60-99]()

### Platform Selection Logic

The binary name is constructed dynamically based on the host environment:

| Host OS (`process.platform`) | Arch (`process.arch`) | Binary Name Example |
| :--- | :--- | :--- |
| `darwin` (macOS) | `arm64` | `mobilecli-darwin-arm64` |
| `linux` | `amd64` | `mobilecli-linux-amd64` |
| `win32` (Windows) | `amd64` | `mobilecli-windows-amd64.exe` |

**Sources**: [src/mobilecli.ts:65-71]()

---

## Fleet and Device Management

The `Mobilecli` class exposes methods to interact with the "fleet" subcommands, which are used for managing shared device resources.

### Key Methods

| Method | Command Equivalent | Description |
| :--- | :--- | :--- |
| `fleetListDevices()` | `fleet list-devices` | Lists all devices available in the fleet. |
| `fleetAllocate(platform)` | `fleet allocate --platform ...` | Reserves a device for exclusive use. |
| `fleetRelease(deviceId)` | `fleet release --device ...` | Returns a device to the available pool. |
| `getDevices(options)` | `devices [args]` | Returns a structured list of connected devices. |

**Sources**: [src/mobilecli.ts:114-153]()

### Data Flow: Device Discovery

```mermaid
sequenceDiagram
    participant C as MCP Server
    participant M as Mobilecli Class
    participant B as mobilecli binary
    
    C->>M: getDevices({ platform: "ios" })
    M->>M: getPath()
    M->>B: executeCommand(["devices", "--platform", "ios"])
    B-->>M: JSON String (MobilecliDevicesResponse)
    M->>C: Parsed JSON Object
```

**Sources**: [src/mobilecli.ts:126-153]()

---

## MobileDevice: The Robot Implementation

The `MobileDevice` class implements the `Robot` interface by wrapping `mobilecli` commands. This allows the MCP server to interact with devices using a high-level API while delegating the platform-specific complexities to the binary.

### Command Execution Pattern

Every action in `MobileDevice` follows a standard pattern: it appends the `--device <id>` flag to the command arguments before execution via `this.mobilecli.executeCommand()`.

```typescript
// Example from src/mobile-device.ts
private runCommand(args: string[]): string {
    const fullArgs = [...args, "--device", this.deviceId];
    return this.mobilecli.executeCommand(fullArgs);
}
```

**Sources**: [src/mobile-device.ts:70-73]()

### Feature Implementation Mapping

| Robot Action | mobilecli Command | Implementation Detail |
| :--- | :--- | :--- |
| `getScreenshot()` | `screenshot --format png` | Returns raw `Buffer` from stdout. [src/mobile-device.ts:139-142]() |
| `getElementsOnScreen()` | `dump ui` | Parses JSON output into `ScreenElement[]`. [src/mobile-device.ts:199-211]() |
| `tap(x, y)` | `io tap x,y` | Executes immediate tap at coordinates. [src/mobile-device.ts:185-187]() |
| `swipe(direction)` | `io swipe x1,y1,x2,y2` | Calculates coordinates based on `getScreenSize()`. [src/mobile-device.ts:83-114]() |
| `launchApp(pkg)` | `apps launch <pkg>` | Supports optional `--locale` flag. [src/mobile-device.ts:152-159]() |

---

## Technical Details: UI Interaction

### UI Tree Extraction
The `getElementsOnScreen` method relies on the `dump ui` command. The binary returns a flat list of `UIElementResponse` objects, which are mapped to the standard `ScreenElement` type used by the MCP server.

```mermaid
classDiagram
    class MobileDevice {
        +getElementsOnScreen() Promise~ScreenElement[]~
    }
    class DumpUIResponse {
        +status: "ok"
        +data: UIElementData
    }
    class UIElementResponse {
        +type: string
        +label: string
        +rect: Rect
    }
    MobileDevice ..> DumpUIResponse : parses
    DumpUIResponse --> UIElementResponse : contains
```

**Sources**: [src/mobile-device.ts:32-53](), [src/mobile-device.ts:199-211]()

### Gesture Simulation
Gestures like `swipe` and `swipeFromCoordinate` translate semantic directions (`up`, `down`, `left`, `right`) into pixel-based start and end points. The default distance for a swipe is **400 pixels**.

**Sources**: [src/mobile-device.ts:87](), [src/mobile-device.ts:117]()

---

## Configuration and Overrides

### Environment Variables
- `MOBILECLI_PATH`: If set, the server will skip all resolution logic and use this specific path for the `mobilecli` binary. [src/mobilecli.ts:61-63]()

### Execution Limits
- **Timeout**: Commands are limited to **30,000ms** (30 seconds). [src/mobilecli.ts:24]()
- **Buffer Size**: Stdout buffer is capped at **8MB** to accommodate large UI dumps or high-resolution screenshots. [src/mobilecli.ts:25]()

**Sources**: [src/mobilecli.ts:24-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/android.ts](src/android.ts)
- [src/image-utils.ts](src/image-utils.ts)
- [src/ios.ts](src/ios.ts)
- [src/iphone-simulator.ts](src/iphone-simulator.ts)
- [src/mobilecli.ts](src/mobilecli.ts)
- [src/png.ts](src/png.ts)
- [src/robot.ts](src/robot.ts)
- [src/server.ts](src/server.ts)
- [src/webdriver-agent.ts](src/webdriver-agent.ts)
- [test/mobilecli.test.ts](test/mobilecli.test.ts)

</details>



This glossary defines the technical terms, abbreviations, and domain-specific concepts used within the `mobile-mcp` codebase. It serves as a reference for onboarding engineers to understand the interaction between the Model Context Protocol (MCP) and mobile device automation.

## Core Concepts & MCP

### MCP (Model Context Protocol)
A standard protocol that allows AI models (like Claude) to interact with external tools and data sources. This project implements an **MCP Server** that exposes mobile device control capabilities as tools.
*   **SSE Transport**: Server-Sent Events transport mode for MCP, typically used for web-based integrations.
*   **Stdio Transport**: Standard Input/Output transport mode, used when the MCP server is launched as a subprocess by a client (e.g., Claude Desktop).
*   **Tool**: A specific function registered with the MCP server (e.g., `mobile_tap`, `mobile_screenshot`) that the AI can invoke.

### ActionableError
A specialized error class used throughout the codebase to provide user-friendly instructions. Unlike standard exceptions, an `ActionableError` is caught by the tool invoker and returned as a helpful message suggesting how the user can fix the environment (e.g., "mobilecli is not available... please review documentation").
*   **Implementation**: `[src/robot.ts:39-43]()`
*   **Usage in Server**: `[src/server.ts:90-93]()`

---

## Device Abstraction

### Robot Interface
The primary internal contract that defines all supported mobile operations. Any platform (Android, iOS Physical, iOS Simulator) must implement this interface to be compatible with the MCP tools.
*   **Key Methods**: `getScreenshot()`, `tap(x, y)`, `launchApp(packageName)`, `getElementsOnScreen()`.
*   **Definition**: `[src/robot.ts:48-147]()`

### Device Resolution Logic
The system uses a factory pattern to determine which implementation of the `Robot` interface to use based on the provided `deviceId`.

**Natural Language to Code Entity Mapping: Robot Selection**

```mermaid
graph TD
    A["User provides 'deviceId'"] --> B["getRobotFromDevice(deviceId)"]
    B --> C{"Is iOS Physical?"}
    C -- "Yes" --> D["new IosRobot(deviceId)"]
    C -- "No" --> E{"Is Android?"}
    E -- "Yes" --> F["new AndroidRobot(deviceId)"]
    E -- "No" --> G{"Is iOS Simulator?"}
    G -- "Yes" --> H["new MobileDevice(deviceId)"]
    G -- "No" --> I["ActionableError: Device Not Found"]

    subgraph "Entities in [src/server.ts]()"
    B
    end
    subgraph "Entities in [src/ios.ts]()"
    D
    end
    subgraph "Entities in [src/android.ts]()"
    F
    end
```
*   **Sources**: `[src/server.ts:159-196]()`

---

## Android Platform Jargon

### ADB (Android Debug Bridge)
The standard command-line tool used to communicate with Android devices.
*   **getAdbPath**: A utility function that locates the `adb` binary by checking `ANDROID_HOME`, `LOCALAPPDATA`, or standard macOS paths. `[src/android.ts:33-55]()`
*   **adb() / silentAdb()**: Methods in `AndroidRobot` that wrap `execFileSync` to run ADB commands. `[src/android.ts:80-93]()`

### UIAutomator
Android's native UI testing framework. `mobile-mcp` uses it to dump the screen hierarchy as XML to perform element detection.
*   **Hierarchy Parsing**: Uses `fast-xml-parser` to convert UIAutomator XML into a `ScreenElement` array. `[src/android.ts:15-31]()`

### Package Name
The unique identifier for an Android application (e.g., `com.android.settings`). This is the Android equivalent of an iOS `bundleId`.

---

## iOS Platform Jargon

### WDA (WebDriverAgent)
A server running on the iOS device (physical or simulator) that allows remote control via HTTP requests. It was originally developed by Facebook for Appium.
*   **WebDriverAgent Client**: The `WebDriverAgent` class in this codebase handles HTTP communication with the WDA server, including session management and gesture translation. `[src/webdriver-agent.ts:25-28]()`
*   **withinSession**: A pattern used to ensure a WDA session is created before a command and deleted immediately after to save resources. `[src/webdriver-agent.ts:71-77]()`

### simctl
A command-line utility (part of Xcode's `xcrun`) used to control iOS Simulators.
*   **Simctl Class**: Implements the `Robot` interface specifically for simulators, wrapping `xcrun simctl` commands for app installation and launching. `[src/iphone-simulator.ts:33-91]()`

### go-ios
A community-driven set of tools providing a cross-platform (Linux/Windows/macOS) way to interact with iOS devices without requiring a Mac.
*   **IosRobot Integration**: Uses `go-ios` (aliased as `ios` in code) for listing apps, installing IPAs, and killing processes. `[src/ios.ts:34-41]()`, `[src/ios.ts:95-97]()`

### UDID (Unique Device Identifier)
The unique string identifying a physical iOS device or simulator. In the codebase, this is often passed as the `deviceId`.

### Bundle Identifier (bundleId)
The unique string identifying an iOS app (e.g., `com.apple.Preferences`).

---

## Supporting Utilities & Infrastructure

### mobilecli
A binary utility provided by `@mobilenext/mobilecli` that abstracts device management and "Fleet" operations.
*   **Fleet**: A concept for managing pools of devices. `mobilecli` provides commands like `fleet allocate` and `fleet release`. `[src/mobilecli.ts:114-124]()`
*   **Binary Resolution**: The `getMobilecliPath` function dynamically finds the correct binary for the host's OS (Windows/macOS/Linux) and Architecture (arm64/amd64). `[src/mobilecli.ts:60-99]()`

### Image Processing (sips & ImageMagick)
Tools used to resize and convert screenshots to reduce the payload size sent to the AI.
*   **sips**: A macOS-native tool for image processing. `[src/image-utils.ts:137-148]()`
*   **ImageMagick**: A cross-platform alternative used if `sips` is unavailable. `[src/image-utils.ts:150-160]()`
*   **ImageTransformer**: A fluent interface for chaining image operations like `resize(width).jpeg(quality)`. `[src/image-utils.ts:9-32]()`

### PNG / IHDR
The codebase includes a lightweight PNG parser to extract dimensions from a Buffer without decoding the entire image.
*   **Implementation**: Reads the `IHDR` chunk (starting at byte 16) to find width and height. `[src/png.ts:6-20]()`

---

## Data Structures

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **ScreenSize** | Physical dimensions (width/height) and the display scale factor. | `[src/robot.ts:6-8]()` |
| **ScreenElement** | A metadata object representing a UI component (button, text field) with its coordinates. | `[src/robot.ts:26-37]()` |
| **SwipeDirection** | Enum for directional gestures: `up`, `down`, `left`, `right`. | `[src/robot.ts:15]()` |
| **Button** | Enum for hardware/system buttons: `HOME`, `BACK`, `VOLUME_UP`, etc. | `[src/robot.ts:17]()` |
| **InstalledApp** | Object containing the user-facing name and the technical package/bundle ID. | `[src/robot.ts:10-13]()` |

**Natural Language to Code Entity Mapping: UI Element Extraction**

```mermaid
graph LR
    subgraph "iOS Flow"
        A["WDA Source Tree"] --> B["WebDriverAgent.filterSourceElements()"]
        B --> C["Array of ScreenElement"]
    end

    subgraph "Android Flow"
        D["UIAutomator XML"] --> E["AndroidRobot.parseXmlHierarchy()"]
        E --> C
    end

    subgraph "Common Interface [src/robot.ts]()"
        C
    end
```
*   **Sources**: `[src/webdriver-agent.ts:240-260]()`, `[src/android.ts:15-31]()`