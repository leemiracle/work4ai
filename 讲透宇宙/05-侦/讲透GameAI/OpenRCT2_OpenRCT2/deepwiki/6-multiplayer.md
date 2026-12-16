<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 6 Multiplayer · fetched 2026-11-12 -->

# Multiplayer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- debian/changelog
- distribution/linux/openrct2.appdata.xml
- distribution/macos/Info.plist
- distribution/readme.txt
- readme.md
- scripts/setenv
- src/openrct2-android/app/build.gradle
- src/openrct2/Version.h
- src/openrct2/network/NetworkBase.cpp

</details>



OpenRCT2's multiplayer system enables cooperative gameplay where multiple players can collaboratively build and manage theme parks in real-time. The system implements a client-server architecture that synchronizes game state, manages player permissions, and handles network communication between participants.

For detailed information about the underlying network protocols and connection management, see [Network System](#6.1). For specifics on how game state is kept synchronized between clients, see [Game Synchronization](#6.2).

## Architecture Overview

OpenRCT2's multiplayer implementation follows a dedicated server model where one instance acts as the authoritative host while others connect as clients. The server maintains the canonical game state and coordinates all player actions.

### Client-Server Communication Flow

```mermaid
flowchart TD
    subgraph "Client Side"
        ClientApp["OpenRCT2 Client"]
        ClientConn["NetworkConnection"]
        ClientHandlers["Client Command Handlers"]
    end
    
    subgraph "Server Side"
        ServerApp["OpenRCT2 Server"]
        ServerConn["NetworkConnection"]
        ServerHandlers["Server Command Handlers"]
        GameState["GameState_t"]
    end
    
    subgraph "Network Layer"
        TCP["TCP Socket Connection"]
    end
    
    ClientApp --> ClientConn
    ClientConn --> TCP
    TCP --> ServerConn
    ServerConn --> ServerApp
    
    ClientHandlers --> ClientConn
    ServerHandlers --> ServerConn
    
    ServerApp --> GameState
    GameState --> ServerHandlers
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:254-419]()

### Core Network Architecture

The multiplayer system is built around the `NetworkBase` class, which serves as the central coordinator for all networking functionality. This class manages both client and server modes within the same codebase.

```mermaid
flowchart TB
    subgraph "OpenRCT2 Context"
        Context["OpenRCT2::Context"]
        GameState["GameState_t"]
    end
    
    subgraph "Network System"
        NetworkBase["NetworkBase"]
        NetworkConnection["NetworkConnection"]
        NetworkPlayer["NetworkPlayer"]
        NetworkGroup["NetworkGroup"]
        NetworkUser["NetworkUser"]
    end
    
    subgraph "Communication"
        NetworkPacket["NetworkPacket"]
        NetworkCommand["NetworkCommand enum"]
        CommandHandlers["Command Handler Maps"]
    end
    
    subgraph "Infrastructure"
        TcpSocket["ITcpSocket"]
        NetworkKey["NetworkKey"]
        UserManager["NetworkUserManager"]
    end
    
    Context --> NetworkBase
    NetworkBase --> GameState
    NetworkBase --> NetworkConnection
    NetworkBase --> NetworkPlayer
    NetworkBase --> NetworkGroup
    
    NetworkConnection --> TcpSocket
    NetworkConnection --> NetworkPacket
    
    NetworkBase --> CommandHandlers
    CommandHandlers --> NetworkCommand
    
    NetworkBase --> UserManager
    UserManager --> NetworkUser
    NetworkPlayer --> NetworkGroup
    NetworkBase --> NetworkKey
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:123-151]()

## Core Components

### NetworkBase Class

The `NetworkBase` class inherits from `OpenRCT2::System` and serves as the primary interface for all multiplayer functionality. It maintains separate command handler maps for client and server operations:

- **Client handlers**: Process incoming commands from the server
- **Server handlers**: Process incoming commands from connected clients
- **Connection management**: Maintains lists of active client connections
- **Game state coordination**: Synchronizes game state between participants

The class supports three primary modes defined by the `mode` member variable:
- `NETWORK_MODE_NONE`: No networking active
- `NETWORK_MODE_CLIENT`: Connected to a server
- `NETWORK_MODE_SERVER`: Hosting other clients

**Sources:** [src/openrct2/network/NetworkBase.cpp:115-155](), [src/openrct2/network/NetworkBase.cpp:421-428]()

### Network Commands and Communication

The system uses a command-based protocol where all communication is structured as discrete `NetworkCommand` enums. Each command type has corresponding handler functions on both client and server sides.

```mermaid
flowchart LR
    subgraph "Client Commands"
        ClientAuth["AUTH"]
        ClientMap["MAP"]
        ClientChat["CHAT"]
        ClientGameAction["GAME_ACTION"]
        ClientTick["TICK"]
        ClientPlayerList["PLAYERLIST"]
    end
    
    subgraph "Server Commands"
        ServerAuth["AUTH"]
        ServerChat["CHAT"]
        ServerGameAction["GAME_ACTION"]
        ServerPing["PING"]
        ServerGameInfo["GAMEINFO"]
        ServerMapRequest["MAP_REQUEST"]
    end
    
    subgraph "Bidirectional"
        AuthFlow["Authentication"]
        GameActions["Game Actions"]
        ChatMessages["Chat Messages"]
    end
    
    ClientAuth --> AuthFlow
    ServerAuth --> AuthFlow
    
    ClientGameAction --> GameActions
    ServerGameAction --> GameActions
    
    ClientChat --> ChatMessages
    ServerChat --> ChatMessages
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:123-151]()

### Player and Permission Management

The multiplayer system implements a sophisticated permission model through `NetworkGroup` and `NetworkPlayer` objects:

- **NetworkPlayer**: Represents an individual connected client with associated metadata
- **NetworkGroup**: Defines permission sets that control what actions players can perform
- **NetworkUser**: Persistent user data stored server-side for authentication and group assignment

The system includes three default groups:
1. **Admin** (ID 0): Full permissions for all actions
2. **Spectator** (ID 1): Limited to chat only
3. **User** (ID 2): Most permissions except administrative functions

**Sources:** [src/openrct2/network/NetworkBase.cpp:1044-1075](), [src/openrct2/network/NetworkBase.cpp:982-1002]()

## Network Communication Protocol

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant KeySystem as "Crypto Key System"
    
    Client->>Server: TOKEN command
    Server->>Client: Request authentication
    Client->>KeySystem: Load/Generate private key
    KeySystem-->>Client: Private key ready
    Client->>Server: AUTH command with public key
    Server->>Server: Validate key and assign group
    Server->>Client: Authentication result
    
    alt Authentication Success
        Server->>Client: MAP command (game data)
        Server->>Client: PLAYERLIST command
        Client->>Server: Ready for game commands
    else Authentication Failure
        Server->>Client: Disconnect with reason
    end
```

**Sources:** [src/openrct2/network/NetworkBase.cpp:288-351](), [src/openrct2/network/NetworkBase.cpp:143-151]()

### Game State Synchronization

The server maintains authoritative game state and broadcasts updates to all connected clients. Key synchronization mechanisms include:

- **Tick-based updates**: Server sends `TICK` commands with current game state
- **Action validation**: All player actions are validated server-side before application
- **Desync detection**: Clients report checksums to detect state divergence
- **State snapshots**: Server can send complete game state for resynchronization

**Sources:** [src/openrct2/network/NetworkBase.cpp:804-835](), [src/openrct2/network/NetworkBase.cpp:842-869]()

## Integration with Game Systems

The multiplayer system integrates deeply with OpenRCT2's core game systems:

### Game Action System

All player-initiated actions (building rides, hiring staff, etc.) flow through the network layer when in multiplayer mode. The server validates each action before applying it to the authoritative game state.

### Entity Management

The system synchronizes all game entities (guests, staff, vehicles) across clients using checksums and periodic state updates. Entity tweening is applied only to on-screen entities for performance optimization.

### UI Coordination

Windows and UI elements are synchronized to show consistent information across clients. The system handles window management for multiplayer-specific interfaces like player lists and chat.

**Sources:** [src/openrct2/network/NetworkBase.cpp:201-218](), [src/openrct2/network/NetworkBase.cpp:785-802]()

---

