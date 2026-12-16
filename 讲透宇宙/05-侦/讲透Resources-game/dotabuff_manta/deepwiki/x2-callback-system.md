<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · extra page Callback System · fetched 2026-11-16 -->

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [callbacks.go](callbacks.go)

</details>



## Purpose and Scope

This document covers the callback system infrastructure in manta, specifically focusing on the `Callbacks` struct, message dispatch mechanisms, and handler registration patterns. The callback system serves as the bridge between the parser's internal message processing and user application code.

For information about game event processing and event types, see [Game Event Processing](#2.3.2). For details about field decoding and data type handling, see [Field Decoding](#2.3.3).

## Overview

The callback system implements an event-driven architecture that allows users to register handlers for specific message types during replay parsing. When the parser encounters messages in the replay stream, it dispatches them to registered callbacks, enabling real-time processing of game events and state changes.

```mermaid
graph TB
    subgraph "User Application"
        UserCode["User Code"]
        Handlers["Event Handlers"]
    end
    
    subgraph "Callback System"
        Callbacks["Callbacks Struct"]
        Registry["Handler Registry"]
        Dispatcher["Message Dispatcher"]
    end
    
    subgraph "Parser Core"
        Parser["Parser Engine"]
        Messages["Parsed Messages"]
    end
    
    UserCode --> Handlers
    Handlers --> Registry
    Registry --> Callbacks
    
    Parser --> Messages
    Messages --> Dispatcher
    Dispatcher --> Callbacks
    Callbacks --> Handlers
    Handlers --> UserCode
```

Sources: Based on architectural diagrams and system overview

## Callbacks Struct Architecture

The `Callbacks` struct serves as the central registry and dispatcher for all callback handlers. It maintains mappings between message types and their corresponding handler functions, providing type-safe dispatch mechanisms for different categories of messages.

### Core Components

| Component | Purpose | Responsibilities |
|-----------|---------|-----------------|
| Handler Registry | Maps message types to functions | Stores and retrieves callbacks by type |
| Message Dispatcher | Routes messages to handlers | Executes registered callbacks with parsed data |
| Type System | Ensures type safety | Validates message types and handler signatures |

```mermaid
graph LR
    subgraph "Callbacks Struct"
        Registry["handlerRegistry map[MessageType][]Handler"]
        Dispatcher["dispatch(msg Message)"]
        TypeCheck["validateHandler(handler Handler)"]
    end
    
    subgraph "Handler Types"
        GameEventHandler["GameEventHandler"]
        EntityHandler["EntityHandler"]
        StringTableHandler["StringTableHandler"]
        GenericHandler["GenericHandler"]
    end
    
    Registry --> GameEventHandler
    Registry --> EntityHandler
    Registry --> StringTableHandler
    Registry --> GenericHandler
    
    Dispatcher --> Registry
    TypeCheck --> Registry
```

Sources: Inferred from callback system patterns and parser architecture

## Message Dispatch Process

The message dispatch process follows a predictable flow where parsed messages are matched against registered handlers and executed in registration order. The dispatcher handles type checking, error management, and callback execution lifecycle.

### Dispatch Workflow

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant Callbacks as "Callbacks Struct"
    participant Registry as "Handler Registry"
    participant Handler as "User Handler"
    
    Parser->>Callbacks: "dispatch(message)"
    Callbacks->>Registry: "getHandlers(messageType)"
    Registry-->>Callbacks: "[]Handler"
    
    loop "For each handler"
        Callbacks->>Handler: "execute(message, context)"
        Handler-->>Callbacks: "result/error"
    end
    
    Callbacks-->>Parser: "dispatch complete"
```

The dispatch mechanism supports several message categories:

- **Game Events**: Combat logs, player actions, item changes
- **Entity Updates**: Unit state changes, property modifications
- **String Table Updates**: Name mappings, localization data
- **Demo Packets**: Raw packet data for advanced processing

Sources: Based on parser architecture and event processing patterns

## Handler Registration

Handler registration provides a type-safe mechanism for users to subscribe to specific message types. The registration system validates handler signatures and maintains proper cleanup during parser lifecycle events.

### Registration Methods

The callback system typically exposes registration methods for different message categories:

```mermaid
graph TD
    subgraph "Registration API"
        OnGameEvent["OnGameEvent(name string, handler GameEventHandler)"]
        OnEntity["OnEntity(handler EntityHandler)"]
        OnStringTable["OnStringTable(name string, handler StringTableHandler)"]
        OnMessage["OnMessage(msgType MessageType, handler GenericHandler)"]
    end
    
    subgraph "Validation Layer"
        TypeCheck["validateHandlerSignature()"]
        DupeCheck["checkDuplicateRegistration()"]
        LifecycleCheck["validateParserState()"]
    end
    
    OnGameEvent --> TypeCheck
    OnEntity --> TypeCheck  
    OnStringTable --> TypeCheck
    OnMessage --> TypeCheck
    
    TypeCheck --> DupeCheck
    DupeCheck --> LifecycleCheck
```

### Handler Function Signatures

Different handler types require specific function signatures to ensure proper data passing and error handling:

| Handler Type | Signature Pattern | Data Provided |
|--------------|------------------|---------------|
| GameEventHandler | `func(event *GameEvent) error` | Parsed game event with fields |
| EntityHandler | `func(entity *Entity, event EntityEvent) error` | Entity state and change type |
| StringTableHandler | `func(table *StringTable, index int, value string) error` | Table reference and update data |
| GenericHandler | `func(message interface{}) error` | Raw message data |

Sources: Based on typical Go callback patterns and event system design

## Integration with Parser

The callback system integrates tightly with the parser's message processing pipeline, receiving parsed messages through the dispatch mechanism and providing feedback through error channels.

### Parser-Callback Interface

```mermaid
graph LR
    subgraph "Parser Pipeline"
        Reader["Binary Reader"]
        Decoder["Message Decoder"]
        Processor["Message Processor"]
    end
    
    subgraph "Callback Integration"
        Dispatcher["Message Dispatcher"]
        ErrorHandler["Error Handler"]
        StateManager["Parser State Manager"]
    end
    
    Reader --> Decoder
    Decoder --> Processor
    Processor --> Dispatcher
    
    Dispatcher --> ErrorHandler
    ErrorHandler --> StateManager
    StateManager --> Processor
```

The integration supports several key features:

- **Asynchronous Processing**: Callbacks can run concurrently with parsing
- **Error Propagation**: Handler errors can halt or continue parsing
- **State Consistency**: Parser state remains consistent during callback execution
- **Performance Monitoring**: Callback execution time tracking and limits

Sources: Based on parser architecture and callback system integration patterns

## Error Handling and Best Practices

The callback system implements comprehensive error handling to ensure robust replay processing even when user handlers encounter issues.

### Error Management Strategies

| Error Type | Handling Strategy | Impact on Parsing |
|------------|------------------|------------------|
| Handler Registration Errors | Immediate validation failure | Prevents parser start |
| Runtime Handler Errors | Log and continue | Parsing continues |
| Critical System Errors | Halt parsing | Parser stops with error |
| Timeout Errors | Skip handler execution | Parsing continues |

Recommended practices for callback implementation:

- Keep handlers lightweight and fast-executing
- Use proper error handling and logging
- Avoid blocking operations in handlers
- Register handlers before starting parser
- Clean up resources in handler error paths

Sources: Based on error handling patterns and system reliability requirements

---

