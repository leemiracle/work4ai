<!-- source: DeepWiki mcp.deepwiki.com · repo Karmaz95/Snake_Apple · page 6 Inter-Process Communication · fetched 2026-11-16 -->

# Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [X. NU/custom/mach_ipc/client_server_XPC/Makefile](X. NU/custom/mach_ipc/client_server_XPC/Makefile)
- [X. NU/custom/mach_ipc/client_server_XPC/com.crimson.xpc.message_service.plist](X. NU/custom/mach_ipc/client_server_XPC/com.crimson.xpc.message_service.plist)
- [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_client.c](X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_client.c)
- [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_service.c](X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_service.c)
- [X. NU/custom/mach_ipc/client_server_mig/Makefile](X. NU/custom/mach_ipc/client_server_mig/Makefile)
- [X. NU/custom/mach_ipc/client_server_mig/client.c](X. NU/custom/mach_ipc/client_server_mig/client.c)
- [X. NU/custom/mach_ipc/client_server_mig/message.defs](X. NU/custom/mach_ipc/client_server_mig/message.defs)
- [X. NU/custom/mach_ipc/client_server_mig/server.c](X. NU/custom/mach_ipc/client_server_mig/server.c)
- [X. NU/custom/mach_ipc/client_server_no_mig/Makefile](X. NU/custom/mach_ipc/client_server_no_mig/Makefile)
- [X. NU/custom/mach_ipc/client_server_no_mig/client.c](X. NU/custom/mach_ipc/client_server_no_mig/client.c)
- [X. NU/custom/mach_ipc/client_server_no_mig/server.c](X. NU/custom/mach_ipc/client_server_no_mig/server.c)

</details>



This document covers the various Inter-Process Communication (IPC) mechanisms demonstrated within the Snake_Apple project. These examples showcase different approaches to enabling communication between separate processes on macOS, from low-level Mach primitives to higher-level abstractions.

The focus is on practical implementations of three key IPC mechanisms:
1. Mach IPC with MIG (Mach Interface Generator)
2. Mach IPC without MIG (manual implementation)
3. XPC Services

For kernel-related exception handling mechanisms, see [Kernel and XNU](#5) and [Exception Handling](#5.2).

## IPC Mechanisms in macOS

macOS provides several mechanisms for processes to communicate with each other, forming a layered architecture from low-level to high-level abstractions.

```mermaid
graph TD
    subgraph "macOS IPC Mechanisms"
        Mach["Mach IPC (Kernel Level)"]
        MIG["MIG-based Interfaces"]
        NSMach["NSMachPort"]
        XPC["XPC Services"]
        Dist["NSDistributedNotificationCenter"]
        CFM["CFMessagePort"]
        
        Mach --> MIG
        Mach --> NSMach
        MIG --> XPC
        NSMach --> XPC
        NSMach --> Dist
        NSMach --> CFM
    end
    
    subgraph "Project Implementations"
        raw["client_server_no_mig"]
        mig["client_server_mig"]
        xpc["client_server_XPC"]
        
        Mach -.-> raw
        MIG -.-> mig
        XPC -.-> xpc
    end
```

This diagram illustrates the hierarchical relationship between different IPC mechanisms in macOS. At the lowest level is Mach IPC, which forms the foundation for higher-level abstractions. The Snake_Apple project implements examples at multiple levels of this hierarchy.

Sources: [X. NU/custom/mach_ipc/client_server_no_mig/client.c](), [X. NU/custom/mach_ipc/client_server_mig/client.c](), [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_client.c]()

## Mach IPC: The Foundation

Mach IPC provides the fundamental messaging primitives that underpin most of macOS's communication mechanisms. It operates using a port-based messaging system.

### Key Mach IPC Concepts

```mermaid
classDiagram
    class "mach_port_t" {
        Port reference
        Rights (SEND, RECEIVE)
    }
    
    class "bootstrap_server" {
        bootstrap_check_in()
        bootstrap_look_up()
    }
    
    class "mach_msg_header_t" {
        msgh_bits
        msgh_size
        msgh_remote_port
        msgh_local_port
        msgh_id
    }
    
    class "mach_msg()" {
        Send messages
        Receive messages
    }
    
    "bootstrap_server" --> "mach_port_t": registers/looks up
    "mach_msg_header_t" --> "mach_port_t": references
    "mach_msg()" --> "mach_msg_header_t": processes
```

Mach IPC uses a port-based architecture where:
1. Each port (`mach_port_t`) is a unidirectional communication channel
2. The bootstrap server acts as a name service for port registration and lookup
3. Messages include a header (`mach_msg_header_t`) containing routing information
4. The `mach_msg()` function handles sending and receiving messages

Sources: [X. NU/custom/mach_ipc/client_server_no_mig/server.c:6-42](), [X. NU/custom/mach_ipc/client_server_no_mig/client.c:13-52]()

## Raw Mach IPC Implementation

The project includes an example of manual Mach IPC implementation without using the MIG tool, showing how to work directly with Mach messaging primitives.

```mermaid
sequenceDiagram
    participant Client as "client.c"
    participant Bootstrap as "bootstrap_server"
    participant Server as "server.c"
    
    Note over Server: Register service
    Server->>Bootstrap: bootstrap_check_in("com.crimson.message_service")
    Bootstrap-->>Server: service_port
    
    Note over Client: Find service
    Client->>Bootstrap: bootstrap_look_up("com.crimson.message_service")
    Bootstrap-->>Client: service_port
    
    Note over Client: Prepare msg_t
    Note over Client: Configure header
    
    Client->>Server: mach_msg(MACH_SEND_MSG)
    
    Note over Server: Receive in loop
    Server->>Server: mach_msg(MACH_RCV_MSG)
    Note over Server: Process message
```

### Server Implementation
The server performs these key steps:
1. Gets a bootstrap port with `task_get_special_port()`
2. Registers with the bootstrap server using `bootstrap_check_in()`
3. Enters a message receive loop using `mach_msg()`
4. Processes received messages from a buffer

### Client Implementation
The client:
1. Gets a bootstrap port with `task_get_special_port()`
2. Looks up the service with `bootstrap_look_up()`
3. Prepares a message structure (`msg_t`) with header and data
4. Sends the message using `mach_msg()`

Sources: [X. NU/custom/mach_ipc/client_server_no_mig/server.c](), [X. NU/custom/mach_ipc/client_server_no_mig/client.c]()

## MIG-based Mach IPC

MIG (Mach Interface Generator) simplifies Mach IPC by generating code from interface definitions, handling message serialization and deserialization automatically.

```mermaid
graph TD
    subgraph "Development Process"
        defs["message.defs Interface"]
        mig["MIG Tool"]
        serverC["messageServer.c"]
        userC["messageUser.c"]
        header["message.h"]
        
        defs --> mig
        mig --> serverC
        mig --> userC
        mig --> header
    end
    
    subgraph "Runtime Components"
        client["client.c"]
        server["server.c"]
        USER["USER_send_message()"]
        SERVER["SERVER_send_message()"]
        bootstrap["bootstrap_server"]
        
        client --> USER
        USER --> bootstrap
        bootstrap --> server
        server --> SERVER
    end
```

### Interface Definition
The interface is defined in `message.defs` using MIG syntax:
```
subsystem message 400;
userprefix USER_;
serverprefix SERVER_;
simpleroutine send_message(
    server_port : mach_port_t;
    message     : pointer_t);
```

### Server Implementation
The server:
1. Registers with the bootstrap server using `bootstrap_check_in()`
2. Implements `SERVER_send_message()` to handle received messages
3. Uses MIG-generated `message_server()` function to dispatch messages
4. Runs a message server loop with `mach_msg_server()`

### Client Implementation
The client:
1. Looks up the service with `bootstrap_look_up()`
2. Calls the MIG-generated `USER_send_message()` function to send a message

Sources: [X. NU/custom/mach_ipc/client_server_mig/message.defs](), [X. NU/custom/mach_ipc/client_server_mig/server.c](), [X. NU/custom/mach_ipc/client_server_mig/client.c]()

## XPC Services

XPC (Cross Process Communication) is a higher-level IPC mechanism that builds on Mach IPC, adding security features, connection management, and a more developer-friendly API.

```mermaid
graph TD
    subgraph "XPC Service Architecture"
        plist["com.crimson.xpc.message_service.plist"]
        launchd["launchd"]
        service["crimson_xpc_service"]
        client["crimson_xpc_client"]
        
        plist --> launchd
        launchd --> service
        client --> launchd
        launchd --> client
        client <--> service
    end
    
    subgraph "XPC Runtime Components"
        conn["xpc_connection_t"]
        event["xpc_connection_set_event_handler()"]
        dict["xpc_dictionary_t"]
        
        conn --> event
        event --> dict
    end
```

### Service Registration and Launch
XPC services are registered with launchd via property list files. The `com.crimson.xpc.message_service.plist` contains:
- Service label (`com.crimson.xpc.message_service`)
- Program path (`/usr/local/bin/crimson_xpc_service`)
- Mach service registration entry

### XPC Service Implementation
The XPC service implementation:
1. Creates a Mach service listener with `xpc_connection_create_mach_service()`
2. Sets up connection handlers for client connections
3. Configures message handlers for each client
4. Processes dictionary-based messages
5. Sends replies to clients

### XPC Client Implementation
The client:
1. Creates a connection to the XPC service
2. Sets up event handlers for connection events
3. Creates and sends dictionary-based messages
4. Processes replies asynchronously

Sources: [X. NU/custom/mach_ipc/client_server_XPC/com.crimson.xpc.message_service.plist](), [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_service.c](), [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_client.c]()

## Comparison of IPC Mechanisms

The following table compares the IPC mechanisms demonstrated in the Snake_Apple project:

| Feature | Raw Mach IPC | MIG-based Mach IPC | XPC Services |
|---------|-------------|-------------------|--------------|
| **Level of Abstraction** | Low | Medium | High |
| **Message Construction** | Manual | Generated | Dictionary-based |
| **Error Handling** | Manual | Partially automatic | Automatic |
| **Service Discovery** | Bootstrap server | Bootstrap server | launchd + Bootstrap |
| **Security Features** | Basic | Basic | Enhanced |
| **Connection Management** | Manual | Manual | Automatic |
| **Memory Management** | Manual | Partially automatic | Reference counting |
| **Implementation Complexity** | High | Medium | Low |
| **Message Type Support** | Basic | Generated types | Rich object types |

## Implementation Details

Let's look more closely at each implementation's key code patterns:

### Raw Mach IPC
Custom message structure in [X. NU/custom/mach_ipc/client_server_no_mig/client.c:13-16]():
```
typedef struct {
    mach_msg_header_t h;  // Header must be first member
    char d[1024];         // Data buffer follows immediately after header
} msg_t;
```

Message handling loop in [X. NU/custom/mach_ipc/client_server_no_mig/server.c:32-52]():
```
while (1) {
    // Receive message
    kr = mach_msg(
        msg,                    // Buffer to receive message
        MACH_RCV_MSG,          // Receive-only operation
        0,                     // Send size (unused for receive)
        sizeof(buffer),        // Maximum receive size
        service_port,          // Port to receive on
        MACH_MSG_TIMEOUT_NONE, // No timeout
        MACH_PORT_NULL         // No notify port
    );
    
    // Process received message...
}
```

### MIG-based Mach IPC
The MIG-generated code handles message serialization and deserialization, server loop, and dispatch logic. The implementation in [X. NU/custom/mach_ipc/client_server_mig/server.c:14-22]() shows the message handler:
```
kern_return_t SERVER_send_message(
    mach_port_t server_port,
    vm_offset_t message,
    mach_msg_type_number_t messageCnt)
{
    // Simply print the received message
    printf("Received message: %s\n", (char*)message);
    return KERN_SUCCESS;
}
```

### XPC Service
XPC connection setup and event handling in [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_service.c:13-49]():
```
xpc_connection_t service = xpc_connection_create_mach_service(
    "com.crimson.xpc.message_service",
    dispatch_get_main_queue(),
    XPC_CONNECTION_MACH_SERVICE_LISTENER
);

xpc_connection_set_event_handler(service, ^(xpc_object_t peer) {
    // Handle new connections
    // ...
    
    xpc_connection_set_event_handler(peer, ^(xpc_object_t message) {
        // Handle messages
        // ...
    });
    
    xpc_connection_resume(peer);
});
```

Client message handling in [X. NU/custom/mach_ipc/client_server_XPC/crimson_xpc_client.c:42-53]():
```
xpc_connection_send_message_with_reply(conn, message, 
    dispatch_get_main_queue(), ^(xpc_object_t reply) {
        // Process reply
        // ...
    });
```

These implementations demonstrate a progression from low-level, manual IPC to higher-level, more automated messaging systems, showcasing the range of options available for inter-process communication on macOS.

---

