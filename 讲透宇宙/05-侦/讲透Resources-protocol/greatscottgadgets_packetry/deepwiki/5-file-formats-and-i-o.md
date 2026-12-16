<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 5 File Formats and I/O · fetched 2026-11-16 -->

# File Formats and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshot.png](screenshot.png)
- [src/file.rs](src/file.rs)
- [src/ui/item_widget.rs](src/ui/item_widget.rs)
- [src/ui/record_ui.rs](src/ui/record_ui.rs)
- [src/util/dump.rs](src/util/dump.rs)
- [wix/manual-licenses/LICENSE-dark-light-1.1.1.txt](wix/manual-licenses/LICENSE-dark-light-1.1.1.txt)
- [wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt](wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt)
- [wix/rust_licenses.py](wix/rust_licenses.py)

</details>



This document covers Packetry's file input/output system, which provides standardized interfaces for reading and writing USB capture data in multiple file formats. The system abstracts file format differences behind generic traits while supporting format-specific features and metadata preservation.

For information about the core capture system that generates this data, see [USB Capture and Decoding System](#4.1). For details about the database storage that processes loaded data, see [Database and Storage Primitives](#4.4).

## Supported File Formats

Packetry supports two primary file formats for USB capture data:

| Format | Extension | Description | Link Type |
|--------|-----------|-------------|-----------|
| PCAP | `.pcap` | Legacy packet capture format | `LINKTYPE_USB_2_0` |
| PCAPng | `.pcapng` | Next-generation packet capture format | `LINKTYPE_USB_2_0` variants |

Both formats store timestamped USB packets with nanosecond precision and preserve capture metadata such as interface descriptions, hardware information, and timing statistics.

Sources: [src/file.rs:9-32](), [README.md:23]()

## Generic File I/O Architecture

The file I/O system is built around three core traits that provide format-agnostic interfaces:

### File I/O Architecture

```mermaid
graph TB
    subgraph "Generic Interfaces"
        GP["GenericPacket trait<br/>bytes(), timestamp_ns(),<br/>total_bytes_read()"]
        GL["GenericLoader trait<br/>new(), next()"]
        GS["GenericSaver trait<br/>new(), add_packet(), close()"]
    end
    
    subgraph "PCAP Implementation"
        PL["PcapLoader<br/>pcap: PcapReader<br/>bytes_read: u64<br/>frac_ns: u64"]
        PS["PcapSaver<br/>pcap: PcapWriter"]
        PW["PacketWrapper<br/>RawPcapPacket"]
    end
    
    subgraph "PCAPng Implementation"
        PNL["PcapNgLoader<br/>pcap: PcapNgReader<br/>initial_metadata<br/>ts_start"]
        PNS["PcapNgSaver<br/>pcap: PcapNgWriter<br/>meta: Arc<CaptureMetadata>"]
        PNEB["PacketWrapper<br/>EnhancedPacketBlock"]
    end
    
    subgraph "External Dependencies"
        PCAP_CRATE["pcap-file crate<br/>PcapReader/Writer<br/>PcapNgReader/Writer"]
        CM["CaptureMetadata<br/>application, hardware,<br/>speed, timestamps"]
    end
    
    GL --> PL
    GL --> PNL
    GS --> PS
    GS --> PNS
    GP --> PW
    GP --> PNEB
    
    PL --> PCAP_CRATE
    PS --> PCAP_CRATE
    PNL --> PCAP_CRATE
    PNS --> PCAP_CRATE
    
    PNL --> CM
    PNS --> CM
```

Sources: [src/file.rs:47-84](), [src/file.rs:86-97](), [src/file.rs:198-210]()

### LoaderItem Enumeration

The loading system uses a tagged union to handle different types of data encountered during file parsing:

```rust
pub enum LoaderItem<PacketData> {
    Packet(PacketData),     // USB packet data
    Metadata(Box<CaptureMetadata>),  // Capture metadata
    LoadError(Error),       // Parsing errors
    Ignore,                 // Skippable blocks
    End                     // End of file
}
```

This design allows loaders to interleave packet data with metadata while gracefully handling format-specific blocks and errors.

Sources: [src/file.rs:38-45]()

## PCAP Format Support

### PCAP Data Flow

```mermaid
graph LR
    subgraph "PCAP File Structure"
        PH["PCAP Header<br/>datalink: USB_2_0<br/>ts_resolution: NanoSecond"]
        P1["Packet 1<br/>ts_sec, ts_frac<br/>incl_len, orig_len<br/>data"]
        P2["Packet 2"]
        PN["Packet N"]
    end
    
    subgraph "Loading Process"
        PL["PcapLoader"]
        RPP["RawPcapPacket"]
        PW["PacketWrapper"]
    end
    
    subgraph "Saving Process"
        PS["PcapSaver"]
        BWR["BufWriter"]
        PCAPW["PcapWriter"]
    end
    
    PH --> PL
    P1 --> PL
    P2 --> PL
    PN --> PL
    
    PL --> RPP
    RPP --> PW
    
    PS --> BWR
    BWR --> PCAPW
    PCAPW --> PH
    PCAPW --> P1
```

The `PcapLoader` processes legacy PCAP files by:

1. **Header Processing**: Reads the PCAP header to determine timestamp resolution (microsecond or nanosecond)
2. **Timestamp Normalization**: Converts all timestamps to nanoseconds relative to the first packet
3. **Byte Tracking**: Maintains a running count of bytes read for progress reporting
4. **Error Handling**: Wraps parsing errors in `LoaderItem::LoadError`

The `PcapSaver` creates PCAP files with:
- `DataLink::USB_2_0` link type for USB capture data
- Nanosecond timestamp resolution 
- Automatic timestamp conversion from absolute nanoseconds

Sources: [src/file.rs:106-152](), [src/file.rs:154-190]()

## PCAPng Format Support

PCAPng provides richer metadata support through structured blocks:

### PCAPng Block Processing

```mermaid
graph TD
    subgraph "PCAPng File Blocks"
        SHB["SectionHeaderBlock<br/>UserApplication: 'Packetry'<br/>OS, Hardware, Comment"]
        IDB["InterfaceDescriptionBlock<br/>linktype: USB_2_0_*<br/>snaplen, options"]
        EPB["EnhancedPacketBlock<br/>interface_id: 0<br/>timestamp, data"]
        ISB["InterfaceStatisticsBlock<br/>start_time, end_time<br/>dropped packets"]
    end
    
    subgraph "Loader Processing"
        PNGL["PcapNgLoader.next()"]
        MD1["LoaderItem::Metadata<br/>(application info)"]
        MD2["LoaderItem::Metadata<br/>(interface info)"]
        PKT["LoaderItem::Packet<br/>(packet data)"]
        MD3["LoaderItem::Metadata<br/>(statistics)"]
    end
    
    subgraph "Metadata Extraction"
        CM["CaptureMetadata<br/>application, os, hardware<br/>iface_speed, iface_desc<br/>start_time, end_time"]
    end
    
    SHB --> PNGL
    IDB --> PNGL  
    EPB --> PNGL
    ISB --> PNGL
    
    PNGL --> MD1
    PNGL --> MD2
    PNGL --> PKT
    PNGL --> MD3
    
    MD1 --> CM
    MD2 --> CM
    MD3 --> CM
```

### Speed Detection

The PCAPng loader automatically detects USB interface speed from the link type:

| Link Type | USB Speed | Detected Speed |
|-----------|-----------|----------------|
| `USB_2_0` | Generic | Auto |
| `USB_2_0_LOW_SPEED` | 1.5 Mbps | Low |
| `USB_2_0_FULL_SPEED` | 12 Mbps | Full |  
| `USB_2_0_HIGH_SPEED` | 480 Mbps | High |

Sources: [src/file.rs:287-311](), [src/file.rs:351-359]()

### Metadata Preservation

The PCAPng saver preserves comprehensive metadata through structured options:

```rust
// Section header options
SectionHeaderOption::UserApplication("Packetry {version}")
SectionHeaderOption::OS(std::env::consts::OS)
SectionHeaderOption::Hardware(std::env::consts::ARCH)

// Interface description options  
InterfaceDescriptionOption::IfTsResol(9)  // Nanosecond resolution
InterfaceDescriptionOption::IfSpeed(speed_bps)
InterfaceDescriptionOption::IfDescription(desc)
```

Sources: [src/file.rs:409-441](), [src/file.rs:379-403]()

## Data Processing Pipeline

### File to Database Integration

```mermaid
graph LR
    subgraph "File Input"
        FILE["USB Capture File<br/>.pcap / .pcapng"]
        LOADER["GenericLoader<br/>implementation"]
    end
    
    subgraph "Processing Pipeline"
        LI["LoaderItem<br/>enumeration"]
        GP["GenericPacket<br/>interface"]
        META["CaptureMetadata<br/>extraction"]
    end
    
    subgraph "Database Integration"
        CW["CaptureWriter<br/>(database)"]
        DB["Database Storage<br/>indexed streams"]
        CR["CaptureReader<br/>(queries)"]
    end
    
    subgraph "Output"
        UI["User Interface<br/>traffic views"]
        EXPORT["File Export<br/>GenericSaver"]
    end
    
    FILE --> LOADER
    LOADER --> LI
    LI --> GP
    LI --> META
    GP --> CW
    META --> CW
    CW --> DB
    DB --> CR
    CR --> UI
    CR --> EXPORT
```

The file I/O system integrates with Packetry's core components through:

1. **Metadata Flow**: `CaptureMetadata` objects flow from loaders to the capture system
2. **Packet Processing**: Raw packet bytes are processed by the USB decoder
3. **Database Storage**: Loaded packets are stored in the database's indexed streams
4. **Export Capability**: Database contents can be exported back to files via savers

Sources: [src/file.rs:34-36](), [src/capture.rs]() reference in imports

## Error Handling and Robustness

The file I/O system provides comprehensive error handling:

- **Format Validation**: Unsupported link types and multiple sections/interfaces trigger errors
- **Graceful Degradation**: Unknown blocks are ignored rather than causing failures
- **Progress Tracking**: Byte counts enable progress reporting for large files
- **Resource Management**: Buffered I/O with proper cleanup via `close()` methods

Common error scenarios include:
- Unsupported link types (non-USB captures)
- Corrupted packet headers
- Multiple sections in PCAPng files (not supported)
- Multiple interfaces (not supported)

Sources: [src/file.rs:125-129](), [src/file.rs:284-286](), [src/file.rs:290-294]()

---

