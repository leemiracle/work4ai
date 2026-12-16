<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/cynthion.rs](src/backend/cynthion.rs)
- [src/backend/ice40usbtrace.rs](src/backend/ice40usbtrace.rs)
- [src/backend/mod.rs](src/backend/mod.rs)
- [src/backend/transfer_queue.rs](src/backend/transfer_queue.rs)
- [src/capture.rs](src/capture.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/item.rs](src/item.rs)
- [src/testing.rs](src/testing.rs)
- [src/ui/device.rs](src/ui/device.rs)
- [src/ui/mod.rs](src/ui/mod.rs)
- [src/usb.rs](src/usb.rs)

</details>



This document provides detailed documentation of Packetry's main subsystems and their responsibilities. It covers the core analysis engine, data management systems, hardware abstraction layer, and user interface components that work together to capture, decode, and analyze USB 2.0 protocol traffic.

For information about file formats and data import/export, see [File Formats and I/O](#5). For USB protocol analysis details, see [USB Protocol Analysis](#6). For development and testing workflows, see [Development Guide](#7).

## System Architecture Overview

Packetry is built around five core subsystems that work together to provide USB protocol analysis capabilities:

### Core Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UIController["ui::UserInterface"]
        TrafficModel["ui::model::TrafficModel"]
        DeviceModel["ui::model::DeviceModel"]
        ItemWidget["ui::item_widget::ItemWidget"]
    end
    
    subgraph "Core Analysis Engine"
        CaptureWriter["capture::CaptureWriter"]
        CaptureReader["capture::CaptureReader"]
        Decoder["decoder::Decoder"]
        DeviceData["capture::DeviceData"]
    end
    
    subgraph "Hardware Abstraction"
        BackendHandle["backend::BackendHandle"]
        CynthionHandle["backend::cynthion::CynthionHandle"]
        Ice40Handle["backend::ice40usbtrace::Ice40UsbtraceHandle"]
        TransferQueue["backend::transfer_queue::TransferQueue"]
    end
    
    subgraph "Protocol Layer"
        USBDefinitions["usb::*"]
        PacketValidation["usb::validate_packet"]
        DescriptorTypes["usb::DeviceDescriptor"]
    end
    
    subgraph "Storage System"
        CompactIndex["database::CompactIndex"]
        DataStream["database::DataStream"]
        CounterSet["database::CounterSet"]
    end
    
    UIController --> CaptureReader
    TrafficModel --> CaptureReader
    DeviceModel --> CaptureReader
    
    CaptureWriter --> CompactIndex
    CaptureWriter --> DataStream
    CaptureReader --> CompactIndex
    CaptureReader --> DataStream
    
    Decoder --> CaptureWriter
    Decoder --> USBDefinitions
    Decoder --> PacketValidation
    
    BackendHandle --> TransferQueue
    CynthionHandle --> BackendHandle
    Ice40Handle --> BackendHandle
    
    TransferQueue --> Decoder
    USBDefinitions --> DescriptorTypes
```

Sources: [src/capture.rs:1-188](), [src/decoder.rs:1-50](), [src/ui/mod.rs:1-150](), [src/backend/mod.rs:1-50](), [src/usb.rs:1-100]()

## Capture System

The capture system manages all USB traffic data through a sophisticated database of indexes and streams. It provides both write and read access to captured packets, transactions, and USB device information.

### Capture Data Flow

```mermaid
graph LR
    subgraph "Data Ingestion"
        RawPackets["Raw USB Packets"]
        PacketData["packet_data: DataWriter<u8>"]
        PacketIndex["packet_index: CompactWriter<PacketId>"]
        PacketTimes["packet_times: CompactWriter<Timestamp>"]
    end
    
    subgraph "Transaction Analysis"
        TransactionIndex["transaction_index: CompactWriter<TransactionId>"]
        GroupIndex["group_index: DataWriter<GroupIndexEntry>"]
        ItemIndex["item_index: CompactWriter<TrafficItemId>"]
    end
    
    subgraph "Device Information"
        Devices["devices: DataWriter<Device>"]
        Endpoints["endpoints: DataWriter<Endpoint>"]
        DeviceDataMap["device_data: VecMap<DeviceId, DeviceData>"]
    end
    
    subgraph "Endpoint Traffic"
        EndpointWriters["endpoint_writers: VecMap<EndpointId, EndpointWriter>"]
        EndpointReaders["endpoint_readers: VecMap<EndpointId, EndpointReader>"]
    end
    
    RawPackets --> PacketData
    PacketData --> PacketIndex
    PacketIndex --> PacketTimes
    
    PacketTimes --> TransactionIndex
    TransactionIndex --> GroupIndex
    GroupIndex --> ItemIndex
    
    ItemIndex --> Devices
    Devices --> Endpoints
    Endpoints --> DeviceDataMap
    
    DeviceDataMap --> EndpointWriters
    EndpointWriters --> EndpointReaders
```

Sources: [src/capture.rs:84-120](), [src/capture.rs:190-256]()

### Core Capture Classes

The capture system centers around `CaptureWriter` and `CaptureReader` classes that provide write and read access to the capture database:

| Class | Purpose | Key Members |
|-------|---------|-------------|
| `CaptureWriter` | Unique write access to capture data | `packet_data`, `packet_index`, `transaction_index`, `devices`, `endpoints` |
| `CaptureReader` | Cloneable read access to capture data | Same streams as writer but read-only |
| `CaptureShared` | State shared between readers/writers | `metadata`, `device_data`, `endpoint_index`, `complete` flag |
| `EndpointWriter` | Write access to per-endpoint data | `transaction_ids`, `group_index`, `data_transactions` |
| `EndpointReader` | Read access to per-endpoint data | Same streams as endpoint writer but read-only |

The system uses a sophisticated indexing scheme with these key data types:

- `PacketId` - References individual packets in the packet data stream
- `TransactionId` - References USB transactions (groups of related packets)  
- `GroupId` - References transaction groups (transfers, control requests, etc.)
- `TrafficItemId` - References top-level items shown in the UI
- `EndpointId` - References USB endpoints on devices

Sources: [src/capture.rs:259-271](), [src/capture.rs:75-120]()

### Device Data Management

The capture system maintains detailed information about each USB device discovered during capture:

```mermaid
graph TB
    subgraph "Device Hierarchy"
        Device["Device"]
        DeviceDescriptor["DeviceDescriptor"]
        Configuration["Configuration"] 
        Interface["Interface"]
        Endpoint["Endpoint"]
    end
    
    subgraph "DeviceData Contents"
        DeviceDesc["device_descriptor: DeviceDescriptor"]
        Configurations["configurations: VecMap<ConfigNum, Configuration>"]
        ConfigNumber["config_number: ConfigNum"] 
        InterfaceSettings["interface_settings: VecMap<InterfaceNum, InterfaceAlt>"]
        EndpointDetails["endpoint_details: VecMap<EndpointAddr, EndpointDetails>"]
        StringDescriptors["strings: VecMap<StringId, UTF16ByteVec>"]
    end
    
    Device --> DeviceDescriptor
    Device --> Configuration
    Configuration --> Interface  
    Interface --> Endpoint
    
    DeviceDesc --> Configurations
    Configurations --> ConfigNumber
    ConfigNumber --> InterfaceSettings
    InterfaceSettings --> EndpointDetails
    EndpointDetails --> StringDescriptors
```

Sources: [src/capture.rs:361-443](), [src/capture.rs:566-632]()

## USB Protocol Decoder

The `Decoder` class processes incoming USB packets and populates the capture database. It maintains transaction state, groups related packets, and extracts USB descriptor information.

### Decoder Architecture

```mermaid
graph TB
    subgraph "Decoder State"
        TransactionState["transaction_state: Option<TransactionState>"]
        EndpointData["endpoint_data: VecMap<EndpointId, EndpointData>"]
        DeviceIndex["device_index: VecMap<DeviceAddr, DeviceId>"]
    end
    
    subgraph "Packet Processing Pipeline"
        RawPacket["handle_raw_packet()"]
        TransactionUpdate["transaction_update()"]
        PacketValidation["usb::validate_packet()"]
        GroupUpdate["group_update()"]
    end
    
    subgraph "State Management"
        TransactionStart["transaction_start()"]
        TransactionEnd["transaction_end()"]
        GroupEarlyStart["group_early_start()"]
        AddEndpoint["add_endpoint()"]
    end
    
    RawPacket --> TransactionUpdate
    TransactionUpdate --> PacketValidation
    PacketValidation --> GroupUpdate
    
    GroupUpdate --> TransactionStart
    GroupUpdate --> TransactionEnd
    TransactionStart --> GroupEarlyStart
    GroupEarlyStart --> AddEndpoint
    
    TransactionState --> TransactionUpdate
    EndpointData --> GroupUpdate
    DeviceIndex --> AddEndpoint
```

Sources: [src/decoder.rs:499-558](), [src/decoder.rs:580-642]()

### Transaction State Machine

The decoder implements a sophisticated state machine to track USB transaction progress:

| Transaction Status | Description | Next Actions |
|-------------------|-------------|--------------|
| `New` | Start of new transaction | Create `TransactionState`, begin group processing |
| `Continue` | Transaction in progress | Append packet, update payload |
| `Done` | Transaction completed successfully | End transaction, finalize group |
| `Retry` | Transaction needs retry | Continue group, await next attempt |
| `Fail` | Transaction failed | End transaction, mark as failed |
| `Ambiguous` | Uncertain transaction state | Continue monitoring |
| `Invalid` | Invalid packet sequence | Create malformed transaction |

The decoder handles different transaction styles including simple transactions and split transactions for USB 2.0 hubs.

Sources: [src/decoder.rs:81-272](), [src/decoder.rs:48-57]()

## Hardware Backend Abstraction

The backend system provides a unified interface for different USB capture hardware devices through the `BackendHandle` trait.

### Backend Architecture

```mermaid
graph TB
    subgraph "Backend Interface"
        BackendHandle["trait BackendHandle"]
        BackendDevice["trait BackendDevice"]
        ScanDevices["backend::scan()"]
    end
    
    subgraph "Cynthion Implementation"
        CynthionDevice["cynthion::CynthionDevice"]
        CynthionHandle["cynthion::CynthionHandle"]
        CynthionStream["cynthion::CynthionStream"]
    end
    
    subgraph "iCE40 Implementation"  
        Ice40Device["ice40usbtrace::Ice40UsbtraceDevice"]
        Ice40Handle["ice40usbtrace::Ice40UsbtraceHandle"]
        Ice40Stream["ice40usbtrace::Ice40UsbtraceStream"]
    end
    
    subgraph "Transfer Management"
        TransferQueue["transfer_queue::TransferQueue"]
        PacketIterator["trait PacketIterator"]
        TimestampedPacket["TimestampedPacket"]
    end
    
    ScanDevices --> BackendDevice
    BackendDevice --> BackendHandle
    
    CynthionDevice --> CynthionHandle
    CynthionHandle --> CynthionStream
    
    Ice40Device --> Ice40Handle
    Ice40Handle --> Ice40Stream
    
    BackendHandle --> TransferQueue
    TransferQueue --> PacketIterator
    PacketIterator --> TimestampedPacket
```

Sources: [src/backend/mod.rs:63-166](), [src/backend/cynthion.rs:82-124](), [src/backend/ice40usbtrace.rs:53-93]()

### Backend Interface Methods

The `BackendHandle` trait defines a comprehensive interface for capture devices:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `supported_speeds()` | Get supported USB speeds | `&[Speed]` |
| `metadata()` | Get capture device metadata | `&CaptureMetadata` |
| `power_sources()` | Get available power sources | `Option<&[&str]>` |
| `power_config()` | Get current power configuration | `Option<PowerConfig>` |
| `begin_capture()` | Start USB capture | `Result<TransferQueue, Error>` |
| `end_capture()` | Stop USB capture | `Result<(), Error>` |
| `timestamped_packets()` | Create packet iterator | `Box<dyn PacketIterator>` |

Each backend implementation handles device-specific details like USB control requests, data format parsing, and timestamp conversion.

Sources: [src/backend/mod.rs:98-165](), [src/backend/cynthion.rs:278-343]()

## User Interface System

The UI system provides GTK4-based views for analyzing captured USB traffic and device information.

### UI Component Structure

```mermaid
graph TB
    subgraph "Main UI Controller"
        UserInterface["ui::UserInterface"]
        PacketryWindow["ui::window::PacketryWindow"]
        DeviceSelector["ui::device::DeviceSelector"]
    end
    
    subgraph "Data Models"
        TrafficModel["ui::model::TrafficModel"]
        DeviceModel["ui::model::DeviceModel"] 
        GenericModel["ui::model::GenericModel<Item, ViewMode>"]
    end
    
    subgraph "View Components"
        ColumnView["gtk::ColumnView"]
        ItemWidget["ui::item_widget::ItemWidget"]
        TrafficRowData["ui::row_data::TrafficRowData"]
        DeviceRowData["ui::row_data::DeviceRowData"]
    end
    
    subgraph "Item Sources"
        TrafficItem["item::TrafficItem"]
        DeviceItem["item::DeviceItem"]
        ItemSource["trait ItemSource<Item, ViewMode>"]
    end
    
    UserInterface --> TrafficModel
    UserInterface --> DeviceModel
    PacketryWindow --> DeviceSelector
    
    TrafficModel --> GenericModel
    DeviceModel --> GenericModel
    
    GenericModel --> ColumnView
    ColumnView --> ItemWidget
    ItemWidget --> TrafficRowData
    ItemWidget --> DeviceRowData
    
    TrafficRowData --> TrafficItem
    DeviceRowData --> DeviceItem
    TrafficItem --> ItemSource
    DeviceItem --> ItemSource
```

Sources: [src/ui/mod.rs:170-199](), [src/ui/model.rs:1-50](), [src/item.rs:28-67]()

### Traffic View Modes

The UI supports three different modes for viewing captured traffic:

| View Mode | Description | Item Type | Hierarchy |
|-----------|-------------|-----------|-----------|
| `Hierarchical` | Groups transactions by transfer | `TransactionGroup` | Groups → Transactions → Packets |
| `Transactions` | Flat list of all transactions | `Transaction` | Transactions → Packets |
| `Packets` | Flat list of all packets | `Packet` | Packets only |

Each view mode provides different perspectives on the same underlying capture data, allowing users to analyze traffic at different levels of detail.

Sources: [src/item.rs:124-161](), [src/ui/mod.rs:138-139]()

## Database and Storage Primitives

The storage system provides efficient data structures for handling large volumes of USB capture data through compressed indexes and append-only streams.

### Storage Architecture

```mermaid
graph TB
    subgraph "Core Primitives"
        CounterSet["database::CounterSet"]
        Counter["database::Counter"]
        Snapshot["database::Snapshot"]
    end
    
    subgraph "Compact Indexes"
        CompactWriter["database::CompactWriter<K, V>"]
        CompactReader["database::CompactReader<K, V>"]
        CompactSnapshot["database::CompactSnapshot<K, V>"]
    end
    
    subgraph "Data Streams"
        DataWriter["database::DataWriter<T>"]
        DataReader["database::DataReader<T>"]
        DataSnapshot["database::DataSnapshot<T>"]
    end
    
    subgraph "Single Writer RCU"
        SingleWriterRcu["util::rcu::SingleWriterRcu<T>"]
        ArcSwap["arc_swap::ArcSwap<T>"]
    end
    
    CounterSet --> Counter
    Counter --> Snapshot
    
    Snapshot --> CompactSnapshot
    Snapshot --> DataSnapshot
    
    CompactWriter --> CompactReader
    CompactReader --> CompactSnapshot
    
    DataWriter --> DataReader
    DataReader --> DataSnapshot
    
    SingleWriterRcu --> ArcSwap
    ArcSwap --> CompactReader
    ArcSwap --> DataReader
```

Sources: [src/database/mod.rs:1-50](), [src/util/rcu.rs:1-30]()

The storage system uses several key design patterns:

- **Append-only streams** for packet data and device descriptors
- **Compressed indexes** for efficient lookups by ID
- **Single-writer, multiple-reader** concurrency using RCU
- **Atomic snapshots** for consistent reads across multiple data structures
- **Memory-mapped blocks** for handling large datasets

This architecture allows Packetry to efficiently handle captures containing millions of packets while providing fast random access and consistent views for the UI.

Sources: [src/capture.rs:15-42](), [src/database/compact_index.rs:1-50](), [src/database/data_stream.rs:1-50]()

---

