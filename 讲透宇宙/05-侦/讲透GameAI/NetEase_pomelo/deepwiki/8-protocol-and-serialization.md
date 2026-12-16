<!-- source: DeepWiki mcp.deepwiki.com · repo NetEase/pomelo · page 8 Protocol and Serialization · fetched 2026-11-12 -->

# Protocol and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/components/dictionary.js
- lib/components/protobuf.js
- lib/connectors/commands/handshake.js

</details>



This document describes the protocol and serialization system used in Pomelo for efficient communication between clients and servers. It covers the message format, serialization methods, route compression, and the initial handshake process. For information about the RPC system used for server-to-server communication, see [RPC System](#7).

## 1. Overview

Pomelo uses a custom binary protocol for client-server communication that optimizes for both performance and bandwidth efficiency. The system consists of three main components:

1. **Protocol Buffers** - For efficient message serialization
2. **Dictionary-based Route Compression** - To minimize bandwidth usage by encoding route strings as short numeric IDs
3. **Handshake Process** - For protocol negotiation and feature discovery

```mermaid
graph TD
    subgraph "Client"
        CM["Client Message"]
    end
    
    subgraph "Protocol & Serialization Layer"
        dict["Dictionary Component"] --> |"Route compression"| route
        proto["Protobuf Component"] --> |"Message serialization"| msg
        handshake["Handshake Command"] --> |"Protocol negotiation"| nego
        
        route["Route Encoding/Decoding"]
        msg["Message Encoding/Decoding"]
        nego["Feature Negotiation"]
    end
    
    subgraph "Server"
        SM["Server Message"]
    end
    
    CM --> |"1. Encode route"| route
    route --> |"2. Serialize data"| msg
    msg --> SM
    
    SM --> |"1. Deserialize data"| msg
    msg --> |"2. Decode route"| route
    route --> CM
    
    handshake --> |"Provides"| dict
    handshake --> |"Provides"| proto
```

Sources:
- [lib/components/protobuf.js:1-121]()
- [lib/components/dictionary.js:1-96]()
- [lib/connectors/commands/handshake.js:1-132]()

## 2. Protocol Buffers Integration

Pomelo uses Protocol Buffers (protobuf) for efficient message serialization. This provides a structured, compact binary format with significant performance and bandwidth advantages over JSON.

### 2.1 Protobuf Component

The Protobuf component manages the serialization and deserialization of messages using Protocol Buffers.

```mermaid
classDiagram
    class "ProtobufComponent" {
        - app
        - serverProtos
        - clientProtos
        - version
        - watchers
        + encode(key, msg)
        + decode(key, msg)
        + setProtos(type, path)
        + getProtos()
        + getVersion()
        + onUpdate(type, path, event)
    }
```

Sources:
- [lib/components/protobuf.js:12-120]()

### 2.2 Configuration and File Structure

The Protobuf component loads protocol definitions from two main files:

- **Server Protos** (`config/serverProtos.json`): Defines message formats for server-to-client communication
- **Client Protos** (`config/clientProtos.json`): Defines message formats for client-to-server communication

The component automatically watches these files for changes and updates the protocol definitions dynamically.

### 2.3 Encoding and Decoding Process

```mermaid
sequenceDiagram
    participant A as "Application"
    participant P as "Protobuf Component"
    participant PP as "pomelo-protobuf"
    
    A->>P: "encode(key, msg)"
    P->>PP: "encode(key, msg)"
    PP-->>P: "Binary data"
    P-->>A: "Binary data"
    
    A->>P: "decode(key, msg)"
    P->>PP: "decode(key, msg)"
    PP-->>P: "JavaScript object"
    P-->>A: "JavaScript object"
```

Sources:
- [lib/components/protobuf.js:39-49]()

## 3. Dictionary-based Route Compression

Pomelo uses a dictionary-based compression system for message routes to reduce bandwidth usage. Instead of sending full route strings (e.g., `chat.messageHandler.send`), it sends short numeric IDs.

### 3.1 Dictionary Component

The Dictionary component creates a mapping between route strings and numeric IDs.

```mermaid
classDiagram
    class "DictionaryComponent" {
        - app
        - dict
        - abbrs
        - userDicPath
        - version
        + start(cb)
        + getDict()
        + getAbbrs()
        + getVersion()
    }
```

Sources:
- [lib/components/dictionary.js:12-95]()

### 3.2 Dictionary Generation Process

The Dictionary component automatically generates route mappings by:

1. Scanning all handler files in each server type
2. Extracting valid route strings from handler methods
3. Sorting routes alphabetically to ensure consistent IDs across server instances
4. Assigning sequential numeric IDs to each route
5. Optionally loading additional routes from a user-defined dictionary file

```mermaid
flowchart TD
    A["start()"] --> B["Load server configurations"]
    B --> C["Extract route paths from handlers"]
    C --> D["Sort routes alphabetically"]
    D --> E["Assign numeric IDs to routes"]
    E --> F["Load user dictionary if exists"]
    F --> G["Generate version hash"]
```

Sources:
- [lib/components/dictionary.js:33-83]()

## 4. Handshake Process

The handshake process establishes the initial connection between client and server, negotiating protocol features and exchanging necessary configuration.

### 4.1 Handshake Flow

```mermaid
sequenceDiagram
    participant C as "Client"
    participant HS as "Handshake Command"
    participant PC as "Protobuf Component"
    participant DC as "Dictionary Component"
    
    C->>HS: "Handshake request with client info"
    
    alt Check client version if enabled
        HS->>HS: "Check client version compatibility"
    end
    
    HS->>HS: "Setup heartbeat interval"
    
    alt If dictionary enabled
        HS->>DC: "getVersion()"
        DC-->>HS: "Dictionary version"
        
        alt If client needs dictionary update
            HS->>DC: "getDict() & getAbbrs()"
            DC-->>HS: "Dictionary mappings"
        end
    end
    
    alt If protobuf enabled
        HS->>PC: "getVersion()"
        PC-->>HS: "Protobuf version"
        
        alt If client needs protobuf update
            HS->>PC: "getProtos()"
            PC-->>HS: "Protobuf definitions"
        end
    end
    
    alt If crypto enabled
        HS->>HS: "Set public key for encryption"
    end
    
    alt If user handshake function provided
        HS->>HS: "Call user handshake function"
    end
    
    HS-->>C: "Handshake response with configuration"
```

Sources:
- [lib/connectors/commands/handshake.js:34-106]()

### 4.2 Handshake Configuration Options

The handshake process supports multiple configuration options:

| Option | Description |
|--------|-------------|
| `useDict` | Enable dictionary-based route compression |
| `useProto` | Enable Protocol Buffers for message serialization |
| `useCrypto` | Enable RSA encryption for secure communication |
| `heartbeat` | Configure heartbeat interval (in seconds) |
| `checkClient` | Function to verify client version compatibility |

Sources:
- [lib/connectors/commands/handshake.js:16-30]()

## 5. Response Format

When responding to a handshake request, the server provides the client with necessary information to establish the communication protocol:

```javascript
{
  code: 200,  // Status code (200 = success)
  sys: {
    heartbeat: 30,  // Heartbeat interval in seconds
    useDict: true,  // Dictionary-based route compression enabled
    useProto: true, // Protocol Buffers enabled
    
    // Provided if client dictionary needs update
    routeToCode: { "chat.messageHandler.send": 1, ... },
    codeToRoute: { "1": "chat.messageHandler.send", ... },
    dictVersion: "abc123",
    
    // Provided if client protobuf needs update
    protos: {
      server: { /* Server protocol definitions */ },
      client: { /* Client protocol definitions */ },
      version: "def456"
    }
  },
  user: { /* Optional custom user data */ }
}
```

Sources:
- [lib/connectors/commands/handshake.js:112-121]()

## 6. Version Management

Both the Protobuf and Dictionary components generate version hashes based on their current configuration. These versions are used during the handshake process to determine if clients need updated configurations.

### 6.1 Protobuf Versioning

The Protobuf component generates an MD5 hash of the combined server and client protocol definitions:

```mermaid
flowchart TD
    A["setProtos()"] --> B["Load protocol definitions"]
    B --> C["Parse protocol files"]
    C --> D["Generate combined string of client + server protos"]
    D --> E["Calculate MD5 hash"]
    E --> F["Store as version"]
```

Sources:
- [lib/components/protobuf.js:63-84]()

### 6.2 Dictionary Versioning

The Dictionary component generates an MD5 hash of its route-to-ID mappings:

```mermaid
flowchart TD
    A["start()"] --> B["Generate route mappings"]
    B --> C["JSON.stringify(dict)"]
    C --> D["Calculate MD5 hash"]
    D --> E["Store as version"]
```

Sources:
- [lib/components/dictionary.js:79-81]()

## 7. Dynamic Updates

Both protocol and dictionary components support dynamic updates without server restart:

### 7.1 Protobuf Updates

The Protobuf component watches protocol definition files for changes and automatically reloads them when updated:

```javascript
// Watch file for changes
var watcher = fs.watch(path, this.onUpdate.bind(this, type, path));
```

When a protocol file changes, the component:
1. Reads the updated file
2. Parses the new protocol definitions
3. Updates the appropriate protocol set (server or client)
4. Regenerates the version hash

Sources:
- [lib/components/protobuf.js:80-111]()

## 8. Integration with Connection Layer

The protocol and serialization systems integrate with the connection layer through the handshake command. This allows clients to receive necessary configuration during connection establishment.

The handshake process automatically provides clients with:
- Dictionary mappings (if enabled and needed)
- Protocol Buffer definitions (if enabled and needed)
- Heartbeat configuration
- Security options

Sources:
- [lib/connectors/commands/handshake.js:34-106]()

## 9. Performance Considerations

The protocol and serialization system provides several performance benefits:

1. **Reduced Bandwidth Usage**: Dictionary-based route compression significantly reduces message size by replacing long route strings with short numeric IDs.

2. **Efficient Serialization**: Protocol Buffers provide a compact binary format that is faster to serialize/deserialize than JSON.

3. **Dynamic Updates**: Both dictionary and protocol definitions can be updated at runtime without server restart.

4. **Lazy Updates**: Clients only receive updated configurations when needed, based on version comparison.

These optimizations are particularly important for mobile games and applications where bandwidth and processing power may be limited.

---

