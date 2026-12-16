<!-- source: DeepWiki mcp.deepwiki.com · repo Superalgos/Superalgos · page 3 P2P Network and Communication · fetched 2026-11-12 -->

# P2P Network and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js](.tests/Projects/Network/NT/Modules/SocketInterfaces.test.js)
- [Environment.js](Environment.js)
- [Network/NetwokApp.js](Network/NetwokApp.js)
- [NetworkRoot.js](NetworkRoot.js)
- [Platform/Client/web3Server.js](Platform/Client/web3Server.js)
- [PlatformRoot.js](PlatformRoot.js)
- [Projects/Community-Plugins/SA/Utilities/Nodes.js](Projects/Community-Plugins/SA/Utilities/Nodes.js)
- [Projects/Foundations/SA/Utilities/Encryption.js](Projects/Foundations/SA/Utilities/Encryption.js)
- [Projects/Governance/SA/Utilities/Balances.js](Projects/Governance/SA/Utilities/Balances.js)
- [Projects/Governance/SA/Utilities/TokenPower.js](Projects/Governance/SA/Utilities/TokenPower.js)
- [Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js](Projects/Governance/UI/Spaces/Reports-Space/CommandInterface.js)
- [Projects/Network/NT/Modules/SocketInterfaces.js](Projects/Network/NT/Modules/SocketInterfaces.js)
- [Projects/Network/NT/Modules/WebRTCInterface.js](Projects/Network/NT/Modules/WebRTCInterface.js)
- [Projects/Network/NT/Modules/WebSocketsInterface.js](Projects/Network/NT/Modules/WebSocketsInterface.js)
- [Projects/Network/SA/Globals/Memory.js](Projects/Network/SA/Globals/Memory.js)
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js](Projects/Network/SA/Modules/AppBootstrapingProcess.js)
- [Projects/Network/SA/Modules/P2PNetworkClient.js](Projects/Network/SA/Modules/P2PNetworkClient.js)
- [Projects/Network/SA/Modules/P2PNetworkClientIdentity.js](Projects/Network/SA/Modules/P2PNetworkClientIdentity.js)
- [Projects/Network/SA/Modules/P2PNetworkNode.js](Projects/Network/SA/Modules/P2PNetworkNode.js)
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js](Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js)
- [Projects/Network/SA/Modules/P2PNetworkReachableNodes.js](Projects/Network/SA/Modules/P2PNetworkReachableNodes.js)
- [Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js](Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js)
- [Projects/Network/SA/Modules/SocketNetworkClients.js](Projects/Network/SA/Modules/SocketNetworkClients.js)
- [Projects/Network/SA/Modules/WebRTCNetworkClient.js](Projects/Network/SA/Modules/WebRTCNetworkClient.js)
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js](Projects/Network/SA/Modules/WebSocketsNetworkClient.js)
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js](Projects/Open-Storage/SA/Utilities/GithubStorage.js)
- [Projects/ProjectsSchema.json](Projects/ProjectsSchema.json)
- [Projects/Social-Trading/NT/Modules/ClientInterface.js](Projects/Social-Trading/NT/Modules/ClientInterface.js)
- [Projects/Social-Trading/NT/Modules/PeerInterface.js](Projects/Social-Trading/NT/Modules/PeerInterface.js)
- [Projects/Social-Trading/NT/Modules/ServiceInterface.js](Projects/Social-Trading/NT/Modules/ServiceInterface.js)
- [Projects/Social-Trading/NT/Modules/Storage.js](Projects/Social-Trading/NT/Modules/Storage.js)
- [Projects/Social-Trading/SA/Globals/ProfileTypes.js](Projects/Social-Trading/SA/Globals/ProfileTypes.js)
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js](Projects/Trading-Signals/NT/Modules/ClientInterface.js)
- [Projects/Trading-Signals/SA/Globals/Memory.js](Projects/Trading-Signals/SA/Globals/Memory.js)
- [Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js](Projects/Trading-Signals/SA/Modules/P2PNetworkInterface.js)
- [Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js](Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js)
- [Secrets.js](Secrets.js)
- [Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js](Social-Trading/Clean-UI/UI/WebSocketsWebAppClient.js)
- [TaskServer/TaskServer.js](TaskServer/TaskServer.js)
- [TaskServerRoot.js](TaskServerRoot.js)

</details>



The P2P Network and Communication system in Superalgos provides the infrastructure for peer-to-peer connectivity between network nodes, enabling distributed operations across the platform. This document explains the architecture, components, and protocols that make up the P2P network layer, which serves as the backbone for services like Social Trading, Trading Signals, and Machine Learning.

For information about specific network services built on top of this infrastructure, see [Network Services](#3.2). For details about task-based communication with the network, see [Task Server](#6).

## Architecture Overview

The P2P Network in Superalgos is designed as a decentralized system where nodes can act as both clients and peers. The network facilitates message exchange, event broadcasting, and service access through standardized protocols.

### High-Level P2P Network Architecture

```mermaid
graph TB
    subgraph "P2P Network Infrastructure"
        NetworkNode["P2PNetworkNode<br>Central Node Entity"]
        ClientIdentity["P2PNetworkClientIdentity<br>Network Identity"]
        ReachableNodes["P2PNetworkReachableNodes<br>Available Nodes"]
        ConnectedNodes["P2PNetworkNodesConnectedTo<br>Active Connections"]
    end

    subgraph "Network Interfaces"
        WebSockets["WebSocketsInterface<br>WS Communication"]
        Http["HTTPInterface<br>HTTP Communication"]
        WebRTC["WebRTCInterface<br>WebRTC Communication"]
        SocketInterfaces["SocketInterfaces<br>Common Interface Logic"]
    end

    subgraph "Client Components"
        NetworkClient["P2PNetworkClient<br>Client Node"]
        WebSocketClient["WebSocketsNetworkClient<br>WS Client Implementation"]
        SocketClient["SocketNetworkClients<br>Socket Client Common Logic"]
    end

    subgraph "Bootstrap & Management"
        AppBootstrap["AppBootstrapingProcess<br>Network Initialization"]
        ProfileManager["ProfileManagerAppBootstrapingProcess<br>Profile Management"]
    end

    NetworkNode --- ClientIdentity
    NetworkNode --- ReachableNodes
    NetworkNode --- ConnectedNodes
    
    WebSockets --- SocketInterfaces
    Http --- SocketInterfaces
    WebRTC --- SocketInterfaces
    
    NetworkClient --- WebSocketClient
    WebSocketClient --- SocketClient
    
    ReachableNodes --> ConnectedNodes
    AppBootstrap --> ProfileManager
    NetworkClient --> ReachableNodes
    NetworkClient --> ConnectedNodes
    WebSocketClient --> WebSockets
    SocketClient --> SocketInterfaces
```

Sources:
- [NetworkRoot.js:1-89]()
- [Network/NetwokApp.js:1-149]()
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-48]()
- [Projects/Network/SA/Modules/P2PNetworkNodesConnectedTo.js:1-161]()
- [Projects/Network/SA/Modules/P2PNetworkReachableNodes.js:1-191]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-143]()

### Network Communication Flow

```mermaid
sequenceDiagram
    participant Client as "P2P Network Client"
    participant WSClient as "WebSockets Network Client"
    participant SocketClient as "Socket Network Clients"
    participant WSInterface as "WebSockets Interface"
    participant SocketIF as "Socket Interfaces"
    participant Service as "Network Service"

    Client->>WSClient: initialize
    WSClient->>SocketClient: initialize
    SocketClient->>WSInterface: connect
    WSInterface->>SocketIF: onConnectionOpened
    Client->>SocketClient: handshakeProcedure
    SocketClient->>WSInterface: send handshake step one
    WSInterface->>SocketIF: onMessage
    SocketIF->>SocketClient: validate and respond
    SocketClient->>WSInterface: send handshake step two
    WSInterface->>SocketIF: onMessage
    SocketIF->>SocketClient: authentication complete
    Client->>SocketClient: sendMessage
    SocketClient->>WSInterface: send request
    WSInterface->>SocketIF: onMessage
    SocketIF->>Service: messageReceived
    Service->>SocketIF: response
    SocketIF->>WSInterface: send response
    WSInterface->>SocketClient: message received
    SocketClient->>Client: return response
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-165]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:1-218]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-379]()

## Network Components

### Network Nodes

The P2P Network consists of network nodes that can act as both servers and clients. Each node is represented by the `P2PNetworkNode` module, which contains the core information about the node including its configuration, blockchain identity, and user profile.

```mermaid
classDiagram
    class P2PNetworkNode {
        node
        blockchainAccount
        userProfile
        initialize(node, userProfile, blockchainAccount)
        finalize()
    }
    
    class NetworkApp {
        p2pNetworkNode
        p2pNetworkReachableNodes
        p2pNetworkNodesConnectedTo
        webSocketsInterface
        httpInterface
        socialGraphNetworkService
        machineLearningNetworkService
        tradingSignalsNetworkService
        run()
    }
    
    NetworkApp --> P2PNetworkNode : contains
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkNode.js:1-48]()
- [Network/NetwokApp.js:1-149]()

### Network Interfaces

The system supports multiple communication interfaces to facilitate interactions between nodes:

| Interface Type | Module | Purpose |
|----------------|--------|---------|
| WebSockets | `WebSocketsInterface.js` | Real-time bidirectional communication |
| HTTP | `HTTPInterface.js` | RESTful API-style communication |
| WebRTC | `WebRTCInterface.js` | Peer-to-peer direct communication |

Each interface leverages common socket interface logic implemented in `SocketInterfaces.js`, which handles message processing, connection management, and heartbeat monitoring.

```mermaid
classDiagram
    class WebSocketsInterface {
        socketInterfaces
        socketServer
        initialize()
        finalize()
        setUpWebSocketServer()
    }
    
    class SocketInterfaces {
        networkClients
        networkPeers
        callersMap
        userProfilesMap
        followerMap
        senderMap
        onMessage(message, caller, calledTimestamp)
        onConnectionClosed(socketId)
        addFollower(followerId, userProfileId)
        removeFollower(followerId)
        broadcastMessageToClients(message, broadcastList)
        broadcastSignalsToFollowers(signals, senderBotId)
        initialize()
        finalize()
    }
    
    WebSocketsInterface --> SocketInterfaces : uses
```

Sources:
- [Projects/Network/NT/Modules/WebSocketsInterface.js:1-159]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:1-143]()
- [Projects/Network/NT/Modules/WebRTCInterface.js:1-35]()

### Network Clients

Network clients connect to P2P nodes to access services and exchange messages. The client architecture involves several layers:

```mermaid
graph TD
    P2PNetworkClient["P2PNetworkClient<br>Main client module"] --> WebSocketsNetworkClient["WebSocketsNetworkClient<br>WebSockets implementation"]
    P2PNetworkClient --> WebRTCNetworkClient["WebRTCNetworkClient<br>WebRTC implementation"]
    WebSocketsNetworkClient --> SocketNetworkClients["SocketNetworkClients<br>Common socket logic"]
    WebRTCNetworkClient --> SocketNetworkClients
    
    SocketNetworkClients -- "connects to" --> Network["P2P Network Nodes"]
```

Sources:
- [Projects/Network/SA/Modules/P2PNetworkClient.js:1-165]()
- [Projects/Network/SA/Modules/WebSocketsNetworkClient.js:1-161]()
- [Projects/Network/SA/Modules/WebRTCNetworkClient.js:1-55]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:1-218]()

## Network Bootstrapping Process

The network bootstrapping process initializes the P2P network by:
1. Loading user profiles and P2P network configurations
2. Identifying network nodes
3. Establishing client identity
4. Setting up storage containers
5. Calculating profile rankings for governance

```mermaid
flowchart TD
    Start(["Bootstrap Start"]) --> LoadProfiles["Load User Profiles"]
    LoadProfiles --> LoadNetworks["Load P2P Networks"]
    LoadNetworks --> SetupIdentity["Setup Network Client Identity"]
    SetupIdentity --> CalculateRanking["Calculate Profile Rankings"]
    CalculateRanking --> IdentifyNodes["Identify P2P Network Nodes"]
    IdentifyNodes --> ReachableNodes["Setup P2P Network Reachable Nodes"]
    ReachableNodes --> ConnectNodes["Connect to P2P Nodes"]
    ConnectNodes --> SetupServices["Setup Network Services"]
    SetupServices --> End(["Bootstrap Complete"])
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:1-137]()
- [Projects/Network/SA/Modules/ProfileManagerAppBootstrapingProcess.js:1-54]()
- [TaskServerRoot.js:1-102]()

### User Profile & Blockchain Integration

The system leverages blockchain accounts for identity verification and authentication. During bootstrapping, the system:

1. Loads user profiles from the Governance project
2. Extracts blockchain account information
3. Sets up signing accounts for authentication
4. Retrieves token balances for ranking

```mermaid
classDiagram
    class UserProfile {
        id
        name
        config
        blockchainAccount
        balance
        ranking
    }
    
    class SigningAccount {
        config
        signature
        blockchainAccount
    }
    
    class P2PNetworkClient {
        p2pNetworkClientIdentity
        p2pNetworkReachableNodes
        p2pNetworkNodesConnectedTo
        initialize(userAppSigningAccountCodeName, targetNetworkType, targetNetworkCodeName)
    }
    
    UserProfile --> SigningAccount : contains
    P2PNetworkClient --> UserProfile : authenticates with
```

Sources:
- [Projects/Network/SA/Modules/AppBootstrapingProcess.js:34-145]()
- [PlatformRoot.js:1-119]()
- [Projects/Governance/SA/Utilities/TokenPower.js:1-15]()

## Communication Protocol

### Handshake Procedure

The P2P network uses a two-step handshake procedure for authentication and secure connection establishment:

1. **Step One**: Client identifies itself with its role and user profile handle
2. **Step Two**: Node verifies client identity using blockchain signatures

```mermaid
sequenceDiagram
    participant Client as "Network Client"
    participant Node as "P2P Network Node"
    
    Client->>Node: Handshake Step One (role, profileHandle, timestamp)
    Node->>Node: Validate request
    Node->>Client: Sign message with node's private key
    Client->>Client: Verify node signature
    Client->>Node: Handshake Step Two (signed message)
    Node->>Node: Verify client signature
    Node->>Client: Authentication complete
```

Sources:
- [Projects/Network/SA/Modules/SocketNetworkClients.js:64-242]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:385-526]()

### Message Structure

Messages exchanged in the P2P network follow a standard format:

| Field | Description |
|-------|-------------|
| `messageType` | Type of message (Handshake, Request) |
| `payload` | JSON-formatted content of the message |
| `signature` | Cryptographic signature for authentication |
| `messageId` | Unique identifier for the message |
| `requestType` | For Request messages, indicates if it's an Event or Query |
| `networkService` | Target network service (SocialGraph, TradingSignals, MachineLearning) |

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:145-175]()
- [Projects/Network/SA/Modules/SocketNetworkClients.js:226-280]()

### Signal Broadcasting

The system includes mechanisms for broadcasting signals (such as trading signals) to followers:

```mermaid
graph TD
    Sender["Signal Sender"] --> SocketInterfaces["Socket Interfaces"]
    SocketInterfaces --> FollowerMap["Follower Map"]
    FollowerMap --> BroadcastSignals["Broadcast Signals to Followers"]
    BroadcastSignals --> Followers["Connected Followers"]
```

Sources:
- [Projects/Network/NT/Modules/SocketInterfaces.js:18-21]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-47]()

## Network Services

The P2P network supports several network services that provide specific functionality:

| Service | Purpose | Interfaces |
|---------|---------|------------|
| Social Graph | Manages social connections between users | Client, Peer |
| Trading Signals | Distributes trading signals between bots | Client, Peer |
| Machine Learning | Provides ML models and training | Client, Peer |
| Open Storage | Distributed data storage | Client |

Each service is initialized during the network bootstrapping process and exposes interfaces for clients and peers to interact with.

Sources:
- [Network/NetwokApp.js:75-108]()
- [Projects/Social-Trading/NT/Modules/ClientInterface.js:1-167]()
- [Projects/Social-Trading/NT/Modules/PeerInterface.js:1-62]()
- [Projects/Trading-Signals/NT/Modules/ClientInterface.js:1-47]()
- [Projects/Social-Trading/NT/Modules/Storage.js:1-47]()

## Network Storage

The P2P network includes a distributed storage system for persisting data:

```mermaid
graph TD
    NetworkNode["P2P Network Node"] --> Storage["Storage Module"]
    Storage --> LocalStorage["Local File Storage"]
    Storage --> OpenStorage["Open Storage Network Service"]
    Storage --> GithubStorage["Github Storage Repository"]
    
    LocalStorage --> Events["Events Files"]
    OpenStorage --> DistributedData["Distributed Data"]
    GithubStorage --> Backup["Backup & Synchronization"]
```

Sources:
- [Projects/Social-Trading/NT/Modules/Storage.js:1-245]()
- [Projects/Open-Storage/SA/Utilities/GithubStorage.js:1-219]()

## Integration with Task Server

The P2P network integrates with the Task Server to enable trading bots and other automated processes to communicate through the network:

```mermaid
graph TD
    TaskServer["Task Server"] --> TaskServerRoot["Task Server Root"]
    TaskServerRoot --> P2PNetworkClient["P2P Network Client"]
    P2PNetworkClient --> NetworkNode["P2P Network Node"]
    P2PNetworkClient --> TradingSignals["Trading Signals"]
    
    TaskServer --> Bot["Trading Bot"]
    Bot --> TradingSignals
```

Sources:
- [TaskServer/TaskServer.js:1-149]()
- [TaskServerRoot.js:1-102]()
- [Projects/Network/SA/Modules/P2PNetworkClient.js:141-156]()

## Security Considerations

The P2P network implements several security measures:

1. **Authentication**: Uses blockchain signatures to verify node and client identities
2. **Handshake Procedure**: Two-step verification process
3. **Token Power**: Uses token balance for ranking and access permissions
4. **Signal Validation**: Cryptographic verification of trading signals
5. **Connection Heartbeats**: Monitors connection health and prevents hidden connection drops

Sources:
- [Projects/Network/SA/Modules/SocketNetworkClients.js:64-242]()
- [Projects/Network/NT/Modules/SocketInterfaces.js:385-526]()
- [Projects/Trading-Signals/SA/Utilities/SignalSignatureValidations.js:1-5]()
- [Projects/Network/NT/Modules/WebSocketsInterface.js:78-91]()

## Network Initialization Flow

To summarize the network initialization process:

```mermaid
flowchart TD
    Start["Start"] --> LoadEnv["Load Environment Variables"]
    LoadEnv --> LoadSchema["Load Project Schema"]
    LoadSchema --> SetupModules["Setup Network Modules"]
    SetupModules --> LoadDependencies["Load Node Dependencies"]
    LoadDependencies --> InitializeApp["Initialize Network App"]
    InitializeApp --> SetupNetwork["Setup P2P Network"]
    SetupNetwork --> SetupServices["Setup Network Services"]
    SetupServices --> SetupInterfaces["Setup Network Interfaces"]
    SetupInterfaces --> Running["Network Running"]
```

Sources:
- [NetworkRoot.js:1-89]()
- [Network/NetwokApp.js:20-147]()

The P2P Network and Communication system provides the foundation for distributed operations in the Superalgos platform. This infrastructure enables decentralized trading signals, social trading connections, and machine learning model sharing across a network of peer nodes.

---

