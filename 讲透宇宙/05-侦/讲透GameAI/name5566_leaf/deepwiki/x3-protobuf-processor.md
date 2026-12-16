<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · extra page Protobuf Processor · fetched 2026-11-12 -->

# Protobuf Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Introduction

The Protobuf Processor is a message processing component in the Leaf framework that handles Protocol Buffer (protobuf) message serialization, deserialization, and routing. It implements the Processor interface defined in the network package, providing an efficient binary encoding mechanism for network messages.

For information about the general Processor interface, see [Processor Interface](#4.4.1). For the JSON-based alternative, see [JSON Processor](#4.4.2).

Sources: [network/protobuf/protobuf.go:1-187]()

## Structure and Components

The Protobuf Processor consists of several key components that work together to handle message processing:

```mermaid
classDiagram
    class Processor {
        littleEndian bool
        msgInfo []*MsgInfo
        msgID map[reflect.Type]uint16
        NewProcessor()
        SetByteOrder(littleEndian bool)
        Register(msg proto.Message) uint16
        SetRouter(msg proto.Message, msgRouter *chanrpc.Server)
        SetHandler(msg proto.Message, msgHandler MsgHandler)
        SetRawHandler(id uint16, msgRawHandler MsgHandler)
        Route(msg interface{}, userData interface{}) error
        Unmarshal(data []byte) (interface{}, error)
        Marshal(msg interface{}) ([][]byte, error)
        Range(f func(id uint16, t reflect.Type))
    }
    
    class MsgInfo {
        msgType reflect.Type
        msgRouter *chanrpc.Server
        msgHandler MsgHandler
        msgRawHandler MsgHandler
    }
    
    class MsgRaw {
        msgID uint16
        msgRawData []byte
    }
    
    class MsgHandler {
        <<typedef>>
        func([]interface{})
    }
    
    Processor --> "*" MsgInfo : contains
    Processor --> MsgRaw : processes
    MsgInfo --> MsgHandler : uses
```

**Main Components:**
- **Processor**: The main structure responsible for message registration, routing, marshaling, and unmarshaling.
- **MsgInfo**: Stores metadata about registered message types including handlers and routers.
- **MsgRaw**: Represents a raw binary message with an ID.
- **MsgHandler**: A function type for handling processed messages.

Sources: [network/protobuf/protobuf.go:17-35]()

## Message Format

Protobuf messages in the Leaf framework follow a specific binary format:

```mermaid
graph TD
    subgraph "Message Structure"
        A["Message ID (2 bytes)"] --> B["Protobuf Message Data"]
    end
```

- **Message ID**: A 2-byte identifier that maps to a specific message type
- **Protobuf Message Data**: The serialized Protocol Buffer message

The byte order (little-endian or big-endian) for the message ID can be configured using the `SetByteOrder` method.

Sources: [network/protobuf/protobuf.go:14-16](), [network/protobuf/protobuf.go:45-47]()

## Registration and Configuration

Before using the Protobuf Processor, you need to register message types and optionally configure handlers and routers.

### Creating a Processor

```go
processor := protobuf.NewProcessor()
```

### Message Registration

Each Protocol Buffer message type must be registered with the processor to assign it a unique ID:

```go
messageID := processor.Register(&MyProtobufMessage{})
```

### Handler Configuration

There are three ways to handle messages:

1. **Router**: Route the message to a ChanRPC server
   ```go
   processor.SetRouter(&MyProtobufMessage{}, chanRPCServer)
   ```

2. **Handler Function**: Process the message with a custom handler function
   ```go
   processor.SetHandler(&MyProtobufMessage{}, myHandlerFunc)
   ```

3. **Raw Handler**: Process raw binary messages without unmarshaling
   ```go
   processor.SetRawHandler(messageID, myRawHandlerFunc)
   ```

Sources: [network/protobuf/protobuf.go:37-99]()

## Message Processing Flow

The Protobuf Processor handles messages in the following sequence:

```mermaid
flowchart TD
    subgraph "Unmarshal (Inbound)"
        A["Binary Data"] --> B["Extract Message ID"]
        B --> C{"Raw Handler?"}
        C -->|"Yes"| D["Return as MsgRaw"]
        C -->|"No"| E["Unmarshal Protobuf Data"]
        E --> F["Return Message Object"]
    end
    
    subgraph "Route (Processing)"
        G["Message Object"] --> H{"Is MsgRaw?"}
        H -->|"Yes"| I["Call Raw Handler"]
        H -->|"No"| J["Get Message Type/ID"]
        J --> K{"Handler Exists?"}
        K -->|"Yes"| L["Call Handler"]
        J --> M{"Router Exists?"}
        M -->|"Yes"| N["Call Router.Go()"]
    end
    
    subgraph "Marshal (Outbound)"
        O["Message Object"] --> P["Get Message ID"]
        P --> Q["Generate ID Bytes"]
        Q --> R["Marshal Message to Protobuf"]
        R --> S["Return ID + Data"]
    end
```

Sources: [network/protobuf/protobuf.go:101-186]()

## API Reference

### Core Methods

| Method | Description | Thread-Safety |
|--------|-------------|---------------|
| `NewProcessor()` | Creates a new Protobuf Processor | N/A |
| `SetByteOrder(littleEndian bool)` | Sets the byte order for message IDs | Not thread-safe |
| `Register(msg proto.Message) uint16` | Registers a message type and returns its ID | Not thread-safe |
| `SetRouter(msg proto.Message, msgRouter *chanrpc.Server)` | Sets a ChanRPC router for a message type | Not thread-safe |
| `SetHandler(msg proto.Message, msgHandler MsgHandler)` | Sets a handler function for a message type | Not thread-safe |
| `SetRawHandler(id uint16, msgRawHandler MsgHandler)` | Sets a raw handler for a message ID | Not thread-safe |
| `Route(msg interface{}, userData interface{}) error` | Routes a message to its handler | Thread-safe |
| `Unmarshal(data []byte) (interface{}, error)` | Deserializes binary data to a message | Thread-safe |
| `Marshal(msg interface{}) ([][]byte, error)` | Serializes a message to binary data | Thread-safe |
| `Range(f func(id uint16, t reflect.Type))` | Iterates over all registered message types | Thread-safe |

Sources: [network/protobuf/protobuf.go:37-186]()

## Integration with Network Layer

The Protobuf Processor implements the Processor interface defined in `network/processor.go`, allowing it to be used with the network components of the Leaf framework:

```mermaid
flowchart TB
    subgraph "Network Layer"
        A["TCP/WebSocket Connection"]
        B["Agent"]
    end
    
    subgraph "Processor Interface"
        C["Route()"]
        D["Unmarshal()"]
        E["Marshal()"]
    end
    
    subgraph "Protobuf Processor"
        F["protobuf.Processor"]
    end
    
    A --> B
    B -->|"Read Data"| D
    D -->|"Message Object"| C
    C -->|"Handler/Router"| G["Message Handling Logic"]
    B -->|"Write Message"| E
    F -.->|"implements"| C
    F -.->|"implements"| D
    F -.->|"implements"| E
```

Sources: [network/processor.go:3-10](), [network/protobuf/protobuf.go:101-179]()

## Implementation Details

### Message Registration and Lookup

The Processor maintains two data structures for message management:
- `msgInfo`: A slice of `MsgInfo` structures, indexed by message ID
- `msgID`: A map from message type to message ID for quick lookup

When a message is registered, it's assigned an auto-incremented ID (the index in the `msgInfo` slice), and this mapping is stored in the `msgID` map.

Sources: [network/protobuf/protobuf.go:17-21](), [network/protobuf/protobuf.go:50-68]()

### Message Unmarshaling

During unmarshaling, the Processor:
1. Extracts the 2-byte message ID from the beginning of the data
2. Looks up the corresponding `MsgInfo` for that ID
3. If a raw handler is registered, returns a `MsgRaw` structure
4. Otherwise, creates a new instance of the message type and unmarshals the data into it

Sources: [network/protobuf/protobuf.go:132-156]()

### Message Marshaling

During marshaling, the Processor:
1. Looks up the message ID for the given message type
2. Creates a 2-byte ID header with the appropriate byte order
3. Marshals the message data using Protocol Buffers
4. Returns the ID header and message data as separate byte slices

Sources: [network/protobuf/protobuf.go:159-179]()

## Usage Considerations

### Performance

Protocol Buffers offer several advantages compared to JSON:
- Smaller message size
- Faster serialization and deserialization
- Strongly typed messages

### Limitations

- Requires message schema definition (`.proto` files)
- Less human-readable binary format
- Message types must be registered before use

### Thread Safety

Most configuration methods are not thread-safe and should only be called during initialization:
- `SetByteOrder`
- `Register`
- `SetRouter`
- `SetHandler`
- `SetRawHandler`

The operational methods are thread-safe and can be called from any goroutine:
- `Route`
- `Unmarshal`
- `Marshal`
- `Range`

Sources: [network/protobuf/protobuf.go:44-99](), [network/protobuf/protobuf.go:101-186]()

## Related Components

The Protobuf Processor is part of Leaf's network message processing system and works alongside other components:

| Component | Relationship |
|-----------|--------------|
| [Processor Interface](#4.4.1) | Interface implemented by the Protobuf Processor |
| [JSON Processor](#4.4.2) | Alternative processor using JSON encoding |
| [Network Layer](#4) | Uses processors for message handling |
| [Gate System](#5) | Configures and uses processors for client communication |

Sources: [network/processor.go:3-10]()

---

