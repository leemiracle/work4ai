<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 4 Connection Management · fetched 2026-11-12 -->

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gruntfile.js
- lib/common/service/connectionService.js
- lib/components/connection.js
- lib/components/connector.js
- lib/components/session.js
- lib/server/server.js
- test/modules/console.js
- test/util/utils.js

</details>



Connection Management in Pomelo is responsible for handling client connections to frontend servers, processing messages, and managing the lifecycle of these connections. This document explains how Pomelo establishes, maintains, tracks, and terminates client connections.

For information about session-specific functionality, see [Session Management](#5). For details about message routing, see [Request Processing](#6.2).

## Key Components

Connection management in Pomelo is handled by several interconnected components:

```mermaid
graph TD
    Client["Client"] -->|"Connect"| Connector["Connector Component"]
    Connector -->|"Creates"| Session["Session"]
    Connector -->|"Records stats"| ConnectionService["Connection Service"]
    
    Connector -->|"Process Messages"| Server["Server Component"]
    Server -->|"Handle Requests"| HandlerService["Handler Service"]
    
    subgraph "Connection Management"
        Connector
        ConnectionService
        Session
    end
    
    subgraph "Request Processing"
        Server
        HandlerService
    end
```

Sources: [lib/components/connector.js:12-44](), [lib/components/session.js:9-15](), [lib/components/connection.js:3-8]()

### Connector Component

The Connector component is the central piece of connection management in Pomelo. It accepts client connections, establishes sessions, processes messages, and manages disconnections.

```mermaid
classDiagram
    class Connector {
        +connector
        +encode
        +decode
        +useCrypto
        +useHostFilter
        +blacklistFun
        +keys
        +blacklist
        +start()
        +afterStart()
        +stop()
        +send()
        +setPubKey()
        +getPubKey()
    }
    
    Connector --> Socket: "handles"
    Connector --> Session: "creates"
    Socket --> Message: "receives"
    
    class Socket {
        +id
        +on("message")
        +on("disconnect")
        +on("error")
    }
    
    class Session {
        +id
        +bind()
        +unbind()
        +closed()
    }
    
    class Message {
        +id
        +route
        +body
    }
```

Sources: [lib/components/connector.js:12-44](), [lib/components/connector.js:74-86](), [lib/components/connector.js:221-286]()

### Connection Service

The Connection Service maintains statistics about client connections:

```mermaid
classDiagram
    class ConnectionService {
        +serverId
        +connCount
        +loginedCount
        +logined
        +addLoginedUser()
        +updateUserInfo()
        +increaseConnectionCount()
        +removeLoginedUser()
        +decreaseConnectionCount()
        +getStatisticsInfo()
    }
```

Sources: [lib/common/service/connectionService.js:5-13](), [lib/common/service/connectionService.js:87-94]()

## Connection Lifecycle

### Establishing Connections

When a client connects to a Pomelo server, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant SessionService as "Session Service"
    participant ConnService as "Connection Service"
    
    Client->>Connector: Connect to server
    Connector->>Connector: hostFilter() check IP blacklist
    Connector->>SessionService: Create session
    Connector->>ConnService: increaseConnectionCount()
    Connector->>Client: Connection established
    
    Note over Client,ConnService: Connection is now ready for communication
```

Sources: [lib/components/connector.js:73-76](), [lib/components/connector.js:175-218](), [lib/components/connector.js:221-236]()

The connection establishment process involves:

1. Client connects to a frontend server
2. Connector component accepts the connection and performs host filtering if enabled
3. A session is created for the connection with a unique ID (socket.id)
4. The connection count is increased
5. Event listeners are attached to the socket for messages, disconnections, and errors

### Message Processing

Once a connection is established, the Connector handles incoming messages:

```mermaid
sequenceDiagram
    participant Client
    participant Connector as "Connector Component"
    participant Server as "Server Component"
    
    Client->>Connector: Send message
    Connector->>Connector: Decode message
    
    alt useCrypto enabled
        Connector->>Connector: Verify message signature
    end
    
    Connector->>Server: globalHandle(msg, session)
    
    Server->>Server: Parse route, process message
    Server-->>Connector: Response
    
    Connector->>Connector: Encode response
    Connector-->>Client: Send response
```

Sources: [lib/components/connector.js:258-285](), [lib/components/connector.js:374-401](), [lib/server/server.js:80-117]()

The message processing flow:

1. Client sends a message to the server
2. Connector decodes the message (using custom decoder or connector's default decoder)
3. If crypto is enabled, the message signature is verified
4. The message is forwarded to the Server component's `globalHandle` method
5. The Server component processes the message and generates a response
6. The response is encoded and sent back to the client

### Connection Termination

Pomelo handles connection termination when clients disconnect:

```mermaid
sequenceDiagram
    participant Client
    participant Socket
    participant Session
    participant ConnService as "Connection Service"
    
    Client->>Socket: Disconnect
    Socket->>Session: trigger disconnect event
    Session->>Session: closed() method
    Session->>ConnService: decreaseConnectionCount()
    
    alt User was logged in
        Session->>ConnService: removeLoginedUser()
    end
    
    Session->>App: Emit CLOSE_SESSION event
```

Sources: [lib/components/connector.js:238-255](), [lib/common/service/connectionService.js:52-80]()

When a connection is terminated:

1. Socket triggers 'disconnect' or 'error' event
2. Session's closed method is called
3. Connection count is decreased
4. If the session was bound to a user ID, the user is removed from logged-in users
5. The application emits a CLOSE_SESSION event

## Configuration Options

The Connector component offers several configuration options:

| Option | Description | Default Value |
|--------|-------------|---------------|
| connector | Custom connector implementation | SocketIO connector |
| encode | Custom message encoder | null |
| decode | Custom message decoder | null |
| useCrypto | Enable message encryption | false |
| useHostFilter | Enable IP address filtering | false |
| useAsyncCoder | Use asynchronous encoder/decoder | false |
| blacklistFun | Function to retrieve blacklist | null |
| useDict | Enable route dictionary for message compression | false |
| useProtobuf | Enable protobuf for message serialization | false |

Sources: [lib/components/connector.js:19-44]()

## Security Features

### Host Filtering

Pomelo provides IP-based blacklisting to prevent connections from specific addresses:

```mermaid
flowchart TD
    Start["Client Connection"] -->|"IP Check"| Decision{"Is IP in Blacklist?"}
    Decision -->|"Yes"| Reject["Disconnect Client"]
    Decision -->|"No"| Accept["Accept Connection"]
    
    subgraph "hostFilter"
        StaticList["Static Blacklist Check"]
        DynamicList["Dynamic Blacklist Function"]
    end
    
    Decision --> StaticList
    StaticList -->|"Fail"| Reject
    StaticList -->|"Pass"| DynamicList
    DynamicList -->|"Fail"| Reject
    DynamicList -->|"Pass"| Accept
```

Sources: [lib/components/connector.js:175-219]()

Host filtering works in two ways:
1. Static blacklist - An array of IP patterns stored in the connector component
2. Dynamic blacklist - A function that asynchronously provides a list of blocked IPs

### Message Encryption

For secure communication, Pomelo supports RSA encryption:

```mermaid
sequenceDiagram
    participant Client
    participant Connector
    
    Note over Client,Connector: Setup phase
    Client->>Connector: Public key exchange
    Connector->>Connector: setPubKey(id, key)
    
    Note over Client,Connector: Message verification
    Client->>Connector: Send signed message
    Connector->>Connector: verifyMessage(session, msg)
    
    alt Signature valid
        Connector->>Connector: Process message
    else Signature invalid
        Connector->>Connector: Discard message
    end
```

Sources: [lib/components/connector.js:144-152](), [lib/components/connector.js:417-456]()

## Connection Limits

Pomelo allows setting a maximum number of connections per server to prevent overload:

```mermaid
flowchart TD
    Start["New Connection"] --> Count{"Check Connection Count"}
    Count -->|"< max-connections"| Accept["Accept Connection"]
    Count -->|"> max-connections"| Reject["Reject Connection"]
    
    Accept --> Increment["Increase Connection Count"]
    Reject --> Disconnect["Disconnect Socket"]
```

Sources: [lib/components/connector.js:222-232]()

The maximum connection limit is configured in the server configuration with the `max-connections` property. When a server reaches its connection limit, new connections are rejected.

## Integration with Other Systems

Connection management interacts closely with other Pomelo systems:

| System | Integration Point |
|--------|-------------------|
| Session System | Each connection creates and manages a session |
| Channel System | Sessions are used to identify channels for message broadcasting |
| Server Component | Processes messages from connections |
| Filter System | Applies filters to messages before processing |
| RPC System | Used to forward messages between servers |

Sources: [lib/components/connector.js:50-54](), [lib/server/server.js:80-117]()

When a frontend server receives a message for a backend server, it forwards the message using the RPC system. The connection management handles this by maintaining the client's session across server boundaries.

## Practical Usage Example

Here's how the connection flow works in a typical Pomelo application:

1. Client connects to a gateway or connector server
2. Connection is established and session created
3. Client sends a login message
4. Session is bound to user ID after authentication
5. Client can send and receive messages
6. When client disconnects, the session is cleaned up

During this process, the connection management system tracks all connections, provides statistics, and ensures proper resource cleanup when connections are terminated.

Sources: [lib/components/connector.js:346-364]()

---

