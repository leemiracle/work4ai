<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 6 Development Guide · fetched 2026-11-16 -->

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

