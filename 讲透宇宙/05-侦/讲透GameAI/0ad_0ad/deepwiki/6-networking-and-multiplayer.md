<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 6 Networking and Multiplayer · fetched 2026-11-12 -->

# Networking and Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/public/gui/common/network.js
- binaries/data/mods/public/gui/gamesetup_mp/gamesetup_mp.js
- binaries/data/mods/public/gui/gamesetup_mp/gamesetup_mp.xml
- binaries/data/mods/public/gui/lobby/lobby.js
- binaries/data/mods/public/gui/lobby/lobby.xml
- source/lobby/IXmppClient.h
- source/lobby/StanzaExtensions.cpp
- source/lobby/StanzaExtensions.h
- source/lobby/XmppClient.cpp
- source/lobby/XmppClient.h
- source/lobby/glooxwrapper/glooxwrapper.cpp
- source/lobby/glooxwrapper/glooxwrapper.h
- source/lobby/scripting/JSInterface_Lobby.cpp
- source/lobby/scripting/JSInterface_Lobby.h
- source/network/FSM.h
- source/network/NetClient.cpp
- source/network/NetClient.h
- source/network/NetHost.cpp
- source/network/NetHost.h
- source/network/NetMessage.cpp
- source/network/NetMessage.h
- source/network/NetMessages.h
- source/network/NetServer.cpp
- source/network/NetServer.h
- source/network/NetSession.cpp
- source/network/NetSession.h
- source/network/StunClient.cpp
- source/network/StunClient.h
- source/network/scripting/JSInterface_Network.cpp
- source/network/scripting/JSInterface_Network.h
- source/network/tests/test_FSM.h
- source/network/tests/test_Net.h

</details>



This page describes the networking architecture of 0 A.D., which enables players to play together over a network connection. The page covers the client-server model, network protocol, state synchronization, lobby integration, and NAT traversal features. For information about AI components that control computer players, see [AI System](#7).

## Overview of the Multiplayer Architecture

0 A.D. uses a deterministic lockstep client-server architecture for multiplayer games. One player acts as both a client and the host (server), while other players connect as clients. The server coordinates game state synchronization between all clients through a turn-based command system.

The networking system provides several key capabilities:
- Client-server connection establishment and management
- Lobby integration through XMPP for game discovery
- Turn-based command synchronization
- Player join/rejoin handling
- NAT traversal for connecting through firewalls

```mermaid
graph TD
    subgraph "Client Side"
        CNetClient["CNetClient"]
        CNetClientSession["CNetClientSession"]
        NetClientFSM["Client FSM"]
        ClientTurnManager["CNetClientTurnManager"]
    end
    
    subgraph "Server Side"
        CNetServer["CNetServer"]
        CNetServerWorker["CNetServerWorker"]
        CNetServerSession["CNetServerSession"]
        NetServerFSM["Server FSM"]
        ServerTurnManager["CNetServerTurnManager"]
    end
    
    subgraph "Shared Components"
        ENet["ENet Library"]
        NetMessages["Network Messages"]
        SimulationCommands["Simulation Commands"]
    end
    
    CNetClient --> CNetClientSession
    CNetClientSession --> NetClientFSM
    CNetClient --> ClientTurnManager
    ClientTurnManager --> SimulationCommands
    
    CNetServer --> CNetServerWorker
    CNetServerWorker --> CNetServerSession
    CNetServerSession --> NetServerFSM
    CNetServerWorker --> ServerTurnManager
    ServerTurnManager --> SimulationCommands
    
    CNetClient <--> ENet
    CNetServerWorker <--> ENet
    
    CNetClientSession --> NetMessages
    CNetServerSession --> NetMessages
    
    XmppClient["XmppClient (Lobby)"] --> CNetClient
    XmppClient --> CNetServer
```

Sources:
- [source/network/NetClient.h]()
- [source/network/NetServer.h]()
- [source/network/NetMessages.h]()
- [source/network/NetSession.h]()

## Network Protocol and Message Flow

0 A.D. networking is built on top of ENet, a reliable UDP networking library. The protocol defines various message types and a state machine to handle the connection lifecycle.

### Protocol Constants

The network protocol uses specific constants for identification and versioning:

| Constant | Value | Purpose |
|----------|-------|---------|
| PS_PROTOCOL_MAGIC | 0x5073013f | Server identification magic number |
| PS_PROTOCOL_MAGIC_RESPONSE | 0x50630121 | Client response magic number |
| PS_PROTOCOL_VERSION | 0x01010018 | Protocol version number |
| PS_DEFAULT_PORT | 0x5073 (20595) | Default network port |

### Message Types

The protocol defines various message types for different phases of the connection:

```mermaid
classDiagram
    class NetMessageType {
        <<enumeration>>
        NMT_CONNECT_COMPLETE
        NMT_CONNECTION_LOST
        NMT_SERVER_HANDSHAKE
        NMT_CLIENT_HANDSHAKE
        NMT_SERVER_HANDSHAKE_RESPONSE
        NMT_AUTHENTICATE
        NMT_AUTHENTICATE_RESULT
        NMT_CHAT
        NMT_READY
        NMT_GAME_SETUP
        NMT_PLAYER_ASSIGNMENT
        NMT_LOADED_GAME
        NMT_GAME_START
        NMT_SIMULATION_COMMAND
        NMT_SYNC_CHECK
        NMT_SYNC_ERROR
        NMT_END_COMMAND_BATCH
        NMT_REJOINED
    }
    
    class CNetMessage {
        +NetMessageType m_Type
        +u8* Serialize(u8* pBuffer)
        +const u8* Deserialize(const u8* pStart, const u8* pEnd)
        +size_t GetSerializedLength()
        +CStr ToString()
    }
    
    class CNetMessageFactory {
        +CNetMessage* CreateMessage(const void* pData, size_t dataSize, const ScriptInterface& scriptInterface)
    }
    
    CNetMessage <|-- CChatMessage
    CNetMessage <|-- CReadyMessage
    CNetMessage <|-- CGameSetupMessage
    CNetMessage <|-- CAuthenticateMessage
    CNetMessage <|-- CSimulationMessage
```

Sources:
- [source/network/NetMessages.h:29-93]()
- [source/network/NetMessage.cpp:28-228]()
- [source/network/NetMessage.h]()

### Connection Sequence

The connection between a client and server follows a specific sequence:

```mermaid
sequenceDiagram
    participant Client as CNetClient
    participant Server as CNetServer
    
    Client->>Server: Connect
    Server->>Client: NMT_SERVER_HANDSHAKE
    Client->>Server: NMT_CLIENT_HANDSHAKE
    Server->>Client: NMT_SERVER_HANDSHAKE_RESPONSE
    
    alt Using Lobby Authentication
        Server->>Client: NMT_AUTHENTICATE (request)
        XmppClient->>XmppClient: Lobby Authentication
        Client->>Server: NMT_AUTHENTICATE
    else Direct Connection
        Client->>Server: NMT_AUTHENTICATE
    end
    
    Server->>Client: NMT_AUTHENTICATE_RESULT
    Server->>Client: NMT_PLAYER_ASSIGNMENT
    
    loop Pregame Setup
        Client->>Server: NMT_READY / NMT_GAME_SETUP / NMT_CHAT
        Server->>Client: NMT_PLAYER_ASSIGNMENT / NMT_CHAT
    end
    
    Server->>Client: NMT_GAME_START
    Client->>Server: NMT_LOADED_GAME
    
    loop Game Play
        Client->>Server: NMT_SIMULATION_COMMAND
        Server->>Client: NMT_SIMULATION_COMMAND (forwarded to all)
        Server->>Client: NMT_END_COMMAND_BATCH
    end
```

Sources:
- [source/network/NetClient.cpp:66-124]()
- [source/network/NetServer.cpp:644-680]()

## Client-Side Architecture

The client-side networking code centers around the `CNetClient` class, which manages the connection to the server and coordinates with the game simulation.

### Client State Machine

The client uses a finite state machine (FSM) to manage different states during the connection lifecycle:

```mermaid
stateDiagram-v2
    [*] --> NCS_UNCONNECTED
    NCS_UNCONNECTED --> NCS_CONNECT: Connect
    NCS_CONNECT --> NCS_HANDSHAKE: ServerHandshake
    NCS_HANDSHAKE --> NCS_AUTHENTICATE: HandshakeResponse
    NCS_AUTHENTICATE --> NCS_PREGAME: Authenticate
    NCS_PREGAME --> NCS_LOADING: GameStart
    NCS_LOADING --> NCS_INGAME: LoadedGame
    NCS_PREGAME --> NCS_JOIN_SYNCING: JoinSyncStart
    NCS_JOIN_SYNCING --> NCS_INGAME: LoadedGame
    
    NCS_PREGAME --> NCS_UNCONNECTED: Disconnect
    NCS_LOADING --> NCS_UNCONNECTED: Disconnect
    NCS_INGAME --> NCS_UNCONNECTED: Disconnect
    NCS_JOIN_SYNCING --> NCS_UNCONNECTED: Disconnect
```

The client state machine transitions are defined in the `CNetClient` constructor and processed by the `CFsm` template class.

Sources:
- [source/network/NetClient.cpp:54-123]()
- [source/network/NetClient.h:40-50]()
- [source/network/FSM.h:66-207]()

### Key Client Classes

- **CNetClient**: Main interface for client networking, handles messages and coordinates with the game
- **CNetClientSession**: Manages the ENet connection and low-level network communication
- **CNetClientTurnManager**: Handles turn-based command synchronization with the server

```mermaid
classDiagram
    class CNetClient {
        -CNetClientSession* m_Session
        -CNetClientTurnManager* m_ClientTurnManager
        -PlayerAssignmentMap m_PlayerAssignments
        +bool SendMessage(const CNetMessage* message)
        +void HandleConnect()
        +void HandleDisconnect(u32 reason)
        +bool HandleMessage(CNetMessage* message)
        +void LoadFinished()
    }
    
    class CNetClientSession {
        -ENetHost* m_Host
        -ENetPeer* m_Server
        -CNetFileTransferer m_FileTransferer
        +bool Connect(const CStr& server, const u16 port, ENetHost* enetClient)
        +void RunNetLoop(CNetClientSession* session)
        +bool SendMessage(const CNetMessage* message)
        +u32 GetLastReceivedTime()
        +u32 GetMeanRTT()
    }
    
    class CFsm~CNetClient~ {
        -unsigned int m_CurrState
        +bool Update(unsigned int eventType, void* pEventData)
        +void AddTransition(unsigned int state, unsigned int eventType, unsigned int nextState)
    }
    
    CNetClient --> CNetClientSession: owns
    CNetClient --> "1" CFsm~CNetClient~: inherits
```

Sources:
- [source/network/NetClient.cpp:53-297]()
- [source/network/NetSession.cpp:34-88]()

## Server-Side Architecture

The server-side networking code is centered around the `CNetServer` and `CNetServerWorker` classes. The server runs in a separate thread to avoid blocking the game when processing network events.

### Server State Machine

The server also uses a finite state machine to track its state:

```mermaid
stateDiagram-v2
    [*] --> SERVER_STATE_UNCONNECTED
    SERVER_STATE_UNCONNECTED --> SERVER_STATE_PREGAME: Setup Connection
    SERVER_STATE_PREGAME --> SERVER_STATE_LOADING: Start Game
    SERVER_STATE_LOADING --> SERVER_STATE_INGAME: All Clients Loaded
    SERVER_STATE_INGAME --> SERVER_STATE_POSTGAME: Game End
    
    state "Each Client Session" as clientSession {
        [*] --> NSS_HANDSHAKE
        NSS_HANDSHAKE --> NSS_AUTHENTICATE: Client Handshake
        NSS_AUTHENTICATE --> NSS_PREGAME: Authenticate
        NSS_PREGAME --> NSS_INGAME: Loaded Game
        NSS_AUTHENTICATE --> NSS_JOIN_SYNCING: Join Sync Start
        NSS_JOIN_SYNCING --> NSS_INGAME: Loaded Game
    }
```

Sources:
- [source/network/NetServer.h:46-66]()
- [source/network/NetServer.h:71-98]()
- [source/network/NetServer.cpp:644-680]()

### Key Server Classes

- **CNetServer**: Main interface for server networking, exposed to the game
- **CNetServerWorker**: Runs in a separate thread to handle network operations
- **CNetServerSession**: Represents a connection to a client
- **CNetServerTurnManager**: Manages turn-based command synchronization between clients

```mermaid
classDiagram
    class CNetServer {
        -CNetServerWorker* m_Worker
        -bool m_UseSTUN
        -CStr m_Password
        +bool SetupConnection(const u16 port)
        +void StartGame()
        +void SetTurnLength(u32 msecs)
        +void OnLobbyAuth(const CStr& name, const CStr& token)
    }
    
    class CNetServerWorker {
        -ENetHost* m_Host
        -std::vector<CNetServerSession*> m_Sessions
        -PlayerAssignmentMap m_PlayerAssignments
        -CNetServerTurnManager* m_ServerTurnManager
        +bool SendMessage(ENetPeer* peer, const CNetMessage* message)
        +bool Broadcast(const CNetMessage* message, const std::vector<NetServerSessionState>& targetStates)
        -void Run()
        -bool RunStep()
    }
    
    class CNetServerSession {
        -CNetServerWorker& m_Server
        -ENetPeer* m_Peer
        -CNetFileTransferer m_FileTransferer
        +void Disconnect(NetDisconnectReason reason)
        +bool SendMessage(const CNetMessage* message)
        +u32 GetLastReceivedTime()
        +u32 GetMeanRTT()
    }
    
    CNetServer --> "1" CNetServerWorker: owns
    CNetServerWorker --> "*" CNetServerSession: owns
```

Sources:
- [source/network/NetServer.cpp:53-346]()
- [source/network/NetServer.cpp:98-345]()
- [source/network/NetSession.cpp:233-280]()

## Turn-Based Synchronization

0 A.D. uses a turn-based synchronization system to maintain consistent game state across all clients. Each game turn, clients send their commands to the server, which batches them and distributes them to all clients.

### Command Flow

Commands flow from clients to the server and back to all clients in a deterministic order:

```mermaid
sequenceDiagram
    participant Client1 as Client 1
    participant Client2 as Client 2
    participant Server as Server
    
    Client1->>Server: Simulation Command (Turn N)
    Client2->>Server: Simulation Command (Turn N)
    
    Server->>Client1: Forward Command from Client 2
    Server->>Client2: Forward Command from Client 1
    
    Server->>Client1: NMT_END_COMMAND_BATCH (Turn N)
    Server->>Client2: NMT_END_COMMAND_BATCH (Turn N)
    
    Note over Client1,Client2: Both clients execute Turn N with identical commands
    
    Client1->>Server: NMT_SYNC_CHECK (Turn N)
    Client2->>Server: NMT_SYNC_CHECK (Turn N)
    
    Note over Server: Verify sync checksums match
```

If the checksums don't match, the game detects an out-of-sync condition and reports the error.

Sources:
- [source/network/NetServer.cpp:1159-1178]()
- [source/network/NetMessages.h:225-236]()

## Lobby Integration with XMPP

0 A.D. integrates with an XMPP (Extensible Messaging and Presence Protocol) server for lobby functionality, allowing players to find and join games without knowing the host's IP address.

### Lobby Architecture

```mermaid
graph TD
    subgraph "Game Client"
        XmppClient["XmppClient"]
        LobbyGUI["Lobby GUI"]
        NetClient["CNetClient"]
    end
    
    subgraph "XMPP Server"
        XMPPServices["XMPP Services"]
        MUCRoom["Multi-User Chat Room"]
        GameListService["Game List Service"]
        LobbyAuth["Lobby Authentication"]
    end
    
    XmppClient <--> XMPPServices
    XmppClient <--> MUCRoom
    XmppClient <--> GameListService
    XmppClient <--> LobbyAuth
    
    LobbyGUI <--> XmppClient
    NetClient <--> XmppClient: "Connection Data"
```

Sources:
- [source/lobby/XmppClient.cpp:78-173]()
- [source/lobby/XmppClient.cpp:458-477]()
- [source/lobby/XmppClient.cpp:512-521]()

### Game Registration and Discovery

When a player hosts a game, it's registered with the XMPP server:

```mermaid
sequenceDiagram
    participant Host as Host Client
    participant XmppClient as XmppClient
    participant XMPPServer as XMPP Server
    participant JoiningClient as Joining Client
    
    Host->>XmppClient: SendIqRegisterGame()
    XmppClient->>XMPPServer: Register Game IQ
    
    JoiningClient->>XMPPServer: Request Game List
    XMPPServer->>JoiningClient: Game List with Host Info
    
    JoiningClient->>XmppClient: SendIqGetConnectionData()
    XmppClient->>Host: Request Connection Data
    Host->>JoiningClient: Connection Data (IP, Port)
    
    JoiningClient->>Host: Direct Connection
```

Sources:
- [source/lobby/XmppClient.cpp:422-459]()
- [source/lobby/XmppClient.cpp:382-382]()
- [source/network/NetClient.cpp:174-203]()

## NAT Traversal

0 A.D. implements NAT traversal using STUN (Session Traversal Utilities for NAT) to help players connect through firewalls and NAT devices.

### STUN Process

```mermaid
sequenceDiagram
    participant Client as Client
    participant StunServer as STUN Server
    participant Host as Host
    participant XmppServer as XMPP Server
    
    Client->>StunServer: Find Public IP Request
    StunServer->>Client: Public IP Response (Client's public IP:port)
    
    Client->>XmppServer: Send STUN Endpoint to Host
    XmppServer->>Host: Forward STUN Endpoint
    
    Client->>Host: Send Hole-Punching Messages
    Host->>Client: Accept Connection
```

Sources:
- [source/network/NetClient.cpp:229-286]()
- [source/network/StunClient.cpp]()

## Error Handling and Reconnection

The networking system includes mechanisms for handling disconnections, timeouts, and allowing players to rejoin games in progress.

### Timeout Detection

Both client and server monitor connection health:

```mermaid
graph TD
    subgraph "Client Monitoring"
        CheckServerConnection["CheckServerConnection()"]
        BadRTTWarning["Display Server Latency Warning"]
        TimeoutWarning["Display Server Timeout Warning"]
    end
    
    subgraph "Server Monitoring"
        CheckClientConnections["CheckClientConnections()"]
        ReportBadClient["Notify Other Clients"]
        DisconnectClient["Disconnect Timed-Out Client"]
    end
    
    CheckServerConnection -->|"RTT > NETWORK_BAD_PING"| BadRTTWarning
    CheckServerConnection -->|"lastReceived > NETWORK_WARNING_TIMEOUT"| TimeoutWarning
    
    CheckClientConnections -->|"RTT > NETWORK_BAD_PING"| ReportBadClient
    CheckClientConnections -->|"lastReceived > NETWORK_WARNING_TIMEOUT"| ReportBadClient
```

Sources:
- [source/network/NetClient.cpp:322-361]()
- [source/network/NetServer.cpp:562-613]()
- [binaries/data/mods/public/gui/common/network.js:15-37]()

### Rejoining Games

Players can rejoin games after disconnecting:

```mermaid
sequenceDiagram
    participant DisconnectedClient as Disconnected Client
    participant Server as Server
    participant ExistingClient as Existing Client
    
    DisconnectedClient->>Server: NMT_AUTHENTICATE (with same name)
    Server->>DisconnectedClient: NMT_AUTHENTICATE_RESULT (ARC_OK_REJOINING)
    
    Server->>ExistingClient: Request Game State
    ExistingClient->>Server: Serialized Game State
    
    Server->>DisconnectedClient: NMT_JOIN_SYNC_START
    Server->>DisconnectedClient: Serialized Game State
    
    DisconnectedClient->>DisconnectedClient: Deserialize State
    DisconnectedClient->>Server: NMT_LOADED_GAME
    
    DisconnectedClient->>Server: NMT_REJOINED
    Server->>ExistingClient: Forward NMT_REJOINED
```

Sources:
- [source/network/NetServer.cpp:1125-1157]()
- [source/network/NetClient.cpp:556-586]()
- [source/network/NetClient.cpp:491-496]()

## Conclusion

The networking architecture of 0 A.D. provides a robust foundation for multiplayer gameplay through:

1. A client-server model where one player hosts and others connect
2. State machines to manage the connection lifecycle
3. Turn-based command synchronization for deterministic gameplay
4. XMPP integration for lobby and game discovery
5. NAT traversal to handle connections through firewalls
6. Error detection and handling for network issues
7. Support for players to rejoin games in progress

The system is designed to maintain game state consistency across all clients while handling the challenges of network latency, packet loss, and player disconnections.

Sources:
- [source/network/NetClient.h]()
- [source/network/NetServer.h]()
- [source/network/NetSession.h]()
- [source/network/NetMessages.h]()

---

