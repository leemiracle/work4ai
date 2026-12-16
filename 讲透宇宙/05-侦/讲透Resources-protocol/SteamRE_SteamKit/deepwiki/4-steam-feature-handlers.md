<!-- source: DeepWiki mcp.deepwiki.com · repo SteamRE/SteamKit · page 4 Steam Feature Handlers · fetched 2026-11-16 -->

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

