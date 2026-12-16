<!-- source: DeepWiki mcp.deepwiki.com · repo mobile-next/mobile-mcp · page 6 iOS Simulator Support · fetched 2026-11-19 -->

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

