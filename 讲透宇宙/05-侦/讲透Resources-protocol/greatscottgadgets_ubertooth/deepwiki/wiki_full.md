# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog](changelog)
- [firmware/bluetooth_rxtx/bluetooth_le.c](firmware/bluetooth_rxtx/bluetooth_le.c)
- [firmware/bluetooth_rxtx/bluetooth_le.h](firmware/bluetooth_rxtx/bluetooth_le.h)
- [firmware/bluetooth_rxtx/bluetooth_rxtx.c](firmware/bluetooth_rxtx/bluetooth_rxtx.c)
- [firmware/bluetooth_rxtx/le_phy.c](firmware/bluetooth_rxtx/le_phy.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.c](firmware/bluetooth_rxtx/ubertooth_usb.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.h](firmware/bluetooth_rxtx/ubertooth_usb.h)
- [host/cmake/set_release.cmake](host/cmake/set_release.cmake)
- [host/libubertooth/src/ubertooth_control.c](host/libubertooth/src/ubertooth_control.c)
- [host/libubertooth/src/ubertooth_control.h](host/libubertooth/src/ubertooth_control.h)
- [host/libubertooth/src/ubertooth_interface.h](host/libubertooth/src/ubertooth_interface.h)
- [host/ubertooth-tools/src/ubertooth-util.c](host/ubertooth-tools/src/ubertooth-util.c)
- [tools/RELEASENOTES](tools/RELEASENOTES)
- [tools/ubertooth-release.sh](tools/ubertooth-release.sh)
- [tools/ubertooth-release.txt](tools/ubertooth-release.txt)

</details>



This document provides a high-level architectural overview of the Ubertooth project, an open-source wireless development platform designed for Bluetooth experimentation and research. Ubertooth enables monitoring, analysis, and interaction with both Bluetooth Classic (Basic Rate/Enhanced Data Rate) and Bluetooth Low Energy (BLE) communications.

For specific information about building the project from source, see [Building from Source](#6.1). For hardware specifications and schematics, see [Hardware](#2). For detailed firmware implementation, see [Firmware](#3). For host software usage, see [Host Software](#4).

## System Architecture

Ubertooth follows a layered architecture spanning hardware, firmware, host libraries, and applications. The system is built around the CC2400 radio transceiver controlled by an LPC175X ARM Cortex-M3 microcontroller.

### Overall System Components

```mermaid
graph TB
    subgraph "Hardware Layer"
        UB1["Ubertooth One<br/>LPC175X + CC2400 + CC2591"]
        UB0["Ubertooth Zero"]
        POGOPROG["Pogoprog<br/>USB-Serial Adapter"]
    end
    
    subgraph "Firmware Layer"
        BTRXTX["bluetooth_rxtx.c<br/>vendor_request_handler()"]
        BOOTLOADER["Bootloader + DFU"]
        COMMON["ubertooth.c<br/>CC2400 control"]
    end
    
    subgraph "Host Library Layer"
        LIBUB["libubertooth<br/>ubertooth_control.c"]
        LIBBTBB["libbtbb<br/>Bluetooth Baseband"]
        LIBLELL["liblell<br/>BLE Link Layer"]
    end
    
    subgraph "Host Applications"
        TOOLS["ubertooth-tools<br/>ubertooth-btle, ubertooth-rx"]
        PYTHON["Python Tools<br/>specan-ui, btbr control"]
        KISMET["Kismet Plugin<br/>ubertooth-specan"]
    end
    
    UB1 -.->|"Runs"| BTRXTX
    UB1 -.->|"DFU Mode"| BOOTLOADER
    BTRXTX -->|"USB Protocol"| LIBUB
    LIBUB --> TOOLS
    LIBUB --> PYTHON
    LIBUB --> KISMET
    LIBBTBB --> TOOLS
    LIBLELL --> TOOLS
```

Sources: [README.md:1-33](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1-50](), [host/libubertooth/src/ubertooth_control.h:1-50]()

### Communication Architecture

The firmware and host software communicate through a well-defined USB interface using vendor-specific control transfers and bulk data transfers.

```mermaid
graph LR
    subgraph "Host Applications"
        APP["ubertooth-btle<br/>ubertooth-rx<br/>ubertooth-util"]
    end
    
    subgraph "libubertooth API"
        CMDAPI["cmd_btle_sniffing()<br/>cmd_set_channel()<br/>cmd_get_serial()"]
        USBCTRL["ubertooth_cmd_sync()<br/>libusb_control_transfer()"]
    end
    
    subgraph "Ubertooth Hardware"
        VENDORH["vendor_request_handler()"]
        USBSTACK["ubertooth_usb.c<br/>usb_enqueue()<br/>handle_usb()"]
        RADIOOPS["cc2400_rx()<br/>hop()<br/>le_DMA_IRQHandler()"]
    end
    
    APP --> CMDAPI
    CMDAPI --> USBCTRL
    USBCTRL -.->|"USB Control Transfer"| VENDORH
    VENDORH --> RADIOOPS
    RADIOOPS -->|"usb_pkt_rx"| USBSTACK
    USBSTACK -.->|"USB Bulk Transfer"| USBCTRL
```

Sources: [host/libubertooth/src/ubertooth_control.c:70-150](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), [firmware/bluetooth_rxtx/ubertooth_usb.c:210-350]()

## Core Components

### Firmware Layer

The firmware layer consists of several key components:

| Component | Primary Files | Purpose |
|-----------|---------------|---------|
| Main Bluetooth Firmware | `bluetooth_rxtx.c` | Handles USB vendor requests, radio control, and packet processing |
| USB Communication | `ubertooth_usb.c` | Manages USB descriptors, packet queuing, and bulk transfers |
| Radio Control | `ubertooth.c`, CC2400 drivers | Low-level radio hardware control |
| BLE Support | `le_phy.c`, `bluetooth_le.c` | BLE-specific protocol handling and packet processing |

The main firmware entry point is the `vendor_request_handler()` function in [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), which processes commands from the host and controls device operation modes.

### Host Library Layer

The host software is structured around three main libraries:

- **libubertooth**: Core USB communication library providing the primary API through functions like `cmd_btle_sniffing()`, `cmd_set_channel()`, and `cmd_get_serial()` in [host/libubertooth/src/ubertooth_control.c]()
- **libbtbb**: Bluetooth baseband processing library for Classic Bluetooth protocols
- **liblell**: BLE link layer processing library for Low Energy protocols

### USB Interface

Communication between host and firmware uses the USB interface defined in [host/libubertooth/src/ubertooth_interface.h:42-117](). Key command types include:

- `UBERTOOTH_BTLE_SNIFFING` (42): Start BLE sniffing mode
- `UBERTOOTH_SET_CHANNEL` (12): Set radio frequency channel  
- `UBERTOOTH_RX_SYMBOLS` (1): Start symbol reception mode
- `UBERTOOTH_POLL` (49): Poll for received packets

Data is transferred using the `usb_pkt_rx` structure defined in [host/libubertooth/src/ubertooth_interface.h:171-183](), which includes packet type, timing information, RSSI values, and raw data.

## Operational Modes

Ubertooth supports several operational modes controlled by the `mode` variable and `requested_mode` in the firmware:

- `MODE_IDLE`: Default state, radio off
- `MODE_RX_SYMBOLS`: Basic symbol reception
- `MODE_BT_FOLLOW`: Bluetooth Classic connection following with frequency hopping
- `MODE_BT_FOLLOW_LE`: BLE connection following and advertising channel monitoring
- `MODE_SPECAN`: Spectrum analysis mode
- `MODE_TX_SYMBOLS`: Symbol transmission (if TX enabled)

Mode transitions are handled by the main firmware loop, which processes the `requested_mode` and configures the radio accordingly using functions like `cc2400_rx()`, `hop()`, and channel-specific setup routines.

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:63-67](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1257-1329](), [firmware/bluetooth_rxtx/le_phy.c:580-708]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog](changelog)
- [host/CMakeLists.txt](host/CMakeLists.txt)
- [host/cmake/modules/FindBLUETOOTH.cmake](host/cmake/modules/FindBLUETOOTH.cmake)
- [host/cmake/modules/FindBTBB.cmake](host/cmake/modules/FindBTBB.cmake)
- [host/cmake/modules/FindUBERTOOTH.cmake](host/cmake/modules/FindUBERTOOTH.cmake)
- [host/cmake/set_release.cmake](host/cmake/set_release.cmake)
- [host/doc/CMakeLists.txt](host/doc/CMakeLists.txt)
- [host/doc/man/CMakeLists.txt](host/doc/man/CMakeLists.txt)
- [host/libubertooth/src/CMakeLists.txt](host/libubertooth/src/CMakeLists.txt)
- [host/ubertooth-tools/src/CMakeLists.txt](host/ubertooth-tools/src/CMakeLists.txt)
- [host/ubertooth-tools/src/ubertooth-ducky.c](host/ubertooth-tools/src/ubertooth-ducky.c)
- [tools/RELEASENOTES](tools/RELEASENOTES)
- [tools/ubertooth-release.sh](tools/ubertooth-release.sh)
- [tools/ubertooth-release.txt](tools/ubertooth-release.txt)

</details>



This document provides a quick start guide for new users to get up and running with Ubertooth hardware and software. It covers the essential steps from installation through basic usage of the Bluetooth development platform.

For detailed system architecture information, see [System Architecture](#1.2). For complete build instructions from source, see [Building from Source](#6.1). For specific tool documentation, see [Command Line Tools](#4.2).

## Overview

Ubertooth is an open source wireless development platform suitable for Bluetooth experimentation, supporting both Bluetooth Classic (Basic Rate) and Bluetooth Low Energy (BLE) sniffing and analysis.

### System Components Overview

```mermaid
graph TB
    subgraph "Hardware Requirements"
        UB1["Ubertooth One Device<br/>LPC175X + CC2400 + CC2591"]
        USB["USB Connection to Host"]
    end
    
    subgraph "Core Software Stack"
        FW["bluetooth_rxtx.bin<br/>Main Firmware"]
        LIBUB["libubertooth<br/>Core USB API"]
        LIBBTBB["libbtbb<br/>Bluetooth Baseband Processing"]
    end
    
    subgraph "Command Line Tools"
        BTLE["ubertooth-btle<br/>BLE Sniffing"]
        RX["ubertooth-rx<br/>Classic Bluetooth Reception"]
        SPECAN["ubertooth-specan<br/>Spectrum Analysis"]
        DFU["ubertooth-dfu<br/>Firmware Updates"]
        UTIL["ubertooth-util<br/>General Utilities"]
    end
    
    subgraph "Analysis Integration"
        WIRESHARK["Wireshark<br/>PCAP Analysis"]
        KISMET["Kismet Plugin<br/>Network Detection"]
    end
    
    UB1 --> FW
    FW --> LIBUB
    LIBUB --> BTLE
    LIBUB --> RX
    LIBUB --> SPECAN
    LIBUB --> DFU
    LIBUB --> UTIL
    LIBBTBB --> BTLE
    LIBBTBB --> RX
    BTLE --> WIRESHARK
    RX --> WIRESHARK
    LIBUB --> KISMET
```

**Sources:** [README.md:1-33](), [host/ubertooth-tools/src/CMakeLists.txt:62](), [host/libubertooth/src/CMakeLists.txt:26-36]()

## Prerequisites

### Hardware Requirements
- Ubertooth One device (recommended) or Ubertooth Zero
- USB 2.0 or higher port on host computer
- Computer running Linux, macOS, or Windows

### Software Dependencies
- **libbtbb**: Bluetooth baseband processing library (version 2020-12-R1 or later)
- **libusb-1.0**: USB communication library
- **CMake**: Build system (version 2.8 or later)
- **GCC toolchain**: For compilation

### Optional Dependencies
- **Python 3**: For Python-based tools and GUI applications
- **Wireshark**: For packet analysis integration
- **Kismet**: For network detection integration

**Sources:** [README.md:11-14](), [host/libubertooth/src/CMakeLists.txt:39-43](), [host/CMakeLists.txt:23-40]()

## Installation Overview

### Quick Installation Workflow

```mermaid
graph TD
    START["Start Installation"] --> CHECK_HW["Check Ubertooth Hardware"]
    CHECK_HW --> INSTALL_DEPS["Install Dependencies<br/>libbtbb, libusb-1.0, cmake"]
    INSTALL_DEPS --> GET_SOURCE["Get Ubertooth Source<br/>git clone or release archive"]
    GET_SOURCE --> BUILD_HOST["Build Host Software<br/>cmake && make"]
    BUILD_HOST --> FLASH_FW["Flash Firmware<br/>ubertooth-dfu"]
    FLASH_FW --> VERIFY["Verify Installation<br/>ubertooth-util -v"]
    VERIFY --> READY["Ready for Use"]
    
    VERIFY --> |"Firmware Mismatch"| UPDATE_FW["Update Firmware<br/>ubertooth-dfu -d bluetooth_rxtx.dfu"]
    UPDATE_FW --> VERIFY
```

**Sources:** [README.md:8-14](), [tools/RELEASENOTES:32-36](), [host/ubertooth-tools/src/CMakeLists.txt:76-78]()

### Release Packages vs Source Build

The project provides pre-compiled release packages with firmware binaries for quick setup:

| Method | Use Case | Firmware Location |
|--------|----------|-------------------|
| Release Package | Quick setup, stable version | Pre-compiled `.dfu` files included |
| Source Build | Development, latest features | Build from `firmware/` directory |

**Current Release:** `2020-12-R1` with USB API version `1.07`

**Sources:** [README.md:8-9](), [tools/RELEASENOTES:1-3,28-31](), [changelog:1-8]()

## Basic Usage Workflow

### Initial Device Setup

1. **Connect Hardware**
   ```bash
   # Connect Ubertooth device via USB
   # Check device detection
   lsusb | grep -i ubertooth
   ```

2. **Verify Installation**
   ```bash
   # Check ubertooth-util connectivity
   ubertooth-util -v
   
   # Expected output includes firmware version and USB API version
   ```

3. **Update Firmware if Needed**
   ```bash
   # If API version mismatch occurs
   ubertooth-dfu -d firmware/bluetooth_rxtx.dfu
   ```

### Core Usage Patterns

```mermaid
graph LR
    subgraph "Common Workflows"
        BLE_SNIFF["BLE Sniffing<br/>ubertooth-btle -f"]
        CLASSIC_SNIFF["Classic Sniffing<br/>ubertooth-rx"]
        SPECTRUM["Spectrum Analysis<br/>ubertooth-specan"]
        DEVICE_SCAN["Device Discovery<br/>ubertooth-scan"]
    end
    
    subgraph "Output Formats"
        PCAP["PCAP Files<br/>Wireshark Compatible"]
        CONSOLE["Console Output<br/>Real-time Display"]
        CSV["CSV Format<br/>Data Analysis"]
    end
    
    BLE_SNIFF --> PCAP
    BLE_SNIFF --> CONSOLE
    CLASSIC_SNIFF --> PCAP
    CLASSIC_SNIFF --> CONSOLE
    SPECTRUM --> CSV
    DEVICE_SCAN --> CONSOLE
```

**Sources:** [host/ubertooth-tools/src/CMakeLists.txt:62,70](), [tools/RELEASENOTES:23-26]()

### Example Command Sequences

**BLE Packet Capture:**
```bash
# Start BLE sniffing and save to PCAP
ubertooth-btle -f -c capture.pcap

# Follow specific connection
ubertooth-btle -f -t aa:bb:cc:dd:ee:ff
```

**Classic Bluetooth Analysis:**
```bash
# General classic Bluetooth reception
ubertooth-rx

# Scan for discoverable devices
ubertooth-scan
```

**Spectrum Analysis:**
```bash
# Command-line spectrum analyzer
ubertooth-specan

# GUI spectrum analyzer (requires Python)
ubertooth-specan-ui
```

**Sources:** [host/ubertooth-tools/src/ubertooth-ducky.c:146-157]()

## Key Software Components

### Core Libraries

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `libubertooth` | USB communication and device control | [host/libubertooth/src/ubertooth.c]() |
| `libbtbb` | Bluetooth baseband protocol processing | External dependency |
| `liblell` | BLE link layer processing | External dependency |

### Command Line Tools

| Tool | Function | Build Target |
|------|----------|--------------|
| `ubertooth-btle` | BLE sniffing and following | [CMakeLists.txt:62]() |
| `ubertooth-rx` | Classic Bluetooth reception | [CMakeLists.txt:62]() |
| `ubertooth-specan` | Spectrum analysis | [CMakeLists.txt:62]() |
| `ubertooth-dfu` | Device firmware updates | [CMakeLists.txt:62]() |
| `ubertooth-util` | General device utilities | [CMakeLists.txt:62]() |
| `ubertooth-follow` | Connection following (requires BlueZ) | [CMakeLists.txt:70]() |
| `ubertooth-scan` | Device discovery (requires BlueZ) | [CMakeLists.txt:70]() |

**Sources:** [host/ubertooth-tools/src/CMakeLists.txt:62-73]()

### Firmware Components

The main firmware (`bluetooth_rxtx`) handles radio control and USB communication:

- **bluetooth_rxtx.bin**: Primary firmware for Bluetooth operations
- **bootloader.bin**: Device firmware update bootloader  
- **bluetooth_rx_only.bin**: Receive-only variant (no transmission)

**Sources:** [tools/ubertooth-release.sh:38-55]()

## Troubleshooting Common Issues

### USB API Version Mismatch
```bash
# Symptom: Tools complain about outdated firmware
# Solution: Update firmware to match host tools
ubertooth-dfu -d bluetooth_rxtx.dfu
```

### Device Not Detected
```bash
# Check USB connection and permissions
lsusb | grep -i ubertooth
# May require udev rules for non-root access
```

### Build Dependencies Missing
```bash
# Install required packages (Ubuntu/Debian example)
sudo apt-get install cmake libusb-1.0-0-dev libbtbb-dev
```

**Sources:** [tools/RELEASENOTES:28-34](), [host/cmake/modules/FindBTBB.cmake:1-6](), [host/cmake/modules/FindUSB1.cmake]()

## Next Steps

After completing basic setup:

1. **Learn Specific Tools**: See [Command Line Tools](#4.2) for detailed tool documentation
2. **Integration Setup**: Configure [Wireshark Integration](#5.2) for packet analysis
3. **Development Setup**: Follow [Building from Source](#6.1) for development workflow
4. **Advanced Features**: Explore [Kismet Plugin](#5.1) for network monitoring

For support and troubleshooting, check the [FAQ](https://ubertooth.readthedocs.io/en/latest/faq.html) or submit issues on the [GitHub repository](https://github.com/greatscottgadgets/ubertooth/issues).

**Sources:** [README.md:24-33]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/bluetooth_rxtx/bluetooth_le.c](firmware/bluetooth_rxtx/bluetooth_le.c)
- [firmware/bluetooth_rxtx/bluetooth_le.h](firmware/bluetooth_rxtx/bluetooth_le.h)
- [firmware/bluetooth_rxtx/bluetooth_rxtx.c](firmware/bluetooth_rxtx/bluetooth_rxtx.c)
- [firmware/bluetooth_rxtx/le_phy.c](firmware/bluetooth_rxtx/le_phy.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.c](firmware/bluetooth_rxtx/ubertooth_usb.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.h](firmware/bluetooth_rxtx/ubertooth_usb.h)
- [host/libubertooth/src/ubertooth.c](host/libubertooth/src/ubertooth.c)
- [host/libubertooth/src/ubertooth.h](host/libubertooth/src/ubertooth.h)
- [host/libubertooth/src/ubertooth_control.c](host/libubertooth/src/ubertooth_control.c)
- [host/libubertooth/src/ubertooth_control.h](host/libubertooth/src/ubertooth_control.h)
- [host/libubertooth/src/ubertooth_interface.h](host/libubertooth/src/ubertooth_interface.h)
- [host/ubertooth-tools/src/ubertooth-afh.c](host/ubertooth-tools/src/ubertooth-afh.c)
- [host/ubertooth-tools/src/ubertooth-btle.c](host/ubertooth-tools/src/ubertooth-btle.c)
- [host/ubertooth-tools/src/ubertooth-dump.c](host/ubertooth-tools/src/ubertooth-dump.c)
- [host/ubertooth-tools/src/ubertooth-ego.c](host/ubertooth-tools/src/ubertooth-ego.c)
- [host/ubertooth-tools/src/ubertooth-follow.c](host/ubertooth-tools/src/ubertooth-follow.c)
- [host/ubertooth-tools/src/ubertooth-rx.c](host/ubertooth-tools/src/ubertooth-rx.c)
- [host/ubertooth-tools/src/ubertooth-scan.c](host/ubertooth-tools/src/ubertooth-scan.c)
- [host/ubertooth-tools/src/ubertooth-specan.c](host/ubertooth-tools/src/ubertooth-specan.c)
- [host/ubertooth-tools/src/ubertooth-util.c](host/ubertooth-tools/src/ubertooth-util.c)

</details>



This document describes the overall architecture of the Ubertooth project, focusing on the interaction between firmware, host software, and hardware components. The Ubertooth system is a platform for Bluetooth monitoring and analysis, consisting of USB-connected hardware devices and accompanying host software.

For information about building the software components, see [Building from Source](#6.1). For details about specific hardware designs, see [Hardware](#2).

## Overview

The Ubertooth architecture follows a classic embedded system design with three main layers:

1. **Hardware Layer**: Physical Ubertooth devices containing radio and microcontroller components
2. **Firmware Layer**: Embedded software running on the LPC175X microcontroller
3. **Host Software Layer**: PC applications and libraries for controlling devices and processing captured data

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Host System"
        Apps["Host Applications<br/>ubertooth-btle, ubertooth-rx,<br/>ubertooth-specan, etc."]
        LibUbertooth["libubertooth<br/>USB Communication API"]
        LibBtbb["libbtbb<br/>BR/EDR Protocol Processing"]
        LibLell["liblell<br/>BLE Protocol Processing"]
        
        Apps --> LibUbertooth
        Apps --> LibBtbb
        Apps --> LibLell
    end
    
    subgraph "USB Interface"
        ControlTransfers["USB Control Transfers<br/>Commands & Configuration"]
        BulkTransfers["USB Bulk Transfers<br/>Packet Data Stream"]
    end
    
    subgraph "Ubertooth Hardware"
        subgraph "LPC175X Microcontroller"
            VendorHandler["vendor_request_handler()<br/>Command Processing"]
            USBStack["ubertooth_usb.c<br/>USB Communication"]
            MainLoop["Main Operational Loop<br/>Mode Management"]
            DMAHandler["DMA_IRQHandler()<br/>Data Transfer"]
        end
        
        subgraph "CC2400 Radio System"
            CC2400["CC2400 Transceiver"]
            CC2591["CC2591 RF Frontend"]
        end
    end
    
    subgraph "Bluetooth Environment"
        BTDevices["Bluetooth Devices<br/>BR/EDR & BLE"]
    end
    
    LibUbertooth -.-> ControlTransfers
    LibUbertooth -.-> BulkTransfers
    ControlTransfers -.-> USBStack
    BulkTransfers -.-> USBStack
    USBStack --> VendorHandler
    VendorHandler --> MainLoop
    MainLoop --> DMAHandler
    DMAHandler --> CC2400
    CC2400 --> CC2591
    CC2591 -.-> BTDevices
    
    style VendorHandler fill:#f9f,stroke:#333,stroke-width:2px
    style LibUbertooth fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), [host/libubertooth/src/ubertooth.c:555-617](), [host/libubertooth/src/ubertooth_control.h:42-149]()

## Hardware to Software Communication

The communication between host software and Ubertooth firmware uses a vendor-specific USB interface with two primary transfer types:

### USB Communication Flow

```mermaid
graph LR
    subgraph "Host Process"
        HostApp["Host Application"]
        CmdFunc["cmd_* functions<br/>(cmd_btle_sniffing,<br/>cmd_set_channel, etc.)"]
        USBLib["libusb"]
    end
    
    subgraph "USB Protocol"
        CtrlXfer["Control Transfer<br/>Command/Response"]
        BulkXfer["Bulk Transfer<br/>Data Stream"]
    end
    
    subgraph "Firmware"
        USBHandler["ubertooth_usb.c<br/>USB Event Handler"]
        VendorReq["vendor_request_handler()<br/>Command Dispatcher"]
        ModeSwitch["Mode State Machine<br/>MODE_IDLE, MODE_BT_FOLLOW_LE,<br/>MODE_RX_SYMBOLS, etc."]
        DataPath["Data Acquisition<br/>DMA + Radio Control"]
    end
    
    HostApp --> CmdFunc
    CmdFunc --> USBLib
    USBLib -.-> CtrlXfer
    USBLib -.-> BulkXfer
    CtrlXfer -.-> USBHandler
    BulkXfer -.-> USBHandler
    USBHandler --> VendorReq
    VendorReq --> ModeSwitch
    ModeSwitch --> DataPath
    DataPath -.-> BulkXfer
```

Sources: [host/libubertooth/src/ubertooth_control.c:70-90](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), [firmware/bluetooth_rxtx/ubertooth_usb.c:212-218]()

### Command Interface

Commands are sent via USB control transfers using the `vendor_request_handler()` function. Key command categories include:

| Command Category | Examples | Purpose |
|------------------|----------|---------|
| Mode Control | `UBERTOOTH_RX_SYMBOLS`, `UBERTOOTH_BTLE_SNIFFING` | Set operational mode |
| Configuration | `UBERTOOTH_SET_CHANNEL`, `UBERTOOTH_SET_ACCESS_ADDRESS` | Configure radio parameters |
| Status/Control | `UBERTOOTH_PING`, `UBERTOOTH_STOP`, `UBERTOOTH_RESET` | Device management |
| Data Access | `UBERTOOTH_POLL` | Retrieve captured packets |

Sources: [host/libubertooth/src/ubertooth_interface.h:42-117](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:199-737]()

## Firmware Architecture

The firmware implements a state machine architecture centered around operational modes:

### Firmware State Machine

```mermaid
graph TD
    IDLE["MODE_IDLE<br/>Default State"]
    RXSYMS["MODE_RX_SYMBOLS<br/>Generic Symbol Reception"]
    BTLE["MODE_BT_FOLLOW_LE<br/>BLE Connection Following"]
    BTFOLLOW["MODE_BT_FOLLOW<br/>BR/EDR Connection Following"]
    SPECAN["MODE_SPECAN<br/>Spectrum Analysis"]
    PROMISC["MODE_BT_PROMISC_LE<br/>Promiscuous BLE Sniffing"]
    
    IDLE --> RXSYMS
    IDLE --> BTLE
    IDLE --> BTFOLLOW
    IDLE --> SPECAN
    IDLE --> PROMISC
    
    RXSYMS --> IDLE
    BTLE --> IDLE
    BTFOLLOW --> IDLE
    SPECAN --> IDLE
    PROMISC --> IDLE
    
    BTLE --> BTFOLLOW
    BTFOLLOW --> BTLE
```

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:64-67](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:340-402]()

### Data Flow in Firmware

```mermaid
graph TD
    subgraph "Radio Hardware"
        Antenna["Antenna"]
        CC2591["CC2591 RF Frontend"]
        CC2400["CC2400 Transceiver"]
    end
    
    subgraph "Microcontroller"
        SSP["SSP (Serial Interface)"]
        DMA["DMA Controller"]
        IRQHandler["DMA_IRQHandler()"]
        Enqueue["enqueue() / enqueue_with_ts()"]
        USBQueue["USB Packet Queue"]
        USBSend["USB Bulk Transfer"]
    end
    
    Antenna --> CC2591
    CC2591 --> CC2400
    CC2400 --> SSP
    SSP --> DMA
    DMA --> IRQHandler
    IRQHandler --> Enqueue
    Enqueue --> USBQueue
    USBQueue --> USBSend
    USBSend -.-> Host["Host Software"]
```

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:868-903](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:131-161](), [firmware/bluetooth_rxtx/le_phy.c:300-400]()

## Host Software Architecture

The host software is organized into libraries and applications:

### Library Dependencies

```mermaid
graph TD
    subgraph "Applications"
        UbertoothBtle["ubertooth-btle"]
        UbertoothRx["ubertooth-rx"]
        UbertoothSpecan["ubertooth-specan"]
        UbertoothUtil["ubertooth-util"]
        UbertoothFollow["ubertooth-follow"]
        KismetPlugin["kismet-ubertooth"]
    end
    
    subgraph "Core Libraries"
        LibUbertooth["libubertooth<br/>Device Communication"]
        LibBtbb["libbtbb<br/>BR/EDR Protocol"]
        LibLell["liblell<br/>BLE Protocol"]
    end
    
    subgraph "System Libraries"
        LibUSB["libusb-1.0<br/>USB Communication"]
        LibPcap["libpcap<br/>Packet Capture"]
    end
    
    UbertoothBtle --> LibUbertooth
    UbertoothBtle --> LibLell
    UbertoothRx --> LibUbertooth
    UbertoothRx --> LibBtbb
    UbertoothSpecan --> LibUbertooth
    UbertoothUtil --> LibUbertooth
    UbertoothFollow --> LibUbertooth
    UbertoothFollow --> LibBtbb
    KismetPlugin --> LibUbertooth
    KismetPlugin --> LibBtbb
    
    LibUbertooth --> LibUSB
    LibBtbb --> LibPcap
    LibLell --> LibPcap
```

Sources: [host/ubertooth-tools/src/ubertooth-btle.c:22-28](), [host/ubertooth-tools/src/ubertooth-rx.c:22-27](), [host/libubertooth/src/ubertooth.h:25-27]()

### Host Application Flow

The typical host application follows this pattern:

```mermaid
graph TD
    Init["ubertooth_init()"]
    Connect["ubertooth_connect()"]
    CheckAPI["ubertooth_check_api()"]
    Configure["Device Configuration<br/>(channel, mode, etc.)"]
    StartCapture["Start Data Capture"]
    ProcessLoop["Data Processing Loop<br/>cb_* callback functions"]
    Cleanup["ubertooth_stop()"]
    
    Init --> Connect
    Connect --> CheckAPI
    CheckAPI --> Configure
    Configure --> StartCapture
    StartCapture --> ProcessLoop
    ProcessLoop --> ProcessLoop
    ProcessLoop --> Cleanup
```

Sources: [host/libubertooth/src/ubertooth.c:555-617](), [host/ubertooth-tools/src/ubertooth-btle.c:273-356]()

## Data Processing Pipeline

Data flows from the radio hardware through multiple processing stages:

### Packet Processing Flow

```mermaid
graph LR
    subgraph "Hardware"
        RF["RF Signal"]
        Demod["CC2400 Demodulator"]
        Symbols["Raw Symbols"]
    end
    
    subgraph "Firmware"
        DMA["DMA Transfer"]
        Pack["Symbol Packing"]
        USBPkt["usb_pkt_rx Structure"]
    end
    
    subgraph "Host Library"
        USBTransfer["USB Bulk Transfer"]
        Unpack["ubertooth_unpack_symbols()"]
        BitStream["Unpacked Bitstream"]
    end
    
    subgraph "Protocol Processing"
        ACDetect["Access Code Detection<br/>(libbtbb/liblell)"]
        PacketDecode["Packet Decoding"]
        Output["PCAP/Analysis Output"]
    end
    
    RF --> Demod
    Demod --> Symbols
    Symbols --> DMA
    DMA --> Pack
    Pack --> USBPkt
    USBPkt --> USBTransfer
    USBTransfer --> Unpack
    Unpack --> BitStream
    BitStream --> ACDetect
    ACDetect --> PacketDecode
    PacketDecode --> Output
```

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:868-903](), [host/libubertooth/src/ubertooth.c:461-471](), [host/libubertooth/src/ubertooth_callback.h]()

## Threading and Asynchronous Operation

The host software uses threading for continuous data acquisition:

### Threading Model

```mermaid
graph TD
    subgraph "Main Thread"
        MainApp["Application Logic"]
        ProcessData["Data Processing<br/>cb_* callbacks"]
    end
    
    subgraph "USB Thread"
        PollThread["poll_thread_main()"]
        LibUSBEvents["libusb_handle_events_timeout()"]
        USBCallbacks["USB Transfer Callbacks"]
    end
    
    subgraph "Shared Data"
        RingBuffer["fifo_t Ring Buffer"]
        USBTransfers["libusb_transfer structures"]
    end
    
    MainApp --> ProcessData
    ProcessData -.-> RingBuffer
    PollThread --> LibUSBEvents
    LibUSBEvents --> USBCallbacks
    USBCallbacks --> RingBuffer
    USBCallbacks --> USBTransfers
```

Sources: [host/libubertooth/src/ubertooth.c:258-287](), [host/libubertooth/src/ubertooth.c:289-325](), [host/libubertooth/src/ubertooth_fifo.h]()

## Operational Modes

The firmware supports multiple operational modes, each optimized for different types of Bluetooth monitoring:

| Mode | Purpose | Key Functions |
|------|---------|---------------|
| `MODE_RX_SYMBOLS` | Generic symbol reception | `bt_stream_rx()` |
| `MODE_BT_FOLLOW_LE` | BLE connection following | `le_DMA_IRQHandler()` |
| `MODE_BT_PROMISC_LE` | Promiscuous BLE sniffing | BLE packet processing |
| `MODE_SPECAN` | Spectrum analysis | RSSI measurement across channels |
| `MODE_BT_FOLLOW` | BR/EDR connection following | Bluetooth hopping sequences |

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1332-1424](), [firmware/bluetooth_rxtx/le_phy.c:300-400](), [host/libubertooth/src/ubertooth_interface.h:140-148]()

This architecture provides a flexible platform for Bluetooth monitoring and analysis, with clear separation between hardware control, data acquisition, and protocol processing layers.

---

# Page: Hardware

# Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/broccoli/README](hardware/broccoli/README)
- [hardware/broccoli/broccoli](hardware/broccoli/broccoli)
- [hardware/broccoli/broccoli-cache.lib](hardware/broccoli/broccoli-cache.lib)
- [hardware/broccoli/broccoli.brd](hardware/broccoli/broccoli.brd)
- [hardware/broccoli/broccoli.cmp](hardware/broccoli/broccoli.cmp)
- [hardware/broccoli/broccoli.net](hardware/broccoli/broccoli.net)
- [hardware/broccoli/broccoli.pro](hardware/broccoli/broccoli.pro)
- [hardware/broccoli/broccoli.sch](hardware/broccoli/broccoli.sch)
- [hardware/kicad/ubertooth-symbols.dcm](hardware/kicad/ubertooth-symbols.dcm)
- [hardware/kicad/ubertooth-symbols.lib](hardware/kicad/ubertooth-symbols.lib)
- [hardware/kicad/ubertooth.mdc](hardware/kicad/ubertooth.mdc)
- [hardware/kicad/ubertooth.mod](hardware/kicad/ubertooth.mod)
- [hardware/ubertooth-one/ubertooth-one-cache.lib](hardware/ubertooth-one/ubertooth-one-cache.lib)
- [hardware/ubertooth-one/ubertooth-one.brd](hardware/ubertooth-one/ubertooth-one.brd)
- [hardware/ubertooth-one/ubertooth-one.cmp](hardware/ubertooth-one/ubertooth-one.cmp)
- [hardware/ubertooth-one/ubertooth-one.net](hardware/ubertooth-one/ubertooth-one.net)
- [hardware/ubertooth-one/ubertooth-one.pro](hardware/ubertooth-one/ubertooth-one.pro)
- [hardware/ubertooth-one/ubertooth-one.sch](hardware/ubertooth-one/ubertooth-one.sch)

</details>



This section covers the open-source hardware designs that comprise the Ubertooth project's physical devices. The hardware layer provides the radio frequency capabilities and embedded processing platforms necessary for Bluetooth protocol analysis and experimentation.

For information about the firmware that runs on these hardware designs, see [Firmware](#3). For details about host software that communicates with the hardware, see [Host Software](#4).

## Hardware Design Overview

The Ubertooth project includes several complementary hardware designs, each serving different roles in Bluetooth research and development:

```mermaid
graph TB
    subgraph "Primary Hardware"
        UB1["ubertooth-one<br/>Main Analysis Platform"]
        UB0["ubertooth-zero<br/>Minimal Design"]
    end
    
    subgraph "Development Hardware" 
        BROCCOLI["broccoli<br/>Development Board"]
        POGOPROG["pogoprog<br/>USB Programming Adapter"]
    end
    
    subgraph "Core Components"
        LPC["LPC175X<br/>ARM Cortex-M3<br/>Microcontroller"]
        CC2400["CC2400<br/>2.4GHz Transceiver"]
        CC2591["CC2591<br/>RF Front-End"]
    end
    
    UB1 --> LPC
    UB1 --> CC2400
    UB1 --> CC2591
    
    UB0 --> LPC
    UB0 --> CC2400
    
    POGOPROG -.-> UB1
    POGOPROG -.-> UB0
    BROCCOLI -.-> LPC
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:1-2000](), [hardware/broccoli/broccoli.sch:1-500](), [hardware/kicad/ubertooth-symbols.lib:117-160]()

## Ubertooth One Hardware Architecture

Ubertooth One represents the primary hardware platform for Bluetooth analysis. The design centers around three key integrated circuits that provide comprehensive radio frequency and digital processing capabilities:

```mermaid
graph LR
    subgraph "USB Interface"
        USB["USB-DEVICE<br/>J1"]
        USBCONN["USB_CONNECT<br/>Pin 49"]
    end
    
    subgraph "LPC175X Microcontroller"
        ARM["ARM Cortex-M3<br/>Core"]
        USBCTRL["USB Controller"]
        SPI["SPI Interface"]
        GPIO["GPIO Pins"]
    end
    
    subgraph "CC2400 Radio"
        RADIO["2.4GHz Transceiver"]
        XTAL["16MHz Crystal<br/>X1"]
        SPICTRL["SPI Control"]
    end
    
    subgraph "CC2591 RF Frontend"
        PA["Power Amplifier"]
        LNA["Low Noise Amplifier"]
        RFSWITCH["TX/RX Switch"]
    end
    
    subgraph "Antenna Interface"
        SMA["SMA Connector<br/>P1"]
        MATCHING["Matching Network<br/>L1,L2,C1,C3,C5"]
    end
    
    USB --> USBCTRL
    USBCTRL --> ARM
    ARM --> SPI
    SPI --> SPICTRL
    SPICTRL --> RADIO
    RADIO --> RFSWITCH
    RFSWITCH --> PA
    RFSWITCH --> LNA
    PA --> MATCHING
    LNA --> MATCHING
    MATCHING --> SMA
    
    ARM --> GPIO
    GPIO --> USBCONN
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:614-1194](), [hardware/ubertooth-one/ubertooth-one.brd:444-488]()

### Key Hardware Components

The Ubertooth One PCB integrates the following primary components:

| Component | Part Number | Function | Package |
|-----------|-------------|----------|---------|
| Microcontroller | LPC175X | ARM Cortex-M3 processor, USB interface | LQFP80 |
| Radio Transceiver | CC2400 | 2.4GHz ISM band transceiver | QFN48 |
| RF Front-End | CC2591 | RF power amplifier and LNA | VQFN16 |
| Crystal Oscillator | ABMM2 | 16MHz reference for CC2400 | SMD |
| USB Connector | USB-DEVICE | USB 2.0 interface | Through-hole |
| Antenna Connector | SMA-EDGE | 50Ω RF interface | Edge-mount SMA |

Sources: [hardware/ubertooth-one/ubertooth-one.cmp:1-200](), [hardware/kicad/ubertooth.mod:133-712]()

### Power and Signal Distribution

The hardware implements multiple power domains and careful signal routing for optimal RF performance:

```mermaid
graph TD
    subgraph "Power Distribution"
        VBUS["/VBUS<br/>USB 5V Input"]
        REG33["3V3D Regulator"]
        REG18["+1.8V Regulator"]
        
        VBUS --> REG33
        REG33 --> REG18
    end
    
    subgraph "Digital Power"
        VDD33["3V3D<br/>Digital 3.3V"]
        VDD18["+1.8V<br/>Low Voltage"]
    end
    
    subgraph "Analog Power"
        AVDD["CC2400 Analog<br/>Multiple Rails"]
        RFVDD["CC2591 RF Power"]
    end
    
    subgraph "Control Signals"
        CSN["/CSn<br/>SPI Chip Select"]
        SCLK["/SCLK<br/>SPI Clock"]
        SI["/SI<br/>SPI MOSI"]
        SO["/SO<br/>SPI MISO"]
        
        EN["/EN<br/>CC2591 Enable"]
        HGM["/HGM<br/>High Gain Mode"]
    end
    
    REG33 --> VDD33
    REG18 --> VDD18
    VDD33 --> AVDD
    VDD33 --> RFVDD
    
    VDD33 --> CSN
    VDD33 --> SCLK
    VDD33 --> SI
    VDD33 --> SO
    VDD33 --> EN
    VDD33 --> HGM
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:75-154](), [hardware/ubertooth-one/ubertooth-one.brd:78-443]()

## Development and Programming Hardware

### Broccoli Development Board

The Broccoli board serves as a comprehensive development platform, providing expanded I/O capabilities and additional interfaces for experimentation:

```mermaid
graph TB
    subgraph "Broccoli Features"
        MCU["LPC1343<br/>ARM Cortex-M3"]
        BATTERY["Battery Holder<br/>CR2032"]
        LEDS["Status LEDs<br/>Multiple Colors"]
        SWITCHES["User Switches"]
        HEADERS["Expansion Headers<br/>GPIO Access"]
        TESTPADS["Test Points<br/>Debug Access"]
    end
    
    subgraph "Power Management"
        BATPOWER["Battery Power"]
        USBPOWER["USB Power"]
        REGULATOR["Voltage Regulation"]
        PWRSWITCH["Power Selection"]
    end
    
    BATTERY --> BATPOWER
    USB --> USBPOWER
    BATPOWER --> PWRSWITCH
    USBPOWER --> PWRSWITCH
    PWRSWITCH --> REGULATOR
    REGULATOR --> MCU
    
    MCU --> LEDS
    MCU --> SWITCHES
    MCU --> HEADERS
    MCU --> TESTPADS
```

Sources: [hardware/broccoli/broccoli.sch:1-300](), [hardware/broccoli/broccoli.brd:503-700]()

### Programming Interface

Both hardware designs include standardized programming interfaces for firmware development:

| Interface | Connector | Signals | Purpose |
|-----------|-----------|---------|---------|
| PROGRAM | 6-pin edge | GND, ISP, NC, P2.10, P0.1, RESET | In-System Programming |
| EXPAND | 3x2 header | GPIO, Power, Ground | General Purpose I/O |
| Test Pads | SMD pads | Various signals | Debug and measurement |

Sources: [hardware/ubertooth-one/ubertooth-one.brd:520-571](), [hardware/ubertooth-one/ubertooth-one.sch:1195-1257]()

## Hardware Design Files and Tools

The Ubertooth hardware designs are created using KiCad, an open-source electronic design automation suite. The design files are organized as follows:

### File Structure

```mermaid
graph TD
    subgraph "ubertooth-one/"
        SCH1["ubertooth-one.sch<br/>Schematic"]
        BRD1["ubertooth-one.brd<br/>PCB Layout"]
        PRO1["ubertooth-one.pro<br/>Project File"]
        NET1["ubertooth-one.net<br/>Netlist"]
        CMP1["ubertooth-one.cmp<br/>Component List"]
    end
    
    subgraph "broccoli/"
        SCH2["broccoli.sch<br/>Schematic"]
        BRD2["broccoli.brd<br/>PCB Layout"]
        PRO2["broccoli.pro<br/>Project File"]
        NET2["broccoli.net<br/>Netlist"]
        CMP2["broccoli.cmp<br/>Component List"]
    end
    
    subgraph "kicad/"
        LIB["ubertooth-symbols.lib<br/>Schematic Symbols"]
        MOD["ubertooth.mod<br/>PCB Footprints"]
        DCM["ubertooth-symbols.dcm<br/>Documentation"]
    end
    
    SCH1 --> LIB
    SCH2 --> LIB
    BRD1 --> MOD
    BRD2 --> MOD
```

Sources: [hardware/ubertooth-one/ubertooth-one.pro:1-104](), [hardware/broccoli/broccoli.pro:1-50](), [hardware/kicad/ubertooth.mod:1-57]()

### Custom Component Libraries

The project maintains custom KiCad libraries containing specialized components:

**Schematic Symbols (`ubertooth-symbols.lib`):**
- `CC2400` - 2.4GHz transceiver (48-pin QFN)
- `CC2591` - RF front-end amplifier (16-pin VQFN)  
- `LPC1343` - ARM Cortex-M3 microcontroller (48-pin LQFP)
- `LPC175X` - ARM Cortex-M3 microcontroller (80-pin LQFP)

**PCB Footprints (`ubertooth.mod`):**
- `QFN48` - 7x7mm QFN package for CC2400
- `LQFP80` - 14x14mm LQFP package for LPC175X
- `SMA-EDGE` - Edge-mount SMA connector
- `100MIL-HEADER-1x6-EDGE` - Programming header

Sources: [hardware/kicad/ubertooth-symbols.lib:117-160](), [hardware/kicad/ubertooth.mod:133-712](), [hardware/kicad/ubertooth.mod:977-1028]()

## RF Design Considerations

The Ubertooth One hardware implements careful RF design practices for optimal 2.4GHz performance:

### Impedance Matching Network

The antenna interface includes a Pi-network matching circuit to ensure proper 50Ω impedance matching:

| Component | Value | Function |
|-----------|-------|----------|
| L1 | 3nH | Series inductance |
| L2 | 2n2 | Shunt inductance |
| C1 | 2p2 | Shunt capacitance |
| C3 | 1pF | Series capacitance |
| C5 | 6p8 | Tuning capacitance |

Sources: [hardware/ubertooth-one/ubertooth-one.cmp:1-50](), [hardware/ubertooth-one/ubertooth-one.sch:1819-1848]()

### PCB Layout Guidelines

The PCB layout follows RF best practices:
- Ground plane coverage for EMI shielding
- Controlled impedance traces for RF signals  
- Via stitching between ground planes
- Component placement to minimize coupling
- Separate analog and digital power domains

Sources: [hardware/ubertooth-one/ubertooth-one.brd:32-72](), [hardware/ubertooth-one/ubertooth-one.brd:1149-1350]()

---

# Page: Ubertooth One

# Ubertooth One

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware/kicad/ubertooth-symbols.dcm](hardware/kicad/ubertooth-symbols.dcm)
- [hardware/kicad/ubertooth-symbols.lib](hardware/kicad/ubertooth-symbols.lib)
- [hardware/kicad/ubertooth.mdc](hardware/kicad/ubertooth.mdc)
- [hardware/kicad/ubertooth.mod](hardware/kicad/ubertooth.mod)
- [hardware/ubertooth-one/ubertooth-one-cache.lib](hardware/ubertooth-one/ubertooth-one-cache.lib)
- [hardware/ubertooth-one/ubertooth-one.brd](hardware/ubertooth-one/ubertooth-one.brd)
- [hardware/ubertooth-one/ubertooth-one.cmp](hardware/ubertooth-one/ubertooth-one.cmp)
- [hardware/ubertooth-one/ubertooth-one.net](hardware/ubertooth-one/ubertooth-one.net)
- [hardware/ubertooth-one/ubertooth-one.pro](hardware/ubertooth-one/ubertooth-one.pro)
- [hardware/ubertooth-one/ubertooth-one.sch](hardware/ubertooth-one/ubertooth-one.sch)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the Ubertooth One hardware design, including PCB layout, component specifications, electrical interfaces, and design rationale. The Ubertooth One is the primary hardware platform in the Ubertooth project, featuring an ARM Cortex-M3 microcontroller and 2.4 GHz radio subsystem for Bluetooth monitoring and analysis.

For information about the firmware that runs on this hardware, see [Main Bluetooth Firmware](#3.1). For host software that communicates with the device, see [libubertooth Core Library](#4.1).

## Hardware Architecture Overview

The Ubertooth One is a USB-powered device built around the NXP LPC175X ARM Cortex-M3 microcontroller and Texas Instruments CC2400/CC2591 radio chipset. The design is implemented as a 4-layer PCB optimized for 2.4 GHz RF performance.

```mermaid
graph TB
    subgraph "Power Management"
        USB_POWER["USB +5V"]
        LDO["TPS71219<br/>Voltage Regulator"]
        POWER_3V3["3.3V Domain"]
        POWER_1V8["1.8V Domain"]
        POWER_3V3D["3.3V Digital"]
    end
    
    subgraph "Processing Subsystem"
        MCU["LPC175X<br/>ARM Cortex-M3<br/>U4"]
        XTAL_MCU["16MHz Crystal<br/>X1"]
        DEBUG["JTAG/SWD Interface<br/>P3"]
        PROGRAM["Programming Header<br/>P2"]
    end
    
    subgraph "Radio Subsystem"
        RADIO["CC2400<br/>2.4GHz Transceiver<br/>U2"]
        RF_FE["CC2591<br/>RF Frontend<br/>U1"]
        ANTENNA["SMA Connector<br/>P1"]
        MATCH_NET["Matching Network<br/>L1, L2, C1-C5"]
    end
    
    subgraph "USB Interface"
        USB_CONN["USB Connector<br/>J1"]
        USB_PROTECT["ESD Protection<br/>U6"]
    end
    
    subgraph "Status Indicators"
        LED_PWR["Power LED<br/>D1"]
        LED_TX["TX LED<br/>D2"]
        LED_RX["RX LED<br/>D3"]
        LED_USR["User LED<br/>D4"]
        LED_USB["USB LED<br/>D6"]
        LED_RST["Reset LED<br/>D5"]
    end
    
    USB_POWER --> LDO
    LDO --> POWER_3V3
    LDO --> POWER_1V8
    POWER_3V3 --> POWER_3V3D
    
    USB_CONN --> USB_PROTECT
    USB_PROTECT --> MCU
    USB_POWER --> USB_CONN
    
    MCU --> RADIO
    MCU --> RF_FE
    MCU --> LED_TX
    MCU --> LED_RX
    MCU --> LED_USR
    MCU --> LED_RST
    
    RADIO --> RF_FE
    RF_FE --> MATCH_NET
    MATCH_NET --> ANTENNA
    
    POWER_3V3D --> MCU
    POWER_1V8 --> MCU
    POWER_3V3 --> RADIO
    POWER_3V3 --> RF_FE
    
    XTAL_MCU --> MCU
    DEBUG --> MCU
    PROGRAM --> MCU
    
    POWER_3V3D --> LED_PWR
    POWER_3V3D --> LED_USB
```

Sources: [hardware/ubertooth-one/ubertooth-one.sch:47-2000](), [hardware/ubertooth-one/ubertooth-one.net:1-500]()

## PCB Design and Layer Stack

The Ubertooth One uses a 4-layer PCB design optimized for mixed-signal RF performance. The layer stackup provides proper grounding and power distribution while maintaining controlled impedance for high-frequency signals.

### Board Specifications

| Parameter | Value |
|-----------|-------|
| Board Size | ~60mm x 30mm |
| Layer Count | 4 |
| Board Thickness | 0.63mm (630 units) |
| Minimum Track Width | 0.07mm (70 units) |
| Minimum Via Size | 0.2mm diameter |
| Minimum Drill | 0.13mm |

### Layer Assignment

```mermaid
graph TB
    subgraph "Layer Stack"
        L1["Layer 1 (Front)<br/>Signal Routing"]
        L2["Layer 2 (Inner2)<br/>Power Plane"]
        L3["Layer 3 (Inner3)<br/>Power Plane"] 
        L4["Layer 4 (Back)<br/>Signal Routing"]
    end
    
    subgraph "Power Distribution"
        PWR_3V3["3V3 Power"]
        PWR_GND["Ground Plane"]
        PWR_1V8["1V8 Power"]
    end
    
    L1 --> PWR_GND
    L2 --> PWR_3V3
    L3 --> PWR_GND
    L4 --> PWR_GND
```

Sources: [hardware/ubertooth-one/ubertooth-one.brd:32-72]()

## Major Components

### Microcontroller (U4)

The LPC175X ARM Cortex-M3 microcontroller serves as the main processing unit, handling USB communication, radio control, and data processing.

**Key Features:**
- ARM Cortex-M3 core
- USB 2.0 full-speed device interface
- Multiple SPI/I2C/UART interfaces
- GPIO pins for radio control
- 80-pin LQFP package

**Pin Assignments:**
- USB D+/D- on pins 22/23
- SPI interface to CC2400 (SCLK, SI, SO, CSn)
- Radio control signals (EN, HGM, GIO1, GIO6)
- JTAG/SWD debug interface
- LED control outputs

Sources: [hardware/ubertooth-one/ubertooth-one-cache.lib:323-400](), [hardware/ubertooth-one/ubertooth-one.brd:614-1194]()

### Radio Transceiver (U2 - CC2400)

The CC2400 is a 2.4 GHz IEEE 802.15.4/ZigBee RF transceiver that provides the core radio functionality.

**Key Features:**
- 2.4 GHz ISM band operation
- Programmable output power
- Integrated frequency synthesizer
- Digital baseband processing
- SPI control interface

```mermaid
graph LR
    MCU["LPC175X"] --> SPI_BUS["SPI Interface"]
    SPI_BUS --> CC2400["CC2400<br/>Radio"]
    CC2400 --> RF_DIFF["Differential RF<br/>RF_P/RF_N"]
    RF_DIFF --> CC2591["CC2591<br/>Frontend"]
    
    subgraph "Control Signals"
        MCU --> GIO1["GIO1"]
        MCU --> GIO6["GIO6"] 
        MCU --> CSn["Chip Select"]
        GIO1 --> CC2400
        GIO6 --> CC2400
        CSn --> CC2400
    end
```

Sources: [hardware/kicad/ubertooth-symbols.lib:117-174](), [hardware/ubertooth-one/ubertooth-one.net:450-470]()

### RF Frontend (U1 - CC2591)

The CC2591 RF frontend provides power amplification for transmit and low-noise amplification for receive.

**Key Features:**
- Integrated TX power amplifier
- Integrated RX low-noise amplifier
- TX/RX switching
- Bias generation
- High gain mode control

**Control Interface:**
- `EN` - Enable signal from MCU
- `HGM` - High Gain Mode control
- `TXRX` - TX/RX switch control from CC2400

Sources: [hardware/kicad/ubertooth-symbols.lib:176-201](), [hardware/ubertooth-one/ubertooth-one.net:134-152]()

## Power System

The Ubertooth One features a sophisticated power management system with multiple regulated voltage domains.

### Power Distribution

```mermaid
graph TB
    USB_5V["USB VBUS<br/>+5V"] --> TPS71219["TPS71219<br/>Dual LDO<br/>U7"]
    
    TPS71219 --> VDD_3V3["3.3V Domain<br/>~100mA"]
    TPS71219 --> VDD_1V8["1.8V Domain<br/>~50mA"]
    
    VDD_3V3 --> FB5["Filter FB5"]
    FB5 --> VDD_3V3D["3.3V Digital<br/>MCU Core"]
    
    subgraph "3.3V Loads"
        VDD_3V3 --> CC2400_3V3["CC2400 Analog"]
        VDD_3V3 --> CC2591_3V3["CC2591 RF"]
        VDD_3V3 --> LED_POWER["LED Drivers"]
    end
    
    subgraph "1.8V Loads"
        VDD_1V8 --> CC2400_1V8["CC2400 Digital"]
        VDD_1V8 --> MCU_1V8["MCU I/O"]
    end
    
    subgraph "Decoupling"
        VDD_3V3D --> C_BULK["Bulk Capacitors<br/>C32, C33, C34"]
        VDD_1V8 --> C_1V8["1.8V Decoupling<br/>C18, C22"]
    end
```

### Voltage Reference System

The design includes precision voltage references for the ADC subsystem:
- `VDDA/VSSA` - Analog supply/ground with filtering
- `VREFP/VREFN` - Precision voltage reference with RC filtering

Sources: [hardware/ubertooth-one/ubertooth-one.net:67-78](), [hardware/ubertooth-one/ubertooth-one.net:86-117]()

## RF Design and Antenna Interface

### Matching Network

The RF path includes a carefully designed matching network to optimize power transfer and minimize reflections:

```mermaid
graph LR
    CC2591_OUT["CC2591<br/>ANT Pin"] --> L1["L1<br/>3nH Inductor"]
    L1 --> C1["C1<br/>2.2pF"]
    C1 --> SMA["SMA Connector<br/>P1"]
    
    subgraph "Shunt Elements"
        L1 --> L2["L2<br/>2.2nH"]
        L2 --> C3["C3<br/>1pF"]
        C3 --> GND1["GND"]
        
        CC2591_OUT --> C5["C5<br/>6.8pF"]
        C5 --> GND2["GND"]
    end
    
    SMA --> ANT_GND["Antenna Ground"]
```

**Component Values:**
- L1: 3nH series inductance
- L2: 2.2nH shunt inductance  
- C1: 2.2pF series capacitance
- C3: 1pF shunt capacitance
- C5: 6.8pF shunt capacitance

Sources: [hardware/ubertooth-one/ubertooth-one.net:160-179](), [hardware/ubertooth-one/ubertooth-one.brd:489-519]()

### SMA Connector

The board uses an edge-mount SMA connector (P1) for antenna connection, providing:
- 50Ω characteristic impedance
- DC to 18 GHz bandwidth
- Multiple ground connections for RF integrity

Sources: [hardware/ubertooth-one/ubertooth-one.net:153-159](), [hardware/ubertooth-one/ubertooth-one.brd:444-488]()

## Interfaces and Connectors

### USB Interface

The USB interface provides both power and data connectivity:

**Connector:** USB Type-A device connector (J1)
**Protection:** IP4220CZ6 ESD protection IC (U6)
**Signals:**
- VBUS (+5V power)
- USB D+ (with 33Ω series termination)
- USB D- (with 33Ω series termination)
- Ground

```mermaid
graph LR
    USB_HOST["USB Host"] --> USB_CONN["USB Connector<br/>J1"]
    USB_CONN --> ESD_PROT["ESD Protection<br/>IP4220CZ6<br/>U6"]
    ESD_PROT --> USB_DIFF["Differential Pairs<br/>D+/D-"]
    USB_DIFF --> TERM_R["33Ω Termination<br/>R12, R13"]
    TERM_R --> MCU_USB["LPC175X<br/>USB Interface"]
    
    USB_CONN --> VBUS_FILT["VBUS Filtering<br/>C22"]
    VBUS_FILT --> POWER_SYS["Power System"]
```

Sources: [hardware/ubertooth-one/ubertooth-one.net:80-85](), [hardware/ubertooth-one/ubertooth-one.net:300-307]()

### Programming Interface

**JTAG/SWD Header (P3):** 10-pin 0.05" pitch connector for debugging and programming
- Standard ARM JTAG/SWD pinout
- 3.3V I/O levels
- Pull-up resistors on control signals

**ISP Header (P2):** 6-pin 0.1" pitch edge connector for bootloader programming
- Ground, ISP enable, reset, and GPIO signals
- Compatible with standard programming tools

Sources: [hardware/ubertooth-one/ubertooth-one.net:240-259](), [hardware/ubertooth-one/ubertooth-one.net:248-247]()

### Expansion Header

**P4 - 3x2 Pin Header:** Provides access to additional MCU signals
- GPIO pins for expansion
- Ground reference
- 0.1" pitch through-hole connector

Sources: [hardware/ubertooth-one/ubertooth-one.net:328-335]()

## Status LEDs

The board includes multiple LEDs for status indication:

| LED | Color | Function | Control Signal |
|-----|-------|----------|----------------|
| D1 | Red | Power/1.8V | Hardware (1.8V rail) |
| D2 | Green | TX Activity | MCU controlled |
| D3 | Blue | RX Activity | MCU controlled |
| D4 | Yellow | User/General | MCU controlled |
| D5 | Red | Reset Status | MCU controlled |
| D6 | Blue | USB Activity | MCU controlled |

Each LED has an appropriate current-limiting resistor (typically 330Ω or 470Ω).

Sources: [hardware/ubertooth-one/ubertooth-one.net:208-275]()

## Signal Integrity Considerations

### High-Speed Digital Signals

- USB differential pairs routed with controlled impedance
- Matched trace lengths for differential signals  
- Appropriate termination resistors
- Ground plane continuity

### RF Considerations

- Differential RF signals from CC2400 to CC2591
- Controlled impedance transmission lines
- Proper grounding and shielding
- Minimized via transitions in RF paths

### Power Integrity

- Dedicated power planes for 3.3V and ground
- Multiple decoupling capacitors per power domain
- Separate analog and digital power domains
- Filtered voltage references for ADC

Sources: [hardware/ubertooth-one/ubertooth-one.brd:32-443]()

---

# Page: Development Boards

# Development Boards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRADEMARK](TRADEMARK)
- [hardware/broccoli/README](hardware/broccoli/README)
- [hardware/broccoli/broccoli](hardware/broccoli/broccoli)
- [hardware/broccoli/broccoli-cache.lib](hardware/broccoli/broccoli-cache.lib)
- [hardware/broccoli/broccoli.brd](hardware/broccoli/broccoli.brd)
- [hardware/broccoli/broccoli.cmp](hardware/broccoli/broccoli.cmp)
- [hardware/broccoli/broccoli.net](hardware/broccoli/broccoli.net)
- [hardware/broccoli/broccoli.pro](hardware/broccoli/broccoli.pro)
- [hardware/broccoli/broccoli.sch](hardware/broccoli/broccoli.sch)
- [hardware/pogoprog/pogoprog-cache.lib](hardware/pogoprog/pogoprog-cache.lib)
- [hardware/pogoprog/pogoprog.brd](hardware/pogoprog/pogoprog.brd)
- [hardware/pogoprog/pogoprog.cmp](hardware/pogoprog/pogoprog.cmp)
- [hardware/pogoprog/pogoprog.net](hardware/pogoprog/pogoprog.net)
- [hardware/pogoprog/pogoprog.pro](hardware/pogoprog/pogoprog.pro)
- [hardware/pogoprog/pogoprog.sch](hardware/pogoprog/pogoprog.sch)
- [hardware/ubertooth-zero/ubertooth-zero.brd](hardware/ubertooth-zero/ubertooth-zero.brd)
- [hardware/ubertooth-zero/ubertooth-zero.sch](hardware/ubertooth-zero/ubertooth-zero.sch)

</details>



This document covers the development and accessory boards that support Ubertooth hardware development and programming. These boards provide expanded interfaces, programming capabilities, and development features beyond the core Ubertooth One functionality.

For information about the main Ubertooth One hardware design, see [Ubertooth One](#2.1).

## Overview

The Ubertooth project includes several specialized development boards designed to facilitate firmware development, programming, and hardware prototyping:

| Board | Purpose | Key Features |
|-------|---------|--------------|
| Broccoli | LPC175X development board | JTAG interface, expansion connectors, analog test points |
| Pogoprog | USB programming adapter | Pogo pin interface, USB-to-serial conversion, voltage options |

## Broccoli Development Board

The Broccoli board is a comprehensive development platform for the LPC175X microcontroller used in Ubertooth devices. It provides extensive debugging and expansion capabilities for firmware development.

### Architecture Overview

```mermaid
graph TB
    subgraph "Broccoli Development Board"
        LPC175X["LPC175X<br/>Microcontroller<br/>(U4)"]
        
        subgraph "Programming Interfaces"
            JTAG["JTAG Connector<br/>(P3)<br/>10-pin header"]
            PROGRAM["Program Connector<br/>(P2)<br/>6-pin header"]
        end
        
        subgraph "Expansion Interfaces" 
            EXPAND["Expand Connector<br/>(P4)<br/>6-pin header"]
            ANALOG["Analog Connector<br/>(P5)<br/>5-pin header"]
        end
        
        subgraph "Power & Control"
            POWER["Power Management<br/>TC1184 Regulator<br/>(U1)"]
            SWITCH["Reset Switch<br/>(SW1)"]
            LEDS["Status LEDs<br/>(D14, D15)"]
        end
        
        USB["USB Connector<br/>Mini-B"]
    end
    
    subgraph "External Connections"
        DEBUGGER["JTAG Debugger"]
        PROGRAMMER["External Programmer"]
        EXPANSION["Expansion Modules"]
        TESTEQUIP["Test Equipment"]
    end
    
    USB --> POWER
    POWER --> LPC175X
    LPC175X --> JTAG
    LPC175X --> PROGRAM
    LPC175X --> EXPAND
    LPC175X --> ANALOG
    LPC175X --> LEDS
    
    JTAG --> DEBUGGER
    PROGRAM --> PROGRAMMER
    EXPAND --> EXPANSION
    ANALOG --> TESTEQUIP
```

Sources: [hardware/broccoli/broccoli.sch:1-2000](), [hardware/broccoli/broccoli.brd:1-500]()

### Key Components

The Broccoli board centers around the `LPC175X` microcontroller in an LQFP80 package, providing the same processing capabilities as Ubertooth One but with expanded I/O access.

#### Microcontroller Configuration
- **LPC175X** (`U4`): ARM Cortex-M3 microcontroller with 80-pin LQFP package
- All GPIO pins broken out to expansion connectors
- Crystal oscillator support for precise timing
- Multiple power supply pins with proper decoupling

#### Power Management
- **TC1184** voltage regulator (`U1`) provides stable 3.3V operation
- USB-powered design with optional external power input
- Power-on LED indicator (`D15`)
- Reset circuitry with manual reset button (`SW1`)

Sources: [hardware/broccoli/broccoli.sch:749-760](), [hardware/broccoli/broccoli.sch:651-710]()

### Connectors and Interfaces

#### JTAG Debug Interface
The 10-pin JTAG connector (`P3`) provides full debugging capabilities:

```mermaid
graph LR
    subgraph "JTAG Connector (P3)"
        PIN1["Pin 1: VCC"]
        PIN2["Pin 2: TMS"] 
        PIN3["Pin 3: GND"]
        PIN4["Pin 4: TCK"]
        PIN5["Pin 5: GND"]
        PIN6["Pin 6: TDO"]
        PIN7["Pin 7: NC"]
        PIN8["Pin 8: TDI"]
        PIN9["Pin 9: GND"]
        PIN10["Pin 10: RESET"]
    end
    
    subgraph "LPC175X Debug Signals"
        TMS_SIG["TMS Signal"]
        TCK_SIG["TCK Signal"] 
        TDO_SIG["TDO Signal"]
        TDI_SIG["TDI Signal"]
        RESET_SIG["Reset Signal"]
    end
    
    PIN2 --> TMS_SIG
    PIN4 --> TCK_SIG
    PIN6 --> TDO_SIG
    PIN8 --> TDI_SIG
    PIN10 --> RESET_SIG
```

Sources: [hardware/broccoli/broccoli.sch:1485-1572]()

#### Programming Interface
The 6-pin programming connector (`P2`) supports ISP (In-System Programming):
- Pin 1: GND
- Pin 2: ISP (programming enable)
- Pin 3: NC (no connection)
- Pin 4-6: Serial programming signals

#### Expansion Connectors
- **P4 (EXPAND)**: 6-pin connector exposing additional GPIO lines
- **P5 (ANALOG)**: 5-pin connector for analog signals and test points

Sources: [hardware/broccoli/broccoli.sch:836-903](), [hardware/broccoli/broccoli.sch:711-769]()

## Pogoprog Programming Adapter

The Pogoprog is a specialized USB-to-serial adapter designed for programming Ubertooth devices using spring-loaded pogo pins for reliable connections.

### Architecture Overview

```mermaid
graph TB
    subgraph "Pogoprog Adapter"
        USB_CONN["USB Micro-B<br/>Connector (J1)"]
        FT232RL["FT232RL<br/>USB-Serial<br/>Converter (U1)"]
        
        subgraph "Power Options"
            R1_R2["R1/R2<br/>Voltage Select<br/>3.3V/5V"]
            VREG["3.3V Regulation"]
        end
        
        subgraph "Target Interfaces"
            POGO["Pogo Pin Array<br/>(P1)<br/>6-pin spring pins"]
            HEADER["Pin Header<br/>(P2)<br/>6-pin standard"]
        end
        
        subgraph "Control Signals" 
            R5_R6["R5/R6<br/>RTS/CTS Select"]
            LEDS["Status LEDs<br/>(D1, D2)"]
        end
    end
    
    subgraph "Target Device"
        TARGET_MCU["Target<br/>Microcontroller"]
        TARGET_UART["UART Interface"]
        TARGET_POWER["Power Input"]
    end
    
    USB_CONN --> FT232RL
    FT232RL --> R1_R2
    R1_R2 --> VREG
    FT232RL --> R5_R6
    FT232RL --> LEDS
    
    VREG --> POGO
    R5_R6 --> POGO
    FT232RL --> POGO
    
    POGO --> TARGET_UART
    POGO --> TARGET_POWER
    
    HEADER --> TARGET_UART
    HEADER --> TARGET_POWER
```

Sources: [hardware/pogoprog/pogoprog.sch:1-470](), [hardware/pogoprog/pogoprog.brd:1-300]()

### Key Components

#### USB-to-Serial Conversion
The **FT232RL** (`U1`) provides reliable USB-to-serial conversion with the following features:
- USB 2.0 full-speed interface
- 3.3V and 5V I/O voltage support
- Hardware and software flow control
- Automatic USB driver installation on most systems

#### Pogo Pin Interface
The pogo pin connector (`P1`) provides a 6-pin interface optimized for temporary connections:

| Pin | Signal | Purpose |
|-----|--------|---------|
| 1 | GND | Ground reference |
| 2 | RTS/CTS | Flow control (configurable) |
| 3 | VCCIO | Target voltage (3.3V or 5V) |
| 4 | TXD | Serial transmit data |
| 5 | RXD | Serial receive data |
| 6 | DTR | Data terminal ready |

Sources: [hardware/pogoprog/pogoprog.sch:688-738]()

### Configuration Options

#### Voltage Selection
The Pogoprog supports both 3.3V and 5V operation through solder jumper configuration:

```mermaid
graph LR
    subgraph "Voltage Configuration"
        VBUS["USB +5V<br/>(VBUS)"]
        R1["R1<br/>(Bridged)"]
        R2["R2<br/>(DNP)"] 
        VREG_OUT["3.3V<br/>Regulator"]
        VCCIO_OUT["VCCIO<br/>Output"]
    end
    
    subgraph "3.3V Mode (Default)"
        BRIDGE1["R1 Bridged<br/>R2 Not Installed"]
    end
    
    subgraph "5V Mode (Alternative)"  
        BRIDGE2["R1 Cut<br/>R2 Installed (0Ω)"]
    end
    
    VBUS --> R1
    R1 --> VREG_OUT
    VREG_OUT --> VCCIO_OUT
    
    VBUS --> R2
    R2 --> VCCIO_OUT
```

#### Flow Control Selection  
The RTS/CTS functionality is configurable via solder jumpers `R5` and `R6`:
- **Default**: `R5` bridged for RTS output
- **Alternative**: `R5` cut, `R6` installed for CTS input

Sources: [hardware/pogoprog/pogoprog.sch:173-191](), [hardware/pogoprog/pogoprog.sch:327-335]()

## Board Integration

### Development Workflow

```mermaid
graph TD
    subgraph "Development Process"
        DEV["Firmware<br/>Development"]
        BUILD["Build<br/>Process"]
        PROGRAM["Programming"]
        DEBUG["Debug &<br/>Test"]
    end
    
    subgraph "Hardware Tools"
        BROCCOLI["Broccoli<br/>Dev Board"]
        POGOPROG["Pogoprog<br/>Adapter"]
        UBERTOOTH["Ubertooth One<br/>Target"]
    end
    
    subgraph "Programming Interfaces"
        JTAG_IF["JTAG<br/>Interface"]
        UART_IF["UART/ISP<br/>Interface"]
        USB_IF["USB DFU<br/>Interface"]
    end
    
    DEV --> BUILD
    BUILD --> PROGRAM
    PROGRAM --> DEBUG
    DEBUG --> DEV
    
    BROCCOLI --> JTAG_IF
    BROCCOLI --> UART_IF
    POGOPROG --> UART_IF
    POGOPROG --> USB_IF
    
    JTAG_IF --> DEBUG
    UART_IF --> PROGRAM
    USB_IF --> PROGRAM
    
    PROGRAM --> UBERTOOTH
    DEBUG --> UBERTOOTH
```

### Pin Mapping Compatibility

Both development boards maintain compatibility with Ubertooth One pin assignments:

| Function | Broccoli Pin | Pogoprog Pin | Ubertooth One |
|----------|--------------|--------------|---------------|
| UART TX | P2 Pin 4 | P1 Pin 4 | ISP Header |
| UART RX | P2 Pin 5 | P1 Pin 5 | ISP Header |
| DTR | P2 Pin 6 | P1 Pin 6 | ISP Header |
| VCC | P5 Pin 5 | P1 Pin 3 | ISP Header |
| GND | P2 Pin 1 | P1 Pin 1 | ISP Header |

Sources: [hardware/broccoli/broccoli.sch:836-903](), [hardware/pogoprog/pogoprog.sch:348-358]()

---

# Page: Firmware

# Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/blinky/README](firmware/blinky/README)
- [firmware/blinky/blinky.c](firmware/blinky/blinky.c)
- [firmware/bluetooth_rxtx/bluetooth_le.c](firmware/bluetooth_rxtx/bluetooth_le.c)
- [firmware/bluetooth_rxtx/bluetooth_le.h](firmware/bluetooth_rxtx/bluetooth_le.h)
- [firmware/bluetooth_rxtx/bluetooth_rxtx.c](firmware/bluetooth_rxtx/bluetooth_rxtx.c)
- [firmware/bluetooth_rxtx/fault.c](firmware/bluetooth_rxtx/fault.c)
- [firmware/bluetooth_rxtx/le_phy.c](firmware/bluetooth_rxtx/le_phy.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.c](firmware/bluetooth_rxtx/ubertooth_usb.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.h](firmware/bluetooth_rxtx/ubertooth_usb.h)
- [firmware/common/cc2400.h](firmware/common/cc2400.h)
- [firmware/common/lpc17.h](firmware/common/lpc17.h)
- [firmware/common/types.h](firmware/common/types.h)
- [firmware/common/ubertooth.c](firmware/common/ubertooth.c)
- [firmware/common/ubertooth.h](firmware/common/ubertooth.h)
- [firmware/common/usb_serial.c](firmware/common/usb_serial.c)
- [host/libubertooth/src/ubertooth_control.c](host/libubertooth/src/ubertooth_control.c)
- [host/libubertooth/src/ubertooth_control.h](host/libubertooth/src/ubertooth_control.h)
- [host/libubertooth/src/ubertooth_interface.h](host/libubertooth/src/ubertooth_interface.h)
- [host/ubertooth-tools/src/ubertooth-util.c](host/ubertooth-tools/src/ubertooth-util.c)

</details>



## Purpose and Scope

This document covers the embedded software that runs on Ubertooth devices. The firmware layer provides the core functionality for Bluetooth monitoring, analysis, and transmission capabilities. It handles hardware initialization, radio control, USB communication with host software, and various operational modes.

For information about the host software that communicates with this firmware, see [Host Software](#4). For hardware-specific details, see [Hardware](#2).

## Firmware Architecture

The Ubertooth firmware is organized into several key components that work together to provide Bluetooth functionality:

```mermaid
graph TB
    subgraph "Firmware Components"
        MAIN["bluetooth_rxtx.c<br/>Main Bluetooth Firmware"]
        VRH["vendor_request_handler<br/>USB Command Processing"]
        COMMON["ubertooth.c<br/>Common Hardware Control"]
        USB["ubertooth_usb.c<br/>USB Communication"]
        LE["le_phy.c<br/>Bluetooth LE PHY Layer"]
        BLE["bluetooth_le.c<br/>Bluetooth LE Protocol"]
    end
    
    subgraph "Hardware Interface"
        CC2400["CC2400 Radio Control"]
        DMA["DMA Interrupt Handlers"]
        TIMERS["Timer Interrupts"]
        GPIO["GPIO Control"]
    end
    
    subgraph "Host Communication"
        HOSTCMD["Host Commands"]
        USBDATA["USB Data Transfer"]
    end
    
    HOSTCMD --> VRH
    VRH --> MAIN
    MAIN --> USB
    USB --> USBDATA
    
    MAIN --> CC2400
    MAIN --> DMA
    MAIN --> TIMERS
    
    COMMON --> CC2400
    COMMON --> GPIO
    
    LE --> DMA
    BLE --> LE
    
    style MAIN fill:#f9f,stroke:#333,stroke-width:2px
    style VRH fill:#bbf,stroke:#333,stroke-width:2px
```

**Core Firmware Architecture**

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1-2000](), [firmware/common/ubertooth.c:1-676](), [firmware/bluetooth_rxtx/ubertooth_usb.c:1-400]()

## Main Bluetooth Firmware

The primary firmware is implemented in `bluetooth_rxtx.c`, which serves as the main operational core for Bluetooth functionality. This firmware provides multiple operational modes and handles the complex state management required for Bluetooth monitoring and transmission.

### Operational Modes

The firmware supports various operational modes defined in the `operating_modes` enum:

| Mode | Constant | Purpose |
|------|----------|---------|
| Idle | `MODE_IDLE` | Default state, low power |
| RX Symbols | `MODE_RX_SYMBOLS` | Basic symbol reception |
| BT Follow | `MODE_BT_FOLLOW` | Follow Bluetooth connections |
| BT Follow LE | `MODE_BT_FOLLOW_LE` | Follow Bluetooth LE connections |
| Spectrum Analysis | `MODE_SPECAN` | Spectrum analyzer mode |
| Range Test | `MODE_RANGE_TEST` | RF range testing |

### Vendor Request Handler

The central command processing occurs in the `vendor_request_handler` function, which processes USB control requests from the host:

```mermaid
graph LR
    HOST["Host Application"] --> USBCTRL["USB Control Transfer"]
    USBCTRL --> VRH["vendor_request_handler()"]
    VRH --> MODE["Mode State Machine"]
    VRH --> CC2400["CC2400 Configuration"]
    VRH --> RESP["Response Data"]
    RESP --> HOST
    
    subgraph "Command Types"
        PING["UBERTOOTH_PING"]
        RXSYM["UBERTOOTH_RX_SYMBOLS"]
        BTLE["UBERTOOTH_BTLE_SNIFFING"]
        CHAN["UBERTOOTH_SET_CHANNEL"]
        LED["LED Controls"]
    end
    
    VRH --> PING
    VRH --> RXSYM
    VRH --> BTLE
    VRH --> CHAN
    VRH --> LED
```

**Vendor Request Processing Flow**

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737]()

### Interrupt Handlers

The firmware uses several interrupt handlers for real-time operation:

- **`TIMER0_IRQHandler`**: Updates the master clock (`clkn`) and manages frequency hopping timing
- **`DMA_IRQHandler`**: Handles data reception from the CC2400 via DMA transfers  
- **`EINT3_IRQHandler`**: Processes carrier sense triggers from the CC2400

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:740-823](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:845-903]()

### Bluetooth LE Support

Bluetooth LE functionality is implemented across multiple files with specialized handling for LE physical layer operations:

```mermaid
graph TB
    subgraph "LE Packet Processing"
        LEDMA["le_DMA_IRQHandler()"]
        BUFF["LE Buffer Pool"]
        QUEUE["Packet Queue"]
        PROC["packet_handler()"]
    end
    
    subgraph "LE Connection Tracking"
        CONN["le_conn_t Structure"]
        EVENT["Connection Events"]
        HOP["Channel Hopping"]
        ANCHOR["Anchor Points"]
    end
    
    LEDMA --> BUFF
    BUFF --> QUEUE
    QUEUE --> PROC
    
    PROC --> CONN
    CONN --> EVENT
    EVENT --> HOP
    EVENT --> ANCHOR
    
    style LEDMA fill:#f9f,stroke:#333,stroke-width:2px
```

**Bluetooth LE Processing Architecture**

Sources: [firmware/bluetooth_rxtx/le_phy.c:300-400](), [firmware/bluetooth_rxtx/bluetooth_le.c:1-243]()

## Common Firmware Components

The `ubertooth.c` file provides shared functionality used across all firmware variants:

### Hardware Initialization

Core initialization functions set up the microcontroller and radio:

- **`ubertooth_init()`**: Main initialization sequence
- **`gpio_init()`**: Configure GPIO pins for different hardware variants
- **`cc2400_init()`**: Initialize the CC2400 radio transceiver
- **`clock_start()`**: Configure and start the main 16MHz oscillator from CC2400

### CC2400 Radio Interface

The firmware provides a complete SPI interface to the CC2400 radio:

- **`cc2400_spi()`**: Bit-banged SPI communication
- **`cc2400_get()`** / **`cc2400_set()`**: Register read/write operations  
- **`cc2400_strobe()`**: Send command strobes to the radio
- **`cc2400_tune_rx()`** / **`cc2400_tune_tx()`**: Frequency tuning

Sources: [firmware/common/ubertooth.c:155-676]()

### Hardware Abstraction

The firmware abstracts hardware differences between Ubertooth variants (Zero, One, TC13Badge) through conditional compilation and pin definitions in `ubertooth.h`:

```mermaid
graph LR
    subgraph "Hardware Variants"
        UB0["UBERTOOTH_ZERO"]
        UB1["UBERTOOTH_ONE"] 
        TC13["TC13BADGE"]
    end
    
    subgraph "Pin Definitions"
        LED["LED Controls"]
        SPI["SPI Pins"]
        CC["CC2400 Control"]
        PA["Power Amplifier"]
    end
    
    UB0 --> LED
    UB1 --> LED
    TC13 --> LED
    
    UB0 --> SPI
    UB1 --> SPI
    TC13 --> SPI
    
    UB1 --> PA
```

**Hardware Variant Support**

Sources: [firmware/common/ubertooth.h:60-281]()

## USB Communication Interface

The USB interface, implemented in `ubertooth_usb.c`, provides the communication bridge between firmware and host software:

### USB Packet Structure

Data is exchanged using the `usb_pkt_rx` structure defined in the interface:

```c
typedef struct {
    uint8_t  pkt_type;      // BR_PACKET, LE_PACKET, etc.
    uint8_t  status;        // DMA_OVERFLOW, CS_TRIGGER, etc.
    uint8_t  channel;       // Physical channel
    uint8_t  clkn_high;     // High bits of clock
    uint32_t clk100ns;      // Timestamp in 100ns units
    int8_t   rssi_max;      // Maximum RSSI observed
    int8_t   rssi_min;      // Minimum RSSI observed  
    int8_t   rssi_avg;      // Average RSSI
    uint8_t  rssi_count;    // Number of RSSI samples
    uint8_t  reserved[2];
    uint8_t  data[DMA_SIZE]; // Captured symbols/data
} usb_pkt_rx;
```

### USB Queue Management

The firmware implements a circular buffer queue for USB transfers:

- **`usb_queue_init()`**: Initialize the USB packet queue
- **`usb_enqueue()`**: Get a buffer for outgoing data
- **`dequeue()`**: Get the next packet to send to host

Sources: [firmware/bluetooth_rxtx/ubertooth_usb.c:270-400](), [host/libubertooth/src/ubertooth_interface.h:171-183]()

## Interface Commands

The firmware supports a comprehensive set of USB vendor commands for host control:

### Core Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_PING` | Test connectivity |
| `UBERTOOTH_STOP` | Stop current operation |
| `UBERTOOTH_RESET` | Reset device |
| `UBERTOOTH_GET_BOARD_ID` | Identify hardware variant |

### Radio Control Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_SET_CHANNEL` | Set RF channel |
| `UBERTOOTH_SET_PALEVEL` | Set power amplifier level |
| `UBERTOOTH_SPECAN` | Start spectrum analyzer |
| `UBERTOOTH_RX_SYMBOLS` | Start symbol reception |

### Bluetooth LE Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_BTLE_SNIFFING` | Start LE sniffing |
| `UBERTOOTH_SET_ACCESS_ADDRESS` | Set LE access address |
| `UBERTOOTH_BTLE_SET_TARGET` | Set target MAC address |

Sources: [host/libubertooth/src/ubertooth_interface.h:42-117]()

## Build System and Variants

The firmware build system supports multiple targets and configurations through Makefiles that handle:

- Cross-compilation for ARM Cortex-M3 (LPC175x)
- Hardware variant selection (`UBERTOOTH_ZERO`, `UBERTOOTH_ONE`, `TC13BADGE`)
- Conditional compilation for features like `TX_ENABLE`
- Dependency management for common components

For detailed build instructions, see [Firmware Build System](#3.4).

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:43-44](), [firmware/common/ubertooth.h:60-68]()

---

# Page: Main Bluetooth Firmware

# Main Bluetooth Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/bluetooth_rxtx/bluetooth.c](firmware/bluetooth_rxtx/bluetooth.c)
- [firmware/bluetooth_rxtx/bluetooth.h](firmware/bluetooth_rxtx/bluetooth.h)
- [firmware/bluetooth_rxtx/bluetooth_le.c](firmware/bluetooth_rxtx/bluetooth_le.c)
- [firmware/bluetooth_rxtx/bluetooth_le.h](firmware/bluetooth_rxtx/bluetooth_le.h)
- [firmware/bluetooth_rxtx/bluetooth_rxtx.c](firmware/bluetooth_rxtx/bluetooth_rxtx.c)
- [firmware/bluetooth_rxtx/cc2400_rangetest.c](firmware/bluetooth_rxtx/cc2400_rangetest.c)
- [firmware/bluetooth_rxtx/cc2400_rangetest.h](firmware/bluetooth_rxtx/cc2400_rangetest.h)
- [firmware/bluetooth_rxtx/le_phy.c](firmware/bluetooth_rxtx/le_phy.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.c](firmware/bluetooth_rxtx/ubertooth_usb.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.h](firmware/bluetooth_rxtx/ubertooth_usb.h)
- [host/libubertooth/src/ubertooth_control.c](host/libubertooth/src/ubertooth_control.c)
- [host/libubertooth/src/ubertooth_control.h](host/libubertooth/src/ubertooth_control.h)
- [host/libubertooth/src/ubertooth_interface.h](host/libubertooth/src/ubertooth_interface.h)
- [host/ubertooth-tools/src/ubertooth-util.c](host/ubertooth-tools/src/ubertooth-util.c)

</details>



This document covers the `bluetooth_rxtx` firmware, which is the primary firmware that runs on Ubertooth devices for Bluetooth monitoring, analysis, and transmission. This firmware handles both Bluetooth Classic and Bluetooth Low Energy (BLE) protocols and provides the core functionality for packet capture, frequency hopping, and device communication.

For information about the bootloader and firmware update mechanisms, see [Bootloader and DFU](#3.2). For details about shared firmware components and hardware initialization, see [Common Firmware Components](#3.3).

## Architecture Overview

The `bluetooth_rxtx` firmware operates as a USB-controlled radio monitoring and transmission system. It receives commands from host applications via USB, configures the CC2400 radio chip accordingly, and streams captured data back to the host.

```mermaid
graph TB
    subgraph "Host PC"
        HOST_APP["Host Applications<br/>(ubertooth-btle, ubertooth-rx)"]
        LIBUBERTOOTH["libubertooth<br/>USB Communication"]
    end
    
    subgraph "Ubertooth Hardware"
        subgraph "LPC1758 Microcontroller"
            VENDOR_HANDLER["vendor_request_handler()<br/>Command Dispatcher"]
            MODE_MANAGER["Mode Management<br/>(mode, requested_mode)"]
            USB_QUEUE["USB Packet Queue<br/>(usb_enqueue, dequeue)"]
            DMA_HANDLER["DMA_IRQHandler()<br/>Data Reception"]
            TIMER_HANDLER["TIMER0_IRQHandler()<br/>Frequency Hopping"]
        end
        
        subgraph "CC2400 Radio"
            CC2400_CONTROL["CC2400 Control<br/>(cc2400_rx, cc2400_tx_sync)"]
            RF_FRONTEND["RF Frontend<br/>2.4GHz Radio"]
        end
    end
    
    subgraph "Bluetooth Environment"
        BT_DEVICES["Bluetooth Devices<br/>(Classic & LE)"]
    end
    
    HOST_APP --> LIBUBERTOOTH
    LIBUBERTOOTH -.->|USB Control Transfers| VENDOR_HANDLER
    VENDOR_HANDLER --> MODE_MANAGER
    MODE_MANAGER --> CC2400_CONTROL
    DMA_HANDLER --> USB_QUEUE
    USB_QUEUE -.->|USB Bulk Transfers| LIBUBERTOOTH
    TIMER_HANDLER --> CC2400_CONTROL
    CC2400_CONTROL --> RF_FRONTEND
    RF_FRONTEND -.->|RF Signals| BT_DEVICES
    
    VENDOR_HANDLER -.->|Configure| DMA_HANDLER
    VENDOR_HANDLER -.->|Configure| TIMER_HANDLER
```

**Core Firmware Components:**
- **Command Interface**: `vendor_request_handler` processes USB vendor requests
- **Mode Management**: State machine controlling radio operation modes
- **Data Pipeline**: DMA-based packet capture with USB streaming
- **Frequency Hopping**: Timer-driven channel hopping for Bluetooth protocols
- **Radio Control**: CC2400 configuration and control functions

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1-1866](), [firmware/bluetooth_rxtx/ubertooth_usb.c:238-268]()

## Core Components

### Vendor Request Handler

The `vendor_request_handler` function serves as the main command dispatcher, processing USB vendor requests from host applications. It handles over 70 different commands defined in the `ubertooth_interface.h` enumeration.

```mermaid
graph LR
    subgraph "USB Commands"
        PING["UBERTOOTH_PING"]
        RX_SYMS["UBERTOOTH_RX_SYMBOLS"]
        BTLE_SNIFF["UBERTOOTH_BTLE_SNIFFING"]
        SET_CHAN["UBERTOOTH_SET_CHANNEL"]
        STOP["UBERTOOTH_STOP"]
    end
    
    subgraph "vendor_request_handler"
        SWITCH["switch(request)"]
        MODE_SET["requested_mode assignment"]
        PARAM_SET["Parameter configuration"]
        RESPONSE["Response data preparation"]
    end
    
    subgraph "System State"
        GLOBAL_MODE["volatile uint8_t requested_mode"]
        GLOBAL_CHAN["volatile uint16_t channel"]
        HOP_MODE["volatile uint8_t hop_mode"]
        LE_STATE["le_state_t le"]
    end
    
    PING --> SWITCH
    RX_SYMS --> SWITCH
    BTLE_SNIFF --> SWITCH
    SET_CHAN --> SWITCH
    STOP --> SWITCH
    
    SWITCH --> MODE_SET
    SWITCH --> PARAM_SET
    SWITCH --> RESPONSE
    
    MODE_SET --> GLOBAL_MODE
    PARAM_SET --> GLOBAL_CHAN
    PARAM_SET --> HOP_MODE
    PARAM_SET --> LE_STATE
```

Key command categories include:
- **Mode Control**: `UBERTOOTH_RX_SYMBOLS`, `UBERTOOTH_BTLE_SNIFFING`, `UBERTOOTH_STOP`
- **Channel Management**: `UBERTOOTH_SET_CHANNEL`, `UBERTOOTH_START_HOPPING`
- **Device Configuration**: `UBERTOOTH_SET_PAEN`, `UBERTOOTH_SET_PALEVEL`
- **Data Retrieval**: `UBERTOOTH_POLL`, `UBERTOOTH_GET_CLOCK`

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), [host/libubertooth/src/ubertooth_interface.h:42-117]()

### Mode Management System

The firmware operates using a dual-mode system with `mode` (current state) and `requested_mode` (target state) variables. This allows for clean state transitions and proper resource cleanup.

| Mode Constant | Value | Description |
|---------------|-------|-------------|
| `MODE_IDLE` | 0 | Radio off, no activity |
| `MODE_RX_SYMBOLS` | 1 | Raw symbol reception |
| `MODE_BT_FOLLOW` | 2 | Bluetooth Classic connection following |
| `MODE_BT_FOLLOW_LE` | 3 | Bluetooth LE connection following |
| `MODE_BT_PROMISC_LE` | 4 | Promiscuous LE monitoring |
| `MODE_SPECAN` | 5 | Spectrum analyzer |
| `MODE_TX_SYMBOLS` | 6 | Symbol transmission |

The main loop continuously checks for mode changes and performs transitions:

```c
if (requested_mode != mode) {
    // Cleanup current mode
    // Initialize new mode
    mode = requested_mode;
}
```

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:64-66](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1500-1600]()

### Data Pipeline Architecture

The firmware uses a DMA-based data pipeline for high-throughput packet capture with minimal CPU overhead.

```mermaid
graph TB
    subgraph "Radio Reception"
        CC2400["CC2400 Radio"]
        SSP["SSP Interface<br/>(SPI-like)"]
        DMA_CTRL["DMA Controller<br/>Channel 0"]
    end
    
    subgraph "Firmware Processing"
        DMA_IRQ["DMA_IRQHandler()"]
        BUFFER_MGMT["Buffer Management<br/>(active_rxbuf, idle_rxbuf)"]
        ENQUEUE["enqueue()<br/>Packet Formatting"]
    end
    
    subgraph "USB Streaming"
        USB_QUEUE["USB Packet Queue<br/>128 packet FIFO"]
        USB_HANDLER["handle_usb()<br/>Bulk Transfer"]
        DEQUEUE["dequeue_send()"]
    end
    
    CC2400 --> SSP
    SSP --> DMA_CTRL
    DMA_CTRL -.->|Interrupt per 50 bytes| DMA_IRQ
    DMA_IRQ --> BUFFER_MGMT
    BUFFER_MGMT --> ENQUEUE
    ENQUEUE --> USB_QUEUE
    USB_QUEUE --> USB_HANDLER
    USB_HANDLER --> DEQUEUE
```

**Buffer Management**:
- Double buffering with `active_rxbuf` and `idle_rxbuf` pointers
- DMA transfers 50 bytes (`DMA_SIZE`) per interrupt
- Buffers are swapped atomically in the DMA interrupt handler

**USB Packet Format** (`usb_pkt_rx` structure):
- 64 bytes total: 14 bytes metadata + 50 bytes payload data
- Includes timestamp, channel, RSSI statistics, and status flags

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:868-902](), [firmware/bluetooth_rxtx/ubertooth_usb.c:270-330](), [host/libubertooth/src/ubertooth_interface.h:171-183]()

## Operation Modes

### Bluetooth Classic Reception (`MODE_RX_SYMBOLS`)

Classic Bluetooth reception mode captures raw symbols and performs basic access code detection. The main reception function is `bt_stream_rx()`.

```mermaid
graph TB
    subgraph "bt_stream_rx() Flow"
        INIT["Initialize<br/>usb_queue_init()<br/>dio_ssp_init()<br/>dma_init_rx_symbols()"]
        CC2400_RX["cc2400_rx()<br/>Configure radio for BR/EDR"]
        CS_ENABLE["cs_trigger_enable()<br/>Carrier sense trigger"]
        WAIT_DMA["Wait for DMA transfer<br/>while (!rx_tc)"]
        RSSI_SAMPLE["RSSI sampling<br/>rssi_add()"]
        HOP_CHECK["Frequency hopping<br/>if (do_hop) hop()"]
        ENQUEUE_PKT["enqueue(BR_PACKET)<br/>Queue packet for USB"]
    end
    
    INIT --> CC2400_RX
    CC2400_RX --> CS_ENABLE
    CS_ENABLE --> WAIT_DMA
    WAIT_DMA --> RSSI_SAMPLE
    RSSI_SAMPLE --> HOP_CHECK
    HOP_CHECK --> ENQUEUE_PKT
    ENQUEUE_PKT --> WAIT_DMA
```

**Key Features**:
- Carrier sense triggering for packet detection
- Continuous RSSI monitoring during reception
- Automatic frequency hopping based on `hop_mode`
- Access code correlation for packet identification

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1332-1424](), [firmware/bluetooth_rxtx/bluetooth.c:164-195]()

### Bluetooth LE Following (`MODE_BT_FOLLOW_LE`)

BLE connection following uses a separate, more sophisticated packet processing system implemented in `le_phy.c`. This mode can track advertising packets and follow connection establishments.

```mermaid
graph TB
    subgraph "LE Following Architecture"
        LE_DMA["le_DMA_IRQHandler()<br/>Per-byte processing"]
        PACKET_QUEUE["packet_queue<br/>Received packet queue"]
        BUFFER_POOL["le_buffer_pool<br/>4 packet buffers"]
        CONN_MGMT["Connection Management<br/>le_conn_t structure"]
        TIMER1["TIMER1_IRQHandler()<br/>Connection events"]
    end
    
    subgraph "Connection Tracking"
        ADV_HANDLER["Advertising packet<br/>le_connect_handler()"]
        CONN_UPDATE["Connection updates<br/>connection_update_handler()"]
        CHAN_MAP["Channel map updates<br/>channel_map_update_handler()"]
        HOP_CALC["Channel hopping<br/>btle_next_hop()"]
    end
    
    LE_DMA --> PACKET_QUEUE
    PACKET_QUEUE --> BUFFER_POOL
    BUFFER_POOL --> CONN_MGMT
    TIMER1 --> CONN_MGMT
    
    CONN_MGMT --> ADV_HANDLER
    CONN_MGMT --> CONN_UPDATE
    CONN_MGMT --> CHAN_MAP
    CONN_MGMT --> HOP_CALC
```

**LE-Specific Features**:
- Per-byte DMA processing for accurate timing
- Connection parameter tracking (interval, hop increment, channel map)
- Automatic connection following with parameter updates
- Promiscuous mode for multiple connection monitoring

Sources: [firmware/bluetooth_rxtx/le_phy.c:300-400](), [firmware/bluetooth_rxtx/le_phy.c:783-848](), [firmware/bluetooth_rxtx/bluetooth_le.c:29-34]()

### Spectrum Analyzer (`MODE_SPECAN`)

Spectrum analyzer mode sweeps across channels measuring RSSI levels for RF environment analysis.

**Configuration Parameters**:
- `low_freq` and `high_freq`: Frequency range (2400-2483 MHz)
- `rssi_threshold`: Trigger level for LED indication
- Channel hopping: 25 Hz sweep rate (every 127 clock ticks)

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:72-74](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:394-403]()

## Frequency Hopping System

The firmware implements Bluetooth's frequency hopping algorithm with timer-based channel switching controlled by `TIMER0_IRQHandler()`.

```mermaid
graph TB
    subgraph "Hopping Control"
        TIMER0["TIMER0_IRQHandler()<br/>3.125 μs intervals"]
        CLKN_UPDATE["clkn update<br/>Master clock counter"]
        HOP_TRIGGER["Hop trigger logic<br/>Based on hop_mode"]
        DO_HOP["do_hop flag<br/>Signal for main loop"]
    end
    
    subgraph "Hop Algorithms"
        BT_CLASSIC["HOP_BLUETOOTH<br/>next_hop(clkn)<br/>1600 Hz rate"]
        BT_LE["HOP_BTLE<br/>btle_next_hop(le)<br/>Connection interval"]
        SWEEP["HOP_SWEEP<br/>Linear sweep<br/>25 Hz rate"]
        NONE["HOP_NONE<br/>Fixed channel<br/>25 Hz poll"]
    end
    
    subgraph "Radio Control"
        HOP_FUNC["hop() function"]
        CC2400_RETUNE["CC2400 retuning<br/>FSDIV register"]
        WAIT_LOCK["Wait for FS_LOCK"]
    end
    
    TIMER0 --> CLKN_UPDATE
    CLKN_UPDATE --> HOP_TRIGGER
    HOP_TRIGGER --> DO_HOP
    
    HOP_TRIGGER --> BT_CLASSIC
    HOP_TRIGGER --> BT_LE
    HOP_TRIGGER --> SWEEP
    HOP_TRIGGER --> NONE
    
    DO_HOP --> HOP_FUNC
    HOP_FUNC --> CC2400_RETUNE
    CC2400_RETUNE --> WAIT_LOCK
```

**Hopping Rates by Mode**:
- `HOP_BLUETOOTH`: 1600 Hz (every other clock tick)
- `HOP_BTLE`: Variable (connection interval based)
- `HOP_SWEEP`/`HOP_NONE`: 25 Hz (every 128 clock ticks)

**Clock Drift Compensation**:
The timer includes drift correction with `clk_drift_ppm` and `clk100ns_offset` for maintaining synchronization with remote devices.

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:740-809](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1258-1329](), [firmware/bluetooth_rxtx/bluetooth.c:131-162]()

## USB Command Interface

The firmware provides an extensive USB command interface with over 70 commands for device control and data retrieval.

### Command Categories

| Category | Commands | Purpose |
|----------|----------|---------|
| **Mode Control** | `PING`, `RX_SYMBOLS`, `BTLE_SNIFFING`, `STOP` | Operation mode management |
| **Radio Config** | `SET_CHANNEL`, `SET_MOD`, `SET_PALEVEL` | Radio parameter control |
| **Clock/Timing** | `SET_CLOCK`, `START_HOPPING`, `TRIM_CLOCK` | Synchronization control |
| **BLE Specific** | `SET_ACCESS_ADDRESS`, `BTLE_SET_TARGET`, `SET_CRC_VERIFY` | BLE monitoring config |
| **Device Info** | `GET_SERIAL`, `GET_PARTNUM`, `GET_BOARD_ID` | Hardware identification |

### USB Data Flow

```mermaid
graph LR
    subgraph "Host Application"
        CMD_CALL["Command function<br/>(cmd_btle_sniffing)"]
        LIBUSB["libusb_control_transfer()"]
    end
    
    subgraph "USB Protocol"
        CTRL_REQ["USB Control Request<br/>Vendor Type"]
        BULK_DATA["USB Bulk Transfer<br/>Packet stream"]
    end
    
    subgraph "Firmware"
        VENDOR_HANDLER["vendor_request_handler()"]
        USB_QUEUE["USB packet queue"]
        BULK_EP["Bulk endpoint handler"]
    end
    
    CMD_CALL --> LIBUSB
    LIBUSB --> CTRL_REQ
    CTRL_REQ --> VENDOR_HANDLER
    
    USB_QUEUE --> BULK_EP
    BULK_EP --> BULK_DATA
    BULK_DATA --> CMD_CALL
```

**Command Processing Flow**:
1. Host calls library function (e.g., `cmd_btle_sniffing()`)
2. Library sends USB control transfer with command ID
3. Firmware `vendor_request_handler()` processes command
4. Firmware updates global state and responds
5. Data streams back via USB bulk transfers

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737](), [host/libubertooth/src/ubertooth_control.c:127-134](), [firmware/bluetooth_rxtx/ubertooth_usb.c:212-218]()

## Radio Control and Configuration

The firmware controls the CC2400 radio chip through register configuration and strobe commands for different Bluetooth protocols.

### CC2400 Configuration Modes

**Bluetooth Classic** (`cc2400_rx()` and `cc2400_rx_sync()`):
- MDMCTRL: 0x0029 (160 kHz deviation)
- GRMDM: 0x0461 (packet mode with sync word detection)
- Sync word: 32-bit access code
- Frequency: channel - 1 MHz (1 MHz IF)

**Bluetooth LE** (`le_cc2400_init_rf()`):
- MDMCTRL: 0x0040 (250 kHz deviation) 
- GRMDM: 0x44E1 (packet mode, 2 sync error bits)
- Sync word: Bit-reversed access address
- Frequency: channel - 1 MHz (1 MHz IF)

**Power Control**:
- PA Level: 3-bit value (0-7) in FREND register
- PA Enable: `PAEN_SET`/`PAEN_CLR` macros
- High Gain Mode: `HGM_SET`/`HGM_CLR` macros

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:958-996](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:999-1067](), [firmware/bluetooth_rxtx/le_phy.c:447-491]()

---

# Page: Bootloader and DFU

# Bootloader and DFU

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/bootloader/bootloader.cpp](firmware/bootloader/bootloader.cpp)
- [firmware/bootloader/dfu.cpp](firmware/bootloader/dfu.cpp)
- [firmware/bootloader/dfu.h](firmware/bootloader/dfu.h)
- [firmware/bootloader/flash.h](firmware/bootloader/flash.h)
- [firmware/bootloader/iap.cpp](firmware/bootloader/iap.cpp)
- [firmware/bootloader/iap.h](firmware/bootloader/iap.h)
- [host/ubertooth-tools/getopt/getopt.c](host/ubertooth-tools/getopt/getopt.c)
- [host/ubertooth-tools/src/dfu.h](host/ubertooth-tools/src/dfu.h)
- [host/ubertooth-tools/src/ubertooth-dfu.c](host/ubertooth-tools/src/ubertooth-dfu.c)

</details>



This document covers the Ubertooth bootloader system and Device Firmware Update (DFU) functionality. The bootloader enables safe firmware updates over USB without requiring external programming hardware. This system consists of firmware components that run on the Ubertooth device and host-side tools for initiating firmware updates.

For information about building and flashing firmware, see [Firmware Build System](#3.4). For details about the main Bluetooth firmware that gets updated by this system, see [Main Bluetooth Firmware](#3.1).

## System Overview

The bootloader and DFU system operates as a two-stage boot process. The bootloader firmware occupies the first 16KB of flash memory and can either launch the main application firmware or enter DFU mode for firmware updates.

```mermaid
graph TB
    subgraph "Ubertooth Device"
        BOOT["Bootloader Firmware<br/>(0x0000-0x4000)"]
        APP["Application Firmware<br/>(0x4000-0x80000)"]
        FLASH["Flash Memory<br/>LPC175x Internal Flash"]
    end
    
    subgraph "Host System" 
        DFU_TOOL["ubertooth-dfu"]
        DFU_FILE["*.dfu File<br/>(Signed Firmware)"]
        BIN_FILE["*.bin File<br/>(Raw Binary)"]
    end
    
    subgraph "USB Communication"
        USB_DFU["USB DFU Class<br/>Control Transfers"]
    end
    
    BOOT -->|"Normal Boot"| APP
    BOOT -->|"DFU Mode Entry"| USB_DFU
    DFU_TOOL -->|"Control Messages"| USB_DFU
    USB_DFU -->|"Flash Programming"| FLASH
    DFU_FILE --> DFU_TOOL
    BIN_FILE -->|"sign operation"| DFU_TOOL
    DFU_TOOL -->|"generates"| DFU_FILE
```

**System Architecture Overview**

Sources: [firmware/bootloader/bootloader.cpp:281-304](), [host/ubertooth-tools/src/ubertooth-dfu.c:479-506]()

## Bootloader Firmware Components

The bootloader firmware consists of several C++ classes that implement the DFU protocol and flash programming functionality.

```mermaid
graph TB
    subgraph "Bootloader Firmware Classes"
        MAIN["main()<br/>bootloader.cpp"]
        DFU_CLASS["DFU Class<br/>dfu.cpp"]
        FLASH_CLASS["Flash Class<br/>flash.h"]
        IAP_CLASS["IAP Class<br/>iap.cpp"]
        USB_STACK["USB Stack<br/>usbapi.h"]
    end
    
    subgraph "Hardware Interfaces"
        LPC_FLASH["LPC175x Flash<br/>Internal Memory"]
        USB_HW["USB Hardware<br/>LPC175x USB Controller"]
        GPIO_PINS["GPIO Pins<br/>Entry Detection"]
    end
    
    MAIN -->|"creates"| DFU_CLASS
    MAIN -->|"initializes"| USB_STACK
    MAIN -->|"checks"| GPIO_PINS
    DFU_CLASS -->|"uses"| FLASH_CLASS
    FLASH_CLASS -->|"calls"| IAP_CLASS
    IAP_CLASS -->|"programs"| LPC_FLASH
    USB_STACK -->|"communicates via"| USB_HW
    DFU_CLASS -->|"handles requests from"| USB_STACK
```

**Bootloader Class Structure**

### DFU Class Implementation

The `DFU` class implements the USB DFU specification and manages firmware update operations. It maintains state according to the DFU state machine.

| Method | Purpose |
|--------|---------|
| `request_handler()` | Dispatches USB DFU requests |
| `request_dnload()` | Handles firmware download (write) |
| `request_upload()` | Handles firmware upload (read) |
| `request_getstatus()` | Returns DFU state and status |
| `request_getstate()` | Returns current DFU state |

The class defines DFU states as an enum in [firmware/bootloader/dfu.h:77-89]():

```cpp
enum State {
    APPIDLE, APPDETACH, DFUIDLE, DFUDNLOAD_SYNC,
    DFUDNBUSY, DFUDNLOAD_IDLE, DFUMANIFEST_SYNC,
    DFUMANIFEST, DFUMANIFEST_WAIT_RESET,
    DFUUPLOAD_IDLE, DFUERROR
};
```

### Flash Memory Management

The `Flash` class provides a high-level interface to the LPC175x flash memory through the IAP (In-Application Programming) interface. It implements write protection for the bootloader region.

The memory protection policy in [firmware/bootloader/dfu.cpp:26-31]() prevents overwriting the bootloader:

```cpp
struct memory_policy {
    static bool write_permitted(const uint32_t flash_address) {
        // Protect flash region containing bootloader.
        return (flash_address >= 0x4000);
    }
};
```

Sources: [firmware/bootloader/dfu.h:37-124](), [firmware/bootloader/dfu.cpp:33-38](), [firmware/bootloader/flash.h:27-80]()

## Host-side DFU Tool

The `ubertooth-dfu` tool provides command-line firmware update functionality. It can download firmware to devices, upload firmware from devices, and sign binary files with DFU metadata.

```mermaid
graph LR
    subgraph "ubertooth-dfu Operations"
        MAIN_FUNC["main()<br/>ubertooth-dfu.c:411"]
        SIGN_FUNC["sign()<br/>ubertooth-dfu.c:94"]
        DOWNLOAD_FUNC["download()<br/>ubertooth-dfu.c:332"]
        UPLOAD_FUNC["upload()<br/>ubertooth-dfu.c:273"]
        FIND_DEV["find_ubertooth_dfu_device()<br/>ubertooth-dfu.c:130"]
    end
    
    subgraph "USB Operations"
        LIBUSB["libusb_control_transfer()"]
        DFU_CMDS["DFU Control Messages<br/>REQ_DNLOAD, REQ_UPLOAD<br/>REQ_GETSTATUS, etc."]
    end
    
    MAIN_FUNC --> SIGN_FUNC
    MAIN_FUNC --> DOWNLOAD_FUNC  
    MAIN_FUNC --> UPLOAD_FUNC
    MAIN_FUNC --> FIND_DEV
    DOWNLOAD_FUNC --> LIBUSB
    UPLOAD_FUNC --> LIBUSB
    LIBUSB --> DFU_CMDS
```

**Host Tool Operation Flow**

### Command Line Interface

The tool supports these primary operations:

| Option | Function | Description |
|--------|----------|-------------|
| `-d <file>` | `FUNC_DOWNLOAD` | Write DFU file to device |
| `-u <file>` | `FUNC_UPLOAD` | Read firmware from device |
| `-s <file>` | `FUNC_SIGN` | Add DFU suffix to binary |
| `-r` | `FUNC_RESET` | Reset device after operations |

### DFU File Format

DFU files contain the firmware binary plus a 16-byte suffix with metadata and CRC32 checksum. The suffix structure is defined in [host/ubertooth-tools/src/dfu.h:63-71]():

```cpp
typedef struct DFU_suffix {
    uint16_t bcdDevice;
    uint16_t idProduct; 
    uint16_t idVendor;
    uint16_t bcdDFU;
    uint8_t ucDfuSig[3];  // "UFD" signature
    uint8_t bLength;
    uint32_t dwCRC;
} DFU_suffix;
```

Sources: [host/ubertooth-tools/src/ubertooth-dfu.c:411-542](), [host/ubertooth-tools/src/dfu.h:63-71]()

## DFU Protocol and Communication

The DFU protocol operates over USB using class-specific control transfers. The bootloader implements the standard USB DFU 1.1 specification.

```mermaid
sequenceDiagram
    participant Host as "ubertooth-dfu"
    participant Device as "Bootloader DFU"
    participant Flash as "Flash Memory"
    
    Host->>Device: "REQ_GETSTATUS"
    Device->>Host: "Status: DFUIDLE"
    
    loop "For each 256-byte block"
        Host->>Device: "REQ_DNLOAD (block data)"
        Device->>Flash: "Write block to flash"
        Host->>Device: "REQ_GETSTATUS" 
        Device->>Host: "Status: DFUDNLOAD_IDLE"
    end
    
    Host->>Device: "REQ_DNLOAD (zero length)"
    Device->>Host: "Status: DFUMANIFEST_SYNC"
    Host->>Device: "REQ_GETSTATUS"
    Device->>Host: "Status: DFUIDLE"
    
    Host->>Device: "REQ_DETACH"
    Device->>Device: "Reset to application"
```

**DFU Download Protocol Sequence**

### USB Control Transfer Details

The DFU protocol uses these USB control requests defined in [host/ubertooth-tools/src/dfu.h:23-29]():

| Request | Value | Purpose |
|---------|-------|---------|
| `REQ_DETACH` | 0 | Detach from DFU mode |
| `REQ_DNLOAD` | 1 | Download firmware data |
| `REQ_UPLOAD` | 2 | Upload firmware data |
| `REQ_GETSTATUS` | 3 | Get DFU status |
| `REQ_CLRSTATUS` | 4 | Clear error status |
| `REQ_GETSTATE` | 5 | Get DFU state |
| `REQ_ABORT` | 6 | Abort current operation |

Block transfers use 256-byte chunks as defined by `BLOCK_SIZE` in [host/ubertooth-tools/src/dfu.h:121]() and `transfer_size` in [firmware/bootloader/dfu.h:40]().

Sources: [firmware/bootloader/dfu.cpp:40-68](), [host/ubertooth-tools/src/dfu.h:23-29](), [host/ubertooth-tools/src/ubertooth-dfu.c:332-373]()

## Flash Memory Layout and Protection

The bootloader manages LPC175x flash memory with specific layout constraints and write protection.

```mermaid
graph TB
    subgraph "LPC175x Flash Memory Layout"
        BOOT_REGION["Bootloader Region<br/>0x00000000 - 0x00003FFF<br/>(16KB)<br/>PROTECTED"]
        APP_REGION["Application Region<br/>0x00004000 - 0x0007FFFF<br/>(496KB)<br/>WRITABLE"]
        UNUSED["Unused Space<br/>0x00080000+"]
    end
    
    subgraph "Sector Layout (First 64KB)"
        SECT0["Sector 0<br/>0x0000-0x0FFF<br/>4KB"]
        SECT1["Sector 1<br/>0x1000-0x1FFF<br/>4KB"] 
        SECT2["Sector 2<br/>0x2000-0x2FFF<br/>4KB"]
        SECT3["Sector 3<br/>0x3000-0x3FFF<br/>4KB"]
        SECT4["Sector 4<br/>0x4000-0x7FFF<br/>32KB"]
    end
    
    BOOT_REGION -.->|"maps to"| SECT0
    BOOT_REGION -.->|"maps to"| SECT1
    BOOT_REGION -.->|"maps to"| SECT2  
    BOOT_REGION -.->|"maps to"| SECT3
    APP_REGION -.->|"starts at"| SECT4
```

**Flash Memory Layout and Protection**

### IAP Interface

The bootloader uses the LPC175x In-Application Programming (IAP) interface to modify flash memory. The `IAP` class wraps the ROM-based IAP functions:

| IAP Function | Command | Purpose |
|--------------|---------|---------|
| `prepare_sectors_for_write_operation()` | 50 | Prepare sectors for writing |
| `copy_ram_to_flash()` | 51 | Copy data from RAM to flash |
| `erase_sectors()` | 52 | Erase flash sectors |
| `blank_check_sectors()` | 53 | Verify sectors are erased |

The IAP entry point is located at the fixed ROM address `0x1FFF1FF1` as defined in [firmware/bootloader/iap.cpp:115]().

### Memory Constants

Key memory layout constants are defined in [host/ubertooth-tools/src/dfu.h:119-123]():

```cpp
#define BOOTLOADER_OFFSET 0x0
#define BOOTLOADER_SIZE 0x4000    // 16KB
#define BLOCK_SIZE (1<<8)         // 256 bytes
#define SECTOR_SIZE (1<<12)       // 4KB
```

Sources: [firmware/bootloader/flash.h:52-79](), [firmware/bootloader/iap.h:27-67](), [host/ubertooth-tools/src/dfu.h:119-123]()

## Usage Workflow

### Entering DFU Mode

The bootloader enters DFU mode through several trigger mechanisms checked in [firmware/bootloader/bootloader.cpp:281-304]():

1. **DFU Mode Flag**: Set by application via `bootloader_ctrl = DFU_MODE`
2. **GPIO Pin**: Hardware jumper on expansion connector pin to ground
3. **USB Detection**: VBUS presence required for any DFU operation

### Typical Update Sequence

```mermaid
graph TD
    START["Power On / Reset"]
    CHECK_VBUS["Check VBUS Present"]
    CHECK_DFU_FLAG["Check bootloader_ctrl == DFU_MODE"]
    CHECK_GPIO["Check ENTRY_PIN Jumpered"]
    BOOT_APP["run_application()"]
    INIT_DFU["ubertooth_init()<br/>run_bootloader()"]
    DFU_LOOP["DFU Main Loop<br/>Handle USB Requests"]
    TIMEOUT["DFU_TIMEOUT<br/>1572864 cycles"]
    RESET_DEV["reset()"]
    
    START --> CHECK_VBUS
    CHECK_VBUS -->|"No VBUS"| BOOT_APP
    CHECK_VBUS -->|"VBUS Present"| CHECK_DFU_FLAG
    CHECK_DFU_FLAG -->|"DFU_MODE Set"| INIT_DFU
    CHECK_DFU_FLAG -->|"Not Set"| CHECK_GPIO
    CHECK_GPIO -->|"Pin Jumpered"| INIT_DFU
    CHECK_GPIO -->|"No Jumper"| BOOT_APP
    INIT_DFU --> DFU_LOOP
    DFU_LOOP -->|"No Activity"| TIMEOUT
    DFU_LOOP -->|"Complete"| RESET_DEV
    TIMEOUT --> RESET_DEV
    RESET_DEV --> START
```

**Bootloader Decision Flow**

### Host-side Commands

Typical firmware update command:
```bash
ubertooth-dfu -d bluetooth_rxtx.dfu -r
```

This command:
1. Downloads the signed DFU file to the device
2. Resets the device to boot the new firmware

To create a signed DFU file from a binary:
```bash
ubertooth-dfu -s bluetooth_rxtx.bin
```

This generates `bluetooth_rxtx.dfu` with proper DFU suffix and CRC.

Sources: [firmware/bootloader/bootloader.cpp:281-304](), [host/ubertooth-tools/src/ubertooth-dfu.c:389-404]()

---

# Page: Common Firmware Components

# Common Firmware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/blinky/README](firmware/blinky/README)
- [firmware/blinky/blinky.c](firmware/blinky/blinky.c)
- [firmware/bluetooth_rxtx/fault.c](firmware/bluetooth_rxtx/fault.c)
- [firmware/common/LPC17xx_Interrupts.c](firmware/common/LPC17xx_Interrupts.c)
- [firmware/common/LPC17xx_Linker_Script_bootloader.ld](firmware/common/LPC17xx_Linker_Script_bootloader.ld)
- [firmware/common/LPC17xx_Linker_Script_with_bootloader.ld](firmware/common/LPC17xx_Linker_Script_with_bootloader.ld)
- [firmware/common/LPC17xx_Linker_Script_without_bootloader.ld](firmware/common/LPC17xx_Linker_Script_without_bootloader.ld)
- [firmware/common/LPC17xx_Startup.c](firmware/common/LPC17xx_Startup.c)
- [firmware/common/cc2400.h](firmware/common/cc2400.h)
- [firmware/common/lpc17.h](firmware/common/lpc17.h)
- [firmware/common/sections.ld](firmware/common/sections.ld)
- [firmware/common/types.h](firmware/common/types.h)
- [firmware/common/ubertooth.c](firmware/common/ubertooth.c)
- [firmware/common/ubertooth.h](firmware/common/ubertooth.h)
- [firmware/common/usb_serial.c](firmware/common/usb_serial.c)

</details>



This document covers the shared firmware components that provide hardware abstraction, initialization routines, and utility functions used across all Ubertooth firmware variants. These components form the foundation layer that enables higher-level firmware like the main Bluetooth firmware to operate. For information about the main Bluetooth operational firmware, see [Main Bluetooth Firmware](#3.1). For bootloader functionality, see [Bootloader and DFU](#3.2).

## Overview

The common firmware components provide essential services for Ubertooth hardware operation, including hardware initialization, CC2400 radio control, USB communication, and system utilities. These components are implemented primarily in [firmware/common/ubertooth.c]() and supporting files, offering a consistent API for all firmware variants to interact with the underlying hardware.

## Hardware Abstraction Architecture

```mermaid
graph TB
    subgraph "Higher Level Firmware"
        MAIN_FW["Main Firmware (bluetooth_rxtx)"]
        TEST_FW["Test Firmwares (blinky, etc)"]
        BOOT_FW["Bootloader Firmware"]
    end
    
    subgraph "Common Firmware API"
        UBERTOOTH_API["ubertooth.h API Functions"]
        INIT_FUNCS["Initialization Functions"]
        CC2400_FUNCS["CC2400 Control Functions"] 
        USB_FUNCS["USB Serial Functions"]
        UTIL_FUNCS["Utility Functions"]
    end
    
    subgraph "Hardware Abstraction Layer"
        GPIO_CTRL["GPIO Control (gpio_init)"]
        CLOCK_CTRL["Clock Control (clock_start)"]
        CC2400_SPI["CC2400 SPI Interface"]
        USB_STACK["USB Stack"]
        DELAY_FUNCS["Timing Functions"]
    end
    
    subgraph "Hardware Registers"
        LPC17_REGS["LPC17xx Registers (lpc17.h)"]
        CC2400_REGS["CC2400 Registers (cc2400.h)"]
        PIN_DEFS["Pin Definitions"]
    end
    
    MAIN_FW --> UBERTOOTH_API
    TEST_FW --> UBERTOOTH_API
    BOOT_FW --> UBERTOOTH_API
    
    UBERTOOTH_API --> INIT_FUNCS
    UBERTOOTH_API --> CC2400_FUNCS
    UBERTOOTH_API --> USB_FUNCS
    UBERTOOTH_API --> UTIL_FUNCS
    
    INIT_FUNCS --> GPIO_CTRL
    INIT_FUNCS --> CLOCK_CTRL
    CC2400_FUNCS --> CC2400_SPI
    USB_FUNCS --> USB_STACK
    UTIL_FUNCS --> DELAY_FUNCS
    
    GPIO_CTRL --> LPC17_REGS
    CLOCK_CTRL --> LPC17_REGS
    CC2400_SPI --> CC2400_REGS
    USB_STACK --> LPC17_REGS
    DELAY_FUNCS --> LPC17_REGS
    
    GPIO_CTRL --> PIN_DEFS
    CC2400_SPI --> PIN_DEFS
```

Sources: [firmware/common/ubertooth.h](), [firmware/common/ubertooth.c](), [firmware/common/lpc17.h](), [firmware/common/cc2400.h]()

## Core Initialization Functions

The common firmware provides a standardized initialization sequence through key functions that set up the hardware for operation.

### Primary Initialization Entry Points

| Function | Purpose | File Location |
|----------|---------|---------------|
| `ubertooth_init()` | Main initialization entry point | [firmware/common/ubertooth.c:155-160]() |
| `gpio_init()` | GPIO pin configuration | [firmware/common/ubertooth.c:65-113]() |
| `cc2400_init()` | CC2400 radio initialization | [firmware/common/ubertooth.c:221-257]() |
| `clock_start()` | System clock configuration | [firmware/common/ubertooth.c:446-524]() |

### Initialization Flow

```mermaid
graph TD
    START["Firmware Start"] --> UBERTOOTH_INIT["ubertooth_init()"]
    UBERTOOTH_INIT --> GPIO_INIT["gpio_init()"]
    GPIO_INIT --> CC2400_INIT["cc2400_init()"]
    CC2400_INIT --> CLOCK_START["clock_start()"]
    
    GPIO_INIT --> ALL_PINS_OFF["all_pins_off()"]
    GPIO_INIT --> PIN_CONFIG["Configure FIO0DIR-FIO4DIR"]
    GPIO_INIT --> BOARD_SPECIFIC["Board-specific pin setup"]
    
    CC2400_INIT --> ATEST_INIT["atest_init()"]
    CC2400_INIT --> POWER_1V8["CC1V8_SET"]
    CC2400_INIT --> POWER_3V3["CC3V3_SET"]
    CC2400_INIT --> MANAND_SET["cc2400_set(MANAND, 0x7fff)"]
    
    CLOCK_START --> FLASH_CONFIG["Configure FLASHCFG"]
    CLOCK_START --> INTERNAL_OSC["Switch to internal oscillator"]
    CLOCK_START --> PLL_CONFIG["Configure PLL0 and PLL1"]
    CLOCK_START --> MAIN_OSC["Activate 16MHz main oscillator"]
    
    CLOCK_START --> READY["System Ready"]
```

Sources: [firmware/common/ubertooth.c:155-160](), [firmware/common/ubertooth.c:65-113](), [firmware/common/ubertooth.c:221-257](), [firmware/common/ubertooth.c:446-524]()

## CC2400 Radio Control Interface

The common firmware provides a comprehensive interface for controlling the CC2400 radio transceiver through SPI communication and register manipulation.

### CC2400 Control Functions

```mermaid
graph LR
    subgraph "High Level Control"
        TUNE_RX["cc2400_tune_rx()"]
        TUNE_TX["cc2400_tune_tx()"]
        HOP_RX["cc2400_hop_rx()"]
        HOP_TX["cc2400_hop_tx()"]
        RESET["cc2400_reset()"]
    end
    
    subgraph "Register Access"
        GET_REG["cc2400_get()"]
        SET_REG["cc2400_set()"]
        GET8["cc2400_get8()"]
        SET8["cc2400_set8()"]
        STATUS["cc2400_status()"]
        STROBE["cc2400_strobe()"]
    end
    
    subgraph "FIFO Operations"
        FIFO_WRITE["cc2400_fifo_write()"]
        FIFO_READ["cc2400_fifo_read()"]
    end
    
    subgraph "SPI Transport"
        SPI_TRANS["cc2400_spi()"]
        BIT_BANG["Bit-banged SPI implementation"]
    end
    
    TUNE_RX --> SET_REG
    TUNE_TX --> SET_REG
    HOP_RX --> STROBE
    HOP_TX --> STROBE
    RESET --> SET_REG
    
    GET_REG --> SPI_TRANS
    SET_REG --> SPI_TRANS
    GET8 --> SPI_TRANS
    SET8 --> SPI_TRANS
    STATUS --> SPI_TRANS
    STROBE --> SPI_TRANS
    
    FIFO_WRITE --> BIT_BANG
    FIFO_READ --> BIT_BANG
    
    SPI_TRANS --> BIT_BANG
```

### SPI Implementation Details

The CC2400 SPI interface is implemented using bit-banging due to hardware constraints, as described in the code comments at [firmware/common/ubertooth.c:264-271](). The implementation uses direct GPIO manipulation for clock, data, and chip select signals.

**Key SPI Functions:**
- `cc2400_spi()` - Core SPI transaction handler
- `cc2400_fifo_write()` - FIFO write with specialized timing
- `cc2400_fifo_read()` - FIFO read with delay handling

Sources: [firmware/common/ubertooth.c:272-431](), [firmware/common/cc2400.h:31-154]()

## GPIO and Pin Management

The common firmware manages GPIO configuration across different Ubertooth hardware variants through conditional compilation and pin mapping.

### Hardware Variant Support

| Hardware | Board ID | Key Differences |
|----------|----------|-----------------|
| Ubertooth Zero | `BOARD_ID_UBERTOOTH_ZERO` | Different pin assignments for LEDs and CC2400 |
| Ubertooth One | `BOARD_ID_UBERTOOTH_ONE` | Includes CC2591 PA control pins |
| TC13Badge | `BOARD_ID_TC13BADGE` | Special R8C microcontroller interface |

### Pin Control Abstractions

```mermaid
graph TB
    subgraph "Pin Control Macros"
        LED_CTRL["LED Control (USRLED_SET/CLR, RXLED_SET/CLR, TXLED_SET/CLR)"]
        CC2400_CTRL["CC2400 Control (CSN_SET/CLR, SCLK_SET/CLR, MOSI_SET/CLR)"]
        POWER_CTRL["Power Control (CC1V8_SET/CLR, CC3V3_SET/CLR)"]
        PA_CTRL["PA Control (PAEN_SET/CLR, HGM_SET/CLR)"]
    end
    
    subgraph "Hardware Registers"
        FIO0["FIO0DIR/PIN/SET/CLR"]
        FIO1["FIO1DIR/PIN/SET/CLR"]
        FIO2["FIO2DIR/PIN/SET/CLR"]
        FIO4["FIO4DIR/PIN/SET/CLR"]
    end
    
    subgraph "Pin Definitions"
        UB_ZERO["PIN_* definitions for Ubertooth Zero"]
        UB_ONE["PIN_* definitions for Ubertooth One"]
        TC13["PIN_* definitions for TC13Badge"]
    end
    
    LED_CTRL --> FIO0
    LED_CTRL --> FIO1
    LED_CTRL --> FIO4
    
    CC2400_CTRL --> FIO1
    CC2400_CTRL --> FIO2
    
    POWER_CTRL --> FIO1
    
    PA_CTRL --> FIO2
    
    FIO0 --> UB_ZERO
    FIO1 --> UB_ONE
    FIO2 --> TC13
```

Sources: [firmware/common/ubertooth.h:70-281](), [firmware/common/ubertooth.c:65-113]()

## USB Serial Communication

The common firmware includes a complete USB serial (CDC-ACM) implementation that provides a virtual COM port interface for host communication.

### USB Serial Architecture

```mermaid
graph TD
    subgraph "Application Layer"
        VCOM_PUT["VCOM_putchar()"]
        VCOM_GET["VCOM_getchar()"]
    end
    
    subgraph "FIFO Management"
        TX_FIFO["TX FIFO (txfifo)"]
        RX_FIFO["RX FIFO (rxfifo)"]
        FIFO_OPS["fifo_put(), fifo_get(), fifo_avail()"]
    end
    
    subgraph "USB Protocol Layer"
        BULK_IN["BulkIn() endpoint handler"]
        BULK_OUT["BulkOut() endpoint handler"]
        CLASS_REQ["HandleClassRequest()"]
        FRAME_HANDLER["USBFrameHandler()"]
    end
    
    subgraph "USB Hardware Layer"
        USB_STACK["USB Hardware Abstraction"]
        USB_ENDPOINTS["USB Endpoint Management"]
        USB_DESCRIPTORS["USB Device Descriptors"]
    end
    
    VCOM_PUT --> TX_FIFO
    VCOM_GET --> RX_FIFO
    
    TX_FIFO --> FIFO_OPS
    RX_FIFO --> FIFO_OPS
    
    FIFO_OPS --> BULK_IN
    FIFO_OPS --> BULK_OUT
    
    BULK_IN --> USB_STACK
    BULK_OUT --> USB_STACK
    CLASS_REQ --> USB_STACK
    FRAME_HANDLER --> USB_STACK
    
    USB_STACK --> USB_ENDPOINTS
    USB_STACK --> USB_DESCRIPTORS
```

### USB Descriptor Configuration

The USB serial implementation defines itself as a CDC-ACM device with specific vendor/product IDs:
- **Vendor ID**: `0xFFFF`
- **Product ID**: `0x0005`  
- **Device Class**: CDC (Communications Device Class)
- **Interface Protocol**: ACM (Abstract Control Model)

Sources: [firmware/common/usb_serial.c:66-184](), [firmware/common/usb_serial.c:332-399]()

## System Utilities and Helper Functions

The common firmware provides various utility functions for timing, bit manipulation, and device identification.

### Timing and Delay Functions

| Function | Purpose | Resolution |
|----------|---------|------------|
| `wait(u8 seconds)` | Second-level delays | 1 second |
| `wait_ms(u32 ms)` | Millisecond delays | 1 millisecond |
| `wait_us(u32 us)` | Microsecond delays | ~2.5 microseconds |

### Device Information Functions

```mermaid
graph LR
    subgraph "IAP Interface"
        IAP_ENTRY["iap_entry function pointer"]
        IAP_COMMANDS["IAP Command Constants"]
    end
    
    subgraph "Device Info Functions"
        GET_PART["get_part_num()"]
        GET_SERIAL["get_device_serial()"]
        SET_ISP["set_isp()"]
    end
    
    subgraph "Device Information"
        PART_NUM["LPC17xx Part Number"]
        SERIAL_NUM["Unique Device Serial"]
        ISP_MODE["In-System Programming Mode"]
    end
    
    GET_PART --> IAP_ENTRY
    GET_SERIAL --> IAP_ENTRY
    SET_ISP --> IAP_ENTRY
    
    IAP_ENTRY --> IAP_COMMANDS
    
    GET_PART --> PART_NUM
    GET_SERIAL --> SERIAL_NUM
    SET_ISP --> ISP_MODE
```

### Bit Manipulation Utilities

The common firmware includes optimized bit manipulation functions:
- `rbit(u32 value)` - Efficient 32-bit bit reversal using ARM assembly
- Hardware register access macros for atomic bit operations

Sources: [firmware/common/ubertooth.c:27-58](), [firmware/common/ubertooth.c:625-672](), [firmware/common/ubertooth.c:39-44]()

## Memory Layout and Linker Configuration

The common firmware supports different memory layouts depending on whether a bootloader is present.

### Memory Configuration Options

| Configuration | ROM Origin | ROM Length | Purpose |
|---------------|------------|------------|---------|
| With Bootloader | `0x00004000` | 112K | Application starts after 16K bootloader |
| Without Bootloader | `0x00000000` | 128K | Application uses full flash space |
| Bootloader Only | `0x00000000` | 16K | Bootloader-specific layout |

### Special Memory Regions

The linker scripts define several special memory regions:
- **Persistent Data**: 32-byte region at RAM start for bootloader communication
- **Bootloader Control**: Variable at `_persistent_start + 0x1C` for DFU mode signaling
- **Stack Reserve**: 32 bytes reserved at top of RAM for IAP operations

Sources: [firmware/common/LPC17xx_Linker_Script_with_bootloader.ld](), [firmware/common/LPC17xx_Linker_Script_without_bootloader.ld](), [firmware/common/sections.ld:111-147]()

## Operating Mode Framework

The common firmware defines a standardized operating mode system used by higher-level firmware to manage device functionality.

### Operating Mode Enumeration

```mermaid
graph TD
    subgraph "Basic Modes"
        IDLE["MODE_IDLE (0)"]
        RX_SYM["MODE_RX_SYMBOLS (1)"]
        TX_SYM["MODE_TX_SYMBOLS (2)"]
        RESET_MODE["MODE_RESET (11)"]
    end
    
    subgraph "Test Modes"
        TX_TEST["MODE_TX_TEST (3)"]
        SPECAN["MODE_SPECAN (4)"]
        RANGE["MODE_RANGE_TEST (5)"]
        LED_SPECAN["MODE_LED_SPECAN (7)"]
    end
    
    subgraph "Bluetooth Modes"
        BT_FOLLOW["MODE_BT_FOLLOW (8)"]
        BT_FOLLOW_LE["MODE_BT_FOLLOW_LE (9)"]
        BT_PROMISC_LE["MODE_BT_PROMISC_LE (10)"]
        BT_SLAVE_LE["MODE_BT_SLAVE_LE (12)"]
    end
    
    subgraph "Advanced Modes"
        REPEATER["MODE_REPEATER (6)"]
        EGO["MODE_EGO (13)"]
        AFH["MODE_AFH (14)"]
        RX_GENERIC["MODE_RX_GENERIC (15)"]
        TX_GENERIC["MODE_TX_GENERIC (16)"]
    end
```

These modes provide a standardized interface for the main firmware to implement different operational behaviors while relying on the common firmware foundation.

Sources: [firmware/common/ubertooth.h:33-53]()

---

# Page: Firmware Build System

# Firmware Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/Makefile](firmware/Makefile)
- [firmware/assembly_test/Makefile](firmware/assembly_test/Makefile)
- [firmware/assembly_test/assembly_test.c](firmware/assembly_test/assembly_test.c)
- [firmware/blinky/Makefile](firmware/blinky/Makefile)
- [firmware/bluetooth_rxtx/Makefile](firmware/bluetooth_rxtx/Makefile)
- [firmware/bootloader/Makefile](firmware/bootloader/Makefile)
- [firmware/bootloader/README](firmware/bootloader/README)
- [firmware/cc2400_test/Makefile](firmware/cc2400_test/Makefile)
- [firmware/clock_test/Makefile](firmware/clock_test/Makefile)
- [firmware/clock_test/clock_test.c](firmware/clock_test/clock_test.c)
- [firmware/common.mk](firmware/common.mk)
- [firmware/usb_test/Makefile](firmware/usb_test/Makefile)

</details>



The Ubertooth firmware build system provides a standardized Make-based infrastructure for compiling, linking, and flashing firmware for Ubertooth devices. It supports cross-compilation for ARM Cortex-M3 microcontrollers with multiple board variants and output formats, including Device Firmware Update (DFU) files for over-the-air firmware updates.

For information about specific firmware components that use this build system, see [Main Bluetooth Firmware](#3.1), [Bootloader and DFU](#3.2), and [Common Firmware Components](#3.3).

## Build System Architecture

The firmware build system follows a hierarchical structure with shared common build logic and project-specific configurations.

```mermaid
graph TD
    TopMake["firmware/Makefile<br/>Top-level coordinator"]
    CommonMK["firmware/common.mk<br/>Shared build infrastructure"]
    
    subgraph "Firmware Projects"
        BTRXTXMake["bluetooth_rxtx/Makefile<br/>Main firmware build"]
        BootMake["bootloader/Makefile<br/>Bootloader build"]
        TestMakes["Test firmware Makefiles<br/>blinky, clock_test, etc."]
    end
    
    subgraph "Build Artifacts"
        ELF["TARGET.elf<br/>Linked executable"]
        HEX["TARGET.hex<br/>Intel HEX format"]
        BIN["TARGET.bin<br/>Raw binary"]
        DFU["TARGET.dfu<br/>DFU update file"]
    end
    
    subgraph "Toolchain"
        GCC["arm-none-eabi-gcc<br/>Cross compiler"]
        OBJCOPY["arm-none-eabi-objcopy<br/>Format converter"]
        DFU_TOOL["ubertooth-dfu<br/>DFU file creator"]
    end
    
    TopMake --> BTRXTXMake
    TopMake --> BootMake
    TopMake --> TestMakes
    
    BTRXTXMake --> CommonMK
    BootMake --> CommonMK
    TestMakes --> CommonMK
    
    CommonMK --> GCC
    CommonMK --> OBJCOPY
    CommonMK --> DFU_TOOL
    
    GCC --> ELF
    ELF --> HEX
    ELF --> BIN
    BIN --> DFU
```

Sources: [firmware/Makefile:1-45](), [firmware/common.mk:1-488](), [firmware/bluetooth_rxtx/Makefile:1-34]()

## Common Build Infrastructure

The `common.mk` file provides the core build infrastructure shared across all firmware projects. It defines cross-compilation settings, board configurations, and standardized build targets.

### Board Configuration

The build system supports multiple hardware variants through board-specific compilation flags:

| Board | Flag | Description |
|-------|------|-------------|
| `UBERTOOTH_ONE` | `-DUBERTOOTH_ONE` | Default production hardware |
| `UBERTOOTH_ZERO` | `-DUBERTOOTH_ZERO` | Development prototype |

**TX Enable Control**: Transmission features can be disabled by setting `DISABLE_TX=1` to remove the `-DTX_ENABLE` flag.

### Version Information

The build system automatically embeds version and build information:

```makefile
GIT_REVISION = -D'GIT_REVISION="git-$(shell git log --pretty=format:'%h' -n 1)$(DIRTY_FLAG)"'
COMPILE_BY = -D'COMPILE_BY="$(shell whoami)"'
COMPILE_HOST = -D'COMPILE_HOST="$(shell hostname -s)"'
TIMESTAMP = -D'TIMESTAMP="$(shell date)"'
```

Sources: [firmware/common.mk:55-66]()

## Cross-Compilation Configuration

```mermaid
graph LR
    subgraph "Target Platform"
        CPU["cortex-m3<br/>ARM Cortex-M3"]
        MODE["mthumb<br/>Thumb instruction set"]
        FLAGS["-mapcs-frame<br/>-mthumb-interwork"]
    end
    
    subgraph "Toolchain Prefix"
        CROSS["arm-none-eabi-<br/>Cross-compile prefix"]
    end
    
    subgraph "Tools"
        CC["gcc<br/>Compiler"]
        LD["gcc -T<br/>Linker"]
        OBJCOPY["objcopy<br/>Format converter"]
        SIZE["size<br/>Binary analyzer"]
    end
    
    CROSS --> CC
    CROSS --> LD
    CROSS --> OBJCOPY
    CROSS --> SIZE
    
    CPU --> CC
    MODE --> CC
    FLAGS --> CC
```

The build system targets ARM Cortex-M3 microcontrollers using the `arm-none-eabi` GNU toolchain with Thumb instruction set for code density optimization.

Sources: [firmware/common.mk:68-76](), [firmware/common.mk:251-261]()

## Build Targets and Output Formats

The build system generates multiple output formats to support different programming and deployment methods:

### Primary Build Flow

```mermaid
graph TD
    SRC["Source Files<br/>.c, .cpp, .S"]
    OBJ["Object Files<br/>.o"]
    ELF["ELF Executable<br/>TARGET.elf"]
    
    subgraph "Output Formats"
        HEX["Intel HEX<br/>TARGET.hex"]
        BIN["Raw Binary<br/>TARGET.bin"]
        SREC["Motorola S-Record<br/>TARGET.srec"]
        DFU["DFU File<br/>TARGET.dfu"]
    end
    
    subgraph "Analysis Files"
        LSS["Listing<br/>TARGET.lss"]
        SYM["Symbol Table<br/>TARGET.sym"]
        MAP["Memory Map<br/>TARGET.map"]
    end
    
    SRC --> OBJ
    OBJ --> ELF
    ELF --> HEX
    ELF --> BIN
    ELF --> SREC
    ELF --> LSS
    ELF --> SYM
    BIN --> DFU
```

### Build Target Commands

| Target | Command | Output |
|--------|---------|--------|
| `all` | `make all` | Complete build with size information |
| `elf` | `make elf` | Linked executable file |
| `hex` | `make hex` | Intel HEX format for programmers |
| `bin` | `make bin` | Raw binary for DFU |
| `dfu` | `make dfu` | DFU file with checksum |
| `clean` | `make clean` | Remove build artifacts |
| `program` | `make program` | Flash via ISP programmer |

Sources: [firmware/common.mk:301-306](), [firmware/common.mk:354-391]()

## Linker Configuration

The build system uses different linker scripts depending on the target firmware:

### Linker Script Selection

```mermaid
graph TD
    subgraph "Bootloader Build"
        BootScript["LPC17xx_Linker_Script_bootloader.ld<br/>Bootloader at 0x0000"]
    end
    
    subgraph "Application Build"
        AppScript["LPC17xx_Linker_Script_with_bootloader.ld<br/>Application at 0x4000"]
    end
    
    subgraph "Standalone Build"
        StandaloneScript["LPC17xx_Linker_Script_without_bootloader.ld<br/>Application at 0x0000"]
    end
    
    subgraph "Memory Layout"
        Flash["Flash Memory<br/>0x0000 - 0x7FFFF"]
        BootSpace["Bootloader Space<br/>0x0000 - 0x3FFF"]
        AppSpace["Application Space<br/>0x4000 - 0x7FFFF"]
    end
    
    BootScript --> BootSpace
    AppScript --> AppSpace
    StandaloneScript --> Flash
```

**Default Configuration**: Most firmware uses `LPC17xx_Linker_Script_with_bootloader.ld` to coexist with the bootloader.

**Assembly Test Exception**: The assembly test firmware uses the standalone linker script since it's designed to be programmed without a bootloader.

Sources: [firmware/common.mk:116](), [firmware/bootloader/Makefile:112](), [firmware/assembly_test/Makefile:21]()

## DFU File Generation

The build system creates Device Firmware Update (DFU) files for over-the-air firmware updates:

### DFU Creation Process

```mermaid
graph LR
    BIN["TARGET.bin<br/>Raw binary"]
    DFU_TOOL["ubertooth-dfu<br/>DFU tool"]
    DFU["TARGET.dfu<br/>DFU file with<br/>checksum + suffix"]
    
    BIN --> DFU_TOOL
    DFU_TOOL --> DFU
    
    subgraph "DFU Structure"
        PAYLOAD["Binary Payload"]
        CHECKSUM["CRC32 Checksum"]
        SUFFIX["16-byte DFU Suffix"]
    end
    
    DFU --> PAYLOAD
    DFU --> CHECKSUM
    DFU --> SUFFIX
```

**DFU Tool Detection**: The build system automatically detects the `ubertooth-dfu` tool location or uses a user-specified path via the `DFU_TOOL` variable.

Sources: [firmware/common.mk:263-264](), [firmware/common.mk:387-391]()

## Project-Specific Makefiles

Each firmware project has its own Makefile that defines source files and includes the common build infrastructure:

### Bluetooth RX/TX Firmware Build

The main Bluetooth firmware demonstrates the typical project structure:

```makefile
TARGET = bluetooth_rxtx
SRC = $(TARGET).c \
    bluetooth.c \
    bluetooth_le.c \
    ubertooth_usb.c \
    # ... additional sources
include ../common.mk
```

### Bootloader Build Differences

The bootloader has unique requirements including C++ support and specific linker configuration:

```makefile
TARGET = bootloader
SRC = $(LIBS_PATH)/LPC17xx_Startup.c \
    # ... C sources
CPPSRC = $(TARGET).cpp \
    dfu.cpp \
    iap.cpp
LINKER_SCRIPT = LPC17xx_Linker_Script_bootloader.ld
```

Sources: [firmware/bluetooth_rxtx/Makefile:4-31](), [firmware/bootloader/Makefile:69-87]()

## Build Environment and Dependencies

The build system requires specific tools and libraries to be installed:

### Required Toolchain

- **ARM GCC Toolchain**: `arm-none-eabi-gcc` and associated tools
- **C++ Standard Library**: `libstdc++-arm-none-eabi-newlib` for bootloader
- **Programming Tools**: `lpc21isp` for ISP programming
- **DFU Tools**: `ubertooth-dfu` for DFU file creation

### Build Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `BOARD` | `UBERTOOTH_ONE` | Target hardware variant |
| `CROSS_COMPILE` | `arm-none-eabi-` | Toolchain prefix |
| `OPT` | `s` | Optimization level |
| `PROGDEV` | `/dev/ttyUSB0` | ISP programming device |
| `DFU_TOOL` | Auto-detected | DFU file creation tool |

Sources: [firmware/common.mk:46-47](), [firmware/common.mk:108-110](), [firmware/common.mk:245-246](), [firmware/bootloader/README:53-55]()

---

# Page: Host Software

# Host Software

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/CMakeLists.txt](host/CMakeLists.txt)
- [host/cmake/modules/FindBLUETOOTH.cmake](host/cmake/modules/FindBLUETOOTH.cmake)
- [host/cmake/modules/FindBTBB.cmake](host/cmake/modules/FindBTBB.cmake)
- [host/cmake/modules/FindUBERTOOTH.cmake](host/cmake/modules/FindUBERTOOTH.cmake)
- [host/doc/CMakeLists.txt](host/doc/CMakeLists.txt)
- [host/doc/man/CMakeLists.txt](host/doc/man/CMakeLists.txt)
- [host/libubertooth/src/CMakeLists.txt](host/libubertooth/src/CMakeLists.txt)
- [host/libubertooth/src/ubertooth.c](host/libubertooth/src/ubertooth.c)
- [host/libubertooth/src/ubertooth.h](host/libubertooth/src/ubertooth.h)
- [host/ubertooth-tools/src/CMakeLists.txt](host/ubertooth-tools/src/CMakeLists.txt)
- [host/ubertooth-tools/src/ubertooth-afh.c](host/ubertooth-tools/src/ubertooth-afh.c)
- [host/ubertooth-tools/src/ubertooth-btle.c](host/ubertooth-tools/src/ubertooth-btle.c)
- [host/ubertooth-tools/src/ubertooth-ducky.c](host/ubertooth-tools/src/ubertooth-ducky.c)
- [host/ubertooth-tools/src/ubertooth-dump.c](host/ubertooth-tools/src/ubertooth-dump.c)
- [host/ubertooth-tools/src/ubertooth-ego.c](host/ubertooth-tools/src/ubertooth-ego.c)
- [host/ubertooth-tools/src/ubertooth-follow.c](host/ubertooth-tools/src/ubertooth-follow.c)
- [host/ubertooth-tools/src/ubertooth-rx.c](host/ubertooth-tools/src/ubertooth-rx.c)
- [host/ubertooth-tools/src/ubertooth-scan.c](host/ubertooth-tools/src/ubertooth-scan.c)
- [host/ubertooth-tools/src/ubertooth-specan.c](host/ubertooth-tools/src/ubertooth-specan.c)

</details>



The host software provides the PC-side interface for controlling Ubertooth devices and processing captured Bluetooth data. This encompasses the core `libubertooth` library, command-line tools, Python utilities, and the CMake build system that ties everything together.

For information about the embedded firmware that runs on Ubertooth devices, see [Firmware](#3). For details about integrating with third-party analysis tools, see [Integration](#5).

## Architecture Overview

The host software is organized into several distinct layers that work together to provide comprehensive Bluetooth monitoring and analysis capabilities:

**Host Software Architecture**
```mermaid
graph TB
    subgraph "Applications Layer"
        CLI[ubertooth-tools]
        PYTHON[Python Tools]
        EXTERNAL[External Applications]
    end
    
    subgraph "Core Library Layer"
        LIBUB[libubertooth]
        CONTROL[ubertooth_control]
        CALLBACK[ubertooth_callback]
        FIFO[ubertooth_fifo]
    end
    
    subgraph "System Dependencies"
        LIBUSB[libusb-1.0]
        LIBBTBB[libbtbb]
        LIBLELL[liblell]
    end
    
    subgraph "Hardware Interface"
        USB[USB Connection]
        DEVICE[Ubertooth Device]
    end
    
    CLI --> LIBUB
    PYTHON --> LIBUB
    EXTERNAL --> LIBUB
    
    LIBUB --> CONTROL
    LIBUB --> CALLBACK
    LIBUB --> FIFO
    
    LIBUB --> LIBUSB
    LIBUB --> LIBBTBB
    CLI --> LIBBTBB
    CLI --> LIBLELL
    
    LIBUSB --> USB
    USB --> DEVICE
```

Sources: [host/libubertooth/src/ubertooth.h:44-61](), [host/ubertooth-tools/src/CMakeLists.txt:54-78](), [host/CMakeLists.txt:58-64]()

## Core Components

### libubertooth Library

The `libubertooth` library serves as the foundation for all host software interactions with Ubertooth devices. It provides a C API that abstracts USB communication, device management, and data processing.

**libubertooth Core Structure**
```mermaid
graph LR
    subgraph "ubertooth_t Structure"
        FIFO_PTR[fifo]
        DEVH[devh]
        RX_XFER[rx_xfer]
        STOP_FLAG[stop_ubertooth]
        PCAP_HANDLES[PCAP handles]
    end
    
    subgraph "Core Functions"
        INIT[ubertooth_init]
        CONNECT[ubertooth_connect]
        START[ubertooth_start]
        STOP[ubertooth_stop]
        BULK_INIT[ubertooth_bulk_init]
        BULK_RECEIVE[ubertooth_bulk_receive]
    end
    
    subgraph "USB Communication"
        LIBUSB_HANDLE[libusb_device_handle]
        BULK_TRANSFER[libusb_transfer]
        CB_XFER[cb_xfer callback]
    end
    
    INIT --> FIFO_PTR
    CONNECT --> DEVH
    START --> BULK_INIT
    BULK_INIT --> RX_XFER
    
    DEVH --> LIBUSB_HANDLE
    RX_XFER --> BULK_TRANSFER
    BULK_TRANSFER --> CB_XFER
    CB_XFER --> FIFO_PTR
```

Sources: [host/libubertooth/src/ubertooth.h:44-61](), [host/libubertooth/src/ubertooth.c:555-617](), [host/libubertooth/src/ubertooth.c:289-325]()

### Command Line Tools

The ubertooth-tools suite provides specialized command-line utilities for different Bluetooth monitoring tasks. Each tool is built on top of libubertooth and focuses on specific use cases.

**Tools and Their Primary Functions**
| Tool | Purpose | Key Functions | Protocol Focus |
|------|---------|---------------|----------------|
| `ubertooth-rx` | Classic Bluetooth monitoring | `cb_rx`, survey mode | BR/EDR |
| `ubertooth-btle` | Bluetooth LE sniffing | `cb_btle`, connection following | BLE |
| `ubertooth-specan` | Spectrum analysis | `cb_specan`, frequency sweeping | RF Analysis |
| `ubertooth-follow` | Active connection following | `hci_create_connection` | BR/EDR |
| `ubertooth-scan` | Device discovery | `hci_inquiry`, survey results | BR/EDR |
| `ubertooth-dfu` | Firmware updates | DFU protocol | Device Management |

Sources: [host/ubertooth-tools/src/ubertooth-rx.c:29-58](), [host/ubertooth-tools/src/ubertooth-btle.c:107-140](), [host/ubertooth-tools/src/ubertooth-specan.c:76-93]()

### Data Flow Architecture

The host software implements a multi-threaded data processing pipeline that efficiently handles high-speed USB transfers and protocol decoding.

**Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Hardware Layer"
        RADIO[CC2400 Radio]
        FIRMWARE[Bluetooth Firmware]
    end
    
    subgraph "USB Transfer Layer"
        USB_BULK[USB Bulk Transfers]
        POLL_THREAD[poll_thread_main]
        CB_XFER_FUNC[cb_xfer]
    end
    
    subgraph "Data Management"
        FIFO_RING[fifo_t ringbuffer]
        FIFO_PUSH[fifo_push]
        FIFO_POP[fifo_pop]
    end
    
    subgraph "Application Layer"
        RX_CALLBACK[rx_callback functions]
        CB_RX[cb_rx]
        CB_BTLE[cb_btle]
        CB_SPECAN[cb_specan]
    end
    
    subgraph "Output Processing"
        PCAP_OUT[PCAP/PCAPNG files]
        STDOUT_OUT[stdout output]
        FILE_OUT[binary dumps]
    end
    
    RADIO --> FIRMWARE
    FIRMWARE --> USB_BULK
    USB_BULK --> POLL_THREAD
    POLL_THREAD --> CB_XFER_FUNC
    CB_XFER_FUNC --> FIFO_PUSH
    FIFO_PUSH --> FIFO_RING
    FIFO_RING --> FIFO_POP
    FIFO_POP --> RX_CALLBACK
    RX_CALLBACK --> CB_RX
    RX_CALLBACK --> CB_BTLE
    RX_CALLBACK --> CB_SPECAN
    CB_RX --> PCAP_OUT
    CB_BTLE --> PCAP_OUT
    CB_SPECAN --> STDOUT_OUT
    CB_RX --> FILE_OUT
```

Sources: [host/libubertooth/src/ubertooth.c:258-287](), [host/libubertooth/src/ubertooth.c:327-352](), [host/libubertooth/src/ubertooth.c:310-325]()

## Build System and Dependencies

The host software uses CMake for cross-platform builds and depends on several external libraries for USB communication and Bluetooth protocol processing.

**Build Configuration Structure**
```mermaid
graph TB
    subgraph "Top Level Config"
        ROOT_CMAKE[host/CMakeLists.txt]
        VERSION_CONFIG[MAJOR_VERSION, MINOR_VERSION]
        BUILD_OPTIONS[BUILD_SHARED_LIB, BUILD_STATIC_LIB]
    end
    
    subgraph "Library Build"
        LIB_CMAKE[libubertooth/src/CMakeLists.txt]
        C_SOURCES[ubertooth.c, ubertooth_control.c, etc.]
        SHARED_LIB[ubertooth shared library]
        STATIC_LIB[ubertooth-static library]
    end
    
    subgraph "Tools Build"
        TOOLS_CMAKE[ubertooth-tools/src/CMakeLists.txt]
        TOOLS_LIST[ubertooth-rx, ubertooth-btle, etc.]
        LINK_LIBS[TOOLS_LINK_LIBS]
    end
    
    subgraph "External Dependencies"
        FIND_BTBB[FindBTBB.cmake]
        FIND_USB1[FindUSB1.cmake]
        FIND_BLUETOOTH[FindBLUETOOTH.cmake]
    end
    
    ROOT_CMAKE --> LIB_CMAKE
    ROOT_CMAKE --> TOOLS_CMAKE
    LIB_CMAKE --> C_SOURCES
    LIB_CMAKE --> SHARED_LIB
    LIB_CMAKE --> STATIC_LIB
    TOOLS_CMAKE --> TOOLS_LIST
    TOOLS_CMAKE --> LINK_LIBS
    
    LIB_CMAKE --> FIND_BTBB
    LIB_CMAKE --> FIND_USB1
    TOOLS_CMAKE --> FIND_BLUETOOTH
```

Sources: [host/CMakeLists.txt:23-64](), [host/libubertooth/src/CMakeLists.txt:25-72](), [host/ubertooth-tools/src/CMakeLists.txt:25-84]()

## API and Integration Points

The host software provides well-defined APIs for integration with external applications and analysis tools. The core `ubertooth_t` structure and callback system enable flexible data processing workflows.

**Key API Functions and Their Roles**
| Function Category | Key Functions | Purpose |
|------------------|---------------|---------|
| Device Management | `ubertooth_init`, `ubertooth_connect`, `ubertooth_start` | Device lifecycle |
| Data Transfer | `ubertooth_bulk_init`, `ubertooth_bulk_receive` | USB communication |
| Protocol Control | `cmd_rx_syms`, `cmd_btle_sniffing`, `cmd_specan` | Firmware commands |
| Cleanup | `ubertooth_stop`, `register_cleanup_handler` | Resource management |

The callback-based architecture allows applications to register custom processing functions that are invoked as data arrives from the device, enabling real-time analysis and flexible output formatting.

Sources: [host/libubertooth/src/ubertooth.h:74-101](), [host/libubertooth/src/ubertooth.c:524-661]()

---

# Page: libubertooth Core Library

# libubertooth Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/libubertooth/src/ubertooth.c](host/libubertooth/src/ubertooth.c)
- [host/libubertooth/src/ubertooth.h](host/libubertooth/src/ubertooth.h)
- [host/libubertooth/src/ubertooth_callback.c](host/libubertooth/src/ubertooth_callback.c)
- [host/libubertooth/src/ubertooth_callback.h](host/libubertooth/src/ubertooth_callback.h)
- [host/ubertooth-tools/src/ubertooth-afh.c](host/ubertooth-tools/src/ubertooth-afh.c)
- [host/ubertooth-tools/src/ubertooth-btle.c](host/ubertooth-tools/src/ubertooth-btle.c)
- [host/ubertooth-tools/src/ubertooth-dump.c](host/ubertooth-tools/src/ubertooth-dump.c)
- [host/ubertooth-tools/src/ubertooth-ego.c](host/ubertooth-tools/src/ubertooth-ego.c)
- [host/ubertooth-tools/src/ubertooth-follow.c](host/ubertooth-tools/src/ubertooth-follow.c)
- [host/ubertooth-tools/src/ubertooth-rx.c](host/ubertooth-tools/src/ubertooth-rx.c)
- [host/ubertooth-tools/src/ubertooth-scan.c](host/ubertooth-tools/src/ubertooth-scan.c)
- [host/ubertooth-tools/src/ubertooth-specan.c](host/ubertooth-tools/src/ubertooth-specan.c)

</details>



## Purpose and Scope

The libubertooth core library provides the foundational C API for communicating with Ubertooth hardware devices and processing captured Bluetooth data. This library handles low-level USB communication, packet buffering, signal processing callbacks, and file output capabilities. All command-line tools in the ubertooth-tools suite (covered in [4.2](#4.2)) are built on top of this core library.

For information about the firmware that runs on the Ubertooth device itself, see [3](#3). For details about specific command-line tools that use this library, see [4.2](#4.2).

## Core Architecture

The library is centered around the `ubertooth_t` structure, which represents a connection to an Ubertooth device and manages all associated resources.

### Main Components

```mermaid
graph TB
    subgraph "libubertooth Core Library"
        UT["ubertooth_t<br/>Main Device Handle"]
        FIFO["fifo_t<br/>Ring Buffer"]
        CALLBACKS["Callback Functions<br/>cb_rx, cb_btle, cb_scan"]
        USB["USB Communication<br/>libusb transfers"]
        PCAP["File Output<br/>PCAP/PCAPNG"]
    end
    
    subgraph "External Dependencies"
        LIBUSB["libusb"]
        BTBB["libbtbb<br/>Bluetooth Baseband"]
        LELL["liblell<br/>BLE Link Layer"]
    end
    
    subgraph "Hardware"
        DEVICE["Ubertooth Device<br/>USB endpoint"]
    end
    
    UT --> FIFO
    UT --> USB
    UT --> PCAP
    USB --> LIBUSB
    CALLBACKS --> BTBB
    CALLBACKS --> LELL
    USB --> DEVICE
    FIFO --> CALLBACKS
    
    style UT fill:#e1f5fe
    style FIFO fill:#f3e5f5
    style CALLBACKS fill:#fff3e0
```

Sources: [host/libubertooth/src/ubertooth.h:44-61](), [host/libubertooth/src/ubertooth.c:555-581]()

### Key Data Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `ubertooth_t` | Main device handle | `devh`, `fifo`, `rx_xfer`, `stop_ubertooth` |
| `fifo_t` | Packet ring buffer | Used for USB data buffering |
| `usb_pkt_rx` | Received packet structure | `data`, `channel`, `clk100ns`, `rssi_max` |
| `rx_callback` | Callback function type | Function pointer for packet processing |

Sources: [host/libubertooth/src/ubertooth.h:44-67](), [host/libubertooth/src/ubertooth_control.h]()

## Device Management

### Device Discovery and Connection

The library provides a complete device lifecycle management system:

```mermaid
graph LR
    START["Application Start"]
    INIT["ubertooth_init()"]
    COUNT["ubertooth_count()"]
    FIND["find_ubertooth_device()"]
    CONNECT["ubertooth_connect()"]
    API_CHECK["ubertooth_check_api()"]
    READY["Device Ready"]
    STOP["ubertooth_stop()"]
    
    START --> INIT
    INIT --> COUNT
    COUNT --> FIND
    FIND --> CONNECT
    CONNECT --> API_CHECK
    API_CHECK --> READY
    READY --> STOP
    
    style INIT fill:#e8f5e8
    style CONNECT fill:#e8f5e8
    style READY fill:#fff2cc
```

Sources: [host/libubertooth/src/ubertooth.c:103-132](), [host/libubertooth/src/ubertooth.c:583-617](), [host/libubertooth/src/ubertooth.c:637-661]()

### Key Device Management Functions

- **`ubertooth_init()`** - Allocates and initializes the `ubertooth_t` structure [host/libubertooth/src/ubertooth.c:555-581]()
- **`ubertooth_count()`** - Enumerates connected Ubertooth devices [host/libubertooth/src/ubertooth.c:103-132]()
- **`ubertooth_connect()`** - Establishes USB connection to specified device [host/libubertooth/src/ubertooth.c:583-606]()
- **`ubertooth_check_api()`** - Verifies firmware API compatibility [host/libubertooth/src/ubertooth.c:637-661]()
- **`ubertooth_stop()`** - Cleanup and disconnect [host/libubertooth/src/ubertooth.c:524-553]()

Sources: [host/libubertooth/src/ubertooth.h:74-83]()

## Data Flow and Processing

### USB Transfer Management

The library implements asynchronous USB bulk transfers using libusb:

```mermaid
graph TD
    INIT["ubertooth_bulk_init()"]
    THREAD["ubertooth_bulk_thread_start()"]
    SUBMIT["libusb_submit_transfer()"]
    CALLBACK["cb_xfer()"]
    FIFO_PUSH["fifo_inc_write_ptr()"]
    PROCESS["ubertooth_bulk_receive()"]
    APP_CB["Application Callback<br/>cb_rx, cb_btle, etc."]
    
    INIT --> THREAD
    THREAD --> SUBMIT
    SUBMIT --> CALLBACK
    CALLBACK --> FIFO_PUSH
    FIFO_PUSH --> SUBMIT
    PROCESS --> APP_CB
    
    style CALLBACK fill:#ffe0e0
    style APP_CB fill:#e0f0ff
```

Sources: [host/libubertooth/src/ubertooth.c:289-302](), [host/libubertooth/src/ubertooth.c:228-256](), [host/libubertooth/src/ubertooth.c:310-325]()

### Packet Processing Pipeline

The raw USB data flows through several processing stages:

1. **USB Reception** - `cb_xfer()` receives data from hardware
2. **FIFO Buffering** - Packets stored in ring buffer using `fifo_inc_write_ptr()`
3. **Symbol Unpacking** - `ubertooth_unpack_symbols()` converts packed symbols
4. **Protocol Processing** - Application-specific callbacks process packets
5. **File Output** - Optional PCAP/PCAPNG file writing

Sources: [host/libubertooth/src/ubertooth.c:461-471](), [host/libubertooth/src/ubertooth_callback.c:448-611]()

## Callback System

### Available Callback Functions

The library provides specialized callback functions for different Bluetooth protocols and use cases:

| Callback Function | Purpose | Used By |
|-------------------|---------|---------|
| `cb_rx()` | Bluetooth Classic packet processing | `ubertooth-rx`, `ubertooth-follow` |
| `cb_btle()` | Bluetooth LE packet processing | `ubertooth-btle` |
| `cb_scan()` | LAP discovery and scanning | `ubertooth-scan` |
| `cb_afh_initial()` | Initial AFH map detection | `ubertooth-afh` |
| `cb_afh_monitor()` | AFH map change monitoring | `ubertooth-afh` |
| `cb_ego()` | E-GO skateboard protocol | `ubertooth-ego` |

Sources: [host/libubertooth/src/ubertooth_callback.h:29-35](), [host/libubertooth/src/ubertooth_callback.c]()

### Callback Function Signature

All callbacks follow the standard `rx_callback` function signature:

```c
typedef void (*rx_callback)(ubertooth_t* ut, void* args);
```

The callback receives the device handle and optional arguments, then processes packets from the FIFO using `fifo_pop()`.

Sources: [host/libubertooth/src/ubertooth.h:63](), [host/libubertooth/src/ubertooth_callback.c:464-466]()

## File Output Support

### PCAP and PCAPNG Integration

The library supports multiple capture file formats through integration with libbtbb and liblell:

```mermaid
graph LR
    PACKET["Processed Packet"]
    DECISION{File Output?}
    PCAP_BREDR["btbb_pcap_append_packet()"]
    PCAPNG_BREDR["btbb_pcapng_append_packet()"]
    PCAP_LE["lell_pcap_append_packet()"]
    PCAPNG_LE["lell_pcapng_append_packet()"]
    
    PACKET --> DECISION
    DECISION -->|BR/EDR PCAP| PCAP_BREDR
    DECISION -->|BR/EDR PCAPNG| PCAPNG_BREDR
    DECISION -->|LE PCAP| PCAP_LE
    DECISION -->|LE PCAPNG| PCAPNG_LE
    
    style PCAP_BREDR fill:#e8f4f8
    style PCAPNG_BREDR fill:#e8f4f8
    style PCAP_LE fill:#f8e8f4
    style PCAPNG_LE fill:#f8e8f4
```

Sources: [host/libubertooth/src/ubertooth_callback.c:592-601](), [host/libubertooth/src/ubertooth_callback.c:376-393]()

### File Handle Management

The `ubertooth_t` structure maintains separate file handles for different protocols and formats:

- `h_pcap_bredr` - Bluetooth Classic PCAP files
- `h_pcapng_bredr` - Bluetooth Classic PCAPNG files  
- `h_pcap_le` - Bluetooth LE PCAP files
- `h_pcapng_le` - Bluetooth LE PCAPNG files

Sources: [host/libubertooth/src/ubertooth.h:57-60](), [host/libubertooth/src/ubertooth.c:536-552]()

## Signal Processing Features

### RSSI and Signal Quality

The library provides signal quality analysis through helper functions:

- **`cc2400_rssi_to_dbm()`** - Converts raw RSSI to dBm values [host/libubertooth/src/ubertooth_callback.c:32-50]()
- **`determine_signal_and_noise()`** - Calculates signal and noise levels [host/libubertooth/src/ubertooth_callback.c:59-86]()
- **`track_clk100ns()`** - Timestamp tracking and rollover detection [host/libubertooth/src/ubertooth_callback.c:95-107]()

### Clock and Timing Management

The library handles precise timing through 100ns clock tracking:

- Detects clock rollover conditions
- Maintains absolute timestamp references
- Supports timeout-based operation termination

Sources: [host/libubertooth/src/ubertooth_callback.c:88-114](), [host/libubertooth/src/ubertooth.c:87-101]()

## API Functions Reference

### Device Lifecycle
- `ubertooth_init()` - Initialize device structure
- `ubertooth_start()` - Convenience function: init + connect
- `ubertooth_connect()` - Establish USB connection
- `ubertooth_stop()` - Cleanup and disconnect

### Data Transfer
- `ubertooth_bulk_init()` - Initialize USB bulk transfers
- `ubertooth_bulk_receive()` - Process received packets
- `ubertooth_bulk_thread_start()` / `ubertooth_bulk_thread_stop()` - Thread management

### Utility Functions
- `ubertooth_count()` - Count connected devices
- `ubertooth_check_api()` - Verify API compatibility
- `ubertooth_set_timeout()` - Configure operation timeout
- `ubertooth_unpack_symbols()` - Convert packed symbol data

Sources: [host/libubertooth/src/ubertooth.h:74-100]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/CMakeLists.txt](host/CMakeLists.txt)
- [host/cmake/modules/FindBLUETOOTH.cmake](host/cmake/modules/FindBLUETOOTH.cmake)
- [host/cmake/modules/FindBTBB.cmake](host/cmake/modules/FindBTBB.cmake)
- [host/cmake/modules/FindUBERTOOTH.cmake](host/cmake/modules/FindUBERTOOTH.cmake)
- [host/doc/CMakeLists.txt](host/doc/CMakeLists.txt)
- [host/doc/man/CMakeLists.txt](host/doc/man/CMakeLists.txt)
- [host/libubertooth/src/CMakeLists.txt](host/libubertooth/src/CMakeLists.txt)
- [host/libubertooth/src/ubertooth.c](host/libubertooth/src/ubertooth.c)
- [host/libubertooth/src/ubertooth.h](host/libubertooth/src/ubertooth.h)
- [host/ubertooth-tools/src/CMakeLists.txt](host/ubertooth-tools/src/CMakeLists.txt)
- [host/ubertooth-tools/src/ubertooth-afh.c](host/ubertooth-tools/src/ubertooth-afh.c)
- [host/ubertooth-tools/src/ubertooth-btle.c](host/ubertooth-tools/src/ubertooth-btle.c)
- [host/ubertooth-tools/src/ubertooth-ducky.c](host/ubertooth-tools/src/ubertooth-ducky.c)
- [host/ubertooth-tools/src/ubertooth-dump.c](host/ubertooth-tools/src/ubertooth-dump.c)
- [host/ubertooth-tools/src/ubertooth-ego.c](host/ubertooth-tools/src/ubertooth-ego.c)
- [host/ubertooth-tools/src/ubertooth-follow.c](host/ubertooth-tools/src/ubertooth-follow.c)
- [host/ubertooth-tools/src/ubertooth-rx.c](host/ubertooth-tools/src/ubertooth-rx.c)
- [host/ubertooth-tools/src/ubertooth-scan.c](host/ubertooth-tools/src/ubertooth-scan.c)
- [host/ubertooth-tools/src/ubertooth-specan.c](host/ubertooth-tools/src/ubertooth-specan.c)

</details>



The command line tools are the primary user interface for interacting with Ubertooth hardware to perform Bluetooth analysis, monitoring, and testing. These tools provide functionality for Classic Bluetooth and Bluetooth Low Energy (BLE) sniffing, spectrum analysis, device discovery, and various specialized operations.

For information about the underlying communication library that these tools use, see [libubertooth Core Library](#4.1). For Python-based tools with graphical interfaces, see [Python Tools](#4.3).

## Tool Suite Overview

The Ubertooth command line tools are built as separate executables that link against `libubertooth` and provide specific functionality for different Bluetooth analysis tasks. All tools follow common patterns for device selection, output formatting, and signal handling.

```mermaid
graph TB
    subgraph "Command Line Tools"
        RX["ubertooth-rx<br/>Classic BT Sniffing"]
        BTLE["ubertooth-btle<br/>BLE Monitoring"]
        FOLLOW["ubertooth-follow<br/>Connection Following"]
        SCAN["ubertooth-scan<br/>Device Discovery"]
        SPECAN["ubertooth-specan<br/>Spectrum Analysis"]
        DUMP["ubertooth-dump<br/>Raw Symbol Dump"]
        AFH["ubertooth-afh<br/>AFH Map Detection"]
        EGO["ubertooth-ego<br/>E-GO Protocol"]
        DUCKY["ubertooth-ducky<br/>USB Rubber Ducky"]
        UTIL["ubertooth-util<br/>General Utilities"]
        DFU["ubertooth-dfu<br/>Firmware Updates"]
        TX["ubertooth-tx<br/>Transmission"]
        DEBUG["ubertooth-debug<br/>Low-level Debug"]
    end
    
    subgraph "Core Library"
        LIBUB["libubertooth"]
        LIBBTBB["libbtbb"]
    end
    
    subgraph "Hardware"
        UBERTOOTH["Ubertooth Device"]
    end
    
    %% Core analysis tools
    RX --> LIBUB
    BTLE --> LIBUB
    FOLLOW --> LIBUB
    SCAN --> LIBUB
    
    %% Specialized tools
    SPECAN --> LIBUB
    DUMP --> LIBUB
    AFH --> LIBUB
    EGO --> LIBUB
    DUCKY --> LIBUB
    
    %% Utility tools
    UTIL --> LIBUB
    DFU --> LIBUB
    TX --> LIBUB
    DEBUG --> LIBUB
    
    %% Protocol processing
    RX --> LIBBTBB
    FOLLOW --> LIBBTBB
    SCAN --> LIBBTBB
    AFH --> LIBBTBB
    
    %% Hardware communication
    LIBUB --> UBERTOOTH
```

Sources: [host/ubertooth-tools/src/CMakeLists.txt:62-84]()

## Core Analysis Tools

### ubertooth-rx - Classic Bluetooth Sniffing

The `ubertooth-rx` tool performs passive Classic Bluetooth discovery and decoding. It can operate in multiple modes: general LAP discovery, targeted piconet following with known LAP/UAP, and survey mode for comprehensive piconet discovery.

**Main Operation Modes:**
- **Discovery Mode**: Sniff for all LAPs without specific target
- **Targeted Mode**: Calculate UAP for given LAP, or follow piconet with known LAP/UAP  
- **Survey Mode**: Discover and list all detectable piconets with timeout

**Key Features:**
- PCAP/PCAPNG output for Wireshark analysis
- Configurable access code error tolerance
- Channel hopping and fixed channel operation
- Binary packet dump capability

Sources: [host/ubertooth-tools/src/ubertooth-rx.c:29-59](), [host/ubertooth-tools/src/ubertooth-rx.c:166-248]()

### ubertooth-btle - BLE Monitoring

The `ubertooth-btle` tool provides comprehensive Bluetooth Low Energy monitoring with support for advertising channel sniffing, connection following, and promiscuous mode for active connection monitoring.

**Operating Modes:**
- **Advertisement Following** (`-f`): Monitor advertising channels and follow connections
- **Advertisement Only** (`-n`): Monitor advertisements without following connections  
- **Promiscuous Mode** (`-p`): Sniff active connections on data channels

**Advanced Features:**
- Connection targeting with MAC address filtering
- Access address configuration and detection
- Jamming/interference capabilities
- CRC verification control
- Slave mode for acting as advertising device

Sources: [host/ubertooth-tools/src/ubertooth-btle.c:107-140](), [host/ubertooth-tools/src/ubertooth-btle.c:314-356]()

### ubertooth-follow - Active Connection Following

The `ubertooth-follow` tool performs active Classic Bluetooth clock discovery and connection following using BlueZ HCI functionality to establish connections and synchronize with target piconets.

**Operation Flow:**
1. Use HCI to read local or establish remote connection
2. Extract clock information and AFH map if enabled
3. Configure Ubertooth with piconet parameters
4. Begin synchronized packet capture

**Key Parameters:**
- LAP/UAP specification (required)
- AFH map reading and configuration
- USB delay timing adjustment
- BlueZ device selection

Sources: [host/ubertooth-tools/src/ubertooth-follow.c:36-53](), [host/ubertooth-tools/src/ubertooth-follow.c:238-262]()

### ubertooth-scan - Device Discovery

The `ubertooth-scan` tool combines BlueZ inquiry scanning with Ubertooth passive discovery to find both discoverable and non-discoverable Bluetooth devices.

**Scanning Modes:**
- **BlueZ HCI Scan** (`-s`): Standard Bluetooth inquiry for discoverable devices
- **Ubertooth Survey**: Passive discovery of hidden/non-discoverable devices  
- **Extended Information** (`-x`): Detailed device characteristics and capabilities

Sources: [host/ubertooth-tools/src/ubertooth-scan.c:39-63](), [host/ubertooth-tools/src/ubertooth-scan.c:286-334]()

## Specialized Analysis Tools

### ubertooth-specan - Spectrum Analysis

The `ubertooth-specan` tool outputs continuous RSSI measurements across the 2.4 GHz ISM band for spectrum analysis and interference detection.

**Output Formats:**
- **Standard**: Timestamp, frequency, RSSI values
- **GNUplot Normal** (`-g`): 2D plotting format
- **GNUplot 3D** (`-G`): 3D plotting with time axis
- **Binary File** (`-d`): Raw binary output

```mermaid
graph LR
    SPECAN[ubertooth-specan] --> CALLBACK["cb_specan()"]
    CALLBACK --> FIFO["fifo_pop()"]
    FIFO --> PROCESS["Process DMA blocks"]
    PROCESS --> OUTPUT["Format output"]
    OUTPUT --> STDOUT["stdout/file"]
    
    CALLBACK --> MODES{{"Output Mode"}}
    MODES -->|SPECAN_STDOUT| STDOUT_FMT["Time,Freq,RSSI"]
    MODES -->|SPECAN_GNUPLOT_NORMAL| GNU2D["Freq RSSI"]
    MODES -->|SPECAN_GNUPLOT_3D| GNU3D["Time Freq RSSI"]
    MODES -->|SPECAN_FILE| BINARY["Binary dump"]
```

Sources: [host/ubertooth-tools/src/ubertooth-specan.c:28-74](), [host/ubertooth-tools/src/ubertooth-specan.c:164-187]()

### ubertooth-dump - Raw Symbol Capture

The `ubertooth-dump` tool captures and outputs the raw demodulated symbol stream from the Ubertooth device for low-level analysis and debugging.

**Output Modes:**
- **Full USB Packet Format**: Complete 64-byte USB packets with metadata
- **Bitstream Mode** (`-b`): GNURadio-style symbol stream (0x00/0x01 per symbol)

**Modulation Support:**
- Classic Bluetooth Basic Rate (`-c`)
- Bluetooth Low Energy (`-l`)

Sources: [host/ubertooth-tools/src/ubertooth-dump.c:26-38](), [host/ubertooth-tools/src/ubertooth-dump.c:85-101]()

### ubertooth-afh - AFH Map Detection

The `ubertooth-afh` tool passively detects Adaptive Frequency Hopping (AFH) channel maps used by Bluetooth piconets to avoid interference.

**Detection Method:**
- Monitor packet reception across all 79 Bluetooth channels
- Track channel usage patterns over time
- Identify unused channels in the AFH map
- Configurable threshold for channel removal detection

**Output Formats:**
- **Update Mode**: Print AFH map when changes detected
- **Continuous Mode** (`-r`): Print current map every second

Sources: [host/ubertooth-tools/src/ubertooth-afh.c:32-50](), [host/ubertooth-tools/src/ubertooth-afh.c:110-145]()

## Utility and Maintenance Tools

### Tool Build Configuration

The command line tools are configured and built using CMake with dependency management for required libraries and optional features.

```mermaid
graph TB
    CMAKE["CMakeLists.txt"] --> DEPS["Dependency Detection"]
    DEPS --> LIBUB["libubertooth"]
    DEPS --> LIBBTBB["libbtbb"] 
    DEPS --> LIBUSB["libusb-1.0"]
    DEPS --> BLUEZ["libbluetooth (optional)"]
    
    CMAKE --> TOOLS["Tool List Assembly"]
    TOOLS --> CORE["Core Tools<br/>rx, tx, dump, util, btle, dfu, specan, ego, afh, ducky"]
    TOOLS --> CONDITIONAL["Conditional Tools"]
    CONDITIONAL -->|LIBBLUETOOTH_FOUND| BLUEZ_TOOLS["follow, scan"]
    
    CMAKE --> BUILD["Build Configuration"]
    BUILD --> STATIC["Static Linking (optional)"]
    BUILD --> SHARED["Shared Linking (default)"]
    BUILD --> INSTALL["Install Targets"]
```

Sources: [host/ubertooth-tools/src/CMakeLists.txt:25-84](), [host/ubertooth-tools/src/CMakeLists.txt:69-73]()

## Common Usage Patterns

### Device Selection and Management

All tools support the `-U<0-7>` option for selecting specific Ubertooth devices when multiple are connected. The device discovery and API version checking follows a standard pattern implemented in `libubertooth`.

### Signal Handling and Cleanup

Tools implement consistent signal handling for graceful shutdown using the `register_cleanup_handler()` function, allowing proper device cleanup on Ctrl-C or termination signals.

### Output Format Standardization

Most analysis tools support multiple output formats:
- **PCAP/PCAPNG**: Standard packet capture formats for Wireshark
- **Binary dumps**: Raw data for custom processing
- **Text output**: Human-readable formatted data
- **CSV/plotting formats**: Data suitable for analysis tools

### Error Handling and Debugging

Tools implement standardized error reporting and include debug output options. The `ubertooth_check_api()` function ensures firmware compatibility before operation.

Sources: [host/libubertooth/src/ubertooth.c:72-85](), [host/libubertooth/src/ubertooth.c:637-661]()

---

# Page: Python Tools

# Python Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/btbr/include/ubtbr/rf.h](firmware/btbr/include/ubtbr/rf.h)
- [firmware/btbr/src/btphy/rf.c](firmware/btbr/src/btphy/rf.c)
- [host/cmake/modules/FindPackageHandleStandardArgs.cmake](host/cmake/modules/FindPackageHandleStandardArgs.cmake)
- [host/python/CMakeLists.txt](host/python/CMakeLists.txt)
- [host/python/extcap/README](host/python/extcap/README)
- [host/python/extcap/btle-extcap.py](host/python/extcap/btle-extcap.py)
- [host/python/specan_ui/CMakeLists.txt](host/python/specan_ui/CMakeLists.txt)
- [host/python/specan_ui/setup.py](host/python/specan_ui/setup.py)
- [host/python/specan_ui/setup.py.in](host/python/specan_ui/setup.py.in)
- [host/python/specan_ui/specan/Ubertooth.py](host/python/specan_ui/specan/Ubertooth.py)
- [host/python/specan_ui/ubertooth-specan-ui](host/python/specan_ui/ubertooth-specan-ui)
- [host/python/ubtbr/ubertooth-btbr](host/python/ubtbr/ubertooth-btbr)
- [host/python/ubtbr/ubtbr/btctl.py](host/python/ubtbr/ubtbr/btctl.py)

</details>



This page documents the Python-based tools and utilities in the Ubertooth project. These tools provide higher-level interfaces for spectrum analysis, Bluetooth BR/EDR protocol implementation, and integration with analysis frameworks like Wireshark. For information about the C-based command line tools, see [Command Line Tools](#4.2). For Wireshark integration through PCAP files, see [Wireshark Integration](#5.2).

## Overview

The Python tools consist of three main components:
- **Spectrum Analyzer Tools** - GUI and backend for real-time RF spectrum analysis
- **Bluetooth BR/EDR Control Tools** - Complete Bluetooth Classic protocol stack implementation
- **Wireshark Integration** - External capture interface for live BLE packet analysis

## Spectrum Analyzer Tools

### ubertooth-specan-ui

The `ubertooth-specan-ui` is a Qt-based graphical spectrum analyzer that provides real-time visualization of RF energy across the 2.4 GHz ISM band. The application displays frequency vs RSSI data with interactive features for measurement and analysis.

**Architecture - Spectrum Analyzer Components**

```mermaid
graph TB
    subgraph "Python GUI Application"
        MAIN["ubertooth-specan-ui<br/>Main Application"]
        WINDOW["Window<br/>Qt Main Window"]
        RENDERAREA["RenderArea<br/>Qt Widget for Display"]
        SPECANTHREAD["SpecanThread<br/>Data Collection Thread"]
    end
    
    subgraph "Backend Interface"
        UBERTOOTHPY["specan.Ubertooth<br/>Python Class"]
        SUBPROCESS["subprocess.Popen<br/>ubertooth-specan process"]
    end
    
    subgraph "Native Tools"
        UBERTOOTHSPECAN["ubertooth-specan<br/>C Binary"]
        LIBUBERTOOTH["libubertooth<br/>USB Communication"]
        HARDWARE["Ubertooth Hardware"]
    end
    
    MAIN --> WINDOW
    WINDOW --> RENDERAREA
    RENDERAREA --> SPECANTHREAD
    SPECANTHREAD --> UBERTOOTHPY
    UBERTOOTHPY --> SUBPROCESS
    SUBPROCESS --> UBERTOOTHSPECAN
    UBERTOOTHSPECAN --> LIBUBERTOOTH
    LIBUBERTOOTH --> HARDWARE
```

The GUI provides interactive features including frequency markers, signal strength measurements, and real-time display controls. Key classes include:

- `Window` - Main Qt application window with mouse and keyboard event handling
- `RenderArea` - Custom Qt widget that renders the spectrum display using QPainter
- `SpecanThread` - Background thread that continuously collects spectrum data
- `specan.Ubertooth` - Backend interface that manages the `ubertooth-specan` subprocess

**Sources:** [host/python/specan_ui/ubertooth-specan-ui:1-471](), [host/python/specan_ui/specan/Ubertooth.py:1-93]()

### Spectrum Data Pipeline

The spectrum analyzer uses a multi-stage data pipeline to process RF measurements:

**Data Flow - Spectrum Analysis Pipeline**

```mermaid
graph LR
    subgraph "Hardware Layer"
        CC2400["CC2400 Radio"]
        FIRMWARE["Firmware<br/>bluetooth_rxtx"]
    end
    
    subgraph "Host Interface"
        SPECAN_BIN["ubertooth-specan<br/>Binary Output"]
        PIPE["stdout pipe<br/>3-byte packets"]
    end
    
    subgraph "Python Processing"
        UBERTOOTH_PY["Ubertooth.specan()<br/>Generator Function"]
        NUMPY_ARRAYS["numpy arrays<br/>frequency_axis, rssi_values"]
        RENDER["RenderArea._new_frame()<br/>Qt Display Update"]
    end
    
    CC2400 --> FIRMWARE
    FIRMWARE --> SPECAN_BIN
    SPECAN_BIN --> PIPE
    PIPE --> UBERTOOTH_PY
    UBERTOOTH_PY --> NUMPY_ARRAYS
    NUMPY_ARRAYS --> RENDER
```

The data format consists of 3-byte packets containing frequency (2 bytes) and RSSI (1 byte) values that are continuously streamed and processed into numpy arrays for display.

**Sources:** [host/python/specan_ui/specan/Ubertooth.py:35-73](), [host/python/specan_ui/ubertooth-specan-ui:126-133]()

## Bluetooth BR/EDR Control Tools

### btctl.py Library

The `btctl.py` module implements a complete Bluetooth BR/EDR protocol stack in Python, providing programmatic control over Bluetooth Classic operations. This library communicates with custom BR/EDR firmware running on the Ubertooth device.

**Core Classes and Protocol Handling**

```mermaid
graph TB
    subgraph "USB Communication Layer"
        BTCTL["BTCtl<br/>Main USB Interface"]
        USB_THREAD["_rx_thread_main()<br/>Message Processing"]
    end
    
    subgraph "Command Classes"
        BTCTL_CMD["BTCtlCmd<br/>Base Command Class"]
        INQUIRY_CMD["BTCtlInquiryCmd<br/>Device Discovery"]
        PAGING_CMD["BTCtlPagingCmd<br/>Connection Establishment"]
        PAGE_SCAN_CMD["BTCtlPageScanCmd<br/>Connectable Mode"]
        MONITOR_CMD["BTCtlMonitorCmd<br/>Connection Monitoring"]
    end
    
    subgraph "Protocol Data Structures"
        RXPKT["BTCtlRxPkt<br/>Received Packet"]
        ACLPKT["BTCtlACLPkt<br/>ACL Data Packet"]
        FHSPKT["BTCtlFHSPkt<br/>Frequency Hopping Sync"]
        BBHDR["BBHdr<br/>Baseband Header"]
    end
    
    subgraph "LMP Implementation"
        LMP_MASTER["LMPMaster<br/>Master Role LMP"]
        LMP_SLAVE["LMPSlave<br/>Slave Role LMP"]
    end
    
    BTCTL --> USB_THREAD
    USB_THREAD --> BTCTL_CMD
    BTCTL_CMD --> INQUIRY_CMD
    BTCTL_CMD --> PAGING_CMD
    BTCTL_CMD --> PAGE_SCAN_CMD
    BTCTL_CMD --> MONITOR_CMD
    
    BTCTL_CMD --> RXPKT
    RXPKT --> ACLPKT
    RXPKT --> FHSPKT
    RXPKT --> BBHDR
    
    PAGING_CMD --> LMP_MASTER
    PAGE_SCAN_CMD --> LMP_SLAVE
```

The library implements the full Bluetooth protocol stack including baseband packet handling, LMP (Link Manager Protocol), and ACL (Asynchronous Connectionless) data management.

**Sources:** [host/python/ubtbr/ubtbr/btctl.py:1-910]()

### Protocol Implementation Details

The BR/EDR tools implement key Bluetooth protocols:

| Protocol Layer | Python Classes | Key Functions |
|----------------|----------------|---------------|
| USB Transport | `BTCtl` | `_send_usb()`, `_handle_msg()` |
| Baseband | `BBHdr`, `BTCtlACLPkt` | `pack()`, `unpack()` |
| LMP | `LMPMaster`, `LMPSlave` | `receive()`, `send_acl()` |
| Application | Various `*Cmd` classes | `_handle_state()`, `_handle_pkt()` |

**Command Constants and States**

The implementation defines comprehensive protocol constants:

- **Commands**: `BTCTL_INQUIRY_REQ`, `BTCTL_PAGING_REQ`, `BTCTL_PAGE_SCAN_REQ`, etc.
- **States**: `BTCTL_STATE_STANDBY`, `BTCTL_STATE_INQUIRY`, `BTCTL_STATE_CONNECTED`, etc.
- **Packet Types**: `DM1`, `DH1`, `DM3`, `DH3`, `DM5`, `DH5`, `FHS`, `NULL`, `POLL`
- **LLID Types**: `LLID_L2CAP_START`, `LLID_L2CAP_CONT`, `LLID_LMP`

**Sources:** [host/python/ubtbr/ubtbr/btctl.py:22-117]()

### ubertooth-btbr Command Line Tool

The `ubertooth-btbr` script provides an interactive command-line interface for Bluetooth operations built on the `btctl.py` library.

**Command Interface**

```mermaid
graph TB
    subgraph "Interactive Shell"
        PROMPT["BTCtlPrompt<br/>cmd.Cmd subclass"]
        COMMANDS["Command Methods<br/>do_inquiry(), do_page(), etc."]
    end
    
    subgraph "Command Implementations"
        INQUIRY["BTCtlInquiryCmd<br/>Device Discovery"]
        PAGE["BTCtlPagingCmd<br/>Connection Setup"]
        L2PING["BTCtlL2Ping<br/>L2CAP Echo Test"]
        MONITOR["BTCtlMonitorCmd<br/>Passive Monitoring"]
        DISCOVERABLE["BTCtlDiscoverableCmd<br/>Visibility Control"]
    end
    
    subgraph "Backend"
        BTCTL_BACKEND["BTCtl<br/>USB Interface"]
        FIRMWARE["BTBR Firmware"]
    end
    
    PROMPT --> COMMANDS
    COMMANDS --> INQUIRY
    COMMANDS --> PAGE
    COMMANDS --> L2PING
    COMMANDS --> MONITOR
    COMMANDS --> DISCOVERABLE
    
    INQUIRY --> BTCTL_BACKEND
    PAGE --> BTCTL_BACKEND
    L2PING --> BTCTL_BACKEND
    MONITOR --> BTCTL_BACKEND
    DISCOVERABLE --> BTCTL_BACKEND
    
    BTCTL_BACKEND --> FIRMWARE
```

Available commands include:
- `inquiry` - Discover nearby Bluetooth devices
- `page <BD_ADDR>` - Establish connection with specific device
- `l2ping <BD_ADDR>` - Perform L2CAP echo test
- `monitor <BD_ADDR>` - Passively monitor connection establishment
- `discoverable` - Become visible and connectable
- `bdaddr <BD_ADDR>` - Set local Bluetooth address

**Sources:** [host/python/ubtbr/ubertooth-btbr:1-199]()

## Wireshark Integration

### btle-extcap.py

The `btle-extcap.py` script implements Wireshark's external capture interface for live BLE packet analysis. This allows direct packet capture into Wireshark without intermediate file storage.

**Extcap Interface Implementation**

```mermaid
graph TB
    subgraph "Wireshark Process"
        WIRESHARK["Wireshark GUI"]
        EXTCAP_INTERFACE["External Capture Interface"]
    end
    
    subgraph "Python Extcap Script"
        BTLE_EXTCAP["btle-extcap.py"]
        INTERFACE_LIST["list_interfaces()<br/>Enumerate Devices"]
        CONFIG["config()<br/>Capture Parameters"]
        CAPTURE["capture()<br/>Live Capture"]
    end
    
    subgraph "Native Tools"
        UBERTOOTH_UTIL["ubertooth-util -s<br/>Device Enumeration"]
        UBERTOOTH_BTLE["ubertooth-btle -f<br/>BLE Packet Capture"]
        FIFO["Named Pipe<br/>PCAP Data"]
    end
    
    WIRESHARK --> EXTCAP_INTERFACE
    EXTCAP_INTERFACE --> BTLE_EXTCAP
    BTLE_EXTCAP --> INTERFACE_LIST
    BTLE_EXTCAP --> CONFIG
    BTLE_EXTCAP --> CAPTURE
    
    INTERFACE_LIST --> UBERTOOTH_UTIL
    CAPTURE --> UBERTOOTH_BTLE
    UBERTOOTH_BTLE --> FIFO
    FIFO --> WIRESHARK
```

The extcap script handles three main operations:
1. **Interface Discovery** - Enumerates available Ubertooth devices using `ubertooth-util -s`
2. **Configuration** - Provides channel selection (37, 38, 39) for BLE advertising channels
3. **Live Capture** - Spawns `ubertooth-btle` and streams PCAP data to Wireshark

**Extcap Protocol Implementation**

The script implements Wireshark's extcap protocol with these command-line interfaces:

| Command | Function | Output Format |
|---------|----------|---------------|
| `--extcap-interfaces` | `list_interfaces()` | Device enumeration |
| `--extcap-dlts` | `list_dlts()` | Data link types |
| `--extcap-config` | `config()` | Parameter definitions |
| `--capture` | `capture()` | Live packet stream |

**Sources:** [host/python/extcap/btle-extcap.py:1-160]()

## Build System Integration

The Python tools are integrated into the CMake build system with automatic installation and dependency management.

**Build Configuration**

```mermaid
graph TB
    subgraph "CMake Configuration"
        PYTHON_CMAKE["host/python/CMakeLists.txt<br/>Python Detection"]
        SPECAN_CMAKE["specan_ui/CMakeLists.txt<br/>GUI Tool Build"]
        UBTBR_CMAKE["ubtbr/CMakeLists.txt<br/>BR Tools Build"]
    end
    
    subgraph "Python Packaging"
        SPECAN_SETUP["specan_ui/setup.py<br/>Spectrum Analyzer Package"]
        UBTBR_SETUP["ubtbr/setup.py<br/>BR/EDR Package"]
    end
    
    subgraph "Installation Targets"
        SPECAN_INSTALL["ubertooth-specan-ui<br/>GUI Application"]
        PYTHON_MODULES["Python Modules<br/>specan, ubtbr packages"]
        EXTCAP_INSTALL["btle-extcap.py<br/>Wireshark Plugin"]
    end
    
    PYTHON_CMAKE --> SPECAN_CMAKE
    PYTHON_CMAKE --> UBTBR_CMAKE
    SPECAN_CMAKE --> SPECAN_SETUP
    UBTBR_CMAKE --> UBTBR_SETUP
    SPECAN_SETUP --> SPECAN_INSTALL
    SPECAN_SETUP --> PYTHON_MODULES
    UBTBR_SETUP --> PYTHON_MODULES
    PYTHON_CMAKE --> EXTCAP_INSTALL
```

The build system automatically detects Python 3 installation and configures the appropriate build targets for each component.

**Sources:** [host/python/CMakeLists.txt:1-43](), [host/python/specan_ui/CMakeLists.txt:1-39](), [host/python/specan_ui/setup.py:1-32]()

---

# Page: Host Build System

# Host Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/CMakeLists.txt](host/CMakeLists.txt)
- [host/cmake/modules/FindBLUETOOTH.cmake](host/cmake/modules/FindBLUETOOTH.cmake)
- [host/cmake/modules/FindBTBB.cmake](host/cmake/modules/FindBTBB.cmake)
- [host/cmake/modules/FindUBERTOOTH.cmake](host/cmake/modules/FindUBERTOOTH.cmake)
- [host/doc/CMakeLists.txt](host/doc/CMakeLists.txt)
- [host/doc/man/CMakeLists.txt](host/doc/man/CMakeLists.txt)
- [host/libubertooth/src/CMakeLists.txt](host/libubertooth/src/CMakeLists.txt)
- [host/ubertooth-tools/src/CMakeLists.txt](host/ubertooth-tools/src/CMakeLists.txt)
- [host/ubertooth-tools/src/ubertooth-ducky.c](host/ubertooth-tools/src/ubertooth-ducky.c)

</details>



## Overview and Purpose

The Ubertooth host build system uses CMake to manage the compilation and installation of all host-side software components. This includes the core `libubertooth` library, command-line tools, Python utilities, and documentation. The build system supports both shared and static library configurations, cross-platform dependency resolution, and flexible installation options.

For information about building firmware components, see [Firmware Build System](#3.4). For details about the host software components themselves, see [libubertooth Core Library](#4.1), [Command Line Tools](#4.2), and [Python Tools](#4.3).

## CMake Project Structure

The host build system is organized as a hierarchical CMake project with a top-level configuration that orchestrates multiple subdirectories. Each major component has its own CMakeLists.txt file for modular build management.

### Top-Level Project Configuration

```mermaid
graph TD
    ROOT["host/CMakeLists.txt<br/>Top-level Project"] --> LIBUB["host/libubertooth/<br/>CMakeLists.txt"]
    ROOT --> TOOLS["host/ubertooth-tools/<br/>CMakeLists.txt"]
    ROOT --> DOC["host/doc/<br/>CMakeLists.txt"]
    ROOT --> MISC["host/misc/<br/>CMakeLists.txt"]
    ROOT --> PYTHON["host/python/<br/>CMakeLists.txt"]
    
    TOOLS --> TOOLSSRC["host/ubertooth-tools/src/<br/>CMakeLists.txt"]
    LIBUB --> LIBUBSRC["host/libubertooth/src/<br/>CMakeLists.txt"]
    DOC --> DOCMAN["host/doc/man/<br/>CMakeLists.txt"]
    
    ROOT -.-> MODULES["host/cmake/modules/<br/>Find*.cmake"]
    MODULES --> FINDBTBB["FindBTBB.cmake"]
    MODULES --> FINDUB["FindUBERTOOTH.cmake"]
    MODULES --> FINDBT["FindBLUETOOTH.cmake"]
    MODULES --> FINDUSB["FindUSB1.cmake"]
```

**Sources:** [host/CMakeLists.txt:58-64](), [host/libubertooth/src/CMakeLists.txt:1-72](), [host/ubertooth-tools/src/CMakeLists.txt:1-85]()

## Build Configuration Options

The build system provides several configuration variables that control which components are built and how they are linked. These options are set in the top-level CMakeLists.txt and propagated to subdirectories.

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIB` | ON | Build shared version of libubertooth |
| `BUILD_STATIC_LIB` | OFF | Build static version of libubertooth |
| `BUILD_STATIC_BINS` | OFF | Build statically-linked executables |
| `ENABLE_PYTHON` | ON | Build Python tools and utilities |
| `USE_OWN_GNU_GETOPT` | - | Use bundled getopt implementation |

### Configuration Logic Flow

```mermaid
graph TD
    START["CMake Configuration Start"] --> LIBCHECK{"BUILD_SHARED_LIB OR<br/>BUILD_STATIC_LIB?"}
    LIBCHECK -->|No| FATAL["FATAL_ERROR:<br/>Must build at least one library"]
    LIBCHECK -->|Yes| STATICCHECK{"BUILD_STATIC_LIB AND<br/>NOT BUILD_SHARED_LIB?"}
    
    STATICCHECK -->|Yes| FORCESTATIC["Set BUILD_STATIC_BINS = ON"]
    STATICCHECK -->|No| BINCHECK{"BUILD_STATIC_BINS AND<br/>NOT BUILD_STATIC_LIB?"}
    
    FORCESTATIC --> SUBDIRS["Add Subdirectories"]
    BINCHECK -->|Yes| BINFATAL["FATAL_ERROR:<br/>Static bins need static lib"]
    BINCHECK -->|No| SUBDIRS
    
    SUBDIRS --> LIBUBDIR["add_subdirectory(libubertooth)"]
    SUBDIRS --> TOOLSDIR["add_subdirectory(ubertooth-tools)"]
    SUBDIRS --> DOCDIR["add_subdirectory(doc)"]
    SUBDIRS --> MISCDIR["add_subdirectory(misc)"]
    SUBDIRS --> PYTHONCHECK{"ENABLE_PYTHON?"}
    
    PYTHONCHECK -->|Yes| PYTHONDIR["add_subdirectory(python)"]
    PYTHONCHECK -->|No| END["Configuration Complete"]
    PYTHONDIR --> END
```

**Sources:** [host/CMakeLists.txt:36-56](), [host/CMakeLists.txt:62-64]()

## Library Build Process

The `libubertooth` library can be built in both shared and static configurations. The build process handles version management, dependency linking, and installation of headers and library files.

### Library Build Configuration

```mermaid
graph LR
    SOURCES["c_sources:<br/>ubertooth.c<br/>ubertooth_callback.c<br/>ubertooth_control.c<br/>ubertooth_fifo.c"] --> DEPS["Dependencies:<br/>libbtbb<br/>libusb-1.0"]
    
    DEPS --> SHARED{"BUILD_SHARED_LIB?"}
    DEPS --> STATIC{"BUILD_STATIC_LIB?"}
    
    SHARED -->|Yes| SHAREDLIB["libubertooth.so<br/>VERSION: MAJOR.MINOR<br/>SOVERSION: 1"]
    STATIC -->|Yes| STATICLIB["libubertooth.a<br/>OUTPUT_NAME: ubertooth"]
    
    SHAREDLIB --> INSTALL["Install to lib${LIB_SUFFIX}"]
    STATICLIB --> INSTALL
    
    HEADERS["c_headers:<br/>ubertooth.h<br/>ubertooth_callback.h<br/>ubertooth_control.h<br/>ubertooth_fifo.h<br/>ubertooth_interface.h"] --> INSTALL_H["Install to include/"]
```

The library linking configuration depends on whether libubertooth is being built as part of the main project or found as an external dependency:

```mermaid
graph TD
    TOOLSBUILD["Tools Build Process"] --> LIBCHECK{"libubertooth_SOURCE_DIR<br/>exists?"}
    
    LIBCHECK -->|No| FINDLIB["find_package(UBERTOOTH REQUIRED)<br/>Use external libubertooth"]
    LIBCHECK -->|Yes| INTERNAL["Use internal libubertooth"]
    
    FINDLIB --> EXTLINK["Link to ${LIBUBERTOOTH_LIBRARIES}"]
    
    INTERNAL --> SHAREDCHECK{"BUILD_SHARED_LIB AND<br/>NOT BUILD_STATIC_BINS?"}
    INTERNAL --> STATICCHECK{"BUILD_STATIC_LIB OR<br/>BUILD_STATIC_BINS?"}
    
    SHAREDCHECK -->|Yes| LINKSHARED["Link to 'ubertooth'"]
    STATICCHECK -->|Yes| LINKSTATIC["Link to 'ubertooth-static'"]
    
    LINKSHARED --> TOOLSLINK["Tools Linking"]
    LINKSTATIC --> TOOLSLINK
    EXTLINK --> TOOLSLINK
```

**Sources:** [host/libubertooth/src/CMakeLists.txt:26-36](), [host/libubertooth/src/CMakeLists.txt:45-67](), [host/ubertooth-tools/src/CMakeLists.txt:40-52]()

## Tools Build Process

The ubertooth-tools are built as individual executables that link against libubertooth and its dependencies. The build process automatically discovers available dependencies and adjusts the tool list accordingly.

### Tool Discovery and Building

```mermaid
graph TD
    TOOLDEPS["Tool Dependencies"] --> BTBB["find_package(BTBB REQUIRED)"]
    TOOLDEPS --> BT["find_package(BLUETOOTH)"]
    TOOLDEPS --> GETOPT["USE_OWN_GNU_GETOPT?"]
    
    GETOPT -->|Yes| OWNGETOPT["Build libgetopt_static<br/>from getopt/getopt.c"]
    
    BTBB --> CORETOOLS["Core Tools List:<br/>ubertooth-rx<br/>ubertooth-tx<br/>ubertooth-dump<br/>ubertooth-util<br/>ubertooth-btle<br/>ubertooth-dfu<br/>ubertooth-specan<br/>ubertooth-ego<br/>ubertooth-afh<br/>ubertooth-ducky"]
    
    BT --> BTCHECK{"LIBBLUETOOTH_FOUND?"}
    BTCHECK -->|Yes| BTTOOLS["Add Bluetooth Tools:<br/>ubertooth-follow<br/>ubertooth-scan"]
    BTCHECK -->|No| NOBTOOLS["Skip Bluetooth-dependent tools"]
    
    CORETOOLS --> BUILDLOOP["foreach(tool ${TOOLS})"]
    BTTOOLS --> BUILDLOOP
    NOBTOOLS --> BUILDLOOP
    
    BUILDLOOP --> ADDEXE["add_executable(${tool} ${tool}.c)"]
    ADDEXE --> LINKTOOLS["target_link_libraries(${tool} ${TOOLS_LINK_LIBS})"]
    LINKTOOLS --> INSTALL["install(TARGETS ${tool})"]
    
    INSTALL --> SPECIAL["Special Case:<br/>ubertooth-debug"]
    SPECIAL --> DEBUGEXE["add_executable(ubertooth-debug<br/>ubertooth-debug.c cc2400.c arglist.c)"]
```

**Sources:** [host/ubertooth-tools/src/CMakeLists.txt:62-79](), [host/ubertooth-tools/src/CMakeLists.txt:69-73](), [host/ubertooth-tools/src/CMakeLists.txt:81-84]()

## Dependency Management

The build system uses custom CMake Find modules to locate required and optional dependencies. These modules use pkg-config when available and fall back to standard system paths.

### Dependency Resolution Flow

```mermaid
graph TD
    FINDPKG["find_package(DEPENDENCY)"] --> PKGCONFIG{"pkg-config available<br/>AND not Windows?"}
    
    PKGCONFIG -->|Yes| PKGFIND["pkg_check_modules(PC_DEPENDENCY)"]
    PKGCONFIG -->|No| DIRECTFIND["Direct path search"]
    
    PKGFIND --> PKGHINTS["Use pkg-config hints:<br/>${PC_DEPENDENCY_INCLUDEDIR}<br/>${PC_DEPENDENCY_LIBDIR}"]
    PKGHINTS --> FINDPATH["FIND_PATH() with hints"]
    DIRECTFIND --> FINDPATH
    
    FINDPATH --> STANDARDPATHS["Search standard paths:<br/>/usr/include<br/>/usr/local/include<br/>/opt/local/include"]
    
    STANDARDPATHS --> FINDLIB["FIND_LIBRARY()"]
    FINDLIB --> VALIDATION["Validate found paths"]
    VALIDATION --> CACHE["Mark as advanced<br/>Cache results"]
```

### Key Dependencies

| Dependency | Find Module | Required | Purpose |
|------------|-------------|----------|---------|
| libbtbb | FindBTBB.cmake | Yes | Bluetooth baseband processing |
| libusb-1.0 | FindUSB1.cmake | Yes | USB communication |
| libbluetooth | FindBLUETOOTH.cmake | No | BlueZ integration for follow/scan tools |
| libubertooth | FindUBERTOOTH.cmake | External only | When building tools against installed lib |

**Sources:** [host/cmake/modules/FindBTBB.cmake:24-31](), [host/cmake/modules/FindUBERTOOTH.cmake:24-30](), [host/cmake/modules/FindBLUETOOTH.cmake:28-31]()

## Build Targets and Installation

The build system creates multiple installation components and provides standard targets for building and installing the software.

### Installation Components

```mermaid
graph LR
    INSTALL["make install"] --> COMPONENTS["Installation Components"]
    
    COMPONENTS --> SHAREDLIBS["sharedlibs:<br/>libubertooth.so<br/>to lib${LIB_SUFFIX}/"]
    COMPONENTS --> STATICLIBS["staticlibs:<br/>libubertooth.a<br/>to lib${LIB_SUFFIX}/"]
    COMPONENTS --> HEADERS["headers:<br/>*.h files<br/>to include/"]
    COMPONENTS --> BINARIES["binaries:<br/>ubertooth-* tools<br/>to ${INSTALL_DEFAULT_BINDIR}/"]
    COMPONENTS --> DOCS["doc:<br/>man pages<br/>to ${CMAKE_INSTALL_MANDIR}/"]
    
    UNINSTALL["make uninstall"] --> UNINSTALLCMAKE["cmake_uninstall.cmake<br/>Generated from template"]
```

### Version Management

The build system incorporates version information through multiple mechanisms:

- **Library versioning**: Uses `MAJOR_VERSION.MINOR_VERSION` from [host/CMakeLists.txt:28-30]()
- **Release strings**: Generated via [host/libubertooth/src/CMakeLists.txt:21-23]() using `cmake/set_release.cmake`
- **SOVERSION**: Set to 1 for shared library compatibility in [host/libubertooth/src/CMakeLists.txt:50]()

**Sources:** [host/CMakeLists.txt:66-74](), [host/libubertooth/src/CMakeLists.txt:52-54](), [host/libubertooth/src/CMakeLists.txt:64-66](), [host/ubertooth-tools/src/CMakeLists.txt:78](), [host/doc/man/CMakeLists.txt:24-34]()

---

# Page: Integration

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

# Page: Kismet Plugin

# Kismet Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.cc](host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.cc)
- [host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.h](host/kismet/plugin-ubertooth-phyneutral/packetsource_ubertooth.h)
- [host/kismet/plugin-ubertooth/README](host/kismet/plugin-ubertooth/README)
- [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc](host/kismet/plugin-ubertooth/packetsource_ubertooth.cc)
- [host/kismet/plugin-ubertooth/packetsource_ubertooth.h](host/kismet/plugin-ubertooth/packetsource_ubertooth.h)

</details>



The Kismet Plugin provides integration between Ubertooth hardware and the Kismet wireless network detector framework. This plugin enables Kismet to capture and analyze Bluetooth baseband traffic using Ubertooth devices, extending Kismet's capabilities beyond WiFi to include passive Bluetooth monitoring. For information about other analysis tools, see [Wireshark Integration](#5.2).

## Overview

The Kismet-Ubertooth plugin implements a packet source for the Kismet network detection framework, allowing real-time capture and analysis of Bluetooth baseband transmissions. The plugin bridges Ubertooth hardware capabilities with Kismet's packet processing pipeline, providing passive monitoring of Bluetooth piconets without requiring device pairing or connection.

```mermaid
graph TB
    subgraph "Kismet Framework"
        KISMET_CORE["Kismet Core Engine"]
        PACKET_CHAIN["Packet Processing Chain"]
        PACKET_TRACKER["Packet Source Tracker"]
        GLOBAL_REG["Global Registry"]
    end
    
    subgraph "Ubertooth Plugin"
        PKT_SRC["PacketSource_Ubertooth"]
        CAPTURE_THREAD["ubertooth_cap_thread"]
        CB_CAP["cb_cap callback"]
        ENQUEUE["enqueue function"]
    end
    
    subgraph "Ubertooth Hardware Layer"
        LIBUBERTOOTH["libubertooth API"]
        UBERTOOTH_DEV["Ubertooth Device"]
    end
    
    subgraph "Bluetooth Processing"
        LIBBTBB["libbtbb"]
        BTBB_PACKET["btbb_packet structures"]
        PICONET["btbb_piconet tracking"]
    end
    
    subgraph "Output Formats"
        PCAP_OUT["PCAP Format"]
        KISMET_LOG["Kismet Native Logs"]
    end
    
    PACKET_TRACKER --> PKT_SRC
    PKT_SRC --> CAPTURE_THREAD
    CAPTURE_THREAD --> LIBUBERTOOTH
    LIBUBERTOOTH --> UBERTOOTH_DEV
    
    UBERTOOTH_DEV --> CB_CAP
    CB_CAP --> LIBBTBB
    LIBBTBB --> BTBB_PACKET
    CB_CAP --> ENQUEUE
    
    ENQUEUE --> PKT_SRC
    PKT_SRC --> PACKET_CHAIN
    PACKET_CHAIN --> PCAP_OUT
    PACKET_CHAIN --> KISMET_LOG
    
    PKT_SRC --> PICONET
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:1-420](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.h:1-133]()

## PacketSource_Ubertooth Class

The `PacketSource_Ubertooth` class serves as the main interface between Kismet and Ubertooth hardware. It inherits from `KisPacketSource` and implements the standard Kismet packet source interface while managing Bluetooth-specific functionality.

### Class Structure and Key Methods

| Method | Purpose | Key Implementation Details |
|--------|---------|---------------------------|
| `PacketSource_Ubertooth()` | Constructor | Initializes `ubertooth_t` handle, registers packet components |
| `ParseOptions()` | Configuration parsing | Handles USB device selection parameters |
| `AutotypeProbe()` | Device detection | Identifies "ubertooth" interface type |
| `OpenSource()` | Hardware initialization | Starts USB communication, creates capture thread |
| `CloseSource()` | Cleanup | Stops threads, closes USB handles |
| `Poll()` | Packet processing | Converts `btbb_packet` to Kismet packet format |
| `SetChannel()` | Channel control | Changes Bluetooth monitoring channel |

```mermaid
graph TD
    subgraph "PacketSource_Ubertooth Class"
        CONSTRUCTOR["PacketSource_Ubertooth()"]
        PARSE_OPTS["ParseOptions()"]
        OPEN_SRC["OpenSource()"]
        POLL_METHOD["Poll()"]
        CLOSE_SRC["CloseSource()"]
        SET_CHAN["SetChannel()"]
    end
    
    subgraph "Internal State"
        UT_HANDLE["ubertooth_t* ut"]
        THREAD_ACTIVE["int thread_active"]
        PACKET_QUEUE["vector<btbb_packet*> packet_queue"]
        FAKE_FD["int fake_fd[2]"]
        PICONETS_MAP["map<int, btbb_piconet*> piconets"]
        PACKET_LOCK["pthread_mutex_t packet_lock"]
    end
    
    subgraph "Threading Components"
        CAP_THREAD["pthread_t cap_thread"]
        UBERTOOTH_CAP_THREAD["ubertooth_cap_thread()"]
        CB_CAP_FUNC["cb_cap() callback"]
    end
    
    CONSTRUCTOR --> UT_HANDLE
    CONSTRUCTOR --> PACKET_QUEUE
    OPEN_SRC --> CAP_THREAD
    CAP_THREAD --> UBERTOOTH_CAP_THREAD
    UBERTOOTH_CAP_THREAD --> CB_CAP_FUNC
    CB_CAP_FUNC --> PACKET_QUEUE
    POLL_METHOD --> PACKET_QUEUE
    POLL_METHOD --> PICONETS_MAP
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.h:42-131](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:44-66]()

## Packet Capture Flow

The plugin implements a multi-threaded architecture to handle real-time packet capture without blocking Kismet's main processing loop. The capture flow uses a producer-consumer pattern with thread-safe queuing.

### Capture Thread Operation

```mermaid
flowchart TD
    START["ubertooth_cap_thread() starts"]
    BULK_INIT["ubertooth_bulk_init(ut)"]
    THREAD_START["ubertooth_bulk_thread_start()"]
    CMD_RX["cmd_rx_syms(ut->devh)"]
    
    WHILE_LOOP{"thread_active?"}
    BULK_RECEIVE["ubertooth_bulk_receive(ut, cb_cap, ubertooth)"]
    
    CB_CAP_START["cb_cap() callback triggered"]
    FIFO_POP["usb_pkt_rx usb = fifo_pop(ut->fifo)"]
    UNPACK_SYMS["ubertooth_unpack_symbols()"]
    FIND_AC["btbb_find_ac() - Access Code detection"]
    AC_FOUND{"Access Code found?"}
    
    SET_DATA["btbb_packet_set_data()"]
    ENQUEUE_PKT["enqueue(ubertooth, pkt)"]
    
    QUEUE_LOCK["pthread_mutex_lock(&packet_lock)"]
    QUEUE_SIZE{"queue size > 20?"}
    PUSH_PACKET["packet_queue.push_back(pkt)"]
    WRITE_FD["write(fake_fd[1], 'bogus', 1)"]
    QUEUE_UNLOCK["pthread_mutex_unlock(&packet_lock)"]
    
    THREAD_EXIT["pthread_exit()"]
    
    START --> BULK_INIT
    BULK_INIT --> THREAD_START
    THREAD_START --> CMD_RX
    CMD_RX --> WHILE_LOOP
    
    WHILE_LOOP -->|Yes| BULK_RECEIVE
    BULK_RECEIVE --> CB_CAP_START
    CB_CAP_START --> FIFO_POP
    FIFO_POP --> UNPACK_SYMS
    UNPACK_SYMS --> FIND_AC
    FIND_AC --> AC_FOUND
    
    AC_FOUND -->|Yes| SET_DATA
    SET_DATA --> ENQUEUE_PKT
    ENQUEUE_PKT --> QUEUE_LOCK
    QUEUE_LOCK --> QUEUE_SIZE
    QUEUE_SIZE -->|No| PUSH_PACKET
    PUSH_PACKET --> WRITE_FD
    WRITE_FD --> QUEUE_UNLOCK
    QUEUE_UNLOCK --> WHILE_LOOP
    
    AC_FOUND -->|No| WHILE_LOOP
    QUEUE_SIZE -->|Yes| QUEUE_UNLOCK
    WHILE_LOOP -->|No| THREAD_EXIT
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:146-164](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:122-143](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:93-120]()

### Main Thread Packet Processing

The `Poll()` method in the main thread processes queued packets and converts them to Kismet's internal format:

```mermaid
flowchart TD
    POLL_START["Poll() called by Kismet"]
    READ_FD["read(fake_fd[0], &rx, 1)"]
    LOCK_QUEUE["pthread_mutex_lock(&packet_lock)"]
    
    QUEUE_EMPTY{"packet_queue.empty()?"}
    PROCESS_LOOP["for each packet in queue"]
    
    GEN_PACKET["globalreg->packetchain->GeneratePacket()"]
    POP_PACKET["pkt = packet_queue.front()"]
    HEADER_CHECK{"btbb_header_present(pkt)?"}
    
    HANDLE_HEADER["handle_header(pkt)"]
    AC_ERRORS{"btbb_packet_get_ac_errors(pkt) > 1?"}
    
    PROCESS_FLAG{"process_packet == 1?"}
    BUILD_PCAP_HDR["build_pcap_header()"]
    BUILD_PCAP_PAYLOAD["build_pcap_payload()"]
    
    INSERT_LINKFRAME["newpack->insert(PACK_COMP_LINKFRAME, rawchunk)"]
    PROCESS_PACKET["globalreg->packetchain->ProcessPacket(newpack)"]
    
    UNREF_PACKET["btbb_packet_unref(pkt)"]
    CLEAR_QUEUE["packet_queue.clear()"]
    UNLOCK_QUEUE["pthread_mutex_unlock(&packet_lock)"]
    
    POLL_START --> READ_FD
    READ_FD --> LOCK_QUEUE
    LOCK_QUEUE --> QUEUE_EMPTY
    
    QUEUE_EMPTY -->|No| PROCESS_LOOP
    PROCESS_LOOP --> GEN_PACKET
    GEN_PACKET --> POP_PACKET
    POP_PACKET --> HEADER_CHECK
    
    HEADER_CHECK -->|Yes| HANDLE_HEADER
    HEADER_CHECK -->|No| AC_ERRORS
    HANDLE_HEADER --> PROCESS_FLAG
    AC_ERRORS --> PROCESS_FLAG
    
    PROCESS_FLAG -->|Yes| BUILD_PCAP_HDR
    BUILD_PCAP_HDR --> BUILD_PCAP_PAYLOAD
    BUILD_PCAP_PAYLOAD --> INSERT_LINKFRAME
    INSERT_LINKFRAME --> PROCESS_PACKET
    
    PROCESS_PACKET --> UNREF_PACKET
    PROCESS_FLAG -->|No| UNREF_PACKET
    UNREF_PACKET --> PROCESS_LOOP
    
    PROCESS_LOOP --> CLEAR_QUEUE
    QUEUE_EMPTY -->|Yes| CLEAR_QUEUE
    CLEAR_QUEUE --> UNLOCK_QUEUE
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:344-419]()

## Bluetooth Protocol Processing

The plugin integrates closely with `libbtbb` to process Bluetooth baseband packets and maintain piconet state. It implements protocol-specific logic for Access Code detection, header processing, and payload extraction.

### Piconet Management

```mermaid
graph TB
    subgraph "Piconet Tracking"
        PICONETS_MAP["map<int, btbb_piconet*> piconets"]
        LAP_KEY["LAP as map key"]
        PICONET_STATE["btbb_piconet state"]
    end
    
    subgraph "Packet Processing Pipeline"
        HANDLE_HEADER["handle_header()"]
        LAP_LOOKUP["piconets.find(lap)"]
        CREATE_CHECK{"LAP exists?"}
        ERROR_CHECK{"ac_errors <= 1?"}
        CREATE_PICONET["btbb_piconet_new()"]
        INIT_PICONET["btbb_init_piconet()"]
    end
    
    subgraph "Clock and UAP Recovery"
        CLK6_VALID{"BTBB_CLK6_VALID?"}
        UAP_VALID{"BTBB_UAP_VALID?"}
        UAP_FROM_HEADER["btbb_uap_from_header()"]
        DECODE_PKT["decode_pkt()"]
        PROCESS_PACKET["btbb_process_packet()"]
    end
    
    subgraph "Special Cases"
        GIAC_CHECK{"LAP == GIAC?"}
        LIAC_CHECK{"LAP == LIAC?"}
        ERASE_INQUIRY["piconets.erase(lap)"]
    end
    
    HANDLE_HEADER --> LAP_LOOKUP
    LAP_LOOKUP --> CREATE_CHECK
    CREATE_CHECK -->|No| ERROR_CHECK
    ERROR_CHECK -->|Yes| CREATE_PICONET
    CREATE_PICONET --> INIT_PICONET
    INIT_PICONET --> PICONETS_MAP
    
    CREATE_CHECK -->|Yes| CLK6_VALID
    CLK6_VALID -->|Yes| UAP_VALID
    UAP_VALID -->|Yes| DECODE_PKT
    CLK6_VALID -->|No| UAP_FROM_HEADER
    UAP_VALID -->|No| UAP_FROM_HEADER
    UAP_FROM_HEADER --> DECODE_PKT
    
    DECODE_PKT --> PROCESS_PACKET
    PROCESS_PACKET --> GIAC_CHECK
    GIAC_CHECK -->|Yes| ERASE_INQUIRY
    GIAC_CHECK -->|No| LIAC_CHECK
    LIAC_CHECK -->|Yes| ERASE_INQUIRY
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:308-342](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.h:116-119]()

## PCAP Format Output

The plugin generates PCAP-compatible data structures for integration with Wireshark and other analysis tools. It implements a custom Bluetooth baseband link type (`KDLT_BTBB`) with specific header formatting.

### PCAP Data Structure

| Offset | Length | Field | Description |
|--------|--------|-------|-------------|
| 0-5 | 6 bytes | Source Address | All zeros (placeholder) |
| 6-7 | 2 bytes | NAP | Network Access Point (if valid) |
| 8 | 1 byte | UAP | Upper Address Part |
| 9-11 | 3 bytes | LAP | Lower Address Part |
| 12-13 | 2 bytes | Fixed | 0xfff0 marker |
| 14-17 | 4 bytes | Clock | Bluetooth clock (clkn) |
| 18 | 1 byte | Channel | Bluetooth channel number |
| 19 | 1 byte | Flags | Validity flags for clock/NAP |
| 20 | 1 byte | Header | LT_ADDR and packet type |
| 21 | 1 byte | Flags | Header flags |
| 22 | 1 byte | HEC | Header Error Check |
| 23+ | Variable | Payload | Packet payload data |

```mermaid
flowchart LR
    subgraph "PCAP Generation"
        BUILD_HDR["build_pcap_header()"]
        BUILD_PAYLOAD["build_pcap_payload()"]
        RAWCHUNK["kis_datachunk"]
    end
    
    subgraph "Header Fields"
        LAP_FIELD["LAP (bytes 9-11)"]
        FIXED_MARKER["0xfff0 (bytes 12-13)"]
    end
    
    subgraph "Payload Fields"
        NAP_FIELD["NAP (bytes 6-7)"]
        UAP_FIELD["UAP (byte 8)"]
        CLKN_FIELD["Clock (bytes 14-17)"]
        CHANNEL_FIELD["Channel (byte 18)"]
        FLAGS_FIELD["Flags (byte 19)"]
        BT_HEADER["BT Header (bytes 20-22)"]
        BT_PAYLOAD["BT Payload (bytes 23+)"]
    end
    
    BUILD_HDR --> LAP_FIELD
    BUILD_HDR --> FIXED_MARKER
    BUILD_PAYLOAD --> NAP_FIELD
    BUILD_PAYLOAD --> UAP_FIELD
    BUILD_PAYLOAD --> CLKN_FIELD
    BUILD_PAYLOAD --> CHANNEL_FIELD
    BUILD_PAYLOAD --> FLAGS_FIELD
    BUILD_PAYLOAD --> BT_HEADER
    BUILD_PAYLOAD --> BT_PAYLOAD
    
    LAP_FIELD --> RAWCHUNK
    FIXED_MARKER --> RAWCHUNK
    NAP_FIELD --> RAWCHUNK
    UAP_FIELD --> RAWCHUNK
    CLKN_FIELD --> RAWCHUNK
    CHANNEL_FIELD --> RAWCHUNK
    FLAGS_FIELD --> RAWCHUNK
    BT_HEADER --> RAWCHUNK
    BT_PAYLOAD --> RAWCHUNK
```

Sources: [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:267-275](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:277-308]()

## Configuration and Usage

The plugin supports configuration through Kismet's standard interface mechanism and command-line options. Key configuration parameters include USB device selection and channel settings.

### Plugin Registration and Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `device` | string | USB device identifier | Auto-detect first device |
| Interface type | string | "ubertooth" for auto-detection | N/A |
| Channel | integer | Bluetooth channel (0-78) | 39 |

The plugin registers itself with Kismet using the identifier "ubertooth" and implements auto-detection through the `AutotypeProbe()` method at [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:83-91]().

### Current Limitations

Based on the README documentation, the plugin has several known limitations:

- Controls only one Ubertooth device simultaneously
- Monitors single Bluetooth channel at a time
- Channel hopping not fully implemented
- Multi-device support not available
- Limited to Linux platforms

Sources: [host/kismet/plugin-ubertooth/README:1-107](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:69-81](), [host/kismet/plugin-ubertooth/packetsource_ubertooth.cc:230-253]()

---

# Page: Wireshark Integration

# Wireshark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [host/cmake/modules/FindPackageHandleStandardArgs.cmake](host/cmake/modules/FindPackageHandleStandardArgs.cmake)
- [host/libubertooth/src/ubertooth_callback.c](host/libubertooth/src/ubertooth_callback.c)
- [host/libubertooth/src/ubertooth_callback.h](host/libubertooth/src/ubertooth_callback.h)
- [host/python/CMakeLists.txt](host/python/CMakeLists.txt)
- [host/python/extcap/README](host/python/extcap/README)
- [host/python/extcap/btle-extcap.py](host/python/extcap/btle-extcap.py)
- [host/python/specan_ui/CMakeLists.txt](host/python/specan_ui/CMakeLists.txt)
- [host/python/specan_ui/setup.py](host/python/specan_ui/setup.py)
- [host/python/specan_ui/setup.py.in](host/python/specan_ui/setup.py.in)
- [host/python/specan_ui/specan/Ubertooth.py](host/python/specan_ui/specan/Ubertooth.py)
- [host/python/specan_ui/ubertooth-specan-ui](host/python/specan_ui/ubertooth-specan-ui)

</details>



This page describes how Ubertooth integrates with Wireshark for packet analysis and live capture. Ubertooth provides two primary integration methods: PCAP/PCAPNG file output from command-line tools, and live capture via Wireshark's extcap interface. For information about other third-party integrations, see [Kismet Plugin](#5.1).

## PCAP and PCAPNG File Output

Ubertooth command-line tools can write captured Bluetooth packets directly to PCAP and PCAPNG files for analysis in Wireshark. The packet writing functionality is implemented in the libubertooth callback system.

### Bluetooth Low Energy PCAP Output

The `cb_btle` callback function handles BLE packet processing and PCAP output:

```mermaid
graph TD
    subgraph "BLE Packet Processing Flow"
        USB_RX["usb_pkt_rx from firmware"]
        DECODE["lell_allocate_and_decode()"]
        AA_FILTER["Access Address filtering"]
        PCAP_LE["ut->h_pcap_le"]
        PCAPNG_LE["ut->h_pcapng_le"]
        
        USB_RX --> DECODE
        DECODE --> AA_FILTER
        AA_FILTER --> PCAP_LE
        AA_FILTER --> PCAPNG_LE
        
        PCAP_LE --> LELL_PCAP["lell_pcap_append_packet()"]
        PCAP_LE --> LELL_PPI["lell_pcap_append_ppi_packet()"]
        PCAPNG_LE --> LELL_PCAPNG["lell_pcapng_append_packet()"]
    end
```

Sources: [host/libubertooth/src/ubertooth_callback.c:302-418]()

### Bluetooth Classic PCAP Output

The `cb_rx` callback function handles BR/EDR packet processing and PCAP output:

```mermaid
graph TD
    subgraph "BR/EDR Packet Processing Flow"
        USB_RX_BR["usb_pkt_rx from firmware"]
        UNPACK["ubertooth_unpack_symbols()"]
        FIND_AC["btbb_find_ac()"]
        PROCESS["btbb_process_packet()"]
        PCAP_BREDR["ut->h_pcap_bredr"]
        PCAPNG_BREDR["ut->h_pcapng_bredr"]
        
        USB_RX_BR --> UNPACK
        UNPACK --> FIND_AC
        FIND_AC --> PROCESS
        PROCESS --> PCAP_BREDR
        PROCESS --> PCAPNG_BREDR
        
        PCAP_BREDR --> BTBB_PCAP["btbb_pcap_append_packet()"]
        PCAPNG_BREDR --> BTBB_PCAPNG["btbb_pcapng_append_packet()"]
    end
```

Sources: [host/libubertooth/src/ubertooth_callback.c:448-611]()

### PCAP File Handles

The ubertooth context structure maintains separate file handles for different protocol types:

| Handle | Purpose | Data Link Type |
|--------|---------|----------------|
| `ut->h_pcap_le` | BLE PCAP output | DLT_BLUETOOTH_LE_LL or DLT_PPI |
| `ut->h_pcapng_le` | BLE PCAPNG output | Native PCAPNG format |
| `ut->h_pcap_bredr` | BR/EDR PCAP output | Bluetooth baseband |
| `ut->h_pcapng_bredr` | BR/EDR PCAPNG output | Native PCAPNG format |

Sources: [host/libubertooth/src/ubertooth_callback.c:376-393](), [host/libubertooth/src/ubertooth_callback.c:592-601]()

## Extcap Integration

Wireshark's extcap interface allows external capture utilities to provide live packet capture directly into Wireshark. Ubertooth provides a Python-based extcap implementation for Bluetooth LE capture.

### Extcap Interface Architecture

```mermaid
graph TB
    subgraph "Wireshark Process"
        WS_UI["Wireshark UI"]
        WS_CORE["Wireshark Core"]
        EXTCAP_ENGINE["Extcap Engine"]
    end
    
    subgraph "Ubertooth Extcap"
        BTLE_EXTCAP["btle-extcap.py"]
        INTERFACE_LIST["list_interfaces()"]
        CONFIG_DIALOG["config()"]
        CAPTURE_PROC["capture()"]
    end
    
    subgraph "Ubertooth Tools"
        UBERTOOTH_BTLE["ubertooth-btle"]
        UBERTOOTH_UTIL["ubertooth-util"]
    end
    
    WS_UI --> WS_CORE
    WS_CORE --> EXTCAP_ENGINE
    EXTCAP_ENGINE -->|"--extcap-interfaces"| BTLE_EXTCAP
    EXTCAP_ENGINE -->|"--extcap-config"| BTLE_EXTCAP
    EXTCAP_ENGINE -->|"--capture"| BTLE_EXTCAP
    
    BTLE_EXTCAP --> INTERFACE_LIST
    BTLE_EXTCAP --> CONFIG_DIALOG
    BTLE_EXTCAP --> CAPTURE_PROC
    
    INTERFACE_LIST --> UBERTOOTH_UTIL
    CAPTURE_PROC --> UBERTOOTH_BTLE
```

Sources: [host/python/extcap/btle-extcap.py:34-159]()

### Interface Discovery

The extcap tool discovers available Ubertooth devices by calling `ubertooth-util -s`:

```mermaid
graph LR
    subgraph "Interface Discovery"
        EXTCAP["btle-extcap.py"]
        UTIL_CMD["ubertooth-util -s"]
        PARSE["Parse serial numbers"]
        INTERFACES["Generate interface list"]
        
        EXTCAP -->|"--extcap-interfaces"| UTIL_CMD
        UTIL_CMD --> PARSE
        PARSE --> INTERFACES
    end
```

Sources: [host/python/extcap/btle-extcap.py:106-125]()

### Configuration Options

The extcap interface provides configuration options for BLE capture:

| Parameter | Type | Options | Description |
|-----------|------|---------|-------------|
| `--channel` | selector | 37, 38, 39 | BLE advertising channel |
| `--extcap-interface` | string | ubertooth0, ubertooth1, etc. | Device selection |
| `--fifo` | string | File path | Output FIFO for packet data |

Sources: [host/python/extcap/btle-extcap.py:131-144]()

### Live Capture Process

When Wireshark initiates a capture, the extcap tool spawns `ubertooth-btle` with appropriate parameters:

```mermaid
graph TD
    subgraph "Live Capture Flow"
        WIRESHARK["Wireshark"]
        EXTCAP_CAPTURE["btle-extcap.py capture()"]
        FIFO["Named pipe (FIFO)"]
        UBERTOOTH_BTLE_CMD["ubertooth-btle -f -q <fifo>"]
        
        WIRESHARK -->|"Start capture"| EXTCAP_CAPTURE
        EXTCAP_CAPTURE --> UBERTOOTH_BTLE_CMD
        UBERTOOTH_BTLE_CMD --> FIFO
        FIFO --> WIRESHARK
    end
```

The capture command format is:
```
ubertooth-btle -f -U<interface> -q <fifo> -A <channel>
```

Sources: [host/python/extcap/btle-extcap.py:147-156]()

## Data Link Types

Ubertooth supports multiple data link types for different packet formats:

### Bluetooth LE Data Link Type

The extcap interface uses DLT_BLUETOOTH_LE_LL_WITH_PHDR (256) for BLE packets:

```mermaid
graph LR
    subgraph "BLE DLT Configuration"
        DLT_NUM["DLT number: 256"]
        DLT_NAME["DLT_BLUETOOTH_LE_LL_WITH_PHDR"]
        DLT_DISPLAY["Bluetooth LE"]
        
        DLT_NUM --> DLT_NAME
        DLT_NAME --> DLT_DISPLAY
    end
```

Sources: [host/python/extcap/btle-extcap.py:128]()

### PPI (Per-Packet Information) Support

For PCAP files, Ubertooth can include additional per-packet metadata using the PPI format:

| Field | Data | Source |
|-------|------|--------|
| RSSI min | `rx->rssi_min` | Firmware |
| RSSI max | `rx->rssi_max` | Firmware |
| RSSI avg | `rx->rssi_avg` | Firmware |
| RSSI count | `rx->rssi_count` | Firmware |
| Clock high | `rx->clkn_high` | Firmware timing |

Sources: [host/libubertooth/src/ubertooth_callback.c:383-387]()

## Integration Data Flow

The complete data flow from Ubertooth firmware to Wireshark analysis:

```mermaid
graph TB
    subgraph "Firmware Layer"
        BT_RX["bluetooth_rxtx firmware"]
        USB_PKT["usb_pkt_rx structure"]
    end
    
    subgraph "Host Library Layer"
        LIBUBERTOOTH["libubertooth"]
        CALLBACKS["Callback functions"]
        PCAP_LIB["PCAP/PCAPNG libraries"]
    end
    
    subgraph "Application Layer"
        CLI_TOOLS["ubertooth-btle, ubertooth-rx"]
        EXTCAP["btle-extcap.py"]
        PCAP_FILES["PCAP/PCAPNG files"]
        FIFO["Named pipes"]
    end
    
    subgraph "Analysis Layer"
        WIRESHARK["Wireshark"]
        DISSECTORS["Protocol dissectors"]
    end
    
    BT_RX --> USB_PKT
    USB_PKT --> LIBUBERTOOTH
    LIBUBERTOOTH --> CALLBACKS
    CALLBACKS --> PCAP_LIB
    
    PCAP_LIB --> CLI_TOOLS
    CLI_TOOLS --> PCAP_FILES
    CLI_TOOLS --> FIFO
    
    EXTCAP --> CLI_TOOLS
    
    PCAP_FILES --> WIRESHARK
    FIFO --> WIRESHARK
    WIRESHARK --> DISSECTORS
```

Sources: [host/libubertooth/src/ubertooth_callback.c:302-611](), [host/python/extcap/btle-extcap.py:147-156]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [changelog](changelog)
- [host/cmake/set_release.cmake](host/cmake/set_release.cmake)
- [tools/RELEASENOTES](tools/RELEASENOTES)
- [tools/deploy-nightly.sh](tools/deploy-nightly.sh)
- [tools/ubertooth-release.sh](tools/ubertooth-release.sh)
- [tools/ubertooth-release.txt](tools/ubertooth-release.txt)

</details>



This page provides an overview of the development processes, tools, and workflows used in the Ubertooth project. It covers the essential information needed for developers who want to contribute to the project, understand the build systems, or work with the release process.

For detailed instructions on building the software from source, see [Building from Source](#6.1). For information about the contribution process and development workflow, see [Contributing and Development Workflow](#6.2). For details about how releases are created and deployed, see [Release Process](#6.3).

## Development Environment Overview

The Ubertooth project uses a multi-component development setup with separate build systems for firmware and host software. Development follows a standard GitHub-based workflow with automated testing and release processes.

### Development Workflow

```mermaid
graph TD
    DEV["Developer"] --> FORK["Fork Repository"]
    FORK --> CLONE["Clone Repository"]
    CLONE --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code"]
    CODE --> BUILD["Local Build & Test"]
    BUILD --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    PR --> CI["GitHub Actions CI"]
    CI --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Master"]
    MERGE --> RELEASE["Release Process"]
    
    BUILD --> HOSTBUILD["CMake Build (Host)"]
    BUILD --> FWBUILD["Make Build (Firmware)"]
    
    CI --> HOSTCI["Host Software Tests"]
    CI --> FWCI["Firmware Build Tests"]
```

Sources: [README.md:20-33](), [.github/workflows/build.yml:1-105]()

## Repository Structure and Version Control

The project is hosted on GitHub and uses Git for version control. The repository contains both firmware and host software components with their respective build systems.

### Version Management

The project uses a combination of release tags and Git commit hashes for version identification. The version string is managed through `set_release.cmake` which automatically determines the version based on the Git state.

```mermaid
graph LR
    GITREPO["Git Repository"] --> SETRELEASE["set_release.cmake"]
    SETRELEASE --> GITCOMMIT["Git Commit Hash"]
    SETRELEASE --> RELEASETAG["Release Tag"]
    SETRELEASE --> DIRTYFLAG["Dirty Flag"]
    
    GITCOMMIT --> VERSIONSTRING["Version String"]
    RELEASETAG --> VERSIONSTRING
    DIRTYFLAG --> VERSIONSTRING
    
    VERSIONSTRING --> HOSTBUILD["Host Software Build"]
    VERSIONSTRING --> FWBUILD["Firmware Build"]
```

Sources: [host/cmake/set_release.cmake:1-36]()

## Build Systems

The project employs two distinct build systems tailored for their respective components:

### Host Software Build System

The host software uses CMake for cross-platform builds. The build system handles dependency detection, version string generation, and library linking.

| Component | Build System | Key Files |
|-----------|--------------|-----------|
| libubertooth | CMake | `host/libubertooth/src/CMakeLists.txt` |
| ubertooth-tools | CMake | `host/ubertooth-tools/CMakeLists.txt` |
| Python tools | CMake + setuptools | `host/python/` |

### Firmware Build System

The firmware uses traditional Makefiles with support for multiple board targets and build configurations.

| Target | Build Configuration | Output |
|--------|-------------------|---------|
| UBERTOOTH_ONE | Default | `bluetooth_rxtx.hex`, `.bin`, `.dfu` |
| UBERTOOTH_ONE | RX_ONLY | `bluetooth_rx_only.*` |
| Bootloader | Default | `bootloader.*` |

Sources: [.github/workflows/build.yml:43-73](), [tools/ubertooth-release.sh:34-56]()

## Continuous Integration and Testing

The project uses GitHub Actions for automated building and testing across multiple platforms.

### CI/CD Pipeline

```mermaid
graph TD
    TRIGGER["Push/PR/Schedule"] --> MATRIX["Build Matrix"]
    MATRIX --> MACOS["macOS Build"]
    MATRIX --> UBUNTU["Ubuntu Build"]
    
    MACOS --> HOSTMAC["Host Software"]
    MACOS --> FWMAC["Firmware"]
    
    UBUNTU --> HOSTUBUNTU["Host Software"]
    UBUNTU --> FWUBUNTU["Firmware"]
    
    HOSTMAC --> LIBBTBB["Build libbtbb"]
    LIBBTBB --> CMAKE["CMake Configure"]
    CMAKE --> BUILDHOSTSW["Build Host Software"]
    
    FWMAC --> INSTALLDEPS["Install ARM Toolchain"]
    INSTALLDEPS --> MAKEFW["Make Firmware"]
```

The CI system automatically builds both host software and firmware on macOS and Ubuntu platforms, ensuring cross-platform compatibility.

Sources: [.github/workflows/build.yml:1-105]()

## USB API Versioning

The project implements USB API versioning to ensure compatibility between firmware and host software components. This prevents issues when firmware and host tools are mismatched.

### API Version Management

The USB API version is incremented when incompatible changes are made to the communication protocol between firmware and host software. As of the latest release, the API version is 1.07.

```mermaid
graph LR
    FIRMWARE["Firmware"] --> USBAPI["USB API v1.07"]
    HOSTTOOLS["Host Tools"] --> USBAPI
    USBAPI --> VERSIONCHECK["Version Check"]
    VERSIONCHECK --> COMPATIBLE["Compatible Operation"]
    VERSIONCHECK --> ERROR["Version Mismatch Error"]
```

Sources: [tools/RELEASENOTES:28-36](), [changelog:8]()

## Release Management

The project follows a structured release process with automated build generation and artifact creation. Releases are tagged with version numbers and include pre-compiled firmware binaries.

### Release Artifacts

Each release includes:
- Source code archive
- Pre-compiled firmware binaries for Ubertooth One
- Documentation
- Release notes

The release process is primarily automated through the `ubertooth-release.sh` script, which handles building firmware, generating documentation, and creating release archives.

Sources: [tools/ubertooth-release.sh:1-75](), [tools/ubertooth-release.txt:1-16]()

## Development Dependencies

### Host Software Dependencies

| Platform | Required Packages |
|----------|------------------|
| Ubuntu | `libfftw3-dev`, `libusb-1.0-0-dev` |
| macOS | `fftw` (via Homebrew) |
| Common | libbtbb (companion library) |

### Firmware Dependencies

| Platform | Required Packages |
|----------|------------------|
| Ubuntu | `gcc-arm-none-eabi`, `dfu-util` |
| macOS | `arm-none-eabi-gcc`, `dfu-util` (via Homebrew) |
| Common | PyYAML (for some build scripts) |

Sources: [.github/workflows/build.yml:33-98]()

## Support and Community

Development support is available through multiple channels:

- **GitHub Issues**: Primary venue for bug reports and feature requests
- **Discord**: Community discussions and development chat
- **Documentation**: Comprehensive documentation on Read the Docs

Technical support requests receive a two-week response time commitment from Great Scott Gadgets employees when labeled appropriately on GitHub.

Sources: [README.md:24-33]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/Makefile](firmware/Makefile)
- [firmware/assembly_test/Makefile](firmware/assembly_test/Makefile)
- [firmware/assembly_test/assembly_test.c](firmware/assembly_test/assembly_test.c)
- [firmware/bootloader/Makefile](firmware/bootloader/Makefile)
- [firmware/bootloader/README](firmware/bootloader/README)
- [firmware/common.mk](firmware/common.mk)
- [host/CMakeLists.txt](host/CMakeLists.txt)
- [host/cmake/modules/FindBLUETOOTH.cmake](host/cmake/modules/FindBLUETOOTH.cmake)
- [host/cmake/modules/FindBTBB.cmake](host/cmake/modules/FindBTBB.cmake)
- [host/cmake/modules/FindUBERTOOTH.cmake](host/cmake/modules/FindUBERTOOTH.cmake)
- [host/doc/CMakeLists.txt](host/doc/CMakeLists.txt)
- [host/doc/man/CMakeLists.txt](host/doc/man/CMakeLists.txt)
- [host/libubertooth/src/CMakeLists.txt](host/libubertooth/src/CMakeLists.txt)
- [host/ubertooth-tools/src/CMakeLists.txt](host/ubertooth-tools/src/CMakeLists.txt)
- [host/ubertooth-tools/src/ubertooth-ducky.c](host/ubertooth-tools/src/ubertooth-ducky.c)

</details>



This document provides comprehensive instructions for building all Ubertooth components from source code, including firmware for Ubertooth hardware devices and host software for controlling the devices and analyzing captured data. The build process involves two distinct build systems with different toolchain requirements and configuration options.

For information about the development workflow and contributing code changes, see [Contributing and Development Workflow](#6.2). For details about the automated release process and packaging, see [Release Process](#6.3).

## Build System Architecture

The Ubertooth project employs a dual build system architecture to handle the different compilation requirements of embedded firmware and host software components.

```mermaid
graph TB
    subgraph "Firmware Build System"
        COMMON_MK["firmware/common.mk<br/>Shared Build Configuration"]
        FIRMWARE_MAKE["firmware/Makefile<br/>Top-level Orchestration"]
        BOOTLOADER_MAKE["firmware/bootloader/Makefile<br/>Bootloader Build"]
        BT_RXTX_MAKE["firmware/bluetooth_rxtx/Makefile<br/>Main Firmware Build"]
        
        FIRMWARE_MAKE --> COMMON_MK
        BOOTLOADER_MAKE --> COMMON_MK
        BT_RXTX_MAKE --> COMMON_MK
    end
    
    subgraph "Host Build System"
        HOST_CMAKE["host/CMakeLists.txt<br/>Main Configuration"]
        LIBUB_CMAKE["host/libubertooth/src/CMakeLists.txt<br/>Core Library"]
        TOOLS_CMAKE["host/ubertooth-tools/src/CMakeLists.txt<br/>Command Tools"]
        
        HOST_CMAKE --> LIBUB_CMAKE
        HOST_CMAKE --> TOOLS_CMAKE
    end
    
    subgraph "Toolchains"
        ARM_GCC["arm-none-eabi-gcc<br/>ARM Cross-compiler"]
        HOST_GCC["gcc/clang<br/>Host Compiler"]
    end
    
    subgraph "Dependencies"
        LIBUSB["libusb-1.0"]
        LIBBTBB["libbtbb"]
        LIBLELL["liblell"]
    end
    
    COMMON_MK --> ARM_GCC
    HOST_CMAKE --> HOST_GCC
    LIBUB_CMAKE --> LIBUSB
    TOOLS_CMAKE --> LIBBTBB
    TOOLS_CMAKE --> LIBLELL
```

Sources: [firmware/common.mk:1-488](), [firmware/Makefile:1-45](), [host/CMakeLists.txt:1-75](), [host/libubertooth/src/CMakeLists.txt:1-72](), [host/ubertooth-tools/src/CMakeLists.txt:1-85]()

## Prerequisites and Dependencies

### System Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating System** | Linux, macOS, or Windows with MSYS2 |
| **Disk Space** | Minimum 500MB for source and build artifacts |
| **Memory** | 2GB RAM recommended for parallel builds |

### Firmware Toolchain Dependencies

The firmware build system requires the ARM embedded toolchain and associated development tools:

```bash
# Debian/Ubuntu
sudo apt-get install gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib

# Fedora/CentOS
sudo dnf install arm-none-eabi-gcc-cs arm-none-eabi-newlib

# macOS (via Homebrew)
brew install arm-none-eabi-gcc
```

Sources: [firmware/common.mk:251-264](), [firmware/bootloader/README:53-56]()

### Host Software Dependencies

The host software requires several libraries for USB communication and Bluetooth protocol processing:

| Library | Purpose | Detection |
|---------|---------|-----------|
| **libusb-1.0** | USB device communication | [FindUSB1.cmake]() |
| **libbtbb** | Bluetooth baseband processing | [FindBTBB.cmake]() |
| **liblell** | BLE link layer processing | [FindLELL.cmake]() |
| **libbluetooth** | Bluetooth HCI operations (optional) | [FindBLUETOOTH.cmake]() |

```bash
# Debian/Ubuntu
sudo apt-get install libusb-1.0-0-dev libbtbb-dev

# Fedora/CentOS  
sudo dnf install libusb1-devel libbtbb-devel

# macOS (via Homebrew)
brew install libusb libbtbb
```

Sources: [host/cmake/modules/FindBTBB.cmake:1-56](), [host/cmake/modules/FindBLUETOOTH.cmake:1-41](), [host/ubertooth-tools/src/CMakeLists.txt:25-27]()

## Firmware Build Process

### Firmware Build Configuration

The firmware build system centers around `common.mk`, which provides shared configuration for all firmware targets. Key configuration variables include:

```mermaid
graph LR
    subgraph "Build Variables"
        BOARD["BOARD<br/>(UBERTOOTH_ONE|UBERTOOTH_ZERO)"]
        CROSS_COMPILE["CROSS_COMPILE<br/>(arm-none-eabi-)"]
        OPT["OPT<br/>(Optimization Level)"]
        DISABLE_TX["DISABLE_TX<br/>(TX Enable/Disable)"]
    end
    
    subgraph "Compiler Flags"
        UBERTOOTH_OPTS["UBERTOOTH_OPTS<br/>Board-specific Defines"]
        GIT_REVISION["GIT_REVISION<br/>Version Information"]
        CFLAGS["CFLAGS<br/>Compilation Options"]
    end
    
    subgraph "Output Formats"
        ELF["TARGET.elf"]
        HEX["TARGET.hex"]
        BIN["TARGET.bin"]
        DFU["TARGET.dfu"]
    end
    
    BOARD --> UBERTOOTH_OPTS
    CROSS_COMPILE --> CFLAGS
    UBERTOOTH_OPTS --> ELF
    ELF --> HEX
    ELF --> BIN
    BIN --> DFU
```

Sources: [firmware/common.mk:45-67](), [firmware/common.mk:251-264](), [firmware/common.mk:305-315]()

### Building Firmware Components

The firmware build process supports multiple targets and output formats:

```bash
# Build all firmware components
cd firmware
make

# Build specific firmware
cd firmware/bluetooth_rxtx
make

# Build with specific board target
make BOARD=UBERTOOTH_ONE

# Build bootloader
cd firmware/bootloader  
make

# Clean all targets
make clean
```

### Firmware Build Outputs

| File Extension | Purpose | Usage |
|----------------|---------|-------|
| **`.elf`** | Debug binary with symbols | GDB debugging, analysis |
| **`.hex`** | Intel HEX format | ISP programming |
| **`.bin`** | Raw binary | Direct flash programming |
| **`.dfu`** | DFU package | USB firmware updates |

Sources: [firmware/common.mk:354-392](), [firmware/common.mk:388-391]()

## Host Software Build Process

### CMake Build Configuration

The host software uses CMake with modular configuration supporting multiple build variants:

```mermaid
graph TB
    subgraph "Build Configuration"
        BUILD_SHARED_LIB["BUILD_SHARED_LIB<br/>(Default: ON)"]
        BUILD_STATIC_LIB["BUILD_STATIC_LIB<br/>(Default: OFF)"]
        BUILD_STATIC_BINS["BUILD_STATIC_BINS<br/>(Default: OFF)"]
        ENABLE_PYTHON["ENABLE_PYTHON<br/>(Default: ON)"]
    end
    
    subgraph "Library Targets"
        LIBUBERTOOTH_SHARED["libubertooth.so"]
        LIBUBERTOOTH_STATIC["libubertooth.a"]
    end
    
    subgraph "Tool Targets"
        UBERTOOTH_BTLE["ubertooth-btle"]
        UBERTOOTH_RX["ubertooth-rx"]
        UBERTOOTH_DFU["ubertooth-dfu"]
        UBERTOOTH_SPECAN["ubertooth-specan"]
    end
    
    subgraph "Python Components"
        PYTHON_TOOLS["Python Tools"]
        EXTCAP["btle-extcap.py"]
    end
    
    BUILD_SHARED_LIB --> LIBUBERTOOTH_SHARED
    BUILD_STATIC_LIB --> LIBUBERTOOTH_STATIC
    LIBUBERTOOTH_SHARED --> UBERTOOTH_BTLE
    LIBUBERTOOTH_SHARED --> UBERTOOTH_RX
    ENABLE_PYTHON --> PYTHON_TOOLS
    ENABLE_PYTHON --> EXTCAP
```

Sources: [host/CMakeLists.txt:36-49](), [host/libubertooth/src/CMakeLists.txt:45-67](), [host/ubertooth-tools/src/CMakeLists.txt:62-79]()

### Building Host Software

```bash
# Configure and build (out-of-source build recommended)
mkdir build
cd build
cmake ..
make

# Configure with specific options
cmake -DBUILD_STATIC_LIB=ON -DENABLE_PYTHON=OFF ..

# Install system-wide
sudo make install

# Generate installation packages
make package
```

### CMake Build Targets

The build system provides several convenience targets:

| Target | Purpose | Components |
|--------|---------|------------|
| **`all`** | Build all enabled components | Libraries + Tools + Python |
| **`ubertooth`** | Shared library only | `libubertooth.so` |
| **`ubertooth-static`** | Static library only | `libubertooth.a` |
| **`install`** | Install to system | Headers + Libraries + Binaries |
| **`uninstall`** | Remove installed files | Cleanup target |

Sources: [host/ubertooth-tools/src/CMakeLists.txt:75-79](), [host/CMakeLists.txt:66-74]()

## Build Dependencies and Library Detection

### Dependency Resolution Flow

The CMake system automatically detects required libraries using custom find modules:

```mermaid
graph TD
    subgraph "Find Modules"
        FIND_BTBB["FindBTBB.cmake<br/>Bluetooth Baseband Library"]
        FIND_USB1["FindUSB1.cmake<br/>libusb-1.0 Detection"]
        FIND_BLUETOOTH["FindBLUETOOTH.cmake<br/>BlueZ Bluetooth Stack"]
        FIND_UBERTOOTH["FindUBERTOOTH.cmake<br/>Existing Installation"]
    end
    
    subgraph "Detection Methods"
        PKG_CONFIG["pkg-config<br/>Package Metadata"]
        MANUAL_SEARCH["Manual Path Search<br/>/usr/lib, /usr/local/lib"]
        ENV_VARS["Environment Variables<br/>LIBBTBB_DIR, etc."]
    end
    
    subgraph "Link Configuration"
        TOOLS_LINK_LIBS["TOOLS_LINK_LIBS<br/>Aggregated Dependencies"]
        LIBUBERTOOTH_LIBS["LIBUBERTOOTH_LIBS<br/>Core Library Dependencies"]
    end
    
    FIND_BTBB --> PKG_CONFIG
    FIND_BTBB --> MANUAL_SEARCH
    FIND_USB1 --> PKG_CONFIG
    PKG_CONFIG --> TOOLS_LINK_LIBS
    MANUAL_SEARCH --> LIBUBERTOOTH_LIBS
    ENV_VARS --> TOOLS_LINK_LIBS
```

Sources: [host/cmake/modules/FindBTBB.cmake:17-40](), [host/cmake/modules/FindUBERTOOTH.cmake:17-38](), [host/ubertooth-tools/src/CMakeLists.txt:40-60]()

### Conditional Component Building

Certain components are built conditionally based on available dependencies:

```bash
# Build only if libbluetooth is available
if(LIBBLUETOOTH_FOUND)
    add_executable(ubertooth-follow)
    add_executable(ubertooth-scan)
endif()

# Static binary configuration
if(BUILD_STATIC_BINS)
    set(CMAKE_EXE_LINKER_FLAGS "-static")
endif()
```

Sources: [host/ubertooth-tools/src/CMakeLists.txt:69-73](), [host/CMakeLists.txt:28-33]()

## Cross-Platform Build Considerations

### Toolchain Configuration

The build system supports multiple platforms through toolchain abstraction:

| Platform | Firmware Toolchain | Host Toolchain | Notes |
|----------|-------------------|----------------|-------|
| **Linux** | `arm-none-eabi-gcc` | `gcc/clang` | Primary development platform |
| **macOS** | `arm-none-eabi-gcc` | `clang` | Homebrew package management |
| **Windows** | `arm-none-eabi-gcc` | `gcc` | MSYS2/MinGW environment |

### Platform-Specific Build Flags

The firmware build system automatically detects the host environment and adjusts compilation flags accordingly:

```makefile
# Cross-compilation prefix detection
CROSS_COMPILE ?= arm-none-eabi-

# Compiler tool definitions  
CC = $(CROSS_COMPILE)gcc
LD = $(CROSS_COMPILE)gcc -T
OBJCOPY = $(CROSS_COMPILE)objcopy
```

Sources: [firmware/common.mk:251-261](), [firmware/bootloader/Makefile:242-252]()

## Version and Build Information Injection

### Automatic Version Detection

The build system automatically injects version and build metadata into compiled binaries:

```mermaid
graph LR
    subgraph "Version Sources"
        GIT_LOG["git log --pretty=format:'%h' -n 1"]
        GIT_STATUS["git status -s --untracked-files=no"]
        BUILD_ENV["Build Environment"]
    end
    
    subgraph "Generated Defines"
        GIT_REVISION["-DGIT_REVISION"]
        COMPILE_BY["-DCOMPILE_BY"]
        COMPILE_HOST["-DCOMPILE_HOST"]
        TIMESTAMP["-DTIMESTAMP"]
    end
    
    subgraph "Compilation"
        FIRMWARE_BIN["Firmware Binary"]
        HOST_LIB["Host Library"]
    end
    
    GIT_LOG --> GIT_REVISION
    GIT_STATUS --> GIT_REVISION
    BUILD_ENV --> COMPILE_BY
    BUILD_ENV --> COMPILE_HOST
    BUILD_ENV --> TIMESTAMP
    
    GIT_REVISION --> FIRMWARE_BIN
    COMPILE_BY --> FIRMWARE_BIN
    TIMESTAMP --> HOST_LIB
```

Sources: [firmware/common.mk:55-66](), [host/libubertooth/src/CMakeLists.txt:21-23]()

---

# Page: Contributing and Development Workflow

# Contributing and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [firmware/ctags.mk](firmware/ctags.mk)
- [tools/deploy-nightly.sh](tools/deploy-nightly.sh)

</details>



## Purpose and Scope

This page documents the development workflow for contributing to the Ubertooth project, including the continuous integration/continuous deployment (CI/CD) pipeline, build processes, development tools, and contribution guidelines. It covers how developers can set up their environment, work with the codebase, and submit contributions.

For information about building from source as an end user, see [Building from Source](#6.1). For details about the release process and artifact generation, see [Release Process](#6.3).

## Development Environment Overview

The Ubertooth project supports development on both macOS and Ubuntu Linux platforms, with automated CI/CD pipelines ensuring code quality across both environments. The development workflow encompasses both embedded firmware development and host software development.

### Development Environment Architecture

```mermaid
graph TB
    subgraph "Developer Workstation"
        IDE["IDE/Editor<br/>(.vscode, .sublime-*)"]
        GIT["Git Repository<br/>(master branch)"]
        INDEXING["Code Indexing<br/>(tags, TAGS, cscope*, ID)"]
    end
    
    subgraph "Build Environment"
        CMAKE_BUILD["CMake Build<br/>(host/build/*)"]
        MAKE_BUILD["Make Build<br/>(firmware/*.bin, *.elf)"]
        DEPS["Dependencies<br/>(libbtbb, libusb, fftw)"]
    end
    
    subgraph "Development Tools"
        CTAGS["ctags-exuberant<br/>(ctags target)"]
        CSCOPE["cscope<br/>(cscope.files)"]
        MKID["mkid<br/>(ID file)"]
        DFU_UTIL["dfu-util<br/>(firmware flashing)"]
    end
    
    subgraph "CI/CD Environment"
        GITHUB_ACTIONS["GitHub Actions<br/>(.github/workflows/build.yml)"]
        MATRIX_OS["Build Matrix<br/>(macos-latest, ubuntu-latest)"]
        NIGHTLY["Nightly Builds<br/>(deploy-nightly.sh)"]
    end
    
    GIT -->|"Push/PR"| GITHUB_ACTIONS
    IDE -->|"Edit"| GIT
    INDEXING -->|"Navigate"| IDE
    
    CMAKE_BUILD -->|"Host Software"| DEPS
    MAKE_BUILD -->|"Firmware"| DFU_UTIL
    
    CTAGS -->|"Generate"| INDEXING
    CSCOPE -->|"Generate"| INDEXING
    MKID -->|"Generate"| INDEXING
    
    GITHUB_ACTIONS -->|"Test"| MATRIX_OS
    GITHUB_ACTIONS -->|"Deploy"| NIGHTLY
```

Sources: [.gitignore:44-55](), [firmware/ctags.mk:1-53](), [.github/workflows/build.yml:1-105]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration, with automated builds triggered on push, pull requests, and weekly schedules. The pipeline builds both host software and firmware components across multiple operating systems.

### GitHub Actions Workflow

```mermaid
graph LR
    subgraph "Triggers"
        PUSH["Push to Repo"]
        PR["Pull Request"]
        SCHEDULE["Weekly Schedule<br/>(cron: 1 12 * * 1)"]
    end
    
    subgraph "Build Matrix"
        MACOS_HOST["macOS Host Build<br/>(cmake --build)"]
        UBUNTU_HOST["Ubuntu Host Build<br/>(cmake --build)"]
        MACOS_FW["macOS Firmware Build<br/>(make)"]
        UBUNTU_FW["Ubuntu Firmware Build<br/>(make)"]
    end
    
    subgraph "Dependencies Installation"
        MACOS_DEPS["brew install fftw<br/>arm-none-eabi-gcc dfu-util"]
        UBUNTU_DEPS["apt install libfftw3-dev<br/>libusb-1.0-0-dev gcc-arm-none-eabi"]
        LIBBTBB_BUILD["libbtbb Build<br/>(cmake --install)"]
    end
    
    subgraph "Build Steps"
        CMAKE_CONFIG["cmake configure<br/>(CMAKE_BUILD_TYPE=Release)"]
        CMAKE_BUILD_STEP["cmake --build<br/>(host/build/)"]
        MAKE_BUILD_STEP["make<br/>(firmware/)"]
        SUBMODULE_INIT["submodules: true<br/>(git submodule)"]
    end
    
    PUSH --> MACOS_HOST
    PUSH --> UBUNTU_HOST
    PR --> MACOS_FW
    SCHEDULE --> UBUNTU_FW
    
    MACOS_HOST --> MACOS_DEPS
    UBUNTU_HOST --> UBUNTU_DEPS
    MACOS_FW --> MACOS_DEPS
    UBUNTU_FW --> UBUNTU_DEPS
    
    MACOS_DEPS --> LIBBTBB_BUILD
    UBUNTU_DEPS --> LIBBTBB_BUILD
    
    LIBBTBB_BUILD --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD_STEP
    
    SUBMODULE_INIT --> MAKE_BUILD_STEP
```

Sources: [.github/workflows/build.yml:3-9](), [.github/workflows/build.yml:33-41](), [.github/workflows/build.yml:88-103]()

## Build System Architecture

The Ubertooth project uses two separate build systems: CMake for host software and Make for firmware. This dual approach accommodates the different requirements of PC software development and embedded systems development.

### Build System Components

| Component | Build System | Key Files | Output Artifacts |
|-----------|-------------|-----------|------------------|
| Host Software | CMake | `host/CMakeLists.txt` | `ubertooth-*` executables, `libubertooth.so` |
| Firmware | Make | `firmware/Makefile` | `*.bin`, `*.elf`, `*.dfu` files |
| Dependencies | CMake | `libbtbb/CMakeLists.txt` | `libbtbb.so` |
| Code Indexing | Make | `firmware/ctags.mk` | `tags`, `TAGS`, `cscope*`, `ID` |

### Build Process Flow

```mermaid
graph TD
    subgraph "Host Build Process"
        HOST_SRC["Host Source<br/>(host/*)"]
        HOST_CMAKE["CMake Configure<br/>(CMAKE_BUILD_TYPE=Release)"]
        HOST_BUILD["cmake --build<br/>(host/build/)"]
        HOST_ARTIFACTS["Host Artifacts<br/>(ubertooth-btle, libubertooth.so)"]
    end
    
    subgraph "Firmware Build Process"
        FW_SRC["Firmware Source<br/>(firmware/*)"]
        FW_SUBMODULES["Git Submodules<br/>(submodules: true)"]
        FW_MAKE["Make Build<br/>(firmware/make)"]
        FW_ARTIFACTS["Firmware Artifacts<br/>(*.bin, *.elf, *.dfu)"]
    end
    
    subgraph "Dependencies"
        LIBBTBB_SRC["libbtbb Repository<br/>(greatscottgadgets/libbtbb)"]
        LIBBTBB_CMAKE["libbtbb CMake Build"]
        LIBBTBB_INSTALL["cmake --install<br/>(sudo)"]
        
        SYS_DEPS["System Dependencies<br/>(libusb, fftw, arm-gcc)"]
    end
    
    subgraph "Development Tools"
        CTAGS_FILES["cscope.files<br/>(file list generation)"]
        CTAGS_BUILD["ctags, cscope, mkid<br/>(index generation)"]
        INDEX_OUTPUT["Code Index Files<br/>(tags, TAGS, cscope*, ID)"]
    end
    
    LIBBTBB_SRC --> LIBBTBB_CMAKE
    LIBBTBB_CMAKE --> LIBBTBB_INSTALL
    SYS_DEPS --> HOST_CMAKE
    LIBBTBB_INSTALL --> HOST_CMAKE
    
    HOST_SRC --> HOST_CMAKE
    HOST_CMAKE --> HOST_BUILD
    HOST_BUILD --> HOST_ARTIFACTS
    
    FW_SRC --> FW_SUBMODULES
    FW_SUBMODULES --> FW_MAKE
    FW_MAKE --> FW_ARTIFACTS
    
    FW_SRC --> CTAGS_FILES
    CTAGS_FILES --> CTAGS_BUILD
    CTAGS_BUILD --> INDEX_OUTPUT
```

Sources: [.github/workflows/build.yml:43-72](), [.github/workflows/build.yml:100-103](), [firmware/ctags.mk:12-48]()

## Development Tools and Code Navigation

The project provides comprehensive code indexing and navigation tools to help developers work with the codebase effectively. These tools generate multiple types of index files for different editors and IDEs.

### Code Indexing System

The firmware build system includes a sophisticated code indexing mechanism that generates multiple index formats:

- **ctags**: Traditional tag files for vim/emacs (`tags`, `TAGS`)
- **cscope**: Cross-reference database for code browsing (`cscope.out`, `cscope.in.out`, `cscope.po.out`)
- **mkid**: Fast identifier database (`ID`)

The indexing process is controlled by [firmware/ctags.mk:12-48]() and works by:

1. Generating a file list (`cscope.files`) that includes all source files and headers
2. Using absolute paths to ensure cross-platform compatibility
3. Processing source files from `$(SRC)` and `$(CPPSRC)` variables
4. Including headers from `$(CURDIR)` and `$(EXTRAINCDIRS)`
5. Generating multiple index formats simultaneously

### Git Configuration

The project maintains a comprehensive `.gitignore` file that excludes:

- Build artifacts: `*.o`, `*.so.*`, `*.bin`, `*.elf`, `*.dfu`
- Generated executables: `ubertooth-*` tools
- Index files: `tags`, `TAGS`, `cscope*`, `ID`
- Editor temporary files: `*.swp`, `.vscode`, `*.sublime-*`
- Build directories: `host/build/*`, `host/python/*/build/*`

Sources: [.gitignore:1-57](), [firmware/ctags.mk:40-48]()

## Continuous Integration Workflow

### Automated Build Matrix

The CI system tests all components across multiple platforms using a build matrix strategy:

```mermaid
graph TB
    subgraph "CI Trigger Events"
        PUSH_EVENT["Push Event"]
        PR_EVENT["Pull Request Event"]
        SCHEDULE_EVENT["Weekly Schedule<br/>(Monday 12:01)"]
    end
    
    subgraph "Build Jobs"
        HOST_JOB["Host Software Job<br/>(strategy: matrix)"]
        FIRMWARE_JOB["Firmware Job<br/>(strategy: matrix)"]
    end
    
    subgraph "Platform Matrix"
        MACOS["macos-latest<br/>(brew dependencies)"]
        UBUNTU["ubuntu-latest<br/>(apt dependencies)"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v2"]
        DEPS_INSTALL["Install Dependencies"]
        LIBBTBB_BUILD_CI["Build libbtbb"]
        HOST_BUILD_CI["Build Host Software"]
        FIRMWARE_BUILD_CI["Build Firmware"]
    end
    
    subgraph "Nightly Deployment"
        DEPLOY_SCRIPT["deploy-nightly.sh"]
        GITHUB_PAGES["GitHub Pages<br/>(ubertooth-nightly repo)"]
        INDEX_HTML["index.html<br/>(build artifacts list)"]
    end
    
    PUSH_EVENT --> HOST_JOB
    PR_EVENT --> HOST_JOB
    SCHEDULE_EVENT --> FIRMWARE_JOB
    
    HOST_JOB --> MACOS
    HOST_JOB --> UBUNTU
    FIRMWARE_JOB --> MACOS
    FIRMWARE_JOB --> UBUNTU
    
    MACOS --> CHECKOUT
    UBUNTU --> CHECKOUT
    CHECKOUT --> DEPS_INSTALL
    DEPS_INSTALL --> LIBBTBB_BUILD_CI
    LIBBTBB_BUILD_CI --> HOST_BUILD_CI
    LIBBTBB_BUILD_CI --> FIRMWARE_BUILD_CI
    
    FIRMWARE_BUILD_CI --> DEPLOY_SCRIPT
    DEPLOY_SCRIPT --> GITHUB_PAGES
    GITHUB_PAGES --> INDEX_HTML
```

The build configuration uses `fail-fast: false` to ensure that failures on one platform don't cancel builds on other platforms, providing comprehensive testing coverage.

Sources: [.github/workflows/build.yml:16-22](), [.github/workflows/build.yml:75-81](), [tools/deploy-nightly.sh:1-48]()

## Nightly Build Deployment

The project maintains an automated nightly build system that publishes build artifacts to GitHub Pages. The deployment process is handled by [tools/deploy-nightly.sh]() which:

1. Clones the `greatscottgadgets/ubertooth-nightly` repository
2. Copies build artifacts (`$BUILD_NAME.tar.xz`)
3. Generates an HTML index page listing available builds
4. Commits and pushes artifacts with build metadata

The deployment script creates download links for each commit's build artifacts and maintains a web interface for accessing nightly builds.

Sources: [tools/deploy-nightly.sh:6-48]()

## Contributing Guidelines

### Development Workflow

1. **Fork and Clone**: Fork the repository and clone your fork locally
2. **Branch**: Create a feature branch from `master`
3. **Develop**: Make changes using the provided development tools
4. **Build**: Ensure both host software and firmware build successfully
5. **Test**: Verify functionality across supported platforms
6. **Index**: Generate code indices using `make ctags` for navigation
7. **Submit**: Create a pull request with clear description

### Code Organization

The codebase follows a clear structure with separate build systems:
- Host software uses CMake with Release build type by default
- Firmware uses Make with ARM cross-compilation toolchain
- Dependencies are automatically managed by the CI system
- Code indexing tools are integrated into the firmware build system

### Quality Assurance

The CI system automatically:
- Tests builds on macOS and Ubuntu
- Verifies both host software and firmware compilation
- Ensures dependency resolution works correctly
- Validates changes don't break existing functionality

Sources: [.github/workflows/build.yml:11-12](), [firmware/ctags.mk:50-53]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [changelog](changelog)
- [host/cmake/set_release.cmake](host/cmake/set_release.cmake)
- [tools/RELEASENOTES](tools/RELEASENOTES)
- [tools/deploy-nightly.sh](tools/deploy-nightly.sh)
- [tools/ubertooth-release.sh](tools/ubertooth-release.sh)
- [tools/ubertooth-release.txt](tools/ubertooth-release.txt)

</details>



This document covers the process for creating and distributing Ubertooth releases, including version management, build automation, and artifact generation. It describes both stable releases and nightly builds, along with the tools and scripts that support the release workflow.

For information about building from source during development, see [Building from Source](#6.1). For general development workflow and contribution guidelines, see [Contributing and Development Workflow](#6.2).

## Release Types

The Ubertooth project maintains two types of releases:

### Stable Releases
Stable releases follow a date-based versioning scheme (e.g., `2020-12-R1`) and are created manually using the release script. These releases include:
- Complete firmware binaries for all supported configurations
- Host software source code with embedded version strings
- Release notes and documentation
- Checksums for verification

### Nightly Builds
Automated builds are generated through GitHub Actions CI/CD pipeline and deployed to a separate repository for testing and development purposes.

Sources: [README.md:8-11](), [tools/RELEASENOTES:1-5](), [tools/deploy-nightly.sh:1-48]()

## Version Management

### Version String Generation

The project uses a sophisticated version management system that automatically determines version strings based on the build context.

```mermaid
graph TB
    subgraph "Version Determination Flow"
        A["cmake configure"] --> B["set_release.cmake"]
        B --> C{"RELEASE_STRING defined?"}
        C -->|No| D["Check git repository"]
        C -->|Yes| E["Use provided version"]
        D --> F{"Git available?"}
        F -->|No| G["Use LATEST_RELEASE"]
        F -->|Yes| H["Get git commit hash"]
        H --> I["Check working directory"]
        I --> J{"Dirty files?"}
        J -->|Yes| K["git-{hash}*"]
        J -->|No| L["git-{hash}"]
        G --> M["2020-12-R1"]
        E --> N["Final version string"]
        K --> N
        L --> N
        M --> N
    end
```

The version management logic is implemented in [host/cmake/set_release.cmake:8-35]():
- If `RELEASE_STRING` is explicitly set via CMake, it uses that value
- If running in a git repository, it generates `git-{hash}` format with dirty flag (`*`) if uncommitted changes exist
- If no git repository is available, it falls back to `LATEST_RELEASE` value

Sources: [host/cmake/set_release.cmake:1-36]()

### Release Version Updates

For stable releases, version strings must be updated in multiple locations:
- `LATEST_RELEASE` variable in [host/cmake/set_release.cmake:9]()
- Release references in [README.md:8-11]()
- Firmware version in [firmware/common.mk]() via automated script substitution

Sources: [tools/ubertooth-release.txt:3](), [tools/ubertooth-release.sh:22-23]()

## Manual Release Process

### Pre-Release Steps

The manual process documented in [tools/ubertooth-release.txt:1-16]() requires:

1. **Version Configuration**: Set release string in `host/cmake/set_release.cmake`
2. **Documentation**: Write `RELEASENOTES.txt` with change summary
3. **README Updates**: Update version references in `README.md` (two locations)

### Release Script Execution

The primary release automation is handled by `ubertooth-release.sh`:

```mermaid
graph TD
    subgraph "Release Script Workflow"
        A["tools/ubertooth-release.sh"] --> B["Create release directory"]
        B --> C["git archive HEAD"]
        C --> D["Update version strings"]
        D --> E["Build documentation"]
        E --> F["Build firmware binaries"]
        F --> G["Build RX-only variants"]
        G --> H["Package artifacts"]
        H --> I["Generate checksums"]
        
        subgraph "Firmware Build Process"
            F1["Set BOARD=UBERTOOTH_ONE"]
            F2["make bluetooth_rxtx"]
            F3["make bootloader"]
            F4["make assembly_test"]
            F5["Copy .hex/.bin/.dfu files"]
        end
        
        subgraph "RX-Only Build"
            G1["Set DISABLE_TX=1"]
            G2["make bluetooth_rxtx"]
            G3["Copy as bluetooth_rx_only.*"]
        end
        
        F --> F1
        F1 --> F2
        F2 --> F3
        F3 --> F4
        F4 --> F5
        
        G --> G1
        G1 --> G2
        G2 --> G3
    end
```

The script performs these key operations:
- Creates a clean export of the repository using `git archive`
- Updates version strings in `firmware/common.mk` and `host/libubertooth/src/CMakeLists.txt`
- Builds all firmware variants including receive-only firmware
- Generates compressed archive with SHA256/SHA512 checksums

Sources: [tools/ubertooth-release.sh:1-75]()

### Build Artifacts

The release process generates the following artifacts in `ubertooth-one-firmware-bin/`:

| Firmware Type | Files Generated |
|---------------|----------------|
| Main Bluetooth | `bluetooth_rxtx.{hex,bin,dfu}` |
| Bootloader | `bootloader.{hex,bin}` |
| Assembly Test | `assembly_test.{hex,bin}` |
| RX-Only | `bluetooth_rx_only.{hex,bin,dfu}` |

The receive-only firmware is built with `DISABLE_TX=1` to create a compliance-friendly version for regions with transmission restrictions.

Sources: [tools/ubertooth-release.sh:34-55]()

## CI/CD Integration

### GitHub Actions Workflow

The automated build system uses GitHub Actions to build and test the project across multiple platforms:

```mermaid
graph LR
    subgraph "GitHub Actions Pipeline"
        A["Push/PR Trigger"] --> B["Host Build Job"]
        A --> C["Firmware Build Job"]
        
        subgraph "Host Build Matrix"
            B1["Ubuntu Latest"]
            B2["macOS Latest"]
        end
        
        subgraph "Firmware Build Matrix"
            C1["Ubuntu Latest"]
            C2["macOS Latest"]
        end
        
        B --> B1
        B --> B2
        C --> C1
        C --> C2
        
        subgraph "Host Build Steps"
            H1["Install libbtbb deps"]
            H2["Build libbtbb"]
            H3["Install libbtbb"]
            H4["Build ubertooth host"]
        end
        
        subgraph "Firmware Build Steps"
            F1["Install ARM toolchain"]
            F2["Build all firmware"]
        end
        
        B1 --> H1
        B2 --> H1
        C1 --> F1
        C2 --> F1
    end
```

The workflow is triggered by:
- Push events to any branch
- Pull request creation/updates
- Weekly schedule (Mondays at 12:01 UTC)

Sources: [.github/workflows/build.yml:1-105]()

### Nightly Build Deployment

The nightly build system automatically deploys successful builds to a separate GitHub repository:

```mermaid
graph TB
    subgraph "Nightly Deployment Process"
        A["Travis CI Build"] --> B["Generate Build Archive"]
        B --> C["Clone Nightly Repo"]
        C --> D["Copy Archive"]
        D --> E["Generate Index Page"]
        E --> F["Commit & Push"]
        
        subgraph "Index Generation"
            E1["Get Git Commits"]
            E2["Find Matching Archives"]
            E3["Generate HTML Links"]
        end
        
        E --> E1
        E1 --> E2
        E2 --> E3
    end
```

The deployment script [tools/deploy-nightly.sh:1-48]() creates a web-accessible index of available nightly builds, allowing users to download builds for specific commits.

Sources: [tools/deploy-nightly.sh:1-48]()

## Release Notes and Changelog

### Release Notes Format

Release notes follow a structured format documented in [tools/RELEASENOTES:1-47]():

- **Version Header**: Release version and compatibility requirements
- **Changes Section**: Major feature additions, bug fixes, and improvements
- **Support Section**: Build instructions and support resources

### Changelog Maintenance

The project maintains a comprehensive changelog in [changelog:1-121]() using Debian-style formatting:
- Each release entry includes version, urgency level, and timestamp
- Changes are categorized by type (features, bugfixes, API changes)
- USB API version bumps are explicitly documented for compatibility tracking

### USB API Versioning

The project uses USB API versioning to ensure compatibility between firmware and host software. Version mismatches trigger clear error messages directing users to update their firmware.

Sources: [tools/RELEASENOTES:28-36](), [changelog:1-121]()

## Distribution

### GitHub Releases

Completed releases are uploaded to GitHub with:
- Source code archive (`ubertooth-{version}.tar.xz`)
- Pre-compiled firmware binaries
- SHA256/SHA512 checksums for verification
- Release notes documenting changes

### Package Dependencies

Releases specify dependencies on companion libraries:
- `libbtbb` version compatibility requirements
- Build tool dependencies for compilation from source

The release process ensures synchronized releases with the `libbtbb` project to maintain API compatibility.

Sources: [README.md:8-14](), [tools/RELEASENOTES:3-5]()