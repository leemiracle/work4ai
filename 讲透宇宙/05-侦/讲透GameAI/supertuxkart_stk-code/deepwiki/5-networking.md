<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · page 5 Networking · fetched 2026-11-12 -->

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/network/event.cpp
- src/network/event.hpp
- src/network/game_setup.cpp
- src/network/game_setup.hpp
- src/network/protocols/client_lobby.cpp
- src/network/protocols/client_lobby.hpp
- src/network/protocols/connect_to_peer.cpp
- src/network/protocols/connect_to_peer.hpp
- src/network/protocols/connect_to_server.cpp
- src/network/protocols/connect_to_server.hpp
- src/network/protocols/lobby_protocol.cpp
- src/network/protocols/lobby_protocol.hpp
- src/network/protocols/server_lobby.cpp
- src/network/protocols/server_lobby.hpp
- src/network/stk_host.cpp
- src/network/stk_host.hpp
- src/network/stk_peer.cpp
- src/network/stk_peer.hpp

</details>



The networking system in SuperTuxKart enables multiplayer gameplay both over LAN and the internet. This document explains the core networking architecture, connection establishment process, and synchronization mechanisms used to facilitate online racing.

For information about the race management and game modes, see [Race and Game Modes](#3.2). For user interface components related to networking, see [User Interface](#4).

## Network Architecture Overview

SuperTuxKart uses a client-server architecture for multiplayer. One instance runs as a server (either a dedicated server or a player's instance), while others connect as clients. The system implements various techniques for NAT traversal to work across different network configurations.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Core Layer"
        STKHost["STKHost"]
        Network["Network"]
        Event["Event"]
        STKPeer["STKPeer"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol"]
        LobbyProtocol["LobbyProtocol"]
        ServerLobby["ServerLobby"]
        ClientLobby["ClientLobby"]
        GameProtocol["GameProtocol"]
        GameEventsProtocol["GameEventsProtocol"]
    end
    
    subgraph "Connection Management"
        ConnectToServer["ConnectToServer"]
        ConnectToPeer["ConnectToPeer"]
    end
    
    subgraph "Game State"
        GameSetup["GameSetup"]
        RaceEventManager["RaceEventManager"]
    end
    
    STKHost --> Network
    STKHost --> STKPeer
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
    Protocol <|-- GameProtocol
    Protocol <|-- GameEventsProtocol
    ServerLobby --> GameSetup
    ClientLobby --> GameSetup
    ConnectToServer --> STKHost
    ConnectToPeer --> STKHost
    Event --> STKPeer
    GameProtocol --> RaceEventManager
    GameEventsProtocol --> RaceEventManager
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

## Core Network Components

### STKHost

`STKHost` is the central component that manages all network communications. It is the main interface between the game and the network layer.

Responsibilities:
- Managing connections to peers
- Sending and receiving network packets
- Handling network events
- Address discovery through STUN for NAT traversal
- Supporting both IPv4 and IPv6 connections

```mermaid
classDiagram
    class STKHost {
        -Network* m_network
        -std::map<ENetPeer*, std::shared_ptr<STKPeer>> m_peers
        -std::unique_ptr<SocketAddress> m_public_address
        -std::string m_public_ipv6_address
        +static get() STKHost*
        +sendPacketToAllPeers(NetworkString*, bool)
        +getPeerCount() unsigned
        +findPeerByHostId(uint32_t) std::shared_ptr<STKPeer>
        +startListening()
        +setPublicAddress(short family)
    }
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/stk_host.cpp]()

### STKPeer

The `STKPeer` class represents a remote player in the network:

```mermaid
classDiagram
    class STKPeer {
        -ENetPeer* m_enet_peer
        -std::vector<std::shared_ptr<NetworkPlayerProfile>> m_players
        -std::unique_ptr<Crypto> m_crypto
        -std::atomic_bool m_validated
        -std::atomic_bool m_waiting_for_game
        -std::atomic_bool m_spectator
        +sendPacket(NetworkString*, bool, bool)
        +isConnected() bool
        +disconnect()
        +kick()
        +getPing() uint32_t
        +setValidated(bool)
        +setCrypto(std::unique_ptr<Crypto>&&)
    }
```

Sources:
- [src/network/stk_peer.hpp]()
- [src/network/stk_peer.cpp]()

### Event System

The `Event` class encapsulates network events such as connections, disconnections, and messages:

```mermaid
classDiagram
    class Event {
        -NetworkString* m_data
        -EVENT_TYPE m_type
        -std::shared_ptr<STKPeer> m_peer
        -uint64_t m_arrival_time
        +getType() EVENT_TYPE
        +getPeerSP() std::shared_ptr<STKPeer>
        +data() NetworkString&
        +isSynchronous() bool
    }
    
    class EVENT_TYPE {
        <<enumeration>>
        EVENT_TYPE_CONNECTED
        EVENT_TYPE_DISCONNECTED
        EVENT_TYPE_MESSAGE
    }
```

Sources:
- [src/network/event.hpp]()
- [src/network/event.cpp]()

## Protocol System

SuperTuxKart networking uses a protocol-based architecture to handle different aspects of network communication.

### Protocol Hierarchy

```mermaid
classDiagram
    class Protocol {
        +getProtocolID() uint32_t
        +notifyEvent(Event*) bool
        +notifyEventAsynchronous(Event*) bool
        +update(int ticks)
        +asynchronousUpdate()
    }
    
    class LobbyProtocol {
        +enum LE_CONNECTION_REQUESTED
        +enum LE_CONNECTION_ACCEPTED
        +enum LE_LOAD_WORLD
        +setup()
        +loadWorld()
        +configRemoteKart()
    }
    
    class ServerLobby {
        -enum ServerState
        -std::atomic<ServerState> m_state
        -std::weak_ptr<STKPeer> m_server_owner
        +connectionRequested(Event*)
        +startSelection()
        +updatePlayerList()
    }
    
    class ClientLobby {
        -enum ClientState
        -std::atomic<ClientState> m_state
        -bool m_spectator
        +connectionAccepted(Event*)
        +startSelection(Event*)
        +finishedLoadingWorld()
    }
    
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
```

Sources:
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

### Server Lobby State Machine

The `ServerLobby` manages the server-side game session through a state machine:

```mermaid
stateDiagram-v2
    [*] --> SET_PUBLIC_ADDRESS: Initialize
    SET_PUBLIC_ADDRESS --> REGISTER_SELF_ADDRESS: If WAN game
    SET_PUBLIC_ADDRESS --> WAITING_FOR_START_GAME: If LAN game
    REGISTER_SELF_ADDRESS --> WAITING_FOR_START_GAME: Server registered
    WAITING_FOR_START_GAME --> SELECTING: Start race command
    SELECTING --> LOAD_WORLD: All players voted
    LOAD_WORLD --> WAIT_FOR_WORLD_LOADED: Loading
    WAIT_FOR_WORLD_LOADED --> WAIT_FOR_RACE_STARTED: All loaded
    WAIT_FOR_RACE_STARTED --> RACING: All started
    RACING --> RESULT_DISPLAY: Race finished
    RESULT_DISPLAY --> WAITING_FOR_START_GAME: Back to lobby
```

Sources:
- [src/network/protocols/server_lobby.cpp:104-138]() (State machine documentation)
- [src/network/protocols/server_lobby.hpp:55-68]() (ServerState enum)

### Client Lobby State Machine

The `ClientLobby` manages the client-side game session:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initialize
    NONE --> LINKED: ENet connection established
    LINKED --> REQUESTING_CONNECTION: Request connection
    REQUESTING_CONNECTION --> CONNECTED: Connection accepted
    CONNECTED --> SELECTING_ASSETS: Start kart selection
    SELECTING_ASSETS --> RACING: Server starts race
    RACING --> RACE_FINISHED: Race ends
    RACE_FINISHED --> DONE: Send results to server
    DONE --> EXITING: Terminate
```

Sources:
- [src/network/protocols/client_lobby.cpp:100-116]() (State machine documentation)
- [src/network/protocols/client_lobby.hpp:83-94]() (ClientState enum)

## Connection Establishment Process

SuperTuxKart implements a sophisticated connection process that works even when clients and servers are behind NAT routers:

```mermaid
sequenceDiagram
    participant Client
    participant STKServer as "STK Addons Server"
    participant Server
    
    Client->>STKServer: Get server list (get-all)
    STKServer-->>Client: Server list with IPs/ports
    
    Client->>STKServer: Register connection request (join-server-key)
    Note right of Client: Client generates AES key/IV
    STKServer-->>Client: Connection registered
    
    Server->>STKServer: Poll connection requests
    STKServer-->>Server: Client connection request with client info
    
    Server->>Client: NAT punch through ("aloha-stk" packet)
    Note right of Client: Client can detect correct server IP/port
    
    Client->>Server: ENet connection request
    Server-->>Client: Connection accepted (LE_CONNECTION_ACCEPTED)
    
    Note over Client,Server: Connection established
```

Sources:
- [src/network/stk_host.cpp:100-187]() (Connection documentation)
- [src/network/protocols/connect_to_server.cpp]()
- [src/network/protocols/connect_to_peer.cpp]()

### NAT Traversal Techniques

The network system uses several techniques to establish connections through NAT:

1. **STUN Protocol** - Discovers the public IP/port of clients and servers
2. **Central Server Mediation** - STK addons server facilitates connections
3. **NAT Punch-through** - Special "aloha-stk" packet helps clients find the correct server port
4. **Connection Interception** - The client intercepts packets to detect the correct server address

Sources:
- [src/network/stk_host.cpp:397-630]() (STUN implementation)
- [src/network/protocols/connect_to_server.cpp:397-434]() (interceptCallback method)

## Game Setup and Synchronization

### GameSetup

The `GameSetup` class manages data about the game session:

```mermaid
classDiagram
    class GameSetup {
        -std::vector<std::string> m_tracks
        -unsigned m_laps
        -bool m_reverse
        -std::atomic_bool m_is_grand_prix
        -int m_extra_server_info
        +setRace(const PeerVote&)
        +loadWorld()
        +sortPlayersForGame()
        +isGrandPrix() bool
        +addServerInfo(NetworkString*)
    }
```

Sources:
- [src/network/game_setup.hpp]()
- [src/network/game_setup.cpp]()

### World Loading and Synchronization

When a game session starts, the following sequence occurs:

1. Server collects votes for track/settings
2. Server sends `LE_LOAD_WORLD` to all clients
3. Clients configure remote karts and load the world
4. Clients send `LE_CLIENT_LOADED_WORLD` when ready
5. Server waits for all clients to be ready
6. Server starts the race with `LE_START_RACE`
7. Game protocols synchronize race events

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Kart Selection Phase
    Client->>Server: Send track/settings votes
    Server->>Client: LE_LOAD_WORLD with game parameters
    
    Note over Client: Configure remote karts
    Note over Client: Load world
    
    Client->>Server: LE_CLIENT_LOADED_WORLD
    Note over Server: Wait for all clients
    
    Server->>Client: LE_START_RACE
    
    Note over Server,Client: Racing Phase (GameProtocol active)
    Client->>Server: Player inputs
    Server->>Client: Authoritative game state
```

Sources:
- [src/network/protocols/lobby_protocol.cpp:74-163]() (loadWorld implementation)
- [src/network/protocols/server_lobby.cpp:952-962]() (checkPeersReady implementation)

## Protocol Messages

The network system uses a defined set of message types for communication:

| Message Type | Description |
|--------------|-------------|
| LE_CONNECTION_REQUESTED | Client requests connection to server |
| LE_CONNECTION_ACCEPTED | Server accepts client connection |
| LE_CONNECTION_REFUSED | Server refuses client connection |
| LE_SERVER_INFO | Server information (game mode, difficulty, etc.) |
| LE_LOAD_WORLD | Command to load the world with parameters |
| LE_CLIENT_LOADED_WORLD | Client notifies server that world is loaded |
| LE_START_RACE | Server commands clients to start race |
| LE_RACE_FINISHED | Race has finished, display results |
| LE_KART_SELECTION | Player selected kart info |
| LE_VOTE | Track/settings vote |
| LE_CHAT | Chat message |
| LE_LIVE_JOIN | Client requests to join ongoing race |

Sources:
- [src/network/protocols/lobby_protocol.hpp:49-84]() (LE_ enum values)

## Spectator Mode and Live Join

The networking system supports spectator mode and live joining:

- Spectators can watch ongoing races without participating
- Players can join an ongoing race if server enables live joining
- Late-joining players are properly synchronized with the game state

Sources:
- [src/network/protocols/client_lobby.cpp:342-362]() (addAllPlayers with spectator handling)
- [src/network/protocols/server_lobby.hpp:297-304]() (Live join methods)

## Security Features

SuperTuxKart's networking implements several security features:

- **AES Encryption** - Secures sensitive data during transmission
- **Server Validation** - Through the STK addons server
- **Player Authentication** - For online accounts
- **Kick/Ban System** - Servers can remove problematic players
- **Connection Validation** - Prevents unauthorized clients

Sources:
- [src/network/stk_peer.cpp:190-193]() (setCrypto method)
- [src/network/protocols/connect_to_server.cpp:539-570]() (finalizeConnectionRequest with encryption)
- [src/network/protocols/server_lobby.cpp:583-593]() (kickHost method)

## Networking Use Cases

### Dedicated Server

A server can run in dedicated mode (headless):
- No graphics or input required
- Can be configured via server configuration files
- Supports all game modes
- Can run as a ranked server (submitting results to STK addons server)

### LAN Play

For local network play:
- No internet connection required
- Server discovery via broadcast
- Direct connection between clients and server
- No account authentication needed

### Online Play

For internet multiplayer:
- NAT traversal to connect through routers
- Server registration with STK addons server
- Ranked mode for tracking player statistics
- Chat, voting, and player management features

Sources:
- [src/network/stk_host.cpp:258-304]() (STKHost constructor with server/client setup)
- [src/network/protocols/server_lobby.cpp:173-180]() (Server ranking implementation)

## Networking

# Networking

The networking system in SuperTuxKart enables multiplayer gameplay both over LAN and the internet. This document explains the core networking architecture, connection establishment process, and synchronization mechanisms used to facilitate online racing.

For information about the race management and game modes, see [Race and Game Modes](#3.2). For user interface components related to networking, see [User Interface](#4).

## Network Architecture Overview

SuperTuxKart uses a client-server architecture for multiplayer. One instance runs as a server (either a dedicated server or a player's instance), while others connect as clients. The system implements various techniques for NAT traversal to work across different network configurations.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Core Layer"
        STKHost["STKHost"]
        Network["Network"]
        Event["Event"]
        STKPeer["STKPeer"]
    end
    
    subgraph "Protocol Layer"
        Protocol["Protocol"]
        LobbyProtocol["LobbyProtocol"]
        ServerLobby["ServerLobby"]
        ClientLobby["ClientLobby"]
        GameProtocol["GameProtocol"]
        GameEventsProtocol["GameEventsProtocol"]
    end
    
    subgraph "Connection Management"
        ConnectToServer["ConnectToServer"]
        ConnectToPeer["ConnectToPeer"]
    end
    
    subgraph "Game State"
        GameSetup["GameSetup"]
        RaceEventManager["RaceEventManager"]
    end
    
    STKHost --> Network
    STKHost --> STKPeer
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
    Protocol <|-- GameProtocol
    Protocol <|-- GameEventsProtocol
    ServerLobby --> GameSetup
    ClientLobby --> GameSetup
    ConnectToServer --> STKHost
    ConnectToPeer --> STKHost
    Event --> STKPeer
    GameProtocol --> RaceEventManager
    GameEventsProtocol --> RaceEventManager
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

## Core Network Components

### STKHost

`STKHost` is the central component that manages all network communications. It is the main interface between the game and the network layer.

Responsibilities:
- Managing connections to peers
- Sending and receiving network packets
- Handling network events
- Address discovery through STUN for NAT traversal
- Supporting both IPv4 and IPv6 connections

```mermaid
classDiagram
    class STKHost {
        -Network* m_network
        -std::map<ENetPeer*, std::shared_ptr<STKPeer>> m_peers
        -std::unique_ptr<SocketAddress> m_public_address
        -std::string m_public_ipv6_address
        +static get() STKHost*
        +sendPacketToAllPeers(NetworkString*, bool)
        +getPeerCount() unsigned
        +findPeerByHostId(uint32_t) std::shared_ptr<STKPeer>
        +startListening()
        +setPublicAddress(short family)
    }
```

Sources:
- [src/network/stk_host.hpp]()
- [src/network/stk_host.cpp]()

### STKPeer

The `STKPeer` class represents a remote player in the network:

```mermaid
classDiagram
    class STKPeer {
        -ENetPeer* m_enet_peer
        -std::vector<std::shared_ptr<NetworkPlayerProfile>> m_players
        -std::unique_ptr<Crypto> m_crypto
        -std::atomic_bool m_validated
        -std::atomic_bool m_waiting_for_game
        -std::atomic_bool m_spectator
        +sendPacket(NetworkString*, bool, bool)
        +isConnected() bool
        +disconnect()
        +kick()
        +getPing() uint32_t
        +setValidated(bool)
        +setCrypto(std::unique_ptr<Crypto>&&)
    }
```

Sources:
- [src/network/stk_peer.hpp]()
- [src/network/stk_peer.cpp]()

### Event System

The `Event` class encapsulates network events such as connections, disconnections, and messages:

```mermaid
classDiagram
    class Event {
        -NetworkString* m_data
        -EVENT_TYPE m_type
        -std::shared_ptr<STKPeer> m_peer
        -uint64_t m_arrival_time
        +getType() EVENT_TYPE
        +getPeerSP() std::shared_ptr<STKPeer>
        +data() NetworkString&
        +isSynchronous() bool
    }
    
    class EVENT_TYPE {
        <<enumeration>>
        EVENT_TYPE_CONNECTED
        EVENT_TYPE_DISCONNECTED
        EVENT_TYPE_MESSAGE
    }
```

Sources:
- [src/network/event.hpp]()
- [src/network/event.cpp]()

## Protocol System

SuperTuxKart networking uses a protocol-based architecture to handle different aspects of network communication.

### Protocol Hierarchy

```mermaid
classDiagram
    class Protocol {
        +getProtocolID() uint32_t
        +notifyEvent(Event*) bool
        +notifyEventAsynchronous(Event*) bool
        +update(int ticks)
        +asynchronousUpdate()
    }
    
    class LobbyProtocol {
        +enum LE_CONNECTION_REQUESTED
        +enum LE_CONNECTION_ACCEPTED
        +enum LE_LOAD_WORLD
        +setup()
        +loadWorld()
        +configRemoteKart()
    }
    
    class ServerLobby {
        -enum ServerState
        -std::atomic<ServerState> m_state
        -std::weak_ptr<STKPeer> m_server_owner
        +connectionRequested(Event*)
        +startSelection()
        +updatePlayerList()
    }
    
    class ClientLobby {
        -enum ClientState
        -std::atomic<ClientState> m_state
        -bool m_spectator
        +connectionAccepted(Event*)
        +startSelection(Event*)
        +finishedLoadingWorld()
    }
    
    Protocol <|-- LobbyProtocol
    LobbyProtocol <|-- ServerLobby
    LobbyProtocol <|-- ClientLobby
```

Sources:
- [src/network/protocols/lobby_protocol.hpp]()
- [src/network/protocols/server_lobby.hpp]()
- [src/network/protocols/client_lobby.hpp]()

### Server Lobby State Machine

The `ServerLobby` manages the server-side game session through a state machine:

```mermaid
stateDiagram-v2
    [*] --> SET_PUBLIC_ADDRESS: Initialize
    SET_PUBLIC_ADDRESS --> REGISTER_SELF_ADDRESS: If WAN game
    SET_PUBLIC_ADDRESS --> WAITING_FOR_START_GAME: If LAN game
    REGISTER_SELF_ADDRESS --> WAITING_FOR_START_GAME: Server registered
    WAITING_FOR_START_GAME --> SELECTING: Start race command
    SELECTING --> LOAD_WORLD: All players voted
    LOAD_WORLD --> WAIT_FOR_WORLD_LOADED: Loading
    WAIT_FOR_WORLD_LOADED --> WAIT_FOR_RACE_STARTED: All loaded
    WAIT_FOR_RACE_STARTED --> RACING: All started
    RACING --> RESULT_DISPLAY: Race finished
    RESULT_DISPLAY --> WAITING_FOR_START_GAME: Back to lobby
```

Sources:
- [src/network/protocols/server_lobby.cpp:104-138]() (State machine documentation)
- [src/network/protocols/server_lobby.hpp:55-68]() (ServerState enum)

### Client Lobby State Machine

The `ClientLobby` manages the client-side game session:

```mermaid
stateDiagram-v2
    [*] --> NONE: Initialize
    NONE --> LINKED: ENet connection established
    LINKED --> REQUESTING_CONNECTION: Request connection
    REQUESTING_CONNECTION --> CONNECTED: Connection accepted
    CONNECTED --> SELECTING_ASSETS: Start kart selection
    SELECTING_ASSETS --> RACING: Server starts race
    RACING --> RACE_FINISHED: Race ends
    RACE_FINISHED --> DONE: Send results to server
    DONE --> EXITING: Terminate
```

Sources:
- [src/network/protocols/client_lobby.cpp:100-116]() (State machine documentation)
- [src/network/protocols/client_lobby.hpp:83-94]() (ClientState enum)

## Connection Establishment Process

SuperTuxKart implements a sophisticated connection process that works even when clients and servers are behind NAT routers:

```mermaid
sequenceDiagram
    participant Client
    participant STKServer as "STK Addons Server"
    participant Server
    
    Client->>STKServer: Get server list (get-all)
    STKServer-->>Client: Server list with IPs/ports
    
    Client->>STKServer: Register connection request (join-server-key)
    Note right of Client: Client generates AES key/IV
    STKServer-->>Client: Connection registered
    
    Server->>STKServer: Poll connection requests
    STKServer-->>Server: Client connection request with client info
    
    Server->>Client: NAT punch through ("aloha-stk" packet)
    Note right of Client: Client can detect correct server IP/port
    
    Client->>Server: ENet connection request
    Server-->>Client: Connection accepted (LE_CONNECTION_ACCEPTED)
    
    Note over Client,Server: Connection established
```

Sources:
- [src/network/stk_host.cpp:100-187]() (Connection documentation)
- [src/network/protocols/connect_to_server.cpp]()
- [src/network/protocols/connect_to_peer.cpp]()

### NAT Traversal Techniques

The network system uses several techniques to establish connections through NAT:

1. **STUN Protocol** - Discovers the public IP/port of clients and servers
2. **Central Server Mediation** - STK addons server facilitates connections
3. **NAT Punch-through** - Special "aloha-stk" packet helps clients find the correct server port
4. **Connection Interception** - The client intercepts packets to detect the correct server address

Sources:
- [src/network/stk_host.cpp:397-630]() (STUN implementation)
- [src/network/protocols/connect_to_server.cpp:397-434]() (interceptCallback method)

## Game Setup and Synchronization

### GameSetup

The `GameSetup` class manages data about the game session:

```mermaid
classDiagram
    class GameSetup {
        -std::vector<std::string> m_tracks
        -unsigned m_laps
        -bool m_reverse
        -std::atomic_bool m_is_grand_prix
        -int m_extra_server_info
        +setRace(const PeerVote&)
        +loadWorld()
        +sortPlayersForGame()
        +isGrandPrix() bool
        +addServerInfo(NetworkString*)
    }
```

Sources:
- [src/network/game_setup.hpp]()
- [src/network/game_setup.cpp]()

### World Loading and Synchronization

When a game session starts, the following sequence occurs:

1. Server collects votes for track/settings
2. Server sends `LE_LOAD_WORLD` to all clients
3. Clients configure remote karts and load the world
4. Clients send `LE_CLIENT_LOADED_WORLD` when ready
5. Server waits for all clients to be ready
6. Server starts the race with `LE_START_RACE`
7. Game protocols synchronize race events

```mermaid
sequenceDiagram
    participant Server
    participant Client
    
    Note over Server,Client: Kart Selection Phase
    Client->>Server: Send track/settings votes
    Server->>Client: LE_LOAD_WORLD with game parameters
    
    Note over Client: Configure remote karts
    Note over Client: Load world
    
    Client->>Server: LE_CLIENT_LOADED_WORLD
    Note over Server: Wait for all clients
    
    Server->>Client: LE_START_RACE
    
    Note over Server,Client: Racing Phase (GameProtocol active)
    Client->>Server: Player inputs
    Server->>Client: Authoritative game state
```

Sources:
- [src/network/protocols/lobby_protocol.cpp:74-163]() (loadWorld implementation)
- [src/network/protocols/server_lobby.cpp:952-962]() (checkPeersReady implementation)

## Protocol Messages

The network system uses a defined set of message types for communication:

| Message Type | Description |
|--------------|-------------|
| LE_CONNECTION_REQUESTED | Client requests connection to server |
| LE_CONNECTION_ACCEPTED | Server accepts client connection |
| LE_CONNECTION_REFUSED | Server refuses client connection |
| LE_SERVER_INFO | Server information (game mode, difficulty, etc.) |
| LE_LOAD_WORLD | Command to load the world with parameters |
| LE_CLIENT_LOADED_WORLD | Client notifies server that world is loaded |
| LE_START_RACE | Server commands clients to start race |
| LE_RACE_FINISHED | Race has finished, display results |
| LE_KART_SELECTION | Player selected kart info |
| LE_VOTE | Track/settings vote |
| LE_CHAT | Chat message |
| LE_LIVE_JOIN | Client requests to join ongoing race |

Sources:
- [src/network/protocols/lobby_protocol.hpp:49-84]() (LE_ enum values)

## Spectator Mode and Live Join

The networking system supports spectator mode and live joining:

- Spectators can watch ongoing races without participating
- Players can join an ongoing race if server enables live joining
- Late-joining players are properly synchronized with the game state

Sources:
- [src/network/protocols/client_lobby.cpp:342-362]() (addAllPlayers with spectator handling)
- [src/network/protocols/server_lobby.hpp:297-304]() (Live join methods)

## Security Features

SuperTuxKart's networking implements several security features:

- **AES Encryption** - Secures sensitive data during transmission
- **Server Validation** - Through the STK addons server
- **Player Authentication** - For online accounts
- **Kick/Ban System** - Servers can remove problematic players
- **Connection Validation** - Prevents unauthorized clients

Sources:
- [src/network/stk_peer.cpp:190-193]() (setCrypto method)
- [src/network/protocols/connect_to_server.cpp:539-570]() (finalizeConnectionRequest with encryption)
- [src/network/protocols/server_lobby.cpp:583-593]() (kickHost method)

## Networking Use Cases

### Dedicated Server

A server can run in dedicated mode (headless):
- No graphics or input required
- Can be configured via server configuration files
- Supports all game modes
- Can run as a ranked server (submitting results to STK addons server)

### LAN Play

For local network play:
- No internet connection required
- Server discovery via broadcast
- Direct connection between clients and server
- No account authentication needed

### Online Play

For internet multiplayer:
- NAT traversal to connect through routers
- Server registration with STK addons server
- Ranked mode for tracking player statistics
- Chat, voting, and player management features

Sources:
- [src/network/stk_host.cpp:258-304]() (STKHost constructor with server/client setup)
- [src/network/protocols/server_lobby.cpp:173-180]() (Server ranking implementation)

---

