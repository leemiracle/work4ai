<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 4 Host Software · fetched 2026-11-16 -->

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

