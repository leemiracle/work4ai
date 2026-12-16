<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 4 Android Platform Support · fetched 2026-11-19 -->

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

