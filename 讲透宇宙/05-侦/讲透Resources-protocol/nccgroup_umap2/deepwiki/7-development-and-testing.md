<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 7 Development and Testing · fetched 2026-11-16 -->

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

