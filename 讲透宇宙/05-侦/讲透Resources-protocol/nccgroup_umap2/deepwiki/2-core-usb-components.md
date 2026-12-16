<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 2 Core USB Components · fetched 2026-11-16 -->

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

