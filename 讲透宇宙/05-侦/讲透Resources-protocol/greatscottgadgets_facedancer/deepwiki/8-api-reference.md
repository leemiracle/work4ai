<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 8 API Reference · fetched 2026-11-16 -->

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

