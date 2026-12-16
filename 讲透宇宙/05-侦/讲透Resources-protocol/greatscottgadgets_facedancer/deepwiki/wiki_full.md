# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/source/facedancer_examples.rst](docs/source/facedancer_examples.rst)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/using_facedancer.rst](docs/source/using_facedancer.rst)
- [docs/source/using_usb_proxy.rst](docs/source/using_usb_proxy.rst)
- [facedancer/devices/keyboard.py](facedancer/devices/keyboard.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

Facedancer is a Python framework for implementing USB device emulation using hardware peripherals such as Cynthion or GreatFET boards. This document provides a high-level overview of Facedancer's architecture, core components, and capabilities. For specific implementation details on creating custom USB devices, see [Development Guide](#6). For hardware-specific setup instructions, see [Installation and Quick Start](#1.1).

The framework enables users to create USB device emulations through a declarative Python API that mirrors the hierarchical structure of the USB specification, supports man-in-the-middle USB traffic analysis, and provides automatic hardware backend detection across multiple supported platforms.

## Core Architecture

Facedancer follows a layered architecture that separates application logic from hardware-specific implementations through a unified abstraction layer.

### System Architecture Overview

```mermaid
graph TB
    subgraph Application["Application Layer"]
        Examples["Examples<br/>rubber-ducky.py<br/>mass-storage.py<br/>ftdi-echo.py"]
        Custom["Custom Devices<br/>User Implementations"]
        Proxy["USBProxyDevice<br/>MITM Functionality"]
    end
    
    subgraph Framework["Core Framework"]
        USBDevice["USBDevice<br/>Device Definition"]
        USBConfiguration["USBConfiguration<br/>Device Configuration"]
        USBInterface["USBInterface<br/>Interface Definition"]
        USBEndpoint["USBEndpoint<br/>Data Transfer"]
        Descriptors["USBDescriptor<br/>Device Descriptors"]
        Requests["Request Handlers<br/>@vendor_request_handler<br/>@class_request_handler"]
    end
    
    subgraph Backend["Backend System"]
        FacedancerApp["FacedancerApp<br/>Base Interface"]
        Detection["autodetect()<br/>Backend Detection"]
    end
    
    subgraph Hardware["Hardware Backends"]
        Moondancer["MoondancerApp<br/>Cynthion Support"]
        HydraDancer["HydradancerHostApp<br/>HydraUSB3 Support"]
        GreatDancer["GreatDancerApp<br/>GreatFET Support"]
        Legacy["MAXUSBApp<br/>GoodFET, etc."]
    end
    
    Examples --> USBDevice
    Custom --> USBDevice
    Proxy --> USBDevice
    
    USBDevice --> USBConfiguration
    USBConfiguration --> USBInterface
    USBInterface --> USBEndpoint
    USBDevice --> Descriptors
    USBDevice --> Requests
    
    USBDevice --> FacedancerApp
    FacedancerApp --> Detection
    Detection --> Moondancer
    Detection --> HydraDancer
    Detection --> GreatDancer
    Detection --> Legacy
```

**Sources:** [pyproject.toml:6-7](), [facedancer/devices/keyboard.py:22-23](), [docs/source/getting_started.rst:48-68]()

### USB Device Hierarchy

The framework implements the USB device model as a hierarchy of Python classes that directly correspond to USB specification structures.

```mermaid
classDiagram
    class USBDevice {
        +vendor_id: int
        +product_id: int
        +product_string: str
        +manufacturer_string: str
        +configurations: Dict
        +connect()
        +disconnect()
        +handle_request()
    }
    
    class USBConfiguration {
        +number: int
        +interfaces: Dict
        +max_power: int
        +add_interface()
        +get_endpoint()
    }
    
    class USBInterface {
        +number: int
        +alternate: int
        +class_number: int
        +endpoints: Dict
        +add_endpoint()
        +handle_request()
    }
    
    class USBEndpoint {
        +number: int
        +direction: USBDirection
        +transfer_type: USBTransferType
        +max_packet_size: int
        +send()
        +handle_data_received()
        +handle_data_requested()
    }
    
    class USBDescriptor {
        +type_number: int
        +raw: bytes
        +include_in_config: bool
        +from_binary_descriptor()
    }
    
    USBDevice "1" *-- "1..*" USBConfiguration
    USBConfiguration "1" *-- "1..*" USBInterface
    USBInterface "1" *-- "0..*" USBEndpoint
    USBDevice "1" o-- "0..*" USBDescriptor
    
    note for USBDevice "Uses @use_inner_classes_automatically\nfor declarative definition"
```

**Sources:** [facedancer/devices/keyboard.py:22-108](), [docs/source/using_facedancer.rst:38-44](), [CHANGELOG.md:17-28]()

## Hardware Backend System

Facedancer abstracts hardware differences through a pluggable backend system that automatically detects and selects appropriate hardware interfaces.

### Backend Selection Flow

```mermaid
graph TD
    Entry["main()"] --> AutoDetect["FacedancerApp.autodetect()"]
    AutoDetect --> CheckEnv{"Check BACKEND env var"}
    CheckEnv --> FindClass["_find_appropriate_subclass()"]
    FindClass --> TestBackends{"Test each backend"}
    TestBackends --> CheckEnv2["appropriate_for_environment()"]
    CheckEnv2 --> SelectBest["Select Best Backend"]
    
    subgraph Backends["Available Backends"]
        Moondancer["MoondancerApp<br/>(Cynthion)"]
        HydraDancer["HydradancerHostApp<br/>(HydraUSB3)"]
        GreatDancer["GreatDancerApp<br/>(GreatFET)"]
        MAXUSB["MAXUSBApp<br/>(Legacy)"]
    end
    
    SelectBest --> Backends
```

**Sources:** [CHANGELOG.md:66](), [CHANGELOG.md:93](), [docs/source/getting_started.rst:6-9]()

## Key Features and Capabilities

### Device Emulation Features

Facedancer provides comprehensive USB device emulation capabilities:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Declarative API | Python class-based device definition | `@use_inner_classes_automatically` |
| Request Handling | Decorator-based request routing | `@vendor_request_handler`, `@class_request_handler` |
| Multiple Transfer Types | Support for all USB transfer types | `USBTransferType` enumeration |
| Descriptor Management | Round-trip binary descriptor support | `USBDescriptor.from_binary_descriptor()` |
| String Management | Automatic string descriptor handling | `StringDescriptorManager` |

**Sources:** [facedancer/devices/keyboard.py:22](), [docs/source/using_facedancer.rst:143-147](), [CHANGELOG.md:34]()

### USB Proxy Capabilities

The framework includes man-in-the-middle functionality for USB traffic analysis:

```mermaid
sequenceDiagram
    participant Target["Target Host"]
    participant Proxy["USBProxyDevice"]
    participant Real["Real USB Device"]
    
    Target->>Proxy: USB Request
    Proxy->>Proxy: Filter Processing
    Proxy->>Real: Forward Request
    Real->>Proxy: USB Response
    Proxy->>Proxy: Filter Processing
    Proxy->>Target: Forward Response
    
    Note over Proxy: USBProxySetupFilters<br/>USBProxyPrettyPrintFilter<br/>Custom Filters
```

**Sources:** [docs/source/using_usb_proxy.rst:41-48](), [docs/source/using_usb_proxy.rst:53-84]()

### Ready-to-Use Device Examples

Facedancer includes several complete device implementations:

| Device Type | Example File | Target Compatibility |
|-------------|--------------|---------------------|
| HID Keyboard | `rubber-ducky.py` | Linux, macOS, Windows |
| Mass Storage | `mass-storage.py` | Linux, macOS |
| USB-to-Serial | `ftdi-echo.py` | Linux, Windows |

**Sources:** [docs/source/facedancer_examples.rst:17-83]()

## Project Evolution and Status

Facedancer has undergone significant architectural changes:

### Version History

- **v2.9.0**: Legacy API reference point, deprecated core
- **v3.0.0**: Complete rewrite with modern core API, Cynthion support
- **v3.1.0**: Enhanced descriptor handling, Python 3.10+ requirement

### Current Status

The framework is actively maintained with the following support matrix:

| Hardware Platform | Backend Class | Status |
|-------------------|---------------|--------|
| Cynthion | `MoondancerApp` | Primary |
| HydraUSB3 | `HydradancerHostApp` | Supported |
| GreatFET | `GreatDancerApp` | Legacy |
| MAXUSB | `MAXUSBApp` | Legacy |

**Sources:** [CHANGELOG.md:90-109](), [CHANGELOG.md:12-36](), [pyproject.toml:15-16]()

### Platform Compatibility

Control Host support varies by platform:
- **Linux**: Full support for all backends
- **macOS**: Full support, requires root for USB proxy
- **Windows**: Limited support, GreatFET not supported

**Sources:** [docs/source/getting_started.rst:6-9](), [docs/source/using_usb_proxy.rst:30-31]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/facedancer_examples.rst](docs/source/facedancer_examples.rst)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/using_facedancer.rst](docs/source/using_facedancer.rst)
- [docs/source/using_usb_proxy.rst](docs/source/using_usb_proxy.rst)
- [examples/coroutine.py](examples/coroutine.py)
- [examples/mass-storage.py](examples/mass-storage.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/test_minimal.py](examples/test_minimal.py)
- [examples/usbproxy.py](examples/usbproxy.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the installation of the Facedancer library, initial setup, and running your first USB device emulation. It provides the essential steps to get from a fresh system to a working USB device emulator.

For advanced device development techniques, see [Development Guide](#6). For USB proxy and MITM functionality, see [USB Proxy and MITM](#5).

## Prerequisites and Requirements

Facedancer requires Python 3.10 or higher and depends on several core libraries for USB communication and hardware interfacing.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | ≥ 3.10 | Core runtime environment |
| USB Backend Hardware | Cynthion, GreatFET, or HydraDancer | Physical USB controller |
| Host OS | Linux, macOS, Windows* | Control host environment |

*Note: Windows support is limited for some backends and proxy functionality.

### Core Dependencies

The installation automatically handles these dependencies:

```mermaid
graph TB
    facedancer["facedancer"]
    pyusb["pyusb"]
    pyserial["pyserial"]
    libusb1["libusb1"]
    prompt_toolkit["prompt-toolkit"]
    
    facedancer --> pyusb
    facedancer --> pyserial
    facedancer --> libusb1
    facedancer --> prompt_toolkit
    
    pyusb --> |"USB device communication"| usb_layer["USB Layer"]
    pyserial --> |"Serial communication"| serial_layer["Serial Layer"]
    libusb1 --> |"Low-level USB access"| usb_layer
    prompt_toolkit --> |"Interactive CLI"| cli_layer["CLI Layer"]
```

**Installation Dependency Flow**

Sources: [pyproject.toml:31-36]()

## Installation Methods

### Install from PyPI (Recommended)

The simplest installation method uses the Python Package Index:

```bash
pip install facedancer
```

This installs the latest stable release with all dependencies. The package metadata defines the core requirements and compatibility constraints.

### Install from Source

For development or accessing the latest features:

```bash
git clone https://github.com/greatscottgadgets/facedancer.git
cd facedancer/
pip install .
```

The build system uses `setuptools` with automatic version detection from Git tags. The package structure follows standard Python packaging conventions with the main library in the `facedancer/` directory.

Sources: [pyproject.toml:1-51](), [docs/source/getting_started.rst:29-42]()

## Hardware Setup and Backend Detection

Facedancer automatically detects and selects appropriate hardware backends through the `FacedancerApp.autodetect()` system.

```mermaid
flowchart TD
    start["Application Start"]
    check_env["Check BACKEND environment variable"]
    find_backends["_find_appropriate_subclass()"]
    test_backends["Test each backend with appropriate_for_environment()"]
    
    moondancer["MoondancerApp<br/>(Cynthion devices)"]
    hydradancer["HydradancerHostApp<br/>(HydraDancer/HydraUSB3)"]
    greatdancer["GreatDancerApp<br/>(GreatFET devices)"]
    maxusb["MAXUSBApp<br/>(Legacy MAXUSB)"]
    
    select["Select best available backend"]
    connect["Backend.connect()"]
    ready["Ready for device emulation"]
    
    start --> check_env
    check_env --> find_backends
    find_backends --> test_backends
    
    test_backends --> moondancer
    test_backends --> hydradancer
    test_backends --> greatdancer
    test_backends --> maxusb
    
    moondancer --> select
    hydradancer --> select
    greatdancer --> select
    maxusb --> select
    
    select --> connect
    connect --> ready
```

**Backend Detection and Selection Process**

The system prioritizes backends based on hardware availability and capabilities. Modern backends like `MoondancerApp` and `HydradancerHostApp` are preferred over legacy implementations.

Sources: Based on system architecture diagrams and backend abstraction layer

## Quick Start Example

The minimal example demonstrates the core Facedancer concepts using the declarative device definition API.

### Basic Device Structure

```mermaid
classDiagram
    class MyDevice {
        +product_string: "Example USB Device"
        +manufacturer_string: "Facedancer" 
        +vendor_id: 0x1209
        +product_id: 0x0001
        +device_speed: DeviceSpeed.FULL
        +my_in_vendor_request_handler()
        +my_out_vendor_request_handler()
    }
    
    class MyConfiguration {
        +USBConfiguration
    }
    
    class MyInterface {
        +USBInterface
    }
    
    class MyInEndpoint {
        +number: 1
        +direction: USBDirection.IN
        +max_packet_size: 64
        +handle_data_requested()
    }
    
    class MyOutEndpoint {
        +number: 1
        +direction: USBDirection.OUT
        +max_packet_size: 64
        +handle_data_received()
    }
    
    MyDevice --> MyConfiguration
    MyConfiguration --> MyInterface
    MyInterface --> MyInEndpoint
    MyInterface --> MyOutEndpoint
    
    note for MyDevice "@use_inner_classes_automatically decorator enables declarative definition"
```

**Minimal Device Class Hierarchy**

### Running the Example

Create a new file with the minimal device definition:

```bash
# Copy the minimal example
cp examples/minimal.py my_first_device.py

# Run the device emulation
python my_first_device.py
```

The device will:
1. Auto-detect available hardware backend
2. Initialize USB device with vendor ID `0x1209` and product ID `0x0001`
3. Present IN/OUT bulk endpoints for data transfer
4. Handle vendor-specific control requests

Sources: [examples/minimal.py:1-56]()

## Testing Your Setup

### Device Enumeration Test

Once your device is running, verify it appears in the system USB device list:

```bash
# Linux
lsusb | grep 1209:0001

# macOS  
system_profiler SPUSBDataType | grep -A5 "Example USB Device"

# Windows
# Use Device Manager or USBView utility
```

### Functional Testing

The test script demonstrates endpoint and control transfer communication:

```mermaid
sequenceDiagram
    participant test["test_minimal.py"]
    participant device["MyDevice"]
    participant host["USB Host"]
    
    test->>host: "openByVendorIDAndProductID(0x1209, 0x0001)"
    host->>device: "Device enumeration"
    device->>host: "Device descriptors"
    
    test->>device: "bulkRead(endpoint=0x81)"
    device->>test: "b'device on bulk endpoint'"
    
    test->>device: "bulkWrite(endpoint=0x01, data=...)"
    device->>device: "handle_data_received(data)"
    
    test->>device: "controlRead(request=1, vendor)"
    device->>test: "b'device on control endpoint'"
    
    test->>device: "controlWrite(request=2, vendor, data=...)"
    device->>device: "my_out_vendor_request_handler(request)"
```

**Device Testing Communication Flow**

Run the test script to verify all communication paths:

```bash
python examples/test_minimal.py
```

Expected output includes successful bulk transfers and control request handling.

Sources: [examples/test_minimal.py:1-67]()

## Common Issues and Solutions

### Backend Detection Failures

If no backend is detected:

1. Verify hardware is connected and recognized by the system
2. Check USB permissions (Linux may require udev rules)
3. Set explicit backend: `BACKEND=moondancer python my_device.py`

### Permission Issues

On Linux systems, USB access may require additional permissions:

```bash
# Add user to dialout group for serial access
sudo usermod -a -G dialout $USER

# Install udev rules for specific hardware
# (varies by device - check hardware documentation)
```

## Next Steps

### Explore Example Devices

The `examples/` directory contains ready-to-use device implementations:

| Example | Purpose | Key Classes |
|---------|---------|-------------|
| `rubber-ducky.py` | HID keyboard emulation | `USBKeyboardDevice` |
| `mass-storage.py` | USB storage device | `USBMassStorageDevice`, `RawDiskImage` |
| `ftdi-echo.py` | USB-to-serial converter | `FTDIDevice` |
| `usbproxy.py` | USB MITM proxy | `USBProxyDevice`, filter system |

### Advanced Development

- For custom device development: [Development Guide](#6)
- For USB descriptor management: [USB Descriptors](#2.2)  
- For request handler implementation: [Request Handling](#2.4)
- For proxy and analysis tools: [USB Proxy and MITM](#5)

Sources: [docs/source/facedancer_examples.rst:14-84](), [examples/usbproxy.py:1-30](), [examples/mass-storage.py:1-45]()

---

# Page: Core USB Device Framework

# Core USB Device Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/configuration.py](facedancer/configuration.py)
- [facedancer/core.py](facedancer/core.py)
- [facedancer/device.py](facedancer/device.py)
- [facedancer/interface.py](facedancer/interface.py)

</details>



## Purpose and Scope

The Core USB Device Framework provides the foundational architecture for creating and managing USB device emulations in Facedancer. This framework implements a hierarchical device model that mirrors the USB specification, offering both declarative and imperative APIs for device definition. The framework abstracts the complexity of USB protocol handling while providing fine-grained control over device behavior.

This document covers the core device hierarchy (`USBDevice`, `USBConfiguration`, `USBInterface`, `USBEndpoint`), the request handling system, and event-driven data flow. For hardware backend integration, see [Hardware Backends](#3). For specific device implementations and examples, see [Device Examples and Applications](#4).

## Hierarchical Device Model

The framework implements a strict hierarchical model that follows the USB specification structure. Each layer in the hierarchy has specific responsibilities and maintains references to its parent and children.

### Core Class Hierarchy

```mermaid
classDiagram
    class USBBaseDevice {
        +vendor_id: int
        +product_id: int
        +configurations: Dict
        +strings: StringDescriptorManager
        +backend: FacedancerUSBApp
        +connect()
        +disconnect()
        +run()
        +handle_request(request)
        +emulate(*coroutines)
        +add_configuration(configuration)
        +get_endpoint(number, direction)
    }
    
    class USBDevice {
        +handle_get_status_request()
        +handle_set_address_request()
        +handle_get_descriptor_request()
        +handle_set_configuration_request()
        +handle_get_configuration_request()
    }
    
    class USBConfiguration {
        +number: int
        +interfaces: Dict
        +active_interfaces: Dict
        +max_power: int
        +self_powered: bool
        +supports_remote_wakeup: bool
        +add_interface(interface)
        +get_endpoint(number, direction)
        +handle_data_received(endpoint, data)
        +handle_data_requested(endpoint)
    }
    
    class USBInterface {
        +number: int
        +alternate: int
        +class_number: int
        +subclass_number: int
        +protocol_number: int
        +endpoints: Dict
        +add_endpoint(endpoint)
        +get_endpoint(number, direction)
        +handle_get_descriptor_request()
        +handle_set_interface_request()
        +handle_get_interface_request()
    }
    
    class USBEndpoint {
        +number: int
        +direction: USBDirection
        +transfer_type: USBTransferType
        +max_packet_size: int
        +send(data)
        +handle_data_received(data)
        +handle_data_requested()
        +handle_buffer_empty()
    }
    
    USBBaseDevice <|-- USBDevice
    USBDevice "1" *-- "1..*" USBConfiguration
    USBConfiguration "1" *-- "1..*" USBInterface
    USBInterface "1" *-- "0..*" USBEndpoint
    
    USBDevice --> FacedancerUSBApp : backend
    USBDevice --> StringDescriptorManager : strings
```

**Sources:** [facedancer/device.py:38-980](), [facedancer/configuration.py:21-313](), [facedancer/interface.py:28-405]()

### Device Construction and Lifecycle

The framework supports two primary construction patterns: declarative using the `@use_inner_classes_automatically` decorator, and imperative through direct instantiation.

#### Device Lifecycle Flow

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "USBDevice" as Device
    participant "FacedancerUSBApp" as Backend
    participant "USB Host" as Host
    
    User->>Device: "__init__() / @use_inner_classes_automatically"
    Device->>Device: "__post_init__()"
    Device->>Device: "instantiate_subordinates()"
    
    User->>Device: "connect()"
    Device->>Backend: "FacedancerUSBApp.autodetect()"
    Backend->>Backend: "_find_appropriate_subclass()"
    Device->>Backend: "connect(device, max_packet_size_ep0, device_speed)"
    
    User->>Device: "run() / emulate()"
    loop "Event Loop"
        Device->>Backend: "service_irqs()"
        Backend->>Device: "handle_request(request)"
        Backend->>Device: "handle_data_available(ep, data)"
        Backend->>Device: "handle_nak(ep)"
    end
    
    User->>Device: "disconnect()"
    Device->>Backend: "disconnect()"
```

**Sources:** [facedancer/device.py:138-171](), [facedancer/device.py:208-223](), [facedancer/device.py:225-241](), [facedancer/core.py:12-95]()

## Device Properties and Configuration

### Core Device Properties

The `USBBaseDevice` class defines the fundamental properties that identify and describe a USB device:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `vendor_id` | int | 0x610b | USB vendor identifier |
| `product_id` | int | 0x4653 | USB product identifier |
| `device_class` | int | 0 | Device class code |
| `device_subclass` | int | 0 | Device subclass code |
| `protocol_revision_number` | int | 0 | Device protocol code |
| `max_packet_size_ep0` | int | 64 | Maximum packet size for endpoint 0 |
| `usb_spec_version` | int | 0x0200 | USB specification version |
| `device_speed` | DeviceSpeed | None | Device speed specification |

**Sources:** [facedancer/device.py:64-86]()

### String Descriptor Management

The framework includes automatic string descriptor management through the `StringDescriptorManager` class. String references are handled using `StringRef` objects that automatically register strings and maintain indices.

```mermaid
graph LR
    Device["USBDevice"] --> StringManager["StringDescriptorManager"]
    StringManager --> ManufacturerString["manufacturer_string: StringRef"]
    StringManager --> ProductString["product_string: StringRef"]
    StringManager --> SerialString["serial_number_string: StringRef"]
    StringManager --> ConfigString["configuration_string: StringRef"]
    StringManager --> InterfaceString["interface_string: StringRef"]
```

**Sources:** [facedancer/device.py:75-77](), [facedancer/device.py:145]()

## Request Handling Architecture

The framework implements a sophisticated request handling system using Python decorators to route USB control requests to appropriate handler methods.

### Request Handler Decorators

```mermaid
graph TD
    Request["USBControlRequest"] --> DeviceHandler["USBDevice.handle_request()"]
    DeviceHandler --> RequestRouter["USBRequestHandler.handle_request()"]
    RequestRouter --> StandardHandler["@standard_request_handler"]
    RequestRouter --> ClassHandler["@class_request_handler"] 
    RequestRouter --> VendorHandler["@vendor_request_handler"]
    
    StandardHandler --> ToDevice["@to_device"]
    StandardHandler --> ToInterface["@to_this_interface"]
    StandardHandler --> ToEndpoint["@to_this_endpoint"]
    
    ToDevice --> GetDescriptor["handle_get_descriptor_request()"]
    ToDevice --> SetAddress["handle_set_address_request()"]
    ToDevice --> SetConfiguration["handle_set_configuration_request()"]
    ToInterface --> SetInterface["handle_set_interface_request()"]
```

**Sources:** [facedancer/device.py:450-471](), [facedancer/device.py:870-980](), [facedancer/interface.py:242-338]()

### Standard Request Handlers

The `USBDevice` class provides standard request handlers for core USB functionality:

- `handle_get_status_request()` - Returns device status [facedancer/device.py:870-878]()
- `handle_set_address_request()` - Sets device address [facedancer/device.py:897-902]()
- `handle_get_descriptor_request()` - Returns device descriptors [facedancer/device.py:905-912]()
- `handle_set_configuration_request()` - Configures the device [facedancer/device.py:939-971]()
- `handle_get_configuration_request()` - Returns current configuration [facedancer/device.py:923-937]()

**Sources:** [facedancer/device.py:870-980]()

## Event-Driven Data Flow

The framework implements an event-driven architecture for handling USB data transfers and endpoint events.

### Data Transfer Event Flow

```mermaid
sequenceDiagram
    participant Backend as "Backend"
    participant Device as "USBDevice"
    participant Config as "USBConfiguration"
    participant Interface as "USBInterface"
    participant Endpoint as "USBEndpoint"
    
    Note over Backend,Endpoint: "OUT Transfer (Host to Device)"
    Backend->>Device: "handle_data_available(ep_num, data)"
    Device->>Device: "get_endpoint(ep_num, OUT)"
    Device->>Config: "handle_data_received(endpoint, data)"
    Config->>Interface: "handle_data_received(endpoint, data)"
    Interface->>Endpoint: "handle_data_received(data)"
    
    Note over Backend,Endpoint: "IN Transfer (Device to Host)"
    Backend->>Device: "handle_nak(ep_num)"
    Device->>Device: "get_endpoint(ep_num, IN)"
    Device->>Config: "handle_data_requested(endpoint)"
    Config->>Interface: "handle_data_requested(endpoint)"
    Interface->>Endpoint: "handle_data_requested()"
    Endpoint->>Device: "send(data)"
    Device->>Backend: "send_on_endpoint(ep_num, data)"
```

**Sources:** [facedancer/device.py:398-433](), [facedancer/device.py:474-533](), [facedancer/configuration.py:180-236](), [facedancer/interface.py:179-227]()

### Backend Integration Points

The framework integrates with hardware backends through the `FacedancerUSBApp` autodetection system:

```mermaid
graph TD
    USBDevice --> AutoDetect["FacedancerUSBApp.autodetect()"]
    AutoDetect --> FindSubclass["_find_appropriate_subclass()"]
    FindSubclass --> CheckEnvironment["appropriate_for_environment()"]
    
    CheckEnvironment --> HydraDancer["HydradancerHostApp"]
    CheckEnvironment --> Moondancer["MoondancerApp"]
    CheckEnvironment --> GreatDancer["GreatDancerApp"]
    CheckEnvironment --> MAXUSB["MAXUSBApp"]
    
    HydraDancer --> Connect["backend.connect()"]
    Moondancer --> Connect
    GreatDancer --> Connect
    MAXUSB --> Connect
```

**Sources:** [facedancer/core.py:12-95](), [facedancer/device.py:208-218]()

## Configuration and Interface Management

### Configuration Lifecycle

USB configurations are managed through the `USBConfiguration` class, which maintains collections of interfaces and handles configuration-specific events:

- **Active Interface Tracking**: The `active_interfaces` dictionary tracks which alternate interface is currently active for each interface number [facedancer/configuration.py:958-962]()
- **Endpoint Resolution**: Configurations provide endpoint lookup across all active interfaces [facedancer/configuration.py:157-172]()
- **Power Management**: Configurations specify power requirements and capabilities [facedancer/configuration.py:42-44]()

### Interface Alternate Settings

The framework supports USB alternate interface settings through the interface number and alternate setting pair:

```mermaid
graph LR
    Config["USBConfiguration"] --> Interface0_0["Interface(0,0)"]
    Config --> Interface0_1["Interface(0,1)"]
    Config --> Interface1_0["Interface(1,0)"]
    
    Interface0_0 --> EP1_OUT["Endpoint 1 OUT"]
    Interface0_1 --> EP1_IN["Endpoint 1 IN"]
    Interface0_1 --> EP2_OUT["Endpoint 2 OUT"]
    
    Config --> ActiveInterfaces["active_interfaces = {0: Interface(0,0), 1: Interface(1,0)}"]
```

**Sources:** [facedancer/interface.py:345-355](), [facedancer/interface.py:294-338]()

---

# Page: USB Device Hierarchy

# USB Device Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/configuration.py](facedancer/configuration.py)
- [facedancer/device.py](facedancer/device.py)
- [facedancer/interface.py](facedancer/interface.py)

</details>



This document details the hierarchical USB device model that forms the core structure of Facedancer's device emulation framework. It covers the `USBDevice`, `USBConfiguration`, and `USBInterface` classes and their compositional relationships.

For information about USB descriptors and string management, see [USB Descriptors](#2.2). For details about endpoint-specific functionality, see [USB Endpoints](#2.3). For request processing mechanisms, see [Request Handling](#2.4).

## Overview

Facedancer's USB device hierarchy mirrors the USB specification's logical device structure. Each emulated USB device consists of a tree of nested components that handle different aspects of USB communication and behavior.

**USB Device Hierarchy Structure**
```mermaid
graph TD
    USBDevice["USBDevice<br/>Root device container"]
    USBConfiguration1["USBConfiguration<br/>Configuration 1"]
    USBConfiguration2["USBConfiguration<br/>Configuration N"]
    USBInterface1["USBInterface<br/>Interface 0.0"]
    USBInterface2["USBInterface<br/>Interface 0.1"] 
    USBInterface3["USBInterface<br/>Interface 1.0"]
    USBEndpoint1["USBEndpoint<br/>EP1 IN"]
    USBEndpoint2["USBEndpoint<br/>EP1 OUT"]
    USBEndpoint3["USBEndpoint<br/>EP2 IN"]
    
    USBDevice --> USBConfiguration1
    USBDevice --> USBConfiguration2
    USBConfiguration1 --> USBInterface1
    USBConfiguration1 --> USBInterface2
    USBConfiguration1 --> USBInterface3
    USBInterface1 --> USBEndpoint1
    USBInterface1 --> USBEndpoint2
    USBInterface3 --> USBEndpoint3
```

Sources: [facedancer/device.py:38-175](), [facedancer/configuration.py:21-48](), [facedancer/interface.py:28-60]()

## Core Device Classes

### USBBaseDevice and USBDevice

The `USBBaseDevice` class provides the foundation for all USB device emulation, while `USBDevice` extends it with standard USB request handlers.

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `USBBaseDevice` | Minimal device foundation | `vendor_id`, `product_id`, `configurations`, `backend` |
| `USBDevice` | Complete device with standard handlers | Inherits all base attributes plus standard request processing |

**Device Class Structure**
```mermaid
classDiagram
    class USBBaseDevice {
        +vendor_id: int
        +product_id: int
        +configurations: Dict[int, USBConfiguration]
        +backend: FacedancerUSBApp
        +strings: StringDescriptorManager
        +add_configuration(config)
        +get_endpoint(number, direction)
        +handle_request(request)
        +connect()
        +run()
    }
    
    class USBDevice {
        +handle_get_status_request()
        +handle_set_address_request() 
        +handle_get_configuration_request()
        +handle_set_configuration_request()
        +handle_get_descriptor_request()
    }
    
    USBDevice --|> USBBaseDevice
```

Sources: [facedancer/device.py:38-136](), [facedancer/device.py:843-980]()

### USBConfiguration

The `USBConfiguration` class represents a device configuration containing multiple interfaces and their power requirements.

**Configuration Properties**
```mermaid
graph LR
    subgraph USBConfiguration
        number["number: int<br/>Configuration ID"]
        max_power["max_power: int<br/>Power consumption (mA)"]
        interfaces["interfaces: Dict<br/>Interface collection"]
        self_powered["self_powered: bool<br/>Power source"]
        remote_wakeup["supports_remote_wakeup: bool<br/>Wake capability"]
    end
```

Key methods:
- `add_interface(interface)` - Adds interface to configuration
- `get_endpoint(number, direction)` - Finds endpoint across all interfaces  
- `get_descriptor()` - Generates configuration descriptor with subordinates

Sources: [facedancer/configuration.py:21-48](), [facedancer/configuration.py:138-173]()

### USBInterface

The `USBInterface` class represents a functional interface within a configuration, containing endpoints and handling interface-specific requests.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `number` | `int` | Interface number (zero-indexed) |
| `alternate` | `int` | Alternate setting number |
| `class_number` | `int` | USB device class |
| `subclass_number` | `int` | USB device subclass |
| `protocol_number` | `int` | Interface protocol |
| `endpoints` | `Dict[int, USBEndpoint]` | Endpoint collection |

Sources: [facedancer/interface.py:28-60](), [facedancer/interface.py:104-173]()

## Class Composition and Instantiation

### Automatic Subordinate Instantiation

Facedancer uses the `@use_inner_classes_automatically` decorator to automatically instantiate nested USB components declared as inner classes.

**Instantiation Flow**
```mermaid
sequenceDiagram
    participant Device as "USBDevice.__post_init__"
    participant Magic as "instantiate_subordinates"
    participant Config as "USBConfiguration"
    participant Interface as "USBInterface"
    participant Endpoint as "USBEndpoint"
    
    Device->>Magic: instantiate_subordinates(self, USBConfiguration)
    Magic->>Config: Create configuration instances
    Config->>Device: add_configuration(config)
    Config->>Magic: instantiate_subordinates(self, USBInterface)  
    Magic->>Interface: Create interface instances
    Interface->>Config: add_interface(interface)
    Interface->>Magic: instantiate_subordinates(self, USBEndpoint)
    Magic->>Endpoint: Create endpoint instances
    Endpoint->>Interface: add_endpoint(endpoint)
```

Sources: [facedancer/device.py:162-165](), [facedancer/configuration.py:110-113](), [facedancer/interface.py:85-89]()

### Parent-Child Relationships

Each level in the hierarchy maintains parent references for upward navigation:

```mermaid
graph TD
    subgraph "Parent References"
        Device["`USBDevice
        parent = None`"]
        Config["`USBConfiguration  
        parent = USBDevice`"]
        Interface["`USBInterface
        parent = USBConfiguration`"]
        Endpoint["`USBEndpoint
        parent = USBInterface`"]
    end
    
    Device --> Config
    Config --> Interface  
    Interface --> Endpoint
    
    subgraph "Navigation Methods"
        GetDevice["`get_device()
        Traverses to root`"]
    end
```

Sources: [facedancer/device.py:177-181](), [facedancer/configuration.py:153-155](), [facedancer/interface.py:116-118]()

## Event Delegation Through Hierarchy

### Data Flow Delegation

USB events flow down the hierarchy from device to endpoint, with each level delegating to its subordinates:

**Data Reception Flow**
```mermaid
flowchart TD
    DeviceHandler["USBDevice.handle_data_received(endpoint, data)"]
    ConfigHandler["USBConfiguration.handle_data_received(endpoint, data)"]
    InterfaceHandler["USBInterface.handle_data_received(endpoint, data)"]
    EndpointHandler["USBEndpoint.handle_data_received(data)"]
    
    DeviceHandler --> ConfigHandler
    ConfigHandler --> InterfaceHandler
    InterfaceHandler --> EndpointHandler
    
    DeviceHandler -->|"if not configured"| UnexpectedData["handle_unexpected_data_received()"]
    ConfigHandler -->|"if no matching interface"| UnexpectedData
    InterfaceHandler -->|"if no matching endpoint"| UnexpectedData
```

Sources: [facedancer/device.py:474-496](), [facedancer/configuration.py:180-200](), [facedancer/interface.py:179-196]()

### Request Handler Delegation

Control requests are processed through the hierarchy using the `USBRequestHandler` mixin:

```mermaid
graph TD
    subgraph "Request Handler Chain"
        DeviceHandlers["`USBDevice._request_handlers()
        Device-level handlers`"]
        ConfigHandlers["`USBConfiguration._get_subordinate_handlers()
        Returns interfaces`"]
        InterfaceHandlers["`USBInterface._request_handlers()
        Interface-level handlers`"]
        EndpointHandlers["`USBEndpoint._request_handlers()
        Endpoint-level handlers`"]
    end
    
    DeviceHandlers --> ConfigHandlers
    ConfigHandlers --> InterfaceHandlers
    InterfaceHandlers --> EndpointHandlers
```

Sources: [facedancer/device.py:567-574](), [facedancer/configuration.py:288-293](), [facedancer/interface.py:361-366]()

## Binary Descriptor Support

### Round-Trip Conversion

Each hierarchy level supports creation from binary USB descriptors and regeneration back to binary form:

| Class | Binary Creation Method | Code Generation Method |
|-------|----------------------|----------------------|
| `USBBaseDevice` | `from_binary_descriptor(data, strings)` | `generate_code(name)` |
| `USBConfiguration` | `from_binary_descriptor(data, strings)` | `generate_code(name, indent)` |
| `USBInterface` | `from_binary_descriptor(data, strings)` | `generate_code(name, indent)` |

**Binary Parsing Flow**
```mermaid
sequenceDiagram
    participant Parser as "Binary Parser"
    participant Device as "USBBaseDevice"
    participant Config as "USBConfiguration" 
    participant Interface as "USBInterface"
    participant Endpoint as "USBEndpoint"
    
    Parser->>Device: from_binary_descriptor(device_data)
    Device->>Device: Parse device descriptor fields
    Parser->>Config: from_binary_descriptor(config_data)
    Config->>Config: Parse remaining subordinate descriptors
    Config->>Interface: from_binary_descriptor(interface_data)
    Config->>Endpoint: from_binary_descriptor(endpoint_data)
    Config->>Interface: add_endpoint(endpoint)
    Device->>Config: add_configuration(config)
```

Sources: [facedancer/device.py:94-135](), [facedancer/configuration.py:50-103](), [facedancer/interface.py:62-78]()

### Code Generation

The hierarchy supports generating Python code that recreates the device structure:

```python
# Example generated code structure
@use_inner_classes_automatically  
class MyDevice(USBDevice):
    vendor_id = 0x1234
    product_id = 0x5678
    
    class Configuration_1(USBConfiguration):
        number = 1
        max_power = 500
        
        class Interface_0(USBInterface):
            number = 0
            class_number = 3
```

Sources: [facedancer/device.py:982-1017](), [facedancer/configuration.py:295-312](), [facedancer/interface.py:368-404]()

---

# Page: USB Descriptors

# USB Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/__init__.py](facedancer/__init__.py)
- [facedancer/descriptor.py](facedancer/descriptor.py)

</details>



## Purpose and Scope

This document covers the USB descriptor system in Facedancer, which provides the foundation for defining, managing, and serializing USB device descriptors. USB descriptors are data structures that describe device capabilities, configurations, and attributes to the USB host during enumeration and operation.

The descriptor system handles binary descriptor parsing, string descriptor management, and code generation for round-trip descriptor operations. For information about the broader device hierarchy that uses these descriptors, see [USB Device Hierarchy](#2.1). For endpoint-specific descriptor handling, see [USB Endpoints](#2.3).

## Descriptor Class Hierarchy

The descriptor system is built around a hierarchical class structure that mirrors USB specification requirements while providing Python-friendly abstractions.

### USBDescribable Base Class

The `USBDescribable` class serves as the abstract foundation for all descriptor-related objects, providing common functionality for binary descriptor parsing and type identification.

```mermaid
classDiagram
    class USBDescribable {
        +DESCRIPTOR_TYPE_NUMBER: int
        +handles_binary_descriptor(data): bool
        +from_binary_descriptor(data, strings): USBDescribable
    }
    
    class USBDescriptor {
        +raw: bytes
        +type_number: int
        +number: int
        +parent: USBDescribable
        +include_in_config: bool
        +__call__(index): bytes
        +get_identifier(): tuple
        +generate_code(name, indent): str
    }
    
    class USBStringDescriptor {
        +DESCRIPTOR_TYPE_NUMBER: 3
        +python_string: str
        +from_string(string, index): USBStringDescriptor
    }
    
    class USBClassDescriptor {
        +include_in_config: True
    }
    
    USBDescribable <|-- USBDescriptor
    USBDescriptor <|-- USBStringDescriptor
    USBDescriptor <|-- USBClassDescriptor
    
    note for USBDescribable "Abstract base with metaclass DescribableMeta"
    note for USBClassDescriptor "Deprecated: Use USBDescriptor with include_in_config=True"
```

**USBDescribable Class Structure**
- Provides `handles_binary_descriptor()` method for descriptor type matching based on `DESCRIPTOR_TYPE_NUMBER`
- Implements recursive `from_binary_descriptor()` parsing that delegates to appropriate subclasses
- Uses `DescribableMeta` metaclass for automatic registration and discovery of descriptor subclasses

Sources: [facedancer/descriptor.py:16-47]()

### USBDescriptor Core Implementation

The `USBDescriptor` class provides the concrete implementation for arbitrary USB descriptors with comprehensive functionality for binary operations and code generation.

```mermaid
graph TD
    A["USBDescriptor.__init__()"] --> B["Extract type_number from raw bytes"]
    B --> C["Set descriptor attributes"]
    C --> D["Ready for operations"]
    
    E["USBDescriptor.__call__()"] --> F["Return raw bytes"]
    
    G["from_binary_descriptor()"] --> H["Create USBDescriptor from binary data"]
    
    I["generate_code()"] --> J["Format raw bytes for display"]
    J --> K["Apply decorators (@include_in_config, @requestable)"]
    K --> L["Generate Python class definition"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
    style I fill:#f9f9f9
```

**Key USBDescriptor Features:**
- `raw` attribute stores the binary descriptor data
- `type_number` extracted automatically from byte 1 of raw data
- `include_in_config` flag determines inclusion in configuration descriptor responses
- `generate_code()` method creates Python code representation with proper formatting and decorators

Sources: [facedancer/descriptor.py:49-121]()

## String Descriptor Management System

Facedancer provides a comprehensive string descriptor management system that handles USB string descriptor creation, indexing, and retrieval with automatic index allocation.

### StringDescriptorManager Architecture

```mermaid
flowchart TD
    A["StringDescriptorManager"] --> B["next_index: int"]
    A --> C["descriptors: Dict[int, USBStringDescriptor]"]
    A --> D["indexes: Dict[str, int]"]
    
    E["add_string(string, index)"] --> F["Allocate index if None"]
    F --> G["Create USBStringDescriptor"]
    G --> H["Update mappings"]
    
    I["get_index(string)"] --> J{"String exists?"}
    J -->|Yes| K["Return existing index"]
    J -->|No| L["Call add_string()"]
    
    M["StringRef"] --> N["index: int"]
    M --> O["string: str"]
    
    P["StringRef.ensure()"] --> Q{"Input type?"}
    Q -->|StringRef| R["Return as-is"]
    Q -->|str| S["Create StringRef with string"]
    Q -->|int| T["Create StringRef with index"]
    Q -->|tuple| U["Create StringRef with both"]
    Q -->|None| V["Create StringRef with index 0"]
```

**StringDescriptorManager Responsibilities:**
- Maintains bidirectional mappings between strings and indexes
- Provides automatic index allocation with `next_index` tracking
- Handles index conflicts by updating existing descriptors
- Supports both explicit and automatic index assignment

Sources: [facedancer/descriptor.py:211-281]()

### StringRef Reference System

The `StringRef` class provides a flexible reference mechanism for string descriptors that supports various input formats and lazy resolution.

**StringRef Creation Patterns:**
- `StringRef(index=1)` - Reference by index only
- `StringRef(string="Device Name")` - Reference by string, index resolved later
- `StringRef(index=1, string="Device Name")` - Complete reference with both
- `StringRef.ensure(value)` - Automatic conversion from various input types

**StringRef Methods:**
- `field()` - Creates dataclass field factories for automatic initialization
- `lookup()` - Constructs StringRef from index using string mapping
- `generate_code()` - Produces code representation for round-trip operations

Sources: [facedancer/descriptor.py:154-209]()

## Binary Round-Trip Capabilities

Facedancer v3.1.0 introduced comprehensive binary round-trip capabilities that enable parsing existing USB descriptors and regenerating equivalent Python code.

### Binary Descriptor Parsing Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Base as "USBDescribable"
    participant Sub as "Descriptor Subclass"
    participant Factory as "USBDescriptor"
    
    Client->>Base: from_binary_descriptor(data)
    Base->>Base: Iterate through __subclasses__()
    
    loop For each subclass
        Base->>Sub: handles_binary_descriptor(data)
        Sub->>Sub: Check data[1] == DESCRIPTOR_TYPE_NUMBER
        alt Subclass handles descriptor
            Sub-->>Base: True
            Base->>Sub: from_binary_descriptor(data, strings)
            Sub-->>Client: Parsed descriptor instance
        else Subclass doesn't handle
            Sub-->>Base: False
        end
    end
    
    alt No subclass found
        Base->>Factory: USBDescriptor.from_binary_descriptor(data)
        Factory-->>Client: Generic descriptor instance
    end
```

**Parsing Process:**
1. `from_binary_descriptor()` examines the descriptor type in byte 1
2. Iterates through registered subclasses using `handles_binary_descriptor()`
3. Delegates parsing to the appropriate subclass or falls back to generic `USBDescriptor`
4. Returns properly typed descriptor instance with parsed attributes

Sources: [facedancer/descriptor.py:34-46](), [facedancer/descriptor.py:79-81]()

### Code Generation System

The code generation system produces Python class definitions that recreate the original descriptor when executed.

```mermaid
graph LR
    A["Binary Descriptor"] --> B["USBDescriptor.from_binary_descriptor()"]
    B --> C["Parsed USBDescriptor Instance"]
    C --> D["generate_code()"] 
    D --> E["Python Class Definition"]
    E --> F["Executable Python Code"]
    
    G["Raw Bytes Formatting"] --> H["Chunk into readable lines"]
    H --> I["Apply hex formatting"]
    I --> J["Include decorators"]
    
    D --> G
    
    style A fill:#f0f8ff
    style F fill:#f0f8ff
```

**Code Generation Features:**
- Intelligent byte array formatting with configurable chunk sizes
- Automatic decorator application (`@include_in_config`, `@requestable`)
- Proper indentation and Python syntax compliance
- Handles descriptors of any length with appropriate line wrapping

Sources: [facedancer/descriptor.py:83-120]()

## Descriptor Type System

Facedancer defines standard USB descriptor types through the `USBDescriptorTypeNumber` enumeration and provides decorator-based configuration.

### Standard Descriptor Types

| Type Number | Descriptor Type | Purpose |
|-------------|----------------|---------|
| 1 | DEVICE | Device descriptor defining device attributes |
| 2 | CONFIGURATION | Configuration descriptor defining device configuration |
| 3 | STRING | String descriptor containing Unicode strings |
| 4 | INTERFACE | Interface descriptor defining device interface |
| 5 | ENDPOINT | Endpoint descriptor defining transfer endpoint |
| 6 | DEVICE_QUALIFIER | Device qualifier for high-speed devices |
| 7 | OTHER_SPEED_CONFIGURATION | Alternative speed configuration |
| 8 | INTERFACE_POWER | Interface power descriptor |
| 33 | HID | HID class descriptor |
| 34 | REPORT | HID report descriptor |

Sources: [facedancer/descriptor.py:283-294]()

### Descriptor Configuration Decorators

```mermaid
graph TD
    A["@include_in_config"] --> B["Sets include_in_config = True"]
    B --> C["Descriptor included in GET_CONFIGURATION response"]
    
    D["@requestable(type_number, number)"] --> E["Sets type_number and number attributes"]
    E --> F["Descriptor available via GET_DESCRIPTOR request"]
    
    G["Descriptor Class Definition"] --> A
    G --> D
    
    H["adjust_defaults() function"] --> I["Modifies class default values"]
    A --> H
    D --> H
```

**Decorator Usage:**
- `@include_in_config` - Marks descriptors for automatic inclusion in configuration descriptor data
- `@requestable(type_number, number)` - Makes descriptors available through GET_DESCRIPTOR requests with specified type and index
- Both decorators use `adjust_defaults()` to modify class attribute defaults

Sources: [facedancer/descriptor.py:296-303](), [facedancer/magic.py]()

## Integration with Device Framework

The descriptor system integrates seamlessly with the broader Facedancer device framework, providing automatic descriptor management and request handling.

### Descriptor Lifecycle in Device Context

```mermaid
stateDiagram-v2
    [*] --> Created: "Descriptor class definition"
    Created --> Registered: "Metaclass registration"
    Registered --> Instantiated: "Device initialization"
    Instantiated --> Requested: "GET_DESCRIPTOR request"
    Requested --> Serialized: "__call__() method"
    Serialized --> Transmitted: "USB response"
    Transmitted --> Requested: "Subsequent requests"
    
    note right of Registered: "DescribableMeta handles\nautomatic registration"
    note right of Serialized: "Raw bytes returned\nfor USB transmission"
```

**Device Integration Points:**
- Descriptors are automatically discovered and registered through metaclass mechanisms
- String descriptors are managed centrally through `StringDescriptorManager`
- Configuration descriptors aggregate subordinate descriptors automatically
- Request handlers route GET_DESCRIPTOR requests to appropriate descriptor instances

Sources: [facedancer/descriptor.py:16-47](), [facedancer/magic.py]()

---

# Page: USB Endpoints

# USB Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/endpoint.py](facedancer/endpoint.py)

</details>



USB endpoints represent the fundamental data transfer points in USB devices, serving as the communication channels between the USB host and device. This document covers the `USBEndpoint` class implementation, its configuration management, data transfer handling, and integration with the broader USB device framework.

For information about the overall USB device hierarchy, see [USB Device Hierarchy](#2.1). For details about USB request processing that occurs through endpoints, see [Request Handling](#2.4).

## Endpoint Structure and Configuration

The `USBEndpoint` class provides a comprehensive representation of USB endpoints with support for all standard USB transfer types and attributes. Each endpoint is uniquely identified by its number and direction, with additional configuration parameters that determine its behavior.

```mermaid
classDiagram
    class USBEndpoint {
        +number: int
        +direction: USBDirection
        +transfer_type: USBTransferType
        +synchronization_type: USBSynchronizationType
        +usage_type: USBUsageType
        +max_packet_size: int
        +interval: int
        +extra_bytes: bytes
        +attached_descriptors: List[USBDescriptor]
        +requestable_descriptors: Dict
        +send(data, blocking)
        +handle_data_received(data)
        +handle_data_requested()
        +handle_buffer_empty()
        +get_address()
        +add_descriptor(descriptor)
    }
    
    class USBDirection {
        <<enumeration>>
        IN
        OUT
    }
    
    class USBTransferType {
        <<enumeration>>
        CONTROL
        ISOCHRONOUS  
        BULK
        INTERRUPT
    }
    
    class USBSynchronizationType {
        <<enumeration>>
        NONE
        ASYNCHRONOUS
        ADAPTIVE
        SYNCHRONOUS
    }
    
    class USBUsageType {
        <<enumeration>>
        DATA
        FEEDBACK
        IMPLICIT_FEEDBACK
    }
    
    USBEndpoint --> USBDirection
    USBEndpoint --> USBTransferType
    USBEndpoint --> USBSynchronizationType
    USBEndpoint --> USBUsageType
```

**Endpoint Configuration Parameters**

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `number` | Endpoint number (0-15) | Required |
| `direction` | Data flow direction (IN/OUT) | Required |
| `transfer_type` | Transfer mechanism | `USBTransferType.BULK` |
| `synchronization_type` | Synchronization mode | `USBSynchronizationType.NONE` |
| `usage_type` | Usage classification | `USBUsageType.DATA` |
| `max_packet_size` | Maximum packet size in bytes | 64 |
| `interval` | Polling interval for interrupt endpoints | 0 |

Sources: [facedancer/endpoint.py:26-66]()

## Data Transfer Handling

USB endpoints implement event-driven data transfer handling through a set of callback methods that respond to different transfer scenarios. The system supports both blocking and non-blocking data transmission modes.

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Device as "USBDevice"
    participant Endpoint as "USBEndpoint"
    participant Backend as "Hardware Backend"
    
    Note over Host,Backend: "IN Transfer (Device to Host)"
    Host->>Device: "Data Request (NAK)"
    Device->>Endpoint: "handle_data_requested()"
    Endpoint->>Endpoint: "Prepare response data"
    Endpoint->>Device: "send(data)"
    Device->>Backend: "_send_in_packets()"
    Backend->>Host: "USB Data Response"
    
    Note over Host,Backend: "OUT Transfer (Host to Device)"
    Host->>Backend: "USB Data Packet"
    Backend->>Device: "handle_data_available()"
    Device->>Endpoint: "handle_data_received(data)"
    Endpoint->>Endpoint: "Process received data"
    
    Note over Host,Backend: "Buffer Management"
    Backend->>Device: "Buffer empty notification"
    Device->>Endpoint: "handle_buffer_empty()"
```

**Data Transfer Methods**

The `send()` method handles outbound data transmission for IN endpoints, supporting both blocking and non-blocking modes. The method automatically handles packet fragmentation based on the endpoint's `max_packet_size` configuration.

```python
# Example usage patterns
endpoint.send(data, blocking=False)  # Non-blocking transmission
endpoint.send(data, blocking=True)   # Wait for completion
```

**Event Handler Methods**

- `handle_data_received(data)`: Processes incoming data on OUT endpoints
- `handle_data_requested()`: Responds to host requests for data on IN endpoints  
- `handle_buffer_empty()`: Handles buffer empty notifications for flow control

Sources: [facedancer/endpoint.py:121-153]()

## Endpoint Addressing

USB endpoints use a composite addressing scheme that combines the endpoint number with a direction bit. The framework provides utilities for address computation and matching that handle the USB specification's addressing requirements.

```mermaid
graph TD
    subgraph "Endpoint Address Structure"
        A["endpoint_number (0-15)"] --> C["address_for_number()"]
        B["direction (IN/OUT)"] --> C
        C --> D["8-bit endpoint address"]
        D --> E["Bit 7: Direction (0=OUT, 1=IN)"]
        D --> F["Bits 0-3: Endpoint Number"]
        D --> G["Bits 4-6: Reserved (0)"]
    end
    
    subgraph "Address Matching"
        H["USB Request Address"] --> I["matches_identifier()"]
        I --> J["Mask: 0b10001111"]
        J --> K["Compare with endpoint address"]
    end
    
    subgraph "Address Properties"
        L["USBEndpoint.address"] --> M["address_for_number()"]
        L --> N["get_address()"]
        M --> O["Direction bit manipulation"]
        N --> O
    end
```

The address computation logic handles the USB specification's requirement that IN endpoints have bit 7 set (0x80 mask) while OUT endpoints have bit 7 clear.

Sources: [facedancer/endpoint.py:110-176](), [facedancer/endpoint.py:240-246]()

## Request Processing Integration

Endpoints participate in the USB request handling system through the `USBRequestHandler` interface, enabling them to respond to endpoint-specific control requests such as feature management and status queries.

```mermaid
graph LR
    subgraph "Request Handler Integration"
        A["USBEndpoint"] --> B["USBRequestHandler"]
        B --> C["_request_handler_methods"]
        C --> D["get_request_handler_methods()"]
        D --> E["@standard_request_handler"]
        E --> F["@to_this_endpoint"]
    end
    
    subgraph "Standard Request Handlers"
        G["handle_clear_feature_request()"] --> H["CLEAR_FEATURE processing"]
        H --> I["request.acknowledge()"]
    end
    
    subgraph "Request Routing"
        J["USB Control Request"] --> K["Device request routing"]
        K --> L["Endpoint-specific handlers"]
        L --> M["@to_this_endpoint filter"]
        M --> N["Execute handler method"]
    end
```

The framework automatically discovers and registers request handler methods during endpoint initialization, enabling declarative request processing through decorator-based handlers.

Sources: [facedancer/endpoint.py:102-103](), [facedancer/endpoint.py:155-161](), [facedancer/endpoint.py:253-254]()

## Descriptor Management

Endpoints support two categories of USB descriptors: attached descriptors that are included in configuration responses, and requestable descriptors that can be retrieved through separate GET_DESCRIPTOR requests.

```mermaid
graph TB
    subgraph "Descriptor Categories"
        A["USBDescriptor"] --> B["include_in_config = True"]
        A --> C["include_in_config = False"]
        B --> D["attached_descriptors[]"]
        C --> E["requestable_descriptors{}"]
    end
    
    subgraph "Descriptor Registration"
        F["add_descriptor()"] --> G["Check include_in_config"]
        G --> H["Attached: Add to list"]
        G --> I["Requestable: Check conflicts"]
        I --> J["Add to lookup table"]
        I --> K["Raise Exception if duplicate"]
    end
    
    subgraph "Descriptor Access"
        L["GET_CONFIGURATION"] --> M["Return attached_descriptors"]
        N["GET_DESCRIPTOR"] --> O["Lookup in requestable_descriptors"]
        O --> P["Key: (type_number, descriptor_number)"]
    end
```

The descriptor management system prevents conflicts by checking for duplicate descriptor identifiers and maintains parent relationships for proper device hierarchy traversal.

Sources: [facedancer/endpoint.py:186-215]()

## Binary Format Support

The framework provides round-trip binary descriptor support, enabling endpoints to be created from existing USB device descriptors and to generate binary representations of their configuration.

```mermaid
flowchart TD
    subgraph "Binary Descriptor Parsing"
        A["Raw descriptor bytes"] --> B["from_binary_descriptor()"]
        B --> C["struct.unpack_from()"]
        C --> D["Extract address, attributes"]
        D --> E["Parse bit fields"]
        E --> F["Create USBEndpoint instance"]
    end
    
    subgraph "Descriptor Generation"
        G["USBEndpoint instance"] --> H["get_descriptor()"]
        H --> I["Pack core fields"]
        I --> J["Add extra_bytes"]
        J --> K["Return binary descriptor"]
    end
    
    subgraph "Code Generation"
        L["USBEndpoint instance"] --> M["generate_code()"]
        M --> N["Generate class definition"]
        N --> O["Include nested descriptors"]
        O --> P["Return Python code string"]
    end
```

**Binary Descriptor Structure**

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0 | 1 | bLength | Descriptor length |
| 1 | 1 | bDescriptorType | Type (0x05 for endpoint) |
| 2 | 1 | bEndpointAddress | Address with direction bit |
| 3 | 1 | bmAttributes | Transfer and sync attributes |
| 4 | 2 | wMaxPacketSize | Maximum packet size |
| 6 | 1 | bInterval | Polling interval |
| 7+ | Variable | Extra bytes | Implementation-specific data |

Sources: [facedancer/endpoint.py:68-94](), [facedancer/endpoint.py:217-234](), [facedancer/endpoint.py:269-308]()

---

# Page: Request Handling

# Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/devices/ftdi.py](facedancer/devices/ftdi.py)
- [facedancer/devices/umass/umass.py](facedancer/devices/umass/umass.py)
- [facedancer/request.py](facedancer/request.py)

</details>



This document covers the USB control request handling system in Facedancer, which processes Setup packets sent to endpoint 0 of emulated USB devices. The request handling system uses Python decorators to route incoming control requests to appropriate handler functions based on request type, recipient, and other criteria.

For information about data transfer handling on non-control endpoints, see [USB Endpoints](#2.3). For details about the broader USB device framework, see [Core USB Device Framework](#2).

## USB Control Request Overview

USB control requests are sent over endpoint 0 and follow a specific protocol defined in the USB specification. The Facedancer framework represents these requests using the `USBControlRequest` class, which parses the 8-byte setup packet and any associated data.

### Request Structure

```mermaid
graph TB
    subgraph "USB Control Request Packet"
        A[bmRequestType]
        B[bRequest]
        C[wValue]
        D[wIndex]
        E[wLength]
        F[Data]
    end
    
    subgraph "USBControlRequest Fields"
        G[direction]
        H[type]
        I[recipient]
        J[number]
        K[value]
        L[index]
        M[length]
        N[data]
    end
    
    A --> G
    A --> H
    A --> I
    B --> J
    C --> K
    D --> L
    E --> M
    F --> N
```

The `USBControlRequest` class automatically parses the setup packet fields and provides convenient access methods for handling the request.

Sources: [facedancer/request.py:201-246]()

## Request Handler Decorators

Facedancer provides a decorator-based system for registering control request handlers. Handlers are functions decorated with specific decorators that define when they should be called.

### Primary Request Type Decorators

| Decorator | Purpose | USB Request Type |
|-----------|---------|------------------|
| `@standard_request_handler` | Standard USB requests | `USBRequestType.STANDARD` |
| `@class_request_handler` | USB device class requests | `USBRequestType.CLASS` |
| `@vendor_request_handler` | Vendor-specific requests | `USBRequestType.VENDOR` |
| `@reserved_request_handler` | Reserved request type | `USBRequestType.RESERVED` |

### Recipient Refinement Decorators

Additional decorators can be chained to refine which requests trigger a handler:

```mermaid
graph LR
    A["@vendor_request_handler(number=1)"] --> B["@to_device"]
    A --> C["@to_this_interface"]
    A --> D["@to_this_endpoint"]
    A --> E["@to_any_interface"]
    A --> F["@to_any_endpoint"]
    A --> G["@to_other"]
```

These decorators use the `_wrap_with_field_matcher` function to create conditional wrappers around handler functions.

Sources: [facedancer/request.py:133-150](), [facedancer/request.py:157-179]()

## Request Processing Flow

When a USB control request arrives, it flows through the following processing pipeline:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Backend as "Hardware Backend"
    participant Device as "USBDevice"
    participant Handler as "Request Handler"
    
    Host->>Backend: "Setup Packet + Data"
    Backend->>Device: "handle_request(request)"
    Device->>Device: "_request_handlers()"
    
    loop "For each handler"
        Device->>Handler: "handler(self, request)"
        Handler->>Handler: "Check conditions"
        alt "Conditions match"
            Handler->>Handler: "Execute handler function"
            Handler->>Device: "request.reply() or request.ack()"
        else "Conditions don't match"
            Handler->>Device: "raise NotImplementedError()"
        end
    end
    
    Device->>Device: "_call_subordinate_handlers(request)"
    Device->>Backend: "Control response"
    Backend->>Host: "USB Response"
```

The `USBRequestHandler.handle_request()` method orchestrates this flow by:

1. Iterating through all registered handlers via `_request_handlers()`
2. Calling each handler with the request object
3. Allowing multiple handlers to process the same request (for observers)
4. Delegating to subordinate handlers via `_call_subordinate_handlers()`

Sources: [facedancer/request.py:400-425]()

## Request Object API

The `USBControlRequest` class provides methods for handlers to respond to requests:

### Response Methods

```mermaid
graph TB
    subgraph "USBControlRequest Response API"
        A[reply]
        B[acknowledge/ack]
        C[stall]
    end
    
    subgraph "Usage Patterns"
        D["request.reply(data)"]
        E["request.ack()"]
        F["request.stall()"]
    end
    
    A --> D
    B --> E
    C --> F
    
    subgraph "Backend Communication"
        G["device.control_send()"]
        H["device.stall()"]
    end
    
    D --> G
    E --> G
    F --> H
```

### Request Properties

The request object provides access to parsed fields and convenience properties:

| Property | Description | Type |
|----------|-------------|------|
| `direction` | Request direction (IN/OUT) | `USBDirection` |
| `type` | Request type (STANDARD/CLASS/VENDOR/RESERVED) | `USBRequestType` |
| `recipient` | Target recipient (DEVICE/INTERFACE/ENDPOINT/OTHER) | `USBRequestRecipient` |
| `number` | Request number (bRequest field) | `int` |
| `value` | wValue field | `int` |
| `index` | wIndex field | `int` |
| `length` | wLength field | `int` |
| `data` | Associated data payload | `bytes` |

Sources: [facedancer/request.py:252-286](), [facedancer/request.py:293-329]()

## Handler Implementation Examples

### Vendor Request Handler Example

The FTDI device demonstrates comprehensive vendor request handling:

```mermaid
graph TB
    subgraph "FTDI Vendor Request Handlers"
        A["@vendor_request_handler(number=0)<br/>handle_reset_request"]
        B["@vendor_request_handler(number=1)<br/>handle_modem_ctrl_request"]
        C["@vendor_request_handler(number=2)<br/>handle_set_flow_ctrl_request"]
        D["@vendor_request_handler(number=3)<br/>handle_set_baud_rate_request"]
        E["@vendor_request_handler(number=5)<br/>handle_get_modem_status_request"]
    end
    
    subgraph "Handler Actions"
        F["request.acknowledge()"]
        G["request.reply(data)"]
        H["request.stall()"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> G
    C --> H
    D --> H
```

### Class Request Handler Example

The USB Mass Storage device shows class-specific request handling:

```mermaid
graph TB
    subgraph "Mass Storage Class Handlers"
        A["@class_request_handler(number=254)<br/>@to_this_interface<br/>handle_get_max_lun_request"]
        B["@class_request_handler(number=255)<br/>@to_this_interface<br/>handle_bulk_only_mass_storage_reset_request"]
    end
    
    subgraph "Handler Logic"
        C["request.reply(b'\\x00')"]
        D["request.reply(b'')"]
    end
    
    A --> C
    B --> D
```

Sources: [facedancer/devices/ftdi.py:95-212](), [facedancer/devices/umass/umass.py:103-111]()

## Handler Registration and Discovery

The framework automatically discovers handler methods using introspection:

```mermaid
graph TB
    subgraph "Handler Discovery Process"
        A["get_request_handler_methods(cls)"]
        B["inspect.getmembers(cls)"]
        C["isinstance(m, ControlRequestHandler)"]
        D["Return handler list"]
    end
    
    A --> B
    B --> C
    C --> D
    
    subgraph "ControlRequestHandler Class"
        E["__init__(handler_function, execution_condition)"]
        F["__call__(caller, request)"]
        G["add_condition(condition)"]
        H["add_field_matcher(field_name, field_value)"]
    end
```

The `ControlRequestHandler` class wraps decorated functions and manages their execution conditions. When decorators are applied, they create instances of this class that encapsulate both the handler function and the conditions under which it should execute.

Sources: [facedancer/request.py:60-103](), [facedancer/request.py:186-194]()

## Conditional Request Matching

The decorator system uses a flexible condition matching system:

```mermaid
graph TB
    subgraph "Condition Evaluation"
        A["Base condition from decorator"]
        B["Field matchers from kwargs"]
        C["Refinement decorators"]
        D["Combined condition function"]
    end
    
    A --> D
    B --> D
    C --> D
    
    subgraph "Execution Flow"
        E["Request arrives"]
        F["Evaluate combined condition"]
        G["Execute handler if match"]
        H["Raise NotImplementedError if no match"]
    end
    
    E --> F
    F --> G
    F --> H
```

The `_wrap_with_field_matcher` function creates wrappers that check specific request fields, while the `ControlRequestHandler.add_condition` method allows chaining multiple conditions together.

Sources: [facedancer/request.py:18-57](), [facedancer/request.py:84-98]()

---

# Page: Hardware Backends

# Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/backends/base.py](facedancer/backends/base.py)
- [facedancer/backends/moondancer.py](facedancer/backends/moondancer.py)
- [facedancer/core.py](facedancer/core.py)
- [facedancer/proxy.py](facedancer/proxy.py)

</details>



This document covers the hardware backend system in Facedancer, which provides an abstraction layer between the core USB device framework and the underlying hardware platforms. The backend system enables the same USB device definitions to work across different hardware implementations through automatic detection and a common interface.

For information about creating custom USB devices that use these backends, see [Development Guide](#6). For details about the core USB device framework that sits above the backends, see [Core USB Device Framework](#2).

## Backend Architecture

The hardware backend system is built around two main base classes that work together to provide hardware abstraction:

```mermaid
classDiagram
    class FacedancerApp {
        +app_name: str
        +app_num: int
        +autodetect(verbose, quirks)
        +_find_appropriate_subclass(backend_name)
        +appropriate_for_environment(backend_name)
    }
    
    class FacedancerBackend {
        +connect(usb_device, max_packet_size_ep0, device_speed)
        +disconnect()
        +send_on_endpoint(endpoint_number, data, blocking)
        +read_from_endpoint(endpoint_number)
        +service_irqs()
        +configured(configuration)
        +stall_endpoint(endpoint_number, direction)
    }
    
    class MoondancerApp {
        +app_name: "Moondancer"
        +SUPPORTED_ENDPOINTS: 16
        +api: moondancer
        +device: Cynthion
        +handle_bus_reset()
        +handle_receive_control(endpoint_number)
        +handle_receive_packet(endpoint_number)
    }
    
    class InterruptEvent {
        +USB_BUS_RESET: int
        +USB_RECEIVE_CONTROL: int
        +USB_RECEIVE_PACKET: int
        +USB_SEND_COMPLETE: int
        +event: int
        +endpoint_number: int
    }
    
    FacedancerApp <|-- MoondancerApp
    FacedancerBackend <|-- MoondancerApp
    MoondancerApp --> InterruptEvent
    
    note for FacedancerApp "Provides autodetection and\nbackend selection logic"
    note for FacedancerBackend "Defines hardware interface\ncontract for all backends"
    note for MoondancerApp "Concrete implementation\nfor Cynthion devices"
```

**Backend Class Hierarchy and Responsibilities**

Sources: [facedancer/core.py:25-95](), [facedancer/backends/base.py:5-194](), [facedancer/backends/moondancer.py:77-143]()

## Backend Autodetection

The backend system automatically selects the appropriate hardware backend based on environment variables and hardware availability:

```mermaid
flowchart TD
    A["FacedancerUSBApp()"] --> B["FacedancerApp.autodetect()"]
    B --> C{"Check BACKEND env var"}
    C -->|Set| D["backend_name = environ['BACKEND']"]
    C -->|Not Set| E["backend_name = None"]
    D --> F["_find_appropriate_subclass()"]
    E --> F
    F --> G["Iterate through subclasses"]
    G --> H["subclass.appropriate_for_environment()"]
    H -->|True| I["Return selected backend"]
    H -->|False| J["Try next subclass"]
    J --> G
    I --> K["Initialize backend instance"]
    F -->|No match| L["Raise DeviceNotFoundError"]
```

**Backend Selection Flow**

The autodetection process follows this sequence:

1. **Environment Check**: Reads `BACKEND` environment variable if set
2. **Recursive Search**: Traverses the class hierarchy using `_find_appropriate_subclass()`
3. **Environment Test**: Each backend class implements `appropriate_for_environment()`
4. **Backend Selection**: Returns first backend that reports appropriate for environment

Sources: [facedancer/core.py:29-59](), [facedancer/core.py:61-80]()

## Backend Interface

The `FacedancerBackend` abstract base class defines the hardware interface contract that all backends must implement:

| Method Category | Methods | Purpose |
|-----------------|---------|---------|
| **Connection Management** | `connect()`, `disconnect()` | Establish/teardown connection to host |
| **Data Transfer** | `send_on_endpoint()`, `read_from_endpoint()` | Endpoint data operations |
| **Control Operations** | `send_on_control_endpoint()`, `ack_status_stage()` | Control transfer handling |
| **Endpoint Control** | `stall_endpoint()`, `clear_halt()` | Endpoint state management |
| **Configuration** | `configured()`, `set_address()` | Device configuration |
| **Event Processing** | `service_irqs()` | Main event loop processing |

### Core Backend Methods

```mermaid
sequenceDiagram
    participant USBDevice
    participant Backend as "FacedancerBackend"
    participant Hardware as "Physical Hardware"
    
    Note over USBDevice,Hardware: Connection Establishment
    USBDevice->>Backend: connect(usb_device, max_packet_size_ep0, device_speed)
    Backend->>Hardware: Configure hardware for device emulation
    
    Note over USBDevice,Hardware: Event Processing Loop
    loop Main Event Loop
        Backend->>Hardware: service_irqs()
        Hardware-->>Backend: Interrupt events
        Backend->>USBDevice: handle_request() / handle_data_available()
        USBDevice-->>Backend: send_on_endpoint() / ack_status_stage()
        Backend->>Hardware: Write data to endpoint
    end
    
    Note over USBDevice,Hardware: Configuration
    USBDevice->>Backend: configured(configuration)
    Backend->>Hardware: Set up endpoints for configuration
```

**Backend Interface Usage Pattern**

Sources: [facedancer/backends/base.py:5-194]()

## Moondancer Backend Implementation

The `MoondancerApp` provides a concrete implementation for Cynthion devices, demonstrating the backend interface in practice:

### Cynthion Device Integration

```python
# Backend initialization
device = cynthion.Cynthion()
self.api = self.device.apis.moondancer
```

### Interrupt Event Processing

The Moondancer backend processes hardware interrupts through the `InterruptEvent` system:

```mermaid
stateDiagram-v2
    [*] --> service_irqs
    service_irqs --> get_interrupt_events
    get_interrupt_events --> parse_events
    
    parse_events --> USB_BUS_RESET
    parse_events --> USB_RECEIVE_CONTROL
    parse_events --> USB_RECEIVE_PACKET
    parse_events --> USB_SEND_COMPLETE
    
    USB_BUS_RESET --> handle_bus_reset
    USB_RECEIVE_CONTROL --> handle_receive_control
    USB_RECEIVE_PACKET --> handle_receive_packet
    USB_SEND_COMPLETE --> handle_send_complete
    
    handle_bus_reset --> service_irqs
    handle_receive_control --> service_irqs
    handle_receive_packet --> service_irqs
    handle_send_complete --> service_irqs
```

**Moondancer Event Processing State Machine**

The backend maps hardware interrupt events to specific handler methods:

| Event Type | Handler Method | Purpose |
|------------|----------------|---------|
| `USB_BUS_RESET` | `handle_bus_reset()` | Process USB bus reset |
| `USB_RECEIVE_CONTROL` | `handle_receive_control()` | Handle control transfers |
| `USB_RECEIVE_PACKET` | `handle_receive_packet()` | Process endpoint data |
| `USB_SEND_COMPLETE` | `handle_send_complete()` | Confirm data transmission |

Sources: [facedancer/backends/moondancer.py:22-72](), [facedancer/backends/moondancer.py:424-463]()

### Backend-Specific Features

The Moondancer backend includes several Cynthion-specific features:

**Quirks Support**: Handles USB platform quirks through the `QuirkFlag` system:
```python
if 'manual_set_address' in self.quirks:
    quirks |= QuirkFlag.MANUAL_SET_ADDRESS
```

**Control Request Handling**: Implements sophisticated control transfer processing including support for multi-stage transfers with pending request tracking.

**Endpoint Configuration**: Dynamically configures endpoints based on device configuration using endpoint triplets `(address, max_packet_size, transfer_type)`.

Sources: [facedancer/backends/moondancer.py:23-25](), [facedancer/backends/moondancer.py:200-207](), [facedancer/backends/moondancer.py:272-289]()

## Backend Environment Detection

Each backend implements `appropriate_for_environment()` to determine if it can operate in the current environment:

```mermaid
flowchart TD
    A["appropriate_for_environment(backend_name)"] --> B{"backend_name specified?"}
    B -->|Yes| C{"backend_name matches?"}
    C -->|No| D["Return False"]
    C -->|Yes| E["Check hardware availability"]
    B -->|No| E
    E --> F{"Import backend dependencies"}
    F -->|ImportError| G["Return False"]
    F -->|Success| H{"Detect hardware"}
    H -->|Found| I["Return True"]
    H -->|Not Found| J["Return False"]
```

**Backend Environment Detection Logic**

For the Moondancer backend, the detection process:
1. Checks if specific backend name requested (must be "cynthion")
2. Attempts to import `cynthion` module
3. Creates `cynthion.Cynthion()` instance
4. Verifies device supports 'moondancer' API

Sources: [facedancer/backends/moondancer.py:146-172]()

## Legacy and Modern Backends

The backend system supports multiple hardware platforms through different backend implementations:

| Backend Type | Hardware Platform | Status | Key Features |
|--------------|------------------|--------|--------------|
| **MoondancerApp** | Cynthion devices | Modern | Full USB 3.0 support, advanced event handling |
| **HydradancerHostApp** | HydraUSB3 boards | Modern | High-speed USB emulation |
| **GreatDancerApp** | GreatFET devices | Legacy | Basic USB device emulation |
| **MAXUSBApp** | MAXUSB hardware | Legacy | Original Facedancer platform |

The modular backend architecture allows adding new hardware support by implementing the `FacedancerBackend` interface and providing appropriate environment detection.

Sources: [facedancer/backends/moondancer.py:77-82]()

---

# Page: Modern Backends

# Modern Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [facedancer/backends/__init__.py](facedancer/backends/__init__.py)
- [facedancer/backends/base.py](facedancer/backends/base.py)
- [facedancer/backends/hydradancer.py](facedancer/backends/hydradancer.py)
- [facedancer/backends/moondancer.py](facedancer/backends/moondancer.py)
- [facedancer/proxy.py](facedancer/proxy.py)

</details>



This document covers the two primary modern hardware backends that support current Facedancer hardware platforms: **Moondancer** (for Cynthion devices) and **HydraDancer** (for HydraUSB3/HydraDancer boards). These backends provide full-featured USB device emulation capabilities with support for multiple USB speeds and advanced features.

For information about legacy hardware backends like GreatFET and MAXUSB, see [Legacy Backends](#3.2). For the overall backend system architecture and autodetection mechanism, see [Hardware Backends](#3).

## Backend Architecture Overview

Modern backends implement the `FacedancerBackend` interface and integrate with the automatic backend detection system. Both backends support high-performance USB emulation with event-driven architectures and advanced endpoint management.

```mermaid
classDiagram
    class FacedancerBackend {
        +appropriate_for_environment(backend_name: str) bool
        +connect(usb_device: USBDevice, max_packet_size_ep0: int, device_speed: DeviceSpeed)
        +disconnect()
        +service_irqs()
        +send_on_endpoint(endpoint_number: int, data: bytes, blocking: bool)
        +read_from_endpoint(endpoint_number: int) bytes
        +stall_endpoint(endpoint_number: int, direction: USBDirection)
        +configured(configuration: USBConfiguration)
    }
    
    class MoondancerApp {
        +app_name: "Moondancer"
        +SUPPORTED_ENDPOINTS: 16
        +api: moondancer_api
        +device: Cynthion
        +endpoint_stalled: Dict
        +pending_control_request: USBControlRequest
        +configured_endpoints: Dict
        +handle_receive_control(endpoint_number: int)
        +handle_receive_packet(endpoint_number: int)
        +handle_ep_in_nak_status(nak_status: int)
    }
    
    class HydradancerHostApp {
        +app_name: "Hydradancer Host"
        +USB2_MAX_EP_IN: 16
        +api: HydradancerBoard
        +ep_transfer_queue: List
        +ep_in: Dict[int, USBEndpoint]
        +ep_out: Dict[int, USBEndpoint]
        +handle_control_request()
        +handle_data_endpoints()
        +handle_bus_reset()
    }
    
    class HydradancerBoard {
        +MAX_PACKET_SIZE: 1024
        +endpoints_mapping: Dict[int, int]
        +hydradancer_status: Dict
        +device: usb.core.Device
        +fetch_events() List[HydradancerEvent]
        +send(ep_num: int, data: bytes)
        +read(ep_num: int, blocking: bool) bytes
    }
    
    FacedancerBackend <|-- MoondancerApp
    FacedancerBackend <|-- HydradancerHostApp
    HydradancerHostApp --> HydradancerBoard
```

Sources: [facedancer/backends/base.py:5-194](), [facedancer/backends/moondancer.py:77-142](), [facedancer/backends/hydradancer.py:44-83](), [facedancer/backends/hydradancer.py:391-463]()

## Moondancer Backend (Cynthion)

The `MoondancerApp` backend provides support for Cynthion USB test instruments, offering high-performance USB device emulation with full and high-speed support.

### Hardware Detection and Initialization

The Moondancer backend automatically detects Cynthion devices through the `cynthion` Python module and validates API compatibility:

```mermaid
sequenceDiagram
    participant App as "FacedancerApp.autodetect"
    participant Moondancer as "MoondancerApp"
    participant Cynthion as "cynthion.Cynthion"
    participant API as "moondancer_api"
    
    App->>Moondancer: appropriate_for_environment(backend_name)
    Moondancer->>Cynthion: Cynthion()
    Cynthion-->>Moondancer: device instance
    Moondancer->>Cynthion: supports_api('moondancer')
    Cynthion-->>Moondancer: True/False
    Moondancer-->>App: True if compatible
    
    Note over App,API: If selected as backend
    App->>Moondancer: __init__(device, verbose, quirks)
    Moondancer->>Cynthion: get_exclusive_access()
    Moondancer->>API: device.apis.moondancer
    Moondancer->>Moondancer: Initialize endpoint_stalled dict
    Moondancer->>Moondancer: Initialize configured_endpoints dict
```

Sources: [facedancer/backends/moondancer.py:146-172](), [facedancer/backends/moondancer.py:87-142]()

### Event Processing Architecture

Moondancer uses an interrupt-driven event system with four primary event types handled through the `service_irqs()` method:

```mermaid
graph TD
    A["service_irqs()"] --> B["api.get_interrupt_events()"]
    B --> C{Parse Events}
    
    C --> D["InterruptEvent.USB_BUS_RESET"]
    C --> E["InterruptEvent.USB_RECEIVE_CONTROL"]  
    C --> F["InterruptEvent.USB_RECEIVE_PACKET"]
    C --> G["InterruptEvent.USB_SEND_COMPLETE"]
    
    D --> D1["handle_bus_reset()"]
    E --> E1["handle_receive_control(ep_num)"]
    F --> F1["handle_receive_packet(ep_num)"]
    F --> F2["handle_receive_control_packet(ep_num)"]
    G --> G1["handle_send_complete(ep_num)"]
    
    A --> H["api.get_nak_status()"]
    H --> I["handle_ep_in_nak_status(nak_status)"]
    
    E1 --> E2["Setup stage processing"]
    E1 --> E3["Control data stage queuing"]
    F1 --> F4["Bulk/Interrupt data handling"]
    F2 --> F5["Control data stage completion"]
    I --> I1["connected_device.handle_nak(ep_num)"]
```

Sources: [facedancer/backends/moondancer.py:424-463](), [facedancer/backends/moondancer.py:27-72](), [facedancer/backends/moondancer.py:467-617]()

### USB Speed and Endpoint Support

Moondancer supports **16 endpoints** and operates at **Full Speed** (12 Mbps) and **High Speed** (480 Mbps). The backend validates speed compatibility during connection:

| Feature | Specification |
|---------|---------------|
| Supported Speeds | Full Speed, High Speed |
| Max Endpoints | 16 (SUPPORTED_ENDPOINTS constant) |
| Control Endpoint | EP0 with configurable max packet size |
| Endpoint Types | Control, Bulk, Interrupt |
| Quirks Support | Manual SET_ADDRESS handling |

Sources: [facedancer/backends/moondancer.py:84-85](), [facedancer/backends/moondancer.py:183-214](), [facedancer/backends/moondancer.py:200-205]()

## HydraDancer Backend (HydraUSB3)

The `HydradancerHostApp` backend supports HydraUSB3 and HydraDancer boards, providing USB device emulation across all three USB speeds with advanced endpoint mapping capabilities.

### Hardware Communication Architecture

HydraDancer uses a dual-board architecture where a control board manages USB communication with an emulation board:

```mermaid
graph LR
    subgraph "Host Computer"
        A["HydradancerHostApp"]
        B["HydradancerBoard"]
        A --> B
    end
    
    subgraph "HydraUSB3 Hardware"
        C["Control Board<br/>USB 3.0 SuperSpeed"]
        D["Emulation Board<br/>USB 2.0 Device"]
        C <--> D
    end
    
    subgraph "Target Host"
        E["USB Host Controller"]
    end
    
    B <--> C
    D <--> E
    
    B --> F["USB Control Transfers<br/>Vendor Requests 50-60"]
    B --> G["Bulk Endpoints<br/>Data Transfer"]
    B --> H["Interrupt Endpoint 1<br/>Event Polling"]
```

Sources: [facedancer/backends/hydradancer.py:391-542](), [facedancer/backends/hydradancer.py:397-432]()

### Event Processing and Endpoint Management

HydraDancer uses a custom event system with endpoint mapping between emulated endpoints and physical control board endpoints:

```mermaid
sequenceDiagram
    participant App as "HydradancerHostApp"
    participant Board as "HydradancerBoard"
    participant HW as "Hardware"
    
    App->>Board: fetch_events()
    Board->>HW: Control transfer or bulk read
    HW-->>Board: Event data (2 bytes per event)
    Board->>Board: Parse HydradancerEvent objects
    Board-->>App: List[HydradancerEvent]
    
    App->>App: Process events by type
    
    alt EVENT_BUS_RESET
        App->>App: handle_bus_reset()
    else EVENT_IN_BUFFER_AVAILABLE  
        App->>App: handle_buffer_empty(endpoint)
    else EVENT_OUT_BUFFER_AVAILABLE
        App->>Board: read(ep_num)
        Board->>HW: Bulk read from mapped endpoint
        HW-->>App: Data for processing
    else EVENT_NAK
        App->>App: Update NAK status tracking
    end
```

Sources: [facedancer/backends/hydradancer.py:25-42](), [facedancer/backends/hydradancer.py:746-785](), [facedancer/backends/hydradancer.py:288-342]()

### Multi-Speed Support and Endpoint Mapping

HydraDancer supports all three USB speeds with a sophisticated endpoint mapping system:

| Feature | Specification |
|---------|---------------|
| Supported Speeds | Low Speed (1.5 Mbps), Full Speed (12 Mbps), High Speed (480 Mbps) |
| Max Endpoints | 16 (USB2_MAX_EP_IN constant) |
| Endpoint Mapping | Dynamic mapping between emulated and physical endpoints |
| Transfer Queue | Per-endpoint queuing for non-blocking transfers |
| Vendor Requests | 50-60 range for board control |

The endpoint mapping system allows flexible assignment of emulated endpoint numbers to physical control board endpoints:

```mermaid
graph TD
    A["Emulated Device<br/>EP 0, 1, 2, 3"] --> B["Endpoint Mapping<br/>endpoints_mapping dict"]
    B --> C["Control Board<br/>Physical EPs 2, 3, 4, 5"]
    
    D["set_endpoint_mapping(ep_num)"] --> E["Find available physical EP"]
    E --> F["Update endpoints_mapping"]
    E --> G["Update reverse_endpoints_mapping"] 
    F --> H["Send SET_ENDPOINT_MAPPING<br/>vendor request"]
```

Sources: [facedancer/backends/hydradancer.py:76-80](), [facedancer/backends/hydradancer.py:612-637](), [facedancer/backends/hydradancer.py:726-743]()

## Backend Selection and Environment Detection

Both modern backends implement robust environment detection that enables automatic backend selection:

```mermaid
flowchart TD
    A["FacedancerApp.autodetect()"] --> B{Check BACKEND env var}
    B -->|"cynthion"| C["MoondancerApp.appropriate_for_environment()"]
    B -->|"hydradancer"| D["HydradancerHostApp.appropriate_for_environment()"]
    B -->|None| E["Test all backends"]
    
    C --> C1["Import cynthion module"]  
    C1 --> C2["Create Cynthion device"]
    C2 --> C3["Check moondancer API support"]
    C3 --> C4{API supported?}
    C4 -->|Yes| C5["Return True"]
    C4 -->|No| C6["Return False"]
    
    D --> D1["Find USB device VID:PID 16c0:27d8"]
    D1 --> D2["Check manufacturer string"]
    D2 --> D3{Hydradancer device?}
    D3 -->|Yes| D4["Return True"]
    D3 -->|No| D5["Return False"]
    
    E --> F["Test each backend in priority order"]
    F --> G["Select highest priority available backend"]
```

Sources: [facedancer/backends/moondancer.py:146-172](), [facedancer/backends/hydradancer.py:85-102]()

## Common Backend Interface Implementation

Both modern backends provide complete implementations of the `FacedancerBackend` interface with optimized approaches for their respective hardware:

| Method | Moondancer Implementation | HydraDancer Implementation |
|--------|---------------------------|----------------------------|
| `connect()` | `api.connect()` with speed/quirks | `api.connect()` + endpoint mapping setup |
| `service_irqs()` | Interrupt event processing | Event polling + control/data handling |
| `send_on_endpoint()` | `api.write_endpoint()` direct | Queuing system with `api.send()` |
| `read_from_endpoint()` | `api.read_endpoint()` + interface re-enable | `api.read()` with blocking support |
| `configured()` | `api.configure_endpoints()` triplets | Endpoint mapping + `api.configure()` |
| `stall_endpoint()` | `api.stall_endpoint_in/out()` | `api.stall_endpoint()` with state management |

Sources: [facedancer/backends/moondancer.py:183-296](), [facedancer/backends/hydradancer.py:110-286](), [facedancer/backends/base.py:37-194]()

---

# Page: Legacy Backends

# Legacy Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/backends/MAXUSBApp.py](facedancer/backends/MAXUSBApp.py)
- [facedancer/backends/goodfet.py](facedancer/backends/goodfet.py)
- [facedancer/backends/greatdancer.py](facedancer/backends/greatdancer.py)
- [facedancer/backends/greathost.py](facedancer/backends/greathost.py)
- [facedancer/backends/libusbhost.py](facedancer/backends/libusbhost.py)
- [facedancer/backends/raspdancer.py](facedancer/backends/raspdancer.py)

</details>



This document covers the legacy hardware backend implementations in Facedancer, including GreatFET, MAXUSB, GoodFET, and other hardware-specific backends that predate the modern Cynthion/Moondancer and HydraDancer platforms. For information about current backend implementations, see [Modern Backends](#3.1). For the overall backend system architecture, see [Hardware Backends](#3).

## Overview

Legacy backends provide USB device emulation support for older hardware platforms and specialized configurations. These backends implement the `FacedancerBackend` interface while adapting to the specific communication protocols and limitations of their target hardware.

```mermaid
classDiagram
    class FacedancerBackend {
        +connect()
        +disconnect() 
        +send_on_endpoint()
        +read_from_endpoint()
        +service_irqs()
        +stall_endpoint()
        +configured()
        +appropriate_for_environment()
    }
    
    class MAXUSBApp {
        +reg_ep0_fifo: int
        +reg_endpoint_irq: int
        +usb_control_connect: int
        +send_on_endpoint()
        +read_from_endpoint()
        +service_irqs()
        +stall_endpoint()
    }
    
    class GreatDancerApp {
        +SUPPORTED_ENDPOINTS: int
        +api: GreatDancerAPI
        +endpoint_stalled: dict
        +pending_control_request
        +_handle_setup_events()
        +_handle_transfer_events()
        +_handle_nak_events()
    }
    
    class GoodfetMaxUSBApp {
        +device: Facedancer
        +read_register_cmd: FacedancerCommand
        +write_register_cmd: FacedancerCommand
        +enable_app_cmd: FacedancerCommand
    }
    
    class RaspdancerMaxUSBApp {
        +device: Raspdancer
        +transfer()
        +set_up_comms()
    }
    
    class LibUSBHostApp {
        +device: usb.Device
        +control_request_in()
        +control_request_out()
    }
    
    FacedancerBackend <|-- MAXUSBApp
    MAXUSBApp <|-- GoodfetMaxUSBApp
    MAXUSBApp <|-- RaspdancerMaxUSBApp
    FacedancerBackend <|-- GreatDancerApp
    FacedancerBackend <|-- LibUSBHostApp
```

Sources: [facedancer/backends/MAXUSBApp.py:12-240](), [facedancer/backends/greatdancer.py:16-800](), [facedancer/backends/goodfet.py:11-326](), [facedancer/backends/raspdancer.py:21-192](), [facedancer/backends/libusbhost.py:15-247]()

## MAXUSB-Based Backends

The `MAXUSBApp` class provides the foundation for backends that communicate with MAXUSB series USB controller chips. These chips require direct register-level communication and have specific hardware limitations.

### Core MAXUSB Implementation

The `MAXUSBApp` base class defines register mappings and core communication protocols:

| Register | Address | Purpose |
|----------|---------|---------|
| `reg_ep0_fifo` | 0x00 | Endpoint 0 FIFO buffer |
| `reg_endpoint_irq` | 0x0b | Endpoint interrupt status |
| `reg_usb_control` | 0x0f | USB connection control |
| `reg_function_address` | 0x13 | Device address register |

Key constraints include:
- 64-byte FIFO buffer limitation requiring data chunking in `send_on_endpoint()`
- Manual IRQ bit clearing through `clear_irq_bit()`
- Limited endpoint support (typically 4 endpoints)

```mermaid
flowchart TD
    A["send_on_endpoint()"] --> B{"len(data) > 64?"}
    B -->|Yes| C["write_bytes(fifo_reg, data[:64])"]
    C --> D["write_register(bc_reg, 64)"]
    D --> E["data = data[64:]"]
    E --> B
    B -->|No| F["write_bytes(fifo_reg, data)"]
    F --> G["write_register(bc_reg, len(data))"]
```

Sources: [facedancer/backends/MAXUSBApp.py:15-36](), [facedancer/backends/MAXUSBApp.py:65-86]()

### GoodFET Backend

The `GoodfetMaxUSBApp` extends `MAXUSBApp` to communicate with GoodFET devices over serial connections:

```mermaid
sequenceDiagram
    participant App as GoodfetMaxUSBApp
    participant Device as Facedancer
    participant Serial as GoodFETSerialPort
    
    App->>Device: enable_app_cmd
    Device->>Serial: writecmd()
    Serial->>Device: readcmd()
    
    App->>Device: read_register_cmd
    Device->>Serial: FacedancerCommand(app_num, 0x00, data)
    Serial->>Device: Response with register value
    Device->>App: resp.data[1]
```

The GoodFET backend uses `FacedancerCommand` objects for protocol communication:
- `app_num = 0x40` identifies the MAXUSB application
- Command format: `[app, verb, length_low, length_high, data...]`
- Serial communication at 115200 baud with 2-second timeout

Sources: [facedancer/backends/goodfet.py:11-137](), [facedancer/backends/goodfet.py:221-260]()

### Raspdancer Backend  

The `RaspdancerMaxUSBApp` provides direct SPI communication to MAX324x chips via Raspberry Pi GPIO:

Key implementation details:
- Direct SPI access using `spi.openSPI(speed=26000000)`
- GPIO pin 15 controls MAX3420 reset line
- `transfer()` method replaces serial command protocol
- Requires `spi` and `RPi.GPIO` Python modules

Sources: [facedancer/backends/raspdancer.py:21-192](), [facedancer/backends/raspdancer.py:134-192]()

## GreatFET Backends

GreatFET-based backends use the GreatDancer firmware API for more sophisticated USB controller access.

### Device Backend Architecture

The `GreatDancerApp` manages USB device emulation through the GreatFET's USB controller:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connected: connect()
    Connected --> Configured: configured()
    Configured --> Processing: service_irqs()
    
    state Processing {
        [*] --> CheckIRQ
        CheckIRQ --> SetupEvents: USBSTS_D_UI
        CheckIRQ --> BusReset: USBSTS_D_URI  
        CheckIRQ --> NAKEvents: USBSTS_D_NAKI
        SetupEvents --> TransferEvents
        TransferEvents --> ReadinessCheck
        ReadinessCheck --> [*]
        BusReset --> [*]
        NAKEvents --> [*]
    }
    
    Processing --> Configured
    Configured --> Disconnected: disconnect()
```

Core event handling methods:
- `_handle_setup_events()` - Processes SETUP packets on control endpoints
- `_handle_transfer_events()` - Manages completed data transfers  
- `_handle_nak_events()` - Responds to NAK conditions on IN endpoints
- `_handle_transfer_readiness()` - Primes endpoints for new transfers

Sources: [facedancer/backends/greatdancer.py:365-800](), [facedancer/backends/greatdancer.py:776-800]()

### Host Backend Support

The `GreatDancerHostApp` provides USB host controller functionality:

| Method | Purpose |
|--------|---------|
| `device_is_connected()` | Checks port connection status |
| `current_device_speed()` | Returns device speed (low/full/high) |
| `current_line_state()` | Reports differential pair state |
| `control_request_in/out()` | Performs control transfers |

Sources: [facedancer/backends/greathost.py:18-247]()

## Backend Selection Mechanism

Legacy backends implement `appropriate_for_environment()` to enable automatic backend detection:

```mermaid
flowchart TD
    A["FacedancerApp.autodetect()"] --> B["Check BACKEND env var"]
    B --> C["Iterate backend classes"]
    C --> D{"appropriate_for_environment(backend_name)"}
    
    D --> E["GoodfetMaxUSBApp"]
    E --> F{"backend_name == 'goodfet'?"}
    F -->|Yes| G["Try GoodFETSerialPort()"]
    F -->|No| H["Return False"]
    
    D --> I["GreatDancerApp"] 
    I --> J{"backend_name == 'greatfet'?"}
    J -->|Yes| K["Try greatfet.GreatFET()"]
    J -->|No| L["Return False"]
    
    D --> M["RaspdancerMaxUSBApp"]
    M --> N{"backend_name == 'raspdancer'?"}
    N -->|Yes| O["Try Raspdancer()"]
    N -->|No| P["Return False"]
```

Environment-specific checks:
- **GoodFET**: Requires `backend_name == "goodfet"` and successful serial port connection
- **GreatFET**: Checks for `greatfet` module and device with `greatdancer` API support  
- **Raspdancer**: Only activates with `backend_name == "raspdancer"` to avoid SPI conflicts
- **LibUSB**: Requires explicit bus/port or device address environment variables

Sources: [facedancer/backends/goodfet.py:16-38](), [facedancer/backends/greatdancer.py:47-70](), [facedancer/backends/raspdancer.py:25-46](), [facedancer/backends/libusbhost.py:22-42]()

## Hardware Limitations and Quirks

Legacy backends implement various workarounds for hardware constraints:

### MAXUSB Limitations
- **FIFO Size**: 64-byte maximum requires packet fragmentation
- **Endpoint Count**: Limited to 4 endpoints total
- **Manual NAK Handling**: Required for proper flow control

### GreatFET Quirks
- **Manual SET_ADDRESS**: `QUIRK_MANUAL_SET_ADDRESS` flag for host-side address handling
- **Transfer Descriptor Cleanup**: Required after each completed transaction
- **Full Speed Only**: No high-speed support

### Platform Dependencies
- **GoodFET**: Requires `pyserial` and specific serial port configuration
- **Raspdancer**: Needs `RPi.GPIO` and `spi` modules, SPI bus access
- **LibUSB**: Requires kernel driver detachment and explicit device selection

Sources: [facedancer/backends/MAXUSBApp.py:78-86](), [facedancer/backends/greatdancer.py:204-212](), [facedancer/backends/goodfet.py:34-36](), [facedancer/backends/raspdancer.py:42-44]()

---

# Page: Device Examples and Applications

# Device Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/coroutine.py](examples/coroutine.py)
- [examples/hackrf-info.py](examples/hackrf-info.py)
- [examples/mass-storage.py](examples/mass-storage.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/rubber-ducky.py](examples/rubber-ducky.py)
- [examples/test_minimal.py](examples/test_minimal.py)
- [examples/usbproxy.py](examples/usbproxy.py)
- [facedancer/devices/keyboard.py](facedancer/devices/keyboard.py)

</details>



This document covers the ready-to-use device implementations and practical applications provided with Facedancer. These examples demonstrate how to create functional USB devices using the core framework and serve as starting points for custom implementations.

For information about the underlying USB device framework architecture, see [Core USB Device Framework](#2). For details about USB proxy functionality and MITM capabilities, see [USB Proxy and MITM](#5).

## Ready-to-Use Device Implementations

Facedancer provides several complete device implementations that can be used directly or as templates for custom devices. These implementations showcase different USB device classes and demonstrate best practices for device construction.

### Basic Device Template

The `minimal.py` example provides a foundation for creating custom USB devices with both control and bulk endpoints:

```mermaid
classDiagram
    class MyDevice {
        +product_string: "Example USB Device"
        +manufacturer_string: "Facedancer" 
        +vendor_id: 0x1209
        +product_id: 0x0001
        +device_speed: DeviceSpeed.FULL
    }
    
    class MyConfiguration {
        +MyInterface: USBInterface
    }
    
    class MyInterface {
        +MyInEndpoint: USBEndpoint
        +MyOutEndpoint: USBEndpoint
    }
    
    class MyInEndpoint {
        +number: 1
        +direction: USBDirection.IN
        +max_packet_size: 64
        +handle_data_requested()
    }
    
    class MyOutEndpoint {
        +number: 1
        +direction: USBDirection.OUT
        +max_packet_size: 64
        +handle_data_received()
    }
    
    MyDevice ||--|| MyConfiguration
    MyConfiguration ||--|| MyInterface
    MyInterface ||--|| MyInEndpoint
    MyInterface ||--|| MyOutEndpoint
    
    note for MyDevice "Uses @use_inner_classes_automatically decorator"
    note for MyInEndpoint "Responds with: b'device on bulk endpoint'"
    note for MyOutEndpoint "Logs received data"
```

**Basic Device Structure and Request Handling**

The minimal device demonstrates the declarative device definition pattern using the `@use_inner_classes_automatically` decorator. It includes vendor request handlers for both IN and OUT control transfers, showing how to handle custom USB requests.

Sources: [examples/minimal.py:12-55]()

### HID Keyboard Device

The `USBKeyboardDevice` class provides a complete HID keyboard implementation with comprehensive typing capabilities:

```mermaid
graph TD
    A["USBKeyboardDevice"] --> B["KeyboardConfiguration"]
    B --> C["KeyboardInterface"]
    C --> D["KeyEventEndpoint"]
    C --> E["HIDDescriptor"]
    C --> F["ReportDescriptor"]
    
    G["Keyboard State"] --> H["active_keys: set"]
    G --> I["modifiers: int"]
    
    J["Typing Methods"] --> K["type_scancode()"]
    J --> L["type_string()"]
    J --> M["type_letter()"]
    
    A --> G
    A --> J
    
    F --> N["HID Report Fields"]
    N --> O["Modifier Keys (8 bits)"]
    N --> P["Reserved Byte"]
    N --> Q["Key Rollover (8 keys)"]
    
    note for D "Interrupt endpoint, 10ms interval"
    note for F "Defines keyboard report structure"
    note for K "Async key press/release with duration"
```

**HID Report Structure and Key Management**

The keyboard device uses a standard HID report format with modifier key support and 8-key rollover capability. The report structure is defined using HID descriptor fields that specify the layout of keyboard data sent to the host.

The device maintains internal state for active keys and modifiers, providing both synchronous and asynchronous typing methods. The `type_string()` method automatically handles ASCII-to-scancode conversion and modifier key management.

Sources: [facedancer/devices/keyboard.py:22-108](), [facedancer/devices/keyboard.py:125-257]()

### Mass Storage Device

The mass storage example demonstrates bulk-only transport protocol implementation for USB storage devices:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Device as "USBMassStorageDevice" 
    participant Image as "RawDiskImage"
    participant File as "Disk Image File"
    
    Host->>Device: "SCSI Command Block Wrapper"
    Device->>Image: "Process SCSI Command"
    Image->>File: "Read/Write Operations"
    File-->>Image: "Data/Status"
    Image-->>Device: "SCSI Response"
    Device-->>Host: "Command Status Wrapper"
    
    note over Device,Image: "Supports 64-bit LBA addressing"
    note over Image,File: "512-byte sector size"
```

**Storage Protocol Implementation**

The mass storage device implements the USB Mass Storage Class Bulk-Only Transport protocol, supporting standard SCSI commands for read, write, and inquiry operations. The implementation includes 64-bit LBA support for large storage devices.

Sources: [examples/mass-storage.py:1-45]()

## Practical Application Examples

### USB Rubber Ducky Implementation

The rubber ducky example demonstrates automated keystroke injection for security testing:

```mermaid
flowchart TD
    A["rubber-ducky.py"] --> B["USBKeyboardDevice"]
    B --> C["type_letters() coroutine"]
    C --> D["asyncio.sleep(2)"]
    D --> E["type_string('echo Hello, Facedancer!\\n')"]
    E --> F["Keystroke Injection Complete"]
    
    G["Async Execution"] --> H["Device Emulation"]
    G --> I["Typing Coroutine"]
    H --> J["USB Request Handling"]
    I --> K["Timed Key Presses"]
    
    note for E "Automatic ASCII-to-scancode conversion"
    note for K "Configurable typing duration"
```

**Automated Keystroke Injection**

The rubber ducky implementation uses the keyboard device's asynchronous typing capabilities to inject predefined keystrokes after a delay. This demonstrates how to combine USB device emulation with automated actions for security testing scenarios.

Sources: [examples/rubber-ducky.py:1-26]()

### USB Traffic Analysis and Proxying

The USB proxy example enables man-in-the-middle attacks and traffic analysis:

```mermaid
graph LR
    A["Target Host"] <--> B["USBProxyDevice"]
    B <--> C["Real USB Device"]
    
    B --> D["USBProxySetupFilters"]
    B --> E["USBProxyPrettyPrintFilter"]
    
    D --> F["Control Transfer Forwarding"]
    E --> G["Transaction Logging"]
    
    H["Filter Chain"] --> I["Setup Filters (verbose=0)"]
    H --> J["Pretty Print Filter (verbose=5)"]
    
    note for B "Proxy for device 0x09e8:0x0031"
    note for F "Forwards control requests"
    note for G "Logs all USB transactions"
```

**Proxy Architecture and Traffic Filtering**

The USB proxy device sits between a target host and real USB device, intercepting and forwarding all USB transactions. The filter system allows for traffic analysis, modification, and logging at different verbosity levels.

Sources: [examples/usbproxy.py:1-30]()

### Hardware Device Emulation

The HackRF emulation example shows hardware-specific device emulation:

```mermaid
classDiagram
    class HackRF {
        +product_string: "HackRF One (Emulated)"
        +manufacturer_string: "Great Scott Gadgets"
        +vendor_id: 0x1d50
        +product_id: 0x6089
    }
    
    class VendorRequestHandlers {
        +handle_control_request_14()
        +handle_get_version_request()
        +handle_get_serial_request()
    }
    
    class DefaultConfiguration {
        +DefaultInterface: USBInterface
    }
    
    HackRF ||--|| DefaultConfiguration
    HackRF ||--|| VendorRequestHandlers
    
    note for VendorRequestHandlers "Custom vendor request responses"
    note for HackRF "Appears in hackrf_info tool"
```

**Vendor-Specific Request Handling**

The HackRF emulation demonstrates how to implement vendor-specific USB requests to emulate proprietary hardware. The device responds to specific control requests that the `hackrf_info` tool expects, including version and serial number queries.

Sources: [examples/hackrf-info.py:11-84]()

## Development Examples

### Coroutine Integration

The coroutine example demonstrates advanced event handling and custom main functions:

```mermaid
flowchart TD
    A["my_main_function()"] --> B["configure_default_logging()"]
    B --> C["Add custom exit handler"]
    C --> D["my_exit_handler(b'\\x05')"]
    D --> E["device.emulate(*coroutines)"]
    
    F["Exit Handler Loop"] --> G["get_key() - Platform specific"]
    G --> H{"Key == Control-E?"}
    H -->|Yes| I["raise EndEmulation"]
    H -->|No| J["asyncio.sleep(0)"]
    J --> F
    
    K["Platform Detection"] --> L["Windows: msvcrt.getch()"]
    K --> M["Unix: termios/tty"]
    
    note for D "Binds Control-E for graceful exit"
    note for G "Non-blocking key input"
```

**Custom Event Loops and Graceful Shutdown**

The coroutine example shows how to create custom main functions that integrate additional async functionality with device emulation. It demonstrates platform-specific key input handling and graceful shutdown mechanisms using the `EndEmulation` exception.

Sources: [examples/coroutine.py:17-66]()

### Testing and Validation

The test framework provides automated validation for device implementations:

```mermaid
sequenceDiagram
    participant Test as "test_minimal.py"
    participant USB as "USB Context"
    participant Device as "Minimal Device"
    
    Test->>USB: "openByVendorIDAndProductID(0x1209, 0x0001)"
    USB->>Device: "Device Handle"
    Test->>Device: "claimInterface(0)"
    Test->>Device: "bulkRead(endpoint=0x81)"
    Device-->>Test: "b'device on bulk endpoint'"
    Test->>Device: "bulkWrite(endpoint=0x01, data=...)"
    Test->>Device: "controlRead(request=1, ...)"
    Device-->>Test: "b'device on control endpoint'"
    Test->>Device: "controlWrite(request=2, ...)"
    
    note over Test,Device: "Tests both bulk and control transfers"
```

**Automated Device Testing**

The testing framework uses `usb1` library to programmatically test device functionality, validating both bulk and control endpoint operations. This provides a foundation for automated testing of custom device implementations.

Sources: [examples/test_minimal.py:1-67]()

---

# Page: HID Devices

# HID Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/hackrf-info.py](examples/hackrf-info.py)
- [examples/imperative.py](examples/imperative.py)
- [examples/rubber-ducky.py](examples/rubber-ducky.py)
- [examples/template.py](examples/template.py)
- [facedancer/classes/hid/descriptor.py](facedancer/classes/hid/descriptor.py)
- [facedancer/devices/keyboard.py](facedancer/devices/keyboard.py)

</details>



This document covers the Human Interface Device (HID) implementations in Facedancer, focusing on the keyboard device and HID descriptor system. HID devices enable user input functionality such as keyboards, mice, and other input peripherals. For storage and communication device implementations, see [Storage and Communication Devices](#4.2).

## HID Device Architecture

The HID device system in Facedancer builds upon the core USB framework to provide specialized HID functionality. The architecture consists of device classes, descriptor builders, and report handling mechanisms.

```mermaid
graph TB
    subgraph "HID Device Layer"
        A[USBKeyboardDevice] --> B[KeyboardConfiguration]
        B --> C[KeyboardInterface]
        C --> D[KeyEventEndpoint]
        C --> E[HIDDescriptor]
        C --> F[ReportDescriptor]
    end
    
    subgraph "HID Descriptor System"
        G[HIDReportDescriptor] --> H["HID Item Generators"]
        H --> I["USAGE_PAGE"]
        H --> J["USAGE"]
        H --> K["COLLECTION"]
        H --> L["INPUT/OUTPUT"]
    end
    
    subgraph "Core USB Framework"
        M[USBDevice]
        N[USBConfiguration]
        O[USBInterface]
        P[USBEndpoint]
        Q[USBDescriptor]
    end
    
    A --> M
    B --> N
    C --> O
    D --> P
    E --> Q
    F --> G
    
    subgraph "Usage Classes"
        R[HIDUsagePage]
        S[HIDGenericDesktopUsage]
        T[KeyboardKeys]
        U[KeyboardModifiers]
    end
    
    F --> R
    F --> S
    A --> T
    A --> U
```

Sources: [facedancer/devices/keyboard.py:1-261](), [facedancer/classes/hid/descriptor.py:1-144]()

## USB Keyboard Device Implementation

The `USBKeyboardDevice` class provides a complete HID keyboard implementation using the declarative device definition pattern.

### Device Structure

The keyboard device follows the standard USB device hierarchy with HID-specific components:

```mermaid
classDiagram
    class USBKeyboardDevice {
        +product_string: str
        +active_keys: set
        +modifiers: int
        +key_down(code)
        +key_up(code)
        +modifier_down(code)
        +modifier_up(code)
        +type_scancode(code, duration, modifiers)
        +type_string(text, duration, modifiers)
        +all_keys_up()
        +_generate_hid_report()
        +handle_data_requested(endpoint)
    }
    
    class KeyboardConfiguration {
        +configuration_number: int
    }
    
    class KeyboardInterface {
        +class_number: int = 3
        +handle_get_interface_request(request)
    }
    
    class KeyEventEndpoint {
        +number: int = 3
        +direction: USBDirection.IN
        +transfer_type: USBTransferType.INTERRUPT
        +interval: int = 10
    }
    
    class HIDDescriptor {
        +type_number: USBDescriptorTypeNumber.HID
        +raw: bytes
        +include_in_config: bool = True
    }
    
    class ReportDescriptor {
        +fields: tuple
        +number: int = 0
    }
    
    USBKeyboardDevice *-- KeyboardConfiguration
    KeyboardConfiguration *-- KeyboardInterface
    KeyboardInterface *-- KeyEventEndpoint
    KeyboardInterface *-- HIDDescriptor
    KeyboardInterface *-- ReportDescriptor
```

Sources: [facedancer/devices/keyboard.py:22-261]()

### HID Report Structure

The keyboard device implements a standard HID keyboard report format with modifier keys and key rollover support:

| Field | Size | Description |
|-------|------|-------------|
| Modifiers | 1 byte | Modifier key bitmask (Ctrl, Alt, Shift, etc.) |
| Reserved | 1 byte | Zero padding required for compliance |
| Key Codes | 8 bytes | Up to 8 simultaneous key presses |

The report generation is handled by the `_generate_hid_report()` method at [facedancer/devices/keyboard.py:125-133]().

Sources: [facedancer/devices/keyboard.py:125-139]()

## HID Descriptor System

The HID descriptor system provides a declarative way to build HID report descriptors using item generator functions.

### Descriptor Item Generators

The descriptor system uses generator functions to create HID items:

```mermaid
graph LR
    subgraph "Item Types"
        A["Main Items"]
        B["Global Items"]
        C["Local Items"]
    end
    
    subgraph "Main Item Generators"
        D["INPUT()"]
        E["OUTPUT()"]
        F["COLLECTION()"]
        G["END_COLLECTION()"]
    end
    
    subgraph "Global Item Generators"
        H["USAGE_PAGE()"]
        I["LOGICAL_MINIMUM()"]
        J["LOGICAL_MAXIMUM()"]
        K["REPORT_SIZE()"]
        L["REPORT_COUNT()"]
    end
    
    subgraph "Local Item Generators"
        M["USAGE()"]
        N["USAGE_MINIMUM()"]
        O["USAGE_MAXIMUM()"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    C --> M
    C --> N
    C --> O
```

Sources: [facedancer/classes/hid/descriptor.py:19-107]()

### Report Descriptor Construction

The `HIDReportDescriptor` class builds binary descriptors from field definitions:

| Component | Function | Example Usage |
|-----------|----------|---------------|
| `USAGE_PAGE` | Sets usage page context | `USAGE_PAGE(HIDUsagePage.KEYBOARD)` |
| `USAGE` | Defines specific usage | `USAGE(HIDGenericDesktopUsage.KEYBOARD)` |
| `COLLECTION` | Groups related items | `COLLECTION(HIDCollection.APPLICATION)` |
| `INPUT/OUTPUT` | Defines data fields | `INPUT(variable=True)` |

The descriptor compilation process converts the field tuple into raw bytes through the `__call__` method at [facedancer/classes/hid/descriptor.py:131-143]().

Sources: [facedancer/classes/hid/descriptor.py:121-144]()

## Keyboard Usage Examples

### Basic Key Simulation

The keyboard device provides both synchronous and asynchronous methods for key simulation:

```python
# Individual key operations
device.key_down(KeyboardKeys.A)
device.key_up(KeyboardKeys.A)

# Modifier operations  
device.modifier_down(KeyboardModifiers.LEFTSHIFT)
device.modifier_up(KeyboardModifiers.LEFTSHIFT)

# Asynchronous typing
await device.type_scancode(KeyboardKeys.A, duration=0.1)
await device.type_string("Hello World!", duration=0.1)
```

The rubber-ducky example demonstrates practical usage at [examples/rubber-ducky.py:14-25]().

Sources: [facedancer/devices/keyboard.py:147-240](), [examples/rubber-ducky.py:1-26]()

### Request Handling

The keyboard interface implements HID-specific request handling:

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Interface as "KeyboardInterface"
    participant Endpoint as "KeyEventEndpoint"
    participant Device as "USBKeyboardDevice"
    
    Host->>Interface: GET_INTERFACE request
    Interface->>Interface: handle_get_interface_request()
    Interface->>Host: STALL (silently reject)
    
    Host->>Endpoint: IN token (request data)
    Endpoint->>Device: handle_data_requested()
    Device->>Device: _generate_hid_report()
    Device->>Endpoint: HID report bytes
    Endpoint->>Host: Key press data
```

The GET_INTERFACE request handler is implemented at [facedancer/devices/keyboard.py:110-114]().

Sources: [facedancer/devices/keyboard.py:110-114](), [facedancer/devices/keyboard.py:136-139]()

## API Reference

### USBKeyboardDevice Class

The main keyboard device class provides the following key methods:

| Method | Parameters | Description |
|--------|------------|-------------|
| `key_down()` | `code: KeyboardKeys` | Press a key |
| `key_up()` | `code: KeyboardKeys` | Release a key |
| `modifier_down()` | `code: KeyboardModifiers` | Press a modifier |
| `modifier_up()` | `code: KeyboardModifiers` | Release a modifier |
| `type_scancode()` | `code, duration, modifiers` | Type a single key |
| `type_string()` | `text, duration, modifiers` | Type a text string |
| `all_keys_up()` | `include_modifiers=True` | Release all keys |

### HID Constants

The keyboard implementation uses several constant enumerations:

- `KEY_ROLLOVER = 8` - Maximum simultaneous key presses supported
- `KeyboardKeys` - Scancode enumeration for keyboard keys  
- `KeyboardModifiers` - Bitmask values for modifier keys
- `HIDUsagePage` - USB HID usage page constants
- `HIDCollection` - HID collection type constants

Sources: [facedancer/devices/keyboard.py:18-19](), [facedancer/devices/keyboard.py:147-257]()

---

# Page: Storage and Communication Devices

# Storage and Communication Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/coroutine.py](examples/coroutine.py)
- [examples/mass-storage.py](examples/mass-storage.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/test_minimal.py](examples/test_minimal.py)
- [examples/usbproxy.py](examples/usbproxy.py)
- [facedancer/devices/ftdi.py](facedancer/devices/ftdi.py)
- [facedancer/devices/umass/umass.py](facedancer/devices/umass/umass.py)
- [facedancer/request.py](facedancer/request.py)

</details>



This page covers the ready-to-use storage and communication device implementations provided by Facedancer, including USB mass storage devices and FTDI USB-to-serial converters. These devices demonstrate complete, production-ready USB device emulations that handle complex protocols and data transfer scenarios.

For basic USB device creation patterns, see [Development Guide](#6). For USB proxy functionality used in man-in-the-middle scenarios, see [USB Proxy and MITM](#5).

## USB Mass Storage Device

The `USBMassStorageDevice` class provides a complete implementation of the USB Mass Storage Class (MSC) specification, allowing emulation of storage devices like flash drives and external hard drives. The implementation follows the Bulk-Only Transport (BOT) protocol and supports SCSI command processing.

**USB Mass Storage Device Architecture**

```mermaid
classDiagram
    class USBMassStorageDevice {
        +disk_image: DiskImage
        +scsi_command_handler: ScsiCommandHandler
        +vendor_id: 0x8107
        +product_id: 0x5051
        +connect()
        +disconnect()
        +handle_data_received(endpoint, data)
        +handle_get_max_lun_request()
        +handle_bulk_only_mass_storage_reset_request()
    }
    
    class ScsiCommandHandler {
        +device: USBMassStorageDevice
        +disk_image: DiskImage
        +commands: Dict
        +handle_data_received(data)
        +handle_scsi_command(cbw)
        +handle_inquiry(cbw)
        +handle_read(cbw)
        +handle_write(cbw)
        +handle_get_read_capacity(cbw)
    }
    
    class CommandBlockWrapper {
        +signature: bytes
        +tag: bytes  
        +data_transfer_length: int
        +flags: int
        +lun: int
        +cb_length: int
        +cb: bytes
    }
    
    class RawDiskImage {
        +filename: str
        +sector_size: int
        +get_sector_count()
        +get_sector_data(lba)
        +put_data(lba, data)
        +close()
    }
    
    USBMassStorageDevice "1" *-- "1" ScsiCommandHandler
    ScsiCommandHandler "1" o-- "1" RawDiskImage
    ScsiCommandHandler "1" ..> "*" CommandBlockWrapper
    USBMassStorageDevice --|> USBDevice
    
    note for USBMassStorageDevice "Uses Mass Storage Class\nBulk-Only Transport (BOT)"
    note for ScsiCommandHandler "Handles SCSI commands:\nINQUIRY, READ, WRITE, etc."
```

Sources: [facedancer/devices/umass/umass.py:28-89](), [examples/mass-storage.py:24-27]()

### Device Configuration

The mass storage device uses a straightforward USB configuration with bulk endpoints for data transfer:

| Property | Value | Description |
|----------|--------|-------------|
| Class | `USBDeviceClass.MASS_STORAGE` (0x08) | Mass Storage Class |
| Subclass | 0x06 | SCSI transparent command set |
| Protocol | 0x50 | Bulk-only (BBB) transport |
| OUT Endpoint | 1 | Commands and data from host |
| IN Endpoint | 3 | Responses and data to host |

The device declares itself as a Sandisk-compatible flash drive by default with vendor ID `0x8107` and product ID `0x5051`.

Sources: [facedancer/devices/umass/umass.py:34-65]()

### SCSI Command Processing Flow

**Mass Storage Data Transfer Flow**

```mermaid
sequenceDiagram
    participant Host as "USB Host"
    participant Device as "USBMassStorageDevice" 
    participant Handler as "ScsiCommandHandler"
    participant Image as "RawDiskImage"
    
    Host->>Device: "Command Block Wrapper (CBW)"
    Device->>Handler: "handle_data_received(cbw_data)"
    Handler->>Handler: "CommandBlockWrapper(data)"
    Handler->>Handler: "handle_scsi_command(cbw)"
    
    alt "READ Command"
        Handler->>Image: "get_sector_data(lba)"
        Image-->>Handler: "sector_data"
        Handler->>Device: "send(ENDPOINT_IN, data)"
        Device-->>Host: "Data Response"
    
    else "WRITE Command"
        Handler->>Handler: "is_write_in_progress = True"
        Host->>Device: "Write Data Payload"
        Device->>Handler: "continue_write(cbw, data)"
        Handler->>Image: "put_data(lba, data)"
    
    else "INQUIRY/CAPACITY"
        Handler->>Handler: "generate_response()"
        Handler->>Device: "send(ENDPOINT_IN, response)"
        Device-->>Host: "Metadata Response"
    end
    
    Handler->>Device: "send(ENDPOINT_IN, csw)"
    Device-->>Host: "Command Status Wrapper (CSW)"
```

Sources: [facedancer/devices/umass/umass.py:146-176](), [facedancer/devices/umass/umass.py:344-366](), [facedancer/devices/umass/umass.py:398-418]()

### Supported SCSI Commands

The `ScsiCommandHandler` implements the following SCSI commands essential for mass storage operation:

| Opcode | Command | Handler Method | Description |
|--------|---------|----------------|-------------|
| 0x00 | Test Unit Ready | `handle_ignored_event` | Device readiness check |
| 0x03 | Request Sense | `handle_sense` | Error condition reporting |
| 0x12 | Inquiry | `handle_inquiry` | Device identification |
| 0x1A | Mode Sense (6) | `handle_mode_sense_6` | Device parameters |
| 0x25 | Read Capacity | `handle_get_read_capacity` | Storage capacity |
| 0x28 | Read (10) | `handle_read` | Read sectors |
| 0x2A | Write (10) | `handle_write` | Write sectors |
| 0x88 | Read (16) | `handle_read_16` | Extended read |
| 0x8A | Write (16) | `handle_write_16` | Extended write |

Sources: [facedancer/devices/umass/umass.py:468-485]()

### Usage Example

```python
from facedancer.devices.umass import RawDiskImage, USBMassStorageDevice

# Create disk image backend
disk_image = RawDiskImage("disk.img", 512, verbose=3)

# Create mass storage device
device = USBMassStorageDevice(disk_image)

# Run with async waiting
async def wait_for_connection():
    await device.wait_for_host()
    print("Host connected to storage device!")

main(device, wait_for_connection())
```

Sources: [examples/mass-storage.py:24-37]()

## FTDI USB-to-Serial Converter

The `FTDIDevice` class emulates an FTDI USB-to-serial converter chip, implementing the vendor-specific protocol used by FTDI devices. This allows the creation of virtual serial ports that appear to the host as genuine FTDI hardware.

**FTDI Device Architecture**

```mermaid
classDiagram
    class FTDIDevice {
        +vendor_id: 0x0403
        +product_id: 0x6001
        +baud_rate: int
        +flow_control: FTDIFlowControl
        +data_terminal_ready: bool
        +ready_to_send: bool
        +reset_ftdi()
        +handle_reset_request()
        +handle_modem_ctrl_request()
        +handle_set_baud_rate_request()
        +transmit(data)
        +handle_serial_data_received(data)
        +wait_for_host()
    }
    
    class FTDIFlowControl {
        <<enumeration>>
        NO_FLOW_CONTROL: 0
        RTS_CTS: 1
        DTR_DSR: 2
        XON_XOFF: 4
    }
    
    class USBConfiguration {
        +configuration_string: "FTDI config"
    }
    
    class USBInterface {
        +class_number: VENDOR_SPECIFIC
        +subclass_number: VENDOR_SPECIFIC  
        +protocol_number: VENDOR_SPECIFIC
    }
    
    class OutEndpoint {
        +number: 1
        +direction: OUT
        +transfer_type: BULK
    }
    
    class InEndpoint {
        +number: 3
        +direction: IN
        +transfer_type: BULK
    }
    
    FTDIDevice --|> USBDevice
    FTDIDevice "1" *-- "1" FTDIFlowControl
    FTDIDevice "1" *-- "1" USBConfiguration
    USBConfiguration "1" *-- "1" USBInterface
    USBInterface "1" *-- "1" OutEndpoint
    USBInterface "1" *-- "1" InEndpoint
```

Sources: [facedancer/devices/ftdi.py:31-62](), [facedancer/devices/ftdi.py:23-29]()

### Vendor Request Handlers

FTDI devices use vendor-specific control requests for configuration and status reporting. The key handlers include:

| Request | Number | Handler Method | Purpose |
|---------|--------|----------------|---------|
| Reset | 0 | `handle_reset_request` | Reset device to initial state |
| Modem Control | 1 | `handle_modem_ctrl_request` | Set DTR/RTS signals |
| Flow Control | 2 | `handle_set_flow_ctrl_request` | Configure flow control |
| Baud Rate | 3 | `handle_set_baud_rate_request` | Set serial baud rate |
| Data Format | 4 | `handle_set_data_request` | Set data bits/parity/stop |
| Modem Status | 5 | `handle_get_modem_status_request` | Get control signal status |

Sources: [facedancer/devices/ftdi.py:95-212]()

### Serial Communication Flow  

**FTDI Serial Data Flow**

```mermaid
sequenceDiagram
    participant Host as "Host Application"
    participant Driver as "FTDI Driver"
    participant Device as "FTDIDevice"
    participant Handler as "Serial Handler"
    
    Host->>Driver: "Open serial port"
    Driver->>Device: "Vendor Request: Set Baud Rate"
    Device->>Device: "handle_set_baud_rate_request()"
    Driver->>Device: "Vendor Request: Modem Control (DTR=1)"
    Device->>Device: "data_terminal_ready = True"
    
    Host->>Driver: "Write serial data"
    Driver->>Device: "Bulk OUT: Data packet"
    Device->>Device: "handle_data_received(endpoint, data)"
    Device->>Handler: "handle_serial_data_received(data[1:])"
    
    Handler->>Device: "transmit(response_data)"
    Device->>Device: "_transmit_packet(ftdi_packet)"
    Device->>Driver: "Bulk IN: FTDI packet"
    Driver->>Host: "Serial data received"
```

Sources: [facedancer/devices/ftdi.py:218-221](), [facedancer/devices/ftdi.py:243-283]()

### FTDI Packet Format

FTDI devices use a special packet format for serial data transmission. Each packet contains:

- **Header byte**: `(length << 2) | 0b01` where length is the payload size
- **Status byte**: Always 0x00 in basic emulation
- **Payload**: Up to 62 bytes of serial data

The `transmit()` method handles packetization automatically and supports both string and byte data with optional line ending conversion.

Sources: [facedancer/devices/ftdi.py:271-283]()

### Host Connection Detection

The FTDI device provides an async method to detect when the host connects:

```python
async def wait_for_connection():
    await device.wait_for_host()  # Waits for DTR assertion
    print("Host application connected to virtual serial port")
```

This monitors the Data Terminal Ready (DTR) signal, which is typically asserted when host software opens the serial port.

Sources: [facedancer/devices/ftdi.py:227-233]()

## Common Device Patterns

Both storage and communication devices demonstrate several common patterns in Facedancer device implementation:

### Request Handler Patterns

**Device Request Handler Architecture**

```mermaid
flowchart TD
    A["USBControlRequest"] --> B{"Request Type"}
    B -->|"CLASS"| C["@class_request_handler"]
    B -->|"VENDOR"| D["@vendor_request_handler"] 
    B -->|"STANDARD"| E["@standard_request_handler"]
    
    C --> F["Mass Storage:\nGet Max LUN\nBulk Reset"]
    D --> G["FTDI:\nSet Baud Rate\nModem Control\nFlow Control"]
    E --> H["Standard USB:\nGet Descriptor\nSet Configuration"]
    
    F --> I["request.reply(data)"]
    G --> I
    H --> I
    
    F --> J["request.acknowledge()"]
    G --> J  
    H --> J
    
    F --> K["request.stall()"]
    G --> K
    H --> K
```

Sources: [facedancer/request.py:133-145](), [facedancer/devices/umass/umass.py:103-111](), [facedancer/devices/ftdi.py:95-212]()

### Data Transfer Management

Both devices handle bulk data transfers through endpoint-specific callbacks:

- **OUT endpoints**: Use `handle_data_received(endpoint, data)` for incoming data
- **IN endpoints**: Use `send(endpoint_number, data, blocking=True)` for outgoing data  
- **Blocking transfers**: Essential for maintaining proper USB timing in storage operations

### Device Lifecycle Hooks

The devices override standard lifecycle methods:

- `connect()`: Initialize device-specific handlers and state
- `disconnect()`: Clean up resources like disk images
- `__post_init__()`: Set up initial device configuration

Sources: [facedancer/devices/umass/umass.py:77-89](), [facedancer/devices/ftdi.py:64-66]()

---

# Page: USB Proxy and MITM

# USB Proxy and MITM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/facedancer_examples.rst](docs/source/facedancer_examples.rst)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/using_usb_proxy.rst](docs/source/using_usb_proxy.rst)
- [facedancer/backends/base.py](facedancer/backends/base.py)
- [facedancer/backends/moondancer.py](facedancer/backends/moondancer.py)
- [facedancer/filters/__init__.py](facedancer/filters/__init__.py)
- [facedancer/filters/base.py](facedancer/filters/base.py)
- [facedancer/filters/logging.py](facedancer/filters/logging.py)
- [facedancer/filters/standard.py](facedancer/filters/standard.py)
- [facedancer/proxy.py](facedancer/proxy.py)

</details>



This document covers the USB proxy and man-in-the-middle (MITM) functionality in Facedancer, which enables intercepting, analyzing, and modifying USB traffic between a real USB device and a target host. For information about emulating custom USB devices from scratch, see [Development Guide](#6). For ready-to-use device implementations, see [Device Examples and Applications](#4).

## Purpose and Architecture

The USB proxy system allows Facedancer to act as a transparent intermediary between a real USB device (the "proxied device") and a target host. This enables security research, protocol analysis, and traffic manipulation without modifying the target host or the real device.

### System Architecture

```mermaid
graph TB
    subgraph "Target Host"
        TH["Target Host<br/>Application"]
    end
    
    subgraph "Control Host (Facedancer)"
        FD["USBProxyDevice"]
        FL["Filter Chain"]
        LU["LibUSB1Device"]
    end
    
    subgraph "Hardware Layer"
        FB["Facedancer<br/>Hardware"]
        RD["Real USB Device<br/>(Proxied)"]
    end
    
    TH <-->|"USB Protocol"| FB
    FB <-->|"Control Interface"| FD
    FD <-->|"Filter Processing"| FL
    FL <-->|"libusb1 API"| LU
    LU <-->|"USB Protocol"| RD
    
    FB -.->|"Physical USB"| FD
    LU -.->|"Physical USB"| RD
```

Sources: [facedancer/proxy.py:1-485](), [docs/source/using_usb_proxy.rst:10-22]()

## Core Components

### USBProxyDevice Class

The `USBProxyDevice` class serves as the main proxy implementation, inheriting from `USBBaseDevice` and managing the entire proxy operation.

```mermaid
classDiagram
    class USBProxyDevice {
        +filter_list: List
        +proxied_device: LibUSB1Device
        +__init__(index, quirks, scheduler, **kwargs)
        +add_filter(filter_object, head)
        +connect()
        +handle_request(request)
        +handle_data_available(ep_num, data)
        +handle_nak(ep_num)
        +_proxy_in_control_request(request)
        +_proxy_out_control_request(request)
        +_proxy_in_transfer(endpoint)
    }
    
    class LibUSB1Device {
        +context: USBContext
        +device_handle: USBDeviceHandle
        +find(idVendor, idProduct, find_all)
        +open(device, detach)
        +controlRead(request_type, request, value, index, length)
        +controlWrite(request_type, request, value, index, data)
        +read(endpoint_number, length, timeout)
        +write(endpoint_number, data, timeout)
        +device_speed()
    }
    
    class USBProxyFilter {
        <<abstract>>
        +filter_control_in_setup(request, stalled)
        +filter_control_in(request, data, stalled)
        +filter_control_out(request, data)
        +filter_in_token(ep_num)
        +filter_in(ep_num, data)
        +filter_out(ep_num, data)
    }
    
    USBProxyDevice --> LibUSB1Device : uses
    USBProxyDevice --> USBProxyFilter : contains list of
```

Sources: [facedancer/proxy.py:21-327](), [facedancer/proxy.py:329-460](), [facedancer/filters/base.py:6-139]()

### Key Proxy Methods

| Method | Purpose | Direction |
|--------|---------|-----------|
| `_proxy_in_control_request()` | Handles control requests from target to device | Target → Device |
| `_proxy_out_control_request()` | Handles control requests with data to device | Target → Device |
| `_proxy_in_transfer()` | Handles bulk/interrupt IN transfers | Device → Target |
| `handle_data_available()` | Handles bulk/interrupt OUT transfers | Target → Device |

Sources: [facedancer/proxy.py:206-253](), [facedancer/proxy.py:255-287](), [facedancer/proxy.py:289-326](), [facedancer/proxy.py:157-179]()

## Filter System

The proxy uses a filter chain architecture where each filter can intercept, modify, or block USB traffic. Filters are processed in order and can transform requests and data at multiple stages.

### Standard Filters

```mermaid
graph LR
    subgraph "Standard Filter Types"
        SF["USBProxySetupFilters<br/>Configuration Management"]
        LF["USBProxyPrettyPrintFilter<br/>Traffic Logging"]
        CF["Custom Filters<br/>User-Defined Logic"]
    end
    
    subgraph "Filter Chain Processing"
        CR["Control Request"] --> SF
        SF --> LF
        LF --> CF
        CF --> RD["Real Device"]
        
        RD --> CF2["Custom Filters"]
        CF2 --> LF2["Logging Filter"]
        LF2 --> SF2["Setup Filter"]
        SF2 --> TR["Target Response"]
    end
```

Sources: [facedancer/filters/standard.py:14-107](), [facedancer/filters/logging.py:12-117]()

### USBProxySetupFilters

The `USBProxySetupFilters` class handles essential USB configuration requests:

- **SET_ADDRESS**: Manages device addressing
- **SET_CONFIGURATION**: Applies device configurations
- **SET_INTERFACE**: Handles interface alternate settings
- **GET_DESCRIPTOR**: Captures and stores device descriptors

Sources: [facedancer/filters/standard.py:14-107]()

### Filter Methods by Transfer Type

| Transfer Type | Setup Stage | Data Stage | Status/Error Handling |
|---------------|-------------|------------|----------------------|
| Control IN | `filter_control_in_setup()` | `filter_control_in()` | N/A |
| Control OUT | N/A | `filter_control_out()` | `handle_out_request_stall()` |
| Bulk/Interrupt IN | `filter_in_token()` | `filter_in()` | N/A |
| Bulk/Interrupt OUT | N/A | `filter_out()` | `handle_out_stall()` |

Sources: [facedancer/filters/base.py:11-139]()

## Traffic Flow

### Control Request Flow

The following diagram shows how control requests flow through the proxy system:

```mermaid
sequenceDiagram
    participant TH as "Target Host"
    participant PD as "USBProxyDevice"
    participant FC as "Filter Chain"
    participant LD as "LibUSB1Device"
    participant RD as "Real Device"
    
    Note over TH,RD: Control IN Request Flow
    
    TH->>PD: Control Request (SETUP)
    PD->>FC: filter_control_in_setup()
    FC-->>PD: Modified request or stall
    
    alt Request not stalled/filtered
        PD->>LD: controlRead()
        LD->>RD: USB Control Transfer
        RD-->>LD: Response data
        LD-->>PD: Response data
        PD->>FC: filter_control_in()
        FC-->>PD: Modified data or stall
        PD->>TH: Response (or stall)
    else Request stalled
        PD->>TH: STALL
    end
```

Sources: [facedancer/proxy.py:206-253](), [facedancer/proxy.py:138-147]()

### Data Transfer Flow

```mermaid
sequenceDiagram
    participant TH as "Target Host"
    participant PD as "USBProxyDevice"
    participant FC as "Filter Chain"
    participant LD as "LibUSB1Device"
    participant RD as "Real Device"
    
    Note over TH,RD: Bulk/Interrupt Transfer Flow
    
    alt OUT Transfer (Host to Device)
        TH->>PD: Data packet
        PD->>FC: filter_out()
        FC-->>PD: Modified data
        PD->>LD: write()
        LD->>RD: USB transfer
    else IN Transfer (Device to Host)
        PD->>FC: filter_in_token()
        FC-->>PD: Modified endpoint
        PD->>LD: read()
        LD->>RD: USB transfer
        RD-->>LD: Data
        LD-->>PD: Data
        PD->>FC: filter_in()
        FC-->>PD: Modified data
        PD->>TH: Data packet
    end
```

Sources: [facedancer/proxy.py:157-179](), [facedancer/proxy.py:181-199](), [facedancer/proxy.py:289-326]()

## LibUSB1Device Backend

The `LibUSB1Device` class provides the interface to the real USB device using the libusb1 library:

### Device Management

| Method | Purpose |
|--------|---------|
| `find()` | Locates devices by vendor/product ID |
| `open()` | Opens device handle and claims interfaces |
| `device_speed()` | Returns device speed capability |

### Transfer Methods

| Method | Transfer Type | Direction |
|--------|---------------|-----------|
| `controlRead()` | Control | Device → Host |
| `controlWrite()` | Control | Host → Device |
| `read()` | Bulk/Interrupt | Device → Host |
| `write()` | Bulk/Interrupt | Host → Device |

Sources: [facedancer/proxy.py:329-460]()

## Usage Patterns

### Basic Proxy Setup

```python
# Create proxy for specific device
device = USBProxyDevice(idVendor=0x1234, idProduct=0x5678)

# Add essential filters
device.add_filter(USBProxySetupFilters(device, verbose=2))
device.add_filter(USBProxyPrettyPrintFilter(verbose=5))
```

### Custom Filter Implementation

Custom filters inherit from `USBProxyFilter` and override specific methods:

```python
class CustomFilter(USBProxyFilter):
    def filter_in(self, ep_num, data):
        # Modify incoming data
        return ep_num, modified_data
    
    def filter_control_out(self, request, data):
        # Intercept control requests
        return request, data
```

Sources: [facedancer/proxy.py:461-485](), [docs/source/using_usb_proxy.rst:50-84]()

---

# Page: Proxy Filters

# Proxy Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/filters/__init__.py](facedancer/filters/__init__.py)
- [facedancer/filters/base.py](facedancer/filters/base.py)
- [facedancer/filters/logging.py](facedancer/filters/logging.py)
- [facedancer/filters/standard.py](facedancer/filters/standard.py)

</details>



Proxy filters provide a modular system for intercepting, modifying, and logging USB traffic during man-in-the-middle operations. They enable fine-grained control over USB transactions flowing between a host and a proxied USB device, allowing for traffic analysis, protocol fuzzing, and data manipulation.

For information about the overall USB proxy functionality, see [USB Proxy and MITM](#5).

## Filter Architecture

The proxy filter system is built around a pipeline architecture where multiple filters can be chained together to process USB transactions. Each filter implements the `USBProxyFilter` interface and can intercept different types of USB transfers at various stages of the transaction lifecycle.

```mermaid
graph TB
    subgraph "USB Host"
        H["Host Controller"]
    end
    
    subgraph "Facedancer Proxy Device"
        P["USBProxy"]
        FC["Filter Chain"]
        F1["USBProxySetupFilters"]
        F2["USBProxyPrettyPrintFilter"] 
        F3["Custom Filters"]
    end
    
    subgraph "Target USB Device"
        T["Real Device"]
    end
    
    H --> P
    P --> FC
    FC --> F1
    F1 --> F2
    F2 --> F3
    F3 --> T
    
    T --> F3
    F3 --> F2
    F2 --> F1
    F1 --> FC
    FC --> P
    P --> H
    
    style P fill:#e1f5fe
    style FC fill:#f3e5f5
```

*Filter Chain Processing Flow*

Sources: [facedancer/filters/base.py:1-139](), [facedancer/filters/__init__.py:1-4]()

## Base Filter Interface

The `USBProxyFilter` class defines the interface that all proxy filters must implement. It provides methods for intercepting different types of USB transactions at various stages of processing.

### Control Transfer Filtering

Control transfers are handled through multiple filter methods that correspond to different stages of the transaction:

| Filter Method | Purpose | Transaction Stage |
|---------------|---------|-------------------|
| `filter_control_in_setup` | Modify SETUP stage for IN requests | Before SETUP sent to device |
| `filter_control_in` | Modify data response from device | After data received from device |
| `filter_control_out` | Modify OUT request and data | Before request sent to device |
| `handle_out_request_stall` | Handle stalled OUT requests | After device stalls |

### Data Transfer Filtering

Data transfers on non-control endpoints are handled through dedicated filter methods:

| Filter Method | Purpose | Direction |
|---------------|---------|-----------|
| `filter_in_token` | Modify IN token before sending | Host → Device |
| `filter_in` | Modify IN data response | Device → Host |
| `filter_out` | Modify OUT data packet | Host → Device |
| `handle_out_stall` | Handle stalled OUT transfers | After stall condition |

Sources: [facedancer/filters/base.py:6-139]()

## Standard Setup Filters

The `USBProxySetupFilters` class provides essential functionality for proxying USB devices by handling device configuration and endpoint setup. This filter is typically required for proper proxy operation.

```mermaid
graph LR
    subgraph "Setup Filter Functions"
        SA["SET_ADDRESS<br/>Handling"]
        SC["SET_CONFIGURATION<br/>Processing"]
        SI["SET_INTERFACE<br/>Management"]
        GD["GET_DESCRIPTOR<br/>Parsing"]
    end
    
    subgraph "Device State Management"
        DS["Device Address<br/>Assignment"]
        CS["Configuration<br/>Storage"]
        ES["Endpoint<br/>Setup"]
        PS["Packet Size<br/>Patching"]
    end
    
    SA --> DS
    SC --> CS
    SC --> ES
    SI --> ES
    GD --> CS
    GD --> PS
    
    style SA fill:#e8f5e8
    style SC fill:#e8f5e8
    style SI fill:#e8f5e8
    style GD fill:#e8f5e8
```

*Setup Filter Processing Functions*

### Key Functionality

The setup filter performs several critical operations:

- **Address Management**: Intercepts `SET_ADDRESS` requests and handles device address assignment locally [facedancer/filters/standard.py:68-74]()
- **Configuration Parsing**: Captures and parses configuration descriptors to understand device structure [facedancer/filters/standard.py:48-52]()
- **Endpoint Configuration**: Applies configuration settings to the Facedancer hardware when `SET_CONFIGURATION` is received [facedancer/filters/standard.py:79-96]()
- **Packet Size Patching**: Modifies device descriptors to ensure compatible endpoint 0 packet sizes [facedancer/filters/standard.py:55-62]()

### Configuration Storage

The filter maintains a `configurations` dictionary that maps configuration numbers to parsed `USBDescribable` objects:

```python
# Configuration storage and retrieval
if descriptor_type == self.DESCRIPTOR_CONFIGURATION and req.length >= 32:
    configuration = USBDescribable.from_binary_descriptor(data)
    self.configurations[configuration.number] = configuration
```

Sources: [facedancer/filters/standard.py:14-107]()

## Logging and Pretty Print Filters

The `USBProxyPrettyPrintFilter` provides detailed logging of USB transactions with configurable verbosity levels. This filter is essential for debugging and analyzing USB traffic patterns.

### Verbosity Levels

| Level | Content Logged |
|-------|----------------|
| 3 | Request headers and stall conditions |
| 4 | Request headers plus basic data |
| 5 | Full data payloads with hex dumps |

### Transaction Logging

The filter logs different types of USB transactions with directional indicators:

```mermaid
graph TB
    subgraph "Transaction Types"
        CI["Control IN<br/>filter_control_in"]
        CO["Control OUT<br/>filter_control_out"]
        DI["Data IN<br/>filter_in"]
        DO["Data OUT<br/>filter_out"]
    end
    
    subgraph "Log Output"
        TS["Timestamp<br/>[HH:MM:SS]"]
        DIR["Direction<br/>< or >"]
        REQ["Request Info<br/>Hex Format"]
        DATA["Data Payload<br/>Hex/String"]
    end
    
    CI --> TS
    CO --> TS
    DI --> TS  
    DO --> TS
    
    TS --> DIR
    DIR --> REQ
    REQ --> DATA
    
    style CI fill:#fff3e0
    style CO fill:#fff3e0
    style DI fill:#fff3e0
    style DO fill:#fff3e0
```

*Logging Filter Output Structure*

### Data Interpretation

The filter includes intelligent data interpretation features:

- **String Detection**: Automatically detects and decodes USB string descriptors [facedancer/filters/logging.py:42-43]()
- **UTF-16 Decoding**: Attempts to decode string data as UTF-16LE [facedancer/filters/logging.py:106-111]()
- **Endpoint Markers**: Associates data transfers with specific endpoint numbers [facedancer/filters/logging.py:86-99]()

Sources: [facedancer/filters/logging.py:12-117]()

## Filter Processing Flow

Filters are applied in a chain pattern where each filter can modify the transaction data before passing it to the next filter in the sequence. The processing flow varies depending on the transaction type.

```mermaid
sequenceDiagram
    participant H as "USB Host"
    participant P as "USBProxy"
    participant F1 as "SetupFilter"
    participant F2 as "LoggingFilter"
    participant D as "Target Device"
    
    Note over H,D: Control IN Transaction Flow
    
    H->>P: "Control IN Request"
    P->>F1: "filter_control_in_setup(req, stalled)"
    F1->>F2: "filter_control_in_setup(req, stalled)"
    F2->>P: "Modified Request"
    P->>D: "Forward Request"
    
    D->>P: "Response Data"
    P->>F1: "filter_control_in(req, data, stalled)"
    F1->>F1: "Parse Descriptors<br/>Store Configuration"
    F1->>F2: "filter_control_in(req, data, stalled)"
    F2->>F2: "Log Transaction"
    F2->>P: "Modified Response"
    P->>H: "Forward Response"
    
    Note over H,D: Filter chain processes both<br/>request setup and response data
```

*Control Transfer Filter Processing Sequence*

### Filter Return Values

Filters can control transaction flow through their return values:

- **Normal Processing**: Return modified versions of input parameters
- **Packet Absorption**: Return `None` for request/data to absorb the packet
- **Stall Control**: Return `stalled=True` to force a stall condition
- **NAK Generation**: Return `request=None` to generate a NAK response

Sources: [facedancer/filters/base.py:11-139](), [facedancer/filters/standard.py:67-106](), [facedancer/filters/logging.py:26-100]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/coroutine.py](examples/coroutine.py)
- [examples/mass-storage.py](examples/mass-storage.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/test_minimal.py](examples/test_minimal.py)
- [examples/usbproxy.py](examples/usbproxy.py)
- [facedancer/classes/__init__.py](facedancer/classes/__init__.py)
- [facedancer/devices/__init__.py](facedancer/devices/__init__.py)
- [facedancer/errors.py](facedancer/errors.py)
- [facedancer/magic.py](facedancer/magic.py)

</details>



This guide covers the essential patterns and techniques for developing custom USB devices using the Facedancer framework. It focuses on practical implementation approaches, from basic device definition to advanced request handling and testing strategies.

For detailed information about the declarative device definition syntax, see [Declarative Device Definition](#6.1). For comprehensive request handler implementation, see [Custom Request Handlers](#6.2). For background on the USB device framework fundamentals, see [Core USB Device Framework](#2).

## Development Approaches

Facedancer provides two primary approaches for creating USB devices: **declarative** and **imperative**. The declarative approach uses nested Python classes with decorators to define device structure, while the imperative approach constructs devices programmatically.

### Declarative Device Definition

The declarative approach leverages the `@use_inner_classes_automatically` decorator to automatically instantiate nested classes that represent USB device components. This pattern closely mirrors the hierarchical structure of USB devices defined in the USB specification.

**Basic Declarative Pattern:**
```mermaid
graph TD
    subgraph "Declarative Device Structure"
        A["@use_inner_classes_automatically<br/>MyDevice(USBDevice)"] --> B["MyConfiguration(USBConfiguration)"]
        B --> C["MyInterface(USBInterface)"]
        C --> D["MyInEndpoint(USBEndpoint)"]
        C --> E["MyOutEndpoint(USBEndpoint)"]
    end
    
    subgraph "Automatic Instantiation Process"
        F["instantiate_subordinates()"] --> G["AutoInstantiator.__call__()"]
        G --> H["Creates nested instances"]
        H --> I["Populates device hierarchy"]
    end
    
    A --> F
    
    subgraph "Request Handler Attachment"
        J["@vendor_request_handler"] --> K["Handler method binding"]
        K --> L["Request routing registration"]
    end
    
    A --> J
```

**Sources:** [facedancer/magic.py:112-114](), [examples/minimal.py:12-52]()

### Imperative Device Construction

The imperative approach constructs devices by explicitly instantiating and configuring each component. This provides maximum flexibility but requires more code:

```mermaid
graph LR
    subgraph "Imperative Construction Flow"
        A["device = USBDevice()"] --> B["config = USBConfiguration()"]
        B --> C["interface = USBInterface()"]
        C --> D["endpoint = USBEndpoint()"]
        D --> E["device.add_configuration(config)"]
        E --> F["config.add_interface(interface)"]
        F --> G["interface.add_endpoint(endpoint)"]
    end
    
    subgraph "Manual Registration"
        H["Register request handlers"] --> I["Bind endpoint callbacks"]
        I --> J["Configure descriptors"]
    end
    
    G --> H
```

**Sources:** [facedancer/magic.py:117-129]()

## Device Hierarchy Implementation

The USB device hierarchy in Facedancer follows the USB specification structure: Device → Configuration → Interface → Endpoint. Each level has specific responsibilities and configuration options.

### Core Device Structure

```mermaid
classDiagram
    class USBDevice {
        +vendor_id: int
        +product_id: int
        +product_string: str
        +manufacturer_string: str
        +device_speed: DeviceSpeed
        +configurations: Dict
        +emulate(*coroutines)
        +handle_request(request)
        +wait_for_host()
    }
    
    class USBConfiguration {
        +number: int
        +max_power: int
        +interfaces: Dict
        +add_interface(interface)
        +get_endpoint(number, direction)
    }
    
    class USBInterface {
        +number: int
        +alternate: int
        +class_number: int
        +endpoints: Dict
        +add_endpoint(endpoint)
        +handle_request(request)
    }
    
    class USBEndpoint {
        +number: int
        +direction: USBDirection
        +transfer_type: USBTransferType
        +max_packet_size: int
        +send(data)
        +handle_data_received(data)
        +handle_data_requested()
    }
    
    USBDevice "1" *-- "1..*" USBConfiguration
    USBConfiguration "1" *-- "1..*" USBInterface
    USBInterface "1" *-- "0..*" USBEndpoint
    
    note for USBDevice "Uses @use_inner_classes_automatically<br/>for automatic hierarchy construction"
    note for USBEndpoint "Implements transfer-specific callbacks"
```

**Sources:** [examples/minimal.py:13-40](), [facedancer/magic.py:35-47]()

### Endpoint Implementation Patterns

Endpoints handle the actual data transfer between host and device. The two primary patterns are IN endpoints (device-to-host) and OUT endpoints (host-to-device):

| Transfer Direction | Handler Method | Purpose |
|---|---|---|
| IN (Device → Host) | `handle_data_requested()` | Called when host requests data from device |
| OUT (Host → Device) | `handle_data_received(data)` | Called when host sends data to device |

**Sources:** [examples/minimal.py:29-39]()

## Request Handler Implementation

USB control requests are handled through a decorator-based system that routes requests to appropriate handler methods based on request type, direction, and recipient.

### Request Handler Decorators

The framework provides several decorators for different request types:

```mermaid
graph TD
    subgraph "Request Handler Decorators"
        A["@vendor_request_handler"] --> B["Vendor-specific requests"]
        C["@class_request_handler"] --> D["USB class requests"]
        E["@standard_request_handler"] --> F["Standard USB requests"]
    end
    
    subgraph "Request Direction Modifiers"
        G["@to_device"] --> H["Host-to-device requests"]
        I["@to_host"] --> J["Device-to-host requests"]
    end
    
    subgraph "Handler Method Signature"
        K["def handler(self, request: USBControlRequest)"] --> L["request.reply(data)"]
        K --> M["request.ack()"]
        K --> N["request.stall()"]
    end
    
    A --> G
    C --> G
    E --> G
    
    G --> K
    I --> K
```

**Sources:** [examples/minimal.py:41-51]()

### Request Handler Parameters

Request handlers receive a `USBControlRequest` object containing:

| Parameter | Description | Access Pattern |
|---|---|---|
| `number` | Request number | `request.number` |
| `value` | wValue field | `request.value` |
| `index` | wIndex field | `request.index` |
| `data` | Request data payload | `bytes(request.data)` |
| `length` | Expected response length | `request.length` |

**Sources:** [examples/minimal.py:43-50]()

## Running and Testing Devices

### Standard Main Function

The `default_main()` function provides standard command-line interface and device execution:

```mermaid
graph TD
    subgraph "Main Execution Flow"
        A["default_main(device_type)"] --> B["Parse command-line arguments"]
        B --> C["Configure logging"]
        C --> D["Instantiate device"]
        D --> E{Print-only mode?}
        E -->|Yes| F["pprint(device)"]
        E -->|No| G["device.emulate()"]
        F --> H["sys.exit(0)"]
        G --> I["Handle KeyboardInterrupt"]
        I --> J["Print suggestions if requested"]
    end
    
    subgraph "Command-Line Options"
        K["--print-only"] --> L["Display device structure"]
        M["--suggest"] --> N["Show code suggestions"]
        O["-v, --verbose"] --> P["Control logging level"]
    end
    
    B --> K
    B --> M
    B --> O
```

**Sources:** [facedancer/devices/__init__.py:14-49]()

### Custom Main Functions

For advanced control over device execution, implement custom main functions:

```mermaid
sequenceDiagram
    participant Main as "Custom Main"
    participant Device as "USBDevice"
    participant Coroutines as "Additional Coroutines"
    participant Backend as "Hardware Backend"
    
    Main->>Device: Instantiate device
    Main->>Main: Configure logging
    Main->>Main: Set up coroutines
    Main->>Device: device.emulate(*coroutines)
    Device->>Backend: Connect and initialize
    Device->>Coroutines: Start concurrent tasks
    
    loop Event Processing
        Backend->>Device: USB events
        Device->>Device: Handle requests/data
        Coroutines->>Main: Custom logic execution
    end
    
    Main->>Device: Handle shutdown
```

**Sources:** [examples/coroutine.py:49-63]()

## Advanced Features

### Coroutine Integration

Facedancer supports running additional coroutines alongside device emulation for implementing complex behaviors:

| Use Case | Implementation Pattern |
|---|---|
| Custom exit handlers | Monitor keyboard input, raise `EndEmulation` |
| Periodic tasks | Use `asyncio.sleep()` in loops |
| Host connection monitoring | `await device.wait_for_host()` |
| Data injection | Send data based on external triggers |

**Sources:** [examples/coroutine.py:17-46](), [examples/mass-storage.py:30-37]()

### Error Handling

The framework uses specific exceptions for control flow:

| Exception | Purpose | Usage |
|---|---|---|
| `EndEmulation` | Graceful shutdown | Raise to terminate emulation cleanly |
| `DeviceNotFoundError` | Backend connection failure | Handled automatically by backend system |

**Sources:** [facedancer/errors.py:9-11](), [examples/coroutine.py:45]()

### Testing Integration

Device testing typically involves:

1. **Host-side validation** - Use libraries like `usb1` to test device responses
2. **Automated test suites** - Verify endpoint behavior and request handling
3. **Proxy-based debugging** - Use `USBProxyDevice` for protocol analysis

**Sources:** [examples/test_minimal.py:3-66](), [examples/usbproxy.py:18-29]()

## Best Practices

### Device Definition Guidelines

| Guideline | Rationale |
|---|---|
| Use declarative API for standard devices | Reduces boilerplate, improves readability |
| Implement `__post_init__` for complex initialization | Provides hook after automatic instantiation |
| Use meaningful class names | Improves code maintainability |
| Document handler behaviors | Clarifies device protocol implementation |

### Performance Considerations

- Use appropriate `max_packet_size` values for endpoints
- Implement efficient data handling in endpoint callbacks  
- Avoid blocking operations in request handlers
- Leverage coroutines for concurrent processing

**Sources:** [facedancer/magic.py:89-93](), [examples/minimal.py:25-39]()

---

# Page: Declarative Device Definition

# Declarative Device Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/imperative.py](examples/imperative.py)
- [examples/template.py](examples/template.py)
- [facedancer/classes/hid/descriptor.py](facedancer/classes/hid/descriptor.py)
- [facedancer/magic.py](facedancer/magic.py)

</details>



This document explains Facedancer's declarative device definition system, which allows USB devices to be defined using nested Python classes with automatic instantiation decorators. This system eliminates boilerplate code by automatically creating and linking USB device components based on class hierarchy and type annotations.

For information about implementing custom request handlers within declarative devices, see [Custom Request Handlers](#6.2). For details about the underlying USB device hierarchy, see [USB Device Hierarchy](#2.1).

## Overview

The declarative device definition system uses Python decorators and metaclasses to automatically instantiate USB device components from nested class definitions. Instead of manually creating and linking `USBConfiguration`, `USBInterface`, and `USBEndpoint` objects, developers can define them as inner classes that are automatically instantiated and connected to their parent objects.

**Declarative System Architecture**

```mermaid
graph TB
    subgraph "Python Class Definition"
        A["@use_inner_classes_automatically<br/>class MyDevice(USBDevice)"]
        B["class Configuration(USBConfiguration)"]
        C["class Interface(USBInterface)"]
        D["class Endpoint(USBEndpoint)"]
    end
    
    subgraph "Decorator Processing"
        E["use_inner_classes_automatically()"]
        F["_use_inner_classes_automatically()"]
        G["use_automatically()"]
        H["AutoInstantiator"]
    end
    
    subgraph "Runtime Instantiation"
        I["instantiate_subordinates()"]
        J["AutoInstantiable.get_identifier()"]
        K["Device Instance Creation"]
    end
    
    subgraph "USB Object Hierarchy"
        L["USBDevice instance"]
        M["USBConfiguration instance"]
        N["USBInterface instance"]
        O["USBEndpoint instance"]
    end
    
    A --> E
    B --> G
    C --> G
    D --> G
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    I --> J
    J --> K
    
    K --> L
    L --> M
    M --> N
    N --> O
```

Sources: [facedancer/magic.py:112-114](), [facedancer/magic.py:96-109](), [facedancer/magic.py:66-93]()

## Core Decorators

### @use_inner_classes_automatically

The `@use_inner_classes_automatically` decorator is applied to the top-level device class and automatically processes all inner classes that inherit from `AutoInstantiable`. It recursively applies the `@use_automatically` decorator to qualifying inner classes.

```python
@use_inner_classes_automatically
class MyDevice(USBDevice):
    # Inner classes are automatically processed
    class DefaultConfiguration(USBConfiguration):
        pass
```

The decorator implementation iterates through class members and wraps qualifying inner classes:

| Function | Purpose | Location |
|----------|---------|----------|
| `use_inner_classes_automatically()` | Main decorator entry point | [facedancer/magic.py:112-114]() |
| `_use_inner_classes_automatically()` | Recursive processing implementation | [facedancer/magic.py:96-109]() |

### @use_automatically

The `@use_automatically` decorator marks individual classes for automatic instantiation. It creates an `AutoInstantiator` wrapper that handles the instantiation process when the parent object is created.

```python
@use_automatically
class MyConfiguration(USBConfiguration):
    number: int = 1
```

Sources: [facedancer/magic.py:66-93](), [facedancer/magic.py:49-64]()

## Automatic Instantiation System

**Instantiation Process Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Device as "USBDevice.__init__"
    participant Instantiator as "instantiate_subordinates()"
    participant Auto as "AutoInstantiator"
    participant Child as "Child Object"
    
    User->>Device: "MyDevice()"
    Device->>Instantiator: "instantiate_subordinates(obj, USBConfiguration)"
    Instantiator->>Auto: "Search __dict__ for AutoInstantiator"
    Auto->>Auto: "creates_instance_of(USBConfiguration)"
    Auto->>Child: "__call__(parent=obj)"
    Child->>Device: "Child instance created"
    Device->>User: "Device with auto-instantiated children"
```

Sources: [facedancer/magic.py:117-128](), [facedancer/magic.py:49-64]()

### AutoInstantiable Base Class

The `AutoInstantiable` class serves as the base for all automatically instantiable objects. It uses the `DescribableMeta` metaclass to combine `ABCMeta` functionality with `@dataclass` decoration:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `get_identifier()` | Returns unique identifier for the object | Abstract method [facedancer/magic.py:39-43]() |
| `matches_identifier()` | Compares identifiers for matching | [facedancer/magic.py:45-46]() |

### AutoInstantiator Class

The `AutoInstantiator` class wraps target classes and handles their instantiation:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `creates_instance_of()` | Checks if can create instances of expected type | [facedancer/magic.py:59-60]() |
| `__call__()` | Creates instance with parent parameter | [facedancer/magic.py:62-63]() |

Sources: [facedancer/magic.py:35-47](), [facedancer/magic.py:49-64]()

## Dataclass Integration

The declarative system integrates with Python's `@dataclass` decorator through the `DescribableMeta` metaclass, which automatically applies `@dataclass` to qualifying classes and manages field annotations.

**Dataclass Processing**

```mermaid
graph LR
    subgraph "Class Definition"
        A["Inner Class Definition"]
        B["Field Annotations"]
        C["Default Values"]
    end
    
    subgraph "Metaclass Processing"
        D["DescribableMeta.__new__"]
        E["Merge Base Class Fields"]
        F["Apply @dataclass"]
    end
    
    subgraph "Runtime Features"
        G["Automatic __init__"]
        H["Field Validation"]
        I["Type Annotations"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> H
    F --> I
```

The `adjust_defaults()` function allows modification of dataclass field defaults after class creation:

```python
def adjust_defaults(cls, **kwargs):
    """ Adjusts the defaults of an existing dataclass. """
    for name, value in kwargs.items():
        cls.__dataclass_fields__[name] = field(default=value)
        cls.__init__.__kwdefaults__[name] = value
```

Sources: [facedancer/magic.py:12-24](), [facedancer/magic.py:26-32]()

## Declarative vs Imperative Comparison

**Device Definition Approaches**

```mermaid
graph TB
    subgraph "Declarative Approach"
        A["@use_inner_classes_automatically<br/>class Device(USBDevice)"]
        B["class Config(USBConfiguration)<br/>number: int = 1"]
        C["class Interface(USBInterface)<br/>class_number: int = HID"]
        D["class Endpoint(USBEndpoint)<br/>number: int = 1<br/>direction: USBDirection.IN"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Imperative Approach"
        E["device = USBDevice()"]
        F["config = USBConfiguration(number=1)"]
        G["interface = USBInterface(class_number=HID)"]
        H["endpoint = USBEndpoint(number=1, direction=IN)"]
        I["device.add_configuration(config)"]
        J["config.add_interface(interface)"]
        K["interface.add_endpoint(endpoint)"]
        
        E --> F
        F --> G
        G --> H
        H --> I
        I --> J
        J --> K
    end
```

### Declarative Example

The template example demonstrates the declarative approach with nested classes and automatic instantiation:

```python
@use_inner_classes_automatically
class TemplateDevice(USBDevice):
    vendor_id: int = 0x610b
    product_id: int = 0x4653
    
    class TemplateConfiguration(USBConfiguration):
        configuration_number: int = 1
        
        class TemplateInterface(USBInterface):
            number: int = 0
            
            class TemplateInEndpoint(USBEndpoint):
                number: int = 1
                direction: USBDirection = USBDirection.IN
```

### Imperative Example

The imperative approach requires manual instantiation and linking:

```python
class ImperativeDevice(USBDevice):
    def __init__(self):
        super().__init__(vendor_id=0x1234)
        
        configuration = USBConfiguration()
        self.add_configuration(configuration)
        
        interface = USBInterface()
        configuration.add_interface(interface)
        
        endpoint = USBEndpoint(number=3, direction=USBDirection.OUT)
        interface.add_endpoint(endpoint)
```

Sources: [examples/template.py:14-276](), [examples/imperative.py:22-62]()

## Usage Patterns

### Field Annotations

Declarative device definitions require proper type annotations for dataclass fields:

```python
class MyDevice(USBDevice):
    # Required: type annotation for dataclass field
    vendor_id: int = 0x1234
    
    # Optional: string fields
    product_string: str = "My Device"
    
    # Required: tuple/list annotations
    supported_languages: tuple = (LanguageIDs.ENGLISH_US,)
```

### Nested Class Hierarchy

The system supports arbitrary nesting depth, matching the USB specification hierarchy:

| Level | USB Component | Python Class | Automatic Field |
|-------|---------------|--------------|-----------------|
| 1 | Device | `USBDevice` | N/A |
| 2 | Configuration | `USBConfiguration` | `configurations` dict |
| 3 | Interface | `USBInterface` | `interfaces` dict |
| 4 | Endpoint | `USBEndpoint` | `endpoints` dict |

### Event Handlers

Declarative classes can include event handlers and request handlers alongside field definitions:

```python
class MyEndpoint(USBEndpoint):
    number: int = 1
    direction: USBDirection = USBDirection.IN
    
    def handle_data_requested(self):
        self.send(b"Hello!")
    
    @vendor_request_handler(number=12)
    def handle_vendor_request(self, request):
        request.reply(b"Response")
```

Sources: [examples/template.py:164-188](), [examples/template.py:219-255]()

## Benefits and Limitations

### Benefits

- **Reduced Boilerplate**: Eliminates manual instantiation and linking code
- **Clear Hierarchy**: Class nesting mirrors USB device structure
- **Type Safety**: Leverages Python type annotations and dataclass validation
- **Readable**: Device definitions are self-documenting

### Limitations

- **Python 3.7+ Required**: Depends on dataclass functionality
- **Type Annotations Required**: Fields without annotations are ignored
- **Magic Behavior**: Automatic instantiation can be non-obvious to new users
- **Limited Dynamic Construction**: Less flexible than imperative approach for runtime device modification

Sources: [facedancer/magic.py:1-129](), [examples/template.py:31-33]()

---

# Page: Custom Request Handlers

# Custom Request Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/coroutine.py](examples/coroutine.py)
- [examples/mass-storage.py](examples/mass-storage.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/test_minimal.py](examples/test_minimal.py)
- [examples/usbproxy.py](examples/usbproxy.py)
- [facedancer/devices/ftdi.py](facedancer/devices/ftdi.py)
- [facedancer/devices/umass/umass.py](facedancer/devices/umass/umass.py)
- [facedancer/request.py](facedancer/request.py)

</details>



This document covers implementing custom USB control request handlers in Facedancer devices. Control request handlers allow devices to respond to vendor-specific commands, USB class requests, and custom control transfers from the host. For information about the overall USB device framework and device hierarchy, see [Core USB Device Framework](#2). For details about USB endpoints and data transfer handling, see [USB Endpoints](#2.3).

## Request Handler Architecture

Facedancer provides a decorator-based system for implementing custom USB control request handlers. The system automatically routes incoming control requests to appropriate handler functions based on request type, direction, recipient, and other criteria.

```mermaid
graph TD
    A["Host sends USB Control Request"] --> B["USBDevice.handle_request()"]
    B --> C["Route to handler decorators"]
    C --> D{"Request Type?"}
    
    D --> E["@vendor_request_handler"]
    D --> F["@class_request_handler"] 
    D --> G["@standard_request_handler"]
    D --> H["@control_request_handler"]
    
    E --> I["ControlRequestHandler"]
    F --> I
    G --> I
    H --> I
    
    I --> J{"Conditions Match?"}
    J -->|Yes| K["Execute handler function"]
    J -->|No| L["Try next handler"]
    
    K --> M["request.reply() or request.ack()"]
    L --> N["Pass to subordinate handlers"]
    
    M --> O["Send response to host"]
    N --> O
```

The request handling system uses the `ControlRequestHandler` class to wrap decorated functions and manage conditional execution based on request properties.

Sources: [facedancer/request.py:60-103](), [facedancer/request.py:400-425]()

## Handler Decorator Types

Facedancer provides four primary decorator types for handling different categories of USB control requests:

| Decorator | Purpose | USB Request Type | Example Usage |
|-----------|---------|------------------|---------------|
| `@vendor_request_handler` | Vendor-specific commands | `USBRequestType.VENDOR` | Custom device functionality |
| `@class_request_handler` | USB device class requests | `USBRequestType.CLASS` | HID, Mass Storage class commands |
| `@standard_request_handler` | Standard USB requests | `USBRequestType.STANDARD` | GET_DESCRIPTOR, SET_CONFIGURATION |
| `@control_request_handler` | Generic control requests | Any type | Advanced custom logic |

```mermaid
classDiagram
    class ControlRequestHandler {
        +_handler: callable
        +_condition: callable
        +__call__(caller, request)
        +add_condition(condition)
        +add_field_matcher(field_name, field_value)
    }
    
    class USBControlRequest {
        +direction: USBDirection
        +type: USBRequestType
        +recipient: USBRequestRecipient
        +number: int
        +value: int
        +index: int
        +reply(data)
        +ack()
        +stall()
    }
    
    class USBRequestHandler {
        +handle_request(request): bool
        +_request_handlers(): Iterable
        +_call_subordinate_handlers(request): bool
    }
    
    ControlRequestHandler --> USBControlRequest: "processes"
    USBRequestHandler --> ControlRequestHandler: "uses"
```

Sources: [facedancer/request.py:133-150](), [facedancer/request.py:201-245](), [facedancer/request.py:364-425]()

## Implementing Custom Handlers

Custom request handlers are implemented as methods on `USBDevice`, `USBInterface`, or `USBEndpoint` classes using decorator syntax. The decorated methods receive the device/interface/endpoint instance and a `USBControlRequest` object.

### Basic Vendor Request Handler

```python
@vendor_request_handler(number=1, direction=USBDirection.IN)
@to_device
def my_in_vendor_request_handler(self: USBDevice, request: USBControlRequest):
    logging.info("my_in_vendor_request_handler")
    request.reply(b"device on control endpoint")
```

### Class Request Handler

```python
@class_request_handler(number=254, direction=USBDirection.IN)
@to_this_interface
def handle_get_max_lun_request(self, request):
    request.reply(b'\x00')
```

The decorator parameters specify matching criteria:
- `number`: The request number (bRequest field)
- `direction`: `USBDirection.IN` or `USBDirection.OUT`
- `type`: Request type (automatically set by decorator type)
- Additional field matchers can be specified as keyword arguments

Sources: [examples/minimal.py:41-51](), [facedancer/devices/umass/umass.py:103-106]()

## Request Refinement Decorators

Request refinement decorators add additional conditions to limit when handlers execute. These decorators filter requests based on the recipient field and interface/endpoint targeting.

```mermaid
graph LR
    A["@vendor_request_handler"] --> B["@to_device"]
    A --> C["@to_this_interface"]
    A --> D["@to_any_interface"]
    A --> E["@to_this_endpoint"]
    A --> F["@to_any_endpoint"]
    A --> G["@to_other"]
    
    B --> H["USBRequestRecipient.DEVICE"]
    C --> I["USBRequestRecipient.INTERFACE + index match"]
    D --> J["USBRequestRecipient.INTERFACE"]
    E --> K["USBRequestRecipient.ENDPOINT + index match"]
    F --> L["USBRequestRecipient.ENDPOINT"]
    G --> M["USBRequestRecipient.OTHER"]
```

### Refinement Decorator Usage

| Decorator | Matches Requests To | Index Matching |
|-----------|---------------------|----------------|
| `@to_device` | Device recipient | No |
| `@to_this_interface` | This specific interface | Yes (low byte of index) |
| `@to_any_interface` | Any interface | No |
| `@to_this_endpoint` | This specific endpoint | Yes (low byte of index) |
| `@to_any_endpoint` | Any endpoint | No |
| `@to_other` | Other recipients | No |

Sources: [facedancer/request.py:157-179](), [facedancer/request.py:18-57]()

## Request Processing and Response Handling

The `USBControlRequest` object provides methods for responding to requests and accessing request data:

### Request Properties

- `direction`: `USBDirection.IN` or `USBDirection.OUT`
- `type`: `USBRequestType` (STANDARD, CLASS, VENDOR, RESERVED)
- `recipient`: `USBRequestRecipient` (DEVICE, INTERFACE, ENDPOINT, OTHER)
- `number`: Request number (bRequest field)
- `value`: wValue field (16-bit)
- `index`: wIndex field (16-bit)
- `length`: wLength field (expected data length)
- `data`: Request data payload (for OUT requests)

### Response Methods

```python
# Send data response (for IN requests)
request.reply(b"response data")

# Acknowledge request without data
request.ack()
request.acknowledge()  # Alternative spelling

# Stall the request (unsupported/error)
request.stall()
```

```mermaid
sequenceDiagram
    participant Host
    participant Device
    participant Handler
    
    Host->>Device: "USB Control Request"
    Device->>Handler: "handle_request(request)"
    
    alt IN Request with Data
        Handler->>Device: "request.reply(data)"
        Device->>Host: "Data Response"
    else OUT Request Success
        Handler->>Device: "request.ack()"
        Device->>Host: "ACK Response"
    else Request Error
        Handler->>Device: "request.stall()"
        Device->>Host: "STALL Response"
    end
```

Sources: [facedancer/request.py:252-285](), [examples/minimal.py:43-51]()

## Advanced Handler Implementation

### Multi-Handler Device Example

The FTDI device implementation demonstrates multiple vendor request handlers with different response patterns:

```python
@vendor_request_handler(number=0)
def handle_reset_request(self, request):
    self.reset_ftdi()
    request.acknowledge()

@vendor_request_handler(number=3)
def handle_set_baud_rate_request(self, request):
    if request.value > 9:
        request.stall()
        return
    # Process baud rate...
    request.acknowledge()

@vendor_request_handler(number=5)
def handle_get_modem_status_request(self, request):
    response = self._build_modem_status()
    request.reply((response,))
```

### Handler Registration Flow

```mermaid
graph TD
    A["Device class with @decorated methods"] --> B["get_request_handler_methods()"]
    B --> C["Extract ControlRequestHandler instances"]
    C --> D["USBRequestHandler._request_handlers()"]
    D --> E["handle_request() iterates handlers"]
    E --> F["ControlRequestHandler.__call__()"]
    F --> G{"Condition matches?"}
    G -->|Yes| H["Execute wrapped function"]
    G -->|No| I["Return False"]
    H --> J["Return True if handled"]
```

The system automatically discovers decorated methods using `get_request_handler_methods()` which finds all `ControlRequestHandler` instances on a class.

Sources: [facedancer/devices/ftdi.py:95-212](), [facedancer/request.py:186-194]()

## Handler Execution Context

Request handlers execute within the device's event loop and can access the full device state. Handlers should be designed to execute quickly and avoid blocking operations.

### Handler Method Signatures

All request handlers follow the same signature pattern:
- First parameter: `self` (the device/interface/endpoint instance)
- Second parameter: `request` (`USBControlRequest` instance)
- Return value: Implicit (handled by decorator system)

### Error Handling

Handlers can indicate unsupported requests by:
1. Calling `request.stall()` - indicates error/unsupported
2. Raising `NotImplementedError` - passes to next handler
3. Not handling the request - automatic passthrough

Sources: [facedancer/request.py:68-103](), [facedancer/request.py:74-82]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/classes/__init__.py](facedancer/classes/__init__.py)
- [facedancer/devices/__init__.py](facedancer/devices/__init__.py)
- [facedancer/errors.py](facedancer/errors.py)
- [test/base.py](test/base.py)
- [test/device.py](test/device.py)
- [test/test_alternate.py](test/test_alternate.py)
- [test/test_stress.py](test/test_stress.py)
- [test/test_transfers.py](test/test_transfers.py)

</details>



This document covers Facedancer's testing and validation framework, including the test infrastructure, stress testing capabilities, and validation tools used to ensure proper USB device emulation functionality. The testing system provides comprehensive validation of USB transfers, device behavior, and backend compatibility across different hardware platforms.

For information about developing custom USB devices, see [Development Guide](#6). For details on hardware backend implementation, see [Hardware Backends](#3).

## Test Infrastructure Overview

Facedancer includes a comprehensive testing framework built on Python's `unittest` module, designed to validate USB device emulation across different transfer types and usage patterns. The framework provides both unit tests and stress tests to ensure reliable operation under various conditions.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Framework"
        A[FacedancerTestCase] --> B["USB Host Communication"]
        A --> C["Device Control Methods"]
        A --> D["Transfer Validation"]
    end
    
    subgraph "Test Device"
        E[StressTestDevice] --> F["Vendor Request Handlers"]
        E --> G["Bulk Endpoints"]
        E --> H["Control Endpoints"]
        E --> I["Alternate Interfaces"]
    end
    
    subgraph "Test Categories"
        J[TestTransfers] --> K["Bulk IN/OUT Tests"]
        J --> L["Control IN/OUT Tests"]
        M[TestStress] --> N["Randomized Test Execution"] 
        M --> O["Repeated Transfer Tests"]
        P[TestAlternate] --> Q["Interface Switching Tests"]
    end
    
    subgraph "Hardware Setup"
        R["Test Host"] --> S["USB Connection"]
        S --> T["Facedancer Hardware"]
        T --> U["Backend Implementation"]
    end
    
    A --> E
    J --> A
    M --> A  
    P --> A
    R --> A
    E --> T

    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style R fill:#fff3e0
```

**Test Infrastructure Components**

The testing framework consists of several key components that work together to provide comprehensive validation:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `FacedancerTestCase` | Base test class | USB host communication, device control methods |
| `StressTestDevice` | Test target device | Vendor request handlers, multiple endpoints |
| Transfer tests | Basic functionality validation | Bulk and control transfer testing |
| Stress tests | Reliability validation | Randomized, repeated test execution |
| Alternate interface tests | Configuration validation | Interface switching verification |

Sources: [test/base.py:27-153](), [test/device.py:18-129]()

## Test Device Implementation

The `StressTestDevice` serves as a dedicated USB device specifically designed for testing purposes. It implements various endpoints and request handlers to enable comprehensive validation of USB functionality.

### Device Architecture

```mermaid
classDiagram
    class StressTestDevice {
        +vendor_id: 0x1209
        +product_id: 0x0001
        +device_speed: DeviceSpeed.HIGH
        +in_transfer_length: int
        +last_out_transfer_data: bytearray
        +set_in_transfer_length()
        +get_last_out_transfer_data()
        +reset_device_state()
    }
    
    class MyConfiguration {
        +number: 0
    }
    
    class MyInterface {
        +number: 0
        +alternate: 0
    }
    
    class MyAlternateInterface {
        +number: 0  
        +alternate: 1
    }
    
    class MyOutEndpoint {
        +number: 0x01
        +direction: USBDirection.OUT
        +max_packet_size: 512
        +handle_data_received()
    }
    
    class MyInEndpoint {
        +number: 0x02
        +direction: USBDirection.IN
        +max_packet_size: 512
        +handle_data_requested()
    }
    
    class VendorRequestHandlers {
        +out_vendor_request(): number=10
        +in_vendor_request(): number=20
        +set_in_transfer_length(): number=1
        +get_last_out_transfer_data(): number=2
        +reset_device_state(): number=3
    }
    
    StressTestDevice *-- MyConfiguration
    MyConfiguration *-- MyInterface
    MyConfiguration *-- MyAlternateInterface
    MyInterface *-- MyOutEndpoint
    MyInterface *-- MyInEndpoint
    MyAlternateInterface *-- MyOutEndpoint
    MyAlternateInterface *-- MyInEndpoint
    StressTestDevice *-- VendorRequestHandlers
```

**Vendor Request Handlers**

The test device implements several vendor-specific request handlers to support test operations:

| Request Number | Direction | Purpose | Implementation |
|----------------|-----------|---------|----------------|
| 1 | OUT | Set IN transfer length | `set_in_transfer_length()` |
| 2 | IN | Get last OUT transfer data | `get_last_out_transfer_data()` |
| 3 | OUT | Reset device state | `reset_device_state()` |
| 10 | OUT | Control OUT transfer test | `out_vendor_request()` |
| 20 | IN | Control IN transfer test | `in_vendor_request()` |

Sources: [test/device.py:18-129](), [test/base.py:13-25]()

## Test Categories and Implementation

### Transfer Tests

The transfer testing system validates basic USB functionality across different transfer types. Tests are executed with randomized data lengths to ensure robust operation under various conditions.

```mermaid
flowchart TD
    A["TestTransfers.setUp()"] --> B["Select Interface 0, Alt 0"]
    B --> C["Reset Device State"]
    C --> D["Generate Random Test Data"]
    
    D --> E["Bulk OUT Test"]
    D --> F["Bulk IN Test"] 
    D --> G["Control OUT Test"]
    D --> H["Control IN Test"]
    
    E --> I["Send Data to OUT_ENDPOINT"]
    I --> J["Verify Bytes Sent"]
    J --> K["Compare Sent vs Received"]
    
    F --> L["Set IN Transfer Length"]
    L --> M["Read from IN_ENDPOINT"]
    M --> N["Verify Data Length"]
    N --> O["Compare with Generated Data"]
    
    G --> P["Send Control OUT Request"]
    P --> Q["Verify Control Transfer"]
    
    H --> R["Send Control IN Request"] 
    R --> S["Verify Control Response"]
    
    style E fill:#e8f5e8
    style F fill:#e8f5e8
    style G fill:#fff3e0
    style H fill:#fff3e0
```

**Test Implementation Details**

Each transfer test follows a consistent pattern:
1. Generate random test data using `generate_data(length)` 
2. Execute the transfer operation
3. Validate transfer completion and data integrity
4. Compare sent data with received data

The `test_transfer_length()` function generates random lengths between 1 and `MAX_TRANSFER_LENGTH` (768 bytes) to ensure comprehensive testing across different packet sizes.

Sources: [test/test_transfers.py:15-117](), [test/device.py:123-125]()

### Stress Testing

The stress testing framework performs intensive validation by executing randomized sequences of transfer operations. This approach helps identify race conditions, memory leaks, and other reliability issues.

```mermaid
graph TB
    subgraph "Stress Test Configuration"
        A["ITERATIONS = 100"] --> B["Random Test Selection"]
        B --> C["Available Test Types"]
        C --> D["bulk_out_transfer"]
        C --> E["bulk_in_transfer"] 
        C --> F["control_out_transfer"]
        C --> G["control_in_transfer"]
    end
    
    subgraph "Test Execution Loop"
        H["Generate Test Sequence"] --> I["Set Transfer Length"]
        I --> J["Execute Random Test"]
        J --> K["Validate Result"]
        K --> L["Track Failures"]
        L --> M{"More Tests?"}
        M -->|Yes| J
        M -->|No| N["Report Results"]
    end
    
    subgraph "Failure Handling"
        O["Exception Caught"] --> P["Increment Failure Count"]
        P --> Q["Log Error Details"]
        Q --> R["Continue or Abort"]
    end
    
    B --> H
    K --> O
    N --> S["Raise RuntimeError if failures > 0"]
    
    style A fill:#e1f5fe
    style J fill:#f3e5f5
    style O fill:#ffebee
```

**Stress Test Execution**

The stress test system randomly selects from available test operations and executes them repeatedly with the same transfer length. This approach tests the device's ability to handle sustained, varied traffic patterns.

Key features:
- **Randomized test selection**: Each iteration randomly chooses a transfer type
- **Consistent transfer length**: All tests in a session use the same data length  
- **Failure tracking**: Exceptions are caught and logged, but testing continues
- **Comprehensive reporting**: Final results include total failure count

Sources: [test/test_stress.py:21-96]()

### Alternate Interface Testing

The alternate interface tests validate the device's ability to switch between different interface configurations and maintain proper endpoint functionality.

**Test Process**
1. Iterate through alternate settings (0 and 1)
2. Set interface alternate setting using `set_interface()`
3. Verify setting with `get_interface()`
4. Test endpoints specific to each alternate setting
5. Validate data transfer functionality

The test uses different endpoint numbers for each alternate setting:
- **Alternate 0**: OUT_ENDPOINT (0x01), IN_ENDPOINT (0x82)
- **Alternate 1**: OUT_ALT_ENDPOINT (0x03), IN_ALT_ENDPOINT (0x84)

Sources: [test/test_alternate.py:14-72](), [test/base.py:16-21]()

## Test Infrastructure Components

### FacedancerTestCase Base Class

The `FacedancerTestCase` class provides the foundation for all Facedancer tests, handling USB host communication and device control operations.

**Core Functionality**

| Method Category | Methods | Purpose |
|-----------------|---------|---------|
| Transfer Operations | `bulk_out_transfer()`, `bulk_in_transfer()` | Execute bulk data transfers |
| Control Operations | `control_out_transfer()`, `control_in_transfer()` | Execute control transfers |
| Device Control | `set_in_transfer_length()`, `reset_device_state()` | Control test device state |
| Interface Management | `set_interface()`, `get_interface()` | Manage interface configurations |
| Data Validation | `get_last_out_transfer_data()` | Retrieve transferred data for validation |

**USB Host Setup**

The test framework establishes communication with the test device using the `usb1` library:

```python
# Device identification constants
VENDOR_ID = 0x1209
PRODUCT_ID = 0x0001
MAX_TRANSFER_LENGTH = 768
```

Sources: [test/base.py:27-153]()

## Validation Methods

### Data Integrity Validation

The testing framework employs several validation techniques to ensure data integrity across USB transfers:

```mermaid
flowchart TD
    A["Generate Test Data"] --> B["generate_data(length)"]
    B --> C["Create Sequential Byte Pattern"]
    C --> D["bytes([byte % 256 for byte in range(length)])"]
    
    D --> E["Execute Transfer"]
    E --> F["Retrieve Received Data"]
    F --> G["Validation Checks"]
    
    G --> H["Length Validation"]
    G --> I["Content Validation"]  
    G --> J["Transfer Completion Check"]
    
    H --> K["assertEqual(len(sent), len(received))"]
    I --> L["assertEqual(sent_data, received_data)"]
    J --> M["assertEqual(bytes_sent, expected_length)"]
    
    style B fill:#e8f5e8
    style G fill:#f3e5f5
    style K fill:#fff3e0
    style L fill:#fff3e0
    style M fill:#fff3e0
```

**Validation Process**

1. **Data Generation**: Create predictable test data using sequential byte patterns
2. **Transfer Execution**: Perform the USB transfer operation
3. **Data Retrieval**: Collect received data from the test device
4. **Multi-level Validation**:
   - **Length validation**: Verify correct number of bytes transferred
   - **Content validation**: Compare sent and received data byte-by-byte
   - **Completion validation**: Confirm transfer completed successfully

Sources: [test/test_transfers.py:41-64](), [test/device.py:123-125]()

### Error Handling and Reporting

The testing framework includes comprehensive error handling to provide detailed diagnostic information when tests fail:

**Failure Tracking**
- Exceptions are caught and logged with context information
- Failed test operations continue to allow comprehensive results
- Final failure counts are reported with detailed error messages

**Logging Integration**
- Debug-level logging for transfer operations
- Error-level logging for test failures
- Configurable verbosity through standard Python logging

Sources: [test/test_stress.py:60-72](), [facedancer/devices/__init__.py:28-30]()

## Running Tests

### Test Execution

Tests can be executed individually or as part of a comprehensive test suite. The framework supports standard unittest execution patterns:

**Individual Test Files**
```bash
python -m test.test_transfers
python -m test.test_stress  
python -m test.test_alternate
```

**Test Configuration**

Key configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MAX_TRANSFER_LENGTH` | 768 bytes | Maximum transfer size constraint |
| `ITERATIONS` | 100 | Number of stress test iterations |
| `DEVICE_SPEED` | `DeviceSpeed.HIGH` | USB speed for test device |

The `MAX_TRANSFER_LENGTH` is constrained by the pygreat communication backend and varies by hardware platform.

Sources: [test/base.py:22-25](), [test/test_stress.py:14](), [test/device.py:15]()

### Hardware Requirements

**Physical Setup**
- Facedancer hardware device (any supported backend)
- USB host computer for test execution
- USB connection between host and Facedancer device

**Software Requirements**
- Python unittest framework
- usb1 library for host-side USB communication
- Facedancer framework with appropriate backend support

The test framework automatically detects and uses the available Facedancer backend through the standard backend autodetection system.

Sources: [test/base.py:32-44]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [facedancer/__init__.py](facedancer/__init__.py)
- [facedancer/configuration.py](facedancer/configuration.py)
- [facedancer/descriptor.py](facedancer/descriptor.py)
- [facedancer/device.py](facedancer/device.py)
- [facedancer/endpoint.py](facedancer/endpoint.py)
- [facedancer/interface.py](facedancer/interface.py)

</details>



This page provides comprehensive documentation for all major classes, methods, and interfaces in the Facedancer USB device emulation framework. This reference covers the core device model, request handling system, descriptor framework, and backend interfaces.

For guidance on building custom USB devices, see [Development Guide](#6). For examples of working device implementations, see [Device Examples and Applications](#4).

## Core Device Classes

The Facedancer framework is built around a hierarchical device model that mirrors the USB specification. Each USB device contains configurations, which contain interfaces, which contain endpoints.

### Device Class Hierarchy

```mermaid
classDiagram
    class USBDescribable {
        +DESCRIPTOR_TYPE_NUMBER: int
        +from_binary_descriptor(data, strings)
        +handles_binary_descriptor(data)
    }
    
    class USBBaseDevice {
        +vendor_id: int
        +product_id: int
        +configurations: Dict[int, USBConfiguration]
        +backend: FacedancerUSBApp
        +connect(device_speed)
        +disconnect()
        +run()
        +emulate(*coroutines)
        +handle_request(request)
        +add_configuration(configuration)
        +get_descriptor()
    }
    
    class USBDevice {
        +handle_get_status_request(request)
        +handle_set_address_request(request)
        +handle_get_configuration_request(request)
        +handle_set_configuration_request(request)
        +handle_get_descriptor_request(request)
    }
    
    class USBConfiguration {
        +number: int
        +interfaces: Dict[tuple, USBInterface]
        +max_power: int
        +self_powered: bool
        +add_interface(interface)
        +get_endpoint(number, direction)
        +get_descriptor()
    }
    
    class USBInterface {
        +number: int
        +alternate: int
        +class_number: int
        +endpoints: Dict[int, USBEndpoint]
        +add_endpoint(endpoint)
        +get_endpoint(number, direction)
        +has_endpoint(number, direction)
        +get_descriptor()
    }
    
    class USBEndpoint {
        +number: int
        +direction: USBDirection
        +transfer_type: USBTransferType
        +max_packet_size: int
        +send(data, blocking)
        +handle_data_received(data)
        +handle_data_requested()
        +get_descriptor()
    }
    
    USBDescribable <|-- USBBaseDevice
    USBBaseDevice <|-- USBDevice
    USBDescribable <|-- USBConfiguration
    USBDescribable <|-- USBInterface
    USBDescribable <|-- USBEndpoint
    
    USBDevice "1" *-- "1..*" USBConfiguration
    USBConfiguration "1" *-- "1..*" USBInterface
    USBInterface "1" *-- "0..*" USBEndpoint
```

**Sources:** [facedancer/device.py:38-1028](), [facedancer/configuration.py:21-313](), [facedancer/interface.py:28-405](), [facedancer/endpoint.py:26-309]()

### USBBaseDevice Class

The `USBBaseDevice` class provides the foundational device functionality without any standard request handlers, allowing complete control over USB request handling.

| Field | Type | Description |
|-------|------|-------------|
| `vendor_id` | `int` | USB vendor ID (default: 0x610b) |
| `product_id` | `int` | USB product ID (default: 0x4653) |
| `device_class` | `int` | USB device class code |
| `device_subclass` | `int` | USB device subclass code |
| `manufacturer_string` | `StringRef` | Manufacturer string descriptor |
| `product_string` | `StringRef` | Product string descriptor |
| `configurations` | `Dict[int, USBConfiguration]` | Device configurations |
| `backend` | `FacedancerUSBApp` | Hardware backend interface |

**Key Methods:**
- `connect(device_speed=DeviceSpeed.FULL)` - Connect device to host
- `disconnect()` - Disconnect device from host
- `run()` - Start device emulation loop
- `emulate(*coroutines)` - Run device with concurrent coroutines
- `add_configuration(configuration)` - Add a configuration to the device
- `handle_request(request)` - Process incoming control requests

**Sources:** [facedancer/device.py:38-172]()

### USBDevice Class

The `USBDevice` class extends `USBBaseDevice` with standard USB request handlers, providing a fully USB-compliant device implementation.

**Standard Request Handlers:**
- `handle_get_status_request()` - GET_STATUS requests
- `handle_set_address_request()` - SET_ADDRESS requests  
- `handle_get_configuration_request()` - GET_CONFIGURATION requests
- `handle_set_configuration_request()` - SET_CONFIGURATION requests
- `handle_get_descriptor_request()` - GET_DESCRIPTOR requests

**Sources:** [facedancer/device.py:843-1028]()

### USBConfiguration Class

Represents a USB device configuration containing multiple interfaces.

| Field | Type | Description |
|-------|------|-------------|
| `number` | `int` | Configuration number (1-indexed) |
| `interfaces` | `Dict[tuple, USBInterface]` | Interface collection |
| `max_power` | `int` | Maximum power consumption in mA |
| `self_powered` | `bool` | Whether device is self-powered |
| `supports_remote_wakeup` | `bool` | Remote wakeup capability |

**Key Methods:**
- `add_interface(interface)` - Add interface to configuration
- `get_endpoint(number, direction)` - Locate endpoint across interfaces
- `get_descriptor()` - Generate configuration descriptor

**Sources:** [facedancer/configuration.py:21-313]()

### USBInterface Class

Represents a USB interface containing endpoints and handling interface-specific requests.

| Field | Type | Description |
|-------|------|-------------|
| `number` | `int` | Interface number |
| `alternate` | `int` | Alternate setting number |
| `class_number` | `int` | USB interface class |
| `subclass_number` | `int` | USB interface subclass |
| `protocol_number` | `int` | USB interface protocol |
| `endpoints` | `Dict[int, USBEndpoint]` | Endpoint collection |

**Key Methods:**
- `add_endpoint(endpoint)` - Add endpoint to interface
- `get_endpoint(number, direction)` - Find specific endpoint
- `has_endpoint(number, direction)` - Check endpoint existence
- `handle_set_interface_request()` - Handle alternate setting changes

**Sources:** [facedancer/interface.py:28-405]()

### USBEndpoint Class

Represents a USB endpoint for data transfer.

| Field | Type | Description |
|-------|------|-------------|
| `number` | `int` | Endpoint number (0-15) |
| `direction` | `USBDirection` | IN or OUT direction |
| `transfer_type` | `USBTransferType` | BULK, INTERRUPT, etc. |
| `max_packet_size` | `int` | Maximum packet size in bytes |
| `interval` | `int` | Polling interval (for INTERRUPT endpoints) |

**Key Methods:**
- `send(data, blocking=False)` - Send data on IN endpoint
- `handle_data_received(data)` - Process received OUT data
- `handle_data_requested()` - Handle IN data requests
- `handle_buffer_empty()` - Handle empty buffer events

**Sources:** [facedancer/endpoint.py:26-309]()

## Request Handling System

Facedancer uses a decorator-based system for handling USB control requests, allowing fine-grained control over device behavior.

### Request Handler Architecture

```mermaid
graph TD
    A["USBControlRequest"] --> B["USBRequestHandler.handle_request()"]
    B --> C{"Request Type?"}
    C -->|"STANDARD"| D["@standard_request_handler"]
    C -->|"CLASS"| E["@class_request_handler"] 
    C -->|"VENDOR"| F["@vendor_request_handler"]
    
    D --> G{"Recipient?"}
    E --> G
    F --> G
    
    G -->|"DEVICE"| H["@to_device"]
    G -->|"INTERFACE"| I["@to_this_interface"]
    G -->|"ENDPOINT"| J["@to_this_endpoint"]
    G -->|"OTHER"| K["@to_other"]
    
    H --> L["handler_method(self, request)"]
    I --> L
    J --> L
    K --> L
```

**Sources:** [facedancer/request.py:1-500](), [facedancer/device.py:450-472]()

### Request Handler Decorators

The framework provides several decorators for request handling:

**Request Type Decorators:**
- `@standard_request_handler(number, direction, recipient)` - Standard USB requests
- `@class_request_handler(number, direction, recipient)` - USB class requests  
- `@vendor_request_handler(number, direction, recipient)` - Vendor-specific requests

**Recipient Decorators:**
- `@to_device` - Device-targeted requests
- `@to_this_interface` - Interface-targeted requests
- `@to_this_endpoint` - Endpoint-targeted requests
- `@to_any_interface` - Any interface requests
- `@to_any_endpoint` - Any endpoint requests

**Sources:** [facedancer/request.py:250-400]()

### USBControlRequest Class

Represents an incoming USB control request with methods for responding.

| Method | Description |
|--------|-------------|
| `reply(data)` | Send data response to host |
| `acknowledge()` | Send acknowledgment (no data) |
| `stall()` | Stall the request (error condition) |

**Properties:**
- `type` - Request type (STANDARD, CLASS, VENDOR)
- `recipient` - Request recipient (DEVICE, INTERFACE, ENDPOINT)
- `direction` - Request direction (IN, OUT) 
- `number` - Request number/command
- `value` - wValue field
- `index` - wIndex field
- `length` - wLength field
- `data` - Request data (for OUT requests)

**Sources:** [facedancer/request.py:40-180]()

## Descriptor System

The descriptor system manages USB descriptors and string management for device identification and configuration.

### Descriptor Class Hierarchy

```mermaid
classDiagram
    class USBDescriptor {
        +raw: bytes
        +type_number: int
        +number: int
        +include_in_config: bool
        +get_identifier()
        +from_binary_descriptor(data, strings)
        +generate_code(name, indent)
    }
    
    class USBStringDescriptor {
        +DESCRIPTOR_TYPE_NUMBER: 3
        +python_string: str
        +from_string(string, index)
    }
    
    class StringRef {
        +index: int
        +string: str
        +field(**kwargs)
        +lookup(strings, index)
        +ensure(value)
    }
    
    class StringDescriptorManager {
        +descriptors: Dict[int, USBStringDescriptor]
        +indexes: Dict[str, int]
        +add_string(string, index)
        +get_index(string)
    }
    
    USBDescriptor <|-- USBStringDescriptor
    StringDescriptorManager --> USBStringDescriptor
    StringDescriptorManager --> StringRef
```

**Sources:** [facedancer/descriptor.py:49-304]()

### USBDescriptor Class

Base class for all USB descriptors, supporting both binary parsing and code generation.

**Key Methods:**
- `from_binary_descriptor(data, strings={})` - Parse binary descriptor
- `get_identifier()` - Get (type_number, number) tuple
- `generate_code(name=None, indent=0)` - Generate Python code

**Decorator Support:**
- `@include_in_config` - Include in configuration descriptor
- `@requestable(type_number, number)` - Make requestable via GET_DESCRIPTOR

**Sources:** [facedancer/descriptor.py:49-122]()

### String Management

The `StringDescriptorManager` class handles automatic string descriptor allocation and indexing.

**StringRef Class:**
- `StringRef(index=None, string=None)` - Reference to string descriptor
- `StringRef.field(string="text")` - Dataclass field factory
- `StringRef.ensure(value)` - Convert various types to StringRef

**StringDescriptorManager Methods:**
- `add_string(string, index=None)` - Add string with optional index
- `get_index(string)` - Get index for string, creating if needed

**Sources:** [facedancer/descriptor.py:154-282]()

## Backend Interface

The backend system provides hardware abstraction for different Facedancer devices.

### Backend Architecture

```mermaid
graph TB
    A["FacedancerUSBApp.autodetect()"] --> B["FacedancerApp._find_appropriate_subclass()"]
    B --> C{"Backend Detection"}
    C --> D["HydradancerHostApp"]
    C --> E["MoondancerApp"] 
    C --> F["GreatDancerApp"]
    C --> G["MAXUSBApp"]
    
    H["USBDevice"] --> I["FacedancerUSBApp"]
    I --> J["FacedancerBackend"]
    J --> D
    J --> E
    J --> F
    J --> G
    
    D --> K["Hardware Communication"]
    E --> K
    F --> K
    G --> K
```

**Sources:** [facedancer/core.py:1-200](), [facedancer/backends/__init__.py:1-50]()

### FacedancerUSBApp Class

Main interface for device-to-backend communication.

**Key Methods:**
- `autodetect()` - Automatically detect and select appropriate backend
- `connect(device, max_packet_size_ep0, device_speed)` - Connect device
- `disconnect()` - Disconnect device
- `service_irqs()` - Process hardware interrupts
- `send_on_endpoint(endpoint, data, blocking)` - Send endpoint data
- `stall_endpoint(endpoint, direction)` - Stall endpoint

**Sources:** [facedancer/core.py:50-150]()

## Types and Constants

The framework defines numerous USB protocol constants and enumerations.

### Core USB Types

| Type | Values | Description |
|------|--------|-------------|
| `USBDirection` | `IN`, `OUT` | Transfer direction |
| `USBTransferType` | `CONTROL`, `BULK`, `INTERRUPT`, `ISOCHRONOUS` | Transfer type |
| `USBRequestType` | `STANDARD`, `CLASS`, `VENDOR` | Request type |
| `USBRequestRecipient` | `DEVICE`, `INTERFACE`, `ENDPOINT`, `OTHER` | Request target |
| `DeviceSpeed` | `LOW`, `FULL`, `HIGH`, `SUPER` | USB speed |

### USB Standard Requests

The `USBStandardRequests` enumeration includes:
- `GET_STATUS = 0`
- `CLEAR_FEATURE = 1` 
- `SET_FEATURE = 3`
- `SET_ADDRESS = 5`
- `GET_DESCRIPTOR = 6`
- `SET_DESCRIPTOR = 7`
- `GET_CONFIGURATION = 8`
- `SET_CONFIGURATION = 9`
- `GET_INTERFACE = 10`
- `SET_INTERFACE = 11`

**Sources:** [facedancer/types.py:1-200]()

## Decorators and Magic

Facedancer provides several decorators for simplified device definition.

### Automatic Instantiation

```mermaid
graph LR
    A["@use_inner_classes_automatically"] --> B["Class Definition"]
    B --> C["instantiate_subordinates()"]
    C --> D["Auto-create nested classes"]
    D --> E["Populate device hierarchy"]
```

**Key Decorators:**
- `@use_inner_classes_automatically` - Enable declarative device definition
- `@use_automatically` - Auto-instantiate specific class types

**Magic Functions:**
- `instantiate_subordinates(parent, target_class)` - Create nested class instances
- `get_request_handler_methods(obj)` - Collect decorated request handlers

**Sources:** [facedancer/magic.py:1-300]()

### Declarative Device Definition

The `@use_inner_classes_automatically` decorator enables defining USB devices declaratively using nested Python classes:

```python
@use_inner_classes_automatically
class MyDevice(USBDevice):
    class MyConfiguration(USBConfiguration):
        class MyInterface(USBInterface):
            class MyEndpoint(USBEndpoint):
                number = 1
                direction = USBDirection.IN
```

This pattern automatically instantiates the nested classes and builds the device hierarchy.

**Sources:** [facedancer/magic.py:200-300](), [facedancer/device.py:162-166]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Release.make](Release.make)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This document covers the Facedancer project's documentation system, release management processes, and project structure. It provides information for contributors and maintainers about how the project is organized, documented, and released.

For information about installation and setup, see [Installation and Quick Start](#1.1). For development guidance on creating custom devices, see [Development Guide](#6).

## Documentation System

Facedancer uses Sphinx to generate comprehensive documentation with automatic API reference generation. The documentation system is configured to build both narrative documentation and auto-generated API documentation from the source code.

### Documentation Architecture

```mermaid
graph TD
    subgraph "Documentation Sources"
        A["Source RST Files"]
        B["Python Docstrings"]
        C["Example Code"]
    end
    
    subgraph "Sphinx Build System"
        D["conf.py Configuration"]
        E["sphinx.ext.autodoc"]
        F["sphinxcontrib.apidoc"]
        G["sphinx.ext.napoleon"]
        H["sphinx.ext.viewcode"]
    end
    
    subgraph "Build Process"
        I["Auto-discovery"]
        J["API Generation"]
        K["Theme Application"]
        L["Cross-reference Resolution"]
    end
    
    subgraph "Output"
        M["HTML Documentation"]
        N["API Reference"]
        O["Source Code Links"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> I
    E --> J
    F --> J
    G --> J
    H --> O
    
    I --> K
    J --> N
    K --> M
    L --> M
    
    N --> M
    O --> M
```

The documentation system automatically discovers Python modules and generates comprehensive API documentation. The `apidoc_module_dir` configuration points to the main facedancer package, while `apidoc_excluded_paths` prevents test files from being included in the generated documentation.

Sources: [docs/source/conf.py:31-44]()

### Sphinx Configuration

The documentation system is configured with several key extensions and settings:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `project` | "Facedancer" | Project name |
| `theme` | "sphinx_rtd_theme" | Read the Docs theme |
| `apidoc_module_dir` | "../../facedancer" | Source code location |
| `apidoc_separate_modules` | `True` | Generate separate module pages |
| `napoleon_google_docstring` | `True` | Google-style docstring support |

The configuration includes external link templates for easy referencing:
- `repo`: Links to GitHub repository files
- `example`: Links to example code files

Sources: [docs/source/conf.py:11-49]()

### Documentation Dependencies

The documentation build requires specific package versions to ensure consistent output:

```
setuptools
sphinx==7.2.6
sphinx_rtd_theme==2.0.0
sphinxcontrib-apidoc
readthedocs-sphinx-search==0.3.2
jinja2==3.1.5
facedancer @ git+https://github.com/greatscottgadgets/facedancer
```

The system requires the facedancer package itself to be installed for API documentation generation, which is handled by referencing the GitHub repository directly.

Sources: [docs/requirements.txt:1-10]()

## Release Management

Facedancer uses a systematic release process managed through a Makefile that handles version tagging, package building, and archive creation.

### Release Process Workflow

```mermaid
graph TD
    subgraph "Release Preparation"
        A["make prepare_release VERSION=x.y.z"]
        B["mkdir -p release-files/"]
        C["git tag -a vVERSION"]
        D["echo VERSION > VERSION"]
    end
    
    subgraph "Package Building"
        E["python setup.py sdist bdist_wheel"]
        F["mkdir -p host-packages"]
        G["Build Distribution Archives"]
    end
    
    subgraph "Archive Creation"
        H["git-archive-all"]
        I["Create .tar.xz Archive"]
        J["Create .zip Archive"]
        K["Include Host Packages"]
    end
    
    subgraph "Distribution"
        L["Push Git Tag"]
        M["Upload to PyPI"]
        N["Release Files Ready"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
    
    I --> N
    J --> N
    K --> N
    
    N --> L
    N --> M
```

The release process is initiated with the `VERSION` parameter and handles all aspects of creating a distributable release.

Sources: [Release.make:14-54]()

### Release Commands and Targets

The release system provides the following key functionality:

| Target | Command | Purpose |
|--------|---------|---------|
| `prepare_release` | `make prepare_release VERSION=x.y.z` | Complete release preparation |
| Tag Creation | `git tag -a v$(VERSION)` | Version control tagging |
| Package Build | `python setup.py sdist bdist_wheel` | Python package creation |
| Archive Creation | `git-archive-all` | Source distribution archives |

The `ARCHIVE_FLAGS` variable controls archive generation with `--extra` flags for including build artifacts and `--prefix` for proper directory structure in the archive.

Sources: [Release.make:16-46]()

## Project Structure and Licensing

Facedancer is licensed under the BSD 3-Clause License with multiple copyright holders representing the project's evolution and contributor base.

### Copyright and Licensing

The project uses a permissive BSD 3-Clause license with the following copyright holders:

- Katherine J. Temkin <k@ktemkin.com> (2019)
- Dominic Spill <dominicgs@gmail.com> (2018)  
- Travis Goodspeed <travis@radiantmachines.com> (2018)

The license permits redistribution and use in both source and binary forms with minimal restrictions, requiring only attribution and disclaimer preservation.

Sources: [LICENSE:1-28]()

### Repository Configuration

The project uses comprehensive `.gitignore` patterns to exclude build artifacts and development files:

| Pattern Category | Examples | Purpose |
|------------------|----------|---------|
| Python artifacts | `__pycache__/`, `*.pyc`, `*.egg-info/` | Compiled Python files |
| Build outputs | `build/`, `dist/`, `release-files/` | Distribution artifacts |
| Documentation | `docs/build/` | Generated documentation |
| Development tools | `.idea/`, `.venv/`, `tags` | IDE and environment files |

The configuration ensures that only source code and essential project files are tracked in version control.

Sources: [.gitignore:1-101]()

## Development Workflow

The project structure supports both development and distribution workflows through careful separation of source code, build artifacts, and documentation.

### Build Artifact Management

```mermaid
graph LR
    subgraph "Source Control"
        A["facedancer/ Source"]
        B["docs/ Documentation"]
        C["examples/ Sample Code"]
    end
    
    subgraph "Generated Content"
        D["build/ Directory"]
        E["dist/ Directory"]
        F["release-files/ Directory"]
        G["host-packages/ Directory"]
    end
    
    subgraph "Version Control Exclusion"
        H[".gitignore Rules"]
        I["Temporary Files"]
        J["Build Outputs"]
        K["IDE Configuration"]
    end
    
    A --> D
    B --> E
    C --> D
    
    D --> F
    E --> F
    
    H --> I
    H --> J
    H --> K
    
    F -.-> G
    G -.-> PyPI["PyPI Distribution"]
```

The workflow ensures clean separation between tracked source code and generated artifacts, with the release system automatically managing the creation and packaging of distribution files.

Sources: [.gitignore:64-100](), [Release.make:29-46]()