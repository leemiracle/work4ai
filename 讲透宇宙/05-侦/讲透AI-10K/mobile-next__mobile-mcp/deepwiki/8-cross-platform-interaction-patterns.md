<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 8 Cross-Platform Interaction Patterns · fetched 2026-11-19 -->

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

