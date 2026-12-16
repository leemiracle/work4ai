<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 1 Overview · fetched 2026-11-16 -->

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

