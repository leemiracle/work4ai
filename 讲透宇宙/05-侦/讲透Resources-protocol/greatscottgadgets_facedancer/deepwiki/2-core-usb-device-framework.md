<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 2 Core USB Device Framework · fetched 2026-11-16 -->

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

