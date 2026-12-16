# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [screenshot.png](screenshot.png)
- [src/main.rs](src/main.rs)
- [wix/manual-licenses/LICENSE-dark-light-1.1.1.txt](wix/manual-licenses/LICENSE-dark-light-1.1.1.txt)
- [wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt](wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt)
- [wix/rust_licenses.py](wix/rust_licenses.py)

</details>



## Purpose and Scope

Packetry is a USB 2.0 protocol analysis application designed to capture, decode, and analyze USB traffic using specialized hardware analyzers. The primary purpose is to provide developers and engineers with comprehensive tools for debugging USB communications, understanding device behavior, and analyzing protocol compliance.

This document covers the overall system architecture, core components, and data flow of Packetry. For specific implementation details of individual subsystems, see [Core Components](#4). For information about supported file formats and data import/export, see [File Formats and I/O](#5). For USB protocol-specific analysis features, see [USB Protocol Analysis](#6).

## Core Functionality

Packetry provides three primary modes of operation:

- **Live Capture**: Real-time USB traffic analysis using hardware backends like Cynthion or iCE40-usbtrace
- **File Analysis**: Loading and analyzing previously captured USB traffic from PCAP/PCAPng files  
- **Hardware Testing**: Automated validation of connected USB analyzer hardware

The application presents captured data through multiple views including hierarchical traffic organization, transaction-level analysis, packet-level inspection, and USB device enumeration details.

Sources: [src/main.rs:55-146](), [Cargo.toml:1-15](), [README.md:1-15]()

## Application Architecture

### High-Level System Structure

```mermaid
graph TB
    subgraph "Application Layer"
        main["main.rs<br/>Application Entry"]
        cli["cli.rs<br/>CLI Wrapper"]
    end
    
    subgraph "User Interface Layer"
        ui_mod["ui/mod.rs<br/>UI Controller"]
        ui_window["ui/window.rs<br/>Main Window"]
        ui_models["ui/model.rs<br/>Data Models"]
    end
    
    subgraph "Core Analysis Engine"
        capture["capture.rs<br/>CaptureWriter/Reader"]
        decoder["decoder.rs<br/>USB Protocol Analysis"]
        usb["usb.rs<br/>USB Standards & Descriptors"]
        item["item.rs<br/>Traffic Data Items"]
    end
    
    subgraph "Hardware Backends"
        backend_mod["backend/mod.rs<br/>Device Abstraction"]
        cynthion["backend/cynthion.rs<br/>Cynthion Support"]
        ice40["backend/ice40usbtrace.rs<br/>iCE40 Support"]
    end
    
    subgraph "Storage Layer"
        database["database/mod.rs<br/>Storage Primitives"]
        file_io["file.rs<br/>PCAP I/O Operations"]
    end
    
    main --> ui_mod
    main --> cli
    ui_mod --> ui_window
    ui_mod --> ui_models
    capture --> decoder
    decoder --> usb
    decoder --> item
    ui_mod --> capture
    capture --> database
    backend_mod --> cynthion
    backend_mod --> ice40
    decoder --> backend_mod
    ui_mod --> file_io
    file_io --> database
```

Sources: [src/main.rs:22-33](), [src/ui/mod.rs](), [src/capture.rs](), [src/backend/mod.rs]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Hardware Layer"
        target_host["USB Host Device"]
        target_device["USB Target Device"] 
        cynthion_hw["Cynthion Hardware"]
        ice40_hw["iCE40-usbtrace Hardware"]
    end
    
    subgraph "Backend Abstraction"
        backend_handle["Backend Handle"]
        transfer_queue["Transfer Queue"]
        packet_iterator["Packet Iterator"]
    end
    
    subgraph "Processing Pipeline"
        capture_writer["CaptureWriter"]
        decoder_engine["Decoder Engine"]
        capture_reader["CaptureReader"]
    end
    
    subgraph "Storage Systems"
        database_streams["Database Streams"]
        pcap_files["PCAP Files"]
        generic_loader["Generic Loader"]
    end
    
    subgraph "User Interface"
        traffic_views["Traffic Views"]
        device_view["Device View"]
        detail_pane["Detail Pane"]
    end
    
    target_host -.->|"USB Traffic"| target_device
    target_host --> cynthion_hw
    target_device --> cynthion_hw
    target_host --> ice40_hw
    target_device --> ice40_hw
    
    cynthion_hw --> backend_handle
    ice40_hw --> backend_handle
    backend_handle --> transfer_queue
    transfer_queue --> packet_iterator
    packet_iterator --> capture_writer
    capture_writer --> decoder_engine
    decoder_engine --> database_streams
    
    pcap_files --> generic_loader
    generic_loader --> capture_writer
    
    database_streams --> capture_reader
    capture_reader --> traffic_views
    capture_reader --> device_view
    capture_reader --> detail_pane
```

Sources: [src/backend/mod.rs](), [src/capture.rs](), [src/decoder.rs](), [src/file.rs](), [src/database/mod.rs]()

## Key Components

### USB Analysis Engine

The core analysis functionality is built around three primary components:

| Component | File | Responsibility |
|-----------|------|----------------|
| `CaptureWriter` | `src/capture.rs` | Manages live capture sessions and data ingestion |
| `CaptureReader` | `src/capture.rs` | Provides read access to captured data with atomic snapshots |
| `Decoder` | `src/decoder.rs` | Interprets USB 2.0 protocol packets into structured data |

The `decoder` module transforms raw USB packets into hierarchical data structures representing transfers, transactions, and individual packets. It handles USB device enumeration, descriptor parsing, and protocol-specific interpretation.

### Hardware Backend System

```mermaid
graph TB
    subgraph "Backend API"
        backend_trait["Backend Trait"]
        device_discovery["Device Discovery"]
        transfer_management["Transfer Management"]
    end
    
    subgraph "Cynthion Implementation"
        cynthion_backend["CynthionBackend"]
        cynthion_device["CynthionDevice"]
        usb_interface["USB Interface"]
    end
    
    subgraph "iCE40 Implementation"
        ice40_backend["Ice40UsbtraceBackend"] 
        ice40_device["Ice40UsbtraceDevice"]
        fpga_interface["FPGA Interface"]
    end
    
    backend_trait --> cynthion_backend
    backend_trait --> ice40_backend
    cynthion_backend --> cynthion_device
    ice40_backend --> ice40_device
    cynthion_device --> usb_interface
    ice40_device --> fpga_interface
```

The backend abstraction allows Packetry to support multiple USB analyzer hardware platforms through a common interface defined in `backend/mod.rs`. Each backend handles device-specific communication protocols while providing standardized packet data to the analysis engine.

Sources: [src/backend/mod.rs](), [src/backend/cynthion.rs](), [src/backend/ice40usbtrace.rs]()

### Storage and Database Layer

Packetry implements a custom database system optimized for append-only USB capture data:

- **Data Streams**: Type-safe, memory-mapped storage for large datasets
- **Compact Indexes**: Compressed indexing for efficient random access
- **Atomic Snapshots**: Consistent read operations during live capture

The storage layer supports both live capture scenarios where data is continuously appended, and file-based analysis where entire captures are loaded from PCAP format files.

Sources: [src/database/mod.rs](), [src/database/data_stream.rs](), [src/database/compact_index.rs](), [src/file.rs]()

## Hardware Integration

Packetry integrates with USB analyzer hardware through the backend abstraction layer. Currently supported analyzers include:

### Cynthion USB Analyzer
- High-speed USB 2.0 traffic capture
- Real-time packet streaming via USB interface
- Configurable capture filters and triggers

### iCE40-usbtrace FPGA Analyzer  
- FPGA-based USB protocol analysis
- Low-level signal capture capabilities
- Hardware-accelerated packet processing

The hardware testing functionality (`--test-cynthion` flag) validates analyzer connectivity and basic capture operations to ensure proper system setup.

Sources: [src/main.rs:67-69](), [src/testing.rs](), [src/backend/cynthion.rs](), [src/backend/ice40usbtrace.rs]()

## User Interface Architecture

The GTK4-based interface provides multiple perspectives on captured USB data:

- **Traffic View**: Hierarchical display of USB transfers, transactions, and packets
- **Device View**: USB device tree showing enumerated devices and their descriptors
- **Detail Pane**: Hex and parsed views of selected data items

The UI uses GTK's model-view architecture with custom tree models that efficiently handle large capture datasets through the database layer's atomic snapshot mechanism.

Sources: [src/ui/mod.rs](), [src/ui/window.rs](), [src/ui/model.rs](), [src/main.rs:35-36]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/cynthion-connections-packetry.svg](docs/images/cynthion-connections-packetry.svg)
- [docs/images/detail-pane.png](docs/images/detail-pane.png)
- [docs/images/device-pane.png](docs/images/device-pane.png)
- [docs/source/quick_start.rst](docs/source/quick_start.rst)
- [docs/source/user_interface.rst](docs/source/user_interface.rst)
- [screenshot.png](screenshot.png)
- [wix/manual-licenses/LICENSE-dark-light-1.1.1.txt](wix/manual-licenses/LICENSE-dark-light-1.1.1.txt)
- [wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt](wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt)
- [wix/rust_licenses.py](wix/rust_licenses.py)

</details>



This page guides you through installing Packetry, setting up Cynthion hardware for USB traffic capture, and performing your first live capture session. For information about Packetry's architecture and components, see [Architecture Overview](#3). For detailed UI documentation, see [User Interface System](#4.3).

## Prerequisites: Cynthion Installation

Before installing Packetry, you must install and configure Cynthion host software. Cynthion provides the hardware interface for capturing USB 2.0 traffic.

```mermaid
graph LR
    User["User"] --> Cynthion["cynthion update"]
    Cynthion --> Hardware["Cynthion Device"]
    Hardware --> Ready["Ready for Packetry"]
```

Install Cynthion host software following the [official Cynthion documentation](https://cynthion.readthedocs.io/en/latest/getting_started.html), then update your device:

```bash
cynthion update
```

Sources: [docs/source/quick_start.rst:10-14]()

## Installing Packetry

Packetry can be installed via pre-built packages or compiled from source. The application requires GTK 4 runtime libraries and, for source builds, development headers.

### Installation Methods by Platform

| Platform | Pre-built Options | Source Build Requirements |
|----------|-------------------|---------------------------|
| Linux | AppImage download | `rustc cargo build-essential libgtk-4-dev` |
| macOS | Homebrew: `brew install packetry` | `rustup` + `brew install gtk4` |
| Windows | Windows installer | vcpkg + GTK 4 libraries |

### Linux Installation

**Option 1: Pre-built AppImage**
```bash
# Download from GitHub releases
wget https://github.com/greatscottgadgets/packetry/releases/latest/packetry-x86_64.AppImage
chmod +x packetry-x86_64.AppImage
```

**Option 2: From Source**
```bash
# Install dependencies (Debian/Ubuntu)
apt install rustc cargo build-essential libgtk-4-dev git

# Clone and build
git clone https://github.com/greatscottgadgets/packetry.git
cd packetry
cargo build --release
sudo cp target/release/packetry /usr/local/bin
```

### macOS Installation

**Option 1: Homebrew**
```bash
brew install packetry
```

**Option 2: From Source**
```bash
# Install Rust and GTK 4
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
brew install gtk4

# Build Packetry
git clone https://github.com/greatscottgadgets/packetry.git
cd packetry
cargo build --release
cp target/release/packetry ~/.cargo/bin
```

### Build System Architecture

```mermaid
graph TD
    Source["Rust Source Code"] --> Cargo["cargo build --release"]
    GTK4["GTK 4 Headers"] --> Cargo
    Cargo --> Binary["target/release/packetry"]
    Binary --> Install["System PATH"]
    
    UIDefinition["src/ui/packetry.ui"] --> Cargo
    
    subgraph "Platform Dependencies"
        Linux["libgtk-4-dev"]
        macOS["brew install gtk4"]
        Windows["vcpkg GTK 4"]
    end
```

**Important:** Never use `cargo build --all-features` as debug features will interfere with normal operation.

Sources: [README.md:15-56](), [docs/source/quick_start.rst:17-162]()

## Hardware Setup

Cynthion acts as a pass-through analyzer, sitting between a USB host and device to capture traffic. The physical connections map directly to backend code components.

### Connection Diagram

```mermaid
graph LR
    TargetHost["Target Host<br/>(USB Host)"] 
    Cynthion["Cynthion Device<br/>TARGET C ← → TARGET A"]
    TargetDevice["Target Device<br/>(USB Device)"]
    AnalysisHost["Analysis Host<br/>(Running Packetry)"]
    
    TargetHost -->|"USB Cable"| Cynthion
    Cynthion -->|"USB Cable"| TargetDevice
    Cynthion -->|"CONTROL Port<br/>USB Cable"| AnalysisHost
    
    subgraph "Code Mapping"
        Backend["backend/cynthion.rs"]
        Scanner["Device Scanner"]
        Capture["capture.rs"]
    end
    
    Cynthion -.->|"Detected by"| Backend
    Backend -.->|"Enumerated by"| Scanner
    Scanner -.->|"Data flows to"| Capture
```

### Physical Connection Steps

1. **Connect Cynthion CONTROL port** to your analysis host (computer running Packetry)
2. **Connect TARGET C port** to your target host computer  
3. **Connect TARGET A port** to your target device (recommended to do this after starting capture to observe device enumeration)

**Note:** If your target host and analysis host are the same computer, be aware of [known USB issues](https://github.com/greatscottgadgets/packetry/issues/122).

Sources: [docs/source/quick_start.rst:164-176](), [docs/images/cynthion-connections-packetry.svg]()

## Basic Usage Workflow

The following diagram shows how user actions map to code components during a typical capture session:

```mermaid
graph TD
    Launch["packetry"] --> Main["main.rs"]
    Main --> Window["ui/window.rs"]
    Window --> Scanner["Device Scanner"]
    
    Scanner --> DeviceList["Device Drop-down"]
    DeviceList --> CynthionBackend["backend/cynthion.rs"]
    
    SpeedSelect["Speed Drop-down"] --> CaptureConfig["Capture Configuration"]
    CaptureButton["Capture Button"] --> CaptureWriter["CaptureWriter"]
    
    CaptureWriter --> Decoder["decoder.rs"]
    Decoder --> TrafficView["Traffic Pane"]
    Decoder --> DeviceView["Device Pane"]
    
    subgraph "UI Components"
        ActionBar["Action Bar Controls"]
        TrafficPane["Traffic Views"]
        DetailPane["Detail Pane"]
    end
    
    TrafficView --> TrafficPane
    DeviceView --> TrafficPane
```

### Launch Packetry

Start the application from command line or desktop launcher:

```bash
packetry
```

You can also load an existing capture file:
```bash
packetry capture.pcap
```

The application entry point in [main.rs]() initializes the GTK 4 interface defined in [src/ui/packetry.ui]().

### Start a Live Capture Session

1. **Scan for devices**: Click the **Scan Button** if no devices appear in the Device Drop-down
2. **Select Cynthion**: Choose "Cynthion" from the **Device Drop-down** menu  
3. **Set target speed**: Select appropriate speed from **Speed Drop-down** (try different speeds if unsure)
4. **Start capture**: Click the **Capture Button**
5. **Connect target device**: If not already connected, plug the target device into Cynthion's TARGET A port

```mermaid
graph LR
    UI["UI Actions"] --> Backend["Backend Handle"]
    Backend --> TransferQueue["Transfer Queue"] 
    TransferQueue --> PacketIterator["Packet Iterator"]
    PacketIterator --> CaptureWriter["Capture Writer"]
    CaptureWriter --> Database["Database Storage"]
    Database --> UIModels["UI Models"]
```

The capture data flows from the [backend/cynthion.rs]() through the [capture.rs]() system into [database/]() storage, then updates the traffic and device views in real-time.

Sources: [docs/source/quick_start.rst:178-194](), [docs/source/user_interface.rst:5-19]()

## Understanding the Interface

Once capturing, Packetry displays USB traffic in three main areas:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| **Action Bar** | Capture control | Device selection, speed setting, start/stop |
| **Traffic Pane** | USB data analysis | Hierarchical, Transaction, and Packet views |
| **Device Pane** | Device information | USB descriptors and enumeration details |
| **Detail Pane** | Packet inspection | Hex data and parsed protocol information |

### Traffic View Options

The Traffic Pane offers three viewing modes accessible via tabs:

- **Hierarchical View**: Groups related packets into expandable high-level events
- **Transactions View**: Shows USB transactions with guaranteed chronological order  
- **Packets View**: Displays all captured packets in raw sequence

### Device Information

The Device Pane shows USB device details discovered during enumeration. To capture complete device information, connect the target device *after* starting capture to observe the full enumeration process.

Sources: [docs/source/user_interface.rst:22-96]()

## File Operations

Packetry supports standard PCAP file formats for import and export:

- **Open**: Load existing `.pcap` files with `LINKTYPE_USB_2_0` format
- **Save**: Export captured data to `.pcap` format for sharing or later analysis

The file I/O system in [file.rs]() handles PCAP format conversion, while the [database/]() system provides efficient storage and retrieval during live capture.

Sources: [README.md:23](), [docs/source/user_interface.rst:13-14]()

## Next Steps

- **Learn the interface**: See [User Interface System](#4.3) for detailed UI documentation
- **Understand USB analysis**: See [USB Protocol Analysis](#6) for protocol interpretation  
- **Explore file formats**: See [File Formats and I/O](#5) for import/export details
- **Development setup**: See [Building and Testing](#7.1) if you want to contribute code

For troubleshooting and advanced configuration, consult the [Architecture Overview](#3) to understand how Packetry's components interact.

---

# Page: Architecture Overview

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

# Page: Core Components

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

# Page: USB Capture and Decoding System

# USB Capture and Decoding System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/capture.rs](src/capture.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/usb.rs](src/usb.rs)
- [tests/emf2022-badge/reference.txt](tests/emf2022-badge/reference.txt)
- [tests/hackrf-connect/reference.txt](tests/hackrf-connect/reference.txt)
- [tests/hackrf-restart-failure/reference.txt](tests/hackrf-restart-failure/reference.txt)
- [tests/mouse/reference.txt](tests/mouse/reference.txt)

</details>



This document covers Packetry's core capture and decoding subsystem, which is responsible for receiving raw USB 2.0 packets, parsing them according to the USB protocol specification, and storing the structured data in an efficient database format for analysis. This system transforms timestamped packet bytes into hierarchical USB traffic representations including devices, endpoints, transactions, and transfer groups.

For information about the hardware backend that feeds packets into this system, see [Hardware Backend Abstraction](#4.2). For details about the database storage primitives used by this system, see [Database and Storage Primitives](#4.4).

## Architecture Overview

The USB capture and decoding system consists of three main components working together: the packet decoder, the capture database, and the USB protocol definitions.

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input"
        RawPackets["Raw Packets<br/>(bytes + timestamp)"]
    end
    
    subgraph "Core Processing"
        Decoder["Decoder<br/>(decoder.rs)"]
        USB["USB Protocol<br/>(usb.rs)"]
    end
    
    subgraph "Storage Layer"
        Writer["CaptureWriter<br/>(capture.rs)"]
        Database["Database Streams<br/>(database/)"]
    end
    
    subgraph "Access Layer"
        Reader["CaptureReader<br/>(capture.rs)"]
        Snapshot["CaptureSnapshot<br/>(capture.rs)"]
    end
    
    subgraph "Output"
        UI["User Interface<br/>(ui/)"]
        Analysis["Analysis Tools"]
    end
    
    RawPackets --> Decoder
    Decoder --> USB
    USB --> Decoder
    Decoder --> Writer
    Writer --> Database
    Database --> Reader
    Reader --> Snapshot
    Snapshot --> UI
    Reader --> Analysis
    
    style Decoder fill:#e1f5fe
    style Writer fill:#fff3e0
    style Reader fill:#e8f5e8
```

Sources: [src/decoder.rs:1-959](), [src/capture.rs:1-2843](), [src/usb.rs:1-1707]()

### Key Components and Responsibilities

| Component | File | Primary Responsibility |
|-----------|------|----------------------|
| `Decoder` | `decoder.rs` | USB protocol analysis and state management |
| `CaptureWriter` | `capture.rs` | Write structured data to storage |
| `CaptureReader` | `capture.rs` | Read and access captured data |
| USB Protocol | `usb.rs` | Packet validation and USB standard definitions |
| Database Streams | `database/` | Efficient compressed storage |

Sources: [src/decoder.rs:499-558](), [src/capture.rs:84-101](), [src/capture.rs:103-120]()

## Packet Processing Pipeline

The system processes raw USB packets through multiple stages, building up from individual bytes to high-level USB constructs.

### Processing Stages

```mermaid
graph LR
    subgraph "Stage 1: Packet Processing"
        RawBytes["Raw Packet Bytes"]
        Validation["validate_packet()"]
        PID["PID Extraction"]
    end
    
    subgraph "Stage 2: Transaction Building"
        TxState["TransactionState"]
        TxStatus["transaction_status()"]
        TxComplete["Transaction Complete"]
    end
    
    subgraph "Stage 3: Group Formation"
        GroupState["GroupState"] 
        EndpointData["EndpointData"]
        GroupComplete["Group Complete"]
    end
    
    subgraph "Stage 4: Storage"
        PacketData["packet_data: DataWriter"]
        TxIndex["transaction_index: CompactWriter"]
        GroupIndex["group_index: DataWriter"]
    end
    
    RawBytes --> Validation
    Validation --> PID
    PID --> TxState
    TxState --> TxStatus
    TxStatus --> TxComplete
    TxComplete --> GroupState
    GroupState --> EndpointData
    EndpointData --> GroupComplete
    GroupComplete --> PacketData
    GroupComplete --> TxIndex
    GroupComplete --> GroupIndex
```

Sources: [src/usb.rs:105-156](), [src/decoder.rs:97-240](), [src/decoder.rs:599-642]()

## Core Data Structures

The capture system uses a hierarchical data model that mirrors the USB protocol structure.

### Data Hierarchy

```mermaid
graph TB
    subgraph "Device Level"
        Device["Device<br/>DeviceId, DeviceAddr"]
        DeviceData["DeviceData<br/>descriptors, configurations"]
    end
    
    subgraph "Endpoint Level"  
        Endpoint["Endpoint<br/>EndpointId, EndpointAddr"]
        EndpointReader["EndpointReader<br/>per-endpoint data"]
    end
    
    subgraph "Traffic Level"
        Group["Group<br/>GroupId, GroupContent"]
        Transaction["Transaction<br/>TransactionId, packet range"]
        Packet["Packet<br/>PacketId, byte range"]
    end
    
    subgraph "Storage Level"
        PacketData["packet_data<br/>raw bytes"]
        PacketIndex["packet_index<br/>byte positions"] 
        TxIndex["transaction_index<br/>packet ranges"]
        GroupIndex["group_index<br/>transaction ranges"]
    end
    
    Device --> DeviceData
    Device --> Endpoint
    Endpoint --> EndpointReader
    Endpoint --> Group
    Group --> Transaction
    Transaction --> Packet
    Packet --> PacketData
    Packet --> PacketIndex
    Transaction --> TxIndex
    Group --> GroupIndex
```

Sources: [src/capture.rs:275-277](), [src/capture.rs:282-287](), [src/capture.rs:634-794](), [src/capture.rs:796-814]()

### Capture Database Structure

The `CaptureWriter` and `CaptureReader` provide the main interface to the structured storage system:

```mermaid
graph TB
    subgraph "Writer Components"
        CW["CaptureWriter"]
        CounterSet["counters: CounterSet"]
        PacketDataW["packet_data: DataWriter&lt;u8&gt;"]
        PacketIndexW["packet_index: CompactWriter&lt;PacketId&gt;"]
        TxIndexW["transaction_index: CompactWriter&lt;TransactionId&gt;"]
        GroupIndexW["group_index: DataWriter&lt;GroupIndexEntry&gt;"]
    end
    
    subgraph "Reader Components" 
        CR["CaptureReader"]
        PacketDataR["packet_data: DataReader&lt;u8&gt;"]
        PacketIndexR["packet_index: CompactReader&lt;PacketId&gt;"]
        TxIndexR["transaction_index: CompactReader&lt;TransactionId&gt;"]
        GroupIndexR["group_index: DataReader&lt;GroupIndexEntry&gt;"]
    end
    
    subgraph "Shared State"
        Shared["CaptureShared"]
        Metadata["metadata: ArcSwap&lt;CaptureMetadata&gt;"]
        DeviceData["device_data: ArcSwap&lt;VecMap&gt;"]
        EndpointIndex["endpoint_index: ArcSwap&lt;VecMap&gt;"]
    end
    
    CW --> CounterSet
    CW --> PacketDataW
    CW --> PacketIndexW
    CW --> TxIndexW
    CW --> GroupIndexW
    CW --> Shared
    
    CR --> PacketDataR
    CR --> PacketIndexR
    CR --> TxIndexR
    CR --> GroupIndexR
    CR --> Shared
    
    Shared --> Metadata
    Shared --> DeviceData
    Shared --> EndpointIndex
```

Sources: [src/capture.rs:84-101](), [src/capture.rs:103-120](), [src/capture.rs:75-82]()

## Decoder State Management

The `Decoder` maintains state for ongoing USB transactions and endpoint behavior across packet boundaries.

### Transaction State Machine

```mermaid
stateDiagram-v2
    [*] --> NoTransaction
    NoTransaction --> TransactionState: "New packet (SETUP/IN/OUT/SOF/SPLIT)"
    
    state TransactionState {
        [*] --> Simple
        [*] --> Split
        
        state Simple {
            [*] --> Token: "SETUP/IN/OUT/SOF"
            Token --> Data: "DATA0/DATA1"
            Data --> Handshake: "ACK/NAK/STALL"
            Handshake --> [*]: "Transaction Complete"
        }
        
        state Split {
            [*] --> SplitStart: "SPLIT (Start)"
            SplitStart --> SplitToken: "SETUP/IN/OUT"
            SplitToken --> SplitData: "DATA0/DATA1 (optional)"
            SplitData --> SplitHandshake: "ACK/NAK"
            SplitHandshake --> [*]: "Start Complete"
            
            [*] --> SplitComplete: "SPLIT (Complete)" 
            SplitComplete --> SplitResponse: "DATA/ACK/NAK/NYET"
            SplitResponse --> [*]: "Complete Done"
        }
    }
    
    TransactionState --> NoTransaction: "Transaction Done/Invalid"
    TransactionState --> TransactionState: "Continue/Retry"
```

Sources: [src/decoder.rs:81-95](), [src/decoder.rs:97-240](), [src/decoder.rs:644-686]()

### Endpoint Data Management

Each USB endpoint maintains its own state and data streams:

```mermaid
graph TB
    subgraph "Per-Endpoint State"
        ED["EndpointData"]
        DeviceId["device_id: DeviceId"]
        EndpointId["endpoint_id: EndpointId"] 
        Address["address: EndpointAddr"]
        Active["active: Option&lt;GroupState&gt;"]
        Setup["setup: Option&lt;SetupFields&gt;"]
        Payload["payload: Vec&lt;u8&gt;"]
    end
    
    subgraph "Per-Endpoint Storage"
        EW["EndpointWriter"]
        ER["EndpointReader"]
        TxIds["transaction_ids: CompactWriter"]
        GroupIdx["group_index: CompactWriter"]
        DataEvents["data_transactions: CompactWriter"]
        ByteCounts["data_byte_counts: CompactWriter"]
    end
    
    ED --> DeviceId
    ED --> EndpointId
    ED --> Address
    ED --> Active
    ED --> Setup
    ED --> Payload
    
    EW --> TxIds
    EW --> GroupIdx
    EW --> DataEvents
    EW --> ByteCounts
    
    ER --> TxIds
    ER --> GroupIdx
    ER --> DataEvents  
    ER --> ByteCounts
```

Sources: [src/decoder.rs:18-30](), [src/capture.rs:197-205](), [src/capture.rs:207-216]()

## USB Protocol Integration

The system leverages detailed USB 2.0 protocol knowledge to correctly parse and validate packets.

### Packet Validation and Parsing

```mermaid
graph LR
    subgraph "Packet Types"
        Token["Token Packets<br/>SETUP/IN/OUT/SOF"]
        Data["Data Packets<br/>DATA0/DATA1/DATA2"]
        Handshake["Handshake Packets<br/>ACK/NAK/STALL/NYET"]
        Split["Split Packets<br/>SPLIT"]
        Special["Special Packets<br/>PING/ERR/MDATA"]
    end
    
    subgraph "Validation Rules"
        CRC5["CRC5 Validation<br/>(11-bit tokens)"]
        CRC16["CRC16 Validation<br/>(data packets)"]
        Length["Length Checks<br/>(1-1027 bytes)"]
        PIDCheck["PID Format Check"]
    end
    
    subgraph "Field Extraction"
        DevAddr["Device Address"]
        EpAddr["Endpoint Address"] 
        FrameNum["Frame Number"]
        SplitFields["Split Transaction Fields"]
        SetupData["Control Setup Data"]
    end
    
    Token --> CRC5
    Data --> CRC16
    Token --> Length
    Data --> Length
    Handshake --> Length
    
    CRC5 --> DevAddr
    CRC5 --> EpAddr
    Token --> FrameNum
    Split --> SplitFields
    Data --> SetupData
```

Sources: [src/usb.rs:105-156](), [src/usb.rs:46-57](), [src/usb.rs:37-40](), [src/usb.rs:456-475]()

## Data Access Patterns

The system provides multiple access patterns for reading captured data, optimized for different use cases.

### Snapshot-Based Reading

```mermaid
graph TB
    subgraph "Snapshot Creation"
        Writer["CaptureWriter"]
        SnapshotOp["snapshot()"]
        CS["CaptureSnapshot"]
    end
    
    subgraph "Snapshot Reading"
        Reader["CaptureReader"] 
        AtOp["at(snapshot)"]
        CSR["CaptureSnapshotReader"]
    end
    
    subgraph "Data Access"
        DeviceAccess["device_data()"]
        EndpointAccess["endpoint_traffic()"]
        PacketAccess["packet_byte_range()"]
        TransactionAccess["transaction_packet_range()"]
    end
    
    Writer --> SnapshotOp
    SnapshotOp --> CS
    Reader --> AtOp
    CS --> AtOp
    AtOp --> CSR
    
    CSR --> DeviceAccess
    CSR --> EndpointAccess  
    CSR --> PacketAccess
    CSR --> TransactionAccess
```

Sources: [src/capture.rs:871-878](), [src/capture.rs:911-963](), [src/capture.rs:990-1089]()

### Storage Efficiency

The system uses compressed storage to minimize memory overhead while maintaining fast access:

| Data Type | Storage Method | Compression Ratio |
|-----------|----------------|------------------|
| Packet Data | Raw byte blocks (2MB chunks) | 1:1 |
| Packet Index | Compact index with delta encoding | ~4:1 |
| Transaction Index | Compact index | ~8:1 |
| Group Index | Structured entries | ~2:1 |

Sources: [src/capture.rs:50-51](), [src/capture.rs:828-869]()

## Transaction and Group Analysis

The decoder builds higher-level constructs by analyzing packet sequences according to USB protocol rules.

### Control Transfer State Machine

```mermaid
stateDiagram-v2
    [*] --> Setup: "SETUP transaction"
    Setup --> DataStage: "Has data (length > 0)"
    Setup --> StatusStage: "No data (length = 0)"
    
    state DataStage {
        [*] --> DataOut: "Direction = OUT"
        [*] --> DataIn: "Direction = IN"
        DataOut --> DataOut: "OUT transaction (continue)"
        DataIn --> DataIn: "IN transaction (continue)"
        DataOut --> StatusIn: "Short packet or error"
        DataIn --> StatusOut: "Short packet or error"
    }
    
    state StatusStage {
        [*] --> StatusIn: "Direction = OUT (status IN)"
        [*] --> StatusOut: "Direction = IN (status OUT)"
        StatusIn --> [*]: "Success/Stall"
        StatusOut --> [*]: "Success/Stall"
    }
    
    DataStage --> StatusStage: "Data complete"
    StatusStage --> [*]: "Transfer complete"
```

Sources: [src/decoder.rs:331-409](), [src/capture.rs:686-715]()

This system forms the foundation for all USB traffic analysis in Packetry, providing both efficient storage and rich semantic understanding of USB protocol behavior.

---

# Page: Hardware Backend Abstraction

# Hardware Backend Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/cynthion.rs](src/backend/cynthion.rs)
- [src/backend/ice40usbtrace.rs](src/backend/ice40usbtrace.rs)
- [src/backend/mod.rs](src/backend/mod.rs)
- [src/backend/transfer_queue.rs](src/backend/transfer_queue.rs)
- [src/capture.rs](src/capture.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/ui/device.rs](src/ui/device.rs)
- [src/usb.rs](src/usb.rs)

</details>



This document describes Packetry's hardware backend abstraction layer, which provides a unified interface for USB capture devices. The backend system enables support for multiple hardware analyzers through a common API while handling device-specific protocols and data formats.

For information about the capture database and decoding system that consumes backend data, see [USB Capture and Decoding System](#4.1). For details about the user interface components that interact with backends, see [User Interface System](#4.3).

## Architecture Overview

The backend abstraction consists of several key components that work together to provide device-agnostic USB capture functionality:

### Backend Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        UI["DeviceSelector"]
        Decoder["Decoder"]
        Capture["CaptureWriter"]
    end
    
    subgraph "Backend Abstraction"
        BackendDevice["BackendDevice trait"]
        BackendHandle["BackendHandle trait"]
        PacketIterator["PacketIterator trait"]
        scan["scan()"]
    end
    
    subgraph "Device Implementations"
        CynthionDevice["CynthionDevice"]
        CynthionHandle["CynthionHandle"]
        CynthionStream["CynthionStream"]
        Ice40Device["Ice40UsbtraceDevice"]
        Ice40Handle["Ice40UsbtraceHandle"]
        Ice40Stream["Ice40UsbtraceStream"]
    end
    
    subgraph "USB Infrastructure"
        TransferQueue["TransferQueue"]
        nusb["nusb library"]
        Hardware["USB Hardware"]
    end
    
    UI --> scan
    UI --> BackendDevice
    UI --> BackendHandle
    
    scan --> CynthionDevice
    scan --> Ice40Device
    
    BackendDevice --> BackendHandle
    BackendHandle --> PacketIterator
    BackendHandle --> TransferQueue
    
    CynthionDevice --> CynthionHandle
    CynthionHandle --> CynthionStream
    CynthionHandle --> TransferQueue
    
    Ice40Device --> Ice40Handle
    Ice40Handle --> Ice40Stream
    Ice40Handle --> TransferQueue
    
    PacketIterator --> Decoder
    Decoder --> Capture
    
    TransferQueue --> nusb
    nusb --> Hardware
```

Sources: [src/backend/mod.rs:1-263](), [src/ui/device.rs:1-211](), [src/backend/cynthion.rs:1-550](), [src/backend/ice40usbtrace.rs:1-418]()

## Core Traits and Interfaces

The backend system defines three primary traits that establish the contract between hardware-specific implementations and the rest of Packetry:

### Trait Relationships

```mermaid
graph TB
    subgraph "Device Discovery"
        scan_fn["scan() -> Vec<ProbeResult>"]
        ProbeResult["ProbeResult { name, info, result }"]
        probe_fns["probe functions"]
    end
    
    subgraph "Device Abstraction"
        BackendDevice["BackendDevice trait"]
        open_method["open_as_generic()"]
    end
    
    subgraph "Handle Operations"
        BackendHandle["BackendHandle trait"]
        begin_capture["begin_capture()"]
        end_capture["end_capture()"]
        timestamped_packets["timestamped_packets()"]
        metadata["metadata()"]
        power_config["power_config()"]
    end
    
    subgraph "Data Processing"
        PacketIterator["PacketIterator trait"]
        Iterator["Iterator<Item=PacketResult>"]
        TimestampedPacket["TimestampedPacket"]
    end
    
    scan_fn --> ProbeResult
    ProbeResult --> BackendDevice
    probe_fns --> BackendDevice
    
    BackendDevice --> open_method
    open_method --> BackendHandle
    
    BackendHandle --> begin_capture
    BackendHandle --> end_capture
    BackendHandle --> timestamped_packets
    BackendHandle --> metadata
    BackendHandle --> power_config
    
    timestamped_packets --> PacketIterator
    PacketIterator --> Iterator
    Iterator --> TimestampedPacket
```

Sources: [src/backend/mod.rs:64-263]()

### BackendDevice Trait

The `BackendDevice` trait represents a capture device that has been detected but not yet opened:

| Method | Purpose |
|--------|---------|
| `open_as_generic()` | Opens the device and returns a `BackendHandle` |

### BackendHandle Trait

The `BackendHandle` trait provides the main interface for interacting with an opened capture device:

| Method | Purpose |
|--------|---------|
| `supported_speeds()` | Returns array of supported USB speeds |
| `metadata()` | Returns capture metadata for the device |
| `power_sources()` | Returns available power source options |
| `power_config()` | Gets current power configuration |
| `set_power_config()` | Sets power configuration |
| `begin_capture()` | Starts capture and returns `TransferQueue` |
| `end_capture()` | Stops capture |
| `post_capture()` | Performs cleanup after capture |
| `timestamped_packets()` | Creates packet iterator from raw data |
| `duplicate()` | Clones the handle for multi-threading |

Sources: [src/backend/mod.rs:98-250]()

### PacketIterator Trait

The `PacketIterator` trait extends the standard `Iterator` interface to process raw USB data into timestamped packets:

```rust
pub trait PacketIterator: Iterator<Item=PacketResult> + Send {}
```

Where `PacketResult = Result<TimestampedPacket, Error>` and `TimestampedPacket` contains:
- `timestamp_ns`: Nanosecond timestamp
- `bytes`: Raw packet bytes

Sources: [src/backend/mod.rs:69-82]()

## Device Discovery and Probing

Device discovery uses a static registry of supported devices mapped by VID/PID pairs:

### Device Discovery Flow

```mermaid
graph TB
    USB_devices["USB Device Enumeration"]
    SUPPORTED_DEVICES["SUPPORTED_DEVICES map"]
    
    subgraph "Supported Devices"
        cynthion_entry["(0x1d50, 0x615b) -> cynthion::probe"]
        ice40_entry["(0x1d50, 0x617e) -> ice40usbtrace::probe"]
    end
    
    subgraph "Probe Functions"
        cynthion_probe["cynthion::probe()"]
        ice40_probe["ice40usbtrace::probe()"]
    end
    
    subgraph "Device Objects"
        CynthionDevice["CynthionDevice"]
        Ice40Device["Ice40UsbtraceDevice"]
    end
    
    USB_devices --> SUPPORTED_DEVICES
    SUPPORTED_DEVICES --> cynthion_entry
    SUPPORTED_DEVICES --> ice40_entry
    
    cynthion_entry --> cynthion_probe
    ice40_entry --> ice40_probe
    
    cynthion_probe --> CynthionDevice
    ice40_probe --> Ice40Device
```

Sources: [src/backend/mod.rs:27-61]()

The `scan()` function enumerates USB devices and matches them against the `SUPPORTED_DEVICES` registry. Each entry maps a VID/PID pair to a probe function that creates the appropriate device object.

## Device Implementations

### Cynthion Backend

The Cynthion backend supports the Great Scott Gadgets Cynthion USB analyzer with the following capabilities:

#### Cynthion Device Structure

```mermaid
graph TB
    subgraph "Cynthion Components"
        CynthionDevice["CynthionDevice { device_info }"]
        CynthionHandle["CynthionHandle { inner, speeds, metadata, power_sources }"]
        CynthionInner["CynthionInner { interface, state, power }"]
        CynthionStream["CynthionStream { data_rx, reuse_tx, buffer, padding_due, total_clk_cycles }"]
    end
    
    subgraph "USB Interface"
        Interface["nusb::Interface"]
        State["State bitfield"]
        PowerConfig["PowerConfig"]
    end
    
    subgraph "Data Processing"
        clk_to_ns["clk_to_ns() conversion"]
        packet_parsing["next_buffered_packet()"]
    end
    
    CynthionDevice --> CynthionHandle
    CynthionHandle --> CynthionInner
    CynthionInner --> Interface
    CynthionInner --> State
    CynthionInner --> PowerConfig
    
    CynthionHandle --> CynthionStream
    CynthionStream --> clk_to_ns
    CynthionStream --> packet_parsing
```

Sources: [src/backend/cynthion.rs:82-549]()

**Key Features:**
- Multiple USB speed support (Auto, High, Full, Low)
- Power control with multiple sources (TARGET-C, CONTROL, AUX)
- 60MHz clock timing with nanosecond conversion
- Protocol version compatibility checking

**Data Format:** Cynthion uses a binary format with length-timestamp headers followed by packet data, with padding for odd-length packets.

### iCE40-usbtrace Backend

The iCE40-usbtrace backend supports the iCE40-based USB analyzer with more limited capabilities:

#### iCE40-usbtrace Device Structure

```mermaid
graph TB
    subgraph "iCE40 Components"
        Ice40Device["Ice40UsbtraceDevice { device_info }"]
        Ice40Handle["Ice40UsbtraceHandle { interface, metadata }"]
        Ice40Stream["Ice40UsbtraceStream { data_rx, reuse_tx, buffer, ts }"]
    end
    
    subgraph "Command Interface"
        Command["Command enum"]
        CaptureStart["CaptureStart = 0x12"]
        CaptureStop["CaptureStop = 0x13"]
        BufferFlush["BufferFlush = 0x21"]
    end
    
    subgraph "Data Processing"
        Header["Header bitfield"]
        Pid["Pid enum"]
        parse_packet["parse_packet()"]
        ns_conversion["ns() -> 24MHz to ns"]
    end
    
    Ice40Device --> Ice40Handle
    Ice40Handle --> Ice40Stream
    
    Ice40Handle --> Command
    Command --> CaptureStart
    Command --> CaptureStop
    Command --> BufferFlush
    
    Ice40Stream --> Header
    Ice40Stream --> Pid
    Ice40Stream --> parse_packet
    Ice40Stream --> ns_conversion
```

Sources: [src/backend/ice40usbtrace.rs:53-418]()

**Key Features:**
- Full-speed USB only
- No power control
- 24MHz clock timing
- CRC reconstruction for token packets

**Data Format:** iCE40-usbtrace uses 4-byte headers containing timestamp, PID, and validity flags, followed by variable-length data.

## Transfer Queue Management

The `TransferQueue` handles USB bulk transfers asynchronously using the `nusb` library:

### Transfer Queue Architecture

```mermaid
graph TB
    subgraph "Transfer Queue"
        endpoint["Endpoint<Bulk, In>"]
        data_tx["mpsc::Sender<Buffer>"]
        reuse_rx["mpsc::Receiver<Buffer>"]
        stop_rx["oneshot::Receiver<()>"]
    end
    
    subgraph "Processing Loop"
        select_biased["select_biased!"]
        stop_signal["stop signal"]
        completion["transfer completion"]
        submit["submit next transfer"]
        cancel_all["cancel_all()"]
    end
    
    subgraph "Buffer Management"
        allocate["allocate(transfer_length)"]
        reuse["buffer reuse"]
        pending["pending() < num_transfers"]
    end
    
    endpoint --> select_biased
    data_tx --> completion
    reuse_rx --> reuse
    stop_rx --> stop_signal
    
    select_biased --> stop_signal
    select_biased --> completion
    
    stop_signal --> cancel_all
    completion --> submit
    submit --> allocate
    submit --> reuse
    
    allocate --> pending
    reuse --> pending
```

Sources: [src/backend/transfer_queue.rs:1-84]()

The transfer queue maintains multiple concurrent USB transfers to ensure continuous data flow, automatically reusing buffers and handling cancellation during shutdown.

## Capture Lifecycle

The backend system manages the complete lifecycle of a USB capture session:

### Capture Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Discovered: scan()
    Discovered --> Opened: open_as_generic()
    Opened --> Capturing: begin_capture()
    Capturing --> Stopping: end_capture()
    Stopping --> Cleanup: post_capture()
    Cleanup --> Opened: ready for next capture
    Opened --> [*]: device closed
    
    note right of Capturing: TransferQueue active
    note right of Stopping: Queue draining
    note right of Cleanup: Device-specific cleanup
```

Sources: [src/backend/mod.rs:208-249]()

The lifecycle includes:

1. **Discovery**: `scan()` detects and probes devices
2. **Opening**: `open_as_generic()` claims interfaces and validates protocols
3. **Capture Start**: `begin_capture()` configures device and starts transfers
4. **Data Processing**: `PacketIterator` converts raw data to timestamped packets
5. **Capture End**: `end_capture()` stops device, queue drains remaining data
6. **Cleanup**: `post_capture()` performs device-specific cleanup

## Data Flow Architecture

Data flows from USB hardware through multiple abstraction layers to reach the decoder:

### Data Flow Pipeline

```mermaid
graph TB
    subgraph "Hardware Layer"
        USBHardware["USB Target Traffic"]
        CaptureHW["Capture Hardware"]
    end
    
    subgraph "USB Library Layer"
        nusb_lib["nusb library"]
        Buffer["USB Buffers"]
    end
    
    subgraph "Backend Layer"
        TransferQueue_comp["TransferQueue"]
        data_channel["mpsc::channel<Buffer>"]
        PacketIterator_comp["PacketIterator"]
        TimestampedPacket_comp["TimestampedPacket"]
    end
    
    subgraph "Application Layer"
        Decoder_comp["Decoder"]
        CaptureWriter_comp["CaptureWriter"]
    end
    
    USBHardware --> CaptureHW
    CaptureHW --> nusb_lib
    nusb_lib --> Buffer
    Buffer --> TransferQueue_comp
    TransferQueue_comp --> data_channel
    data_channel --> PacketIterator_comp
    PacketIterator_comp --> TimestampedPacket_comp
    TimestampedPacket_comp --> Decoder_comp
    Decoder_comp --> CaptureWriter_comp
```

Sources: [src/backend/mod.rs:176-205](), [src/decoder.rs:560-568](), [src/capture.rs:122-188]()

The data flow is fully asynchronous with multiple processing threads:
- **Transfer Thread**: Handles USB I/O via `TransferQueue`
- **Parser Thread**: Runs `PacketIterator` to process raw data
- **Decoder Thread**: Processes timestamped packets into capture database

This architecture ensures continuous data capture without blocking while providing a clean abstraction between hardware-specific formats and the universal packet representation used by Packetry's analysis engine.

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/detail-pane.png](docs/images/detail-pane.png)
- [docs/images/device-pane.png](docs/images/device-pane.png)
- [docs/source/user_interface.rst](docs/source/user_interface.rst)
- [src/item.rs](src/item.rs)
- [src/testing.rs](src/testing.rs)
- [src/ui/mod.rs](src/ui/mod.rs)
- [src/ui/packetry.ui](src/ui/packetry.ui)
- [src/ui/power.rs](src/ui/power.rs)
- [src/ui/window.rs](src/ui/window.rs)

</details>



## Purpose and Scope

The User Interface System provides Packetry's GTK4-based graphical interface for USB protocol analysis. This system manages all user interactions, data visualization, and real-time updates during capture sessions. It implements a multi-pane layout with hierarchical traffic views, device enumeration displays, and detailed packet inspection capabilities.

For information about the underlying data capture and storage mechanisms, see [USB Capture and Decoding System](#4.1). For details about hardware device communication, see [Hardware Backend Abstraction](#4.2).

## Architecture Overview

The UI system is built around a central `UserInterface` struct that coordinates multiple specialized components and manages application state.

### Core UI Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        PacketryApp["PacketryApplication"]
        MainEntry["main.rs activate()"]
    end
    
    subgraph "Window Management"
        PacketryWindow["PacketryWindow"]
        WindowImp["imp::PacketryWindow"]
        UIDefinition["packetry.ui"]
    end
    
    subgraph "UI Coordination"
        UserInterface["UserInterface struct"]
        UIContext["UI thread_local context"]
        WithUI["with_ui() function"]
    end
    
    subgraph "View Components"
        TrafficModels["TrafficModel instances"]
        DeviceModel["DeviceModel instance"] 
        ItemWidget["ItemWidget components"]
        DetailPane["TextBuffer detail_text"]
    end
    
    subgraph "Control Components"
        DeviceSelector["DeviceSelector"]
        PowerControl["PowerControl"]
        DeviceWarning["DeviceWarning"]
        ActionBar["GTK ActionBar"]
    end
    
    subgraph "Data Integration"
        Capture["Capture struct"]
        CaptureReader["CaptureReader"]
        Backend["BackendHandle"]
    end
    
    PacketryApp --> MainEntry
    MainEntry --> PacketryWindow
    PacketryWindow --> WindowImp
    WindowImp --> UIDefinition
    PacketryWindow --> UserInterface
    
    UserInterface --> TrafficModels
    UserInterface --> DeviceModel
    UserInterface --> DeviceSelector
    UserInterface --> PowerControl
    UserInterface --> Capture
    
    UIContext --> WithUI
    WithUI --> UserInterface
    
    TrafficModels --> ItemWidget
    DeviceModel --> ItemWidget
    UserInterface --> DetailPane
    
    DeviceSelector --> Backend
    PowerControl --> Backend
    Capture --> CaptureReader
```

Sources: [src/ui/mod.rs:170-199](), [src/ui/window.rs:53-64](), [src/ui/window.rs:232-345]()

### UI State Management

The UI operates through a thread-local singleton pattern with atomic state coordination for real-time updates.

```mermaid
graph LR
    subgraph "Thread-Local Storage"
        UICell["RefCell<Option<UserInterface>>"]
        UIStatic["static UI thread_local"]
    end
    
    subgraph "State Coordination"
        AtomicCounters["TOTAL, CURRENT, STOP AtomicU64/Bool"]
        SnapshotReq["SNAPSHOT_REQ AtomicBool"]
        UpdateInterval["UPDATE_INTERVAL Duration"]
    end
    
    subgraph "Capture State"
        CaptureState["CaptureState enum"]
        SnapshotRx["snapshot_rx channel"]
        StopState["StopState enum"]
    end
    
    subgraph "Update Loop"
        UpdateView["update_view() function"]
        TimeoutAdd["gtk::timeout_add_once()"]
        ModelUpdate["model.update() calls"]
    end
    
    UIStatic --> UICell
    UICell --> AtomicCounters
    AtomicCounters --> SnapshotReq
    
    CaptureState --> SnapshotRx
    SnapshotRx --> UpdateView
    UpdateView --> ModelUpdate
    ModelUpdate --> TimeoutAdd
    TimeoutAdd --> UpdateView
    
    StopState --> AtomicCounters
```

Sources: [src/ui/mod.rs:141-150](), [src/ui/mod.rs:508-603](), [src/ui/mod.rs:164-168]()

## Main UI Components

The interface consists of distinct functional areas, each managing specific aspects of the user experience.

### Component Layout Structure

```mermaid
graph TB
    subgraph "PacketryWindow"
        VBox["vbox GTK::Box vertical"]
        
        subgraph "ActionBar"
            OpenBtn["open_button"]
            SaveBtn["save_button"] 
            ScanBtn["scan_button"]
            CaptureBtn["capture_button"]
            StopBtn["stop_button"]
            DevDropdown["dev_dropdown"]
            SpeedDropdown["speed_dropdown"]
            PowerControls["power_controls"]
            MenuBtn["menu_button"]
        end
        
        subgraph "InfoBar"
            InfoBar["info_bar"]
            InfoLabel["info_label"]
        end
        
        subgraph "Paned Layout"
            VerticalPanes["vertical_panes"]
            HorizontalPanes["horizontal_panes"]
            
            subgraph "Traffic Views"
                StackSwitcher["switcher"]
                HierarchicalWin["hierarchical ScrolledWindow"]
                TransactionsWin["transactions ScrolledWindow"] 
                PacketsWin["packets ScrolledWindow"]
            end
            
            subgraph "Device View"
                DeviceWin["device_window ScrolledWindow"]
            end
            
            subgraph "Detail View"
                DetailText["detail_text TextBuffer"]
            end
        end
        
        StatusLabel["status_label"]
    end
    
    VBox --> ActionBar
    VBox --> InfoBar
    VBox --> VerticalPanes
    VBox --> StatusLabel
    
    VerticalPanes --> HorizontalPanes
    VerticalPanes --> DetailText
    
    HorizontalPanes --> StackSwitcher
    HorizontalPanes --> DeviceWin
    
    StackSwitcher --> HierarchicalWin
    StackSwitcher --> TransactionsWin
    StackSwitcher --> PacketsWin
```

Sources: [src/ui/packetry.ui:6-267](), [src/ui/window.rs:255-311]()

## View System and Data Models

The UI implements a model-view architecture where specialized models manage different data representations and views handle display logic.

### Traffic View Architecture

```mermaid
graph TB
    subgraph "View Modes"
        Hierarchical["TrafficViewMode::Hierarchical"]
        Transactions["TrafficViewMode::Transactions"]  
        Packets["TrafficViewMode::Packets"]
    end
    
    subgraph "Traffic Models"
        TrafficModel["TrafficModel<TrafficItem>"]
        GenericModel["GenericModel trait"]
        TreeListModel["TreeListModel implementation"]
    end
    
    subgraph "Item System"
        TrafficItem["TrafficItem enum"]
        TransactionGroup["TransactionGroup(GroupId)"]
        Transaction["Transaction(GroupId?, TransactionId)"]
        Packet["Packet(GroupId?, TransactionId?, PacketId)"]
    end
    
    subgraph "Row Data"
        TrafficRowData["TrafficRowData"]
        GenericRowData["GenericRowData trait"]
        ToGenericRowData["ToGenericRowData trait"]
    end
    
    subgraph "UI Components"
        ColumnView["ColumnView"]
        ItemWidget["ItemWidget"]
        SingleSelection["SingleSelection"]
        SignalListItemFactory["SignalListItemFactory"]
    end
    
    Hierarchical --> TrafficModel
    Transactions --> TrafficModel  
    Packets --> TrafficModel
    
    TrafficModel --> GenericModel
    TrafficModel --> TreeListModel
    
    GenericModel --> TrafficItem
    TrafficItem --> TransactionGroup
    TrafficItem --> Transaction
    TrafficItem --> Packet
    
    TrafficRowData --> GenericRowData
    TrafficRowData --> ToGenericRowData
    
    TrafficModel --> ColumnView
    ColumnView --> ItemWidget
    ColumnView --> SingleSelection
    ColumnView --> SignalListItemFactory
```

Sources: [src/item.rs:85-90](), [src/item.rs:124-161](), [src/ui/mod.rs:249-432]()

### Device View Architecture  

```mermaid
graph TB
    subgraph "Device Model"
        DeviceModel["DeviceModel<DeviceItem>"]
        DeviceViewMode["DeviceViewMode = ()"]
    end
    
    subgraph "Device Items"
        DeviceItem["DeviceItem struct"]
        DeviceItemContent["DeviceItemContent enum"]
        
        subgraph "Content Types"
            Device["Device(DeviceDescriptor?)"]
            DeviceDesc["DeviceDescriptor(DeviceDescriptor)"]
            Configuration["Configuration(ConfigNum, ConfigDescriptor)"]
            Interface["Interface(ConfigNum, InterfaceDescriptor)"]
            Endpoint["Endpoint(ConfigNum, InterfaceKey, InterfaceEpNum)"]
            OtherDesc["OtherDescriptor(Descriptor, ClassId?)"]
        end
    end
    
    subgraph "Device Data"
        DeviceId["device_id: DeviceId"]
        DeviceVersion["version: DeviceVersion"] 
        Indent["indent: u8"]
    end
    
    DeviceModel --> DeviceItem
    DeviceItem --> DeviceItemContent
    DeviceItem --> DeviceId
    DeviceItem --> DeviceVersion
    DeviceItem --> Indent
    
    DeviceItemContent --> Device
    DeviceItemContent --> DeviceDesc
    DeviceItemContent --> Configuration
    DeviceItemContent --> Interface
    DeviceItemContent --> Endpoint
    DeviceItemContent --> OtherDesc
```

Sources: [src/item.rs:92-122](), [src/item.rs:681-730]()

## User Actions and Event Handling

The UI system implements a comprehensive action system for user interactions, with both button-based and keyboard shortcuts.

### Action Entry System

```mermaid
graph LR
    subgraph "Action Definitions"
        ActionEntries["ActionEntry::builder()"]
        ButtonAction["button_action! macro"]
        ActivateCallbacks["activate() callbacks"]
    end
    
    subgraph "Action Names"
        WinOpen["win.open"]
        WinSave["win.save"] 
        WinScan["win.scan"]
        WinCapture["win.capture"]
        WinStop["win.stop"]
    end
    
    subgraph "UI Functions"
        ChooseFile["choose_capture_file()"]
        DetectHardware["detect_hardware()"]
        StartCapture["start_capture()"]
        StopOperation["stop_operation()"]
    end
    
    subgraph "Keyboard Shortcuts"
        CtrlO["Ctrl+O / Cmd+O"]
        CtrlS["Ctrl+S / Cmd+S"]
        CtrlR["Ctrl+R / F5"]
        CtrlB["Ctrl+B / Cmd+B"]
        CtrlE["Ctrl+E / Cmd+E"]
    end
    
    ActionEntries --> ButtonAction
    ButtonAction --> ActivateCallbacks
    
    WinOpen --> ChooseFile
    WinSave --> ChooseFile
    WinScan --> DetectHardware
    WinCapture --> StartCapture
    WinStop --> StopOperation
    
    CtrlO --> WinOpen
    CtrlS --> WinSave
    CtrlR --> WinScan
    CtrlB --> WinCapture
    CtrlE --> WinStop
```

Sources: [src/ui/window.rs:66-116](), [src/ui/mod.rs:654-656](), [src/ui/mod.rs:836-870]()

### Item Interaction System

The UI provides context menus and selection handling for traffic and device items.

```mermaid
graph TB
    subgraph "Selection Handling"
        SelectionModel["SingleSelection"]
        SelectionChanged["selection_changed signal"]
        DetailUpdate["detail_text update"]
    end
    
    subgraph "Context Menus"
        TrafficContext["traffic_context_menu()"]
        DeviceContext["device_context_menu()"]
        ContextPopover["context_popover()"]
        PopoverMenu["PopoverMenu"]
    end
    
    subgraph "Item Actions"
        SavePayload["Save payload to file"]
        SaveDescriptor["Save descriptor to file"]
        SaveTransferData["Save transfer data to file"]
        ChooseDataFile["choose_data_file()"]
    end
    
    subgraph "Widget Interaction"
        ItemWidget["ItemWidget"]
        ExpanderSignal["expander expanded_notify"]
        ContextMenuFn["set_context_menu_fn()"]
    end
    
    SelectionModel --> SelectionChanged
    SelectionChanged --> DetailUpdate
    
    ItemWidget --> ExpanderSignal
    ItemWidget --> ContextMenuFn
    ContextMenuFn --> TrafficContext
    ContextMenuFn --> DeviceContext
    
    TrafficContext --> ContextPopover
    DeviceContext --> ContextPopover
    ContextPopover --> PopoverMenu
    
    PopoverMenu --> SavePayload
    PopoverMenu --> SaveDescriptor
    PopoverMenu --> SaveTransferData
    SavePayload --> ChooseDataFile
    SaveDescriptor --> ChooseDataFile
    SaveTransferData --> ChooseDataFile
```

Sources: [src/ui/mod.rs:957-1082](), [src/ui/mod.rs:283-432](), [src/ui/mod.rs:459-482]()

## File Operations and Progress Management

The UI manages file I/O operations with progress tracking and user feedback.

### File Operation Flow

```mermaid
graph TB
    subgraph "File Selection"
        ChooseFile["choose_file()"]
        FileChooserDialog["FileChooserDialog"]
        FileFormats["FileFormat enum (Pcap, PcapNg)"]
    end
    
    subgraph "Operation Types"
        FileAction["FileAction enum"]
        Load["Load"]
        Save["Save"]
    end
    
    subgraph "Progress System"
        ProgressBar["progress_bar"]
        ShowProgress["show_progress Option<FileAction>"]
        AtomicProgress["TOTAL, CURRENT atomics"]
        UpdateView["update_view() loop"]
    end
    
    subgraph "Background Processing"
        ThreadSpawn["std::thread::spawn()"]
        LoadFile["load_file()"]
        SaveFile["save_file()"]
        Cancellable["Cancellable handle"]
    end
    
    subgraph "UI State"
        ButtonSensitive["button sensitivity"]
        StopState["stop_state: StopState"]
        Separator["separator widget"]
        VBoxInsert["vbox.insert_child_after()"]
    end
    
    ChooseFile --> FileChooserDialog
    FileChooserDialog --> FileFormats
    FileAction --> Load
    FileAction --> Save
    
    Load --> LoadFile
    Save --> SaveFile
    LoadFile --> ThreadSpawn
    SaveFile --> ThreadSpawn
    
    ThreadSpawn --> AtomicProgress
    AtomicProgress --> UpdateView
    UpdateView --> ProgressBar
    ProgressBar --> ShowProgress
    
    ThreadSpawn --> Cancellable
    Cancellable --> StopState
    StopState --> ButtonSensitive
    
    ShowProgress --> Separator
    ShowProgress --> VBoxInsert
```

Sources: [src/ui/mod.rs:605-728](), [src/ui/mod.rs:774-834](), [src/ui/mod.rs:152-162]()

## Integration with Backend Systems

The UI system integrates with hardware backends and capture systems through well-defined interfaces.

### Backend Integration Architecture

```mermaid
graph TB
    subgraph "Device Management"
        DeviceSelector["DeviceSelector"]
        DevDropdown["dev_dropdown"]
        SpeedDropdown["speed_dropdown"] 
        DeviceWarning["DeviceWarning"]
    end
    
    subgraph "Power Management"
        PowerControl["PowerControl"]
        PowerSwitch["power_switch"]
        PowerSource["power_source_dropdown"]
        PowerConfig["PowerConfig struct"]
    end
    
    subgraph "Backend Interface"
        BackendHandle["Box<dyn BackendHandle>"]
        DeviceHandle["device.start()"]
        StopHandle["BackendStop"]
        StreamHandle["stream_handle"]
    end
    
    subgraph "Capture Integration"
        CaptureWriter["CaptureWriter"]
        Decoder["Decoder::new()"]
        SnapshotTx["snapshot_tx channel"]
        RawPackets["raw packet stream"]
    end
    
    subgraph "UI State Updates"
        RearmUI["rearm() function"]
        UpdateDevice["update_device()"]
        DeviceChanged["device_selection_changed()"]
        PowerChanged["power_changed()"]
    end
    
    DeviceSelector --> DevDropdown
    DeviceSelector --> SpeedDropdown
    DeviceSelector --> DeviceWarning
    DeviceSelector --> BackendHandle
    
    PowerControl --> PowerSwitch
    PowerControl --> PowerSource
    PowerControl --> PowerConfig
    PowerControl --> BackendHandle
    
    BackendHandle --> DeviceHandle
    DeviceHandle --> StopHandle
    DeviceHandle --> StreamHandle
    
    StreamHandle --> RawPackets
    RawPackets --> Decoder
    Decoder --> CaptureWriter
    CaptureWriter --> SnapshotTx
    
    DeviceSelector --> DeviceChanged
    PowerControl --> PowerChanged
    StopHandle --> RearmUI
    BackendHandle --> UpdateDevice
```

Sources: [src/ui/mod.rs:872-896](), [src/ui/mod.rs:898-955](), [src/ui/power.rs:16-108]()

## Real-time Update System

The UI maintains responsiveness during live capture through an asynchronous update mechanism that balances performance with user experience.

### Update Loop Implementation

```mermaid
graph LR
    subgraph "Update Triggers"
        TimeoutAdd["gtk::timeout_add_once()"]
        SnapshotReq["SNAPSHOT_REQ atomic"]
        UpdateInterval["UPDATE_INTERVAL 10ms"]
    end
    
    subgraph "Data Synchronization"
        SnapshotRx["snapshot_rx channel"]
        CaptureSnapshot["CaptureSnapshot"]
        CaptureState["capture.state"]
    end
    
    subgraph "Model Updates"
        ModelUpdate["model.update()"]
        ItemsChanged["items_changed()"]
        NItems["model.n_items()"]
        MoreUpdates["more_updates flag"]
    end
    
    subgraph "UI Feedback"
        StatusLabel["status_label text"]
        EndpointCount["endpoint_count tracking"]
        ProgressUpdate["progress_bar updates"]
    end
    
    TimeoutAdd --> UpdateInterval
    UpdateInterval --> SnapshotReq
    SnapshotReq --> SnapshotRx
    SnapshotRx --> CaptureSnapshot
    CaptureSnapshot --> CaptureState
    
    CaptureState --> ModelUpdate
    ModelUpdate --> ItemsChanged
    ModelUpdate --> NItems
    ModelUpdate --> MoreUpdates
    
    MoreUpdates --> TimeoutAdd
    CaptureState --> StatusLabel
    ModelUpdate --> EndpointCount
    CaptureState --> ProgressUpdate
```

Sources: [src/ui/mod.rs:508-603](), [src/ui/mod.rs:144-145](), [src/ui/mod.rs:553-567]()

---

# Page: Database and Storage Primitives

# Database and Storage Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/capture.rs](src/capture.rs)
- [src/database/compact_index.rs](src/database/compact_index.rs)
- [src/database/counter.rs](src/database/counter.rs)
- [src/database/data_stream.rs](src/database/data_stream.rs)
- [src/database/index_stream.rs](src/database/index_stream.rs)
- [src/database/mod.rs](src/database/mod.rs)
- [src/database/stream.rs](src/database/stream.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/usb.rs](src/usb.rs)

</details>



This document covers Packetry's internal database implementation, which provides efficient storage and retrieval primitives for captured USB traffic data. The database system implements a lock-free, single-writer multiple-reader architecture optimized for high-throughput packet capture scenarios.

For information about how these primitives are used in the capture system, see [USB Capture and Decoding System](#4.1). For details about file I/O operations, see [File Formats and I/O](#5).

## Architecture Overview

Packetry's database system is built on a layered architecture of storage primitives, each providing specific functionality while building upon lower-level components.

**Database Architecture Layers**

```mermaid
graph TB
    subgraph "Application Layer"
        CaptureWriter["CaptureWriter"]
        CaptureReader["CaptureReader"] 
        CaptureSnapshot["CaptureSnapshot"]
    end
    
    subgraph "Typed Storage Layer"
        DataWriter["DataWriter&lt;T&gt;"]
        DataReader["DataReader&lt;T&gt;"]
        CompactWriter["CompactWriter&lt;P,V&gt;"]
        CompactReader["CompactReader&lt;P,V&gt;"]
        IndexWriter["IndexWriter&lt;P,V&gt;"]
        IndexReader["IndexReader&lt;P,V&gt;"]
    end
    
    subgraph "Core Storage Layer"
        StreamWriter["StreamWriter"]
        StreamReader["StreamReader"]
        Counter["Counter"]
        CounterSet["CounterSet"]
    end
    
    subgraph "System Layer"
        MemoryMapped["Memory Mapped Files"]
        TempFiles["Temporary Files"]
        AtomicOperations["Atomic Operations"]
    end
    
    CaptureWriter --> DataWriter
    CaptureWriter --> CompactWriter
    CaptureReader --> DataReader
    CaptureReader --> CompactReader
    
    DataWriter --> StreamWriter
    DataReader --> StreamReader
    CompactWriter --> IndexWriter
    CompactReader --> IndexReader
    IndexWriter --> DataWriter
    IndexReader --> DataReader
    
    StreamWriter --> TempFiles
    StreamReader --> MemoryMapped
    Counter --> AtomicOperations
    CounterSet --> Counter
    
    CaptureWriter --> CounterSet
    CaptureReader --> CounterSet
```

Sources: [src/database/mod.rs:1-27](), [src/capture.rs:15-30](), [src/database/stream.rs:30-60]()

## Core Storage Components

### Counter System

The counter system provides atomic shared state management between readers and writers using lock-free operations.

**Counter Implementation Architecture**

```mermaid
graph LR
    CounterSet["CounterSet"]
    Buffer["Buffer"]
    CounterInner["CounterInner"]
    Counter["Counter"]
    AtomicU64["AtomicU64[]"]
    ArcSwap["ArcSwap&lt;Buffer&gt;"]
    
    CounterSet --> Buffer
    CounterSet --> CounterInner
    CounterInner --> Counter
    CounterInner --> ArcSwap
    ArcSwap --> Buffer
    Buffer --> AtomicU64
    
    Counter -.load/store.-> AtomicU64
```

The `CounterSet` manages a contiguous buffer of `AtomicU64` values, allowing for efficient cache-friendly access patterns. When the buffer grows, all existing counters are atomically updated to reference the new buffer through `ArcSwap`.

Key operations:
- `Counter::store(value)` - Atomic write with Release ordering
- `Counter::load()` - Atomic read with Acquire ordering  
- `Counter::load_at(snapshot)` - Read value at specific snapshot
- `CounterSet::snapshot()` - Create point-in-time snapshot

Sources: [src/database/counter.rs:17-67](), [src/database/counter.rs:122-161]()

### Stream System

The stream system provides the foundation for all data storage, implementing append-only byte streams with efficient random access.

**Stream Architecture**

```mermaid
graph TB
    subgraph "Writer Side"
        StreamWriter["StreamWriter"]
        CurrentBuffer["Current Buffer"]
        SpareBuffer["Spare Buffer"]
        TempFile["Temporary File"]
    end
    
    subgraph "Shared State"
        SharedLength["Shared Length Counter"]
        FileHandle["File Handle (ArcSwap)"]
        BufferSwap["Buffer (ArcSwap)"]
    end
    
    subgraph "Reader Side"
        StreamReader1["StreamReader #1"]
        StreamReader2["StreamReader #2"]
        MappingCache1["Mapping Cache"]
        MappingCache2["Mapping Cache"]
        MemoryMapped["Memory Mapped Regions"]
    end
    
    StreamWriter --> CurrentBuffer
    StreamWriter --> SpareBuffer
    StreamWriter --> TempFile
    StreamWriter --> SharedLength
    StreamWriter --> FileHandle
    StreamWriter --> BufferSwap
    
    StreamReader1 --> SharedLength
    StreamReader1 --> FileHandle
    StreamReader1 --> BufferSwap
    StreamReader1 --> MappingCache1
    StreamReader2 --> MappingCache2
    
    MappingCache1 --> MemoryMapped
    MappingCache2 --> MemoryMapped
    MemoryMapped --> TempFile
```

The writer maintains a current buffer for new data. When the buffer fills (typically 16KB blocks), it's written to a temporary file and a new buffer is allocated. Readers access data either from the current buffer or by memory-mapping regions of the file.

Key features:
- Block-aligned allocation for optimal memory mapping
- LRU cache of memory mappings per reader
- Lock-free coordination through atomic counters and ArcSwap

Sources: [src/database/stream.rs:32-117](), [src/database/stream.rs:257-332]()

### Data Streams

Data streams provide type-safe storage on top of the raw byte streams, handling serialization and providing iterator interfaces.

```mermaid
graph LR
    DataWriter["DataWriter&lt;Value&gt;"]
    DataReader["DataReader&lt;Value&gt;"]
    StreamWriter["StreamWriter"]
    StreamReader["StreamReader"]
    
    DataWriter --> StreamWriter
    DataReader --> StreamReader
    
    DataWriter -.push/append.-> StreamWriter
    DataReader -.get/get_range.-> StreamReader
```

Key operations:
- `DataWriter::push(item)` - Add single typed item, returns `Id<Value>`
- `DataWriter::append(items)` - Add multiple items, returns `Range<Id<Value>>`
- `DataReader::get(id)` - Retrieve single item by ID
- `DataReader::get_range(range)` - Retrieve multiple items
- `DataReader::iter(range)` - Create iterator over range

Sources: [src/database/data_stream.rs:19-157](), [src/database/data_stream.rs:180-231]()

### Index Streams

Index streams store mappings between positions and values, supporting efficient lookups and range queries.

```mermaid
graph LR
    IndexWriter["IndexWriter&lt;Position,Value&gt;"]
    IndexReader["IndexReader&lt;Position,Value&gt;"]
    DataWriter["DataWriter&lt;u64&gt;"]
    DataReader["DataReader&lt;u64&gt;"]
    
    IndexWriter --> DataWriter
    IndexReader --> DataReader
    
    IndexWriter -.push.-> DataWriter
    IndexReader -.get/bisect.-> DataReader
```

Index readers support binary search operations:
- `bisect_left(value)` - Leftmost position for value
- `bisect_right(value)` - Rightmost position for value  
- `target_range(position, length)` - Range between consecutive index entries

Sources: [src/database/index_stream.rs:25-86](), [src/database/index_stream.rs:89-277]()

### Compact Indexes

Compact indexes provide space-efficient storage by using delta compression within segments.

**Compact Index Structure**

```mermaid
graph TB
    subgraph "Segment Metadata"
        SegmentStarts["segment_start_reader<br/>IndexReader&lt;SegmentId,Position&gt;"]
        SegmentBases["segment_base_reader<br/>IndexReader&lt;SegmentId,Value&gt;"]
        SegmentOffsets["segment_offset_reader<br/>IndexReader&lt;SegmentId,Offset&gt;"]
        SegmentWidths["segment_width_reader<br/>DataReader&lt;u8&gt;"]
    end
    
    subgraph "Delta Data"
        DeltaStream["data_reader<br/>DataReader&lt;u8&gt;"]
    end
    
    subgraph "Access Pattern"
        Position["Position"] --> SegmentStarts
        SegmentStarts --> SegmentBases
        SegmentStarts --> SegmentOffsets
        SegmentStarts --> SegmentWidths
        SegmentOffsets --> DeltaStream
        SegmentWidths --> DeltaStream
    end
```

Each segment stores:
- Base value for the segment
- Delta width in bytes (1-8 bytes)
- Compressed deltas from base value

This achieves significant space savings for monotonic sequences common in packet capture (timestamps, byte offsets, etc.).

Sources: [src/database/compact_index.rs:26-96](), [src/database/compact_index.rs:301-536]()

## Usage in Capture System

The capture system combines these primitives to efficiently store USB packet data with multiple access patterns.

**Capture Database Schema**

```mermaid
graph TB
    subgraph "Packet Storage"
        packet_data["packet_data<br/>DataWriter&lt;u8&gt;"]
        packet_index["packet_index<br/>CompactWriter&lt;PacketId,PacketByteId&gt;"]
        packet_times["packet_times<br/>CompactWriter&lt;PacketId,Timestamp&gt;"]
    end
    
    subgraph "Transaction Storage"
        transaction_index["transaction_index<br/>CompactWriter&lt;TransactionId,PacketId&gt;"]
        group_index["group_index<br/>DataWriter&lt;GroupIndexEntry&gt;"]
        item_index["item_index<br/>CompactWriter&lt;TrafficItemId,GroupId&gt;"]
    end
    
    subgraph "Device Storage"
        devices["devices<br/>DataWriter&lt;Device&gt;"]
        endpoints["endpoints<br/>DataWriter&lt;Endpoint&gt;"]
        endpoint_states["endpoint_states<br/>DataWriter&lt;u8&gt;"]
    end
    
    subgraph "Per-Endpoint Storage"
        transaction_ids["transaction_ids<br/>CompactWriter&lt;EndpointTransactionId,TransactionId&gt;"]
        data_transactions["data_transactions<br/>CompactWriter&lt;EndpointDataEvent,EndpointTransactionId&gt;"]
        data_byte_counts["data_byte_counts<br/>CompactWriter&lt;EndpointDataEvent,EndpointByteCount&gt;"]
    end
    
    packet_index --> packet_data
    packet_times -.timestamp lookup.-> packet_index
    transaction_index --> packet_index
    group_index --> transaction_index
    item_index --> group_index
    
    transaction_ids --> transaction_index
    data_transactions --> transaction_ids
    data_byte_counts -.parallel index.-> data_transactions
```

Sources: [src/capture.rs:84-120](), [src/capture.rs:197-216]()

## Snapshot-Based Consistency

The database provides snapshot isolation through the `Snapshot` mechanism, ensuring readers see consistent views of the data.

**Snapshot Creation and Access**

```mermaid
sequenceTragiagram
    participant Writer as "CaptureWriter"
    participant CounterSet as "CounterSet"
    participant Reader as "CaptureReader"
    participant Snapshot as "CaptureSnapshot"
    
    Writer->>CounterSet: snapshot()
    CounterSet->>CounterSet: Copy all counter values
    CounterSet-->>Writer: CaptureSnapshot
    
    Writer->>Reader: Pass snapshot
    Reader->>Reader: at(snapshot)
    Reader-->>Snapshot: CaptureSnapshotReader
    
    Note over Snapshot: All reads use counter values<br/>from snapshot time
```

Snapshots freeze the length counters for all streams and indexes, ensuring that subsequent reads through snapshot readers see exactly the data that existed at snapshot time, even as the writer continues appending new data.

Sources: [src/capture.rs:871-878](), [src/capture.rs:911-962](), [src/database/counter.rs:157-161]()

## Memory and Storage Efficiency

The database system achieves efficiency through several mechanisms:

### Block-Aligned Storage
- All stream data stored in power-of-2 sized blocks (default 16KB)
- Enables efficient memory mapping with page alignment
- Reduces memory fragmentation

### Delta Compression
- Compact indexes use variable-width delta encoding
- Typical 60-80% space savings for monotonic sequences
- Automatic segment boundaries when delta width grows

### Lock-Free Concurrency
- Single writer, multiple readers without locks
- Atomic counters coordinate between threads
- ArcSwap enables lock-free data structure updates

### Memory Mapping
- Large data accessed through OS virtual memory system
- LRU cache prevents excessive mapping overhead
- Copy-on-write sharing between reader processes

Sources: [src/database/stream.rs:28-29](), [src/database/compact_index.rs:232-272](), [src/capture.rs:828-869]()

---

# Page: File Formats and I/O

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

# Page: USB Protocol Analysis

# USB Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer-test-bad-cable/capture.pcap](tests/analyzer-test-bad-cable/capture.pcap)
- [tests/analyzer-test-bad-cable/reference.txt](tests/analyzer-test-bad-cable/reference.txt)
- [tests/emf2022-badge/devices-reference.txt](tests/emf2022-badge/devices-reference.txt)
- [tests/emf2022-badge/reference.txt](tests/emf2022-badge/reference.txt)
- [tests/hackrf-connect/reference.txt](tests/hackrf-connect/reference.txt)
- [tests/hackrf-dfu-enum/capture.pcap](tests/hackrf-dfu-enum/capture.pcap)
- [tests/hackrf-dfu-enum/reference.txt](tests/hackrf-dfu-enum/reference.txt)
- [tests/hackrf-restart-failure/reference.txt](tests/hackrf-restart-failure/reference.txt)
- [tests/iso-unambiguous/capture.pcap](tests/iso-unambiguous/capture.pcap)
- [tests/iso-unambiguous/devices-reference.txt](tests/iso-unambiguous/devices-reference.txt)
- [tests/iso-unambiguous/reference.txt](tests/iso-unambiguous/reference.txt)
- [tests/ksolti-core-enum/devices-reference.txt](tests/ksolti-core-enum/devices-reference.txt)
- [tests/mouse/devices-reference.txt](tests/mouse/devices-reference.txt)
- [tests/mouse/reference.txt](tests/mouse/reference.txt)
- [tests/split-enum/capture.pcap](tests/split-enum/capture.pcap)
- [tests/split-enum/devices-reference.txt](tests/split-enum/devices-reference.txt)
- [tests/split-enum/reference.txt](tests/split-enum/reference.txt)
- [tests/split-poll/capture.pcap](tests/split-poll/capture.pcap)
- [tests/split-poll/reference.txt](tests/split-poll/reference.txt)
- [tests/ui/split-poll-step/reference.txt](tests/ui/split-poll-step/reference.txt)

</details>



This document explains how Packetry analyzes USB 2.0 protocol traffic, covering packet-level decoding, transaction reconstruction, device enumeration analysis, and higher-level transfer interpretation. For information about the capture system that feeds data into the protocol analyzer, see [USB Capture and Decoding System](#4.1). For details about the user interface that displays analyzed protocol information, see [User Interface System](#4.3).

## USB Protocol Fundamentals

USB 2.0 communication occurs in a hierarchical structure that Packetry analyzes at multiple layers. The protocol stack consists of packets (lowest level), transactions (groups of related packets), and transfers (complete operations).

```mermaid
graph TD
    Transfer["USB Transfer<br/>(Complete Operation)"] --> Transaction1["Transaction 1"]
    Transfer --> Transaction2["Transaction 2"] 
    Transfer --> TransactionN["Transaction N"]
    
    Transaction1 --> Packet1["SETUP Packet"]
    Transaction1 --> Packet2["DATA0 Packet"]
    Transaction1 --> Packet3["ACK Packet"]
    
    Transaction2 --> Packet4["IN Packet"]
    Transaction2 --> Packet5["DATA1 Packet"]
    Transaction2 --> Packet6["ACK Packet"]
    
    subgraph "Protocol Analysis Layers"
        PacketLayer["Packet Layer<br/>PID, CRC, Data"]
        TransactionLayer["Transaction Layer<br/>SETUP/IN/OUT + Response"]
        TransferLayer["Transfer Layer<br/>Control/Bulk/Interrupt/Iso"]
    end
```

Sources: [tests/mouse/reference.txt:1-50](), [tests/hackrf-connect/reference.txt:120-145]()

## Protocol Layer Analysis

Packetry's `Decoder` analyzes USB traffic by reconstructing the protocol hierarchy from captured packets. The analysis distinguishes between different packet types and their roles in forming complete transactions.

```mermaid
graph LR
    RawPackets["Raw USB Packets"] --> Decoder["decoder::Decoder"]
    Decoder --> PacketType["Packet Classification"]
    
    PacketType --> SOF["SOF Packets<br/>(Frame Timing)"]
    PacketType --> Token["Token Packets<br/>(SETUP/IN/OUT)"]
    PacketType --> Data["Data Packets<br/>(DATA0/DATA1)"]
    PacketType --> Handshake["Handshake Packets<br/>(ACK/NAK/STALL)"]
    
    Token --> TransactionBuilder["Transaction Reconstruction"]
    Data --> TransactionBuilder
    Handshake --> TransactionBuilder
    
    TransactionBuilder --> CompleteTx["Complete Transactions"]
    CompleteTx --> TransferAnalysis["Transfer Analysis"]
```

The decoder identifies packet types by their Packet ID (PID) and validates packet integrity using CRC fields. Each packet contains timing information and endpoint addressing that enables transaction reconstruction.

| Packet Type | Purpose | Example from Capture |
|-------------|---------|---------------------|
| SOF | Frame timing synchronization | `SOF packet with frame number 597, CRC 07` |
| SETUP | Control transfer initiation | `SETUP packet on 0.0, CRC 02` |
| IN/OUT | Data transfer direction | `IN packet on 4.1, CRC 13` |
| DATA0/DATA1 | Payload with toggle bit | `DATA0 packet with CRC 94DD and 8 data bytes` |
| ACK/NAK/STALL | Transaction status | `ACK packet`, `NAK packet` |

Sources: [tests/mouse/reference.txt:5-15](), [tests/emf2022-badge/reference.txt:3-8](), [src/decoder.rs](), [src/usb.rs]()

## Device Enumeration Process

USB device enumeration follows a standardized sequence that Packetry tracks and displays as high-level operations. The process involves multiple control transfers to retrieve device information and configure the device for operation.

```mermaid
sequenceDiagram
    participant Host
    participant Device["USB Device<br/>(Address 0)"]
    participant ConfiguredDevice["USB Device<br/>(Assigned Address)"]
    
    Host->>Device: Get Device Descriptor (64 bytes max)
    Device->>Host: Device Descriptor (partial)
    
    Host->>Device: Set Address (assign unique address)
    Device->>Host: ACK
    
    Host->>ConfiguredDevice: Get Device Descriptor (full)
    ConfiguredDevice->>Host: Complete Device Descriptor
    
    Host->>ConfiguredDevice: Get Configuration Descriptor
    ConfiguredDevice->>Host: Configuration Descriptor
    
    Host->>ConfiguredDevice: Get String Descriptors
    ConfiguredDevice->>Host: Manufacturer, Product, Serial
    
    Host->>ConfiguredDevice: Set Configuration
    ConfiguredDevice->>Host: Device Ready
```

The enumeration process appears in Packetry's analysis as hierarchical entries like:

- `Getting device descriptor #0 for device 0, reading 18 of 64 requested bytes`
- `Setting address to 4 for device 0`  
- `Getting configuration descriptor #0 for device 4, reading 9 bytes`
- `Setting configuration 1 for device 4`

Sources: [tests/mouse/reference.txt:4-34](), [tests/hackrf-connect/reference.txt:120-200](), [tests/emf2022-badge/devices-reference.txt:1-50]()

## Transfer Types and Transaction Analysis

Packetry recognizes and analyzes the four USB transfer types, each optimized for different communication patterns and reliability requirements.

### Control Transfers

Control transfers use a three-phase protocol for device configuration and command execution. Each control transfer consists of a SETUP transaction, optional DATA transactions, and a STATUS transaction.

```mermaid
graph LR
    Setup["SETUP Transaction<br/>[SETUP][DATA0][ACK]"] --> DataPhase["Data Phase<br/>(Optional)"]
    DataPhase --> DataIn["IN Transaction<br/>[IN][DATA1][ACK]"]
    DataPhase --> DataOut["OUT Transaction<br/>[OUT][DATA0][ACK]"]
    DataIn --> Status["STATUS Transaction<br/>[OUT][DATA1][ACK]"]
    DataOut --> Status2["STATUS Transaction<br/>[IN][DATA1][ACK]"]
```

### Interrupt Transfers

Interrupt transfers provide guaranteed bandwidth for time-sensitive data like HID reports. Packetry tracks polling patterns and successful data deliveries.

Example from mouse capture:
```
Polling 423 times for interrupt transfer on endpoint 4.1 IN
├── IN transaction on 4.1, NAK (422 times)
└── IN transaction on 4.1 with 7 data bytes, ACK: [01, 00, FF, 0F, 00, 00, 00]
```

### Bulk and Isochronous Transfers

Bulk transfers handle large data volumes without timing guarantees, while isochronous transfers provide real-time streaming with no error recovery. The `iso-unambiguous` test demonstrates isochronous endpoint analysis for audio devices.

Sources: [tests/mouse/reference.txt:303-398](), [tests/iso-unambiguous/devices-reference.txt:78-163](), [tests/hackrf-restart-failure/reference.txt:1-10]()

## USB Descriptors and Device Information

Packetry parses and displays USB descriptors that define device capabilities and configuration. The descriptor hierarchy provides complete device characterization.

```mermaid
graph TD
    DeviceDesc["Device Descriptor<br/>usb::DeviceDescriptor"] --> ConfigDesc["Configuration Descriptor"]
    ConfigDesc --> InterfaceDesc["Interface Descriptor"]
    InterfaceDesc --> EndpointDesc["Endpoint Descriptor"]
    
    DeviceDesc --> StringDesc["String Descriptors<br/>(Manufacturer, Product, Serial)"]
    InterfaceDesc --> ClassDesc["Class-Specific Descriptors<br/>(HID, Audio, etc.)"]
    
    subgraph "Descriptor Fields"
        VendorID["Vendor ID<br/>(e.g., 0x1BCF)"]
        ProductID["Product ID<br/>(e.g., 0x0005)"]
        DeviceClass["Device Class<br/>(HID, Audio, CDC)"]
        Endpoints["Endpoint Configuration<br/>(Address, Type, Max Packet)"]
    end
```

Example descriptor analysis from mouse device:

| Field | Value | Meaning |
|-------|-------|---------|
| Vendor ID | `0x1BCF` | Sunplus Innovation Technology |
| Product ID | `0x0005` | Optical Mouse |
| Device Class | `0x03` | Human Interface Device |
| Max Packet Size | `7 bytes` | Endpoint 1 IN packet size |
| Polling Interval | `0x0A` | 10ms interrupt interval |

Sources: [tests/mouse/devices-reference.txt:1-52](), [tests/emf2022-badge/devices-reference.txt:112-222](), [tests/ksolti-core-enum/devices-reference.txt:1-50]()

## Error Detection and Protocol Violations

Packetry identifies various protocol errors and non-standard conditions that can occur during USB communication. Error detection helps diagnose hardware issues and protocol violations.

Common error types detected:

- **Malformed Packets**: Invalid PID or corrupted data
- **CRC Errors**: Data integrity failures  
- **Protocol Violations**: Unexpected packet sequences
- **Timeout Conditions**: Missing responses or excessive NAKs

Example error detection:
```
1 invalid groups
└── 1 malformed packet
    └── Malformed packet (invalid PID) of 1 byte: [FF]
```

The `analyzer-test-bad-cable` test demonstrates how Packetry handles degraded signal conditions and protocol errors caused by hardware issues.

Sources: [tests/mouse/reference.txt:1-3](), [tests/analyzer-test-bad-cable/reference.txt:1-50](), [tests/hackrf-restart-failure/reference.txt:1-20]()

## Split Transactions and USB Hubs

USB 2.0 hubs use split transactions to support low/full-speed devices on high-speed buses. Packetry analyzes the complete split transaction protocol including start and complete phases.

```mermaid
sequenceDiagram
    participant Host
    participant Hub["USB Hub<br/>(High Speed)"]
    participant Device["Low Speed Device<br/>(via Hub Port)"]
    
    Host->>Hub: SPLIT Start Transaction
    Hub->>Device: Low Speed Transaction
    Host->>Hub: SPLIT Complete Transaction  
    Hub->>Host: Transaction Result
    
    Note over Host,Device: Split transaction enables<br/>mixed-speed USB networks
```

Split transaction analysis example:
```
Starting low speed interrupt transaction on hub 12 port 2
├── SPLIT packet starting low speed interrupt transaction on hub 12 port 2
└── IN packet on 14.1, CRC 0A

Completing low speed interrupt transaction on hub 12 port 2  
├── SPLIT packet completing low speed interrupt transaction on hub 12 port 2
├── IN packet on 14.1, CRC 0A
└── NAK packet
```

Sources: [tests/split-poll/reference.txt:1-50](), [tests/split-enum/reference.txt:120-200](), [tests/ui/split-poll-step/reference.txt:1-30]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/cli.rs](src/cli.rs)
- [src/main.rs](src/main.rs)
- [tests/hackrf-connect/capture.pcap](tests/hackrf-connect/capture.pcap)
- [vcpkg.json](vcpkg.json)
- [wix/main.wxs](wix/main.wxs)

</details>



This guide provides essential information for developers contributing to Packetry, covering development environment setup, build processes, testing frameworks, and deployment workflows. It focuses on the practical aspects of working with the codebase rather than end-user functionality.

For information about building and testing specifics, see [Building and Testing](#7.1). For details about the automated UI testing system, see [UI Testing Framework](#7.2). For continuous integration and deployment processes, see [CI/CD and Deployment](#7.3).

## Development Environment Overview

Packetry is built using Rust with a GTK4 frontend and requires specific system dependencies for development. The project supports cross-platform development on Linux, macOS, and Windows with different dependency management approaches for each platform.

### Development Pipeline

```mermaid
graph TB
    subgraph "Development Environment"
        Dev["Developer Workstation"]
        Rust["Rust Toolchain<br/>stable + 1.83"]
        GTK["GTK4 Dependencies"]
        Tools["Additional Tools<br/>cargo-all-features<br/>cargo-wix<br/>cargo-license"]
    end
    
    subgraph "Source Code"
        Main["src/main.rs<br/>Application Entry"]
        CLI["src/cli.rs<br/>CLI Wrapper"]
        Backend["src/backend/<br/>Hardware Abstraction"]
        UI["src/ui/<br/>GTK4 Interface"]
        Core["src/capture.rs<br/>src/decoder.rs<br/>Core Logic"]
    end
    
    subgraph "Build System"
        Cargo["Cargo.toml<br/>Package Definition"]
        Build["Built.rs<br/>Build Script"]
        Features["Feature Flags<br/>step-decoder<br/>record-ui-test<br/>fuzzer"]
        VCPKG["vcpkg.json<br/>Windows Dependencies"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>cargo test"]
        UITests["UI Tests<br/>tests/ui/"]
        Fuzzing["Fuzzing<br/>src/fuzzer.rs"]
        HITL["Hardware Tests<br/>src/testing.rs"]
    end
    
    subgraph "CI/CD"
        GHA[".github/workflows/rust.yml<br/>GitHub Actions"]
        CrossPlatform["Linux/macOS/Windows<br/>Multiple Rust Versions"]
        Artifacts["Binary Artifacts<br/>Windows Installer"]
    end
    
    Dev --> Rust
    Dev --> GTK
    Dev --> Tools
    
    Rust --> Main
    Main --> CLI
    Main --> Backend
    Main --> UI
    Main --> Core
    
    Cargo --> Build
    Cargo --> Features
    VCPKG --> Build
    
    Core --> UnitTests
    UI --> UITests
    Core --> Fuzzing
    Backend --> HITL
    
    Build --> GHA
    GHA --> CrossPlatform
    CrossPlatform --> Artifacts
```

**Sources:** [Cargo.toml:1-160](), [src/main.rs:1-147](), [.github/workflows/rust.yml:1-217](), [vcpkg.json:1-4]()

### Core Module Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        main_rs["main.rs<br/>GTK Application Setup"]
        cli_rs["cli.rs<br/>Console Wrapper"]
        version_rs["version.rs<br/>Build Information"]
    end
    
    subgraph "User Interface"
        ui_mod["ui/mod.rs<br/>UI Controller"]
        ui_window["ui/window.rs<br/>Main Window"]
        ui_model["ui/model.rs<br/>Data Models"]
        ui_widget["ui/item_widget.rs<br/>Custom Widgets"]
    end
    
    subgraph "Core Engine"
        capture_rs["capture.rs<br/>CaptureWriter/Reader"]
        decoder_rs["decoder.rs<br/>USB Protocol Decoder"]
        item_rs["item.rs<br/>Data Item Types"]
        usb_rs["usb.rs<br/>USB Definitions"]
    end
    
    subgraph "Hardware Backends"
        backend_mod["backend/mod.rs<br/>Backend Trait"]
        cynthion_rs["backend/cynthion.rs<br/>Cynthion Implementation"]
        ice40_rs["backend/ice40usbtrace.rs<br/>iCE40 Implementation"]
    end
    
    subgraph "Storage Layer"
        database_mod["database/mod.rs<br/>Storage Primitives"]
        compact_index["database/compact_index.rs<br/>Compressed Indexes"]
        data_stream["database/data_stream.rs<br/>Typed Streams"]
        file_rs["file.rs<br/>PCAP I/O"]
    end
    
    subgraph "Testing Infrastructure"
        testing_rs["testing.rs<br/>Hardware Testing"]
        fuzzer_rs["fuzzer.rs<br/>Decoder Fuzzing"]
        ui_tests["tests/ui/<br/>UI Test Cases"]
    end
    
    main_rs --> ui_mod
    main_rs --> testing_rs
    cli_rs --> main_rs
    
    ui_mod --> ui_window
    ui_mod --> ui_model
    ui_window --> ui_widget
    ui_model --> capture_rs
    
    capture_rs --> decoder_rs
    capture_rs --> database_mod
    decoder_rs --> usb_rs
    decoder_rs --> item_rs
    
    capture_rs --> backend_mod
    backend_mod --> cynthion_rs
    backend_mod --> ice40_rs
    
    database_mod --> compact_index
    database_mod --> data_stream
    ui_mod --> file_rs
    file_rs --> database_mod
    
    decoder_rs --> fuzzer_rs
    ui_mod --> ui_tests
    backend_mod --> testing_rs
```

**Sources:** [src/main.rs:22-33](), [Cargo.toml:145-156]()

## Build System Configuration

The build system uses Cargo with platform-specific dependency management and multiple feature flags for different development and testing scenarios.

### Package Configuration

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| Main Package | Core application definition | [Cargo.toml:1-25]() |
| Build Dependencies | Build-time tools and info | [Cargo.toml:26-27]() |
| Runtime Dependencies | Core application dependencies | [Cargo.toml:29-61]() |
| Dev Dependencies | Testing and development tools | [Cargo.toml:62-72]() |
| Platform Dependencies | OS-specific requirements | [Cargo.toml:73-74]() |

### Feature Flags for Development

The project includes several feature flags specifically for development and debugging:

| Feature | Purpose | Usage |
|---------|---------|-------|
| `step-decoder` | Single-step packet debugging | TCP port 46563 for manual stepping |
| `record-ui-test` | UI test case recording | Generates `actions.json` and `output.txt` |
| `debug-region-map` | TreeListModel debugging | Prints region map changes to stdout |
| `fuzzer` | Decoder fuzzing target | Enables fuzzer example binary |

**Sources:** [Cargo.toml:80-143]()

## Development Workflow

### Local Development Setup

1. **Install Rust toolchain**: Supports stable and minimum version 1.83
2. **Install system dependencies**: GTK4 development libraries
3. **Platform-specific setup**:
   - Linux: `libgtk-4-dev build-essential`
   - macOS: `brew install gtk4`
   - Windows: vcpkg for GTK4 and dependencies

### Testing Strategy

```mermaid
graph LR
    subgraph "Test Types"
        Unit["Unit Tests<br/>cargo test"]
        UI["UI Tests<br/>Replay Framework"]
        Fuzz["Fuzzing<br/>Decoder Robustness"]
        HITL["Hardware Tests<br/>--test-cynthion"]
    end
    
    subgraph "Test Execution"
        Local["Local Development<br/>cargo test"]
        CI["CI Environment<br/>xvfb-run on Linux"]
        Manual["Manual Testing<br/>Hardware Required"]
    end
    
    subgraph "Test Data"
        Captures["Test Captures<br/>tests/*/capture.pcap"]
        Actions["UI Actions<br/>tests/ui/*/actions.json"]
        Reference["Expected Output<br/>tests/ui/*/reference.txt"]
    end
    
    Unit --> Local
    Unit --> CI
    
    UI --> Local
    UI --> CI
    UI --> Actions
    UI --> Reference
    
    Fuzz --> Local
    Fuzz --> CI
    
    HITL --> Manual
    HITL --> Captures
```

**Sources:** [.github/workflows/rust.yml:155-172](), [src/main.rs:67-69](), [tests/hackrf-connect/capture.pcap:1-6]()

### Continuous Integration Pipeline

The CI system builds and tests across multiple platforms and Rust versions:

| Stage | Linux | macOS | Windows |
|-------|-------|-------|---------|
| Build | ✓ | ✓ | ✓ |
| Test | xvfb-run | native | native |
| Fuzzing | ✓ | ✓ | ✗ |
| Installer | ✗ | ✗ | WiX MSI |

The Windows build includes additional steps for license gathering and installer generation using the WiX toolset.

**Sources:** [.github/workflows/rust.yml:53-217](), [wix/main.wxs:1-233]()

## Development Tools and Utilities

### CLI Wrapper Architecture

The project includes a CLI wrapper binary to handle console output on Windows, where GUI applications cannot normally write to the console.

```mermaid
graph LR
    subgraph "Binary Structure"
        CLI["packetry-cli<br/>Console Wrapper"]
        Main["packetry<br/>Main Application"]
    end
    
    subgraph "Windows Behavior"
        Console["Console Mode<br/>PACKETRY_ATTACH_CONSOLE"]
        GUI["GUI Mode<br/>Normal Launch"]
    end
    
    subgraph "Unix Behavior"
        Direct["Direct Execution<br/>Single Binary"]
    end
    
    CLI --> Main
    CLI --> Console
    Main --> GUI
    Direct --> Main
```

**Sources:** [src/cli.rs:1-48](), [src/main.rs:56-61]()

### Fuzzing Infrastructure

The project includes a dedicated fuzzing target for testing decoder robustness:

- **Fuzzer Binary**: Built with `cargo +nightly rustc --features fuzzer --example fuzzer`
- **Coverage**: Uses LLVM sanitizer coverage for guided fuzzing
- **Target**: Focuses on USB packet decoder logic in [src/decoder.rs]()

**Sources:** [Cargo.toml:125-143](), [.github/workflows/rust.yml:166-172]()

This development guide provides the foundation for contributing to Packetry. For detailed build instructions, testing procedures, and deployment processes, refer to the dedicated subpages linked above.

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [screenshot.png](screenshot.png)
- [src/main.rs](src/main.rs)
- [tests/double-setup/capture.pcap](tests/double-setup/capture.pcap)
- [tests/double-setup/devices-reference.txt](tests/double-setup/devices-reference.txt)
- [tests/double-setup/reference.txt](tests/double-setup/reference.txt)
- [tests/tests.txt](tests/tests.txt)
- [wix/manual-licenses/LICENSE-dark-light-1.1.1.txt](wix/manual-licenses/LICENSE-dark-light-1.1.1.txt)
- [wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt](wix/manual-licenses/LICENSE-malloc_buf-0.0.6.txt)
- [wix/rust_licenses.py](wix/rust_licenses.py)

</details>



This document provides comprehensive instructions for building Packetry from source, running its test suite, and understanding the development workflow. It covers build system configuration, testing infrastructure, debugging features, and packaging processes.

For information about CI/CD pipelines and automated deployment, see [CI/CD and Deployment](#7.3). For details about the UI testing framework specifically, see [UI Testing Framework](#7.2).

## Build System Overview

Packetry uses Cargo as its primary build system with additional tooling for cross-platform packaging and dependency management. The build process generates version information, handles platform-specific requirements, and supports multiple build targets.

```mermaid
graph TB
    subgraph "Source Code"
        MainSrc["src/main.rs<br/>Main Binary"]
        CliSrc["src/cli.rs<br/>CLI Wrapper"] 
        BuildScript["src/build.rs<br/>Build Script"]
        CargoToml["Cargo.toml<br/>Package Config"]
    end
    
    subgraph "Build Process"
        CargoCheck["cargo check<br/>Syntax Validation"]
        CargoBuild["cargo build<br/>Compilation"]
        CargoTest["cargo test<br/>Test Execution"]
        BuiltCrate["built crate<br/>Version Info"]
    end
    
    subgraph "Outputs"
        PacketryBin["packetry<br/>Main Executable"]
        PacketryCliBin["packetry-cli<br/>CLI Executable"]
        FuzzerBin["fuzzer<br/>Fuzzing Target"]
        TestResults["Test Results<br/>Coverage Reports"]
    end
    
    subgraph "Dependencies"
        Gtk4["GTK4 Headers<br/>System Package"]
        RustToolchain["Rust 1.83+<br/>Toolchain"]
        PkgConfig["pkg-config<br/>Build Tool"]
    end
    
    CargoToml --> CargoBuild
    BuildScript --> BuiltCrate
    BuiltCrate --> CargoBuild
    MainSrc --> PacketryBin
    CliSrc --> PacketryCliBin
    
    RustToolchain --> CargoBuild
    Gtk4 --> CargoBuild
    PkgConfig --> CargoBuild
    
    CargoBuild --> PacketryBin
    CargoBuild --> PacketryCliBin
    CargoTest --> TestResults
```

**Build System Components:**
- `cargo build` - Primary compilation using Rust toolchain
- `src/build.rs` - Build script for generating build-time information  
- `built` crate - Captures Git info, dependency versions, and build metadata
- GTK4 binding compilation via `gtk-rs` crates

Sources: [Cargo.toml:1-160](), [src/main.rs:16-20](), [README.md:13-56]()

## Prerequisites and Environment Setup

### System Requirements

| Platform | Rust Version | GTK Version | Additional Requirements |
|----------|-------------|-------------|------------------------|
| Linux | 1.83+ | 4.12+ | `build-essential`, `libgtk-4-dev` |
| macOS | 1.83+ | 4.12+ | Homebrew, `gtk4` package |
| Windows | 1.83+ | 4.12+ | MSVC or GNU toolchain |

### Installation Commands

**Debian/Ubuntu:**
```bash
apt install rustc cargo build-essential libgtk-4-dev
```

**Fedora:**
```bash
yum install rust cargo make gcc gcc-c++ gtk4-devel pango-devel
```

**macOS:**
```bash
brew install gtk4
```

The application performs GTK version validation at runtime, requiring minimum version 4.12.0 as defined in [src/main.rs:36]().

Sources: [README.md:28-56](), [src/main.rs:36](), [src/main.rs:98-133]()

## Build Configuration and Targets

### Primary Build Targets

Packetry defines multiple build targets in `Cargo.toml`:

```mermaid
graph LR
    subgraph "Build Targets"
        MainBin["[[bin]]<br/>name: packetry<br/>path: src/main.rs"]
        CliBin["[[bin]]<br/>name: packetry-cli<br/>path: src/cli.rs"]  
        FuzzerExample["[[example]]<br/>name: fuzzer<br/>path: src/fuzzer.rs"]
    end
    
    subgraph "Feature Gates"
        StepDecoder["step-decoder<br/>TCP Debug Server"]
        RecordUiTest["record-ui-test<br/>UI Test Recording"]
        DebugRegionMap["debug-region-map<br/>Model Debugging"]
        FuzzerFeature["fuzzer<br/>Fuzzing Target"]
    end
    
    MainBin --> StepDecoder
    MainBin --> RecordUiTest
    MainBin --> DebugRegionMap
    FuzzerExample --> FuzzerFeature
```

### Build Commands

**Standard Build:**
```bash
cargo build --release
```

**Development Build:**
```bash  
cargo build
```

**With Debugging Features:**
```bash
# Enable UI test recording
cargo build --features record-ui-test

# Enable decoder stepping
cargo build --features step-decoder
```

**Important:** Never use `--all-features` for production builds, as all optional features are debug-only and will degrade normal operation.

Sources: [Cargo.toml:145-156](), [README.md:25](), [Cargo.toml:76-143]()

## Test Infrastructure

### Test Suite Organization

```mermaid
graph TB
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Inline in src/"]
        IntegrationTests["Integration Tests<br/>tests/ directory"]
        UiTests["UI Tests<br/>Automated replay"]
        HardwareTests["Hardware Tests<br/>--test-cynthion"]
    end
    
    subgraph "Test Data"
        TestsList["tests/tests.txt<br/>Test Case Registry"]
        CaptureFiles["*.pcap files<br/>Test Captures"]
        ReferenceOutput["reference.txt<br/>Expected Output"]
        DevicesReference["devices-reference.txt<br/>Device Expectations"]
    end
    
    subgraph "Test Execution"
        CargoTestCmd["cargo test<br/>Standard Tests"]
        UiTestFramework["UI Test Framework<br/>Action Replay"]
        CynthionTest["test_cynthion()<br/>Hardware Validation"]
    end
    
    TestsList --> IntegrationTests
    CaptureFiles --> IntegrationTests
    ReferenceOutput --> UiTests
    DevicesReference --> UiTests
    
    UnitTests --> CargoTestCmd
    IntegrationTests --> CargoTestCmd
    UiTests --> UiTestFramework
    HardwareTests --> CynthionTest
```

### Running Tests

**All Tests:**
```bash
cargo test
```

**Hardware Testing:**
```bash
cargo run -- --test-cynthion
```

**UI Test Recording:**
```bash
cargo run --features record-ui-test
```

**Fuzzing:**
```bash
cargo +nightly rustc --features fuzzer --example fuzzer -- \
    -C passes='sancov-module' \
    -C llvm-args='-sanitizer-coverage-level=3' \
    -C llvm-args='-sanitizer-coverage-inline-8bit-counters' \
    -Z sanitizer=address
```

Sources: [tests/tests.txt:1-16](), [src/main.rs:67-69](), [Cargo.toml:130-142]()

## Development Features and Debugging

### Debug Feature Flags

| Feature | Purpose | Usage |
|---------|---------|--------|
| `step-decoder` | TCP debug server on port 46563 | Single-step packet processing |
| `record-ui-test` | UI action recording | Generate test cases |
| `debug-region-map` | TreeListModel debugging | Internal data structure logging |
| `fuzzer` | Fuzzing infrastructure | Security testing |

### Hardware Testing Integration

The `test_cynthion()` function provides hardware validation:

```mermaid
graph LR
    TestCommand["--test-cynthion<br/>Command Line"] --> TestFunction["test_cynthion()<br/>src/testing.rs"]
    SaveOption["--save-captures<br/>Optional Flag"] --> TestFunction
    TestFunction --> HardwareValidation["Hardware Detection<br/>and Validation"]
    TestFunction --> CaptureValidation["Capture Functionality<br/>Testing"]
```

**Hardware Test Execution:**
```bash
# Basic hardware test
./packetry --test-cynthion

# Test with capture saving
./packetry --test-cynthion --save-captures
```

Sources: [src/main.rs:67-69](), [Cargo.toml:82-143]()

## Version and Build Information

### Build-time Information Generation

The build process captures comprehensive metadata using the `built` crate:

```mermaid
graph TB
    subgraph "Build Script"
        BuildRs["src/build.rs<br/>Build Script"]
        BuiltCrate["built crate<br/>Metadata Generator"]
    end
    
    subgraph "Generated Info"
        GitInfo["Git Commit Hash<br/>Branch Information"]
        CargoLock["Dependency Versions<br/>Cargo.lock Data"]
        BuildTime["Build Timestamp<br/>Compiler Version"]
        VersionData["Version Strings<br/>Feature Flags"]
    end
    
    subgraph "Runtime Access"
        VersionModule["built module<br/>src/main.rs:17-20"]
        VersionCmd["--version command<br/>Runtime Output"]
        VersionInfo["version_info()<br/>src/version.rs"]
    end
    
    BuildRs --> BuiltCrate
    BuiltCrate --> GitInfo
    BuiltCrate --> CargoLock
    BuiltCrate --> BuildTime
    BuiltCrate --> VersionData
    
    GitInfo --> VersionModule
    CargoLock --> VersionModule
    BuildTime --> VersionModule
    VersionData --> VersionModule
    
    VersionModule --> VersionCmd
    VersionModule --> VersionInfo
```

**Version Information Access:**
```bash
# Basic version
./packetry --version

# Detailed version with dependencies  
./packetry --version --dependencies
```

Sources: [Cargo.toml:14](), [Cargo.toml:26-27](), [src/main.rs:16-20](), [src/main.rs:63-66]()

## Cross-Platform Considerations

### Platform-Specific Build Requirements

**Windows Console Handling:**
- Uses `winapi` crate for console attachment
- Special handling in `packetry-cli` wrapper for console applications
- `#![windows_subsystem = "windows"]` directive prevents console window

**macOS Testing:**
- Special test dependencies: `procspawn`, `ctor`
- Platform-specific test initialization with `#[cfg(all(test, target_os="macos"))]`

**GTK Runtime Validation:**
Packetry validates GTK availability and version at startup, displaying error dialogs for incompatible versions.

Sources: [src/main.rs:3-4](), [src/main.rs:56-61](), [src/main.rs:98-133](), [Cargo.toml:69-74]()

## Packaging and Distribution

### License Management

The build system includes comprehensive license validation via `wix/rust_licenses.py`:

```mermaid
graph TB
    subgraph "License Validation"
        CargoLicense["cargo license<br/>Dependency Analysis"]
        CargoVendor["cargo vendor<br/>Source Download"]
        LicenseScript["rust_licenses.py<br/>Validation Script"]
    end
    
    subgraph "License Categories"
        AcceptedLicenses["Accepted Licenses<br/>MIT, BSD, BSL-1.0"]
        ConditionalLicenses["Conditional Licenses<br/>Apache-2.0 variants"]
        ValidatedPackages["Validated Packages<br/>Manual review"]
    end
    
    subgraph "Output"
        LicenseFiles["wix/full-licenses/<br/>License Text Files"]
        ManualLicenses["wix/manual-licenses/<br/>Manually Collected"]
    end
    
    CargoLicense --> LicenseScript
    CargoVendor --> LicenseScript
    LicenseScript --> AcceptedLicenses
    LicenseScript --> ConditionalLicenses
    LicenseScript --> ValidatedPackages
    
    AcceptedLicenses --> LicenseFiles
    ConditionalLicenses --> LicenseFiles
    ManualLicenses --> LicenseFiles
```

**License Validation Process:**
1. Extract dependency licenses with `cargo license`
2. Download sources with `cargo vendor`  
3. Validate against approved license list
4. Copy license files to distribution directory

Sources: [wix/rust_licenses.py:1-159](), [wix/manual-licenses/]()

---

# Page: UI Testing Framework

# UI Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ui/capture.rs](src/ui/capture.rs)
- [src/ui/model.rs](src/ui/model.rs)
- [src/ui/test_replay.rs](src/ui/test_replay.rs)
- [src/ui/tree_list_model.rs](src/ui/tree_list_model.rs)
- [tests/ui/emf2022-badge/actions.json](tests/ui/emf2022-badge/actions.json)
- [tests/ui/emf2022-badge/reference.txt](tests/ui/emf2022-badge/reference.txt)
- [tests/ui/mouse-step/actions.json](tests/ui/mouse-step/actions.json)
- [tests/ui/mouse-step/reference.txt](tests/ui/mouse-step/reference.txt)
- [tests/ui/split-poll-step/actions.json](tests/ui/split-poll-step/actions.json)
- [tests/ui/tests.txt](tests/ui/tests.txt)

</details>



## Purpose and Scope

Packetry's UI Testing Framework provides automated testing of the GTK4-based user interface through a record-and-replay system. The framework captures user interactions with traffic views and device lists, then replays these interactions to validate UI behavior against reference outputs. This system ensures UI consistency across development cycles and platforms.

For information about building and running tests in general, see [Building and Testing](#7.1). For details about the underlying UI system being tested, see [User Interface System](#4.3).

## Architecture Overview

The UI testing framework operates on a record-and-replay model where user interactions are serialized as JSON actions and replayed against the live UI to verify expected behavior.

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        TestRunner["test_replay::run_test()"]
        GTKApp["GTK Application"]
        CheckReplays["check_replays()"]
    end
    
    subgraph "Test Data"
        TestsList["tests/ui/tests.txt"]
        ActionsJSON["tests/ui/*/actions.json"]
        ReferenceFiles["tests/ui/*/reference.txt"]
        OutputFiles["tests/ui/*/output.txt"]
    end
    
    subgraph "Action System"
        UiAction["UiAction enum"]
        ActionDeserializer["serde_json::Deserializer"]
        ActionProcessor["Action Processing Loop"]
    end
    
    subgraph "UI Integration"
        UserInterface["UserInterface"]
        Recording["RecordUi"]
        CaptureSystem["Capture/Decoder"]
        ModelUpdate["Model Updates"]
    end
    
    TestRunner --> GTKApp
    GTKApp --> CheckReplays
    CheckReplays --> TestsList
    CheckReplays --> ActionsJSON
    CheckReplays --> ActionDeserializer
    ActionDeserializer --> UiAction
    UiAction --> ActionProcessor
    ActionProcessor --> UserInterface
    UserInterface --> Recording
    Recording --> OutputFiles
    ActionProcessor --> CaptureSystem
    CaptureSystem --> ModelUpdate
    ModelUpdate --> Recording
    OutputFiles -.comparison.- ReferenceFiles
```

Sources: [src/ui/test_replay.rs:52-194](), [tests/ui/tests.txt:1-4]()

## Action Recording and Replay System

### Core Action Types

The testing framework defines specific UI actions that can be recorded and replayed:

```mermaid
graph LR
    subgraph "UiAction Types"
        Open["Open(path)"]
        Update["Update(count)"] 
        SetExpanded["SetExpanded(name, position, expanded)"]
    end
    
    subgraph "File Operations"
        PcapFile["PCAP File"]
        PcapLoader["PcapLoader"]
        Decoder["Decoder"]
    end
    
    subgraph "UI State Changes"
        PacketCount["Packet Count Updates"]
        TreeExpansion["Tree Node Expansion"]
        ViewRefresh["View Refresh"]
    end
    
    Open --> PcapFile
    PcapFile --> PcapLoader
    PcapLoader --> Decoder
    Update --> PacketCount
    PacketCount --> ViewRefresh
    SetExpanded --> TreeExpansion
    TreeExpansion --> ViewRefresh
```

Sources: [src/ui/test_replay.rs:102-175](), [src/ui/record_ui.rs]()

### Replay Processing Flow

The replay system processes actions sequentially, maintaining UI state consistency:

| Action Type | Processing | Side Effects |
|-------------|------------|--------------|
| `Open(path)` | Load PCAP file, reset capture state | Initialize `PcapLoader`, create `Decoder`, update capture snapshot |
| `Update(count)` | Process packets until count reached | Decode packets, update UI models, trigger view refresh |
| `SetExpanded(name, position, expanded)` | Expand/collapse tree nodes | Update tree model, modify region maps, emit model signals |

Sources: [src/ui/test_replay.rs:106-175]()

## Test Data Organization

### Test Suite Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TestsDir["tests/ui/"]
        TestsList["tests.txt"]
        TestCase1["emf2022-badge/"]
        TestCase2["mouse-step/"]
        TestCase3["split-poll-step/"]
    end
    
    subgraph "Test Case Contents"
        Actions["actions.json"]
        Reference["reference.txt"] 
        Output["output.txt"]
        CaptureFile["capture.pcap"]
    end
    
    TestsDir --> TestsList
    TestsDir --> TestCase1
    TestsDir --> TestCase2
    TestsDir --> TestCase3
    TestCase1 --> Actions
    TestCase1 --> Reference
    TestCase1 --> Output
    TestCase1 --> CaptureFile
```

Sources: [tests/ui/tests.txt:1-4](), [src/ui/test_replay.rs:66-98]()

### Action Serialization Format

Actions are stored as newline-delimited JSON objects:

```json
{"Open":"tests/mouse/capture.pcap"}
{"Update":1}
{"SetExpanded":["traffic-hierarchical",0,true]}
{"SetExpanded":["traffic-hierarchical",1,true]}
{"Update":2}
```

Each action represents a discrete UI operation that can be replayed deterministically.

Sources: [tests/ui/mouse-step/actions.json:1-10](), [tests/ui/emf2022-badge/actions.json:1-5]()

## Cross-Platform Testing Considerations

### macOS Threading Constraints

The framework handles platform-specific GTK requirements, particularly on macOS where GTK must run on the main thread:

```mermaid
graph TB
    subgraph "Platform Detection"
        MacOS["#[cfg(target_os=\"macos\")]"]
        NonMacOS["#[cfg(not(target_os=\"macos\"))]"]
    end
    
    subgraph "macOS Execution"
        SpawnTest["spawn_test_replay()"]
        ProcSpawn["procspawn::spawn()"]
        ChildProcess["Child Process"]
        Constructor["#[ctor] on_cargo_test_startup()"]
    end
    
    subgraph "Other Platforms"
        DirectTest["test_replay()"]
        RunTest["run_test()"]
    end
    
    MacOS --> SpawnTest
    SpawnTest --> ProcSpawn
    ProcSpawn --> ChildProcess
    ChildProcess --> Constructor
    Constructor --> RunTest
    
    NonMacOS --> DirectTest
    DirectTest --> RunTest
```

Sources: [src/ui/test_replay.rs:28-50]()

## Integration with UI Models

### Model Testing Hooks

The UI testing framework integrates with Packetry's model system through conditional compilation features:

```mermaid
graph TB
    subgraph "Model System"
        GenericModel["GenericModel trait"]
        TrafficModel["TrafficModel"]
        DeviceModel["DeviceModel"]
        TreeListModel["TreeListModel"]
    end
    
    subgraph "Testing Integration"
        RecordUIFeature["#[cfg(feature=\"record-ui-test\")]"]
        OnItemUpdate["on_item_update callback"]
        RecordingBorrow["recording.borrow_mut()"]
        LogOutput["log_update(), log_open_file()"]
    end
    
    subgraph "State Tracking"
        ExpandedState["set_expanded()"]
        RegionMap["Region Map Updates"]
        ModelSignals["items_changed signals"]
    end
    
    GenericModel --> TrafficModel
    GenericModel --> DeviceModel
    TrafficModel --> TreeListModel
    DeviceModel --> TreeListModel
    
    RecordUIFeature --> OnItemUpdate
    OnItemUpdate --> RecordingBorrow
    RecordingBorrow --> LogOutput
    
    TreeListModel --> ExpandedState
    ExpandedState --> RegionMap
    RegionMap --> ModelSignals
    ModelSignals --> OnItemUpdate
```

Sources: [src/ui/model.rs:3-7](), [src/ui/model.rs:76-77](), [src/ui/tree_list_model.rs:364-366]()

### Tree Expansion Testing

The framework specifically tests tree expansion behavior, which is critical for the hierarchical USB traffic views:

```mermaid
graph LR
    subgraph "Tree Operations"
        SetExpanded["set_expanded()"]
        NodeRef["ItemNodeRc<Item>"]
        Position["u32 position"]
        Expanded["bool expanded"]
    end
    
    subgraph "View Types"
        TrafficViews["traffic-hierarchical\ntraffic-transactions\ntraffic-packets"]
        DeviceView["devices"]
    end
    
    subgraph "Model Updates"
        RegionSplit["Region Splitting"]
        CountUpdate["Total Count Updates"]
        SignalEmit["items_changed emission"]
    end
    
    SetExpanded --> NodeRef
    SetExpanded --> Position
    SetExpanded --> Expanded
    TrafficViews --> SetExpanded
    DeviceView --> SetExpanded
    SetExpanded --> RegionSplit
    RegionSplit --> CountUpdate
    CountUpdate --> SignalEmit
```

Sources: [src/ui/test_replay.rs:195-229](), [src/ui/tree_list_model.rs:417-495]()

## Test Validation and Output Comparison

The framework validates test results by comparing generated output against reference files line-by-line using the `itertools::assert_equal` function. This ensures that UI behavior remains consistent across code changes.

Test output includes detailed logging of:
- File loading operations
- Packet decode progress 
- Tree expansion state changes
- UI model row additions/removals/modifications

Sources: [src/ui/test_replay.rs:177-193](), [tests/ui/mouse-step/reference.txt:1-50]()

---

# Page: CI/CD and Deployment

# CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/cli.rs](src/cli.rs)
- [src/main.rs](src/main.rs)
- [vcpkg.json](vcpkg.json)
- [wix/main.wxs](wix/main.wxs)

</details>



This page documents Packetry's continuous integration and deployment pipeline, including cross-platform builds, testing workflows, and release packaging. It covers the automated build system, artifact generation, and deployment mechanisms used to deliver Packetry to end users.

For information about the testing framework itself, see [UI Testing Framework](#7.2). For general build instructions, see [Building and Testing](#7.1).

## CI/CD Pipeline Overview

Packetry uses GitHub Actions to provide a comprehensive CI/CD pipeline that builds, tests, and packages the application across multiple platforms. The pipeline is triggered by code changes, pull requests, and scheduled runs.

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to Repository"]
        PR["Pull Request"]
        Schedule["Weekly Schedule<br/>(Mondays)"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "CI Jobs"
        Clippy["Clippy Linting<br/>ubuntu-latest"]
        BuildTest["Build and Test<br/>Matrix Job"]
    end
    
    subgraph "Build Matrix"
        Ubuntu["Ubuntu Latest<br/>stable + 1.83"]
        MacOS["macOS Latest<br/>stable + 1.83"] 
        Windows["Windows Latest<br/>stable + 1.83"]
    end
    
    subgraph "Artifact Generation"
        Binaries["Release Binaries<br/>packetry + packetry-cli"]
        WindowsInstaller["Windows MSI Installer<br/>WiX Generated"]
    end
    
    Push --> Clippy
    PR --> Clippy
    Schedule --> Clippy
    Manual --> Clippy
    
    Push --> BuildTest
    PR --> BuildTest
    Schedule --> BuildTest
    Manual --> BuildTest
    
    BuildTest --> Ubuntu
    BuildTest --> MacOS
    BuildTest --> Windows
    
    Ubuntu --> Binaries
    MacOS --> Binaries
    Windows --> Binaries
    Windows --> WindowsInstaller
```

Sources: [.github/workflows/rust.yml:1-217]()

## Cross-Platform Build Configuration

The CI system builds Packetry on three primary platforms with specific dependency management and configuration for each:

| Platform | OS Version | Rust Versions | Key Dependencies | Special Handling |
|----------|------------|---------------|------------------|------------------|
| Ubuntu | `ubuntu-latest` | `stable`, `1.83` | `libgtk-4-dev`, `build-essential` | XVFB for GUI tests |
| macOS | `macos-latest` | `stable`, `1.83` | `gtk4` via Homebrew | Native GTK4 |
| Windows | `windows-latest` | `stable`, `1.83` | GTK4 via vcpkg | Complex dependency chain |

### Platform-Specific Setup

**Ubuntu Configuration:**
- Uses `awalsh128/cache-apt-pkgs-action` for dependency caching
- Runs tests under XVFB for headless GUI testing
- Caches based on GitHub runner version

**macOS Configuration:**
- Installs GTK4 through Homebrew
- Native build environment without virtualization

**Windows Configuration:**
- Uses vcpkg for dependency management with commit pinning
- Requires PKG_CONFIG path configuration
- Generates WiX-based MSI installer
- Includes license aggregation from multiple sources

Sources: [.github/workflows/rust.yml:53-217](), [vcpkg.json:1-3]()

## Build Process and Testing

```mermaid
graph TB
    subgraph "Build Steps"
        Checkout["Checkout Repository<br/>actions/checkout@v4"]
        Toolchain["Install Rust Toolchain<br/>rustup"]
        Cache["Setup Rust Cache<br/>Swatinem/rust-cache@v2"]
        Deps["Install Platform Dependencies"]
    end
    
    subgraph "Compilation"
        ReleaseBuild["cargo build --release"]
        FeatureCheck["cargo check-all-features"]
        Fuzzer["Build Fuzzer Target<br/>(Non-Windows)"]
    end
    
    subgraph "Testing"
        UnitTests["cargo test"]
        XVFBTests["xvfb-run cargo test<br/>(Linux Only)"]
        FuzzerRuns["Run Fuzzer<br/>10000 iterations"]
    end
    
    subgraph "Quality Assurance"
        ClippyLint["cargo clippy<br/>--deny warnings"]
        AllFeatures["cargo check-all-features"]
    end
    
    Checkout --> Toolchain
    Toolchain --> Cache
    Cache --> Deps
    Deps --> ReleaseBuild
    Deps --> ClippyLint
    
    ReleaseBuild --> UnitTests
    ReleaseBuild --> XVFBTests
    ReleaseBuild --> FeatureCheck
    ReleaseBuild --> Fuzzer
    
    Fuzzer --> FuzzerRuns
    UnitTests --> AllFeatures
    XVFBTests --> AllFeatures
```

The build process includes comprehensive testing with fuzzing capabilities and cross-platform validation. The fuzzer uses AddressSanitizer and coverage instrumentation for robust testing of the USB decoder.

Sources: [.github/workflows/rust.yml:152-172]()

## Windows Installer Generation

Packetry uses the WiX Toolset to generate professional Windows installers with comprehensive dependency bundling and system integration.

```mermaid
graph TB
    subgraph "Installer Components"
        MainProduct["Product Definition<br/>main.wxs"]
        LicenseComponents["License Components<br/>license-components.wxi"]
        DLLComponents["DLL Components<br/>dll-components.wxi"]
        LicenseRefs["License References<br/>license-references.wxi"]
        DLLRefs["DLL References<br/>dll-references.wxi"]
    end
    
    subgraph "License Gathering"
        RustLicenses["Rust Dependencies<br/>rust_licenses.py"]
        VcpkgLicenses["vcpkg Dependencies<br/>vcpkg_licenses.py"]
        StaticLicenses["LICENSE-static-libraries.txt"]
        DynamicLicenses["LICENSE-dynamic-libraries.txt"]
    end
    
    subgraph "Binary Components"
        PacketryExe["packetry.exe<br/>Main GUI Application"]
        PacketryCLI["packetry-cli.exe<br/>CLI Wrapper"]
        GTKLibs["GTK4 DLLs<br/>vcpkg Dependencies"]
        GlibSchemas["gschemas.compiled<br/>GTK Schema Data"]
    end
    
    subgraph "System Integration"
        PathEnv["PATH Environment<br/>Optional Feature"]
        StartMenu["Start Menu Shortcut<br/>Optional Feature"]
        Desktop["Desktop Shortcut<br/>Optional Feature"]
        Registry["Registry Entries<br/>Uninstall Info"]
    end
    
    RustLicenses --> StaticLicenses
    VcpkgLicenses --> DynamicLicenses
    StaticLicenses --> LicenseComponents
    DynamicLicenses --> LicenseComponents
    
    PacketryExe --> MainProduct
    PacketryCLI --> MainProduct
    GTKLibs --> DLLComponents
    GlibSchemas --> MainProduct
    
    LicenseComponents --> MainProduct
    DLLComponents --> MainProduct
    
    MainProduct --> PathEnv
    MainProduct --> StartMenu
    MainProduct --> Desktop
    MainProduct --> Registry
```

### Installer Features

The Windows installer includes several configurable features:

**Core Application (`Binaries` feature):**
- Main executable and CLI wrapper
- All required DLLs and dependencies
- License files and attribution
- GTK schema compilation

**Optional Features:**
- **Environment**: Adds installation directory to system PATH
- **StartShort**: Creates Start Menu shortcut
- **DeskShort**: Creates Desktop shortcut

**Product Information:**
- Product ID: `25E89D1B-8635-4B73-8865-3B1050282F7C`
- Manufacturer: Great Scott Gadgets
- Machine-wide installation scope
- Automatic upgrade handling

Sources: [wix/main.wxs:1-232](), [.github/workflows/rust.yml:174-195]()

## Artifact Management

The CI system generates and uploads multiple artifact types for distribution:

### Binary Artifacts

Released for stable Rust builds across all platforms:
- **Linux**: `packetry`, `packetry-cli` 
- **macOS**: `packetry`, `packetry-cli`
- **Windows**: `packetry.exe`, `packetry-cli.exe`

### Windows Installer Artifacts

Generated only on Windows with stable Rust:
- MSI installer package with embedded dependencies
- Complete license attribution files
- Generated component manifests

### CLI Wrapper Architecture

Packetry includes a separate CLI binary (`packetry-cli`) that serves as a console-capable wrapper around the main GUI application:

```mermaid
graph LR
    subgraph "Binary Architecture"
        CLI["packetry-cli<br/>Console Binary"]
        Main["packetry<br/>GUI Binary"]
        Args["Command Line Arguments"]
        Console["Console Output"]
    end
    
    Args --> CLI
    CLI --> Main
    Main --> Console
    
    CLI -.-> EnvVar["PACKETRY_ATTACH_CONSOLE<br/>(Windows)"]
    EnvVar -.-> Main
```

This architecture is necessary on Windows where GUI applications cannot directly provide console output. The CLI wrapper:
- Locates the main binary in the same directory
- Passes through all command-line arguments
- Sets `PACKETRY_ATTACH_CONSOLE` environment variable on Windows
- Propagates the exit status from the main binary

Sources: [src/cli.rs:1-47](), [Cargo.toml:145-151]()

## Build Metadata Integration

Packetry integrates build-time information directly into the compiled binary through the `built` crate:

```mermaid
graph TB
    subgraph "Build Script Process"
        BuildScript["src/build.rs<br/>Build Script"]
        BuiltCrate["built crate<br/>Build Metadata"]
        CargoLock["Cargo.lock<br/>Dependency Info"]
        GitInfo["Git Repository<br/>Commit Info"]
    end
    
    subgraph "Generated Metadata"
        BuiltRS["built.rs<br/>Generated File"]
        VersionInfo["Version Information"]
        DependencyList["Dependency Manifest"]
        GitCommit["Git Commit Hash"]
    end
    
    subgraph "Runtime Access"
        MainBinary["src/main.rs"]
        VersionModule["built module"]
        VersionCmd["--version command"]
        DepCmd["--dependencies flag"]
    end
    
    BuildScript --> BuiltCrate
    CargoLock --> BuiltCrate
    GitInfo --> BuiltCrate
    BuiltCrate --> BuiltRS
    
    BuiltRS --> VersionInfo
    BuiltRS --> DependencyList
    BuiltRS --> GitCommit
    
    VersionInfo --> VersionModule
    DependencyList --> VersionModule
    GitCommit --> VersionModule
    
    VersionModule --> MainBinary
    MainBinary --> VersionCmd
    MainBinary --> DepCmd
```

The build metadata system provides:
- Exact version information with git commit details
- Complete dependency manifest with versions
- Build timestamp and environment information
- Runtime access through `--version` and `--dependencies` flags

Sources: [src/main.rs:16-20](), [src/main.rs:63-66](), [Cargo.toml:26-27]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fuzzer.rs](src/fuzzer.rs)
- [src/ui/capture.rs](src/ui/capture.rs)
- [src/ui/model.rs](src/ui/model.rs)
- [src/ui/test_replay.rs](src/ui/test_replay.rs)
- [src/ui/tree_list_model.rs](src/ui/tree_list_model.rs)

</details>



This document covers specialized features and development tools within Packetry that extend beyond basic usage and standard development workflows. These advanced topics include security testing infrastructure, automated UI testing frameworks, and custom performance-optimized data structures.

For basic development setup and build instructions, see [Building and Testing](#7.1). For information about the UI testing framework specifically, see [UI Testing Framework](#7.2).

## Fuzzing Infrastructure for Security Testing

Packetry includes a comprehensive fuzzing infrastructure built on libfuzzer to test the robustness of its USB packet decoder against malformed or malicious input data.

### Fuzzer Architecture

The fuzzing system operates by generating randomized USB packet sequences and feeding them through the complete decoding pipeline to identify potential crashes, hangs, or other vulnerabilities.

```mermaid
graph TB
    subgraph "Libfuzzer Integration"
        Generator["arbitrary::Arbitrary\nPacket Generator"]
        Input["Fuzz Input\n&[u8]"]
        Packets["Vec<(Vec<u8>, u32)>\nPacket + Timestamp"]
    end
    
    subgraph "Packetry Decoding Pipeline" 
        CaptureSetup["create_capture()\nWriter/Reader Setup"]
        DecoderInit["Decoder::new()\nDecoder Instance"]
        PcapSaver["PcapSaver::new()\nFile Output"]
    end
    
    subgraph "Packet Processing"
        HandlePacket["decoder.handle_raw_packet()\nUSB Packet Decode"]
        SavePacket["saver.add_packet()\nPCAP Storage"]
        ErrorHandling["Result<(), Error>\nError Detection"]
    end
    
    Input --> Generator
    Generator --> Packets
    Packets --> CaptureSetup
    CaptureSetup --> DecoderInit
    DecoderInit --> PcapSaver
    
    Packets --> HandlePacket
    Packets --> SavePacket
    HandlePacket --> ErrorHandling
    SavePacket --> ErrorHandling
    
    ErrorHandling --> Generator
```

The fuzzer uses the `arbitrary` crate to generate structured test cases from raw fuzzing input, ensuring that generated data maintains basic packet structure while exploring edge cases in content and timing.

### Fuzzer Implementation Details

The core fuzzing logic is implemented in a single fuzz target that exercises the complete packet processing pipeline:

```mermaid
graph LR
    subgraph "Fuzz Target Flow"
        RawData["Raw Fuzz Data\n&[u8]"]
        Unstructured["Unstructured::new()\nInput Parser"]
        ArbitraryGen["Vec::arbitrary()\nPacket Generation"]
        TimestampGen["u32::arbitrary()\nTimestamp Base"]
        
        ProcessLoop["Packet Processing Loop"]
        DecodePacket["decoder.handle_raw_packet()"]
        SavePCAP["saver.add_packet()"]
        
        ResultCheck["Result Handling\nunwrap()"]
    end
    
    RawData --> Unstructured
    Unstructured --> ArbitraryGen
    Unstructured --> TimestampGen
    ArbitraryGen --> ProcessLoop
    TimestampGen --> ProcessLoop
    ProcessLoop --> DecodePacket
    ProcessLoop --> SavePCAP
    DecodePacket --> ResultCheck
    SavePCAP --> ResultCheck
```

The fuzzer creates a complete capture environment including both the decoder and PCAP file output, ensuring that all code paths involved in normal operation are exercised during fuzzing.

**Sources:** [src/fuzzer.rs:1-49]()

## UI Test Automation Framework

Packetry includes a sophisticated UI test automation system that can record user interactions and replay them for regression testing. This system addresses the challenge of testing GTK4-based user interfaces in an automated fashion.

### Test Replay Architecture

The UI testing framework consists of three main components: action recording, test file management, and replay execution.

```mermaid
graph TB
    subgraph "Test Recording System"
        UIActions["UiAction Enum\nOpen/Update/SetExpanded"]
        ActionFile["actions.json\nSerialized Actions"]
        Recording["UI Recording\nCapture User Events"]
    end
    
    subgraph "Test File Structure"
        TestDir["tests/ui/\nTest Directory"]
        TestList["tests.txt\nTest Index"]
        TestCase["Individual Test\nactions.json + reference.txt"]
        OutputFile["output.txt\nGenerated Output"]
    end
    
    subgraph "Replay Engine"
        GTKApp["GTK Application\nTest Environment"]
        Deserializer["JSON Deserializer\nAction Stream"]
        ActionProcessor["Action Processor\nReplay Logic"]
        ModelUpdate["Model Updates\nUI State Changes"]
    end
    
    subgraph "Validation System"
        ReferenceOutput["reference.txt\nExpected Results"]
        ActualOutput["output.txt\nTest Results"] 
        Comparison["Line-by-Line\nComparison"]
    end
    
    Recording --> ActionFile
    ActionFile --> TestCase
    TestCase --> TestDir
    TestList --> TestDir
    
    TestCase --> Deserializer
    Deserializer --> ActionProcessor
    ActionProcessor --> GTKApp
    GTKApp --> ModelUpdate
    ModelUpdate --> OutputFile
    
    OutputFile --> ActualOutput
    ReferenceOutput --> Comparison
    ActualOutput --> Comparison
```

### Cross-Platform Test Execution

The test system handles platform-specific requirements, particularly macOS restrictions on GTK thread usage:

```mermaid
graph LR
    subgraph "Platform Detection"
        Cfg["#[cfg(target_os)]"]
        MacOS["macOS Build"]
        Other["Linux/Windows"]
    end
    
    subgraph "Execution Strategy"
        DirectTest["Normal Unit Test\nSame Process"]
        ProcessSpawn["procspawn::spawn()\nChild Process"]
        Constructor["#[ctor] Hook\nStartup Optimization"]
    end
    
    subgraph "Test Environment"
        GTKInit["GTK Application\nUI Setup"]
        TestExecution["Test Runner\nReplay Logic"]
        Cleanup["Process Cleanup\nTest Teardown"]
    end
    
    Cfg --> MacOS
    Cfg --> Other
    MacOS --> ProcessSpawn
    Other --> DirectTest
    ProcessSpawn --> Constructor
    Constructor --> GTKInit
    DirectTest --> GTKInit
    GTKInit --> TestExecution
    TestExecution --> Cleanup
```

**Sources:** [src/ui/test_replay.rs:27-50](), [src/ui/test_replay.rs:52-98]()

### Action Recording and Playback

The system supports recording of key UI interactions and their precise replay:

```mermaid
graph TB
    subgraph "Recordable Actions"
        OpenAction["Open(path)\nFile Loading"]
        UpdateAction["Update(count)\nData Refresh"]
        ExpandAction["SetExpanded(name, pos, expanded)\nTree Navigation"]
    end
    
    subgraph "Replay Processing"
        ActionDeserialize["JSON Deserialization\nAction Stream"]
        StateManagement["UI State Management\nCapture/Model Updates"]
        ViewUpdates["update_view()\nUI Refresh"]
    end
    
    subgraph "Model Integration"
        CaptureReset["reset_capture()\nClean State"]
        LoaderChain["PcapLoader\nFile Processing"]
        DecoderChain["Decoder Pipeline\nPacket Processing"]
        SnapshotUpdate["Snapshot Management\nUI Synchronization"]
    end
    
    OpenAction --> ActionDeserialize
    UpdateAction --> ActionDeserialize  
    ExpandAction --> ActionDeserialize
    
    ActionDeserialize --> StateManagement
    StateManagement --> ViewUpdates
    
    StateManagement --> CaptureReset
    StateManagement --> LoaderChain
    StateManagement --> DecoderChain
    StateManagement --> SnapshotUpdate
```

**Sources:** [src/ui/test_replay.rs:99-176](), [src/ui/test_replay.rs:195-229]()

## Custom GTK Model Architecture

Packetry implements custom GTK4 model classes to efficiently handle large hierarchical datasets common in USB traffic analysis.

### TreeListModel Implementation

The custom `TreeListModel` provides optimized tree-based data presentation with lazy loading and incremental updates:

```mermaid
graph TB
    subgraph "Node Hierarchy"
        RootNode["RootNode<Item>\nTop-level Container"]
        ItemNode["ItemNode<Item>\nTree Node Implementation"]
        Children["Children<Item>\nChild Management"]
        NodeTrait["Node<Item> Trait\nCommon Interface"]
    end
    
    subgraph "Data Management"
        DirectCount["direct_count: u64\nImmediate Children"]
        TotalCount["total_count: u64\nRecursive Total"]
        Expanded["expanded: BTreeMap\nVisible Children"]
        Incomplete["incomplete: BTreeMap\nPending Children"]
    end
    
    subgraph "Region Mapping"
        RegionMap["BTreeMap<u64, Region>\nPosition -> Source"]
        TopLevelSource["TopLevelItems()\nRoot Children"]
        ChildrenSource["ChildrenOf(node)\nNode Children"]
        RegionMerge["Region::merge()\nAdjacent Optimization"]
    end
    
    subgraph "GTK Integration"
        ListModel["gio::ListModel\nGTK Interface"]
        ItemsChanged["items_changed()\nUpdate Signals"]
        RowData["GenericRowData\nUI Presentation"]
        Object["glib::Object\nGObject System"]
    end
    
    RootNode --> NodeTrait
    ItemNode --> NodeTrait
    NodeTrait --> Children
    Children --> DirectCount
    Children --> TotalCount
    Children --> Expanded
    Children --> Incomplete
    
    Children --> RegionMap
    RegionMap --> TopLevelSource
    RegionMap --> ChildrenSource
    RegionMap --> RegionMerge
    
    RegionMap --> ListModel
    ListModel --> ItemsChanged
    ItemsChanged --> RowData
    RowData --> Object
```

### Model Update and Expansion Logic

The tree model handles dynamic expansion and collapse operations while maintaining consistent view state:

```mermaid
graph LR
    subgraph "Expansion Process"
        ExpandRequest["set_expanded()\nUser Action"]
        RegionSplit["Region Splitting\nParent Subdivision"]
        ChildRegion["New Child Region\nVisible Children"]
        RegionShift["Following Region Shift\nPosition Updates"]
    end
    
    subgraph "Collapse Process"
        CollapseRequest["set_expanded(false)\nUser Action"]
        RecursiveCollapse["Recursive Collapse\nChild Cleanup"]
        RegionRemoval["Region Removal\nData Cleanup"]
        RegionMerge["Region Consolidation\nAdjacent Merge"]
    end
    
    subgraph "Update Propagation"
        CountUpdate["Total Count Update\nAncestor Traversal"]
        ModelSignal["items_changed()\nGTK Notification"]
        UIRefresh["UI Refresh\nView Updates"]
    end
    
    ExpandRequest --> RegionSplit
    RegionSplit --> ChildRegion
    ChildRegion --> RegionShift
    RegionShift --> CountUpdate
    
    CollapseRequest --> RecursiveCollapse
    RecursiveCollapse --> RegionRemoval
    RegionRemoval --> RegionMerge
    RegionMerge --> CountUpdate
    
    CountUpdate --> ModelSignal
    ModelSignal --> UIRefresh
```

**Sources:** [src/ui/tree_list_model.rs:417-495](), [src/ui/tree_list_model.rs:497-600]()

### GObject Integration Layer

The model architecture bridges Rust implementations with GTK4's GObject system through carefully designed wrapper types:

```mermaid
graph TB
    subgraph "Rust Implementation"
        TreeListModelRust["TreeListModel<Item, Model, RowData, ViewMode>\nCore Logic"]
        GenericModel["GenericModel<Item, ViewMode>\nTrait Interface"]
        ItemSource["ItemSource<Item, ViewMode>\nData Provider"]
    end
    
    subgraph "GObject Wrapper Layer"
        GLibWrapper["glib::wrapper!\nGObject Bridge"]
        ObjectSubclass["ObjectSubclass\nGTK Integration"]
        ListModelImpl["ListModelImpl\nInterface Implementation"]
    end
    
    subgraph "GTK Integration"
        GioListModel["gio::ListModel\nGTK Interface"]
        ItemType["item_type()\nType Registration"]
        NItems["n_items()\nCount Method"]
        ItemAccess["item(position)\nData Access"]
    end
    
    subgraph "Concrete Models"
        TrafficModel["TrafficModel\nUSB Traffic View"]
        DeviceModel["DeviceModel\nDevice Tree View"]
        TrafficRowData["TrafficRowData\nRow Presentation"]
        DeviceRowData["DeviceRowData\nDevice Presentation"]
    end
    
    TreeListModelRust --> GenericModel
    GenericModel --> ItemSource
    
    TreeListModelRust --> GLibWrapper
    GLibWrapper --> ObjectSubclass
    ObjectSubclass --> ListModelImpl
    
    ListModelImpl --> GioListModel
    GioListModel --> ItemType
    GioListModel --> NItems
    GioListModel --> ItemAccess
    
    GenericModel --> TrafficModel
    GenericModel --> DeviceModel
    TrafficModel --> TrafficRowData
    DeviceModel --> DeviceRowData
```

**Sources:** [src/ui/model.rs:61-183](), [src/ui/model.rs:189-254]()

## Performance Optimization Techniques

### Lazy Loading and Incremental Updates

The UI models implement sophisticated lazy loading to handle large datasets efficiently:

```mermaid
graph LR
    subgraph "Data Access Pattern"
        FetchRequest["fetch() Request\nPosition-based Access"]
        RegionLookup["Region Lookup\nBTreeMap Range Query"]
        NodeCache["Node Cache\nExpanded/Incomplete Maps"]
        LazyCreation["Lazy Node Creation\nOn-demand Instantiation"]
    end
    
    subgraph "Update Strategy"
        IncrementalUpdate["Incremental Updates\nDelta Processing"]
        WidgetNotification["Widget Notification\nDirect UI Updates"]
        RegionMerging["Region Merging\nMemory Optimization"]
        CountPropagation["Count Propagation\nAncestor Updates"]
    end
    
    FetchRequest --> RegionLookup
    RegionLookup --> NodeCache
    NodeCache --> LazyCreation
    LazyCreation --> IncrementalUpdate
    IncrementalUpdate --> WidgetNotification
    WidgetNotification --> RegionMerging
    RegionMerging --> CountPropagation
```

### Memory Management and Widget Lifecycle

The system carefully manages widget references and memory usage to prevent leaks in long-running capture sessions:

```mermaid
graph TB
    subgraph "Reference Management"
        StrongRefs["Rc<RefCell<Node>>\nOwned References"]
        WeakRefs["Weak<RefCell<Node>>\nNon-owning References"]
        WidgetSet["HashSet<ItemWidget>\nWidget Registry"]
        RefCleanup["Reference Cleanup\nAutomatic Dropping"]
    end
    
    subgraph "Widget Lifecycle"
        WidgetAttach["attach_widget()\nRegistration"]
        WidgetDetach["remove_widget()\nCleanup"]
        WidgetUpdate["Widget Updates\nText/Visibility Changes"]
        WidgetGC["Widget GC\nMemory Reclamation"]
    end
    
    StrongRefs --> WeakRefs
    WeakRefs --> WidgetSet
    WidgetSet --> RefCleanup
    
    WidgetSet --> WidgetAttach
    WidgetAttach --> WidgetDetach
    WidgetDetach --> WidgetUpdate
    WidgetUpdate --> WidgetGC
```

**Sources:** [src/ui/tree_list_model.rs:918-981](), [src/ui/tree_list_model.rs:263-280]()

---

# Page: Fuzzing and Security Testing

# Fuzzing and Security Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/capture.rs](src/capture.rs)
- [src/decoder.rs](src/decoder.rs)
- [src/fuzzer.rs](src/fuzzer.rs)
- [src/usb.rs](src/usb.rs)

</details>



This document covers Packetry's fuzzing infrastructure and security testing mechanisms designed to validate the robustness of the USB packet decoder against malformed, malicious, or unexpected input data. The fuzzing system exercises the core packet decoding pipeline to identify potential crashes, hangs, or incorrect behavior when processing arbitrary USB packet sequences.

For information about the packet validation logic itself, see [USB Protocol Analysis](#6). For details about the core decoding system being tested, see [USB Capture and Decoding System](#4.1).

## Fuzzing Infrastructure Overview

Packetry implements a structured fuzzing approach using libfuzzer to test the USB packet decoder's resilience. The fuzzing infrastructure generates arbitrary USB packet sequences and timestamps, then feeds them through the complete decoding pipeline to identify potential vulnerabilities or crashes.

```mermaid
graph TB
    subgraph "Fuzzing Entry Point"
        FuzzTarget["fuzz_target!"]
        InputData["Raw Fuzz Input Data"]
    end
    
    subgraph "Test Data Generation"
        Unstructured["Unstructured"]
        ArbitraryPackets["Vec<(Vec<u8>, u32)>"]
        ArbitraryTimestamp["u32 timestamp"]
    end
    
    subgraph "Target System Under Test"
        CaptureWriter["CaptureWriter"]
        Decoder["Decoder"]
        PcapSaver["PcapSaver"]
    end
    
    subgraph "Core Validation Targets"
        ValidatePacket["usb::validate_packet"]
        TransactionStatus["decoder::transaction_status"]
        PacketDecoding["USB Protocol Parsing"]
    end
    
    InputData --> Unstructured
    Unstructured --> ArbitraryPackets
    Unstructured --> ArbitraryTimestamp
    
    FuzzTarget --> CaptureWriter
    FuzzTarget --> Decoder
    FuzzTarget --> PcapSaver
    
    ArbitraryPackets --> Decoder
    ArbitraryTimestamp --> Decoder
    
    Decoder --> ValidatePacket
    Decoder --> TransactionStatus
    Decoder --> PacketDecoding
    
    ArbitraryPackets --> PcapSaver
    ArbitraryTimestamp --> PcapSaver
```

Sources: [src/fuzzer.rs:1-50](), [src/decoder.rs:1-1072](), [src/usb.rs:105-156]()

## Fuzz Target Implementation

The main fuzz target generates arbitrary packet sequences and processes them through both the decoder and PCAP saving pipeline. This dual approach ensures that both the analysis engine and file format handling are thoroughly tested.

```mermaid
graph LR
    subgraph "Input Generation Phase"
        FuzzInput["Fuzz Input Bytes"]
        UnstructuredData["Unstructured::new(data)"]
        PacketVector["Vec::<(Vec::<u8>, u32)>::arbitrary()"]
        BaseTimestamp["u32::arbitrary()"]
    end
    
    subgraph "System Setup Phase"
        CreateCapture["create_capture()"]
        NewDecoder["Decoder::new(writer)"]
        NewSaver["PcapSaver::new(file, metadata)"]
    end
    
    subgraph "Packet Processing Phase"
        PacketLoop["for (packet, time_delta)"]
        AddPacket["saver.add_packet()"]
        HandleRawPacket["decoder.handle_raw_packet()"]
        TimestampIncrement["timestamp += time_delta"]
    end
    
    subgraph "Error Detection"
        ResultHandling["Result<(), Error>"]
        UnwrapResult["result.unwrap()"]
    end
    
    FuzzInput --> UnstructuredData
    UnstructuredData --> PacketVector
    UnstructuredData --> BaseTimestamp
    
    PacketVector --> CreateCapture
    CreateCapture --> NewDecoder
    CreateCapture --> NewSaver
    
    PacketVector --> PacketLoop
    BaseTimestamp --> TimestampIncrement
    PacketLoop --> AddPacket
    PacketLoop --> HandleRawPacket
    TimestampIncrement --> HandleRawPacket
    
    HandleRawPacket --> ResultHandling
    AddPacket --> ResultHandling
    ResultHandling --> UnwrapResult
```

Sources: [src/fuzzer.rs:28-48]()

The fuzz target implementation follows this key pattern:

| Component | Purpose | Error Detection |
|-----------|---------|-----------------|
| `Unstructured::new(data)` | Parse arbitrary input bytes | Automatic via arbitrary crate |
| `Vec::<(Vec::<u8>, u32)>::arbitrary()` | Generate packet sequences | Length and content validation |
| `decoder.handle_raw_packet()` | Process through USB decoder | Result type error handling |
| `saver.add_packet()` | Test PCAP file generation | File I/O error detection |
| `result.unwrap()` | Force panic on errors | Crash detection for libfuzzer |

## Security Testing Approach

The fuzzing approach targets multiple layers of the USB decoding stack to identify security vulnerabilities and robustness issues. The system generates test cases that stress different aspects of packet validation and state management.

```mermaid
graph TB
    subgraph "Attack Surface Areas"
        PacketValidation["Packet Structure Validation"]
        CRCChecking["CRC Integrity Checking"]
        StateTransitions["USB State Machine Transitions"]
        MemoryManagement["Buffer and Memory Management"]
    end
    
    subgraph "Validation Functions"
        ValidatePacket["validate_packet()"]
        CRC5Function["crc5()"]
        CRC16Function["crc16()"]
        TransactionStatus["transaction_status()"]
    end
    
    subgraph "Potential Vulnerabilities"
        MalformedPackets["Malformed Packet Structure"]
        InvalidCRC["Invalid CRC Values"]
        UnexpectedSequences["Unexpected Token Sequences"]
        BufferOverflows["Buffer Overflow Conditions"]
        StateCorruption["USB State Corruption"]
    end
    
    subgraph "Test Data Categories"
        ZeroLengthPackets["Zero-length Packets"]
        OversizedPackets["Oversized Packets"]
        InvalidPIDs["Invalid PID Values"]
        CorruptedCRCs["Corrupted CRC Fields"]
        RandomSequences["Random Byte Sequences"]
    end
    
    PacketValidation --> ValidatePacket
    CRCChecking --> CRC5Function
    CRCChecking --> CRC16Function
    StateTransitions --> TransactionStatus
    
    ValidatePacket --> MalformedPackets
    CRC5Function --> InvalidCRC
    CRC16Function --> InvalidCRC
    TransactionStatus --> UnexpectedSequences
    MemoryManagement --> BufferOverflows
    
    ZeroLengthPackets --> MalformedPackets
    OversizedPackets --> BufferOverflows
    InvalidPIDs --> UnexpectedSequences
    CorruptedCRCs --> InvalidCRC
    RandomSequences --> StateCorruption
```

Sources: [src/usb.rs:105-156](), [src/usb.rs:37-57](), [src/decoder.rs:97-240]()

## Integration with Packet Validation

The fuzzing system exercises the complete packet validation pipeline, from low-level CRC checking to high-level USB protocol state validation. This comprehensive approach ensures that all validation layers are tested under adversarial conditions.

```mermaid
graph LR
    subgraph "Fuzz Generated Input"
        ArbitraryBytes["Arbitrary Packet Bytes"]
        ArbitraryTiming["Arbitrary Timestamps"]
    end
    
    subgraph "Low-Level Validation"
        PacketLength["Packet Length Checks"]
        PIDValidation["PID Byte Validation"]
        CRCValidation["CRC Validation"]
    end
    
    subgraph "Protocol-Level Validation"
        TokenValidation["Token Field Validation"]
        DataValidation["Data Packet Validation"]
        HandshakeValidation["Handshake Validation"]
        SplitValidation["Split Transaction Validation"]
    end
    
    subgraph "State Machine Validation"
        TransactionState["Transaction State Tracking"]
        EndpointState["Endpoint State Management"]
        GroupStatus["Group Status Transitions"]
    end
    
    subgraph "Error Recovery Paths"
        InvalidTransactions["Invalid Transaction Handling"]
        MalformedGroups["Malformed Group Recovery"]
        StateReset["State Reset Mechanisms"]
    end
    
    ArbitraryBytes --> PacketLength
    ArbitraryBytes --> PIDValidation
    ArbitraryBytes --> CRCValidation
    
    PIDValidation --> TokenValidation
    PIDValidation --> DataValidation
    PIDValidation --> HandshakeValidation
    PIDValidation --> SplitValidation
    
    TokenValidation --> TransactionState
    DataValidation --> TransactionState
    HandshakeValidation --> EndpointState
    SplitValidation --> GroupStatus
    
    TransactionState --> InvalidTransactions
    EndpointState --> MalformedGroups
    GroupStatus --> StateReset
```

Sources: [src/usb.rs:105-156](), [src/decoder.rs:97-240](), [src/decoder.rs:281-496]()

## Test Data Generation Strategy

The fuzzing system uses the `arbitrary` crate to generate structured test data that can exercise edge cases in the USB protocol decoder while maintaining some level of realistic packet structure.

### Packet Generation Parameters

| Parameter | Type | Purpose | Validation Target |
|-----------|------|---------|-------------------|
| Packet Length | Variable | Test length validation | Buffer bounds checking |
| PID Values | `u8` | Test protocol identification | PID validation logic |
| CRC Fields | Calculated/Random | Test integrity checking | CRC validation functions |
| Token Fields | Structured | Test address/endpoint parsing | Field extraction logic |
| Data Payloads | Arbitrary bytes | Test data handling | Payload processing |
| Timing Deltas | `u32` | Test timestamp handling | Time-based analysis |

### Generation Approach

```mermaid
graph TB
    subgraph "Arbitrary Input Processing"
        RawBytes["Raw Fuzz Input"]
        UnstructuredParser["Unstructured Parser"]
        ArbitraryDerive["Arbitrary Trait Implementation"]
    end
    
    subgraph "Structured Data Generation"
        PacketCount["Number of Packets"]
        PacketBytes["Individual Packet Bytes"]
        TimeDelta["Time Delta Values"]
        PacketSequence["(Vec<u8>, u32) Tuples"]
    end
    
    subgraph "Coverage Optimization"
        ShortPackets["Short Packet Generation"]
        LongPackets["Long Packet Generation"]
        ValidStructure["Structurally Valid Packets"]
        RandomNoise["Random Byte Sequences"]
    end
    
    subgraph "Timestamp Generation"
        BaseTimestamp["Initial Timestamp"]
        DeltaAccumulation["Cumulative Delta Addition"]
        MonotonicTime["Monotonic Timestamp Sequence"]
    end
    
    RawBytes --> UnstructuredParser
    UnstructuredParser --> ArbitraryDerive
    ArbitraryDerive --> PacketCount
    ArbitraryDerive --> PacketBytes
    ArbitraryDerive --> TimeDelta
    
    PacketBytes --> ShortPackets
    PacketBytes --> LongPackets
    PacketBytes --> ValidStructure
    PacketBytes --> RandomNoise
    
    PacketCount --> PacketSequence
    TimeDelta --> PacketSequence
    
    TimeDelta --> BaseTimestamp
    BaseTimestamp --> DeltaAccumulation
    DeltaAccumulation --> MonotonicTime
```

Sources: [src/fuzzer.rs:28-32](), [src/fuzzer.rs:37-42]()

## Error Handling and Recovery Testing

The fuzzing infrastructure specifically tests error handling paths in the decoder by forcing errors to propagate and ensuring that the system fails safely rather than corrupting state or causing undefined behavior.

### Error Propagation Chain

```mermaid
graph TB
    subgraph "Error Sources"
        MalformedInput["Malformed Packet Input"]
        InvalidCRC["CRC Validation Failure"]
        StateViolation["USB State Violation"]
        MemoryError["Memory Allocation Error"]
    end
    
    subgraph "Detection Points"
        ValidatePacketErr["validate_packet() -> Err"]
        TransactionStatusErr["transaction_status() -> Invalid"]
        DecoderHandleErr["handle_raw_packet() -> Err"]
        SaverAddErr["add_packet() -> Err"]
    end
    
    subgraph "Error Handling"
        ResultType["Result<(), Error>"]
        ErrorPropagation["? operator propagation"]
        UnwrapPanic["unwrap() panic for detection"]
    end
    
    subgraph "Recovery Mechanisms"
        TransactionEnd["transaction_end()"]
        StateReset["State machine reset"]
        GroupInvalid["Invalid group handling"]
        SafeFailure["Safe failure modes"]
    end
    
    MalformedInput --> ValidatePacketErr
    InvalidCRC --> ValidatePacketErr
    StateViolation --> TransactionStatusErr
    MemoryError --> DecoderHandleErr
    
    ValidatePacketErr --> ResultType
    TransactionStatusErr --> ResultType
    DecoderHandleErr --> ResultType
    SaverAddErr --> ResultType
    
    ResultType --> ErrorPropagation
    ErrorPropagation --> UnwrapPanic
    
    TransactionStatusErr --> TransactionEnd
    StateViolation --> StateReset
    MalformedInput --> GroupInvalid
    ResultType --> SafeFailure
```

Sources: [src/fuzzer.rs:37-47](), [src/decoder.rs:97-240](), [src/decoder.rs:716-725]()

The fuzzing system validates that error conditions are handled gracefully and that the decoder maintains consistent internal state even when processing malicious or corrupted input. The use of `unwrap()` in the fuzz target ensures that any unhandled errors are detected as crashes by the fuzzing framework, allowing for rapid identification and debugging of robustness issues.