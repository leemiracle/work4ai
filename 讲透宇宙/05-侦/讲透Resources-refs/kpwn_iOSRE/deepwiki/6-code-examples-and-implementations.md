<!-- source: DeepWiki mcp.deepwiki.com · repo kpwn/iOSRE · page 6 Code Examples and Implementations · fetched 2026-11-16 -->

# Code Examples and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wiki/code/ipc/client.c](wiki/code/ipc/client.c)
- [wiki/code/ipc/server.c](wiki/code/ipc/server.c)

</details>



This page provides practical code samples that demonstrate iOS system programming concepts and reverse engineering techniques. The examples focus on low-level system interfaces and implementation patterns commonly encountered when analyzing iOS internals.

The code examples serve as educational references for understanding how iOS system components interact at the programmatic level. For comprehensive setup of development environments to compile and run these examples, see [Development Environment Setup](#5). For theoretical background on the underlying system architectures, see [iOS System Internals](#3).

## Available Code Examples

The repository contains working implementations that demonstrate key iOS system programming concepts:

| Example Type | Location | Purpose |
|--------------|----------|---------|
| Mach IPC Client/Server | `wiki/code/ipc/` | Demonstrates inter-process communication using Mach messages |

### Inter-Process Communication Implementation

The IPC examples provide a complete working demonstration of Mach message passing between processes using the bootstrap service registration mechanism. This implementation pattern is fundamental to understanding how iOS system services communicate.

**Mach IPC Architecture Overview**

```mermaid
graph LR
    subgraph "Bootstrap Service"
        bootstrap_port["bootstrap_port"]
    end
    
    subgraph "Server Process"
        server_c["server.c"]
        receive_port["receive_port"]
        bootstrap_check_in["bootstrap_check_in()"]
        mach_msg_recv["mach_msg(MACH_RCV_MSG)"]
    end
    
    subgraph "Client Process"  
        client_c["client.c"]
        send_port["send_port"]
        bootstrap_look_up["bootstrap_look_up()"]
        mach_msg_send["mach_msg(MACH_SEND_MSG)"]
    end
    
    subgraph "Message Structures"
        message_send["message_send struct"]
        message_recv["message_recv struct"]
        mach_msg_header_t["mach_msg_header_t"]
        mach_msg_trailer_t["mach_msg_trailer_t"]
    end
    
    server_c --> bootstrap_check_in
    bootstrap_check_in --> bootstrap_port
    bootstrap_check_in --> receive_port
    receive_port --> mach_msg_recv
    
    client_c --> bootstrap_look_up
    bootstrap_look_up --> bootstrap_port
    bootstrap_look_up --> send_port
    send_port --> mach_msg_send
    
    mach_msg_send --> mach_msg_recv
    
    message_send --> mach_msg_header_t
    message_recv --> mach_msg_header_t
    message_recv --> mach_msg_trailer_t
```

Sources: [wiki/code/ipc/client.c:1-58](), [wiki/code/ipc/server.c:1-51]()

## Server Implementation Details

The server implementation demonstrates the receiving side of Mach IPC communication. Key components include:

**Service Registration Pattern**
- Uses `bootstrap_check_in()` to register the service name "test_service" with launchd [wiki/code/ipc/server.c:21]()
- Obtains a `receive_port` for listening to incoming messages [wiki/code/ipc/server.c:18]()
- Implements blocking receive operation using `mach_msg()` with `MACH_RCV_MSG` flag [wiki/code/ipc/server.c:32-40]()

**Message Structure Design**
The `message_recv` structure follows Mach message conventions:
- `mach_msg_header_t header` - Required message header [wiki/code/ipc/server.c:10]()
- `uint32_t x` - Application-specific data payload [wiki/code/ipc/server.c:11]()
- `mach_msg_trailer_t trailer` - Kernel-added message trailer [wiki/code/ipc/server.c:12]()

```mermaid
graph TD
    subgraph "Server Message Flow"
        main["main()"]
        bootstrap_check_in_call["bootstrap_check_in(bootstrap_port, \"test_service\", &receive_port)"]
        malloc_msg["malloc(sizeof(message_recv))"]
        bzero_msg["bzero(msg, sizeof(message_recv))"]
        set_header["msg->header.msgh_size = sizeof(message_recv)"]
        mach_msg_call["mach_msg(&msg->header, MACH_RCV_MSG, ...)"]
        print_data["printf(\"received: %d\", msg->x)"]
        
        main --> bootstrap_check_in_call
        bootstrap_check_in_call --> malloc_msg
        malloc_msg --> bzero_msg
        bzero_msg --> set_header
        set_header --> mach_msg_call
        mach_msg_call --> print_data
    end
    
    subgraph "Error Handling"
        check_bootstrap["kr != KERN_SUCCESS"]
        check_mach_msg["kr != MACH_MSG_SUCCESS"]
        
        bootstrap_check_in_call --> check_bootstrap
        mach_msg_call --> check_mach_msg
    end
```

Sources: [wiki/code/ipc/server.c:15-50]()

## Client Implementation Details

The client implementation demonstrates the sending side of Mach IPC communication:

**Service Discovery Pattern**
- Uses `bootstrap_look_up()` to resolve the service name "test_service" to a send port [wiki/code/ipc/client.c:20]()
- Configures message header with `MACH_MSGH_BITS(MACH_MSG_TYPE_MOVE_SEND, 0)` [wiki/code/ipc/client.c:34]()
- Sends message using `mach_msg()` with `MACH_SEND_MSG` flag [wiki/code/ipc/client.c:39-47]()

**Message Header Configuration**
The client properly configures the Mach message header:
- `msgh_bits` - Specifies port usage semantics [wiki/code/ipc/client.c:34]()
- `msgh_remote_port` - Target port for message delivery [wiki/code/ipc/client.c:35]()
- `msgh_size` - Total message size including header [wiki/code/ipc/client.c:36]()

```mermaid
graph TD
    subgraph "Client Message Preparation"
        main_client["main()"]
        bootstrap_lookup["bootstrap_look_up(bootstrap_port, \"test_service\", &send_port)"]
        malloc_send["malloc(sizeof(message_send))"]
        bzero_send["bzero(msg, sizeof(message_send))"]
        set_bits["msg->header.msgh_bits = MACH_MSGH_BITS(MACH_MSG_TYPE_MOVE_SEND, 0)"]
        set_remote["msg->header.msgh_remote_port = send_port"]
        set_size["msg->header.msgh_size = sizeof(message_send)"]
        set_data["msg->x = 1000"]
        mach_msg_send_call["mach_msg(&msg->header, MACH_SEND_MSG, ...)"]
        
        main_client --> bootstrap_lookup
        bootstrap_lookup --> malloc_send
        malloc_send --> bzero_send
        bzero_send --> set_bits
        set_bits --> set_remote
        set_remote --> set_size
        set_size --> set_data
        set_data --> mach_msg_send_call
    end
    
    subgraph "Message Send Parameters"
        send_params["mach_msg() parameters"]
        msg_header["&(msg->header)"]
        send_flag["MACH_SEND_MSG"]
        send_size["sizeof(message_send)"]
        recv_size["0 (not receiving)"]
        recv_port["MACH_PORT_NULL"]
        timeout["MACH_MSG_TIMEOUT_NONE"]
        notify_port["MACH_PORT_NULL"]
        
        mach_msg_send_call --> send_params
        send_params --> msg_header
        send_params --> send_flag
        send_params --> send_size
        send_params --> recv_size
        send_params --> recv_port
        send_params --> timeout
        send_params --> notify_port
    end
```

Sources: [wiki/code/ipc/client.c:14-57]()

## Key Implementation Patterns

### Memory Management
Both implementations follow consistent memory management patterns:
- Dynamic allocation using `malloc()` for message structures [wiki/code/ipc/client.c:26](), [wiki/code/ipc/server.c:27]()
- Zero-initialization using `bzero()` to prevent data corruption [wiki/code/ipc/client.c:27](), [wiki/code/ipc/server.c:28]()

### Error Handling
Standard kernel return code checking:
- All Mach system calls return `kern_return_t` values
- Success is indicated by `KERN_SUCCESS` or `MACH_MSG_SUCCESS`
- Error strings obtained via `mach_error_string()` [wiki/code/ipc/client.c:50](), [wiki/code/ipc/server.c:43]()

### Bootstrap Service Integration
Both processes interact with launchd's bootstrap service:
- Server registers using `bootstrap_check_in()` [wiki/code/ipc/server.c:21]()
- Client discovers using `bootstrap_look_up()` [wiki/code/ipc/client.c:20]()
- Service name "test_service" acts as the namespace identifier

## Compilation and Usage

These examples require macOS or iOS development environment with Mach headers available. The code demonstrates fundamental patterns that appear throughout iOS system services and can be compiled using standard development tools configured through the setup procedures documented in [Common Utilities Installation](#5.1).

For deeper understanding of the underlying Mach microkernel concepts demonstrated in these examples, see [XNU Kernel Architecture](#3.1). For broader context on how these IPC patterns fit into iOS security architecture, see [iOS Security Mitigations](#3.4).

Sources: [wiki/code/ipc/client.c:1-58](), [wiki/code/ipc/server.c:1-51]()

---

