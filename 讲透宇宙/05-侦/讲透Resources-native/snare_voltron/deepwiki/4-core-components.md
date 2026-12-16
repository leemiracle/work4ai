<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/api_message_tests.py](tests/api_message_tests.py)
- [voltron/api.py](voltron/api.py)
- [voltron/core.py](voltron/core.py)

</details>



## Overview

This page documents the primary core components that make up the Voltron debugger UI toolkit. These components form the foundation of Voltron's architecture, enabling communication between debuggers and views. The core components include the Server, Client, and API messaging system.

For information about the plugin system that extends these core components, see [Plugin System](#2.1).

```mermaid
graph TD
    subgraph "Core Components"
        Server["Server
        Handles client requests
        Communicates with debugger"]
        Client["Client
        Sends requests to server
        Used by views"]
        API["API Message System
        Defines request/response format
        Handles message serialization"]
    end

    Server --- API
    Client --- API
    
    Views["Views"] --> Client
    Server --> DebuggerAdaptors["Debugger Adaptors"]
    DebuggerAdaptors --> Debuggers["Debuggers (LLDB, GDB, etc.)"]
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:391-587](), [voltron/api.py:170-282]()

## Server

The Server is the central component of Voltron, responsible for handling requests from clients and communicating with the debugger. It runs in the same process as the debugger and acts as a bridge between the UI views and the debugging session.

```mermaid
classDiagram
    class Server {
        -threads: list
        -listeners: list
        -is_running: bool
        -queue: list
        -queue_lock: Lock
        +start()
        +stop()
        +handle_request(data)
        +cancel_queue()
        +dispatch_queue()
        +dispatch_request(req)
    }
    
    class VoltronWSGIServer {
        -clients: list
        +finish_request()
        +shutdown()
    }
    
    class ThreadedVoltronWSGIServer {
    }
    
    class ThreadedUnixWSGIServer {
    }
    
    class APIFlaskApp {
        -server: Server
        +api_post()
        +api_get()
    }
    
    Server --> VoltronWSGIServer: uses
    VoltronWSGIServer <|-- ThreadedVoltronWSGIServer
    VoltronWSGIServer <|-- ThreadedUnixWSGIServer
    Server --> APIFlaskApp: creates
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:307-370]()

### Server Functionality

The Server provides the following key functionality:

1. **Request Handling**: Receives API requests from clients, validates them, and dispatches them to the appropriate handlers
2. **Queuing System**: Manages a queue of requests when the debugger is running
3. **Web Server Interface**: Exposes an HTTP API for clients to connect to
4. **Multi-transport Support**: Supports both TCP sockets and Unix domain sockets for communication

### Server Lifecycle

When the Server is started:

1. It initializes a Flask application that serves the API endpoints
2. It starts listeners for the configured transports (TCP and/or Unix domain sockets)
3. Each listener runs in its own thread
4. It sets `is_running` to `True`

When the Server is stopped:

1. It stops all listeners
2. It cancels any pending requests in the queue
3. It joins all threads
4. It sets `is_running` to `False`

### Request Processing

The server processes requests in the following manner:

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant D as Debugger

    C->>S: send_request(APIRequest)
    S->>S: handle_request(data)
    S->>S: validate request
    alt Blocking request
        S->>S: queue request
        S->>D: wait for debugger stop
        D-->>S: debugger stopped
        S->>S: dispatch_queue()
        S->>S: dispatch_request(req)
        S-->>C: response
    else Non-blocking request
        S->>S: dispatch_request(req)
        S-->>C: response
    end
```

Sources: [voltron/core.py:194-250](), [voltron/core.py:264-303]()

### Key Server Methods

- `start()`: Starts the server and listeners
- `stop()`: Stops the server and cancels any pending requests
- `handle_request(data)`: Processes an incoming request from a client
- `dispatch_queue()`: Dispatches all queued requests when the debugger stops
- `dispatch_request(req)`: Handles a single request

## Client

The Client is used by views to communicate with the server. It provides an interface for sending API requests and handling responses.

```mermaid
classDiagram
    class Client {
        -session: Session
        -url: string
        -callback: function
        -build_requests: function
        -done: bool
        -server_version: APIResponse
        -block: bool
        -supports_blocking: bool
        +send_request(request)
        +send_requests(*args)
        +create_request(request_type, *args, **kwargs)
        +perform_request(request_type, *args, **kwargs)
        +update()
        +run(build_requests, callback)
        +start(build_requests, callback)
        +stop()
    }
    
    class ClientThread {
        -request: APIRequest
        -response: APIResponse
        -exception: Exception
        -client: Client
        +run()
    }
    
    Client --> ClientThread: creates
```

Sources: [voltron/core.py:373-389](), [voltron/core.py:391-587]()

### Client Functionality

The Client provides the following key functionality:

1. **Request Sending**: Creates and sends API requests to the server
2. **Response Handling**: Processes API responses from the server
3. **View Updates**: Calls a callback function with the response data to update views
4. **Operation Modes**: Supports both synchronous (blocking) and asynchronous (non-blocking) operation

### Client Operation Modes

The Client can operate in two modes:

1. **Blocking Mode**: The client sends requests that block until the debugger stops. This is the default mode for most views.
2. **Non-blocking Mode**: The client sends a "null" request that blocks until the debugger stops, then sends the actual requests. This is used when a view doesn't support blocking.

### Client Lifecycle

A typical Client usage pattern is:

1. A view creates a Client instance
2. The view provides a `build_requests` function that creates the necessary requests
3. The view provides a `callback` function that processes the responses
4. The view calls `client.start()` to begin a loop of sending requests and updating
5. When the view is closed, it calls `client.stop()` to terminate the loop

```mermaid
sequenceDiagram
    participant V as View
    participant C as Client
    participant S as Server
    
    V->>C: create(build_requests, callback)
    V->>C: start()
    loop Until stopped
        alt First request
            C->>S: perform_request('version')
            S-->>C: server_version
        end
        alt Blocking mode
            C->>C: build_requests()
            C->>S: send_requests(requests)
            S-->>C: responses
            C->>V: callback(responses)
        else Non-blocking mode
            C->>S: perform_request('null', block=True)
            S-->>C: response
            C->>C: build_requests()
            C->>S: send_requests(requests)
            S-->>C: responses
            C->>V: callback(responses)
        end
    end
    V->>C: stop()
```

Sources: [voltron/core.py:507-587]()

### Key Client Methods

- `send_request(request)`: Sends a single request to the server
- `send_requests(*args)`: Sends multiple requests in parallel
- `create_request(request_type, *args, **kwargs)`: Creates a request of the specified type
- `perform_request(request_type, *args, **kwargs)`: Creates and sends a request
- `update()`: Builds requests, sends them, and calls the callback with the results
- `run(build_requests=None, callback=None)`: Runs the client in a loop
- `start(build_requests=None, callback=None)`: Starts the client in a background thread
- `stop()`: Stops the client's background thread

## API Message System

The API message system defines the format of messages exchanged between clients and the server. It provides classes for serializing and deserializing messages, and defining the structure of requests and responses.

```mermaid
classDiagram
    class APIMessage {
        +_top_fields: list
        +_fields: dict
        +_encode_fields: list
        +type: string
        +to_dict()
        +from_dict(d)
        +to_json()
        +from_json(data)
        +validate()
    }
    
    class APIRequest {
        +request: string
        +block: bool
        +timeout: int
        +response: APIResponse
        +wait_event: Event
        +timed_out: bool
        +dispatch()
        +wait()
        +signal()
    }
    
    class APIResponse {
        +status: string
        +is_success: bool
        +is_error: bool
    }
    
    class APISuccessResponse {
        +status = "success"
    }
    
    class APIErrorResponse {
        +status = "error"
        +code: int
        +message: string
        +timed_out: bool
    }
    
    APIMessage <|-- APIRequest
    APIMessage <|-- APIResponse
    APIResponse <|-- APISuccessResponse
    APIResponse <|-- APIErrorResponse
    APIErrorResponse <|-- APIGenericErrorResponse
    APIErrorResponse <|-- APIInvalidRequestErrorResponse
    APIErrorResponse <|-- APIPluginNotFoundErrorResponse
    APIErrorResponse <|-- APIDebuggerHostNotSupportedErrorResponse
    APIErrorResponse <|-- APITimedOutErrorResponse
    APIErrorResponse <|-- APIDebuggerNotPresentErrorResponse
```

Sources: [voltron/api.py:170-445]()

### Message Structure

All API messages (both requests and responses) inherit from the `APIMessage` class, which provides:

1. **Field Definitions**: Messages define their fields in `_top_fields` and `_fields`
2. **Serialization**: Methods for converting between Python objects and JSON
3. **Validation**: Ensuring that required fields are present

#### Request Format

A typical request JSON format looks like:

```json
{
  "type": "request",
  "request": "registers",
  "block": true,
  "timeout": 10,
  "data": {
    "target_id": 0,
    "registers": ["rax", "rbx"]
  }
}
```

#### Response Format

A typical success response JSON format looks like:

```json
{
  "type": "response",
  "status": "success",
  "data": {
    "registers": {
      "rax": "0x0000000000000000",
      "rbx": "0x0000000000000000"
    }
  }
}
```

A typical error response JSON format looks like:

```json
{
  "type": "response",
  "status": "error",
  "data": {
    "code": 4096,
    "message": "An error occurred"
  }
}
```

### Request Processing Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    participant P as Plugin
    
    C->>C: create_request(request_type)
    C->>C: to_json()
    C->>S: HTTP POST /api/request
    S->>S: handle_request(data)
    S->>S: APIRequest(data)
    S->>S: api_request(req.request, data)
    S->>P: req.dispatch()
    P-->>S: response
    S-->>C: HTTP Response (JSON)
    C->>C: APIResponse(data)
```

Sources: [voltron/core.py:194-250](), [voltron/api.py:268-313]()

### Key API Classes

- `APIMessage`: Base class for all API messages
- `APIRequest`: Base class for requests sent from clients to the server
- `APIResponse`: Base class for responses sent from the server to clients
- `APISuccessResponse`: Response indicating success
- `APIErrorResponse`: Response indicating an error
- Various specialized error response classes for different error conditions

## Interaction Between Components

The core components interact to provide the complete Voltron functionality. Here's a high-level view of how they work together:

```mermaid
sequenceDiagram
    participant View
    participant Client
    participant Server
    participant Adaptor
    participant Debugger
    
    View->>Client: create(build_requests, callback)
    View->>Client: start()
    
    loop Until View Closed
        Client->>Server: send_request(APIRequest)
        Server->>Server: handle_request(data)
        
        alt Non-blocking request
            Server->>Adaptor: req.dispatch()
            Adaptor->>Debugger: API calls
            Debugger-->>Adaptor: results
            Adaptor-->>Server: response
            Server-->>Client: response
            Client->>View: callback(results)
        else Blocking request
            Server->>Server: queue request
            
            Debugger->>Adaptor: stop event
            Adaptor->>Server: update_state()
            Server->>Server: dispatch_queue()
            
            Server->>Adaptor: req.dispatch()
            Adaptor->>Debugger: API calls
            Debugger-->>Adaptor: results
            Adaptor-->>Server: response
            Server-->>Client: response
            Client->>View: callback(results)
        end
    end
    
    View->>Client: stop()
```

Sources: [voltron/core.py:122-303](), [voltron/core.py:391-587](), [voltron/api.py:268-313]()

## Summary

The core components of Voltron form a robust architecture for connecting debuggers to user interfaces:

1. The **Server** handles requests from clients and communicates with the debugger
2. The **Client** is used by views to send requests to the server and process responses
3. The **API Message System** defines the format of messages exchanged between clients and the server

These components work together to provide a foundation for Voltron's extensible plugin system and various view types.

For more information about other Voltron components, see:
- [Server](#4.1) for details about the server component
- [Client](#4.2) for details about the client component
- [API System](#4.3) for details about the API message system
- [Plugin System](#2.1) for information about Voltron's extensibility mechanism
- [Architecture](#2) for a high-level overview of the system

---

