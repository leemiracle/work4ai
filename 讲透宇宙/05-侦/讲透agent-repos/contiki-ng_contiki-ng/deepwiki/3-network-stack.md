<!-- source: DeepWiki mcp.deepwiki.com · repo contiki-ng/contiki-ng · page 3 Network Stack · fetched 2026-11-19 -->

# Network Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/cpu/gecko/dev/efr32-radio.c](arch/cpu/gecko/dev/efr32-radio.c)
- [arch/dev/radio/cc1200/cc1200.c](arch/dev/radio/cc1200/cc1200.c)
- [examples/slip-radio/slip-radio.c](examples/slip-radio/slip-radio.c)
- [os/contiki-main.c](os/contiki-main.c)
- [os/net/ipv6/multicast/esmrf.c](os/net/ipv6/multicast/esmrf.c)
- [os/net/ipv6/multicast/roll-tm.c](os/net/ipv6/multicast/roll-tm.c)
- [os/net/ipv6/multicast/smrf.c](os/net/ipv6/multicast/smrf.c)
- [os/net/ipv6/sicslowpan.c](os/net/ipv6/sicslowpan.c)
- [os/net/ipv6/tcpip.c](os/net/ipv6/tcpip.c)
- [os/net/ipv6/uip-ds6-route.c](os/net/ipv6/uip-ds6-route.c)
- [os/net/ipv6/uip-ds6-route.h](os/net/ipv6/uip-ds6-route.h)
- [os/net/ipv6/uip-icmp6.c](os/net/ipv6/uip-icmp6.c)
- [os/net/ipv6/uip-nd6.c](os/net/ipv6/uip-nd6.c)
- [os/net/ipv6/uip.h](os/net/ipv6/uip.h)
- [os/net/ipv6/uip6.c](os/net/ipv6/uip6.c)
- [os/net/ipv6/uipbuf.c](os/net/ipv6/uipbuf.c)
- [os/net/ipv6/uipbuf.h](os/net/ipv6/uipbuf.h)
- [os/net/ipv6/uipopt.h](os/net/ipv6/uipopt.h)
- [os/net/mac/anti-replay.c](os/net/mac/anti-replay.c)
- [os/net/mac/anti-replay.h](os/net/mac/anti-replay.h)
- [os/net/mac/csma/csma-output.c](os/net/mac/csma/csma-output.c)
- [os/net/mac/csma/csma-security.c](os/net/mac/csma/csma-security.c)
- [os/net/mac/csma/csma-security.h](os/net/mac/csma/csma-security.h)
- [os/net/mac/csma/csma.c](os/net/mac/csma/csma.c)
- [os/net/mac/csma/csma.h](os/net/mac/csma/csma.h)
- [os/net/mac/framer/framer-802154.h](os/net/mac/framer/framer-802154.h)
- [os/net/mac/framer/nullframer.c](os/net/mac/framer/nullframer.c)
- [os/net/mac/llsec802154.h](os/net/mac/llsec802154.h)
- [os/net/mac/tsch/tsch-adaptive-timesync.h](os/net/mac/tsch/tsch-adaptive-timesync.h)
- [os/net/mac/tsch/tsch-conf.h](os/net/mac/tsch/tsch-conf.h)
- [os/net/mac/tsch/tsch-const.h](os/net/mac/tsch/tsch-const.h)
- [os/net/mac/tsch/tsch-log.c](os/net/mac/tsch/tsch-log.c)
- [os/net/mac/tsch/tsch-log.h](os/net/mac/tsch/tsch-log.h)
- [os/net/mac/tsch/tsch-packet.c](os/net/mac/tsch/tsch-packet.c)
- [os/net/mac/tsch/tsch-packet.h](os/net/mac/tsch/tsch-packet.h)
- [os/net/mac/tsch/tsch-queue.c](os/net/mac/tsch/tsch-queue.c)
- [os/net/mac/tsch/tsch-queue.h](os/net/mac/tsch/tsch-queue.h)
- [os/net/mac/tsch/tsch-rpl.c](os/net/mac/tsch/tsch-rpl.c)
- [os/net/mac/tsch/tsch-rpl.h](os/net/mac/tsch/tsch-rpl.h)
- [os/net/mac/tsch/tsch-schedule.c](os/net/mac/tsch/tsch-schedule.c)
- [os/net/mac/tsch/tsch-schedule.h](os/net/mac/tsch/tsch-schedule.h)
- [os/net/mac/tsch/tsch-security.c](os/net/mac/tsch/tsch-security.c)
- [os/net/mac/tsch/tsch-security.h](os/net/mac/tsch/tsch-security.h)
- [os/net/mac/tsch/tsch-slot-operation.c](os/net/mac/tsch/tsch-slot-operation.c)
- [os/net/mac/tsch/tsch-slot-operation.h](os/net/mac/tsch/tsch-slot-operation.h)
- [os/net/mac/tsch/tsch-types.h](os/net/mac/tsch/tsch-types.h)
- [os/net/mac/tsch/tsch.c](os/net/mac/tsch/tsch.c)
- [os/net/mac/tsch/tsch.h](os/net/mac/tsch/tsch.h)
- [os/net/netstack.h](os/net/netstack.h)
- [os/net/routing/nullrouting/nullrouting.c](os/net/routing/nullrouting/nullrouting.c)
- [os/net/routing/routing.h](os/net/routing/routing.h)
- [os/net/routing/rpl-classic/rpl-dag-root.c](os/net/routing/rpl-classic/rpl-dag-root.c)
- [os/net/routing/rpl-classic/rpl-dag-root.h](os/net/routing/rpl-classic/rpl-dag-root.h)
- [os/net/routing/rpl-classic/rpl-dag.c](os/net/routing/rpl-classic/rpl-dag.c)
- [os/net/routing/rpl-classic/rpl-ext-header.c](os/net/routing/rpl-classic/rpl-ext-header.c)
- [os/net/routing/rpl-classic/rpl-icmp6.c](os/net/routing/rpl-classic/rpl-icmp6.c)
- [os/net/routing/rpl-classic/rpl-mrhof.c](os/net/routing/rpl-classic/rpl-mrhof.c)
- [os/net/routing/rpl-classic/rpl-nbr-policy.c](os/net/routing/rpl-classic/rpl-nbr-policy.c)
- [os/net/routing/rpl-classic/rpl-of0.c](os/net/routing/rpl-classic/rpl-of0.c)
- [os/net/routing/rpl-classic/rpl-private.h](os/net/routing/rpl-classic/rpl-private.h)
- [os/net/routing/rpl-classic/rpl-timers.c](os/net/routing/rpl-classic/rpl-timers.c)
- [os/net/routing/rpl-classic/rpl.c](os/net/routing/rpl-classic/rpl.c)
- [os/net/routing/rpl-classic/rpl.h](os/net/routing/rpl-classic/rpl.h)
- [os/net/routing/rpl-lite/rpl-ext-header.c](os/net/routing/rpl-lite/rpl-ext-header.c)
- [os/net/routing/rpl-lite/rpl-ext-header.h](os/net/routing/rpl-lite/rpl-ext-header.h)
- [os/net/routing/rpl-lite/rpl-icmp6.c](os/net/routing/rpl-lite/rpl-icmp6.c)
- [os/net/routing/rpl-lite/rpl-mrhof.c](os/net/routing/rpl-lite/rpl-mrhof.c)
- [os/net/routing/rpl-lite/rpl.c](os/net/routing/rpl-lite/rpl.c)
- [os/services/ip64/ip64-slip-interface.c](os/services/ip64/ip64-slip-interface.c)
- [os/services/orchestra/orchestra-conf.h](os/services/orchestra/orchestra-conf.h)
- [os/services/orchestra/orchestra-rule-default-common.c](os/services/orchestra/orchestra-rule-default-common.c)
- [os/services/orchestra/orchestra-rule-eb-per-time-source.c](os/services/orchestra/orchestra-rule-eb-per-time-source.c)
- [os/services/orchestra/orchestra-rule-special-for-root.c](os/services/orchestra/orchestra-rule-special-for-root.c)
- [os/services/orchestra/orchestra-rule-unicast-link-based.c](os/services/orchestra/orchestra-rule-unicast-link-based.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c)
- [os/services/orchestra/orchestra.c](os/services/orchestra/orchestra.c)
- [os/services/orchestra/orchestra.h](os/services/orchestra/orchestra.h)
- [os/services/rpl-border-router/embedded/slip-bridge.c](os/services/rpl-border-router/embedded/slip-bridge.c)
- [os/services/rpl-border-router/native/border-router-mac.c](os/services/rpl-border-router/native/border-router-mac.c)
- [os/sys/platform.h](os/sys/platform.h)
- [tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js](tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js)
- [tools/viewconf/viewconf.c](tools/viewconf/viewconf.c)

</details>



The Contiki-NG network stack is a modular, configurable IPv6 protocol stack designed for resource-constrained IoT devices. It uses a plugin-based architecture where each layer can be swapped at compile time through the NETSTACK abstraction. This page explains the overall architecture, layer interactions, and configuration mechanisms.

For detailed information on specific layers, see:
- [IPv6 and 6LoWPAN (page 3.1)](#3.1) - uIP implementation and header compression
- [MAC Layer Protocols (page 3.2)](#3.2) - TSCH and CSMA implementations
- [Routing Protocols (page 3.3)](#3.3) - RPL-Classic, RPL-Lite, and Orchestra
- [Border Router (page 3.4)](#3.4) - Native border router implementation

## NETSTACK Abstraction

The NETSTACK abstraction defines a set of interfaces and macros that allow different protocol implementations to be selected at compile time. Each layer exposes a driver structure with standardized function pointers.

### NETSTACK Layer Definitions

The core NETSTACK components are defined as global driver structures:

| Layer | Macro | Driver Structure Type | Selection Variable |
|-------|-------|-----------------------|-------------------|
| Routing | `NETSTACK_ROUTING` | `struct routing_driver` | `MAKE_ROUTING` |
| Network | `NETSTACK_NETWORK` | `struct network_driver` | `MAKE_NET` |
| MAC | `NETSTACK_MAC` | `struct mac_driver` | `MAKE_MAC` |
| Framer | `NETSTACK_FRAMER` | `struct framer` | `NETSTACK_CONF_FRAMER` |
| Radio | `NETSTACK_RADIO` | `struct radio_driver` | `NETSTACK_CONF_RADIO` |

**NETSTACK Layer Selection Diagram**

```mermaid
graph TD
    MakefileVars["Makefile Variables:<br/>MAKE_ROUTING<br/>MAKE_NET<br/>MAKE_MAC"]
    
    NetstackH["os/net/netstack.h"]
    
    MakefileVars -->|"Configure"| NetstackH
    
    NetstackH --> RoutingDef["NETSTACK_ROUTING =<br/>rpl_lite_driver or<br/>rpl_classic_driver or<br/>nullrouting_driver"]
    
    NetstackH --> NetworkDef["NETSTACK_NETWORK =<br/>sicslowpan_driver or<br/>nullnet_driver"]
    
    NetstackH --> MacDef["NETSTACK_MAC =<br/>tschmac_driver or<br/>csma_driver or<br/>nullmac_driver"]
    
    NetstackH --> FramerDef["NETSTACK_FRAMER =<br/>framer_802154"]
    
    NetstackH --> RadioDef["NETSTACK_RADIO =<br/>platform_specific_driver"]
```

Sources: [os/net/netstack.h:44-97]()

### Driver Structure Interfaces

Each NETSTACK layer implements a standard driver interface:

**Network Driver Interface**
```c
struct network_driver {
  char *name;
  void (*init)(void);           /* Initialize network driver */
  void (*input)(void);          /* Callback for incoming packet in packetbuf */
  uint8_t (*output)(const linkaddr_t *localdest); /* Output from uipbuf */
};
```

**MAC Driver Interface**
```c
struct mac_driver {
  char *name;
  void (*init)(void);
  void (*send)(mac_callback_t sent_callback, void *ptr);
  void (*input)(void);
  int (*on)(void);
  int (*off)(void);
  int (*max_payload)(void);
};
```

Sources: [os/net/netstack.h:112-126](), [os/net/mac/mac.h:60-78]()

## Modular Stack Architecture

The network stack layers interact through well-defined interfaces, allowing different implementations to be mixed and matched.

**Stack Component Interactions**

```mermaid
graph TB
    subgraph "Application Process"
        AppProc["application_process"]
    end
    
    subgraph "Network Process"
        TcpipProc["tcpip_process"]
    end
    
    subgraph "NETSTACK Layers"
        Routing["NETSTACK_ROUTING<br/>{.init, .root_start,<br/>.ext_header_update}"]
        Network["NETSTACK_NETWORK<br/>(sicslowpan_driver)<br/>{.init, .input, .output}"]
        Mac["NETSTACK_MAC<br/>(tschmac_driver or csma_driver)<br/>{.init, .send, .input}"]
        Framer["NETSTACK_FRAMER<br/>(framer_802154)<br/>{.create, .parse}"]
        Radio["NETSTACK_RADIO<br/>{.init, .transmit, .read}"]
    end
    
    AppProc -->|"process_post"| TcpipProc
    TcpipProc -->|"calls .output"| Routing
    Routing -->|"calls .output"| Network
    Network -->|"calls .send"| Mac
    Mac -->|"calls .create"| Framer
    Framer --> Radio
    
    Radio -->|"interrupt"| Mac
    Mac -->|"calls .input"| Network
    Network -->|"process_post"| TcpipProc
    TcpipProc -->|"process_post"| AppProc
```

Sources: [os/net/netstack.h:128-132](), [os/net/ipv6/tcpip.c:135-192]()

## Stack Initialization Sequence

The network stack is initialized during system startup in `contiki-main.c`. The initialization follows a specific order to ensure dependencies are satisfied.

**Initialization Sequence in main()**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Platform as "platform_init_stage_two()"
    participant Radio as "NETSTACK_RADIO.init()"
    participant MAC as "NETSTACK_MAC.init()"
    participant Network as "NETSTACK_NETWORK.init()"
    participant Tcpip as "tcpip_process"
    participant Routing as "NETSTACK_ROUTING.init()"
    
    Main->>Platform: platform_init_stage_two()
    Platform-->>Main: return
    
    Main->>Radio: NETSTACK_RADIO.init()
    Note over Radio: Initialize radio hardware
    Radio-->>Main: return
    
    Main->>MAC: NETSTACK_MAC.init()
    Note over MAC: Initialize MAC protocol<br/>(TSCH or CSMA)
    MAC-->>Main: return
    
    Main->>Network: NETSTACK_NETWORK.init()
    Note over Network: Initialize sicslowpan<br/>or nullnet
    Network-->>Main: return
    
    Main->>Tcpip: process_start(&tcpip_process, NULL)
    Note over Tcpip: Start TCP/IP process<br/>Initialize uIP
    
    Tcpip->>Routing: NETSTACK_ROUTING.init()
    Note over Routing: Initialize RPL-Lite/Classic<br/>or nullrouting
```

Sources: [os/contiki-main.c:198-227](), [os/net/ipv6/tcpip.c:432-460]()

### Layer Initialization Details

Each layer performs specific initialization tasks:

**Radio Layer** (`NETSTACK_RADIO.init()`)
- Configure radio hardware
- Set default channel and PAN ID
- Initialize packet buffers

**MAC Layer** (`NETSTACK_MAC.init()`)
- TSCH: Initialize schedule, queues, and timeslot timing
- CSMA: Initialize neighbor queues and backoff parameters
- Register framer functions

**Network Layer** (`NETSTACK_NETWORK.init()`)
- sicslowpan: Initialize fragmentation buffers and compression contexts
- Register input callback from MAC layer

**TCP/IP Process** (`tcpip_process`)
- Call `uip_init()` to initialize IPv6 stack
- Initialize ICMPv6, UDP, TCP structures
- Start periodic timer for connection maintenance

Sources: [os/net/ipv6/uip6.c:387-416](), [os/net/mac/tsch/tsch.c:1044-1134](), [os/net/ipv6/sicslowpan.c:1713-1745]()

## Packet Flow Through Stack

Understanding how packets traverse the network stack is essential for debugging and optimization. The flow differs for input (receive) and output (transmit) paths.

### Input Path (Packet Reception)

**Packet Input Flow from Radio to Application**

```mermaid
flowchart TD
    RadioInt["Radio Interrupt:<br/>NETSTACK_RADIO.pending_packet()"]
    
    RadioInt --> TschSlot["tsch_rx_slot() or<br/>csma_driver.input()"]
    
    TschSlot --> FrameParse["framer_802154.parse()<br/>Parse 802.15.4 header"]
    
    FrameParse --> MacInput["NETSTACK_MAC.input()<br/>Copy to packetbuf"]
    
    MacInput --> NetInput["NETSTACK_NETWORK.input()<br/>sicslowpan_input()"]
    
    NetInput --> Reassemble{"Fragmented?"}
    
    Reassemble -->|"Yes"| ReassembleFrag["Reassemble fragments<br/>copy_frags2uip()"]
    Reassemble -->|"No"| Decompress
    
    ReassembleFrag --> Decompress["Decompress headers<br/>uncompress_hdr_iphc()"]
    
    Decompress --> PostTcpip["process_post(&tcpip_process,<br/>PACKET_INPUT, NULL)"]
    
    PostTcpip --> TcpipProc["tcpip_process:<br/>packet_input()"]
    
    TcpipProc --> UipInput["uip_input()<br/>Process IPv6 packet"]
    
    UipInput --> ProtoCheck{"Protocol?"}
    
    ProtoCheck -->|"UDP"| UdpDeliver["Deliver to UDP app<br/>tcpip_event"]
    ProtoCheck -->|"TCP"| TcpDeliver["Deliver to TCP app<br/>tcpip_event"]
    ProtoCheck -->|"ICMPv6"| IcmpHandle["Handle ICMPv6<br/>(ND6, RPL, etc)"]
```

Sources: [os/net/mac/tsch/tsch-slot-operation.c:493-530](), [os/net/ipv6/sicslowpan.c:1536-1621](), [os/net/ipv6/tcpip.c:166-191]()

### Output Path (Packet Transmission)

**Packet Output Flow from Application to Radio**

```mermaid
flowchart TD
    AppSend["Application:<br/>udp_send() or tcp_send()"]
    
    AppSend --> UipOutput["uip_process(UIP_UDP_SEND)<br/>Build IPv6 packet in uip_buf"]
    
    UipOutput --> TcpipOutput["tcpip_ipv6_output()"]
    
    TcpipOutput --> RoutingOutput["NETSTACK_ROUTING.ext_header_update()<br/>Add RPL hop-by-hop header"]
    
    RoutingOutput --> NetworkOutput["NETSTACK_NETWORK.output()<br/>sicslowpan_output()"]
    
    NetworkOutput --> Compress["compress_hdr_iphc()<br/>Compress IPv6 header"]
    
    Compress --> Fragment{"Packet > MAC MTU?"}
    
    Fragment -->|"Yes"| FragmentPkt["Fragment into<br/>multiple frames"]
    Fragment -->|"No"| SingleFrame["Single frame"]
    
    FragmentPkt --> MacSend
    SingleFrame --> MacSend["NETSTACK_MAC.send()<br/>Copy to packetbuf"]
    
    MacSend --> FrameCreate["framer_802154.create()<br/>Add 802.15.4 header"]
    
    FrameCreate --> MacTx{"MAC protocol?"}
    
    MacTx -->|"TSCH"| TschQueue["tsch_queue_add_packet()<br/>Queue for timeslot"]
    MacTx -->|"CSMA"| CsmaQueue["csma_output_packet()<br/>Queue for neighbor"]
    
    TschQueue --> RadioTx["NETSTACK_RADIO.transmit()<br/>Transmit over radio"]
    CsmaQueue --> RadioTx
```

Sources: [os/net/ipv6/tcpip.c:107-133](), [os/net/ipv6/sicslowpan.c:1310-1428](), [os/net/mac/tsch/tsch.c:978-1022]()

## Buffer Management

The network stack uses different buffers at different layers to minimize memory usage while supporting packet processing.

### Key Buffers in the Stack

**Buffer Usage Across Layers**

```mermaid
graph TB
    subgraph "Application Layer"
        AppBuf["Application buffer<br/>(user-defined)"]
    end
    
    subgraph "IPv6 Layer"
        UipBuf["uip_buf[UIP_BUFSIZE]<br/>Global IPv6 buffer<br/>Default: 1280 bytes"]
    end
    
    subgraph "6LoWPAN Layer"
        FragInfo["frag_info[]<br/>Reassembly contexts"]
        FragBuf["frag_buf[]<br/>Fragment storage"]
    end
    
    subgraph "MAC Layer"
        Packetbuf["packetbuf<br/>Single packet buffer<br/>~127 bytes"]
        Queuebuf["queuebuf[]<br/>Queued packet storage"]
    end
    
    AppBuf -->|"Copy"| UipBuf
    UipBuf -->|"Process"| FragInfo
    FragInfo --> FragBuf
    UipBuf -->|"Compress/Fragment"| Packetbuf
    Packetbuf -->|"Queue"| Queuebuf
```

Sources: [os/net/ipv6/uip.h:142-159](), [os/net/ipv6/sicslowpan.c:243-275](), [os/net/packetbuf.h:1-40]()

### Buffer Flow in Transmission

| Layer | Buffer | Operations | Size |
|-------|--------|------------|------|
| Application | User buffer | Application data | Variable |
| uIP | `uip_buf` | IPv6 packet construction | 1280 bytes |
| sicslowpan | `uip_buf` | Header compression, fragmentation | 1280 bytes |
| MAC | `packetbuf` | Single frame with headers | ~127 bytes |
| MAC Queue | `queuebuf` | Buffered packets awaiting transmission | 8 slots default |

Sources: [os/net/ipv6/uipbuf.c:1-100](), [os/net/queuebuf.c:1-80]()

## Layer Interaction Patterns

The network stack layers interact through specific patterns that enable modularity while maintaining efficiency.

### Callback Registration Pattern

Layers register callbacks with lower layers to receive notifications:

**MAC to Network Layer Callback**

```mermaid
sequenceDiagram
    participant Net as "sicslowpan_driver"
    participant Mac as "tschmac_driver"
    participant Radio as "NETSTACK_RADIO"
    
    Note over Net: Initialization phase
    Net->>Mac: Register sicslowpan_driver.input
    Mac->>Radio: Register interrupt handler
    
    Note over Radio: Packet arrives
    Radio->>Radio: Interrupt triggered
    Radio->>Mac: MAC interrupt handler
    Mac->>Mac: Process in tsch_rx_slot()
    Mac->>Net: Call sicslowpan_driver.input()
    Net->>Net: Process packet in sicslowpan_input()
```

Sources: [os/net/ipv6/sicslowpan.c:1713-1745](), [os/net/mac/tsch/tsch.c:1044-1134]()

### Process Communication Pattern

Upper layers use Contiki processes and events for asynchronous communication:

**tcpip_process Event Handling**

```mermaid
flowchart TD
    LowerLayer["Lower Layer<br/>(MAC, Network)"]
    
    LowerLayer -->|"process_post"| TcpipProc["tcpip_process"]
    
    TcpipProc --> EventHandler["PROCESS_THREAD:<br/>eventhandler()"]
    
    EventHandler --> EventType{"Event Type?"}
    
    EventType -->|"PACKET_INPUT"| PacketIn["packet_input():<br/>Call uip_input()"]
    
    EventType -->|"UDP_POLL"| UdpPoll["UDP periodic<br/>processing"]
    
    EventType -->|"TCP_POLL"| TcpPoll["TCP periodic<br/>processing"]
    
    PacketIn --> AppNotify["process_post to<br/>application"]
    UdpPoll --> AppNotify
    TcpPoll --> AppNotify
```

Sources: [os/net/ipv6/tcpip.c:316-432]()

## Configuration and Customization

The network stack's modularity allows extensive customization through compile-time configuration.

### Common Configuration Options

**Network Stack Configuration**

| Parameter | Default | Description | Location |
|-----------|---------|-------------|----------|
| `MAKE_NET` | `MAKE_NET_IPV6` | Network layer selection | Makefile |
| `MAKE_MAC` | `MAKE_MAC_TSCH` | MAC layer selection | Makefile |
| `MAKE_ROUTING` | `MAKE_ROUTING_RPL_LITE` | Routing protocol selection | Makefile |
| `UIP_CONF_BUFFER_SIZE` | 1280 | Size of uip_buf in bytes | contiki-conf.h |
| `QUEUEBUF_CONF_NUM` | 8 | Number of queue buffers | contiki-conf.h |
| `NBR_TABLE_CONF_MAX_NEIGHBORS` | 16 | Maximum neighbor table size | contiki-conf.h |
| `SICSLOWPAN_CONF_FRAG` | 1 | Enable 6LoWPAN fragmentation | contiki-conf.h |

Sources: [os/contiki-default-conf.h:38-120]()

### Makefile Configuration Example

To configure the network stack for a specific deployment:

```
# IPv6 with RPL-Lite routing and TSCH MAC
MAKE_NET = MAKE_NET_IPV6
MAKE_ROUTING = MAKE_ROUTING_RPL_LITE
MAKE_MAC = MAKE_MAC_TSCH

# Alternative: Minimal NullNet configuration
MAKE_NET = MAKE_NET_NULLNET
MAKE_ROUTING = MAKE_ROUTING_NULLROUTING
MAKE_MAC = MAKE_MAC_CSMA
```

The build system resolves these variables in [os/net/netstack.h:44-97]() to select the appropriate driver implementations.

## Network Stack Packet Flow

The following diagram illustrates the full path of a packet through the network stack, from application to radio (for outgoing) and vice versa:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant uIP as "uIP (IPv6)"
    participant SICSLOWPAN as "6LoWPAN"
    participant MAC as "MAC Layer (CSMA/TSCH)"
    participant FRAME as "802.15.4 Framer"
    participant RADIO as "Radio Driver"
    
    Note over App,RADIO: Outgoing Packet
    
    App->>uIP: Send data
    uIP->>uIP: Create IPv6 packet
    uIP->>SICSLOWPAN: Pass to 6LoWPAN
    SICSLOWPAN->>SICSLOWPAN: Compress headers
    SICSLOWPAN->>SICSLOWPAN: Fragment if needed
    SICSLOWPAN->>MAC: Pass to MAC layer
    MAC->>MAC: CSMA/TSCH processing
    MAC->>FRAME: Create 802.15.4 frame
    FRAME->>RADIO: Transmit packet
    
    Note over App,RADIO: Incoming Packet
    
    RADIO->>FRAME: Receive packet
    FRAME->>FRAME: Parse 802.15.4 frame
    FRAME->>MAC: Pass to MAC layer
    MAC->>MAC: Process & validate
    MAC->>SICSLOWPAN: Pass to 6LoWPAN
    SICSLOWPAN->>SICSLOWPAN: Reassemble if fragmented
    SICSLOWPAN->>SICSLOWPAN: Decompress headers
    SICSLOWPAN->>uIP: Pass to IPv6 layer
    uIP->>uIP: Process IPv6 packet
    uIP->>App: Deliver to application
```

Sources: [os/net/ipv6/tcpip.c:132-142](), [os/net/ipv6/tcpip.c:432-440](), [os/net/ipv6/sicslowpan.c:493-530]()

## Configuration Options

The Contiki-NG network stack is highly configurable through a set of compile-time options:

| Configuration | Default | Description |
|---------------|---------|-------------|
| `UIP_CONF_BUFFER_SIZE` | 1280 | Size of uIP buffer (bytes) |
| `SICSLOWPAN_CONF_FRAG` | 1 | Enable/disable 6LoWPAN fragmentation |
| `SICSLOWPAN_CONF_COMPRESSION` | SICSLOWPAN_COMPRESSION_IPHC | Compression method |
| `IEEE802154_CONF_PANID` | 0xabcd | Default PAN ID for 802.15.4 |
| `IEEE802154_CONF_DEFAULT_CHANNEL` | 26 | Default channel for 802.15.4 |
| `CSMA_CONF_MAX_FRAME_RETRIES` | 7 | Maximum frame retries for CSMA |
| `RPL_CONF_MOP` | RPL_MOP_DEFAULT | RPL Mode of Operation |
| `NETSTACK_MAX_ROUTE_ENTRIES` | 128 | Maximum route table entries |
| `NBR_TABLE_CONF_MAX_NEIGHBORS` | 16 | Maximum number of neighbors |
| `QUEUEBUF_CONF_NUM` | 8 | Number of queue buffers |

Sources: [os/contiki-default-conf.h:38-62](), [os/contiki-default-conf.h:69-111]()

## Advanced Features

### Link Layer Security

Contiki-NG supports IEEE 802.15.4 link-layer security with AES-CCM* encryption and authentication. Security mechanisms include:

- Per-frame security level configuration
- Key management
- Frame counters for replay protection

Sources: [os/net/mac/csma/csma-security.c:1-30]()

### IPv6 Extension Headers

The stack supports standard IPv6 extension headers:

- Hop-by-Hop Options
- Routing
- Fragment
- Destination Options

RPL also defines its own extension headers for network maintenance and routing.

Sources: [os/net/routing/rpl-classic/rpl-ext-header.c:32-43](), [os/net/ipv6/uip6.c:490-516]()

### Multicast Support

IPv6 multicast is supported via:

- Link-local multicast groups
- Extended multicast routing protocols (ESMRF)
- RPL-aware multicast forwarding

Sources: [os/net/ipv6/multicast/esmrf.c:1-15]()

## Conclusion

The Contiki-NG network stack provides a complete IPv6 solution for constrained IoT devices. Its layered architecture enables efficient communication over low-power wireless networks while adhering to standard Internet protocols. The stack's modularity and configurability allow it to be adapted to various hardware platforms and application requirements.

When developing applications with Contiki-NG, understanding the network stack's architecture and components is essential for efficient implementation and debugging.

---

