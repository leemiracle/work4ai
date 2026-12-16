<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 3 Hardware Backends · fetched 2026-11-16 -->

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

