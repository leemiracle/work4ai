<!-- source: DeepWiki mcp.deepwiki.com · repo colyseus/colyseus · page 12 Error Handling · fetched 2026-11-12 -->

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bundles/colyseus/test/Integration.test.ts
- bundles/colyseus/test/Room.test.ts
- bundles/colyseus/test/RoomIntegration.test.ts
- bundles/colyseus/test/Server.test.ts
- bundles/colyseus/test/Stats.test.ts
- bundles/colyseus/test/sdk/HTTP.test.ts
- packages/core/src/Protocol.ts
- packages/sdk/src/Client.ts
- packages/sdk/src/HTTP.ts
- packages/sdk/src/core/utils.ts
- packages/sdk/src/errors/Errors.ts
- packages/sdk/src/index.ts
- packages/sdk/test/client.test.ts
- packages/sdk/test/http.test.ts
- packages/sdk/test/util.ts

</details>



This page documents the error handling mechanisms in Colyseus, explaining how exceptions are caught, processed, and reported in various parts of the system. Error handling in Colyseus is designed to prevent crashes and provide developers with detailed information about what went wrong.

## Overview

Colyseus provides a comprehensive error handling system that catches exceptions in all Room lifecycle methods and provides structured information about these errors. This allows developers to handle errors gracefully without having to wrap every callback in try/catch blocks.

```mermaid
flowchart TD
    subgraph "Room Lifecycle Methods"
        onCreate["onCreate()"]
        onAuth["onAuth()"]
        onJoin["onJoin()"]
        onLeave["onLeave()"]
        onDispose["onDispose()"]
        onMessage["onMessage()"]
        timedEvents["Timed Events (setTimeout, setInterval)"]
        simulationInterval["Simulation Interval"]
    end

    subgraph "Error Handling System"
        wrapTryCatch["wrapTryCatch()"]
        exceptionTypes["Specialized Exception Types"]
        onUncaughtException["onUncaughtException()"]
    end

    onCreate -->|"Errors"| wrapTryCatch
    onAuth -->|"Errors"| wrapTryCatch
    onJoin -->|"Errors"| wrapTryCatch
    onLeave -->|"Errors"| wrapTryCatch
    onDispose -->|"Errors"| wrapTryCatch
    onMessage -->|"Errors"| wrapTryCatch
    timedEvents -->|"Errors"| wrapTryCatch
    simulationInterval -->|"Errors"| wrapTryCatch

    wrapTryCatch -->|"Creates"| exceptionTypes
    exceptionTypes -->|"Passed to"| onUncaughtException
```

Sources: [packages/core/src/utils/Utils.ts:125-148](), [packages/core/src/errors/RoomExceptions.ts:1-106](), [bundles/colyseus/test/ExceptionHandling.test.ts:1-473]()

## Exception Types

Colyseus defines specialized exception types for different parts of the Room lifecycle. Each exception type contains relevant context data to help diagnose the issue.

```mermaid
classDiagram
    class RoomException {
        <<interface>>
    }
    
    class OnCreateException {
        +Error cause
        +string message
        +object options
    }
    
    class OnAuthException {
        +Error cause
        +string message
        +Client client
        +object options
    }
    
    class OnJoinException {
        +Error cause
        +string message
        +Client client
        +object options
        +object auth
    }
    
    class OnLeaveException {
        +Error cause
        +string message
        +Client client
        +boolean consented
    }
    
    class OnDisposeException {
        +Error cause
        +string message
    }
    
    class OnMessageException {
        +Error cause
        +string message
        +Client client
        +any payload
        +string type
    }
    
    class SimulationIntervalException {
        +Error cause
        +string message
    }
    
    class TimedEventException {
        +Error cause
        +string message
        +any[] args
    }
    
    RoomException <|-- OnCreateException
    RoomException <|-- OnAuthException
    RoomException <|-- OnJoinException
    RoomException <|-- OnLeaveException
    RoomException <|-- OnDisposeException
    RoomException <|-- OnMessageException
    RoomException <|-- SimulationIntervalException
    RoomException <|-- TimedEventException
```

Sources: [packages/core/src/errors/RoomExceptions.ts:1-106]()

### Detail of Exception Types

| Exception Type | Purpose | Contextual Information |
|----------------|---------|------------------------|
| `OnCreateException` | Errors during room creation | Creation options |
| `OnAuthException` | Errors during client authentication | Client reference, auth options |
| `OnJoinException` | Errors during client joining | Client reference, join options, auth data |
| `OnLeaveException` | Errors during client leaving | Client reference, consented flag |
| `OnDisposeException` | Errors during room disposal | None |
| `OnMessageException` | Errors in message handlers | Client reference, message type, message payload |
| `SimulationIntervalException` | Errors in simulation loop | None |
| `TimedEventException` | Errors in timed events | Original function arguments |

Sources: [packages/core/src/errors/RoomExceptions.ts:1-106]()

## Error Handling Mechanism

Colyseus uses a `wrapTryCatch` utility function to wrap all Room lifecycle methods and catch any errors that occur. This function handles both synchronous and asynchronous errors.

```mermaid
sequenceDiagram
    participant Room as Room Instance
    participant wrapTryCatch as wrapTryCatch Function
    participant Exception as Exception Classes
    participant Handler as onUncaughtException
    
    Note over Room,Handler: Synchronous error flow
    Room->>wrapTryCatch: Call lifecycle method
    activate wrapTryCatch
    wrapTryCatch->>wrapTryCatch: try { method() }
    wrapTryCatch-->>Exception: Create specialized exception
    wrapTryCatch->>Handler: Call onUncaughtException
    deactivate wrapTryCatch
    
    Note over Room,Handler: Asynchronous error flow
    Room->>wrapTryCatch: Call async lifecycle method
    activate wrapTryCatch
    wrapTryCatch->>wrapTryCatch: Promise from method()
    wrapTryCatch->>wrapTryCatch: .catch()
    wrapTryCatch-->>Exception: Create specialized exception
    wrapTryCatch->>Handler: Call onUncaughtException
    deactivate wrapTryCatch
```

Sources: [packages/core/src/utils/Utils.ts:125-148]()

### The `wrapTryCatch` Function

The `wrapTryCatch` function is the core of the error handling system. It:

1. Wraps a method in a try/catch block
2. Detects if the method returns a Promise (for async methods)
3. Catches any errors (sync or async)
4. Creates a specialized exception with context data
5. Calls a provided error handler
6. Optionally rethrows the error

The function signature is:

```typescript
function wrapTryCatch(
  method: Function,
  onError: (error: RoomException, methodName: string) => void,
  exceptionClass: Type<RoomException>,
  methodName: string,
  rethrow: boolean = false,
  ...additionalErrorArgs: any[]
)
```

Sources: [packages/core/src/utils/Utils.ts:125-148]()

## Room Lifecycle Error Handling

Errors are caught in all phases of the Room lifecycle:

### Room Creation and Setup

* `onCreate`: Errors during room initialization
* `onAuth`: Errors during client authentication
* `onJoin`: Errors when a client joins the room

### During Room Operation

* `onMessage`: Errors in message handlers
* Timed events: Errors in `setTimeout` and `setInterval` callbacks
* Simulation interval: Errors in the simulation loop

### Room Shutdown

* `onLeave`: Errors when a client leaves the room
* `onDispose`: Errors when a room is being disposed

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:29-278]()

## Custom Error Handling

Rooms can implement the `onUncaughtException` method to customize error handling. This method receives the specialized exception object and the name of the method where the error occurred.

```typescript
onUncaughtException(error: RoomException, methodName: string): void {
  // Custom error handling code here
  console.error(`Error in ${methodName}:`, error.message);
  
  // You might want to:
  // - Log the error to a monitoring service
  // - Notify clients about the error
  // - Take corrective actions based on the error type
}
```

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:36-39]()

## Error Handling in Asynchronous Methods

Colyseus handles errors in both synchronous and asynchronous methods. For asynchronous methods (those that return Promises), errors are caught from the Promise's reject path.

```mermaid
flowchart TB
    subgraph "Async Method Execution"
        async["Async Method"]
        promise["Promise"]
        resolved["Resolved Value"]
        rejected["Rejected/Error"]
    end
    
    subgraph "Error Handling"
        catch["wrapTryCatch .catch()"]
        exception["Create Exception"]
        handler["Call onUncaughtException"]
    end
    
    async -->|"returns"| promise
    promise -->|"success"| resolved
    promise -->|"error"| rejected
    rejected -->|"triggers"| catch
    catch --> exception
    exception --> handler
```

Sources: [packages/core/src/utils/Utils.ts:136-142](), [bundles/colyseus/test/ExceptionHandling.test.ts:157-182]()

## Error Handling in Timed Events

Errors in timed events (`setTimeout` and `setInterval` callbacks) are also caught and wrapped in a `TimedEventException`. The exception includes the original arguments passed to the timed event function.

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:280-388]()

## Graceful Shutdown and Error Handling

During graceful shutdown, Colyseus ensures that errors in `onLeave` and `onDispose` methods are properly caught and don't interfere with the shutdown process. This ensures that all cleanup operations can complete even if some encounter errors.

Sources: [bundles/colyseus/test/GracefulShutdown.test.ts:1-114]()

## Best Practices

1. **Implement `onUncaughtException`**: Always implement this method in your rooms to handle errors appropriately.

2. **Use Specific Error Types**: When throwing errors, use descriptive error types to make debugging easier.

3. **Provide Error Context**: Include relevant context information when throwing errors.

4. **Handle Async Errors**: Remember that asynchronous errors in Promises need proper error handling.

5. **Graceful Degradation**: Design your rooms to continue functioning even if some operations fail.

6. **Log All Errors**: Ensure errors are logged for monitoring and debugging purposes.

7. **Notify Clients When Appropriate**: Consider notifying clients of errors that impact their experience.

Sources: [bundles/colyseus/test/ExceptionHandling.test.ts:1-473]()

## Global Error Handling

Besides the Room-specific error handling, Colyseus also provides a global error handling mechanism through the `registerGracefulShutdown` utility. This handles uncaught exceptions at the process level and ensures a clean shutdown.

```typescript
registerGracefulShutdown(callback: (err?: Error) => void)
```

This function:
1. Registers a handler for uncaught exceptions
2. Registers handlers for process signals (SIGINT, SIGTERM, SIGUSR2)
3. Calls the provided callback when these events occur

Sources: [packages/core/src/utils/Utils.ts:26-37]()

## Error Retry Mechanism

Colyseus provides a `retry` utility function that allows operations to be retried a specified number of times if they fail with certain types of errors.

```typescript
retry<T>(
  cb: Function,
  maxRetries: number = 3,
  errorWhiteList: any[] = [],
  retries: number = 0
): Promise<T>
```

This is useful for operations that might fail temporarily due to network issues or other transient errors.

Sources: [packages/core/src/utils/Utils.ts:39-64]()

---

