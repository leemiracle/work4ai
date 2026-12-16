<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 3 Robot Interface · fetched 2026-11-19 -->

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

