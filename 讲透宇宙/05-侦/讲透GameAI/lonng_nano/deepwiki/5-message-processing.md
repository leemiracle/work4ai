<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 5 Message Processing · fetched 2026-11-12 -->

# Message Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/codec/codec.go
- internal/codec/codec_test.go
- internal/message/message.go
- internal/packet/packet.go

</details>



The Nano framework employs a structured message processing system that handles the encoding, decoding, and routing of messages between clients and servers. This document details the flow of messages through the Nano system, from binary packet transmission to high-level message handling.

For information about message serialization options, see [Serialization](#5.1).

## Message Structure and Types

Messages in Nano represent the core communication units between clients and servers. Each message has a specific type that determines its purpose and handling behavior.

### Message Types

Nano defines four fundamental message types:

| Type     | Value | Description                                                  |
|----------|-------|--------------------------------------------------------------|
| Request  | 0x00  | Client requests that require a response from the server      |
| Notify   | 0x01  | Client notifications that don't require a server response    |
| Response | 0x02  | Server responses to client requests                          |
| Push     | 0x03  | Server-initiated messages pushed to clients                  |

### Message Structure

The `Message` struct is the primary data structure for message processing:

```go
type Message struct {
    Type       Type   // message type (Request, Notify, Response, Push)
    ID         uint64 // unique id, zero for Notify type
    Route      string // route for locating service
    Data       []byte // payload
    compressed bool   // is message compressed
}
```

The Type field determines message behavior, ID uniquely identifies Request/Response pairs, Route specifies the handler path, and Data contains the actual payload.

Sources: [internal/message/message.go:74-81]()

## Network Protocol Layers

Nano's message processing involves two distinct protocol layers: the packet layer and the message layer.

```mermaid
flowchart TD
    subgraph "Application Layer"
        M["Message (Request, Notify, Response, Push)"]
    end
    
    subgraph "Transport Layer"
        P["Packet (Handshake, Data, Heartbeat, etc.)"]
    end
    
    subgraph "Network Layer"
        R["Raw Bytes"]
    end
    
    M <--"Encode/Decode"--> P
    P <--"Encode/Decode"--> R
```

### Packet Protocol

Packets represent the transport layer, defining how data is transmitted over the network.

#### Packet Types

| Type        | Value | Description                                 |
|-------------|-------|---------------------------------------------|
| Handshake   | 0x01  | Initial connection handshake                |
| HandshakeAck| 0x02  | Handshake acknowledgment                    |
| Heartbeat   | 0x03  | Connection liveness check                   |
| Data        | 0x04  | Actual message data                         |
| Kick        | 0x05  | Disconnection notification                  |

#### Packet Structure

```go
type Packet struct {
    Type   Type
    Length int
    Data   []byte
}
```

Sources: [internal/packet/packet.go:29-47](), [internal/packet/packet.go:52-57]()

## Message Encoding and Decoding

The encoding and decoding processes convert between high-level message objects and binary data for network transmission.

### Packet Encoding

Network packets follow this binary format:

```mermaid
flowchart LR
    subgraph "Packet Header"
        T["Type<br>(1 byte)"]
        L["Length<br>(3 bytes)"]
    end
    
    subgraph "Packet Data"
        D["Data<br>(variable length)"]
    end
    
    T --> L --> D
```

The binary protocol is optimized for network efficiency, with a minimal 4-byte header:
- 1 byte for packet type
- 3 bytes for data length in big-endian format

Sources: [internal/codec/codec.go:108-127]()

### Message Encoding

Messages are encoded with a more complex structure that depends on the message type:

```mermaid
flowchart LR
    subgraph "Message Header"
        F["Flag<br>(1 byte)"]
        ID["Message ID<br>(Variable)"]
        R["Route<br>(Variable)"]
    end
    
    subgraph "Message Body"
        D["Payload<br>(Variable)"]
    end
    
    F --> ID --> R --> D
```

The flag byte contains:
- Bits 1-3: Message type (Request, Notify, Response, Push)
- Bit 0: Route compression flag

The presence of Message ID and Route depends on the message type:
- Request/Response include Message ID
- Request/Notify/Push include Route

Sources: [internal/message/message.go:107-161]()

## Message Processing Flow

Messages flow through the system following a structured path from client to server and back.

```mermaid
sequenceDiagram
    participant C as "Client"
    participant G as "Gate Node"
    participant P as "Message Pipeline"
    participant H as "Handler"
    participant B as "Backend Node"
    
    C->>G: WebSocket/TCP Packet
    G->>G: Decode Packet to Message
    
    alt Local Processing
        G->>P: Process Message
        P->>H: Invoke Handler
        H->>G: Generate Response
        G->>C: Encode & Send Response
    else Remote Processing
        G->>B: Forward Message via gRPC
        B->>P: Process Message
        P->>H: Invoke Handler
        H->>B: Generate Response
        B->>G: Return Response
        G->>C: Encode & Send Response
    end
```

The message processing journey:

1. Client sends binary packet to gate node
2. Gate node decodes packet to extract message
3. Message is processed according to its type and route
4. For routable messages (Request, Notify, Push), the appropriate handler is located
5. Handler processes the message and generates a response (for Request types)
6. Response follows reverse path back to client

Sources: [internal/message/message.go:92-96](), [internal/message/message.go:163-225]()

## Route Compression

Route compression is a key optimization technique that minimizes network overhead by replacing string-based routes with numeric codes.

### How Route Compression Works

```mermaid
flowchart TD
    subgraph "Uncompressed Route"
        SR["String Route<br>e.g. 'room.join'"]
        LF["Length Field<br>(1 byte)"]
        RD["Route Data<br>(Variable Length)"]
    end
    
    subgraph "Compressed Route"
        CR["Compressed Route<br>Flag = 1"]
        RC["Route Code<br>(2 bytes)"]
    end
    
    subgraph "Dictionary"
        DIC["Route to Code Mapping<br>routes[string] = uint16<br>codes[uint16] = string"]
    end
    
    SR -->|"Encoding"| DIC
    DIC -->|"Lookup"| RC
    RC -->|"Decoding"| DIC -->|"Reverse Lookup"| SR
```

Route compression reduces network traffic by:
1. Establishing a dictionary of routes to numeric codes
2. Replacing string routes (e.g., "room.join") with 2-byte codes
3. Setting a compression flag in the message header
4. Using the dictionary for encoding and decoding

Sources: [internal/message/message.go:61-64](), [internal/message/message.go:227-253]()

## Integration with Session and Component Systems

Message processing integrates closely with Nano's session and component systems to enable seamless application development.

```mermaid
flowchart LR
    subgraph "Client Connection"
        C["Client"]
        S["Session"]
    end
    
    subgraph "Message Handling"
        M["Message"]
        P["Pipeline"]
    end
    
    subgraph "Business Logic"
        COM["Component"]
        H["Handler"]
    end
    
    C <-->|"Packets"| S
    S <-->|"Messages"| P
    P -->|"Route"| COM
    COM -->|"Method"| H
    H -->|"Process"| M
```

The message processing pipeline:

1. Session receives raw packets from client connections
2. Packets are decoded into messages
3. Messages are routed to appropriate components based on route
4. Component handler methods process messages
5. Handler can generate response messages that flow back to the client

Sources: [internal/message/message.go:74-91]()

## Error Handling

The message processing system defines several errors to handle various failure scenarios:

| Error | Description |
|-------|-------------|
| ErrWrongMessageType | Encountered an invalid message type |
| ErrInvalidMessage | Message format is invalid |
| ErrRouteInfoNotFound | Compressed route code not found in dictionary |
| ErrWrongMessage | Malformed message structure |

These errors help diagnose issues in message encoding, decoding, and routing.

Sources: [internal/message/message.go:66-72]()

## Performance Considerations

The message processing system is designed for high performance:

1. **Minimal Allocations**: The codec system avoids unnecessary memory allocations
2. **Binary Protocol**: Uses an efficient binary protocol to minimize network overhead
3. **Route Compression**: Reduces network traffic by compressing route strings
4. **Variable-Length Encoding**: Uses variable-length encoding for message IDs to save bandwidth

The system is capable of handling high volumes of messages with low latency, making it suitable for real-time applications.

Sources: [internal/codec/codec.go:30-34](), [internal/message/message.go:43-48]()

## Protocol Specification Reference

For complete details on the Nano communication protocol, refer to the protocol specification document available in the repository:
[https://github.com/lonnng/nano/blob/master/docs/communication_protocol.md](https://github.com/lonnng/nano/blob/master/docs/communication_protocol.md)

Sources: [internal/message/message.go:119](), [internal/message/message.go:164]()

---

