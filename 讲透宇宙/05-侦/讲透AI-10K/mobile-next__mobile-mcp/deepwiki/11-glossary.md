<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 11 Glossary · fetched 2026-11-19 -->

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