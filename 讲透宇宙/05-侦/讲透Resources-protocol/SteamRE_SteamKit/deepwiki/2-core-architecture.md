<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 2 Core Architecture · fetched 2026-11-16 -->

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

