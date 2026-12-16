<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · extra page Processor Interface · fetched 2026-11-12 -->

# Processor Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- network/json/json.go
- network/processor.go
- network/protobuf/protobuf.go

</details>



## Purpose and Scope

The Processor Interface is a core component of Leaf's message processing system within the network layer. It defines a contract for encoding and decoding network messages and routing them to appropriate handlers. This page covers the interface definition, its role in the architecture, and how different implementations handle message processing. 

For detailed information about specific processor implementations, see [JSON Processor](#4.4.2) and [Protobuf Processor](#4.4.3).

Sources: [network/processor.go:1-10]()

## Interface Definition

The Processor interface is defined in the `network` package and consists of three essential methods that all processor implementations must provide:

```go
type Processor interface {
    // must goroutine safe
    Route(msg interface{}, userData interface{}) error
    // must goroutine safe
    Unmarshal(data []byte) (interface{}, error)
    // must goroutine safe
    Marshal(msg interface{}) ([][]byte, error)
}
```

Each method serves a specific purpose:

1. **Unmarshal**: Converts raw network bytes into structured message objects that can be processed by the application
2. **Route**: Directs decoded messages to the appropriate handler or module based on message type or ID
3. **Marshal**: Transforms structured message objects into byte slices ready for network transmission

All methods must be goroutine-safe to support concurrent processing of messages.

Sources: [network/processor.go:3-10]()

## Role in the Architecture

The Processor interface sits at a critical junction in the message handling pipeline of the Leaf framework.

```mermaid
flowchart TD
    Client["Game Client"] <--> Network["Network Connection"]
    
    subgraph "Leaf Framework"
        Network <--> Agent["Agent (Gate Module)"]
        Agent -->|"Raw bytes"| Process["Processor.Unmarshal()"]
        Process -->|"Structured message"| Route["Processor.Route()"]
        Route -->|"Handler invocation"| Handler["Message Handlers"]
        
        Application["Application Code"] -->|"Creates message"| Marshal["Processor.Marshal()"]
        Marshal -->|"Encoded bytes"| Agent1["Agent (for sending)"]
        Agent1 --> Network1["Network Connection"]
    end
```

Title: Message Processing Flow Through Processor Interface

Sources: [network/processor.go:1-10](), [network/json/json.go:96-173](), [network/protobuf/protobuf.go:101-179]()

## Processor Components

Typical implementations of the Processor interface include several common components to manage message registration, routing, and handling.

```mermaid
classDiagram
    class "Processor Interface" {
        <<interface>>
        Route(msg, userData) error
        Unmarshal(data) (interface{}, error)
        Marshal(msg) ([][]byte, error)
    }
    
    class "Concrete Processor" {
        msgInfo map
        Register(msg)
        SetRouter(msg, router)
        SetHandler(msg, handler)
        SetRawHandler(id, handler)
    }
    
    class "MsgInfo" {
        msgType
        msgRouter
        msgHandler
        msgRawHandler
    }
    
    class "MsgHandler" {
        <<function>>
        func([]interface{})
    }
    
    "Processor Interface" <|-- "Concrete Processor" : implements
    "Concrete Processor" *-- "MsgInfo" : contains
    "MsgInfo" --> "MsgHandler" : references
```

Title: Common Processor Implementation Structure

Sources: [network/json/json.go:12-28](), [network/protobuf/protobuf.go:17-30]()

## Message Registration and Routing

Processor implementations maintain information about message types through a registration system. Each message type is assigned an identifier (either string-based or numeric) and associated with handlers and routers.

### Registration Process

```mermaid
sequenceDiagram
    participant App as Application
    participant Processor as Message Processor
    participant Router as ChanRPC Router
    
    App->>Processor: Register(messageType)
    Note over Processor: Store message type info
    
    App->>Processor: SetRouter(messageType, router)
    Processor->>Processor: Associate message with router
    
    App->>Processor: SetHandler(messageType, handler)
    Processor->>Processor: Associate message with handler
```

Title: Message Registration Process

Sources: [network/json/json.go:36-94](), [network/protobuf/protobuf.go:49-99]()

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Client as Game Client
    participant Network as Network Connection
    participant Processor as Message Processor
    participant Handler as Message Handler
    participant Module as Game Module
    
    Client->>Network: Send data
    Network->>Processor: Raw data bytes
    
    Processor->>Processor: Unmarshal(data)
    Note over Processor: Decode data to message object
    
    Processor->>Processor: Route(msg, userData)
    
    alt Direct Handler
        Processor->>Handler: Invoke msgHandler
    else ChanRPC Router
        Processor->>Module: Go(msgType, msg, userData)
    else Raw Handler
        Processor->>Handler: Invoke msgRawHandler
    end
    
    Module-->>Network: Response message
    Network-->>Client: Send response
```

Title: Message Processing Flow

Sources: [network/json/json.go:96-156](), [network/protobuf/protobuf.go:101-156]()

## Available Implementations

The Leaf framework provides two standard processor implementations:

| Processor | Identifier Type | Message Format | Package |
|-----------|----------------|----------------|---------|
| JSON      | String (type name) | JSON objects with type as key | network/json |
| Protobuf  | Numeric (uint16) | Binary with 2-byte ID prefix | network/protobuf |

### Key Differences

1. **Message Identification**:
   - JSON: Uses the message struct name as the identifier
   - Protobuf: Uses a numeric ID assigned during registration

2. **Message Format**:
   - JSON: `{"MessageName": {"field1": value1, "field2": value2, ...}}`
   - Protobuf: `[2-byte ID][serialized protobuf data]`

3. **Performance**:
   - Protobuf typically offers better performance and smaller message size
   - JSON provides better human readability and easier debugging

Sources: [network/json/json.go:1-173](), [network/protobuf/protobuf.go:1-187]()

## Implementation Details

Both processor implementations follow a similar pattern but with format-specific differences:

### Message Information Storage

```mermaid
flowchart LR
    subgraph "JSON Processor"
        JSONProc["Processor"] --> JSONMap["msgInfo map[string]*MsgInfo"]
        JSONMap --> JSONInfo["MsgInfo"]
    end
    
    subgraph "Protobuf Processor"
        PBProc["Processor"] --> PBSlice["msgInfo []*MsgInfo"]
        PBProc --> PBMap["msgID map[reflect.Type]uint16"]
        PBSlice --> PBInfo["MsgInfo"]
    end
    
    JSONInfo --> H1["msgType\nmsgRouter\nmsgHandler\nmsgRawHandler"]
    PBInfo --> H2["msgType\nmsgRouter\nmsgHandler\nmsgRawHandler"]
```

Title: Message Information Storage in Processor Implementations

Sources: [network/json/json.go:12-21](), [network/protobuf/protobuf.go:17-28]()

### Handler Types

Both processors support three types of message handling mechanisms:

1. **Direct Handler**: A function directly invoked when a message is received
2. **Router**: A `chanrpc.Server` that routes messages to modules
3. **Raw Handler**: A function for handling raw message data before standard processing

Sources: [network/json/json.go:96-127](), [network/protobuf/protobuf.go:101-129]()

## Usage Example

To use a processor in your Leaf application:

1. Create a new processor instance
2. Register your message types
3. Set up handlers and/or routers for each message type
4. Connect the processor to your network components

For JSON:
```go
// Create processor
jsonProcessor := json.NewProcessor()

// Register message type
jsonProcessor.Register(&MyMessage{})

// Set router or handler
jsonProcessor.SetRouter(&MyMessage{}, myModule.ChanRPC)
jsonProcessor.SetHandler(&MyMessage{}, func(args []interface{}) {
    // Handle message
})
```

For Protobuf:
```go
// Create processor
pbProcessor := protobuf.NewProcessor()

// Register message type
msgID := pbProcessor.Register(&pb.MyMessage{})

// Set router or handler
pbProcessor.SetRouter(&pb.MyMessage{}, myModule.ChanRPC)
pbProcessor.SetHandler(&pb.MyMessage{}, func(args []interface{}) {
    // Handle message
})
```

Sources: [network/json/json.go:30-94](), [network/protobuf/protobuf.go:37-99]()

## Best Practices

1. **Thread Safety**: 
   - The processor interface methods must be goroutine-safe
   - Avoid modifying registration information after initialization

2. **Message Design**:
   - Create clear message type definitions
   - Use appropriate field types based on your chosen processor
   - Consider performance implications when choosing between JSON and Protobuf

3. **Handler Implementation**:
   - Keep handlers focused on a single responsibility
   - Use the appropriate handler type based on your needs
   - For complex logic, prefer router-based handlers to direct handlers

Sources: [network/processor.go:3-10](), [network/json/json.go:36-94](), [network/protobuf/protobuf.go:44-99]()

## Summary

The Processor interface is a critical component in Leaf's network layer that provides a standardized way to handle message serialization and routing. The framework provides two implementations (JSON and Protobuf) that offer different tradeoffs in terms of performance, human readability, and ease of use. Understanding the Processor interface is essential for building effective network communication in Leaf applications.

---

