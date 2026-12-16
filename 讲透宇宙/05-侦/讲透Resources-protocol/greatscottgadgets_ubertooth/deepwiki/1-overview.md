<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 1 Overview · fetched 2026-11-16 -->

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

