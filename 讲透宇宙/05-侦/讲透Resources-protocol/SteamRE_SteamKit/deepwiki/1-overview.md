<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 1 Overview · fetched 2026-11-16 -->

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

