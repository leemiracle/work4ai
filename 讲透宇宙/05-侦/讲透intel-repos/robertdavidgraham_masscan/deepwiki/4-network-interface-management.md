<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 4 Network Interface Management · fetched 2026-11-19 -->

# Network Interface Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/main-initadapter.c](src/main-initadapter.c)
- [src/out-grepable.c](src/out-grepable.c)
- [src/proto-preprocess.c](src/proto-preprocess.c)
- [src/proto-preprocess.h](src/proto-preprocess.h)
- [src/rawsock-getif.c](src/rawsock-getif.c)
- [src/rawsock-getip.c](src/rawsock-getip.c)
- [src/rawsock-getmac.c](src/rawsock-getmac.c)
- [src/rawsock-getroute.c](src/rawsock-getroute.c)
- [src/rawsock.c](src/rawsock.c)
- [src/rawsock.h](src/rawsock.h)

</details>



This page documents how masscan discovers, initializes, and interacts with network interfaces to achieve high-speed scanning capabilities. The network interface management system provides the foundation for masscan's raw packet transmission and reception, allowing it to bypass the operating system's networking stack when possible for maximum performance. For information about the actual packet templates and transmission process, see [Packet Templates](#3.3).

## System Overview

The network interface management system in masscan is designed to be cross-platform while enabling high-performance scanning. It provides adapter discovery, initialization, and the retrieval of critical network information like MAC addresses, IP addresses, and gateway information.

```mermaid
graph TB
    subgraph "Network Interface Management"
        discovery["Interface Discovery"]
        init["Adapter Initialization"]
        properties["Adapter Properties"]
        
        discovery --> init
        init --> properties
        
        subgraph "Properties"
            ip["IP Address"]
            mac["MAC Address"]
            gateway["Gateway/Router"]
            ip --> properties
            mac --> properties
            gateway --> properties
        end
    end
    
    subgraph "Platform-Specific Implementations"
        windows["Windows Implementation"]
        linux["Linux Implementation"]
        bsd["MacOS/BSD Implementation"]
        
        windows --> discovery
        linux --> discovery
        bsd --> discovery
    end
    
    subgraph "Network Technologies"
        pcap["libpcap"]
        pfring["PF_RING"]
        raw["Native Raw Sockets"]
        
        pcap --> init
        pfring --> init
        raw --> init
    end
    
    init --> transmit["Packet Transmission"]
    init --> receive["Packet Reception"]
```

Sources: [src/rawsock.c](), [src/rawsock.h](), [src/main-initadapter.c]()

## Adapter Structure and Initialization

The adapter initialization process is handled by `rawsock_init_adapter()` which creates and configures a platform-specific network interface. This function wraps around various implementations (pcap, PF_RING, raw sockets) and provides a unified interface for masscan.

```mermaid
flowchart TD
    start["Start Initialization"] --> check_adapter["Check if Adapter Name Specified"]
    check_adapter -->|"Yes"| use_specified["Use Specified Adapter"]
    check_adapter -->|"No"| auto_discover["Auto-discover Default Interface"]
    
    auto_discover --> rawsock_get_default_interface["rawsock_get_default_interface()"]
    use_specified --> rawsock_init_adapter["rawsock_init_adapter()"]
    rawsock_get_default_interface --> rawsock_init_adapter
    
    rawsock_init_adapter --> check_pfring["Check if PF_RING Requested"]
    check_pfring -->|"Yes"| setup_pfring["Setup PF_RING Adapter"]
    check_pfring -->|"No"| setup_pcap["Setup PCAP Adapter"]
    
    setup_pfring --> get_properties["Get Adapter Properties"]
    setup_pcap --> get_properties
    
    get_properties --> get_mac["Get MAC Address"]
    get_properties --> get_ip["Get IP Address"]
    get_properties --> get_gateway["Get Gateway MAC"]
    
    get_mac --> rawsock_get_adapter_mac["rawsock_get_adapter_mac()"]
    get_ip --> rawsock_get_adapter_ip["rawsock_get_adapter_ip()"]
    get_gateway --> rawsock_get_default_gateway["rawsock_get_default_gateway()"]
    
    rawsock_get_adapter_mac --> init_done["Adapter Initialization Complete"]
    rawsock_get_adapter_ip --> init_done
    rawsock_get_default_gateway --> init_done
```

Sources: [src/main-initadapter.c](), [src/rawsock.c:592-844]()

The `masscan_initialize_adapter()` function in [src/main-initadapter.c]() handles the top-level adapter initialization. It calls various helper functions to:

1. Determine the adapter name (auto-discover if needed)
2. Initialize the adapter using `rawsock_init_adapter()`
3. Retrieve adapter properties (MAC address, IP address, gateway)
4. Configure adapter for optimized packet transmission/reception

## Interface Discovery

masscan provides several methods to identify network interfaces:

1. User-specified interface name via command line (`--interface eth0`)
2. Automatic discovery of the default interface
3. Listing available interfaces (`--iflist`)

The default interface discovery is platform-specific:

| Platform | Implementation | Function |
|----------|----------------|----------|
| Windows | WinPcap/Npcap API + GetAdaptersInfo | rawsock_get_default_interface() |
| Linux | Netlink sockets | rawsock_get_default_interface() |
| macOS/BSD | getifaddrs() | rawsock_get_default_interface() |

Sources: [src/rawsock-getif.c](), [src/rawsock.c:198-225]()

## Adapter Properties

### IP Address Discovery

The system retrieves the IP address of a network interface using platform-specific methods:

```mermaid
flowchart TD
    start["rawsock_get_adapter_ip()"] --> check_platform["Check Platform"]
    
    check_platform -->|"Linux"| linux["ioctl(SIOCGIFADDR)"]
    check_platform -->|"Windows"| windows["GetAdaptersInfo()"]
    check_platform -->|"macOS/BSD"| bsd["getifaddrs()"]
    
    linux --> return["Return IP Address"]
    windows --> return
    bsd --> return
```

Both IPv4 and IPv6 addresses are supported, with separate functions for each:
- `rawsock_get_adapter_ip()` - Retrieves IPv4 address
- `rawsock_get_adapter_ipv6()` - Retrieves IPv6 address

Sources: [src/rawsock-getip.c](), [src/main-initadapter.c:123-145](), [src/main-initadapter.c:212-230]()

### MAC Address Discovery

MAC address retrieval is also platform-specific:

- **Linux**: Uses `ioctl(SIOCGIFHWADDR)`
- **Windows**: Uses `GetAdaptersInfo()`
- **macOS/BSD**: Uses `getifaddrs()` with `AF_LINK` family

The MAC address is crucial for constructing Ethernet frames.

Sources: [src/rawsock-getmac.c](), [src/main-initadapter.c:95-112]()

### Gateway/Router Discovery

To forward packets beyond the local network, masscan needs the MAC address of the gateway router. This is discovered in two steps:

1. Find the IP address of the default gateway
2. Resolve this IP to a MAC address using ARP (IPv4) or NDP (IPv6)

```mermaid
flowchart TD
    start["Get Router MAC"] --> get_gateway_ip["rawsock_get_default_gateway()"]
    get_gateway_ip --> check_ip_version["Check IP Version"]
    
    check_ip_version -->|"IPv4"| arp_resolve["stack_arp_resolve()"]
    check_ip_version -->|"IPv6"| ndp_resolve["stack_ndpv6_resolve()"]
    
    arp_resolve --> router_mac["Router MAC Address"]
    ndp_resolve --> router_mac
```

The gateway discovery uses different methods per platform:
- **Linux**: Netlink sockets querying the routing table
- **Windows**: `GetAdaptersInfo()` parsing the gateway list
- **macOS/BSD**: Routing socket (`AF_ROUTE`)

Sources: [src/rawsock-getroute.c](), [src/main-initadapter.c:159-201](), [src/main-initadapter.c:232-262]()

## Network Technologies Integration

masscan supports multiple packet capture and transmission technologies:

### libpcap

The standard cross-platform packet capture library supported on all platforms. Used when other high-performance options aren't available.

```
rawsock_init_adapter()
  └── PCAP.create()
      └── PCAP.activate()
```

Sources: [src/rawsock.c:724-788]()

### PF_RING (Linux)

A high-performance packet capture framework for Linux that bypasses much of the kernel networking stack.

```
rawsock_init_adapter()
  └── PFRING.open()
      └── PFRING.enable_ring()
```

Sources: [src/rawsock.c:647-706]()

### Windows Packet Queue

A Windows optimization using `PCAP.sendqueue_alloc()` to queue multiple packets for transmission at once.

```
rawsock_init_adapter()
  └── PCAP.sendqueue_alloc()
```

Sources: [src/rawsock.c:823-827]()

## Sending and Receiving Packets

After initialization, masscan uses the adapter for packet transmission and reception:

```mermaid
flowchart TD
    subgraph "Sending"
        send_packet["rawsock_send_packet()"] --> check_send_method["Check Send Method"]
        check_send_method -->|"PF_RING"| pfring_send["PFRING.send()"]
        check_send_method -->|"Windows Queue"| queue_packet["PCAP.sendqueue_queue()"]
        check_send_method -->|"PCAP"| pcap_send["PCAP.sendpacket()"]
    end
    
    subgraph "Receiving"
        recv_packet["rawsock_recv_packet()"] --> check_recv_method["Check Receive Method"]
        check_recv_method -->|"PF_RING"| pfring_recv["PFRING.recv()"]
        check_recv_method -->|"PCAP"| pcap_recv["PCAP.next()"]
        
        pcap_recv --> preprocess["preprocess_frame()"]
        pfring_recv --> preprocess
    end
```

Sources: [src/rawsock.c:282-337](), [src/rawsock.c:342-396](), [src/proto-preprocess.c]()

### Packet Preprocessing

When receiving packets, masscan uses `preprocess_frame()` to analyze and extract key information:

1. Parses the Ethernet frame
2. Extracts IP header information (source/destination IP, protocol)
3. Extracts transport layer information (ports, flags)
4. Prepares the packet for further protocol-specific processing

The `preprocess_frame()` function handles many link types and protocol combinations, supporting:
- Ethernet frames
- 802.1Q VLAN tags
- IPv4/IPv6
- TCP/UDP/SCTP/ICMP
- Various other protocols and encapsulations

Sources: [src/proto-preprocess.c](), [src/proto-preprocess.h]()

## Integration with the Rest of masscan

The adapter initialization is called during masscan startup:

```
main()
  └── masscan_initialize_adapter()
      └── rawsock_init_adapter()
          └── platform-specific initialization
```

The adapter is then used by transmit and receive threads for scanning:

```
transmit_thread()
  └── rawsock_send_probe_ipv4() / rawsock_send_probe_ipv6()
      └── rawsock_send_packet()

receive_thread()
  └── rawsock_recv_packet()
      └── process received packet
```

Sources: [src/main-initadapter.c](), [src/rawsock.c:404-449]()

## Platform Support and Compatibility

masscan's network interface management is designed to work across multiple platforms:

| Feature | Windows | Linux | macOS | FreeBSD |
|---------|---------|-------|-------|---------|
| Interface discovery | ✓ | ✓ | ✓ | ✓ |
| IP address retrieval | ✓ | ✓ | ✓ | ✓ |
| MAC address retrieval | ✓ | ✓ | ✓ | ✓ |
| Gateway discovery | ✓ | ✓ | ✓ | ✓ |
| libpcap support | ✓ | ✓ | ✓ | ✓ |
| PF_RING support | ✗ | ✓ | ✗ | ✗ |
| Send queue optimization | ✓ | ✗ | ✗ | ✗ |

Sources: [Makefile:31-97](), [src/rawsock.c]()

## Troubleshooting and Debugging

masscan includes tools to help users diagnose network interface issues:

1. `--iflist` option lists all available interfaces
2. `--debug if` runs detailed tests on a specific interface
3. Verbose logging (`-v`) shows more information during interface initialization

The `rawsock_selftest_if()` function tests an interface by:
1. Opening the adapter
2. Retrieving the IP and MAC addresses
3. Finding the gateway
4. Testing ARP/NDP resolution

Sources: [src/rawsock.c:868-991]()

---

