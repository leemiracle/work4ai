<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [data/vid_pid_db.py](data/vid_pid_db.py)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [setup.py](setup.py)
- [umap2/dev/vendor_specific.py](umap2/dev/vendor_specific.py)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



Umap2 is a Python-based USB host security assessment tool developed by NCC Group and Cisco SAS team. It provides a framework for emulating USB devices, scanning USB hosts for device support, and fuzzing USB hosts to discover security vulnerabilities.

## Purpose and Functionality

Umap2 allows security researchers and testers to:

- Emulate various USB device types to test host behavior
- Scan hosts to determine what device types are supported
- Perform vendor-specific device detection
- Fuzz USB hosts to identify potential security issues using the Kitty fuzzing framework

For detailed installation instructions, see [Installation and Setup](#1.2).

Sources: [README.rst:1-29](), [setup.py:10-39]()

## System Architecture

### High-Level Architecture Diagram

```mermaid
graph TD
    User["User"] --- CommandLine["Command Line Tools"]
    
    subgraph "Core Components"
        USB["USB Core"]
        Devices["Device Implementations"]
        PHY["Physical Layers"]
        Apps["Applications"]
        Fuzzing["Fuzzing Engine"]
    end
    
    CommandLine --- Apps
    Apps --- USB
    Apps --- Devices
    Apps --- PHY
    Apps --- Fuzzing
    Devices --- USB
    Fuzzing --- USB
    
    PHY --- Host["USB Host"]
```

The system consists of five key components:

1. **USB Core**: Base classes that model USB concepts (devices, configurations, interfaces, endpoints)
2. **Device Implementations**: Concrete implementations of USB device types
3. **Physical Layer (PHY)**: Hardware interfaces connecting to USB hosts
4. **Applications**: Command-line tools for different testing scenarios
5. **Fuzzing Engine**: Integration with Kitty fuzzer for USB fuzzing

Sources: [README.rst:4-28](), [setup.py:19-37]()

## Core Components

### USB Device Hierarchy

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
    USBBaseActor <|-- USBConfiguration
    USBBaseActor <|-- USBInterface
    USBBaseActor <|-- USBEndpoint
    USBBaseActor <|-- USBClass
    USBBaseActor <|-- USBVendor
    
    USBDevice *-- USBConfiguration
    USBConfiguration *-- USBInterface
    USBInterface *-- USBEndpoint
    USBInterface -- USBClass
    USBInterface -- USBVendor
    
    class USBDevice {
        +configurations
        +handle_request()
        +connect()
        +disconnect()
        +run()
    }
    
    class USBConfiguration {
        +interfaces
        +get_descriptor()
    }
    
    class USBInterface {
        +endpoints
        +get_descriptor()
    }
    
    class USBEndpoint {
        +number
        +direction
        +transfer_type
        +get_descriptor()
    }
    
    class USBClass {
        +handle_request()
    }
    
    class USBVendor {
        +handle_request()
    }
    
    class USBBaseActor {
        +app
        +phy
    }
```

The core USB architecture follows the USB specification's hierarchical structure:

- `USBBaseActor`: Provides common functionality to all USB components
- `USBDevice`: Represents a USB device with one or more configurations
- `USBConfiguration`: Contains one or more interfaces
- `USBInterface`: Contains one or more endpoints and associated class/vendor handlers
- `USBEndpoint`: Represents a communication endpoint for data transfer
- `USBClass` and `USBVendor`: Handle class-specific and vendor-specific requests

Sources: [umap2/dev/vendor_specific.py:3-9]()

### Device Implementations

```mermaid
graph TD
    USBDevice["USBDevice"] --> CDC["USBCDCDevice"]
    USBDevice --> MassStorage["USBMassStorageDevice"]
    USBDevice --> Keyboard["USBKeyboardDevice"]
    USBDevice --> Hub["USBHubDevice"]
    USBDevice --> Audio["USBAudioDevice"]
    USBDevice --> Smartcard["USBSmartcardDevice"]
    USBDevice --> Billboard["USBBillboardDevice"]
    USBDevice --> MTP["USBMtpDevice"]
    USBDevice --> VendorSpecific["USBVendorSpecificDevice"]
    
    CDC --> ACM["USBCdcAcmDevice"]
    CDC --> DL["USBCdcDlDevice"]
```

Umap2 implements many USB device types, all inheriting from the base `USBDevice` class. The `USBVendorSpecificDevice` class allows for testing custom vendor and product IDs.

Sources: [umap2/dev/vendor_specific.py:118-229](), [README.rst:96-115]()

### Physical Layer Implementations

```mermaid
graph TD
    PhyInterface["PhyInterface"] --> Facedancer["FacedancerPhy"]
    PhyInterface --> Raspdancer["RaspdancerPhy"]
    PhyInterface --> GadgetFS["GadgetFsPhy"]
    
    Facedancer --> SerialComm["Serial Communication"]
    Raspdancer --> SPIComm["SPI Communication"]
    GadgetFS --> FileSystem["Linux File System"]
    
    SerialComm --> MAX342x["MAX342x Chip"]
    SPIComm --> MAX342x
    FileSystem --> LinuxKernel["Linux Kernel USB Gadget"]
    
    MAX342x --> USBHost["USB Host"]
    LinuxKernel --> USBHost
```

The physical layer provides hardware interface between emulated devices and actual USB hosts:

- **Facedancer**: The primary supported hardware, uses MAX342x chip via serial communication
- **Raspdancer**: For Raspberry Pi, using SPI communication
- **GadgetFS**: For Linux systems with USB gadget support (experimental)

The `RaspdancerPhy` implementation handles communication with the MAX342x chip through SPI on Raspberry Pi.

Sources: [README.rst:72-91](), [umap2/phy/raspdancer/raspdancer_phy.py:1-216](), [umap2/phy/raspdancer/raspdancer.py:1-35]()

## Command-line Tools and Applications

```mermaid
graph LR
    subgraph "Command Line Tools"
        emulate["umap2emulate"]
        scan["umap2scan"]
        vsscan["umap2vsscan"]
        fuzz["umap2fuzz"]
        stages["umap2stages"]
        kitty["umap2kitty"]
        list["umap2list"]
        detect["umap2detect"]
    end
    
    subgraph "Applications"
        Umap2App["Umap2App"] --> EmulateApp["Umap2EmulationApp"]
        Umap2App --> ScanApp["Umap2ScanApp"]
        Umap2App --> VSScanApp["Umap2VSScanApp"]
        Umap2App --> FuzzApp["Umap2FuzzApp"]
        Umap2App --> StagesApp["Umap2MakeStagesApp"]
        Umap2App --> ListApp["Umap2ListClassesApp"]
    end
    
    emulate --> EmulateApp
    scan --> ScanApp
    vsscan --> VSScanApp
    fuzz --> FuzzApp
    stages --> StagesApp
    list --> ListApp
```

Umap2 provides several command-line tools corresponding to specific application classes:

| Tool | Purpose |
|------|---------|
| `umap2emulate` | Emulates a USB device (built-in or custom) |
| `umap2scan` | Scans a host for supported USB device types |
| `umap2vsscan` | Scans for vendor-specific device support |
| `umap2fuzz` | Performs fuzzing of USB hosts |
| `umap2stages` | Generates fuzzing stages |
| `umap2kitty` | Runs the Kitty fuzzer with stages |
| `umap2list` | Lists available device classes |
| `umap2detect` | Detects host OS (not fully implemented) |

Sources: [README.rst:96-115](), [README.rst:117-125](), [README.rst:130-154](), [setup.py:26-36]()

## Fuzzing Architecture

```mermaid
graph TD
    stages["umap2stages"] --> StagesFile["Stages File"]
    StagesFile --> kitty["umap2kitty"]
    fuzz["umap2fuzz"] --> kitty
    
    kitty --> ClientFuzzer["Client Fuzzer"]
    ClientFuzzer --> GraphModel["Graph Model"]
    ClientFuzzer --> UmapController["Umap Controller"]
    ClientFuzzer --> WebInterface["Web Interface"]
    
    GraphModel --> Templates["Templates"]
    Templates --> AudioTmpl["Audio Templates"]
    Templates --> CDCTmpl["CDC Templates"]
    Templates --> KeyboardTmpl["Keyboard Templates"]
    Templates --> MassTmpl["Mass Storage Templates"]
    
    UmapController --> PHY["Physical Layer"]
    PHY --> USBHost["USB Host"]
```

Fuzzing with Umap2 consists of three steps:

1. **Stage Generation**: `umap2stages` determines the sequence of USB messages and saves to a stages file
2. **Fuzzer Setup**: `umap2kitty` runs the Kitty fuzzer with the stages file
3. **Device Emulation**: `umap2fuzz` emulates the device and interfaces with the fuzzer

The fuzzing process leverages the Kitty fuzzing framework to generate fuzzed USB messages, which are then sent to the host through the physical layer.

Sources: [README.rst:157-197]()

## Vendor-Specific Device Support

Umap2 has special support for scanning hosts for vendor-specific device drivers through the `umap2vsscan` tool. This tool can use a database of vendor/product IDs or scan a specific range of IDs.

The database in `data/vid_pid_db.py` contains numerous entries that map vendor/product IDs to known devices and their associated drivers.

Sources: [README.rst:130-154](), [data/vid_pid_db.py:1-304](), [umap2/dev/vendor_specific.py:118-229]()

## Hardware Requirements

Umap2 supports several hardware options:

- **Facedancer**: The primary supported hardware (recommended)
- **Raspdancer**: For Raspberry Pi implementation
- **GadgetFS**: Experimental support for Linux systems with USB gadget capabilities

Some device types have additional requirements:
- Mass Storage: Requires a disk image called `stick.img`
- MTP: Requires a folder/file called `mtp_fs` and the pymtpdevice package

Sources: [README.rst:72-91](), [README.rst:52-71]()

## Troubleshooting

Common issues with Umap2 include communication problems with the Facedancer hardware, which may manifest as "struct.error: unpack requires a string argument of length 4" errors. Possible solutions include updating firmware, resetting the device, checking USB connections, or inspecting hardware for issues.

Sources: [docs/troubleshooting.rst:1-36]()

---

