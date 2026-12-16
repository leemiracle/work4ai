<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 4 Network Stack · fetched 2026-11-19 -->

# Network Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.dep](Makefile.dep)
- [drivers/Kconfig](drivers/Kconfig)
- [drivers/Makefile.dep](drivers/Makefile.dep)
- [drivers/saul/init_devs/auto_init_saul_adc.c](drivers/saul/init_devs/auto_init_saul_adc.c)
- [drivers/saul/init_devs/auto_init_saul_gpio.c](drivers/saul/init_devs/auto_init_saul_gpio.c)
- [drivers/saul/init_devs/auto_init_saul_nrf_temperature.c](drivers/saul/init_devs/auto_init_saul_nrf_temperature.c)
- [drivers/saul/init_devs/init.c](drivers/saul/init_devs/init.c)
- [makefiles/deprecated_modules.inc.mk](makefiles/deprecated_modules.inc.mk)
- [makefiles/pseudomodules.inc.mk](makefiles/pseudomodules.inc.mk)
- [pkg/nimble/netif/Makefile](pkg/nimble/netif/Makefile)
- [pkg/nimble/netif/include/nimble_netif.h](pkg/nimble/netif/include/nimble_netif.h)
- [pkg/nimble/netif/include/nimble_netif_conn.h](pkg/nimble/netif/include/nimble_netif_conn.h)
- [pkg/nimble/netif/nimble_netif.c](pkg/nimble/netif/nimble_netif.c)
- [pkg/nimble/netif/nimble_netif_conn.c](pkg/nimble/netif/nimble_netif_conn.c)
- [sys/Makefile](sys/Makefile)
- [sys/Makefile.dep](sys/Makefile.dep)
- [sys/Makefile.include](sys/Makefile.include)
- [sys/auto_init/auto_init.c](sys/auto_init/auto_init.c)
- [sys/include/net/gnrc.h](sys/include/net/gnrc.h)
- [sys/include/net/gnrc/icmpv6.h](sys/include/net/gnrc/icmpv6.h)
- [sys/include/net/gnrc/icmpv6/echo.h](sys/include/net/gnrc/icmpv6/echo.h)
- [sys/include/net/gnrc/ipv6/hdr.h](sys/include/net/gnrc/ipv6/hdr.h)
- [sys/include/net/gnrc/netapi.h](sys/include/net/gnrc/netapi.h)
- [sys/include/net/gnrc/netapi/notify.h](sys/include/net/gnrc/netapi/notify.h)
- [sys/include/net/gnrc/netreg.h](sys/include/net/gnrc/netreg.h)
- [sys/include/net/gnrc/nettype.h](sys/include/net/gnrc/nettype.h)
- [sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h](sys/include/net/gnrc/sixlowpan/frag/sfr/congure.h)
- [sys/net/gnrc/Makefile](sys/net/gnrc/Makefile)
- [sys/net/gnrc/Makefile.dep](sys/net/gnrc/Makefile.dep)
- [sys/net/gnrc/netapi/Makefile](sys/net/gnrc/netapi/Makefile)
- [sys/net/gnrc/netapi/gnrc_netapi.c](sys/net/gnrc/netapi/gnrc_netapi.c)
- [sys/net/gnrc/netapi/notify/Makefile](sys/net/gnrc/netapi/notify/Makefile)
- [sys/net/gnrc/netapi/notify/gnrc_netapi_notify.c](sys/net/gnrc/netapi/notify/gnrc_netapi_notify.c)
- [sys/net/gnrc/netreg/gnrc_netreg.c](sys/net/gnrc/netreg/gnrc_netreg.c)
- [sys/net/gnrc/network_layer/icmpv6/echo/gnrc_icmpv6_echo.c](sys/net/gnrc/network_layer/icmpv6/echo/gnrc_icmpv6_echo.c)
- [sys/net/gnrc/network_layer/ipv6/hdr/gnrc_ipv6_hdr.c](sys/net/gnrc/network_layer/ipv6/hdr/gnrc_ipv6_hdr.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_quic.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_quic.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_reno.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_reno.c)
- [sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_sfr.c](sys/net/gnrc/network_layer/sixlowpan/frag/sfr/congure_sfr.c)
- [sys/posix/include/arpa/inet.h](sys/posix/include/arpa/inet.h)
- [sys/posix/include/netinet/in.h](sys/posix/include/netinet/in.h)
- [sys/posix/include/sys/bytes.h](sys/posix/include/sys/bytes.h)
- [sys/posix/include/sys/socket.h](sys/posix/include/sys/socket.h)
- [sys/posix/sockets/Makefile](sys/posix/sockets/Makefile)
- [sys/posix/sockets/doc.txt](sys/posix/sockets/doc.txt)
- [sys/posix/sockets/posix_sockets.c](sys/posix/sockets/posix_sockets.c)
- [sys/shell/Makefile.dep](sys/shell/Makefile.dep)
- [sys/shell/cmds/coreclk.c](sys/shell/cmds/coreclk.c)
- [sys/shell/cmds/iw.c](sys/shell/cmds/iw.c)
- [sys/shell/cmds/openthread.c](sys/shell/cmds/openthread.c)
- [sys/shell/cmds/udp.c](sys/shell/cmds/udp.c)
- [sys/shell/cmds/udp.doc.md](sys/shell/cmds/udp.doc.md)
- [sys/shell/cmds/vfs.c](sys/shell/cmds/vfs.c)
- [sys/ztimer64/ztimer64.c](sys/ztimer64/ztimer64.c)

</details>



The Network Stack in RIOT OS provides a modular, layered architecture for network communication, from hardware device drivers to application-layer protocols. This document explains the overall structure and components of the networking subsystem, focusing on the GNRC (Generic Network Stack) implementation, which is the default networking stack in RIOT OS.

For information about network device drivers specifically, see [Hardware Support](#5). For details about specific networking applications, see [Applications](#1).

## Architecture Overview

The RIOT OS network stack follows a layered approach, similar to the traditional OSI model, but with some adaptations for constrained IoT devices. The main components are organized as follows:

```mermaid
graph TB
    subgraph "Application Layer"
        app["Applications"]
        gcoap["gCoAP"]
        nanocoap["nanoCoAP"]
        mqttsn["MQTT-SN"]
    end
    
    subgraph "Socket API"
        sock["SOCK API"]
        sock_udp["SOCK UDP"]
        sock_tcp["SOCK TCP"]
        sock_dtls["SOCK DTLS"]
    end
    
    subgraph "Network Layer"
        ipv6["IPv6 Stack"]
        nib["Neighbor Information Base"]
        rpl["RPL Routing"]
        sixlowpan["6LoWPAN Adaptation"]
    end
    
    subgraph "Link Layer"
        gnrc_netif["GNRC Network Interfaces"]
    end
    
    subgraph "Device Layer"
        netdev["netdev API"]
        drivers["Device Drivers"]
    end
    
    app --> gcoap
    app --> nanocoap
    app --> mqttsn
    
    gcoap --> sock_udp
    nanocoap --> sock_udp
    mqttsn --> sock_udp
    
    sock_udp --> ipv6
    sock_tcp --> ipv6
    sock_dtls --> sock_udp
    
    ipv6 --> nib
    ipv6 --> rpl
    ipv6 --> sixlowpan
    
    sixlowpan --> gnrc_netif
    ipv6 --> gnrc_netif
    
    gnrc_netif --> netdev
    
    netdev --> drivers
```

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c]()
- [sys/include/net/gnrc/netif.h]()
- [sys/include/net/gnrc/ipv6/nib.h]()
- [sys/include/net/nanocoap.h]()
- [sys/include/net/gcoap.h]()

## Network Interfaces (gnrc_netif)

Network interfaces in RIOT OS are represented by the `gnrc_netif` module, which provides an abstraction layer over physical network interfaces. Each network interface runs in its own thread, processing packets and events.

```mermaid
classDiagram
    class gnrc_netif_t {
        +netif_t netif
        +rmutex_t mutex
        +netdev_t *dev
        +const gnrc_netif_ops_t *ops
        +netdev_type_t device_type
        +kernel_pid_t pid
        +uint8_t flags
        +uint16_t max_pkt_size
        +ipv6_t ipv6
    }
    
    class ipv6_t {
        +ipv6_addr_t addrs[]
        +uint8_t addrs_flags[]
        +ipv6_addr_t groups[]
        +uint16_t mtu
        +uint8_t cur_hl
    }
    
    gnrc_netif_t --> ipv6_t : "contains"
```

The `gnrc_netif` module handles:
- Network interface initialization and management
- Address configuration (IPv6 addresses, multicast groups)
- Packet reception and transmission
- Interface capabilities and options via `netopt` API

Key functions:
- `gnrc_netif_create()`: Creates a new network interface
- `gnrc_netif_iter()`: Iterates over available interfaces
- `gnrc_netif_get_by_pid()`: Retrieves interface by thread ID
- `gnrc_netif_ipv6_addr_add_internal()`: Adds IPv6 address to interface

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c:64-104]() - Interface creation
- [sys/net/gnrc/netif/gnrc_netif.c:138-167]() - Interface iteration
- [sys/net/gnrc/netif/gnrc_netif.c:477-487]() - Interface lookup
- [sys/net/gnrc/netif/gnrc_netif.c:594-685]() - IPv6 address management

## IPv6 Stack

RIOT OS implements a full IPv6 stack, including header processing, Neighbor Discovery Protocol (NDP), and packet forwarding. The IPv6 stack is centered around the Network Information Base (NIB), which replaces the traditional neighbor cache, prefix list, and routing table.

### Network Information Base (NIB)

The NIB stores information about neighbors, prefixes, and routes in a unified data structure. It's designed to be memory-efficient for constrained devices.

```mermaid
graph TD
    subgraph "NIB Components"
        nc["Neighbor Cache"]
        pl["Prefix List"]
        drl["Default Router List"]
        dc["Destination Cache"]
    end
    
    subgraph "NIB Data Structures"
        onl["_nib_onl_entry_t - On-link entries"]
        offl["_nib_offl_entry_t - Off-link entries"]
        dr["_nib_dr_entry_t - Default router entries"]
    end
    
    subgraph "NIB Operations"
        nd["Neighbor Discovery"]
        ar["Address Resolution"]
        dar["Destination Address Resolution"]
        ra["Router Advertisement Processing"]
        dad["Duplicate Address Detection"]
    end
    
    nc --> onl
    pl --> offl
    drl --> dr
    dc --> offl
    
    onl --> nd
    onl --> ar
    offl --> dar
    dr --> ra
    onl --> dad
```

Key NIB features:
- Neighbor cache for address resolution (IPv6-to-L2 mapping)
- Prefix list for on-link determination and SLAAC
- Default router list for off-link routes
- Destination cache for next-hop caching

Sources:
- [sys/net/gnrc/network_layer/ipv6/nib/nib.c:115-127]() - NIB initialization
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-internal.c:41-44]() - NIB data structures
- [sys/net/gnrc/network_layer/ipv6/nib/_nib-arsm.c]() - Address resolution state machine

## Routing Protocols

### RPL (Routing Protocol for Low-Power and Lossy Networks)

RPL is the primary routing protocol supported by RIOT OS for low-power IoT networks. It builds a Destination Oriented Directed Acyclic Graph (DODAG) for routing.

```mermaid
graph TD
    subgraph "RPL Control Messages"
        dio["DIO - DODAG Information Object"]
        dao["DAO - Destination Advertisement Object"]
        dis["DIS - DODAG Information Solicitation"]
    end
    
    subgraph "RPL Data Structures"
        instance["gnrc_rpl_instance_t"]
        dodag["gnrc_rpl_dodag_t"]
        parent["gnrc_rpl_parent_t"]
    end
    
    subgraph "RPL Mechanisms"
        of["Objective Function"]
        rank["Rank Calculation"]
        ps["Parent Selection"]
        repair["Local & Global Repair"]
    end
    
    instance --> dodag
    dodag --> parent
    
    dio --> dodag
    dao --> instance
    dis --> instance
    
    of --> rank
    rank --> ps
    ps --> parent
    repair --> dodag
```

Key RPL components:
- DODAG (Destination Oriented Directed Acyclic Graph) structure
- RPL Instance containing one or more DODAGs
- Objective Function for parent selection and rank calculation
- Control messages: DIO, DAO, DIS

RPL in RIOT OS primarily implements storing mode, where each node maintains routes to its sub-DODAG.

Sources:
- [sys/net/gnrc/routing/rpl/gnrc_rpl.c:81-104]() - RPL initialization
- [sys/net/gnrc/routing/rpl/gnrc_rpl_dodag.c:80-111]() - Instance creation
- [sys/net/gnrc/routing/rpl/gnrc_rpl_control_messages.c:186-244]() - Message sending

## Socket API

RIOT OS provides a Berkeley-like socket API for application communication, abstracting the underlying network stack implementation.

```mermaid
graph TD
    subgraph "Socket Types"
        sock_udp["sock_udp_t - UDP Sockets"]
        sock_tcp["sock_tcp_t - TCP Sockets"]
        sock_dtls["sock_dtls_t - DTLS Sockets"]
        sock_ip["sock_ip_t - Raw IP Sockets"]
    end
    
    subgraph "Socket Operations"
        create["create/open"]
        bind["bind"]
        connect["connect"]
        send["send"]
        recv["receive"]
        close["close"]
    end
    
    subgraph "Application Wrappers"
        nanocoap_sock["nanocoap_sock_*"]
        gcoap["gcoap_*"]
    end
    
    sock_udp --> create
    sock_udp --> bind
    sock_udp --> send
    sock_udp --> recv
    sock_udp --> close
    
    sock_tcp --> create
    sock_tcp --> bind
    sock_tcp --> connect
    sock_tcp --> send
    sock_tcp --> recv
    sock_tcp --> close
    
    nanocoap_sock --> sock_udp
    gcoap --> sock_udp
```

Key socket functions:
- `sock_udp_create()`: Creates a UDP socket
- `sock_udp_send()`: Sends a UDP datagram
- `sock_udp_recv()`: Receives a UDP datagram
- `sock_tcp_connect()`: Establishes a TCP connection
- `sock_dtls_create()`: Creates a DTLS socket for secure communication

For CoAP applications, higher-level APIs are provided:
- `nanocoap_sock_request()`: Sends a CoAP request and waits for response
- `gcoap_req_send()`: Sends a CoAP request with callback for response

Sources:
- [sys/net/application_layer/nanocoap/sock.c:239-418]() - nanoCoAP socket implementation
- [sys/include/net/nanocoap_sock.h:68-101]() - nanoCoAP socket API documentation

## Application Layer Protocols

### CoAP (Constrained Application Protocol)

RIOT OS provides two main implementations of CoAP:

```mermaid
graph TD
    subgraph "CoAP Features"
        reqresp["Request/Response"]
        blockwise["Block-wise Transfer"]
        observe["Resource Observation"]
        options["Options Handling"]
        security["DTLS Security"]
    end
    
    subgraph "CoAP Implementations"
        nanocoap["nanoCoAP
        - Lightweight
        - Minimal resources
        - Simple API"]
        
        gcoap["gCoAP
        - Feature-rich
        - Built on nanoCoAP
        - Thread-based"]
    end
    
    nanocoap --> reqresp
    nanocoap --> blockwise
    nanocoap --> options
    
    gcoap --> nanocoap
    gcoap --> observe
    gcoap --> security
```

#### nanoCoAP

A minimal, lightweight CoAP implementation designed for constrained devices with limited resources. It provides:
- CoAP message parsing and creation
- URI path matching
- Options handling
- Block-wise transfer support
- Simple request/response API

#### gCoAP

A more comprehensive CoAP implementation built on top of nanoCoAP that adds:
- Resource observation (RFC 7641)
- DTLS for transport security
- Proxy support
- Request/response handling in a dedicated thread
- Convenient resource registration

Sources:
- [sys/net/application_layer/nanocoap/nanocoap.c:80-186]() - CoAP message parsing
- [sys/net/application_layer/gcoap/gcoap.c:173-223]() - gCoAP event loop
- [sys/include/net/nanocoap.h:12-67]() - nanoCoAP documentation
- [sys/include/net/gcoap.h:11-139]() - gCoAP documentation

## Network Stack Configuration

The network stack components can be configured through various compile-time options:

| Component | Configuration Options | Description |
|-----------|----------------------|-------------|
| Network Interfaces | `CONFIG_GNRC_NETIF_IPV6_ADDRS_NUMOF` | Number of IPv6 addresses per interface |
| | `CONFIG_GNRC_NETIF_IPV6_GROUPS_NUMOF` | Number of multicast groups per interface |
| IPv6 NIB | `CONFIG_GNRC_IPV6_NIB_NUMOF` | Size of neighbor cache |
| | `CONFIG_GNRC_IPV6_NIB_OFFL_NUMOF` | Size of prefix list/route info |
| | `CONFIG_GNRC_IPV6_NIB_DEFAULT_ROUTER_NUMOF` | Maximum number of default routers |
| RPL | `CONFIG_GNRC_RPL_DEFAULT_MIN_HOP_RANK_INCREASE` | Minimum rank increase |
| | `CONFIG_GNRC_RPL_DEFAULT_DIO_INTERVAL_DOUBLINGS` | Trickle timer interval doublings |
| CoAP | `CONFIG_GCOAP_PDU_BUF_SIZE` | Size of buffer for CoAP PDUs |
| | `CONFIG_NANOCOAP_URI_MAX` | Maximum URI length |

Sources:
- [sys/include/net/gnrc/ipv6/nib/conf.h]() - NIB configuration
- [sys/include/net/gnrc/rpl.h:57-59]() - RPL configuration
- [sys/include/net/nanocoap.h:134-164]() - nanoCoAP configuration

## Network Stack Initialization

The network stack components are initialized in a specific order:

1. Network devices via `netdev` drivers
2. Network interfaces via `gnrc_netif_create()`
3. IPv6 stack and NIB via `gnrc_ipv6_nib_init()`
4. RPL routing (if used) via `gnrc_rpl_init()`
5. Application-layer protocols (CoAP, etc.)

Sources:
- [sys/net/gnrc/netif/gnrc_netif.c:64-104]() - Network interface creation
- [sys/net/gnrc/network_layer/ipv6/nib/nib.c:115-127]() - NIB initialization
- [sys/net/gnrc/routing/rpl/gnrc_rpl.c:81-104]() - RPL initialization

---

