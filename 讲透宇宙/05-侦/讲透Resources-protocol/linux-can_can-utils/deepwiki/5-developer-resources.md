<!-- source: DeepWiki mcp.deepwiki.com · repo linux-can/can-utils · page 5 Developer Resources · fetched 2026-11-16 -->

# Developer Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/linux/can.h](include/linux/can.h)
- [include/linux/can/j1939.h](include/linux/can/j1939.h)
- [include/linux/can/netlink.h](include/linux/can/netlink.h)
- [lib.c](lib.c)
- [lib.h](lib.h)

</details>



This page provides essential information for developers who want to understand, modify, or extend the CAN utilities in the linux-can/can-utils repository. It serves as a central reference for the core libraries, data structures, and programming patterns used throughout the codebase.

For build system details, see [Build System](#1.1). For installation instructions, see [Installation](#1.2).

## Library Architecture

The CAN utilities are built on a common set of libraries that handle frame parsing, formatting, and socket communications. These libraries provide a consistent foundation for the various utility applications.

### Core Library Structure

```mermaid
graph TD
    subgraph "Core Libraries"
        lib["lib.c/lib.h<br>CAN Frame Parsing/Formatting"]
        libj1939["libj1939.c/libj1939.h<br>J1939 Protocol Support"]
    end
    
    subgraph "User Applications"
        basic["Basic CAN Utilities<br>(candump, cansend, etc.)"]
        j1939["J1939 Utilities<br>(j1939cat, j1939spy, etc.)"]
        isotp["ISO-TP Utilities<br>(isotpsend, isotprecv, etc.)"]
    end
    
    lib --> basic
    lib --> isotp
    lib --> libj1939
    libj1939 --> j1939
```

Sources: [lib.c](), [lib.h]()

### Frame Processing Flow

```mermaid
flowchart LR
    subgraph "Frame Processing"
        direction TB
        parse["parse_canframe()<br>ASCII to CAN struct"] --> process["CAN Frame Processing"]
        process --> format["snprintf_canframe()<br>CAN struct to ASCII"]
    end
    
    subgraph "Socket Layer"
        direction TB
        socket["Socket API"] --> send["send()"]
        recv["recv()"] --> socket
    end
    
    format --> send
    recv --> parse
```

Sources: [lib.c:157-309](), [lib.c:311-433]()

## Key Data Structures

The CAN utilities work with several key data structures that represent CAN frames in different formats. Understanding these structures is essential for developers working with the codebase.

### CAN Frame Structures

```mermaid
classDiagram
    class can_frame {
        canid_t can_id
        __u8 len
        __u8 __pad
        __u8 __res0
        __u8 len8_dlc
        __u8 data[8]
    }
    
    class canfd_frame {
        canid_t can_id
        __u8 len
        __u8 flags
        __u8 __res0
        __u8 __res1
        __u8 data[64]
    }
    
    class canxl_frame {
        canid_t prio
        __u8 flags
        __u8 sdt
        __u16 len
        __u32 af
        __u8 data[2048]
    }
    
    class cu_t {
        +struct can_frame cc
        +struct canfd_frame fd
        +struct canxl_frame xl
    }
    
    cu_t o-- can_frame
    cu_t o-- canfd_frame
    cu_t o-- canxl_frame
```

Sources: [include/linux/can.h:120-134](), [include/linux/can.h:173-180](), [include/linux/can.h:213-220](), [lib.h:60-64]()

### CAN Frame Types Comparison

| Type | Max Data Length | Header Size | Total Frame Size | Flags |
|------|----------------|-------------|-----------------|-------|
| Classical CAN | 8 bytes | 4 bytes | 16 bytes | RTR, EFF, ERR |
| CAN FD | 64 bytes | 8 bytes | 72 bytes | BRS, ESI, FDF |
| CAN XL | 2048 bytes | 12 bytes | 2060 bytes | XLF, SEC, RRS |

Sources: [include/linux/can.h:89-105](), [include/linux/can.h:160-162](), [include/linux/can.h:193-195]()

## Frame Parsing and Formatting

The library provides functions for converting between ASCII string representations and binary CAN frame structures. These functions are central to many of the CAN utilities.

### Frame Parsing Functions

| Function | Purpose | Input Format | Return Value |
|----------|---------|--------------|--------------|
| `parse_canframe()` | Convert ASCII to CAN frame structure | `"123#11.22.33"` or `"123##112233"` or `"45123#81:00:12345678#11.22.33"` | Frame size (CAN_MTU, CANFD_MTU, or CANXL_MTU) |
| `snprintf_canframe()` | Convert CAN frame to ASCII | CAN frame in `cu_t` | Length of formatted string |
| `snprintf_long_canframe()` | Format CAN frame with additional details | CAN frame in `cu_t` + view options | Length of formatted string |
| `snprintf_can_error_frame()` | Format error frame details | Error frame | Length of formatted string |

Sources: [lib.c:157-309](), [lib.c:311-433](), [lib.c:435-658](), [lib.c:821-878]()

### ASCII CAN Frame Format Examples

| Frame Type | ASCII Format | Description |
|------------|--------------|------------|
| Classical CAN | `123#1122334455667788` | Standard ID, 8 bytes data |
| Classical CAN | `12345678#1122334455667788` | Extended ID, 8 bytes data |
| Classical CAN with RTR | `123#R` | RTR frame, no data |
| Classical CAN with DLC | `123#1122334455667788_E` | 8 bytes data with DLC=14 |
| CAN FD | `123##11122334455667788` | CAN FD frame with flags=1 |
| CAN XL | `45123#81:00:12345678#11223344` | CAN XL frame with VCID=0x45, PRIO=0x123 |

Sources: [lib.h:112-172](), [lib.h:182-202]()

## Programming with SocketCAN

SocketCAN provides a socket-based API for CAN communication. This section covers the key aspects of programming with the SocketCAN interface.

### Socket Communication Flow

```mermaid
sequenceDiagram
    participant App as "CAN Application"
    participant Socket as "Socket API"
    participant Driver as "CAN Driver"
    participant Interface as "CAN Interface"
    
    App->>Socket: socket(PF_CAN, SOCK_RAW, CAN_RAW)
    App->>Socket: bind(sockfd, &addr, sizeof(addr))
    
    App->>Socket: send(sockfd, &frame, sizeof(frame), 0)
    Socket->>Driver: Write CAN frame
    Driver->>Interface: Transmit on bus
    
    Interface->>Driver: Receive from bus
    Driver->>Socket: Read CAN frame
    Socket->>App: recv(sockfd, &frame, sizeof(frame), 0)
```

Sources: [include/linux/can.h:230-237](), [include/linux/can.h:255-281]()

### Socket Protocol Types

| Protocol | Constant | Description | Use Case |
|----------|----------|-------------|----------|
| CAN_RAW | 1 | Raw CAN frame access | Basic frame transmission/reception |
| CAN_BCM | 2 | Broadcast Manager | Cyclic transmission, content filtering |
| CAN_ISOTP | 6 | ISO 15765-2 Transport Protocol | Multi-frame messaging |
| CAN_J1939 | 7 | SAE J1939 | Heavy-duty vehicle networking |

Sources: [include/linux/can.h:230-237]()

## Working with CAN Identifiers

CAN identifiers are a fundamental part of CAN communication. Understanding their structure and manipulation is important for developers.

### CAN Identifier Structure

```mermaid
graph TD
    subgraph "CAN Identifier (32 bits)"
        direction LR
        eff["EFF Flag<br>bit 31"] --> rtr["RTR Flag<br>bit 30"]
        rtr --> err["ERR Flag<br>bit 29"]
        err --> eid["Extended ID<br>bits 0-28"]
    end
    
    subgraph "CAN SFF (11 bits)"
        sff["Standard ID<br>bits 0-10"]
    end
    
    subgraph "CAN EFF (29 bits)"
        eff_id["Extended ID<br>bits 0-28"]
    end
    
    subgraph "CAN XL Priority (11 bits + VCID)"
        prio["Priority<br>bits 0-10"] --> vcid["VCID<br>8 bits in separate field"]
    end
```

Sources: [include/linux/can.h:55-64](), [include/linux/can.h:198-200]()

### CAN Identifier Flags and Masks

| Constant | Value | Purpose |
|----------|-------|---------|
| CAN_EFF_FLAG | 0x80000000 | Extended Frame Format flag |
| CAN_RTR_FLAG | 0x40000000 | Remote Transmission Request flag |
| CAN_ERR_FLAG | 0x20000000 | Error Message Frame flag |
| CAN_SFF_MASK | 0x000007FF | Standard Frame Format mask (11 bits) |
| CAN_EFF_MASK | 0x1FFFFFFF | Extended Frame Format mask (29 bits) |
| CANXL_PRIO_MASK | 0x000007FF | CAN XL priority mask (11 bits) |

Sources: [include/linux/can.h:55-64]()

## Error Handling

Error handling is an important aspect of CAN programming. The SocketCAN utilities provide support for detecting and reporting various error conditions.

### Error Classes and Types

```mermaid
graph TD
    subgraph "Error Classes"
        direction LR
        tx_timeout["tx-timeout"]
        lost_arb["lost-arbitration"]
        ctrl_prob["controller-problem"]
        proto_viol["protocol-violation"]
        transceiver["transceiver-status"]
        no_ack["no-acknowledgement"]
        bus_off["bus-off"]
        bus_error["bus-error"]
        restart["restarted-after-bus-off"]
        counter["error-counter-tx-rx"]
    end
    
    subgraph "Controller Problems"
        direction LR
        rx_overflow["rx-overflow"]
        tx_overflow["tx-overflow"]
        rx_warning["rx-error-warning"]
        tx_warning["tx-error-warning"]
        rx_passive["rx-error-passive"]
        tx_passive["tx-error-passive"]
        back_active["back-to-error-active"]
    end
    
    ctrl_prob --> rx_overflow
    ctrl_prob --> tx_overflow
    ctrl_prob --> rx_warning
    ctrl_prob --> tx_warning
    ctrl_prob --> rx_passive
    ctrl_prob --> tx_passive
    ctrl_prob --> back_active
```

Sources: [lib.c:660-671](), [lib.c:673-681]()

## J1939 Protocol Support

The SocketCAN utilities include support for the SAE J1939 protocol, which is commonly used in heavy-duty vehicles.

### J1939 Addressing

```mermaid
graph TD
    subgraph "J1939 Address Components"
        direction LR
        pgn["PGN<br>Parameter Group Number"] --> pf["PF<br>PDU Format"]
        pgn --> ps["PS<br>PDU Specific"]
        pgn --> dp["DP<br>Data Page"]
        
        name["NAME<br>64-bit Identifier"] --> id["Identity Number<br>21 bits"]
        name --> mfr["Manufacturer Code<br>11 bits"]
        name --> function["Function<br>8 bits"]
        name --> instance["Function Instance<br>5 bits"]
    end
```

Sources: [include/linux/can/j1939.h:30-39](), [include/linux/can/j1939.h:47-60]()

### J1939 Socket Options

| Option | Purpose |
|--------|---------|
| SO_J1939_FILTER | Set message filters |
| SO_J1939_PROMISC | Set/clear promiscuous mode |
| SO_J1939_SEND_PRIO | Set priority for outgoing messages |
| SO_J1939_ERRQUEUE | Access error queue |

Sources: [include/linux/can/j1939.h:62-69]()

## Best Practices for CAN Development

Based on the design patterns in the linux-can/can-utils codebase, here are some recommended best practices for CAN development:

1. **Use Common Library Functions**: Leverage the functions in `lib.c`/`lib.h` for parsing and formatting CAN frames
2. **Handle Multiple Frame Types**: Design your code to handle Classical CAN, CAN FD, and CAN XL frames using the `cu_t` union
3. **Check Return Values**: Always check the return values of functions like `parse_canframe()` for error conditions
4. **Use Appropriate Socket Type**: Choose the right socket type (RAW, BCM, ISOTP, J1939) based on your application needs
5. **Handle Errors Gracefully**: Use error frames to detect and handle bus errors appropriately

Sources: [lib.c](), [lib.h]()

## Contributing to the Project

When contributing to the CAN utilities project, follow these guidelines:

1. **Maintain Compatibility**: Ensure backward compatibility with existing APIs
2. **Follow Coding Style**: Match the existing coding style in the repository
3. **Add Tests**: Test your changes with different CAN frame types and edge cases
4. **Update Documentation**: Provide clear documentation for new features or changes
5. **Submit Pull Requests**: Submit your changes via pull requests to the [GitHub repository](https://github.com/linux-can/can-utils)

## Further Resources

For more detailed information on specific topics, refer to these wiki sections:

- [Core Library Functions](#5.1) - Detailed documentation of individual library functions
- [CAN Frame Structures](#5.2) - In-depth explanation of CAN frame structures
- [Socket Programming with SocketCAN](#5.3) - Comprehensive guide to socket programming

External resources:
- Linux Kernel CAN Documentation: `/Documentation/networking/can.rst` in the Linux kernel source
- SocketCAN Mailing List: linux-can@vger.kernel.org

---

