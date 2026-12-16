<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 3 Network System · fetched 2026-11-12 -->

# Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lualib-src/lua-socket.c
- lualib/skynet/socket.lua
- skynet-src/skynet_socket.c
- skynet-src/skynet_socket.h
- skynet-src/socket_server.c
- skynet-src/socket_server.h
- test/testpipeline.lua
- test/testsocket.lua

</details>



The Network System in Skynet provides a comprehensive framework for socket communication and network I/O. It implements an efficient, non-blocking socket model that allows services to perform network operations without blocking the entire framework. This page documents the architecture and usage of Skynet's network capabilities.

For information about distributed networking across multiple Skynet nodes, see [Distributed Computing](#4) and [Cluster System](#4.1).

## Core Architecture

The Skynet Network System is designed in multiple layers, with each layer providing a different level of abstraction:

```mermaid
flowchart TB
    subgraph "Architecture Layers"
        L1["Low-Level Socket Implementation"] --> L2["Skynet Socket Interface"]
        L2 --> L3["Lua Socket API"]
        L3 --> L4["High-Level Socket Library"]
    end

    subgraph "Implementation Files"
        F1["socket_server.c/h"] --> F2["skynet_socket.c/h"]
        F2 --> F3["lua-socket.c"]
        F3 --> F4["skynet/socket.lua"]
    end

    L1 --- F1
    L2 --- F2
    L3 --- F3
    L4 --- F4
```

Sources: [skynet-src/socket_server.c](), [skynet-src/socket_server.h](), [skynet-src/skynet_socket.c](), [skynet-src/skynet_socket.h](), [lualib-src/lua-socket.c](), [lualib/skynet/socket.lua]()

### Socket Server

The core of the Network System is the `socket_server` module, which handles low-level socket operations and event management.

```mermaid
classDiagram
    class socket_server {
        +event_fd
        +slot[MAX_SOCKET]
        +recvctrl_fd
        +sendctrl_fd
        +socket_server_create()
        +socket_server_poll()
        +socket_server_send()
        +socket_server_listen()
        +socket_server_connect()
    }
    
    class socket {
        +id
        +fd
        +type
        +protocol
        +reading
        +writing
        +closing
        +high
        +low
        +wb_size
    }
    
    socket_server "1" --> "*" socket : contains
```

Sources: [skynet-src/socket_server.c:115-131](), [skynet-src/socket_server.c:89-113]()

## Message Types and Communication Flow

The Network System uses a message-based architecture to communicate between different components:

```mermaid
sequenceDiagram
    participant Service as "Skynet Service"
    participant SocketLua as "socket.lua"
    participant SocketAPI as "Lua Socket API"
    participant SocketServer as "socket_server"
    participant OS as "OS Socket API"
    
    Note over Service,OS: Sending Data
    Service->>SocketLua: socket.write(id, data)
    SocketLua->>SocketAPI: driver.send(id, data)
    SocketAPI->>SocketServer: socket_server_send()
    SocketServer->>OS: write(fd, data)
    
    Note over Service,OS: Receiving Data
    OS->>SocketServer: read event triggers
    SocketServer->>SocketAPI: socket_server_poll() returns SOCKET_DATA
    SocketAPI->>SocketLua: message dispatch to SKYNET_SOCKET_TYPE_DATA
    SocketLua->>Service: wakeup service coroutine
```

Sources: [skynet-src/socket_server.c:78-117](), [skynet-src/skynet_socket.c:38-117](), [lualib/skynet/socket.lua:62-103]()

### Socket Message Types

The socket system defines several message types to handle different socket events:

| Message Type | Value | Description |
|--------------|-------|-------------|
| SOCKET_DATA | 0 | Data received on socket |
| SOCKET_CLOSE | 1 | Socket closed by peer |
| SOCKET_OPEN | 2 | Socket connection established |
| SOCKET_ACCEPT | 3 | New connection accepted on listening socket |
| SOCKET_ERR | 4 | Socket error occurred |
| SOCKET_EXIT | 5 | Socket server exiting |
| SOCKET_UDP | 6 | UDP packet received |
| SOCKET_WARNING | 7 | Socket buffer exceeds warning size |

Sources: [skynet-src/socket_server.h:8-15](), [skynet-src/skynet_socket.h:9-15]()

## Socket States and Lifecycle

Sockets in Skynet go through various states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> SOCKET_TYPE_RESERVE: reserve_id()
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_PLISTEN: socket_server_listen()
    SOCKET_TYPE_PLISTEN --> SOCKET_TYPE_LISTEN: socket_server_start()
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_CONNECTING: socket_server_connect()
    SOCKET_TYPE_CONNECTING --> SOCKET_TYPE_CONNECTED: connect success
    SOCKET_TYPE_RESERVE --> SOCKET_TYPE_BIND: socket_server_bind()
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_HALFCLOSE_READ: recv 0 bytes
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_HALFCLOSE_WRITE: send error
    SOCKET_TYPE_HALFCLOSE_READ --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_HALFCLOSE_WRITE --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_CONNECTED --> SOCKET_TYPE_INVALID: socket_server_close()
    SOCKET_TYPE_INVALID --> [*]
```

Sources: [skynet-src/socket_server.c:25-34](), [skynet-src/socket_server.c:568-599]()

## Lua API

Skynet provides a high-level Lua API for network operations via the `skynet.socket` module:

```mermaid
classDiagram
    class socket {
        +open(addr, port)
        +listen(host, port, backlog)
        +start(id, func)
        +read(id, sz)
        +readline(id, sep)
        +write(id, str)
        +close(id)
        +bind(os_fd)
        +udp(callback, host, port)
        +udp_connect(id, addr, port)
    }
```

Sources: [lualib/skynet/socket.lua:1-501]()

### Key Socket API Functions

- **socket.open(addr, port)**: Connect to a remote server
- **socket.listen(host, port, backlog)**: Create a listening socket
- **socket.start(id, func)**: Start processing socket events
- **socket.read(id, sz)**: Read data from a socket
- **socket.readline(id, sep)**: Read a line from a socket
- **socket.write(id, str)**: Write data to a socket
- **socket.close(id)**: Close a socket
- **socket.udp(callback, host, port)**: Create a UDP socket

Sources: [lualib/skynet/socket.lua:242-486]()

## Asynchronous Socket Operations

Skynet's Network System is designed to be asynchronous, using coroutines to handle socket operations without blocking:

```mermaid
sequenceDiagram
    participant Service as "Service Coroutine"
    participant SocketLua as "socket.lua"
    participant Skynet as "Skynet Framework"
    
    Service->>SocketLua: socket.read(id)
    alt data already in buffer
        SocketLua->>Service: return data
    else need to wait for data
        SocketLua->>SocketLua: s.read_required = true
        SocketLua->>SocketLua: s.co = coroutine.running()
        SocketLua->>Skynet: skynet.wait(s.co)
        Note over Service,Skynet: Service coroutine suspended
        Skynet-->>SocketLua: Data received, trigger socket message
        SocketLua-->>SocketLua: process socket message, s.co = nil
        SocketLua-->>Skynet: skynet.wakeup(co)
        Skynet-->>Service: Resume coroutine
        SocketLua->>Service: return data
    end
```

Sources: [lualib/skynet/socket.lua:22-60](), [lualib/skynet/socket.lua:305-345]()

## Buffer Management

The Network System includes a sophisticated buffer management system to handle data efficiently:

```mermaid
classDiagram
    class socket_buffer {
        +size
        +offset
        +head
        +tail
    }
    
    class buffer_node {
        +msg
        +sz
        +next
    }
    
    socket_buffer "1" --> "*" buffer_node : head/tail
    buffer_node --> buffer_node : next
```

Sources: [lualib-src/lua-socket.c:29-40]()

The buffer system uses a pool of buffer nodes to minimize memory allocation:

1. When data is received, it's pushed into the buffer
2. Reading operations pop data from the buffer
3. Buffer pools are reused to minimize GC pressure

Sources: [lualib-src/lua-socket.c:103-154](), [lualib-src/lua-socket.c:217-257]()

## TCP and UDP Support

The Network System supports both TCP and UDP protocols with different APIs:

### TCP Operations

```mermaid
flowchart TD
    subgraph "TCP Client Operations"
        C1["socket.open()"] --> C2["socket.read()/write()"]
        C2 --> C3["socket.close()"]
    end
    
    subgraph "TCP Server Operations"
        S1["socket.listen()"] --> S2["socket.start()"]
        S2 --> S3["Accept Callback"]
        S3 --> S4["socket.read()/write()"]
        S4 --> S5["socket.close()"]
    end
```

Sources: [lualib/skynet/socket.lua:243-276](), [lualib/skynet/socket.lua:409-424]()

### UDP Operations

```mermaid
flowchart TD
    subgraph "UDP Operations"
        U1["socket.udp()"] --> U2["Datagram Callback"]
        U3["socket.sendto()"] --> U2
        U1 --> U4["socket.udp_connect()"]
        U4 --> U5["socket.write()"]
    end
```

Sources: [lualib/skynet/socket.lua:444-488]()

## Usage Examples

Here's a simple TCP server example:

```lua
-- Server code
local socket = require "skynet.socket"

function accept(id)
    socket.start(id)
    while true do
        local str = socket.read(id)
        if str then
            socket.write(id, str) -- Echo back
        else
            socket.close(id)
            return
        end
    end
end

skynet.start(function()
    local id = socket.listen("127.0.0.1", 8001)
    socket.start(id, function(client_id, addr)
        skynet.fork(accept, client_id)
    end)
end)
```

Sources: [test/testsocket.lua:6-47]()

UDP example:

```lua
-- UDP server
local socket = require "skynet.socket"

skynet.start(function()
    local id = socket.udp(function(data, addr)
        -- Handle UDP datagram
        socket.sendto(id, addr, data) -- Echo back
    end, "0.0.0.0", 8002)
end)
```

Sources: [lualib/skynet/socket.lua:455-470](), [lualib/skynet/socket.lua:474-484]()

## Performance Considerations

The Network System includes several features for performance optimization:

1. **Non-blocking I/O**: All socket operations are non-blocking to maximize throughput
2. **Buffer Management**: Efficient buffer handling minimizes memory usage
3. **Priority Levels**: Socket write operations support high and low priority levels
4. **Warning Mechanism**: Large buffers trigger warnings to prevent memory issues
5. **TCP Nodelay Option**: Available to reduce latency for small packets

Sources: [skynet-src/socket_server.c:866-931](), [skynet-src/socket_server.c:1014-1090](), [lualib/skynet/socket.lua:184-199]()

## Integration with Skynet Framework

The Network System integrates with the broader Skynet framework:

```mermaid
flowchart TB
    subgraph "Skynet Framework"
        Core["Skynet Core"] --> MQ["Message Queue"]
        Core --> SS["Service System"]
        Core --> NS["Network System"]
        
        NS --> NS1["socket_server"]
        NS --> NS2["socket_lua"]
        
        SS --> S1["Service A"]
        SS --> S2["Service B"]
        
        S1 <-.-> NS
        S2 <-.-> NS
    end
```

The Network System:
1. Initializes during Skynet startup
2. Registers a protocol handler for socket messages
3. Polls for socket events in the main loop
4. Forwards socket events to the appropriate services

Sources: [skynet-src/skynet_socket.c:16-35](), [lualib/skynet/socket.lua:201-208]()

## Conclusion

Skynet's Network System provides a comprehensive framework for network communication with both low-level control and high-level abstractions. Its asynchronous, coroutine-based design allows for efficient handling of thousands of connections without blocking the entire framework, making it ideal for high-performance network applications like game servers.

---

