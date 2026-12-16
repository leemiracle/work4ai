<!-- source: DeepWiki mcp.deepwiki.com · repo linux-can/can-utils · page 3 Protocol-Specific Utilities · fetched 2026-11-16 -->

# Protocol-Specific Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isotprecv.c](isotprecv.c)
- [isotpsend.c](isotpsend.c)
- [isotptun.c](isotptun.c)
- [j1939acd.c](j1939acd.c)
- [j1939cat.c](j1939cat.c)
- [j1939spy.c](j1939spy.c)
- [j1939sr.c](j1939sr.c)

</details>



## Overview

This page documents the utilities available for working with higher-level protocols built on top of the basic CAN bus protocol in the SocketCAN subsystem. While the [Core CAN Utilities](#2) focus on raw CAN frame transmission and reception, the protocol-specific utilities provide functionality for working with protocols that add message segmentation, flow control, addressing, and other features on top of the basic CAN protocol.

The main protocols covered by these utilities are:

1. **ISO-TP (ISO 15765-2)** - Transport protocol that provides message segmentation and flow control, commonly used in automotive diagnostics
2. **SAE J1939** - Higher-level protocol used in commercial vehicles that provides advanced addressing and network management capabilities
3. **ISOBUS FS** - File server protocol based on J1939, used in agricultural and forestry equipment

Sources: [isotpsend.c:1-44](), [isotprecv.c:1-44](), [j1939cat.c:1-18](), [j1939acd.c:1-11]()

## Protocol Stack Architecture

```mermaid
flowchart TD
    subgraph "Protocol Stack"
        direction TB
        app["Application Layer"]
        netl["Network Layer"]
        dll["Data Link Layer"]
        phys["Physical Layer"]
    end

    subgraph "CAN Protocols"
        direction TB
        ip["IP (via isotptun)"]
        j1939["SAE J1939"]
        isobusfs["ISOBUS File Server"]
        isotp["ISO-TP (ISO 15765-2)"]
        canraw["CAN Raw/CAN FD"]
        canphy["CAN Physical Layer"]
    end

    subgraph "Utilities by Protocol"
        direction TB
        isotp_utils["ISO-TP Utilities
        - isotpsend
        - isotprecv 
        - isotptun
        - isotpsniffer
        - isotpdump"]
        
        j1939_utils["J1939 Utilities
        - j1939cat
        - j1939acd
        - j1939spy
        - j1939sr"]

        isobus_utils["ISOBUS Utilities
        - isobusfs-srv
        - isobusfs-cli"]
    end
    
    app --- ip
    app --- isobusfs
    app --- j1939
    
    netl --- isotp
    
    dll --- canraw
    phys --- canphy
    
    ip --- isotp
    isobusfs --- j1939
    j1939 --- canraw
    isotp --- canraw
    canraw --- canphy
    
    isotp -.-> isotp_utils
    j1939 -.-> j1939_utils
    isobusfs -.-> isobus_utils
```

Sources: [isotptun.c:1-49](), [j1939cat.c:1-18](), [j1939acd.c:1-11]()

## ISO-TP Protocol Utilities

ISO-TP (ISO 15765-2) is a transport protocol that sits on top of CAN, allowing the transmission of messages larger than 8 bytes by segmenting them into multiple CAN frames. It also provides flow control mechanisms to ensure reliable delivery.

### ISO-TP Utility Overview

| Utility | Purpose | Key Features |
|---------|---------|--------------|
| isotpsend | Send data using ISO-TP protocol | Supports extended addressing, padding, flow control options |
| isotprecv | Receive data using ISO-TP protocol | Configurable blocksize, flow control parameters |
| isotptun | IP-over-CAN tunneling using ISO-TP | Creates Linux network interface for IP traffic over CAN |
| isotpsniffer | Monitor ISO-TP traffic | Display ISO-TP messages in real-time |
| isotpdump | Capture and analyze ISO-TP traffic | Detailed packet analysis |
| isotpperf | Test ISO-TP performance | Benchmark throughput capabilities |

Sources: [isotpsend.c:1-44](), [isotprecv.c:1-44](), [isotptun.c:1-49]()

### ISO-TP Socket Communication

```mermaid
flowchart TD
    subgraph "ISO-TP Socket Abstraction"
        direction TB
        sock_create["socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP)"]
        sock_opts["setsockopt(SOL_CAN_ISOTP, CAN_ISOTP_OPTS)"]
        sock_bind["bind()"]
        sock_io["send()/recv()"]
    end

    subgraph "ISO-TP Addressing"
        direction TB
        addr["struct sockaddr_can {
            .can_family = AF_CAN,
            .can_addr.tp.tx_id = TX_CAN_ID,
            .can_addr.tp.rx_id = RX_CAN_ID
        }"]
    end

    subgraph "ISO-TP Options"
        direction TB
        opts["struct can_isotp_options {
            .flags
            .frame_txtime
            .ext_address
            .tx_padding
            .rx_padding
        }"]
        
        fc_opts["struct can_isotp_fc_options {
            .bs (blocksize)
            .stmin
            .wftmax
        }"]
    end
    
    sock_create --> sock_opts
    sock_opts --> sock_bind
    sock_bind --> sock_io
    
    addr --> sock_bind
    opts --> sock_opts
    fc_opts --> sock_opts
```

Sources: [isotpsend.c:222-274](), [isotprecv.c:222-251](), [isotptun.c:253-324]()

### isotpsend

The `isotpsend` utility sends data over the CAN bus using the ISO-TP protocol. It can read data from standard input or generate test patterns, and offers various configuration options.

```mermaid
flowchart LR
    subgraph "isotpsend Workflow"
        direction LR
        data["Input Data
        - STDIN
        - Fixed pattern"]
        
        socket["ISO-TP Socket
        Setup"]
        
        config["Configuration
        - CAN IDs
        - Ext. addressing
        - Padding
        - Flow control"]
        
        send["Send Data
        - Single or repeated
        - Optional wait time"]
    end
    
    data --> socket
    config --> socket
    socket --> send
```

Key features:
- Send data from standard input or generate test patterns
- Configure extended addressing, padding, and frame transmission timing
- Set CAN-FD parameters for higher throughput
- Support for broadcast mode (no flow control)
- Support for sending repeated messages with configurable delays

Sources: [isotpsend.c:87-323]()

### isotprecv

The `isotprecv` utility receives data over the CAN bus using the ISO-TP protocol and outputs it to standard output.

```mermaid
flowchart LR
    subgraph "isotprecv Workflow"
        direction LR
        socket["ISO-TP Socket
        Setup"]
        
        config["Configuration
        - CAN IDs
        - Ext. addressing
        - Flow control options
        - Blocksize/timing"]
        
        recv["Receive Data"]
        
        output["Output to
        STDOUT"]
    end
    
    config --> socket
    socket --> recv
    recv --> output
```

Key features:
- Configure flow control parameters (blocksize, minimum separation time)
- Support for extended addressing and padding verification
- Optional looping for continuous reception
- CAN-FD support for high-speed transfers

Sources: [isotprecv.c:83-264]()

### isotptun

The `isotptun` utility creates a virtual network interface (`ctunX`) that tunnels IP traffic over CAN using the ISO-TP protocol, enabling IP communication over a CAN bus.

```mermaid
flowchart TD
    subgraph "isotptun Architecture"
        direction TB
        
        tun["TUN Device
        (ctunX)"]
        
        isotp["ISO-TP Socket"]
        
        can["CAN Bus Interface"]
        
        app["IP Applications"]
    end
    
    app <--> tun
    tun <--> isotp
    isotp <--> can
    
    subgraph "Data Flow"
        direction LR
        eth_frames["Ethernet Frames"]
        isotp_pdus["ISO-TP PDUs"]
        can_frames["CAN Frames"]
    end
    
    eth_frames <--> isotp_pdus
    isotp_pdus <--> can_frames
```

Key features:
- Creates a virtual network interface for IP communication
- Supports point-to-point connections (e.g., `123.123.123.1` to `123.123.123.2`)
- Configurable protocol options (addressing, padding, timing)
- Can operate as a daemon in the background
- Supports CAN FD for higher throughput

Example usage:
```
isotptun -s 7E0 -d 7E8 vcan0
ifconfig ctun0 192.168.7.1 pointopoint 192.168.7.2 up
```

Sources: [isotptun.c:51-413]()

## J1939 Protocol Utilities

SAE J1939 is a higher-level protocol built on CAN that is widely used in commercial vehicles. It provides features like:
- 29-bit extended addressing
- Multi-packet messages
- Network management with address claiming
- Predefined parameter groups (PGNs)

### J1939 Utility Overview

| Utility | Purpose | Key Features |
|---------|---------|--------------|
| j1939cat | Netcat-like tool for J1939 data transfer | File transfer over J1939, with repeat and broadcast options |
| j1939acd | Address claim daemon | Manages the dynamic address assignment process |
| j1939spy | Protocol analyzer for J1939 | Monitors and displays J1939 traffic |
| j1939sr | Send/receive tool for J1939 | General-purpose data exchange over J1939 |

Sources: [j1939cat.c:19-78](), [j1939acd.c:12-32](), [j1939spy.c:12-32](), [j1939sr.c:12-32]()

### J1939 Addressing Model

```mermaid
flowchart TD
    subgraph "J1939 Addressing"
        direction TB
        
        name["NAME (64-bit)
        - Manufacturer Code
        - ECU Instance
        - Function Instance
        - Function
        - Vehicle System
        - Vehicle System Instance
        - Industry Group
        - Arbitrary Address Capable"]
        
        sa["Source Address (8-bit)
        - 0 to 253: Valid addresses
        - 254: Null address
        - 255: Broadcast"]
        
        pgn["Parameter Group Number
        - Reserved
        - Data Page
        - PDU Format
        - PDU Specific (Dest Addr or Group Extension)"]
        
        prio["Priority (3-bit)
        - 0: Highest
        - 7: Lowest"]
    end
    
    subgraph "J1939 Socket API"
        direction TB
        sock["socket(PF_CAN, SOCK_DGRAM, CAN_J1939)"]
        addr["struct sockaddr_can {
            .can_family = AF_CAN,
            .can_addr.j1939.name = NAME,
            .can_addr.j1939.addr = SA,
            .can_addr.j1939.pgn = PGN
        }"]
    end
    
    name --> addr
    sa --> addr
    pgn --> addr
    prio --> addr
    addr --> sock
```

Sources: [j1939acd.c:98-124](), [j1939spy.c:58-70](), [j1939cat.c:53-77]()

### j1939cat

The `j1939cat` utility is a netcat-like tool for transferring data over J1939 networks. It can send files or receive data, with various configuration options.

```mermaid
flowchart TD
    subgraph "j1939cat Components"
        direction TB
        
        priv["struct j1939cat_priv
        - Socket configuration
        - I/O files
        - Addressing
        - Flow control parameters
        - Statistics"]
        
        stats["struct j1939cat_stats
        - Error tracking
        - Packet counters
        - Address information"]
        
        sock["J1939 Socket 
        Setup & Options"]
        
        send["Send Functions
        - File transfer
        - Packet transmission"]
        
        recv["Receive Functions
        - Data collection
        - Error handling"]
    end
    
    priv --> stats
    priv --> sock
    sock --> send
    sock --> recv
```

Key features:
- Send files over J1939 networks
- Receive data from J1939 networks
- Configure priority, source/destination addresses, and names
- Support for broadcast packets
- Configurable transmission parameters
- Error reporting and statistics

Sources: [j1939cat.c:78-781]()

### j1939acd

The `j1939acd` utility is an address claiming daemon for J1939 networks, managing the dynamic address assignment process.

```mermaid
flowchart TD
    subgraph "j1939acd State Machine"
        direction TB
        
        initial["STATE_INITIAL
        Send request for 
        address claims"]
        
        req_sent["STATE_REQ_SENT
        Request sent"]
        
        req_pending["STATE_REQ_PENDING
        Wait 1250ms for
        existing claims"]
        
        operational["STATE_OPERATIONAL
        Address claimed and
        operational"]
    end
    
    initial --> req_sent
    req_sent --> req_pending
    req_pending --> operational
    
    subgraph "Address Selection"
        direction TB
        
        ranges["Address Ranges
        Configure permitted
        address ranges"]
        
        cache["Address Cache
        Remember previously
        used addresses"]
        
        choose["Address Selection Logic
        Find available address
        or contest occupied one"]
    end
    
    ranges --> choose
    cache --> choose
    choose --> req_pending
```

Key features:
- Implements the J1939 address claim procedure
- Configurable address ranges
- Address persistence with cache files
- Name and address conflict resolution
- Dynamic response to network events

Sources: [j1939acd.c:98-642]()

### j1939spy

The `j1939spy` utility is a monitoring tool for J1939 networks, displaying traffic in a human-readable format.

```mermaid
flowchart LR
    subgraph "j1939spy Architecture"
        direction TB
        
        sock["J1939 Socket with
        Optional Filters"]
        
        recv["Message Reception
        with Control Messages"]
        
        parse["Parse Messages and
        Control Data"]
        
        display["Format and Display
        - Timestamps
        - Addresses
        - Priority
        - Data content"]
    end
    
    sock --> recv
    recv --> parse
    parse --> display
```

Key features:
- Filter messages by source address, name, or PGN
- Promiscuous mode for receiving all traffic
- Configurable timestamp formats
- Display source and destination addresses and names
- Show message priorities and data content

Sources: [j1939spy.c:92-295]()

### j1939sr

The `j1939sr` utility is a general-purpose send/receive tool for J1939 communication.

```mermaid
flowchart LR
    subgraph "j1939sr Workflow"
        direction TB
        
        config["Configuration
        - Source/Destination
        - Priority
        - Packet size"]
        
        sock["J1939 Socket Setup"]
        
        poll["Poll for I/O Events"]
        
        stdin["Read from STDIN"]
        
        send["Send to J1939 Network"]
        
        recv["Receive from J1939 Network"]
        
        stdout["Write to STDOUT"]
    end
    
    config --> sock
    sock --> poll
    poll --> stdin
    poll --> recv
    stdin --> send
    recv --> stdout
```

Key features:
- Simple bidirectional data transfer
- Configurable priority
- Support for strict serialization of packets
- Auto-detection of packet size
- Pipe-friendly I/O with standard streams

Sources: [j1939sr.c:89-218]()

## Socket Programming Interface

The protocol-specific utilities share a common socket programming interface provided by the Linux kernel's SocketCAN subsystem. Understanding this interface is key to working with these utilities or developing custom applications.

### ISO-TP Socket Interface

```
// Create an ISO-TP socket
int s = socket(PF_CAN, SOCK_DGRAM, CAN_ISOTP);

// Configure ISO-TP options
struct can_isotp_options opts;
// Set options...
setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_OPTS, &opts, sizeof(opts));

// Configure flow control options
struct can_isotp_fc_options fcopts;
// Set flow control options...
setsockopt(s, SOL_CAN_ISOTP, CAN_ISOTP_RECV_FC, &fcopts, sizeof(fcopts));

// Set up addressing
struct sockaddr_can addr = {
    .can_family = AF_CAN,
    .can_ifindex = if_nametoindex("can0"),
    .can_addr.tp.tx_id = 0x7E0,  // Transmit CAN ID
    .can_addr.tp.rx_id = 0x7E8   // Receive CAN ID
};

// Bind socket to address
bind(s, (struct sockaddr *)&addr, sizeof(addr));

// Send/receive data using standard I/O functions
write(s, data, data_size);
read(s, buf, buf_size);
```

Sources: [isotpsend.c:254-287](), [isotprecv.c:222-251]()

### J1939 Socket Interface

```
// Create a J1939 socket
int s = socket(PF_CAN, SOCK_DGRAM, CAN_J1939);

// Configure J1939 filters (optional)
struct j1939_filter filt = {
    .name = NAME,
    .name_mask = NAME_MASK,
    .pgn = PGN,
    .pgn_mask = PGN_MASK,
    .addr = SA,
    .addr_mask = SA_MASK
};
setsockopt(s, SOL_CAN_J1939, SO_J1939_FILTER, &filt, sizeof(filt));

// Set priority (optional)
int priority = 6;
setsockopt(s, SOL_CAN_J1939, SO_J1939_SEND_PRIO, &priority, sizeof(priority));

// Set up addressing
struct sockaddr_can addr = {
    .can_family = AF_CAN,
    .can_ifindex = if_nametoindex("can0"),
    .can_addr.j1939.name = NAME,
    .can_addr.j1939.addr = SA,
    .can_addr.j1939.pgn = PGN
};

// Bind socket to address
bind(s, (struct sockaddr *)&addr, sizeof(addr));

// For destination-specific communication
struct sockaddr_can dest = {
    .can_family = AF_CAN,
    .can_addr.j1939.name = DEST_NAME,
    .can_addr.j1939.addr = DEST_SA,
    .can_addr.j1939.pgn = DEST_PGN
};
connect(s, (struct sockaddr *)&dest, sizeof(dest));

// Send/receive data
send(s, data, data_size, 0);
recv(s, buf, buf_size, 0);
```

Sources: [j1939cat.c:605-677](), [j1939spy.c:142-192](), [j1939acd.c:189-230]()

## Summary

The protocol-specific utilities in the SocketCAN toolset provide a comprehensive set of tools for working with higher-level CAN protocols:

1. **ISO-TP Utilities** - Enable working with the ISO 15765-2 transport protocol, providing message segmentation and flow control for larger data transfers over CAN.

2. **J1939 Utilities** - Support the SAE J1939 protocol used in commercial vehicles, with tools for address management, data transfer, and network monitoring.

These utilities leverage the Linux SocketCAN subsystem's protocol-specific socket interfaces, making it possible to work with these higher-level protocols using familiar socket programming paradigms. The utilities can be used for diagnostics, development, testing, and production environments where CAN-based protocols are employed.

For information about the core CAN utilities that work with raw CAN frames, see the [Core CAN Utilities](#2) page.

---

