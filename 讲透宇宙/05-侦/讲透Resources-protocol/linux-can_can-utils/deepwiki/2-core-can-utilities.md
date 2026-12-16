<!-- source: DeepWiki mcp.deepwiki.com · repo linux-can/can-utils · page 2 Core CAN Utilities · fetched 2026-11-16 -->

# Core CAN Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [candump.c](candump.c)
- [cangen.c](cangen.c)
- [cansend.c](cansend.c)

</details>



The Core CAN Utilities provide fundamental tools for interacting with Controller Area Network (CAN) buses through Linux's SocketCAN subsystem. These utilities enable monitoring, generating, and transmitting CAN frames with support for Classical CAN (CAN 2.0), CAN FD (Flexible Data-rate), and CAN XL (Extended Length) protocols. This page documents the architecture, common interfaces, and functionality of these essential utilities.

For protocol-specific tools built on top of the core utilities, see [Protocol-Specific Utilities](#3). For information about log file conversion tools, see [Log File Conversion](#4.1).

## Architecture Overview

The Core CAN Utilities are user-space applications that interface with the Linux kernel's SocketCAN subsystem through the CAN_RAW socket interface.

### Component Interaction Diagram

```mermaid
flowchart TD
    subgraph "Linux Kernel"
        socketcan["SocketCAN Subsystem"]
        rawsock["CAN_RAW Socket Interface"]
    end
    
    subgraph "Core CAN Utilities"
        candump["candump\nMonitor CAN traffic"]
        cangen["cangen\nGenerate CAN frames"]
        cansend["cansend\nSend single CAN frame"]
        canplayer["canplayer\nReplay recorded CAN traffic"]
        canbusload["canbusload\nMeasure bus load"]
        cansniffer["cansniffer\nVisualize changing data"]
    end
    
    subgraph "Physical Hardware"
        candev["CAN Interface\n(vcan0, can0, etc.)"]
    end
    
    candev <--> socketcan
    socketcan <--> rawsock
    
    candump --> rawsock
    cangen --> rawsock
    cansend --> rawsock
    canplayer --> rawsock
    canbusload --> rawsock
    cansniffer --> rawsock
```

Sources: [candump.c:493-505](), [cangen.c:740-754](), [cansend.c:134-149]()

### Socket Interface Model

```mermaid
flowchart LR
    subgraph "Socket Creation"
        socket_pf["socket(PF_CAN, SOCK_RAW, CAN_RAW)"]
        bind_if["bind() to CAN interface"]
        socket_opt["Set socket options\n- CAN_RAW_FILTER\n- CAN_RAW_FD_FRAMES\n- CAN_RAW_XL_FRAMES"]
    end
    
    subgraph "Frame Processing"
        cc["Classical CAN\n8 bytes max"]
        fd["CAN FD\n64 bytes max"]
        xl["CAN XL\n2048 bytes max"]
    end
    
    subgraph "I/O Operations"
        read_op["read()/recvmsg()"]
        write_op["write()/sendmsg()"]
    end
    
    socket_pf --> bind_if
    bind_if --> socket_opt
    
    socket_opt --> read_op
    socket_opt --> write_op
    
    read_op --> cc
    read_op --> fd
    read_op --> xl
    
    cc --> write_op
    fd --> write_op
    xl --> write_op
```

Sources: [candump.c:493-534](), [cansend.c:133-203](), [cangen.c:740-829]()

## Frame Type Support

The core utilities support three CAN frame types:

1. **Classical CAN (CAN 2.0)**: Up to 8 bytes payload with standard (11-bit) or extended (29-bit) identifiers
2. **CAN FD**: Up to 64 bytes payload with optional bitrate switching
3. **CAN XL**: Up to 2048 bytes payload with additional header fields

### Frame Structure Overview

```mermaid
flowchart TD
    subgraph "Frame Storage Union"
        direction LR
        cu["cu_t Union"]
        
        subgraph "Classical CAN"
            cc["struct can_frame
            - can_id (32 bits)
            - len (8 bits)
            - len8_dlc (8 bits)
            - __res0 (8 bits)
            - __res1 (8 bits)
            - data[8]"]
        end
        
        subgraph "CAN FD"
            fd["struct canfd_frame
            - can_id (32 bits)
            - len (8 bits)
            - flags (8 bits)
            - __res0 (8 bits)
            - __res1 (8 bits)
            - data[64]"]
        end
        
        subgraph "CAN XL"
            xl["struct canxl_frame
            - prio (32 bits)
            - flags (8 bits)
            - sdt (8 bits)
            - len (16 bits)
            - af (32 bits)
            - data[...]"]
        end
        
        cu --> cc
        cu --> fd
        cu --> xl
    end
```

Sources: [candump.c:714-715](), [cangen.c:452-887](), [cansend.c:116-186]()

### Frame Type Detection and Handling

The utilities detect and handle different frame types based on MTU (Maximum Transmission Unit) size:

| Frame Type | MTU Constant | Size | Maximum Data Length |
|------------|--------------|------|---------------------|
| Classical CAN | CAN_MTU | 16 bytes | 8 bytes |
| CAN FD | CANFD_MTU | 72 bytes | 64 bytes |
| CAN XL | CANXL_MTU | variable | up to 2048 bytes |

Sources: [candump.c:758-778](), [cansend.c:151-186](), [cangen.c:780-830]()

## Core Utilities

### candump

The `candump` utility monitors CAN traffic on one or more interfaces and displays received frames. It provides real-time visibility into CAN bus activity.

Key features:
- Multiple interface monitoring
- Timestamp support (absolute, delta, zero)
- Hardware timestamps
- Color-coded output
- ASCII or binary representation
- Filtering based on CAN ID and/or error mask
- Log file creation
- Drop monitor

Example usage:
```
candump -c -t a can0,123:7FF,400:700,#000000FF
```

Sources: [candump.c:123-167](), [candump.c:282-450]()

### cangen

The `cangen` utility generates CAN frames with configurable properties and timing. It's useful for testing and simulation.

Key features:
- Configurable gap between frames
- Customizable ID generation (random, incremental, fixed)
- Customizable data length and content
- Support for all frame types (Classical CAN, CAN FD, CAN XL)
- Burst mode transmission
- SO_TXTIME support for precise timing

Example usage:
```
cangen vcan0 -g 4 -I 42A -L 1 -D i -v -v
```

Sources: [cangen.c:167-225](), [cangen.c:451-717]()

### cansend

The `cansend` utility sends a single CAN frame with specified properties. It provides a simple way to inject specific frames onto the bus.

Key features:
- Support for all frame types
- Flexible frame specification syntax
- Direct command-line specification of frame content

Example usage:
```
cansend vcan0 5A1#11.2233.44556677.88
```

Sources: [cansend.c:59-104](), [cansend.c:106-214]()

## Common Implementation Patterns

### Socket Configuration

All utilities follow a similar pattern for socket setup:

1. Create a socket with `socket(PF_CAN, SOCK_RAW, CAN_RAW)`
2. Determine the interface index 
3. Configure socket options for the desired frame type
4. Bind the socket to the CAN interface
5. Set additional socket options as needed (filtering, timestamps, etc.)

```mermaid
sequenceDiagram
    participant App as "CAN Utility"
    participant Sock as "Socket Layer"
    participant SocketCAN as "SocketCAN Subsystem"
    participant Device as "CAN Device"
    
    App->>Sock: socket(PF_CAN, SOCK_RAW, CAN_RAW)
    Sock-->>App: socket_fd
    
    App->>Sock: ioctl(SIOCGIFINDEX)
    Sock-->>App: interface_index
    
    Note over App,Sock: Enable extended features as needed
    App->>Sock: setsockopt(CAN_RAW_FD_FRAMES)
    App->>Sock: setsockopt(CAN_RAW_XL_FRAMES)
    App->>Sock: setsockopt(CAN_RAW_FILTER)
    
    App->>Sock: bind(socket_fd, can_interface)
    Sock->>SocketCAN: Register socket
    SocketCAN->>Device: Configure interface
    
    Note over App,Device: Transmission/Reception
    App->>Sock: write/send (for transmit)
    Sock->>SocketCAN: Forward frame
    SocketCAN->>Device: Transmit frame
    
    Device->>SocketCAN: Receive frame
    SocketCAN->>Sock: Forward to socket
    Sock->>App: read/recv (for receive)
```

Sources: [candump.c:493-676](), [cangen.c:740-848](), [cansend.c:134-203]()

### Frame Handling

The utilities use a common union structure (`cu_t`) to handle all frame types:

```c
union {
    struct can_frame cc;     /* Classical CAN */
    struct canfd_frame fd;   /* CAN FD */
    struct canxl_frame xl;   /* CAN XL */
} cu;
```

This allows efficient processing of any frame type while minimizing code duplication.

Sources: [candump.c:322](), [cangen.c:496](), [cansend.c:116]()

### Timestamp Handling

The utilities provide several timestamp modes:

1. Absolute timestamps (`-t a`)
2. Absolute timestamps with date (`-t A`)
3. Delta timestamps (`-t d`)
4. Zero-based timestamps (`-t z`)
5. Hardware timestamps (`-H`)

These modes are implemented in the `sprint_timestamp()` function, which formats timestamps for display.

Sources: [candump.c:223-279](), [candump.c:344-356](), [candump.c:640-660]()

## Advanced Features

### Frame Filtering

The utilities support sophisticated filtering using the CAN_RAW_FILTER socket option:

- ID and mask filtering: `<can_id>:<can_mask>` (matches when `<received_can_id> & mask == can_id & mask`)
- Inverse filtering: `<can_id>~<can_mask>` (matches when `<received_can_id> & mask != can_id & mask`)
- Error frame filtering: `#<error_mask>`
- Logical AND (join) filters: `[j|J]`

These filters are applied at the kernel level, significantly reducing CPU usage by filtering frames before they reach user space.

Sources: [candump.c:535-601](), [candump.c:152-159]()

### Bus Load Monitoring

The `canbusload` utility computes and displays CAN bus load as a percentage of the theoretical maximum bandwidth, helping to identify potential congestion issues.

### Real-Time Visualization

The `cansniffer` utility provides a dynamic view of CAN traffic, highlighting changing data bytes for easier pattern recognition.

## Command Line Interface Patterns

The core utilities share common command-line interface patterns:

1. The first argument typically specifies the CAN interface
2. Frame specifications follow a consistent syntax
3. Options follow the POSIX-style single-letter format
4. Verbose modes use multiple `-v` flags
5. Help is available via `-h` or invalid usage

Most utilities support extra interface specifications like:
```
<ifname>[,filter]*
```

Where filters can be any of the filter expressions described in the filtering section.

Sources: [candump.c:148-159](), [cangen.c:197-205](), [cansend.c:97-103]()

## Frame Specification Format

The utilities use a consistent format for specifying CAN frames on the command line:

### Classical CAN:
```
<can_id>#<data>          - Data frame
<can_id>#R<len>          - RTR frame
<can_id>#<data>_<dlc>    - Data frame with specific DLC
```

### CAN FD:
```
<can_id>##<flags><data>  - CAN FD frame with flags
```

### CAN XL:
```
<vcid><prio>#<flags>:<sdt>:<af>#<data> - CAN XL frame
```

Sources: [cansend.c:66-96](), [cansend.c:126-127]()

For a deeper understanding of how to use these utilities in specific scenarios, see [CAN Bus Monitoring](#2.1) for information on monitoring tools, [CAN Frame Generation and Transmission](#2.2) for details on sending frames, and [CAN Bus Analysis and Testing](#2.3) for analyzing bus behavior.

---

