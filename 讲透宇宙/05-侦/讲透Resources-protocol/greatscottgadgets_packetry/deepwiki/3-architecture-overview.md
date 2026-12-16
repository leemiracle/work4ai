<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 3 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/backend/cynthion.rs](src/backend/cynthion.rs)
- [src/backend/ice40usbtrace.rs](src/backend/ice40usbtrace.rs)
- [src/backend/mod.rs](src/backend/mod.rs)
- [src/backend/transfer_queue.rs](src/backend/transfer_queue.rs)
- [src/capture.rs](src/capture.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/main.rs](src/main.rs)
- [src/ui/device.rs](src/ui/device.rs)
- [src/usb.rs](src/usb.rs)

</details>



This document provides a high-level overview of Packetry's system architecture, covering the major components and their relationships. It focuses on how data flows through the system from USB hardware to the user interface, and how the various subsystems interact.

For detailed information about specific subsystems, see: [Core Components](#4), [USB Protocol Analysis](#6), and [Hardware Backend Abstraction](#4.2).

## System Purpose and Design

Packetry is a USB 2.0 protocol analysis application built around a multi-threaded architecture that captures, decodes, and displays USB traffic in real-time. The system is designed to support multiple USB analyzer hardware devices through a pluggable backend system, with efficient storage and fast UI updates.

## High-Level System Architecture

The following diagram shows the major architectural layers and their relationships:

```mermaid
graph TB
    subgraph "Application Layer"
        Main["main.rs<br/>GTK4 Application"]
        CLI["cli.rs<br/>Command Line Interface"]
    end
    
    subgraph "User Interface Layer"
        UI["ui/mod.rs<br/>UI Controller"]
        DeviceSelector["ui/device.rs<br/>Device Selection"]
        Views["Traffic Views<br/>Data Display"]
    end
    
    subgraph "Core Analysis Engine"
        Decoder["decoder.rs<br/>USB Protocol Decoder"]
        Capture["capture.rs<br/>CaptureWriter/CaptureReader"]
        USBDefs["usb.rs<br/>USB Protocol Definitions"]
    end
    
    subgraph "Backend Abstraction"
        BackendAPI["backend/mod.rs<br/>BackendHandle trait"]
        Cynthion["backend/cynthion.rs<br/>Cynthion Support"]
        Ice40["backend/ice40usbtrace.rs<br/>iCE40 Support"]
        TransferQueue["backend/transfer_queue.rs<br/>USB Transfer Management"]
    end
    
    subgraph "Storage Layer"
        Database["database/*<br/>Storage Primitives"]
        FileIO["file.rs<br/>PCAP Import/Export"]
    end
    
    subgraph "Hardware"
        CynthionHW["Cynthion Device"]
        Ice40HW["iCE40-usbtrace Device"] 
        USBTarget["Target USB Traffic"]
    end
    
    Main --> UI
    CLI --> Main
    UI --> DeviceSelector
    UI --> Views
    UI --> Capture
    DeviceSelector --> BackendAPI
    Decoder --> Capture
    Decoder --> USBDefs
    Capture --> Database
    BackendAPI --> Cynthion
    BackendAPI --> Ice40
    BackendAPI --> TransferQueue
    Cynthion --> CynthionHW
    Ice40 --> Ice40HW
    CynthionHW --> USBTarget
    Ice40HW --> USBTarget
    FileIO --> Database
    Views --> Capture
```

Sources: [src/main.rs:1-147](), [src/capture.rs:1-100](), [src/decoder.rs:1-50](), [src/backend/mod.rs:1-50](), [src/ui/device.rs:1-50]()

## Core Data Flow Pipeline

The data flow through Packetry follows a clear pipeline from hardware capture to user display:

```mermaid
graph LR
    subgraph "Hardware Layer"
        USB["USB Target Traffic"]
        Analyzer["USB Analyzer<br/>(Cynthion/iCE40)"]
    end
    
    subgraph "Capture Pipeline"
        Backend["BackendHandle<br/>begin_capture()"]
        Queue["TransferQueue<br/>USB Buffer Management"]
        Stream["PacketIterator<br/>timestamped_packets()"]
    end
    
    subgraph "Processing Engine"
        Decoder["Decoder<br/>handle_raw_packet()"]
        Writer["CaptureWriter<br/>Database Storage"]
    end
    
    subgraph "Data Access"
        Reader["CaptureReader<br/>Data Queries"]
        Snapshot["CaptureSnapshot<br/>Consistent Reads"]
    end
    
    subgraph "User Interface"
        Models["GTK TreeModels"]
        Views["Traffic Views"]
        Details["Detail Panes"]
    end
    
    USB --> Analyzer
    Analyzer --> Backend
    Backend --> Queue
    Queue --> Stream
    Stream --> Decoder
    Decoder --> Writer
    Writer --> Reader
    Reader --> Snapshot
    Snapshot --> Models
    Models --> Views
    Views --> Details
```

Sources: [src/backend/mod.rs:176-250](), [src/decoder.rs:560-580](), [src/capture.rs:122-188](), [src/backend/transfer_queue.rs:32-83]()

## Backend Hardware Abstraction

Packetry supports multiple USB analyzer hardware devices through a trait-based backend system:

```mermaid
graph TB
    subgraph "Backend Trait System"
        BackendDevice["BackendDevice trait<br/>open_as_generic()"]
        BackendHandle["BackendHandle trait<br/>Lifecycle Management"]
    end
    
    subgraph "Device Implementations"
        CynthionDevice["CynthionDevice"]
        Ice40Device["Ice40UsbtraceDevice"]
        CynthionHandle["CynthionHandle"]
        Ice40Handle["Ice40UsbtraceHandle"]
    end
    
    subgraph "Common Operations"
        BeginCapture["begin_capture()<br/>Start USB transfers"]
        EndCapture["end_capture()<br/>Stop capture"]
        PacketIterator["timestamped_packets()<br/>Parse raw data"]
        PowerControl["Power Configuration<br/>Optional feature"]
    end
    
    subgraph "Hardware Specifics"
        CynthionProto["Cynthion Protocol<br/>60MHz timestamps"]
        Ice40Proto["iCE40 Protocol<br/>24MHz timestamps"]
        SpeedSupport["Speed Support<br/>Auto/High/Full/Low vs Full-only"]
    end
    
    BackendDevice --> CynthionDevice
    BackendDevice --> Ice40Device
    CynthionDevice --> CynthionHandle
    Ice40Device --> Ice40Handle
    BackendHandle --> BeginCapture
    BackendHandle --> EndCapture
    BackendHandle --> PacketIterator
    BackendHandle --> PowerControl
    CynthionHandle --> CynthionProto
    Ice40Handle --> Ice40Proto
    CynthionHandle --> SpeedSupport
    Ice40Handle --> SpeedSupport
```

Sources: [src/backend/mod.rs:64-166](), [src/backend/cynthion.rs:82-344](), [src/backend/ice40usbtrace.rs:53-168]()

## Capture Database Architecture

The capture system uses a custom database design optimized for USB protocol analysis:

```mermaid
graph TB
    subgraph "Writer Interface"
        CaptureWriter["CaptureWriter<br/>Unique write access"]
        EndpointWriter["EndpointWriter<br/>Per-endpoint data"]
    end
    
    subgraph "Reader Interface" 
        CaptureReader["CaptureReader<br/>Cloneable read access"]
        EndpointReader["EndpointReader<br/>Per-endpoint queries"]
        CaptureSnapshot["CaptureSnapshot<br/>Consistent snapshots"]
    end
    
    subgraph "Storage Primitives"
        DataStream["DataStream<br/>Append-only data"]
        CompactIndex["CompactIndex<br/>Compressed indices"]
        CounterSet["CounterSet<br/>Length tracking"]
    end
    
    subgraph "Shared State"
        CaptureShared["CaptureShared<br/>Device metadata"]
        EndpointShared["EndpointShared<br/>Endpoint state"]
        ArcSwap["ArcSwap<br/>Lock-free updates"]
    end
    
    subgraph "Data Types"
        PacketData["packet_data<br/>Raw packet bytes"]
        PacketIndex["packet_index<br/>Packet boundaries"]
        TransactionIndex["transaction_index<br/>Transaction grouping"]
        DeviceData["Device descriptors<br/>Configuration state"]
    end
    
    CaptureWriter --> EndpointWriter
    CaptureReader --> EndpointReader
    CaptureReader --> CaptureSnapshot
    
    CaptureWriter --> DataStream
    CaptureWriter --> CompactIndex
    EndpointWriter --> DataStream
    EndpointWriter --> CompactIndex
    
    CaptureWriter --> CaptureShared
    EndpointWriter --> EndpointShared
    CaptureShared --> ArcSwap
    
    DataStream --> PacketData
    CompactIndex --> PacketIndex
    CompactIndex --> TransactionIndex
    CaptureShared --> DeviceData
    
    CounterSet --> DataStream
    CounterSet --> CompactIndex
```

Sources: [src/capture.rs:75-188](), [src/capture.rs:190-257](), [src/database/mod.rs]() (referenced), [src/capture.rs:870-907]()

## USB Protocol Decoder Architecture

The decoder processes raw USB packets into structured protocol data:

```mermaid
graph LR
    subgraph "Input Processing"
        RawPacket["Raw USB Packets<br/>handle_raw_packet()"]
        ValidatePacket["validate_packet()<br/>CRC validation"]
        PacketFields["PacketFields<br/>PID extraction"]
    end
    
    subgraph "Transaction State Machine"
        TransactionState["TransactionState<br/>Current transaction"]
        TransactionStatus["transaction_status()<br/>State transitions"]
        TransactionStyle["TransactionStyle<br/>Simple/Split"]
    end
    
    subgraph "Endpoint Processing"
        EndpointData["EndpointData<br/>Per-endpoint state"]
        GroupState["GroupState<br/>Transfer grouping"]
        GroupStatus["group_status()<br/>Transfer logic"]
    end
    
    subgraph "Device State"
        DeviceData["DeviceData<br/>USB descriptors"]
        DeviceAddr["Device addressing"]
        EndpointDetails["Endpoint types<br/>Configuration"]
    end
    
    subgraph "Output Storage"
        CaptureWriter["CaptureWriter<br/>Database storage"]
        Transactions["Transaction records"]
        Groups["Transfer groups"]
        Metadata["Device metadata"]
    end
    
    RawPacket --> ValidatePacket
    ValidatePacket --> PacketFields
    PacketFields --> TransactionState
    TransactionState --> TransactionStatus
    TransactionStatus --> EndpointData
    EndpointData --> GroupState
    GroupState --> GroupStatus
    GroupStatus --> DeviceData
    DeviceData --> EndpointDetails
    EndpointData --> CaptureWriter
    TransactionState --> Transactions
    GroupState --> Groups
    DeviceData --> Metadata
```

Sources: [src/decoder.rs:560-642](), [src/decoder.rs:97-240](), [src/decoder.rs:281-496](), [src/usb.rs:105-156](), [src/capture.rs:361-564]()

## Threading and Concurrency Model

Packetry uses a multi-threaded architecture to handle real-time capture and UI responsiveness:

```mermaid
graph TB
    subgraph "Main UI Thread"
        GTKMain["GTK Main Loop"]
        UIUpdates["UI Updates"]
        UserInput["User Input"]
    end
    
    subgraph "Capture Worker Thread"
        CaptureLoop["run_capture()<br/>Capture lifecycle"]
        BeginCapture["begin_capture()<br/>Start transfers"]
        EndCapture["end_capture()<br/>Stop transfers"]
    end
    
    subgraph "Transfer Queue Thread"
        TransferQueue["TransferQueue.process()<br/>USB transfer management"]
        USBCallbacks["USB completion callbacks"]
        BufferManagement["Buffer reuse"]
    end
    
    subgraph "Decoder Thread"
        PacketIterator["PacketIterator<br/>Parse raw data"]
        DecoderEngine["Decoder.handle_raw_packet()"]
        DatabaseWrites["CaptureWriter updates"]
    end
    
    subgraph "Inter-thread Communication"
        DataChannel["mpsc::channel<br/>Raw USB data"]
        ReuseChannel["mpsc::channel<br/>Buffer reuse"]
        StopSignal["oneshot::channel<br/>Stop coordination"]
        SharedState["ArcSwap<br/>Lock-free reads"]
    end
    
    GTKMain --> UserInput
    UserInput --> CaptureLoop
    CaptureLoop --> BeginCapture
    BeginCapture --> TransferQueue
    TransferQueue --> USBCallbacks
    TransferQueue --> DataChannel
    DataChannel --> PacketIterator
    PacketIterator --> DecoderEngine
    DecoderEngine --> DatabaseWrites
    DatabaseWrites --> SharedState
    SharedState --> UIUpdates
    UIUpdates --> GTKMain
    
    USBCallbacks --> ReuseChannel
    ReuseChannel --> TransferQueue
    UserInput --> StopSignal
    StopSignal --> CaptureLoop
    CaptureLoop --> EndCapture
```

Sources: [src/backend/mod.rs:176-250](), [src/backend/transfer_queue.rs:32-83](), [src/capture.rs:75-82](), [src/main.rs:134-146]()

---

