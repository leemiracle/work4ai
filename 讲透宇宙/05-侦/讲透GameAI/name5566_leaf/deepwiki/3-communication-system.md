<!-- source: DeepWiki mcp.deepwiki.com · repo name5566/leaf · page 3 Communication System · fetched 2026-11-12 -->

# Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL_EN.md
- TUTORIAL_ZH.md
- chanrpc/chanrpc.go

</details>



The Communication System in Leaf provides a lightweight, channel-based Remote Procedure Call (RPC) mechanism that enables inter-module communication in a safe and efficient manner. This system allows modules running in separate goroutines to communicate without dealing with complex synchronization issues or race conditions.

For information about message processing and network handling, see [Network Layer](#4). For information about module lifecycle management, see [Core Module System](#2).

## Overview

Leaf's communication system is based on the Channel RPC (`chanrpc`) package, which implements an RPC mechanism using Go's channels. This design enables:

- Modules to register functions that can be called by other modules
- Synchronous calls that wait for function execution and return results
- Asynchronous calls with callbacks for handling responses
- "Go" calls that execute without waiting for results

The system is designed to be goroutine-safe, making it ideal for the module-based architecture of Leaf.

Sources: [chanrpc/chanrpc.go:1-42](), [TUTORIAL_ZH.md:19-20]()

## Key Components

### Component Structure

```mermaid
classDiagram
    class Server {
        +functions map[interface{}]interface{}
        +ChanCall chan *CallInfo
        +Register(id interface{}, f interface{})
        +Go(id interface{}, args ...interface{})
        +Call0(id interface{}, args ...interface{}) error
        +Call1(id interface{}, args ...interface{}) (interface{}, error)
        +CallN(id interface{}, args ...interface{}) ([]interface{}, error)
    }
    
    class Client {
        +s *Server
        +chanSyncRet chan *RetInfo
        +ChanAsynRet chan *RetInfo
        +pendingAsynCall int
        +Call0(id interface{}, args ...interface{}) error
        +Call1(id interface{}, args ...interface{}) (interface{}, error)
        +CallN(id interface{}, args ...interface{}) ([]interface{}, error)
        +AsynCall(id interface{}, args ...interface{})
    }
    
    class CallInfo {
        +f interface{}
        +args []interface{}
        +chanRet chan *RetInfo
        +cb interface{}
    }
    
    class RetInfo {
        +ret interface{}
        +err error
        +cb interface{}
    }
    
    Server -- CallInfo : processes
    Client -- RetInfo : receives
    Client --> Server : attaches to
```

Sources: [chanrpc/chanrpc.go:13-42]()

### Server Component

The Server component is responsible for:
- Registering functions that can be called remotely
- Processing incoming calls through its `ChanCall` channel
- Executing functions and returning results

As noted in the code comments, one server should run per goroutine as it is not goroutine-safe.

Sources: [chanrpc/chanrpc.go:13-22](), [chanrpc/chanrpc.go:11-12]()

### Client Component

The Client component is responsible for:
- Making calls to functions registered on a server
- Handling return values from synchronous calls
- Managing callbacks for asynchronous calls

Like the Server, one client should run per goroutine as it is not goroutine-safe.

Sources: [chanrpc/chanrpc.go:44-49](), [chanrpc/chanrpc.go:12]()

### Communication Flow Between Modules

```mermaid
graph TD
    subgraph "Module A"
        A["Module A"] --> A_Skel["Skeleton"]
        A_Skel --> A_ChanRPCServer["ChanRPC Server"]
        A_Skel --> A_ChanRPCClient["ChanRPC Client"]
    end
    
    subgraph "Module B"
        B["Module B"] --> B_Skel["Skeleton"]
        B_Skel --> B_ChanRPCServer["ChanRPC Server"]
        B_Skel --> B_ChanRPCClient["ChanRPC Client"]
    end
    
    A_ChanRPCClient -->|"Call0/Call1/CallN/AsynCall/Go"| B_ChanRPCServer
    B_ChanRPCClient -->|"Call0/Call1/CallN/AsynCall/Go"| A_ChanRPCServer
```

Sources: [TUTORIAL_ZH.md:346-350](), [TUTORIAL_ZH.md:362-373]()

## Call Types

The Channel RPC system supports three types of calls:

| Call Type | Method | Description | Behavior |
|-----------|--------|-------------|----------|
| Synchronous | `Call0`, `Call1`, `CallN` | Blocks until function completes | Waits for return values and errors |
| Asynchronous | `AsynCall` | Non-blocking with callback | Provides callback for handling results |
| Go | `Go` | Fire-and-forget | Doesn't wait for execution or handle returns |

Sources: [chanrpc/chanrpc.go:155-167](), [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:322-349](), [chanrpc/chanrpc.go:138-152]()

### Synchronous Call Flow

```mermaid
sequenceDiagram
    participant Caller as "Caller Module"
    participant Client as "ChanRPC Client"
    participant Server as "ChanRPC Server"
    participant Function as "Target Function"
    
    Caller->>Client: Call1("functionName", args)
    Client->>Client: Create CallInfo
    Client->>Server: Send CallInfo to ChanCall
    Client->>Client: Wait on chanSyncRet
    Server->>Server: Receive from ChanCall
    Server->>Function: Execute function with args
    Function-->>Server: Return result
    Server->>Server: Create RetInfo
    Server->>Client: Send RetInfo to chanSyncRet
    Client-->>Caller: Return result and error
```

Sources: [chanrpc/chanrpc.go:246-301](), [chanrpc/chanrpc.go:99-128]()

## Server API

### Creating a Server

```go
// Create a server with a channel buffer of size 10
server := chanrpc.NewServer(10)
```

Sources: [chanrpc/chanrpc.go:51-56]()

### Registering Functions

Functions must be registered before they can be called. The system supports three types of function signatures:

```go
// No return value
server.Register("noReturn", func(args []interface{}) {
    // Implementation
})

// Single return value
server.Register("singleReturn", func(args []interface{}) interface{} {
    // Implementation
    return result
})

// Multiple return values
server.Register("multipleReturns", func(args []interface{}) []interface{} {
    // Implementation
    return []interface{}{result1, result2}
})
```

Sources: [chanrpc/chanrpc.go:67-81](), [chanrpc/chanrpc.go:16-20]()

### Processing Calls

The server processes calls through its `ChanCall` channel:

```go
// In the module's Run method
for {
    select {
    case ci := <-server.ChanCall:
        server.Exec(ci)
    case <-closeSig:
        return
    }
}
```

Sources: [chanrpc/chanrpc.go:130-135](), [chanrpc/chanrpc.go:99-128]()

## Client API

### Creating and Attaching a Client

```go
// Create a client with a buffer of size 10 for async call returns
client := chanrpc.NewClient(10)

// Attach to a server
client.Attach(server)
```

Sources: [chanrpc/chanrpc.go:186-195]()

### Making Synchronous Calls

```go
// Call with no return
err := client.Call0("functionID", arg1, arg2)

// Call with single return value
ret, err := client.Call1("functionID", arg1, arg2)

// Call with multiple return values
rets, err := client.CallN("functionID", arg1, arg2)
// Access returns: rets[0], rets[1], etc.
```

Sources: [chanrpc/chanrpc.go:246-301]()

### Making Asynchronous Calls

```go
// Async call with callback for error only
client.AsynCall("functionID", arg1, arg2, func(err error) {
    // Handle error
})

// Async call with callback for single return value
client.AsynCall("functionID", arg1, arg2, func(ret interface{}, err error) {
    // Handle return value and error
})

// Async call with callback for multiple return values
client.AsynCall("functionID", arg1, arg2, func(rets []interface{}, err error) {
    // Handle multiple return values and error
})
```

Sources: [chanrpc/chanrpc.go:322-349](), [chanrpc/chanrpc.go:303-320](), [chanrpc/chanrpc.go:352-377]()

### Making Go Calls

```go
// Go call (fire and forget)
server.Go("functionID", arg1, arg2)
```

Sources: [chanrpc/chanrpc.go:138-152]()

## Common Use Cases

### Module-to-Module Communication

In Leaf, modules typically expose their ChanRPC server to other modules:

```go
// In game/external.go
var (
    Module  = new(internal.Module)
    ChanRPC = internal.ChanRPC
)

// In game/internal/module.go
var (
    skeleton = base.NewSkeleton()
    ChanRPC  = skeleton.ChanRPCServer
)
```

This allows other modules to make calls to the module's registered functions:

```go
// Call from gate module to game module
game.ChanRPC.Go("NewAgent", agent)
```

Sources: [TUTORIAL_ZH.md:299-314](), [TUTORIAL_ZH.md:362-363]()

### Message Routing

The gate module uses ChanRPC to route messages to the appropriate module:

```go
// Register a message router in gate module
msg.Processor.SetRouter(&msg.Hello{}, game.ChanRPC)
```

Sources: [TUTORIAL_ZH.md:147-151]()

### Handler Registration

Modules register handlers for specific message types:

```go
// Register a handler for Hello message
skeleton.RegisterChanRPC(reflect.TypeOf(&msg.Hello{}), handleHello)

// Implement the handler
func handleHello(args []interface{}) {
    m := args[0].(*msg.Hello)
    a := args[1].(gate.Agent)
    
    // Process message...
}
```

Sources: [TUTORIAL_ZH.md:167-188]()

## Real-World Workflows

### Connection Handling

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    
    Client->>Gate: Connect to server
    Gate->>Game: Go("NewAgent", agent)
    Game->>Game: Register new player
    
    Client->>Gate: Disconnect
    Gate->>Game: Go("CloseAgent", agent)
    Game->>Game: Clean up player data
```

Sources: [TUTORIAL_ZH.md:362-373]()

### Message Processing

```mermaid
sequenceDiagram
    participant Client as "Game Client"
    participant Gate as "Gate Module"
    participant Game as "Game Module"
    
    Client->>Gate: Send Hello message
    Gate->>Gate: Determine message type
    Gate->>Game: Route Hello message
    Game->>Game: Process Hello message
    Game-->>Client: Send response
```

Sources: [TUTORIAL_ZH.md:137-188]()

## Best Practices

1. **Use the appropriate call type**:
   - Use `Go` for fire-and-forget operations
   - Use synchronous calls when you need the result immediately
   - Use asynchronous calls for non-blocking operations where you still need the result

2. **Register handlers in init()**:
   ```go
   func init() {
       skeleton.RegisterChanRPC("HandlerName", handlerFunc)
   }
   ```

3. **Type-assert arguments carefully**:
   ```go
   func handlerFunc(args []interface{}) {
       // Safely type-assert arguments
       arg1, ok := args[0].(SpecificType)
       if !ok {
           // Handle type assertion error
       }
   }
   ```

4. **Avoid too many cross-module calls**:
   From the tutorial: "no matter how delicate the encapsulation is, calling functions across goroutines cannot be that straight. Try not to create too many modules and interactions."

Sources: [TUTORIAL_ZH.md:388-389](), [TUTORIAL_EN.md:394-395]()

## Error Handling

The chanrpc system includes built-in error handling for panics that occur during function execution:

```go
// In Server.exec:
defer func() {
    if r := recover(); r != nil {
        // Create stack trace and error info
        err = fmt.Errorf("%v: %s", r, buf[:l])
        s.ret(ci, &RetInfo{err: fmt.Errorf("%v", r)})
    }
}()
```

When making calls, always check for errors:

```go
ret, err := client.Call1("functionName", args...)
if err != nil {
    // Handle error
}
```

Sources: [chanrpc/chanrpc.go:100-110](), [chanrpc/chanrpc.go:352-362]()

## Conclusion

The Communication System in Leaf provides a robust mechanism for inter-module communication using channel-based RPC. By understanding the different call types and usage patterns, developers can create well-structured game servers with modules that communicate efficiently and safely.

This system is essential for Leaf's architecture, where each module runs in its own goroutine and needs to communicate with other modules without complex synchronization mechanisms.

---

