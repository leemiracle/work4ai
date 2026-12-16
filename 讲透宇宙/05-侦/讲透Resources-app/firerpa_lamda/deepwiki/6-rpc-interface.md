<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 6 RPC Interface · fetched 2026-11-16 -->

# RPC Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lamda/rpc/application.proto](lamda/rpc/application.proto)
- [lamda/rpc/policy.proto](lamda/rpc/policy.proto)
- [lamda/rpc/proxy.proto](lamda/rpc/proxy.proto)
- [lamda/rpc/services.proto](lamda/rpc/services.proto)
- [lamda/rpc/settings.proto](lamda/rpc/settings.proto)
- [lamda/rpc/shell.proto](lamda/rpc/shell.proto)
- [lamda/rpc/status.proto](lamda/rpc/status.proto)
- [lamda/rpc/types.proto](lamda/rpc/types.proto)
- [lamda/rpc/uiautomator.proto](lamda/rpc/uiautomator.proto)
- [lamda/rpc/util.proto](lamda/rpc/util.proto)
- [tools/debugimage.py](tools/debugimage.py)
- [tools/magisk/module.prop](tools/magisk/module.prop)

</details>



The RPC (Remote Procedure Call) Interface is the core communication layer that enables client-server interaction in the LAMDA framework. This document details the technical implementation of the gRPC-based services that allow the Python client SDK to remotely control and automate Android devices.

For implementation details of the client API that uses this interface, see [Client API](#3.1).

## 1. RPC Architecture Overview

The LAMDA framework uses Google's gRPC framework for client-server communication, with Protocol Buffers (protobuf) as the interface definition language. This architecture provides a high-performance, language-agnostic mechanism for remote procedure calls between the client application and the LAMDA server running on Android devices.

```mermaid
flowchart LR
    subgraph "Client Side"
        Client["Python Client"]
        SDK["LAMDA SDK"]
        Stubs["gRPC Stubs"]
    end
    
    subgraph "Transport"
        gRPC["gRPC Channel"]
    end
    
    subgraph "Server Side"
        Server["LAMDA Server"]
        Services["Service Implementations"]
        Android["Android System APIs"]
    end
    
    Client --> SDK
    SDK --> Stubs
    Stubs -- "Protobuf Messages" --> gRPC
    gRPC -- "Protobuf Messages" --> Server
    Server --> Services
    Services --> Android
```

Sources: [lamda/rpc/services.proto:1-249]()

## 2. Service Structure

The LAMDA RPC interface is organized into specialized service domains, each responsible for a specific area of functionality. All services are defined in the `lamda.rpc` package.

```mermaid
classDiagram
    class "RPC Services" {
        +Application
        +Debug
        +Proxy
        +SelinuxPolicy
        +Settings
        +Shell
        +Status
        +UiAutomator
        +Wifi
        +Util
        +File
        +Lock
        +Storage
    }
    
    "RPC Services" -- Application
    "RPC Services" -- UiAutomator
    "RPC Services" -- Proxy
    "RPC Services" -- Util
    "RPC Services" -- File
    "RPC Services" -- Settings
    "RPC Services" -- Shell
    "RPC Services" -- Status
    "RPC Services" -- SelinuxPolicy
    "RPC Services" -- Debug
    "RPC Services" -- Wifi
    "RPC Services" -- Lock
    "RPC Services" -- Storage
    
    class Application {
        +applicationInfo()
        +startApplication()
        +stopApplication()
        +installFromLocalFile()
        +uninstallApplication()
        +grantPermission()
        +revokePermission()
        +callScript()
    }
    
    class UiAutomator {
        +click()
        +swipe()
        +takeScreenshot()
        +dumpWindowHierarchy()
        +selectorClick()
        +selectorExists()
        +waitForIdle()
    }
    
    class File {
        +uploadFile()
        +downloadFile()
        +deleteFile()
        +fileChmod()
        +fileStat()
    }
    
    class Shell {
        +executeForeground()
        +executeBackground()
        +isBackgroundFinished()
        +killBackground()
    }
```

Sources: [lamda/rpc/services.proto:27-247]()

## 3. Message Types

The RPC interface uses Protocol Buffers message types to define the structure of data exchanged between client and server. Key message types include:

### 3.1 Common Types

Basic message types used throughout the RPC interface:

```mermaid
classDiagram
    class Boolean {
        +bool value
    }
    
    class Integer {
        +int64 value
    }
    
    class String {
        +string value
    }
    
    class Bytes {
        +bytes value
    }
```

Sources: [lamda/rpc/types.proto:1-26]()

### 3.2 UI Automation Types

Types specific to UI automation tasks:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `Point` | Represents a screen coordinate | x, y |
| `Bound` | Represents a rectangular screen area | top, left, bottom, right |
| `Selector` | Complex UI element selector | text, className, resourceId, etc. |
| `ObjInfo` | Information about a UI object | bounds, className, text, packageName, etc. |
| `DeviceInfo` | Device display information | displayHeight, displayWidth, sdkInt, etc. |

Sources: [lamda/rpc/uiautomator.proto:8-447]()

### 3.3 Application Types

Types specific to application management:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `ApplicationRequest` | Request to perform operation on an app | name, permission, path, user |
| `ApplicationInfo` | Information about an installed app | packageName, uid, processName, versionCode, etc. |
| `ApplicationActivityInfo` | Information about an app activity | package, action, component, etc. |
| `HookRequest` | Used for script injection into apps | package, script, runtime |

Sources: [lamda/rpc/application.proto:26-119]()

## 4. Core Services

### 4.1 Application Service

The Application service provides RPC methods to manipulate Android applications.

Key operations:
- Start/stop applications
- Install/uninstall applications
- Grant/revoke permissions
- Query application information
- Script injection into applications

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant RPC as "RPC Layer"
    participant App as "Application Service"
    participant Android as "Android System"
    
    Client->>RPC: startApplication(ApplicationRequest)
    RPC->>App: Process request
    App->>Android: Launch application
    Android-->>App: Return result
    App-->>RPC: Boolean response
    RPC-->>Client: true/false result
```

Sources: [lamda/rpc/services.proto:27-59](), [lamda/rpc/application.proto:26-119]()

### 4.2 UI Automation Service

The UiAutomator service provides RPC methods for UI automation on Android devices.

Key operations:
- Touch interaction (click, swipe, drag)
- Screen capture
- UI element selection and interaction
- Waiting for UI state changes
- Keyboard input

Sources: [lamda/rpc/services.proto:116-189](), [lamda/rpc/uiautomator.proto:1-589]()

### 4.3 File Service

The File service provides RPC methods for file operations on the Android device.

Key operations:
- Upload files to the device
- Download files from the device
- Delete files
- Change file permissions
- Get file information

Note: The File service uses streaming RPC for efficient transfer of large files.

Sources: [lamda/rpc/services.proto:234-240]()

### 4.4 Proxy Service

The Proxy service enables network traffic manipulation and VPN configuration.

Key operations:
- Start/stop OpenVPN
- Start/stop global proxy
- Configure proxy settings for specific applications

Sources: [lamda/rpc/services.proto:71-78](), [lamda/rpc/proxy.proto:1-88]()

## 5. Client-Server Communication Flow

The RPC communication in LAMDA follows this general pattern:

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant SDK as "LAMDA SDK"
    participant Channel as "gRPC Channel"
    participant Server as "LAMDA Server"
    participant Service as "Service Implementation"
    
    Client->>SDK: Call method (e.g., device.screenshot())
    SDK->>SDK: Prepare request message
    SDK->>Channel: Send RPC request
    Note over Channel: Serialized protobuf message
    Channel->>Server: Receive request
    Server->>Service: Route to appropriate service
    Service->>Service: Process request
    Service->>Server: Return response
    Server->>Channel: Send RPC response
    Note over Channel: Serialized protobuf message
    Channel->>SDK: Receive response
    SDK->>SDK: Process response
    SDK->>Client: Return result as Python object
```

Sources: [lamda/rpc/services.proto:1-249](), [tools/debugimage.py:32-47]()

## 6. Security and Authentication

The RPC interface supports secure communication over TLS. The client can provide a certificate for secure connections to the server.

Authentication is handled through the Lock service, which provides session management capabilities:

| Method | Description |
|--------|-------------|
| `getSessionToken` | Retrieves a session token for authentication |
| `acquireLock` | Acquires exclusive access to the device |
| `refreshLock` | Extends lock validity period |
| `releaseLock` | Releases exclusive lock on device |

Sources: [lamda/rpc/services.proto:242-247](), [tools/debugimage.py:8-29]()

## 7. Usage Example

The RPC interface is typically used through the LAMDA Python SDK, which provides a high-level API that abstracts the complexity of the underlying RPC calls.

The following example shows how an RPC call flows through the system:

1. Client code calls a method on the Device object
2. The SDK translates this into an RPC request
3. The request is sent to the server over gRPC
4. The server processes the request and returns a response
5. The SDK parses the response and returns it to the client

Example from debugimage.py:

```
d = Device(args.device, port=args.port, certificate=args.cert)
image = Image.open(d.screenshot(95))
```

In this example, `d.screenshot(95)` internally makes an RPC call to `UiAutomator.takeScreenshot()`, passing a TakeScreenshotRequest message with a quality value of 95.

Sources: [tools/debugimage.py:32-36]()

## 8. Extending the RPC Interface

The RPC interface can be extended by:

1. Adding new methods to existing services
2. Adding new message types
3. Adding entirely new services

This requires modifying the .proto files and recompiling the Protocol Buffer definitions for both client and server.

Sources: [lamda/rpc/services.proto:1-249]()

---

