<!-- source: DeepWiki mcp.deepwiki.com · repo firerpa/lamda · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lamda/client.py](lamda/client.py)
- [lamda/rpc/services.proto](lamda/rpc/services.proto)

</details>



This document provides a comprehensive overview of the LAMDA framework's core architectural components. It explains the foundational building blocks that enable LAMDA's Android automation capabilities, including the client-server architecture, service interfaces, and key abstractions. For specific information about using the client API, see [Client API](#3.1). For details on the RPC interface implementation, see [RPC Interface](#6).

## System Architecture Overview

LAMDA follows a client-server architecture where a Python SDK client communicates with a server running on an Android device via gRPC. This design allows for stable, cross-platform remote control of Android devices.

### High-Level Architecture Diagram

```mermaid
flowchart TB
    subgraph "Client Side"
        client["Python SDK Client"]
        deviceClass["Device Class"]
        stubs["Service Stubs"]
    end
    
    subgraph "RPC Layer"
        grpc["gRPC Communication"]
    end
    
    subgraph "Server Side"
        lamda["LAMDA Server"]
        subgraph "Core Services"
            ui["UiAutomator"]
            app["Application"]
            file["File"]
            shell["Shell"]
            proxy["Proxy"]
            settings["Settings"]
            debug["Debug"]
            status["Status"]
            policy["SelinuxPolicy"]
            wifi["Wifi"]
            lock["Lock"]
            storage["Storage"]
            util["Util"]
        end
    end
    
    client --> deviceClass
    deviceClass --> stubs
    stubs --> grpc
    grpc --> lamda
    lamda --> ui & app & file & shell & proxy & settings & debug & status & policy & wifi & lock & storage & util
```

Sources: [lamda/client.py:2124-2436](), [lamda/rpc/services.proto:1-260]()

## Client Components

The client side consists of a Python SDK that provides a clean, high-level interface for interacting with Android devices.

### Device Class

The central component of the client is the `Device` class, which serves as the main entry point for all interactions with the Android device. It handles connection establishment, session management, and provides access to all service stubs.

```mermaid
classDiagram
    class Device {
        +__init__(host, port, certificate, session)
        +stub(module)
        +screenshot()
        +click()
        +application()
        +execute_script()
        +upload_file()
        +download_file()
        +press_key()
        +many more methods...
    }
    
    Device --> UiAutomatorStub
    Device --> ApplicationStub
    Device --> FileStub
    Device --> ShellStub
    Device --> ProxyStub
    Device --> SettingsStub
    Device --> StatusStub
    Device --> DebugStub
    Device --> SelinuxPolicyStub
    Device --> WifiStub
    Device --> LockStub
    Device --> StorageStub
    Device --> UtilStub
    
    class UiAutomatorStub {
        +click()
        +swipe()
        +press_key()
        +screenshot()
        +many more UI methods...
    }
    
    class ApplicationStub {
        +install_local_file()
        +current_application()
        +start_activity()
        +many more app methods...
    }
```

Sources: [lamda/client.py:2124-2436]()

### Service Stubs

The client uses service stubs to communicate with different functional areas of the server. Each stub wraps the corresponding gRPC service and provides a more Pythonic interface.

The main service stubs include:

| Service Stub | Description |
|--------------|-------------|
| UiAutomatorStub | UI automation, screen interaction, and element selection |
| ApplicationStub | App installation, management, and permission control |
| FileStub | File upload, download, and management on the device |
| ShellStub | Shell command execution on the device |
| ProxyStub | Network proxy and VPN configuration |
| SettingsStub | Android system settings management |
| DebugStub | Debugging tools including ADB integration |
| StatusStub | System status information (battery, CPU, memory, etc.) |
| SelinuxPolicyStub | SELinux policy management |
| WifiStub | WiFi network management |
| LockStub | Device locking and session management |
| StorageStub | Persistent storage functionality |
| UtilStub | Miscellaneous utility functions |

Sources: [lamda/client.py:306-1998]()

## Service Interfaces

The LAMDA system defines a comprehensive set of service interfaces that correspond to different functional areas of Android automation.

### Service Interface Structure

```mermaid
graph TD
    subgraph "RPC Services"
        UiAutomator["UiAutomator Service"]
        Application["Application Service"]
        File["File Service"]
        Shell["Shell Service"]
        Proxy["Proxy Service"]
        Settings["Settings Service"]
        Debug["Debug Service"]
        Status["Status Service"]
        SelinuxPolicy["SelinuxPolicy Service"]
        Wifi["Wifi Service"]
        Lock["Lock Service"]
        Storage["Storage Service"]
        Util["Util Service"]
    end
    
    subgraph "Example Methods"
        UiAutomator --> ui1["click()"]
        UiAutomator --> ui2["swipe()"]
        UiAutomator --> ui3["takeScreenshot()"]
        
        Application --> app1["startApplication()"]
        Application --> app2["installFromLocalFile()"]
        Application --> app3["grantPermission()"]
        
        File --> file1["uploadFile()"]
        File --> file2["downloadFile()"]
        
        Proxy --> proxy1["startOpenVPN()"]
        Proxy --> proxy2["startGproxy()"]
    end
```

Sources: [lamda/rpc/services.proto:27-260]()

### Service Method Definitions

Each service defines methods that can be called remotely. Here's an example of the methods defined for the UiAutomator service:

```
- click(ClickPointRequest) returns (Boolean)
- drag(DragPointRequest) returns (Boolean)
- swipe(SwipePointRequest) returns (Boolean)
- swipePoints(SwipePointsRequest) returns (Boolean)
- takeScreenshot(TakeScreenshotRequest) returns (Bytes)
- selectorClick(SelectorClickRequest) returns (Boolean)
- selectorExists(SelectorOnlyRequest) returns (Boolean)
- ... (and many more)
```

Sources: [lamda/rpc/services.proto:116-189]()

## UI Automation Components

UI automation is a key feature of LAMDA, enabling interaction with UI elements on the Android device.

### Selector System

The Selector system provides a way to find and interact with UI elements based on various attributes.

```mermaid
flowchart LR
    subgraph "Selector System"
        Selector["Selector"]
        ObjectUiAutomatorOpStub["ObjectUiAutomatorOpStub"]
    end
    
    subgraph "Selector Properties"
        text["text"]
        resourceId["resourceId"]
        className["className"]
        packageName["packageName"]
        description["description"]
        clickable["clickable"]
        enabled["enabled"]
        manyMore["...more attributes"]
    end
    
    subgraph "Operations"
        click["click()"]
        longClick["longClick()"]
        setText["setText()"]
        exists["exists()"]
        wait["wait_for_exists()"]
        swipe["swipe()"]
        scroll["scroll()"]
        manyMoreOps["...more operations"]
    end
    
    Device -- "creates" --> Selector
    Selector -- "instantiates" --> ObjectUiAutomatorOpStub
    ObjectUiAutomatorOpStub -- "has" --> text & resourceId & className & packageName & description & clickable & enabled & manyMore
    ObjectUiAutomatorOpStub -- "supports" --> click & longClick & setText & exists & wait & swipe & scroll & manyMoreOps
```

Sources: [lamda/client.py:411-777](), [lamda/client.py:293-297]()

### Touch Interaction

LAMDA provides a comprehensive touch interaction system for simulating gestures on the device screen.

```mermaid
classDiagram
    class TouchBuilder {
        +down(x, y, pressure, track)
        +move(x, y, pressure, track)
        +up(track)
        +wait(mills)
        +build()
    }
    
    class TouchSequence {
        +sequence: list
        +appendAction()
        +appendDown()
        +appendMove()
        +appendWait()
        +appendUp()
        +save()
        +load()
    }
    
    class TouchAction {
        +type
        +action
    }
    
    class TouchDown {
        +tid
        +x
        +y
        +pressure
    }
    
    class TouchMove {
        +tid
        +x
        +y
        +pressure
    }
    
    class TouchUp {
        +tid
    }
    
    class TouchWait {
        +wait
    }
    
    TouchBuilder --> TouchSequence : creates
    TouchSequence o-- TouchAction : contains
    TouchAction <|-- TouchDown
    TouchAction <|-- TouchMove
    TouchAction <|-- TouchUp
    TouchAction <|-- TouchWait
```

Sources: [lamda/client.py:198-236](), [lamda/client.py:332-353]()

## Application Management

LAMDA provides robust application management capabilities for controlling Android applications.

### Application Interface

```mermaid
classDiagram
    class ApplicationStub {
        +current_application()
        +enumerate_all_pkg_names()
        +enumerate_running_processes()
        +get_last_activities()
        +start_activity()
        +install_local_file()
        +get_application_by_name()
    }
    
    class ApplicationOpStub {
        +is_foreground()
        +permissions()
        +grant()
        +revoke()
        +start()
        +stop()
        +uninstall()
        +clear_cache()
        +reset()
        +attach_script()
        +detach_script()
    }
    
    ApplicationStub ..> ApplicationOpStub : creates
```

Sources: [lamda/client.py:1071-1276](), [lamda/client.py:1279-1331]()

## File Operations

The File service enables file transfers between the client and the Android device.

```mermaid
classDiagram
    class FileStub {
        +download_fd(fpath, fd)
        +upload_fd(fd, dest)
        +download_file(fpath, dest)
        +upload_file(fpath, dest)
        +delete_file(fpath)
        +file_chmod(fpath, mode)
        +file_stat(fpath)
    }
    
    FileStub --> StreamingUpload : uses
    FileStub --> StreamingDownload : uses
```

Sources: [lamda/client.py:1817-1879]()

## Network and Proxy Features

LAMDA includes networking features for controlling and monitoring network traffic on the device.

```mermaid
flowchart TB
    subgraph "Proxy Components"
        ProxyStub["ProxyStub"]
        OpenVPN["OpenVPN Profile"]
        Gproxy["Gproxy Profile"]
    end
    
    subgraph "Proxy Methods"
        isRunning["is_openvpn_running()
        is_gproxy_running()"]
        
        start["start_openvpn()
        start_gproxy()"]
        
        stop["stop_openvpn()
        stop_gproxy()"]
    end
    
    ProxyStub -- "uses" --> OpenVPN
    ProxyStub -- "uses" --> Gproxy
    ProxyStub -- "provides" --> isRunning & start & stop
```

Sources: [lamda/client.py:1717-1756](), [lamda/client.py:223-226]()

## Shell Command Execution

LAMDA provides capabilities for executing shell commands on the Android device.

```mermaid
classDiagram
    class ShellStub {
        +execute_script(script, alias, timeout)
        +execute_background_script(script, alias)
        +is_background_script_finished(tid)
        +kill_background_script(tid)
    }
```

Sources: [lamda/client.py:1625-1656]()

## Storage and Persistence

The Storage service provides a key-value storage system for persisting data.

```mermaid
classDiagram
    class StorageStub {
        +clear()
        +use(name, cryptor, **kwargs)
        +remove(name)
    }
    
    class StorageOpStub {
        +delete(key)
        +exists(key)
        +get(key, default)
        +set(key, value)
        +setex(key, value, ttl)
        +setnx(key, value)
        +expire(key, ttl)
        +ttl(key)
    }
    
    class BaseCryptor {
        +encrypt(data)
        +decrypt(data)
    }
    
    class FernetCryptor {
        +encrypt(data)
        +decrypt(data)
    }
    
    StorageStub ..> StorageOpStub : creates
    StorageOpStub --> BaseCryptor : uses
    BaseCryptor <|-- FernetCryptor
```

Sources: [lamda/client.py:1334-1417](), [lamda/client.py:1420-1438](), [lamda/client.py:306-325]()

## Communication Layer

The LAMDA system relies on gRPC for client-server communication, providing a robust and efficient remote procedure call mechanism.

```mermaid
sequenceDiagram
    participant Client as Device class
    participant Stub as Service Stub
    participant RPC as gRPC
    participant Server as LAMDA Server
    
    Client->>Stub: Call method
    Stub->>RPC: Create request
    RPC->>Server: Send request
    Server->>Server: Process request
    Server->>RPC: Send response
    RPC->>Stub: Receive response
    Stub->>Client: Return result
```

Sources: [lamda/client.py:356-409]()

### Protocol Buffer Messages

The communication is based on Protocol Buffer messages defined in the proto files. Each service method accepts a request message and returns a response message.

```mermaid
classDiagram
    class Request {
        Various request parameters
    }
    
    class Response {
        Various response data
    }
    
    class ServiceStub {
        +methodName(Request) Response
    }
    
    ServiceStub --> Request : uses
    ServiceStub --> Response : returns
```

Sources: [lamda/rpc/services.proto:1-260]()

## Session Management

LAMDA supports session management to allow exclusive control of devices and handle concurrent client connections.

```mermaid
flowchart TB
    subgraph "Lock Service"
        LockStub["LockStub"]
    end
    
    subgraph "Lock Methods"
        acquire["acquire_lock(leaseTime)"]
        refresh["refresh_lock(leaseTime)"]
        release["release_lock()"]
        getToken["get_session_token()"]
    end
    
    LockStub -- "provides" --> acquire & refresh & release & getToken
    
    Device -- "uses" --> LockStub
```

Sources: [lamda/client.py:1882-1908](), [lamda/client.py:2424-2435]()

## Extension System

LAMDA is designed to be extensible, with mechanisms for adding custom functionality.

```mermaid
classDiagram
    class CustomOcrBackend {
        +__init__(*args, **kwargs)
        +ocr(image)
    }
    
    class OcrEngine {
        +__init__(service, *args, **kwargs)
        +ocr_paddleocr(image)
        +ocr_easyocr(image)
        +ocr_custom(image)
        +ocr(screenshot)
    }
    
    class OcrOperator {
        +__init__(device, elements, **kwargs)
        +exists()
        +click()
        +click_exists()
        +screenshot()
    }
    
    Device --> OcrEngine : uses
    Device --> OcrOperator : creates
    OcrEngine ..> CustomOcrBackend : can use
```

Sources: [lamda/client.py:299-303](), [lamda/client.py:2000-2121](), [lamda/client.py:2397-2416]()

## Integration with External Tools

LAMDA integrates with various external tools for enhanced functionality.

```mermaid
flowchart TB
    subgraph "LAMDA Core"
        Device["Device Class"]
    end
    
    subgraph "External Integrations"
        Frida["Frida"]
        MITM["MITM Proxy"]
        OpenVPN["OpenVPN"]
        ADB["ADB"]
    end
    
    Device -- "integrates with" --> Frida
    Device -- "controls" --> MITM
    Device -- "configures" --> OpenVPN
    Device -- "manages" --> ADB
```

Sources: [lamda/client.py:2170-2193](), [lamda/client.py:1717-1756](), [lamda/client.py:1543-1580]()

## Core Data Types

LAMDA defines several core data types for representing UI elements, coordinates, and other entities.

| Data Type | Description |
|-----------|-------------|
| Selector | Represents a query for finding UI elements |
| Point | Represents a coordinate point on the screen |
| Bound | Represents a rectangular area on the screen |
| TouchSequence | Represents a sequence of touch actions |
| TouchAction | Represents a single touch action (down, move, up, wait) |

Sources: [lamda/client.py:198-297]()

---

