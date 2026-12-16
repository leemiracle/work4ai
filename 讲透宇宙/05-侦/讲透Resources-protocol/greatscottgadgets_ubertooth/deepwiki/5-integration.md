<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 5 Integration · fetched 2026-11-16 -->

# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.cc](host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.cc)
- [host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.h](host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.h)
- [host/kismet/plugin-ubertooth/README](host/kismet/plugin-ubertooth/README)
- [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc](host/kismet/plugin-ubertooth/packetsource_ubertooth.cc)
- [host/kismet/plugin-ubertooth/packetsource_ubertooth.h](host/kismet/plugin-ubertooth/packetsource_ubertooth.h)

</details>



This section covers how Ubertooth integrates with third-party tools and analysis frameworks to provide comprehensive Bluetooth monitoring and analysis capabilities. The integration layer enables users to leverage Ubertooth hardware with established network analysis tools.

For information about the host software libraries that enable these integrations, see [Host Software](#4). For details about the underlying protocol processing, see [libubertooth Core Library](#4.1).

## Architecture Overview

Ubertooth's integration architecture centers around two primary pathways: real-time monitoring through Kismet and post-capture analysis through Wireshark-compatible PCAP files.

```mermaid
graph TB
    subgraph "Ubertooth Hardware & Firmware"
        UBT["Ubertooth Device"]
        USB["USB Communication"]
    end
    
    subgraph "Host Libraries"
        LIBUB["libubertooth"]
        LIBBTBB["libbtbb"]
        LIBLELL["liblell"]
    end
    
    subgraph "Integration Layer"
        KISMET_SRC["PacketSource_Ubertooth"]
        PCAP_GEN["PCAP Generator"]
        EXTCAP["btle-extcap"]
    end
    
    subgraph "Analysis Tools"
        KISMET["Kismet Network Detector"]
        WIRESHARK["Wireshark"]
        TSHARK["tshark"]
    end
    
    subgraph "Output Formats"
        PCAP_FILES["PCAP/PCAPNG Files"]
        REAL_TIME["Real-time Stream"]
    end
    
    UBT --> USB
    USB --> LIBUB
    LIBUB --> KISMET_SRC
    LIBUB --> EXTCAP
    LIBBTBB --> KISMET_SRC
    LIBLELL --> EXTCAP
    
    KISMET_SRC --> KISMET
    KISMET_SRC --> PCAP_GEN
    EXTCAP --> WIRESHARK
    
    PCAP_GEN --> PCAP_FILES
    KISMET_SRC --> REAL_TIME
    
    PCAP_FILES --> WIRESHARK
    PCAP_FILES --> TSHARK
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:1-420](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.h:1-133]()

## Kismet Plugin Integration

The Kismet integration is implemented through the `PacketSource_Ubertooth` class, which provides a packet source plugin that allows Kismet to capture Bluetooth traffic directly from Ubertooth hardware.

### Core Integration Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `PacketSource_Ubertooth` | Main plugin class implementing KisPacketSource | `OpenSource()`, `CloseSource()`, `Poll()` |
| `ubertooth_cap_thread` | Asynchronous capture thread | `ubertooth_cap_thread()` |
| `cb_cap` | USB data processing callback | `cb_cap()` |
| PCAP builders | Generate Wireshark-compatible data | `build_pcap_header()`, `build_pcap_payload()` |

### Plugin Architecture and Data Flow

```mermaid
graph LR
    subgraph "Kismet Framework"
        KIS_CORE["Kismet Core"]
        PKT_CHAIN["PacketChain"]
        PKT_SRC_TRACKER["PacketSourceTracker"]
    end
    
    subgraph "Ubertooth Plugin"
        PS_UB["PacketSource_Ubertooth"]
        CAP_THREAD["ubertooth_cap_thread"]
        PKT_QUEUE["packet_queue"]
        MUTEX["packet_lock"]
    end
    
    subgraph "Processing Pipeline"
        CB_CAP["cb_cap"]
        UNPACK["ubertooth_unpack_symbols"]
        FIND_AC["btbb_find_ac"]
        ENQUEUE["enqueue"]
    end
    
    subgraph "Output Generation"
        HANDLE_HDR["handle_header"]
        BUILD_PCAP["build_pcap_*"]
        PROCESS_PKT["ProcessPacket"]
    end
    
    PKT_SRC_TRACKER --> PS_UB
    PS_UB --> CAP_THREAD
    CAP_THREAD --> CB_CAP
    CB_CAP --> UNPACK
    UNPACK --> FIND_AC
    FIND_AC --> ENQUEUE
    ENQUEUE --> PKT_QUEUE
    PKT_QUEUE --> MUTEX
    PS_UB --> HANDLE_HDR
    HANDLE_HDR --> BUILD_PCAP
    BUILD_PCAP --> PROCESS_PKT
    PROCESS_PKT --> PKT_CHAIN
    PKT_CHAIN --> KIS_CORE
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:44-62](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:122-143](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:146-164]()

### Initialization and Device Management

The plugin initialization process establishes communication with Ubertooth hardware and configures the capture environment:

```mermaid
sequenceDiagram
    participant KIS as "Kismet"
    participant PS as "PacketSource_Ubertooth"
    participant UT as "ubertooth_t"
    participant THREAD as "cap_thread"
    
    KIS->>PS: CreateSource()
    PS->>PS: ParseOptions()
    PS->>UT: ubertooth_start()
    PS->>UT: cmd_set_channel(9999)
    PS->>PS: pipe(fake_fd)
    PS->>PS: pthread_mutex_init()
    PS->>THREAD: pthread_create(ubertooth_cap_thread)
    THREAD->>UT: ubertooth_bulk_init()
    THREAD->>UT: cmd_rx_syms()
    THREAD->>THREAD: ubertooth_bulk_receive() loop
```

The initialization sets the device to sweep mode (channel 9999) and establishes a capture thread for asynchronous packet processing.

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:166-198](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:69-81]()

### Packet Processing Pipeline

The packet processing pipeline transforms raw USB data into Kismet-compatible packets:

1. **Symbol Unpacking**: Raw USB data is unpacked into symbols using `ubertooth_unpack_symbols()`
2. **Access Code Detection**: `btbb_find_ac()` searches for Bluetooth access codes
3. **Packet Construction**: Valid packets are created with timing and channel information
4. **Queue Management**: Packets are queued for processing by the main thread

```mermaid
graph TD
    USB_DATA["USB Data from Device"]
    UNPACK_SYMS["ubertooth_unpack_symbols()"]
    FIND_AC["btbb_find_ac()"]
    SET_DATA["btbb_packet_set_data()"]
    ENQUEUE_PKT["enqueue()"]
    PKT_QUEUE["packet_queue"]
    PROCESS["Poll() Processing"]
    
    USB_DATA --> UNPACK_SYMS
    UNPACK_SYMS --> FIND_AC
    FIND_AC --> SET_DATA
    SET_DATA --> ENQUEUE_PKT
    ENQUEUE_PKT --> PKT_QUEUE
    PKT_QUEUE --> PROCESS
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:122-143](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:93-120]()

### Piconet Management

The plugin maintains state for discovered Bluetooth piconets to enable proper packet decoding:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `handle_header()` | Manage piconet discovery and packet processing | Create piconets, validate UAP, process headers |
| `decode_pkt()` | Process packets with known piconet context | Call `btbb_process_packet()` |
| Piconet map | Store discovered piconets by LAP | `map<int, btbb_piconet*> piconets` |

The plugin creates new piconets for LAPs (Lower Address Parts) with low error rates and maintains them for proper packet decoding.

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:308-337](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:338-342]()

### PCAP Format Generation

The plugin generates PCAP-compatible data for Wireshark analysis:

```mermaid
graph LR
    subgraph "PCAP Header Generation"
        LAP["LAP (24-bit)"]
        HEADER_FIELDS["Fixed Header Fields"]
        BUILD_HDR["build_pcap_header()"]
    end
    
    subgraph "PCAP Payload Generation"
        NAP["NAP (16-bit)"]
        UAP["UAP (8-bit)"]
        CLKN["Clock (32-bit)"]
        CHANNEL["Channel"]
        FLAGS["Flags"]
        PAYLOAD["Packet Payload"]
        BUILD_PAY["build_pcap_payload()"]
    end
    
    LAP --> BUILD_HDR
    HEADER_FIELDS --> BUILD_HDR
    
    NAP --> BUILD_PAY
    UAP --> BUILD_PAY
    CLKN --> BUILD_PAY
    CHANNEL --> BUILD_PAY
    FLAGS --> BUILD_PAY
    PAYLOAD --> BUILD_PAY
    
    BUILD_HDR --> PCAP_DATA["PCAP Data"]
    BUILD_PAY --> PCAP_DATA
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:267-275](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:277-308]()

## Wireshark Integration

Ubertooth integrates with Wireshark through multiple pathways to enable comprehensive Bluetooth traffic analysis.

### Integration Methods

| Method | Description | Data Format | Use Case |
|--------|-------------|-------------|----------|
| PCAP Files | Kismet-generated capture files | PCAP with DLT_BTBB | Post-capture analysis |
| PCAPNG Files | Enhanced capture format | PCAPNG with metadata | Advanced analysis |
| Extcap Interface | Real-time capture interface | Direct capture to Wireshark | Live monitoring |

### PCAP Data Link Type

Ubertooth uses the custom data link type `KDLT_BTBB` for Bluetooth baseband data. The PCAP format includes:

- **Header**: 14 bytes containing LAP and fixed fields
- **Payload**: Variable length containing NAP, UAP, metadata, and packet data
- **Metadata**: Clock information, channel, validity flags
- **Packet Data**: Bluetooth header and payload information

The PCAP format enables Wireshark to properly dissect and display Bluetooth baseband traffic with full protocol analysis capabilities.

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:389](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:376-386]()

## Configuration and Usage

### Kismet Configuration

To use Ubertooth with Kismet:

1. **Plugin Loading**: The plugin is automatically loaded when installed
2. **Source Definition**: Use interface name `ubertooth` 
3. **Device Selection**: First available device is used by default
4. **PCAP Logging**: Enable `pcapbtbb` logtype in `kismet.conf`

### Multi-Device Limitations

Current implementation limitations:

- **Single Device**: Only one Ubertooth device supported per Kismet instance
- **Device Selection**: Uses first detected device
- **Channel Management**: Limited channel control implementation

Sources: [host/kismet/plugin-ubertooth/README:94-107](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:71-78]()

## Thread Safety and Performance

The integration implements thread-safe packet handling:

### Threading Model

```mermaid
graph TD
    subgraph "Main Thread"
        KISMET_MAIN["Kismet Main Loop"]
        POLL["Poll()"]
        PKT_PROC["Packet Processing"]
    end
    
    subgraph "Capture Thread"
        CAP_THREAD["ubertooth_cap_thread"]
        USB_RECV["ubertooth_bulk_receive()"]
        CB_CAP["cb_cap()"]
    end
    
    subgraph "Synchronization"
        MUTEX_LOCK["pthread_mutex_lock"]
        PKT_QUEUE["packet_queue"]
        FAKE_FD["fake_fd pipe"]
    end
    
    KISMET_MAIN --> POLL
    CAP_THREAD --> USB_RECV
    USB_RECV --> CB_CAP
    CB_CAP --> MUTEX_LOCK
    MUTEX_LOCK --> PKT_QUEUE
    PKT_QUEUE --> FAKE_FD
    FAKE_FD --> POLL
    POLL --> PKT_PROC
```

### Performance Considerations

- **Queue Management**: Limits queue to 20 packets to prevent memory issues
- **Async I/O**: Uses pipe-based signaling to integrate with Kismet's select loop
- **Error Filtering**: Processes only packets with acceptable error rates
- **Memory Management**: Proper cleanup of btbb_packet structures

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:105-120](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:344-419]()

---

