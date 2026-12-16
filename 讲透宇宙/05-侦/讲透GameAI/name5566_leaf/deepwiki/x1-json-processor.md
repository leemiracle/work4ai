<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · extra page JSON Processor · fetched 2026-11-12 -->

# JSON Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Purpose and Scope

This document describes the JSON Processor component of Leaf Framework's message processing system. The JSON Processor is responsible for serializing and deserializing JSON messages, handling message routing, and managing message handlers. For information about other message processors like the Protobuf Processor, see [Protobuf Processor](#4.4.3).

Sources: [network/json/json.go:1-10]()

## Architecture Overview

The JSON Processor implements the core `Processor` interface defined in the Network Layer, providing JSON-specific message handling capabilities. It registers, routes, marshals, and unmarshals messages in JSON format.

```mermaid
flowchart TB
    subgraph "Network Layer"
        NetworkConn["Network Connection"]
        ProcessorInterface["Processor Interface"]
        
        subgraph "Message Processors"
            JsonProcessor["JSON Processor"]
            ProtobufProcessor["Protobuf Processor"]
        end
    end
    
    NetworkConn --> ProcessorInterface
    ProcessorInterface --> JsonProcessor
    ProcessorInterface --> ProtobufProcessor
    
    JsonProcessor --> |"Implements"| ProcessorInterface
```

Sources: [network/processor.go:1-10](), [network/json/json.go:1-173]()

## Core Components

The JSON Processor consists of several key structures that work together to process JSON messages:

```mermaid
classDiagram
    class Processor {
        msgInfo map[string]*MsgInfo
        +NewProcessor()
        +Register(msg interface{}) string
        +SetRouter(msg interface{}, msgRouter *chanrpc.Server)
        +SetHandler(msg interface{}, msgHandler MsgHandler)
        +SetRawHandler(msgID string, msgRawHandler MsgHandler)
        +Route(msg interface{}, userData interface{}) error
        +Unmarshal(data []byte) (interface{}, error)
        +Marshal(msg interface{}) ([][]byte, error)
    }
    
    class MsgInfo {
        msgType reflect.Type
        msgRouter *chanrpc.Server
        msgHandler MsgHandler
        msgRawHandler MsgHandler
    }
    
    class MsgRaw {
        msgID string
        msgRawData json.RawMessage
    }
    
    class MsgHandler {
        <<function>>
        func([]interface{})
    }
    
    Processor --> "many" MsgInfo : contains
    MsgInfo --> MsgHandler : uses
```

### Key Structures

| Structure | Description |
|-----------|-------------|
| `Processor` | The main processor structure that manages message information and processing |
| `MsgInfo` | Stores information about registered message types, including type, router, and handlers |
| `MsgHandler` | Function type for message handlers |
| `MsgRaw` | Structure for handling raw JSON messages |

Sources: [network/json/json.go:12-28]()

## Message Registration and Routing

### Registration Process

Before messages can be processed, they must be registered with the JSON Processor. The registration process involves:

1. Creating a message type (struct) with a proper name
2. Registering the message type with the processor
3. Optionally setting up handlers and routers for the message

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Processor as "JSON Processor"
    participant MsgInfo as "MsgInfo"
    
    App->>Processor: "NewProcessor()"
    Note over Processor: Creates processor
    
    App->>Processor: "Register(msgStruct)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>MsgInfo: "Create new MsgInfo"
    Processor->>Processor: "Store MsgInfo in msgInfo map"
    Processor-->>App: "Return msgID"
    
    App->>Processor: "SetRouter(msgStruct, router)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>Processor: "Find MsgInfo for msgID"
    Processor->>MsgInfo: "Set msgRouter"
    
    App->>Processor: "SetHandler(msgStruct, handler)"
    Processor->>Processor: "Extract msgID from struct name"
    Processor->>Processor: "Find MsgInfo for msgID"
    Processor->>MsgInfo: "Set msgHandler"
```

Sources: [network/json/json.go:30-94]()

## Message Processing Flow

When a message is received or sent, the JSON Processor handles the serialization/deserialization process:

```mermaid
flowchart TB
    subgraph "Incoming Message Flow"
        direction TB
        RawData["Raw JSON Data"] --> Unmarshal["Processor.Unmarshal()"]
        Unmarshal --> JsonMap["JSON Map with msgID"]
        JsonMap --> MsgObject["Message Object"]
        MsgObject --> Route["Processor.Route()"]
        Route --> Handler["Message Handler/Router"]
    end
    
    subgraph "Outgoing Message Flow"
        direction TB
        MsgStruct["Message Struct"] --> Marshal["Processor.Marshal()"]
        Marshal --> JsonBytes["JSON Bytes with msgID wrapper"]
        JsonBytes --> Network["Network Layer"]
    end
```

Sources: [network/json/json.go:97-173]()

## Core Functionality

### Unmarshaling (Receiving Messages)

The unmarshaling process converts raw JSON data to message structures:

1. JSON data is decoded into a map with message ID as the key
2. The processor finds the registered message type for the ID
3. If a raw handler exists, the raw data is returned
4. Otherwise, the data is unmarshaled into the appropriate message struct

The expected JSON format is:

```json
{
  "MessageName": {
    "field1": "value1",
    "field2": "value2"
  }
}
```

Where `"MessageName"` is the registered message ID (struct name).

Sources: [network/json/json.go:130-156]()

### Marshaling (Sending Messages)

The marshaling process converts message structures to JSON data:

1. The processor extracts the message ID from the struct name
2. The message is wrapped in a map with the message ID as the key
3. The map is marshaled to JSON

Sources: [network/json/json.go:159-173]()

### Message Routing

After a message is unmarshaled, it can be routed to the appropriate handler:

1. For raw messages, the raw handler is called if it exists
2. For regular messages, the handler is called if it exists
3. If a router is set, the message is sent to the router

Sources: [network/json/json.go:97-127]()

## Usage Examples

### Creating and Configuring a JSON Processor

```go
// Create a new JSON processor
jsonProcessor := json.NewProcessor()

// Define a message structure
type HelloMsg struct {
    Content string
}

// Register the message
msgID := jsonProcessor.Register(&HelloMsg{})

// Set a handler for the message
jsonProcessor.SetHandler(&HelloMsg{}, func(args []interface{}) {
    msg := args[0].(*HelloMsg)
    userData := args[1]
    // Process message...
})

// Or set a router for the message
jsonProcessor.SetRouter(&HelloMsg{}, chanRPCServer)
```

### Processing Messages

```go
// Unmarshal incoming data
data := []byte(`{"HelloMsg":{"Content":"Hello, world!"}}`)
msg, err := jsonProcessor.Unmarshal(data)
if err != nil {
    // Handle error
}

// Route the message
err = jsonProcessor.Route(msg, userData)
if err != nil {
    // Handle error
}

// Marshal a message for sending
outMsg := &HelloMsg{Content: "Response"}
bytes, err := jsonProcessor.Marshal(outMsg)
if err != nil {
    // Handle error
}
```

## Best Practices and Considerations

1. **Thread Safety**: All public methods of the JSON Processor are designed to be goroutine-safe, allowing concurrent access from multiple goroutines.

2. **Message Naming**: Message types must have proper names, as the struct name is used as the message ID.

3. **Modification Safety**: Avoid modifying the processor (registering new messages, setting handlers/routers) after it's in use for routing or marshaling.

4. **Performance**: JSON processing can be less efficient than binary formats like Protobuf for high-performance applications. Consider your performance requirements when choosing a message format.

5. **Memory Usage**: Be aware that the JSON format tends to use more memory than binary formats due to its text-based nature.

Sources: [network/json/json.go:1-173]()

## Integration with Leaf Framework

The JSON Processor is designed to integrate with other Leaf Framework components:

1. **Network Layer**: The processor implements the `Processor` interface required by the network layer.
2. **Channel RPC**: Message handlers can interact with the Channel RPC system for inter-module communication.
3. **Gate Module**: The JSON Processor can be used in conjunction with the Gate module to process client messages.

Sources: [network/processor.go:1-10](), [network/json/json.go:7-8]()

## Message Format Specification

The JSON Processor expects a specific message format for unmarshaling:

```
{
  "MessageType": {
    // message fields
  }
}
```

And produces the same format when marshaling. This wrapper format allows the processor to identify the message type without additional metadata.

Sources: [network/json/json.go:130-156](), [network/json/json.go:159-173]()

---

