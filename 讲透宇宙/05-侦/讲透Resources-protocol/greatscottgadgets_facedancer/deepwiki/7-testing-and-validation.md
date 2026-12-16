<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 7 Testing and Validation · fetched 2026-11-16 -->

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

