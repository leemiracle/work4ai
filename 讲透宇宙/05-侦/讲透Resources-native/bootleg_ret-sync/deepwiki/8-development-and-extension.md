<!-- source: DeepWiki mcp.deepwiki.com · repo bootleg/ret-sync · page 8 Development and Extension · fetched 2026-11-16 -->

# Development and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ext_ghidra/LICENCE](ext_ghidra/LICENCE)
- [ext_ghidra/src/main/java/retsync/ListenerBackground.java](ext_ghidra/src/main/java/retsync/ListenerBackground.java)
- [ext_ghidra/src/main/java/retsync/RequestHandler.java](ext_ghidra/src/main/java/retsync/RequestHandler.java)
- [ext_ida/retsync/broker.py](ext_ida/retsync/broker.py)
- [ext_ida/retsync/dispatcher.py](ext_ida/retsync/dispatcher.py)

</details>



This document provides comprehensive guidance for developers who want to extend ret-sync or contribute to its codebase. It covers the plugin architecture, communication protocols, and patterns for adding support for new debuggers and disassemblers.

For information about using ret-sync as an end user, see [User Guide](#7). For installation procedures, see [Installation and Setup](#6). For details about the communication protocol specification, see [Network Communication Protocol](#5.3).

## Plugin Architecture Overview

The ret-sync system follows a modular plugin architecture where each supported tool implements a standardized interface for message handling and communication. All plugins share common patterns for request processing, error handling, and protocol implementation.

### Core Communication Components

```mermaid
graph TB
    subgraph "Dispatcher Layer"
        DispatcherSrv["DispatcherSrv<br/>(dispatcher.py:70)"]
        req_handlers["req_handlers dict<br/>(dispatcher.py:85-97)"]
        Client["Client class<br/>(dispatcher.py:44)"]
    end
    
    subgraph "Broker Layer"
        BrokerSrv["BrokerSrv<br/>(broker.py:62)"]
        broker_handlers["req_handlers dict<br/>(broker.py:258-263)"]
        BrokerClient["Client class<br/>(broker.py:46)"]
    end
    
    subgraph "Plugin Request Processing"
        RequestHandler["RequestHandler<br/>(RequestHandler.java:43)"] 
        NoticeHandler["NoticeHandler<br/>(RequestHandler.java:120)"]
        SyncHandler["SyncHandler<br/>(RequestHandler.java:342)"]
    end
    
    DispatcherSrv --> req_handlers
    req_handlers --> Client
    BrokerSrv --> broker_handlers  
    broker_handlers --> BrokerClient
    RequestHandler --> NoticeHandler
    RequestHandler --> SyncHandler
```

**Plugin Communication Architecture**

The architecture implements a three-tier message processing system where each layer has specific responsibilities for routing, transformation, and handling of synchronization messages.

Sources: [ext_ida/retsync/dispatcher.py:70-97](), [ext_ida/retsync/broker.py:62](), [ext_ida/retsync/broker.py:258-263](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:43]()

### Request Handler Pattern

All plugins implement a consistent request handler pattern that processes JSON messages through type-specific handlers. This pattern ensures uniform message processing across different programming languages and platforms.

```mermaid
graph LR
    RawMessage["Raw Network Message"] --> extract["RequestType.extract()<br/>(RequestHandler.java:54)"]
    extract --> normalize["RequestType.normalize()<br/>(RequestHandler.java:66)"]
    normalize --> parse["JSON Parse<br/>(RequestHandler.java:100)"]
    parse --> route{{"Message Type"}}
    route -->|"[notice]"| NoticeHandler["NoticeHandler.parse()<br/>(RequestHandler.java:136)"]
    route -->|"[sync]"| SyncHandler["SyncHandler.parse()<br/>(RequestHandler.java:353)"]
    route -->|"unknown"| error["Log Error<br/>(RequestHandler.java:94)"]
```

**Message Processing Pipeline**

This diagram shows the standardized message processing flow that all plugins must implement, from raw network data to typed request handlers.

Sources: [ext_ghidra/src/main/java/retsync/RequestHandler.java:54-118]()

## Adding New Debugger Support

To add support for a new debugger, you need to implement the debugger-side communication protocol and command translation layer. The debugger plugin communicates with the dispatcher using JSON messages over TCP sockets.

### Debugger Plugin Requirements

A debugger plugin must implement these core capabilities:

| Component | Function | Implementation Example |
|-----------|----------|----------------------|
| Connection Management | Establish TCP connection to dispatcher port | [ext_ida/retsync/broker.py:113-133]() |
| Command Interface | Register debugger-specific commands | Plugin-specific (varies by debugger API) |
| Event Handling | Respond to breakpoint/step events | Plugin-specific (varies by debugger API) |
| Message Protocol | Send/receive JSON messages | [ext_ida/retsync/dispatcher.py:199-218]() |
| Dialect Registration | Announce debugger type and capabilities | [ext_ghidra/src/main/java/retsync/RequestHandler.java:141-157]() |

### Debugger Integration Architecture

```mermaid
graph TB
    subgraph "New Debugger Plugin"
        DebuggerCore["Debugger Core API"]
        PluginInterface["Plugin Interface Layer"]
        CommandLayer["Command Translation<br/>(dialect-specific)"]
        NetworkClient["TCP Client<br/>(port 9100)"]
    end
    
    subgraph "ret-sync Infrastructure" 
        dispatcher["DispatcherSrv<br/>(dispatcher.py:70)"]
        req_new_dbg["req_new_dbg()<br/>(dispatcher.py:328)"]
        current_dialect["current_dialect<br/>(dispatcher.py:79)"]
    end
    
    DebuggerCore --> PluginInterface
    PluginInterface --> CommandLayer
    CommandLayer --> NetworkClient
    NetworkClient -->|"[notice] new_dbg"| dispatcher
    dispatcher --> req_new_dbg
    req_new_dbg --> current_dialect
```

**Debugger Plugin Integration Pattern**

This shows the required components for integrating a new debugger with the ret-sync infrastructure, highlighting the abstraction layers needed.

Sources: [ext_ida/retsync/dispatcher.py:328-351](), [ext_ida/retsync/dispatcher.py:79]()

### Required Message Types

Your debugger plugin must send these message types to the dispatcher:

1. **Connection Notice**: `[notice]{"type":"new_dbg","msg":"debugger_name","dialect":"debugger_dialect"}`
2. **Location Updates**: `[sync]{"type":"loc","base":base_address,"offset":offset_address}`
3. **Module Changes**: `[notice]{"type":"module","path":"module_path"}`
4. **Disconnection**: `[notice]{"type":"dbg_quit","msg":"disconnect_reason"}`

Sources: [ext_ida/retsync/dispatcher.py:328](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:141](), [ext_ghidra/src/main/java/retsync/RequestHandler.java:178]()

## Adding New Disassembler Support

Disassembler plugins implement the broker-side communication pattern, handling incoming messages from the dispatcher and translating them into disassembler-specific actions.

### Disassembler Plugin Architecture

```mermaid
graph TB
    subgraph "New Disassembler Plugin"
        PluginMain["Main Plugin Class"]
        BrokerProcess["Broker Process<br/>(subprocess)"]
        RequestProcessor["Request Processor"]
        UIIntegration["UI Integration Layer"]
        AddressManager["Address Translation<br/>(ASLR handling)"]
    end
    
    subgraph "ret-sync Broker Pattern"
        BrokerSrv_impl["BrokerSrv<br/>(broker.py:62)"]
        parse_exec["parse_exec()<br/>(broker.py:184)"]
        req_handlers_impl["req_handlers<br/>(broker.py:258)"]
    end
    
    PluginMain --> BrokerProcess
    BrokerProcess --> BrokerSrv_impl
    BrokerSrv_impl --> parse_exec
    parse_exec --> req_handlers_impl
    req_handlers_impl --> RequestProcessor
    RequestProcessor --> UIIntegration
    RequestProcessor --> AddressManager
```

**Disassembler Plugin Components**

This diagram shows the standard components required for implementing a new disassembler plugin, following the established broker pattern.

Sources: [ext_ida/retsync/broker.py:62](), [ext_ida/retsync/broker.py:184-203](), [ext_ida/retsync/broker.py:258-263]()

### Core Implementation Requirements

| Requirement | Purpose | Reference Implementation |
|-------------|---------|-------------------------|
| Broker subprocess | Isolate network communication from UI thread | [ext_ida/retsync/broker.py:87-107]() |
| Address rebasing | Handle ASLR and module base differences | Plugin-specific implementation needed |
| Location jumping | Navigate to addresses in disassembler UI | Plugin-specific implementation needed |
| Comment integration | Add/remove comments from debugger | Plugin-specific implementation needed |
| Breakpoint handling | Set breakpoints from disassembler UI | Plugin-specific implementation needed |

### Message Handler Implementation

Your disassembler plugin needs to implement handlers for these sync message types:

```mermaid
graph LR
    SyncMessage["[sync] Message"] --> type_check{{"Message Type"}}
    type_check -->|"loc"| location_handler["Location Handler<br/>Navigate to address"]
    type_check -->|"cmt"| comment_handler["Comment Handler<br/>Add comment at address"] 
    type_check -->|"cmd"| command_handler["Command Handler<br/>Execute command output"]
    type_check -->|"rbase"| rebase_handler["Rebase Handler<br/>Update address mapping"]
    type_check -->|"lbl"| label_handler["Label Handler<br/>Add label at address"]
    
    location_handler --> ui_update["Update Disassembler UI"]
    comment_handler --> ui_update
    command_handler --> ui_update
    rebase_handler --> addr_mgmt["Address Management"]
    label_handler --> ui_update
```

**Sync Message Processing Flow**

This shows the required message types and corresponding handler implementations needed for a complete disassembler plugin.

Sources: [ext_ghidra/src/main/java/retsync/RequestHandler.java:360-454]()

## Protocol Implementation Details

### JSON Message Structure

All ret-sync communication uses JSON messages with specific formatting requirements:

- **Message Tags**: `[notice]` for control messages, `[sync]` for synchronization data
- **Message Format**: Tag followed immediately by JSON object, terminated with newline
- **Encoding**: UTF-8 with proper escaping for special characters

### Message Normalization

The `normalize()` function is critical for proper message processing:

```python
def normalize(self, req, taglen):
    req = req[taglen:]
    req = req.replace("\\", "\\\\")  
    req = req.replace("\n", "")
    return req
```

Sources: [ext_ida/retsync/dispatcher.py:214-218](), [ext_ida/retsync/broker.py:205-209]()

### Error Handling Pattern

All plugins should implement consistent error handling using the context manager pattern:

```python
@contextmanager
def error_reporting(stage, info=None):
    try:
        yield
    except Exception as e:
        server.err_log(' error - '.join(filter(None, (stage, info))))
```

Sources: [ext_ida/retsync/broker.py:266-272](), [ext_ida/retsync/dispatcher.py:474-479]()

## Testing and Debugging

### Development Environment Setup

1. Set the `PYTHON_PATH` environment variable for broker subprocess execution
2. Enable debug logging using the `rsconfig` logging facility  
3. Use the configuration system for development-specific settings
4. Test with multiple debugger/disassembler combinations

### Debugging Tools

- **Message Tracing**: Monitor JSON message flow using network capture tools
- **Broker Logging**: Use the logging facility in [ext_ida/retsync/broker.py:276]()
- **Dispatcher Announcements**: Monitor dispatcher messages via the `announcement()` method
- **Client Connection Testing**: Verify TCP connection establishment and maintenance

### Testing Patterns

Create test scenarios that cover:
- Plugin initialization and connection establishment  
- Message parsing and handler dispatch
- Address translation accuracy
- Multi-client synchronization
- Error recovery and cleanup

Sources: [ext_ida/retsync/broker.py:276](), [ext_ida/retsync/dispatcher.py:221-231](), [ext_ghidra/src/main/java/retsync/ListenerBackground.java:31-91]()