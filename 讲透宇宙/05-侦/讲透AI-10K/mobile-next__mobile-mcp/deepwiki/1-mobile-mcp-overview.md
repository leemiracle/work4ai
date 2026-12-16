<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 1 Mobile MCP Overview · fetched 2026-11-19 -->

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

