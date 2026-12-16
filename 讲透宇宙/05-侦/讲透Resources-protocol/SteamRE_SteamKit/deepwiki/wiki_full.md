# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Directory.Build.props](Directory.Build.props)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



This document provides a high-level introduction to SteamKit2, its architectural design, target platforms, and core capabilities. It serves as an entry point to understanding how the library is structured and what functionality it provides for interacting with the Steam network.

For detailed information about specific subsystems, see the following pages:
- Core architecture and message flow: [Core Architecture](#2)
- Protocol details and message types: [Steam Network Protocol](#3)
- Feature-specific handlers: [Steam Feature Handlers](#4)
- Content downloading and CDN access: [Content Delivery](#5)
- Development and debugging tools: [Development Tools](#7)

## What is SteamKit2

SteamKit2 (also known as SK2) is a .NET library designed to interoperate with Valve's Steam network. It provides a comprehensive, extensible interface for communicating with Steam's client messaging (CM) servers, content delivery network (CDN), and various Steam subsystems. The library enables developers to build applications that can authenticate users, retrieve game metadata, download content, interact with friends, and access other Steam platform features.

The library is distributed as a NuGet package and is open source under the LGPL-2.1 license. It is maintained by the SteamRE Team and is actively developed on GitHub.

**Sources:** [readme.md:1-50](), [SteamKit2/SteamKit2/SteamKit2.csproj:6-15](), [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs:15-20]()

## Target Frameworks and Dependencies

SteamKit2 currently targets **.NET 8.0** and **.NET 10.0**, providing compatibility with modern .NET runtime environments across Windows, macOS, and Linux platforms.

| Framework | Version | Purpose |
|-----------|---------|---------|
| .NET 8.0 | `net8.0` | Long-term support release |
| .NET 10.0 | `net10.0` | Latest .NET release (Current target) |

**Key Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `protobuf-net` | 3.2.56 | Protocol Buffer serialization |
| `System.IO.Hashing` | 10.0.5 | Cryptographic hash functions |
| `ZstdSharp.Port` | 0.8.7 | Zstandard compression for depot chunks |
| `Microsoft.Windows.CsWin32` | 0.3.269 | Windows API interop (build-time) |

The library uses strong-name signing and generates XML documentation for IntelliSense support. It allows unsafe code blocks for performance-critical operations and enables nullable reference types for improved type safety.

**Sources:** [SteamKit2/SteamKit2/SteamKit2.csproj:4-58](), [Directory.Build.props:1-37](), [global.json:1-6](), [SteamKit2/SteamKit2/changes.txt:16-16]()

## High-Level Architecture

SteamKit2 is organized into distinct architectural layers, each responsible for specific aspects of Steam network communication.

**System-to-Code Entity Mapping: Architecture**
```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "Handler Layer"
        SteamClient["SteamClient (Dispatcher)"]
        SteamUser["SteamUser handler"]
        SteamApps["SteamApps handler"]
        SteamFriends["SteamFriends handler"]
        SteamUnified["SteamUnifiedMessages handler"]
        OtherHandlers["ClientMsgHandler implementations"]
    end
    
    subgraph "Protocol Layer"
        CMClient["CMClient (Connection Manager)"]
        MsgSerialization["ISteamSerializable"]
        ProtoBuf["protobuf-net integration"]
        SteamLang["EMsg enumeration"]
    end
    
    subgraph "Network Layer"
        TcpConn["TcpConnection"]
        UdpConn["UdpConnection"]
        WebSocketConn["WebSocketConnection"]
        Encryption["NetHelpers / Crypto"]
    end
    
    subgraph "Discovery Layer"
        ServerList["SmartCMServerList"]
        SteamDirectory["GetCMListForConnect API"]
    end
    
    subgraph "Content Layer"
        CDNClient["CDN.Client"]
        DepotManifest["DepotManifest"]
        WebAPI["WebAPI utility"]
    end
    
    App --> SteamClient
    SteamClient --> SteamUser & SteamApps & SteamFriends & SteamUnified & OtherHandlers
    SteamUser & SteamApps & SteamFriends --> CMClient
    CMClient --> MsgSerialization & ProtoBuf & SteamLang
    CMClient --> TcpConn & UdpConn & WebSocketConn
    CMClient --> ServerList
    ServerList --> SteamDirectory
    CDNClient --> WebAPI
    CDNClient --> DepotManifest
```

### Handler Layer
The `SteamClient` class acts as the central message dispatcher, managing a collection of `ClientMsgHandler` instances that provide feature-specific functionality. Each handler specializes in a particular Steam subsystem (user authentication, apps, friends, etc.) and exposes typed methods and callbacks to application code.

### Protocol Layer
The `CMClient` (Connection Manager Client) class manages the underlying connection to Steam CM servers, handling message serialization, encryption, and protocol-level details. It works with the `SteamLanguage` definitions (approximately 5000 `EMsg` types) and supports both legacy binary messages and modern protobuf-based messages.

### Network Layer
Multiple connection types are supported (`TcpConnection`, `UdpConnection`, `WebSocketConnection`). WebSocket is now a default enabled protocol. The connection layer handles raw socket operations, encryption handshakes, and packet framing.

### Discovery Layer
The `SmartCMServerList` manages the list of available Steam CM servers. It now uses the `GetCMListForConnect` API and tracks connection quality, attempting to refresh itself over the WebAPI if it was last refreshed over 7 days ago.

### Content Layer
The `CDN.Client` provides access to Steam's content delivery network for downloading depot manifests and game content. The `DepotManifest` structure contains metadata about files and chunks, supporting both legacy and modern formats (v4).

**Sources:** [SteamKit2/SteamKit2/changes.txt:1-150](), [SteamKit2/SteamKit2/SteamKit2.csproj:1-60]()

## Key Capabilities

### Message-Based Communication

**System-to-Code Entity Mapping: Data Flow**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "SteamClient"
    participant Handler as "ClientMsgHandler"
    participant CM as "CMClient"
    participant Steam as "Steam Server"
    
    App->>Client: "Call handler method (e.g. LogOn)"
    Client->>Handler: "Route to SteamUser"
    Handler->>CM: "Send(IClientMsg)"
    CM->>CM: "Serialize + Encrypt"
    CM->>Steam: "Network packet"
    
    Steam->>CM: "Response packet"
    CM->>CM: "Decrypt + Deserialize"
    CM->>Handler: "HandleMsg(IPacketMsg)"
    Handler->>Handler: "Create CallbackMsg"
    Handler->>Client: "PostCallback"
    Client->>App: "GetCallback / WaitForCallbackAsync"
```

SteamKit2 uses an asynchronous, callback-based architecture. Applications send messages through handlers and receive responses via callbacks. The `SteamClient` maintains a `BufferBlock`-based callback queue that application code can poll using `GetCallback()` or the newer `WaitForCallbackAsync()`.

**Sources:** [SteamKit2/SteamKit2/changes.txt:92-92](), [SteamKit2/SteamKit2/changes.txt:113-116]()

### Authentication and Session Management
The `SteamUser` handler provides authentication capabilities including username/password login, Steam Guard (2FA), and session token management. Recent updates include `GamingDeviceType` in `LogOnDetails` and country code retrieval in `LoggedOnCallback`.

### Application and License Management
The `SteamApps` handler provides access to the **PICS (Product Information Content System)** for real-time metadata, license ownership, and depot decryption keys.

### Content Delivery Network Access
The `CDN.Client` enables depot manifest parsing and chunk-based content downloading. It supports **zstd compression** (via `ZstdSharp.Port`) and LanCache server discovery.

### Unified Services and RPC
The `SteamUnifiedMessages` handler provides a reflection-free API for accessing Steam's internal RPC services. Requests are generated functions, and responses are handled via `CallbackManager.SubscribeServiceResponse`.

**Sources:** [SteamKit2/SteamKit2/changes.txt:5-94](), [SteamKit2/SteamKit2/changes.txt:105-112]()

## Development Ecosystem

SteamKit2 includes a comprehensive suite of development and debugging tools:

```mermaid
graph TB
    subgraph "Code Generation"
        SteamD["*.steamd files"]
        ProtoFiles["*.proto files"]
        SLP["SteamLanguageParser.csproj"]
        PBG["ProtobufGen.sln"]
        PBD["ProtobufDumper.sln"]
    end
    
    subgraph "Generated Code"
        EMsg["EMsg enum"]
        MsgStructs["Message Structures"]
        ProtoMsgs["Protobuf Messages"]
    end
    
    subgraph "Debugging Tools"
        NetHook2["NetHook2.sln (Native)"]
        Analyzer["NetHookAnalyzer2.csproj (GUI)"]
    end
    
    subgraph "Runtime"
        SK2["SteamKit2.csproj"]
    end
    
    SteamD --> SLP
    ProtoFiles --> PBG
    SLP --> EMsg & MsgStructs
    PBG --> ProtoMsgs
    PBD -.->|"Extracts"| ProtoFiles
    
    EMsg & MsgStructs & ProtoMsgs --> SK2
    
    NetHook2 -.->|"Intercepts"| SK2
    Analyzer -.->|"Analyzes"| NetHook2
```

- **SteamLanguageParser**: Generates C# code from `.steamd` files.
- **ProtobufGen**: Compiles `.proto` files into C# classes using `protobuf-net.Reflection`.
- **NetHook2**: A native DLL injector for intercepting Steam client network traffic.
- **NetHookAnalyzer2**: A GUI tool for analyzing intercepted message traffic.

**Sources:** [.github/workflows/steamkit2-build.yaml:36-46](), [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj:1-15](), [Resources/SteamLanguageParser/SteamLanguageParser.csproj:1-10]()

## Build and Distribution

SteamKit2 uses a GitHub Actions-based CI/CD pipeline that builds and tests on Windows, macOS, and Ubuntu.

- **CI/CD Pipeline**: Automates building the library, tools, and samples. It runs tests using `dotnet test` with `coverlet` for coverage reporting.
- **NuGet Distribution**: Packages are released to NuGet.org and GitHub Packages.
- **Automated Protobufs**: A dedicated workflow updates protobuf definitions from `SteamTracking` on a weekly schedule.

**Sources:** [.github/workflows/steamkit2-build.yaml:1-183](), [.github/workflows/steamkit2-release.yaml:1-46](), [.github/workflows/update-protobufs.yaml:1-55]()

## Version History and Breaking Changes

The current version is **3.4.0**. Significant breaking changes occurred in the **3.0.0** release:
- Minimum requirement moved to **.NET 8**.
- `SteamUnifiedMessages` API was completely redesigned to be reflection-free.
- `SteamClient` callback queue was migrated to `BufferBlock`, removing `FreeLastCallback` and `GetAllCallbacks`.
- `DepotManifest` serialization was added, and chunk checksums were changed to `uint`.

**Sources:** [SteamKit2/SteamKit2/changes.txt:1-133](), [Directory.Build.props:4-4]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)

</details>



This document explains the fundamental architecture of SteamKit2, including its layered design, the central role of `SteamClient`, and how messages flow through the system. For detailed information about specific handler implementations, see [Steam Feature Handlers](#4). For network protocol details, see [Steam Network Protocol](#3).

## Overview

SteamKit2 is organized into distinct architectural layers that separate concerns and provide a clean abstraction model for interacting with the Steam network. The architecture follows a request-response pattern with asynchronous callback delivery, built on top of a robust connection management layer.

```mermaid
graph TB
    subgraph "ApplicationLayer"["Application Layer"]
        App["Application Code"]
    end
    
    subgraph "SteamKit2Core"["SteamKit2 Core"]
        SteamClient["SteamClient<br/>Message Dispatcher"]
        CallbackQueue["BufferBlock&lt;CallbackMsg&gt;<br/>Callback Queue"]
        JobManager["AsyncJobManager<br/>Request/Response Tracker"]
        
        subgraph "HandlerLayer"["Handler Layer"]
            SteamUser["SteamUser"]
            SteamApps["SteamApps"]
            SteamFriends["SteamFriends"]
            OtherHandlers["Other ClientMsgHandlers"]
        end
        
        CMClient["CMClient<br/>Connection Manager"]
        
        subgraph "ConnectionLayer"["Connection Layer"]
            TcpConnection["TcpConnection"]
            UdpConnection["UdpConnection"]
            WebSocketConnection["WebSocketConnection"]
        end
        
        subgraph "ProtocolLayer"["Protocol Layer"]
            Serialization["IClientMsg Serialization"]
            PacketMsg["IPacketMsg Deserialization"]
        end
    end
    
    subgraph "Network"["Network"]
        Steam["Steam CM Servers"]
    end
    
    App -->|"LogOn(), Send()"| SteamClient
    App -->|"WaitForCallback()"| CallbackQueue
    
    SteamClient --> SteamUser
    SteamClient --> SteamApps
    SteamClient --> SteamFriends
    SteamClient --> OtherHandlers
    SteamClient --> CallbackQueue
    SteamClient --> JobManager
    SteamClient -.inherits.-> CMClient
    
    SteamUser -->|"PostCallback()"| CallbackQueue
    SteamApps -->|"PostCallback()"| CallbackQueue
    
    CMClient --> Serialization
    CMClient --> PacketMsg
    CMClient --> TcpConnection
    CMClient --> UdpConnection
    CMClient --> WebSocketConnection
    
    TcpConnection <-->|"Encrypted TCP"| Steam
    UdpConnection <-->|"Encrypted UDP"| Steam
    WebSocketConnection <-->|"WebSocket"| Steam
```

**Sources:** [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-111](), [SteamKit2/SteamKit2/Steam/CMClient.cs:23-156]()

## Layered Architecture

### Layer Responsibilities

The architecture is organized into five primary layers:

| Layer | Primary Classes | Responsibility |
|-------|----------------|----------------|
| **Application Layer** | User code | Consumes callbacks, initiates actions |
| **Dispatch Layer** | `SteamClient`, `ClientMsgHandler` | Routes messages to handlers, manages callbacks |
| **Connection Layer** | `CMClient`, `IConnection` implementations | Manages physical connections, encryption, heartbeat |
| **Protocol Layer** | `IClientMsg`, `IPacketMsg`, `MsgUtil` | Serializes/deserializes messages, handles EMsg routing |
| **Transport Layer** | `TcpConnection`, `UdpConnection`, `WebSocketConnection` | Socket communication, framing |

**Sources:** [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-111](), [SteamKit2/SteamKit2/Steam/CMClient.cs:23-156]()

### Key Design Principles

1. **Separation of Concerns**: Connection management (`CMClient`) is separated from message dispatching (`SteamClient`). [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-24]()
2. **Handler Pattern**: Each Steam feature area has a dedicated `ClientMsgHandler` subclass. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:83-101]()
3. **Asynchronous Callbacks**: All responses are delivered via a `BufferBlock`-backed queue. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:31-31]()
4. **Protocol Abstraction**: Multiple transport protocols (TCP, UDP, WebSocket) share common interfaces. [SteamKit2/SteamKit2/Steam/CMClient.cs:411-427]()

## SteamClient: The Central Hub

`SteamClient` inherits from `CMClient` and serves as the central message dispatcher and handler registry. It maintains the handler list, callback queue, and job tracking infrastructure.

```mermaid
graph LR
    SteamClient["SteamClient"]
    
    subgraph "CoreComponents"["Core Components"]
        handlers["List&lt;ClientMsgHandler&gt;<br/>handlers"]
        callbackQueue["BufferBlock&lt;CallbackMsg&gt;<br/>callbackQueue"]
        jobManager["AsyncJobManager<br/>jobManager"]
    end
    
    subgraph "RegisteredHandlers"["Registered Handlers"]
        SteamFriends["SteamFriends"]
        SteamUser["SteamUser"]
        SteamApps["SteamApps"]
        SteamGameCoordinator["SteamGameCoordinator"]
        Others["11+ other handlers"]
    end
    
    SteamClient --> handlers
    SteamClient --> callbackQueue
    SteamClient --> jobManager
    
    handlers --> SteamFriends
    handlers --> SteamUser
    handlers --> SteamApps
    handlers --> SteamGameCoordinator
    handlers --> Others
```

**Sources:** [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-111]()

### Handler Registration

Handlers are registered during `SteamClient` construction. The library includes 15 built-in handlers by default. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:83-101]()

Applications can add custom handlers using `AddHandler()`, which enforces type uniqueness and calls `Setup()` on the handler. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:120-139]()

### Handler Retrieval

Handlers can be retrieved by type using the generic `GetHandler<T>()` method. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:173-185]()

For details, see [SteamClient and Message Dispatching](#2.1).

## CMClient: Connection Management

`CMClient` is the base class that handles the underlying connection to Steam CM (Connection Manager) servers. It manages connection lifecycle, encryption, heartbeating, and basic protocol operations. [SteamKit2/SteamKit2/Steam/CMClient.cs:23-24]()

```mermaid
graph TB
    CMClient["CMClient"]
    
    subgraph "ConnectionState"["Connection State"]
        IsConnected["bool IsConnected"]
        SessionID["int? SessionID"]
        SteamID["SteamID? SteamID"]
        SessionToken["ulong SessionToken"]
    end
    
    subgraph "ConnectionObjects"["Connection Objects"]
        connection["IConnection? connection"]
        connectionSetupTask["Task? connectionSetupTask"]
        connectionCancellation["CancellationTokenSource?<br/>connectionCancellation"]
    end
    
    subgraph "ServerInfo"["Server Info"]
        Servers["SmartCMServerList"]
        CurrentEndPoint["EndPoint? CurrentEndPoint"]
    end
    
    subgraph "Heartbeat"["Heartbeat"]
        heartBeatFunc["ScheduledFunction heartBeatFunc"]
    end
    
    CMClient --> IsConnected
    CMClient --> SessionID
    CMClient --> SteamID
    CMClient --> SessionToken
    CMClient --> connection
    CMClient --> connectionSetupTask
    CMClient --> connectionCancellation
    CMClient --> Servers
    CMClient --> CurrentEndPoint
    CMClient --> heartBeatFunc
```

**Sources:** [SteamKit2/SteamKit2/Steam/CMClient.cs:23-156]()

### Connection Lifecycle

The connection lifecycle involves selecting a server via `SmartCMServerList`, establishing a physical connection (TCP, UDP, or WebSocket), and performing an encryption handshake where applicable. [SteamKit2/SteamKit2/Steam/CMClient.cs:157-239]()

For details, see [Connection Management](#2.2).

## Callback and Job System

The callback system uses a `BufferBlock<CallbackMsg>` as a thread-safe queue for delivering results to application code. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:31-31]()

### AsyncJob Pattern

The `AsyncJobManager` tracks request-response pairs using `JobID` values, enabling the `await` pattern for Steam operations. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:33-34]()

```mermaid
graph LR
    subgraph "RequestInitiation"["Request Initiation"]
        Handler["Handler Method<br/>(e.g., GetAppOwnershipTicket)"]
        GetNextJobID["GetNextJobID()"]
        AsyncJob["AsyncJob&lt;T&gt;"]
    end
    
    subgraph "AsyncJobManager_Space"["AsyncJobManager"]
        StartJob["StartJob(AsyncJob)"]
        TryComplete["TryCompleteJob(JobID, CallbackMsg)"]
    end
    
    subgraph "ResponseHandling"["Response Handling"]
        SetResult["AsyncJob.SetResult(T)"]
        Callback["Callback delivered to app"]
    end
    
    Handler --> GetNextJobID
    GetNextJobID --> AsyncJob
    AsyncJob --> StartJob
    
    TryComplete --> SetResult
    SetResult --> Callback
```

**Sources:** [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:246-273]()

For details, see [Callbacks and AsyncJobs](#2.3).

## Message Flow Architecture

### Inbound Message Flow

When data arrives from the network, it is decrypted and framed by the `IConnection` implementation (e.g., `TcpConnection`). [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs:129-137]()

The `CMClient` then parses the raw bytes into an `IPacketMsg` and dispatches it to the `SteamClient`. [SteamKit2/SteamKit2/Steam/CMClient.cs:343-365]()

Finally, `SteamClient` routes the message to the appropriate `ClientMsgHandler`, which generates a `CallbackMsg` and posts it to the queue. [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:280-324]()

**Sources:** [SteamKit2/SteamKit2/Steam/CMClient.cs:343-393](), [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:280-324]()

---

# Page: SteamClient and Message Dispatching

# SteamClient and Message Dispatching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs](SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/Tests/CallbackManagerFacts.cs](SteamKit2/Tests/CallbackManagerFacts.cs)

</details>



The `SteamClient` class serves as the central message dispatcher in SteamKit2. It coordinates the flow of messages between the Steam network and application code, managing a collection of feature-specific handlers and maintaining a callback queue for asynchronous event delivery.

For information about the underlying network connection, see [Connection Management](#2.2). For details about asynchronous job patterns and callback retrieval, see [Callbacks and AsyncJobs](#2.3).

## Overview

`SteamClient` inherits from `CMClient` and extends it with message dispatching capabilities. Its core responsibilities are:

- **Handler Registration**: Managing a collection of `ClientMsgHandler` instances that process specific message types [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:26]().
- **Message Routing**: Dispatching incoming Steam messages to all registered handlers [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:313-321]().
- **Callback Queueing**: Collecting handler-generated callbacks into a thread-safe queue [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:31]().
- **Callback Delivery**: Providing methods for application code to retrieve queued callbacks [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:186-229]().

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:20-24](), [SteamKit2/SteamKit2/Steam/CMClient.cs:21-24]()

**SteamClient Class Hierarchy**

```mermaid
classDiagram
    class CMClient {
        <<abstract>>
        +Send(IClientMsg)
        #OnClientMsgReceived(IPacketMsg) bool
        #OnClientConnected()
        #OnClientDisconnected(bool)
    }
    
    class SteamClient {
        -List~ClientMsgHandler~ handlers
        -BufferBlock~CallbackMsg~ callbackQueue
        -AsyncJobManager jobManager
        +AddHandler(ClientMsgHandler)
        +RemoveHandler(Type)
        +GetHandler~T~() T
        +PostCallback(CallbackMsg)
        +GetCallback() CallbackMsg
        +WaitForCallback() CallbackMsg
        #OnClientMsgReceived(IPacketMsg) bool
    }
    
    class ClientMsgHandler {
        <<abstract>>
        #SteamClient Client
        +HandleMsg(IPacketMsg)*
        +Setup(SteamClient)
    }
    
    CMClient <|-- SteamClient : inherits
    SteamClient "1" o-- "0..*" ClientMsgHandler : manages
    
    class SteamUser
    class SteamFriends
    class SteamApps
    class SteamUnifiedMessages
    
    ClientMsgHandler <|-- SteamUser
    ClientMsgHandler <|-- SteamFriends
    ClientMsgHandler <|-- SteamApps
    ClientMsgHandler <|-- SteamUnifiedMessages
```

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-31](), [SteamKit2/SteamKit2/Steam/CMClient.cs:23](), [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs:14-21]()

## Initialization and Built-in Handlers

### Constructor and Initialization

The `SteamClient` constructor performs automatic setup of the message dispatching infrastructure. It also initializes hardware identification providers used during the logon process [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:80]().

**Initialization Sequence**

```mermaid
graph TD
    A["new SteamClient()"] --> B["CMClient constructor"]
    B --> C["HardwareUtils.Init()"]
    C --> D["Create handlers List"]
    D --> E["Create callbackQueue BufferBlock"]
    E --> F["Create AsyncJobManager"]
    F --> G["AddHandlerCore() for 15 handlers"]
    G --> H["SteamClient ready"]
```

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:76-111](), [SteamKit2/SteamKit2/Steam/CMClient.cs:142-155]()

### Automatic Handler Registration

During initialization, `SteamClient` automatically registers 15 built-in handlers. Note that `SteamFriends` is added before `SteamUser` because certain callbacks like `AccountInfoCallback` require friend list logic to be initialized first [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:86-88]().

| Handler | Purpose | Registration Order |
|---------|---------|-------------------|
| `SteamFriends` | Friend list, personas, chat | 1st |
| `SteamUser` | Authentication, account info | 2nd |
| `SteamApps` | App/package info, PICS | 3rd |
| `SteamGameCoordinator` | Game-specific messages | 4th |
| `SteamGameServer` | Game server registration | 5th |
| `SteamUserStats` | Stats, leaderboards | 6th |
| `SteamMasterServer` | Server queries | 7th |
| `SteamCloud` | Cloud storage | 8th |
| `SteamWorkshop` | Workshop content | 9th |
| `SteamUnifiedMessages` | Service RPC calls | 10th |
| `SteamScreenshots` | Screenshot management | 11th |
| `SteamMatchmaking` | Lobbies, matchmaking | 12th |
| `SteamNetworking` | P2P networking | 13th |
| `SteamContent` | Content servers | 14th |
| `SteamAuthTicket` | Auth ticket management | 15th |

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:82-103]()

## Handler Registration System

### Managing Handlers

`SteamClient` maintains handlers in a `List<ClientMsgHandler>` and provides methods for dynamic management. `AddHandler` ensures that only one instance of a specific handler type is registered at a time [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:125-131]().

| Method | Purpose | Notes |
|--------|---------|-------|
| `AddHandler(ClientMsgHandler)` | Register custom handler | Calls `handler.Setup(this)` [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:137]() |
| `RemoveHandler(Type)` | Remove by type | Iterates and removes first match [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:146-155]() |
| `RemoveHandler(ClientMsgHandler)` | Remove specific instance | Direct list removal [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:161-164]() |
| `GetHandler<T>()` | Retrieve handler by type | Type-safe retrieval [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:173-185]() |

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:115-185]()

## Message Dispatching Flow

### Network to Handler Pipeline

When a message arrives from the Steam network, it is first handled by the underlying connection (TCP/UDP), then passed to `CMClient`, and finally dispatched by `SteamClient`.

**Complete Message Flow**

```mermaid
sequenceDiagram
    participant Net as "IConnection (Tcp/Udp)"
    participant CMC as "CMClient"
    participant SC as "SteamClient"
    participant H as "ClientMsgHandler"
    participant Q as "callbackQueue"
    
    Net->>CMC: NetMsgReceived Event
    CMC->>CMC: Decrypt/Decompress
    CMC->>SC: OnClientMsgReceived(IPacketMsg)
    
    SC->>CMC: base.OnClientMsgReceived()
    Note over CMC: Processes Multi, LogOnResponse, etc.
    
    SC->>SC: Handle JobHeartbeat/DestJobFailed
    
    loop For each handler
        SC->>H: HandleMsg(packetMsg)
        H->>SC: PostCallback(CallbackMsg)
        SC->>Q: callbackQueue.Post()
    end
```

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:280-324](), [SteamKit2/SteamKit2/Steam/CMClient.cs:347-360](), [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs:34]()

### OnClientMsgReceived Implementation

The `OnClientMsgReceived` method is the core of the dispatching logic. It iterates through all registered handlers and passes the `IPacketMsg` to each one [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:313-321](). If any handler throws an exception during processing, the client will catch it, log the error, and disconnect to prevent inconsistent state [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:317-320]().

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:280-324]()

## Callback Queue System

### Queue Implementation

`SteamClient` uses a `BufferBlock<CallbackMsg>` to implement a thread-safe producer-consumer queue for callbacks [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:31](). Handlers "produce" callbacks, and the application "consumes" them.

### Posting Callbacks

Handlers post callbacks via `PostCallback(CallbackMsg)`. This method also interacts with the `AsyncJobManager` to satisfy any pending asynchronous jobs associated with the callback's `JobID` [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:241]().

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:235-242]()

### Retrieving Callbacks

Application code retrieves callbacks using several patterns:

| Method | Behavior | Return Type |
|--------|----------|-------------|
| `GetCallback()` | Non-blocking retrieval from queue [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:186-193]() | `CallbackMsg?` |
| `WaitForCallback()` | Blocks until a callback is available [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:199-202]() | `CallbackMsg` |
| `WaitForCallback(TimeSpan)` | Blocks for a duration [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:211-218]() | `CallbackMsg?` |
| `WaitForCallbackAsync()` | Asynchronously awaits a callback [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:226-229]() | `Task<CallbackMsg>` |

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:186-229]()

## CallbackManager Utility

While `SteamClient` provides the raw queue, the `CallbackManager` class provides a higher-level API for routing callbacks to specific functions via subscriptions [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:22-24]().

**Callback Dispatch Logic**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CM as "CallbackManager"
    participant SC as "SteamClient"
    participant CB as "CallbackBase"

    App->>CM: Subscribe<T>(action)
    CM->>CB: Create Internal.Callback
    App->>CM: RunCallbacks()
    CM->>SC: GetCallback()
    SC-->>CM: CallbackMsg
    CM->>CB: Run(msg)
    CB->>App: Invoke Action<T>
```

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:51-60](), [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs:58-66]()

### JobID Filtering
Subscriptions can be filtered by `JobID`. If a subscription is created with a specific `JobID`, the `CallbackManager` will only trigger the action if the incoming callback's `JobID` matches [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs:61]().

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:125-134](), [SteamKit2/Tests/CallbackManagerFacts.cs:112-129]()

## Connection Lifecycle Integration

`SteamClient` translates low-level connection events into callbacks that application code can handle:

- **Connected**: When the network layer connects, `SteamClient` posts a `ConnectedCallback` [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs:15-20]().
- **Disconnected**: When the connection is lost or closed, it posts a `DisconnectedCallback` containing a `UserInitiated` flag [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs:27-39]().

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:328-351](), [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs:6-41]()

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/IConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/IConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/NetFilterEncryptionWithHMAC.cs](SteamKit2/SteamKit2/Networking/Steam3/NetFilterEncryptionWithHMAC.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/WebSocketConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/WebSocketConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs](SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs](SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs](SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs](SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs)
- [SteamKit2/SteamKit2/Util/CryptoHelper.cs](SteamKit2/SteamKit2/Util/CryptoHelper.cs)
- [SteamKit2/SteamKit2/Util/KeyDictionary.cs](SteamKit2/SteamKit2/Util/KeyDictionary.cs)
- [SteamKit2/Tests/ServerRecordFacts.cs](SteamKit2/Tests/ServerRecordFacts.cs)
- [SteamKit2/Tests/SmartCMServerListFacts.cs](SteamKit2/Tests/SmartCMServerListFacts.cs)
- [SteamKit2/Tests/WebSocketUriFacts.cs](SteamKit2/Tests/WebSocketUriFacts.cs)

</details>



This page describes how SteamKit2 manages connections to Steam's CM (Connection Manager) servers. This includes the connection lifecycle, server selection, protocol support (TCP, UDP, WebSocket), and the quality tracking system that ensures reliable connections.

For information about message dispatching after a connection is established, see [SteamClient and Message Dispatching](#2.1). For callback delivery mechanisms, see [Callbacks and AsyncJobs](#2.3).

## CMClient: The Connection Manager

The `CMClient` class ([SteamKit2/Steam/CMClient.cs:23]()) is the base class responsible for managing the underlying connection to Steam's CM servers. It is an abstract class that handles:

- Connection setup and teardown
- Protocol negotiation and encryption
- Session management (SessionID, SteamID, SessionToken)
- Heartbeat scheduling
- Server quality tracking via `SmartCMServerList` ([SteamKit2/Steam/CMClient.cs:38]())

Key properties exposed by `CMClient`:

| Property | Type | Description |
|----------|------|-------------|
| `IsConnected` | `bool` | Whether the client is currently connected to a CM server |
| `SessionID` | `int?` | Session ID assigned after successful logon |
| `SteamID` | `SteamID?` | Steam ID assigned after successful logon |
| `SessionToken` | `ulong` | Session token assigned by the AM (Account Manager) |
| `CurrentEndPoint` | `EndPoint?` | The endpoint currently connected to |
| `LocalIP` | `IPAddress?` | Local IP address of the connection |
| `PublicIP` | `IPAddress?` | Public IP address as seen by Steam |
| `CellID` | `uint?` | Recommended Steam cell ID for this connection |

**Sources:** [SteamKit2/Steam/CMClient.cs:23-117]()

## Connection Lifecycle

The connection lifecycle in SteamKit2 follows a structured state machine with distinct phases:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> ServerSelection: "Connect() called"
    ServerSelection --> Connecting: "Server chosen"
    Connecting --> EncryptionHandshake: "TCP/UDP connected"
    Connecting --> WebSocketHandshake: "WebSocket connected"
    EncryptionHandshake --> SendClientHello: "Encryption established"
    WebSocketHandshake --> SendClientHello: "WebSocket ready"
    SendClientHello --> Connected: "Encrypted channel ready"
    Connected --> Disconnected: "Disconnect() or error"
    Connecting --> Disconnected: "Connection failed"
    ServerSelection --> Disconnected: "No servers available"
    
    note right of Connected
        Session properties populated:
        - SessionID
        - SteamID
        - CellID
        - PublicIP
    end note
```

### Connection Process

The connection process is initiated by calling `CMClient.Connect()` ([SteamKit2/Steam/CMClient.cs:170]()).

1. **Server Selection**: If no server is explicitly provided, `SmartCMServerList.GetNextServerCandidate()` is called to select an appropriate CM server based on configured protocol types ([SteamKit2/Steam/CMClient.cs:176-193]()).

2. **Connection Creation**: A connection implementation is created based on protocol type ([SteamKit2/Steam/CMClient.cs:411-427]()):
   - `ProtocolTypes.WebSocket` → `WebSocketConnection` ([SteamKit2/Networking/Steam3/WebSocketConnection.cs:8]())
   - `ProtocolTypes.Tcp` → `TcpConnection` ([SteamKit2/Networking/Steam3/TcpConnection.cs:14]()) wrapped in `EnvelopeEncryptedConnection` ([SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:10]())
   - `ProtocolTypes.Udp` → `UdpConnection` ([SteamKit2/Networking/Steam3/UdpConnection.cs:18]()) wrapped in `EnvelopeEncryptedConnection`

3. **Event Subscription**: The connection's events are subscribed to ([SteamKit2/Steam/CMClient.cs:223-225]()):
   - `NetMsgReceived` - For incoming messages
   - `Connected` - For successful connection
   - `Disconnected` - For disconnection events

4. **Connection Attempt**: The connection's `Connect()` method is invoked with the endpoint and timeout ([SteamKit2/Steam/CMClient.cs:234]()).

5. **ClientHello**: Upon successful connection, `CMClient.OnClientConnected()` sends a `ClientHello` message ([SteamKit2/Steam/CMClient.cs:396-403]()).

**Sources:** [SteamKit2/Steam/CMClient.cs:170-239](), [SteamKit2/Steam/CMClient.cs:396-403](), [SteamKit2/Steam/CMClient.cs:411-427]()

### Disconnection Process

Disconnection can be user-initiated or automatic (due to network errors or server closure):

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CMClient as "CMClient"
    participant Connection as "IConnection"
    participant SmartCMServerList as "SmartCMServerList"
    
    App->>CMClient: "Disconnect()"
    CMClient->>CMClient: "lock(connectionLock)"
    CMClient->>CMClient: "heartBeatFunc.Stop()"
    CMClient->>CMClient: "Cancel connection task"
    CMClient->>Connection: "Disconnect(userInitiated=true)"
    Connection->>Connection: "Shutdown socket"
    Connection->>CMClient: "Disconnected event"
    CMClient->>CMClient: "IsConnected = false"
    CMClient->>CMClient: "SessionID = null"
    CMClient->>CMClient: "SteamID = null"
    CMClient->>CMClient: "OnClientDisconnected()"
```

When disconnection occurs, `CMClient` cleans up the session ([SteamKit2/Steam/CMClient.cs:460-491]()):
- Stops the heartbeat function ([SteamKit2/Steam/CMClient.cs:460]())
- Clears session state (SessionID, SteamID) ([SteamKit2/Steam/CMClient.cs:476-477]())
- Marks the server quality if it was a bad connection ([SteamKit2/Steam/CMClient.cs:470-474]())
- Invokes `OnClientDisconnected()` for subclasses to handle.

**Sources:** [SteamKit2/Steam/CMClient.cs:244-268](), [SteamKit2/Steam/CMClient.cs:460-491]()

## Connection Types and Protocol Support

SteamKit2 supports three connection protocols through the `IConnection` interface ([SteamKit2/Networking/Steam3/IConnection.cs]()), each with different characteristics:

```mermaid
graph TB
    subgraph "Connection Implementations"
        IConnection["IConnection interface"]
        TcpConnection["TcpConnection"]
        UdpConnection["UdpConnection"]
        WebSocketConnection["WebSocketConnection"]
        
        IConnection --> TcpConnection
        IConnection --> UdpConnection
        IConnection --> WebSocketConnection
    end
    
    subgraph "Encryption Layer"
        EnvelopeEncryptedConnection["EnvelopeEncryptedConnection"]
    end
    
    subgraph "Usage by CMClient"
        CMClient_CreateConnection["CMClient.CreateConnection()"]
    end
    
    TcpConnection --> EnvelopeEncryptedConnection
    UdpConnection --> EnvelopeEncryptedConnection
    WebSocketConnection -.->|"Built-in encryption"| CMClient_CreateConnection
    EnvelopeEncryptedConnection --> CMClient_CreateConnection
    
    note1["TcpConnection: Reliable, ordered<br/>Header: length + 'VT01' magic"]
    note2["UdpConnection: Custom reliability layer<br/>Sequence numbers + ACKs"]
    note3["WebSocketConnection: WSS over HTTPS<br/>Built-in TLS encryption"]
    
    TcpConnection -.-> note1
    UdpConnection -.-> note2
    WebSocketConnection -.-> note3
```

### TCP Connection

`TcpConnection` ([SteamKit2/Networking/Steam3/TcpConnection.cs:14]()) provides a reliable, ordered byte stream:

- **Magic Header**: Each packet includes a 4-byte length followed by the magic value `0x31305456` ("VT01") ([SteamKit2/Networking/Steam3/TcpConnection.cs:16](), [SteamKit2/Networking/Steam3/TcpConnection.cs:282-313]())
- **Network Thread**: Runs a dedicated thread (`NetLoop`) that polls for readable data ([SteamKit2/Networking/Steam3/TcpConnection.cs:222-280]())
- **Encryption**: Wrapped by `EnvelopeEncryptedConnection` ([SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:12]()) for channel encryption.

### UDP Connection

`UdpConnection` ([SteamKit2/Networking/Steam3/UdpConnection.cs:18]()) implements a custom reliability layer over UDP:

- **Sequence Numbers**: Each packet has sequence numbers for ordering and reliability ([SteamKit2/Networking/Steam3/UdpConnection.cs:63-87]())
- **ACK System**: Explicit acknowledgments for received packets ([SteamKit2/Networking/Steam3/UdpConnection.cs:266-268]())
- **Resend Logic**: Unacknowledged packets are resent after `RESEND_DELAY` (3 seconds) ([SteamKit2/Networking/Steam3/UdpConnection.cs:32](), [SteamKit2/Networking/Steam3/UdpConnection.cs:308-336]())
- **Connection State**: Maintains connection state through challenge-response handshake ([SteamKit2/Networking/Steam3/UdpConnection.cs:562-597]())
- **Multi-packet Messages**: Large messages are split into multiple UDP packets with sequencing ([SteamKit2/Networking/Steam3/UdpConnection.cs:204-257]())

Key constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `RESEND_DELAY` | 3 seconds | Time before resending unacknowledged packets |
| `TIMEOUT_DELAY` | 60 seconds | Connection timeout threshold |
| `RESEND_COUNT` | 3 packets | Maximum packets to resend at once |
| `AHEAD_COUNT` | 5 packets | Maximum unacknowledged packets allowed |

### WebSocket Connection

`WebSocketConnection` ([SteamKit2/Networking/Steam3/WebSocketConnection.cs:8]()) uses secure WebSocket (WSS) over HTTPS, providing built-in TLS encryption. It utilizes `WebSocketContext` ([SteamKit2/Networking/Steam3/WebSocketContext.cs:15]()) to manage the underlying `ClientWebSocket` state.

**Sources:** [SteamKit2/Networking/Steam3/TcpConnection.cs:14-359](), [SteamKit2/Networking/Steam3/UdpConnection.cs:18-620](), [SteamKit2/Steam/CMClient.cs:411-427]()

## Server Discovery and Selection

The server discovery system uses a multi-tiered fallback approach to ensure connectivity even when preferred sources are unavailable:

```mermaid
flowchart TD
    Start["SmartCMServerList.GetNextServerCandidate()"] --> CheckCache{"Server list<br/>cached?"}
    CheckCache -->|"Yes, fresh"| SelectServer["Select best server<br/>from cache"]
    CheckCache -->|"Yes, stale"| RefreshNeeded{"AllowDirectoryFetch?"}
    CheckCache -->|"No"| FetchProvider["Fetch from<br/>IServerListProvider"]
    
    RefreshNeeded -->|"Yes"| CallAPI["Call SteamDirectory API<br/>(ISteamDirectory/GetCMListForConnect)"]
    RefreshNeeded -->|"No"| FetchProvider
    
    CallAPI --> APISuccess{"API returned<br/>servers?"}
    APISuccess -->|"Yes"| UpdateProvider["Update provider<br/>cache with results"]
    APISuccess -->|"No"| FetchProvider
    
    FetchProvider --> ProviderSuccess{"Provider has<br/>servers?"}
    ProviderSuccess -->|"Yes"| SelectServer
    ProviderSuccess -->|"No"| TryAPIAgain{"Already tried<br/>API?"}
    
    TryAPIAgain -->|"No"| CallAPI
    TryAPIAgain -->|"Yes"| UseDefaults["Use default fallback servers:<br/>- DefaultServerWebsocket<br/>- DefaultServerNetfilter"]
    
    UpdateProvider --> SelectServer
    UseDefaults --> SelectServer
    SelectServer --> End["Return ServerRecord"]
```

### SmartCMServerList

The `SmartCMServerList` class ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:31]()) manages server selection with quality tracking:

**Server Selection Algorithm** ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:345-370]()):

1. Reset servers marked bad more than `BadConnectionMemoryTimeSpan` ago (default: 5 minutes) ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:351-356]())
2. Filter servers by supported protocol types.
3. Order by:
   - Primary: `LastBadConnectionTimeUtc` (servers never marked bad first).
   - Secondary: Original list index (preserves server order).
4. Return the first matching server.

**Quality Tracking**:
- Servers are marked `Good` when connection succeeds ([SteamKit2/Steam/CMClient.cs:440-447]()).
- Servers are marked `Bad` when connection fails or certain errors occur ([SteamKit2/Steam/CMClient.cs:470-474]()).
- When marking bad, all endpoints for the host are marked ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:296-301]()).

**Refresh Policy** ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:122-200]()):
- Server list is considered fresh for 7 days (`ServerListBeforeRefreshTimeSpan`).
- After expiry, attempts to refresh from `SteamDirectory` API ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:139]()).
- Falls back to provider cache, then to hard-coded defaults ([SteamKit2/Steam/Discovery/SmartCMServerList.cs:63-71]()).

**Sources:** [SteamKit2/Steam/Discovery/SmartCMServerList.cs:31-441](), [SteamKit2/Steam/CMClient.cs:440-447](), [SteamKit2/Steam/CMClient.cs:470-474]()

### SteamDirectory API

The `SteamDirectory` class ([SteamKit2/Steam/WebAPI/SteamDirectory.cs:14]()) queries Steam's Web API to fetch the current server list:

- **Endpoint**: `ISteamDirectory/GetCMListForConnect` (version 1) ([SteamKit2/Steam/WebAPI/SteamDirectory.cs:60]())
- **Parameters**: 
  - `cellid`: The cell ID from configuration ([SteamKit2/Steam/WebAPI/SteamDirectory.cs:50]())
  - `maxcount` (optional): Maximum servers to return per type ([SteamKit2/Steam/WebAPI/SteamDirectory.cs:55]())
- **Response**: Returns both WebSocket and netfilter (TCP/UDP) servers ([SteamKit2/Steam/WebAPI/SteamDirectory.cs:82-88]()).

**Sources:** [SteamKit2/Steam/WebAPI/SteamDirectory.cs:43-97]()

### ServerRecord

`ServerRecord` ([SteamKit2/Steam/Discovery/ServerRecord.cs:10]()) encapsulates server connection information:

```csharp
public class ServerRecord
{
    public EndPoint EndPoint { get; }        // IPEndPoint or DnsEndPoint
    public ProtocolTypes ProtocolTypes { get; } // Tcp, Udp, WebSocket, or combination
}
```

Factory methods include `CreateSocketServer` ([SteamKit2/Steam/Discovery/ServerRecord.cs:68]()) and `CreateWebSocketServer` ([SteamKit2/Steam/Discovery/ServerRecord.cs:102]()).

**Sources:** [SteamKit2/Steam/Discovery/ServerRecord.cs:10-189]()

## Encryption Layers

For TCP and UDP, SteamKit2 uses an envelope encryption layer ([SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs]()) to secure the data channel.

1. **Handshake**: Upon connection, the server sends `EMsg.ChannelEncryptRequest` ([SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:121]()).
2. **Key Exchange**: The client generates a temporary 32-byte session key, encrypts it with Steam's RSA public key, and sends it back via `EMsg.ChannelEncryptResponse` ([SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:155-180]()).
3. **Symmetric Encryption**: Subsequent traffic is encrypted using AES/CBC/PKCS7 via `NetFilterEncryptionWithHMAC` ([SteamKit2/Networking/Steam3/NetFilterEncryptionWithHMAC.cs]()).

**Sources:** [SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:88-189](), [SteamKit2/Util/CryptoHelper.cs:21-37]()

## Heartbeat and Session Maintenance

After successful logon, `CMClient` maintains the connection through periodic heartbeats:

```mermaid
sequenceDiagram
    participant Server as "CM Server"
    participant CMClient as "CMClient"
    participant heartBeatFunc as "ScheduledFunction"
    
    Server->>CMClient: "ClientLogOnResponse<br/>(eresult=OK)"
    CMClient->>CMClient: "Extract heartbeat interval"
    CMClient->>heartBeatFunc: "Stop()"
    CMClient->>heartBeatFunc: "Set Delay = interval"
    CMClient->>heartBeatFunc: "Start()"
    
    loop Every heartbeat interval
        heartBeatFunc->>CMClient: "Execute callback"
        CMClient->>Server: "ClientHeartBeat message"
    end
```

The heartbeat mechanism ([SteamKit2/Steam/CMClient.cs:151-154]()) uses a `ScheduledFunction` to send `EMsg.ClientHeartBeat` messages. It is initialized in the constructor and started after logon.

**Sources:** [SteamKit2/Steam/CMClient.cs:133](), [SteamKit2/Steam/CMClient.cs:151-154](), [SteamKit2/Steam/CMClient.cs:571-608]()

## Thread Safety and Concurrency

Connection management employs several concurrency controls:

- **connectionLock** ([SteamKit2/Steam/CMClient.cs:128]()): Serializes connection setup and teardown.
- **connectionCancellation** ([SteamKit2/Steam/CMClient.cs:129]()): A `CancellationTokenSource` that allows clean cancellation of in-progress connection tasks.
- **volatile connection reference** ([SteamKit2/Steam/CMClient.cs:131]()): The `IConnection` reference is marked `volatile` for safe access across threads.

**Sources:** [SteamKit2/Steam/CMClient.cs:128-131](), [SteamKit2/Steam/CMClient.cs:172-238]()

---

# Page: Callbacks and AsyncJobs

# Callbacks and AsyncJobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs](SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs](SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs)
- [SteamKit2/SteamKit2/Types/JobID.cs](SteamKit2/SteamKit2/Types/JobID.cs)
- [SteamKit2/SteamKit2/Util/ValueStopwatch.cs](SteamKit2/SteamKit2/Util/ValueStopwatch.cs)
- [SteamKit2/Tests/AsyncJobFacts.cs](SteamKit2/Tests/AsyncJobFacts.cs)
- [SteamKit2/Tests/CallbackManagerFacts.cs](SteamKit2/Tests/CallbackManagerFacts.cs)
- [SteamKit2/Tests/Helpers/ConnectedSteamClient.cs](SteamKit2/Tests/Helpers/ConnectedSteamClient.cs)

</details>



## Purpose

This page explains SteamKit's callback and async job systems, which are fundamental patterns for handling asynchronous operations in Steam communications. The callback system provides a way to respond to events initiated by Steam, while the async job system offers a modern Task-based approach for handling request-response flows with unique job identifiers.

Both systems work together to form the core asynchronous communication model in SteamKit.

## Overview

```mermaid
graph TD
    subgraph "Client Application"
        App["User Code"]
        CM["CallbackManager"]
    end
    
    subgraph "SteamKit Core"
        SteamClient["SteamClient"]
        Handlers["ClientMsgHandlers"]
        CallbackQueue["callbackQueue BufferBlock CallbackMsg"]
        JobManager["AsyncJobManager"]
    end
    
    subgraph "Steam Network"
        Steam["Steam Servers"]
    end
    
    App -- "Subscribe" --> CM
    App -- "Initiate request (returns AsyncJob)" --> Handlers
    CM -- "Register" --> SteamClient
    Handlers -- "Send message with JobID" --> SteamClient
    SteamClient -- "Post callbacks" --> CallbackQueue
    CallbackQueue -- "Process callbacks" --> CM
    SteamClient -- "Complete job" --> JobManager
    JobManager -- "Complete AsyncJob Task" --> App
```

SteamKit uses two complementary systems to handle asynchronous communication with Steam:

1.  **Callback System**: A message-passing mechanism where Steam events are delivered as callback messages that can be processed by your application.
2.  **AsyncJob System**: A Task-based system for tracking request-response pairs using unique job identifiers, allowing for a more modern async/await pattern.

Sources:
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:17-41]()
- [SteamKit2/SteamKit2/Types/JobID.cs:15-18]()
- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:6-16]()

## Callback System

### Core Components

```mermaid
classDiagram
    class CallbackMsg {
        +JobID JobID
    }
    
    class SteamClient {
        -BufferBlock~CallbackMsg~ callbackQueue
        +CallbackMsg GetCallback()
        +CallbackMsg WaitForCallback()
        +Task~CallbackMsg~ WaitForCallbackAsync()
        +void PostCallback(CallbackMsg msg)
    }
    
    class CallbackManager {
        +bool RunCallbacks()
        +bool RunWaitCallbacks(TimeSpan timeout)
        +void RunWaitAllCallbacks(TimeSpan timeout)
        +Task RunWaitCallbackAsync()
        +IDisposable Subscribe~TCallback~(Action~TCallback~ callbackFunc)
        +IDisposable Subscribe~TCallback~(JobID jobID, Action~TCallback~ callbackFunc)
    }
    
    class CallbackBase {
        <<abstract>>
        +Type CallbackType
        +ValueTask Run(CallbackMsg callback)
    }
    
    class "Callback~TCall~" {
        +JobID JobID
        +Action~TCall~ OnRun
    }

    CallbackBase <|-- "Callback~TCall~"
    "Callback~TCall~" ..> CallbackMsg : handles
```

The callback system is built around the `CallbackMsg` base class, which all specific callbacks derive from.

#### CallbackMsg Base Class

The `CallbackMsg` class is the foundation of the callback system. It contains a `JobID` which defaults to `JobID.Invalid` if the callback is not associated with a specific request [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs:12-26]().

#### SteamClient Callback Handling

`SteamClient` manages the internal `BufferBlock<CallbackMsg>` queue.
- `PostCallback(CallbackMsg msg)`: Adds a callback to the queue for application consumption.
- `GetCallback()`: A non-blocking call to retrieve the next available callback.
- `WaitForCallback()`: Blocking calls (with or without timeouts) to retrieve callbacks.
- `WaitForCallbackAsync()`: Asynchronously awaits the next callback in the queue.

Sources:
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMsg.cs:12-26]()

### CallbackManager

The `CallbackManager` class provides a higher-level interface for routing callbacks to specific functions [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:22-41]().

1.  **Running Callbacks**: Methods like `RunCallbacks()` and `RunWaitCallbacks()` retrieve callbacks from the `SteamClient` and execute registered handlers [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:51-106]().
2.  **Subscribing**: The `Subscribe<TCallback>` method allows users to register an `Action<T>` or `Func<T, Task>` to be executed when a callback of type `T` is processed [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:125-167]().
3.  **Filtering**: Subscriptions can be filtered by a specific `JobID`. If `JobID.Invalid` is used, the handler receives all callbacks of that type [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs:61-61]().

Sources:
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:22-167]()
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr_Internals.cs:17-113]()

## AsyncJob System

The AsyncJob system provides a modern Task-based approach to handle request-response operations.

### Core Components

```mermaid
classDiagram
    class JobID {
        +static JobID Invalid
        +ulong Value
    }
    
    class AsyncJob {
        <<abstract>>
        +JobID JobID
        +TimeSpan Timeout
        +Heartbeat()
    }
    
    class "AsyncJob~T~" {
        +Task~T~ ToTask()
        +GetAwaiter()
    }
    
    class AsyncJobManager {
        -ConcurrentDictionary~JobID, AsyncJob~ asyncJobs
        +StartJob(AsyncJob asyncJob)
        +TryCompleteJob(JobID jobId, CallbackMsg callback)
        +FailJob(JobID jobId)
        +CancelTimedoutJobs()
    }
    
    AsyncJob <|-- "AsyncJob~T~"
    AsyncJobManager o-- AsyncJob : tracks
```

### JobID and AsyncJob

`JobID` is a unique identifier used to correlate requests sent to Steam with responses received back [SteamKit2/SteamKit2/Types/JobID.cs:18-23]().

`AsyncJob<T>` wraps a `TaskCompletionSource<T>`. When a `CallbackMsg` with a matching `JobID` is posted to the client, the `AsyncJobManager` identifies the pending job and completes the underlying task [SteamKit2/SteamKit2/Types/JobID.cs:159-211]().

Sources:
- [SteamKit2/SteamKit2/Types/JobID.cs:18-211]()
- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:34-52]()

### AsyncJobManager Lifecycle

The `AsyncJobManager` tracks all active `AsyncJob` instances in a `ConcurrentDictionary` [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:8-16]().

- **Registration**: Jobs register themselves with the manager upon construction [SteamKit2/SteamKit2/Types/JobID.cs:123-126]().
- **Completion**: When a callback arrives, `TryCompleteJob` is called. If the callback satisfies the job requirements, the job is removed from the manager [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:34-52]().
- **Timeouts**: The manager periodically runs `CancelTimedoutJobs` via a `ScheduledFunction`. By default, jobs time out after 10 seconds unless a `Heartbeat` is received [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:122-135](), [SteamKit2/SteamKit2/Types/JobID.cs:101-101]().
- **Failure**: Jobs can be explicitly failed due to remote errors or connection loss [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:74-86]().

Sources:
- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs:8-135]()
- [SteamKit2/SteamKit2/Types/JobID.cs:88-152]()

### Error Handling in AsyncJobs

AsyncJobs handle failures through two primary mechanisms:
1.  **Remote Failure**: If Steam indicates a request failed, the task is faulted with an `AsyncJobFailedException` [SteamKit2/SteamKit2/Types/JobID.cs:228-232]().
2.  **Timeout/Local Failure**: If no response is received or the client disconnects, the task is marked as canceled [SteamKit2/SteamKit2/Types/JobID.cs:219-223]().

Sources:
- [SteamKit2/SteamKit2/Types/JobID.cs:214-233]()
- [SteamKit2/Tests/AsyncJobFacts.cs:17-27]()
- [SteamKit2/Tests/AsyncJobFacts.cs:147-161]()

## Summary of Usage Patterns

| Pattern | Mechanism | Best Use Case |
| :--- | :--- | :--- |
| **Global Events** | `CallbackManager.Subscribe<T>` | Login status, friend activity, connection changes. |
| **Request-Response** | `await client.Handler.DoWork()` | Fetching app details, requesting account info. |
| **Manual Processing** | `steamClient.GetCallback()` | Custom game loops or low-level message handling. |

Sources:
- [SteamKit2/SteamKit2/Steam/SteamClient/CallbackMgr/CallbackMgr.cs:118-145]()
- [SteamKit2/Tests/AsyncJobFacts.cs:46-58]()

---

# Page: Steam Network Protocol

# Steam Network Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/Misc/emsg_list_detailed.txt](Resources/Misc/emsg_list_detailed.txt)
- [Resources/SteamLanguage/emsg.steamd](Resources/SteamLanguage/emsg.steamd)
- [Resources/SteamLanguage/enums.steamd](Resources/SteamLanguage/enums.steamd)
- [Resources/SteamLanguage/eresult.steamd](Resources/SteamLanguage/eresult.steamd)
- [Resources/SteamLanguage/gamecoordinator.steamd](Resources/SteamLanguage/gamecoordinator.steamd)
- [Resources/SteamLanguage/header.steamd](Resources/SteamLanguage/header.steamd)
- [Resources/SteamLanguage/netheader.steamd](Resources/SteamLanguage/netheader.steamd)
- [Resources/SteamLanguage/steammsg.steamd](Resources/SteamLanguage/steammsg.steamd)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs)

</details>



## Purpose and Scope

This page provides an overview of Steam's network protocol as implemented in SteamKit2. It covers the fundamental structure of messages exchanged with Steam servers, the distinction between legacy binary messages and modern protobuf-based messages, and the code generation pipeline that produces C# protocol definitions from `.steamd` DSL files.

For information about specific message types and the EMsg enumeration, see [Message Types (EMsg)](#3.1). For details on serialization mechanisms and header types, see [Message Serialization](#3.2). For the layered network stack including UDP/TCP/WebSocket transport, see [Network Protocol Stack](#3.3).

---

## Protocol Overview

The Steam network protocol defines how messages are structured, serialized, and exchanged between clients and various Steam server types (CM servers, game coordinators, etc.). The protocol has evolved over time, resulting in two primary message formats:

1. **Legacy Binary Messages** - Older message format with fixed binary structures.
2. **Protobuf Messages** - Modern format using Protocol Buffers for flexible serialization.

All messages include a header that identifies the message type (`EMsg`) and routing information (job IDs), followed by the message payload. SteamKit2 uses code generation to create C# classes from protocol definitions, ensuring type-safe message handling.

Title: Steam Message Flow
```mermaid
graph TB
    SteamServer["Steam Server<br/>(CM/GC/etc)"]
    NetworkLayer["Network Layer<br/>TcpConnection/UdpConnection/WebSocket"]
    Encryption["EnvelopeEncryption"]
    Deserialize["Message Deserialization"]
    Header["Header Parsing<br/>MsgHdr/ExtendedClientMsgHdr/MsgHdrProtoBuf"]
    Body["Body Parsing<br/>ISteamSerializable or Protobuf"]
    Dispatcher["SteamClient Dispatcher"]
    
    SteamServer -->|"Encrypted Bytes"| NetworkLayer
    NetworkLayer --> Encryption
    Encryption -->|"Decrypted Bytes"| Deserialize
    Deserialize --> Header
    Deserialize --> Body
    Header --> Dispatcher
    Body --> Dispatcher
    Dispatcher -->|"Typed Message"| Handlers["ClientMsgHandler instances"]
```

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-50](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-32]()

---

## Message Format Structure

Every Steam protocol message consists of two parts: a **header** and a **body**. The header format varies depending on the message type, but all headers share the purpose of identifying the message and providing routing information.

### Message Header Types

SteamKit2 supports three distinct header types, represented by classes implementing `ISteamSerializableHeader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:17-20]():

| Header Type | Class | Used For | Size | Key Fields |
|------------|-------|----------|------|------------|
| Basic | `MsgHdr` | Simple legacy messages | 20 bytes | `Msg`, `TargetJobID`, `SourceJobID` |
| Extended | `ExtendedClientMsgHdr` | Client messages with session info | 36 bytes | `Msg`, `SteamID`, `SessionID`, Job IDs |
| Protobuf | `MsgHdrProtoBuf` | Modern protobuf messages | Variable | `Msg`, `HeaderLength`, `Proto` (CMsgProtoBufHeader) |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:228-372](), [Resources/SteamLanguage/header.steamd:6-37]()

### Header Field Layout

Title: Header Structure Comparison
```mermaid
graph LR
    subgraph "MsgHdr [SteamLanguageInternal.cs:228]"
        M1["EMsg (4)"]
        T1["TargetJobID (8)"]
        S1["SourceJobID (8)"]
    end
    
    subgraph "ExtendedClientMsgHdr [SteamLanguageInternal.cs:267]"
        M2["EMsg (4)"]
        HS["HeaderSize (1)"]
        HV["HeaderVersion (2)"]
        T2["TargetJobID (8)"]
        S2["SourceJobID (8)"]
        HC["HeaderCanary (1)"]
        SI["SteamID (8)"]
        SE["SessionID (4)"]
    end
    
    subgraph "MsgHdrProtoBuf [SteamLanguageInternal.cs:332]"
        M3["EMsg | 0x80000000 (4)"]
        HL["HeaderLength (4)"]
        PB["CMsgProtoBufHeader (variable)"]
    end
```

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:228-372]()

---

## Binary vs Protobuf Messages

The Steam protocol distinguishes between binary and protobuf messages using a bitmask on the `EMsg` value [Resources/SteamLanguage/header.steamd:33](). This allows the protocol to support both legacy and modern message formats simultaneously.

### EMsg Encoding

The `EMsg` field uses bit 31 (`0x80000000`) as a protobuf flag. If this bit is set, the message uses `MsgHdrProtoBuf` and contains a protobuf-serialized body.

### Message Type Comparison

| Aspect | Binary Messages | Protobuf Messages |
|--------|----------------|-------------------|
| **Header** | `MsgHdr` or `ExtendedClientMsgHdr` | `MsgHdrProtoBuf` |
| **Body** | Implements `ISteamSerializable` | Protobuf message class |
| **Serialization** | Manual binary read/write | protobuf-net library |
| **Flexibility** | Fixed structure | Extensible with backward compatibility |
| **Example EMsg** | `ClientLogOn` (751) | `ServiceMethodCallFromClient` (151 \| 0x80000000) |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-16](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:332-372](), [Resources/SteamLanguage/emsg.steamd:1-41]()

---

## Code Generation Pipeline

SteamKit2's protocol implementation is largely generated from custom `.steamd` files, which use a domain-specific language to define message structures. This ensures consistency and reduces manual coding errors.

Title: SteamKit2 Code Generation Pipeline
```mermaid
flowchart LR
    subgraph "Protocol Definitions"
        STEAMD["*.steamd files<br/>emsg.steamd<br/>enums.steamd<br/>steammsg.steamd<br/>header.steamd"]
        PROTO["*.proto files<br/>Protobuf definitions"]
    end
    
    subgraph "Code Generators"
        SLP["SteamLanguageParser<br/>C# code generator"]
        PBN["protobuf-net<br/>Protobuf compiler"]
    end
    
    subgraph "Generated Code"
        EMSG["EMsg enumeration<br/>SteamLanguage.cs<br/>~5000 message types"]
        STRUCTS["Message structures<br/>SteamLanguageInternal.cs<br/>ISteamSerializable classes"]
        PBMSG["Protobuf classes<br/>*.cs<br/>IExtensible classes"]
    end
    
    STEAMD -->|"Parse DSL"| SLP
    SLP --> EMSG
    SLP --> STRUCTS
    PROTO -->|"Compile"| PBN
    PBN --> PBMSG
```

**Sources:** [Resources/SteamLanguage/emsg.steamd:1-50](), [Resources/SteamLanguage/steammsg.steamd:1-50](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:1-12]()

### SteamLanguage DSL Syntax

The `.steamd` files use a custom syntax to define protocol structures. For example, `steammsg.steamd` defines the `MsgClientLogon` structure [Resources/SteamLanguage/steammsg.steamd:44-75]().

### Generated Output

The `SteamLanguageParser` tool processes these files and generates two primary C# files:

1. **SteamLanguage.cs** - Contains the `EMsg` enumeration with all ~5000+ message type identifiers [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-13]().
2. **SteamLanguageInternal.cs** - Contains the `ISteamSerializable` interface and concrete message classes like `UdpHeader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-109]().

---

## Serialization System

### ISteamSerializable Interface

Legacy binary messages implement the `ISteamSerializable` interface, which requires manual serialization logic [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-16]():

```csharp
public interface ISteamSerializable
{
    void Serialize(Stream stream);
    void Deserialize(Stream stream);
}
```

The `MsgHdr` class demonstrates binary serialization using `BinaryWriter` and `BinaryReader` [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:246-264]().

### Protobuf Serialization

Modern protobuf messages use the `protobuf-net` library. The `MsgHdrProtoBuf` class handles the header portion of these messages, including the `CMsgProtoBufHeader` [Resources/SteamLanguage/header.steamd:31-37]().

---

## Message Type Organization

The `EMsg` enumeration organizes message types into logical ranges using base values [Resources/SteamLanguage/emsg.steamd:7-140]().

### EMsg Base Ranges

| Base Name | Value | Purpose |
|-----------|-------|---------|
| `BaseGeneral` | 100 | General messages for all server types |
| `BaseShell` | 200 | Shell/infrastructure messages |
| `BaseGM` | 300 | Game Master server messages |
| `BaseClient` | 700 | Client-to-CM messages |
| `BaseGameServer` | 900 | Game server messages |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:17-110](), [Resources/SteamLanguage/emsg.steamd:7-140]()

---

## Summary

The Steam Network Protocol in SteamKit2 provides a comprehensive framework for message exchange:

1. **Dual Format Support** - Handles both legacy binary and modern protobuf messages.
2. **Code Generation** - Uses `.steamd` DSL files to generate type-safe C# protocol definitions.
3. **Header Variety** - Supports multiple header types for different use cases.
4. **Organized Message Types** - Thousands of message types organized by base ranges.

For information on the specific bits and bytes of the network transport, see [Network Protocol Stack](#3.3).

**Sources:** [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:1-100](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:1-400](), [Resources/SteamLanguage/emsg.steamd:1-100]()

---

# Page: Message Types (EMsg)

# Message Types (EMsg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/Misc/emsg_list_detailed.txt](Resources/Misc/emsg_list_detailed.txt)
- [Resources/SteamLanguage/emsg.steamd](Resources/SteamLanguage/emsg.steamd)
- [Resources/SteamLanguage/enums.steamd](Resources/SteamLanguage/enums.steamd)
- [Resources/SteamLanguage/eresult.steamd](Resources/SteamLanguage/eresult.steamd)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgAuth.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgAuth.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgBase.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgBase.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgBroadcast.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgBroadcast.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgClientMetrics.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgClientMetrics.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgClientServer.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgClientServer.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgClientServer2.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgClientServer2.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgContentSystem.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgContentSystem.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgDepotBuilder.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgDepotBuilder.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgEcon.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgEcon.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgMarketingMessages.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgMarketingMessages.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgPlayer.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgPlayer.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgStore.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgStore.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgStoreBrowse.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgStoreBrowse.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgUserAccount.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgUserAccount.cs)

</details>



This page documents the message types used in the Steam protocol as represented by the `EMsg` enumeration in SteamKit2. These message types identify the purpose and structure of packets exchanged between Steam clients and servers. For information about how messages are serialized, see [Message Serialization](#3.2).

## Introduction to EMsg

In SteamKit2, all communication with Steam servers happens through messages. Each message is identified by a value from the `EMsg` enumeration, which determines how the message should be interpreted. The `EMsg` enumeration contains approximately 5,000 different message identifiers that cover everything from authentication to content delivery.

```mermaid
graph TD
    subgraph "Message Structure"
        Header["Message Header"]
        Payload["Message Payload"]
        
        Header --> EMsg["EMsg Field<br>(Message Type Identifier)"]
        Header --> OtherFields["Other Header Fields<br>(JobIDs, SteamID, etc.)"]
        
        EMsg --> HandlerSelection["Determines<br>Message Routing"]
        EMsg --> PayloadStructure["Determines<br>Payload Structure"]
    end
```

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-1131](), [Resources/SteamLanguage/emsg.steamd:1-707]()

## Message Type Ranges

The `EMsg` values are organized into logical ranges, each designated for a specific component or service in the Steam network. Each range typically starts with a "Base" value (e.g., `BaseClient = 700`) and extends until the next base value.

```mermaid
graph LR
    subgraph "EMsg Ranges"
        Invalid["Invalid (0)"]
        
        BaseGeneral["BaseGeneral (100)"]
        BaseShell["BaseShell (200)"]
        BaseGM["BaseGM (300)"]
        BaseAIS["BaseAIS (400)"]
        BaseAM["BaseAM (500)"]
        BaseVS["BaseVS (600)"]
        BaseDRMS["BaseDRMS (625)"]
        BaseCS["BaseCS (650)"]
        BaseClient["BaseClient (700)"]
        BaseGameServer["BaseGameServer (900)"]
        BaseAdmin["BaseAdmin (1000)"]
        BaseFBS["BaseFBS (1100)"]
        BaseFileXfer["BaseFileXfer (1200)"]
        BaseChannelAuth["BaseChannelAuth (1300)"]
        BaseBS["BaseBS (1400)"]
        BaseGC["BaseGC (2200)"]
        Others["Other Ranges..."]
    end
```

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:17-1011](), [Resources/SteamLanguage/emsg.steamd:7-600]()

### Common Message Type Categories

The message types can be categorized based on their prefix and range. These prefixes often correspond to the internal server types (e.g., AM for Account Manager, BS for Billing Server).

| Prefix    | Range | Description |
|-----------|-------|-------------|
| Client    | 700-899 | Messages related to client operations (login, friends, etc.) |
| GS        | 900-999 | Game server related messages |
| AM        | 500-599 | Account management related messages |
| AIS       | 400-499 | App Information Service messages |
| GM        | 300-399 | General Manager / Global Manager messages |
| VS        | 600-624 | VAC (Valve Anti-Cheat) Service messages |
| GC        | 2200+ | Game Coordinator messages for game-specific functionality |

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-1131](), [Resources/Misc/emsg_list_detailed.txt:1-120]()

## Special Message Types

Some message types have special significance in the Steam protocol and are used for protocol-level management rather than feature-specific data.

### Multi (EMsg 1)

The `Multi` message type is used to pack multiple messages into a single packet. This is used to optimize network traffic by reducing the overhead of sending multiple small messages. It is frequently used for friend list updates or large data transfers.

### ProtobufWrapped (EMsg 2)

The `ProtobufWrapped` message type indicates that the message payload is serialized using Protocol Buffers. Most modern Steam messages use this format instead of the older binary serialization.

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:14-16](), [Resources/SteamLanguage/emsg.steamd:3-5]()

## Message Headers and EMsg

Messages in the Steam protocol use different header types depending on the message source and serialization method. The `EMsg` value is always included in the header to identify the message type.

```mermaid
graph TD
    subgraph "Message Header Types"
        Message["Steam Network Message"]
        Message --> IsProto{"Protobuf?"}
        
        IsProto -->|Yes| ProtoHeader["MsgHdrProtoBuf"]
        IsProto -->|No| IsClient{"Client Message?"}
        
        IsClient -->|Yes| ExtendedHeader["ExtendedClientMsgHdr"]
        IsClient -->|No| StandardHeader["MsgHdr"]
        
        ProtoHeader --> ProtobufMsg["EMsg | ProtoBuf Data"]
        ExtendedHeader --> ExtendedMsg["EMsg | Session | SteamID | JobIDs"]
        StandardHeader --> StandardMsg["EMsg | JobIDs"]
    end
```

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamMsgBase.cs:93-159](), [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-1131]()

### Protobuf Header (CMsgProtoBufHeader)

Used for messages serialized with Protocol Buffers. This class contains critical routing information like `steamid`, `client_sessionid`, and job tracking identifiers.

```csharp
public partial class CMsgProtoBufHeader : global::ProtoBuf.IExtensible
{
    public ulong steamid { get; set; }
    public int client_sessionid { get; set; }
    public uint routing_appid { get; set; }
    public ulong jobid_source { get; set; }
    public ulong jobid_target { get; set; }
}
```

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamMsgBase.cs:93-159]()

## Routing to Server Types

Steam's internal architecture routes messages to specific backend servers based on the `EMsg`. Some messages are routed to the `AppInformationService` (Server Type 41), while others go to the `AccountManager` or `Friends` services.

```mermaid
graph LR
    subgraph "Steam Network Routing"
        Client["SteamClient"]
        CM["CM (Connection Manager)"]
        
        Client -- "EMsg.ClientLogOn" --> CM
        CM -- "Route to Type 41" --> AIS["AIS (App Info Service)"]
        CM -- "Route to Type 47" --> AM["AM (Account Manager)"]
        CM -- "Route to Type 102" --> Friends["Friends Server"]
    end
```

Sources: [Resources/Misc/emsg_list_detailed.txt:1-120]()

### Example Server Type Assignments

| EMsg | Server Type | Internal Service |
|------|-------------|------------------|
| `ServiceMethod` (146) | 41 | AppInformationService |
| `ClientGamesPlayed` (742) | 47 | AccountManager |
| `ClientFriendMsg` (718) | 102 | Friends Service |
| `ClientSteamUsageEvent` (842) | 17 | Metrics/Usage Service |

Sources: [Resources/Misc/emsg_list_detailed.txt:5-86]()

## Common EMsg Values

Below are some commonly encountered `EMsg` values in SteamKit2 development:

| EMsg | Value | Description |
|------|-------|-------------|
| `Invalid` | 0 | Invalid message type |
| `Multi` | 1 | Multiple messages packed together |
| `ProtobufWrapped` | 2 | Message uses Protocol Buffers |
| `ClientLogOn` | 701 (Deprecated) | Replaced by Unified Auth |
| `ClientLogOnResponse` | 751 | Server response to login |
| `ClientFriendsList` | 767 | Friend list update |
| `ClientPersonaState` | 766 | User information update |
| `ClientLicenseList` | 780 | User's owned licenses/games |
| `ClientChatMsg` | 799 | Chat message |
| `ServiceMethodCallFromClient` | 151 | Call to a Unified Service method |

Sources: [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs:12-1131](), [Resources/Misc/emsg_list_detailed.txt:1-120]()

## Conclusion

The `EMsg` enumeration is central to SteamKit2's communication with Steam servers. It defines the purpose of each message and determines how messages are structured, serialized, and routed through the Steam network. Understanding these identifiers is essential for implementing custom handlers or analyzing low-level protocol traffic.

---

# Page: Message Serialization

# Message Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/SteamLanguage/gamecoordinator.steamd](Resources/SteamLanguage/gamecoordinator.steamd)
- [Resources/SteamLanguage/header.steamd](Resources/SteamLanguage/header.steamd)
- [Resources/SteamLanguage/netheader.steamd](Resources/SteamLanguage/netheader.steamd)
- [Resources/SteamLanguage/steammsg.steamd](Resources/SteamLanguage/steammsg.steamd)
- [SteamKit2/SteamKit2/Base/ClientMsg.cs](SteamKit2/SteamKit2/Base/ClientMsg.cs)
- [SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs](SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs)
- [SteamKit2/SteamKit2/Base/GC/MsgBaseGC.cs](SteamKit2/SteamKit2/Base/GC/MsgBaseGC.cs)
- [SteamKit2/SteamKit2/Base/GC/PacketBaseGC.cs](SteamKit2/SteamKit2/Base/GC/PacketBaseGC.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs)
- [SteamKit2/SteamKit2/Base/MsgBase.cs](SteamKit2/SteamKit2/Base/MsgBase.cs)
- [SteamKit2/SteamKit2/Base/PacketBase.cs](SteamKit2/SteamKit2/Base/PacketBase.cs)

</details>



This page documents how SteamKit2 serializes and deserializes messages when communicating with the Steam network. Message serialization is a critical component of the Steam protocol implementation, allowing the library to convert between structured .NET objects and binary data that can be transmitted over the network.

For information about the different message types available in the Steam protocol, refer to [Message Types (EMsg)](#3.1).

## Overview

SteamKit2 supports two primary serialization mechanisms for Steam network messages:

1.  **SteamLanguage serialization** - A custom binary format using the `ISteamSerializable` interface. These are often legacy messages defined in `.steamd` files.
2.  **Protocol Buffers (protobuf)** - Google's platform-neutral, extensible mechanism for serializing structured data, integrated via `protobuf-net`.

The choice between these serialization mechanisms depends on the message type, with newer Steam protocol messages primarily using Protocol Buffers, while some legacy message types still use the custom SteamLanguage serialization.

### Message Serialization Flow

The following diagram illustrates the relationship between code entities like `MsgBase` and the serialization logic.

```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        ClientMsg["ClientMsg&lt;T&gt;"]
        ClientMsgProtobuf["ClientMsgProtobuf&lt;T&gt;"]
        MsgBase["MsgBase&lt;THeader&gt;"]
        ISerializable["ISteamSerializable"]
        ProtoBufNet["protobuf-net Serializer"]
    end

    subgraph LogicalProcess ["Serialization Process"]
        A["Client Code"] --> B["Message Object"]
        B -- inherits --> MsgBase
        MsgBase -- uses --> ISerializable
        
        B --> C{"IsProto?"}
        C -->|"No (Legacy)"| D["SteamLanguage BinaryWriter"]
        C -->|"Yes (Modern)"| E["ProtoBufNet"]
        
        D --> F["Binary Stream / Payload"]
        E --> F
        F --> G["Network Layer"]
    end
    
    ClientMsg -.-> D
    ClientMsgProtobuf -.-> E
```

Sources:
- [SteamKit2/SteamKit2/Base/MsgBase.cs:16-73]()
- [SteamKit2/SteamKit2/Base/ClientMsg.cs:18-135]()
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-32]()

## Serialization Interfaces

SteamKit2 defines a set of interfaces in the `SteamKit2.Internal` namespace that establish the serialization contract:

- **ISteamSerializable**: The base interface defining `Serialize(Stream)` and `Deserialize(Stream)` methods. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-16]()
- **ISteamSerializableHeader**: For Steam message headers, adding `SetEMsg(EMsg)`. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:17-20]()
- **ISteamSerializableMessage**: For Steam message bodies, adding `GetEMsg()`. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:21-24]()
- **IGCSerializableHeader**: Similar to `ISteamSerializableHeader` but for Game Coordinator messages. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:25-28]()
- **IGCSerializableMessage**: Similar to `ISteamSerializableMessage` but for Game Coordinator messages. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:29-32]()

## Message Headers

Headers are prepended to every message to provide routing information (Source/Target Job IDs) and identification (EMsg).

### Standard Message Headers
- **MsgHdr**: Basic header for standard binary messages. [Resources/SteamLanguage/header.steamd:6-12]()
- **ExtendedClientMsgHdr**: Enhanced header with `SteamID` and `SessionID`. [Resources/SteamLanguage/header.steamd:14-29]()
- **MsgHdrProtoBuf**: Header for protobuf messages. It includes a `headerLength` field and a nested protobuf `CMsgProtoBufHeader`. [Resources/SteamLanguage/header.steamd:31-37]()

### Game Coordinator (GC) Headers
- **MsgGCHdr**: Standard header for GC messages (versioned). [Resources/SteamLanguage/gamecoordinator.steamd:11-17]()
- **MsgGCHdrProtoBuf**: Header for GC protobuf messages. [Resources/SteamLanguage/gamecoordinator.steamd:3-9]()

### Header Class Hierarchy

```mermaid
classDiagram
    class ISteamSerializable {
        <<interface>>
        +Serialize(Stream)
        +Deserialize(Stream)
    }
    class MsgHdr {
        +EMsg Msg
        +ulong TargetJobID
        +ulong SourceJobID
    }
    class ExtendedClientMsgHdr {
        +EMsg Msg
        +SteamID SteamID
        +int SessionID
    }
    class MsgHdrProtoBuf {
        +EMsg Msg
        +int HeaderLength
        +CMsgProtoBufHeader Proto
    }

    ISteamSerializable <|-- MsgHdr
    ISteamSerializable <|-- ExtendedClientMsgHdr
    ISteamSerializable <|-- MsgHdrProtoBuf
```

Sources:
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:227-454]()
- [Resources/SteamLanguage/header.steamd:6-37]()

## Serialization Methods

### SteamLanguage Serialization
This is a manual binary format. The generated code uses `BinaryWriter` to write fields in the order they appear in the `.steamd` definition.

Example from `MsgHdr`:
[SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:246-263]()
```csharp
public void Serialize(Stream stream)
{
    using BinaryWriter bw = new BinaryWriter( stream, Encoding.UTF8, leaveOpen: true );
    bw.Write( (int)Msg );
    bw.Write( TargetJobID );
    bw.Write( SourceJobID );
}
```

### Protocol Buffer Serialization
For protobuf messages, SteamKit2 uses `protobuf-net`. The `ClientMsgProtobuf<TBody>` class manages this integration.

1.  **Header**: Serialized manually (as it contains the EMsg and protobuf header length).
2.  **Body**: Serialized using `ProtoBuf.Serializer.Serialize<TBody>`.
3.  **Payload**: Any trailing data is appended via the `Payload` stream.

Sources:
- [SteamKit2/SteamKit2/Base/ClientMsg.cs:135-235]()
- [SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs:125-133]()

## The Serialization Pipeline

When a message is received from the network, it arrives as a `byte[]`. It is first wrapped in an `IPacketMsg` implementation to peek at the header.

### Packet Types
- **PacketClientMsgProtobuf**: Used when the EMsg has the protobuf flag set. [SteamKit2/SteamKit2/Base/PacketBase.cs:74-153]()
- **PacketClientMsg**: Used for standard binary messages. [SteamKit2/SteamKit2/Base/PacketBase.cs:158-213]()

### Protocol Buffer Message Flag
SteamKit2 identifies protobuf messages by checking the high bit of the `EMsg` value. If `(uint)emsg & 0x80000000` is non-zero, the message is treated as a protobuf. This is handled by `MsgHdrProtoBuf` during deserialization.

Sources:
- [Resources/SteamLanguage/header.steamd:33]()
- [SteamKit2/SteamKit2/Base/PacketBase.cs:136-141]()

## Game Coordinator Serialization

GC messages follow a similar pattern but use `uint` for message types instead of the `EMsg` enum, as GC IDs are game-specific.

- **ClientGCMsgProtobuf<TBody>**: Handles protobuf GC messages. [SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs:21-152]()
- **ClientGCMsg<TBody>**: Handles struct-backed (binary) GC messages. [SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs:158-260]()

```mermaid
sequenceDiagram
    participant App as Application
    participant GCH as SteamGameCoordinator
    participant Msg as ClientGCMsgProtobuf
    participant Net as Network

    App->>Msg: Create(msgId, body)
    Msg->>Msg: Body.Field = value
    App->>GCH: Send(Msg)
    GCH->>Msg: Serialize()
    Msg->>Msg: Serialize Header (Binary)
    Msg->>Msg: Serialize Body (ProtoBuf)
    Msg-->>GCH: byte[]
    GCH->>Net: Send byte[]
```

Sources:
- [SteamKit2/SteamKit2/Base/GC/ClientMsgGC.cs:125-133]()
- [SteamKit2/SteamKit2/Base/GC/MsgBaseGC.cs:62-126]()

## Specialized Serialization: UDP

UDP transport requires an additional `UdpHeader` for every packet to handle sequencing and fragmentation.

- **UdpHeader**: Contains `Magic`, `PayloadSize`, `PacketType`, and sequence numbers (`SeqThis`, `SeqAck`). [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:34-109]()
- **ChallengeData / ConnectData**: Small binary structures used during the UDP handshake. [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:111-168]()

Sources:
- [Resources/SteamLanguage/netheader.steamd:15-35]()
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:75-91]()

## Usage Summary

| Feature | Legacy (Binary) | Modern (Protobuf) |
| :--- | :--- | :--- |
| **Header Class** | `MsgHdr` / `ExtendedClientMsgHdr` | `MsgHdrProtoBuf` |
| **Body Type** | `ISteamSerializable` | `IExtensible` (Protobuf) |
| **ID Check** | Standard `EMsg` | `EMsg | 0x80000000` |
| **Logic** | `BinaryWriter` / `BinaryReader` | `protobuf-net` |

Sources:
- [SteamKit2/SteamKit2/Base/ClientMsg.cs:18-135]()
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs:12-32]()

---

# Page: Network Protocol Stack

# Network Protocol Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/IConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/IConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/NetFilterEncryptionWithHMAC.cs](SteamKit2/SteamKit2/Networking/Steam3/NetFilterEncryptionWithHMAC.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpPacket.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpPacket.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/WebSocketConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/WebSocketConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs](SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs)
- [SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs](SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/SteamKit2/Util/Adler32.cs](SteamKit2/SteamKit2/Util/Adler32.cs)
- [SteamKit2/SteamKit2/Util/CryptoHelper.cs](SteamKit2/SteamKit2/Util/CryptoHelper.cs)
- [SteamKit2/SteamKit2/Util/KeyDictionary.cs](SteamKit2/SteamKit2/Util/KeyDictionary.cs)
- [SteamKit2/SteamKit2/Util/VZipDeltaUtil.cs](SteamKit2/SteamKit2/Util/VZipDeltaUtil.cs)
- [SteamKit2/SteamKit2/Util/VZipUtil.cs](SteamKit2/SteamKit2/Util/VZipUtil.cs)
- [SteamKit2/SteamKit2/Util/ZipUtil.cs](SteamKit2/SteamKit2/Util/ZipUtil.cs)
- [SteamKit2/Tests/Adler32Facts.cs](SteamKit2/Tests/Adler32Facts.cs)
- [SteamKit2/Tests/WebSocketUriFacts.cs](SteamKit2/Tests/WebSocketUriFacts.cs)

</details>



## Purpose and Scope

This document describes the layered network protocol stack used by SteamKit2 to communicate with Steam's Connection Manager (CM) servers. The protocol stack encompasses multiple transport protocols (TCP, UDP, WebSocket), a channel encryption layer, and a message multiplexing system. This page focuses on the transport framing, cryptographic handshakes, and compression aspects of communication.

For information about the message types and routing, see [Message Types (EMsg)](#3.1). For details on how messages are serialized and deserialized, see [Message Serialization](#3.2). For connection management and server selection, see [Connection Management](#2.2).

---

## Protocol Stack Architecture

The network protocol stack is organized into distinct layers, with each layer responsible for specific transport and framing concerns. The `CMClient` manages the orchestration between these layers.

### System Architecture Diagram

```mermaid
flowchart TB
    subgraph "Application Layer"
        SteamClient["SteamClient"]
        Handlers["ClientMsgHandler"]
    end
    
    subgraph "Multiplexing & Routing"
        CMClient["CMClient::OnClientMsgReceived"]
        Multi["CMClient::HandleMulti<br/>(GZip / VZip)"]
    end
    
    subgraph "Encryption Layer"
        EnvEnc["EnvelopeEncryptedConnection<br/>(AES-256-CBC + HMAC-SHA1)"]
        Crypto["NetFilterEncryptionWithHMAC"]
    end
    
    subgraph "Transport Layer"
        TCP["TcpConnection<br/>(VT01 Framing)"]
        UDP["UdpConnection<br/>(Sequencing & Acks)"]
        WS["WebSocketConnection<br/>(TLS Binary Frames)"]
    end
    
    SteamClient --> Handlers
    Handlers --> CMClient
    CMClient --> Multi
    Multi --> EnvEnc
    EnvEnc --> Crypto
    EnvEnc --> TCP
    EnvEnc --> UDP
    CMClient --> WS
```
**Sources:** [SteamKit2/SteamKit2/Steam/CMClient.cs:23-24](), [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:10-12](), [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs:14]()

---

## TCP Transport Protocol

The TCP transport uses a simple length-prefixed framing protocol with a magic number for packet validation.

### Packet Structure
The `TcpConnection` class handles the serialization of the "VT01" frame.

| Field | Size | Value | Description |
|-------|------|-------|-------------|
| Packet Length | 4 bytes | `uint32` | Length of payload data |
| Magic Number | 4 bytes | `0x31305456` | ASCII "VT01" constant |
| Payload Data | Variable | - | Encrypted or plaintext message data |

**Sources:** [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs:16](), [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs:315-336]()

---

## UDP Transport Protocol

The UDP transport implements a custom reliability layer on top of unreliable datagrams, providing sequenced, acknowledged delivery with automatic retransmission.

### Connection Handshake
The `UdpConnection` manages a state machine to establish connectivity.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> ChallengeReqSent : Send(EUdpPacketType.ChallengeReq)
    ChallengeReqSent --> ConnectSent : Receive(EUdpPacketType.Challenge)
    ConnectSent --> Connected : Receive(EUdpPacketType.Accept)
    Connected --> Disconnecting : Send(EUdpPacketType.Disconnect)
    Disconnecting --> Disconnected : Ack Received
```

### Sequencing and Reliability
The protocol maintains several sequence counters to ensure order and reliability:
- `outSeq`: Next sequence number for outgoing packets [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:65]().
- `inSeq`: Sequence number of the highest packet received [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:79]().
- `RESEND_DELAY`: 3 seconds before retransmitting unacknowledged packets [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:32]().
- `TIMEOUT_DELAY`: 60 seconds before considering the connection dead [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:36]().

**Sources:** [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:20-45](), [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs:124-157]()

---

## Channel Encryption Layer

The `EnvelopeEncryptedConnection` class provides the symmetric encryption layer for TCP and UDP. WebSocket connections bypass this layer as they rely on native TLS.

### Handshake and Key Exchange
The handshake uses RSA-2048 to securely exchange a 32-byte session key.

1. **Request**: Server sends `EMsg.ChannelEncryptRequest` containing a universe and protocol version [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:131-143]().
2. **Response**: Client generates a 32-byte session key, encrypts it with the Steam Public Key (via `KeyDictionary`), and sends `EMsg.ChannelEncryptResponse` [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:155-179]().
3. **Activation**: Once the server acknowledges, the `NetFilterEncryptionWithHMAC` is initialized [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:177]().

### Cryptographic Implementation
- **Cipher**: AES-256-CBC (using `Aes.DecryptCbc`) [SteamKit2/SteamKit2/Util/CryptoHelper.cs:27-38]().
- **IV Handling**: The first 16 bytes of the input is an ECB-encrypted IV [SteamKit2/SteamKit2/Util/CryptoHelper.cs:32-34]().
- **Integrity**: HMAC-SHA1 is used for packet authentication in `NetFilterEncryptionWithHMAC`.

**Sources:** [SteamKit2/SteamKit2/Networking/Steam3/EnvelopeEncryptedConnection.cs:86-129](), [SteamKit2/SteamKit2/Util/CryptoHelper.cs:21-38](), [SteamKit2/SteamKit2/Util/KeyDictionary.cs:1]()

---

## WebSocket Protocol

WebSocket communication is handled via `WebSocketConnection` and its internal `WebSocketContext`.

- **Transport**: Standard `ClientWebSocket` from .NET [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs:23]().
- **Framing**: Binary frames are used (`WebSocketMessageType.Binary`) [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs:95]().
- **Flow**: The `RunCore` loop asynchronously reads messages and dispatches them via `NetMsgReceived` [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs:41-89]().

**Sources:** [SteamKit2/SteamKit2/Networking/Steam3/WebSocketConnection.cs:8-14](), [SteamKit2/SteamKit2/Networking/Steam3/WebSocketContext.cs:15-32]()

---

## Multi Message Multiplexing

The `Multi` message (`EMsg.Multi`) is a container used to bundle multiple messages into a single transport-layer packet, often with compression.

### Decompression Logic
Steam uses several compression formats depending on the context (General CM traffic vs. CDN Content):

| Format | Magic Header | Utility Class | Usage |
|--------|--------------|---------------|-------|
| **GZip** | (Standard) | `GZipStream` | Standard CM `CMsgMulti` |
| **VZip** | `0x5A56` ("ZV") | `VZipUtil` | Legacy depot chunks / CM traffic |
| **Zstd** | `VSZa` | `VZstdUtil` | Modern depot chunks |
| **Zip** | `PK\x03\x04` | `ZipUtil` | General file compression |

**Sources:** [SteamKit2/SteamKit2/Util/VZipUtil.cs:10-13](), [SteamKit2/SteamKit2/Util/ZipUtil.cs:17-19](), [SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs:62-75]()

### Processing Flow
When `CMClient` receives a `CMsgMulti`:
1. It checks if the payload is compressed (`size_unzipped > 0`) [SteamKit2/SteamKit2/Steam/CMClient.cs:542]().
2. It decompresses the payload using `GZipStream` [SteamKit2/SteamKit2/Steam/CMClient.cs:544-551]().
3. It iterates through the decompressed buffer, reading 4-byte length prefixes for each sub-message and dispatching them individually [SteamKit2/SteamKit2/Steam/CMClient.cs:553-568]().

**Sources:** [SteamKit2/SteamKit2/Steam/CMClient.cs:535-569](), [SteamKit2/SteamKit2/Util/VZipUtil.cs:17-49]()

---

# Page: Steam Feature Handlers

# Steam Feature Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs](SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)

</details>



Steam Feature Handlers are specialized components in SteamKit2 that provide interfaces for interacting with specific features of the Steam network. Each handler encapsulates the functionality for a particular domain of Steam's services, such as user authentication, app management, friend lists, or game coordination.

For understanding how these handlers fit into the overall client connection architecture, see [Core Architecture](#2).

## Handler Architecture

All feature handlers in SteamKit2 inherit from the `ClientMsgHandler` base class [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs:14-14]() and follow a consistent pattern for message handling and callback dispatching. Handlers are registered with the `SteamClient` during initialization [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:83-101]().

```mermaid
classDiagram
    class ClientMsgHandler {
        <<abstract>>
        #SteamClient Client
        #bool ExpectDisconnection
        +HandleMsg(IPacketMsg packetMsg)*
        +Setup(SteamClient client)
    }

    class SteamClient {
        -List~ClientMsgHandler~ handlers
        +AddHandler(ClientMsgHandler handler)
        +GetHandler~T~() T?
    }

    ClientMsgHandler <|-- SteamUser
    ClientMsgHandler <|-- SteamApps
    ClientMsgHandler <|-- SteamFriends
    ClientMsgHandler <|-- SteamGameCoordinator
    ClientMsgHandler <|-- SteamUnifiedMessages

    SteamClient "1" *-- "many" ClientMsgHandler : manages
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs:14-54](), [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:24-185]()

## Message Handling Flow

When a message is received from the Steam network via the underlying `CMClient` connection [SteamKit2/SteamKit2/Steam/CMClient.cs:23-23](), `SteamClient` routes it to the appropriate handler. Each handler implements `HandleMsg` to process the `IPacketMsg` [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs:53-53]().

```mermaid
sequenceDiagram
    participant Net as "Network (Tcp/UdpConnection)"
    participant SC as "SteamClient (CMClient)"
    participant Handler as "Specific Handler"
    participant Queue as "callbackQueue"

    Net->>SC: NetMsgReceived event
    SC->>Handler: HandleMsg(IPacketMsg)
    Note over Handler: Extract Protobuf/Binary data
    Handler->>Queue: PostCallback(CallbackMsg)
    Note over SC: Application polls for callbacks
```

Sources: [SteamKit2/SteamKit2/Steam/CMClient.cs:158-165](), [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:31-31](), [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs:53-53]()

## Available Feature Handlers

The `SteamClient` initializes a set of core handlers by default [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:87-101]():

| Handler | Purpose | Child Page |
|---------|---------|------------|
| `SteamUser` | User authentication, logon/logoff, and session management. | [User Authentication (SteamUser)](#4.1) |
| `SteamApps` | App/Package management, PICS data, and ownership tickets. | [Apps and Licenses (SteamApps)](#4.2) |
| `SteamFriends` | Friend lists, chat, and persona state management. | [Friends and Chat (SteamFriends)](#4.3) |
| `SteamUnifiedMessages` | RPC-style service calls to Steam's internal services. | [Unified Messages (SteamUnifiedMessages)](#4.4) |
| `SteamGameCoordinator` | Interfacing with game-specific servers (e.g., Dota 2, CS:GO). | [Game Coordinator](#4.5) |
| `SteamCloud` | Managing User Generated Content (UGC) and cloud storage. | [Other Handlers](#4.6) |
| `SteamWorkshop` | Workshop item publication and enumeration. | [Other Handlers](#4.6) |
| `SteamUserStats` | Player statistics, achievements, and leaderboards. | [Other Handlers](#4.6) |

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:87-101]()

## Key Feature Overviews

### User Authentication (SteamUser)
The `SteamUser` handler manages the lifecycle of a Steam session. It handles the `LogOn` and `LogOff` processes and tracks session-specific data like the `SteamID` and `SessionID` once authenticated [SteamKit2/SteamKit2/Steam/CMClient.cs:103-109]().
For details, see [User Authentication (SteamUser)](#4.1).

### Apps and Licenses (SteamApps)
`SteamApps` provides access to the Product Information Content System (PICS), allowing clients to query metadata for apps and packages. It also handles the retrieval of `DepotKeyCallback` for content decryption and app ownership tickets.
For details, see [Apps and Licenses (SteamApps)](#4.2).

### Friends and Chat (SteamFriends)
This handler manages the social graph. It uses an internal `AccountCache` to store `User` and `Clan` data [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs:60-92](). It processes persona state updates (online/offline status) and facilitates chat messaging.
For details, see [Friends and Chat (SteamFriends)](#4.3).

### Unified Messages (SteamUnifiedMessages)
Unified Messages represent Steam's modern RPC architecture. The `SteamUnifiedMessages` handler allows developers to create `UnifiedService` instances that map to specific Steam backend services (e.g., `IPlayerService`).
For details, see [Unified Messages (SteamUnifiedMessages)](#4.4).

### Game Coordinator (SteamGameCoordinator)
The Game Coordinator (GC) is a secondary messaging layer used by games like Dota 2 and CS2. The `SteamGameCoordinator` handler acts as a passthrough for these game-specific protocols, routing `EMsg.ClientToGC` and `EMsg.ClientFromGC` messages.
For details, see [Game Coordinator](#4.5).

### Other Handlers
SteamKit2 includes several other handlers for specialized tasks, such as `SteamMasterServer` for server browsing, `SteamScreenshots` for managing user captures, and `SteamNetworking` for P2P connection signaling.
For details, see [Other Handlers](#4.6).

## Working with Handlers

Handlers are retrieved from the `SteamClient` using the `GetHandler<T>()` method [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:173-185]().

```csharp
SteamClient client = new SteamClient();
// Handlers are automatically registered in the constructor
SteamUser user = client.GetHandler<SteamUser>();
SteamFriends friends = client.GetHandler<SteamFriends>();
```

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:173-185](), [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs:87-101]()

---

# Page: User Authentication (SteamUser)

# User Authentication (SteamUser)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/ProtobufGen/ProtobufGen/Program.cs](Resources/ProtobufGen/ProtobufGen/Program.cs)
- [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs](Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs)
- [Samples/013_UnifiedMessages/Program.cs](Samples/013_UnifiedMessages/Program.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AccessTokenGenerateResult.cs](SteamKit2/SteamKit2/Steam/Authentication/AccessTokenGenerateResult.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AuthPollResult.cs](SteamKit2/SteamKit2/Steam/Authentication/AuthPollResult.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs](SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AuthSessionDetails.cs](SteamKit2/SteamKit2/Steam/Authentication/AuthSessionDetails.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/CredentialsAuthSession.cs](SteamKit2/SteamKit2/Steam/Authentication/CredentialsAuthSession.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/IAuthenticator.cs](SteamKit2/SteamKit2/Steam/Authentication/IAuthenticator.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/QrAuthSession.cs](SteamKit2/SteamKit2/Steam/Authentication/QrAuthSession.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs](SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/UserConsoleAuthenticator.cs](SteamKit2/SteamKit2/Steam/Authentication/UserConsoleAuthenticator.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamGameServer/SteamGameServer.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamGameServer/SteamGameServer.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs)
- [SteamKit2/Tests/SteamGameServerFacts.cs](SteamKit2/Tests/SteamGameServerFacts.cs)
- [SteamKit2/Tests/SteamUserFacts.cs](SteamKit2/Tests/SteamUserFacts.cs)

</details>



The `SteamUser` handler manages user authentication and session lifecycle on the Steam network. This handler provides methods to log into Steam as an authenticated user or anonymously, handle Steam Guard authentication, and manage session tokens.

For game server authentication, see [Other Handlers](#4.6). For app-specific authentication tickets, see [Apps and Licenses (SteamApps)](#4.2).

## Handler Overview

`SteamUser` is a `ClientMsgHandler` that processes authentication-related messages and provides the primary interface for logging into the Steam network. Once instantiated by `SteamClient`, it handles all user logon/logoff operations and posts callbacks for authentication events.

**Key Responsibilities:**
- User credential-based authentication
- Anonymous user authentication
- Steam Guard validation (legacy email/SMS codes and new access tokens)
- Session token management
- Account information propagation

The handler exposes the current user's `SteamID` property after successful authentication, which is stored in the parent `SteamClient` instance.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:12-16](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:200-207]()

## Authentication Methods

### User Authentication (LogOn)

```mermaid
graph TB
    App["Application Code"]
    SteamUser["SteamUser Handler"]
    Details["LogOnDetails"]
    CMClient["CMClient"]
    Steam["Steam CM Server"]
    
    App -->|"1. Create LogOnDetails"| Details
    Details -->|"2. Call LogOn(details)"| SteamUser
    SteamUser -->|"3. Build CMsgClientLogon"| SteamUser
    SteamUser -->|"4. Send EMsg.ClientLogon"| CMClient
    CMClient -->|"5. Encrypted packet"| Steam
    Steam -->|"6. CMsgClientLogonResponse"| CMClient
    CMClient -->|"7. Dispatch"| SteamUser
    SteamUser -->|"8. Post LoggedOnCallback"| App
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:232-319]()

The `LogOn` method authenticates a user with the Steam network using credentials or an access token. This is the primary authentication method for user accounts.

**Method Signature:**
```csharp
public AsyncJob<LoggedOnCallback> LogOn( LogOnDetails details )
```

**Required Fields:**
- `Username` - Steam account username
- Either `Password` OR `AccessToken` - credentials or token from new auth system

**Process:**
1. Validates connection state and credentials. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:234-245]()
2. Creates a `ClientMsgProtobuf<CMsgClientLogon>` message with `EMsg.ClientLogon`. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:247]()
3. Populates user details, machine identification via `HardwareUtils.GetMachineID`, and authentication data. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:281-318]()
4. Sends the message via the `SteamClient` connection. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:320]()
5. Steam server responds with `EMsg.ClientLogOnResponse`.
6. Handler posts `LoggedOnCallback` with result. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:23-163]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:232-322](), [SteamKit2/Tests/SteamUserFacts.cs:12-25]()

### Anonymous Authentication (LogOnAnonymous)

Anonymous authentication allows connecting to Steam without user credentials. This is used for limited access scenarios such as downloading public content or querying the master server list.

**Method Signature:**
```csharp
public AsyncJob<LoggedOnCallback> LogOnAnonymous()
public AsyncJob<LoggedOnCallback> LogOnAnonymous( AnonymousLogOnDetails details )
```

**Process:**
1. Creates a `SteamID` with `EAccountType.AnonUser`. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:348]()
2. Sends `CMsgClientLogon` with minimal details like `protocol_version` and `client_os_type`. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:352-358]()
3. No username, password, or access token required.
4. Receives `LoggedOnCallback` with anonymous session.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:326-364]()

### Session Termination (LogOff)

The `LogOff` method gracefully disconnects from Steam by informing the server of the client's intent to disconnect.

**Method Signature:**
```csharp
public void LogOff()
```

This sends a `CMsgClientLogOff` message and sets the `ExpectDisconnection` flag. The Steam server will then disconnect the client, triggering a `SteamClient.DisconnectedCallback`.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:367-373]()

## Authentication Details Structure

### LogOnDetails

```mermaid
classDiagram
    class LogOnDetails {
        +string Username
        +string Password
        +string AccessToken
        +uint? CellID
        +uint? LoginID
        +string AuthCode
        +string TwoFactorCode
        +bool ShouldRememberPassword
        +uint AccountInstance
        +uint AccountID
        +bool RequestSteam2Ticket
        +EOSType ClientOSType
        +string ClientLanguage
        +string MachineName
        +ChatMode ChatMode
        +EUIMode UIMode
        +EGamingDeviceType GamingDeviceType
    }
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:37-166]()

| Field | Type | Purpose | Required |
|-------|------|---------|----------|
| `Username` | `string?` | Steam account username | Yes |
| `Password` | `string?` | Account password | If no AccessToken |
| `AccessToken` | `string?` | Token from new auth system | If no Password |
| `CellID` | `uint?` | Steam datacenter cell ID | No (auto-detected) |
| `LoginID` | `uint?` | Session identifier for multiple logins from same IP | No (auto-generated) |
| `AuthCode` | `string?` | Email Steam Guard code | If required |
| `TwoFactorCode` | `string?` | Mobile authenticator code | If required |
| `ShouldRememberPassword` | `bool` | Flag for persistent session with access token | No |
| `AccountInstance` | `uint` | Desktop (1) or Console (2) | No (default: 1) |
| `AccountID` | `uint` | Account ID for console instances | No |
| `RequestSteam2Ticket` | `bool` | Request legacy Steam2 ticket | No |
| `ClientOSType` | `EOSType` | Operating system type | No (auto-detected) |
| `ClientLanguage` | `string` | Client language | No (default: "english") |
| `MachineName` | `string?` | Machine name displayed in Steam | No |
| `ChatMode` | `ChatMode` | Chat system mode (Default/NewSteamChat) | No |
| `UIMode` | `EUIMode` | UI mode | No |
| `GamingDeviceType` | `EGamingDeviceType` | Gaming device type | No |

**LoginID Field:**
The `LoginID` is used to distinguish multiple simultaneous sessions to the same account from the same public IP address. Steam Network restricts multiple sessions with identical `LoginID` values from the same IP. By default, SteamKit generates this based on the machine's primary bind address. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:57-66]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:37-166](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:251-262]()

## New Steam Auth System

The modern Steam authentication system (implemented in `SteamAuthentication`) uses `SteamUnifiedMessages` to interact with the `Authentication` service. It supports QR-based and credential-based sessions that result in access tokens.

### Credentials Auth Session Flow
1. **Begin Session**: `BeginAuthSessionViaCredentialsAsync` is called with `AuthSessionDetails`. [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs:126-127]()
2. **Encryption**: The password is encrypted using an RSA public key fetched via `GetPasswordRSAPublicKeyAsync`. [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs:141-151]()
3. **Session Object**: Returns a `CredentialsAuthSession` which contains the `RequestID` and `ClientID`. [SteamKit2/SteamKit2/Steam/Authentication/CredentialsAuthSession.cs:14-26]()
4. **Polling**: `PollingWaitForResultAsync` polls the Steam backend until the session is authorized (e.g., via Steam Guard or mobile app confirmation). [SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs:63-145]()
5. **Completion**: Results in an `AuthPollResult` containing `RefreshToken` and `AccessToken`. [SteamKit2/SteamKit2/Steam/Authentication/AccessTokenGenerateResult.cs:13-31]()

### QR Auth Session Flow
1. **Begin Session**: `BeginAuthSessionViaQRAsync` initiates a session that generates a QR code URL. [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs:90-118]()
2. **Authorization**: The user scans the QR code with their Steam Mobile app.
3. **Polling**: The client polls for the authorized status to receive tokens.

Sources: [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs:17-170](), [SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs:18-55]()

## Callbacks

The `SteamUser` handler processes incoming messages and posts corresponding callbacks.

| Callback | Source Message | Key Properties |
|----------|----------------|----------------|
| `LoggedOnCallback` | `EMsg.ClientLogOnResponse` | `Result`, `ClientSteamID`, `PublicIP`, `ServerTime`, `Steam2Ticket` |
| `LoggedOffCallback` | `EMsg.ClientLoggedOff` | `Result` |
| `SessionTokenCallback` | `EMsg.ClientSessionToken` | `SessionToken` |
| `AccountInfoCallback` | `EMsg.ClientAccountInfo` | `PersonaName`, `Country`, `AccountFlags` |
| `WalletInfoCallback` | `EMsg.ClientWalletInfoUpdate` | `HasWallet`, `Balance`, `Currency` |
| `EmailAddrInfoCallback` | `EMsg.ClientEmailAddrInfo` | `EmailAddress`, `IsValidated` |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:23-495](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/SteamUser.cs:209-222]()

### LoggedOnCallback Details
The `LoggedOnCallback` is the primary response for any `LogOn` attempt. It handles both Protobuf and legacy (Non-Proto) logon responses. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:117-182]()

**Key Fields:**
- `Result`: The `EResult` of the logon. `EResult.OK` indicates success. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:129]()
- `OutOfGameSecsPerHeartbeat`: Heartbeat rate used by the client to maintain connection. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:132]()
- `Steam2Ticket`: A ticket used for legacy Steam2 content downloads, only provided if `RequestSteam2Ticket` was set in details. [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:148]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUser/Callbacks.cs:23-190]()

## Game Server Authentication

Game servers use a similar flow but via the `SteamGameServer` handler.

- **Persistent Game Server**: Uses `LogOn` with a GSLT (Game Server Login Token). [SteamKit2/SteamKit2/Steam/Handlers/SteamGameServer/SteamGameServer.cs:92-127]()
- **Anonymous Game Server**: Uses `LogOnAnonymous` for public servers. [SteamKit2/SteamKit2/Steam/Handlers/SteamGameServer/SteamGameServer.cs:136-162]()

Both methods return an `AsyncJob<SteamUser.LoggedOnCallback>`, allowing developers to use the same callback handling logic as standard users. [SteamKit2/Tests/SteamGameServerFacts.cs:11-37]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamGameServer/SteamGameServer.cs:17-162]()

---

# Page: Apps and Licenses (SteamApps)

# Apps and Licenses (SteamApps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs)
- [SteamKit2/SteamKit2/Types/MessageObject.cs](SteamKit2/SteamKit2/Types/MessageObject.cs)

</details>



The `SteamApps` handler provides access to Steam's application and package management systems. It enables querying app metadata through PICS (Product Information Content System), managing licenses, obtaining ownership tickets, retrieving depot decryption keys, and accessing beta branches. This handler is essential for any client that needs to verify app ownership, download game content, or retrieve application metadata.

For authentication and login functionality, see [User Authentication (SteamUser)](#4.1). For actual content delivery and downloading, see [Content Delivery](#5).

## Handler Architecture

The `SteamApps` handler follows the standard `ClientMsgHandler` pattern, routing messages to appropriate callbacks and providing asynchronous job-based APIs for most operations. It inherits from `ClientMsgHandler` [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:16-16]() and implements `HandleMsg` to dispatch incoming `IPacketMsg` objects to their respective callback classes via the `GetCallback` helper [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:46-64]().

**SteamApps Handler Structure**

```mermaid
graph TB
    subgraph "SteamApps Handler"
        Handler["SteamApps<br/>ClientMsgHandler"]
        
        subgraph "PICS Operations"
            GetTokens["PICSGetAccessTokens()"]
            GetChanges["PICSGetChangesSince()"]
            GetProductInfo["PICSGetProductInfo()"]
            GetPrivateBeta["PICSGetPrivateBeta()"]
        end
        
        subgraph "Ownership Operations"
            GetTicket["GetAppOwnershipTicket()"]
            GetDepotKey["GetDepotDecryptionKey()"]
            GetLegacyKey["GetLegacyGameKey()"]
        end
        
        subgraph "License Operations"
            FreeLicense["RequestFreeLicense()"]
            CheckBeta["CheckAppBetaPassword()"]
        end
        
        subgraph "Callbacks"
            LicenseList["LicenseListCallback"]
            ProductInfo["PICSProductInfoCallback"]
            OwnershipTicket["AppOwnershipTicketCallback"]
            DepotKey["DepotKeyCallback"]
            Tokens["PICSTokensCallback"]
            Changes["PICSChangesCallback"]
        end
    end
    
    Handler --> GetTokens & GetChanges & GetProductInfo & GetPrivateBeta
    Handler --> GetTicket & GetDepotKey & GetLegacyKey
    Handler --> FreeLicense & CheckBeta
    
    GetTokens -.->|Response| Tokens
    GetChanges -.->|Response| Changes
    GetProductInfo -.->|Response| ProductInfo
    GetTicket -.->|Response| OwnershipTicket
    GetDepotKey -.->|Response| DepotKey
    FreeLicense -.->|Response| LicenseList
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:16-344](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:16-664]()

## License Management

Steam licenses (also called "packages" or "subscriptions") grant users access to one or more applications. The `LicenseListCallback` is automatically sent by Steam servers during the logon process and contains all packages owned by the authenticated account [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:22-22]().

**License Structure**

```mermaid
classDiagram
    class LicenseListCallback {
        +EResult Result
        +ReadOnlyCollection~License~ LicenseList
    }
    
    class License {
        +uint PackageID
        +int LastChangeNumber
        +DateTime TimeCreated
        +DateTime TimeNextProcess
        +int MinuteLimit
        +int MinutesUsed
        +EPaymentMethod PaymentMethod
        +ELicenseFlags LicenseFlags
        +string PurchaseCountryCode
        +ELicenseType LicenseType
        +int TerritoryCode
        +uint OwnerAccountID
        +ulong AccessToken
        +uint MasterPackageID
    }
    
    LicenseListCallback --> "0..*" License
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:22-165]()

### Requesting Free Licenses

Free-to-play applications and demos can be added to an account using `RequestFreeLicense()`. The server responds with `FreeLicenseCallback` containing the newly granted apps and packages.

| Method | Request Type | Response Type | Purpose |
|--------|-------------|---------------|---------|
| `RequestFreeLicense(uint app)` | `CMsgClientRequestFreeLicense` | `FreeLicenseCallback` | Request single free license [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:234-245]() |
| `RequestFreeLicense(IEnumerable<uint> apps)` | `CMsgClientRequestFreeLicense` | `FreeLicenseCallback` | Request multiple free licenses [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:247-264]() |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:234-264](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:167-202]()

## PICS (Product Information Content System)

PICS is Steam's centralized system for distributing application and package metadata. It provides versioned access to app configurations, depot lists, launch options, and other metadata through a change-number-based update system.

**PICS Request Flow**

```mermaid
sequenceDiagram
    participant Client as SteamApps Handler
    participant Steam as Steam Server
    participant App as Application Code
    
    Note over Client,Steam: Optional: Request Access Tokens
    Client->>Steam: PICSGetAccessTokens(appIds, packageIds)
    Steam->>Client: PICSTokensCallback
    
    Note over Client,Steam: Request Product Information
    Client->>Steam: PICSGetProductInfo(PICSRequest[])
    Note over Steam: PICSRequest contains:<br/>- ID (app/package)<br/>- AccessToken
    Steam->>Client: PICSProductInfoCallback
    Note over Client: PICSProductInfo contains:<br/>- KeyValue metadata<br/>- ChangeNumber<br/>- SHA hash
    Client->>App: PostCallback(PICSProductInfoCallback)
    
    Note over Client,Steam: Monitor for Changes
    Client->>Steam: PICSGetChangesSince(lastChangeNumber)
    Steam->>Client: PICSChangesCallback
    Note over Client: Contains list of changed<br/>apps/packages since<br/>last change number
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:106-231]()

### PICS Access Tokens

Some apps and packages require access tokens to retrieve their information. Access tokens are typically included in `License` objects or can be requested explicitly via `PICSGetAccessTokens` [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:114-144]().

```mermaid
graph LR
    Request["PICSGetAccessTokens()"]
    Server["Steam Server"]
    Response["PICSTokensCallback"]
    
    Request -->|"appIds[]<br/>packageIds[]"| Server
    Server -->|"AppTokens<br/>PackageTokens<br/>Denied Lists"| Response
    
    Response -.->|"Dictionary&lt;uint, ulong&gt;"| AppTokens["App Access Tokens"]
    Response -.->|"Dictionary&lt;uint, ulong&gt;"| PackageTokens["Package Access Tokens"]
    Response -.->|"ReadOnlyCollection&lt;uint&gt;"| Denied["Denied Token Lists"]
```

**Key Classes:**
- `PICSRequest` struct: Contains `ID` and `AccessToken` fields [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:21-44]()
- `PICSTokensCallback`: Contains dictionaries of granted tokens and lists of denied IDs [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:358-403]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:21-44,106-144](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:358-403]()

### PICS Changes Tracking

The change tracking system allows clients to efficiently monitor updates to apps and packages by polling for changes since a known change number using `PICSGetChangesSince` [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:145-167]().

| Field | Type | Description |
|-------|------|-------------|
| `LastChangeNumber` | `uint` | The change number supplied in request |
| `CurrentChangeNumber` | `uint` | The latest change number available |
| `RequiresFullUpdate` | `bool` | Whether a full refresh is needed |
| `RequiresFullAppUpdate` | `bool` | Whether all apps need refresh |
| `RequiresFullPackageUpdate` | `bool` | Whether all packages need refresh |
| `AppChanges` | `Dictionary<uint, PICSChangeData>` | Changed app IDs and metadata |
| `PackageChanges` | `Dictionary<uint, PICSChangeData>` | Changed package IDs and metadata |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:145-167](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:405-498]()

### PICS Product Information

Product information requests return detailed metadata about apps and packages in a `KeyValue` hierarchical format. The response can include full data or just metadata for HTTP-based retrieval.

**PICSProductInfo Structure**

```mermaid
classDiagram
    class PICSProductInfoCallback {
        +bool MetaDataOnly
        +bool ResponsePending
        +ReadOnlyCollection~PICSProductInfo~ Apps
        +ReadOnlyCollection~PICSProductInfo~ Packages
        +ReadOnlyCollection~uint~ UnknownApps
        +ReadOnlyCollection~uint~ UnknownPackages
    }
    
    class PICSProductInfo {
        +uint ID
        +uint ChangeNumber
        +bool MissingToken
        +byte[] SHAHash
        +KeyValue KeyValues
        +bool OnlyPublic
        +bool UseHttp
        +Uri HttpUri
    }
    
    PICSProductInfoCallback --> "*" PICSProductInfo : Apps/Packages
```

**Metadata-Only vs Full Requests:**
- `metaDataOnly=false`: Returns full `KeyValue` data inline in the response [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:513-513]()
- `metaDataOnly=true`: Returns only metadata (SHA hash, change number, HTTP URI). Full data must be fetched via HTTP using `HttpUri` [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:513-513]()

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:169-231](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:500-664]()

## App Ownership and Authentication

Steam uses ownership tickets to prove that a user legitimately owns an application. These tickets are cryptographically signed tokens used for various authentication purposes, including game server authentication and DRM validation.

**Ownership Ticket Request Flow**

```mermaid
graph TB
    App["Application Code"]
    Handler["SteamApps Handler"]
    Server["Steam Server"]
    
    App -->|"GetAppOwnershipTicket(appid)"| Handler
    Handler -->|"CMsgClientGetAppOwnershipTicket<br/>SourceJobID"| Server
    Server -->|"CMsgClientGetAppOwnershipTicketResponse<br/>TargetJobID"| Handler
    Handler -->|"AppOwnershipTicketCallback<br/>- EResult<br/>- AppID<br/>- Ticket (byte[])"| App
```

**AppOwnershipTicketCallback Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `Result` | `EResult` | Success or failure code |
| `AppID` | `uint` | The AppID this ticket is for |
| `Ticket` | `byte[]` | The encrypted ownership ticket data |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:66-83](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:204-234]()

### Game Connect Tokens

Game connect tokens are used for secure connections to game servers. These tokens are automatically sent by Steam and should be cached by the client.

```mermaid
classDiagram
    class GameConnectTokensCallback {
        +uint TokensToKeep
        +ReadOnlyCollection~byte[]~ Tokens
    }
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:305-328]()

### VAC Status

The VAC (Valve Anti-Cheat) status callback informs clients which apps they are banned from due to anti-cheat violations [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:330-330]().

```mermaid
classDiagram
    class VACStatusCallback {
        +ReadOnlyCollection~uint~ BannedApps
    }
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:330-356]()

## Content Decryption

Steam encrypts depot content with per-depot AES keys. Before downloading content, clients must request the decryption key for each depot using `GetDepotDecryptionKey` [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:93-104]().

**Depot Key Request Flow**

```mermaid
sequenceDiagram
    participant Client as SteamApps Handler
    participant Steam as Steam Server
    participant CDN as CDN Client
    
    Note over Client: User wants to download depot
    Client->>Steam: GetDepotDecryptionKey(depotid, appid)
    Note over Steam: Validates ownership<br/>of appid
    Steam->>Client: DepotKeyCallback<br/>- DepotID<br/>- DepotKey (byte[])
    
    Note over Client,CDN: Key used for decryption
    Client->>CDN: Download encrypted chunks
    CDN->>Client: Encrypted data
    Note over Client: Decrypt using DepotKey
```

**Method Signature:**
```csharp
AsyncJob<DepotKeyCallback> GetDepotDecryptionKey(uint depotid, uint appid)
```

**DepotKeyCallback Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `Result` | `EResult` | Success or failure (e.g., `AccessDenied` if not owned) |
| `DepotID` | `uint` | The depot ID |
| `DepotKey` | `byte[]` | The AES-256 decryption key |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:85-104](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:236-267]()

## Beta Access

Steam supports password-protected beta branches for applications. The `SteamApps` handler provides two methods for beta access:

### Public Beta Password Check

`CheckAppBetaPassword()` validates a beta password and returns available beta branches with their encryption keys [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:274-285]().

```mermaid
graph LR
    Request["CheckAppBetaPassword(app, password)"]
    Server["Steam Server"]
    Response["CheckAppBetaPasswordCallback"]
    
    Request -->|"CMsgClientCheckAppBetaPassword"| Server
    Server -->|"Validates password"| Response
    Response -.->|"EResult"| Result["Result"]
    Response -.->|"Dictionary&lt;string, BetaPassword&gt;"| Betas["Beta Branches"]
```

**CheckAppBetaPasswordCallback:**
- `Result`: Success if password is valid
- `BetaPasswords`: Dictionary mapping branch name to `BetaPassword` objects
  - `BetaName`: The branch identifier
  - `BetaPassword`: Hash of the beta password

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:266-285]()

### Private Beta Access (PICS)

`PICSGetPrivateBeta()` retrieves private beta information using PICS access tokens and branch password hashes [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:310-325]().

**Method Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `app` | `uint` | The AppID |
| `accessToken` | `ulong` | PICS access token for the app |
| `branch` | `string` | The beta branch name |
| `branchPasswordHash` | `byte[]` | Hash from `CheckAppBetaPasswordCallback` |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:302-325]()

## Legacy Game Keys

For older games that used CD keys, `GetLegacyGameKey()` retrieves the CD key associated with a licensed game [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:287-300]().

```mermaid
graph TB
    Request["GetLegacyGameKey(appid)"]
    Server["Steam Server"]
    Response["LegacyGameKeyCallback"]
    
    Request -->|"MsgClientGetLegacyGameKey"| Server
    Server -.->|"Legacy binary protocol"| Response
    
    Response -->|"Result"| Result["EResult"]
    Response -->|"AppID"| AppID["uint"]
    Response -->|"Key"| Key["string (ASCII)"]
```

**LegacyGameKeyCallback Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `Result` | `EResult` | Whether the key was successfully retrieved |
| `AppID` | `uint` | The AppID requested |
| `Key` | `string?` | The CD key, or null if unavailable |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:287-300](), [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:269-303]()

## Message Routing

The `SteamApps` handler processes multiple message types through its internal dispatcher.

**Incoming Message Types**

| EMsg | Callback | Purpose |
|------|----------|---------|
| `ClientLicenseList` | `LicenseListCallback` | Receives license list on logon |
| `ClientRequestFreeLicenseResponse` | `FreeLicenseCallback` | Response to free license request |
| `ClientPurchaseResponse` | `PurchaseResponseCallback` | Purchase transaction result |
| `ClientRedeemGuestPassResponse` | `RedeemGuestPassResponseCallback` | Guest pass redemption result |
| `ClientGameConnectTokens` | `GameConnectTokensCallback` | Game server connection tokens |
| `ClientVACBanStatus` | `VACStatusCallback` | VAC ban status |
| `ClientGetAppOwnershipTicketResponse` | `AppOwnershipTicketCallback` | Ownership ticket response |
| `ClientGetDepotDecryptionKeyResponse` | `DepotKeyCallback` | Depot key response |
| `ClientGetLegacyGameKeyResponse` | `LegacyGameKeyCallback` | Legacy CD key response |
| `ClientPICSAccessTokenResponse` | `PICSTokensCallback` | PICS access tokens |
| `ClientPICSChangesSinceResponse` | `PICSChangesCallback` | PICS change list |
| `ClientPICSProductInfoResponse` | `PICSProductInfoCallback` | PICS product information |
| `ClientUpdateGuestPassesList` | `GuestPassListCallback` | Guest pass inventory |
| `ClientCheckAppBetaPasswordResponse` | `CheckAppBetaPasswordCallback` | Beta password validation |
| `ClientPICSPrivateBetaResponse` | `PrivateBetaCallback` | Private beta information |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:46-64,327-343]()

## AsyncJob Pattern

Most `SteamApps` methods return `AsyncJob<T>` or `AsyncJobMultiple<T>` objects, which can be used in two ways:

1. **Callback-based**: Match the `JobID` in callbacks.
2. **Async/await**: Await the `AsyncJob<T>` directly.

For PICS product info requests, `AsyncJobMultiple<T>` is used because Steam may send multiple response messages for large requests. The job completes when `ResponsePending` is false [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs:514-514]().

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs:66-83,85-104,106-144,145-167,169-231]()

---

# Page: Friends and Chat (SteamFriends)

# Friends and Chat (SteamFriends)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs](SteamKit2/SteamKit2/Steam/Handlers/ClientMsgHandler.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamApps/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamApps/SteamApps.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs)
- [SteamKit2/SteamKit2/Types/MessageObject.cs](SteamKit2/SteamKit2/Types/MessageObject.cs)

</details>



The `SteamFriends` handler manages all social interactions on the Steam network, including friend list management, persona state (online presence), chat messaging, chat rooms, and Steam group (clan) functionality. It maintains an internal cache of friend and clan data to provide fast access to frequently requested information.

## Handler Architecture

**SteamFriends Class Structure**

```mermaid
classDiagram
    ClientMsgHandler <|-- SteamFriends
    SteamFriends *-- "1" AccountCache
    SteamFriends o-- "1" friendList
    SteamFriends o-- "1" clanList
    AccountCache *-- "1" User : LocalUser
    AccountCache *-- "1" AccountList_User : Users
    AccountCache *-- "1" AccountList_Clan : Clans
    AccountList_User o-- "*" User
    AccountList_Clan o-- "*" Clan
    
    class SteamFriends {
        -object listLock
        -List~SteamID~ friendList
        -List~SteamID~ clanList
        -AccountCache cache
        +GetPersonaName() string
        +SetPersonaName(string)
        +GetPersonaState() EPersonaState
        +SetPersonaState(EPersonaState)
        +GetFriendCount() int
        +SendChatMessage(SteamID, EChatEntryType, string)
        +AddFriend(SteamID)
        +RemoveFriend(SteamID)
        +JoinChat(SteamID)
        +LeaveChat(SteamID)
        +RequestFriendInfo(SteamID, EClientPersonaStateFlag)
        #HandleMsg(IPacketMsg)
    }
    
    class AccountCache {
        +User LocalUser
        +AccountList~User~ Users
        +AccountList~Clan~ Clans
        +GetUser(SteamID) User
        +IsLocalUser(SteamID) bool
    }
    
    class User {
        +EFriendRelationship Relationship
        +EPersonaState PersonaState
        +EPersonaStateFlag PersonaStateFlags
        +uint GameAppID
        +GameID GameID
        +string GameName
    }

    class Clan {
        +EClanRelationship Relationship
    }
```

The `SteamFriends` handler maintains two primary lists: `friendList` for individual friends and `clanList` for Steam groups (clans). Access to these lists is synchronized using `listLock`. The `AccountCache` stores detailed information about users and clans, providing fast lookup without requiring network requests.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:19-50](), [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs:14-92]()

## AccountCache System

The `AccountCache` is an internal caching mechanism that stores user and clan information. It is populated automatically when the handler receives persona state updates from the Steam network. This cache allows methods like `GetFriendPersonaName()` and `GetFriendPersonaState()` to return data immediately without network round-trips.

The cache utilizes `AccountList<T>`, which inherits from `ConcurrentDictionary<SteamID, T>`, to ensure thread-safe access to account data.

The cache stores:
- **LocalUser**: Information about the logged-in user (name, persona state).
- **Users**: Friend information indexed by `SteamID` (name, persona state, relationship, game being played, avatar hash).
- **Clans**: Clan information indexed by `SteamID` (name, relationship, avatar hash).

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:25-50](), [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/FriendCache.cs:51-92]()

## Friend List Management

### Friend List Initialization and Updates

The friend list is populated during the login process when Steam sends a `ClientFriendsList` message. The handler processes this message in `HandleFriendsList()`, which:

1. Clears the existing friend and clan lists if the update is not incremental.
2. Updates the `AccountCache` with relationship information for each friend.
3. Adds new friends to `friendList` or clans to `clanList`.
4. Removes friends/clans that are no longer in the relationship.
5. Requests detailed persona information for all friends via `ClientRequestFriendData`.

**Friend List Initialization Flow**

```mermaid
sequenceDiagram
    participant Steam as "Steam Network"
    participant CMClient as "CMClient"
    participant SC as "SteamClient"
    participant SF as "SteamFriends"
    participant Cache as "AccountCache"
    participant App as "Application"
    
    Note over Steam,App: Initial Friend List Load
    Steam->>CMClient: EMsg.ClientFriendsList
    CMClient->>SC: Dispatch Message
    SC->>SF: HandleMsg(IPacketMsg)
    SF->>SF: HandleFriendsList()
    SF->>Cache: Update User/Clan relationships
    SF->>SF: Update friendList/clanList
    SF->>CMClient: EMsg.ClientRequestFriendData
    CMClient->>Steam: Request persona data
    SF->>SC: PostCallback(FriendsListCallback)
    SC->>App: FriendsListCallback
    
    Note over Steam,App: Persona State Response
    Steam->>CMClient: EMsg.ClientPersonaState
    CMClient->>SC: Dispatch Message
    SC->>SF: HandleMsg(IPacketMsg)
    SF->>SF: HandlePersonaState()
    SF->>Cache: Update User data
    SF->>SC: PostCallback(PersonaStateCallback)
    SC->>App: PersonaStateCallback
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:696-785]()

### Retrieving Friend Information

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GetFriendCount()` | `int` | Number of friends in the friend list |
| `GetFriendByIndex(int index)` | `SteamID` | Get friend's SteamID by list index (0-based) |
| `GetFriendPersonaName(SteamID)` | `string?` | Friend's display name from cache |
| `GetFriendPersonaState(SteamID)` | `EPersonaState` | Friend's online status from cache |
| `GetFriendRelationship(SteamID)` | `EFriendRelationship` | Relationship type (friend, ignored, etc.) |
| `GetFriendGamePlayed(SteamID)` | `GameID` | GameID of the game the friend is playing |
| `GetFriendGamePlayedName(SteamID)` | `string?` | Name of the game the friend is playing |
| `GetFriendAvatar(SteamID)` | `byte[]?` | SHA-1 hash of the friend's avatar image |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:106-189]()

### Adding and Removing Friends

**Adding Friends**

The `AddFriend()` method has two overloads:
- `AddFriend(string accountNameOrEmail)`: Sends `EMsg.ClientAddFriend` with the account name or email.
- `AddFriend(SteamID steamId)`: Sends `EMsg.ClientAddFriend` with the SteamID.

**Removing Friends**

`RemoveFriend(SteamID steamId)` sends a `CMsgClientRemoveFriend` message with `EMsg.ClientRemoveFriend`.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:278-319]()

## Persona Management

### Local User Persona

The local user's persona information is stored in `cache.LocalUser`.

**Persona Methods**

| Method | Type | Description |
|--------|------|-------------|
| `GetPersonaName()` | Get | Returns `cache.LocalUser.Name` |
| `SetPersonaName(string name)` | Set | Updates cache and sends `EMsg.ClientChangeStatus` |
| `GetPersonaState()` | Get | Returns `cache.LocalUser.PersonaState` |
| `SetPersonaState(EPersonaState state)` | Set | Updates cache and sends `EMsg.ClientChangeStatus` |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:58-100]()

## Chat System

### Friend Chat Messages

**SendChatMessage(SteamID target, EChatEntryType type, string message)**

Sends a direct message to a friend using `CMsgClientFriendMsg`.

**Message Flow Diagram**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SF as "SteamFriends"
    participant SC as "SteamClient"
    participant Steam as "Steam Network"
    
    Note over App,Steam: Outgoing Message
    App->>SF: SendChatMessage(target, type, message)
    SF->>SC: Client.Send(CMsgClientFriendMsg)
    SC->>Steam: EMsg.ClientFriendMsg
    
    Note over App,Steam: Incoming Message
    Steam->>SC: EMsg.ClientFriendMsgIncoming
    SC->>SF: HandleMsg(packetMsg)
    SF->>SC: PostCallback(FriendMsgCallback)
    SC->>App: FriendMsgCallback
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:257-276](), [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs:404-496]()

### Chat Rooms (Legacy Group Chat)

Chat rooms are identified by chat-specific SteamIDs. `SteamFriends` handles the conversion between Clan IDs and Chat IDs automatically.

**Chat Room Callbacks**

| Callback | Trigger Message | Purpose |
|----------|----------------|---------|
| `ChatEnterCallback` | `EMsg.ClientChatEnter` | Fired when successfully joining a chat |
| `ChatMsgCallback` | `EMsg.ClientChatMsg` | Chat message received in room |
| `ChatMemberInfoCallback` | `EMsg.ClientChatMemberInfo` | Member join/leave/state changes |
| `ChatRoomInfoCallback` | `EMsg.ClientChatRoomInfo` | Chat room metadata changes |
| `ChatInviteCallback` | `EMsg.ClientChatInvite` | Invitation to join a chat room |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:322-526](), [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs:24-65]()

## Clan (Steam Group) Management

**Clan Query Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GetClanCount()` | `int` | Number of clans in the clan list |
| `GetClanByIndex(int index)` | `SteamID` | Get clan's SteamID by index |
| `GetClanName(SteamID)` | `string?` | Clan name from cache |
| `GetClanRelationship(SteamID)` | `EClanRelationship` | Relationship with the clan |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:196-255]()

## Profile and Ignore Management

**RequestProfileInfo(SteamID steamId)**
Sends `CMsgClientFriendProfileInfo` to request detailed profile data. Returns an `AsyncJob<ProfileInfoCallback>`.

**IgnoreFriend(SteamID steamId, bool setIgnore = true)**
Sends `MsgClientSetIgnoreFriend` to block or unblock a user. Returns an `AsyncJob<IgnoreFriendCallback>`.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:567-607](), [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/Callbacks.cs:927-1072]()

## Callbacks

**Callback Mapping (GetCallback Method)**

```mermaid
graph LR
    subgraph "EMsg to Callback Mapping"
        EMsg.ClientClanState --> ClanStateCallback
        EMsg.ClientFriendMsgIncoming --> FriendMsgCallback
        EMsg.ClientFriendMsgEchoToSender --> FriendMsgEchoCallback
        EMsg.ClientAddFriendResponse --> FriendAddedCallback
        EMsg.ClientChatEnter --> ChatEnterCallback
        EMsg.ClientChatMsg --> ChatMsgCallback
        EMsg.ClientChatMemberInfo --> ChatMemberInfoCallback
        EMsg.ClientChatRoomInfo --> ChatRoomInfoCallback
        EMsg.ClientChatActionResult --> ChatActionResultCallback
        EMsg.ClientChatInvite --> ChatInviteCallback
        EMsg.ClientSetIgnoreFriendResponse --> IgnoreFriendCallback
        EMsg.ClientFriendProfileInfoResponse --> ProfileInfoCallback
    end
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamFriends/SteamFriends.cs:27-42]()

---

# Page: Unified Messages (SteamUnifiedMessages)

# Unified Messages (SteamUnifiedMessages)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Base/Generated/ClientObjects.cs](SteamKit2/SteamKit2/Base/Generated/ClientObjects.cs)
- [SteamKit2/SteamKit2/Base/Generated/Enums.cs](SteamKit2/SteamKit2/Base/Generated/Enums.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Deadlock/MsgGCServer.cs](SteamKit2/SteamKit2/Base/Generated/GC/Deadlock/MsgGCServer.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgChat.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgChat.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgCloud.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgCloud.cs)
- [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCheckout.cs](SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCheckout.cs)
- [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCommon.cs](SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCommon.cs)
- [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCommunity.cs](SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCommunity.cs)
- [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgLoyaltyRewards.cs](SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgLoyaltyRewards.cs)
- [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgUserReviews.cs](SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgUserReviews.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs)

</details>



## Purpose and Scope

The `SteamUnifiedMessages` handler provides access to Steam's internal RPC (Remote Procedure Call) service architecture. It enables communication with Steam's backend services using a service-oriented pattern where methods are called by name and messages are exchanged using Protocol Buffers serialization.

This handler differs from traditional handlers (like `SteamUser` or `SteamApps`) by providing a generic framework for calling any Steam service method rather than offering specific pre-defined methods. It is primarily used for advanced scenarios where direct access to Steam's internal services is required.

For interacting with specific game features, see [Game Coordinator](#4.5). For general user authentication and account operations, see [User Authentication (SteamUser)](#4.1).

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:12-16]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        CloudHandler["SteamCloud Handler"]
    end
    
    subgraph "SteamUnifiedMessages Handler"
        SUM["SteamUnifiedMessages"]
        ServiceDict["_handlers<br/>ConcurrentDictionary"]
        
        subgraph "Services"
            CloudSvc["Cloud Service"]
            PlayerSvc["Player Service"]
            CustomSvc["UnifiedService Subclasses"]
        end
    end
    
    subgraph "Message Processing"
        SendMsg["SendMessage<TRequest, TResult>"]
        SendNotif["SendNotification<TRequest>"]
        HandleMsg["HandleMsg"]
        Router["Service Router<br/>Parse target_job_name"]
    end
    
    subgraph "Network Layer"
        SteamClient["SteamClient<br/>Message Dispatcher"]
        CMClient["CMClient<br/>Connection"]
    end
    
    subgraph "Callbacks"
        RespCallback["ServiceMethodResponse<T>"]
        NotifCallback["ServiceMethodNotification<T>"]
    end
    
    App -->|"CreateService<TService>()"| SUM
    SUM -->|Registers| ServiceDict
    ServiceDict --> CloudSvc & PlayerSvc & CustomSvc
    
    App -->|Call Method| CloudSvc
    CloudSvc -->|Builds Request| SendMsg
    SendMsg -->|"EMsg.ServiceMethodCallFromClient"| SteamClient
    
    SteamClient -->|"EMsg.ServiceMethodResponse"| HandleMsg
    HandleMsg --> Router
    Router -->|Matches Service| ServiceDict
    ServiceDict -->|Delegates to| CloudSvc
    CloudSvc -->|Creates| RespCallback
    RespCallback -->|Posts to| App
    
    SteamClient -->|"EMsg.ServiceMethod"| HandleMsg
    Router -->|Notification| ServiceDict
    ServiceDict -->|Delegates to| CustomSvc
    CustomSvc -->|Creates| NotifCallback
```

**Diagram: SteamUnifiedMessages Architecture and Message Flow**

The handler manages a dictionary of registered services, routes incoming messages to the appropriate service based on the job name format, and facilitates both request/response and notification patterns.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:15-32](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:99-130]()

## Service Pattern

### Creating Services

Services are created using the `CreateService<TService>()` method, which instantiates and registers a service implementation. Services are singletons per handler instance - multiple calls return the same service object.

```mermaid
sequenceDiagram
    participant App as Application
    participant SUM as SteamUnifiedMessages
    participant Dict as _handlers Dictionary
    participant Svc as TService Instance
    
    App->>SUM: CreateService<TService>()
    SUM->>Svc: new TService()
    SUM->>Svc: Set UnifiedMessages property
    SUM->>Dict: GetOrAdd(service.ServiceName, service)
    Dict-->>SUM: Return existing or new
    SUM-->>App: Return TService instance
```

**Diagram: Service Creation and Registration**

| Method | Purpose | Returns |
|--------|---------|---------|
| `CreateService<TService>()` | Creates or retrieves a service instance | `TService` instance |
| `RemoveService<TService>()` | Removes a service from the handler | void |

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:24-42]()

### Service Implementation Requirements

Services must:
1. Inherit from `UnifiedService` abstract class.
2. Implement `ServiceName` property (e.g., "Cloud", "Player").
3. Implement `HandleResponseMsg(string methodName, PacketClientMsgProtobuf packetMsg)`.
4. Implement `HandleNotificationMsg(string methodName, PacketClientMsgProtobuf packetMsg)`.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:147-161]()

## Message Types

### Request/Response Pattern

The request/response pattern is used when a method call expects a response from the Steam backend. Messages are sent using `SendMessage<TRequest, TResult>()`.

```mermaid
flowchart LR
    subgraph "Client Side"
        Request["TRequest<br/>(e.g. CCloud_GetFileDetails_Request)"]
        SendMsg["SendMessage<TRequest, TResult>"]
        Job["AsyncJob<ServiceMethodResponse<TResult>>"]
    end
    
    subgraph "Network"
        OutMsg["EMsg.ServiceMethodCallFromClient<br/>target_job_name: Service.Method#1"]
        InMsg["EMsg.ServiceMethodResponse<br/>target_job_name: Service.Method#1"]
    end
    
    subgraph "Server Side"
        SteamSvc["Steam Service"]
        Response["TResult<br/>(e.g. CCloud_GetFileDetails_Response)"]
    end
    
    Request --> SendMsg
    SendMsg -->|SourceJobID assigned| Job
    SendMsg --> OutMsg
    OutMsg --> SteamSvc
    SteamSvc --> Response
    Response --> InMsg
    InMsg -->|Matched by JobID| Job
```

**Diagram: Request/Response Message Flow**

Key characteristics:
- Includes `SourceJobID` for response matching.
- Returns `AsyncJob<ServiceMethodResponse<TResult>>` that can be awaited.
- Uses `EMsg.ServiceMethodCallFromClient` or `EMsg.ServiceMethodCallFromClientNonAuthed` depending on login state.
- Response arrives as `EMsg.ServiceMethodResponse`.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:54-73]()

### Notification Pattern

Notifications are one-way messages sent to the Steam backend without expecting a response. They use `SendNotification<TRequest>()`.

| Pattern | SourceJobID | EMsg Type | Awaitable | Use Case |
|---------|-------------|-----------|-----------|----------|
| Request/Response | Set | ServiceMethodCallFromClient | Yes | Method calls requiring results |
| Notification | Not set | ServiceMethodCallFromClient | No | Fire-and-forget operations |

Important: Notifications must not set `SourceJobID`, as Steam servers will reject messages with job IDs for notification-type methods.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:81-96]()

## Service Registration and Message Routing

### Job Name Format

Steam unified messages use a specific job name format for routing: `ServiceName.MethodName#Version`. Example: `Cloud.GetFileDetails#1`.

### Routing Process

```mermaid
flowchart TD
    Incoming["Incoming Message<br/>EMsg.ServiceMethod/Response"]
    CheckType{"Message Type?"}
    ParseName["Parse target_job_name"]
    ExtractParts["Extract:<br/>- ServiceName (before '.')<br/>- MethodName (between '.' and '#')"]
    LookupService{"Service Registered?"}
    RouteResp["Route to Service<br/>HandleResponseMsg(methodName)"]
    RouteNotif["Route to Service<br/>HandleNotificationMsg(methodName)"]
    Ignore["Ignore Message"]
    
    Incoming --> CheckType
    CheckType -->|"ServiceMethodResponse"| ParseName
    CheckType -->|"ServiceMethod"| ParseName
    CheckType -->|"Other"| Ignore
    
    ParseName --> ExtractParts
    ExtractParts --> LookupService
    LookupService -->|"Yes"| CheckType2{"Response or<br/>Notification?"}
    LookupService -->|"No"| Ignore
    
    CheckType2 -->|"Response"| RouteResp
    CheckType2 -->|"Notification"| RouteNotif
```

**Diagram: Message Routing Logic**

The routing algorithm parses the `target_job_name` string from the Protobuf header to identify the target service and method.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:99-130]()

## Callbacks

### ServiceMethodResponse<T>

Returned when a service method call receives a response from the Steam backend.

| Property | Type | Description |
|----------|------|-------------|
| `Result` | `EResult` | Result code of the operation (from header `eresult`) |
| `Body` | `T` | Deserialized Protobuf response message |
| `JobID` | `JobID` | Job identifier matching the request |

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/Callbacks.cs:15-34]()

### ServiceMethodNotification<T>

Received when the Steam backend sends an unsolicited notification to the client.

| Property | Type | Description |
|----------|------|-------------|
| `Body` | `T` | Deserialized Protobuf notification data |
| `JobName` | `string` | Full job name including version |

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/Callbacks.cs:39-57]()

## Authentication Context

The handler automatically selects the appropriate message type based on authentication state:

```mermaid
flowchart TD
    SendMsg["SendMessage/SendNotification Called"]
    CheckAuth{"Client.SteamID<br/>is null?"}
    UseNonAuthed["Use EMsg.ServiceMethodCallFromClientNonAuthed"]
    UseAuthed["Use EMsg.ServiceMethodCallFromClient"]
    Send["Send to Steam"]
    
    SendMsg --> CheckAuth
    CheckAuth -->|"Yes (Not logged in)"| UseNonAuthed
    CheckAuth -->|"No (Logged in)"| UseAuthed
    UseNonAuthed --> Send
    UseAuthed --> Send
```

**Diagram: Authentication-Based Message Type Selection**

- **Authenticated**: `EMsg.ServiceMethodCallFromClient` - Used when client has a valid SteamID.
- **Non-Authenticated**: `EMsg.ServiceMethodCallFromClientNonAuthed` - Used for pre-login operations.

**Sources:** [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:62-63](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUnifiedMessages/SteamUnifiedMessages.cs:91-92]()

## Integration with Steam's RPC Architecture

Steam's backend consists of numerous microservices, each exposing RPC methods through the unified messaging system. These are represented in code by generated classes within namespaces like `SteamKit2.Internal` and `SteamKit2.WebUI.Internal`.

| Service Category | Examples | Purpose |
|-----------------|----------|---------|
| Community | `SteamMsgCommunity.cs` | Social features and group interactions |
| Economy | `SteamMsgLoyaltyRewards.cs` | Points and rewards management |
| Content | `SteamMsgCloud.cs` | Cloud storage and sync |
| Checkout | `SteamMsgCheckout.cs` | License and purchase validation |

**Sources:** [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCommunity.cs:1-10](), [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgLoyaltyRewards.cs:1-10](), [SteamKit2/SteamKit2/Base/Generated/SteamMsgCloud.cs:1-10](), [SteamKit2/SteamKit2/Base/Generated/WebUI/SteamMsgCheckout.cs:1-10]()

---

# Page: Game Coordinator

# Game Coordinator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/MsgGC.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/MsgGC.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgBase.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgBase.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGC.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGC.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCEcon.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCEcon.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCSDK.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCSDK.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCSystem.cs](SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCSystem.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClient.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClient.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClientFantasy.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClientFantasy.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClientMatchMgmt.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClientMatchMgmt.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommon.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommon.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonLobby.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonLobby.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonMatchMgmt.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonMatchMgmt.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCMsgId.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCMsgId.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCServer.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCServer.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgMatchMetadata.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgMatchMetadata.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgSharedEnums.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgSharedEnums.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/SteamMsgGCEcon.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/SteamMsgGCEcon.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/Dota/SteamMsgGCSDK.cs](SteamKit2/SteamKit2/Base/Generated/GC/Dota/SteamMsgGCSDK.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/TF2/MsgGC.cs](SteamKit2/SteamKit2/Base/Generated/GC/TF2/MsgGC.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgBase.cs](SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgBase.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgGC.cs](SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgGC.cs)
- [SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgGCEcon.cs](SteamKit2/SteamKit2/Base/Generated/GC/TF2/SteamMsgGCEcon.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs)

</details>



The Game Coordinator (GC) system provides communication with game-specific backend servers for multiplayer games such as Dota 2, Team Fortress 2, Counter-Strike: Global Offensive, and Deadlock. These coordinators handle matchmaking, inventory management, game server allocation, and other game-specific functionality separate from the main Steam network.

For general Steam network communication, see [Core Architecture](). For handler architecture concepts, see [Steam Feature Handlers]().

## Overview

The Game Coordinator is a specialized subsystem within Steam that manages game-specific operations. Unlike the main Steam network which handles authentication, friends, and content delivery, each game with a Game Coordinator runs its own independent backend service that communicates through a standardized protocol.

Title: Game Coordinator Message Flow Architecture
```mermaid
graph TB
    subgraph "Client Application"
        App["Application Code"]
        GCHandler["SteamGameCoordinator Handler"]
    end
    
    subgraph "SteamKit2 Core"
        Client["SteamClient"]
        CMClient["CMClient"]
    end
    
    subgraph "Steam Network"
        CM["CM Server"]
    end
    
    subgraph "Game Coordinators"
        DotaGC["Dota 2 GC AppID: 570"]
        TF2GC["TF2 GC AppID: 440"]
        CSGOGC["CS:GO GC AppID: 730"]
    end
    
    App -->|"Send(IClientGCMsg, appId)"| GCHandler
    GCHandler -->|"CMsgGCClient"| Client
    Client --> CMClient
    CMClient -->|"EMsg.ClientToGC"| CM
    CM --> DotaGC
    CM --> TF2GC
    CM --> CSGOGC
    
    DotaGC -->|"Game Messages"| CM
    TF2GC -->|"Game Messages"| CM
    CSGOGC -->|"Game Messages"| CM
    CM -->|"EMsg.ClientFromGC"| CMClient
    CMClient --> Client
    Client -->|"MessageCallback"| GCHandler
    GCHandler -->|"Callback"| App
```
Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs:1-89]()

## Handler Architecture

### SteamGameCoordinator Handler

The `SteamGameCoordinator` class is the primary handler for all Game Coordinator communication. It extends `ClientMsgHandler` and provides methods to send and receive game-specific messages.

| Method | Purpose | Parameters |
|--------|---------|------------|
| `Send(IClientGCMsg, uint)` | Sends a GC message to a specific game | Message object, AppID |
| `HandleMsg(IPacketMsg)` | Processes incoming messages from Steam | Packet message |

The handler maintains a dispatch map that routes `EMsg.ClientFromGC` messages to the appropriate callback handler:

Title: Message Send and Receive Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant GCH as SteamGameCoordinator
    participant SC as SteamClient
    participant Net as Network
    participant GC as Game Coordinator
    
    App->>GCH: Send(IClientGCMsg, appId)
    GCH->>GCH: Wrap in CMsgGCClient
    GCH->>SC: Send(ClientMsgProtobuf)
    SC->>Net: EMsg.ClientToGC
    Net->>GC: Route by AppID
    
    GC->>Net: Response
    Net->>SC: EMsg.ClientFromGC
    SC->>GCH: HandleMsg(IPacketMsg)
    GCH->>GCH: HandleFromGC()
    GCH->>GCH: Create MessageCallback
    GCH->>App: PostCallback(MessageCallback)
```
Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs:14-61]()

### Message Wrapper Protocol

Game Coordinator messages are encapsulated in Steam client messages for transport. The `CMsgGCClient` wrapper contains the target `appid`, the `msgtype` (often an enum value like `EDOTAGCMsg`), and the serialized `payload`.

Title: Message Encapsulation Structure
```mermaid
graph LR
    subgraph "Outbound"
        GCMsg["IClientGCMsg"]
        Wrapper1["CMsgGCClient"]
        Steam1["EMsg.ClientToGC"]
    end
    
    subgraph "Inbound"
        Steam2["EMsg.ClientFromGC"]
        Wrapper2["CMsgGCClient"]
        Packet["IPacketGCMsg"]
    end
    
    GCMsg -->|"msgtype + payload"| Wrapper1
    Wrapper1 -->|"+ appid"| Steam1
    
    Steam2 -->|"Extract"| Wrapper2
    Wrapper2 -->|"Parse by msgtype"| Packet
```
Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs:21-35]()

## Message Types and Protocols

### Game-Specific Message Namespaces

Each supported game has its own namespace containing generated protobuf message definitions and enums for message IDs.

Title: Game-Specific Message Organization
```mermaid
graph TB
    subgraph "SteamKit2.GC.Dota.Internal"
        DotaMsgId["EDOTAGCMsg ~700 types"]
        DotaCommon["CSODOTAGameAccountClient"]
        DotaClient["CMsgDOTAMatch"]
        DotaServer["CMsgGameserverCrash"]
    end
    
    subgraph "SteamKit2.GC.CSGO.Internal"
        CSGOMsgId["ECsgoGCMsg"]
        CSGOMessages["DetailedSearchStatistic"]
    end
    
    subgraph "SteamKit2.GC.TF2.Internal"
        TF2MsgId["ETFGCMsg"]
        TF2Messages["CMsgTFWorldStatus"]
    end
    
    DotaMsgId --- DotaCommon
    DotaMsgId --- DotaClient
    DotaMsgId --- DotaServer
```
Sources: [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCMsgId.cs:12-156](), [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/MsgGC.cs:9-117](), [SteamKit2/SteamKit2/Base/Generated/GC/TF2/MsgGC.cs:9-161]()

### Dota 2 Message Categories

Dota 2 has an extensive GC message protocol with several categories:

| Category | Example Messages | Purpose |
|----------|------------------|---------|
| **Common** | `CSODOTAGameAccountClient` | Account statistics, levels, behavior scores [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommon.cs:12-68]() |
| **Client** | `CMsgDOTAMatch`, `CMsgDOTARequestMatchesResponse` | Match data, match requests [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCClient.cs:59-134]() |
| **Server** | `CMsgGameserverCrash`, `CMsgPoorNetworkConditions` | Game server status and health [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCServer.cs:12-121]() |
| **Match Management** | `CSODOTAPartyMember`, `CSODOTAParty` | Matchmaking and party state [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonMatchMgmt.cs:12-151]() |
| **Econ** | `CMsgApplyAutograph`, `CMsgCraftingResponse` | Economy and item management [SteamKit2/SteamKit2/Base/Generated/GC/Dota/SteamMsgGCEcon.cs:12-163]() |

The message ID enumeration `EDOTAGCMsg` defines message types starting at base value 7000 [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCMsgId.cs:13-15]().

### CS:GO and TF2 Messages

**CS:GO Messages:**
- `GameServerPing`: Ping information for game servers [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/MsgGC.cs:12-49]().
- `DetailedSearchStatistic`: Matchmaking queue statistics [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/MsgGC.cs:80-117]().
- `CMsgGCGiftedItems`: Economy gift tracking [SteamKit2/SteamKit2/Base/Generated/GC/CSGO/SteamMsgGCEcon.cs:12-62]().

**TF2 Messages:**
- `CMsgTFGoldenWrenchBroadcast`: Global item destruction/creation notifications [SteamKit2/SteamKit2/Base/Generated/GC/TF2/MsgGC.cs:12-50]().
- `CMsgTFWorldStatus`: Event status such as Beta stress tests [SteamKit2/SteamKit2/Base/Generated/GC/TF2/MsgGC.cs:121-161]().

## Protobuf Message Structure

All GC messages follow protobuf conventions. Classes implement `IExtensible` and provide properties with `ShouldSerialize` and `Reset` methods for optional fields.

Title: Code Entity Mapping - Dota Account Client
```mermaid
classDiagram
    class CSODOTAGameAccountClient {
        +uint account_id
        +uint wins
        +uint losses
        +uint xp
        +uint level
        +uint low_priority_until_date
        +ShouldSerializeaccount_id()
        +Resetaccount_id()
    }
    CSODOTAGameAccountClient ..> IExtensible : implements
```
Sources: [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommon.cs:12-107]()

## Usage Patterns

### Receiving GC Messages

Incoming GC messages are dispatched as `MessageCallback` objects. The `SteamGameCoordinator` handler processes `EMsg.ClientFromGC`, extracts the inner GC message, and posts it to the callback manager.

Title: GC Message Dispatching
```mermaid
sequenceDiagram
    participant SC as SteamClient
    participant SGC as SteamGameCoordinator
    participant CB as CallbackManager
    
    SC->>SGC: HandleMsg(packetMsg)
    Note over SGC: packetMsg.MsgType == EMsg.ClientFromGC
    SGC->>SGC: HandleFromGC(packetMsg)
    SGC->>CB: PostCallback(new MessageCallback(packetMsg))
```
Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs:40-61]()

### Shared Objects (CSO)

Many GC messages are Client Shared Objects (CSO) that represent synchronized state between client and server. These are often used for persistent entities like parties or lobbies.

| Object | Namespace | Key Properties |
|--------|-----------|----------------|
| `CSODOTAParty` | `SteamKit2.GC.Dota.Internal` | Party ID, member list, leader [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonMatchMgmt.cs:151-154]() |
| `CSODOTAPartyMember` | `SteamKit2.GC.Dota.Internal` | Coach status, region pings, Dota Plus status [SteamKit2/SteamKit2/Base/Generated/GC/Dota/MsgGCCommonMatchMgmt.cs:12-53]() |

## Integration with Other Handlers

The GC system interacts with other Steam features:
- **SteamUserStats**: While GC handles in-game stats, `SteamUserStats` handles Steam-level leaderboards and player counts [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:17-43]().
- **SteamCloud**: Used for synchronizing game settings that the GC might reference [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:15-20]().

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:17-43](), [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:15-20]()

---

# Page: Other Handlers

# Other Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/TicketInfo.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/TicketInfo.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamGameCoordinator/SteamGameCoordinator.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Lobby.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Lobby.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamNetworking/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamNetworking/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamNetworking/SteamNetworking.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamNetworking/SteamNetworking.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/Callbacks.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs)

</details>



## Purpose and Scope

This page documents additional `ClientMsgHandler` implementations in SteamKit2 that provide specialized functionality for interacting with Steam services. These handlers complement the core handlers covered in previous sections: for user authentication, see [User Authentication (SteamUser)](#4.1); for app and license management, see [Apps and Licenses (SteamApps)](#4.2); for social features, see [Friends and Chat (SteamFriends)](#4.3); for RPC services, see [Unified Messages (SteamUnifiedMessages)](#4.4); for game-specific protocols, see [Game Coordinator](#4.5).

The handlers documented here support:
- Cloud storage and user-generated content (`SteamCloud`)
- Workshop file enumeration (`SteamWorkshop`)
- Player statistics and leaderboards (`SteamUserStats`)
- Game server authentication and status (`SteamGameServer`)
- Server list queries (`SteamMasterServer`)
- Screenshot management (`SteamScreenshots`)
- Lobby creation and matchmaking (`SteamMatchmaking`)
- Auth session ticket generation and verification (`SteamAuthTicket`)
- Legacy and P2P networking (`SteamNetworking`)

## Handler Overview

All handlers inherit from `ClientMsgHandler` and follow the standard SteamKit2 handler pattern: they register with `SteamClient`, receive messages via `HandleMsg`, and post callbacks for asynchronous responses.

**Handler Comparison**

| Handler | Primary Purpose | Message Pattern | Key Feature |
|---------|----------------|-----------------|-------------|
| `SteamCloud` | Remote storage and UGC | Unified Messages (async/await) | Uses `SteamUnifiedMessages` internally |
| `SteamWorkshop` | Workshop file enumeration | Request/Response | AsyncJob pattern |
| `SteamUserStats` | Stats and leaderboards | Request/Response | Leaderboard CRUD operations |
| `SteamGameServer` | Game server operations | Authentication + Status | Server-side authentication |
| `SteamMasterServer` | Server list queries | Request/Response | IP/filter-based queries |
| `SteamScreenshots` | Screenshot management | Request/Response | UFS integration |
| `SteamMatchmaking` | Lobby matchmaking | Request/Response + Events | Complex lobby state management |
| `SteamAuthTicket` | Session tickets | Async Task Pattern | CRC-based ticket verification |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:14-18](), [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:14-15](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:14-17](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs:14-16](), [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs:7-10](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs:10-13](), [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:16-19]()

## Handler Architecture

```mermaid
graph TB
    ClientMsgHandler["ClientMsgHandler<br/>(Abstract Base)"]
    
    SteamCloud["SteamCloud"]
    SteamWorkshop["SteamWorkshop"]
    SteamUserStats["SteamUserStats"]
    SteamGameServer["SteamGameServer"]
    SteamMasterServer["SteamMasterServer"]
    SteamScreenshots["SteamScreenshots"]
    SteamMatchmaking["SteamMatchmaking"]
    SteamAuthTicket["SteamAuthTicket"]
    
    SteamUnifiedMessages["SteamUnifiedMessages"]
    CloudService["Cloud.Service"]
    
    ClientMsgHandler --> SteamCloud
    ClientMsgHandler --> SteamWorkshop
    ClientMsgHandler --> SteamUserStats
    ClientMsgHandler --> SteamGameServer
    ClientMsgHandler --> SteamMasterServer
    ClientMsgHandler --> SteamScreenshots
    ClientMsgHandler --> SteamMatchmaking
    ClientMsgHandler --> SteamAuthTicket
    
    SteamCloud -.->|"uses internally"| SteamUnifiedMessages
    SteamUnifiedMessages --> CloudService
    
    SteamClient["SteamClient"] --> ClientMsgHandler
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:17](), [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:15](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:17](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs:16](), [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs:10](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs:13](), [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:19]()

## SteamCloud

`SteamCloud` provides access to Steam's remote storage and user-generated content (UGC) systems. Unlike other handlers, it uses `SteamUnifiedMessages` internally and exposes async/await-based APIs.

**Key Methods**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `RequestUGCDetails(UGCHandle)` | `Task<UGCDetailsCallback>` | Retrieves metadata for a specific UGC item |
| `GetSingleFileInfo(uint, string)` | `Task<SingleFileInfoCallback>` | Gets details for a Cloud storage file |
| `ShareFile(uint, string)` | `Task<ShareFileCallback>` | Makes a Cloud file publicly visible via UGC |

**Implementation Pattern**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SC as "SteamCloud"
    participant SUM as "SteamUnifiedMessages"
    participant CloudSvc as "Cloud.Service"
    
    App->>SC: "await RequestUGCDetails(ugcId)"
    SC->>SUM: "CreateService<Cloud>()"
    SUM-->>SC: "CloudService instance"
    SC->>CloudSvc: "await GetFileDetails(request)"
    CloudSvc->>SUM: "SendMessage<TRequest, TResponse>"
    Note over SUM: "Sends ServiceMethodCallFromClient"
    SUM-->>CloudSvc: "ServiceMethodResponse"
    CloudSvc-->>SC: "response"
    SC->>SC: "new UGCDetailsCallback(response)"
    SC-->>App: "UGCDetailsCallback"
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:20-39](), [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:42-61](), [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:64-83]()

## SteamWorkshop

`SteamWorkshop` enables enumeration of Workshop files based on user actions (e.g., subscribed, favorited, voted on).

**Key Methods**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `EnumeratePublishedFilesByUserAction(EnumerationUserDetails)` | `AsyncJob<UserActionPublishedFilesCallback>` | Lists Workshop files filtered by user action |

**Request Details**

The `EnumerationUserDetails` class specifies:
- `AppID` - Workshop AppID to query
- `StartIndex` - Pagination starting point
- `UserAction` - Filter by `EWorkshopFileAction` (e.g., `Played`, `Completed`, `Subscribed`)

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:26-52](), [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:54-75]()

## SteamUserStats

`SteamUserStats` provides access to game statistics and leaderboard systems.

**API Methods**

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `GetNumberOfCurrentPlayers` | `uint appId` | `AsyncJob<NumberOfPlayersCallback>` | Current player count for an app |
| `FindLeaderboard` | `uint appId, string name` | `AsyncJob<FindOrCreateLeaderboardCallback>` | Locate existing leaderboard |
| `CreateLeaderboard` | `uint appId, string name, ELeaderboardSortMethod, ELeaderboardDisplayType` | `AsyncJob<FindOrCreateLeaderboardCallback>` | Create new leaderboard |
| `GetLeaderboardEntries` | `uint appId, int id, int rangeStart, int rangeEnd, ELeaderboardDataRequest` | `AsyncJob<LeaderboardEntriesCallback>` | Retrieve leaderboard rows |

**Message Routing**

All leaderboard operations require `ProtoHeader.routing_appid` to be set correctly to receive responses. This is handled automatically by the handler implementation.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:28-43](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:46-68](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:69-96](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:98-126](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:58-59]()

## SteamAuthTicket

The `SteamAuthTicket` handler manages the generation and verification of authentication session tickets used for game server joining and Web API authentication.

**Key Components**

- `TicketType`: Enum specifying `AuthSession` (2) or `WebApiTicket` (5). [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:24-35]()
- `TicketInfo`: A wrapper around the generated ticket bytes, providing a `Dispose` method to cancel the ticket on the Steam backend. [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/TicketInfo.cs:11-41]()

**Ticket Generation Flow**

The handler requires valid `GameConnectTokens` (received via `EMsg.ClientGameConnectTokens`) and an app ownership ticket from `SteamApps`. [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:84-117]()

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SAT as "SteamAuthTicket"
    participant Apps as "SteamApps"
    participant Steam as "Steam Network"
    
    App->>SAT: "GetAuthSessionTicket(appid)"
    SAT->>Apps: "GetAppOwnershipTicket(appid)"
    Apps-->>SAT: "Ownership Ticket"
    SAT->>SAT: "Dequeue GameConnectToken"
    SAT->>SAT: "BuildAuthTicket(token, type)"
    SAT->>Steam: "VerifyTicket (EMsg.ClientAuthList)"
    Steam-->>SAT: "EMsg.ClientAuthListAck"
    SAT->>SAT: "CombineTickets(Auth, Ownership)"
    SAT-->>App: "TicketInfo object"
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:66-117](), [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:132-150]()

## SteamMasterServer

`SteamMasterServer` queries Steam's master server for lists of game servers matching specific criteria.

**Query Configuration**

The `QueryDetails` class specifies search parameters:

| Property | Type | Purpose |
|----------|------|---------|
| `AppID` | `uint` | Game AppID |
| `Filter` | `string` | Master Server Query Protocol filter string |
| `Region` | `ERegionCode` | Geographic region |
| `GeoLocatedIP` | `IPAddress` | IP for proximity-based results |
| `MaxServers` | `uint` | Result limit |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs:19-48](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs:56-85]()

## SteamScreenshots

`SteamScreenshots` manages Steam's screenshot library, allowing addition of screenshots that already exist in the User File System (UFS).

**API**

| Method | Parameter | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `AddScreenshot` | `ScreenshotDetails` | `AsyncJob<ScreenshotAddedCallback>` | Register a screenshot |

**ScreenshotDetails Configuration**

| Field | Type | Notes |
|-------|------|-------|
| `GameID` | `GameID?` | Associated game |
| `UFSImageFilePath` | `string` | UFS path to full image |
| `UFSThumbnailFilePath` | `string` | UFS path to thumbnail (200px width) |
| `CreationTime` | `DateTime` | Timestamp |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs:20-79](), [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs:88-118]()

## SteamMatchmaking

`SteamMatchmaking` provides comprehensive lobby management for multiplayer matchmaking, including creation, modification, querying, and membership tracking.

**Lobby Lifecycle Methods**

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `CreateLobby` | `uint appId, ELobbyType, int maxMembers, ...` | `AsyncJob<CreateLobbyCallback>` | Create new lobby |
| `SetLobbyData` | `uint appId, SteamID lobby, ...` | `AsyncJob<SetLobbyDataCallback>` | Update lobby settings |
| `GetLobbyList` | `uint appId, filters, maxLobbies` | `AsyncJob<GetLobbyListCallback>` | Query lobbies |
| `JoinLobby` | `uint appId, SteamID lobby` | `AsyncJob<JoinLobbyCallback>` | Join existing lobby |

**Lobby Filtering System**

The `GetLobbyList` method accepts a list of `Lobby.Filter` objects. These are serialized into `CMsgClientMMSGetLobbyList.Filter` protobuf messages. [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Lobby.cs:19-62]()

| Filter Class | Purpose | Logic |
|--------------|---------|-------|
| `DistanceFilter` | Geographic proximity | `ELobbyDistanceFilter` |
| `NearValueFilter` | Metadata sort preference | Finds values closest to target |
| `NumericalFilter` | Integer comparison | `ELobbyComparison` (Equal, Greater, etc.) |

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs:42-72](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/SteamMatchmaking.cs:166-203](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMatchmaking/Lobby.cs:64-158]()

## Common Patterns

**AsyncJob and Task Usage**

Handlers use either the `AsyncJob<T>` pattern for standard `EMsg` request/responses or `Task<T>` for Unified Message services.

```mermaid
graph LR
    subgraph "Code Entity Space"
        AJ["AsyncJob&lt;T&gt;"]
        Task["Task&lt;T&gt;"]
        SWS["SteamWorkshop"]
        SUS["SteamUserStats"]
        SC["SteamCloud"]
        SAT["SteamAuthTicket"]
    end

    SWS --> AJ
    SUS --> AJ
    SC --> Task
    SAT --> Task
```

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:61](), [SteamKit2/SteamKit2/Steam/Handlers/SteamUserStats/SteamUserStats.cs:33](), [SteamKit2/SteamKit2/Steam/Handlers/SteamCloud/SteamCloud.cs:25](), [SteamKit2/SteamKit2/Steam/Handlers/SteamAuthTicket/SteamAuthTicket.cs:66]()

**Message Handling Flow**

All handlers implement the standard `HandleMsg` pattern to route incoming network packets to callbacks.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamWorkshop/SteamWorkshop.cs:78-92](), [SteamKit2/SteamKit2/Steam/Handlers/SteamMasterServer/SteamMasterServer.cs:88-102](), [SteamKit2/SteamKit2/Steam/Handlers/SteamScreenshots/SteamScreenshots.cs:121-135]()

---

# Page: Content Delivery

# Content Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/.editorconfig](SteamKit2/SteamKit2/.editorconfig)
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs](SteamKit2/SteamKit2/Steam/CDN/Client.cs)
- [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs](SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/Tests/CDNClientFacts.cs](SteamKit2/Tests/CDNClientFacts.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)

</details>



The Content Delivery system in SteamKit2 provides functionality for downloading game content from Steam's Content Delivery Network (CDN). This includes methods for retrieving depot manifests, downloading content chunks, and managing authentication with CDN servers.

## System Overview

The Content Delivery system consists of several components that work together to download game content from Steam's servers. The `CDN.Client` interacts with the `SteamContent` handler and `ContentServerDirectoryService` to discover servers and authorize downloads.

```mermaid
graph TD
    subgraph "Content Delivery System"
        CDNClient["CDN.Client"]
        Server["CDN.Server"]
        DepotManifest["DepotManifest"]
        ContentServerDirectoryService["ContentServerDirectoryService"]
        SteamContent["SteamContent Handler"]
    end

    subgraph "Authentication Flow"
        SteamContent --> |"Gets auth tokens"| GetCDNAuthToken["GetCDNAuthToken()"]
        SteamApps["SteamApps Handler"] --> |"Gets decryption keys"| GetDepotKey["GetDepotDecryptionKey()"]
    end

    subgraph "Server Discovery"
        ContentServerDirectoryService --> |"Discovers CDN servers"| LoadServers["LoadAsync()"]
        SteamContent --> |"Alternative server discovery"| GetServersForSteamPipe["GetServersForSteamPipe()"]
    end

    subgraph "Content Download"
        CDNClient --> |"Downloads manifests"| DownloadManifest["DownloadManifestAsync()"]
        CDNClient --> |"Downloads chunks"| DownloadChunk["DownloadDepotChunkAsync()"]
        DownloadManifest --> DepotManifest
        DepotManifest --> |"Contains"| ChunkList["List of ChunkData"]
        ChunkList --> DownloadChunk
    end
```

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:19-43]()
- [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-187]()

## Core Components

### CDN Client

The `CDN.Client` class is the main entry point for downloading content from Steam's CDN servers. It utilizes an `HttpClient` provided by the `SteamConfiguration` to perform requests. For details, see [CDN Client](#5.1).

```mermaid
classDiagram
    class Client {
        -HttpClient httpClient
        +static TimeSpan RequestTimeout
        +static TimeSpan ResponseBodyTimeout
        +static bool UseLancacheServer
        +Client(SteamClient steamClient)
        +DownloadManifestAsync()
        +DownloadDepotChunkAsync()
    }
```

The client handles:
- **Manifest Downloads**: Retrieves the `DepotManifest` containing file and chunk metadata [SteamKit2/SteamKit2/Steam/CDN/Client.cs:70-173]().
- **Chunk Downloads**: Retrieves individual content chunks, supporting decryption and decompression [SteamKit2/SteamKit2/Steam/CDN/Client.cs:203-328]().
- **Compression Support**: Handles Zstd and LZMA compressed content.

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:19-51]()

### Depot Manifests and Chunks

The `DepotManifest` class represents the metadata for a specific version of a depot. It organizes content into `FileData` and `ChunkData` objects. For details, see [Depot Manifests and Chunks](#5.2).

| Class | Purpose | Key Members |
| :--- | :--- | :--- |
| `DepotManifest` | Root manifest container | `DepotID`, `ManifestGID`, `Files` |
| `FileData` | Metadata for a single file | `FileName`, `TotalSize`, `Chunks` |
| `ChunkData` | Metadata for a file fragment | `ChunkID` (SHA-1), `Checksum` (Adler32), `CompressedLength` |

Manifests support both modern Protobuf-based formats and legacy binary formats (v4) [SteamKit2/SteamKit2/Types/Manifest.cs:85-164](). Filenames within these manifests are often encrypted and require a depot-specific key to decrypt [SteamKit2/SteamKit2/Types/DepotManifest.cs:162-162]().

Sources:
- [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-155]()
- [SteamKit2/SteamKit2/Types/Manifest.cs:17-82]()

## Content Delivery Process

The high-level workflow for retrieving content involves:

1.  **Server Discovery**: Using `ContentServerDirectoryService` or `SteamContent` to find valid `CDN.Server` endpoints.
2.  **Authorization**: Fetching a `CDNAuthToken` for the specific depot and host.
3.  **Manifest Retrieval**: Calling `DownloadManifestAsync` to get the list of files and their constituent chunks [SteamKit2/SteamKit2/Steam/CDN/Client.cs:70-86]().
4.  **Content Retrieval**: Iterating through `ChunkData` and calling `DownloadDepotChunkAsync` to fill local buffers [SteamKit2/SteamKit2/Steam/CDN/Client.cs:203-221]().

### Lancache Support

SteamKit2 includes specialized support for **Lancache**, allowing the client to route downloads through a local network cache if detected [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:20-45](). It identifies Lancache instances by checking if `lancache.steamcontent.com` resolves to a private IP address (RFC1918) [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:52-85]().

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:15-45]()
- [SteamKit2/Tests/CDNClientFacts.cs:122-147]()

## Error Handling and Validation

The system performs extensive validation during the delivery process:
- **Checksum Verification**: Validates downloaded chunks against the Adler32 checksum stored in the manifest [SteamKit2/SteamKit2/Types/DepotManifest.cs:45-45]().
- **Size Validation**: Ensures the downloaded manifest size matches the `Content-Length` header [SteamKit2/SteamKit2/Steam/CDN/Client.cs:128-131]().
- **Timeout Management**: Uses `RequestTimeout` (default 10s) and `ResponseBodyTimeout` (default 60s) to prevent hanging requests [SteamKit2/SteamKit2/Steam/CDN/Client.cs:25-30]().

Sources:
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs:88-100]()
- [SteamKit2/Tests/CDNClientFacts.cs:16-31]()

---

# Page: CDN Client

# CDN Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/.editorconfig](SteamKit2/SteamKit2/.editorconfig)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpPacket.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpPacket.cs)
- [SteamKit2/SteamKit2/Steam/CDN/Client.cs](SteamKit2/SteamKit2/Steam/CDN/Client.cs)
- [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs](SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs)
- [SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs](SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs)
- [SteamKit2/SteamKit2/Steam/CDN/Server.cs](SteamKit2/SteamKit2/Steam/CDN/Server.cs)
- [SteamKit2/SteamKit2/Steam/Handlers/SteamContent/SteamContent.cs](SteamKit2/SteamKit2/Steam/Handlers/SteamContent/SteamContent.cs)
- [SteamKit2/SteamKit2/Steam/WebAPI/ContentServerDirectoryService.cs](SteamKit2/SteamKit2/Steam/WebAPI/ContentServerDirectoryService.cs)
- [SteamKit2/SteamKit2/Util/Adler32.cs](SteamKit2/SteamKit2/Util/Adler32.cs)
- [SteamKit2/SteamKit2/Util/VZipDeltaUtil.cs](SteamKit2/SteamKit2/Util/VZipDeltaUtil.cs)
- [SteamKit2/SteamKit2/Util/VZipUtil.cs](SteamKit2/SteamKit2/Util/VZipUtil.cs)
- [SteamKit2/SteamKit2/Util/VZstdUtil.cs](SteamKit2/SteamKit2/Util/VZstdUtil.cs)
- [SteamKit2/SteamKit2/Util/ZipUtil.cs](SteamKit2/SteamKit2/Util/ZipUtil.cs)
- [SteamKit2/Tests/Adler32Facts.cs](SteamKit2/Tests/Adler32Facts.cs)
- [SteamKit2/Tests/CDNClientFacts.cs](SteamKit2/Tests/CDNClientFacts.cs)
- [SteamKit2/Tests/DepotChunkFacts.cs](SteamKit2/Tests/DepotChunkFacts.cs)
- [SteamKit2/Tests/Files/.gitattributes](SteamKit2/Tests/Files/.gitattributes)
- [SteamKit2/Tests/Files/depot_232250_chunk_7b8567d9b3c09295cdbf4978c32b348d8e76c750.bin](SteamKit2/Tests/Files/depot_232250_chunk_7b8567d9b3c09295cdbf4978c32b348d8e76c750.bin)
- [SteamKit2/Tests/Files/depot_3441461_chunk_9e72678e305540630a665b93e1463bc3983eb55a.bin](SteamKit2/Tests/Files/depot_3441461_chunk_9e72678e305540630a665b93e1463bc3983eb55a.bin)
- [SteamKit2/Tests/Files/depot_440_chunk_bac8e2657470b2eb70d6ddcd6c07004be8738697.bin](SteamKit2/Tests/Files/depot_440_chunk_bac8e2657470b2eb70d6ddcd6c07004be8738697.bin)

</details>



The CDN Client in SteamKit2 provides functionality for interacting with Steam's Content Delivery Network (CDN) servers to download game content such as manifests and chunks. This document explains the `CDN.Client` class, server discovery, authentication, and the processing of downloaded content including decompression and decryption.

For information about the structure and processing of depot manifests and chunks themselves, see [Depot Manifests and Chunks](#5.2).

## Overview

The `CDN.Client` class is the primary interface for downloading game content. It leverages `HttpClient` to perform requests against Steam's "Steampipe" infrastructure.

```mermaid
flowchart TD
    subgraph "CDN Client System"
        CDNClient["CDN.Client"]
        CSDS["ContentServerDirectoryService"]
        SteamContent["SteamContent Handler"]
        
        CDNClient --> CSDS["Load CDN Servers"]
        CDNClient --> SteamContent["Get Auth Tokens"]
        CDNClient --> DownloadContent["Download Content"]
        
        DownloadContent --> DownloadManifest["DownloadManifestAsync()"]
        DownloadContent --> DownloadChunks["DownloadDepotChunkAsync()"]
    end
    
    subgraph "Authentication & Logic"
        SteamContent --> GetCDNAuthToken["GetCDNAuthToken()"]
        SteamContent --> GetManifestCode["GetManifestRequestCode()"]
        DownloadChunks --> DepotChunkProc["DepotChunk.Process()"]
    end
```
Sources: [SteamKit2/SteamKit2/Steam/CDN/Client.cs:19-43](), [SteamKit2/SteamKit2/Steam/Handlers/SteamContent/SteamContent.cs:16-17]()

## Server Discovery

Before downloading content, the client must discover available CDN servers. This is handled by the `ContentServerDirectoryService` or the `SteamContent` handler.

### ContentServerDirectoryService
This static helper class interacts with the `IContentServerDirectoryService` WebAPI to fetch a list of available `CDN.Server` objects. It supports filtering by `cellId` to find geographically close servers.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CSDS as "ContentServerDirectoryService"
    participant WebAPI as "IContentServerDirectoryService"
    
    App->>CSDS: LoadAsync(configuration, cellId)
    CSDS->>WebAPI: GetServersForSteamPipe (Protobuf)
    WebAPI-->>CSDS: CContentServerDirectory_GetServersForSteamPipe_Response
    CSDS->>CSDS: ConvertServerList()
    CSDS-->>App: IReadOnlyCollection<CDN.Server>
```
Sources: [SteamKit2/SteamKit2/Steam/WebAPI/ContentServerDirectoryService.cs:13-87](), [SteamKit2/SteamKit2/Steam/WebAPI/ContentServerDirectoryService.cs:89-124]()

### CDN.Server Class
The `CDN.Server` class represents a content node. It includes metadata such as:
*   **Protocol**: `HTTP` or `HTTPS` (defaulting to port 80 or 443).
*   **Load**: Current server load and `WeightedLoad`.
*   **Proxy Status**: `UseAsProxy` and `ProxyRequestPathTemplate` for servers acting as intermediaries.
*   **App Restrictions**: `AllowedAppIds` lists which apps the server is authorized to serve.

Sources: [SteamKit2/SteamKit2/Steam/CDN/Server.cs:14-91]()

## Authentication

Accessing Steam's CDN requires two types of credentials obtained via the `SteamContent` handler (a `ClientMsgHandler` that uses Unified Messages).

1.  **CDN Auth Token**: Requested via `GetCDNAuthToken`. It is bound to an AppID, DepotID, and a specific host name.
2.  **Manifest Request Code**: Requested via `GetManifestRequestCode`. This code is required for downloading specific manifest versions, especially for non-public branches.

Sources: [SteamKit2/SteamKit2/Steam/Handlers/SteamContent/SteamContent.cs:86-141]()

## Downloading Content

### Manifests
Manifests are downloaded using `DownloadManifestAsync`. The client requests a ZIP-compressed manifest (version 5).
*   **Data Flow**: The client performs a `GET` request, reads the response into a `MemoryStream` (using `ArrayPool<byte>` for efficiency), and decompress it using `ZipArchive`.
*   **Serialization**: The inner data is passed to `DepotManifest.Deserialize`.

Sources: [SteamKit2/SteamKit2/Steam/CDN/Client.cs:70-151]()

### Depot Chunks
Chunks are the atomic units of file data. They are downloaded via `DownloadDepotChunkAsync`.
*   **Lancache Support**: If `DetectLancacheServerAsync` identifies a local Lancache (via DNS poisoning of `lancache.steamcontent.com`), the client can route requests through the local cache instead of public CDNs.
*   **Processing**: Once downloaded, chunks must be processed through `DepotChunk.Process`.

Sources: [SteamKit2/SteamKit2/Steam/CDN/Client.cs:195-250](), [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:30-45]()

## Chunk Processing (Decryption & Decompression)

Steam chunks are encrypted with AES-256-CBC and compressed using various algorithms. The `DepotChunk.Process` method handles the transformation from raw network bytes to usable file data.

### Processing Pipeline
1.  **AES Decryption**:
    *   The first 16 bytes of the chunk are the IV, encrypted with AES-ECB using the depot key.
    *   The remaining data is decrypted using AES-CBC with the recovered IV and the depot key.
2.  **Decompression**: The decrypted buffer contains a magic header identifying the compression:
    *   `VSZa`: **zstd** compression (handled by `VZstdUtil`).
    *   `VZa`: **LZMA** compression (handled by `VZipUtil`).
    *   `PK\x03\x04`: **Zip** compression (handled by `ZipUtil`).
3.  **Verification**:
    *   The decompressed length is checked against `UncompressedLength`.
    *   An **Adler32** checksum is calculated and verified against the `Checksum` provided in the manifest.

```mermaid
graph LR
    subgraph "DepotChunk.Process()"
        Input["Encrypted Chunk"] --> IV["Decrypt IV (AES-ECB)"]
        IV --> CBC["Decrypt Body (AES-CBC)"]
        CBC --> Magic{Check Magic}
        Magic -- "VSZa" --> Zstd["VZstdUtil.Decompress"]
        Magic -- "VZa" --> LZMA["VZipUtil.Decompress"]
        Magic -- "PK.." --> PK["ZipUtil.Decompress"]
        Zstd --> Verify["Verify Adler32 Checksum"]
        LZMA --> Verify
        PK --> Verify
        Verify --> Output["Raw File Bytes"]
    end
```
Sources: [SteamKit2/SteamKit2/Steam/CDN/DepotChunk.cs:27-106](), [SteamKit2/SteamKit2/Util/VZipUtil.cs:17-83](), [SteamKit2/SteamKit2/Util/ZipUtil.cs:17-42]()

## Implementation Details

| Feature | Implementation Detail |
| :--- | :--- |
| **Timeouts** | `RequestTimeout` (10s) for headers, `ResponseBodyTimeout` (60s) for data. |
| **Memory Management** | Uses `ArrayPool<byte>.Shared` to minimize allocations during large downloads. |
| **Lancache Detection** | Checks if `lancache.steamcontent.com` resolves to a private IP (RFC1918). |
| **Checksums** | Uses `Adler32` for chunk integrity and `Crc32` for VZip/Zip containers. |

Sources: [SteamKit2/SteamKit2/Steam/CDN/Client.cs:26-30](), [SteamKit2/SteamKit2/Steam/CDN/Client.cs:104-111](), [SteamKit2/SteamKit2/Steam/CDN/ClientLancache.cs:48-85](), [SteamKit2/SteamKit2/Util/Adler32.cs:1-79]()

---

# Page: Depot Manifests and Chunks

# Depot Manifests and Chunks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Base/Generated/ContentManifest.cs](SteamKit2/SteamKit2/Base/Generated/ContentManifest.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamMsgAppTicket.cs](SteamKit2/SteamKit2/Base/Generated/SteamMsgAppTicket.cs)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)

</details>



This document details the structure and handling of depot manifests and chunks in SteamKit2's content delivery system. A depot manifest is a metadata structure that describes all files and chunks within a Steam depot, including file names, sizes, hashes, and chunk references. For information about downloading depot content using these manifests, see [CDN Client](#5.1).

## Overview

A **depot manifest** is Steam's content distribution metadata format that maps files to their constituent chunks. Each manifest contains a list of files, where each file is composed of one or more chunks identified by SHA-1 hashes. Manifests support two formats: a legacy binary format (v4) and a modern protobuf-based format. Both formats can optionally encrypt filenames using AES-256 encryption.

The `DepotManifest` class in SteamKit2 provides deserialization, filename decryption, and serialization capabilities for both manifest formats.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-24](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:351-412]()

## Data Model

### Manifest Structure

```mermaid
graph TB
    subgraph DepotManifest_Class ["DepotManifest (SteamKit2)"]
        DM["DepotManifest"]
        Files["List&lt;FileData&gt; Files"]
        Meta["Metadata Properties"]
    end
    
    subgraph FileData_Class ["FileData (SteamKit2)"]
        FD["FileData"]
        FN["string FileName"]
        FH["byte[] FileHash"]
        Chunks["List&lt;ChunkData&gt; Chunks"]
        Flags["EDepotFileFlag Flags"]
    end
    
    subgraph ChunkData_Class ["ChunkData (SteamKit2)"]
        CD["ChunkData"]
        CID["byte[] ChunkID"]
        Checksum["uint Checksum"]
        Sizes["Compressed/Uncompressed Length"]
    end
    
    DM --> Files
    DM --> Meta
    Files --> FD
    FD --> FN
    FD --> FH
    FD --> Chunks
    FD --> Flags
    Chunks --> CD
    CD --> CID
    CD --> Checksum
    CD --> Sizes
```

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:23-150]()

### DepotManifest Properties

| Property | Type | Description |
|----------|------|-------------|
| `Files` | `List<FileData>?` | List of all files in the depot |
| `FilenamesEncrypted` | `bool` | Whether filenames are encrypted |
| `DepotID` | `uint` | Depot identifier |
| `ManifestGID` | `ulong` | Manifest GUID |
| `CreationTime` | `DateTime` | When the manifest was created |
| `TotalUncompressedSize` | `ulong` | Total size of all files uncompressed |
| `TotalCompressedSize` | `ulong` | Total size of all files compressed |
| `EncryptedCRC` | `uint` | CRC-32 of encrypted manifest payload |

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:152-186]()

### FileData Structure

Each `FileData` represents a single file within the depot:

| Property | Type | Description |
|----------|------|-------------|
| `FileName` | `string` | File path (encrypted or decrypted) |
| `FileNameHash` | `byte[]` | SHA-1 hash of the filename |
| `Chunks` | `List<ChunkData>` | List of chunks comprising this file |
| `Flags` | `EDepotFileFlag` | File flags (e.g., directory, executable) |
| `TotalSize` | `ulong` | Total uncompressed size of the file |
| `FileHash` | `byte[]` | SHA-1 hash of the complete file |
| `LinkTarget` | `string?` | Symlink target if this is a symlink |

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:85-150]()

### ChunkData Structure

Each `ChunkData` represents a portion of a file:

| Property | Type | Description |
|----------|------|-------------|
| `ChunkID` | `byte[]?` | SHA-1 hash identifying this chunk |
| `Checksum` | `uint` | Adler32 checksum for verification |
| `Offset` | `ulong` | Byte offset within the file |
| `CompressedLength` | `uint` | Size of compressed chunk data |
| `UncompressedLength` | `uint` | Size after decompression |

Chunks are downloaded from Steam's CDN using their `ChunkID` as the identifier. The CDN client verifies downloaded chunks using the `Checksum` field.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:36-80]()

## Manifest Formats

### Format Detection and Parsing

```mermaid
flowchart TD
    Start["Deserialize(Stream)"]
    ReadMagic["Read uint32 magic"]
    CheckMagic{"Magic value?"}
    
    BinaryPath["Steam3Manifest.MAGIC<br/>0x16349781"]
    ProtobufPayload["PROTOBUF_PAYLOAD_MAGIC<br/>0x71F617D0"]
    ProtobufMetadata["PROTOBUF_METADATA_MAGIC<br/>0x1F4812BE"]
    ProtobufSignature["PROTOBUF_SIGNATURE_MAGIC<br/>0x1B81B817"]
    EndMarker["PROTOBUF_ENDOFMANIFEST_MAGIC<br/>0x32C415AB"]
    
    ParseBinary["ParseBinaryManifest()"]
    ParsePayload["Deserialize ContentManifestPayload"]
    ParseMetadata["Deserialize ContentManifestMetadata"]
    ParseSignature["Deserialize ContentManifestSignature"]
    
    Done["Return DepotManifest"]
    
    Start --> ReadMagic
    ReadMagic --> CheckMagic
    
    CheckMagic -->|"Binary v4"| BinaryPath
    CheckMagic -->|"Protobuf"| ProtobufPayload
    CheckMagic -->|"Metadata"| ProtobufMetadata
    CheckMagic -->|"Signature"| ProtobufSignature
    CheckMagic -->|"End"| EndMarker
    
    BinaryPath --> ParseBinary
    ParseBinary --> Done
    
    ProtobufPayload --> ParsePayload
    ProtobufMetadata --> ParseMetadata
    ProtobufSignature --> ParseSignature
    
    ParsePayload --> ReadMagic
    ParseMetadata --> ReadMagic
    ParseSignature --> ReadMagic
    
    EndMarker --> Done
```

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:28-31](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:351-412]()

### Legacy Binary Format (v4)

The legacy format is handled via the `Steam3Manifest` class, which uses a specific binary layout:

| Field | Type | Description |
|-------|------|-------------|
| `Magic` | `uint32` | Must be `0x16349781` |
| `Version` | `uint32` | Must be `4` |
| `DepotID` | `uint32` | Target Depot ID |
| `ManifestGID` | `uint64` | Manifest Global ID |
| `AreFileNamesEncrypted` | `uint32` | Boolean flag (non-zero if encrypted) |
| `FileMappingSize` | `uint32` | Count of file entries |

The binary format includes inline `FileMapping` and `Chunk` data that are deserialized sequentially from the stream.

**Sources:** [SteamKit2/SteamKit2/Types/Manifest.cs:17-167](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:414-436]()

### Modern Protobuf Format

The modern format uses four distinct magic-prefixed sections:

| Section | Magic | Protobuf Type | Content |
|---------|-------|---------------|---------|
| Payload | `0x71F617D0` | `ContentManifestPayload` | `FileMapping` and `ChunkData` list |
| Metadata | `0x1F4812BE` | `ContentManifestMetadata` | Depot ID, GID, sizes, and CRCs |
| Signature | `0x1B81B817` | `ContentManifestSignature` | Cryptographic signature |
| End Marker | `0x32C415AB` | N/A | Signals the end of the manifest |

Each section is prefixed with its magic number and a 4-byte length, allowing for sequential processing in `InternalDeserialize`.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:28-31](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:383-411](), [SteamKit2/SteamKit2/Base/Generated/ContentManifest.cs:13-158]()

## Filename Encryption

### Encryption Scheme

Encrypted filenames use AES-256-CBC with a per-depot encryption key obtained via the `SteamApps` handler. The process involves:

1. Filename is UTF-8 encoded and PKCS#7 padded.
2. A random 16-byte IV is generated.
3. The IV itself is encrypted using AES-256-ECB.
4. The filename is encrypted using AES-256-CBC with the **encrypted** IV.
5. The result is Base64 encoded: `[encrypted_iv][encrypted_filename]`.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:220-323]()

### Decryption Process

```mermaid
flowchart TD
    Start["DecryptFilenames(encryptionKey)"]
    Check{"FilenamesEncrypted?"}
    CreateAes["Create AES instance<br/>256-bit key, 128-bit block"]
    
    Loop["For each FileData"]
    DecodeB64["Base64 decode filename"]
    ExtractIV["Extract first 16 bytes"]
    DecryptIV["AES-ECB decrypt IV"]
    DecryptName["AES-CBC decrypt filename"]
    DecodeUTF8["UTF-8 decode result"]
    Replace["Replace directory separator"]
    
    CheckLink{"Has LinkTarget?"}
    DecryptLink["Decrypt link target"]
    
    NextFile["Next file"]
    Sort["Sort files alphabetically"]
    Done["Return true"]
    
    Start --> Check
    Check -->|false| Done
    Check -->|true| CreateAes
    CreateAes --> Loop
    
    Loop --> DecodeB64
    DecodeB64 --> ExtractIV
    ExtractIV --> DecryptIV
    DecryptIV --> DecryptName
    DecryptName --> DecodeUTF8
    DecodeUTF8 --> Replace
    Replace --> CheckLink
    
    CheckLink -->|yes| DecryptLink
    CheckLink -->|no| NextFile
    DecryptLink --> NextFile
    
    NextFile -->|more files| Loop
    NextFile -->|done| Sort
    Sort --> Done
```

The `DecryptFilenames` method utilizes `ArrayPool<byte>` to minimize allocations and processes all filenames in a single pass, including `LinkTarget` if present.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:220-323]()

### Filename Hashing

Both encrypted and decrypted filenames have a corresponding `FileNameHash`. During serialization, this is recalculated:

```csharp
// Normalization to backslash before hashing
FileNameHash = SHA1.HashData(
    Encoding.UTF8.GetBytes(
        FileName.Replace('/', '\\').ToLowerInvariant()
    )
);
```

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:509](), [Tests/DepotManifestFacts.cs:156]()

## Deserialization and Serialization

### Deserialization Flow

The `DepotManifest` class provides static entry points: `Deserialize(Stream)`, `Deserialize(byte[])`, and `LoadFromFile(string)`.

```mermaid
sequenceDiagram
    participant App as Application
    participant DM as DepotManifest
    participant PB as Protobuf Serializer (Internal)
    
    App->>DM: Deserialize(data)
    DM->>DM: InternalDeserialize(stream)
    
    loop While magic != END_OF_MANIFEST
        alt Magic == PAYLOAD
            DM->>PB: Deserialize ContentManifestPayload
        else Magic == METADATA
            DM->>PB: Deserialize ContentManifestMetadata
        else Magic == BINARY_V4
            DM->>DM: ParseBinaryManifest()
        end
    end
    
    DM->>DM: ParseProtobufManifestMetadata()
    DM->>DM: ParseProtobufManifestPayload()
    DM-->>App: DepotManifest instance
```

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:195-412]()

### Serialization

The `Serialize(Stream output)` method writes manifests in the modern protobuf format. It calculates CRCs for both the clear and encrypted states (if applicable) and writes the four-section structure (Payload, Metadata, Signature, EndMarker). Note that SteamKit2 writes an empty signature block.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:484-591](), [Tests/DepotManifestFacts.cs:89-110]()

## Platform Compatibility

### Directory Separators

Steam internally uses backslashes (`\`) for file paths. `DepotManifest` handles conversion to the local platform's separator during deserialization and decryption.

```csharp
// Detected alternative separator
private static char altDirChar = (Path.DirectorySeparatorChar == '\\') ? '/' : '\\';

// Replacement logic
this.FileName = filename.Replace(altDirChar, Path.DirectorySeparatorChar);
```

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:26](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:140-141]()

### Symlinks

The `FileData.LinkTarget` property stores the target of a symbolic link if the `EDepotFileFlag` indicates the file is a symlink. This target is also subject to filename encryption.

**Sources:** [SteamKit2/SteamKit2/Types/DepotManifest.cs:116](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:148](), [SteamKit2/SteamKit2/Types/DepotManifest.cs:296-309]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs](SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs)
- [SteamKit2/SteamKit2/Types/KeyValue.cs](SteamKit2/SteamKit2/Types/KeyValue.cs)
- [SteamKit2/SteamKit2/Util/StreamHelpers.cs](SteamKit2/SteamKit2/Util/StreamHelpers.cs)
- [SteamKit2/Tests/CMClientFacts.cs](SteamKit2/Tests/CMClientFacts.cs)
- [SteamKit2/Tests/ClientMsgFacts.cs](SteamKit2/Tests/ClientMsgFacts.cs)
- [SteamKit2/Tests/Helpers/HandlerTestBase.cs](SteamKit2/Tests/Helpers/HandlerTestBase.cs)
- [SteamKit2/Tests/KeyValueFacts.cs](SteamKit2/Tests/KeyValueFacts.cs)
- [SteamKit2/Tests/StreamHelpersFacts.cs](SteamKit2/Tests/StreamHelpersFacts.cs)
- [SteamKit2/Tests/WebAPIFacts.cs](SteamKit2/Tests/WebAPIFacts.cs)

</details>



SteamKit2 provides a collection of utility classes and data structures that support the core functionality of the library. These classes handle common tasks such as data serialization, hierarchical configuration management, Web API interaction, and networking operations.

## Overview of Utility Components

The following diagram illustrates how various utility classes bridge the gap between raw Steam protocol data and high-level C# entities.

```mermaid
graph TD
    subgraph "Data & Serialization"
        KeyValue["KeyValue (Types/KeyValue.cs)"]
        VDF["VDF Parser (KVTextReader)"]
        StreamHelpers["StreamHelpers (Util/StreamHelpers.cs)"]
    end

    subgraph "Web & Discovery"
        WebAPI["WebAPI (Steam/WebAPI/WebAPI.cs)"]
        SmartCM["SmartCMServerList"]
    end

    subgraph "Hardware & System"
        HardwareUtils["HardwareUtils"]
        NetHelpers["NetHelpers"]
    end

    subgraph "Core SteamKit2 Handlers"
        SteamClient["SteamClient"]
        SteamUser["SteamUser"]
    end

    KeyValue -->|Parses| VDF
    StreamHelpers -->|Reads/Writes| KeyValue
    WebAPI -->|Returns| KeyValue
    SmartCM -->|Provides| ConnectionEndpoints["CM Endpoints"]
    ConnectionEndpoints --> SteamClient
    HardwareUtils -->|Identifies| SteamUser
```

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:220-221](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:21-22](), [SteamKit2/SteamKit2/Util/StreamHelpers.cs:8-9]()

---

## KeyValue

The `KeyValue` class is a fundamental data structure in SteamKit2, used to represent the hierarchical "Valve Data Format" (VDF). It is used for everything from app metadata (PICS) to local configuration files.

*   **Hierarchical Structure**: Each `KeyValue` node contains a `Name`, a `Value`, and a collection of `Children` `[SteamKit2/SteamKit2/Types/KeyValue.cs:244-247]()`.
*   **Type-Safe Conversion**: Provides helper methods like `AsInteger()`, `AsBoolean()`, and `AsFloat()` to safely parse string values into .NET types `[SteamKit2/Tests/KeyValueFacts.cs:133-181]()`.
*   **Serialization**: Supports both the human-readable VDF text format and Valve's compact binary KeyValue format.

For details, see [KeyValue](#6.1).

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:15-215](), [SteamKit2/Tests/KeyValueFacts.cs:84-108]()

---

## WebAPI

The `WebAPI` utility provides a flexible way to interact with Steam's HTTP-based services. It uses a dynamic pattern to allow calling any Web API interface without requiring pre-generated method stubs.

*   **Dynamic Interfaces**: The `WebAPI.Interface` class overrides `DynamicObject` to allow syntax like `webInterface.GetPlayerSummaries(steamids: "...")` `[SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:63-65]()`.
*   **Configuration Integration**: Integrates with `SteamConfiguration` to manage API keys and base addresses `[SteamKit2/Tests/WebAPIFacts.cs:33-44]()`.
*   **Response Handling**: Wraps results in `WebAPIResponse<T>` and provides `KeyValue` representations of JSON/VDF responses `[SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:26-48]()`.

For details, see [WebAPI](#6.2).

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:98-114](), [SteamKit2/Tests/WebAPIFacts.cs:131-163]()

---

## Server Discovery

The server discovery system ensures that SteamKit2 can always find a Connection Manager (CM) to connect to, even if hardcoded addresses are blocked or outdated.

*   **SmartCMServerList**: Tracks server quality and latency to prioritize the best available CMs.
*   **Multi-tiered Fallback**: Attempts to resolve servers via the Web API, then local cache providers, and finally built-in defaults.
*   **IServerListProvider**: An interface allowing developers to customize how server lists are persisted (e.g., to a database or file).

For details, see [Server Discovery](#6.3).

---

## Stream and Network Helpers

These low-level utilities handle the heavy lifting of binary I/O and network address manipulation.

*   **StreamHelpers**: Extension methods for `System.IO.Stream` that handle Steam-specific patterns like null-terminated UTF-8 strings and little-endian primitive reading `[SteamKit2/SteamKit2/Util/StreamHelpers.cs:10-167]()`.
*   **NetHelpers**: Utilities for converting IP addresses between `uint`, `string`, and `IPAddress` formats, and parsing port numbers.
*   **DateUtils**: Helpers for converting between Steam's Unix timestamps and .NET `DateTime` objects.

For details, see [Stream and Network Helpers](#6.4).

Sources: [SteamKit2/SteamKit2/Util/StreamHelpers.cs:68-95](), [SteamKit2/Tests/StreamHelpersFacts.cs:17-60]()

---

## Hardware Identification

Steam uses hardware identifiers to track "authorized devices" and for Steam Guard security.

*   **HardwareUtils**: Generates a unique `MachineID` based on system components.
*   **IMachineInfoProvider**: An abstraction layer that allows SteamKit2 to gather system information across Windows, macOS, and Linux.
*   **Platform Support**: Includes logic to detect OS versions and hardware capabilities to populate the `CStore_GetDiskSpace_Request` and logon messages.

For details, see [Hardware Identification](#6.5).

---

## Utility Integration Summary

| Utility Area | Key Class | Primary Responsibility |
| :--- | :--- | :--- |
| **Data** | `KeyValue` | Hierarchical VDF parsing and type conversion. |
| **Web** | `WebAPI` | Dynamic Steam Web API request execution. |
| **Networking** | `NetHelpers` | IP address and endpoint manipulation. |
| **I/O** | `StreamHelpers` | Binary serialization of protocol primitives. |
| **System** | `HardwareUtils` | Generation of unique hardware identifiers. |

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:220]() , [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:21](), [SteamKit2/SteamKit2/Util/StreamHelpers.cs:8]()

---

# Page: KeyValue

# KeyValue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Types/KeyValue.cs](SteamKit2/SteamKit2/Types/KeyValue.cs)
- [SteamKit2/SteamKit2/Util/StreamHelpers.cs](SteamKit2/SteamKit2/Util/StreamHelpers.cs)
- [SteamKit2/Tests/KeyValueFacts.cs](SteamKit2/Tests/KeyValueFacts.cs)
- [SteamKit2/Tests/StreamHelpersFacts.cs](SteamKit2/Tests/StreamHelpersFacts.cs)

</details>



The `KeyValue` class is a hierarchical data structure used throughout SteamKit2 to represent Steam's Valve Data Format (VDF). It provides both text and binary serialization, type-safe value conversion, and case-insensitive key lookup. KeyValue is fundamental to many Steam protocols, including depot manifests, configuration files, and various message payloads.

For information about binary I/O utilities that KeyValue uses, see [Stream and Network Helpers](6.4). For information about how KeyValue is used in content delivery, see [Depot Manifests and Chunks](5.2).

## Architecture and Design

The `KeyValue` class implements a recursive tree structure where each node has a name, an optional value, and a collection of child nodes. This design allows it to represent arbitrarily nested data structures while maintaining a simple API.

### KeyValue Class Diagram
Title: KeyValue Class Structure
```mermaid
classDiagram
    class KeyValue {
        +string Name
        +string Value
        +List~KeyValue~ Children
        +KeyValue this[string key]
        +AsString() string
        +AsInteger(int defaultValue) int
        +AsFloat(float defaultValue) float
        +AsBoolean(bool defaultValue) bool
        +ReadAsText(Stream input) bool
        +TryReadAsBinary(Stream input) bool
        +SaveToFile(string path, bool asBinary)
        +LoadAsText(string path) KeyValue
        +LoadFromString(string input) KeyValue
    }
    
    class KVTextReader {
        -StringBuilder sb
        -Dictionary~char,char~ escapedMapping
        +ReadToken(out bool wasQuoted, out bool wasConditional) string
        -EatWhiteSpace()
        -EatCPPComment() bool
    }
    
    class Type {
        <<enumeration>>
        None
        String
        Int32
        Float32
        Pointer
        WideString
        Color
        UInt64
        End
        Int64
        AlternateEnd
    }
    
    KeyValue --> KeyValue : "Children"
    KeyValue ..> KVTextReader : "uses for text parsing"
    KeyValue ..> Type : "uses for binary serialization"
```

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:217-267]()

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `string?` | The key name for this node [SteamKit2/SteamKit2/Types/KeyValue.cs:258]() |
| `Value` | `string?` | The value for this node (null for parent nodes) [SteamKit2/SteamKit2/Types/KeyValue.cs:263]() |
| `Children` | `List<KeyValue>` | Collection of child nodes [SteamKit2/SteamKit2/Types/KeyValue.cs:267]() |

Nodes with children typically have a null `Value`, while leaf nodes have a `Value` and empty `Children`. The indexer provides case-insensitive access to children by name, returning `KeyValue.Invalid` when a key is not found [SteamKit2/SteamKit2/Types/KeyValue.cs:270-288]().

## Text Format (VDF)

The text format, also known as Valve Data Format (VDF), is a human-readable hierarchical format. The `KVTextReader` class handles parsing by inheriting from `StreamReader` [SteamKit2/SteamKit2/Types/KeyValue.cs:15]().

### VDF Syntax
```
"RootNode"
{
    "key1"        "value1"
    "parent"
    {
        "childKey"        "childValue"
    }
}
```

### Parsing Logic Flow
Title: KeyValue Text Parsing Logic
```mermaid
graph TB
    Input["VDF Text Stream"] --> KVTextReader["KVTextReader"]
    KVTextReader --> ReadToken["ReadToken()"]
    ReadToken --> EatWhiteSpace["EatWhiteSpace()"]
    ReadToken --> EatCPPComment["EatCPPComment()"]
    ReadToken --> TokenParsing["Token Parsing"]
    
    TokenParsing --> QuotedString["Quoted String\n(wasQuoted=true)"]
    TokenParsing --> UnquotedToken["Unquoted Token\n{ } or identifier"]
    TokenParsing --> Conditional["Conditional\n[condition]"]
    
    QuotedString --> EscapeHandling["Escape Sequence\nProcessing"]
    EscapeHandling --> Output["Token Output"]
    UnquotedToken --> Output
    Conditional --> Output
    
    Output --> RecursiveLoad["RecursiveLoadFromBuffer()"]
    RecursiveLoad --> KeyValue["KeyValue Tree"]
```

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:15-215](), [SteamKit2/SteamKit2/Types/KeyValue.cs:586-673]()

### Parsing Features

| Feature | Example | Implementation |
|---------|---------|----------------|
| Quoted strings | `"name" "value"` | Delimited by `"` characters [SteamKit2/SteamKit2/Types/KeyValue.cs:139-174]() |
| Escape sequences | `"path" "C:\\folder\\file"` | `\n`, `\r`, `\t`, `\\` supported [SteamKit2/SteamKit2/Types/KeyValue.cs:17-24]() |
| C++ style comments | `// comment` or `/comment` | Single `/` consumes entire line [SteamKit2/SteamKit2/Types/KeyValue.cs:92-113]() |
| Whitespace tolerance | Flexible spacing | `EatWhiteSpace()` method [SteamKit2/SteamKit2/Types/KeyValue.cs:79-90]() |
| Case-insensitive keys | `"Key"` equals `"key"` | `StringComparison.OrdinalIgnoreCase` [SteamKit2/SteamKit2/Types/KeyValue.cs:277]() |
| Conditionals | `[$WIN32]` | Parsed but not evaluated [SteamKit2/SteamKit2/Types/KeyValue.cs:56-62]() |

## Binary Format

The binary format is a compact representation used for network transmission. Each entry is prefixed with a type byte from the internal `Type` enumeration [SteamKit2/SteamKit2/Types/KeyValue.cs:222-235]().

### Binary Structure
Title: Binary KeyValue Deserialization
```mermaid
graph TB
    BinaryStream["Binary Stream"] --> ReadByte["Read Type Byte"]
    ReadByte --> CheckType{Type?}
    
    CheckType -->|Type.None| ReadName1["Read Name\n(null-terminated)"]
    CheckType -->|Type.String| ReadName2["Read Name\n(null-terminated)"]
    CheckType -->|Type.Int32| ReadName3["Read Name"]
    CheckType -->|Type.Int64| ReadName4["Read Name"]
    CheckType -->|Type.UInt64| ReadName5["Read Name"]
    CheckType -->|Type.Float32| ReadName6["Read Name"]
    CheckType -->|Type.End| Return["Return\n(end of children)"]
    
    ReadName1 --> RecurseChildren["Recurse for\nChildren"]
    ReadName2 --> ReadValue1["Read Value\n(null-terminated)"]
    ReadName3 --> ReadValue2["Read Int32"]
    ReadName4 --> ReadValue3["Read Int64"]
    ReadName5 --> ReadValue4["Read UInt64"]
    ReadName6 --> ReadValue5["Read Float32"]
    
    RecurseChildren --> AddChild["Add Child"]
    ReadValue1 --> AddChild
    ReadValue2 --> ConvertToString["Convert to String"]
    ReadValue3 --> ConvertToString
    ReadValue4 --> ConvertToString
    ReadValue5 --> ConvertToString
    ConvertToString --> AddChild
    
    AddChild --> ReadByte
```

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:799-876]()

### Type Enumeration

| Type | Byte Value | Description |
|------|------------|-------------|
| `None` | 0 | Parent node with children |
| `String` | 1 | String value (null-terminated UTF-8) |
| `Int32` | 2 | 32-bit signed integer |
| `Float32` | 3 | 32-bit floating point |
| `Pointer` | 4 | 32-bit pointer (treated as Int32) |
| `WideString` | 5 | Wide string (unsupported) |
| `Color` | 6 | Color value (treated as Int32) |
| `UInt64` | 7 | 64-bit unsigned integer |
| `End` | 8 | Marks end of children |
| `Int64` | 10 | 64-bit signed integer |
| `AlternateEnd` | 11 | Alternative end marker |

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:222-235]()

## Type-Safe Value Conversion

KeyValue stores all values as strings internally but provides type-safe conversion methods with default value fallbacks [SteamKit2/SteamKit2/Types/KeyValue.cs:315-481]().

### Conversion Methods

| Method | Return Type | Implementation |
|--------|-------------|----------------|
| `AsString()` | `string?` | Returns raw `Value` [SteamKit2/SteamKit2/Types/KeyValue.cs:315]() |
| `AsInteger(int def)` | `int` | `int.TryParse` [SteamKit2/SteamKit2/Types/KeyValue.cs:361]() |
| `AsLong(long def)` | `long` | `long.TryParse` [SteamKit2/SteamKit2/Types/KeyValue.cs:393]() |
| `AsFloat(float def)` | `float` | `float.TryParse` (Invariant) [SteamKit2/SteamKit2/Types/KeyValue.cs:425]() |
| `AsBoolean(bool def)`| `bool` | Non-zero integers are true [SteamKit2/SteamKit2/Types/KeyValue.cs:457]() |

### Conversion Logic
Title: Type Conversion Flow
```mermaid
graph TB
    GetValue["Get KeyValue by indexer"] --> CheckInvalid{Is Invalid?}
    CheckInvalid -->|Yes| UseDefault1["Return default value"]
    CheckInvalid -->|No| CallConversion["Call As* method"]
    
    CallConversion --> TryParse{TryParse\nsuccessful?}
    TryParse -->|Yes| ReturnParsed["Return parsed value"]
    TryParse -->|No| UseDefault2["Return default value"]
```

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:315-481](), [SteamKit2/Tests/KeyValueFacts.cs:133-151]()

## Indexer and Key Access

The KeyValue indexer provides case-insensitive child access and automatically prevents duplicate keys [SteamKit2/SteamKit2/Types/KeyValue.cs:270-309]().

### Indexer Logic
Title: Indexer Child Lookup and Assignment
```mermaid
graph TB
    GetIndexer["kv[key]"] --> SearchChildren["Iterate Children"]
    SearchChildren --> CompareKey{String.Equals\nIgnoreCase?}
    CompareKey -->|Yes| ReturnChild["Return child"]
    CompareKey -->|No| NextChild["Next child"]
    NextChild --> CompareKey
    SearchChildren --> NoMatch["No match found"]
    NoMatch --> ReturnInvalid["Return KeyValue.Invalid"]
    
    SetIndexer["kv[key] = value"] --> SearchExisting["Search for existing key"]
    SearchExisting --> FoundExisting{Found?}
    FoundExisting -->|Yes| RemoveOld["Remove old child"]
    FoundExisting -->|No| SkipRemove["Skip removal"]
    RemoveOld --> SetName["value.Name = key"]
    SkipRemove --> SetName
    SetName --> AddChild["Children.Add(value)"]
```

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:270-309](), [SteamKit2/Tests/KeyValueFacts.cs:22-79]()

## Serialization and Persistence

KeyValue supports bidirectional conversion between in-memory representation and both text and binary formats [SteamKit2/SteamKit2/Types/KeyValue.cs:502-703]().

### Integration with StreamHelpers

Binary serialization heavily utilizes `StreamHelpers` for primitive I/O [SteamKit2/SteamKit2/Util/StreamHelpers.cs:10-161]().

| Operation | Helper Method | File:Line |
|-----------|---------------|-----------|
| Read String | `ReadNullTermString` | [SteamKit2/SteamKit2/Util/StreamHelpers.cs:68]() |
| Write String| `WriteNullTermString`| [SteamKit2/SteamKit2/Util/StreamHelpers.cs:134]() |
| Read Int32  | `ReadInt32`          | [SteamKit2/SteamKit2/Util/StreamHelpers.cs:26]() |
| Read Float  | `ReadFloat`          | [SteamKit2/SteamKit2/Util/StreamHelpers.cs:58]() |

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:711-732](), [SteamKit2/SteamKit2/Util/StreamHelpers.cs:10-161]()

## Error Handling

### Text Parsing Errors
The `KVTextReader` throws exceptions for syntax violations:
- Missing `{` delimiters [SteamKit2/SteamKit2/Types/KeyValue.cs:71]()
- Token buffer overflows [SteamKit2/SteamKit2/Types/KeyValue.cs:207]()

### Binary Parsing Errors
The `TryReadAsBinary` method returns `false` on failure without throwing, specifically for unsupported types like `WideString` [SteamKit2/SteamKit2/Types/KeyValue.cs:835]().

**Sources:** [SteamKit2/SteamKit2/Types/KeyValue.cs:71](), [SteamKit2/SteamKit2/Types/KeyValue.cs:207](), [SteamKit2/SteamKit2/Types/KeyValue.cs:835]()

---

# Page: WebAPI

# WebAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/Discovery/MemoryServerListProvider.cs](SteamKit2/SteamKit2/Steam/Discovery/MemoryServerListProvider.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/ISteamConfigurationBuilder.cs](SteamKit2/SteamKit2/Steam/SteamClient/Configuration/ISteamConfigurationBuilder.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfiguration.cs](SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfiguration.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationBuilder.cs](SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationBuilder.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationState.cs](SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationState.cs)
- [SteamKit2/SteamKit2/Steam/WebAPI/SteamConfigurationWebAPIExtensions.cs](SteamKit2/SteamKit2/Steam/WebAPI/SteamConfigurationWebAPIExtensions.cs)
- [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs](SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs)
- [SteamKit2/Tests/CMClientFacts.cs](SteamKit2/Tests/CMClientFacts.cs)
- [SteamKit2/Tests/ClientMsgFacts.cs](SteamKit2/Tests/ClientMsgFacts.cs)
- [SteamKit2/Tests/Helpers/HandlerTestBase.cs](SteamKit2/Tests/Helpers/HandlerTestBase.cs)
- [SteamKit2/Tests/HttpClientPurposeConfiguredFacts.cs](SteamKit2/Tests/HttpClientPurposeConfiguredFacts.cs)
- [SteamKit2/Tests/SteamConfigurationFacts.cs](SteamKit2/Tests/SteamConfigurationFacts.cs)
- [SteamKit2/Tests/WebAPIFacts.cs](SteamKit2/Tests/WebAPIFacts.cs)

</details>



The `WebAPI` class provides access to Steam's REST Web API endpoints. It implements a dynamic interface pattern that allows calling API methods using C# dynamic invocation syntax, supporting both standard KeyValue (VDF) and Protocol Buffer responses.

## Class Structure

**WebAPI Class Hierarchy**
```mermaid
graph TB
    WebAPI["WebAPI<br/>(sealed partial)"]
    Interface["WebAPI.Interface<br/>(DynamicObject, IDisposable)"]
    AsyncInterface["WebAPI.AsyncInterface<br/>(DynamicObject, IDisposable)"]
    WebAPIResponse["WebAPI.WebAPIResponse&lt;TResponse&gt;"]
    
    WebAPI -->|"GetInterface()"| Interface
    WebAPI -->|"GetAsyncInterface()"| AsyncInterface
    AsyncInterface -->|"CallProtobufAsync()"| WebAPIResponse
    
    Interface -->|"wraps asyncInterface"| AsyncInterface
    AsyncInterface -->|"contains HttpClient"| HttpClient["HttpClient"]
    
    style WebAPI stroke-dasharray: 5 5
```

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:21-22](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:63-65](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:196-198]()

The `WebAPI` utility provides two primary interface types for interaction:

| Interface Type | Base Class | Usage Pattern | Return Type |
|---------------|------------|---------------|-------------|
| `WebAPI.Interface` | `DynamicObject` | Synchronous blocking calls | `KeyValue` |
| `WebAPI.AsyncInterface` | `DynamicObject` | Task-based async calls | `Task<KeyValue>` or `Task<T>` |

Both classes inherit from `DynamicObject` to enable dynamic method invocation via `TryInvokeMember()`. The synchronous `Interface` is a wrapper around `AsyncInterface` that waits on the task result.

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:63-83](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:114-134](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:196-200]()

## Creating Interfaces

Interfaces can be created via static factory methods or through the `SteamConfiguration` extension methods.

### Static Factory Methods
```csharp
// Using default base address (https://api.steampowered.com/)
WebAPI.Interface iface = WebAPI.GetInterface("ISteamApps", "api_key");

// Using custom base address (e.g. for Partner API)
Uri partnerBase = new Uri("https://partner.steam-api.com/");
WebAPI.AsyncInterface asyncIface = WebAPI.GetAsyncInterface(partnerBase, "ISteamApps", "api_key");
```

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:55-57](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:576-625]()

### Integration with SteamConfiguration
`SteamConfiguration` provides a robust way to manage WebAPI settings, including a custom `HttpClientFactory` for proxy support or custom headers.

```csharp
var config = SteamConfiguration.Create(b => b
    .WithWebAPIBaseAddress(new Uri("https://api.steampowered.com/"))
    .WithWebAPIKey("YOUR_API_KEY")
    .WithHttpClientFactory(purpose => new HttpClient()));

// Extensions simplify interface creation
WebAPI.AsyncInterface iface = config.GetAsyncWebAPIInterface("ISteamUser");
```

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/SteamConfigurationWebAPIExtensions.cs:17-35](), [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationBuilder.cs:107-117]()

## Method Invocation

### Dynamic Invocation via TryInvokeMember
Both `Interface` and `AsyncInterface` use a regex-based parser in `TryInvokeMember` to determine the function name and version from the dynamic call.

**Dynamic Call Translation**
```mermaid
graph LR
    Call["iface.GetAppList2(args)"] -- "Regex Parse" --> Name["Name: GetAppList"]
    Call -- "Regex Parse" --> Ver["Version: 2"]
    Ver -- "Default" --> Def["Version: 1 (if missing)"]
```

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:203-204](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:486-566]()

### Explicit Method Calls
If dynamic objects are not preferred, methods can be called explicitly:

| Method | Description |
|--------|-------------|
| `CallAsync` | Standard call returning a `KeyValue` (VDF) object. |
| `CallProtobufAsync<T>` | Calls the API with `format=protobuf_raw` and deserializes the response into type `T`. |
| `CallProtobufAsync<TRes, TReq>` | Specialized for Unified-style WebAPI calls using a request object and returning a `WebAPIResponse` containing an `EResult`. |

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:238-308](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:336-355]()

## Request Flow

The following diagram illustrates how a dynamic call is transformed into an HTTP request and parsed back into a result.

**Data Flow: Dynamic Call to HTTP**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Dyn as "WebAPI.AsyncInterface"
    participant Http as "HttpClient"
    participant Steam as "Steam WebAPI"

    App->>Dyn: dynamic.GetAppList2(args)
    Dyn->>Dyn: TryInvokeMember()
    Dyn->>Dyn: CallAsyncInternal()
    Note over Dyn: Build URL: /ISteamApps/GetAppList/v2/
    Note over Dyn: Append API Key & format=vdf
    Dyn->>Http: SendAsync(HttpRequestMessage)
    Http->>Steam: HTTP GET/POST
    Steam-->>Http: HTTP Response (VDF)
    Http-->>Dyn: HttpResponseMessage
    Dyn->>Dyn: KeyValue.ReadAsText(Stream)
    Dyn-->>App: Task<KeyValue>
```

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:357-443](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:486-566]()

## Parameter Handling

### Collection Flattening
When passing `IEnumerable` arguments (excluding `string` or `byte[]`), the WebAPI utility flattens them into indexed parameters required by Steam (e.g., `appids[0]=123&appids[1]=456`).

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:524-534]()

### Argument Validation
The utility performs several checks before sending:
- Validates that `format` is not manually overridden in `args` unless it matches the expected internal format.
- Automatically appends the `key` parameter if it was provided during interface construction.
- Encodes `byte[]` parameters using `HttpUtility.UrlEncode`.

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:363-398](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:412-414]()

## Error Handling

The WebAPI utility uses specific exceptions to signal failures:

- **WebAPIRequestException**: Thrown when the Steam server returns a non-success HTTP status code. It contains the full `HttpResponseMessage` for debugging. [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:437-440]()
- **TimeoutException**: Thrown by the synchronous `Interface.Call` if the task does not complete within the `Timeout` period. [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:122-123]()
- **InvalidDataException**: Thrown if the response body cannot be parsed as VDF or Protobuf. [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:349-350]()

## Configuration and Timeouts

The default timeout for WebAPI requests is 100 seconds. This can be configured globally via `SteamConfiguration` or per-interface.

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:57](), [SteamKit2/SteamKit2/Steam/WebAPI/WebAPI.cs:74-78](), [SteamKit2/SteamKit2/Steam/WebAPI/SteamConfigurationWebAPIExtensions.cs:42]()

**SteamConfiguration WebAPI Defaults**
| Property | Default Value |
|----------|---------------|
| `WebAPIBaseAddress` | `https://api.steampowered.com/` |
| `WebAPIKey` | `null` (requires manual setting) |
| `HttpClientFactory` | Returns a standard `HttpClient` with a SteamKit User-Agent. |

Sources: [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationBuilder.cs:44](), [SteamKit2/SteamKit2/Steam/SteamClient/Configuration/SteamConfigurationBuilder.cs:119-126](), [SteamKit2/Tests/SteamConfigurationFacts.cs:94-102]()

---

# Page: Server Discovery

# Server Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Steam/Discovery/BasicServerListProto.cs](SteamKit2/SteamKit2/Steam/Discovery/BasicServerListProto.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/FileStorageServerListProvider.cs](SteamKit2/SteamKit2/Steam/Discovery/FileStorageServerListProvider.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/IServerListProvider.cs](SteamKit2/SteamKit2/Steam/Discovery/IServerListProvider.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/IsolatedStorageServerListProvider.cs](SteamKit2/SteamKit2/Steam/Discovery/IsolatedStorageServerListProvider.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/NullServerListProvider.cs](SteamKit2/SteamKit2/Steam/Discovery/NullServerListProvider.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs](SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs)
- [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs](SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs)
- [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs](SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs)
- [SteamKit2/Tests/FileStorageServerListProviderFacts.cs](SteamKit2/Tests/FileStorageServerListProviderFacts.cs)
- [SteamKit2/Tests/IsolatedStorageServerListProviderFacts.cs](SteamKit2/Tests/IsolatedStorageServerListProviderFacts.cs)
- [SteamKit2/Tests/ServerRecordFacts.cs](SteamKit2/Tests/ServerRecordFacts.cs)
- [SteamKit2/Tests/SmartCMServerListFacts.cs](SteamKit2/Tests/SmartCMServerListFacts.cs)

</details>



## Purpose and Overview

This document explains how SteamKit2 discovers and manages the Steam Connection Manager (CM) servers required to establish connections with the Steam network. Server discovery is a critical component that allows SteamKit2 to maintain connectivity even as server availability changes.

The server discovery system is responsible for:
1. Obtaining a list of available Steam CM servers
2. Tracking server reliability
3. Selecting optimal servers for connection
4. Persisting server lists between application sessions

For information about how connections are established once servers are discovered, see [Connection Management](#2.2).

## System Architecture

**Component Relationship Diagram**

```mermaid
flowchart TD
    subgraph Discovery["Server Discovery (SteamKit2.Discovery)"]
        SCMSL["SmartCMServerList"]
        SLPR["IServerListProvider"]
        ServerRec["ServerRecord"]
        ServerInfo["ServerInfo<br/>(internal class)"]

        SCMSL -- "configuration.ServerListProvider" --> SLPR
        SCMSL -- "listTask = ResolveServerList()" --> ResolveLogic["Multi-tier Resolution"]
        SCMSL -- "servers: Collection&lt;ServerInfo&gt;" --> ServerInfo
        ServerInfo -- "Record: ServerRecord" --> ServerRec
        
        ResolveLogic -- "SteamDirectory.LoadAsync()" --> SteamDir["SteamDirectory"]
        ResolveLogic -- "provider.FetchServerListAsync()" --> SLPR
        ResolveLogic -- "DefaultServerWebsocket<br/>DefaultServerNetfilter" --> Defaults["Fallback Defaults"]

        SLPR -.- FileStorage["FileStorageServerListProvider"] 
        SLPR -.- IsolatedStorage["IsolatedStorageServerListProvider"]
        SLPR -.- NullStorage["NullServerListProvider"]
    end

    subgraph Connection["Connection Management"]
        CMClient["CMClient"]
        CMClient -- "GetNextServerCandidate()" --> SCMSL
        CMClient -- "TryMark(endpoint, quality)" --> SCMSL
    end
```

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:31-440](), [SteamKit2/SteamKit2/Steam/Discovery/IServerListProvider.cs:1-32](), [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs:1-99](), [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:1-189]()

## Key Components

### ServerRecord

The `ServerRecord` class represents information about a single CM server, encapsulating the endpoint (address and port) and supported protocol types (TCP, UDP, WebSocket).

```mermaid
classDiagram
    class ServerRecord {
        +EndPoint EndPoint
        +ProtocolTypes ProtocolTypes
        +string GetHost()
        +int GetPort()
        +static ServerRecord CreateSocketServer(IPEndPoint endpoint)
        +static ServerRecord CreateDnsSocketServer(string address)
        +static ServerRecord CreateWebSocketServer(string address)
    }
```

`ServerRecord` instances are created through factory methods that handle different server types:
- `CreateSocketServer`: Creates a record for TCP/UDP servers using an `IPEndPoint` [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:68-69]().
- `CreateDnsSocketServer`: Creates a record for TCP/UDP servers using a hostname and port [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:94-95]().
- `CreateWebSocketServer`: Creates a record for WebSocket servers [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:102-103]().
- `TryCreateSocketServer`: Attempts to parse a string address into a socket-based record [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:77-87]().

Sources: [SteamKit2/SteamKit2/Steam/Discovery/ServerRecord.cs:10-137]()

### IServerListProvider

The `IServerListProvider` interface defines the contract for classes that persist and retrieve the server list [SteamKit2/SteamKit2/Steam/Discovery/IServerListProvider.cs:10-32]().

```mermaid
classDiagram
    class IServerListProvider {
        <<interface>>
        +DateTime LastServerListRefresh
        +Task<IEnumerable<ServerRecord>> FetchServerListAsync()
        +Task UpdateServerListAsync(IEnumerable<ServerRecord> endpoints)
    }
    
    IServerListProvider <|-- FileStorageServerListProvider
    IServerListProvider <|-- IsolatedStorageServerListProvider
    IServerListProvider <|-- NullServerListProvider
    
    class FileStorageServerListProvider {
        +FileStorageServerListProvider(string filename)
    }
    
    class IsolatedStorageServerListProvider {
        +IsolatedStorageServerListProvider()
    }
    
    class NullServerListProvider {
        +NullServerListProvider()
    }
```

- `FileStorageServerListProvider`: Stores the server list in a specified file on disk using Protocol Buffers [SteamKit2/SteamKit2/Steam/Discovery/FileStorageServerListProvider.cs:13-85]().
- `IsolatedStorageServerListProvider`: Uses .NET's `IsolatedStorageFile` to persist the server list securely within the user store [SteamKit2/SteamKit2/Steam/Discovery/IsolatedStorageServerListProvider.cs:14-88]().
- `NullServerListProvider`: A no-op implementation that returns an empty list, useful for custom implementations or testing [SteamKit2/SteamKit2/Steam/Discovery/NullServerListProvider.cs:11-32]().

Persistence is handled via the `BasicServerListProto` class, which serializes the host address, port, and protocol flags [SteamKit2/SteamKit2/Steam/Discovery/BasicServerListProto.cs:6-23]().

Sources: [SteamKit2/SteamKit2/Steam/Discovery/IServerListProvider.cs:10-32](), [SteamKit2/SteamKit2/Steam/Discovery/FileStorageServerListProvider.cs:13-85](), [SteamKit2/SteamKit2/Steam/Discovery/IsolatedStorageServerListProvider.cs:14-88](), [SteamKit2/SteamKit2/Steam/Discovery/NullServerListProvider.cs:11-32]()

### SteamDirectory

The `SteamDirectory` static class provides methods to load a list of servers from Steam's Directory Web API [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs:14-98]().

It calls the `ISteamDirectory/GetCMListForConnect` API method, passing the `CellID` from the `SteamConfiguration` [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs:47-60](). It parses the response to distinguish between `websockets` and `netfilter` (TCP/UDP) server types [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs:82-88]().

Sources: [SteamKit2/SteamKit2/Steam/WebAPI/SteamDirectory.cs:43-97]()

### SmartCMServerList

The `SmartCMServerList` class manages the list of CM servers, tracks their reliability, and provides server selection for connections [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:31-440]().

**Key Responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| Server list storage | `Collection<ServerInfo> servers` with per-protocol entries [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:78]() |
| Quality tracking | `ServerInfo.LastBadConnectionTimeUtc` timestamp [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:44]() |
| Lazy resolution | `Task? listTask` ensures single concurrent fetch [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:75]() |
| Thread safety | `object listLock` protects server list modifications [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:77]() |
| Periodic refresh | `serversLastRefresh` compared against `ServerListBeforeRefreshTimeSpan` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:88]() |
| Server selection | LINQ ordering by bad timestamp, then index [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:358-361]() |

**ServerInfo Internal Class:**
Each `ServerRecord` is expanded into `ServerInfo` entries—one per protocol type the server supports [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:260-267](). This allows independent quality tracking for TCP, UDP, and WebSocket connections on the same endpoint.

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:31-79](), [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:260-267]()

## Server Discovery Process

**Multi-Tier Resolution Flow**

```mermaid
flowchart TD
    Start["GetNextServerCandidate()"]
    Start --> CheckTask["StartFetchingServers()"]
    
    CheckTask --> HasServers{"servers.Count > 0"}
    HasServers -->|Yes| CheckFresh{"UtcNow - serversLastRefresh<br/>>= ServerListBeforeRefreshTimeSpan?"}
    CheckFresh -->|Yes| ForceRefresh["listTask = ResolveServerList(forceRefresh: true)"]
    CheckFresh -->|No| Return["Return Task.CompletedTask"]
    
    HasServers -->|No| CheckTask2{"listTask == null<br/>|| listTask.IsFaulted<br/>|| listTask.IsCanceled?"}
    CheckTask2 -->|Yes| NormalResolve["listTask = ResolveServerList()"]
    CheckTask2 -->|No| Wait["Wait for existing task"]
    
    ForceRefresh --> ResolveLogic
    NormalResolve --> ResolveLogic
    
    ResolveLogic["ResolveServerList(forceRefresh)"]
    ResolveLogic --> CheckForce{"forceRefresh<br/>&& AllowDirectoryFetch?"}
    
    CheckForce -->|Yes| QueryAPI["await SteamDirectory.LoadAsync()"]
    QueryAPI --> APISuccess{"directoryList.Count > 0?"}
    APISuccess -->|Yes| ReplaceAPI["ReplaceList(directoryList,<br/>writeProvider: true)"]
    APISuccess -->|No| FallProvider1
    
    CheckForce -->|No| FallProvider1["await provider.FetchServerListAsync()"]
    FallProvider1 --> ProviderSuccess{"endpointList.Count > 0?"}
    ProviderSuccess -->|Yes| ReplaceProvider["ReplaceList(endpointList,<br/>writeProvider: false)"]
    ProviderSuccess -->|No| CheckAllowAPI{"AllowDirectoryFetch?"}
    
    CheckAllowAPI -->|No| EmptyList["ReplaceList([])"]
    CheckAllowAPI -->|Yes| TryAPI["await SteamDirectory.LoadAsync()"]
    TryAPI --> APISuccess2{"endpointList.Count > 0?"}
    APISuccess2 -->|Yes| ReplaceAPI2["ReplaceList(endpointList,<br/>writeProvider: true)"]
    APISuccess2 -->|No| Defaults["ReplaceList([<br/>DefaultServerWebsocket,<br/>DefaultServerNetfilter])"]
    
    ReplaceAPI --> Done
    ReplaceProvider --> Done
    ReplaceAPI2 --> Done
    EmptyList --> Done
    Defaults --> Done
    Return --> Done
    Wait --> Done
    
    Done["GetNextServerCandidateInternal()"]
    Done --> Filter["Filter by protocol:<br/>HasFlagsFast(supportedProtocolTypes)"]
    Filter --> Sort["OrderBy LastBadConnectionTimeUtc<br/>ThenBy index"]
    Sort --> SelectFirst["FirstOrDefault()"]
    SelectFirst --> ReturnServer["return new ServerRecord(...)"]
```

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:81-103](), [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:122-200](), [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:345-369]()

### Multi-Tier Fallback System

The resolution logic in `ResolveServerList()` implements a prioritized fallback strategy [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:122-200]():

1.  **Tier 1: Fresh API Fetch**: If `forceRefresh` is requested and `AllowDirectoryFetch` is true, the system queries `SteamDirectory` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:135-141]().
2.  **Tier 2: Cached Provider**: If Tier 1 is skipped or fails, it calls `FetchServerListAsync()` on the configured `IServerListProvider` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:157]().
3.  **Tier 3: API Fallback**: If the provider is empty and `AllowDirectoryFetch` is enabled, it attempts a late query to `SteamDirectory` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:177-180]().
4.  **Tier 4: Hardcoded Defaults**: If all else fails, it uses `DefaultServerWebsocket` and `DefaultServerNetfilter` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:193-197]().

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:122-200](), [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:63-71]()

### Server Quality Tracking

Quality is tracked using the `ServerQuality` enum (`Good` or `Bad`) [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:15-26]().

**Marking Behavior (`TryMark`):**
- **Good**: Sets `LastBadConnectionTimeUtc` to `null` for the specific endpoint and protocol [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:330-334]().
- **Bad**: Sets `LastBadConnectionTimeUtc` to `UtcNow`. Crucially, when a server is marked `Bad`, **all** entries for that host are marked bad to avoid trying different protocols on a failed host [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:308-322]().

**Bad Connection Memory:**
The `ResetOldScores()` method clears failure timestamps older than `BadConnectionMemoryTimeSpan` (default 5 minutes), allowing servers to be retried after a cooling-off period [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:215-229]().

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:286-339](), [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:205-210]()

### Server Selection Algorithm

The selection algorithm in `GetNextServerCandidateInternal()` filters and sorts servers to find the best candidate [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:345-369]():

1.  **Filter**: Only includes servers supporting the requested `ProtocolTypes` [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:357]().
2.  **Sort by Quality**: Prioritizes servers with `null` failure timestamps (using `GetValueOrDefault()` which results in `DateTime.MinValue`) [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:360]().
3.  **Sort by Index**: Uses the original list order as a tie-breaker [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:361]().

This ensures that "Good" servers are always tried before "Bad" ones, and among bad servers, the one that failed longest ago is tried first.

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:345-369]()

## Configuration

The discovery system is configured via `SteamConfiguration`:

- `ServerListProvider`: Implementation of `IServerListProvider`. Default is `IsolatedStorageServerListProvider`.
- `AllowDirectoryFetch`: Boolean to enable/disable Web API discovery.
- `CellID`: Regional identifier used to get geographically closer servers.

**Configurable TimeSpans:**
- `ServerListBeforeRefreshTimeSpan`: How long the list is considered fresh (default 7 days) [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:426]().
- `BadConnectionMemoryTimeSpan`: How long a server remains marked "Bad" (default 5 minutes) [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:431]().

Sources: [SteamKit2/SteamKit2/Steam/Discovery/SmartCMServerList.cs:426-434]()

---

# Page: Stream and Network Helpers

# Stream and Network Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/Types/KeyValue.cs](SteamKit2/SteamKit2/Types/KeyValue.cs)
- [SteamKit2/SteamKit2/Util/DateUtils.cs](SteamKit2/SteamKit2/Util/DateUtils.cs)
- [SteamKit2/SteamKit2/Util/DebugLog.cs](SteamKit2/SteamKit2/Util/DebugLog.cs)
- [SteamKit2/SteamKit2/Util/MsgUtil.cs](SteamKit2/SteamKit2/Util/MsgUtil.cs)
- [SteamKit2/SteamKit2/Util/NetHelpers.cs](SteamKit2/SteamKit2/Util/NetHelpers.cs)
- [SteamKit2/SteamKit2/Util/ScheduledFunction.cs](SteamKit2/SteamKit2/Util/ScheduledFunction.cs)
- [SteamKit2/SteamKit2/Util/StreamHelpers.cs](SteamKit2/SteamKit2/Util/StreamHelpers.cs)
- [SteamKit2/SteamKit2/license.txt](SteamKit2/SteamKit2/license.txt)
- [SteamKit2/Tests/DateUtilsFacts.cs](SteamKit2/Tests/DateUtilsFacts.cs)
- [SteamKit2/Tests/DebugLogFacts.cs](SteamKit2/Tests/DebugLogFacts.cs)
- [SteamKit2/Tests/KeyValueFacts.cs](SteamKit2/Tests/KeyValueFacts.cs)
- [SteamKit2/Tests/MachineInfoFacts.cs](SteamKit2/Tests/MachineInfoFacts.cs)
- [SteamKit2/Tests/NetHelpersFacts.cs](SteamKit2/Tests/NetHelpersFacts.cs)
- [SteamKit2/Tests/Properties/AssemblyInfo.cs](SteamKit2/Tests/Properties/AssemblyInfo.cs)
- [SteamKit2/Tests/StreamHelpersFacts.cs](SteamKit2/Tests/StreamHelpersFacts.cs)

</details>



This page documents the utility classes in the `SteamKit2/Util/` directory that provide low-level helper functions for binary I/O, network operations, timestamp handling, and protocol message manipulation. These utilities are used extensively throughout the SteamKit2 library to support serialization, deserialization, and network communication.

For higher-level data structures like `KeyValue`, see [KeyValue](#6.1). For server discovery mechanisms, see [Server Discovery](#6.3). For hardware identification utilities, see [Hardware Identification](#6.5).

## Overview

The utility helpers provide foundational operations organized into several key classes:

| Class | Purpose | Primary Use Cases |
|-------|---------|-------------------|
| `StreamHelpers` | Binary I/O extension methods for `Stream` | Reading/writing primitive types, null-terminated strings |
| `NetHelpers` | IP address conversions and network utilities | Converting between `IPAddress`, `uint`, and `CMsgIPAddress` |
| `DateUtils` | Unix timestamp conversions | Converting between `DateTime` and Unix epoch timestamps |
| `MsgUtil` | EMsg manipulation utilities | Extracting message types, handling protobuf flags |
| `DebugLog` | Centralized logging system | Capturing library debug spew and assertions |
| `ScheduledFunction` | Timer-based task execution | Periodic maintenance tasks and heartbeats |

Sources: [SteamKit2/SteamKit2/Util/StreamHelpers.cs:8-167](), [SteamKit2/SteamKit2/Util/NetHelpers.cs:17-146](), [SteamKit2/SteamKit2/Util/DebugLog.cs:48-185](), [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:13-61]()

## StreamHelpers

The `StreamHelpers` class provides extension methods on `Stream` for reading and writing binary data. All methods use little-endian byte order and leverage `Span<byte>` with stack allocation for performance.

### Binary Reading Operations

```mermaid
graph LR
    Stream["Stream"]
    
    ReadInt16["ReadInt16()"]
    ReadUInt16["ReadUInt16()"]
    ReadInt32["ReadInt32()"]
    ReadInt64["ReadInt64()"]
    ReadUInt32["ReadUInt32()"]
    ReadUInt64["ReadUInt64()"]
    ReadFloat["ReadFloat()"]
    
    Stream --> ReadInt16
    Stream --> ReadUInt16
    Stream --> ReadInt32
    Stream --> ReadInt64
    Stream --> ReadUInt32
    Stream --> ReadUInt64
    Stream --> ReadFloat
    
    ReadInt16 --> |"stackalloc byte[2]"| BitConverter
    ReadInt32 --> |"stackalloc byte[4]"| BitConverter
    ReadInt64 --> |"stackalloc byte[8]"| BitConverter
    ReadFloat --> |"stackalloc byte[4]"| BitConverter
    
    BitConverter["BitConverter.ToXXX()"]
```

**StreamHelpers Binary Read Methods**

The read methods follow a consistent pattern:
1. Allocate a stack-based buffer using `stackalloc` [SteamKit2/SteamKit2/Util/StreamHelpers.cs:12-60]().
2. Read exactly the required bytes using `stream.ReadExactly(data)` [SteamKit2/SteamKit2/Util/StreamHelpers.cs:14-62]().
3. Convert using `BitConverter` to the appropriate type [SteamKit2/SteamKit2/Util/StreamHelpers.cs:15-63]().

Sources: [SteamKit2/SteamKit2/Util/StreamHelpers.cs:10-64]()

### String Serialization

The string read/write methods handle null-terminated strings with encoding support. For UTF-8 strings, a specialized implementation uses `ArrayPool<byte>` for efficient memory management [SteamKit2/SteamKit2/Util/StreamHelpers.cs:97-132]().

```mermaid
graph TD
    Start["ReadNullTermUtf8String()"]
    Rent["ArrayPool.Shared.Rent(32)"]
    Read["stream.ReadByte()"]
    Check{{"b <= 0?"}}
    Expand{{"position >= buffer.Length?"}}
    Resize["ArrayPool.Shared.Rent(Length * 2)<br/>Copy & Return old"]
    Store["buffer[position++] = (byte)b"]
    Decode["Encoding.UTF8.GetString()"]
    Return["ArrayPool.Shared.Return()"]
    
    Start --> Rent
    Rent --> Read
    Read --> Check
    Check -->|No| Expand
    Expand -->|Yes| Resize
    Resize --> Store
    Expand -->|No| Store
    Store --> Read
    Check -->|Yes| Decode
    Decode --> Return
```

**UTF-8 String Reading with Array Pooling**

When writing strings, `WriteNullTermString` calculates the total byte count and chooses between `stackalloc` (for sizes <= 256) or `ArrayPool` for larger buffers [SteamKit2/SteamKit2/Util/StreamHelpers.cs:140-147]().

Sources: [SteamKit2/SteamKit2/Util/StreamHelpers.cs:68-161](), [Tests/StreamHelpersFacts.cs:17-60]()

## NetHelpers

The `NetHelpers` class provides conversion utilities between different IP address representations used in Steam's network protocol.

### IP Address Conversion Functions

```mermaid
graph TD
    subgraph "IP Representations"
        IPAddress["System.Net.IPAddress"]
        UInt32["uint (IPv4)"]
        CMsgIPAddress["CMsgIPAddress (protobuf)"]
    end
    
    subgraph "Conversion Methods"
        GetIPAddress["GetIPAddress(uint)<br/>→ IPAddress"]
        GetIPAddressAsUInt["GetIPAddressAsUInt(IPAddress)<br/>→ uint"]
        GetMsgIPAddress["GetMsgIPAddress(IPAddress)<br/>→ CMsgIPAddress"]
        GetIPAddressFromMsg["CMsgIPAddress.GetIPAddress()<br/>→ IPAddress"]
    end
    
    UInt32 --> GetIPAddress
    GetIPAddress --> IPAddress
    IPAddress --> GetIPAddressAsUInt
    GetIPAddressAsUInt --> UInt32
    
    IPAddress --> GetMsgIPAddress
    GetMsgIPAddress --> CMsgIPAddress
    CMsgIPAddress --> GetIPAddressFromMsg
    GetIPAddressFromMsg --> IPAddress
```

**IP Address Conversion Flow**

### IPv4 Address Conversion

The conversion between `uint` and `IPAddress` handles byte order transformation to ensure consistency with Steam's network format [SteamKit2/SteamKit2/Util/NetHelpers.cs:29-47]().

| Function | Input | Output | Operation |
|----------|-------|--------|-----------|
| `GetIPAddress(uint)` | `2130706433u` | `127.0.0.1` | Manual byte shifting [SteamKit2/SteamKit2/Util/NetHelpers.cs:31-36]() |
| `GetIPAddressAsUInt(IPAddress)` | `127.0.0.1` | `2130706433u` | `IPAddress.NetworkToHostOrder` [SteamKit2/SteamKit2/Util/NetHelpers.cs:46]() |

Sources: [SteamKit2/SteamKit2/Util/NetHelpers.cs:29-47](), [Tests/NetHelpersFacts.cs:30-47]()

### IP Address Obfuscation

Steam obfuscates private IP addresses using XOR operations with specific masks [SteamKit2/SteamKit2/Util/NetHelpers.cs:77-109]().

*   **IPv4:** XORed with `MsgClientLogon.ObfuscationMask` (0xBAADF00D) [SteamKit2/SteamKit2/Util/NetHelpers.cs:105]().
*   **IPv6:** Each segment is XORed with a 4-byte pattern: `0x0D, 0xF0, 0xAD, 0xBA` [SteamKit2/SteamKit2/Util/NetHelpers.cs:83-101]().

Sources: [SteamKit2/SteamKit2/Util/NetHelpers.cs:77-109](), [Tests/NetHelpersFacts.cs:50-59]()

## DebugLog and Logging

The `DebugLog` class is the central point for capturing library diagnostics. It supports multiple listeners via the `IDebugListener` interface [SteamKit2/SteamKit2/Util/DebugLog.cs:19-27]().

### Logging Architecture

```mermaid
graph TD
    SteamClient["SteamClient.LogDebug()"]
    DebugLog["DebugLog.WriteLine()"]
    Listeners["List&lt;IDebugListener&gt;"]
    
    IDebugListener["IDebugListener<br/>(Interface)"]
    ActionListener["ActionListener<br/>(Internal Wrapper)"]
    AppListener["Application Listener"]
    
    SteamClient -->|Prefixes ID| DebugLog
    DebugLog --> Listeners
    Listeners --> IDebugListener
    IDebugListener --> ActionListener
    IDebugListener --> AppListener
```

**Logging Entity Space**

*   **Enabled:** Logging is enabled by default in `DEBUG` builds and disabled in `RELEASE` [SteamKit2/SteamKit2/Util/DebugLog.cs:64-71]().
*   **Listeners:** Can be added as instances of `IDebugListener` or as `Action<string, string>` delegates [SteamKit2/SteamKit2/Util/DebugLog.cs:77-94]().
*   **Assertions:** `DebugLog.Assert` evaluates a condition and spews a message to the debug log if it fails, ensuring visibility even in release builds [SteamKit2/SteamKit2/Util/DebugLog.cs:176-184]().

Sources: [SteamKit2/SteamKit2/Util/DebugLog.cs:48-185](), [Tests/DebugLogFacts.cs:36-166]()

## ScheduledFunction

The `ScheduledFunction` class wraps a `System.Threading.Timer` to provide a simple way to execute a recurring action [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:13-21]().

*   **Delay:** A `TimeSpan` indicating the interval between ticks [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:15]().
*   **Start/Stop:** Controls the timer's `Change` method to enable or disable execution [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:40-54]().
*   **Tick:** The internal callback that invokes the provided `Action` [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:57-60]().

Sources: [SteamKit2/SteamKit2/Util/ScheduledFunction.cs:13-61]()

## KeyValue Utilities

While `KeyValue` is a complex type, it includes significant internal helper logic for parsing Valve's Text (VDF) format via `KVTextReader` [SteamKit2/SteamKit2/Types/KeyValue.cs:15-215]().

*   **Escaping:** Handles standard escape sequences like `\n`, `\r`, `\t` [SteamKit2/SteamKit2/Types/KeyValue.cs:17-24]().
*   **Comments:** Supports C++ style comments, noting that Valve's implementation sometimes treats a single `/` as a line comment [SteamKit2/SteamKit2/Types/KeyValue.cs:92-113]().
*   **Conditionals:** Parses optional platform conditionals like `[$WIN32]` [SteamKit2/SteamKit2/Types/KeyValue.cs:182-211]().

Sources: [SteamKit2/SteamKit2/Types/KeyValue.cs:15-215](), [Tests/KeyValueFacts.cs:82-108]()

---

# Page: Hardware Identification

# Hardware Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SteamKit2/SteamKit2/NativeMethods.txt](SteamKit2/SteamKit2/NativeMethods.txt)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Util/HardwareUtils.cs](SteamKit2/SteamKit2/Util/HardwareUtils.cs)
- [SteamKit2/SteamKit2/Util/MacHelpers.cs](SteamKit2/SteamKit2/Util/MacHelpers.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/SteamKit2/Util/Win32Helpers.cs](SteamKit2/SteamKit2/Util/Win32Helpers.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)

</details>



## Purpose and Scope

This page documents the hardware identification system in SteamKit2, which generates unique machine identifiers required for Steam authentication. The system provides platform-specific implementations for collecting hardware fingerprints (machine GUID, MAC address, disk ID) and assembles them into a `MachineID` structure that is transmitted during login.

For information about the authentication flow that uses these machine IDs, see [User Authentication (SteamUser)](#4.1).

## Overview

The hardware identification system uses the `IMachineInfoProvider` interface to abstract platform-specific hardware fingerprinting. At initialization, SteamKit2 selects the appropriate provider implementation based on the detected operating system and asynchronously generates a `MachineID` structure. This structure is serialized into a binary format compatible with Steam's MessageObject protocol and included in authentication requests.

The generated machine ID contains three primary components, each SHA1-hashed:
- **BB3**: Machine GUID or serial number
- **FF2**: Combined MAC addresses from physical network adapters
- **3B3**: Boot disk identifier

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:380-485]()

## System Architecture

```mermaid
graph TB
    subgraph "Provider Selection"
        Factory["MachineInfoProvider<br/>GetDefaultProvider()"]
        OS["OperatingSystem Detection"]
    end
    
    subgraph "Interface Layer"
        Interface["IMachineInfoProvider"]
        GetGUID["GetMachineGuid()"]
        GetMAC["GetMacAddress()"]
        GetDisk["GetDiskId()"]
    end
    
    subgraph "Platform Implementations"
        Windows["WindowsMachineInfoProvider"]
        Linux["LinuxMachineInfoProvider"]
        MacOS["MacOSMachineInfoProvider"]
        Default["DefaultMachineInfoProvider"]
    end
    
    subgraph "Generation System"
        Utils["HardwareUtils"]
        Init["Init(provider)"]
        Generate["GenerateMachineID(provider)"]
        GetID["GetMachineID(provider)"]
    end
    
    subgraph "Output"
        MachineID["MachineID (MessageObject)"]
        BB3["BB3: SHA1(MachineGuid)"]
        FF2["FF2: SHA1(MacAddress)"]
        ThreeB3["3B3: SHA1(DiskId)"]
    end
    
    OS --> Factory
    Factory --> Windows
    Factory --> Linux
    Factory --> MacOS
    Factory --> Default
    
    Windows --> Interface
    Linux --> Interface
    MacOS --> Interface
    Default --> Interface
    
    Interface --> GetGUID
    Interface --> GetMAC
    Interface --> GetDisk
    
    Init --> Generate
    GetID --> Generate
    Generate --> GetGUID
    Generate --> GetMAC
    Generate --> GetDisk
    
    Generate --> MachineID
    MachineID --> BB3
    MachineID --> FF2
    MachineID --> ThreeB3
    
    style Interface fill:#f9f9f9
    style Utils fill:#f9f9f9
    style MachineID fill:#f9f9f9
```

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:24-45](), [SteamKit2/SteamKit2/Util/HardwareUtils.cs:380-485]()

## IMachineInfoProvider Interface

The `IMachineInfoProvider` interface defines three methods for collecting hardware identifiers:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `GetMachineGuid()` | `byte[]?` | Returns a unique machine identifier (GUID, serial number, or hostname) |
| `GetMacAddress()` | `byte[]?` | Returns MAC address data from physical network adapters |
| `GetDiskId()` | `byte[]?` | Returns the boot disk identifier (UUID or serial number) |

All methods return `byte[]?` to allow for failure cases where hardware information cannot be obtained. When a platform-specific provider returns `null` for any component, the system falls back to `DefaultMachineInfoProvider.Instance` for that specific component.

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:24-45](), [SteamKit2/SteamKit2/Util/HardwareUtils.cs:458-476]()

## Platform-Specific Implementations

### Windows Implementation

```mermaid
graph TB
    subgraph "WindowsMachineInfoProvider"
        Win["WindowsMachineInfoProvider"]
        
        subgraph "GetMachineGuid()"
            Reg["Registry:<br/>HKLM\\SOFTWARE\\Microsoft\\Cryptography"]
            RegKey["MachineGuid Value"]
        end
        
        subgraph "GetMacAddress()"
            NetInt["NetworkInterface.GetAllNetworkInterfaces()"]
            RegCheck["Registry Check:<br/>PnpInstanceID"]
            Physical["Filter: Starts with 'PCI'"]
            Combined["GetCombinedMacAddress()"]
        end
        
        subgraph "GetDiskId()"
            BootVol["GetBootDiskLogicalVolume()"]
            DiskNum["GetBootDiskNumber()"]
            Serial["GetPhysicalDriveSerialNumber()"]
            IOCTL["DeviceIoControl:<br/>IOCTL_STORAGE_QUERY_PROPERTY"]
        end
    end
    
    Win --> Reg
    Reg --> RegKey
    
    Win --> NetInt
    NetInt --> RegCheck
    RegCheck --> Physical
    Physical --> Combined
    
    Win --> BootVol
    BootVol --> DiskNum
    DiskNum --> Serial
    Serial --> IOCTL
    
    style Win fill:#f9f9f9
```

`WindowsMachineInfoProvider` uses platform-specific Windows APIs:

**Machine GUID**: Reads from the Windows registry at `HKLM\SOFTWARE\Microsoft\Cryptography\MachineGuid` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:111-127](). This value is automatically generated by Windows during installation.

**MAC Address**: Enumerates all network interfaces and filters for physical adapters by checking the registry key for each adapter's `PnpInstanceID` value [SteamKit2/SteamKit2/Util/HardwareUtils.cs:137-148](). Only adapters whose instance ID starts with "PCI" are considered physical devices. The first two physical MAC addresses are combined into a 16-byte structure (each padded to 8 bytes) via `DefaultMachineInfoProvider.GetCombinedMacAddress` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:137-150]().

**Disk ID**: Uses Win32 APIs to determine the boot disk [SteamKit2/SteamKit2/Util/Win32Helpers.cs:16-29]():
1. `GetBootDiskLogicalVolume()` extracts the system drive letter [SteamKit2/SteamKit2/Util/Win32Helpers.cs:31-41]().
2. `GetBootDiskNumber()` calls `DeviceIoControl` with `IOCTL_VOLUME_GET_VOLUME_DISK_EXTENTS` to map the volume to a physical disk number [SteamKit2/SteamKit2/Util/Win32Helpers.cs:43-80]().
3. `GetPhysicalDriveSerialNumber()` calls `DeviceIoControl` with `IOCTL_STORAGE_QUERY_PROPERTY` to retrieve the disk serial number [SteamKit2/SteamKit2/Util/Win32Helpers.cs:82-164]().

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:106-163](), [SteamKit2/SteamKit2/Util/Win32Helpers.cs:16-164]()

### Linux Implementation

```mermaid
graph TB
    subgraph "LinuxMachineInfoProvider"
        Linux["LinuxMachineInfoProvider"]
        
        subgraph "GetMachineGuid()"
            Files["Try Files in Order"]
            Dbus["/var/lib/dbus/machine-id"]
            MachID["/etc/machine-id"]
            Host["/etc/hostname"]
        end
        
        subgraph "GetMacAddress()"
            SysNet["/sys/class/net"]
            DevCheck["Check /device exists"]
            AddrFile["/sys/class/net/{iface}/address"]
            Combine["GetCombinedMacAddress()"]
        end
        
        subgraph "GetDiskId()"
            Cmdline["/proc/cmdline"]
            UUID["Parse: root=UUID=..."]
            PARTUUID["Parse: root=PARTUUID=..."]
            DiskUUID["/dev/disk/by-uuid"]
        end
    end
    
    Linux --> Files
    Files --> Dbus
    Files --> MachID
    Files --> Host
    
    Linux --> SysNet
    SysNet --> DevCheck
    DevCheck --> AddrFile
    AddrFile --> Combine
    
    Linux --> Cmdline
    Cmdline --> UUID
    Cmdline --> PARTUUID
    UUID -.->|Fallback| DiskUUID
    PARTUUID -.->|Fallback| DiskUUID
    
    style Linux fill:#f9f9f9
```

`LinuxMachineInfoProvider` uses Linux's `/sys` and `/proc` filesystems:

**Machine GUID**: Attempts to read files in order: `/var/lib/dbus/machine-id`, `/etc/machine-id`, and `/etc/hostname` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:170-191]().

**MAC Address**: Scans `/sys/class/net` directory for network interfaces. For each interface, verifies it's a physical device by checking for the existence of `/sys/class/net/{iface}/device` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:202-230](). Reads MAC address from `/sys/class/net/{iface}/address` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:232-234]().

**Disk ID**: Extracts boot disk UUID from kernel command line [SteamKit2/SteamKit2/Util/HardwareUtils.cs:255-323]():
1. Reads `/proc/cmdline`.
2. Searches for `root=UUID=` or `root=PARTUUID=` parameters.
3. Falls back to reading oldest file in `/dev/disk/by-uuid`.

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:165-323]()

### macOS Implementation

```mermaid
graph TB
    subgraph "MacOSMachineInfoProvider"
        MacOS["MacOSMachineInfoProvider"]
        
        subgraph "GetMachineGuid()"
            IOKit["IOKit Framework"]
            Service["IOServiceGetMatchingService:<br/>IOPlatformExpertDevice"]
            Prop["IORegistryEntryCreateCFProperty:<br/>IOPlatformSerialNumber"]
        end
        
        subgraph "GetDiskId()"
            StatFS["statfs64('/')"]
            DiskArb["DiskArbitration Framework"]
            Session["DASessionCreate()"]
            Disk["DADiskCreateFromBSDName()"]
            Desc["DADiskCopyDescription()"]
            MediaUUID["kDADiskDescriptionMediaUUIDKey"]
        end
        
        subgraph "GetMacAddress()"
            Null["Returns null"]
        end
    end
    
    MacOS --> IOKit
    IOKit --> Service
    Service --> Prop
    
    MacOS --> StatFS
    StatFS --> DiskArb
    DiskArb --> Session
    Session --> Disk
    Disk --> Desc
    Desc --> MediaUUID
    
    MacOS --> Null
    
    style MacOS fill:#f9f9f9
```

`MacOSMachineInfoProvider` uses macOS system frameworks via P/Invoke:

**Machine GUID**: Uses IOKit framework to query the platform expert device for the hardware serial number (`IOPlatformSerialNumber` property) [SteamKit2/SteamKit2/Util/HardwareUtils.cs:327-349]().

**MAC Address**: Returns `null`, causing fallback to `DefaultMachineInfoProvider` which uses `NetworkInterface.GetAllNetworkInterfaces()` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:351-354]().

**Disk ID**: Uses DiskArbitration and LibC frameworks [SteamKit2/SteamKit2/Util/HardwareUtils.cs:356-378]():
1. Calls `statfs64("/")` to get the root mount point's device name [SteamKit2/SteamKit2/Util/MacHelpers.cs:75-81]().
2. Creates a DiskArbitration session with `DASessionCreate()` [SteamKit2/SteamKit2/Util/MacHelpers.cs:115-130]().
3. Creates a disk reference from the BSD name with `DADiskCreateFromBSDName()`.
4. Copies disk properties with `DADiskCopyDescription()`.
5. Extracts the media UUID from the property dictionary using `kDADiskDescriptionMediaUUIDKey`.

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:325-378](), [SteamKit2/SteamKit2/Util/MacHelpers.cs:1-155]()

### Default/Fallback Implementation

`DefaultMachineInfoProvider` provides cross-platform fallbacks:

| Method | Implementation |
|--------|----------------|
| `GetMachineGuid()` | `Encoding.UTF8.GetBytes(Environment.MachineName + "-SteamKit")` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:51-54]() |
| `GetMacAddress()` | Uses `NetworkInterface.GetAllNetworkInterfaces()` to find Ethernet/Wireless adapters [SteamKit2/SteamKit2/Util/HardwareUtils.cs:56-78]() |
| `GetDiskId()` | Returns `Encoding.UTF8.GetBytes("SteamKit-DiskId")` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:80-83]() |

The `GetCombinedMacAddress()` helper method takes multiple MAC addresses and creates a 16-byte structure by padding each MAC address to 8 bytes and taking the first two adapters [SteamKit2/SteamKit2/Util/HardwareUtils.cs:85-103]().

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:47-104]()

## MachineID Generation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Utils as "HardwareUtils"
    participant Task as "Task<MachineID>"
    participant Provider as "IMachineInfoProvider"
    participant Default as "DefaultMachineInfoProvider"
    participant SHA1 as "SHA1 Hashing"
    participant MO as "MachineID (MessageObject)"
    
    App->>Utils: Init(provider)
    Utils->>Task: StartNew(GenerateMachineID, provider)
    Note over Task: Async generation begins
    
    App->>Utils: GetMachineID(provider)
    Utils->>Task: Wait(30 seconds timeout)
    
    Task->>Provider: GetMachineGuid()
    alt Success
        Provider-->>Task: byte[]
    else Failure
        Provider-->>Task: null
        Task->>Default: GetMachineGuid()
        Default-->>Task: byte[] (fallback)
    end
    
    Task->>Provider: GetMacAddress()
    alt Success
        Provider-->>Task: byte[]
    else Failure
        Provider-->>Task: null
        Task->>Default: GetMacAddress()
        Default-->>Task: byte[] (fallback)
    end
    
    Task->>Provider: GetDiskId()
    alt Success
        Provider-->>Task: byte[]
    else Failure
        Provider-->>Task: null
        Task->>Default: GetDiskId()
        Default-->>Task: byte[] (fallback)
    end
    
    Task->>SHA1: HashData(machineGuid)
    SHA1-->>Task: hash
    Task->>MO: SetBB3(hex string)
    
    Task->>SHA1: HashData(macAddress)
    SHA1-->>Task: hash
    Task->>MO: SetFF2(hex string)
    
    Task->>SHA1: HashData(diskId)
    SHA1-->>Task: hash
    Task->>MO: Set3B3(hex string)
    
    Task->>Utils: Return MachineID
    Utils->>MO: WriteToStream()
    Utils-->>App: byte[] (serialized)
```

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:414-455](), [SteamKit2/SteamKit2/Util/HardwareUtils.cs:458-483]()

## MachineID Structure

The `MachineID` class is a private nested class within `HardwareUtils` that extends `MessageObject` [SteamKit2/SteamKit2/Util/HardwareUtils.cs:382-412](). It uses SHA1 hashing and hex encoding for fields:

```
GetHexString(byte[] data):
  1. SHA1.HashData(data)
  2. Utils.EncodeHexString(hash)
```

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:478-483](), [SteamKit2/SteamKit2/Util/Utils.cs:16-19]()

## Usage Pattern

The system follows a two-phase initialization:

### Initialization Phase
`HardwareUtils.Init(IMachineInfoProvider provider)` starts an asynchronous task to generate the machine ID [SteamKit2/SteamKit2/Util/HardwareUtils.cs:414-428]().

### Retrieval Phase
`byte[]? HardwareUtils.GetMachineID(IMachineInfoProvider provider)` waits up to 30 seconds for the generation task to complete and returns the serialized byte array [SteamKit2/SteamKit2/Util/HardwareUtils.cs:430-455]().

### Provider Selection
`IMachineInfoProvider provider = MachineInfoProvider.GetDefaultProvider()` selects the provider based on the runtime platform [SteamKit2/SteamKit2/Util/HardwareUtils.cs:24-45]().

**Sources:** [SteamKit2/SteamKit2/Util/HardwareUtils.cs:414-455](), [SteamKit2/SteamKit2/Util/HardwareUtils.cs:24-45]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Resources/NetHook2/NetHook2/crypto.cpp](Resources/NetHook2/NetHook2/crypto.cpp)
- [Resources/NetHook2/NetHook2/crypto.h](Resources/NetHook2/NetHook2/crypto.h)
- [Resources/NetHook2/NetHook2/logger.cpp](Resources/NetHook2/NetHook2/logger.cpp)
- [Resources/NetHook2/NetHook2/logger.h](Resources/NetHook2/NetHook2/logger.h)
- [Resources/NetHook2/NetHook2/net.cpp](Resources/NetHook2/NetHook2/net.cpp)
- [Resources/NetHook2/NetHook2/net.h](Resources/NetHook2/NetHook2/net.h)
- [Resources/NetHook2/NetHook2/steam/emsg.h](Resources/NetHook2/NetHook2/steam/emsg.h)
- [Resources/NetHook2/NetHook2/steam/net.h](Resources/NetHook2/NetHook2/steam/net.h)
- [Resources/NetHook2/NetHook2/steamclient.h](Resources/NetHook2/NetHook2/steamclient.h)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



This page provides documentation for the development and debugging tools included in the SteamKit repository. These tools are used for protocol analysis, message inspection, and maintaining the library's protocol definitions.

## Tools Overview

SteamKit includes a suite of specialized tools that bridge the gap between the native Steam client's binary communication and the C# entity space used by the library.

| Tool | Purpose |
|------|---------|
| [NetHook2](#7.1) | Native DLL for intercepting and dumping Steam network traffic. |
| [NetHookAnalyzer2](#7.2) | GUI application for parsing and visualizing NetHook2 binary dumps. |
| [ProtobufDumper](#7.3) | Tool for extracting `.proto` definitions from Steam binaries. |
| [Code Generation Tools](#7.4) | Utilities for generating C# code from protocol definitions. |

```mermaid
graph TD
    subgraph "Capture & Analysis"
        A["Steam Client (Native)"] -- "Injects" --> B["NetHook2.dll"]
        B -- "Dumps .bin" --> C["Local Filesystem"]
        C -- "Parses" --> D["NetHookAnalyzer2.exe"]
    end

    subgraph "Protocol Maintenance"
        E["Steam Binaries"] -- "Scan" --> F["ProtobufDumper.exe"]
        F -- "Extract" --> G[".proto Files"]
        G -- "Generate" --> H["ProtobufGen.exe"]
        I[".steamd Files"] -- "Parse" --> J["SteamLanguageParser.exe"]
        H & J -- "C# Code" --> K["SteamKit2 Library"]
    end
```
Sources: [.github/workflows/steamkit2-build.yaml:33-47](), [readme.md:6-7]()

## NetHook2

NetHook2 is a native C++ DLL designed to be injected into the Steam client process. It utilizes function hooking to intercept network traffic before it is encrypted or after it has been decrypted.

- **Hooking Mechanism**: Uses `CSimpleScan` to locate functions in `steamclient.dll` via byte patterns [Resources/NetHook2/NetHook2/crypto.cpp:35-48]() and `CSimpleDetour` to redirect execution [Resources/NetHook2/NetHook2/crypto.cpp:78-79]().
- **Interception Points**:
    - **Encryption**: Hooks `SymmetricEncryptChosenIV` to capture outgoing messages [Resources/NetHook2/NetHook2/crypto.cpp:100-105]().
    - **WebSocket**: Hooks `BBuildAndAsyncSendFrame` for WebSocket traffic [Resources/NetHook2/NetHook2/net.cpp:105-126]().
    - **Connection Manager**: Hooks `RecvPkt` to capture incoming packets [Resources/NetHook2/NetHook2/net.cpp:128-138]().
- **Logging**: Messages are saved as `.bin` files in a session-specific directory within a `nethook` folder [Resources/NetHook2/NetHook2/logger.cpp:21-36](). It automatically handles `k_EMsgMulti` by decompressing and multiplexing the contained messages [Resources/NetHook2/NetHook2/logger.cpp:78-85]().

For details, see [NetHook2](#7.1).

Sources: [Resources/NetHook2/NetHook2/crypto.cpp:32-87](), [Resources/NetHook2/NetHook2/net.cpp:20-87](), [Resources/NetHook2/NetHook2/logger.cpp:15-37]()

## NetHookAnalyzer2

NetHookAnalyzer2 is a GUI application used to inspect the binary dumps produced by NetHook2. It transforms raw bytes back into human-readable structures.

- **Visualization**: Uses `TreeNodeObjectExplorer` to represent complex message hierarchies [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs]().
- **Specialization System**: Implements an `ISpecialization` system to handle specific message types, such as those requiring decompression or decryption beyond the standard layer.
- **Parsing**: Integrates with the generated SteamKit2 protocol classes to provide type-safe inspection of Protobuf and binary messages.

For details, see [NetHookAnalyzer2](#7.2).

Sources: [.github/workflows/steamkit2-build.yaml:104-108](), [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookAnalyzer2.csproj]()

## ProtobufDumper

ProtobufDumper is a reverse-engineering tool used to keep SteamKit2 up-to-date with Steam's evolving protocol.

- **Extraction**: Scans Steam binaries for `FileDescriptorProto` structures embedded by the compiler.
- **Restoration**: Reconstructs valid `.proto` files from the extracted descriptors.
- **Automation**: Part of the CI/CD pipeline to detect protocol changes in the Steam client [Resources/ProtobufGen/update.ps1]().

For details, see [ProtobufDumper](#7.3).

Sources: [.github/workflows/steamkit2-build.yaml:42-43](), [.github/workflows/update-protobufs.yaml:26-29]()

## Code Generation Tools

These tools automate the creation of C# source code from protocol definition files, ensuring the library remains type-safe and performant.

- **SteamLanguageParser**: Processes `.steamd` files (Steam's proprietary domain-specific language) to generate C# enums and serialization logic [Resources/SteamLanguageParser/SteamLanguageParser.csproj]().
- **ProtobufGen**: A wrapper around `protobuf-net` or similar tools to generate C# classes from the `.proto` files extracted by ProtobufDumper [Resources/ProtobufGen/ProtobufGen.sln]().

For details, see [Code Generation Tools](#7.4).

```mermaid
graph LR
    subgraph "Natural Language / Definitions"
        ID1["'LogOn' message definition"]
        ID2["'EMsg' enumeration"]
    end

    subgraph "Code Entity Space"
        ID3["CMsgClientLogon (C# Class)"]
        ID4["EMsg.ClientLogon (C# Enum)"]
    end

    ID1 -- "ProtobufGen" --> ID3
    ID2 -- "SteamLanguageParser" --> ID4
```
Sources: [.github/workflows/steamkit2-build.yaml:36-41](), [.github/workflows/update-protobufs.yaml:26-29]()

---

# Page: NetHook2

# NetHook2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codecov.yml](.github/codecov.yml)
- [.gitignore](.gitignore)
- [Resources/NetHook2/.gitignore](Resources/NetHook2/.gitignore)
- [Resources/NetHook2/NetHook2.sln](Resources/NetHook2/NetHook2.sln)
- [Resources/NetHook2/NetHook2/NetHook2.vcxproj](Resources/NetHook2/NetHook2/NetHook2.vcxproj)
- [Resources/NetHook2/NetHook2/NetHook2.vcxproj.filters](Resources/NetHook2/NetHook2/NetHook2.vcxproj.filters)
- [Resources/NetHook2/NetHook2/binaryreader.h](Resources/NetHook2/NetHook2/binaryreader.h)
- [Resources/NetHook2/NetHook2/crypto.cpp](Resources/NetHook2/NetHook2/crypto.cpp)
- [Resources/NetHook2/NetHook2/crypto.h](Resources/NetHook2/NetHook2/crypto.h)
- [Resources/NetHook2/NetHook2/csimpledetour.cpp](Resources/NetHook2/NetHook2/csimpledetour.cpp)
- [Resources/NetHook2/NetHook2/csimpledetour.h](Resources/NetHook2/NetHook2/csimpledetour.h)
- [Resources/NetHook2/NetHook2/csimplescan.cpp](Resources/NetHook2/NetHook2/csimplescan.cpp)
- [Resources/NetHook2/NetHook2/csimplescan.h](Resources/NetHook2/NetHook2/csimplescan.h)
- [Resources/NetHook2/NetHook2/injector.cpp](Resources/NetHook2/NetHook2/injector.cpp)
- [Resources/NetHook2/NetHook2/logger.cpp](Resources/NetHook2/NetHook2/logger.cpp)
- [Resources/NetHook2/NetHook2/logger.h](Resources/NetHook2/NetHook2/logger.h)
- [Resources/NetHook2/NetHook2/net.cpp](Resources/NetHook2/NetHook2/net.cpp)
- [Resources/NetHook2/NetHook2/net.h](Resources/NetHook2/NetHook2/net.h)
- [Resources/NetHook2/NetHook2/nethook.cpp](Resources/NetHook2/NetHook2/nethook.cpp)
- [Resources/NetHook2/NetHook2/sigscan.cpp](Resources/NetHook2/NetHook2/sigscan.cpp)
- [Resources/NetHook2/NetHook2/sigscan.h](Resources/NetHook2/NetHook2/sigscan.h)
- [Resources/NetHook2/NetHook2/steam/emsg.h](Resources/NetHook2/NetHook2/steam/emsg.h)
- [Resources/NetHook2/NetHook2/steam/net.h](Resources/NetHook2/NetHook2/steam/net.h)
- [Resources/NetHook2/NetHook2/steam/steamtypes.h](Resources/NetHook2/NetHook2/steam/steamtypes.h)
- [Resources/NetHook2/NetHook2/steamclient.h](Resources/NetHook2/NetHook2/steamclient.h)
- [Resources/NetHook2/NetHook2/steammessages_base.pb.cc](Resources/NetHook2/NetHook2/steammessages_base.pb.cc)
- [Resources/NetHook2/NetHook2/steammessages_base.pb.h](Resources/NetHook2/NetHook2/steammessages_base.pb.h)
- [Resources/NetHook2/NetHook2/zip.cpp](Resources/NetHook2/NetHook2/zip.cpp)
- [Resources/NetHook2/NetHook2/zip.h](Resources/NetHook2/NetHook2/zip.h)
- [Resources/NetHook2/SetupDependencies.ps1](Resources/NetHook2/SetupDependencies.ps1)
- [Resources/NetHook2/readme.md](Resources/NetHook2/readme.md)

</details>



## Purpose and Scope

NetHook2 is a native Windows DLL that intercepts and logs Steam network protocol traffic by injecting into the Steam client process and hooking internal `steamclient.dll` functions. It captures raw encrypted and unencrypted message data, allowing developers to analyze Steam's network communication patterns.

This page covers the injection mechanism, function hooking system, traffic interception, and message logging. For analysis of the captured `.bin` files, see [NetHookAnalyzer2](#7.2). For details on the Steam protocol itself, see [Steam Network Protocol](#3).

---

## System Architecture

NetHook2 operates as an injected DLL within the Steam client process, intercepting messages at critical points in the network stack before encryption (outgoing) and after decryption (incoming).

### Component Overview

```mermaid
graph TB
    subgraph "Steam Client Process"
        SteamClient["steamclient.dll<br/>(Steam Binary)"]
        
        subgraph "Hooked Functions"
            SymmetricEncrypt["SymmetricEncryptChosenIV<br/>(Encryption Function)"]
            BBuild["BBuildAndAsyncSendFrame<br/>(WebSocket Send)"]
            RecvPkt["RecvPkt<br/>(Packet Receive)"]
        end
    end
    
    subgraph "NetHook2.dll"
        Entry["DllMain<br/>Entry Point"]
        
        subgraph "Core Components"
            CCrypto["CCrypto<br/>Encryption Hook"]
            CNet["NetHook::CNet<br/>Network Hooks"]
            CLogger["CLogger<br/>File Writer"]
        end
        
        subgraph "Hooking Infrastructure"
            CSimpleScan["CSimpleScan<br/>Pattern Scanner"]
            CSimpleDetour["CSimpleDetour<br/>Function Detour"]
        end
    end
    
    subgraph "Output"
        BinFiles["*.bin files<br/>Raw Packet Data"]
        LogDir["nethook/<timestamp>/<br/>Session Directory"]
    end
    
    Entry --> CCrypto
    Entry --> CNet
    Entry --> CLogger
    
    CCrypto --> CSimpleScan
    CNet --> CSimpleScan
    CSimpleScan --> SymmetricEncrypt
    CSimpleScan --> BBuild
    CSimpleScan --> RecvPkt
    
    CCrypto --> CSimpleDetour
    CNet --> CSimpleDetour
    CSimpleDetour -.->|"Hooks"| SymmetricEncrypt
    CSimpleDetour -.->|"Hooks"| BBuild
    CSimpleDetour -.->|"Hooks"| RecvPkt
    
    SymmetricEncrypt --> CLogger
    BBuild --> CLogger
    RecvPkt --> CLogger
    
    CLogger --> BinFiles
    BinFiles --> LogDir
```

**Sources:** [Resources/NetHook2/NetHook2/nethook.cpp:49-86](), [Resources/NetHook2/NetHook2/crypto.cpp:32-87](), [Resources/NetHook2/NetHook2/net.cpp:20-87]()

### Data Flow

```mermaid
sequenceDiagram
    participant Steam as "Steam Client"
    participant Encrypt as "SymmetricEncryptChosenIV<br/>(Hooked)"
    participant Send as "BBuildAndAsyncSendFrame<br/>(Hooked)"
    participant Recv as "RecvPkt<br/>(Hooked)"
    participant Logger as "CLogger"
    participant Disk as "nethook/*.bin"
    
    Note over Steam,Send: Outgoing Message Path
    Steam->>Encrypt: Encrypt message
    Encrypt->>Logger: LogNetMessage(k_eNetOutgoing)
    Logger->>Disk: Write raw plaintext
    Encrypt->>Send: Continue to send
    Send->>Logger: LogNetMessage(k_eNetOutgoing)
    Note over Logger: Duplicate detection handled
    
    Note over Recv,Disk: Incoming Message Path
    Recv->>Logger: LogNetMessage(k_eNetIncoming)
    Logger->>Disk: Write decrypted message
    Recv->>Steam: Continue processing
```

**Sources:** [Resources/NetHook2/NetHook2/crypto.cpp:100-105](), [Resources/NetHook2/NetHook2/net.cpp:105-138]()

---

## Injection Mechanism

NetHook2 uses standard Windows DLL injection via `rundll32.exe` and `LoadLibraryA`. The DLL exports two entry points for injection and ejection.

### Injection Entry Points

| Export Function | Purpose | Command Line Syntax |
|----------------|---------|---------------------|
| `Inject` | Inject NetHook2 into target process | `rundll32.exe NetHook2.dll,Inject [process_id\|process_name]` |
| `Eject` | Unload NetHook2 from target process | `rundll32.exe NetHook2.dll,Eject [process_id\|process_name]` |

**Sources:** [Resources/NetHook2/NetHook2/injector.cpp:46-69]()

### Process Discovery Flow

```mermaid
flowchart TD
    Start["Inject/Eject Called"]
    ParseArgs["Parse lpszCommandLine"]
    CheckEmpty{"Empty Args?"}
    FindSteam["FindSteamProcessID()<br/>Find steam.exe"]
    ParseInt{"TryParseInt()<br/>Is PID?"}
    FindByName["FindProcessByName()<br/>Search by name"]
    CheckMultiple{"Multiple<br/>Processes?"}
    CheckArch["ProcessIsDifferentArchitecture()"]
    CheckSteamClient["ProcessHasModuleLoaded()<br/>steamclient.dll?"]
    AcquireDebug["SeDebugAcquire()<br/>Get SeDebug privilege"]
    DoInject["SelfInjectIntoSteam()<br/>or InjectEjection()"]
    
    Start --> ParseArgs
    ParseArgs --> CheckEmpty
    CheckEmpty -->|Yes| FindSteam
    CheckEmpty -->|No| ParseInt
    ParseInt -->|Yes| CheckArch
    ParseInt -->|No| FindByName
    FindByName --> CheckMultiple
    CheckMultiple -->|No| CheckArch
    CheckMultiple -->|Yes| Error1["Error: Multiple processes"]
    FindSteam --> CheckArch
    CheckArch -->|Different| Error2["Error: Architecture mismatch"]
    CheckArch -->|Same| CheckSteamClient
    CheckSteamClient -->|No| AcquireDebug
    CheckSteamClient -->|Yes| DoInject
    AcquireDebug --> CheckSteamClient
    DoInject --> End["Complete"]
```

**Sources:** [Resources/NetHook2/NetHook2/injector.cpp:106-139](), [Resources/NetHook2/NetHook2/injector.cpp:141-183]()

### Injection Implementation

The `SelfInjectIntoSteam` function performs classic DLL injection:

1. Opens target process with `PROCESS_ALL_ACCESS`
2. Allocates memory in remote process for DLL path
3. Writes NetHook2.dll path to remote memory
4. Creates remote thread executing `LoadLibraryA` with DLL path as argument
5. Waits for thread completion (10 second timeout)

**Sources:** [Resources/NetHook2/NetHook2/injector.cpp:402-453]()

---

## Function Hooking System

NetHook2 uses byte pattern scanning to locate functions in `steamclient.dll` and then applies inline hooks using a custom detour implementation.

### Pattern Scanning (CSimpleScan)

The `CSimpleScan` class scans loaded modules for byte patterns to locate function addresses dynamically:

| Component | Purpose |
|-----------|---------|
| Constructor | Finds module base address via `GetModuleHandleA` |
| `FindFunction` | Scans module memory for pattern, returns function pointer |
| Pattern/Mask | Byte patterns with wildcard support (`\xCC` = wildcard in mask) |

**Sources:** [Resources/NetHook2/NetHook2/csimplescan.h](), [Resources/NetHook2/NetHook2/csimplescan.cpp]()

### Function Patterns

NetHook2 uses different patterns for 32-bit and 64-bit builds:

```mermaid
graph LR
    subgraph "Pattern Matching"
        SC["CSimpleScan(STEAMCLIENT_DLL)"]
        
        Patterns["Byte Patterns"]
        
        SymEncrypt["SymmetricEncryptChosenIV"]
        MsgName["PchMsgNameFromEMsg"]
        BBuild["BBuildAndAsyncSendFrame"]
        RecvP["RecvPkt"]
    end
    
    SC --> Patterns
    Patterns -->|"x64: 48 83 EC 58 8B 84..."<br/>"x86: 55 8B EC 6A..."| SymEncrypt
    Patterns -->|"x64: 48 89 5C 24..."<br/>"x86: 55 8B EC 51 56..."| MsgName
    Patterns -->|"x64: 48 8B C4 55 48..."<br/>"x86: 55 8B EC 83 EC 64..."| BBuild
    Patterns -->|"x64: 48 8B C4 55 48..."<br/>"x86: 55 8B EC 81 EC..."| RecvP
```

**Sources:** [Resources/NetHook2/NetHook2/crypto.cpp:38-48](), [Resources/NetHook2/NetHook2/crypto.cpp:54-63](), [Resources/NetHook2/NetHook2/net.cpp:26-52]()

### Detour Implementation (CSimpleDetour)

The `CSimpleDetour` class implements inline function hooking:

| Method | Purpose |
|--------|---------|
| Constructor | Stores original function pointer and hook function |
| `Attach()` | Installs hook by modifying function prologue |
| `Detach()` | Restores original function prologue |

The detour modifies the target function's first bytes to jump to the hook function, preserving the original function pointer for calling the real implementation.

**Sources:** [Resources/NetHook2/NetHook2/csimpledetour.h](), [Resources/NetHook2/NetHook2/csimpledetour.cpp]()

---

## Traffic Interception

NetHook2 hooks three critical functions in the Steam networking stack:

### Hooked Functions

```mermaid
graph TB
    subgraph "Function Hooks"
        direction TB
        
        Hook1["SymmetricEncryptChosenIV"]
        Hook1Purpose["Purpose: Capture plaintext before encryption"]
        Hook1Sig["bool __cdecl (const uint8* plaintext, uint32 size, ...)"]
        
        Hook2["BBuildAndAsyncSendFrame"]
        Hook2Purpose["Purpose: Capture WebSocket frames"]
        Hook2Sig["bool __thiscall (void* connection, EWebSocketOpCode opcode, const uint8* data, uint32 size)"]
        
        Hook3["RecvPkt"]
        Hook3Purpose["Purpose: Capture received packets"]
        Hook3Sig["void __thiscall (void* cmConnection, CNetPacket* packet)"]
    end
    
    Hook1 --> Hook1Purpose
    Hook1Purpose --> Hook1Sig
    
    Hook2 --> Hook2Purpose
    Hook2Purpose --> Hook2Sig
    
    Hook3 --> Hook3Purpose
    Hook3Purpose --> Hook3Sig
```

**Sources:** [Resources/NetHook2/NetHook2/crypto.h:13-14](), [Resources/NetHook2/NetHook2/net.h:18-19]()

### CCrypto Hook

The `CCrypto` class hooks the encryption function to capture outgoing messages before they are encrypted:

```cpp
// Hook implementation
bool __cdecl CCrypto::SymmetricEncryptChosenIV(
    const uint8 *pubPlaintextData, uint32 cubPlaintextData,
    const uint8 *pIV, uint32 cubIV,
    uint8 *pubEncryptedData, uint32 *pcubEncryptedData,
    const uint8 *pubKey, uint32 cubKey)
{
    g_pLogger->LogNetMessage(ENetDirection::k_eNetOutgoing, pubPlaintextData, cubPlaintextData);
    return (*Encrypt_Orig)(pubPlaintextData, cubPlaintextData, pIV, cubIV, 
                          pubEncryptedData, pcubEncryptedData, pubKey, cubKey);
}
```

**Sources:** [Resources/NetHook2/NetHook2/crypto.cpp:32-86](), [Resources/NetHook2/NetHook2/crypto.cpp:100-105]()

### CNet Hooks

The `NetHook::CNet` class hooks both sending and receiving functions:

#### BBuildAndAsyncSendFrame Hook

Captures outgoing WebSocket frames. Only logs `k_eWebSocketOpCode_Binary` frames (ignores Ping/Pong/Close):

```cpp
bool CNet::BBuildAndAsyncSendFrame(
    void *webSocketConnection,
    EWebSocketOpCode eWebSocketOpCode, 
    const uint8 *pubData, 
    uint32 cubData)
{
    if (eWebSocketOpCode == EWebSocketOpCode::k_eWebSocketOpCode_Binary) {
        g_pLogger->LogNetMessage(ENetDirection::k_eNetOutgoing, pubData, cubData);
    }
    return (*BBuildAndAsyncSendFrame_Orig)(webSocketConnection, eWebSocketOpCode, pubData, cubData);
}
```

**Sources:** [Resources/NetHook2/NetHook2/net.cpp:105-126]()

#### RecvPkt Hook

Captures incoming packets after decryption:

```cpp
void CNet::RecvPkt(void *cmConnection, CNetPacket *pPacket)
{
    g_pLogger->LogNetMessage(ENetDirection::k_eNetIncoming, pPacket->m_pubData, pPacket->m_cubData);
    (*RecvPkt_Orig)(cmConnection, pPacket);
}
```

**Sources:** [Resources/NetHook2/NetHook2/net.cpp:128-138]()

---

## Message Logging

The `CLogger` class handles all file I/O, including directory creation, message demultiplexing, and decompression.

### Directory Structure

```mermaid
graph TB
    Root["nethook/<br/>(Root Directory)"]
    Session["<timestamp>/<br/>(Session Directory)"]
    Files["Message Files"]
    
    File1["001_in_751_ClientLogOnResponse.bin"]
    File2["002_out_5514_ClientLogon.bin"]
    File3["003_in_1_Multi.bin → Demultiplexed"]
    File3a["003_in_751_ClientLogOnResponse.bin"]
    File3b["004_in_766_ClientPersonaState.bin"]
    
    Root --> Session
    Session --> Files
    Files --> File1
    Files --> File2
    Files --> File3
    File3 -.-> File3a
    File3 -.-> File3b
```

**Sources:** [Resources/NetHook2/NetHook2/logger.cpp:15-37]()

### Multi Message Handling

NetHook2 automatically demultiplexes `k_EMsgMulti` messages, which contain multiple messages in a single packet:

```mermaid
flowchart TD
    Start["LogNetMessage() Called"]
    CheckMulti{"EMsg == k_EMsgMulti?"}
    ParseProto["Parse CMsgProtoBufHeader"]
    ParseMulti["Parse CMsgMulti"]
    CheckZipped{"Has size_unzipped?"}
    Decompress["CZip::Inflate()<br/>Decompress with zlib"]
    ReadPayloads["CBinaryReader<br/>Read uint32 size, then payload"]
    MoreData{"More data?"}
    RecurseLog["Recursively call<br/>LogNetMessage()"]
    LogSingle["LogSessionData()<br/>Write single .bin file"]
    
    Start --> CheckMulti
    CheckMulti -->|Yes| ParseProto
    CheckMulti -->|No| LogSingle
    ParseProto --> ParseMulti
    ParseMulti --> CheckZipped
    CheckZipped -->|Yes| Decompress
    CheckZipped -->|No| ReadPayloads
    Decompress --> ReadPayloads
    ReadPayloads --> RecurseLog
    RecurseLog --> MoreData
    MoreData -->|Yes| ReadPayloads
    MoreData -->|No| End["Complete"]
```

**Sources:** [Resources/NetHook2/NetHook2/logger.cpp:73-85](), [Resources/NetHook2/NetHook2/logger.cpp:162-231]()

### Message Format Detection

The logger uses the first 2 bytes (EMsg) to determine message type and routing:

```cpp
EMsg eMsg = (EMsg)*(uint16*)pData;
eMsg = (EMsg)((int)eMsg & (~0x80000000));  // Remove protobuf flag
```

The high bit (`0x80000000`) indicates whether the message uses protobuf serialization.

**Sources:** [Resources/NetHook2/NetHook2/logger.cpp:75-76]()

---

## DLL Initialization

The `DllMain` function orchestrates initialization when NetHook2 is loaded into the Steam process:

```mermaid
flowchart TD
    DllMain["DllMain()<br/>DLL_PROCESS_ATTACH"]
    CheckRunDll{"IsRunDll32()?"}
    SkipInit["Skip initialization<br/>Return TRUE"]
    AllocConsole["AllocConsole()<br/>Create debug console"]
    LoadSteamClient["LoadLibrary(STEAMCLIENT_DLL)"]
    CreateLogger["new CLogger()"]
    PrintVersion["PrintVersionInfo()"]
    CreateCrypto["new CCrypto()"]
    CreateNet["new NetHook::CNet()"]
    
    DllMain --> CheckRunDll
    CheckRunDll -->|Yes| SkipInit
    CheckRunDll -->|No| AllocConsole
    AllocConsole --> LoadSteamClient
    LoadSteamClient --> CreateLogger
    CreateLogger --> PrintVersion
    PrintVersion --> CreateCrypto
    CreateCrypto --> CreateNet
    CreateNet --> Return["Return TRUE"]
```

**Sources:** [Resources/NetHook2/NetHook2/nethook.cpp:49-86]()

### Build Configuration

NetHook2 is a Visual Studio C++ project supporting both 32-bit and 64-bit architectures. It uses `vcpkg` for managing dependencies like `protobuf` and `zlib`.

**Sources:** [Resources/NetHook2/NetHook2/NetHook2.vcxproj:3-19](), [Resources/NetHook2/NetHook2/NetHook2.vcxproj:83-97]()

---

# Page: NetHookAnalyzer2

# NetHookAnalyzer2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/Misc/nethook.ico](Resources/Misc/nethook.ico)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/.editorconfig](Resources/NetHookAnalyzer2/NetHookAnalyzer2/.editorconfig)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/EMsgExtensions.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/EMsgExtensions.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/ListViewDoubleBuffered.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/ListViewDoubleBuffered.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.Designer.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.Designer.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.resx](Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.resx)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeFinder.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeFinder.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeOverrides.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeOverrides.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookAnalyzer2.csproj](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookAnalyzer2.csproj)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemExtensions.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemExtensions.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem_MessageReading.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem_MessageReading.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookListViewItemSequentialComparer.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookListViewItemSequentialComparer.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/ProtoBufFieldReader.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/ProtoBufFieldReader.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MMSLobbyMessageSpecialization.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MMSLobbyMessageSpecialization.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MultiPacketSpecialization.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MultiPacketSpecialization.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamBroadcastSpecialization.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamBroadcastSpecialization.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamToSteamSpecialization.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamToSteamSpecialization.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/StringExtensions.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/StringExtensions.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs)
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/WellKnownAppIDs.cs](Resources/NetHookAnalyzer2/NetHookAnalyzer2/WellKnownAppIDs.cs)
- [SteamKit2/SteamKit2/Util/LzmaUtil.cs](SteamKit2/SteamKit2/Util/LzmaUtil.cs)

</details>



## Overview

NetHookAnalyzer2 is a Windows desktop application designed to parse and visualize network traffic captured from the Steam client using NetHook2. It provides a user-friendly interface for inspecting, filtering, and analyzing the structure and content of Steam network messages. For information about capturing the network traffic, see [NetHook2](7.1).

NetHookAnalyzer2 allows developers and researchers to:
- Browse through captured Steam network packets
- Filter messages by direction (incoming/outgoing) and message type
- Examine message structure and content in a hierarchical view
- Apply specialized parsers for specific message types
- Interpret binary data in various formats (hex, ASCII, UTF-8, etc.)
- Monitor directories for new captures in real-time

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookAnalyzer2.csproj:1-39]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:1-472]()

## Architecture

NetHookAnalyzer2 is built as part of the SteamKit debugging tools ecosystem. It's designed to work with the output files generated by NetHook2, which is a DLL that hooks into the Steam client to capture network traffic.

### System Architecture

```mermaid
flowchart TD
    subgraph "Steam Client"
        SteamProcess["Steam.exe"]
    end

    subgraph "NetHook2 DLL"
        NetHook2["NetHook2.dll"]
        NetHook2 --> HookNetwork["Hook Network Functions"]
        HookNetwork --> Capture["Capture Messages"]
        Capture --> DumpFiles["Dump .bin Files"]
    end

    subgraph "NetHookAnalyzer2"
        NHA2["MainForm"]
        FileLoading["NetHookDump"]
        MessageParsing["NetHookItem"]
        TreeBuilding["NetHookItemTreeBuilder"]
        ObjectExplorer["TreeNodeObjectExplorer"]
        Specializations["Message Specializations"]
        
        NHA2 --> FileLoading
        FileLoading --> MessageParsing
        MessageParsing --> TreeBuilding
        TreeBuilding --> ObjectExplorer
        TreeBuilding --> Specializations
    end

    SteamProcess --> NetHook2
    DumpFiles --> FileLoading
```

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:1-472]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs:1-72]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs:1-149]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs:1-80]()

### Component Diagram

```mermaid
classDiagram
    class MainForm {
        -NetHookDump Dump
        -ISpecialization[] specializations
        +RepopulateInterface()
        +OpenDirectory()
        +SelectLastItem()
    }
    
    class NetHookDump {
        +IEnumerable<NetHookItem> Items
        -Dictionary~int,byte[]~ accountAuthSecrets
        +LoadFromDirectory()
        +AddItemFromFile()
        +RemoveItemWithPath()
        +GetAccountAuthSecret()$
    }
    
    class NetHookItem {
        +int Sequence
        +DateTime Timestamp
        +PacketDirection Direction
        +EMsg EMsg
        +string InnerMessageName
        +FileInfo FileInfo
        +OpenStream()
        +ReadFile()
    }
    
    class NetHookItemTreeBuilder {
        +BuildTree()
        +CreateTreeNodeCore()
        +EMsgToStringName()
    }
    
    class TreeNodeObjectExplorer {
        -string name
        -object value
        +CreateContextMenu()
        +Initialize()
        +SetValueForDisplay()
    }
    
    class ISpecialization {
        <<interface>>
        +IEnumerable<KeyValuePair<string, object>> ReadExtraObjects(object messageObject)
    }
    
    MainForm --> NetHookDump : uses
    NetHookDump --> NetHookItem : contains
    MainForm --> NetHookItemTreeBuilder : uses
    NetHookItemTreeBuilder --> TreeNodeObjectExplorer : creates
    MainForm --> "1..*" ISpecialization : loads
    NetHookItemTreeBuilder --> "0..*" ISpecialization : uses
```

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:32-59]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs:8-17]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs:10-32]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs:8-22]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:16-31]()

## User Interface

NetHookAnalyzer2 provides a dual-pane interface for browsing and analyzing captured network messages.

### Main Window Layout

The main window is divided into two primary sections:
1. **Left Panel**: Contains filters and a list view of captured messages
2. **Right Panel**: Shows the detailed structure of the selected message

```mermaid
flowchart TD
    subgraph "MainForm"
        subgraph "Left Panel"
            Filters["Filter Controls"]
            MessageList["Message List View"]
        end
        
        subgraph "Right Panel"
            MessageExplorer["Message Tree Explorer"]
        end
        
        Filters --> MessageList
        MessageList --> MessageExplorer
    end
```

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.Designer.cs:29-347]()

### Filtering Options

The application provides multiple ways to filter the displayed messages:
- **Direction**: In, Out, or both
- **Search Box**: Filter by message type name or inner message name
- **Show Default Values**: Option to show or hide default/unset values in message structures

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:114-134]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.Designer.cs:191-246]()

## Usage

### Loading Dump Files

You can load network traffic dumps in two ways:
1. **Open Folder**: Select a folder containing .bin files through the File menu
2. **Open Latest Folder**: Automatically open the most recent dump folder in the Steam directory
3. **Automatic Discovery**: `GetLatestNethookDumpDirectory` attempts to locate the `nethook` folder within the Steam directory and picks the latest subfolder.

The application will also watch for new files being added to the selected directory using a `FileSystemWatcher` and update the display accordingly.

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:87-110]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:159-235]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:288-392]()

### Message Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant MainForm
    participant NetHookDump
    participant NetHookItem
    participant TreeBuilder as NetHookItemTreeBuilder
    participant TreeExplorer as TreeNodeObjectExplorer
    participant Specialization as ISpecialization

    User->>MainForm: Select folder
    MainForm->>NetHookDump: LoadFromDirectory()
    loop For each .bin file
        NetHookDump->>NetHookItem: Create item
        NetHookItem->>NetHookItem: LoadFromFile()
    end
    NetHookDump-->>MainForm: Return items
    MainForm->>MainForm: RepopulateListBox()
    
    User->>MainForm: Select message
    MainForm->>TreeBuilder: BuildTree(item)
    TreeBuilder->>NetHookItem: ReadFile()
    NetHookItem-->>TreeBuilder: Return message data
    TreeBuilder->>TreeExplorer: Create tree nodes
    
    loop For each specialization
        TreeBuilder->>Specialization: ReadExtraObjects()
        Specialization-->>TreeBuilder: Return specialized objects
    end
    
    TreeBuilder-->>MainForm: Return completed tree
    MainForm->>MainForm: Display in TreeView
```

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:108-144]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs:14-37]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem_MessageReading.cs:14-161]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs:10-22]()

## Message Examination

### Message Structure Visualization

When a message is selected, its structure is displayed in a hierarchical tree view. The tree shows:
1. **Header**: Message header information
2. **Body**: Main message content
3. **Payload**: Additional data (if present)
4. **Specialized Sections**: Additional interpreted data for specific message types

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItemTreeBuilder.cs:22-63]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:413-435]()

### Data Interpretation Options

Right-clicking on data fields in the tree view provides context menus with various interpretation options:

| Data Type | Available Interpretations |
|-----------|---------------------------|
| Binary Data | Hexadecimal, ASCII, UTF-8, Binary KeyValues, LZMA KeyValues, Protobuf |
| Numbers | Raw value, Enum values, SteamID, GlobalID, IPv4 Address, Date/Time |
| SteamID | Steam2, Steam3 formats |
| String | Raw value, JSON Web Token (JWT) |

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:90-215]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:221-240]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:382-529]()

## Specialized Message Handling

NetHookAnalyzer2 includes several specialized parsers for specific message types:

```mermaid
flowchart LR
    subgraph "Message Specializations"
        direction TB
        
        ClientService["ClientServiceMethodSpecialization"]
        ClientServiceResponse["ClientServiceMethodResponseSpecialization"]
        RemoteSteamToSteam["RemoteClientSteamToSteamSpecialization"]
        RemoteBroadcast["RemoteClientSteamBroadcastSpecialization"]
        MultiPacket["MultiPacketSpecialization"]
        MMSLobby["MMSLobbyMessageSpecialization"]
        
        subgraph "Game Coordinator"
            GCGeneric["GCGenericSpecialization"]
            CSGO["CSGO Specializations"]
            Dota2["Dota2 Specializations"]
            TF2["TF2 Specializations"]
            Deadlock["Deadlock Specializations"]
            
            GCGeneric --> CSGO
            GCGeneric --> Dota2
            GCGeneric --> TF2
            GCGeneric --> Deadlock
        end
    end
    
    MessageTree["NetHookItemTreeBuilder"] --> ClientService
    MessageTree --> ClientServiceResponse
    MessageTree --> RemoteSteamToSteam
    MessageTree --> RemoteBroadcast
    MessageTree --> MultiPacket
    MessageTree --> MMSLobby
    MessageTree --> GCGeneric
```

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:34-65]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MultiPacketSpecialization.cs:1-55]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamBroadcastSpecialization.cs:1-61]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamToSteamSpecialization.cs:1-40]()

### Game-Specific Message Handling

NetHookAnalyzer2 includes specialized support for several Valve games via `GCGenericSpecialization`:

| Game | AppID | Specializations |
|------|-------|-----------------|
| Counter-Strike 2 | 730 | Cache Subscribed, Shared Objects (Single/Multiple) |
| Dota 2 | 570 | Cache Subscribed, Shared Objects (Single/Multiple) |
| Team Fortress 2 | 440 | Cache Subscribed, Shared Objects (Single/Multiple) |
| Deadlock | 1422450 | Cache Subscribed, Shared Objects (Single/Multiple) |

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/WellKnownAppIDs.cs:1-10]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:46-63]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeOverrides.cs:38-97]()

## Technical Details

### Message Format Parsing

NetHookAnalyzer2 parses messages by:
1. Reading the EMsg (message type) from the file using `NetHookItem.LoadFromFile`.
2. Deserializing the message header based on its type (protobuf or non-protobuf) in `NetHookItem.ReadFile`.
3. Deserializing the message body using the appropriate message class from SteamKit2 found via `MessageTypeFinder`.
4. Reading any additional payload data.
5. Building a tree structure from the deserialized message using `NetHookItemTreeBuilder`.

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem_MessageReading.cs:14-161]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeFinder.cs:9-135]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookItem.cs:38-73]()

### Message Type Detection

The application uses multiple approaches to determine the correct message type:
1. Checking the message type against a predefined mapping in `MessageTypeOverrides.BodyMap`.
2. Looking up the message type in the SteamKit2 assembly using `MessageTypeFinder.GetProtobufMessageBodyType`.
3. Trying to find a matching type by name convention.
4. Using specialized handlers for game coordinator messages (via `GCBodyMap` and `GetGCMessageBodyTypeCandidates`).
5. Falling back to generic protobuf field reading if no specific type is found.

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeFinder.cs:13-135]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MessageTypeOverrides.cs:14-82]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/EMsgExtensions.cs:14-60]()

### Special Data Handling

NetHookAnalyzer2 includes special handling for various data formats:

1. **LZMA Compression**: Detects and decompresses LZMA-encoded data using `LzmaUtil.HasLzmaHeader` and `LzmaUtil.TryDecompress`. This is used in the `TreeNodeObjectExplorer` to expand LZMA blobs.
2. **KeyValue Format**: Parses and displays Valve's KeyValue binary format, including VBKV headers used in Source 2.
3. **Protobuf Messages**: Interprets raw protobuf data when specific message types aren't available using `ProtoBufFieldReader`.
4. **JSON Web Tokens**: Parses and displays JWT structure using `JwtSecurityTokenHandler` in `DisplayDataAsJWT`.
5. **Encrypted Data**: Decrypts `CRemoteClient_SteamToSteam_Notification` messages using account auth secrets.
6. **GZip Compression**: Decompresses multi-message packets in `CMsgMulti` messages within `MultiPacketSpecialization`.

#### Account Auth Secret Tracking

The application automatically tracks account authentication secrets from `Credentials.GetAccountAuthSecret#1` responses. These secrets are stored in a static dictionary in `NetHookDump` and used to decrypt `CRemoteClient_SteamToSteam_Notification` messages, allowing inspection of encrypted remote client communication.

Sources:
- [SteamKit2/SteamKit2/Util/LzmaUtil.cs:1-126]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:143-215]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/TreeNodeObjectExplorer.cs:221-240]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/RemoteClientSteamToSteamSpecialization.cs:1-40]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MultiPacketSpecialization.cs:20-28]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/Specializations/MMSLobbyMessageSpecialization.cs:71-89]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs:18-54]()

### Real-time Monitoring

The application can watch for new dump files and automatically add them to the list:
1. Uses `FileSystemWatcher` to monitor the selected directory.
2. Processes new files as they are created using `AddItemFromFile`.
3. Updates the UI in real-time by repopulating the list box.
4. Optionally automatically selects newly added items if `automaticallySelectNewItemsToolStripMenuItem` is checked.

Sources:
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:288-392]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/MainForm.cs:438-462]()
- [Resources/NetHookAnalyzer2/NetHookAnalyzer2/NetHookDump.cs:36-57]()

---

# Page: ProtobufDumper

# ProtobufDumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/ProtobufDumper/ProtobufDumper.sln](Resources/ProtobufDumper/ProtobufDumper.sln)
- [Resources/ProtobufDumper/ProtobufDumper/Descriptor.cs](Resources/ProtobufDumper/ProtobufDumper/Descriptor.cs)
- [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs](Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs)
- [Resources/ProtobufDumper/ProtobufDumper/Program.cs](Resources/ProtobufDumper/ProtobufDumper/Program.cs)
- [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs](Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs)
- [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs](Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs)
- [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.csproj](Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.csproj)
- [Resources/ProtobufDumper/ProtobufDumper/Util.cs](Resources/ProtobufDumper/ProtobufDumper/Util.cs)
- [Resources/ProtobufGen/ProtobufGen.sln](Resources/ProtobufGen/ProtobufGen.sln)
- [Resources/ProtobufGen/gc.proto](Resources/ProtobufGen/gc.proto)
- [Resources/ProtobufGen/generate-all.ps1](Resources/ProtobufGen/generate-all.ps1)

</details>



ProtobufDumper is a utility tool within the SteamKit debugging ecosystem that extracts Protocol Buffer (protobuf) definitions from binary files. It is specifically designed for extracting the protobuf message schemas embedded in Steam client binaries, which are essential for understanding Steam's network protocol and maintaining the SteamKit library.

For information about capturing Steam network traffic, see [NetHook2](#7.1). For analyzing the captured traffic, see [NetHookAnalyzer2](#7.2).

## Purpose and Functionality

Protocol Buffers are Google's language-neutral, platform-neutral, extensible mechanism for serializing structured data. The Steam client extensively uses protobuf for its network communication. ProtobufDumper helps SteamKit developers and users by:

1.  Scanning binary files (like `Steam.exe`) for embedded protobuf descriptors.
2.  Validating these descriptors as legitimate protobuf definitions using the `FileDescriptorProto` structure.
3.  Analyzing dependencies between different protobuf messages.
4.  Generating properly formatted `.proto` files that can be used to compile message classes via tools like `ProtobufGen`.

This tool is crucial for keeping SteamKit's message definitions up-to-date with Steam's evolving protocol.

```mermaid
graph TD
    subgraph "ProtobufDumper Process"
        A["Binary File Input (Steam.exe)"] --> B["Scan for Protobuf Descriptors"]
        B --> C["Validate and Collect Candidates"]
        C --> D["Analyze Dependencies"]
        D --> E["Generate .proto Files"]
    end
```

Sources: [Resources/ProtobufDumper/ProtobufDumper/Program.cs:76-154](), [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:86-136]()

## Usage

ProtobufDumper is a command-line tool with the following syntax:

```bash
ProtobufDumper [options] <target files> [output directory]
```

### Command-line Options

-   `-v`: Display version information and exit. [Resources/ProtobufDumper/ProtobufDumper/Program.cs:28-33]()
-   `-dump`: Dump raw protobuf candidate buffers to `.dump` files (useful for debugging the extraction process). [Resources/ProtobufDumper/ProtobufDumper/Program.cs:41-41](), [Resources/ProtobufDumper/ProtobufDumper/Program.cs:108-126]()

### Arguments

-   `<target files>`: One or more binary files to scan (e.g., `Steam.exe`, `steamui.dll`). [Resources/ProtobufDumper/ProtobufDumper/Program.cs:46-60]()
-   `[output directory]`: Optional output directory. If not specified, a directory named after the first target file is created. [Resources/ProtobufDumper/ProtobufDumper/Program.cs:63-74]()

Sources: [Resources/ProtobufDumper/ProtobufDumper/Program.cs:11-74]()

## System Architecture

ProtobufDumper consists of several core components working together to extract and process protobuf definitions.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Code Entity Space"
        PRG["Program.cs"]
        SCAN["ExecutableScanner.cs"]
        COLL["ProtobufCollector.cs"]
        DUMP["ProtobufDumper.cs"]
        DESC["Descriptor.cs"]
        
        PRG -- "calls" --> SCAN
        SCAN -- "yields buffer to" --> COLL
        COLL -- "deserializes to" --> DESC
        PRG -- "passes Candidates to" --> DUMP
        DUMP -- "writes" --> PROTO[".proto files"]
    end
```

Sources: [Resources/ProtobufDumper/ProtobufDumper/Program.cs:76-145](), [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:15-67](), [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:24-56]()

### Core Components

| Component | Purpose | Key Functionality |
|-----------|---------|-------------------|
| `Program.cs` | Entry point and coordinator | Processes arguments, orchestrates the scanning and dumping workflow. [Resources/ProtobufDumper/ProtobufDumper/Program.cs:9-155]() |
| `ExecutableScanner` | Binary file scanner | Searches for protobuf descriptors using byte pattern matching and regex for filenames. [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:8-68]() |
| `ProtobufCollector` | Validation and collection | Attempts to deserialize candidate buffers into `FileDescriptorProto` objects. [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:9-97]() |
| `ProtobufDumper` | Analysis and generation | Analyzes dependencies between files and generates formatted `.proto` source text. [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:14-58]() |
| `Descriptor.cs` | Protobuf representation | Auto-generated C# classes representing the `google.protobuf` descriptor schema. [Resources/ProtobufDumper/ProtobufDumper/Descriptor.cs:9-91]() |
| `Util.cs` | Helper methods | Provides string escaping utilities for generating valid `.proto` literals. [Resources/ProtobufDumper/ProtobufDumper/Util.cs:5-52]() |

## Workflow Process

The following sequence diagram illustrates the detailed workflow of ProtobufDumper:

```mermaid
sequenceDiagram
    participant User
    participant Program
    participant Scanner as "ExecutableScanner"
    participant Collector as "ProtobufCollector"
    participant Dumper as "ProtobufDumper"
    
    User->>Program: Run with target file(s)
    Program->>Scanner: ScanFile(target)
    
    loop For each candidate in file
        Scanner->>Program: processCandidate(name, buffer)
        Program->>Collector: TryParseCandidate(buffer)
        alt Valid Candidate
            Collector-->>Program: Result = OK
            Note over Program,Collector: Add to collector.Candidates
        else Invalid
            Collector-->>Program: Result = Invalid
            Note over Program,Collector: Log error
        end
    end
    
    Program->>Dumper: Analyze()
    alt Dependencies Resolved
        Dumper-->>Program: true
        Program->>Dumper: DumpFiles()
        Dumper-->>Program: Output .proto files
        Program-->>User: Success
    else Missing Dependencies
        Dumper-->>Program: false
        Program-->>User: Error: Dump failed
    end
```

Sources: [Resources/ProtobufDumper/ProtobufDumper/Program.cs:76-154](), [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:24-56]()

## Key Processes in Detail

### Binary Scanning Process

The `ExecutableScanner` component uses pattern matching to find embedded protobuf descriptors:

1.  It iterates through the binary data looking for the `markerStart` byte (`0x0A`). [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:22-28]()
2.  It reads the expected length of the following string (the `.proto` filename). [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:35-35]()
3.  It validates the filename using a regular expression: `^[a-zA-Z_0-9\\/.]+\.proto$`. [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:10-11](), [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:51-56]()
4.  If a potential candidate is found, it extracts a `MemoryStream` and passes it to the `processCandidate` delegate. [Resources/ProtobufDumper/ProtobufDumper/ExecutableScanner.cs:58-63]()

### Candidate Validation

The `ProtobufCollector` attempts to parse each candidate:

1.  It uses `ConsumeOneMessage` to determine the size of the protobuf message in the stream. [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:31-31]()
2.  It looks for field number `1` (the `name` field in `FileDescriptorProto`). If it encounters this field a second time, it assumes it has hit the start of a subsequent message. [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:79-87]()
3.  The identified buffer is then deserialized using `Serializer.Deserialize<FileDescriptorProto>`. [Resources/ProtobufDumper/ProtobufDumper/ProtobufCollector.cs:42-42]()

### Dependency Analysis

The `ProtobufDumper.Analyze()` method builds a dependency graph:

1.  It maps all identified types (messages, enums, services, and extensions) to their respective `FileDescriptorProto`. [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:102-135]()
2.  It inspects the `dependency` list in each `FileDescriptorProto` to ensure all required files are present in the collection. [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:141-175]()
3.  It checks for undefined files and missing dependencies, returning `false` if the graph is incomplete. [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:182-212]()

### Proto File Generation

The `DumpFiles` method iterates through the collected descriptors and generates the `.proto` source. It handles:
-   `syntax = "proto2";` or `"proto3"`.
-   Package names and imports.
-   Message definitions including nested types and enums.
-   Service and Method definitions.
-   Field options (e.g., `[default = ...]`).

Sources: [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.cs:274-824]()

## Integration with SteamKit

ProtobufDumper is the first step in the protocol maintenance pipeline. Once `.proto` files are extracted, they are typically moved to the `Resources/Protobufs` directory and processed by `ProtobufGen` to update the SteamKit C# codebase.

```mermaid
graph LR
    subgraph "SteamKit Update Pipeline"
        BIN["Steam Binaries"] -- "ProtobufDumper" --> PROTO[".proto Files"]
        PROTO -- "ProtobufGen" --> CS["C# Generated Classes"]
        CS -- "Used by" --> SK2["SteamKit2.dll"]
    end
```

Sources: [Resources/ProtobufGen/generate-all.ps1:1-57]()

## Technical Requirements

-   **Target Framework**: .NET 10.0. [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.csproj:4-4]()
-   **Dependency**: `protobuf-net` (Version 3.2.56). [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.csproj:15-15]()

Sources: [Resources/ProtobufDumper/ProtobufDumper/ProtobufDumper.csproj]()

---

# Page: Code Generation Tools

# Code Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Resources/ProtobufGen/ProtobufGen/Program.cs](Resources/ProtobufGen/ProtobufGen/Program.cs)
- [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs](Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs)
- [Resources/ProtobufGen/protos.csv](Resources/ProtobufGen/protos.csv)
- [Resources/SteamLanguage/generate.bat](Resources/SteamLanguage/generate.bat)
- [Resources/SteamLanguage/generate.sh](Resources/SteamLanguage/generate.sh)
- [Resources/SteamLanguageParser/CodeGenerator.cs](Resources/SteamLanguageParser/CodeGenerator.cs)
- [Resources/SteamLanguageParser/Generator/CSharpGen.cs](Resources/SteamLanguageParser/Generator/CSharpGen.cs)
- [Resources/SteamLanguageParser/Parser/LanguageParser.cs](Resources/SteamLanguageParser/Parser/LanguageParser.cs)
- [Resources/SteamLanguageParser/Parser/SymbolLocator.cs](Resources/SteamLanguageParser/Parser/SymbolLocator.cs)
- [Resources/SteamLanguageParser/Parser/TokenAnalyzer.cs](Resources/SteamLanguageParser/Parser/TokenAnalyzer.cs)
- [Resources/SteamLanguageParser/Program.cs](Resources/SteamLanguageParser/Program.cs)
- [Samples/013_UnifiedMessages/Program.cs](Samples/013_UnifiedMessages/Program.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AccessTokenGenerateResult.cs](SteamKit2/SteamKit2/Steam/Authentication/AccessTokenGenerateResult.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs](SteamKit2/SteamKit2/Steam/Authentication/AuthSession.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/CredentialsAuthSession.cs](SteamKit2/SteamKit2/Steam/Authentication/CredentialsAuthSession.cs)
- [SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs](SteamKit2/SteamKit2/Steam/Authentication/SteamAuthentication.cs)

</details>



## Purpose and Scope

This page documents the code generation tools used to maintain SteamKit2's protocol definitions. These tools convert human-readable protocol specifications into C# code that implements message serialization, enumerations, and type definitions required for Steam network communication.

## Overview

SteamKit2 uses two primary code generation tools to maintain its protocol implementation:

| Tool | Input Format | Output | Purpose |
|------|-------------|--------|---------|
| **SteamLanguageParser** | `.steamd` files (custom DSL) | C# enums and message structures | Generates Steam protocol enumerations and legacy binary message serializers |
| **ProtobufGen** | `.proto` files (Protocol Buffers) | C# protobuf classes | Generates modern protobuf message classes using protobuf-net |

Both tools generate code into the `SteamKit2/SteamKit2/Base/Generated/` directory. The generated code is version-controlled to ensure consistent builds across different environments.

**Sources:** [Resources/SteamLanguageParser/Program.cs:22-62](), [Resources/ProtobufGen/protos.csv:1-100]()

## Code Generation Pipeline

The following diagram bridges the natural language concepts of "Protocol Definitions" to the code entities that process them.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        DEFS["Protocol Definitions"]
        SCHEMAS["Message Schemas"]
    end

    subgraph "Code Entity Space"
        subgraph "SteamLanguageParser [Project]"
            LP["LanguageParser.cs"]
            TA["TokenAnalyzer.cs"]
            CG["CodeGenerator.cs"]
            CSG["CSharpGen.cs"]
        end

        subgraph "ProtobufGen [Project]"
            PGP["Program.cs"]
            SKCG["SteamKitCSharpCodeGenerator.cs"]
        end

        subgraph "Output Files"
            SL["SteamLanguage.cs"]
            SLI["SteamLanguageInternal.cs"]
            PB_OUT["Generated Protobuf Classes"]
        end
    end

    DEFS -->|"TokenizeString()"| LP
    LP -->|"Analyze()"| TA
    TA -->|"EmitCode()"| CG
    CG -->|"EmitNode()"| CSG
    CSG -->|"Writes"| SL
    CSG -->|"Writes"| SLI

    SCHEMAS -->|"ParseFiles()"| PGP
    PGP -->|"Generate()"| SKCG
    SKCG -->|"Writes"| PB_OUT
```

**Sources:** [Resources/SteamLanguageParser/Program.cs:32-50](), [Resources/SteamLanguageParser/CodeGenerator.cs:133-154](), [Resources/ProtobufGen/ProtobufGen/Program.cs:57-83]()

## SteamLanguageParser

### Architecture and Implementation

`SteamLanguageParser` is a custom DSL compiler. It operates in three distinct phases: tokenization, AST analysis, and code generation.

1.  **Tokenization**: `LanguageParser.TokenizeString` uses a complex regular expression to convert `.steamd` files into a `Queue<Token>` [Resources/SteamLanguageParser/Parser/LanguageParser.cs:49-56]().
2.  **Analysis**: `TokenAnalyzer.Analyze` processes the tokens to build a tree of `Node` objects, including `ClassNode`, `EnumNode`, and `PropNode` [Resources/SteamLanguageParser/Parser/TokenAnalyzer.cs:50-167]().
3.  **Generation**: `CodeGenerator.EmitCode` coordinates with a language-specific generator (like `CSharpGen`) to produce the final source files [Resources/SteamLanguageParser/CodeGenerator.cs:133-154]().

### CSharpGen Implementation

The `CSharpGen` class implements `ICodeGen` and defines how Steam Language constructs map to C# [Resources/SteamLanguageParser/Generator/CSharpGen.cs:8-9]().

-   **Namespace Management**: `EmitNamespace` handles file headers, including `#pragma warning disable` for generated code [Resources/SteamLanguageParser/Generator/CSharpGen.cs:22-45]().
-   **Base Interfaces**: `EmitSerialBase` defines the core serialization interfaces like `ISteamSerializable`, `ISteamSerializableHeader`, and `ISteamSerializableMessage` [Resources/SteamLanguageParser/Generator/CSharpGen.cs:47-81]().
-   **Type Mapping**: It maintains a `readerTypeMap` to translate internal types to .NET `BinaryReader` methods (e.g., `uint` to `UInt32`) [Resources/SteamLanguageParser/Generator/CSharpGen.cs:10-20]().

### Serialization Logic

For each `ClassNode`, the generator produces `Serialize` and `Deserialize` methods. It uses `BinaryWriter` and `BinaryReader` to handle the binary layout defined in the `.steamd` files [Resources/SteamLanguageParser/Generator/CSharpGen.cs:187-188]().

**Sources:** [Resources/SteamLanguageParser/Generator/CSharpGen.cs:8-191](), [Resources/SteamLanguageParser/CodeGenerator.cs:133-154]()

## ProtobufGen

### Unified Message Support

`ProtobufGen` extends the standard `protobuf-net` generation to support Steam's **Unified Messages** RPC system. The `SteamKitCSharpCodeGenerator` class overrides default behavior to generate service classes [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:8-9]().

Key features of the generated unified services:
-   **Service Inheritance**: Services inherit from `SteamUnifiedMessages.UnifiedService` [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:38]().
-   **Response Handling**: `HandleResponseMsg` generates a `switch` statement to route responses to the correct `PostResponseMsg<T>` call based on the method name [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:51-75]().
-   **Notification Handling**: `HandleNotificationMsg` handles server-to-client notifications [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:82-106]().
-   **Async Methods**: Service methods return `AsyncJob<T>` for request-response pairs, or `void` for notifications [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:112-134]().

### Execution and Mapping

The tool uses `protos.csv` to map `.proto` files to specific C# output paths and namespaces within the `SteamKit2.Internal` or game-specific namespaces (e.g., `SteamKit2.GC.CSGO.Internal`) [Resources/ProtobufGen/protos.csv:1-87]().

```mermaid
flowchart LR
    subgraph "ProtobufGen Process"
        OPT["Options.cs"]
        PROG["Program.Run()"]
        SET["FileDescriptorSet"]
        GEN["SteamKitCSharpCodeGenerator"]
    end

    subgraph "Code Entity Mapping"
        SVC["ServiceDescriptorProto"]
        METH["MethodDescriptorProto"]
        UNIFIED["UnifiedService [Base Class]"]
        AJ["AsyncJob [Return Type]"]
    end

    OPT -->|"Configures"| PROG
    PROG -->|"Populates"| SET
    SET -->|"Input to"| GEN
    GEN -->|"Processes"| SVC
    SVC -->|"Contains"| METH
    METH -->|"Generates code using"| UNIFIED
    METH -->|"Generates code using"| AJ
```

**Sources:** [Resources/ProtobufGen/ProtobufGen/Program.cs:31-83](), [Resources/ProtobufGen/ProtobufGen/SteamKitCSharpCodeGenerator.cs:35-134]()

## Usage in Authentication

The generated code is heavily utilized by high-level handlers. For example, `SteamAuthentication` uses the generated `Internal.Authentication` service (from `steammessages_auth.steamclient.proto`) to perform login operations [SteamKit2/Steam/Authentication/SteamAuthentication.cs:10-20]().

-   **Service Creation**: Uses `unifiedMessages.CreateService<Internal.Authentication>()` [SteamKit2/Steam/Authentication/SteamAuthentication.cs:33]().
-   **Method Calls**: Calls generated methods like `AuthenticationService.GetPasswordRSAPublicKey(request)` which return generated response types [SteamKit2/Steam/Authentication/SteamAuthentication.cs:47-54]().

**Sources:** [SteamKit2/Steam/Authentication/SteamAuthentication.cs:10-55](), [Resources/ProtobufGen/protos.csv:11]()

---

# Page: Building and Contributing

# Building and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Directory.Build.props](Directory.Build.props)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



This page describes how to build SteamKit2 from source and how to contribute to its development. It covers the development environment setup, build process, testing, and contribution workflow. For information about using SteamKit2 in your project, see [Overview](#1).

## Prerequisites

### Required Software

To build and develop SteamKit2, you need:

- [.NET 10.0 SDK](https://dot.net/) or higher (specified in `global.json`)
- Git
- Visual Studio 2022 or another compatible IDE (optional, but recommended)

For NetHook2 development (Windows only):
- Visual Studio 2022 with C++ development workload
- vcpkg package manager (configured automatically via `SetupDependencies.ps1`)

Sources: [readme.md:37-41](), [global.json:1-7](), [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [.github/workflows/steamkit2-build.yaml:125-152]()

### Development Environment Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/SteamRE/SteamKit.git
   git submodule update --init --recursive
   ```

2. Open the solution in Visual Studio or use the dotnet CLI to build.

## Building SteamKit

SteamKit2 uses the .NET SDK tooling for building and packaging. The project structure follows standard .NET conventions.

```mermaid
graph TD
    subgraph "Build Process"
        Clone["Clone Repository"] --> Build["Build SteamKit2"]
        Build --> Test["Run Tests"]
        Test --> Package["Create NuGet Package"]
    end
```

### Building the Core Library

To build the SteamKit2 core library:

```bash
dotnet build --configuration Release SteamKit2/SteamKit2/SteamKit2.csproj
```

This will compile the library targeting both `.net8.0` and `.net10.0` (multi-targeted) and produce the binary outputs in the `bin` directory. The build also generates XML documentation files for API documentation.

Sources: [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [SteamKit2/SteamKit2/SteamKit2.csproj:21](), [.github/workflows/steamkit2-build.yaml:33-34]()

### Building the Tools

SteamKit includes several supporting tools:

- **SteamLanguageParser**: Generates code from Steam protocol definitions (`.steamd`)
- **ProtobufGen**: Generates C# code from protobuf definitions (`.proto`)
- **ProtobufDumper**: Extracts protobuf definitions from the Steam client
- **NetHookAnalyzer2**: Analyzes network traffic captured from the Steam client

To build these tools:

```bash
dotnet build Resources/SteamLanguageParser/SteamLanguageParser.csproj
dotnet build Resources/ProtobufGen/ProtobufGen.sln
dotnet build Resources/ProtobufDumper/ProtobufDumper.sln
dotnet build Resources/NetHookAnalyzer2/NetHookAnalyzer2.sln
```

Sources: [.github/workflows/steamkit2-build.yaml:36-43](), [.github/workflows/steamkit2-build.yaml:104-105]()

### Building NetHook2

**NetHook2 Build Architecture**

NetHook2 is a native C++ DLL that hooks into the Steam client to capture network traffic. It supports both 32-bit and 64-bit builds.

```mermaid
graph TB
    subgraph "Build Environment"
        VS["Visual Studio 2022"]
        MSBuild["MSBuild"]
        VCPKG["vcpkg<br/>Package Manager"]
    end
    
    subgraph "Dependencies Setup"
        SetupScript["SetupDependencies.ps1"]
        VCPKGCache["vcpkg-cache/<br/>Cached binaries"]
        VCPKGJson["vcpkg.json<br/>Dependency manifest"]
    end
    
    subgraph "Build Process"
        NH2Sln["NetHook2.sln"]
        Win32Build["Platform: Win32<br/>Configuration: Debug/Release"]
        x64Build["Platform: x64<br/>Configuration: Debug/Release"]
    end
    
    subgraph "Output Artifacts"
        Win32DLL["Win32/Release/NetHook2.dll"]
        x64DLL["x64/Release/NetHook2.dll"]
    end
    
    VS --> MSBuild
    VCPKG --> VCPKGCache
    VCPKGJson --> SetupScript
    SetupScript --> VCPKG
    
    MSBuild --> NH2Sln
    NH2Sln --> Win32Build --> Win32DLL
    NH2Sln --> x64Build --> x64DLL
```

**Build Steps**

1. Configure vcpkg dependencies:
   ```powershell
   pwsh -File Resources/NetHook2/SetupDependencies.ps1
   ```

2. Build for specific platform:
   ```bash
   msbuild /p:Configuration=Release /p:Platform=Win32 Resources/NetHook2/NetHook2.sln
   msbuild /p:Configuration=Release /p:Platform=x64 Resources/NetHook2/NetHook2.sln
   ```

The CI pipeline caches vcpkg binaries to improve build performance, keyed by platform and `vcpkg.json` hash.

Sources: [.github/workflows/steamkit2-build.yaml:116-160](), [.github/workflows/steamkit2-build.yaml:127-143](), [.github/workflows/steamkit2-build.yaml:148-152]()

### Running Tests

**Test Project Structure**

SteamKit2 uses `xunit.v3` for testing. The test project is configured as:

```
TargetFramework: net10.0
OutputType: Exe
IsTestProject: true
```

**Running Tests Locally**

To run the tests:

```bash
dotnet test SteamKit2/Tests/Tests.csproj
```

**Generating Test Coverage**

For test coverage reporting with `coverlet.msbuild`:

```bash
dotnet test SteamKit2/Tests/Tests.csproj \
  /p:CollectCoverage=true \
  /p:CoverletOutputFormat=lcov \
  /p:CoverletOutput='./Coverage/lcov.info' \
  /p:Include="[SteamKit2]SteamKit*" \
  /p:Exclude="[SteamKit2]SteamKit2*Internal*"
```

This excludes internal generated code from coverage metrics.

**Test Resources**

The test project includes:
- Embedded resources: `Files/*` (test data files)
- Binary packets: `Packets/*.bin` (copied to output for network message tests)

Sources: [SteamKit2/Tests/Tests.csproj:3-7](), [SteamKit2/Tests/Tests.csproj:24](), [SteamKit2/Tests/Tests.csproj:28-31](), [.github/workflows/steamkit2-build.yaml:48-58]()

## Project Structure

**Project Component Architecture**

The SteamKit repository contains the core library, test projects, and supporting tools:

```mermaid
graph TB
    subgraph "Core Projects"
        SK2["SteamKit2.csproj<br/>TargetFrameworks: net8.0;net10.0"]
        Tests["Tests.csproj<br/>TargetFramework: net10.0<br/>xunit.v3"]
        SK2 --> Tests
    end

    subgraph "Code Generation Tools"
        SLP["SteamLanguageParser.csproj<br/>Parses .steamd files"]
        PBG["ProtobufGen.csproj<br/>protobuf-net.Reflection"]
        PBD["ProtobufDumper<br/>Extracts schemas from binaries"]
        
        SLP --> SteamD[".steamd files"] --> GenCode["Generated/EMsg.cs<br/>Generated/Messages.cs"]
        PBG --> ProtoFiles[".proto files"] --> ProtoCSharp["Generated protobuf classes"]
        PBD --> ProtoFiles
        
        GenCode --> SK2
        ProtoCSharp --> SK2
    end

    subgraph "Analysis Tools"
        NH2["NetHook2.dll<br/>Native C++ DLL"]
        NHA2["NetHookAnalyzer2.exe<br/>WinForms GUI"]
        
        NH2 --> BinFiles[".bin packet dumps"]
        BinFiles --> NHA2
    end
    
    subgraph "Build Outputs"
        SK2 --> NuPkg["SteamKit2.{version}.nupkg<br/>NuGet Package"]
        Tests --> Coverage["lcov.info<br/>Test Coverage"]
        NH2 --> NH2Dll["NetHook2.dll<br/>Win32/x64"]
        NHA2 --> NHA2Exe["NetHookAnalyzer2.exe"]
    end
```

Sources: [SteamKit2/SteamKit2/SteamKit2.csproj:4](), [SteamKit2/Tests/Tests.csproj:4-6](), [Resources/SteamLanguageParser/SteamLanguageParser.csproj:4-5](), [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj:4-5](), [.github/workflows/steamkit2-build.yaml:33-46]()

## Contributing to SteamKit

### Contribution Workflow

```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHub
    participant M as Maintainer
    
    C->>C: Fork Repository
    C->>C: Create Branch
    C->>C: Make Changes
    C->>C: Run Tests
    C->>G: Create Pull Request
    G->>M: Notify of PR
    M->>G: Review Code
    alt Changes Needed
        M->>G: Request Changes
        G->>C: Notify of Requested Changes
        C->>C: Make Updates
        C->>G: Update PR
        G->>M: Notify of Updates
        M->>G: Re-review
    else Approved
        M->>G: Approve and Merge
        G->>C: Notify of Merge
    end
```

Sources: [.github/workflows/steamkit2-build.yaml]()

### Pull Request Process

**Contribution Checklist**

1. **Fork the Repository**: Create your own fork of the SteamKit repository.
2. **Create a Branch**: Create a feature branch for your changes.
3. **Make Changes**: 
   - Implement your changes following the existing coding style.
   - Update XML documentation comments for public APIs.
   - Ensure `Nullable` reference type annotations are correct [SteamKit2/SteamKit2/SteamKit2.csproj:16]().
4. **Test Your Changes**: 
   - Run `dotnet test` to ensure all tests pass.
   - Add new tests if adding functionality.
5. **Build Verification**:
   - Build succeeds on all target frameworks (`net8.0`, `net10.0`).
   - No new compiler warnings introduced (CI treats warnings as errors).
6. **Create a Pull Request**: Provide a clear description and reference any related issues.

**Quality Gates**

The CI pipeline enforces:
- Multi-platform builds (Windows, macOS Intel/ARM, Ubuntu x64/ARM).
- Both `Debug` and `Release` configurations must build.
- All tests must pass.
- `TreatWarningsAsErrors=true` in CI environment [Directory.Build.props:35]().
- Strong name signing validation [SteamKit2/SteamKit2/SteamKit2.csproj:5]().

Sources: [.github/workflows/steamkit2-build.yaml:15-68](), [Directory.Build.props:31-36](), [SteamKit2/SteamKit2/SteamKit2.csproj:5-16]()

### Continuous Integration and CD Pipeline

**CI/CD Workflow: `steamkit2-build.yaml`**

SteamKit uses GitHub Actions for continuous integration. For details, see [CI/CD Pipeline](#8.1).

**Sample Programs**

The repository includes a variety of sample programs in the `Samples/` directory to demonstrate library usage. For details, see [Sample Programs](#8.2).

## Release Process and Versioning

**Version Management**

SteamKit follows semantic versioning. Version information is centralized in `Directory.Build.props`:

| Property | Value | Description |
|----------|-------|-------------|
| `SteamKitBaseVersion` | `3.4.0` | Base semantic version |
| `SteamKitVersion` | `{base}-Alpha.{run}` or `{base}` | Full version with CI suffix |
| `AssemblyVersion` | `{base}` | Assembly version |
| `FileVersion` | `{base}` | File version |

The version is automatically suffixed with the `GITHUB_RUN_NUMBER` for CI builds.

Sources: [Directory.Build.props:3-13]()

**Release Workflow: `steamkit2-release.yaml`**

When a GitHub release is published, the automated workflow executes:

```mermaid
sequenceDiagram
    participant M as Maintainer
    participant GH as GitHub Release
    participant CI as GitHub Actions
    participant NG as NuGet.org
    participant GP as GitHub Packages
    
    M->>GH: Create Release (tag)
    GH->>CI: Trigger workflow
    CI->>CI: dotnet pack /p:Version={tag}
    CI->>GH: Upload as Release Asset
    CI->>NG: dotnet nuget push (NuGet Gallery)
    CI->>GP: dotnet nuget push (GitHub Packages)
```

Sources: [.github/workflows/steamkit2-release.yaml:1-46](), [SteamKit2/SteamKit2/SteamKit2.csproj:7-13]()

## Protocol Update Pipeline

**Automated Protobuf Updates**

SteamKit uses an automated workflow `update-protobufs.yaml` to pull the latest protocol definitions.

```mermaid
graph TB
    subgraph "Automation"
        Cron["Weekly Schedule"] --> UpdateScript["Resources/ProtobufGen/update.ps1"]
        UpdateScript --> Diff["Check for Changes"]
        Diff --> PR["Create Pull Request"]
        PR --> TriggerCI["Trigger Build Workflow"]
    end
```

Sources: [.github/workflows/update-protobufs.yaml:1-55]()

## Additional Resources

- **GitHub Repository**: [https://github.com/SteamRE/SteamKit](https://github.com/SteamRE/SteamKit)
- **Documentation**: XML documentation and the [wiki](https://github.com/SteamRE/SteamKit/wiki).
- **Discussions**: [GitHub Discussions](https://github.com/SteamRE/SteamKit/discussions) or IRC (#steamre on Libera.Chat).

Sources: [readme.md:25-27](), [readme.md:43-48]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/nethook.yml](.github/ISSUE_TEMPLATE/nethook.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/steamkit2-build.yaml](.github/workflows/steamkit2-build.yaml)
- [.github/workflows/steamkit2-release.yaml](.github/workflows/steamkit2-release.yaml)
- [.github/workflows/update-protobufs.yaml](.github/workflows/update-protobufs.yaml)
- [Samples/000_Authentication/Program.cs](Samples/000_Authentication/Program.cs)
- [Samples/001_AuthenticationWithQrCode/Program.cs](Samples/001_AuthenticationWithQrCode/Program.cs)
- [Samples/002_WebCookie/Program.cs](Samples/002_WebCookie/Program.cs)
- [global.json](global.json)
- [readme.md](readme.md)

</details>



The SteamKit2 project utilizes GitHub Actions to maintain high code quality, ensure multi-platform compatibility, and automate the distribution of NuGet packages and specialized tools. The pipeline is designed to handle the complexity of a library that must support various .NET runtimes while interacting with a frequently changing proprietary protocol.

### Pipeline Overview

The CI/CD infrastructure is divided into several specialized workflows that handle continuous integration, artifact generation, release management, and protocol synchronization.

| Workflow | Trigger | Primary Purpose |
| :--- | :--- | :--- |
| `CI/CD` | Push/PR to `master` | Build, Test, and Coverage across OS matrix. |
| `Publish Package Release` | GitHub Release | Deployment to NuGet Gallery and GitHub Packages. |
| `Update Protobufs` | Schedule (Weekly) | Automated synchronization with Steam protocol changes. |

Sources: [.github/workflows/steamkit2-build.yaml:1-9](), [.github/workflows/steamkit2-release.yaml:1-5](), [.github/workflows/update-protobufs.yaml:1-6]()

---

### 1. Build and Test Matrix

The core validation occurs in the `steamkit2` job within `.github/workflows/steamkit2-build.yaml`. It employs a strategy matrix to ensure the library remains functional across all supported developer environments.

#### Multi-Platform Matrix
The build runs on:
*   **Operating Systems**: `windows-latest`, `macos-latest`, `macos-14`, `ubuntu-latest`, `ubuntu-24.04-arm` [.github/workflows/steamkit2-build.yaml:19]().
*   **Configurations**: `Debug` and `Release` [.github/workflows/steamkit2-build.yaml:20]().

#### Data Flow: Build to Test
The workflow executes a sequence of `dotnet` commands to build the core library and its associated tooling before running the test suite.

```mermaid
graph TD
    subgraph "Build Phase"
        B1["dotnet build SteamKit2.csproj"]
        B2["dotnet build SteamLanguageParser.csproj"]
        B3["dotnet build ProtobufGen.sln"]
        B4["dotnet build Samples.sln"]
    end

    subgraph "Validation Phase"
        T1["dotnet test Tests.csproj"]
        C1["Coverlet (LCOV)"]
        CC["Codecov Upload"]
    end

    B1 --> T1
    T1 --> C1
    C1 --> CC
```
Sources: [.github/workflows/steamkit2-build.yaml:33-53](), [.github/workflows/steamkit2-build.yaml:60-67]()

#### Code Coverage Integration
Code coverage is collected during the `dotnet test` step using `Coverlet`.
*   **Format**: LCOV [.github/workflows/steamkit2-build.yaml:55]().
*   **Filters**: Includes `[SteamKit2]SteamKit*` while excluding internal namespaces `[SteamKit2]SteamKit2*Internal*` [.github/workflows/steamkit2-build.yaml:57-58]().
*   **Reporting**: Results are uploaded to Codecov only during `Debug` configuration builds to avoid redundant processing [.github/workflows/steamkit2-build.yaml:62-65]().

---

### 2. Artifact Generation and Releases

SteamKit2 produces several distinct artifacts. While the library is distributed via NuGet, native tools like `NetHook2` and GUI tools like `NetHookAnalyzer2` follow different paths.

#### NuGet Distribution
The `steamkit2-artifacts` job handles the creation of the `.nupkg` file.
*   **Development Builds**: Pushed to GitHub Packages on every push to master [.github/workflows/steamkit2-build.yaml:180-183]().
*   **Official Releases**: Triggered by a GitHub Release event, the `Publish Package Release` workflow packs the project using the release tag as the version and pushes to both **NuGet Gallery** and **GitHub Packages** [.github/workflows/steamkit2-release.yaml:26-45]().

#### Tooling Artifacts
*   **NetHookAnalyzer2**: Published as a self-contained `win-x64` single-file executable [.github/workflows/steamkit2-build.yaml:108]().
*   **NetHook2**: A native C++ component. It uses `vcpkg` for dependency management (cached via `actions/cache`) and `msbuild` for compilation across `Win32` and `x64` platforms [.github/workflows/steamkit2-build.yaml:122-152]().

```mermaid
graph LR
    subgraph "Release Workflow (steamkit2-release.yaml)"
        R1["Tag: v2.x.x"] --> R2["dotnet pack /p:Version=v2.x.x"]
        R2 --> R3["NuGet Gallery"]
        R2 --> R4["GitHub Packages"]
        R2 --> R5["GitHub Release Assets"]
    end

    subgraph "Tooling (steamkit2-build.yaml)"
        T1["NetHook2 (C++)"] --> T2["vcpkg cache"]
        T2 --> T3["MSBuild (x86/x64)"]
        T3 --> T4["Upload DLL Artifacts"]
    end
```
Sources: [.github/workflows/steamkit2-build.yaml:83-114](), [.github/workflows/steamkit2-build.yaml:139-159](), [.github/workflows/steamkit2-release.yaml:26-45]()

---

### 3. Automated Protobuf Updates

Because Steam's protocol evolves rapidly, the project maintains an automated workflow to keep message definitions synchronized.

#### Update Logic
1.  **Trigger**: Runs weekly via cron or manual dispatch [.github/workflows/update-protobufs.yaml:4-6]().
2.  **Execution**: Runs `Resources/ProtobufGen/update.ps1`, which typically pulls the latest `.proto` files from tracking repositories and regenerates C# code using `ProtobufGen` [.github/workflows/update-protobufs.yaml:28]().
3.  **PR Creation**: If changes are detected, the `peter-evans/create-pull-request` action creates a new PR on the `auto/protobufs` branch [.github/workflows/update-protobufs.yaml:42-47]().
4.  **CI Validation**: Upon PR creation, it programmatically triggers the `steamkit2-build.yaml` workflow to ensure the new protocol definitions do not break the build [.github/workflows/update-protobufs.yaml:50-55]().

Sources: [.github/workflows/update-protobufs.yaml:14-55]()

---

### 4. Dependency Management

The project uses `Dependabot` to maintain up-to-date dependencies for both the .NET environment and GitHub Actions.

*   **NuGet**: Monitored monthly for the core library and resource tools (`ProtobufGen`, `ProtobufDumper`) [.github/dependabot.yml:3-9]().
*   **GitHub Actions**: Monitored monthly, restricted to major version updates to maintain workflow stability [.github/dependabot.yml:18-24]().
*   **SDK Versioning**: The project enforces a specific .NET SDK version (`10.0.100`) via `global.json` to ensure build reproducibility across local and CI environments [global.json:1-7]().

Sources: [.github/dependabot.yml:1-25](), [global.json:1-7]()

---

# Page: Sample Programs

# Sample Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [Samples/000_Authentication/000_Authentication.csproj](Samples/000_Authentication/000_Authentication.csproj)
- [Samples/000_Authentication/Program.cs](Samples/000_Authentication/Program.cs)
- [Samples/001_AuthenticationWithQrCode/001_AuthenticationWithQrCode.csproj](Samples/001_AuthenticationWithQrCode/001_AuthenticationWithQrCode.csproj)
- [Samples/001_AuthenticationWithQrCode/Program.cs](Samples/001_AuthenticationWithQrCode/Program.cs)
- [Samples/002_WebCookie/002_WebCookie.csproj](Samples/002_WebCookie/002_WebCookie.csproj)
- [Samples/002_WebCookie/Program.cs](Samples/002_WebCookie/Program.cs)
- [Samples/003_ServerList/003_ServerList.csproj](Samples/003_ServerList/003_ServerList.csproj)
- [Samples/004_LegacyLogin/004_LegacyLogin.csproj](Samples/004_LegacyLogin/004_LegacyLogin.csproj)
- [Samples/005_LegacySteamGuard/005_LegacySteamGuard.csproj](Samples/005_LegacySteamGuard/005_LegacySteamGuard.csproj)
- [Samples/010_Extending/010_Extending.csproj](Samples/010_Extending/010_Extending.csproj)
- [Samples/011_DebugLog/011_DebugLog.csproj](Samples/011_DebugLog/011_DebugLog.csproj)
- [Samples/012_AsyncJobs/012_AsyncJobs.csproj](Samples/012_AsyncJobs/012_AsyncJobs.csproj)
- [Samples/013_UnifiedMessages/013_UnifiedMessages.csproj](Samples/013_UnifiedMessages/013_UnifiedMessages.csproj)
- [Samples/020_Friends/020_Friends.csproj](Samples/020_Friends/020_Friends.csproj)
- [Samples/999_TestBed/999_TestBed.csproj](Samples/999_TestBed/999_TestBed.csproj)
- [Samples/999_TestBed/Program.cs](Samples/999_TestBed/Program.cs)
- [Samples/Samples.sln](Samples/Samples.sln)
- [SteamKit2/SteamKit2.sln](SteamKit2/SteamKit2.sln)

</details>



The SteamKit2 repository includes a comprehensive suite of sample programs located in the `Samples/` directory. These projects demonstrate common integration patterns, ranging from basic authentication and connection management to advanced features like Unified Messages and Game Coordinator interactions.

### Running the Samples

The samples are organized as a single Visual Studio solution `Samples/Samples.sln` [Samples/Samples.sln:1-35](). Most samples are console applications targeting `.NET 10.0` [Samples/000_Authentication/000_Authentication.csproj:5](). To run a specific sample, you can use the `dotnet run` command from the project directory or set the project as the startup project in Visual Studio.

---

## Authentication Patterns

SteamKit2 supports multiple authentication flows, including modern credential-based login, QR code scanning, and legacy Steam Guard methods.

### Credential-based Authentication
The primary authentication sample `000_Authentication` demonstrates the modern flow using the `SteamClient.Authentication` handler.

1.  **Connection**: The `SteamClient` initiates a connection [Samples/000_Authentication/Program.cs:39]().
2.  **Session Initiation**: Upon connecting, `BeginAuthSessionViaCredentialsAsync` is called with `AuthSessionDetails` [Samples/000_Authentication/Program.cs:55-69]().
3.  **Polling**: The application polls for the result using `PollingWaitForResultAsync`, which handles user input via `UserConsoleAuthenticator` [Samples/000_Authentication/Program.cs:72]().
4.  **Logon**: Once a token is received, the `SteamUser` handler is used to perform the actual network logon [Samples/000_Authentication/Program.cs:84-89]().

### QR Code Authentication
The `001_AuthenticationWithQrCode` sample demonstrates how to log in without a password by scanning a QR code with the Steam Mobile App.

*   **Flow**: It uses `BeginAuthSessionViaQRAsync` [Samples/001_AuthenticationWithQrCode/Program.cs:40]().
*   **Challenge**: The `ChallengeURLChanged` callback is used to update the QR code display when Steam refreshes the challenge [Samples/001_AuthenticationWithQrCode/Program.cs:43-49]().
*   **Visualization**: It utilizes the `QRCoder` library to render the challenge URL as ASCII art in the console [Samples/001_AuthenticationWithQrCode/Program.cs:103-107]().

### Web Cookies
The `002_WebCookie` sample shows how to generate a `steamLoginSecure` cookie for use in web requests. It demonstrates generating a new access token from a refresh token using `GenerateAccessTokenForAppAsync` [Samples/002_WebCookie/Program.cs:106]().

**Authentication Data Flow**

```mermaid
graph TD
    subgraph "Application Space"
        User["User Credentials"]
        AuthDet["AuthSessionDetails"]
        UCAuth["UserConsoleAuthenticator"]
    end

    subgraph "SteamKit2 Core"
        SC["SteamClient"]
        AuthH["AuthenticationHandler"]
        AS["AuthSession"]
    end

    subgraph "Steam Network"
        Steam["Steam Servers"]
    end

    User --> AuthDet
    AuthDet --> AuthH
    AuthH -- "BeginAuthSessionViaCredentialsAsync" --> AS
    AS -- "PollingWaitForResultAsync" --> Steam
    Steam -- "Challenge/2FA" --> AS
    AS -- "Request Input" --> UCAuth
    UCAuth -- "Code/Input" --> AS
    AS -- "Success (AccessToken)" --> SC
    SC -- "SteamUser.LogOn" --> Steam
```
Sources: [Samples/000_Authentication/Program.cs:55-89](), [Samples/001_AuthenticationWithQrCode/Program.cs:40-65]()

---

## Messaging and Services

### Callback Management
All samples follow the `CallbackManager` pattern. This utility routes network events to local handler functions.

*   **Registration**: Callbacks are registered via `manager.Subscribe<T>(handler)` [Samples/000_Authentication/Program.cs:28-32]().
*   **Loop**: The main thread runs a loop calling `manager.RunWaitCallbacks()` to process the queue [Samples/000_Authentication/Program.cs:42-46]().

### Unified Messages
The `013_UnifiedMessages` sample demonstrates interacting with Steam's internal RPC-style services. It shows how to use the `SteamUnifiedMessages` handler to send service requests and receive protobuf-encoded responses.

### Async Jobs
Sample `012_AsyncJobs` highlights the `AsyncJob` pattern, which allows for a more modern `async/await` workflow when requesting data that requires a response from Steam, rather than relying solely on global callbacks.

---

## Advanced and Utility Samples

### Extending SteamKit2
The `010_Extending` sample demonstrates how developers can create custom `ClientMsgHandler` implementations to support messages not natively handled by SteamKit2.

### Server List and Debugging
*   **003_ServerList**: Shows how to retrieve and manage the list of Steam Content Servers (CMs) [Samples/003_ServerList/003_ServerList.csproj:8]().
*   **011_DebugLog**: Explains how to hook into the library's internal logging to diagnose connection issues.
*   **999_TestBed**: A utility project used by developers to capture network packets using `NetHookNetworkListener` for use in unit tests [Samples/999_TestBed/Program.cs:5-11]().

### Feature-Specific Samples
*   **020_Friends**: Demonstrates persona state updates, friend list retrieval, and chat messaging [Samples/020_Friends/020_Friends.csproj:8]().
*   **021_WebAPI**: Shows how to use the `WebAPI` utility class to call Steam's public HTTP interfaces.
*   **022_DotaMatchRequest**: An example of a Game Coordinator (GC) interaction, specifically requesting match details from the Dota 2 GC.

**Sample Code Entity Map**

| Sample Goal | Key Code Entities | Primary File |
| :--- | :--- | :--- |
| **Login** | `SteamClient`, `SteamUser`, `AuthSessionDetails` | [Samples/000_Authentication/Program.cs]() |
| **QR Login** | `QrAuthSession`, `BeginAuthSessionViaQRAsync` | [Samples/001_AuthenticationWithQrCode/Program.cs]() |
| **PICS/Apps** | `SteamApps`, `PICSRequest` | [Samples/999_TestBed/Program.cs]() |
| **Web Access** | `GenerateAccessTokenForAppAsync`, `steamLoginSecure` | [Samples/002_WebCookie/Program.cs]() |
| **Callbacks** | `CallbackManager`, `RunWaitCallbacks` | [Samples/000_Authentication/Program.cs]() |

---

## Infrastructure and Build

The samples are integrated into the repository's dependency management system. Dependabot is configured to monitor the `SteamKit2` project and related resources [ .github/dependabot.yml:1-10]().

The `SteamKit2.sln` includes the core library and the `SteamLanguageParser` [SteamKit2/SteamKit2.sln:17-19](), which are required for the samples to function. The samples reference the local SteamKit2 project to ensure they always run against the current source code [Samples/000_Authentication/000_Authentication.csproj:15]().

**Project Relationship Diagram**

```mermaid
graph LR
    subgraph "Samples Solution"
        Auth["000_Authentication"]
        QR["001_AuthenticationWithQrCode"]
        Friends["020_Friends"]
        TestBed["999_TestBed"]
    end

    subgraph "SteamKit2 Solution"
        SK2["SteamKit2.dll"]
        SLP["SteamLanguageParser"]
        Tests["Tests"]
    end

    Auth -- "ProjectReference" --> SK2
    QR -- "ProjectReference" --> SK2
    Friends -- "ProjectReference" --> SK2
    TestBed -- "ProjectReference" --> SK2
    SK2 -- "Uses" --> SLP
    Tests -- "Tests" --> SK2
```
Sources: [Samples/Samples.sln:6-35](), [SteamKit2/SteamKit2.sln:1-22](), [Samples/000_Authentication/000_Authentication.csproj:15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Resources/Misc/emsg_list_detailed.txt](Resources/Misc/emsg_list_detailed.txt)
- [Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj](Resources/ProtobufGen/ProtobufGen/ProtobufGen.csproj)
- [Resources/SteamLanguage/emsg.steamd](Resources/SteamLanguage/emsg.steamd)
- [Resources/SteamLanguage/enums.steamd](Resources/SteamLanguage/enums.steamd)
- [Resources/SteamLanguage/eresult.steamd](Resources/SteamLanguage/eresult.steamd)
- [Resources/SteamLanguage/gamecoordinator.steamd](Resources/SteamLanguage/gamecoordinator.steamd)
- [Resources/SteamLanguage/header.steamd](Resources/SteamLanguage/header.steamd)
- [Resources/SteamLanguage/netheader.steamd](Resources/SteamLanguage/netheader.steamd)
- [Resources/SteamLanguage/steammsg.steamd](Resources/SteamLanguage/steammsg.steamd)
- [Resources/SteamLanguageParser/SteamLanguageParser.csproj](Resources/SteamLanguageParser/SteamLanguageParser.csproj)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguage.cs)
- [SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs](SteamKit2/SteamKit2/Base/Generated/SteamLanguageInternal.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/TcpConnection.cs)
- [SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs](SteamKit2/SteamKit2/Networking/Steam3/UdpConnection.cs)
- [SteamKit2/SteamKit2/Properties/AssemblyInfo.cs](SteamKit2/SteamKit2/Properties/AssemblyInfo.cs)
- [SteamKit2/SteamKit2/Steam/CMClient.cs](SteamKit2/SteamKit2/Steam/CMClient.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs](SteamKit2/SteamKit2/Steam/SteamClient/AsyncJobManager.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs](SteamKit2/SteamKit2/Steam/SteamClient/Callbacks.cs)
- [SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs](SteamKit2/SteamKit2/Steam/SteamClient/SteamClient.cs)
- [SteamKit2/SteamKit2/SteamKit2.csproj](SteamKit2/SteamKit2/SteamKit2.csproj)
- [SteamKit2/SteamKit2/Types/DepotManifest.cs](SteamKit2/SteamKit2/Types/DepotManifest.cs)
- [SteamKit2/SteamKit2/Types/GameID.cs](SteamKit2/SteamKit2/Types/GameID.cs)
- [SteamKit2/SteamKit2/Types/GlobalID.cs](SteamKit2/SteamKit2/Types/GlobalID.cs)
- [SteamKit2/SteamKit2/Types/JobID.cs](SteamKit2/SteamKit2/Types/JobID.cs)
- [SteamKit2/SteamKit2/Types/Manifest.cs](SteamKit2/SteamKit2/Types/Manifest.cs)
- [SteamKit2/SteamKit2/Types/PubFile.cs](SteamKit2/SteamKit2/Types/PubFile.cs)
- [SteamKit2/SteamKit2/Types/SteamID.cs](SteamKit2/SteamKit2/Types/SteamID.cs)
- [SteamKit2/SteamKit2/Util/Utils.cs](SteamKit2/SteamKit2/Util/Utils.cs)
- [SteamKit2/SteamKit2/Util/ValueStopwatch.cs](SteamKit2/SteamKit2/Util/ValueStopwatch.cs)
- [SteamKit2/SteamKit2/changes.txt](SteamKit2/SteamKit2/changes.txt)
- [SteamKit2/Tests/AsyncJobFacts.cs](SteamKit2/Tests/AsyncJobFacts.cs)
- [SteamKit2/Tests/CryptoHelperFacts.cs](SteamKit2/Tests/CryptoHelperFacts.cs)
- [SteamKit2/Tests/DepotManifestFacts.cs](SteamKit2/Tests/DepotManifestFacts.cs)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_decrypted.manifest)
- [SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest](SteamKit2/Tests/Files/depot_440_1118032470228587934_v4.manifest)
- [SteamKit2/Tests/GameIDFacts.cs](SteamKit2/Tests/GameIDFacts.cs)
- [SteamKit2/Tests/Helpers/ConnectedSteamClient.cs](SteamKit2/Tests/Helpers/ConnectedSteamClient.cs)
- [SteamKit2/Tests/NetworkListenerFacts.cs](SteamKit2/Tests/NetworkListenerFacts.cs)
- [SteamKit2/Tests/SteamClientFacts.cs](SteamKit2/Tests/SteamClientFacts.cs)
- [SteamKit2/Tests/SteamIDFacts.cs](SteamKit2/Tests/SteamIDFacts.cs)
- [SteamKit2/Tests/Tests.csproj](SteamKit2/Tests/Tests.csproj)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout SteamKit2. It serves as a technical reference for onboarding engineers to understand how Steam's network concepts map to the library's implementation.

## Core Domain Terms

### EMsg (Steam Message)
The fundamental unit of communication in the Steam network. Every packet sent to or from Steam has an `EMsg` header value indicating its purpose.
*   **Implementation**: Defined as a large enum in [SteamKit2/Base/Generated/SteamLanguage.cs:12-103000]().
*   **Routing**: The `SteamClient` uses these values to dispatch messages to the appropriate `ClientMsgHandler` [SteamKit2/Steam/SteamClient/SteamClient.cs:173-185]().

### CM (Connection Manager)
A backend server in Valve's infrastructure that clients connect to. CMs act as gateways to the rest of the Steam network.
*   **Implementation**: Handled by the `CMClient` class [SteamKit2/Steam/CMClient.cs:23-24]().
*   **Discovery**: Managed via `SmartCMServerList` [SteamKit2/Steam/CMClient.cs:38-38]().

### Callback
A data structure representing an event or a response from the Steam network. Unlike standard C# events, SteamKit2 callbacks are queued and processed by the user.
*   **Queue**: Backed by a `BufferBlock<CallbackMsg>` in the `SteamClient` [SteamKit2/Steam/SteamClient/SteamClient.cs:31-31]().
*   **Retrieval**: Dequeued using `GetCallback` or `WaitForCallbackAsync` [SteamKit2/changes.txt:92-92]().

### AsyncJob
A pattern used for request-response operations where a client sends a message and expects a specific response identified by a `JobID`.
*   **Management**: Handled by `AsyncJobManager` [SteamKit2/Steam/SteamClient/SteamClient.cs:33-33]().
*   **Lifecycle**: Jobs are cancelled or failed instantly if the client disconnects [SteamKit2/changes.txt:44-45]().

---

## Technical Mapping: Network to Code

The following diagram illustrates how network-level concepts (Natural Language Space) map to specific classes and entities within the SteamKit2 codebase (Code Entity Space).

**Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Network Message"]
        B["Server Gateway"]
        C["User Event"]
        D["Request/Response Pair"]
    end

    subgraph "Code Entity Space"
        A1["EMsg (Enum)"]
        B1["CMClient (Class)"]
        C1["CallbackMsg (Class)"]
        D1["AsyncJob (Class)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.->|"Parsed by"| B1
    B1 -.->|"Produces"| C1
    B1 -.->|"Tracks via JobID"| D1
```
Sources: [SteamKit2/Base/Generated/SteamLanguage.cs:12-15](), [SteamKit2/Steam/CMClient.cs:23-35](), [SteamKit2/Steam/SteamClient/SteamClient.cs:31-33]().

---

## Protocol Concepts

### SteamLanguage (`.steamd`)
A domain-specific language used by SteamKit2 to define Steam's binary structures and enums. These files are parsed to generate C# code.
*   **Definitions**: Found in the `Resources/SteamLanguage/` directory (e.g., `emsg.steamd`, `enums.steamd`).
*   **Generator**: `SteamLanguageParser` project [Resources/SteamLanguageParser/SteamLanguageParser.csproj:1-10]().

### ProtobufWrapped
A specific `EMsg` type (value 2) indicating that the message body is a serialized Protocol Buffer rather than a legacy Steam binary structure.
*   **Definition**: [SteamKit2/Base/Generated/SteamLanguage.cs:16-16]().
*   **Usage**: Most modern Steam features (Unified Messages, modern LogOn) use this format.

### Unified Messages
A newer RPC-style interface provided by Steam using Protobufs. It allows calling "Service" methods (e.g., `Player.GetGameBadgeLevels`).
*   **Handler**: `SteamUnifiedMessages` [SteamKit2/Steam/SteamClient/SteamClient.cs:96-96]().
*   **Evolution**: In version 3.0.0, these became reflection-free for better performance [SteamKit2/changes.txt:105-112]().

---

## Data Flow Architecture

The following diagram shows the lifecycle of a message from the physical wire through the different connection types and into the application's callback queue.

**Message Processing Pipeline**
```mermaid
sequenceDiagram
    participant Net as "IConnection (TcpConnection/UdpConnection)"
    participant CM as "CMClient"
    participant SC as "SteamClient"
    participant Hand as "ClientMsgHandler (e.g. SteamUser)"
    participant Queue as "BufferBlock<CallbackMsg>"

    Net->>CM: Raw Bytes
    CM->>CM: Decrypt & Decompress (Multi)
    CM->>SC: Dispatch(IPacketMsg)
    SC->>Hand: HandleMsg(packet)
    Hand->>Queue: Post(Callback)
    Note over Queue: Application calls RunCallbacks()
```
Sources: [SteamKit2/Networking/Steam3/TcpConnection.cs:129-137](), [SteamKit2/Networking/Steam3/UdpConnection.cs:188-198](), [SteamKit2/Steam/CMClient.cs:151-155](), [SteamKit2/Steam/SteamClient/SteamClient.cs:83-101]().

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CellID** | A numerical ID representing a geographic "cell" for Steam's routing and CDN selection. | [SteamKit2/Steam/CMClient.cs:93-96]() |
| **Depot** | A logical grouping of files for a specific application/game. | [SteamKit2/Types/DepotManifest.cs:1-10]() |
| **Manifest** | A signed list of files and chunks that make up a specific version of a Depot. | [SteamKit2/Types/Manifest.cs:1-5]() |
| **SessionID** | A volatile ID assigned by the CM upon successful LogOn. | [SteamKit2/Steam/CMClient.cs:99-103]() |
| **Universe** | The Steam environment (Public, Beta, Internal, Dev). | [Resources/SteamLanguage/enums.steamd:2-10]() |
| **SmartCMServerList** | A self-updating list of CM endpoints with quality tracking. | [SteamKit2/Steam/CMClient.cs:38-38]() |
| **VDF / KeyValue** | Valve's proprietary text/binary format for hierarchical data. | [SteamKit2/changes.txt:8-8]() |

Sources: [SteamKit2/Steam/CMClient.cs:38-103](), [Resources/SteamLanguage/enums.steamd:2-10](), [SteamKit2/changes.txt:8-92]().