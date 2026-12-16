<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 1 Overview · fetched 2026-11-16 -->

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

