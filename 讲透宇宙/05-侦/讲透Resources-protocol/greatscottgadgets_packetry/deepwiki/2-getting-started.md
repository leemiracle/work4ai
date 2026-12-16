<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 2 Getting Started · fetched 2026-11-16 -->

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

