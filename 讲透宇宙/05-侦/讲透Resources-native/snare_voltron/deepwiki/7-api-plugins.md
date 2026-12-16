<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 7 API Plugins · fetched 2026-11-16 -->

# API Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/plugins/api/breakpoints.py](voltron/plugins/api/breakpoints.py)
- [voltron/plugins/api/command.py](voltron/plugins/api/command.py)
- [voltron/plugins/api/dereference.py](voltron/plugins/api/dereference.py)
- [voltron/plugins/api/disassemble.py](voltron/plugins/api/disassemble.py)
- [voltron/plugins/api/memory.py](voltron/plugins/api/memory.py)
- [voltron/plugins/api/registers.py](voltron/plugins/api/registers.py)
- [voltron/plugins/api/targets.py](voltron/plugins/api/targets.py)

</details>



## Purpose and Scope

This document explains the API Plugins system in Voltron, which provides the core functionality for communication between the Voltron Server and debugger adaptors. API Plugins define the request-response protocol used to retrieve debugger information such as memory contents, register values, disassembly, and more. For information about the overall plugin architecture, see [Plugin System](#2.1).

## Overview of API Plugin Architecture

API Plugins are a fundamental component of Voltron's architecture, functioning as the interface between the Voltron Server and the underlying debugger functionality. Each API Plugin handles a specific type of request and produces a corresponding response, forming a standardized communication protocol.

### API Plugin Structure

```mermaid
classDiagram
    class APIPlugin {
        +request: str
        +request_class: Class
        +response_class: Class
    }
    
    class APIRequest {
        +_fields: dict
        +dispatch()
    }
    
    class APIResponse {
        +_fields: dict
        +_encode_fields: list
    }
    
    APIPlugin --> APIRequest: "defines"
    APIPlugin --> APIResponse: "defines"
    
    APIRequest <|-- APIMemoryRequest
    APIRequest <|-- APIRegistersRequest
    APIRequest <|-- APIDisassembleRequest
    APIRequest <|-- APICommandRequest
    APIRequest <|-- APIBreakpointsRequest
    APIRequest <|-- APIDerefRequest
    APIRequest <|-- APITargetsRequest
    
    APIResponse <|-- APIMemoryResponse
    APIResponse <|-- APIRegistersResponse
    APIResponse <|-- APIDisassembleResponse
    APIResponse <|-- APICommandResponse
    APIResponse <|-- APIBreakpointsResponse
    APIResponse <|-- APIDerefResponse
    APIResponse <|-- APITargetsResponse
```

Each API Plugin follows a consistent pattern with three key components:

1. **APIPlugin subclass**: Defines the request type and associates it with request and response classes
2. **APIRequest subclass**: Defines the request parameters and contains the dispatch logic
3. **APIResponse subclass**: Defines the response structure and data fields

Sources:
- [voltron/plugins/api/memory.py:152-155]()
- [voltron/plugins/api/registers.py:81-84]()
- [voltron/plugins/api/disassemble.py:86-89]()

## Communication Flow

The API Plugin system processes requests through a well-defined flow:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    participant APIPlugin
    participant "Request Class" as Request
    participant Debugger
    participant "Response Class" as Response
    
    Client->>Server: Send API request
    Server->>APIPlugin: Find plugin for request type
    APIPlugin->>Request: Create request instance
    Request->>Debugger: dispatch() method calls debugger functions
    Debugger-->>Request: Return data
    Request->>Response: Create response with data
    Response-->>APIPlugin: Return populated response
    APIPlugin-->>Server: Return response
    Server-->>Client: Send response
```

The flow begins when a client sends a request to the server. The server identifies the appropriate API Plugin, which creates a request object. The request's `dispatch()` method executes debugger commands to retrieve the requested data. The response is then populated with this data and returned through the chain back to the client.

Sources:
- [voltron/plugins/api/memory.py:55-123]()
- [voltron/plugins/api/registers.py:35-62]()

## Available API Plugins

Voltron includes several API Plugins, each specializing in retrieving specific types of debugging information:

| Plugin | Request Type | Description | Source File |
|--------|-------------|-------------|------------|
| APIReadMemoryPlugin | memory | Reads memory at specified address | memory.py |
| APIRegistersPlugin | registers | Retrieves register values | registers.py |
| APIDisassemblePlugin | disassemble | Disassembles code at specified address | disassemble.py |
| APICommandPlugin | command | Executes arbitrary debugger commands | command.py |
| APIBreakpointsPlugin | breakpoints | Lists current breakpoints | breakpoints.py |
| APIDerefPlugin | dereference | Dereferences a pointer value | dereference.py |
| APITargetsPlugin | targets | Lists available debug targets | targets.py |

Sources:
- [voltron/plugins/api/memory.py:152-155]()
- [voltron/plugins/api/registers.py:81-84]()
- [voltron/plugins/api/disassemble.py:86-89]()
- [voltron/plugins/api/command.py:57-60]()
- [voltron/plugins/api/breakpoints.py:69-72]()
- [voltron/plugins/api/dereference.py:58-61]()
- [voltron/plugins/api/targets.py:58-62]()

## Detailed API Plugin Implementations

### Memory API Plugin

The Memory API Plugin allows clients to read memory from a debugger target at a specified address.

```mermaid
classDiagram
    class APIReadMemoryPlugin {
        +request = "memory"
        +request_class = APIMemoryRequest
        +response_class = APIMemoryResponse
    }
    
    class APIMemoryRequest {
        +target_id: int
        +address: int
        +length: int
        +words: int
        +register: str
        +command: str
        +deref: bool
        +offset: int
        +dispatch()
    }
    
    class APIMemoryResponse {
        +address: int
        +memory: str
        +bytes: int
        +deref: list
    }
    
    APIReadMemoryPlugin --> APIMemoryRequest
    APIReadMemoryPlugin --> APIMemoryResponse
```

Key features:
- Supports multiple ways to specify the address: direct address, register name, or command output
- Optional pointer dereferencing for memory containing pointers
- Support for word-based or byte-based memory access
- Address offsets for relative memory access

Sources:
- [voltron/plugins/api/memory.py:11-155]()

### Registers API Plugin

The Registers API Plugin retrieves register values from the target.

```mermaid
classDiagram
    class APIRegistersPlugin {
        +request = "registers"
        +request_class = APIRegistersRequest
        +response_class = APIRegistersResponse
    }
    
    class APIRegistersRequest {
        +target_id: int
        +thread_id: int
        +registers: list
        +dispatch()
    }
    
    class APIRegistersResponse {
        +registers: dict
        +deref: dict
    }
    
    APIRegistersPlugin --> APIRegistersRequest
    APIRegistersPlugin --> APIRegistersResponse
```

Key features:
- Can request specific registers or all registers
- Supports multiple targets and threads
- Automatically dereferences register values that contain pointers

Sources:
- [voltron/plugins/api/registers.py:9-84]()

### Disassemble API Plugin

The Disassemble API Plugin provides disassembled code at a specified address.

```mermaid
classDiagram
    class APIDisassemblePlugin {
        +request = "disassemble"
        +request_class = APIDisassembleRequest
        +response_class = APIDisassembleResponse
    }
    
    class APIDisassembleRequest {
        +target_id: int
        +address: int
        +count: int
        +use_capstone: bool
        +dispatch()
    }
    
    class APIDisassembleResponse {
        +disassembly: list
        +formatted: str
        +flavor: str
        +host: str
    }
    
    APIDisassemblePlugin --> APIDisassembleRequest
    APIDisassemblePlugin --> APIDisassembleResponse
```

Key features:
- Disassembles a specified number of instructions
- Defaults to program counter if no address is specified
- Optional Capstone disassembly engine integration
- Includes disassembly flavor information

Sources:
- [voltron/plugins/api/disassemble.py:9-89]()

## Request-Response Format

All API requests and responses follow a standardized JSON format:

### Request Format

```json
{
    "type": "request",
    "request": "<request_type>",
    "data": {
        "<parameter>": <value>,
        ...
    }
}
```

### Response Format

```json
{
    "type": "response",
    "status": "success",
    "data": {
        "<field>": <value>,
        ...
    }
}
```

Each API Plugin defines specific parameters for its request and specific fields for its response. The `_fields` dictionary in each request and response class specifies which fields are required (True) and which are optional (False).

Sources:
- [voltron/plugins/api/memory.py:42-50]()
- [voltron/plugins/api/memory.py:138-144]()
- [voltron/plugins/api/registers.py:29]()
- [voltron/plugins/api/registers.py:78]()

## Integration with Voltron Architecture

```mermaid
flowchart TD
    subgraph "Client Side"
        View["View"]
        Client["Client"]
    end
    
    subgraph "Server Side"
        Server["Server"]
        subgraph "API Plugins"
            MemoryAPI["APIReadMemoryPlugin"]
            RegistersAPI["APIRegistersPlugin"]
            DisassembleAPI["APIDisassemblePlugin"]
            CommandAPI["APICommandPlugin"]
            BreakpointsAPI["APIBreakpointsPlugin"]
            DerefAPI["APIDerefPlugin"]
            TargetsAPI["APITargetsPlugin"]
        end
        DebuggerAdaptor["Debugger Adaptor"]
    end
    
    View --> Client
    Client --> Server
    Server --> MemoryAPI & RegistersAPI & DisassembleAPI & CommandAPI & BreakpointsAPI & DerefAPI & TargetsAPI
    MemoryAPI & RegistersAPI & DisassembleAPI & CommandAPI & BreakpointsAPI & DerefAPI & TargetsAPI --> DebuggerAdaptor
    DebuggerAdaptor --> Debugger["Debugger (LLDB/GDB/etc)"]
```

API Plugins form a critical middleware layer between the Voltron Server and Debugger Adaptors:

1. The Server receives requests from Clients
2. The Server routes requests to the appropriate API Plugin
3. The API Plugin's request class dispatches the request to the debugger through the appropriate adaptor
4. Results are packaged into a response and returned to the Client
5. The Client provides the information to Views for display

Sources:
- API integration is demonstrated in all the provided files

## Server-Side Execution

A key aspect of API Plugins is that their request dispatch methods are executed on the server side. This is enforced by the `@server_side` decorator, which ensures that the `dispatch()` method is only called when the request is being processed by the server.

Sources:
- [voltron/plugins/api/memory.py:55]()
- [voltron/plugins/api/registers.py:35]()
- [voltron/plugins/api/disassemble.py:37]()
- [voltron/plugins/api/command.py:24]()
- [voltron/plugins/api/breakpoints.py:24]()
- [voltron/plugins/api/dereference.py:24]()
- [voltron/plugins/api/targets.py:21]()

## Error Handling

API Plugins implement standardized error handling to provide informative error responses:

- `APINoSuchTargetErrorResponse`: When the requested target doesn't exist
- `APITargetBusyErrorResponse`: When the target is busy and can't process the request
- `APIGenericErrorResponse`: For other unhandled exceptions

The error handling pattern is consistent across all API Plugins, with specific error types reported back to the client.

Sources:
- [voltron/plugins/api/memory.py:114-121]()
- [voltron/plugins/api/registers.py:53-60]()
- [voltron/plugins/api/disassemble.py:54-61]()

## Conclusion

The API Plugins system in Voltron provides a standardized interface for retrieving debugging information from various debuggers. By implementing a consistent request-response protocol, API Plugins enable the Voltron Server to communicate efficiently with both the Client-side views and the underlying debugger adaptors. This design makes it easy to extend Voltron with new API capabilities while maintaining compatibility with existing components.

---

