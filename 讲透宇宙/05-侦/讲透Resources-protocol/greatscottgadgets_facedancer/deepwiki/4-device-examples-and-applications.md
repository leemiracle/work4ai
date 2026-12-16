<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 4 Device Examples and Applications · fetched 2026-11-16 -->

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

