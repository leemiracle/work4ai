# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [umap2/apps/base.py](umap2/apps/base.py)
- [umap2/apps/list_classes.py](umap2/apps/list_classes.py)
- [umap2/core/usb_device.py](umap2/core/usb_device.py)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



## Purpose and Scope

This document provides a technical overview of Umap2's architecture, explaining how its components interact to enable USB device emulation, host scanning, and security testing capabilities. It focuses on the structural design rather than detailed implementation or usage instructions. For installation and setup information, refer to [Installation and Setup](#1.2).

## High-Level Architecture

Umap2 is organized as a layered architecture that enables modular development and flexibility in USB device emulation and testing.

```mermaid
graph TD
    User["User"] --> CommandLine["Command Line Tools"]
    
    subgraph "Application Layer"
        CommandLine --> CommandLineTools["umap2emulate, umap2scan, umap2fuzz, etc."]
        CommandLineTools --> AppClasses["Umap2App subclasses"]
    end
    
    subgraph "Device Layer"
        AppClasses --> DeviceImpl["Device Implementations"]
        DeviceImpl --> MassStorage["USBMassStorageDevice"]
        DeviceImpl --> Keyboard["USBKeyboardDevice"]
        DeviceImpl --> CDC["USBCDCDevice"]
        DeviceImpl --> OtherDevices["Other Devices"]
    end
    
    subgraph "Core USB Layer"
        DeviceImpl --> USBDevice["USBDevice"]
        USBDevice --> USBConfiguration["USBConfiguration"] 
        USBConfiguration --> USBInterface["USBInterface"]
        USBInterface --> USBEndpoint["USBEndpoint"]
        USBDevice & USBConfiguration & USBInterface & USBEndpoint --> USBBaseActor["USBBaseActor"]
    end
    
    subgraph "Physical Layer"
        USBBaseActor --> PHY["PhyInterface"]
        PHY --> Facedancer["Max342xPhy"]
        PHY --> Raspdancer["RaspdancerPhy"]
        PHY --> GadgetFs["GadgetFsPhy"]
        
        Facedancer & Raspdancer & GadgetFs --> Host["USB Host"]
    end
```

Sources: [umap2/apps/base.py:16-141](), [umap2/core/usb_device.py:12-104](), [README.rst:1-32]()

The architecture consists of four main layers:

1. **Application Layer**: Command-line tools and application classes
2. **Device Layer**: USB device implementations for various device types
3. **Core USB Layer**: Base classes that model USB protocol elements
4. **Physical Layer**: Hardware interfaces to connect to USB hosts

## Core Components

### USB Device Class Hierarchy

At the core of Umap2 is a class hierarchy that models USB protocol elements according to the USB specification. The `USBBaseActor` serves as the common parent class providing foundational functionality.

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
    USBBaseActor <|-- USBConfiguration
    USBBaseActor <|-- USBInterface
    USBBaseActor <|-- USBEndpoint
    USBBaseActor <|-- USBClass
    USBBaseActor <|-- USBVendor
    
    USBDevice *-- USBConfiguration : "contains"
    USBConfiguration *-- USBInterface : "contains"
    USBInterface *-- USBEndpoint : "contains"
    USBInterface -- USBClass : "uses"
    USBInterface -- USBVendor : "uses"
    
    class USBBaseActor {
        +app
        +phy
        +debug()
        +info()
        +warning()
        +error()
    }
    
    class USBDevice {
        +configurations
        +state
        +address
        +handle_request()
        +connect()
        +disconnect()
        +run()
        +get_descriptor()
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
```

Sources: [umap2/core/usb_device.py:12-552]()

The `USBDevice` class ([umap2/core/usb_device.py:12-144]()) is the main component for emulating USB devices and implements the following key functionality:

- Managing device state (detached, powered, address, configured)
- Handling standard USB control requests
- Managing device descriptors and configurations
- Processing incoming setup packets from the host

Each `USBDevice` contains one or more `USBConfiguration` objects, which in turn contain one or more `USBInterface` objects, each with one or more `USBEndpoint` objects. This hierarchical structure mirrors the USB specification and enables accurate emulation of various device types.

### Request Handling

A key aspect of the architecture is how USB requests are processed. When a USB request arrives from the host, it's handled through a chain of responsibility:

```mermaid
flowchart TD
    Setup["Setup Packet from Host"] --> HandleRequest["USBDevice.handle_request()"]
    HandleRequest --> ParseRequest["Parse USBDeviceRequest"]
    ParseRequest --> DetermineType{"Determine Request Type"}
    
    DetermineType -->|"Standard"| RecipientLookup["Find Recipient by Index"]
    DetermineType -->|"Class"| ClassHandler["Use usb_class Handler"]
    DetermineType -->|"Vendor"| VendorHandler["Use usb_vendor Handler"]
    
    RecipientLookup --> FindHandler["Find Request Handler"]
    ClassHandler --> FindHandler
    VendorHandler --> FindHandler
    
    FindHandler --> ExecuteHandler["Execute Handler Method"]
    ExecuteHandler --> SendResponse["Send Response to Host"]
```

Sources: [umap2/core/usb_device.py:196-253]()

Request handling is implemented in the `handle_request` method ([umap2/core/usb_device.py:196-253]()), which:

1. Parses the raw setup packet into a `USBDeviceRequest` object
2. Determines the request type (standard, class, vendor)
3. Identifies the appropriate recipient (device, interface, endpoint)
4. Finds the handler method for the specific request
5. Executes the handler and sends the response

This flexible request handling system enables accurate emulation of various USB device behaviors.

### Physical Layer Implementations

The physical layer bridges the emulated USB device with the actual USB host hardware. Umap2 supports multiple physical interfaces through the `PhyInterface` class:

```mermaid
graph TD
    PhyInterface["PhyInterface (Abstract)"] --> Facedancer["Max342xPhy"]
    PhyInterface --> Raspdancer["RaspdancerPhy"]
    PhyInterface --> GadgetFS["GadgetFsPhy"]
    
    Facedancer --> SerialComm["Serial Communication"]
    Raspdancer --> SPIComm["SPI Communication"]
    GadgetFS --> FileSystem["Linux File System"]
    
    SerialComm & SPIComm --> MAX342x["MAX342x Chip"]
    FileSystem --> LinuxKernel["Linux Kernel USB Gadget"]
    
    MAX342x & LinuxKernel --> USBHost["USB Host"]
```

Sources: [umap2/apps/base.py:59-82](), [umap2/phy/raspdancer/raspdancer_phy.py:64-215](), [umap2/phy/raspdancer/raspdancer.py:12-34]()

The physical layer implementations include:

1. **Facedancer PHY (`Max342xPhy`)**: Uses the MAX342x USB controller chip via serial communication
2. **Raspdancer PHY (`RaspdancerPhy`)**: Uses the MAX342x chip on a Raspberry Pi via SPI
3. **GadgetFS PHY (`GadgetFsPhy`)**: Uses the Linux USB Gadget subsystem

Each implementation provides methods to:
- Connect and disconnect from the USB host
- Send and receive USB packets
- Handle USB interrupts and events

The appropriate PHY is loaded by the application based on user configuration:

```python
def load_phy(self, phy_string):
    phy_type = phy_string.split(':')[0]
    if phy_type == 'fd':  # Facedancer
        phy = Max342xPhy(self, s)
    elif phy_type == 'rd':  # Raspdancer
        phy = RaspdancerPhy(self)
    elif phy_type == 'gadgetfs':  # GadgetFS
        phy = GadgetFsPhy(self)
```

Source: [umap2/apps/base.py:59-82]()

### Application Framework

The application layer provides the user interface and coordinates the operation of the other components. All Umap2 applications inherit from the `Umap2App` base class:

```mermaid
graph TD
    Umap2App["Umap2App"] --> EmulateApp["Umap2EmulationApp"]
    Umap2App --> ScanApp["Umap2ScanApp"] 
    Umap2App --> VSScanApp["Umap2VSScanApp"]
    Umap2App --> FuzzApp["Umap2FuzzApp"]
    Umap2App --> StagesApp["Umap2MakeStagesApp"]
    Umap2App --> ListApp["Umap2ListClassesApp"]
    
    EmulateApp --> Emulate["umap2emulate"]
    ScanApp --> Scan["umap2scan"]
    VSScanApp --> VSScan["umap2vsscan"]
    FuzzApp --> Fuzz["umap2fuzz"]
    StagesApp --> Stages["umap2stages"]
    ListApp --> List["umap2list"]
```

Sources: [umap2/apps/base.py:16-147](), [umap2/apps/list_classes.py:14-35](), [README.rst:10-14]()

The `Umap2App` base class ([umap2/apps/base.py:16-147]()) provides:

- Command-line argument parsing
- Physical layer loading
- Device implementation loading
- Logging and verbosity control

Specific applications extend this base class to implement different functionalities:

| Application | Purpose |
|-------------|---------|
| `umap2emulate` | Emulate USB devices |
| `umap2scan` | Scan hosts for supported USB device types |
| `umap2vsscan` | Scan for vendor-specific device support |
| `umap2fuzz` | Perform fuzzing of USB hosts |
| `umap2stages` | Generate fuzzing stages |
| `umap2list` | List available device implementations |

## Data Flow

The following diagram illustrates the data flow during a typical USB device emulation session:

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "Umap2App"
    participant Device as "USBDevice"
    participant PHY as "PhyInterface"
    participant Host as "USB Host"
    
    User->>App: Start emulation
    App->>PHY: load_phy()
    App->>Device: load_device()
    App->>Device: connect()
    Device->>PHY: connect()
    PHY->>Host: USB Connect
    
    loop Device Running
        Host->>PHY: Setup Packet
        PHY->>Device: handle_request()
        Device->>Device: Process Request
        Device->>PHY: send_on_endpoint()
        PHY->>Host: USB Response
    end
    
    User->>App: Terminate
    App->>Device: disconnect()
    Device->>PHY: disconnect()
    PHY->>Host: USB Disconnect
```

Sources: [umap2/core/usb_device.py:133-144](), [umap2/core/usb_device.py:196-253]()

The operational flow consists of:

1. **Initialization**: The application loads the physical interface and device implementation
2. **Connection**: The device connects to the host through the physical interface
3. **Enumeration**: The host sends setup packets to discover the device capabilities
4. **Operation**: The device responds to host requests and exchanges data
5. **Termination**: The device disconnects from the host when the application ends

## Implementation of Device Types

Umap2 implements various USB device types by extending the base USB device classes:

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
    
    CDC --> ACM["USBCdcAcmDevice"]
    CDC --> DL["USBCdcDlDevice"]
```

Sources: [umap2/apps/base.py:23-36](), [README.rst:96-115]()

Each device implementation:
- Defines device descriptors (vendor ID, product ID, etc.)
- Creates the appropriate configuration, interfaces, and endpoints
- Implements device-specific request handlers
- Provides device-specific functionality

The available device implementations can be listed using the `umap2list` command, which is implemented in [umap2/apps/list_classes.py:14-35]().

## Summary

Umap2's architecture provides a flexible framework for USB device emulation and security testing. Its key features include:

1. **Modularity**: Separate layers for applications, device implementations, core USB components, and physical interfaces
2. **Extensibility**: Easy addition of new device types and physical interfaces
3. **Fidelity**: Accurate emulation of USB protocol elements according to the USB specification
4. **Versatility**: Support for multiple testing scenarios (emulation, scanning, fuzzing)

This architecture enables security researchers to effectively test USB host implementations for vulnerabilities and compatibility issues.

Sources: [README.rst:1-32](), [umap2/apps/base.py:16-141](), [umap2/core/usb_device.py:12-552]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [data/vid_pid_db.py](data/vid_pid_db.py)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [gadget/README.rst](gadget/README.rst)
- [gadget/inode.c-v4.4.9](gadget/inode.c-v4.4.9)
- [gadget/inode.c-v4.6_and_up](gadget/inode.c-v4.6_and_up)
- [gadget/start_gadgetfs_RaspiZeroW.sh](gadget/start_gadgetfs_RaspiZeroW.sh)
- [setup.py](setup.py)
- [umap2/dev/vendor_specific.py](umap2/dev/vendor_specific.py)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



This document guides you through installing Umap2, setting up the required hardware, and configuring the necessary environment to begin using the USB host security assessment tool. For information about using Umap2 after installation, see [Applications and Command-line Tools](#5).

## Prerequisites

Before installing Umap2, ensure you have the following:

- Python 2.x or 3.x environment
- Access to one of the supported hardware interfaces (Facedancer, Raspdancer, or a Linux system with GadgetFS)
- Appropriate USB cables to connect your hardware
- Administrative/root permissions (especially needed for GadgetFS)

## Installation Process

```mermaid
flowchart TD
    A["Install Umap2"] --> B["Choose Hardware Interface"]
    B --> C1["Facedancer Setup"]
    B --> C2["Raspdancer Setup"]
    B --> C3["GadgetFS Setup"]
    C1 --> D["Configure Device-Specific Requirements"]
    C2 --> D
    C3 --> D
    D --> E1["Mass Storage"]
    D --> E2["MTP"]
    D --> E3["Other Devices"]
    E1 --> F["Testing Setup"]
    E2 --> F
    E3 --> F
```

Sources: [README.rst:35-45](), [setup.py:9-39]()

### Basic Installation

Since Umap2 is in an early alpha stage, it is not yet available from PyPI. Install directly from GitHub using pip:

```bash
pip install git+https://github.com/nccgroup/umap2.git#egg=umap2
```

This command installs the Umap2 package and all its required dependencies, making the command-line tools available in your system.

Sources: [README.rst:35-45]()

### Python Compatibility

Umap2 is compatible with both Python 2 and Python 3 for most functionality. However, the fuzzing script (`umap2kitty`) runs only on Python 2 due to dependencies.

Sources: [README.rst:46-51]()

## Dependencies

### Required Dependencies

Umap2 automatically installs the following dependencies during installation:

| Dependency | Purpose |
|------------|---------|
| docopt | Command-line interface parsing |
| kittyfuzzer (≥0.6.9) | Fuzzing engine |
| pyserial | Serial communication for Facedancer |
| six | Python 2/3 compatibility utilities |

Sources: [setup.py:19-24]()

### Optional Dependencies

Some device emulations require additional setup:

#### Mass Storage Device

To emulate a Mass Storage device, you need to create a disk image file:
- Create a file named `stick.img` in your working directory

#### MTP Device

To emulate an MTP (Media Transfer Protocol) device:
1. Create a folder/file named `mtp_fs` in your working directory
2. Install the pymtpdevice package (not on PyPI):
   ```bash
   pip install git+https://github.com/BinyaminSharet/Mtp.git
   ```

Sources: [README.rst:52-71]()

## Hardware Setup

Umap2 supports multiple hardware interfaces for connecting emulated USB devices to the host under test. Choose one based on your needs and available hardware.

```mermaid
graph TD
    subgraph "Hardware Interfaces"
        F["Facedancer"] --- MAX342x{"MAX342x Chip"}
        R["Raspdancer"] --- RPi["Raspberry Pi<br>Hardware"]
        G["GadgetFS"] --- Linux["Linux System with<br>USB OTG Support"]
    end
    
    subgraph "Physical Connection"
        MAX342x --- USB["USB Connection"]
        RPi --- USB
        Linux --- USB
    end
    
    USB --- Host["USB Host<br>Under Test"]
    
    classDiagram["Key Components"]
    classDiagram --- F
    classDiagram --- R
    classDiagram --- G
```

Sources: [README.rst:72-91](), [gadget/README.rst:1-97]()

### Facedancer

The Facedancer is the recommended and best-supported hardware for Umap2. It's a hardware board based on the MAX3420/MAX3421 USB controller chip that connects to your computer via USB-serial.

Setup steps:
1. Connect the Facedancer to your computer using a USB cable
2. Note the serial port identifier (e.g., `/dev/ttyUSB0` on Linux, `COM3` on Windows)
3. Use this identifier when running Umap2 commands with the `-P fd:/dev/ttyUSB0` parameter

If you experience connectivity issues, you might need to update the Facedancer firmware as described in the troubleshooting section.

Sources: [README.rst:72-77](), [docs/troubleshooting.rst:1-35]()

### Raspdancer

The Raspdancer is a variant of the Facedancer designed for the Raspberry Pi. It uses the GPIO and SPI interfaces of the Raspberry Pi to communicate with the MAX342x chip.

Setup steps:
1. Connect the Raspdancer hardware to your Raspberry Pi's GPIO pins
2. Install the required SPI-Py and GPIO Python libraries:
   ```bash
   pip install spi
   pip install RPi.GPIO
   ```
3. Use the Raspdancer interface when running Umap2 commands with the `-P rd` parameter

Sources: [README.rst:78-79](), [umap2/phy/raspdancer/raspdancer.py:1-35](), [umap2/phy/raspdancer/raspdancer_phy.py:1-216]()

### GadgetFS

GadgetFS is a Linux kernel module that allows userspace programs to implement USB gadgets. This option doesn't require additional hardware beyond a Linux system with USB OTG (On-The-Go) support.

#### GadgetFS Support Status

| Hardware | Status | Notes |
|----------|--------|-------|
| BeagleBone Black | Supported | Requires Linux kernel 4.4.9+ with patched gadgetfs driver |
| Raspberry Pi Zero W | Supported | Requires Linux kernel 4.12.0-rc3+ with no patches needed |
| Other devices with USB OTG | Potentially supported | With kernel 4.12.0+ |

#### GadgetFS Setup Steps

1. Install Umap2:
   ```bash
   pip install -e /path/to/umap2
   ```

2. Patch and build the gadgetfs kernel module:
   ```bash
   cd /path/to/umap2/gadgetfs
   # Choose the appropriate patch version
   cp inode.c-v4.6_and_up inode.c  # or inode.c-v4.4.9 depending on kernel
   make modules
   cp gadgetfs.ko /root/
   ```

3. For Raspberry Pi Zero W:
   - Add `enable_uart=1` and `dtoverlay=dwc2` to `/boot/config.txt`
   - Add `modules-load=dwc2` after the rootwait string in `/boot/cmdline.txt`

4. Load the gadgetfs module:
   ```bash
   # General case
   /path/to/umap2/gadget/start_gadgetfs.sh
   # For Raspberry Pi Zero W
   /path/to/umap2/gadget/start_gadgetfs_RaspiZeroW.sh
   ```

5. Run Umap2 with the gadgetfs physical layer:
   ```bash
   umap2emulate -P gadgetfs -C mass_storage
   ```

Sources: [gadget/README.rst:1-97](), [gadget/start_gadgetfs_RaspiZeroW.sh:1-6](), [gadget/inode.c-v4.6_and_up:1-2024](), [gadget/inode.c-v4.4.9:1-2085]()

## Verifying Installation

After installation, you can verify that everything is properly set up by:

1. Checking that Umap2 command-line tools are available:
   ```bash
   umap2list
   ```
   This should display the list of available device classes.

2. Testing a basic device emulation (replace `/dev/ttyUSB0` with your actual device path):
   ```bash
   umap2emulate -P fd:/dev/ttyUSB0 -C keyboard
   ```
   This will attempt to emulate a USB keyboard device.

## Command-Line Tools Overview

The installation provides the following command-line tools:

| Command | Purpose |
|---------|---------|
| umap2detect | Detect USB host OS (not fully implemented yet) |
| umap2emulate | Emulate a USB device |
| umap2fuzz | Perform USB host fuzzing |
| umap2list | List available device classes |
| umap2kitty | Run the Kitty fuzzer with stages |
| umap2scan | Scan host for device support |
| umap2vsscan | Scan for vendor-specific device support |
| umap2stages | Generate fuzzing stages |

Sources: [setup.py:26-36](), [README.rst:93-198]()

## Troubleshooting

### Facedancer Communication Issues

If you encounter communication problems with the Facedancer (often manifesting as "struct.error: unpack requires a string argument of length 4, line 39 in facedancer.py"), try the following:

1. **Update Facedancer Firmware**: Download and install the latest firmware as described at http://int3.cc/blogs/news/8217777-flashing-the-facedancer21

2. **Reset USB Connections**: Unplug and reconnect all USB cables on both sides of the Facedancer.

3. **Try Different USB Ports/Cables**: Sometimes USB connection quality issues can cause problems.

4. **Check Hardware Connections**: If you assembled the Facedancer yourself, check for loose connections or shorts.

Sources: [docs/troubleshooting.rst:1-35]()

### GadgetFS Issues

If you experience problems with the GadgetFS implementation:

1. **Ensure Kernel Compatibility**: Verify you're using a supported kernel version.

2. **Check Module Loading**: Make sure the gadgetfs module is loaded correctly:
   ```bash
   lsmod | grep gadgetfs
   ```

3. **Verify Mount Point**: Ensure `/dev/gadget` is mounted correctly:
   ```bash
   mount | grep gadgetfs
   ```

4. **Run as Root**: GadgetFS operations require root privileges.

Sources: [gadget/README.rst:1-97]()

## Next Steps

After successfully installing and setting up Umap2, you can proceed to:

1. [Device Emulation](#5.1) - Learn how to emulate different USB devices
2. [Host Scanning](#5.2) - Discover what USB devices your host supports
3. [Fuzzing Architecture](#6) - Set up and run fuzzing tests against USB hosts

---

# Page: Core USB Components

# Core USB Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_base.py](umap2/core/usb_base.py)
- [umap2/core/usb_device.py](umap2/core/usb_device.py)

</details>



This page describes the core USB components that form the foundation of Umap2's USB device emulation capabilities. These components implement the USB specification's hierarchical structure and handle the complex interactions required for successful USB device emulation. For information about specific device implementations built on top of these core components, see [Device Implementations](#3).

## Core USB Architecture Overview

The core USB components in Umap2 are designed to mirror the structure defined in the USB specification. All components inherit from a common base class and work together to handle USB requests and emulate device behavior.

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
    USBBaseActor <|-- USBConfiguration
    USBBaseActor <|-- USBInterface
    USBBaseActor <|-- USBEndpoint
    USBBaseActor <|-- USBClass
    USBBaseActor <|-- USBVendor
    
    class USBBaseActor {
        +app
        +phy
        +session_data
        +send_on_endpoint()
        +usb_function_supported()
        +get_mutation()
        +logging methods()
    }
    
    class USBDevice {
        +configurations[]
        +descriptors{}
        +endpoints{}
        +state
        +connect()
        +disconnect()
        +run()
        +handle_request()
    }
    
    class USBConfiguration {
        +interfaces[]
        +get_descriptor()
    }
    
    class USBInterface {
        +endpoints[]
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
```

Sources: [umap2/core/usb_base.py:10-104](), [umap2/core/usb_device.py:12-101]()

## USB Base Actor

The `USBBaseActor` class provides common functionality for all USB components. It serves as the foundation for the entire USB emulation system.

### Key Features

- Provides access to the physical layer (`phy`) and application (`app`)
- Implements logging functionality for all components
- Manages session data for fuzzing
- Facilitates communication with endpoints

```mermaid
flowchart TB
    subgraph "USB Component Hierarchy"
        USBBaseActor["USBBaseActor
        - Base class for all USB components
        - Provides common functionality"]
        
        USBBaseActor --> USBDevice["USBDevice
        - Top-level USB device representation
        - Manages configurations"]
        
        USBBaseActor --> USBConfiguration["USBConfiguration
        - Represents device configuration
        - Contains interfaces"]
        
        USBBaseActor --> USBInterface["USBInterface
        - Represents functionality grouping
        - Contains endpoints"]
        
        USBBaseActor --> USBEndpoint["USBEndpoint
        - Data transfer point
        - Handles communication"]
        
        USBBaseActor --> USBClass["USBClass
        - Handles class-specific requests
        - Implements device class behavior"]
        
        USBBaseActor --> USBVendor["USBVendor
        - Handles vendor-specific requests
        - Implements custom functionality"]
    end
```

Sources: [umap2/core/usb_base.py:10-104]()

### Key Methods

| Method | Purpose |
|--------|---------|
| `send_on_endpoint(ep, data)` | Sends data on a specified endpoint |
| `get_mutation(stage, data)` | Retrieves mutation for fuzzing stage |
| `usb_function_supported(reason)` | Marks current USB function as supported by host |
| `get_session_data(stage)` | Provides session data for fuzzing |
| `add_string_with_id(str_id, s)` | Adds string to string dictionary |
| `get_string_by_id(str_id)` | Retrieves string by ID |

Sources: [umap2/core/usb_base.py:25-82]()

## USB Device

The `USBDevice` class is the top-level component in the USB device hierarchy. It represents the entire USB device and manages device-level properties and behaviors.

### Key Attributes

- Device descriptors (class, subclass, protocol, etc.)
- Configurations list
- Endpoint mapping
- Device state tracking
- Request handlers

```mermaid
classDiagram
    class USBDevice {
        +configurations[]
        +descriptors{}
        +endpoints{}
        +strings[]
        +usb_class
        +usb_vendor
        +state
        +address
        +connect()
        +disconnect()
        +run()
        +handle_request()
        +get_descriptor()
    }
    
    USBDevice *-- USBConfiguration : contains
    USBDevice -- USBClass : references
    USBDevice -- USBVendor : references
    
    class USBDeviceRequest {
        +request_type
        +request
        +value
        +index
        +length
        +data
        +get_direction()
        +get_type()
        +get_recipient()
    }
```

Sources: [umap2/core/usb_device.py:12-101](), [umap2/core/usb_device.py:480-551]()

### Request Handling

The `USBDevice` class processes USB requests from the host and routes them to the appropriate handlers. It maintains a mapping of request types to handler methods:

```mermaid
flowchart LR
    Host["USB Host"] -->|"USB Request"| Device["USBDevice"]
    
    Device -->|"Standard request"| StandardHandler["Standard Request Handler"]
    Device -->|"Class request"| ClassHandler["Class Request Handler (USBClass)"]
    Device -->|"Vendor request"| VendorHandler["Vendor Request Handler (USBVendor)"]
    
    StandardHandler -->|"Device recipient"| DeviceHandler["Device Handler"]
    StandardHandler -->|"Interface recipient"| InterfaceHandler["Interface Handler"]
    StandardHandler -->|"Endpoint recipient"| EndpointHandler["Endpoint Handler"]
```

Sources: [umap2/core/usb_device.py:196-254]()

The request handlers are initialized in the `setup_request_handlers` method, mapping request codes to handler methods:

| Request Type | Handler Method |
|--------------|----------------|
| GET_STATUS (0x0) | `handle_get_status_request` |
| CLEAR_FEATURE (0x1) | `handle_clear_feature_request` |
| SET_FEATURE (0x3) | `handle_set_feature_request` |
| SET_ADDRESS (0x5) | `handle_set_address_request` |
| GET_DESCRIPTOR (0x6) | `handle_get_descriptor_request` |
| SET_DESCRIPTOR (0x7) | `handle_set_descriptor_request` |
| GET_CONFIGURATION (0x8) | `handle_get_configuration_request` |
| SET_CONFIGURATION (0x9) | `handle_set_configuration_request` |
| GET_INTERFACE (0xA) | `handle_get_interface_request` |
| SET_INTERFACE (0xB) | `handle_set_interface_request` |
| SYNCH_FRAME (0xC) | `handle_synch_frame_request` |

Sources: [umap2/core/usb_device.py:116-131]()

## USB Device Request

The `USBDeviceRequest` class represents USB setup request packets and provides methods for parsing and accessing request data.

### Structure

- `request_type`: Specifies direction, type, and recipient
- `request`: Specifies the request code
- `value`, `index`, `length`: Request parameters
- `data`: Additional data for the request

### Helper Methods

- `get_direction()`: Returns the direction bit (0=OUT, 1=IN)
- `get_type()`: Returns the request type (standard, class, vendor)
- `get_recipient()`: Returns the recipient (device, interface, endpoint, other)

Sources: [umap2/core/usb_device.py:480-551]()

## USB Composition Structure

The USB standard defines a hierarchical structure where a device contains configurations, which contain interfaces, which contain endpoints. Umap2 implements this structure through composition relationships between its core classes.

```mermaid
flowchart TD
    USBDevice["USBDevice
    - Top-level container
    - Device descriptors"] --> USBConfiguration["USBConfiguration
    - Configuration descriptors
    - Function grouping"]
    
    USBConfiguration --> USBInterface["USBInterface
    - Interface descriptors
    - Functional grouping"]
    
    USBInterface --> USBEndpoint["USBEndpoint
    - Endpoint descriptors
    - Data transfer channels"]
    
    USBInterface --> USBClass["USBClass
    - Class-specific behavior
    - e.g., Mass Storage, HID"]
    
    USBInterface --> USBVendor["USBVendor
    - Vendor-specific behavior
    - Custom commands"]
```

Each component in this structure is responsible for:

1. Generating its own descriptor
2. Handling requests directed to it
3. Managing its child components

Sources: [umap2/core/usb_device.py:12-101]()

## Usage and Interaction

The core USB components interact with the rest of the Umap2 system through:

1. The `phy` (physical layer), which provides the hardware interface
2. The `app` (application), which controls the emulation process

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant PHY as "Physical Layer (phy)"
    participant Device as "USBDevice"
    participant Config as "USBConfiguration"
    participant Interface as "USBInterface"
    participant Class as "USBClass"
    
    Host->>PHY: USB Request
    PHY->>Device: handle_request(req)
    
    alt Standard Request
        Device->>Device: Process standard request
    else Class Request
        Device->>Class: handle_request(req)
    else Interface Request
        Device->>Interface: handle_request(req)
    end
    
    Device->>PHY: send_on_endpoint(0, response)
    PHY->>Host: USB Response
```

Sources: [umap2/core/usb_device.py:196-254](), [umap2/core/usb_base.py:33-40]()

## Conclusion

The core USB components in Umap2 form the foundation for USB device emulation. By implementing the hierarchical structure defined in the USB specification and providing robust request handling, these components enable the creation of diverse USB device emulations for security testing and research.

For more information on specific device implementations built on these core components, refer to [Device Implementations](#3). For details on how these components are used in USB host scanning and fuzzing, see [Applications and Command-line Tools](#5) and [Fuzzing Architecture](#6).

---

# Page: USB Device

# USB Device

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_device.py](umap2/core/usb_device.py)

</details>



The USB Device component is the foundational building block for all device emulation in Umap2. This document covers the implementation of the `USBDevice` class, which serves as the base class for all specific USB device types in the framework. It handles core USB protocol functionality including device initialization, request processing, descriptor management, and state transitions.

For information about specific device implementations that inherit from this base class, see [Device Implementations](#3).

## Class Overview

The `USBDevice` class inherits from `USBBaseActor` and implements the standard behavior of USB devices according to the USB specification. It manages device descriptors, configurations, interfaces, and endpoints, and handles standard USB requests from the host.

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
    USBDevice *-- USBConfiguration
    USBDevice *-- USBClass
    USBDevice *-- USBVendor
    USBDevice o-- BOS
    
    class USBBaseActor {
        +app
        +phy
    }
    
    class USBDevice {
        +configurations[]
        +descriptors{}
        +state
        +address
        +connect()
        +disconnect()
        +run()
        +handle_request()
        +get_descriptor()
    }
    
    class USBConfiguration {
        +interfaces[]
        +get_descriptor()
    }
    
    class USBClass {
        +handle_request()
    }
    
    class USBVendor {
        +handle_request()
    }
    
    class BOS {
        +get_descriptor()
    }
```

Sources: [umap2/core/usb_device.py:12-101]()

## Device Initialization

The `USBDevice` constructor requires several parameters that define the device's characteristics:

| Parameter | Description |
|-----------|-------------|
| `device_class` | USB device class code |
| `device_subclass` | Subclass code for the device |
| `protocol_rel_num` | Protocol release number |
| `max_packet_size_ep0` | Maximum packet size for endpoint 0 |
| `vendor_id` | USB vendor ID (VID) |
| `product_id` | USB product ID (PID) |
| `device_rev` | Device revision number |
| `manufacturer_string` | Name of the manufacturer |
| `product_string` | Name of the product |
| `serial_number_string` | Serial number |
| `configurations` | List of USB configurations |
| `descriptors` | Dictionary of custom descriptor handlers |
| `usb_class` | Handler for class-specific requests |
| `usb_vendor` | Handler for vendor-specific requests |
| `bos` | Binary Object Store for USB 3.0+ |

During initialization, the device:
1. Assigns string IDs to its strings
2. Sets up default descriptor handlers
3. Links configurations to the device
4. Sets up request handlers for standard USB requests
5. Sets initial state to `detached`

Sources: [umap2/core/usb_device.py:15-104]()

## Device States and Lifecycle

USB devices follow a specific state machine as defined in the USB specification:

```mermaid
stateDiagram-v2
    Detached --> Powered: connect()
    Powered --> Default: Reset
    Default --> Address: SET_ADDRESS
    Address --> Configured: SET_CONFIGURATION
    Configured --> Address: SET_CONFIGURATION(0)
    Address --> Default: Reset
    Default --> Powered: Power off
    Powered --> Detached: disconnect()
```

The `USBDevice` class manages these state transitions through methods such as:

- `connect()`: Connects the device to the physical layer and sets state to `powered`
- `disconnect()`: Disconnects from the physical layer and sets state back to `detached`
- `handle_set_address_request()`: Sets the device address and changes state to `address`
- `handle_set_configuration_request()`: Sets the active configuration and changes state to `configured`

Sources: [umap2/core/usb_device.py:133-144](), [umap2/core/usb_device.py:302-307](), [umap2/core/usb_device.py:428-448]()

## Request Handling

The core functionality of `USBDevice` is processing USB requests from the host. This happens in the `handle_request()` method:

```mermaid
flowchart TD
    Start["handle_request(buf)"] --> ParseRequest["Create USBDeviceRequest from buffer"]
    ParseRequest --> DetermineType["Determine request type and recipient"]
    DetermineType --> DecideHandler{"What is the request type?"}
    DecideHandler -->|Standard| GetRecipient["Get recipient based on index"]
    DecideHandler -->|Class| UseClassHandler["Use USB class handler"]
    DecideHandler -->|Vendor| UseVendorHandler["Use USB vendor handler"]
    GetRecipient --> FindStandardHandler["Find handler in recipient's request_handlers"]
    UseClassHandler --> CallHandler["Call appropriate handler method"]
    UseVendorHandler --> CallHandler
    FindStandardHandler --> CallHandler
    CallHandler --> End["End"]
```

For standard requests, the handler is selected based on the request number (e.g., GET_STATUS, SET_ADDRESS, GET_DESCRIPTOR) and the recipient (device, interface, or endpoint). For class-specific and vendor-specific requests, the request is forwarded to the appropriate handler object.

Sources: [umap2/core/usb_device.py:196-253](), [umap2/core/usb_device.py:116-131]()

## Standard Request Handlers

The `USBDevice` class implements handlers for all standard USB requests:

| Request | Handler Method | Description |
|---------|---------------|-------------|
| GET_STATUS | `handle_get_status_request` | Returns device status |
| CLEAR_FEATURE | `handle_clear_feature_request` | Clears a feature |
| SET_FEATURE | `handle_set_feature_request` | Sets a feature |
| SET_ADDRESS | `handle_set_address_request` | Sets device address |
| GET_DESCRIPTOR | `handle_get_descriptor_request` | Returns device descriptors |
| SET_DESCRIPTOR | `handle_set_descriptor_request` | Sets device descriptors |
| GET_CONFIGURATION | `handle_get_configuration_request` | Returns current configuration |
| SET_CONFIGURATION | `handle_set_configuration_request` | Sets device configuration |
| GET_INTERFACE | `handle_get_interface_request` | Returns interface setting |
| SET_INTERFACE | `handle_set_interface_request` | Sets interface setting |
| SYNCH_FRAME | `handle_synch_frame_request` | Synchronizes frame |

These handlers implement the behavior specified in the USB 2.0 specification.

Sources: [umap2/core/usb_device.py:284-477]()

## Descriptor Management

The `USBDevice` provides several types of descriptors in response to GET_DESCRIPTOR requests:

```mermaid
flowchart TD
    GetDescReq["handle_get_descriptor_request"] --> ExtractInfo["Extract descriptor type and index"]
    ExtractInfo --> LookupHandler["Lookup descriptor handler"]
    LookupHandler --> CallHandler{"Is handler callable?"}
    CallHandler -->|Yes| CallFunction["Call handler function with index"]
    CallHandler -->|No| UseValue["Use static descriptor value"]
    CallFunction --> SendResponse["Send response on endpoint 0"]
    UseValue --> SendResponse
```

Key descriptor types include:

1. **Device Descriptor**: Contains basic device information
2. **Configuration Descriptor**: Describes device configurations
3. **String Descriptor**: Provides human-readable strings
4. **Device Qualifier Descriptor**: Used for dual-speed devices
5. **BOS Descriptor**: Binary Object Store for USB 3.0+

The descriptors are managed through the `descriptors` dictionary, which maps descriptor types to either static values or handler functions.

Sources: [umap2/core/usb_device.py:64-73](), [umap2/core/usb_device.py:311-330](), [umap2/core/usb_device.py:149-194]()

## Data Handling

The `USBDevice` class handles data received on endpoints through the `handle_data_available` and `handle_buffer_available` methods:

```mermaid
flowchart LR
    DataAvailable["handle_data_available(ep_num, data)"] --> CheckState{"Is state configured?"}
    CheckState -->|Yes| CheckEndpoint{"Is endpoint registered?"}
    CheckState -->|No| End["End"]
    CheckEndpoint -->|Yes| CallHandler["Call endpoint handler with data"]
    CheckEndpoint -->|No| End
    
    BufferAvailable["handle_buffer_available(ep_num)"] --> CheckState2{"Is state configured?"}
    CheckState2 -->|Yes| CheckEndpoint2{"Is endpoint registered?"}
    CheckState2 -->|No| End2["End"]
    CheckEndpoint2 -->|Yes| CallHandler2["Call endpoint handler"]
    CheckEndpoint2 -->|No| End2
```

When a configuration is selected, all endpoints from all interfaces are collected in the `endpoints` dictionary, allowing data to be routed to the appropriate handler.

Sources: [umap2/core/usb_device.py:262-278](), [umap2/core/usb_device.py:442-445]()

## USBDeviceRequest

The `USBDeviceRequest` class parses and encapsulates USB setup requests:

```mermaid
classDiagram
    class USBDeviceRequest {
        +request_type
        +request
        +value
        +index
        +length
        +data
        +get_direction()
        +get_type()
        +get_recipient()
        +get_index()
    }
```

Setup requests are parsed according to the USB specification, extracting fields like request type, request number, value, index, and length. The class provides helper methods to extract specific information from the request type field.

Sources: [umap2/core/usb_device.py:480-551]()

## Integration with Other Components

The USB Device component integrates with several other parts of the Umap2 system:

1. **Physical Layer (PHY)**: Communicates with the USB host through methods like `connect()`, `disconnect()`, `send_on_endpoint()`, and `stall_ep0()`
2. **Configurations**: Manages one or more configuration objects that define the device's capabilities
3. **USB Class Handler**: Processes class-specific requests
4. **USB Vendor Handler**: Processes vendor-specific requests
5. **Fuzzing Engine**: Supports request fuzzing through the `@mutable` decorator on descriptor methods

When a specific device type is implemented, it extends the `USBDevice` class and customizes its behavior by providing specific configurations, endpoints, and request handlers.

Sources: [umap2/core/usb_device.py:12-101](), [umap2/core/usb_device.py:133-144](), [umap2/core/usb_device.py:196-253]()

---

# Page: USB Configuration

# USB Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_configuration.py](umap2/core/usb_configuration.py)

</details>



## Purpose and Scope

This document details the `USBConfiguration` class within the Umap2 framework, explaining its role in USB device emulation, internal structure, and how it interacts with other components. The `USBConfiguration` class represents a single USB configuration as defined in the USB standard and serves as a container for USB interfaces. For information about the interfaces contained within a configuration, see [USB Interface](#2.3).

## Overview

In the USB standard, a configuration is a functional state of a device that defines power requirements and feature sets. A USB device can have multiple configurations, though most devices implement only one. Each configuration contains one or more interfaces which represent different functions of the device.

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
    USBBaseActor <|-- USBConfiguration
    USBBaseActor <|-- USBInterface
    
    USBDevice "1" *-- "1..n" USBConfiguration: contains
    USBConfiguration "1" *-- "1..n" USBInterface: contains
    
    class USBBaseActor {
        +app
        +phy
    }
    
    class USBDevice {
        +configurations
        +handle_request()
    }
    
    class USBConfiguration {
        +_index
        +_string
        +interfaces
        +_attributes
        +_max_power
        +get_descriptor()
    }
    
    class USBInterface {
        +endpoints
        +usb_class
        +usb_vendor
        +get_descriptor()
    }
```

Sources: [umap2/core/usb_configuration.py](). Diagram shows the relationship between USB Configuration and other core USB components.

## USBConfiguration Class Implementation

The `USBConfiguration` class is implemented in [umap2/core/usb_configuration.py]() and inherits from `USBBaseActor`. It is designed to represent a single USB configuration and is not typically meant to be subclassed.

### Class Attributes

The class defines configuration attributes that can be combined using bitwise OR operations:

```
ATTR_BASE = 0x80            # Base attribute required by USB spec
ATTR_SELF_POWERED = 0xC0    # Device is self-powered (ATTR_BASE | 0x40)
ATTR_REMOTE_WAKEUP = 0xA0   # Device supports remote wakeup (ATTR_BASE | 0x20)
```

Sources: [umap2/core/usb_configuration.py:16-20]()

### Initialization Parameters

The constructor accepts several parameters that define the configuration's properties:

```mermaid
classDiagram
    class USBConfiguration {
        +__init__(app, phy, index, string, interfaces, attributes, max_power)
        +_index: int
        +_string: str
        +_string_index: int
        +interfaces: list
        +_attributes: int
        +_max_power: int
        +_device: USBDevice
        +usb_class: USBClass
        +usb_vendor: USBVendor
    }
```

These parameters include:
- `app`: Umap2 application instance
- `phy`: Physical connection layer
- `index`: Configuration index (starting from 1)
- `string`: Human-readable configuration string
- `interfaces`: List of interface objects
- `attributes`: Configuration attributes (default: ATTR_SELF_POWERED)
- `max_power`: Maximum power consumption in 2mA units (default: 0x32, which equals 100mA)

Sources: [umap2/core/usb_configuration.py:22-27](), [umap2/core/usb_configuration.py:37-46]()

### Key Methods

The `USBConfiguration` class provides several important methods for USB device emulation:

1. **set_device(device)**: Associates the configuration with a USB device
2. **set_string_index(string_index)**: Sets the string descriptor index
3. **get_string()**: Returns the configuration string
4. **get_string_by_id(str_id)**: Retrieves a string by its ID, searching through interfaces if necessary
5. **get_descriptor(usb_type, valid)**: Generates the configuration descriptor
6. **get_other_speed_descriptor(usb_type, valid)**: Generates the other speed configuration descriptor

The `get_descriptor` method is particularly important as it provides the configuration descriptor requested during USB enumeration.

Sources: [umap2/core/usb_configuration.py:55-142]()

## Descriptor Generation

The `get_descriptor` method constructs a configuration descriptor according to the USB specification. This method:

1. Collects descriptors from all contained interfaces
2. Prepends a configuration descriptor header
3. Returns the complete binary descriptor

```mermaid
graph TD
    A["get_descriptor()"] --> B["Collect interface descriptors"]
    B --> C["Create configuration header"]
    C --> D["Combine header and interface descriptors"]
    D --> E["Return complete descriptor"]
    
    subgraph "Configuration Descriptor Structure"
        F["bLength (1 byte)"] --> G["bDescriptorType (1 byte)"]
        G --> H["wTotalLength (2 bytes)"]
        H --> I["bNumInterfaces (1 byte)"]
        I --> J["bConfigurationValue (1 byte)"]
        J --> K["iConfiguration (1 byte)"]
        K --> L["bmAttributes (1 byte)"]
        L --> M["bMaxPower (1 byte)"]
        M --> N["Interface Descriptors..."]
    end
```

The descriptor follows this structure:
- `bLength`: Always 9 bytes for the configuration header
- `bDescriptorType`: Set to 2 (Configuration)
- `wTotalLength`: Total length including all interface descriptors
- `bNumInterfaces`: Number of interfaces in this configuration
- `bConfigurationValue`: Configuration index
- `iConfiguration`: String descriptor index
- `bmAttributes`: Configuration attributes (self-powered, remote wakeup)
- `bMaxPower`: Maximum power consumption in 2mA units

Sources: [umap2/core/usb_configuration.py:86-113]()

## Integration with Other Components

The `USBConfiguration` class interacts with several other components:

1. **USBDevice**: A device contains one or more configurations
2. **USBInterface**: A configuration contains one or more interfaces
3. **USBClass/USBVendor**: A configuration can access class/vendor handlers from its interfaces

During initialization, the configuration iterates through its interfaces, setting itself as their parent configuration and collecting references to class and vendor handlers for easier access.

```mermaid
sequenceDiagram
    participant D as "USBDevice"
    participant C as "USBConfiguration"
    participant I as "USBInterface"
    
    D->>C: "Creates with interfaces"
    C->>I: "set_configuration(self)"
    C->>I: "Access usb_class/usb_vendor"
    D->>C: "set_device(device)"
    D->>C: "set_string_index(index)"
    D->>C: "get_descriptor()"
    C->>I: "get_descriptor()"
    C->>D: "Return complete descriptor"
```

Sources: [umap2/core/usb_configuration.py:47-53](), [umap2/core/usb_configuration.py:96-97]()

## Usage Example

When implementing a USB device in Umap2, the configuration is typically set up in the device's constructor:

```python
# Example of configuration setup in a device
interfaces = [
    USBInterface(app, phy, 0, 0, 0, 0, [endpoint1, endpoint2], 'Interface'),
    USBInterface(app, phy, 1, 0, 0, 0, [endpoint3], 'Interface')
]
configuration = USBConfiguration(
    app, phy, 1, 'Config', interfaces, 
    attributes=USBConfiguration.ATTR_SELF_POWERED,
    max_power=0x32
)
self.configurations = [configuration]
configuration.set_device(self)
```

This creates a configuration with two interfaces, sets it as self-powered with 100mA maximum power consumption, and associates it with the device.

## Conclusion

The `USBConfiguration` class is a fundamental component in Umap2's USB device emulation framework. It represents a USB configuration, manages a collection of interfaces, and generates configuration descriptors according to the USB specification. By understanding this class, you can effectively implement and customize USB device emulations for security testing.

---

# Page: USB Interface

# USB Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_cs_endpoint.py](umap2/core/usb_cs_endpoint.py)
- [umap2/core/usb_cs_interface.py](umap2/core/usb_cs_interface.py)
- [umap2/core/usb_interface.py](umap2/core/usb_interface.py)

</details>



## Purpose and Scope

This document describes the `USBInterface` class and related components in the umap2 framework. USB interfaces are fundamental building blocks in the USB protocol hierarchy, sitting between configurations and endpoints. The interface class in umap2 provides functionality for representing USB interfaces, handling interface-specific requests, and generating interface descriptors. For information about USB endpoints that belong to interfaces, see [USB Endpoint](#2.4). For details about USB configurations that contain interfaces, see [USB Configuration](#2.2).

## Interface Class Overview

The `USBInterface` class serves as a representation of a USB interface according to the USB specification. In the USB protocol, interfaces are functional groupings that represent a feature or capability of a device. Each interface can have multiple endpoints and belongs to a specific class which defines its behavior.

```mermaid
classDiagram
    USBBaseActor <|-- USBInterface
    USBInterface *-- "0..*" USBEndpoint: contains
    USBInterface *-- "0..*" USBCSInterface: contains
    USBInterface --> "0..1" USBClass: uses
    USBInterface --> "0..1" USBVendor: uses
    USBConfiguration o-- "1..*" USBInterface: contains
    
    class USBBaseActor {
        +app
        +phy
    }
    
    class USBInterface {
        +number: int
        +alternate: int
        +iclass: int
        +subclass: int
        +protocol: int
        +string_index: int
        +endpoints: list
        +descriptors: dict
        +cs_interfaces: list
        +usb_class: USBClass
        +usb_vendor: USBVendor
        +get_descriptor()
        +handle_get_descriptor_request()
        +handle_set_interface_request()
    }
    
    class USBEndpoint {
        +interface: USBInterface
    }
    
    class USBCSInterface {
        +cs_config: bytes
        +get_descriptor()
    }
    
    class USBClass {
        +interface: USBInterface
    }
    
    class USBVendor {
        +interface: USBInterface
    }
```

Sources: [umap2/core/usb_interface.py:12-71](umap2/core/usb_interface.py:12-71), [umap2/core/usb_cs_interface.py:9-22](umap2/core/usb_cs_interface.py:9-22)

## Interface Implementation Details

### Initialization

The `USBInterface` class is initialized with parameters defining its characteristics according to the USB specification:

| Parameter | Description |
|-----------|-------------|
| `interface_number` | Interface number within the configuration |
| `interface_alternate` | Alternate setting for the interface |
| `interface_class` | Interface class code (e.g., HID, Mass Storage) |
| `interface_subclass` | Interface subclass code |
| `interface_protocol` | Interface protocol code |
| `interface_string_index` | Index of string descriptor for this interface |
| `endpoints` | List of associated endpoints |
| `descriptors` | Dictionary of descriptor handlers |
| `cs_interfaces` | List of class-specific interfaces |
| `usb_class` | USB class implementation |
| `usb_vendor` | USB vendor implementation |

During initialization, the interface establishes bidirectional relationships with its endpoints, class, and vendor implementations.

Sources: [umap2/core/usb_interface.py:15-70](umap2/core/usb_interface.py:15-70)

### Interface Descriptor Generation

USB interfaces must provide a descriptor to the host when requested, following the USB 2.0 specification (Table 9-12). The `get_descriptor` method generates this descriptor:

```mermaid
flowchart TB
    GetDesc["get_descriptor()"]
    --> PackInterface["Pack interface descriptor fields:
    - bLength
    - bDescriptorType
    - bInterfaceNumber
    - bAlternateSetting
    - bNumEndpoints
    - bInterfaceClass
    - bInterfaceSubClass
    - bInterfaceProtocol
    - iInterface"]
    --> ClassDesc["Add class-specific descriptors"]
    --> CSInterfaceDesc["Add CS interface descriptors"]
    --> EndpointDesc["Add endpoint descriptors"]
    --> Return["Return complete descriptor"]
```

The interface descriptor includes:
- Basic interface information (number, alternate setting, class, subclass, protocol)
- Class-specific descriptors for the interface class
- Class-specific interface descriptors
- Descriptors for all endpoints

Sources: [umap2/core/usb_interface.py:100-135](umap2/core/usb_interface.py:100-135)

### USB Request Handling

The `USBInterface` class handles the following USB control requests:

1. **GET_DESCRIPTOR (0x06)**: Retrieves descriptors for the interface
2. **SET_INTERFACE (0x0B)**: Selects an alternate setting for the interface

The request handling logic follows the USB 2.0 specification:

```mermaid
flowchart TD
    Request["USB Request"]
    -->|"0x06"| GetDesc["handle_get_descriptor_request()"]
    -->|"Extract descriptor type, index, etc."| FindDesc["Find descriptor handler"]
    -->|"Call handler if callable"| SendDesc["Send descriptor to host"]
    
    Request -->|"0x0B"| SetInterface["handle_set_interface_request()"]
    -->|"Stall EP0 (not implemented)"| Stall["Stall endpoint 0"]
    
    Request -->|"Unknown"| Default["default_handler()"]
    -->|"Send empty response"| EmptyResp["Send empty response to host"]
```

Sources: [umap2/core/usb_interface.py:76-98](umap2/core/usb_interface.py:76-98)

## Class-Specific Interfaces

Some USB device classes require class-specific interfaces to provide additional descriptors and handle specialized requests. The `USBCSInterface` class serves this purpose:

| Feature | Description |
|---------|-------------|
| Purpose | Provides class-specific functionality for specialized USB interfaces |
| Initialization | Takes a class-specific configuration (`cs_config`) containing raw data for the CS descriptor |
| Descriptors | Generates class-specific interface descriptors with descriptor type 0x24 |
| Request Handling | Handles GET_DESCRIPTOR and SET_INTERFACE requests specifically for the CS interface |

Class-specific interfaces are added to a `USBInterface` instance via the `cs_interfaces` parameter during initialization.

Sources: [umap2/core/usb_cs_interface.py:9-64](umap2/core/usb_cs_interface.py:9-64)

## Interface in the USB Hierarchy

Within the USB device hierarchy, interfaces play a central role:

```mermaid
flowchart TD
    Device["USBDevice"]
    Config["USBConfiguration"]
    Interface["USBInterface"]
    Endpoint["USBEndpoint"]
    Class["USBClass"]
    CSInterface["USBCSInterface"]
    
    Device -->|"contains"| Config
    Config -->|"contains"| Interface
    Interface -->|"contains"| Endpoint
    Interface -->|"contains"| CSInterface
    Interface -->|"uses"| Class
    
    subgraph "Request Flow"
        direction TB
        HostReq["Host Request"] -->|"1. Device receives"| DeviceReq["Device processes"]
        DeviceReq -->|"2. May delegate to"| ConfigReq["Configuration processes"]
        ConfigReq -->|"3. May delegate to"| InterfaceReq["Interface processes"]
        InterfaceReq -->|"4. May delegate to"| ClassReq["Class processes"]
    end
```

An interface serves as the connection point between:

1. The USB configuration that contains it
2. The endpoints that implement data transfer
3. The class implementation that provides specific functionality
4. Class-specific interfaces that provide additional descriptors and handlers

The interface typically:
- Delegates class-specific requests to the associated class implementation
- Provides its descriptor when requested
- Serves as a container for endpoints that perform actual data transfers

Sources: [umap2/core/usb_interface.py:12-135](umap2/core/usb_interface.py:12-135)

## Integration with Fuzzing

The `USBInterface` class integrates with the umap2 fuzzing framework through the `@mutable` decorator on the `get_descriptor` method. This decorator marks the interface descriptor as a potential fuzzing target, allowing the fuzzing engine to manipulate the descriptor data during testing.

```
@mutable('interface_descriptor')
def get_descriptor(self, usb_type='fullspeed', valid=False):
    ...
```

This enables testing of how USB hosts respond to malformed interface descriptors.

Sources: [umap2/core/usb_interface.py:101-102](umap2/core/usb_interface.py:101-102)

## Usage Example

When implementing a USB device in umap2, interfaces are typically created in the device class constructor and added to a configuration. Here's a simplified example of how interfaces are used:

1. Create endpoints for the interface
2. Create class implementation for interface functionality
3. Create the interface with endpoints and class implementation
4. Add the interface to a configuration
5. Add the configuration to the device

The interface will then handle its specific responsibilities during device emulation.

Sources: [umap2/core/usb_interface.py:12-136](umap2/core/usb_interface.py:12-136)

---

# Page: USB Endpoint

# USB Endpoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_endpoint.py](umap2/core/usb_endpoint.py)

</details>



## Introduction

The USB Endpoint component is a fundamental part of the USB protocol implementation in Umap2. In USB architecture, endpoints are the termination points for communication flows between a host and a device. They act as sources or sinks of data and are essential for all data transfers in USB communications.

This page documents the implementation of USB endpoints in Umap2, focusing on the `USBEndpoint` class and its role in emulating various types of USB endpoints for security testing.

For information about how endpoints relate to interfaces, see [USB Interface](#2.3). For details on class-specific endpoint implementations, see [Device Implementations](#3).

Sources: [umap2/core/usb_endpoint.py:1-4]()

## USB Endpoint in USB Architecture

Endpoints are fundamental components in the USB device hierarchy. Each endpoint has a specific direction, transfer type, and other characteristics that define how data flows between the host and device.

```mermaid
graph TD
    USBDevice["USBDevice"] --> USBConfiguration["USBConfiguration"]
    USBConfiguration --> USBInterface["USBInterface"]
    USBInterface --> Endpoint1["USBEndpoint
    number: 0
    direction: control
    transfer_type: control"]
    
    USBInterface --> Endpoint2["USBEndpoint
    number: 1
    direction: out
    transfer_type: bulk"]
    
    USBInterface --> Endpoint3["USBEndpoint
    number: 2
    direction: in
    transfer_type: bulk"]
    
    USBInterface --> EndpointN["USBEndpoint
    number: n
    direction: in/out
    transfer_type: interrupt/isochronous"]
```

Sources: [umap2/core/usb_endpoint.py:9-27]()

## USBEndpoint Class Structure

The `USBEndpoint` class inherits from `USBBaseActor` and implements the functionality required for different types of USB endpoints. It provides methods for handling standard USB requests and generating endpoint descriptors.

```mermaid
classDiagram
    USBBaseActor <|-- USBEndpoint
    USBEndpoint : +number
    USBEndpoint : +direction
    USBEndpoint : +transfer_type
    USBEndpoint : +sync_type
    USBEndpoint : +usage_type
    USBEndpoint : +max_packet_size
    USBEndpoint : +interval
    USBEndpoint : +handler
    USBEndpoint : +address
    USBEndpoint : +get_descriptor()
    USBEndpoint : +send(data)
    USBEndpoint : +handle_get_status(req)
    USBEndpoint : +handle_clear_feature_request(req)
    USBEndpoint : +default_handler(req)
```

Sources: [umap2/core/usb_endpoint.py:9-27](), [umap2/core/usb_endpoint.py:67-81](), [umap2/core/usb_endpoint.py:83-113]()

## Endpoint Types and Constants

The `USBEndpoint` class defines several constants that correspond to USB specification requirements:

### Direction Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `direction_out` | 0x00 | Host to device (OUT) |
| `direction_in` | 0x01 | Device to host (IN) |

### Transfer Type Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `transfer_type_control` | 0x00 | Used for device configuration and control |
| `transfer_type_isochronous` | 0x01 | Used for time-dependent data like audio or video |
| `transfer_type_bulk` | 0x02 | Used for large amounts of data with error checking |
| `transfer_type_interrupt` | 0x03 | Used for small, time-sensitive data |

### Synchronization Type Constants (for Isochronous Endpoints)

| Constant | Value | Description |
|----------|-------|-------------|
| `sync_type_none` | 0x00 | No synchronization |
| `sync_type_async` | 0x01 | Asynchronous |
| `sync_type_adaptive` | 0x02 | Adaptive |
| `sync_type_synchronous` | 0x03 | Synchronous |

### Usage Type Constants (for Isochronous Endpoints)

| Constant | Value | Description |
|----------|-------|-------------|
| `usage_type_data` | 0x00 | Data endpoint |
| `usage_type_feedback` | 0x01 | Feedback endpoint |
| `usage_type_implicit_feedback` | 0x02 | Implicit feedback endpoint |

Sources: [umap2/core/usb_endpoint.py:11-26]()

## Creating and Using Endpoints

### Initialization

The `USBEndpoint` constructor takes several parameters that define the endpoint's behavior:

```python
endpoint = USBEndpoint(
    app, phy, number, direction, transfer_type, sync_type,
    usage_type, max_packet_size, interval, handler,
    cs_endpoints=None, usb_class=None, usb_vendor=None
)
```

Key parameters include:
- `number`: The endpoint number (0-15)
- `direction`: Direction of data flow (IN or OUT)
- `transfer_type`: Type of data transfer
- `max_packet_size`: Maximum size of a packet in bytes
- `handler`: Function to handle data sent to or received from the endpoint

The endpoint address is calculated from the endpoint number and direction: `address = (number & 0x0f) | (direction << 7)`

Sources: [umap2/core/usb_endpoint.py:28-65]()

### Sending Data

The `send` method allows an endpoint to transmit data to the host:

```python
def send(self, data):
    self.phy.send_on_endpoint(self.number, data)
```

This method uses the physical layer (`phy`) to send data through the endpoint.

Sources: [umap2/core/usb_endpoint.py:83-84]()

## Endpoint Descriptor

The `get_descriptor` method generates the USB endpoint descriptor according to the USB specification. This descriptor is part of the device configuration information that is provided to the host during enumeration.

```mermaid
graph TD
    Descriptor["Endpoint Descriptor"] --> bLength["bLength: 7 bytes"]
    Descriptor --> bDescriptorType["bDescriptorType: 5 (Endpoint)"]
    Descriptor --> bEndpointAddress["bEndpointAddress: number & direction"]
    Descriptor --> bmAttributes["bmAttributes: transfer, sync, usage types"]
    Descriptor --> wMaxPacketSize["wMaxPacketSize: max packet size"]
    Descriptor --> bInterval["bInterval: polling interval"]
    Descriptor --> CSEndpoints["Class-Specific Endpoints (optional)"]
```

The method is decorated with `@mutable('endpoint_descriptor')`, which makes the descriptor available for fuzzing through Umap2's fuzzing engine.

Sources: [umap2/core/usb_endpoint.py:87-108]()

## Request Handling

USB endpoints must respond to standard requests from the host. The `USBEndpoint` class implements handlers for common endpoint requests:

| Request | Handler | Description |
|---------|---------|-------------|
| `GET_STATUS` | `handle_get_status` | Returns the endpoint status |
| `CLEAR_FEATURE` | `handle_clear_feature_request` | Clears a feature on the endpoint |
| Unknown | `default_handler` | Handles unknown requests with empty response |

Sources: [umap2/core/usb_endpoint.py:67-81]()

## Integration with USB Interface

Endpoints are associated with a specific interface through the `interface` attribute. When an interface is configured, it adds the endpoint to its list and provides the interface reference to the endpoint.

Key integration points:
- The endpoint has a reference to its parent interface
- The endpoint can access class and vendor handlers through the interface
- The endpoint descriptor is included in the interface's configuration data

Sources: [umap2/core/usb_endpoint.py:61-63]()

## Endpoint Operation for Different Transfer Types

### Control Transfers

Control transfers use bidirectional communication and are primarily handled through endpoint 0. These are used for device configuration and standard requests.

### Bulk Transfers

Bulk transfers are used for large data transfers where reliability is important but timing is not critical. Bulk endpoints are commonly used in mass storage devices.

### Interrupt Transfers

Interrupt transfers provide guaranteed polling at a specified interval, making them suitable for time-sensitive but small data transfers. HID devices typically use interrupt endpoints.

### Isochronous Transfers

Isochronous transfers provide guaranteed bandwidth with potentially lossy delivery, making them ideal for audio and video streaming where occasional data loss is acceptable.

Sources: [umap2/core/usb_endpoint.py:14-17]()

## Summary

The `USBEndpoint` class in Umap2 provides a complete implementation of USB endpoints, supporting all transfer types defined in the USB specification. Endpoints serve as the fundamental communication channels between the emulated device and the USB host, allowing Umap2 to accurately emulate various USB device behaviors for security testing purposes.

---

# Page: USB Class and Vendor

# USB Class and Vendor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/core/usb_class.py](umap2/core/usb_class.py)
- [umap2/core/usb_vendor.py](umap2/core/usb_vendor.py)

</details>



This document describes the `USBClass` and `USBVendor` classes, which form essential components in the umap2 USB device emulation framework. These classes provide the foundation for handling class-specific and vendor-specific USB requests during device emulation.

## Purpose and Scope

The `USBClass` and `USBVendor` classes handle specialized USB control requests that are directed at interfaces and endpoints, enabling proper emulation of standard USB device classes and vendor-specific functionality. This is a critical part of the USB protocol implementation in umap2.

This document covers:
- Role and position in the USB architecture
- Class and vendor request handling mechanisms
- Standard USB class codes
- Implementation and extension patterns

For information about the USB interfaces that utilize these classes, see [USB Interface](#2.3). For details on implementing specific device types, see [Device Implementations](#3).

## Architecture Overview

### Class Hierarchy

Both `USBClass` and `USBVendor` inherit from `USBBaseActor` and operate within a USB interface context:

```mermaid
classDiagram
    USBBaseActor <|-- USBClass
    USBBaseActor <|-- USBVendor
    USBInterface --> USBClass : uses
    USBInterface --> USBVendor : uses
    
    class USBBaseActor {
        +app
        +phy
        +usb_function_supported()
    }
    
    class USBClass {
        +name = "Class"
        +device
        +interface
        +endpoint
        +setup_request_handlers()
        +setup_local_handlers()
        +_global_handler(req)
        +default_handler(req)
    }
    
    class USBVendor {
        +name = "DeviceVendor"
        +device
        +interface
        +endpoint
        +setup_local_handlers()
        +default_handler(req)
    }
    
    class USBInterface {
        +usb_class
        +usb_vendor
        +handle_request()
    }
```

Sources: [umap2/core/usb_class.py:1-10](), [umap2/core/usb_vendor.py:1-9]()

### Position in USB Stack

The `USBClass` and `USBVendor` components operate within the broader USB device structure:

```mermaid
graph TD
    Device["USBDevice"] --> Configuration["USBConfiguration"]
    Configuration --> Interface["USBInterface"]
    Interface --> Endpoint["USBEndpoint"]
    Interface --> Class["USBClass"]
    Interface --> Vendor["USBVendor"]
    
    Class --> HandlersC["Class Request Handlers"]
    Vendor --> HandlersV["Vendor Request Handlers"]
    
    Host["USB Host"] -- "Class-specific Request" --> Class
    Host -- "Vendor-specific Request" --> Vendor
    Class -- "Response" --> Host
    Vendor -- "Response" --> Host
```

Sources: [umap2/core/usb_class.py:34-44](), [umap2/core/usb_vendor.py:14-24]()

## USB Class

The `USBClass` serves as a base class for implementing standard USB device classes like HID, Mass Storage, CDC, etc. It provides a framework for handling class-specific control requests.

### Standard USB Class Codes

The `USBClass` defines constants for all standard USB device classes according to the USB specification:

| Constant | Value | Description |
|----------|-------|-------------|
| Unspecified | 0x00 | Unspecified device class |
| Audio | 0x01 | Audio devices |
| CDC | 0x02 | Communications Device Class |
| HID | 0x03 | Human Interface Device |
| PID | 0x05 | Physical Interface Device |
| Image | 0x06 | Still Imaging devices |
| Printer | 0x07 | Printers |
| MassStorage | 0x08 | Mass Storage devices |
| Hub | 0x09 | USB Hubs |
| CDCData | 0x0a | CDC Data |
| SmartCard | 0x0b | Smart Card devices |
| ContentSecurity | 0x0d | Content Security devices |
| Video | 0x0e | Video devices |
| PHDC | 0x0f | Personal Healthcare Device Class |
| AudioVideo | 0x10 | Audio/Video devices |
| Billboard | 0x11 | Billboard devices |
| DiagnosticDevice | 0xdc | Diagnostic devices |
| WirelessController | 0xe0 | Wireless controllers |
| Miscellaneous | 0xed | Miscellaneous devices |
| ApplicationSpecific | 0xfe | Application-specific |
| VendorSpecific | 0xff | Vendor-specific |

Sources: [umap2/core/usb_class.py:12-32]()

### Request Handling Mechanism

The class defines a request handling system that routes USB control requests to appropriate handlers:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Phy as "Physical Layer"
    participant Device as "USB Device"
    participant Interface as "USB Interface"
    participant Class as "USBClass"
    
    Host->>Phy: Send Class-Specific Request
    Phy->>Device: Forward Request
    Device->>Interface: Delegate to Interface
    Interface->>Class: Process Class Request
    Class->>Class: Find handler in local_handlers
    Class->>Class: Execute handler
    Class->>Phy: Send response (if any)
    Phy->>Host: Return Response
```

The flow of request handling:

1. Upon initialization, the class sets up request handlers via `setup_request_handlers()`
2. This method creates a mapping from request codes to the `_global_handler` method
3. When a request arrives, `_global_handler` looks up the appropriate handler in `local_handlers`
4. The handler processes the request and returns a response if needed
5. The response is sent back to the host via the physical layer

Sources: [umap2/core/usb_class.py:45-62]()

### Implementation Pattern

Device-specific classes inherit from `USBClass` and override `setup_local_handlers()` to define request handlers:

```mermaid
classDiagram
    USBClass <|-- HIDClass
    USBClass <|-- MassStorageClass
    USBClass <|-- CDCClass
    
    class USBClass {
        +setup_local_handlers()
        +_global_handler(req)
    }
    
    class HIDClass {
        +setup_local_handlers()
        +GET_REPORT: 0x01
        +SET_REPORT: 0x09
        +handle_get_report(req)
        +handle_set_report(req)
    }
    
    class MassStorageClass {
        +setup_local_handlers()
        +MASS_STORAGE_RESET: 0xFF
        +GET_MAX_LUN: 0xFE
        +handle_mass_storage_reset(req)
        +handle_get_max_lun(req)
    }
    
    class CDCClass {
        +setup_local_handlers()
        +SET_LINE_CODING: 0x20
        +GET_LINE_CODING: 0x21
        +handle_set_line_coding(req)
        +handle_get_line_coding(req)
    }
```

The implementation pattern involves:
1. Subclassing `USBClass`
2. Defining constants for class-specific request codes
3. Overriding `setup_local_handlers()` to map request codes to handler methods
4. Implementing the handler methods

Sources: [umap2/core/usb_class.py:34-52]()

## USB Vendor

The `USBVendor` class provides a framework for implementing vendor-specific functionality and handling vendor-specific requests. While USB classes represent standardized device types, vendors represent manufacturer-specific implementations.

### Request Handling

The vendor request handling process follows a similar pattern to the class request handling:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Phy as "Physical Layer"
    participant Interface as "USB Interface"
    participant Vendor as "USBVendor"
    
    Host->>Phy: Send Vendor-Specific Request
    Phy->>Interface: Forward to Interface
    Interface->>Vendor: Process Vendor Request
    Vendor->>Vendor: Find handler in local_handlers
    Vendor->>Vendor: Execute handler
    Vendor->>Phy: Send response (if any)
    Phy->>Host: Return Response
```

When a vendor-specific request is received:
1. The `default_handler` method looks up the appropriate handler in the `local_handlers` dictionary
2. The handler processes the request and generates a response (if needed)
3. The response is sent back to the host via the physical layer
4. The operation is logged via `usb_function_supported`

Sources: [umap2/core/usb_vendor.py:29-34]()

### Implementation Pattern

To implement a custom vendor functionality:

```mermaid
classDiagram
    USBVendor <|-- CustomVendor
    
    class USBVendor {
        +setup_local_handlers()
        +default_handler(req)
    }
    
    class CustomVendor {
        +setup_local_handlers()
        +VENDOR_REQUEST_1: 0x01
        +VENDOR_REQUEST_2: 0x02
        +handle_vendor_request_1(req)
        +handle_vendor_request_2(req)
    }
```

The implementation pattern involves:
1. Subclassing `USBVendor`
2. Defining constants for vendor-specific request codes
3. Overriding `setup_local_handlers()` to map request codes to handler methods
4. Implementing the handler methods that either return a response or None

Sources: [umap2/core/usb_vendor.py:14-27]()

## Key Differences Between Class and Vendor

While `USBClass` and `USBVendor` share a similar structure, they serve different purposes in the USB protocol:

| Aspect | USBClass | USBVendor |
|--------|----------|-----------|
| Purpose | Handles standardized device class requests | Handles manufacturer-specific requests |
| Request Types | Class-specific (defined in USB specs) | Vendor-specific (defined by manufacturer) |
| Identification | Uses class codes (0x01-0xFF) | Uses vendor IDs (assigned by USB-IF) |
| Standardization | Follows USB specification | Proprietary implementation |
| Compatibility | Works across compliant hosts | May require specific drivers |

## Extending Class and Vendor

### Creating a Custom Class

To implement a new USB device class:

1. Subclass `USBClass`
2. Define class-specific request codes as constants
3. Override `setup_local_handlers()` to populate the handlers dictionary
4. Implement handler methods for each supported request

Example structure (conceptual code):
```python
class MyCustomClass(USBClass):
    # Request codes
    MY_REQUEST_1 = 0x01
    MY_REQUEST_2 = 0x02
    
    def setup_local_handlers(self):
        self.local_handlers = {
            self.MY_REQUEST_1: self.handle_request_1,
            self.MY_REQUEST_2: self.handle_request_2
        }
    
    def handle_request_1(self, req):
        # Process request
        return response_data  # or None if no response
    
    def handle_request_2(self, req):
        # Process request
        return response_data  # or None if no response
```

### Creating a Custom Vendor

Similarly, to implement vendor-specific functionality:

1. Subclass `USBVendor`
2. Define vendor-specific request codes as constants
3. Override `setup_local_handlers()` to populate the handlers dictionary
4. Implement handler methods for each supported request

## Summary

The `USBClass` and `USBVendor` classes are fundamental components in the umap2 USB emulation framework that:

- Handle class-specific and vendor-specific USB control requests
- Provide extension points for implementing different USB device classes
- Allow for custom vendor-specific functionality
- Work within the context of USB interfaces
- Follow the USB specification's division between standardized and proprietary functionality

These classes enable umap2 to accurately emulate a wide range of USB devices with both standard behaviors and manufacturer-specific extensions, making them essential for comprehensive USB host security assessment.

Sources: [umap2/core/usb_class.py](), [umap2/core/usb_vendor.py]()

---

# Page: Device Implementations

# Device Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/cdc.py](umap2/dev/cdc.py)
- [umap2/dev/cdc_acm.py](umap2/dev/cdc_acm.py)
- [umap2/dev/cdc_dl.py](umap2/dev/cdc_dl.py)
- [umap2/dev/keyboard.py](umap2/dev/keyboard.py)
- [umap2/dev/mass_storage.py](umap2/dev/mass_storage.py)
- [umap2/dev/mtp.py](umap2/dev/mtp.py)

</details>



This document provides an overview of the various USB device types implemented in Umap2. It covers the device class hierarchy, implementation patterns, and details of each supported device type. For information about the core USB components that these devices build upon, see [Core USB Components](#2), and for details on using these device implementations with physical hardware, see [Physical Layer Implementations](#4).

## Device Implementation Overview

Umap2 contains implementations of various USB device classes, allowing it to emulate a wide range of USB devices for security testing. All device implementations are Python classes that inherit from the base `USBDevice` class and implement device-specific behavior according to USB specifications.

```mermaid
graph TD
    USBDevice["USBDevice"]
    CDCDevice["USBCDCDevice (CDC)"]
    CDCACMDevice["USBCdcAcmDevice"]
    CDCDLDevice["USBCdcDlDevice"]
    MassStorageDevice["USBMassStorageDevice"]
    KeyboardDevice["USBKeyboardDevice"]
    MtpDevice["USBMtpDevice"]

    USBDevice --> CDCDevice
    USBDevice --> MassStorageDevice
    USBDevice --> KeyboardDevice
    USBDevice --> MtpDevice
    CDCDevice --> CDCACMDevice
    CDCDevice --> CDCDLDevice

    class USBDevice,CDCDevice,MassStorageDevice,KeyboardDevice,MtpDevice important;
```

**Diagram: Device Implementation Inheritance Hierarchy**

Sources: [umap2/dev/cdc.py](), [umap2/dev/mass_storage.py](), [umap2/dev/keyboard.py](), [umap2/dev/cdc_acm.py](), [umap2/dev/mtp.py](), [umap2/dev/cdc_dl.py]()

## Common Implementation Pattern

All device implementations in Umap2 follow a similar pattern:

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
        +connect()
        +disconnect()
        +run()
    }
    
    class SpecificDeviceImplementation {
        +device_class
        +device_subclass
        +device_protocol
        +__init__(app, phy, vid, pid, etc)
    }
    
    class DeviceSpecificInterface {
        +interface_class
        +interface_subclass
        +interface_protocol
        +handle_data_available()
    }
    
    class DeviceSpecificClass {
        +setup_local_handlers()
        +handle_specific_requests()
    }
    
    USBDevice <|-- SpecificDeviceImplementation
    SpecificDeviceImplementation *-- DeviceSpecificInterface
    DeviceSpecificInterface *-- DeviceSpecificClass
```

**Diagram: Typical Device Implementation Structure**

Sources: [umap2/dev/cdc.py:350-419](), [umap2/dev/mass_storage.py:510-559](), [umap2/dev/keyboard.py:192-221]()

Each device implementation consists of:

1. A device class (inherits from `USBDevice`)
2. One or more interfaces (inherit from `USBInterface`)
3. Device-specific class handlers (inherit from `USBClass`)
4. Endpoints for data transfer (instances of `USBEndpoint`)

## Available Device Implementations

### Communication Device Class (CDC)

The CDC implementation provides a base for various communications devices. It implements the USB CDC specification and provides specialized subclasses.

#### CDC Base Class

The base CDC implementation in [umap2/dev/cdc.py]() provides:

- Implementation of CDC class-specific requests
- Support for functional descriptors
- A common framework for CDC subclasses

```python
# Key characteristics of CDC base class
class USBCDCDevice(USBDevice):
    name = 'CDCDevice'
    bControlInterface = 0
    bDataInterface = 1
    bControlSubclass = CommunicationClassSubclassCodes.Reserved
    bDataSubclass = 0
    bControlProtocol = CommunicationClassProtocolCodes.NoClassSpecificProtocolRequired
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc.py:351-366]()

#### CDC Abstract Control Model (ACM)

The CDC ACM implementation in [umap2/dev/cdc_acm.py]() extends the base CDC device to provide:

- AT command support
- Abstract control model functionality
- Standard ACM interfaces and endpoints

```python
# Key characteristics of CDC ACM device
class USBCdcAcmDevice(USBCDCDevice):
    name = 'CDC ACM Device'
    bControlSubclass = CommunicationClassSubclassCodes.AbstractControlModel
    bControlProtocol = CommunicationClassProtocolCodes.AtCommands_v250
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc_acm.py:19-26]()

#### CDC Direct Line (DL)

The CDC DL implementation in [umap2/dev/cdc_dl.py]() provides:

- Direct Line control model functionality
- Similar structure to ACM but with different subclass code

```python
# Key characteristics of CDC DL device
class USBCdcDlDevice(USBCDCDevice):
    name = 'CDC DL Device'
    bControlSubclass = CommunicationClassSubclassCodes.DirectLineControlModel
    bControlProtocol = CommunicationClassProtocolCodes.AtCommands_v250
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc_dl.py:18-25]()

### Mass Storage

The Mass Storage implementation in [umap2/dev/mass_storage.py]() emulates USB flash drives and other storage devices.

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
    }
    
    class USBMassStorageDevice {
        +disk_image
        +scsi_device
        +disconnect()
        +handle_set_address_request()
    }
    
    class USBMassStorageInterface {
        +handle_buffer_available()
        +handle_data_available()
    }
    
    class USBMassStorageClass {
        +handle_bulk_only_mass_storage_reset()
        +handle_get_max_lun()
    }
    
    class ScsiDevice {
        +handle_inquiry()
        +handle_read_10()
        +handle_write_10()
        +handle_data()
    }
    
    class DiskImage {
        +get_sector_count()
        +get_sector_data()
        +put_sector_data()
    }
    
    USBDevice <|-- USBMassStorageDevice
    USBMassStorageDevice *-- USBMassStorageInterface
    USBMassStorageInterface *-- USBMassStorageClass
    USBMassStorageDevice *-- ScsiDevice
    ScsiDevice *-- DiskImage
```

**Diagram: Mass Storage Device Implementation Structure**

Key features:

- Implements the USB Mass Storage class specification
- Supports basic SCSI commands for disk operations
- Uses a disk image file to provide storage content
- Handles read and write operations to the emulated disk

Sources: [umap2/dev/mass_storage.py:510-559](), [umap2/dev/mass_storage.py:72-92](), [umap2/dev/mass_storage.py:142-430]()

### Human Interface Device (HID) - Keyboard

The Keyboard implementation in [umap2/dev/keyboard.py]() emulates a USB keyboard device.

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
    }
    
    class USBKeyboardDevice {
        +manufacturer_string
        +product_string
        +serial_number_string
    }
    
    class USBKeyboardInterface {
        +handle_buffer_available()
        +get_hid_descriptor()
        +get_report_descriptor()
        +type_letter()
    }
    
    class USBKeyboardClass {
        +handle_get_report()
        +handle_get_idle()
        +handle_set_report()
        +handle_set_idle()
    }
    
    USBDevice <|-- USBKeyboardDevice
    USBKeyboardDevice *-- USBKeyboardInterface
    USBKeyboardInterface *-- USBKeyboardClass
```

**Diagram: Keyboard Device Implementation Structure**

Key features:

- Implements USB HID keyboard device
- Provides HID report and descriptor handling
- Can emulate key presses
- Handles keyboard-specific requests

Sources: [umap2/dev/keyboard.py:192-221](), [umap2/dev/keyboard.py:54-190](), [umap2/dev/keyboard.py:25-51]()

### Media Transfer Protocol (MTP)

The MTP implementation in [umap2/dev/mtp.py]() emulates a device that supports the Media Transfer Protocol.

Key features:

- Emulates an MTP device (commonly used in smartphones and cameras)
- Requires the external pymtpdevice library
- Supports Microsoft OS descriptors for improved Windows compatibility
- Provides file system access through MTP protocol

```python
# Key characteristics of MTP device
class USBMtpDevice(USBDevice):
    name = 'MtpDevice'
    
    # Default properties for Samsung Galaxy Nexus
    def __init__(self, app, phy, vid=0x4e8, pid=0x685c, rev=0x0002, **kwargs):
        # ... configuration details ...
```

Sources: [umap2/dev/mtp.py:160-192]()

## Device Configuration Pattern

All device implementations follow a similar pattern for configuration:

| Configuration Component | Description | Example |
|-------------------------|-------------|---------|
| Device Class | Specifies the USB device class (e.g., CDC, HID) | `device_class=USBClass.HID` |
| Device Identification | VID, PID, and revision | `vendor_id=0x2548, product_id=0x1001, device_rev=0x0010` |
| Device Information | Manufacturer, product, and serial strings | `manufacturer_string='UMAP2 NetSolutions'` |
| Configurations | List of USB configurations | `configurations=[USBConfiguration(...)]` |
| Interfaces | Device-specific interfaces | `interfaces=[USBInterface(...)]` |
| Endpoints | Data transfer endpoints | `endpoints=[USBEndpoint(...)]` |
| Class Handlers | Handlers for class-specific requests | `usb_class=USBKeyboardClass(...)` |

Sources: [umap2/dev/cdc.py:375-415](), [umap2/dev/mass_storage.py:521-545](), [umap2/dev/keyboard.py:196-220]()

## Extending Device Implementations

To create a new device implementation in Umap2, follow these steps:

1. Create a new Python file in the `umap2/dev/` directory
2. Define a device class that inherits from `USBDevice`
3. Implement device-specific interfaces, endpoints, and request handlers
4. Define a `usb_device` variable at the module level pointing to your device class

```python
# Minimal example of a new device implementation
class MyCustomUSBDevice(USBDevice):
    name = 'MyCustomDevice'
    
    def __init__(self, app, phy, vid=0xVVVV, pid=0xPPPP, rev=0xRRRR, **kwargs):
        # Define interfaces, endpoints, etc.
        super(MyCustomUSBDevice, self).__init__(
            app=app,
            phy=phy,
            device_class=USBClass.YourDeviceClass,
            device_subclass=0,
            protocol_rel_num=0,
            max_packet_size_ep0=64,
            vendor_id=vid,
            product_id=pid,
            device_rev=rev,
            manufacturer_string='Manufacturer',
            product_string='Product',
            serial_number_string='Serial',
            configurations=[
                # Your configurations
            ],
        )

# Export the device implementation
usb_device = MyCustomUSBDevice
```

For more complex devices, study the existing implementations as examples:

- For communication devices: [umap2/dev/cdc.py](), [umap2/dev/cdc_acm.py]()
- For storage devices: [umap2/dev/mass_storage.py]()
- For HID devices: [umap2/dev/keyboard.py]()

## Device Implementation Summary

The following table summarizes the main device implementations available in Umap2:

| Device Type | Class | File | Primary Purpose |
|-------------|-------|------|----------------|
| CDC Base | Communication | [umap2/dev/cdc.py]() | Base class for communication devices |
| CDC ACM | Communication | [umap2/dev/cdc_acm.py]() | Abstract Control Model device |
| CDC DL | Communication | [umap2/dev/cdc_dl.py]() | Direct Line control device |
| Mass Storage | Storage | [umap2/dev/mass_storage.py]() | USB flash drive emulation |
| Keyboard | HID | [umap2/dev/keyboard.py]() | USB keyboard emulation |
| MTP | Vendor Specific | [umap2/dev/mtp.py]() | Media Transfer Protocol device |

For detailed information about specific device implementations, see their respective wiki pages:
- [CDC Devices](#3.1)
- [Mass Storage and MTP Devices](#3.2)
- [HID Devices](#3.3)
- [Other Device Types](#3.5)

---

# Page: CDC Devices

# CDC Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/cdc.py](umap2/dev/cdc.py)
- [umap2/dev/cdc_acm.py](umap2/dev/cdc_acm.py)
- [umap2/dev/cdc_dl.py](umap2/dev/cdc_dl.py)

</details>



This page details the Communication Device Class (CDC) implementations in the Umap2 framework. CDC is a USB device class used for emulating communication equipment such as modems, network adapters, and serial ports. Umap2 implements CDC device emulation to test how USB hosts handle these devices during security assessments.

## 1. CDC Class Architecture

CDC devices in Umap2 follow the official USB-IF CDC specification hierarchy, with specialized implementations for different communication models.

```mermaid
classDiagram
    USBDevice <|-- USBCDCDevice
    USBCDCDevice <|-- USBCdcAcmDevice
    USBCDCDevice <|-- USBCdcDlDevice
    
    class USBDevice {
      +configurations
      +handle_request()
      +connect()
      +disconnect()
      +run()
    }
    
    class USBCDCDevice {
      +bControlInterface
      +bDataInterface
      +bControlSubclass
      +bDataSubclass
      +bControlProtocol
      +bDataProtocol
      +get_default_class()
      +handle_ep3_buffer_available()
    }
    
    class USBCdcAcmDevice {
      +name="CDC ACM Device"
      +bControlSubclass=AbstractControlModel
      +handle_ep1_data_available()
      +handle_ep2_buffer_available()
    }
    
    class USBCdcDlDevice {
      +name="CDC DL Device"
      +bControlSubclass=DirectLineControlModel
      +handle_ep1_data_available()
      +handle_ep2_buffer_available()
    }
```

**CDC Class Hierarchy in Umap2**

Sources: [umap2/dev/cdc.py:351-430](), [umap2/dev/cdc_acm.py:19-104](), [umap2/dev/cdc_dl.py:18-100]()

## 2. CDC Device Structure

CDC devices in Umap2 have a specific internal structure following the USB CDC specification, with a control interface and a data interface.

```mermaid
graph TD
    subgraph "USBCDCDevice"
        Config["USBConfiguration"]
        
        subgraph "Control Interface"
            CI["USBCDCControlInterface\nClass: CDC (0x02)"]
            FDs["Functional Descriptors"]
            EP3["EP3: Interrupt IN\nNotifications"]
        end
        
        subgraph "Data Interface"
            DI["USBInterface\nClass: CDCData (0x0A)"]
            EP1["EP1: Bulk OUT\nData from host"]
            EP2["EP2: Bulk IN\nData to host"]
        end
        
        Config --> CI
        Config --> DI
        CI --> FDs
        CI --> EP3
        DI --> EP1
        DI --> EP2
    end
```

**CDC Device Structure Diagram**

Sources: [umap2/dev/cdc.py:351-430](), [umap2/dev/cdc_acm.py:19-104](), [umap2/dev/cdc_dl.py:18-100]()

### 2.1 Interface Configuration

CDC devices require two interfaces:

1. **Control Interface**: Used for CDC-specific control requests and notifications
   - Interface class: `CDC (0x02)`
   - Subclass: Depends on the CDC device type (ACM, DL, etc.)
   - Includes an interrupt endpoint for notifications
   - Contains functional descriptors that describe device capabilities

2. **Data Interface**: Used for actual data transfers
   - Interface class: `CDCData (0x0A)`
   - Usually has two bulk endpoints:
     - Bulk OUT endpoint (host to device)
     - Bulk IN endpoint (device to host)

Sources: [umap2/dev/cdc.py:340-348](), [umap2/dev/cdc_acm.py:38-74](), [umap2/dev/cdc_dl.py:37-73]()

### 2.2 Functional Descriptors

Functional descriptors are special class-specific interface descriptors that define CDC device capabilities. They are implemented in Umap2 using the `FunctionalDescriptor` class.

```mermaid
classDiagram
    USBCSInterface <|-- FunctionalDescriptor
    
    class USBCSInterface {
        +get_descriptor()
    }
    
    class FunctionalDescriptor {
        +Header: 0x00
        +CM: 0x01
        +ACM: 0x02
        +DLM: 0x03
        +TR: 0x04
        +UN: 0x06
        +get_subtype_name()
    }
```

**Functional Descriptor Class Diagram**

Common functional descriptors used in CDC devices include:

| Descriptor Type | Value | Purpose |
|-----------------|-------|---------|
| Header | 0x00 | Identifies the CDC specification version |
| Call Management (CM) | 0x01 | Describes call management capabilities |
| Abstract Control Management (ACM) | 0x02 | Describes ACM capabilities |
| Direct Line Management (DLM) | 0x03 | Describes DLM capabilities |
| Union (UN) | 0x06 | Identifies the control and data interfaces that form a functional unit |

Sources: [umap2/dev/cdc.py:286-328](), [umap2/dev/cdc_acm.py:30-37](), [umap2/dev/cdc_dl.py:29-36]()

## 3. CDC Device Types

Umap2 implements two types of CDC devices:

### 3.1 Abstract Control Model (ACM)

ACM devices emulate serial communication devices (like modems or serial ports). This is the most common CDC device type found in USB-to-serial adapters.

Key characteristics:
- Subclass: `AbstractControlModel (0x02)`
- Protocol: `AtCommands_v250 (0x01)` (AT command set)
- Functional descriptors:
  - Header
  - Call Management
  - Abstract Control Management
  - Union

The ACM device implementation:
- Receives data on EP1 and processes AT commands
- Sends sample data (ARP packet) on EP2 when buffer is available
- Sends notifications on EP3

Sources: [umap2/dev/cdc_acm.py:19-104]()

### 3.2 Direct Line Model (DL)

DL devices provide direct access to telephone line control signals. This is less common than ACM devices.

Key characteristics:
- Subclass: `DirectLineControlModel (0x01)`
- Protocol: `AtCommands_v250 (0x01)` (AT command set)
- Functional descriptors:
  - Header
  - Call Management
  - Direct Line Management
  - Union

The DL device implementation is similar to ACM but uses different functional descriptors and sends different sample data.

Sources: [umap2/dev/cdc_dl.py:18-100]()

## 4. CDC Request Handling

CDC devices handle various class-specific requests defined in the CDC specification. In Umap2, these requests are handled by the `USBCDCClass`.

```mermaid
flowchart TD
    Start["USB Request"]
    IsClass{"Is Class\nRequest?"}
    CDCClass["USBCDCClass\nHandler"]
    RequestType{"Request\nType"}
    
    Setter["handle_setter\nStore parameter"]
    Getter["handle_getter\nRetrieve parameter"]
    Clear["handle_clear\nClear parameter"]
    Ignore["handle_ignore\nNo operation"]
    
    Start --> IsClass
    IsClass -- "Yes" --> CDCClass
    IsClass -- "No" --> StandardHandler["Standard Request Handler"]
    
    CDCClass --> RequestType
    
    RequestType -- "SET_*" --> Setter
    RequestType -- "GET_*" --> Getter
    RequestType -- "CLEAR_*" --> Clear
    RequestType -- "Other" --> Ignore
```

**CDC Request Handling Flow**

The `USBCDCClass` handles a wide range of CDC-specific requests including:

| Request Category | Examples |
|------------------|----------|
| Line Coding | `SET_LINE_CODING`, `GET_LINE_CODING` |
| Line State | `SET_CONTROL_LINE_STATE` |
| Communication Features | `SET_COMM_FEATURE`, `GET_COMM_FEATURE`, `CLEAR_COMM_FEATURE` |
| Command/Response | `SEND_ENCAPSULATED_COMMAND`, `GET_ENCAPSULATED_RESPONSE` |
| Network Control | `SET_ETHERNET_PACKET_FILTER`, `GET_NET_ADDRESS`, `SET_NET_ADDRESS` |

Requests are tracked with an internal parameter storage system that maintains state between related SET and GET operations.

Sources: [umap2/dev/cdc.py:23-209]()

## 5. Notifications

CDC devices can send notifications to the host using the interrupt endpoint. Notifications are implemented in Umap2 using the `build_notification` function.

Common notification types include:

| Notification | Code | Purpose |
|--------------|------|---------|
| Network Connection | 0x00 | Indicates network connection status |
| Response Available | 0x01 | Indicates response data is available |
| Serial State | 0x20 | Reports serial state changes (UART signals) |
| Connection Speed Change | 0x2a | Reports connection speed changes |

The base `USBCDCDevice` implementation sends a `NetworkConnection` notification when the interrupt endpoint buffer becomes available.

Sources: [umap2/dev/cdc.py:275-283](), [umap2/dev/cdc.py:422-429]()

## 6. Using CDC Devices in Umap2

To use CDC devices in Umap2, you can use the `umap2emulate` command-line tool. For example:

- To emulate a CDC ACM device:
  ```
  umap2emulate -P facedancer -C cdc_acm
  ```

- To emulate a CDC DL device:
  ```
  umap2emulate -P facedancer -C cdc_dl
  ```

For more information on using device emulation commands, see the Device Emulation page [5.1](#5.1).

## 7. Extending CDC Devices

To implement a new CDC device type, you should:

1. Create a new class that inherits from `USBCDCDevice`
2. Set the appropriate subclass and protocol codes
3. Define the necessary functional descriptors
4. Implement handlers for the data endpoints

See the ACM and DL implementations for examples of how to structure your device class.

Sources: [umap2/dev/cdc_acm.py:19-104](), [umap2/dev/cdc_dl.py:18-100]()

---

# Page: Mass Storage and MTP Devices

# Mass Storage and MTP Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/mass_storage.py](umap2/dev/mass_storage.py)
- [umap2/dev/mtp.py](umap2/dev/mtp.py)

</details>



## Purpose and Scope

This document details the implementation of USB Mass Storage and Media Transfer Protocol (MTP) device emulation in Umap2. Both device types are commonly found in USB flash drives, smartphones, and other portable devices. This page explains the architecture, components, and functionality of these two device types. For information about other device implementations like CDC or HID devices, see [CDC Devices](#3.1) and [HID Devices](#3.3).

## USB Mass Storage Implementation

USB Mass Storage devices emulate removable storage like USB flash drives. Umap2's implementation follows the USB Mass Storage class specification and includes SCSI protocol support.

### Architecture Overview

```mermaid
classDiagram
    USBDevice <|-- USBMassStorageDevice
    USBInterface <|-- USBMassStorageInterface
    USBClass <|-- USBMassStorageClass
    USBBaseActor <|-- ScsiDevice
    
    USBMassStorageDevice o-- ScsiDevice
    USBMassStorageDevice o-- DiskImage
    USBMassStorageDevice *-- USBMassStorageInterface
    USBMassStorageInterface -- USBMassStorageClass
    ScsiDevice o-- DiskImage
    
    class USBMassStorageDevice {
        +disk_image
        +scsi_device
        +disconnect()
        +handle_set_address_request()
    }
    
    class USBMassStorageInterface {
        +scsi_device
        +handle_buffer_available()
        +handle_data_available()
    }
    
    class USBMassStorageClass {
        +scsi_device
        +handle_bulk_only_mass_storage_reset()
        +handle_get_max_lun()
    }
    
    class ScsiDevice {
        +disk_image
        +handlers
        +is_write_in_progress
        +tx
        +rx
        +handle_data()
        +handle_reset()
    }
    
    class DiskImage {
        +filename
        +block_size
        +size
        +get_sector_count()
        +get_sector_data()
        +put_sector_data()
    }
```

Sources: [umap2/dev/mass_storage.py:510-559](), [umap2/dev/mass_storage.py:454-507](), [umap2/dev/mass_storage.py:72-92](), [umap2/dev/mass_storage.py:142-427](), [umap2/dev/mass_storage.py:95-135]()

The Mass Storage device implementation consists of several key components:

1. **USBMassStorageDevice**: Main USB device class that initializes and connects the components.
2. **USBMassStorageInterface**: USB interface with endpoints for data transfer.
3. **USBMassStorageClass**: Implements USB Mass Storage class-specific requests.
4. **ScsiDevice**: Implements SCSI protocol commands.
5. **DiskImage**: Manages file I/O with the emulated disk image.

### SCSI Protocol Implementation

The SCSI protocol implementation is a core part of the Mass Storage device, handling various SCSI commands sent by the host.

```mermaid
flowchart TD
    Host["USB Host"] -->|"SCSI Command"| CBW["CommandBlockWrapper"]
    CBW --> ScsiDevice["ScsiDevice.handle_data()"]
    
    ScsiDevice -->|"Command Parsing"| Handlers["Command Handlers"]
    
    Handlers -->|"READ_CAPACITY_10"| ReadCap["handle_read_capacity_10()"]
    Handlers -->|"INQUIRY"| Inquiry["handle_inquiry()"]
    Handlers -->|"READ_10"| Read["handle_read_10()"]
    Handlers -->|"WRITE_10"| Write["handle_write_10()"]
    Handlers -->|"Other Commands"| OtherCmds["Other Command Handlers"]
    
    ReadCap --> DiskImage["DiskImage.get_sector_count()"]
    Read --> DiskImage2["DiskImage.get_sector_data()"]
    Write --> DiskImage3["DiskImage.put_sector_data()"]
    
    DiskImage --> Response["Response Data"]
    DiskImage2 --> Response
    DiskImage3 --> Response
    Inquiry --> Response
    OtherCmds --> Response
    
    Response --> CSW["Command Status Wrapper"]
    CSW --> Host2["USB Host"]
```

Sources: [umap2/dev/mass_storage.py:142-427](), [umap2/dev/mass_storage.py:430-451]()

The SCSI device supports a wide range of SCSI commands defined in the `ScsiCmds` class, including:

| Command | Description | Handler Method |
|---------|-------------|----------------|
| INQUIRY (0x12) | Provides device identification | handle_inquiry() |
| READ_CAPACITY_10 (0x25) | Returns storage capacity | handle_read_capacity_10() |
| READ_10 (0x28) | Reads data from disk | handle_read_10() |
| WRITE_10 (0x2A) | Writes data to disk | handle_write_10() |
| TEST_UNIT_READY (0x00) | Checks if device is ready | handle_test_unit_ready() |
| REQUEST_SENSE (0x03) | Returns error information | handle_request_sense() |

Sources: [umap2/dev/mass_storage.py:30-46](), [umap2/dev/mass_storage.py:152-167]()

### Disk Image Handling

The `DiskImage` class provides an interface to interact with a disk image file:

```mermaid
classDiagram
    class DiskImage {
        +filename: string
        +block_size: int
        +size: int
        +file: file
        +image: mmap
        +close()
        +get_sector_count()
        +get_sector_data(address)
        +put_sector_data(address, data)
    }
```

Sources: [umap2/dev/mass_storage.py:95-135]()

The disk image is memory-mapped for efficient access. It supports operations to:
- Get the total sector count
- Read data from a specific sector
- Write data to a specific sector

The implementation currently has a limitation with large disk images due to performance constraints, as noted in the source code comments.

### Mass Storage Device Initialization

The `USBMassStorageDevice` class initializes with the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| vid | 0x154b | Vendor ID |
| pid | 0x6545 | Product ID |
| rev | 0x0002 | Device revision |
| usbclass | USBClass.MassStorage | USB class |
| subclass | 0x06 | USB subclass |
| proto | 0x50 | Protocol |
| disk_image_filename | 'stick.img' | Path to disk image file |

Sources: [umap2/dev/mass_storage.py:513-516]()

## Media Transfer Protocol (MTP) Implementation

MTP is a protocol designed for transferring media files to and from portable devices. Umap2's MTP implementation emulates an MTP-capable device like a smartphone.

### MTP Architecture Overview

```mermaid
classDiagram
    USBDevice <|-- USBMtpDevice
    USBInterface <|-- USBMtpInterface
    USBVendor <|-- USBMsosVendor
    
    USBMtpDevice *-- USBMtpInterface
    USBMtpDevice *-- USBMsosVendor
    USBMtpInterface o-- MtpDevice
    USBMtpInterface o-- MtpApi
    
    class USBMtpDevice {
        +vendor_id
        +product_id
        +device_rev
    }
    
    class USBMtpInterface {
        +object: MtpObject
        +storage_info: MtpStorageInfo
        +storage: MtpStorage
        +dev_info: MtpDeviceInfo
        +dev: MtpDevice
        +api: MtpApi
        +handle_ep1_data_available()
    }
    
    class USBMsosVendor {
        +handle_msos_vendor_extended_config_descriptor()
    }
    
    class MtpDevice {
        +dev_info
        +storages
        +properties
    }
    
    class MtpApi {
        +handle_payload()
    }
```

Sources: [umap2/dev/mtp.py:25-125](), [umap2/dev/mtp.py:160-192](), [umap2/dev/mtp.py:127-157]()

The MTP implementation is built on the following components:

1. **USBMtpDevice**: Main USB device class that initializes the MTP device.
2. **USBMtpInterface**: USB interface that handles MTP communication.
3. **USBMsosVendor**: Implements Microsoft OS descriptors for MTP.
4. **MtpDevice**: Third-party library class that implements the MTP protocol.
5. **MtpApi**: Handles MTP protocol commands and responses.

### MTP Protocol Flow

```mermaid
flowchart TD
    Host["USB Host"] -->|"MTP Command"| EP1["USB Endpoint 1 (OUT)"]
    EP1 --> Handler["handle_ep1_data_available()"]
    Handler --> MtpApi["MtpApi.handle_payload()"]
    
    MtpApi --> MtpDevice["MtpDevice"]
    MtpDevice --> MtpStorage["MtpStorage"]
    MtpStorage --> MtpObject["MtpObject (files/folders)"]
    
    MtpApi -->|"MTP Response"| EP2["USB Endpoint 2 (IN)"]
    EP2 --> Host2["USB Host"]
    
    MtpDevice -->|"Events"| EP3["USB Endpoint 3 (Interrupt IN)"]
    EP3 --> Host3["USB Host"]
```

Sources: [umap2/dev/mtp.py:120-124]()

The MTP implementation uses three endpoints:
1. Endpoint 1 (OUT): Receives commands from the host
2. Endpoint 2 (IN): Sends responses to the host
3. Endpoint 3 (Interrupt IN): Sends events to the host

### MTP Device Initialization

The `USBMtpDevice` class initializes with the following parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| vid | 0x4e8 | Vendor ID (Samsung) |
| pid | 0x685c | Product ID |
| rev | 0x0002 | Device revision |

Sources: [umap2/dev/mtp.py:163]()

The MTP device is configured to emulate a Samsung Galaxy Nexus phone with MTP capabilities. It requires the external `pymtpdevice` library for MTP protocol functionality.

## Microsoft OS Descriptors

The MTP implementation includes support for Microsoft OS descriptors, which are vendor-specific descriptors that help Windows recognize and load appropriate drivers for MTP devices:

```mermaid
classDiagram
    class USBMsosVendor {
        +local_handlers
        +handle_msos_vendor_extended_config_descriptor()
    }
```

Sources: [umap2/dev/mtp.py:127-157]()

The implementation includes the "MTP" compatible ID in its Microsoft OS descriptor, which allows Windows to identify it as an MTP device and load the appropriate driver.

## Usage Limitations

### Mass Storage Limitations

- The current physical layer (Facedancer) has performance limitations that restrict the practical disk image size to approximately 3MB.
- There may be endianness issues in some parts of the implementation.

Sources: [umap2/dev/mass_storage.py:1-12]()

### MTP Limitations

- The MTP implementation requires the external `pymtpdevice` library, which must be installed separately.
- The current implementation loads files from a local directory called "mtp_fs".

Sources: [umap2/dev/mtp.py:12-22](), [umap2/dev/mtp.py:80]()

## Relation to Other Components

Both the Mass Storage and MTP device implementations build upon the core USB components described in [Core USB Components](#2), particularly the `USBDevice`, `USBConfiguration`, `USBInterface`, and `USBEndpoint` classes. They can be used with the emulation application described in [Device Emulation](#5.1) to test how USB hosts interact with these device types.

---

# Page: HID Devices

# HID Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/keyboard.py](umap2/dev/keyboard.py)

</details>



## Purpose and Scope

This document describes the Human Interface Device (HID) implementations in the Umap2 tool, focusing specifically on keyboard emulation. HID is a USB device class protocol designed for human interface devices such as keyboards, mice, and game controllers. Umap2 provides capabilities to emulate HID devices for security testing and assessment of USB host systems.

## 1. HID Device Overview

The Human Interface Device (HID) class is a fundamental part of the USB standard that defines the protocol, data structures, and connection model for devices that interact directly with humans. Umap2 implements HID device emulation to allow security researchers to test how USB hosts handle and process HID data.

Currently, Umap2 implements USB keyboard emulation as its primary HID device type.

```mermaid
graph TD
    A["USBDevice"] --> B["USBKeyboardDevice"]
    B --> C["USBConfiguration"]
    C --> D["USBKeyboardInterface"]
    D --> E["USBEndpoint"]
    D --> F["USBKeyboardClass"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

Sources: [umap2/dev/keyboard.py:192-223]()

## 2. HID Device Architecture

The HID implementation in Umap2 follows the standard USB device hierarchy but with HID-specific classes and descriptors.

```mermaid
classDiagram
    USBDevice <|-- USBKeyboardDevice
    USBKeyboardDevice *-- USBConfiguration
    USBConfiguration *-- USBKeyboardInterface
    USBKeyboardInterface *-- USBEndpoint
    USBKeyboardInterface *-- USBKeyboardClass
    
    class USBKeyboardDevice {
        +name: "KeyboardDevice"
        +manufacturer: "Dell"
        +product: "Dell USB Entry Keyboard"
    }
    
    class USBKeyboardInterface {
        +interface_class: USBClass.HID
        +get_hid_descriptor()
        +get_report_descriptor()
        +type_letter()
        +handle_buffer_available()
    }
    
    class USBKeyboardClass {
        +name: "KeyboardClass"
        +handle_get_report()
        +handle_get_idle()
        +handle_set_report()
        +handle_set_idle()
    }
    
    class USBEndpoint {
        +number: 2
        +direction: in
        +transfer_type: interrupt
    }
```

Sources: [umap2/dev/keyboard.py:54-191](), [umap2/dev/keyboard.py:192-223]()

The keyboard implementation in Umap2 consists of three main classes:

1. **USBKeyboardDevice**: The top-level device class that represents a USB keyboard device
2. **USBKeyboardInterface**: Defines the HID interface for a keyboard
3. **USBKeyboardClass**: Handles HID-specific class requests

## 3. Keyboard Implementation Details

### 3.1 USBKeyboardDevice Class

The `USBKeyboardDevice` class represents a complete USB keyboard device with the following properties:

- Default VID: 0x610b
- Default PID: 0x4653
- Manufacturer: Dell
- Product: Dell USB Entry Keyboard
- Serial Number: 00001

The device is configured with one configuration that contains a single HID interface.

Sources: [umap2/dev/keyboard.py:192-223]()

### 3.2 USBKeyboardInterface Class

The `USBKeyboardInterface` class defines the interface for the keyboard with:

- Interface Class: HID (0x03)
- Subclass: 0
- Protocol: 0
- One interrupt IN endpoint (endpoint number 2)

This class is responsible for:
- Generating HID-specific descriptors (HID descriptor and Report descriptor)
- Handling report data transmission
- Simulating key presses

Sources: [umap2/dev/keyboard.py:54-191]()

### 3.3 USBKeyboardClass Class

The `USBKeyboardClass` handles HID-specific class requests such as:

- GET_REPORT (0x01)
- GET_IDLE (0x02)
- SET_REPORT (0x09)
- SET_IDLE (0x0A)

Each of these requests has a corresponding handler method that processes the request and provides an appropriate response.

Sources: [umap2/dev/keyboard.py:25-51]()

## 4. HID Descriptors

HID devices require specific descriptors in addition to the standard USB descriptors:

### 4.1 HID Descriptor

The HID descriptor provides information about the HID device:

```mermaid
graph TD
    A["HID Descriptor"] --> B["bLength"]
    A --> C["bDescriptorType (0x21)"]
    A --> D["bcdHID (0x0110)"]
    A --> E["bCountryCode (0x00)"]
    A --> F["bNumDescriptors (0x01)"]
    A --> G["bDescriptorType2 (0x22)"]
    A --> H["wDescriptorLength"]
```

The HID descriptor is generated by the `get_hid_descriptor()` method in the `USBKeyboardInterface` class.

Sources: [umap2/dev/keyboard.py:95-115]()

### 4.2 Report Descriptor

The report descriptor defines the format of the data that the HID device sends to the host:

```mermaid
graph TD
    A["Report Descriptor"] --> B["Usage Page (Generic Desktop)"]
    A --> C["Usage (Keyboard)"]
    A --> D["Collection (Application)"]
    D --> E["Usage Page (KeyCodes)"]
    D --> F["Usage Minimum (0xE0)"]
    D --> G["Usage Maximum (0xE7)"]
    D --> H["Logical Minimum (0)"]
    D --> I["Logical Maximum (1)"]
    D --> J["Report Size (1)"]
    D --> K["Report Count (8)"]
    D --> L["Input (Data, Var, Abs)"]
    D --> M["Report Count (1)"]
    D --> N["Report Size (8)"]
    D --> O["Input (Const)"]
    D --> P["Usage Minimum (0)"]
    D --> Q["Usage Maximum (101)"]
    D --> R["Logical Minimum (0)"]
    D --> S["Logical Maximum (101)"]
    D --> T["Report Size (8)"]
    D --> U["Report Count (1)"]
    D --> V["Input (Data, Array, Abs)"]
    D --> W["End Collection"]
```

The report descriptor is generated by the `get_report_descriptor()` method in the `USBKeyboardInterface` class.

Sources: [umap2/dev/keyboard.py:117-168]()

## 5. Keyboard Report Structure

The keyboard report structure defined by the report descriptor is:

| Byte | Description                |
|------|----------------------------|
| 0    | Modifier keys (bit field)  |
| 1    | Reserved (constant)        |
| 2    | Key code (0-101)           |

This structure allows the keyboard to send information about which keys are pressed. The `type_letter()` method formats this report and sends it to the host:

```python
def type_letter(self, letter, modifiers=0):
    data = struct.pack('<BBB', 0, 0, ord(letter))
    self.send_on_endpoint(2, data)
```

Sources: [umap2/dev/keyboard.py:187-189]()

## 6. HID Request Handling

The `USBKeyboardClass` implements handlers for the standard HID requests:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Device as "USBKeyboardDevice"
    participant Class as "USBKeyboardClass"
    
    Host->>Device: USB Control Transfer
    Device->>Class: handle_request
    
    alt GET_REPORT (0x01)
        Class->>Class: handle_get_report
        Class-->>Host: Report Data
    else GET_IDLE (0x02)
        Class->>Class: handle_get_idle
        Class-->>Host: Idle Rate
    else SET_REPORT (0x09)
        Class->>Class: handle_set_report
        Class-->>Host: Status
    else SET_IDLE (0x0A)
        Class->>Class: handle_set_idle
        Class-->>Host: Status
    end
```

Each handler uses the `@mutable` decorator to allow for fuzzing of the response data.

Sources: [umap2/dev/keyboard.py:25-51]()

## 7. Keyboard Simulation

The keyboard implementation includes a mechanism to simulate key presses. When the host requests data on the interrupt endpoint, the keyboard sends a sequence of predefined key presses:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant EP as "Endpoint 2"
    participant Interface as "USBKeyboardInterface"
    
    Host->>EP: Request Data (IN Token)
    EP->>Interface: handle_buffer_available()
    Interface->>Interface: Get next key from sequence
    Interface->>Interface: type_letter(key)
    Interface->>EP: Send Key Report
    EP->>Host: Key Report Data
```

The sequence of key presses is initialized in the `USBKeyboardInterface` constructor with a predefined set of keys.

Sources: [umap2/dev/keyboard.py:87-93](), [umap2/dev/keyboard.py:170-186]()

## 8. Integration with Umap2 Framework

As with other device implementations in Umap2, the keyboard device can be instantiated and used through the command-line interface:

```
umap2emulate keyboard
```

This command creates a `USBKeyboardDevice` instance and connects it to the specified physical layer to emulate a USB keyboard device.

For information about using the emulation command, see [Device Emulation](#5.1).

Sources: [umap2/dev/keyboard.py:223]()

---

# Page: Audio Devices

# Audio Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/audio.py](umap2/dev/audio.py)
- [umap2/dev/hub.py](umap2/dev/hub.py)

</details>



## Purpose and Scope

This document details the implementation of USB Audio devices in the Umap2 framework. The audio device implementation follows the USB Audio Class specification and emulates a USB audio headset. This page covers the class structure, interface implementation, and audio streaming functionality of the USB audio device emulation.

For information about other device types such as HID devices, see [HID Devices](#3.3).

## Overview

The Umap2 audio device implementation is based on the USB Audio Class specification (audio10.pdf) and is modeled after a SilverLine headset, with simplifications such as not including alternate interface settings or HID interfaces. The implementation provides a foundation for emulating USB audio devices for testing and security assessment purposes.

Sources: [umap2/dev/audio.py:1-12]()

## USB Audio Class Architecture

The USB Audio device implementation in Umap2 consists of multiple classes that work together to emulate a functional audio device:

```mermaid
classDiagram
    direction TD
    USBClass <|-- USBAudioClass
    USBDevice <|-- USBAudioDevice
    USBInterface <|-- USBAudioControlInterface
    USBInterface <|-- USBAudioStreamingInterface
    
    class USBAudioClass {
        +name: "AudioClass"
        +setup_local_handlers()
        +handle_audio_set_cur()
        +handle_audio_get_cur()
    }
    
    class AudioStreaming {
        +txq: Queue
        +buffer_available()
        +data_available()
    }
    
    class USBAudioDevice {
        +name: "AudioDevice"
        +configurations: [USBConfiguration]
    }
    
    class USBAudioControlInterface {
        +interface_subclass: SUBCLASS_AUDIOCONTROL
    }
    
    class USBAudioStreamingInterface {
        +interface_subclass: SUBCLASS_AUDIOSTREAMING
    }
    
    USBAudioDevice -- AudioStreaming
    USBAudioDevice -- USBAudioClass
    USBAudioDevice ..> USBAudioControlInterface
    USBAudioDevice ..> USBAudioStreamingInterface
    USBAudioStreamingInterface -- AudioStreaming
```

The main classes involved are:

- **USBAudioClass**: Handles audio-specific USB requests
- **AudioStreaming**: Manages audio data streaming between host and device
- **USBAudioControlInterface**: Implements the audio control interface
- **USBAudioStreamingInterface**: Implements the audio streaming interfaces
- **USBAudioDevice**: The main device class that brings everything together

Sources: [umap2/dev/audio.py:30-111](), [umap2/dev/audio.py:133-173](), [umap2/dev/audio.py:176-281]()

## USB Audio Subclasses

The USB Audio Class specification defines several subclasses for different audio functionalities:

| Subclass | Value | Description |
|----------|-------|-------------|
| SUBCLASS_UNDEFINED | 0x00 | Undefined subclass |
| SUBCLASS_AUDIOCONTROL | 0x01 | Audio Control interface |
| SUBCLASS_AUDIOSTREAMING | 0x02 | Audio Streaming interface |
| SUBCLASS_MIDISTREAMING | 0x03 | MIDI Streaming interface |

Sources: [umap2/dev/audio.py:24-27]()

## Audio Control Interface

The Audio Control interface (interface 0) defines the audio topology of the device, including input and output terminals, feature units, and mixer units. It has no endpoints but contains several class-specific interfaces that describe the audio functionality.

```mermaid
graph TD
    subgraph "Audio Control Interface"
        direction TB
        AC["USBAudioControlInterface"] --- ACHeader["Class-specific AC Header"]
        AC --- InputTerm0["Input Terminal 0 (ID:01)"]
        AC --- InputTerm1["Input Terminal 1 (ID:02)"]
        AC --- OutputTerm0["Output Terminal 0 (ID:06)"]
        AC --- OutputTerm1["Output Terminal 1 (ID:07)"]
        AC --- SelUnit["Selector Unit (ID:08)"]
        AC --- FeatUnit0["Feature Unit 0 (ID:09)"]
        AC --- FeatUnit1["Feature Unit 1 (ID:0a)"]
        AC --- FeatUnit2["Feature Unit 2 (ID:0d)"]
        AC --- MixUnit["Mixer Unit (ID:0f)"]
    end
```

The class-specific interfaces included in the Audio Control interface are:

1. AC Header: Defines the basic properties of the audio device
2. Input Terminals: Define inputs to the audio functions
3. Output Terminals: Define outputs from the audio functions
4. Feature Units: Provide controls like volume, mute, etc.
5. Selector Unit: Allows selection between multiple audio streams
6. Mixer Unit: Combines multiple audio streams

Sources: [umap2/dev/audio.py:155-173](), [umap2/dev/audio.py:204-222]()

## Audio Streaming Interfaces

The USB Audio device implements two Audio Streaming interfaces:

1. Interface 1: For output streaming (host to device)
   - Has an isochronous OUT endpoint (0x01)
   - Handles data from the host to the device
   
2. Interface 2: For input streaming (device to host)
   - Has an isochronous IN endpoint (0x02)
   - Sends data from the device to the host

```mermaid
graph TD
    subgraph "Audio Streaming Interfaces"
        direction TB
        AS1["Streaming Interface 1 (OUT)"] --- ASGeneral1["AS General Descriptor"]
        AS1 --- ASFormat1["AS Format Type Descriptor"]
        AS1 --- EP1["Endpoint 1 (OUT)"]
        EP1 --- CSEP1["CS Endpoint Descriptor"]
        
        AS2["Streaming Interface 2 (IN)"] --- ASGeneral2["AS General Descriptor"]
        AS2 --- ASFormat2["AS Format Type Descriptor"]
        AS2 --- EP2["Endpoint 2 (IN)"]
        EP2 --- CSEP2["CS Endpoint Descriptor"]
    end
    
    USBHost["USB Host"] -- "Audio Data" --> EP1
    EP2 -- "Audio Data" --> USBHost
```

Each streaming interface contains:
- General Audio Streaming descriptor
- Format Type descriptor (defining audio format, sample rate, etc.)
- Endpoint with class-specific descriptor

The endpoints use isochronous transfer type, which is typical for audio streaming as it provides guaranteed bandwidth but does not guarantee delivery of each packet.

Sources: [umap2/dev/audio.py:133-152](), [umap2/dev/audio.py:226-273]()

## Audio Streaming Functionality

The `AudioStreaming` class handles the actual data transfer for audio streaming:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant EP1 as "Endpoint 1 (OUT)"
    participant EP2 as "Endpoint 2 (IN)"
    participant AS as "AudioStreaming"
    participant Queue as "Transmit Queue"
    
    Host->>EP1: Send audio data
    EP1->>AS: data_available(data)
    AS->>AS: Log data received
    
    Host->>EP2: Request data (IN token)
    EP2->>AS: buffer_available()
    AS->>Queue: Check for data
    alt Queue has data
        Queue-->>AS: Return data
        AS->>EP2: Send data
        EP2->>Host: Data packet
    else Queue is empty
        AS->>EP2: Send empty buffer
        EP2->>Host: Empty data packet
    end
```

The `AudioStreaming` class has two main methods:
- `data_available`: Called when data is received on the OUT endpoint
- `buffer_available`: Called when the IN endpoint needs data to send

Sources: [umap2/dev/audio.py:114-131]()

## Audio Class Request Handling

The `USBAudioClass` handles audio-specific control requests according to the USB Audio Class specification:

| Request | Code | Description |
|---------|------|-------------|
| SET_CUR | 0x01 | Set current value |
| SET_RES | 0x04 | Set resolution value |
| SET_IDLE | 0x0a | Set idle state |
| GET_CUR | 0x81 | Get current value |
| GET_MIN | 0x82 | Get minimum value |
| GET_MAX | 0x83 | Get maximum value |
| GET_RES | 0x84 | Get resolution value |

These requests are used to control various audio settings like volume, mute, and other parameters. The class maintains a dictionary of settings for various controls indexed by control selector and unit/terminal ID.

Sources: [umap2/dev/audio.py:34-42](), [umap2/dev/audio.py:82-111]()

## Device Configuration

The `USBAudioDevice` class creates the complete USB audio device by instantiating:
1. An `AudioStreaming` object to handle data transfer
2. A `USBAudioClass` object to handle class-specific requests
3. A USB configuration with:
   - Audio Control interface
   - Two Audio Streaming interfaces
   - Appropriate endpoints and descriptors

```mermaid
graph TD
    subgraph "USBAudioDevice Configuration"
        direction TB
        Device["USBAudioDevice"] --- Config["USB Configuration"]
        Config --- AC["Audio Control Interface (0)"]
        Config --- AS1["Audio Streaming Interface (1)"]
        Config --- AS2["Audio Streaming Interface (2)"]
        
        AC --- ACClass["USBAudioClass"]
        AS1 --- ASClass1["USBAudioClass"]
        AS2 --- ASClass2["USBAudioClass"]
        
        AS1 --- EP1["Endpoint 1 (OUT)"]
        AS2 --- EP2["Endpoint 2 (IN)"]
        
        EP1 --- AudioStreaming1["AudioStreaming.data_available"]
        EP2 --- AudioStreaming2["AudioStreaming.buffer_available"]
    end
```

The device is initialized with default vendor ID (0x0d8c), product ID (0x000c), and revision (0x0001), and presents itself as "UMAP2 Audio Adapter" manufactured by "UMAP2 Sound Inc."

Sources: [umap2/dev/audio.py:176-281]()

## Integration with Umap2 Framework

The `USBAudioDevice` class is assigned to the `usb_device` variable at the end of the file, making it available to the Umap2 framework for device emulation:

```python
usb_device = USBAudioDevice
```

This allows the audio device to be used with the various Umap2 applications such as `umap2emulate` and `umap2fuzz` for testing and security assessment of USB hosts.

Sources: [umap2/dev/audio.py:281]()

## Fuzzing Capabilities

The audio device implementation includes several mutable points that can be targeted by the Umap2 fuzzing engine. These are marked with the `@mutable` decorator, which indicates that these functions can have their responses altered during fuzzing to test how a USB host handles unexpected data.

Key mutable points include:
- Audio class request responses (SET_CUR, GET_CUR, etc.)
- Interface descriptors
- Audio streaming data

Sources: [umap2/dev/audio.py:82-111](), [umap2/dev/audio.py:150-152](), [umap2/dev/audio.py:171-173]()

---

# Page: Other Device Types

# Other Device Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_devices.py](tests/test_devices.py)
- [umap2/core/usb.py](umap2/core/usb.py)
- [umap2/core/usb_bos.py](umap2/core/usb_bos.py)
- [umap2/core/usb_device_capability.py](umap2/core/usb_device_capability.py)
- [umap2/dev/billboard.py](umap2/dev/billboard.py)
- [umap2/dev/smartcard.py](umap2/dev/smartcard.py)

</details>



## Overview

This page documents additional USB device types implemented in Umap2 beyond the primary device classes covered in other sections. While [CDC Devices](3.1), [Mass Storage and MTP Devices](3.2), [HID Devices](3.3), and [Audio Devices](3.4) represent commonly used device types, Umap2 also implements several specialized device types to provide comprehensive USB host testing capabilities. These additional implementations include Smartcard readers, USB Hubs, and Billboard devices.

## USB Device Type Architecture

The following diagram illustrates how these specialized device types fit into the overall Umap2 device hierarchy:

```mermaid
classDiagram
    USBDevice <|-- USBSmartcardDevice
    USBDevice <|-- USBBillboardDevice
    USBDevice <|-- USBHubDevice
    
    USBSmartcardDevice o-- USBSmartcardInterface
    USBSmartcardInterface o-- USBSmartcardClass
    
    USBBillboardDevice o-- USBBinaryObjectStore
    USBBinaryObjectStore o-- DCBillboard
    USBBinaryObjectStore o-- DCContainerId
    
    class USBDevice {
        +configurations
        +handle_request()
        +connect()
        +run()
    }
    
    class USBSmartcardDevice {
        +vid, pid
        +manufacturer_string
        +product_string
    }
    
    class USBSmartcardInterface {
        +clock_frequencies[]
        +data_rates[]
        +operations{}
        +handle_data_available()
    }
    
    class USBSmartcardClass {
        +handle_get_clock_frequencies()
        +handle_get_data_rates()
    }
    
    class USBBillboardDevice {
        +bos
        +usb_spec_version
    }
    
    class USBBinaryObjectStore {
        +capabilities[]
        +get_descriptor()
    }
    
    class DCBillboard {
        +alternate_modes[]
        +additional_info_idx
    }
```

Sources: [umap2/dev/smartcard.py:475-506](), [umap2/dev/billboard.py:41-91]()

## Smartcard Device

The Smartcard device simulates a USB Smart Card reader interface compliant with the USB Smart Card Device Class Specification. This device is useful for testing how USB hosts interact with smartcard readers, which are commonly used in security and authentication scenarios.

### Smartcard Implementation Architecture

```mermaid
graph TD
    subgraph "Smartcard Device Components"
        USBSmartcardDevice["USBSmartcardDevice"] --> USBSmartcardInterface["USBSmartcardInterface"]
        USBSmartcardInterface --> EndpointCommand["Command Endpoint (OUT)"]
        USBSmartcardInterface --> EndpointResponse["Response Endpoint (IN)"]
        USBSmartcardInterface --> EndpointNotification["Notification Endpoint (INT)"]
        USBSmartcardInterface --> USBSmartcardClass["USBSmartcardClass"]
    end
    
    subgraph "Protocol Components"
        PcToRdrOpcode["PcToRdrOpcode"] --> USBSmartcardInterface
        RdrToPc["RdrToPc"] --> USBSmartcardInterface
    end
    
    USBSmartcardInterface --> OperationHandlers["Operation Handlers"]
    OperationHandlers --> IccPowerOn["handle_PcToRdr_IccPowerOn"]
    OperationHandlers --> GetSlotStatus["handle_PcToRdr_GetSlotStatus"]
    OperationHandlers --> XfrBlock["handle_PcToRdr_XfrBlock"]
    OperationHandlers --> OtherHandlers["Other Handlers..."]
```

Sources: [umap2/dev/smartcard.py:29-54](), [umap2/dev/smartcard.py:115-217](), [umap2/dev/smartcard.py:219-397]()

The Smartcard device implementation consists of several key components:

1. **USBSmartcardDevice** - The main device class that inherits from USBDevice, providing basic USB device functionality with smartcard-specific configuration.

2. **USBSmartcardInterface** - Implements the interface for a smartcard reader with three endpoints:
   - Command endpoint (OUT): Receives commands from the host
   - Response endpoint (IN): Sends responses back to the host
   - Notification endpoint (INT): Sends event notifications to the host

3. **USBSmartcardClass** - Handles class-specific requests, including:
   - GET_CLOCK_FREQUENCIES
   - GET_DATA_RATES

4. **Protocol Handlers** - The interface implements handlers for various CCID (Chip/Smart Card Interface Devices) protocol operations, including:
   - IccPowerOn/Off: Simulates powering on/off the smartcard
   - GetSlotStatus: Reports the status of the card reader slot
   - XfrBlock: Handles data transfer to/from the smartcard
   - Various parameter and configuration operations

| Operation Type | Handler Method | Purpose |
|----------------|---------------|---------|
| IccPowerOn | handle_PcToRdr_IccPowerOn | Simulates powering on the smartcard |
| IccPowerOff | handle_PcToRdr_IccPowerOff | Simulates powering off the smartcard |
| GetSlotStatus | handle_PcToRdr_GetSlotStatus | Reports card reader slot status |
| XfrBlock | handle_PcToRdr_XfrBlock | Handles data transfer operations |
| GetParameters | handle_PcToRdr_GetParameters | Returns protocol parameters |
| SetParameters | handle_PcToRdr_SetParameters | Sets protocol parameters |

Note: The smartcard implementation has a comment indicating that it doesn't work properly yet, suggesting it may be incomplete or have issues that affect its functionality.

Sources: [umap2/dev/smartcard.py:23-53](), [umap2/dev/smartcard.py:202-216](), [umap2/dev/smartcard.py:219-397]()

## Billboard Device

The Billboard device implements the USB Billboard Device Class Specification (Revision 1.0). Billboard devices provide information about alternate modes supported by the device, which is particularly relevant for USB Type-C devices with alternate mode capabilities.

### Billboard Implementation Structure

```mermaid
graph TD
    subgraph "Billboard Device Components"
        USBBillboardDevice["USBBillboardDevice"] --> USBBinaryObjectStore["USBBinaryObjectStore"]
        USBBinaryObjectStore --> DCBillboard["DCBillboard"]
        USBBinaryObjectStore --> DCContainerId["DCContainerId"]
    end
    
    DCBillboard --> AlternateModes["Alternate Modes"]
    DCBillboard --> AdditionalInfo["Additional Info URL"]
    
    USBBillboardDevice --> EmptyConfiguration["Configuration with no interfaces"]
```

Sources: [umap2/dev/billboard.py:15-39](), [umap2/dev/billboard.py:41-91](), [umap2/core/usb_bos.py:12-38]()

The Billboard device implementation consists of:

1. **USBBillboardDevice** - Inherits from USBDevice and implements a USB Billboard Device Class. Unlike most USB devices, it contains a configuration with no interfaces, as it primarily communicates through device capability descriptors.

2. **USBBinaryObjectStore (BOS)** - Contains device capabilities including:
   - DCContainerId: Provides a unique container ID for the device
   - DCBillboard: Contains billboard-specific information

3. **DCBillboard** - A device capability descriptor that includes:
   - Additional information URL (accessible via a string descriptor)
   - Preferred alternate mode
   - Power information (vconn_power)
   - Configuration bitmap
   - List of alternate modes with corresponding string descriptors

The Billboard device provides a way for USB Type-C devices to communicate their capabilities to hosts, particularly when the device is in a state where its primary functionality isn't available (e.g., it needs more power or a specific alternate mode to function properly).

Sources: [umap2/dev/billboard.py:15-39](), [umap2/dev/billboard.py:41-91](), [umap2/core/usb_device_capability.py:13-128]()

## Hub Device

The USB Hub device simulates a standard USB hub, which allows multiple USB devices to connect to a single USB port on the host. Although the implementation details aren't provided in the given files, the hub device must adhere to the USB Hub Class specification.

```mermaid
graph TD
    subgraph "USB Hub Structure"
        USBHubDevice["USBHubDevice"] --> HubDescriptor["Hub Descriptor"]
        USBHubDevice --> StatusEndpoint["Status Change Endpoint"]
        USBHubDevice --> PortHandlers["Port Status/Control Handlers"]
    end
    
    PortHandlers --> PortStatus["Port Status"]
    PortHandlers --> PortFeature["Port Feature Control"]
    
    USBHubDevice --> HubRequests["Hub-specific Requests"]
    HubRequests --> GetHubStatus["Get Hub Status"]
    HubRequests --> GetPortStatus["Get Port Status"]
    HubRequests --> SetPortFeature["Set Port Feature"]
    HubRequests --> ClearPortFeature["Clear Port Feature"]
```

Sources: [tests/test_devices.py:218-225]()

The Hub device typically implements:

1. **Hub Descriptor** - Contains information about the hub, including:
   - Number of downstream ports
   - Power characteristics
   - Port indicators and other features

2. **Status Change Endpoint** - An interrupt endpoint that notifies the host of changes in port status

3. **Hub-specific Request Handlers** - Handlers for standard hub requests such as:
   - Getting hub status
   - Getting port status
   - Setting/clearing port features (e.g., power, reset, suspend)

4. **Port Status and Control** - Maintains and manages the state of each downstream port

## Integration with Umap2 Framework

All device types integrate with the Umap2 framework following the same architectural pattern:

```mermaid
graph TD
    subgraph "Device Creation and Testing"
        CommandLine["Command Line Tools"] --> EmulationApp["Umap2EmulationApp"]
        EmulationApp --> DeviceLoader["Device Loader"]
        DeviceLoader --> SpecificDevice["Specific Device Implementation"]
        DeviceLoader --> PHY["Physical Layer"]
        
        Testing["Test Framework"] --> DeviceTests["Device Tests"]
        DeviceTests --> TestApp["TestApp"]
        TestApp --> SpecificDevice
    end
    
    SpecificDevice --> USBDevice["USBDevice Base"]
    SpecificDevice --> DeviceConfigurations["Device Configurations"]
    SpecificDevice --> DeviceInterfaces["Device Interfaces"]
    DeviceInterfaces --> DeviceEndpoints["Device Endpoints"]
```

Sources: [tests/test_devices.py:112-158](), [tests/test_devices.py:242-255]()

All specialized device types are:

1. **Instantiated through the device loader** - Devices are loaded by name (`smartcard`, `billboard`, or `hub`)

2. **Tested with a common framework** - The `BaseDeviceTests` class provides common test functionality for all device types

3. **Integrated with physical layers** - All devices connect to USB hosts through a physical layer implementation (Facedancer, Raspdancer, or GadgetFS)

4. **Accessible through common command-line tools** - The `umap2emulate` tool can be used to emulate any of these device types for host testing

## Usage in Testing

These specialized device types are particularly useful in the following testing scenarios:

1. **Smartcard Reader Testing**:
   - Security testing of smartcard reader drivers
   - Validation of smartcard protocol implementation in hosts
   - Penetration testing of systems using smartcard authentication

2. **Billboard Device Testing**:
   - Testing USB Type-C alternate mode negotiation
   - Validating host handling of billboard descriptors
   - Testing USB Power Delivery implementations

3. **Hub Device Testing**:
   - Testing USB hub enumeration and port management
   - Validating hub driver implementations
   - Testing power management for USB hubs

## Conclusion

The "other device types" in Umap2 complete the spectrum of USB device emulation capabilities, enabling comprehensive testing of USB hosts against a wide range of device types. While some implementations like the Smartcard device may be incomplete, they provide a foundation for extending Umap2's capabilities for specialized testing scenarios.

For more information on how to use these devices in fuzzing operations, refer to the [Fuzzing Architecture](6) section of the documentation.

---

# Page: Physical Layer Implementations

# Physical Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [umap2/phy/facedancer/max342x_phy.py](umap2/phy/facedancer/max342x_phy.py)
- [umap2/phy/gadgetfs/gadgetfs_phy.py](umap2/phy/gadgetfs/gadgetfs_phy.py)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



The Physical Layer (PHY) in Umap2 provides the hardware interface between the emulated USB device and the actual USB host. This page documents the available physical layer implementations, their architecture, and how they interact with the Umap2 system. For information about specific device implementations that utilize these PHY layers, see [Device Implementations](#3).

## Overview

In Umap2, the physical layer sits between the emulated USB device logic and the actual USB host hardware. It translates the software-defined USB device characteristics into physical signals that can be understood by a real USB host, and vice versa. Umap2 supports three different physical layer implementations, each designed for different hardware platforms:

```mermaid
graph TD
    A["Umap2 Application"] --> B["USB Device Emulation"]
    B --> C["Physical Layer Interface"]
    C --> D1["Facedancer PHY"]
    C --> D2["Raspdancer PHY"]
    C --> D3["GadgetFS PHY"]
    D1 --> E1["MAX342x Chip via Serial"]
    D2 --> E2["MAX342x Chip via SPI"]
    D3 --> E3["Linux GadgetFS Driver"]
    E1 --> F["USB Host"]
    E2 --> F
    E3 --> F
```

Sources: [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py]()

## PHY Interface Architecture

All physical layer implementations in Umap2 inherit from the common `PhyInterface` abstract class, which defines the basic operations that any PHY must support.

```mermaid
classDiagram
    class PhyInterface {
        +connect(device)
        +disconnect()
        +run()
        +send_on_endpoint(ep_num, data)
        +stall_ep0()
        +ack_status_stage()
    }
    PhyInterface <|-- Max342xPhy
    PhyInterface <|-- RaspdancerPhy
    PhyInterface <|-- GadgetFsPhy
    
    class Max342xPhy {
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +service_irqs()
    }
    
    class RaspdancerPhy {
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +service_irqs()
    }
    
    class GadgetFsPhy {
        +_handle_ep0()
        +_setup_endpoints()
        +_open_endpoint_fd(ep)
    }
```

Sources: [umap2/phy/iphy.py](), [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py]()

## PHY Implementation Comparison

| Feature | Facedancer | Raspdancer | GadgetFS |
|---------|-----------|------------|----------|
| Hardware | Facedancer board with MAX342x | Raspberry Pi with MAX342x | Linux system with USB gadget support |
| Connection | Serial | SPI | File system |
| Performance | Moderate | High | High |
| Implementation Complexity | Low | Medium | High |
| Dependencies | Serial port | SPI, GPIO | Linux GadgetFS driver |
| OS Support | Any with serial port | Raspberry Pi | Linux |
| Kernel Requirements | None | None | >= v4.8 (or patched) |

Sources: [README.rst:74-91](), [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

## Facedancer PHY Implementation

The Facedancer PHY is the most commonly used physical layer in Umap2. It uses the MAX342x chip to communicate with the USB host via a serial port.

### Architecture

The Facedancer PHY implementation consists of two main components:
- `Facedancer` class: Handles the serial communication with the physical Facedancer board
- `Max342xPhy` class: Implements the PHY interface and controls the MAX342x chip

```mermaid
sequenceDiagram
    participant App as "Umap2 Application"
    participant PHY as "Max342xPhy"
    participant FD as "Facedancer"
    participant Host as "USB Host"
    
    App->>PHY: connect(device)
    PHY->>FD: writecmd(write_register_cmd)
    FD->>Host: USB Connect Signal
    Host->>FD: Setup Request
    FD->>PHY: IRQ (SETUP_DATA_AVAIL)
    PHY->>App: signal_setup_packet_received()
    App->>PHY: send_on_endpoint(0, data)
    PHY->>FD: writecmd(write_bytes_cmd)
    FD->>Host: Response Data
```

Sources: [umap2/phy/facedancer/max342x_phy.py:63-240]()

### MAX342x Registers

The MAX342x chip used by both Facedancer and Raspdancer has several registers that control USB communication:

| Register Name | Value | Description |
|--------------|-------|-------------|
| `ep0_fifo` | 0x00 | Endpoint 0 FIFO buffer |
| `ep1_out_fifo` | 0x01 | Endpoint 1 OUT FIFO buffer |
| `ep2_in_fifo` | 0x02 | Endpoint 2 IN FIFO buffer |
| `ep3_in_fifo` | 0x03 | Endpoint 3 IN FIFO buffer |
| `setup_data_fifo` | 0x04 | Setup data FIFO buffer |
| `endpoint_irq` | 0x0b | Endpoint interrupt register |
| `usb_control` | 0x0f | USB control register |
| `pin_control` | 0x11 | Pin control register |

Sources: [umap2/phy/facedancer/max342x_phy.py:13-38]()

## Raspdancer PHY Implementation

The Raspdancer PHY is designed for use with Raspberry Pi devices. It also uses the MAX342x chip but communicates with it via SPI instead of serial.

### Architecture

The implementation is very similar to the Facedancer PHY, with the main difference being the communication method (SPI instead of serial):

- `Raspdancer` class: Handles the SPI communication with the MAX342x chip
- `RaspdancerPhy` class: Implements the PHY interface and controls the chip

### Hardware Requirements

To use the Raspdancer PHY, you need:
- A Raspberry Pi
- The SPI-Py and GPIO Python libraries
- A properly connected MAX342x chip

```mermaid
graph TD
    A["RaspdancerPhy"] --> B["Raspdancer"]
    B --> C["SPI Communication"]
    B --> D["GPIO Control"]
    C --> E["MAX342x Chip"]
    D --> E
    E --> F["USB Host"]
```

Sources: [README.rst:210-213](), [umap2/phy/raspdancer/raspdancer.py:1-35](), [umap2/phy/raspdancer/raspdancer_phy.py:64-215]()

## GadgetFS PHY Implementation

The GadgetFS PHY uses the Linux GadgetFS driver to communicate with the USB host. This allows systems with USB hardware (like BeagleBone Black or Raspberry Pi Zero W) to directly emulate USB devices without additional hardware.

### Architecture

```mermaid
graph TD
    A["GadgetFsPhy"] --> B["Control File"]
    A --> C["Endpoint Files"]
    B --> D["Linux GadgetFS Driver"]
    C --> D
    C --> E1["InEpThread"]
    C --> E2["OutEpThread"]
    D --> F["USB Host"]
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:86-338]()

### Endpoint Threading Model

GadgetFS PHY uses separate threads for each endpoint to handle communication with the USB host. This is necessary because the endpoint files are blocking and don't support non-blocking I/O operations.

```mermaid
classDiagram
    class EndpointThread {
        +run()
        +io_op()
        +stop_evt
    }
    EndpointThread <|-- InEpThread
    EndpointThread <|-- OutEpThread
    
    class InEpThread {
        +queue
        +send(data)
        +handling_write()
        +io_op()
    }
    
    class OutEpThread {
        +read_size
        +io_op()
    }
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:341-401]()

### GadgetFS Requirements and Limitations

- Requires Linux kernel v4.8 or newer for proper functionality without patching
- Prior versions require a patched GadgetFS module
- Even with v4.8+, GadgetFS caches descriptors, which can limit fuzzing capabilities
- Supported platforms:
  - BeagleBone Black (Linux kernel 4.4.9+ with patched gadgetfs driver)
  - Raspberry Pi Zero W (Linux kernel 4.12.0-rc3+ without patches)
  - Other devices may work with Linux kernel 4.12.0-rc3+

Sources: [README.rst:73-91](), [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

## Common PHY Operations

All PHY implementations provide these essential operations:

| Operation | Description |
|-----------|-------------|
| `connect(device)` | Connects to a USB device and initiates physical connection to the host |
| `disconnect()` | Disconnects from the USB host |
| `run()` | Runs the main communication loop to handle host requests |
| `send_on_endpoint(ep_num, data)` | Sends data on a specific endpoint |
| `stall_ep0()` | Stalls endpoint 0 to indicate an error condition |
| `ack_status_stage()` | Acknowledges the status stage of a control transfer |

Sources: [umap2/phy/iphy.py](), [umap2/phy/facedancer/max342x_phy.py:121-176](), [umap2/phy/raspdancer/raspdancer_phy.py:103-167](), [umap2/phy/gadgetfs/gadgetfs_phy.py:143-338]()

## Troubleshooting PHY Issues

### Facedancer Issues

Common issues with the Facedancer PHY include:

1. **Outdated Firmware**: If you see errors like "struct.error: unpack requires a string argument of length 4", try updating the Facedancer firmware.
2. **Bad Driver State**: If unexpected data was sent to the Facedancer, it might lose synchronization. Remove and re-insert the USB cables on both sides of the Facedancer.
3. **Faulty USB Connection**: Sometimes the link quality is insufficient. Replace the USB cable and try a different USB port/hub.
4. **Faulty Hardware**: For hand-assembled Facedancer boards, check for loose connections or shorts.

Sources: [docs/troubleshooting.rst:1-35]()

### GadgetFS Issues

1. **Kernel Version**: Before kernel v4.8, a patched GadgetFS module is required.
2. **Descriptor Caching**: GadgetFS caches descriptors, limiting enumeration fuzzing capabilities unless using a patched kernel module.

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

---

# Page: Facedancer PHY

# Facedancer PHY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/phy/facedancer/max342x_phy.py](umap2/phy/facedancer/max342x_phy.py)
- [umap2/phy/gadgetfs/gadgetfs_phy.py](umap2/phy/gadgetfs/gadgetfs_phy.py)

</details>



The Facedancer PHY (Physical Layer) is a hardware interface implementation that enables Umap2 to communicate with USB hosts through MAX342x USB controller chips. This component provides the bridge between the software-defined USB device emulation and the physical USB connection to the host system. For other physical interfaces available in Umap2, see [Raspdancer PHY](#4.2) and [GadgetFS PHY](#4.3).

## 1. Overview

The Facedancer PHY implementation enables communication with a USB host through a MAX342x chip (such as MAX3420E/MAX3421E), which is typically connected via a serial interface. It provides register-level access to the chip, handles USB protocol operations, and processes interrupt requests to facilitate USB device emulation.

```mermaid
graph TD
    subgraph "Umap2 Software"
        App["Umap2 Application"]
        Dev["USB Device Emulation"]
        Max342xPhy["Max342xPhy Class"]
    end
    
    subgraph "Hardware"
        FacedancerHW["Facedancer Board"]
        MAX342x["MAX342x Chip"]
        USBHost["USB Host Computer"]
    end
    
    App --> Dev
    Dev --> Max342xPhy
    Max342xPhy --> FacedancerHW
    FacedancerHW --> MAX342x
    MAX342x <--> USBHost
    
    class Max342xPhy,MAX342x important
```

Sources: [umap2/phy/facedancer/max342x_phy.py:1-8]()

## 2. Class Structure

The `Max342xPhy` class implements the `PhyInterface` for Facedancer hardware. It provides methods for connecting USB devices, reading and writing chip registers, and handling endpoint data transfers.

```mermaid
classDiagram
    PhyInterface <|-- Max342xPhy
    Max342xPhy --> Facedancer
    Max342xPhy --> FacedancerCommand
    
    class PhyInterface {
        +app
        +connect(usb_device)
        +disconnect()
        +run()
        +send_on_endpoint(ep_num, data)
        +ack_status_stage()
    }
    
    class Max342xPhy {
        +device: Facedancer
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +service_irqs()
        +clear_irq_bit(reg, bit)
        +stall_ep0()
    }
    
    class Facedancer {
        +writecmd(cmd)
        +readcmd()
    }
    
    class FacedancerCommand {
        +app_num
        +command
        +data
    }
```

Sources: [umap2/phy/facedancer/max342x_phy.py:9-67](), [umap2/phy/facedancer/max342x_phy.py:64-66]()

## 3. MAX342x Register Management

The MAX342x chip has various registers for controlling USB operations. The `Regs` class enumerates these registers, while `USBCTL` and `PINCTL` define specific register bit masks.

| Register Name | Address | Purpose |
|---------------|---------|---------|
| ep0_fifo | 0x00 | Endpoint 0 FIFO buffer |
| ep1_out_fifo | 0x01 | Endpoint 1 OUT FIFO buffer |
| ep2_in_fifo | 0x02 | Endpoint 2 IN FIFO buffer | 
| ep3_in_fifo | 0x03 | Endpoint 3 IN FIFO buffer |
| setup_data_fifo | 0x04 | Setup data FIFO buffer |
| ep0_byte_count | 0x05 | Endpoint 0 byte count |
| usb_control | 0x0F | USB control register |
| function_address | 0x13 | Function address register |

Sources: [umap2/phy/facedancer/max342x_phy.py:13-38](), [umap2/phy/facedancer/max342x_phy.py:40-61]()

## 4. Initialization and Communication

The `Max342xPhy` class initializes communication with the Facedancer board through a serial port and sets up necessary command structures.

```mermaid
sequenceDiagram
    participant App as "Umap2 Application" 
    participant Phy as "Max342xPhy"
    participant FD as "Facedancer"
    participant Chip as "MAX342x Chip"
    
    App->>Phy: __init__(app, serial_port)
    Phy->>FD: Facedancer(serial_port)
    Phy->>Phy: init_commands()
    Phy->>Phy: enable()
    Phy->>FD: writecmd(enable_app_cmd)
    FD->>Chip: Command over serial
    Chip-->>FD: Response
    FD-->>Phy: Response
    Phy->>Phy: write_register(pin_control)
    Phy->>FD: writecmd(write_register_cmd)
    FD->>Chip: Command over serial
    Chip-->>FD: Response
    FD-->>Phy: Response
```

Sources: [umap2/phy/facedancer/max342x_phy.py:70-95]()

## 5. Register Access Operations

The Facedancer PHY provides methods to read and write MAX342x registers, which are crucial for controlling USB operations:

1. `read_register(reg_num, ack)` - Reads the value of a specific register
2. `write_register(reg_num, value, ack)` - Writes a value to a specific register
3. `read_bytes(reg, n)` - Reads multiple bytes from a register
4. `write_bytes(reg, data)` - Writes multiple bytes to a register

These operations use the `FacedancerCommand` class to communicate with the MAX342x chip through the serial interface.

Sources: [umap2/phy/facedancer/max342x_phy.py:96-151]()

## 6. USB Device Connection and Endpoint Handling

The PHY manages USB device connection states and handles data transfer through endpoints:

```mermaid
graph TD
    subgraph "Connection Management"
        Connect["connect(usb_device)"]
        Disconnect["disconnect()"]
    end
    
    subgraph "Endpoint Operations"
        SendOnEndpoint["send_on_endpoint(ep_num, data)"]
        ReadFromEndpoint["read_from_endpoint(ep_num)"]
        StallEp0["stall_ep0()"]
    end
    
    subgraph "Interrupt Handling"
        Run["run()"]
        ServiceIRQs["service_irqs()"]
        ClearIRQBit["clear_irq_bit(reg, bit)"]
    end
    
    Connect --> WriteReg1["write_register(Regs.usb_control, USBCTL.vbgate | USBCTL.connect)"]
    Disconnect --> WriteReg2["write_register(Regs.usb_control, USBCTL.vbgate)"]
    
    Run --> ServiceIRQs
    ServiceIRQs --> ReadReg["read_register(Regs.endpoint_irq)"]
    ReadReg --> ProcessSetupData["Process SETUP packet"]
    ReadReg --> ProcessEndpointData["Process endpoint data"]
    
    SendOnEndpoint --> SelectFIFO["Select appropriate FIFO register"]
    SendOnEndpoint --> WriteBytes["write_bytes(fifo_reg, data)"]
    SendOnEndpoint --> WriteByteCnt["write_register(bc_reg, len(data))"]
```

Sources: [umap2/phy/facedancer/max342x_phy.py:121-192]()

## 7. Interrupt Request Handling

The `service_irqs` method continuously polls the endpoint interrupt register and processes different types of interrupts:

1. Setup data available - Processes USB SETUP packets
2. OUT endpoint data available - Reads data received on OUT endpoints
3. IN endpoint buffer available - Signals the device that the host is ready to receive data

This method is called from the `run` method, which is the main loop of the PHY implementation.

The following diagram shows the interrupt handling flow:

```mermaid
flowchart TD
    Start["service_irqs()"] --> ReadIRQ["Read endpoint_irq register"]
    ReadIRQ --> CheckSetup{"SETUP data\navailable?"}
    CheckSetup -->|"Yes"| ClearSetupIRQ["Clear SETUP IRQ bit"]
    ClearSetupIRQ --> ReadSetupData["Read SETUP data from FIFO"]
    ReadSetupData --> HandleRequest["connected_device.handle_request()"]
    
    CheckSetup -->|"No"| CheckOut1{"OUT1 data\navailable?"}
    CheckOut1 -->|"Yes"| ReadEP1["Read data from endpoint 1"]
    ReadEP1 --> HandleDataAvailable["connected_device.handle_data_available()"]
    HandleDataAvailable --> ClearOut1IRQ["Clear OUT1 IRQ bit"]
    
    CheckOut1 -->|"No"| CheckIn2{"IN2 buffer\navailable?"}
    CheckIn2 -->|"Yes"| HandleBufferAvailable2["connected_device.handle_buffer_available(2)"]
    
    CheckIn2 -->|"No"| CheckIn3{"IN3 buffer\navailable?"}
    CheckIn3 -->|"Yes"| HandleBufferAvailable3["connected_device.handle_buffer_available(3)"]
    
    CheckIn3 -->|"No"| CheckStop{"Should stop?"}
    CheckStop -->|"Yes"| End["Exit loop"]
    CheckStop -->|"No"| ReadIRQ
```

Sources: [umap2/phy/facedancer/max342x_phy.py:193-239]()

## 8. Integration with Umap2

The Facedancer PHY integrates with Umap2 through the following mechanisms:

1. It is initialized by a Umap2 application that provides the required application context
2. It connects to a USB device emulation class that handles USB requests and data transfers
3. It signals USB events to the application and device through method calls
4. It processes USB requests from the host and forwards them to the device emulation

When a USB host sends a request, the following sequence occurs:

1. The MAX342x chip generates an interrupt
2. The `service_irqs` method detects the interrupt and reads the SETUP packet
3. The method signals the application that a SETUP packet was received
4. The method calls the connected device's `handle_request` method to process the request
5. If needed, the PHY sends a response back to the host through the appropriate endpoint

Sources: [umap2/phy/facedancer/max342x_phy.py:193-239]()

## 9. Limitations and Constraints

The Facedancer PHY implementation has certain limitations due to the MAX342x chip capabilities:

1. It supports a limited number of endpoints (EP0, EP1-OUT, EP2-IN, EP3-IN)
2. The FIFO buffer for each endpoint is limited to 64 bytes, requiring data to be split into chunks for larger transfers
3. The implementation uses a polling mechanism for interrupt detection, which may impact performance

The code includes comments indicating that some methods are implemented as "HACK" but necessary given the limitations of the MAX chips.

Sources: [umap2/phy/facedancer/max342x_phy.py:152-176](), [umap2/phy/facedancer/max342x_phy.py:178-187]()

---

# Page: Raspdancer PHY

# Raspdancer PHY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



## Purpose and Scope

This page documents the Raspdancer Physical Layer (PHY) implementation in Umap2. The Raspdancer PHY enables Umap2 to communicate with USB hosts using a Raspberry Pi with the MAX3420 USB peripheral controller. This implementation allows users to perform USB device emulation, scanning, and fuzzing operations without requiring a Facedancer board.

For information about other physical layer implementations, see:
- [Facedancer PHY](#4.1)
- [GadgetFS PHY](#4.3)

## Architecture Overview

The Raspdancer PHY serves as a bridge between the Umap2 core USB emulation framework and the physical USB host. It translates the abstract USB operations into specific hardware commands for the MAX3420 chip, which then handles the low-level USB signaling.

```mermaid
flowchart TB
    subgraph "Umap2 Framework"
        App["Umap2App Classes"]
        Device["USBDevice Classes"]
    end
    
    subgraph "Physical Layer"
        PhyInterface["PhyInterface"]
        RaspdancerPhy["RaspdancerPhy"]
        Raspdancer["Raspdancer Hardware Class"]
    end
    
    subgraph "Hardware"
        MAX3420["MAX3420 Chip"]
        RPi["Raspberry Pi"]
        USBHost["USB Host"]
    end
    
    App --> Device
    Device --> PhyInterface
    PhyInterface --> RaspdancerPhy
    RaspdancerPhy --> Raspdancer
    Raspdancer --> MAX3420
    RPi --> MAX3420
    MAX3420 --> USBHost
```

Sources: [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/raspdancer/raspdancer.py](), [README.rst:78-79]()

## Hardware Requirements

To use the Raspdancer PHY, you will need:

1. A Raspberry Pi (any model with GPIO pins)
2. A MAX3420 USB peripheral controller chip
3. SPI and GPIO connections between the Raspberry Pi and MAX3420
4. Python libraries: SPI-Py and RPi.GPIO

The MAX3420 chip serves as the USB device controller, while the Raspberry Pi controls it via SPI communication.

Sources: [README.rst:212-213](), [umap2/phy/raspdancer/raspdancer.py:4-5]()

## Implementation Components

The Raspdancer PHY implementation consists of two main classes:

```mermaid
classDiagram
    PhyInterface <|-- RaspdancerPhy
    RaspdancerPhy --> Raspdancer
    
    class PhyInterface {
        +connect(usb_device)
        +disconnect()
        +run()
    }
    
    class RaspdancerPhy {
        -device: Raspdancer
        -reply_buffer: str
        -retries: bool
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +send_on_endpoint(ep_num, data)
        +read_from_endpoint(ep_num)
        +service_irqs()
        +connect(usb_device)
        +disconnect()
        +run()
    }
    
    class Raspdancer {
        +__init__()
        +__del__()
        +transfer(data)
    }
```

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:64-215](), [umap2/phy/raspdancer/raspdancer.py:12-34]()

### Raspdancer Class

The `Raspdancer` class provides direct hardware communication with the MAX3420 chip through SPI:

- **Initialization**: Sets up GPIO pins and resets the MAX3420 chip
- **SPI Communication**: Provides a `transfer` method to send and receive data via SPI

Sources: [umap2/phy/raspdancer/raspdancer.py:12-34]()

### RaspdancerPhy Class

The `RaspdancerPhy` class implements the `PhyInterface` and provides USB protocol functionality:

- **Register Operations**: Methods to read and write MAX3420 registers
- **Endpoint Management**: Functions to send and receive data on USB endpoints
- **IRQ Handling**: Services interrupts from the MAX3420 chip for USB events

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:64-215]()

## MAX3420 Register Interface

The Raspdancer PHY communicates with the MAX3420 chip by reading and writing to its registers. The implementation defines register addresses and bit masks to control the chip's behavior.

```mermaid
flowchart TD
    subgraph "Register Classes"
        Regs["Regs Enumeration"]
        USBCTL["USBCTL Bits"]
        PINCTL["PINCTL Bits"]
    end
    
    subgraph "Register Operations"
        Read["read_register()"]
        Write["write_register()"]
        ReadBytes["read_bytes()"]
        WriteBytes["write_bytes()"]
    end
    
    subgraph "MAX3420 Registers"
        FIFOs["FIFO Registers\n(ep0_fifo, ep1_out_fifo, etc.)"]
        ByteCounts["Byte Count Registers\n(ep0_byte_count, etc.)"]
        Control["Control Registers\n(usb_control, pin_control, etc.)"]
        IRQs["IRQ Registers\n(endpoint_irq, usb_irq, etc.)"]
    end
    
    Regs --> FIFOs
    Regs --> ByteCounts
    Regs --> Control
    Regs --> IRQs
    
    USBCTL --> Control
    PINCTL --> IRQs
    
    Read --> FIFOs
    Read --> ByteCounts
    Read --> Control
    Read --> IRQs
    
    Write --> FIFOs
    Write --> ByteCounts
    Write --> Control
    Write --> IRQs
    
    ReadBytes --> FIFOs
    WriteBytes --> FIFOs
```

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:13-61](), [umap2/phy/raspdancer/raspdancer_phy.py:81-127]()

### Key Registers

| Register Name | Purpose |
|---------------|---------|
| ep0_fifo | FIFO for endpoint 0 data |
| ep1_out_fifo | FIFO for OUT data on endpoint 1 |
| ep2_in_fifo | FIFO for IN data on endpoint 2 |
| ep3_in_fifo | FIFO for IN data on endpoint 3 |
| setup_data_fifo | FIFO for USB setup packet data |
| usb_control | Controls USB connection state |
| pin_control | Controls interrupt pin behavior |
| endpoint_irq | Indicates pending endpoint interrupts |

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:13-37]()

## USB Communication Flow

The Raspdancer PHY handles USB communication by continuously polling for interrupts from the MAX3420 chip and processing them accordingly.

```mermaid
sequenceDiagram
    participant App as "Umap2 App"
    participant Device as "USB Device"
    participant PHY as "RaspdancerPhy"
    participant MAX as "MAX3420"
    participant Host as "USB Host"
    
    App->>PHY: connect(usb_device)
    PHY->>MAX: write_register(usb_control, connect)
    MAX->>Host: USB Connect
    
    loop Service IRQs
        PHY->>MAX: read_register(endpoint_irq)
        
        alt Setup Packet Available
            MAX->>PHY: PINCTL.setup_data_avail
            PHY->>MAX: read_bytes(setup_data_fifo)
            PHY->>Device: handle_request(data)
            Device->>PHY: send_on_endpoint(0, response)
            PHY->>MAX: write_bytes(ep0_fifo)
        else OUT Data Available
            MAX->>PHY: PINCTL.out1_data_avail
            PHY->>MAX: read_from_endpoint(1)
            PHY->>Device: handle_data_available(1, data)
        else IN Buffer Available
            MAX->>PHY: PINCTL.in2_buffer_avail
            PHY->>Device: handle_buffer_available(2)
            Device->>PHY: send_on_endpoint(2, data)
            PHY->>MAX: write_bytes(ep2_in_fifo)
        end
    end
    
    App->>PHY: disconnect()
    PHY->>MAX: write_register(usb_control, disconnect)
    MAX->>Host: USB Disconnect
```

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:169-215](), [umap2/phy/raspdancer/raspdancer_phy.py:103-110]()

## Usage

To use the Raspdancer PHY in Umap2, specify it with the `rd` identifier when running Umap2 commands:

```
$ umap2emulate -P rd -C keyboard
```

The Raspdancer PHY implementation provides the same functionality as other physical layers in Umap2, allowing you to:

1. Emulate USB devices
2. Scan USB hosts for device support
3. Perform vendor-specific device scanning
4. Conduct USB fuzzing operations

Sources: [README.rst:212-213]()

## Limitations

The Raspdancer PHY has some limitations due to the MAX3420 chip:

1. The FIFO buffer is limited to 64 bytes, requiring data to be sent in chunks
2. Only endpoints 0, 1, 2, and 3 are supported
3. Endpoint 1 is only for OUT transfers, while endpoints 2 and 3 are only for IN transfers

Sources: [umap2/phy/raspdancer/raspdancer_phy.py:129-163]()

## Common Issues and Troubleshooting

When using the Raspdancer PHY, you may encounter these common issues:

1. **SPI Communication Errors**: Ensure proper SPI connections between the Raspberry Pi and MAX3420
2. **Missing Python Libraries**: Install the required SPI-Py and RPi.GPIO libraries
3. **Permission Issues**: Make sure you have the necessary permissions to access SPI and GPIO devices

Sources: [docs/troubleshooting.rst:1-35](), [README.rst:212-213]()

---

# Page: GadgetFS PHY

# GadgetFS PHY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gadget/README.rst](gadget/README.rst)
- [gadget/inode.c-v4.4.9](gadget/inode.c-v4.4.9)
- [gadget/inode.c-v4.6_and_up](gadget/inode.c-v4.6_and_up)
- [gadget/start_gadgetfs_RaspiZeroW.sh](gadget/start_gadgetfs_RaspiZeroW.sh)
- [umap2/phy/facedancer/max342x_phy.py](umap2/phy/facedancer/max342x_phy.py)
- [umap2/phy/gadgetfs/gadgetfs_phy.py](umap2/phy/gadgetfs/gadgetfs_phy.py)

</details>



This document describes the GadgetFS physical layer (PHY) implementation in Umap2, which enables USB device emulation on Linux systems that support the USB Gadget subsystem. For information about other PHY implementations such as Facedancer or Raspdancer, see [Physical Layer Implementations](#4) and the respective subpages ([Facedancer PHY](#4.1) and [Raspdancer PHY](#4.2)).

## 1. Overview and Purpose

The GadgetFS PHY provides an interface between the Umap2 USB device emulation framework and the Linux kernel's USB Gadget subsystem. It enables Linux-based devices with USB gadget hardware support (such as BeagleBone Black or Raspberry Pi Zero W) to emulate various USB devices without requiring external USB device emulation hardware.

```mermaid
graph TD
    subgraph "Umap2 Framework"
        USBDevice["USB Device Emulation"]
        PHYInterface["PHY Interface"]
    end
    
    subgraph "Linux Kernel"
        GadgetFS["GadgetFS Kernel Module"]
        UDC["USB Device Controller"]
    end
    
    subgraph "Hardware"
        USBPort["USB Port"]
    end
    
    USBDevice --- PHYInterface
    PHYInterface --- GadgetFsPhy["GadgetFsPhy Class"]
    GadgetFsPhy --- GadgetFS
    GadgetFS --- UDC
    UDC --- USBPort
    USBPort --- Host["USB Host (Target)"]
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:1-24](), [gadget/README.rst:1-26]()

## 2. Architecture

The GadgetFS PHY implements a file-based interface to the USB Gadget subsystem. It maps USB control and endpoint operations to file operations in the `/dev/gadget` directory, which is created when mounting the GadgetFS module.

```mermaid
classDiagram
    class PhyInterface {
        +connect(device)
        +disconnect()
        +run()
        +send_on_endpoint(ep_num, data)
    }
    
    class GadgetFsPhy {
        -gadgetfs_dir
        -control_fd
        -control_filename
        -configured
        -ep_threads
        -in_ep_threads
        +connect(device)
        +disconnect()
        +run()
        +send_on_endpoint(ep_num, data)
        +send_on_ep0(data)
        +stall_ep0()
        +ack_status_stage()
        -_handle_ep0()
        -_setup_endpoints()
    }
    
    class EndpointThread {
        +ep
        +phy
        +stop_evt
        +run()
        +io_op()
    }
    
    class InEpThread {
        +queue
        +send(data)
        +handling_write()
        +io_op()
    }
    
    class OutEpThread {
        +read_size
        +io_op()
    }
    
    PhyInterface <|-- GadgetFsPhy
    EndpointThread <|-- InEpThread
    EndpointThread <|-- OutEpThread
    GadgetFsPhy -- EndpointThread
```

The GadgetFS PHY uses separate threads for each endpoint due to the blocking nature of endpoint file operations. This allows concurrent handling of multiple endpoints during device emulation.

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:86-142](), [umap2/phy/gadgetfs/gadgetfs_phy.py:341-401]()

## 3. Implementation Details

### 3.1 GadgetFS PHY Class

The `GadgetFsPhy` class implements the `PhyInterface` defined by Umap2. It provides methods for connecting/disconnecting USB devices, handling USB control requests, and transferring data through endpoints.

Key components of the implementation include:

- **Control endpoint management**: Handles EP0 (endpoint 0) operations for device enumeration and control
- **Endpoint file operations**: Reads and writes to the file descriptors provided by GadgetFS
- **Event handling**: Processes USB events such as setup packets, connect/disconnect events
- **Thread management**: Creates and manages threads for each endpoint

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:86-339]()

### 3.2 Endpoint Threading Model

Due to the blocking nature of GadgetFS endpoint file operations, the PHY creates a separate thread for each endpoint when a USB host connects to the device.

```mermaid
graph TD
    subgraph "GadgetFsPhy"
        Control["Control Thread (EP0)"]
        EPManagement["Endpoint Management"]
    end
    
    subgraph "Endpoint Threads"
        EP1["Thread for EP1"]
        EP2["Thread for EP2"]
        EPn["Thread for EPn..."]
    end
    
    Control --> EPManagement
    EPManagement --> EP1
    EPManagement --> EP2
    EPManagement --> EPn
    
    EP1 --> EPFile1["EP File in /dev/gadget"]
    EP2 --> EPFile2["EP File in /dev/gadget"]
    EPn --> EPFilen["EP File in /dev/gadget"]
    
    EPFile1 --> Kernel["Linux Kernel"]
    EPFile2 --> Kernel
    EPFilen --> Kernel
```

The PHY implements two specialized thread types:
1. `InEpThread`: Handles IN endpoints (device-to-host data transfer) with an internal queue
2. `OutEpThread`: Handles OUT endpoints (host-to-device data transfer) by reading from endpoint files

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:341-401]()

### 3.3 USB Event and Request Handling

The GadgetFS PHY handles USB events through a polling mechanism in its `run()` method. It uses `select()` to monitor the control endpoint file for events and then processes them accordingly:

```
Event Type        | Handling Method
--------------------|------------------
GFS_EV_NOP          | _handle_ep0_nop
GFS_EV_CONNECT      | _handle_ep0_connect
GFS_EV_DISCONNECT   | _handle_ep0_disconnect
GFS_EV_SETUP        | _handle_ep0_setup
GFS_EV_SUSPEND      | _handle_ep0_suspend
```

When a setup packet is received, the PHY processes it through the `_handle_ep0_setup` method, which reads the setup data and passes it to the connected device's `handle_request` method.

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:178-196](), [umap2/phy/gadgetfs/gadgetfs_phy.py:224-251]()

## 4. Setup and Configuration

### 4.1 Requirements

To use the GadgetFS PHY, the following requirements must be met:

1. A Linux-based system with USB OTG (On-The-Go) or USB Device Controller hardware
2. Kernel with GadgetFS module support
3. Root access for mounting and accessing GadgetFS

### 4.2 Kernel Module Considerations

For some use cases, especially when fuzzing USB enumeration, a patched version of the GadgetFS kernel module may be required:

```
Version                | Notes
----------------------|----------------------------------------------
Kernel v4.4.9          | Requires patched module (inode.c-v4.4.9)
Kernel v4.6 - v4.8     | Requires patched module (inode.c-v4.6_and_up)
Kernel v4.12.0-rc3+    | Works out-of-box for Raspberry Pi Zero W
```

Sources: [gadget/README.rst:28-60]()

### 4.3 Initialization

To initialize the GadgetFS PHY:

1. Load the GadgetFS kernel module:
   ```bash
   modprobe gadgetfs
   ```

2. Create and mount the GadgetFS directory:
   ```bash
   mkdir -p /dev/gadget
   mount -t gadgetfs none /dev/gadget
   ```

3. In your Umap2 application, specify GadgetFS as the PHY:
   ```bash
   umap2emulate -P gadgetfs -C [DEVICE_CLASS]
   ```

A convenience script is provided for these steps:

Sources: [gadget/start_gadgetfs_RaspiZeroW.sh:1-5](), [gadget/README.rst:78-96]()

## 5. Using the GadgetFS PHY in Umap2

### 5.1 Initialization

To create an instance of the GadgetFS PHY in Umap2:

```python
phy = GadgetFsPhy(app, gadgetfs_dir='/dev/gadget')
```

The `app` parameter is the Umap2 application instance, and `gadgetfs_dir` is the path where GadgetFS is mounted.

### 5.2 High-Speed Endpoint Handling

When emulating USB devices with high-speed support, the GadgetFS PHY automatically adjusts endpoint maximum packet sizes:

```python
def set_highspeed_endpoints(dev):
    for conf in dev.configurations:
        for iface in conf.interfaces:
            for ep in iface.endpoints:
                if ep.transfer_type == USBEndpoint.transfer_type_bulk:
                    ep.max_packet_size = ep._get_max_packet_size('highspeed')
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:72-83]()

### 5.3 Control File Detection

The GadgetFS PHY automatically detects the appropriate control file based on the USB controller driver:

```python
control_filenames = [
    'net2280',
    'gfs_udc',
    'pxa2xx_udc',
    'goku_udc',
    'sh_udc',
    'omap_udc',
    'musb-hdrc',
    'at91_udc',
    'lh740x_udc',
    'atmel_usba_udc',
    '20980000.usb',
    'fe980000.usb',
]
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:91-104]()

## 6. Limitations and Considerations

### 6.1 Kernel Module Limitations

The standard GadgetFS kernel module has some limitations that affect Umap2 usage:

1. **Setup request frame data**: Not supported by default, affecting some devices
2. **Disconnection handling**: In some cases, disconnections are not properly handled by the kernel module
3. **Enumeration fuzzing**: Requires a patched kernel module due to descriptor caching

### 6.2 Platform-Specific Considerations

Different platforms have specific requirements:

- **Raspberry Pi Zero W**: Works with kernel 4.12.0-rc3+ without patching; requires specific boot configuration
- **BeagleBone Black**: Recommended to use Robert C. Nelson's Linux kernel with the am33x-v4.7 branch

### 6.3 Performance and Security

- **Root access**: The GadgetFS PHY requires root privileges to operate
- **Threading overhead**: The multi-threaded architecture adds some overhead compared to hardware-based PHYs
- **USB speed support**: Performance depends on the hardware's USB controller capabilities

Sources: [gadget/README.rst:28-41]()

## 7. Comparison with Other PHY Implementations

The following table compares the GadgetFS PHY with other physical layer implementations in Umap2:

| Feature | GadgetFS PHY | Facedancer PHY | Raspdancer PHY |
|---------|--------------|----------------|----------------|
| Hardware Requirements | Linux device with USB gadget support | MAX342x chip and UART | Raspberry Pi with SPI |
| OS Requirements | Linux only | Any OS with serial support | Raspberry Pi OS |
| Connection Method | Direct via kernel | USB-to-Serial | SPI |
| Root Access | Required | Not required | Required |
| Speed | Native USB speed | Limited by serial connection | Limited by SPI bus |
| Multi-threading | Yes (one thread per endpoint) | No | No |

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:1-24](), [umap2/phy/facedancer/max342x_phy.py:1-16](), [gadget/README.rst:7-18]()

---

# Page: Applications and Command-line Tools

# Applications and Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/vid_pid_db.py](data/vid_pid_db.py)
- [setup.py](setup.py)
- [umap2/apps/base.py](umap2/apps/base.py)
- [umap2/apps/list_classes.py](umap2/apps/list_classes.py)
- [umap2/dev/vendor_specific.py](umap2/dev/vendor_specific.py)

</details>



This page documents the command-line applications that serve as the primary interface for users to interact with the Umap2 USB host security assessment tool. These applications provide functionality for device emulation, host scanning, and fuzzing capabilities. For information about the core USB components used by these applications, see [Core USB Components](#2), and for details about fuzzing architecture, see [Fuzzing Architecture](#6).

## 1. Overview of Application Framework

All Umap2 applications are built on a common application framework defined in the `Umap2App` base class. This class provides functionality for command-line argument parsing, loading physical interfaces, initializing USB devices, and setting up logging.

```mermaid
classDiagram
    class Umap2App {
        +options: dict
        +umap_class_dict: dict
        +umap_classes: list
        +logger: Logger
        +__init__(docstring)
        +get_logger()
        +load_phy(phy_string)
        +load_device(dev_name, phy)
        +get_user_device_kwargs()
        +signal_setup_packet_received()
        +should_stop_phy()
        +usb_function_supported()
    }
    
    Umap2App <|-- Umap2EmulationApp
    Umap2App <|-- Umap2ScanApp
    Umap2App <|-- Umap2VSScanApp
    Umap2App <|-- Umap2FuzzApp
    Umap2App <|-- Umap2MakeStagesApp
    Umap2App <|-- Umap2ListClassesApp
    Umap2App <|-- Umap2DetectOsApp
    
    class Umap2EmulationApp {
        +emulate()
        +run()
    }
    
    class Umap2ScanApp {
        +scan()
        +run()
    }
    
    class Umap2VSScanApp {
        +scan_vid_pid()
        +run()
    }
    
    class Umap2FuzzApp {
        +fuzz()
        +run()
    }
```

Sources: [umap2/apps/base.py:16-146]()

The `Umap2App` class provides several key functionalities:

1. **Command-line argument parsing** using the `docopt` library
2. **Logging setup** with configurable verbosity levels
3. **Physical interface loading** for different types (Facedancer, Raspdancer, GadgetFS)
4. **USB device loading** from built-in device classes or custom implementations
5. **Handler methods** for USB events and control flow

## 2. Command-line Applications

Umap2 provides several command-line applications that are registered as entry points in the Python package:

```mermaid
graph TD
    User["User"] --> |"Command Line"| Tools

    subgraph "Command Line Tools"
        Tools["umap2 Tools"] --> emulate["umap2emulate"]
        Tools --> scan["umap2scan"]
        Tools --> vsscan["umap2vsscan"]
        Tools --> fuzz["umap2fuzz"]
        Tools --> stages["umap2stages"]
        Tools --> kitty["umap2kitty"]
        Tools --> list["umap2list"]
        Tools --> detect["umap2detect"]
    end

    subgraph "Applications"
        emulate --> EmulateApp["Umap2EmulationApp"]
        scan --> ScanApp["Umap2ScanApp"]
        vsscan --> VSScanApp["Umap2VSScanApp"]
        fuzz --> FuzzApp["Umap2FuzzApp"]
        stages --> StagesApp["Umap2MakeStagesApp"]
        kitty --> KittyApp["Kitty Fuzzer"]
        list --> ListApp["Umap2ListClassesApp"]
        detect --> DetectApp["Umap2DetectOsApp"]
    end

    subgraph "Core Components"
        EmulateApp --> USB[("USB Core")]
        ScanApp --> USB
        VSScanApp --> USB
        FuzzApp --> USB
        StagesApp --> USB
        KittyApp --> USB
    end
```

Sources: [setup.py:27-36](), [umap2/apps/base.py:16-146]()

The following table summarizes the command-line tools available in Umap2:

| Command | Purpose | Application Class |
|---------|---------|------------------|
| `umap2emulate` | Emulate a specific USB device | `Umap2EmulationApp` |
| `umap2scan` | Scan a host for supported USB device types | `Umap2ScanApp` |
| `umap2vsscan` | Scan for vendor-specific device support | `Umap2VSScanApp` |
| `umap2fuzz` | Perform fuzzing of USB hosts | `Umap2FuzzApp` |
| `umap2stages` | Generate fuzzing stages | `Umap2MakeStagesApp` |
| `umap2kitty` | Run the Kitty fuzzer with stages | N/A (uses Kitty framework) |
| `umap2list` | List supported device classes | `Umap2ListClassesApp` |
| `umap2detect` | Detect host operating system | `Umap2DetectOsApp` |

Sources: [setup.py:27-36]()

### 2.1 Device Emulation (`umap2emulate`)

The `umap2emulate` tool allows users to emulate a USB device and connect it to a host. It loads the specified device type and physical interface, then runs the device emulation.

Basic usage:
```
umap2emulate -P PHYSICAL_INTERFACE -C DEVICE_TYPE [options]
```

The tool supports emulating any of the device types defined in Umap2's device dictionary:

```python
self.umap_class_dict = {
    'audio': ('audio', 'Headset'),
    'billboard': ('billboard', 'A billboard, requires USB 2.1 and higher'),
    'cdc_acm': ('cdc_acm', 'Abstract Control Model device (like serial modem)'),
    'cdc_dl': ('cdc_dl', 'Direct Line Control device (like modem)'),
    'ftdi': ('ftdi', 'USB<->RS232 FTDI chip'),
    'hub': ('hub', 'USB hub'),
    'keyboard': ('keyboard', 'Keyboard'),
    'mass_storage': ('mass_storage', 'Disk on key'),
    'mtp': ('mtp', 'Android phone'),
    'printer': ('printer', 'Printer'),
    'smartcard': ('smartcard', 'USB<->smart card interface'),
}
```

Sources: [umap2/apps/base.py:23-35]()

### 2.2 Host Scanning (`umap2scan`)

The `umap2scan` tool tests which USB device types are supported by a host by emulating each device type in succession and observing the host's response.

Basic usage:
```
umap2scan -P PHYSICAL_INTERFACE [options]
```

The tool iterates through the supported device types, emulating each one briefly to determine if the host recognizes and supports it.

### 2.3 Vendor-Specific Scanning (`umap2vsscan`)

The `umap2vsscan` tool scans a host for support of vendor-specific USB devices by trying different Vendor ID (VID) and Product ID (PID) combinations.

Basic usage:
```
umap2vsscan -P PHYSICAL_INTERFACE [options]
```

The tool uses a vendor-specific USB device implementation to test different VID/PID combinations against the host. It helps identify which vendor-specific devices are recognized by the host's drivers.

Sources: [umap2/dev/vendor_specific.py:14-229]()

### 2.4 Listing Device Classes (`umap2list`)

The `umap2list` command lists all the USB device classes supported by Umap2. It's a simple utility to help users know which device types they can emulate.

Basic usage:
```
umap2list [-v]
```

The `-v` (verbose) option provides additional descriptions of each device type.

```mermaid
sequenceDiagram
    participant User
    participant Umap2ListClassesApp
    participant Umap2App
    
    User->>Umap2ListClassesApp: umap2list [-v]
    Umap2ListClassesApp->>Umap2App: Inherit from Umap2App
    Umap2ListClassesApp->>Umap2ListClassesApp: run()
    Umap2ListClassesApp->>Umap2App: Access umap_classes
    Umap2ListClassesApp->>User: Print device classes
```

Sources: [umap2/apps/list_classes.py:1-36]()

### 2.5 Other Applications

The remaining applications serve specific functions:

- **`umap2detect`**: Attempts to determine the operating system of the connected host based on its USB behavior.
- **`umap2fuzz`**: Performs fuzzing of USB hosts by sending manipulated USB descriptors and data.
- **`umap2stages`**: Generates stages files for use in fuzzing, defining the sequence of operations.
- **`umap2kitty`**: Runs the Kitty fuzzer framework with the generated stages to perform comprehensive fuzzing.

## 3. Application Integration

The applications integrate with the rest of the Umap2 framework through the base `Umap2App` class, which provides methods for loading and interacting with physical interfaces and USB devices.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Umap2App"]
    end
    
    subgraph "Core Components"
        USB["USB Core/Device Classes"]
        PHY["Physical Interfaces"]
    end
    
    App -->|"load_device()"| USB
    App -->|"load_phy()"| PHY
    
    USB -->|"uses"| PHY
    PHY -->|"communicates with"| Host["USB Host"]
    
    subgraph "Key Methods"
        Methods["Application Methods:
        - load_phy()
        - load_device()
        - signal_setup_packet_received()
        - usb_function_supported()"]
    end
```

Sources: [umap2/apps/base.py:59-100]()

### 3.1 Loading Physical Interfaces

The `load_phy()` method is responsible for loading the appropriate physical interface based on a string parameter:

```python
def load_phy(self, phy_string):
    self.logger.info('Loading physical interface: %s' % phy_string)
    phy_arr = phy_string.split(':')
    phy_type = phy_arr[0]
    if phy_type == 'fd':
        self.logger.debug('Physical interface is facedancer')
        dev_name = phy_arr[1]
        s = Serial(dev_name, 115200, parity=PARITY_NONE, timeout=2)
        phy = Max342xPhy(self, s)
        return phy
    elif phy_type == 'rd':
        try:
            from umap2.phy.raspdancer.raspdancer_phy import RaspdancerPhy
            self.logger.debug('Physical interface is raspdancer')
            phy = RaspdancerPhy(self)
            return phy
        except ImportError:
            raise Exception('Raspdancer support misses spi module and/or gpio module.')
    elif phy_type == 'gadgetfs':
        self.logger.debug('Physical interface is GadgetFs')
        phy = GadgetFsPhy(self)
        return phy
    raise Exception('Phy type not supported: %s' % phy_type)
```

Sources: [umap2/apps/base.py:59-82]()

### 3.2 Loading USB Devices

The `load_device()` method loads a USB device implementation, either from the built-in device classes or from a custom file:

```python
def load_device(self, dev_name, phy):
    if dev_name in self.umap_classes:
        self.logger.info('Loading USB device %s' % dev_name)
        module_name = self.umap_class_dict[dev_name][0]
        module = importlib.import_module('umap2.dev.%s' % module_name)
    else:
        self.logger.info('Loading custom USB device from file: %s' % dev_name)
        dirpath, filename = os.path.split(dev_name)
        modulename = filename[:-3]
        if dirpath in sys.path:
            sys.path.remove(dirpath)
        sys.path.insert(0, dirpath)
        module = __import__(modulename, globals(), locals(), [], -1)
    usb_device = module.usb_device
    kwargs = self.get_user_device_kwargs()
    dev = usb_device(self, phy, **kwargs)
    return dev
```

Sources: [umap2/apps/base.py:84-100]()

### 3.3 Callback Mechanism

The `Umap2App` class includes callback methods that are called by the USB device implementations:

- `signal_setup_packet_received()`: Called when a setup packet is received from the host
- `usb_function_supported()`: Called when a USB device determines that it is supported by the host

These callbacks allow applications to react to events happening at the USB device level, such as determining whether a device is supported by the host during scanning.

Sources: [umap2/apps/base.py:120-146]()

## 4. Conclusion

The Umap2 command-line applications provide a user-friendly interface to the powerful USB emulation and testing capabilities of the framework. By building on a common base class, the applications maintain consistency while addressing specific use cases such as device emulation, host scanning, and fuzzing.

The applications serve as the bridge between the user and the core components of Umap2, making it accessible for security researchers and USB developers to test and evaluate USB host implementations.

---

# Page: Device Emulation

# Device Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/emulate.py](umap2/apps/emulate.py)
- [umap2/apps/makestages.py](umap2/apps/makestages.py)

</details>



## Purpose and Scope

This document explains how USB device emulation works in Umap2, focusing on the `umap2emulate` command-line tool and the underlying `Umap2EmulationApp` class. This functionality lets you emulate various USB devices when connected to a USB host system, providing a foundation for USB host security assessment. 

For information about other applications like host scanning, see [Host Scanning](#5.2) or for fuzzing capabilities, see [Fuzzing Architecture](#6).

## Device Emulation Architecture

The device emulation system follows a modular design that separates device behavior from physical connection details.

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["umap2emulate"]
    end
    
    subgraph "Application Layer"
        App["Umap2EmulationApp"]
    end
    
    subgraph "Device Layer"
        Dev["USBDevice"]
        CDC["USBCDCDevice"]
        HID["USBKeyboardDevice"]
        Mass["USBMassStorageDevice"]
        Other["Other Device Types"]
        
        Dev --> CDC
        Dev --> HID
        Dev --> Mass
        Dev --> Other
    end
    
    subgraph "Physical Layer"
        PHY["PhyInterface"]
        FD["Max342xPhy (Facedancer)"]
        RD["RaspdancerPhy"]
        GFS["GadgetFsPhy"]
        
        PHY --> FD
        PHY --> RD
        PHY --> GFS
    end
    
    CLI --> App
    App --> Dev
    App --> PHY
    Dev --> PHY
    PHY --> Host["USB Host"]
```

**Device Emulation System Components**

Sources: [umap2/apps/emulate.py:31-46]()

## Emulation Process

The device emulation process involves several steps from command execution to actual USB communication:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "umap2emulate"
    participant App as "Umap2EmulationApp"
    participant Device as "USBDevice"
    participant PHY as "Physical Layer"
    participant Host as "USB Host"

    User->>CLI: Run with parameters
    CLI->>App: Create and run app
    App->>App: get_fuzzer()
    App->>PHY: load_phy(phy_option)
    App->>Device: load_device(class_option, phy)
    
    App->>Device: connect()
    Device->>PHY: Connect to host
    PHY->>Host: Physical connection
    
    App->>Device: run()
    
    activate Device
    loop Until termination
        Host->>PHY: USB requests
        PHY->>Device: Forward requests
        Device->>PHY: USB responses
        PHY->>Host: Forward responses
    end
    deactivate Device
    
    Note over App,Device: Termination (Ctrl+C or error)
    
    App->>Device: disconnect()
    Device->>PHY: Disconnect from host
    PHY->>Host: End physical connection
```

**Device Emulation Sequence**

Sources: [umap2/apps/emulate.py:33-46]()

## Command Line Usage

The `umap2emulate` tool provides a straightforward interface for emulating USB devices. Here's a breakdown of its usage:

```
umap2emulate -P=PHY_INFO -C=DEVICE_CLASS [-q] [--vid=VID] [--pid=PID] [-v ...]
```

### Required Parameters

| Parameter | Description | Examples |
|-----------|-------------|----------|
| `-P, --phy` | Physical layer information | `fd:/dev/ttyUSB0` (Facedancer)<br>`gadgetfs` (Linux GadgetFS) |
| `-C, --class` | Device class to emulate or path to Python file with custom device class | `keyboard`, `mass_storage`, `cdc_acm`<br>`my_custom_device.py` |

### Optional Parameters

| Parameter | Description |
|-----------|-------------|
| `-q, --quiet` | Quiet mode (only print warnings/errors) |
| `--vid` | Override vendor ID |
| `--pid` | Override product ID |
| `-v, --verbose` | Increase verbosity level (can be used multiple times) |

Sources: [umap2/apps/emulate.py:2-25]()

## Usage Examples

### Emulating Standard Devices

To emulate a standard keyboard device using a Facedancer connected to `/dev/ttyUSB1`:

```bash
umap2emulate -P fd:/dev/ttyUSB1 -C keyboard
```

To emulate a CDC ACM (serial) device using Linux GadgetFS:

```bash
umap2emulate -P gadgetfs -C cdc_acm
```

### Emulating Custom Devices

To emulate a custom device defined in a Python file:

```bash
umap2emulate -P fd:/dev/ttyUSB1 -C /path/to/my_usb_device.py
```

Sources: [umap2/apps/emulate.py:20-24]()

## Implementation Details

The emulation process is implemented by the `Umap2EmulationApp` class in `umap2/apps/emulate.py`. This class inherits from the base `Umap2App` class and adds USB device emulation functionality.

```mermaid
classDiagram
    class Umap2App {
        +logger
        +options
        +load_phy(phy_string)
        +load_device(dev_name, phy)
        +run()
    }
    
    class Umap2EmulationApp {
        +run()
        +get_fuzzer()
    }
    
    class USBDevice {
        +app
        +phy
        +connect()
        +disconnect()
        +run()
        +handle_request()
    }
    
    class PhyInterface {
        +connect()
        +disconnect()
        +send()
        +recv()
    }
    
    Umap2App <|-- Umap2EmulationApp : inherits
    Umap2EmulationApp o-- USBDevice : loads
    Umap2EmulationApp o-- PhyInterface : loads
    USBDevice --> PhyInterface : uses
```

**Class Relationships in Device Emulation**

Sources: [umap2/apps/emulate.py:31-48]()

### Key Methods

The main methods involved in device emulation are:

1. `run()`: The main method that orchestrates the emulation process
2. `load_phy()`: Loads the appropriate physical layer implementation
3. `load_device()`: Loads the USB device class to emulate
4. `connect()`: Establishes a connection with the USB host
5. `disconnect()`: Terminates the connection with the USB host

The actual emulation is handled by the `run()` method of the loaded device class, which interacts with the USB host through the physical layer.

### Error Handling

The `run()` method includes comprehensive error handling to manage:

- User termination via keyboard interrupt
- Exceptions during connection or running phases
- Proper disconnection in all cases

Sources: [umap2/apps/emulate.py:33-46]()

## Supported Device Types

Umap2 supports emulating a wide range of USB device classes, including:

| Device Type | Description | Class Name |
|-------------|-------------|------------|
| CDC | Communication Device Class | `USBCDCDevice` |
| Mass Storage | USB storage devices | `USBMassStorageDevice` |
| Keyboard | HID keyboard | `USBKeyboardDevice` |
| Mouse | HID mouse | `USBMouseDevice` |
| Audio | USB audio devices | `USBAudioDevice` |
| Hub | USB hub | `USBHubDevice` |
| Smartcard | USB smartcard reader | `USBSmartcardDevice` |
| Billboard | Billboard device | `USBBillboardDevice` |
| MTP | Media Transfer Protocol | `USBMtpDevice` |
| Vendor-specific | Custom devices | `USBVendorSpecificDevice` |

For detailed information about specific device implementations, see [Device Implementations](#3).

## Related Applications

The emulation functionality is also used by other Umap2 applications:

### Stage Generation

The `umap2stages` tool extends the emulation capabilities for fuzzing preparation by capturing the sequence of USB communications in a stage file:

```bash
umap2stages -P fd:/dev/ttyUSB1 -C keyboard -s stages.json
```

This tool uses `Umap2MakeStagesApp` which inherits from `Umap2EmulationApp` and adds stage logging functionality.

Sources: [umap2/apps/makestages.py:26-42]()

## Summary

The device emulation functionality in Umap2 provides a flexible and extensible framework for emulating various USB devices. By separating the device behavior from the physical layer implementation, it allows for emulating different types of devices using different physical interfaces.

This capability forms the foundation for other Umap2 features like host scanning and fuzzing, making it a critical component of the overall USB host security assessment toolkit.

---

# Page: Host Scanning

# Host Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/scan.py](umap2/apps/scan.py)

</details>



## Purpose and Scope

The Host Scanning functionality in Umap2 allows users to discover which USB device types a target USB host supports. This is valuable for security assessments as it reveals which attack vectors might be viable against a particular host. The host scanning application systematically tests a variety of emulated USB devices against the target host and determines which ones are recognized.

For information about emulating specific devices, see [Device Emulation](#5.1). For vendor-specific scanning capabilities, see [Vendor-Specific Scanning](#5.3).

## Host Scanning Architecture

Umap2's host scanning feature is implemented in the `Umap2ScanApp` class, which inherits from the base `Umap2App` class. It works by iteratively testing different USB device implementations against a connected USB host.

```mermaid
graph TD
    User["User"] -->|"executes"| ScanCommand["umap2scan command"]
    ScanCommand -->|"instantiates"| ScanApp["Umap2ScanApp"]
    ScanApp -->|"loads"| PHY["Physical Layer (PHY)"]
    ScanApp -->|"iterates through"| DeviceClasses["Available Device Classes"]
    
    subgraph "For Each Device"
        DeviceClasses -->|"loads"| Device["USB Device Instance"]
        ScanApp -->|"connects"| Device
        Device -->|"sends descriptors via"| PHY
        PHY -->|"communicates with"| Host["USB Host"]
        Host -->|"responds to"| PHY
        PHY -->|"receives response via"| Device
        Device -->|"calls if supported"| Callback["usb_function_supported()"]
        Callback -->|"sets flag in"| ScanApp
        ScanApp -->|"disconnects"| Device
        ScanApp -->|"records result"| Results["Supported Devices List"]
    end
    
    ScanApp -->|"displays"| Summary["Summary of Supported Devices"]
```

Sources: [umap2/apps/scan.py:24-65]()

## The Umap2ScanApp Class

The `Umap2ScanApp` class is the core component of the host scanning functionality. It manages the scanning process and tracks which devices are supported by the host.

### Key Properties and Methods

| Method/Property | Purpose |
|-----------------|---------|
| `__init__` | Initializes the application with tracking variables |
| `usb_function_supported` | Callback method invoked when a device is determined to be supported |
| `run` | Main method that iterates through all device types and tests each one |
| `should_stop_phy` | Determines when to stop testing a particular device (timeout after 5 seconds) |

```mermaid
classDiagram
    Umap2App <|-- Umap2ScanApp
    
    class Umap2App {
        +umap_classes
        +load_phy(phy_info)
        +load_device(device_name, phy)
    }
    
    class Umap2ScanApp {
        -current_usb_function_supported: bool
        -start_time: float
        +__init__(options)
        +usb_function_supported(reason)
        +run()
        +should_stop_phy()
    }
```

Sources: [umap2/apps/scan.py:24-75]()

## Scanning Process

The scanning process follows a systematic approach to test each device type against the USB host:

1. The application loads the specified physical layer (PHY)
2. For each available device class:
   - A device instance is created
   - The device connects to the host via the PHY
   - The device runs its normal operation sequence
   - If the host recognizes and supports the device, the `usb_function_supported` callback is invoked
   - The device disconnects
   - The application records whether the device was supported
   - A short delay is added before testing the next device
3. Finally, a summary of all supported devices is displayed

```mermaid
sequenceDiagram
    participant User
    participant ScanApp as "Umap2ScanApp"
    participant PHY as "Physical Layer"
    participant Device as "USB Device"
    participant Host as "USB Host"
    
    User->>ScanApp: Execute umap2scan
    ScanApp->>PHY: load_phy(phy_info)
    
    loop For each device class
        ScanApp->>ScanApp: Reset support flag
        ScanApp->>ScanApp: Record start time
        ScanApp->>Device: load_device(device_name, phy)
        ScanApp->>Device: connect()
        Device->>PHY: Send device descriptors
        PHY->>Host: USB communication
        
        alt Host supports device
            Host->>PHY: Positive response
            PHY->>Device: Response data
            Device->>ScanApp: usb_function_supported()
            ScanApp->>ScanApp: Set support flag to True
        else Host doesn't support device or timeout
            ScanApp->>ScanApp: Check if 5 seconds passed
            ScanApp->>Device: disconnect()
        end
        
        ScanApp->>PHY: disconnect()
        ScanApp->>ScanApp: Record result
        ScanApp->>ScanApp: Wait 2 seconds
    end
    
    ScanApp->>User: Display summary of supported devices
```

Sources: [umap2/apps/scan.py:40-65]()

### Detection Mechanism

The detection mechanism relies on both explicit signals and timeouts:

1. When a USB device determines it's supported (typically based on host responses during enumeration), it calls the `usb_function_supported` callback.
2. If no definitive signal is received within 5 seconds, the application will terminate the test for that device.

This approach allows the scanner to detect devices that are supported even if they don't explicitly indicate support through the callback.

Sources: [umap2/apps/scan.py:31-37](), [umap2/apps/scan.py:66-75]()

## Command-line Usage

The host scanning functionality is accessed through the `umap2scan` command-line tool, which provides options for configuring the scan.

### Options

| Option | Description |
|--------|-------------|
| `-P, --phy PHY_INFO` | Specifies the physical layer to use (required) |
| `-v, --verbose` | Increases verbosity level |
| `-q, --quiet` | Quiet mode, only display warnings and errors |

### Physical Layer Specification

The `PHY_INFO` parameter can be one of:
- `fd:<serial_port>` - Use Facedancer connected to the specified serial port
- `gadgetfs` - Use GadgetFS (requires pre-mounting of GadgetFS)

### Example Usage

```
umap2scan -P fd:/dev/ttyUSB0 -q
```

This command scans the host connected to the Facedancer device on `/dev/ttyUSB0` using quiet mode.

Sources: [umap2/apps/scan.py:1-18](), [umap2/apps/scan.py:78-84]()

## Output and Interpretation

When running the host scanning tool, the output includes:
1. A list of each device being tested
2. Indication of whether each device is supported
3. A summary of all supported devices at the end

This information helps identify which USB device types can be used for further testing or exploitation of the target host. Understanding which devices a host supports is crucial for planning focused security assessments.

Sources: [umap2/apps/scan.py:41-64]()

---

# Page: Vendor-Specific Scanning

# Vendor-Specific Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/vsscan.py](umap2/apps/vsscan.py)

</details>



## Purpose and Scope

The Vendor-Specific Scanning functionality in Umap2 enables security researchers to scan USB hosts for supported vendor-specific devices. This feature helps identify which vendor-specific USB device identifiers (VID/PID combinations) are recognized by a host system, providing insights into potential attack surfaces. Unlike general host scanning (covered in [Host Scanning](#5.2)), which tests standard device classes, vendor-specific scanning focuses on specific vendor and product ID combinations.

## Architecture Overview

The Vendor-Specific Scanning component is implemented as a specialized application within the Umap2 framework. It leverages the core USB device emulation capabilities to present different vendor-specific device identifiers to a host system and monitors for support indicators.

### System Components

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["umap2vsscan command"]
    end
    
    subgraph "Application Layer"
        App["Umap2VSScanApp"]
        Session["_ScanSession"]
        DBEntry["DBEntry"]
    end
    
    subgraph "Device Layer"
        VSDevice["USBVendorSpecificDevice"]
    end
    
    subgraph "Physical Layer"
        PHY["PHY implementation"]
    end
    
    subgraph "External"
        DB["VID/PID Database"]
        USBHost["USB Host"]
    end
    
    CLI --> App
    App --> Session
    App --> DBEntry
    App --> VSDevice
    VSDevice --> PHY
    PHY --> USBHost
    DB --> App
```

Sources: [umap2/apps/vsscan.py:108-300](), [umap2/apps/vsscan.py:40-47]()

### Component Relationships

```mermaid
classDiagram
    class Umap2VSScanApp {
        -scan_session: _ScanSession
        -resume_file: string
        -between_delay: int
        -os: string
        +build_scan_session()
        +run()
        +usb_function_supported()
        +print_results()
    }
    
    class _ScanSession {
        -timeout: int
        -db: list~DBEntry~
        -supported: list~DBEntry~
        -unsupported: list~DBEntry~
        -supported_drivers: list~string~
        -no_response: dict
        -current: int
    }
    
    class DBEntry {
        -vid: int
        -pid: int
        -vendor_name: string
        -product_name: string
        -drivers: dict
        -constraints: list
        -info: dict
        -os: string
        +vidpid(): string
    }
    
    class USBVendorSpecificDevice {
        -vid: int
        -pid: int
        +connect()
        +run()
        +disconnect()
    }
    
    Umap2VSScanApp --> _ScanSession: contains
    Umap2VSScanApp --> DBEntry: processes
    Umap2VSScanApp --> USBVendorSpecificDevice: creates
```

Sources: [umap2/apps/vsscan.py:51-105](), [umap2/apps/vsscan.py:108-300]()

## Usage and Configuration

The Vendor-Specific Scanning feature is accessed through the `umap2vsscan` command-line tool, which offers several configuration options to customize the scanning process.

### Command-Line Options

| Option | Description |
|--------|-------------|
| `-P, --phy PHY_INFO` | Physical layer information (e.g., `fd:/dev/ttyUSB0` for Facedancer) |
| `-v, --verbose` | Increase verbosity level |
| `-q, --quiet` | Quiet mode - only print warning/error messages |
| `-d, --db DB_FILE` | VID/PID database file to use for scanning |
| `-s, --vid_pid VID:PID` | Specific VID:PID combination to scan |
| `-t, --timeout TIMEOUT` | Seconds to wait for host detection (default: 3) |
| `-r, --resume RESUME_FILE` | File to store/load scan session data |
| `-z, --single_step` | Wait for keypress between each test |
| `-b, --between DELAY` | Delay in seconds between tests |
| `-o, --os OS` | Specify the host OS (default: Linux) |
| `-e, --exhaustive` | Test all VID/PID combinations even if driver already supported |

Sources: [umap2/apps/vsscan.py:1-39]()

### Database File Format

The VID/PID database file is a Python module containing a `db` variable, which is a list of `DBEntry` objects. Each entry contains information about a specific vendor and product ID combination:

```python
# Example database entry
DBEntry(
    vid=0x1234,                        # Vendor ID
    pid=0x5678,                        # Product ID
    vendor_name='Example Vendor',      # Optional vendor name
    product_name='Example Product',    # Optional product name
    drivers={                          # Driver information per OS
        'Linux': 'example_driver',
        'Windows': 'example.sys'
    },
    constraints=[],                    # Optional constraints
    info={}                            # Additional information
)
```

Sources: [umap2/apps/vsscan.py:58-91]()

## Scanning Workflow

The vendor-specific scanning process follows a systematic approach to test multiple VID/PID combinations and identify which ones are supported by the host system.

```mermaid
flowchart TD
    Start["Start Scan"] --> BuildSession["Build Scan Session"]
    BuildSession --> LoadDB["Load VID/PID Database or Range"]
    LoadDB --> LoopStart["For each VID/PID entry"]
    
    LoopStart --> CheckExhaustive{"Exhaustive mode\nor new driver?"}
    CheckExhaustive -- "No" --> Skip["Skip entry\nIncrement count"]
    Skip --> LoopCheck
    
    CheckExhaustive -- "Yes" --> CreateDevice["Create USBVendorSpecificDevice\nwith VID/PID"]
    CreateDevice --> ConnectDevice["Connect device to host"]
    ConnectDevice --> WaitResponse["Wait for host response\n(up to timeout)"]
    
    WaitResponse --> CheckSupport{"Device\nsupported?"}
    CheckSupport -- "Yes" --> AddSupported["Add to supported list\nRecord driver info"]
    CheckSupport -- "No" --> NoAction["No action"]
    
    AddSupported --> Disconnect["Disconnect device"]
    NoAction --> Disconnect
    
    Disconnect --> Delay["Wait for delay\nor user input"]
    Delay --> LoopCheck["More entries?"]
    
    LoopCheck -- "Yes" --> LoopStart
    LoopCheck -- "No" --> PrintResults["Print scan results"]
    PrintResults --> End["End Scan"]
    
    ConnectDevice --> CheckHostAlive{"No setup packet\nreceived?"}
    CheckHostAlive -- "Yes" --> RecordNoResponse["Record as no response"]
    RecordNoResponse --> End
```

Sources: [umap2/apps/vsscan.py:222-269](), [umap2/apps/vsscan.py:270-277]()

## Key Operations

### Building the Scan Session

The scan session can be built from three different sources:
1. Resume file - continue a previously interrupted scan
2. Database file - scan using a predefined set of VID/PID combinations
3. Specific VID:PID ranges - scan a specific range of vendor and product IDs

```python
# Building from resume file
if resume_file and os.path.exists(resume_file):
    # Load existing scan session
    with open(resume_file, 'rb') as rf:
        scan_session = cPickle.load(rf)

# Building from VID:PID range
elif vid_pid:
    # Parse VID:PID (can include ranges like 1234-1236:5678-5680)
    build_db_from_vid_pid(vid_pid)

# Building from database file
elif db_file:
    load_db_from_file(db_file)
```

Sources: [umap2/apps/vsscan.py:176-195]()

### Testing Device Support

For each VID/PID combination, the application:
1. Creates a `USBVendorSpecificDevice` with the specific vendor and product IDs
2. Connects it to the host via the selected physical layer
3. Lets the device run until either:
   - The host indicates support (via USB requests)
   - The timeout period expires
4. Records the results and continues to the next device

```python
# For each entry in the database
device = USBVendorSpecificDevice(self, phy, vid, pid)
try:
    device.connect()
    device.run()
except:
    # Handle exceptions
device.disconnect()

# Check and record results
if current_usb_function_supported:
    # Add to supported list
    scan_session.supported.append(db_entry)
```

Sources: [umap2/apps/vsscan.py:243-261]()

### Detecting Device Support

The system determines that a vendor-specific device is supported when the host engages with it beyond basic enumeration. This is detected through the `usb_function_supported` callback, which is triggered when specific USB requests are observed.

Sources: [umap2/apps/vsscan.py:279-286]()

## Results and Interpretation

After completing the scan, the application displays:
1. The total number of supported devices found
2. A list of all supported devices with their details
3. A list of devices that received no response from the host

This information helps security researchers identify which vendor-specific devices the host recognizes and potentially which drivers are loaded for each device. This can reveal possible attack vectors or areas for further investigation.

```
----------------------------------------
Found 3 supported device(s) (out of 150):
0. vid:pid 05ac:1209, vendor: Apple, product: iPod Touch, driver: AppleUSBDevice
1. vid:pid 046d:c52b, vendor: Logitech, product: Unifying Receiver, driver: logitech_hidpp
2. vid:pid 1d6b:0002, vendor: Linux Foundation, product: Hub, driver: hub
----------------------------------------
```

Sources: [umap2/apps/vsscan.py:205-220]()

## Operating System Support

The vendor-specific scanner supports multiple operating systems, allowing researchers to specify which OS they are testing against. This affects the driver information displayed in the results and can also influence the scanning process when using the non-exhaustive mode (which skips devices with already-seen drivers).

Supported operating systems:
- Linux (default)
- Windows
- OSX
- QNX

Sources: [umap2/apps/vsscan.py:51-55](), [umap2/apps/vsscan.py:126-132]()

---

# Page: Other Applications

# Other Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/base.py](umap2/apps/base.py)
- [umap2/apps/list_classes.py](umap2/apps/list_classes.py)

</details>



## Purpose and Scope

This document covers the additional utility applications provided by Umap2 that are not part of the main emulation, scanning, or fuzzing functionalities. These utilities offer support for common tasks such as listing available device classes and detecting USB devices. For information about the main emulation application, see [Device Emulation](#5.1). For scanning applications, see [Host Scanning](#5.2) and [Vendor-Specific Scanning](#5.3).

## Overview of Utility Applications

Umap2 includes several supplementary command-line utilities that provide supporting functionality to the main applications:

```mermaid
graph TD
    subgraph "Utility Applications"
        list["umap2list"]
        detect["umap2detect"]
    end

    list -->|"Uses"| Umap2App["Umap2App Base Class"]
    detect -->|"Uses"| Umap2App
    
    Umap2App -->|"Access to"| DeviceClasses["Device Class Registry"]
    
    DeviceClasses --> Audio["Audio"]
    DeviceClasses --> Billboard["Billboard"]
    DeviceClasses --> CdcAcm["CDC ACM"]
    DeviceClasses --> CdcDl["CDC DL"]
    DeviceClasses --> Ftdi["FTDI"]
    DeviceClasses --> Hub["Hub"]
    DeviceClasses --> Keyboard["Keyboard"]
    DeviceClasses --> MassStorage["Mass Storage"]
    DeviceClasses --> Mtp["MTP"]
    DeviceClasses --> Printer["Printer"]
    DeviceClasses --> Smartcard["Smartcard"]
```

**Diagram: Umap2 Utility Applications Architecture**

Sources: [umap2/apps/base.py:1-147](), [umap2/apps/list_classes.py:1-36]()

## Umap2 List Classes Application

The `umap2list` utility provides a simple way to view all the USB device classes supported by Umap2. This is particularly useful for users who need to quickly check which device types can be emulated without exploring the codebase.

### Implementation

The `umap2list` command is implemented by the `Umap2ListClassesApp` class, which inherits from the base `Umap2App` class.

```mermaid
classDiagram
    Umap2App <|-- Umap2ListClassesApp
    
    class Umap2App {
        +umap_class_dict
        +umap_classes
        +get_logger()
        +load_phy()
        +load_device()
    }
    
    class Umap2ListClassesApp {
        +run()
    }
    
    note for Umap2App "Base class for all Umap2 applications\nContains device class registry"
    note for Umap2ListClassesApp "Lists supported USB device classes\nwith optional descriptions"
```

**Diagram: Umap2ListClassesApp Class Structure**

Sources: [umap2/apps/base.py:16-147](), [umap2/apps/list_classes.py:14-27]()

The key elements of this utility include:

1. The `Umap2App` base class maintains a dictionary (`umap_class_dict`) of all supported USB device classes with their descriptions.
2. The `Umap2ListClassesApp` provides a simple `run()` method that accesses this dictionary and displays the supported classes.
3. The application supports a verbose mode that shows detailed descriptions alongside each device class name.

### Usage

The utility is invoked via the command line:

```
umap2list [-v]
```

Where the `-v` or `--verbose` flag enables detailed descriptions of each device class.

### Output Examples

**Standard Output (without verbose flag):**
```
audio
billboard
cdc_acm
cdc_dl
ftdi
hub
keyboard
mass_storage
mtp
printer
smartcard
```

**Verbose Output (with -v flag):**
```
Device                Description
--------------------  ----------------------------------------------------
audio                 Headset
billboard             A billboard, requires USB 2.1 and higher
cdc_acm               Abstract Control Model device (like serial modem)
cdc_dl                Direct Line Control device (like modem)
ftdi                  USB<->RS232 FTDI chip
hub                   USB hub
keyboard              Keyboard
mass_storage          Disk on key
mtp                   Android phone
printer               Printer
smartcard             USB<->smart card interface
```

Sources: [umap2/apps/list_classes.py:16-27](), [umap2/apps/base.py:23-36]()

## Umap2 Detect Application

The `umap2detect` utility is designed to detect and identify USB devices connected to the system. Based on the system diagrams, this application appears to be part of the Umap2 toolset but specific implementation details are not provided in the files we've examined.

This utility would likely provide functionality for:

1. Detecting physical USB devices connected to the system
2. Identifying device characteristics such as vendor ID, product ID, and device class
3. Providing information that could be useful for emulation or fuzzing activities

## Device Class Support

The available USB device classes in Umap2, which can be viewed using the `umap2list` utility, include:

| Device Class | Description | Usage Scenario |
|--------------|-------------|----------------|
| audio | Headset | Audio input/output devices |
| billboard | Billboard (USB 2.1+) | Display information about supported alternate modes |
| cdc_acm | Abstract Control Model | Serial modem-like devices |
| cdc_dl | Direct Line Control | Modem devices |
| ftdi | FTDI Chip | USB to RS232 serial converters |
| hub | USB Hub | Device that expands a single USB port into multiple ports |
| keyboard | Keyboard | HID input device |
| mass_storage | Mass Storage | USB flash drives, external hard drives |
| mtp | Media Transfer Protocol | Android phones, digital cameras |
| printer | Printer | USB printers |
| smartcard | Smartcard Interface | Smart card readers |

Sources: [umap2/apps/base.py:23-36]()

## Relationship to Core Framework

These utility applications leverage the core Umap2 framework components but provide focused, specific functionality rather than the more complex operations of emulation, scanning, or fuzzing.

```mermaid
graph TD
    subgraph "Command Line Tools"
        Emulate["umap2emulate"]
        Scan["umap2scan"]
        VSScan["umap2vsscan"]
        Fuzz["umap2fuzz"]
        List["umap2list"]
        Detect["umap2detect"]
    end
    
    subgraph "Core Components"
        Umap2App["Umap2App Base Class"]
        USB["USB Core"]
        Devices["Device Implementations"]
        PHY["Physical Layers"]
    end
    
    List -->|"Uses"| Umap2App
    Detect -->|"Uses"| Umap2App
    
    Umap2App -->|"Access to"| USB
    Umap2App -->|"Can load"| Devices
    Umap2App -->|"Can load"| PHY
    
    class List,Detect highlight
```

**Diagram: Utility Applications in the Umap2 Framework**

Sources: [umap2/apps/base.py:16-147](), [umap2/apps/list_classes.py:1-36]()

## Key Implementation Details

The utility applications in Umap2 share several implementation characteristics:

1. **Inheritance from Base Class**: All applications inherit from the `Umap2App` base class, which provides common functionality such as option parsing, device loading, and physical interface handling.

2. **Command-Line Interface**: Applications use the `docopt` library for command-line argument parsing, providing a consistent interface across all Umap2 tools.

3. **Device Class Registry**: The base class maintains a registry of all supported USB device classes, which applications like `umap2list` can access to provide information to users.

4. **Modular Design**: The applications are designed to be modular and focused on specific tasks, leveraging shared code in the base class to minimize duplication.

Sources: [umap2/apps/base.py:16-147](), [umap2/apps/list_classes.py:1-36]()

## Summary

The utility applications in Umap2 provide important supporting functionality to the main emulation and testing features. The `umap2list` application offers a quick way to view the supported device classes, while other utilities like `umap2detect` appear to provide additional support functions. These applications leverage the common infrastructure provided by the `Umap2App` base class, ensuring consistency across the Umap2 toolset.

---

# Page: Fuzzing Architecture

# Fuzzing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/emulate.py](umap2/apps/emulate.py)
- [umap2/apps/makestages.py](umap2/apps/makestages.py)
- [umap2/fuzz/fuzz_engine.py](umap2/fuzz/fuzz_engine.py)

</details>



## Purpose and Scope

This document describes the fuzzing architecture used in Umap2, a USB host security assessment tool. This architecture enables systematic testing of USB host implementations for potential vulnerabilities through controlled input generation and manipulation. For information about running fuzzing tests, see [Running Fuzzing Tests](#6.3).

## Fuzzing Architecture Overview

The Umap2 fuzzing architecture combines USB device emulation with the Kitty fuzzing framework to create an effective USB host fuzzing system. The architecture follows a two-phase approach:

1. **Stage Generation**: Recording USB communication sequences during device emulation
2. **Fuzzing Execution**: Using the recorded stages to guide the fuzzing process

```mermaid
graph TD
    subgraph "Phase 1: Stage Generation"
        StageGen["umap2stages"]
        StageFile["Stage File"]
        StageLogger["StageLogger"]
    end
    
    subgraph "Phase 2: Fuzzing Execution"
        KittyFuzz["umap2kitty"]
        ClientFuzzer["ClientFuzzer"]
        Model["GraphModel"]
        Templates["Fuzzing Templates"]
        Controller["UmapController"]
        Target["ClientTarget"]
    end
    
    StageGen --> StageLogger
    StageLogger --> StageFile
    StageFile --> KittyFuzz
    KittyFuzz --> ClientFuzzer
    ClientFuzzer --> Model
    ClientFuzzer --> Target
    Templates --> Model
    Target --> Controller
    Controller --> USBHost["USB Host"]
```

Sources: [umap2/apps/makestages.py:1-51](), [umap2/fuzz/fuzz_engine.py:1-186]()

## Stage Generation

Stage generation is the process of recording valid USB communication sequences during device emulation. This creates a "roadmap" for the fuzzer to follow, ensuring that the fuzzing process focuses on meaningful interactions.

### Umap2Stages Tool

The `umap2stages` tool (implemented as `Umap2MakeStagesApp`) extends the standard device emulation functionality to record stages. It uses a `StageLogger` to capture the sequence of USB operations.

```mermaid
sequenceDiagram
    participant User as "User"
    participant StagesApp as "Umap2MakeStagesApp"
    participant StageLogger as "StageLogger"
    participant Device as "USB Device"
    participant Host as "USB Host"
    
    User->>StagesApp: "Run umap2stages"
    StagesApp->>StageLogger: "Create and start"
    StagesApp->>Device: "Load device"
    Device->>Host: "Connect to host"
    Host->>Device: "USB requests"
    Device->>StageLogger: "Log stages"
    Note over Device,StageLogger: Each USB interaction is logged as a stage
    StagesApp->>Device: "Disconnect after timeout"
    StageLogger->>File: "Write stages to file"
```

The stage generation process:

1. Runs a real USB device emulation
2. Logs each USB interaction (setup, enumeration, class-specific operations)
3. Disconnects after a timeout (default 5 seconds)
4. Outputs the stages to a file

Sources: [umap2/apps/makestages.py:25-42]()

## Fuzzing Engine

The fuzzing engine, implemented as `umap2kitty`, takes the stage file and uses it to guide the fuzzing process. It integrates the Kitty fuzzing framework to generate malformed USB messages.

### Architecture Components

```mermaid
classDiagram
    class ClientFuzzer {
        +model: GraphModel
        +target: ClientTarget
        +interface: WebInterface
        +set_model()
        +set_target()
        +set_interface()
    }
    
    class GraphModel {
        +stages: List~Template~
        +connect()
    }
    
    class Template {
        +name: String
        +fields: List~Field~
        +fuzzable: Boolean
    }
    
    class UmapController {
        +pre_disconnect_delay: Float
        +post_disconnect_delay: Float
        +transmit()
        +teardown()
    }
    
    class ClientTarget {
        +controller: UmapController
        +set_controller()
    }
    
    ClientFuzzer --> GraphModel
    ClientFuzzer --> ClientTarget
    GraphModel --> Template
    ClientTarget --> UmapController
```

Sources: [umap2/fuzz/fuzz_engine.py:149-174]()

### Model Generation

The fuzzing model is created from:

1. The stage file, which defines the sequence of operations
2. Templates for different USB message types

The model generation process:

1. Parse the stage file to get a dictionary of stages and their occurrence counts
2. For each stage, find the corresponding template
3. Add the template to the graph model with appropriate connections
4. For stages that appear multiple times, create "pseudo-templates" to represent repeated stages

Sources: [umap2/fuzz/fuzz_engine.py:50-131]()

## Fuzzing Templates

Templates define the structure of USB messages that can be fuzzed. Umap2 includes templates for various USB device classes:

| Template Module | Description |
|-----------------|-------------|
| audio           | USB Audio device messages |
| cdc             | Communication Device Class messages |
| enum            | USB enumeration messages |
| generic         | Generic USB messages |
| hid             | Human Interface Device messages |
| hub             | USB Hub messages |
| mass_storage    | Mass Storage device messages |
| smart_card      | Smart Card device messages |

Each template defines a specific message type with fields that can be mutated during fuzzing.

```mermaid
graph TD
    subgraph "Template Collection"
        Audio["Audio Templates"]
        CDC["CDC Templates"]
        Enum["Enumeration Templates"]
        Generic["Generic Templates"]
        HID["HID Templates"]
        Hub["Hub Templates"]
        MassStorage["Mass Storage Templates"]
        SmartCard["Smart Card Templates"]
    end
    
    subgraph "Template Structure"
        Template["Template"]
        Meta["Meta"]
        Field1["Field 1"]
        Field2["Field 2"]
        FieldN["Field N"]
    end
    
    Audio --> Template
    CDC --> Template
    Enum --> Template
    Generic --> Template
    HID --> Template
    Hub --> Template
    MassStorage --> Template
    SmartCard --> Template
    
    Template --> Meta
    Template --> Field1
    Template --> Field2
    Template --> FieldN
```

The templates are collected and used to build the fuzzing model, associating each stage name with its corresponding template.

Sources: [umap2/fuzz/fuzz_engine.py:29-47](), [umap2/fuzz/fuzz_engine.py:107-125]()

## Fuzzing Controller

The `UmapController` manages the communication between the fuzzer and the USB device being emulated. It handles:

1. Sending fuzzed USB messages to the host
2. Managing the connection and disconnection of the USB device
3. Controlling timing between tests to ensure accurate correlation between tests and failures

The controller implementation includes configurable delays before and after device disconnection. These delays help ensure that any crashes or failures in the USB host can be accurately attributed to specific test cases.

Sources: [umap2/fuzz/fuzz_engine.py:134-147]()

## Fuzzing Execution Flow

The complete fuzzing execution flow is as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Kitty as "umap2kitty"
    participant Fuzzer as "ClientFuzzer"
    participant Model as "GraphModel"
    participant Target as "ClientTarget"
    participant Controller as "UmapController"
    participant Host as "USB Host"
    
    User->>Kitty: "Run with stage file"
    Kitty->>Fuzzer: "Initialize"
    Kitty->>Model: "Create from stages"
    Kitty->>Target: "Create and configure"
    Target->>Controller: "Set controller"
    Fuzzer->>Model: "Set model"
    Fuzzer->>Target: "Set target"
    Fuzzer->>Fuzzer: "Start fuzzing"
    
    loop For each test case
        Fuzzer->>Model: "Get next message"
        Model->>Fuzzer: "Return fuzzed message"
        Fuzzer->>Target: "Transmit message"
        Target->>Controller: "Send to device"
        Controller->>Host: "Send USB message"
        Host->>Controller: "Respond"
        Controller->>Target: "Return response"
        Target->>Fuzzer: "Report result"
        
        alt If test completed
            Controller->>Host: "Disconnect device"
            Controller->>Controller: "Wait post_disconnect_delay"
            Controller->>Host: "Reconnect device"
        end
    end
```

Sources: [umap2/fuzz/fuzz_engine.py:149-186](), [umap2/apps/emulate.py:31-48]()

## Integration with Kitty Fuzzing Framework

Umap2's fuzzing architecture is built on top of the Kitty fuzzing framework. The integration provides:

1. A web interface for monitoring the fuzzing process
2. Detailed reporting of fuzzing results
3. Sophisticated mutation strategies for generating test cases
4. A client-server architecture that separates the fuzzing logic from the device emulation

The ClientFuzzer from Kitty is used as the main fuzzing engine, with custom extensions for USB-specific functionality.

Sources: [umap2/fuzz/fuzz_engine.py:16-20](), [umap2/fuzz/fuzz_engine.py:149-174]()

## Summary

The Umap2 fuzzing architecture provides a comprehensive framework for testing USB host implementations. By combining realistic device emulation with systematic fuzzing, it enables the discovery of potential vulnerabilities in USB hosts. The two-phase approach of stage generation followed by fuzzing execution ensures that the fuzzing process explores meaningful USB communication patterns while generating malformed inputs that could trigger implementation flaws.

---

# Page: Fuzzing Engine

# Fuzzing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/fuzz/fuzz_engine.py](umap2/fuzz/fuzz_engine.py)

</details>



## Introduction

The Fuzzing Engine is the core component of Umap2's USB fuzzing capabilities, providing a framework for systematically testing USB hosts by sending malformed or unexpected data. The engine integrates with the Kitty fuzzing framework to enable powerful and flexible fuzzing operations. This page documents the architecture, components, and operation of the fuzzing engine.

For information about specific fuzzing templates, see [Fuzzing Templates](#6.2). For details on running fuzzing tests, see [Running Fuzzing Tests](#6.3).

Sources: [umap2/fuzz/fuzz_engine.py:1-14]()

## Architecture Overview

The Umap2 fuzzing engine is built around Kitty's client-based fuzzing architecture, with specialized components for USB protocol fuzzing. The engine uses a graph-based model to represent the sequence of USB operations with templates that define the structure of USB messages.

```mermaid
graph TD
    subgraph "Fuzzing Engine"
        CF["ClientFuzzer"] -- "sets" --> M["Model"]
        CF -- "sets" --> T["Target"]
        CF -- "sets" --> I["Interface"]
        
        T -- "uses" --> C["UmapController"]
        M -- "contains" --> GM["GraphModel"]
        GM -- "connects" --> TM["Templates"]
    end
    
    subgraph "External Components"
        SF["Stage File"] -- "feeds" --> GM
        PT["Template Modules"] -- "provide" --> TM
        C -- "controls" --> PHY["Physical Layer"]
        PHY -- "communicates with" --> HOST["USB Host"]
        I -- "provides" --> UI["Web Interface"]
    end

    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CF,M,T,I,C,GM,TM,SF,PT,PHY,HOST,UI component;
```

The fuzzing engine has several key components:
- **ClientFuzzer**: The main fuzzing orchestrator
- **GraphModel**: Represents the sequence of operations to be fuzzed
- **Templates**: Define the structure of USB messages that can be mutated
- **UmapController**: Controls the physical connection to the USB host
- **WebInterface**: Provides monitoring and control capabilities

Sources: [umap2/fuzz/fuzz_engine.py:148-174]()

## Key Components

### ClientFuzzer

The `ClientFuzzer` is the central component of the fuzzing engine, responsible for coordinating the fuzzing process:

```mermaid
classDiagram
    class ClientFuzzer {
        +name: str
        +set_interface(interface)
        +set_model(model)
        +set_target(target)
        +start()
    }
    
    class ClientTarget {
        +name: str
        +set_controller(controller)
        +set_mutation_server_timeout(timeout)
    }
    
    class WebInterface {
    }
    
    class GraphModel {
        +name: str
        +connect(node1, node2)
    }
    
    class UmapController {
        +pre_disconnect_delay: float
        +post_disconnect_delay: float
    }
    
    ClientFuzzer --> WebInterface : uses
    ClientFuzzer --> GraphModel : uses
    ClientFuzzer --> ClientTarget : uses
    ClientTarget --> UmapController : uses
```

The `ClientFuzzer` is configured with:
- A model that describes the sequence of fuzzing operations
- A target that interacts with the USB host
- An interface for monitoring and controlling the fuzzing process

Sources: [umap2/fuzz/fuzz_engine.py:164-173]()

### GraphModel

The `GraphModel` represents the sequence of operations in the fuzzing process as a directed graph:

```mermaid
graph TD
    subgraph "Graph Model Example"
        S["Stage X"] --> T["Template X"]
        S --> P1["PseudoTemplate 1"]
        P1 --> T
        P1 --> P2["PseudoTemplate 2"]
        P2 --> T
        P2 --> P3["PseudoTemplate 3"]
        P3 --> T
    end
```

The graph model is constructed based on the stages identified during device emulation. Each stage can be repeated multiple times (controlled by the count parameter) before mutation, which allows the fuzzer to test different transitions between states.

Sources: [umap2/fuzz/fuzz_engine.py:65-104](), [umap2/fuzz/fuzz_engine.py:107-131]()

### Templates

Templates define the structure of USB messages that can be mutated during fuzzing. Umap2 includes templates for various USB device types:

| Template Module | Purpose |
|-----------------|---------|
| audio           | Templates for USB audio devices |
| cdc             | Templates for CDC (Communication Device Class) devices |
| enum            | Templates for USB enumeration process |
| generic         | Generic USB protocol templates |
| hid             | Templates for HID (Human Interface Device) devices |
| hub             | Templates for USB hub devices |
| mass_storage    | Templates for mass storage devices |
| smart_card      | Templates for smartcard devices |

The fuzzing engine enumerates all templates from these modules and uses them as needed based on the stages in the stage file.

Sources: [umap2/fuzz/fuzz_engine.py:23-24](), [umap2/fuzz/fuzz_engine.py:29-47](), [umap2/fuzz/fuzz_engine.py:116-124]()

### UmapController

The `UmapController` manages the physical connection to the USB host, handling actions like connecting, disconnecting, and sending data:

```mermaid
sequenceDiagram
    participant F as Fuzzer
    participant C as UmapController
    participant P as Physical Layer
    participant H as USB Host

    F->>C: pre_test()
    C->>P: Connect device
    P->>H: USB Connection
    F->>C: test(template)
    C->>P: Send fuzzed data
    P->>H: USB Messages
    F->>C: post_test()
    C->>C: Wait pre_disconnect_delay
    C->>P: Disconnect device
    P->>H: USB Disconnection
    C->>C: Wait post_disconnect_delay
```

The controller includes configurable delays before and after disconnecting the device, which helps ensure that test failures are correctly matched with the responsible mutation.

Sources: [umap2/fuzz/fuzz_engine.py:134-147]()

## Fuzzing Process

The fuzzing process involves several key steps:

1. **Stage File Generation**: Using `umap2stages` to record the sequence of operations during normal device emulation
2. **Template Enumeration**: Gathering templates from all relevant modules
3. **Graph Model Creation**: Building a graph model based on the stages in the stage file
4. **Fuzzing Execution**: Running the fuzzer with the constructed model

### Stage Processing

The fuzzing engine processes the stage file to identify the sequence of operations:

```mermaid
flowchart TD
    A["Read Stage File"] --> B["Count Stage Occurrences"]
    B --> C["For Each Stage"]
    C --> D{"Template Exists?"}
    D -- "Yes" --> E["Add to Graph Model"]
    D -- "No" --> F["Skip Stage"]
    E --> G["Apply Count Limitation"]
    G --> H["Connect in Graph"]
```

The stage file contains a list of stage names, which are matched against available templates. The engine counts how many times each stage appears and uses this to determine how many times to repeat the stage before mutation.

Sources: [umap2/fuzz/fuzz_engine.py:50-62](), [umap2/fuzz/fuzz_engine.py:107-131]()

## Usage

The fuzzing engine is primarily used through the `umap2kitty` command-line tool:

```
umap2kitty -s <stage-file> [-d <pre,post>] [-c <count>] [-k <options>]
```

Options:
- `-s --stage-file`: Path to the stage trace file from a Umap2 emulation run
- `-d --disconnect-delays`: Seconds to wait before and after disconnecting (format: `pre,post`)
- `-c --count`: Maximum number of times a stage might repeat before mutating
- `-k --kitty-options`: Options to pass to the Kitty fuzzer

Example:
```
umap2kitty -s stages.txt -d 0.5,1.0 -c 3 -k "-v --start-index 100"
```

The fuzzing engine can also be used programmatically by calling `get_fuzzer()` with appropriate options.

Sources: [umap2/fuzz/fuzz_engine.py:1-14](), [umap2/fuzz/fuzz_engine.py:150-174](), [umap2/fuzz/fuzz_engine.py:177-181]()

## Integration with Kitty Framework

The fuzzing engine integrates with the Kitty fuzzing framework, leveraging its capabilities for:
- Template-based fuzzing
- Mutation strategies
- Fuzzing session management
- Web interface for monitoring

The integration is implemented using Kitty's client-based fuzzing architecture, with Umap2-specific components for USB protocol handling.

```mermaid
graph TB
    subgraph "Kitty Framework"
        KF["Kitty Framework"]
        CF["ClientFuzzer"]
        CT["ClientTarget"]
        WI["WebInterface"]
        GM["GraphModel"]
        MT["Mutation Techniques"]
    end
    
    subgraph "Umap2 Components"
        UC["UmapController"]
        UT["USB Templates"]
        UP["Physical Layer"]
    end
    
    KF --- CF
    KF --- CT
    KF --- WI
    KF --- GM
    KF --- MT
    
    CF --> CT
    CT --> UC
    GM --> UT
    UC --> UP
```

The integration allows Umap2 to leverage Kitty's powerful fuzzing capabilities while providing specialized components for USB protocol testing.

Sources: [umap2/fuzz/fuzz_engine.py:16-21](), [umap2/fuzz/fuzz_engine.py:164-173]()

## Remote Control Interface

The fuzzing engine provides a remote control interface through an RPC server, allowing external tools to control the fuzzing process:

```mermaid
sequenceDiagram
    participant E as External Tool
    participant R as RPC Server
    participant F as Fuzzer

    E->>R: Connect to localhost:26007
    E->>R: start_fuzzing()
    R->>F: start_fuzzing()
    F->>R: status updates
    R->>E: status updates
    E->>R: pause_fuzzing()
    R->>F: pause_fuzzing()
```

This remote control capability enables integration with other tools and automated testing systems.

Sources: [umap2/fuzz/fuzz_engine.py:179-181]()

## Summary

The Umap2 Fuzzing Engine provides a powerful framework for USB host security testing by integrating with the Kitty fuzzing framework. Key features include:

1. Stage-based fuzzing process that follows real device behavior
2. Template-based message generation for various USB device types
3. Graph-based model for representing complex operation sequences
4. Configurable connection management for reliable test execution
5. Remote control interface for integration with other tools

The engine forms the core of Umap2's security testing capabilities, enabling comprehensive testing of USB host implementations.

---

# Page: Fuzzing Templates

# Fuzzing Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/fuzz/templates/audio.py](umap2/fuzz/templates/audio.py)
- [umap2/fuzz/templates/cdc.py](umap2/fuzz/templates/cdc.py)

</details>



## Purpose and Scope

This document describes the fuzzing templates used in Umap2's fuzzing architecture. Fuzzing templates define the structure of USB descriptors and messages that can be modified during USB host fuzzing operations. These templates leverage the Kitty fuzzing framework to create data structures that can be systematically mutated when testing USB hosts for security vulnerabilities.

For information about the overall fuzzing architecture and engine, see [Fuzzing Engine](#6.1). For details on running actual fuzzing tests, see [Running Fuzzing Tests](#6.3).

## Template Concept and Organization

Fuzzing templates in Umap2 define the structure of USB communications that will be mutated during fuzzing operations. These templates serve as blueprints for generating both valid and invalid USB messages.

```mermaid
graph TD
    subgraph "Fuzzing Template System"
        Templates["Templates Directory"]
        DeviceSpecific["Device-Specific Templates"]
        CommonModels["Common Model Components"]
        KittyFramework["Kitty Fuzzing Framework"]
    
        Templates --> |"Contains"| DeviceSpecific
        Templates --> |"Uses"| CommonModels
        DeviceSpecific --> |"Leverages"| KittyFramework
        CommonModels --> |"Leverages"| KittyFramework
    end

    subgraph "Device Templates"
        CDC["CDC Templates"]
        Audio["Audio Templates"]
        HID["HID Templates"]
        MassStorage["Mass Storage Templates"]
        Other["Other Device Templates"]
    end

    DeviceSpecific --> CDC
    DeviceSpecific --> Audio
    DeviceSpecific --> HID
    DeviceSpecific --> MassStorage
    DeviceSpecific --> Other
```

Sources: [umap2/fuzz/templates/cdc.py:1-115](), [umap2/fuzz/templates/audio.py:1-269]()

## Template Structure

Umap2 fuzzing templates are built using components from the Kitty fuzzing framework. These components allow for the creation of complex data structures that can be modified in various ways during fuzzing.

```mermaid
classDiagram
    class Template {
        +name: String
        +fields: List
    }
    
    class SubDescriptor {
        +name: String
        +descriptor_type: DescriptorType
        +fields: List
    }
    
    class KittyField {
        +name: String
        +value: Any
    }
    
    class UInt8 {
        +value: Integer
        +fuzzable: Boolean
    }
    
    class LE16 {
        +value: Integer
    }
    
    class RandomBytes {
        +min_length: Integer
        +max_length: Integer
    }
    
    Template "1" *-- "many" KittyField: contains
    SubDescriptor "1" *-- "many" KittyField: contains
    KittyField <|-- UInt8
    KittyField <|-- LE16
    KittyField <|-- RandomBytes
    KittyField <|-- SubDescriptor
```

Sources: [umap2/fuzz/templates/cdc.py:7-11](), [umap2/fuzz/templates/audio.py:5-10]()

### Key Template Components

Each template is composed of various field types that define how the data should be structured and how it can be mutated:

| Component Type | Description | Example Usage |
|----------------|-------------|---------------|
| `Template` | Top-level container for fields | `cdc_control_interface_descriptor` |
| `SubDescriptor` | Defines USB descriptor structure | USB interface descriptor |
| `UInt8` | 8-bit unsigned integer | bInterfaceNumber, bDescriptorType |
| `LE16` | 16-bit little-endian integer | wMaxPacketSize, bcdCDC |
| `RandomBytes` | Random byte sequence | Payload data |
| `BitField` | Bit-level data | bmCapabilities |
| `Container` | Groups related fields | Endpoints container |
| `List` | Ordered sequence of fields | Class-specific interfaces |
| `OneOf` | Selects one of multiple options | Alternative descriptor versions |
| `ForEach` | Applies fields to each element | Additional descriptor data |
| `ElementCount` | Counts elements in another field | bNumEndpoints |
| `SizeInBytes` | Calculates size of another field | wTotalLength |

Sources: [umap2/fuzz/templates/cdc.py:7-11](), [umap2/fuzz/templates/audio.py:5-10]()

## Device-Specific Templates

Umap2 provides templates for various USB device classes. Each template defines the structure of that specific device type according to the USB specification.

### CDC Templates

Communication Device Class (CDC) templates define the structure of communication devices such as modems and network adapters.

```mermaid
graph TD
    subgraph "CDC Templates"
        CDC_Control["cdc_control_interface_descriptor"]
        CDC_Notification["cdc_notification"]
    end
    
    subgraph "CDC Control Structure"
        Standard_Intf["Standard Interface Descriptor"]
        CS_Interfaces["Class-Specific Interfaces"]
        Endpoints["Endpoints"]
        
        CDC_Control --> Standard_Intf
        CDC_Control --> CS_Interfaces
        CDC_Control --> Endpoints
        
        CS_Interfaces --> Header["Header Functional Descriptor"]
        CS_Interfaces --> CallMgmt["Call Management Functional Descriptor"]
        CS_Interfaces --> ACM["Abstract Control Management Descriptor"]
        CS_Interfaces --> Union["Union Functional Descriptor"]
        CS_Interfaces --> Ethernet["Ethernet Networking Functional Descriptor"]
    end
```

The CDC templates include:

1. `cdc_control_interface_descriptor`: Defines the structure of a CDC control interface, including:
   - Standard interface descriptor
   - Class-specific interfaces (header, call management, etc.)
   - Endpoint descriptors

2. `cdc_notification`: Defines the structure of CDC notification messages

Sources: [umap2/fuzz/templates/cdc.py:14-113]()

### Audio Templates

Audio device templates define the structure of audio devices according to the USB Audio Class specification.

```mermaid
graph TD
    subgraph "Audio Templates"
        Audio_Control["audio_control_interface_descriptor"]
        Audio_Report["audio_report_descriptor"]
        Audio_HID["audio_hid_descriptor"]
    end
    
    subgraph "Audio Control Structure"
        AC_Standard["Standard AC Interface Descriptor"]
        CS_Interfaces["Class-Specific AC Interfaces"]
        
        Audio_Control --> AC_Standard
        Audio_Control --> CS_Interfaces
        
        CS_Interfaces --> Header["Header"]
        CS_Interfaces --> InputTerm["Input Terminal"]
        CS_Interfaces --> OutputTerm["Output Terminal"]
        CS_Interfaces --> MixerUnit["Mixer Unit"]
        CS_Interfaces --> SelectorUnit["Selector Unit"]
        CS_Interfaces --> FeatureUnit["Feature Unit"]
    end
```

The audio templates include:

1. `audio_control_interface_descriptor`: Defines the structure of an audio control interface
2. `audio_hid_descriptor`: Defines the HID descriptor for audio devices
3. `audio_report_descriptor`: Defines the report descriptor for audio HID devices

Sources: [umap2/fuzz/templates/audio.py:40-268]()

## Template Integration with Fuzzing Architecture

Templates are a key component in Umap2's fuzzing architecture, connecting to the stages generation and fuzzing execution processes.

```mermaid
graph TD
    subgraph "Fuzzing Architecture"
        Templates["Fuzzing Templates"]
        Stages["Stages Generation (umap2stages)"]
        KittyFuzzer["Kitty Fuzzer (umap2kitty)"]
        FuzzRunner["Fuzzing Runner (umap2fuzz)"]
        Controller["Umap Controller"]
        PHY["Physical Layer"]
        Host["USB Host"]
    end
    
    Templates --> |"Define Message Structure"| Stages
    Stages --> |"Creates Stages File"| KittyFuzzer
    FuzzRunner --> |"Controls"| KittyFuzzer
    KittyFuzzer --> |"Uses"| Templates
    KittyFuzzer --> |"Sends Commands"| Controller
    Controller --> |"Controls"| PHY
    PHY --> |"Communicates with"| Host
```

In this architecture:

1. Templates define the structure of USB messages that can be fuzzed
2. The stages generator uses these templates to create a sequence of messages
3. The Kitty fuzzer uses both the stages file and the templates to generate fuzzed messages
4. The controller and physical layer send these messages to the USB host

Sources: [umap2/fuzz/templates/cdc.py:1-115](), [umap2/fuzz/templates/audio.py:1-269]()

## Template Implementation Details

### Field Structure Example

Let's examine the structure of a template in more detail, using the CDC control interface descriptor as an example:

```
cdc_control_interface_descriptor = Template(
    name='cdc_control_interface_descriptor',
    fields=[
        SubDescriptor(...),  # Standard interface descriptor
        List(...),           # Class-specific interfaces
        Container(...)       # Endpoints
    ]
)
```

The template consists of three main sections:
1. A standard interface descriptor defining basic USB interface properties
2. A list of class-specific interfaces defining CDC-specific features
3. A container for endpoint descriptors

Each of these sections contains multiple fields that define specific aspects of the USB descriptor.

Sources: [umap2/fuzz/templates/cdc.py:14-104]()

### Fuzzing Capabilities

Templates include several mechanisms for fuzzing:

1. **Direct field mutation**: Fields marked as `fuzzable=True` (default) can be modified by the fuzzer
2. **Random bytes**: The `RandomBytes` field type can generate random data of varying lengths
3. **OneOf selection**: The `OneOf` field type allows selection from multiple alternatives
4. **ForEach application**: The `ForEach` field type applies modifications to each element

For example, the CDC template includes this fuzzing structure:

```
OneOf(
    fields=[
        Static(''),
        SubDescriptor(
            name='junk',
            descriptor_type=DescriptorType.cs_interface,
            fields=[
                UInt8(name='bDesciptorSubType', value=0x15),
                ForEach('bDesciptorSubType', fields=[
                    RandomBytes(name='junk', value='\x01', min_length=0, max_length=250),
                ])
            ]
        ),
    ]
)
```

This allows the fuzzer to either use an empty string or inject random junk data into the descriptor.

Sources: [umap2/fuzz/templates/cdc.py:75-89](), [umap2/fuzz/templates/audio.py:248-262]()

## Conclusion

Fuzzing templates in Umap2 provide a structured way to define USB communications that can be systematically modified during fuzzing operations. By leveraging the Kitty fuzzing framework, these templates enable comprehensive testing of USB hosts for security vulnerabilities across a variety of device types.

For information on how to use these templates in actual fuzzing tests, please refer to [Running Fuzzing Tests](#6.3).

---

# Page: Running Fuzzing Tests

# Running Fuzzing Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/emulate.py](umap2/apps/emulate.py)
- [umap2/apps/makestages.py](umap2/apps/makestages.py)

</details>



## Purpose

This document provides a technical guide to configuring and executing USB fuzzing tests using the Umap2 framework. It specifically covers the three main tools used in the fuzzing process: `umap2stages`, `umap2kitty`, and `umap2fuzz`. For more information about the fuzzing engine architecture, see [Fuzzing Engine](#6.1), and for details on the available fuzzing templates, see [Fuzzing Templates](#6.2).

## Fuzzing Workflow Overview

The USB fuzzing process in Umap2 consists of the following key steps:

```mermaid
flowchart TD
    A["umap2stages"] --> |"Generates"| B["Stages File"]
    B --> C["umap2kitty"]
    D["umap2fuzz"] --> |"Invokes"| C
    C --> |"Uses"| E["Client Fuzzer"]
    E --> |"Controls"| F["Umap Controller"]
    E --> |"Builds"| G["Graph Model"]
    G --> |"Based on"| H["Templates"]
    F --> |"Communicates via"| I["Physical Layer (PHY)"]
    I --> J["USB Host"]
    
    class A,B,C,D emphasize;
```

**Diagram: Umap2 Fuzzing Workflow**

Sources: [umap2/apps/makestages.py:1-52]()

## Stage Generation with umap2stages

The first step in the fuzzing process is to generate a stages file that defines the sequence of USB operations to be fuzzed.

### How Stage Generation Works

```mermaid
classDiagram
    Umap2EmulationApp <|-- Umap2MakeStagesApp
    Umap2MakeStagesApp --> StageLogger
    StageLogger --> "stage_file"
    
    class Umap2EmulationApp {
        load_phy()
        load_device()
        run()
    }
    
    class Umap2MakeStagesApp {
        start_time
        stage_file_name
        load_device()
        should_stop_phy()
    }
    
    class StageLogger {
        stage_file_name
        start()
    }
```

**Diagram: Stage Generation Architecture**

Sources: [umap2/apps/makestages.py:26-42](), [umap2/apps/emulate.py:31-48]()

### Using umap2stages

The `umap2stages` tool captures the sequence of USB operations between a device and a host by emulating a USB device and logging the stages of interaction.

**Command syntax:**

```
umap2stages -P=PHY_INFO -C=DEVICE_CLASS -s=FILE [-q] [--vid=VID] [--pid=PID] [-v ...]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-P`, `--phy PHY_INFO` | Specifies the physical layer (e.g., `fd:/dev/ttyUSB0` for Facedancer) |
| `-C`, `--class DEVICE_CLASS` | USB device class to emulate (e.g., keyboard, mass_storage) |
| `-s`, `--stage-file FILE` | Output file to store the generated stages |
| `-q`, `--quiet` | Quiet mode (only print warnings/errors) |
| `-v`, `--verbose` | Verbosity level (can be repeated for more verbosity) |
| `--vid VID` | Override the vendor ID |
| `--pid PID` | Override the product ID |

**Example usage:**

```bash
# Generate stages file for a USB keyboard device
umap2stages -P fd:/dev/ttyUSB0 -C keyboard -s keyboard_stages.json -v

# Generate stages file for a USB mass storage device with custom vendor/product IDs
umap2stages -P fd:/dev/ttyUSB0 -C mass_storage -s storage_stages.json --vid 0x1234 --pid 0x5678
```

The tool will emulate the specified device for a few seconds (default is more than 5 seconds) and log all USB interactions to the stages file. These interactions include device enumeration, configuration, and any data transfers that occur during the emulation.

Sources: [umap2/apps/makestages.py:1-24](), [umap2/apps/makestages.py:36-42]()

## Running Fuzzing Tests with umap2kitty

After generating a stages file, you can use `umap2kitty` to perform fuzzing based on those stages. This tool integrates with the Kitty fuzzing framework to generate fuzzed USB messages.

### Kitty Fuzzing Architecture

```mermaid
flowchart TD
    A["umap2kitty"] --> |"Initializes"| B["ClientFuzzer"]
    B --> |"Builds"| C["Graph Model"]
    C --> |"Based on"| D["Device Templates"]
    D --> E["Audio Templates"]
    D --> F["CDC Templates"]
    D --> G["Keyboard Templates"]
    D --> H["Mass Storage Templates"]
    B --> |"Controls"| I["Umap Controller"]
    I --> |"Sends fuzzed messages via"| J["Physical Layer (PHY)"]
    J --> K["USB Host"]
    
    A --> |"Uses"| L["Stages File"]
```

**Diagram: Kitty Fuzzing Architecture**

### Using umap2kitty

The `umap2kitty` tool runs the Kitty fuzzer with the stages file generated by `umap2stages`.

**Command syntax:**

```
umap2kitty -P=PHY_INFO -C=DEVICE_CLASS -s=STAGES_FILE [OPTIONS]
```

**Main options:**

| Option | Description |
|--------|-------------|
| `-P`, `--phy PHY_INFO` | Physical layer (must match what was used in stages generation) |
| `-C`, `--class DEVICE_CLASS` | USB device class (must match what was used in stages generation) |
| `-s`, `--stage-file FILE` | The stages file generated by umap2stages |
| `--fuzzer-options OPTIONS` | Options to pass to the Kitty fuzzer |
| `--delay DELAY` | Delay between test cases in seconds |
| `--templates TEMPLATES` | Comma-separated list of template names to fuzz |

**Example usage:**

```bash
# Run fuzzing with the generated keyboard stages file
umap2kitty -P fd:/dev/ttyUSB0 -C keyboard -s keyboard_stages.json

# Run fuzzing with specific templates and delay
umap2kitty -P fd:/dev/ttyUSB0 -C mass_storage -s storage_stages.json --templates storage,scsi --delay 1
```

The fuzzer will start sending fuzzed USB messages to the host based on the stages file and will monitor for any crashes or abnormal behavior.

## Advanced Fuzzing with umap2fuzz

For more comprehensive fuzzing, you can use the `umap2fuzz` tool, which combines the capabilities of `umap2stages` and `umap2kitty` with additional options for controlling the fuzzing process.

### Fuzzing Process Flow

```mermaid
sequenceDiagram
    participant User
    participant umap2fuzz
    participant umap2stages
    participant umap2kitty
    participant USBHost
    
    User->>umap2fuzz: Run fuzzing command
    umap2fuzz->>umap2stages: Generate stages
    umap2stages->>umap2fuzz: Return stages file
    umap2fuzz->>umap2kitty: Initialize fuzzer with stages
    umap2kitty->>USBHost: Send fuzzed USB messages
    USBHost->>umap2kitty: Response
    umap2kitty->>umap2fuzz: Report results
    umap2fuzz->>User: Display fuzzing results
```

**Diagram: Fuzzing Process Flow**

### Using umap2fuzz

The `umap2fuzz` tool provides a unified interface for running complete fuzzing campaigns.

**Command syntax:**

```
umap2fuzz -P=PHY_INFO -C=DEVICE_CLASS [OPTIONS]
```

**Main options:**

| Option | Description |
|--------|-------------|
| `-P`, `--phy PHY_INFO` | Physical layer information |
| `-C`, `--class DEVICE_CLASS` | USB device class to fuzz |
| `--auto-stages` | Automatically generate stages before fuzzing |
| `--stage-file FILE` | Use an existing stages file instead of generating one |
| `--mutation-options OPTIONS` | Control how mutations are applied during fuzzing |
| `--report-dir DIRECTORY` | Directory to store fuzzing reports |
| `--test-case-count COUNT` | Number of test cases to run |

**Example usage:**

```bash
# Run complete fuzzing campaign with automatic stage generation
umap2fuzz -P fd:/dev/ttyUSB0 -C keyboard --auto-stages --report-dir keyboard_fuzz_results

# Use existing stages file and run 1000 test cases
umap2fuzz -P fd:/dev/ttyUSB0 -C mass_storage --stage-file storage_stages.json --test-case-count 1000
```

## Interpreting Fuzzing Results

Umap2's fuzzing tools generate reports that can help identify potential vulnerabilities in USB host implementations. The results typically include:

1. **Test case information**: Details about each fuzzed message sent to the host
2. **Host responses**: Responses received from the host for each test case
3. **Anomalies**: Any unexpected behaviors or crashes detected during fuzzing
4. **Timing information**: Performance metrics for the fuzzing process

These reports can be analyzed to identify potential security issues in the USB host implementation. When an anomaly is detected, you can examine the specific test case that triggered it to understand the vulnerability better.

## Best Practices for USB Fuzzing

1. **Start with basic device types**: Begin fuzzing with simpler device types like keyboard or mass storage before moving to more complex ones.

2. **Use appropriate hardware**: Ensure your hardware setup can handle rapid USB connections/disconnections during fuzzing.

3. **Monitor the host**: Keep an eye on the host system during fuzzing to detect crashes or unexpected behavior that may not be captured in the fuzzing logs.

4. **Incremental fuzzing**: Target specific parts of the USB protocol rather than trying to fuzz everything at once.

5. **Reproducibility**: Save stages files and test case information to allow reproducing issues.

## Conclusion

Umap2 provides a comprehensive set of tools for fuzzing USB host implementations, from capturing interaction stages to generating and running fuzzed USB messages. By using the workflow described in this document, you can effectively test USB hosts for potential security vulnerabilities.

Sources: [umap2/apps/makestages.py:1-52](), [umap2/apps/emulate.py:1-58]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_devices.py](tests/test_devices.py)
- [umap2/core/usb.py](umap2/core/usb.py)
- [umap2/core/usb_bos.py](umap2/core/usb_bos.py)
- [umap2/core/usb_device_capability.py](umap2/core/usb_device_capability.py)
- [umap2/dev/billboard.py](umap2/dev/billboard.py)

</details>



This document provides essential information for developers who want to contribute to Umap2 or extend its functionality. It covers the testing framework used in the project and explains how to develop and test new components. For more detailed information about extending Umap2 with new device types, physical layers, or applications, see [Extending Umap2](#7.2).

## Testing Framework Overview

Umap2 includes a comprehensive testing framework based on Python's built-in `unittest` module. The framework is designed to verify that USB device emulations behave according to USB specifications and handle various requests correctly.

```mermaid
classDiagram
    class unittest_TestCase {
        +setUp()
        +tearDown()
        +assert_methods()
    }
    
    class BaseDeviceTests {
        -__dev_name__
        +_setUp()
        +send_control_message()
        +send_data_to_endpoint()
        +get_single_response()
        +testGetDeviceDescriptorConsistent()
        +testGetConfigurationDescriptorConsistent()
    }
    
    class DeviceSpecificTests {
        -__dev_name__ = "device_name"
        +setUp()
        +device_specific_tests()
    }
    
    class EventHandler {
        +events
    }
    
    class TestApp {
        +load_phy("test")
        +load_device(__dev_name__, phy)
    }
    
    class USBDevice {
        +handle_request()
        +handle_data_available()
    }
    
    unittest_TestCase <|-- DeviceSpecificTests : "inherits"
    BaseDeviceTests <|-- DeviceSpecificTests : "inherits"
    BaseDeviceTests --> EventHandler : "uses"
    BaseDeviceTests --> TestApp : "uses"
    TestApp --> USBDevice : "loads"
    DeviceSpecificTests --> USBDevice : "tests"
```

*Diagram: Umap2 Testing Framework Architecture*

Sources: [tests/test_devices.py:112-158]()

## Base Testing Class

The `BaseDeviceTests` class provides the foundation for all device-specific tests. It implements common testing functionality that applies to all USB device types.

Key methods include:

| Method | Purpose |
|--------|---------|
| `_setUp()` | Initializes the test environment with logger, event handler, and app |
| `send_control_message()` | Sends control messages to the device under test |
| `send_data_to_endpoint()` | Sends data to a specific endpoint on the device |
| `get_single_response()` | Gets and validates a response from the device |
| `_testGetDescriptorConsistent()` | Tests that descriptor responses are consistent across multiple requests |
| `testGetDeviceDescriptorConsistent()` | Tests consistency of device descriptors |
| `testGetConfigurationDescriptorConsistent()` | Tests consistency of configuration descriptors |

Sources: [tests/test_devices.py:112-158]()

## Device-Specific Test Classes

Each USB device type has its own test class that inherits from both `unittest.TestCase` and `BaseDeviceTests`. These classes implement device-specific tests.

```python
class AudioDeviceTests(unittest.TestCase, BaseDeviceTests):
    __dev_name__ = 'audio'
    
    def setUp(self):
        self._setUp()
```

The test framework includes tests for multiple device types:

| Test Class | Device Type |
|------------|-------------|
| `AudioDeviceTests` | USB Audio devices |
| `CdcAcmDeviceTests` | CDC ACM (Communication Device Class) devices |
| `FtdiDeviceTests` | FTDI serial devices |
| `HubDeviceTests` | USB Hub devices |
| `KeyboardDeviceTests` | USB Keyboard (HID) devices |
| `PrinterDeviceTests` | USB Printer devices |
| `SmartcardDeviceTests` | USB Smartcard devices |
| `BillboardDeviceTests` | USB Billboard devices |

Sources: [tests/test_devices.py:160-262]()

## Special Test Cases

Some device types have specialized test methods. For example, the `CdcAcmDeviceTests` class includes methods to test class-specific request handling:

```python
def _testClassRequestHandling(self, req, req_data=None, req_length=0, response_data=''):
    # Method implementation
    
def _testClassSetterGetter(self, set_req, get_req, data):
    # Method implementation
    
def testClassSettersAndGetters(self):
    # Tests various CDC class-specific setters and getters
```

Sources: [tests/test_devices.py:175-207]()

## Test Utilities

The testing framework provides several utility functions for creating USB control requests:

| Function | Purpose |
|----------|---------|
| `setup_request()` | Creates a USB setup request with specified parameters |
| `build_get_device_descriptor()` | Creates a request to get device descriptor |
| `build_get_configuration_descriptor()` | Creates a request to get configuration descriptor |
| `build_get_string_descriptor()` | Creates a request to get string descriptor |

Sources: [tests/test_devices.py:61-109]()

## Running Tests

To run the Umap2 tests, use Python's unittest framework:

```bash
# Run all tests
python -m unittest discover tests

# Run a specific test class
python -m unittest tests.test_devices.AudioDeviceTests

# Run a specific test method
python -m unittest tests.test_devices.AudioDeviceTests.testGetDeviceDescriptorConsistent
```

## Developing New USB Device Types

When developing a new USB device type for Umap2, you need to understand the relationship between the core USB components.

```mermaid
classDiagram
    class USBBaseActor {
        +app
        +phy
    }
    
    class USBDevice {
        +configurations
        +handle_request()
        +connect()
        +disconnect()
        +run()
    }
    
    class NewUSBDevice {
        +custom_properties
        +custom_capabilities
    }
    
    class USBConfiguration {
        +interfaces
        +get_descriptor()
    }
    
    class USBInterface {
        +endpoints
        +usb_class
        +get_descriptor()
    }
    
    class USBEndpoint {
        +number
        +direction
        +transfer_type
        +get_descriptor()
    }
    
    class USBBinaryObjectStore {
        +capabilities
        +get_descriptor()
    }
    
    class USBDeviceCapability {
        +cap_type
        +cap_data
        +get_descriptor()
    }
    
    USBBaseActor <|-- USBDevice : "inherits"
    USBDevice <|-- NewUSBDevice : "inherits"
    NewUSBDevice --> USBConfiguration : "has"
    NewUSBDevice --> USBBinaryObjectStore : "may have"
    USBBinaryObjectStore --> USBDeviceCapability : "has"
    USBConfiguration --> USBInterface : "has"
    USBInterface --> USBEndpoint : "has"
```

*Diagram: USB Device Implementation Architecture*

Sources: [umap2/dev/billboard.py:14-91](), [umap2/core/usb_bos.py:12-38](), [umap2/core/usb_device_capability.py:12-127]()

## Example: Billboard Device Implementation

The `USBBillboardDevice` class provides a good example of implementing a new USB device type. It demonstrates:

1. Inheriting from `USBDevice`
2. Setting up device descriptors
3. Creating configurations
4. Adding device capabilities

```python
class USBBillboardDevice(USBDevice):
    def __init__(self, app, phy, vid=0x8312, pid=0x8312, **kwargs):
        # Initialize with configurations
        configurations = [
            USBConfiguration(
                app=app,
                phy=phy,
                index=0x1,
                string='Billboard configuration',
                interfaces=[],
                attributes=0xc0,
                max_power=0xfa
            )
        ]
        
        # Call parent constructor with device parameters
        super(USBBillboardDevice, self).__init__(
            app=app,
            phy=phy,
            device_class=USBClass.Billboard,
            # other parameters...
        )
        
        # Set device-specific properties
        self.usb_spec_version = 0x0210
        self.bos = USBBinaryObjectStore(app, phy, capabilities=[
            DCContainerId(app, phy, container_id=b'UMAP2-BILL-12345'),
            DCBillboard(
                # Billboard capability parameters...
            )
        ])
```

Sources: [umap2/dev/billboard.py:41-91]()

## Testing Best Practices

When developing for Umap2, follow these testing best practices:

1. **Write tests first**: Consider a test-driven development approach, writing tests before implementing features.

2. **Test descriptor consistency**: Always verify that descriptors are consistent when requested multiple times.

3. **Test standard and class-specific requests**: Ensure your device correctly handles both standard USB requests and any class-specific requests.

4. **Verify data transfers**: Test that data can be correctly sent to and received from your device's endpoints.

5. **Test error handling**: Make sure your device correctly handles invalid requests with appropriate stall or error responses.

6. **Create dedicated test class**: For each new device type, create a corresponding test class that inherits from `BaseDeviceTests`.

7. **Test all configurations**: If your device has multiple configurations, test that each one works correctly.

## Common Test Patterns

When writing tests for a new device type, you'll typically want to test:

1. Device descriptor retrieval and consistency
2. Configuration descriptor retrieval and consistency
3. String descriptor retrieval
4. Setting device configuration
5. Device-specific functionality
6. Error handling for invalid requests

The `_testGetDescriptorConsistent` method in `BaseDeviceTests` provides a pattern for testing descriptor consistency:

```python
def _testGetDescriptorConsistent(self, request, response_length):
    self.device.handle_request(request)
    ev1 = self.get_single_response(0, response_length)
    self.device.handle_request(request)
    ev2 = self.get_single_response(0, response_length)
    self.assertEqual(ev1.data, ev2.data)
    return ev2.data
```

Sources: [tests/test_devices.py:141-147]()

## Conclusion

The Umap2 testing framework provides a solid foundation for ensuring that emulated USB devices work correctly and according to specifications. By following the patterns established in the existing code and tests, you can develop and test new device types that integrate seamlessly with the Umap2 system.

For information on extending Umap2 with new device types, physical layers, or applications, see [Extending Umap2](#7.2). For details on the fuzzing architecture, see [Fuzzing Architecture](#6).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_devices.py](tests/test_devices.py)
- [umap2/core/usb.py](umap2/core/usb.py)
- [umap2/core/usb_bos.py](umap2/core/usb_bos.py)
- [umap2/core/usb_device_capability.py](umap2/core/usb_device_capability.py)
- [umap2/dev/billboard.py](umap2/dev/billboard.py)

</details>



This document explains the testing framework used in Umap2 for validating USB device emulation functionality. The testing framework provides a structured approach to verify that emulated USB devices behave as expected according to the USB specifications. For information about extending Umap2 with new functionality, see [Extending Umap2](#7.2).

## Testing Framework Overview

Umap2's testing framework is built on Python's standard `unittest` module and provides a systematic way to test various aspects of USB device emulation without requiring physical hardware. The framework includes test classes for all supported device types and provides common testing utilities to check descriptor consistency, request handling, and endpoint communication.

```mermaid
classDiagram
    unittest.TestCase <|-- BaseDeviceTests
    BaseDeviceTests <|-- AudioDeviceTests
    BaseDeviceTests <|-- CdcAcmDeviceTests
    BaseDeviceTests <|-- FtdiDeviceTests
    BaseDeviceTests <|-- HubDeviceTests
    BaseDeviceTests <|-- KeyboardDeviceTests
    BaseDeviceTests <|-- PrinterDeviceTests
    BaseDeviceTests <|-- SmartcardDeviceTests
    BaseDeviceTests <|-- BillboardDeviceTests
    
    BaseDeviceTests --> "EventHandler" : uses
    BaseDeviceTests --> "TestApp" : uses
    TestApp --> "USBDevice" : loads
    EventHandler --> "SendDataEvent" : handles
    EventHandler --> "StallEp0Event" : handles
    
    class BaseDeviceTests {
        +_setUp()
        +send_control_message()
        +send_data_to_endpoint()
        +get_single_response()
        +_testGetDescriptorConsistent()
        +testGetDeviceDescriptorConsistent()
        +testGetConfigurationDescriptorConsistent()
    }
    
    class TestApp {
        +load_phy()
        +load_device()
    }
    
    class EventHandler {
        +events
    }
```

Sources: [tests/test_devices.py:112-158]()

## Core Testing Infrastructure

### BaseDeviceTests Class

The `BaseDeviceTests` class serves as the foundation for all device-specific tests in Umap2. This class provides common testing functionality and is inherited by all device test classes.

Key methods in `BaseDeviceTests` include:

| Method | Purpose |
|--------|---------|
| `_setUp()` | Initializes the test environment with a logger, event handler, and test app |
| `send_control_message()` | Sends a control transfer to the device under test |
| `send_data_to_endpoint()` | Sends data to a specific endpoint on the device |
| `get_single_response()` | Retrieves and validates a response from the device |
| `_testGetDescriptorConsistent()` | Verifies that descriptor responses are consistent across multiple requests |
| `testGetDeviceDescriptorConsistent()` | Tests consistency of device descriptor responses |
| `testGetConfigurationDescriptorConsistent()` | Tests consistency of configuration descriptor responses |

When a test is set up, the `BaseDeviceTests._setUp()` method creates the testing infrastructure:

```python
def _setUp(self):
    self.logger = get_test_logger()
    self.events = EventHandler()
    self.app = TestApp(event_handler=self.events)
    self.logger.info('Starting test: %s' % self._testMethodName)
    self.phy = self.app.load_phy('test')
    self.device = self.app.load_device(self.__dev_name__, self.phy)
```

Sources: [tests/test_devices.py:112-122]()

### Test Execution Flow

The following diagram illustrates the typical flow of a Umap2 device test:

```mermaid
sequenceDiagram
    participant "Test" as Device Test
    participant "BaseDeviceTests" as Base Tests
    participant "TestApp" as Test App
    participant "USBDevice" as USB Device
    participant "TestPhy" as Test PHY
    participant "EventHandler" as Event Handler
    
    Device Test->>Base Tests: setUp()
    Base Tests->>Event Handler: create EventHandler
    Base Tests->>Test App: create TestApp
    Test App->>Test PHY: load_phy('test')
    Test App->>USB Device: load_device(__dev_name__, phy)
    
    Device Test->>Base Tests: send_control_message(data)
    Base Tests->>USB Device: handle_request(data)
    USB Device-->>Test PHY: send_data
    Test PHY-->>Event Handler: SendDataEvent
    
    Device Test->>Base Tests: get_single_response()
    Base Tests->>Event Handler: retrieve event
    Event Handler-->>Base Tests: return SendDataEvent
    Base Tests-->>Device Test: return event data
```

Sources: [tests/test_devices.py:124-139]()

## Device-Specific Tests

Umap2 includes test classes for all supported USB device types. Each device test class:

1. Inherits from both `unittest.TestCase` and `BaseDeviceTests`
2. Specifies the device type via the `__dev_name__` class variable
3. Implements device-specific test methods as needed

The following device test classes are implemented:

| Test Class | Device Type |
|------------|-------------|
| `AudioDeviceTests` | Audio devices |
| `CdcAcmDeviceTests` | CDC ACM communication devices |
| `FtdiDeviceTests` | FTDI devices |
| `HubDeviceTests` | USB hub devices |
| `KeyboardDeviceTests` | HID keyboard devices |
| `PrinterDeviceTests` | Printer devices |
| `SmartcardDeviceTests` | Smartcard devices |
| `BillboardDeviceTests` | Billboard devices |

Sources: [tests/test_devices.py:160-262]()

### Example: CDC ACM Device Tests

The `CdcAcmDeviceTests` class demonstrates how device-specific testing is implemented:

```python
class CdcAcmDeviceTests(unittest.TestCase, BaseDeviceTests):
    __dev_name__ = 'cdc_acm'

    def setUp(self):
        self._setUp()

    def _testClassRequestHandling(self, req, req_data=None, req_length=0, response_data=''):
        # Implementation details
        pass

    def _testClassSetterGetter(self, set_req, get_req, data):
        # Implementation details
        pass

    def testClassSettersAndGetters(self):
        # Tests various CDC class-specific requests
        pass
```

This class includes methods for testing CDC-specific class requests, such as setting and getting line coding, comm features, and other CDC parameters.

Sources: [tests/test_devices.py:168-207]()

### Example: Billboard Device Tests

The `BillboardDeviceTests` class tests Billboard device functionality, including BOS (Binary Object Store) descriptor handling:

```python
class BillboardDeviceTests(unittest.TestCase, BaseDeviceTests):
    __dev_name__ = 'billboard'

    def setUp(self):
        self._setUp()

    def testBosDescriptor(self):
        bos_descriptor_request = setup_request(
            DIR_IN, TYPE_STANDARD, RECIPIENT_DEVICE, DEVICE_REQUEST_GET_DESCRIPTOR,
            0, DESCRIPTOR_TYPE_BOS, 0, DESCRIPTOR_LENGTH_BOS
        )
        self._testGetDescriptorConsistent(bos_descriptor_request, DESCRIPTOR_LENGTH_BOS)
```

This test verifies that the emulated Billboard device correctly implements the BOS descriptor required by the USB Billboard specification.

Sources: [tests/test_devices.py:250-262](), [umap2/dev/billboard.py:15-88](), [umap2/core/usb_bos.py:12-38]()

## USB Request Testing Utilities

The testing framework includes several utility functions for creating various types of USB requests:

| Function | Purpose |
|----------|---------|
| `setup_request()` | Creates a generic USB control request with specified parameters |
| `build_get_device_descriptor()` | Creates a GET_DESCRIPTOR request for the device descriptor |
| `build_get_configuration_descriptor()` | Creates a GET_DESCRIPTOR request for a configuration descriptor |
| `build_get_string_descriptor()` | Creates a GET_DESCRIPTOR request for a string descriptor |

These utility functions make it easier to test standard USB requests in a consistent manner.

```python
def build_get_device_descriptor():
    return setup_request(
        DIR_IN, TYPE_STANDARD, RECIPIENT_DEVICE, DEVICE_REQUEST_GET_DESCRIPTOR,
        0, DESCRIPTOR_TYPE_DEVICE, 0, DESCRIPTOR_LENGTH_DEVICE
    )
```

Sources: [tests/test_devices.py:61-109]()

## Running Tests

To run Umap2 tests, you can use Python's standard unittest framework. Since the tests use a simulated physical layer, they can be run without any special hardware.

To run all tests:
```bash
python -m unittest discover -s tests
```

To run tests for a specific device type:
```bash
python -m unittest tests.test_devices.CdcAcmDeviceTests
```

To run a specific test method:
```bash
python -m unittest tests.test_devices.BillboardDeviceTests.testBosDescriptor
```

## Extending the Testing Framework

To add tests for a new device type:

1. Create a new class that inherits from both `unittest.TestCase` and `BaseDeviceTests`
2. Set the `__dev_name__` class variable to the name of your device
3. Implement `setUp()` to call `self._setUp()`
4. Add device-specific test methods as needed

Example template for a new device test class:

```python
class MyNewDeviceTests(unittest.TestCase, BaseDeviceTests):
    __dev_name__ = 'my_new_device'  # Must match the device name in Umap2

    def setUp(self):
        self._setUp()

    def testMyDeviceSpecificFeature(self):
        # Test implementation
        pass
```

For more information on extending Umap2 with new device types, see [Extending Umap2](#7.2).

---

# Page: Extending Umap2

# Extending Umap2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/apps/base.py](umap2/apps/base.py)
- [umap2/apps/list_classes.py](umap2/apps/list_classes.py)
- [umap2/core/usb_device.py](umap2/core/usb_device.py)

</details>



## Purpose and Scope

This document provides a technical guide for extending the Umap2 USB host security assessment tool. It covers how to implement new USB device types, add support for new physical layer interfaces, and create new applications. This guide is intended for developers who wish to extend the functionality of Umap2 to support additional USB devices or implement new testing capabilities.

For general information about Umap2 and its existing functionality, see [Overview](#1). For detailed information about existing device implementations, see [Device Implementations](#3).

## Extension Points Overview

Umap2 has three primary extension points that developers can leverage to enhance its capabilities:

```mermaid
flowchart TD
    subgraph "Extension Points"
        DeviceType["USB Device Types"]
        PhyLayers["Physical Layers"]
        Applications["Applications"]
    end
    
    DeviceType --> USBDevice["USBDevice class"]
    PhyLayers --> PhyInterface["PHY Interface"]
    Applications --> Umap2App["Umap2App class"]
    
    USBDevice -.-> NewDevice["New Custom Device"]
    PhyInterface -.-> NewPhy["New PHY Implementation"]
    Umap2App -.-> NewApp["New Command-line Tool"]
    
    style DeviceType stroke-width:2px
    style PhyLayers stroke-width:2px
    style Applications stroke-width:2px
```

Sources: [umap2/core/usb_device.py:12-19](), [umap2/apps/base.py:16-41]()

## Extending USB Device Types

### USB Device Hierarchy

Umap2 models USB devices according to the USB specification, with a hierarchy of components:

```mermaid
classDiagram
    USBBaseActor <|-- USBDevice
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
    }
    
    class USBClass {
        +handle_request()
    }
    
    class USBVendor {
        +handle_request()
    }
```

Sources: [umap2/core/usb_device.py:12-105]()

### Implementing a New USB Device

To add a new USB device type to Umap2, follow these steps:

1. **Create a new module** in the `umap2/dev/` directory (e.g., `umap2/dev/mydevice.py`)
2. **Implement your device class** by inheriting from `USBDevice`
3. **Define device descriptors** and USB configurations
4. **Register the device** in the application class

#### Device Class Structure

```mermaid
flowchart TD
    subgraph "New Device Implementation"
        NewDeviceClass["MyCustomDevice class"] --> USBDevice["Inherits from USBDevice"]
        NewDeviceClass --> Configs["Define configurations"]
        NewDeviceClass --> Interfaces["Define interfaces"]
        NewDeviceClass --> Endpoints["Define endpoints"]
        NewDeviceClass --> Handlers["Implement request handlers"]
    end
    
    Configs --> Descriptor["Device descriptor"]
    Interfaces --> InterfaceClass["Define interface class/subclass"]
    Endpoints --> EP["Define endpoint numbers\ndirections and types"]
    Handlers --> Standard["Handle standard requests"]
    Handlers --> Class["Handle class-specific requests"]
```

Sources: [umap2/core/usb_device.py:12-105]()

#### Device Implementation Template

When implementing a new device, you need to:

1. Create a class that inherits from `USBDevice`
2. Initialize the device with appropriate parameters
3. Define configurations, interfaces, and endpoints
4. Implement any device-specific request handlers

The basic structure of a device implementation includes:

- Device initialization with USB descriptors
- Configuration of USB interfaces and endpoints
- Implementation of device-specific functionality
- Registration of request handlers

#### Registering the Device

To make your device available through the command-line interface, you need to register it in the `umap_class_dict` in the `Umap2App` class:

```python
self.umap_class_dict = {
    # existing entries...
    'mydevice': ('mydevice', 'Description of my custom device'),
}
```

Sources: [umap2/apps/base.py:23-36]()

## Extending Physical Layer Interfaces

### PHY Architecture

The physical layer (PHY) provides the hardware interface between the emulated USB device and the actual USB host. Umap2 supports multiple PHY implementations:

```mermaid
flowchart TD
    subgraph "PHY Interface Extensions"
        PhyInterface["PHY Interface"] --> Existing["Existing Implementations"]
        PhyInterface --> CustomPhy["Your Custom PHY"]
        
        Existing --> Facedancer["Max342xPhy"]
        Existing --> Raspdancer["RaspdancerPhy"]
        Existing --> GadgetFS["GadgetFsPhy"]
        
        CustomPhy --> Hardware["Hardware Interface"]
        CustomPhy --> Protocol["Communication Protocol"]
    end
    
    Hardware --> USBHost["USB Host"]
    
    style PhyInterface stroke-width:2px
    style CustomPhy stroke-width:2px
```

Sources: [umap2/apps/base.py:59-82]()

### Implementing a New PHY

To implement a new physical layer:

1. **Create a new PHY class** that implements the necessary interface
2. **Implement the communication protocol** with your hardware
3. **Add support for the new PHY** in the `load_phy` method

#### PHY Implementation Requirements

A PHY implementation should handle:

- Connection and disconnection from the USB host
- Sending and receiving USB packets
- Handling endpoint communication
- Managing USB device states

#### Registering the PHY

To add your PHY to the command-line interface, modify the `load_phy` method in `Umap2App`:

```python
def load_phy(self, phy_string):
    # existing code...
    elif phy_type == 'my_phy':
        self.logger.debug('Physical interface is MyPhy')
        phy = MyPhyImplementation(self)
        return phy
    # more code...
```

Sources: [umap2/apps/base.py:59-82]()

## Extending Applications

### Application Architecture

Umap2 provides several command-line applications for different tasks. Each application is implemented as a subclass of `Umap2App`:

```mermaid
flowchart TD
    subgraph "Application Extensions"
        Umap2App["Umap2App Base Class"] --> Existing["Existing Applications"]
        Umap2App --> CustomApp["Your Custom Application"]
        
        Existing --> EmulateApp["Umap2EmulationApp"]
        Existing --> ScanApp["Umap2ScanApp"]
        Existing --> FuzzApp["Umap2FuzzApp"]
        
        CustomApp --> DocOpt["Define docopt interface"]
        CustomApp --> RunMethod["Implement run() method"]
        CustomApp --> DeviceHandling["Handle device interactions"]
    end
    
    DocOpt --> CLI["Command Line Interface"]
    RunMethod --> Core["Core Functionality"]
    DeviceHandling --> USBDevice["USB Device"]
    DeviceHandling --> PHY["Physical Layer"]
```

Sources: [umap2/apps/base.py:16-146](), [umap2/apps/list_classes.py:14-27]()

### Creating a New Application

To create a new Umap2 application:

1. **Create a new module** in the `umap2/apps/` directory
2. **Define a class** that inherits from `Umap2App`
3. **Implement a docstring** for command-line argument parsing
4. **Implement the `run()` method** with your application logic
5. **Add an entry point** in `setup.py` for command-line access

#### Application Implementation Template

An application typically consists of:

1. A class that inherits from `Umap2App`
2. A docstring that defines command-line options using docopt syntax
3. A `run()` method that implements the application's functionality
4. Methods to load and configure devices and PHY interfaces

#### Example: Minimal Application Structure

The minimum structure for a new application would be:

```python
class MyCustomApp(Umap2App):
    def run(self):
        # Load PHY
        phy = self.load_phy(self.options['--phy'])
        
        # Load device
        device = self.load_device(self.options['--device'], phy)
        
        # Connect and run
        device.connect()
        device.run()
        
        # Custom application logic here
```

Sources: [umap2/apps/list_classes.py:14-27]()

## Integration Points

When extending Umap2, there are several key integration points to consider:

### Device Registration

```mermaid
flowchart LR
    subgraph "Device Integration"
        ModuleCreate["Create Device Module"] --> Implement["Implement USBDevice"]
        Implement --> Register["Register in umap_class_dict"]
        Register --> Access["Access via load_device()"]
    end
```

Sources: [umap2/apps/base.py:84-100]()

### PHY Registration

```mermaid
flowchart LR
    subgraph "PHY Integration"
        CreatePHY["Create PHY Class"] --> Interface["Implement PHY Interface"]
        Interface --> UpdateLoader["Update load_phy()"]
        UpdateLoader --> UseInApp["Use in Applications"]
    end
```

Sources: [umap2/apps/base.py:59-82]()

### Application Integration

```mermaid
flowchart LR
    subgraph "Application Integration"
        CreateApp["Create App Class"] --> InheritBase["Inherit from Umap2App"]
        InheritBase --> ImplementRun["Implement run()"]
        ImplementRun --> UpdateSetup["Update setup.py"]
    end
```

Sources: [umap2/apps/list_classes.py:14-35]()

## Testing and Debugging Extensions

### Debugging Strategies

When developing extensions for Umap2, you can use several debugging approaches:

1. **Enable verbose logging**: Use the `--verbose` flag to increase log verbosity
2. **USB analyzers**: Use tools like Wireshark with USBPcap to analyze USB communications
3. **Step-by-step testing**: Test individual components before full integration

### Logging

Umap2 uses a hierarchical logging system. You can access the logger in your extension:

```python
def my_method(self):
    self.debug('Debug message')
    self.info('Info message')
    self.warning('Warning message')
    self.error('Error message')
```

Sources: [umap2/apps/base.py:42-57]()

## Examples of Extensions

### Example: Custom USB Device

A simplified example of implementing a custom USB device:

1. Create a new module in `umap2/dev/mydevice.py`
2. Implement your device class
3. Register the device in `umap_class_dict`

### Example: Custom PHY Interface

A simplified example of implementing a custom PHY:

1. Create a new PHY class implementing the necessary methods
2. Add support for loading the PHY in `load_phy()`
3. Test the PHY with existing device implementations

### Example: Custom Application

A simplified example of implementing a custom application:

1. Create a new module in `umap2/apps/mycustomapp.py`
2. Implement a class inheriting from `Umap2App`
3. Define a docstring for command-line arguments
4. Implement the `run()` method
5. Add an entry point in `setup.py`

## Conclusion

Extending Umap2 allows you to adapt the tool to new use cases, support additional USB devices, and create custom security assessment workflows. By understanding the architectural components and extension points of Umap2, you can effectively contribute to the project or adapt it to your specific needs.

For more information about existing implementations and features, refer to the other sections of this documentation, particularly [Device Implementations](#3) and [Physical Layer Implementations](#4).