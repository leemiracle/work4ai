<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 3 Device Abstraction Layer · fetched 2026-11-16 -->

# Device Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/dev/BackendHandler.py](src/urh/dev/BackendHandler.py)
- [src/urh/dev/VirtualDevice.py](src/urh/dev/VirtualDevice.py)
- [src/urh/dev/config.py](src/urh/dev/config.py)
- [src/urh/dev/native/Device.py](src/urh/dev/native/Device.py)
- [src/urh/dev/native/HackRF.py](src/urh/dev/native/HackRF.py)
- [src/urh/dev/native/RTLSDR.py](src/urh/dev/native/RTLSDR.py)
- [src/urh/dev/native/RTLSDRTCP.py](src/urh/dev/native/RTLSDRTCP.py)
- [src/urh/ui/ui_options.py](src/urh/ui/ui_options.py)

</details>



The Device Abstraction Layer (DAL) in Universal Radio Hacker (URH) provides a unified interface for communicating with different Software Defined Radio (SDR) hardware. This layer enables URH to support multiple SDR devices with varying capabilities through a consistent API, allowing users to switch between devices seamlessly. For information about specific supported devices, see [Supported SDR Devices](#3.1).

## Architecture Overview

The DAL uses a layered design pattern to abstract device-specific implementations from the application logic. This design allows for adding new device support without modifying the core application.

### DAL Architecture Diagram

```mermaid
classDiagram
    class "BackendHandler" {
        +get_backends()
        +set_selected_backend()
        +DEVICE_NAMES
        -device_backends
    }
    
    class "BackendContainer" {
        +name
        +avail_backends
        +selected_backend
        +is_enabled
        +supports_rx
        +supports_tx
    }
    
    class "VirtualDevice" {
        +Mode enum
        +backend
        +name
        +start()
        +stop()
        +samples_to_send
        +frequency
        +sample_rate
        +gain
    }
    
    class "Device" {
        +Command enum
        +setup_device()
        +shutdown_device()
        +device_receive()
        +device_send()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class "HackRF" {
        +DEVICE_LIB
        +get_device_list()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class "RTLSDR" {
        +DEVICE_LIB
        +get_device_list()
        +bytes_to_iq()
    }
    
    class "NetworkSDRInterfacePlugin" {
        +start_tcp_server_for_receiving()
        +stop_tcp_server()
        +send_raw_data()
    }
    
    BackendHandler "1" -- "many" BackendContainer: contains
    BackendContainer -- "1" VirtualDevice: configures
    VirtualDevice -- "1" Device: native backend
    VirtualDevice -- "1" NetworkSDRInterfacePlugin: network backend
    Device <|-- HackRF: extends
    Device <|-- RTLSDR: extends
    Device <|-- "Other Devices...": extends
```

Sources: [src/urh/dev/BackendHandler.py:83-357](), [src/urh/dev/VirtualDevice.py:22-908](), [src/urh/dev/native/Device.py:22-770]()

## Core Components

### Device Class

The `Device` class is the foundation of the native backend implementation. It defines the interface that all SDR device implementations must adhere to.

```mermaid
classDiagram
    class "Device" {
        +DATA_TYPE: np.float32
        +DEVICE_LIB: None
        +Command enum
        +setup_device(ctrl_connection, device_identifier)
        +shutdown_device(ctrl_connection, is_tx)
        +device_receive(data_connection, ctrl_connection, dev_parameters)
        +device_send(ctrl_connection, send_config, dev_parameters)
        +bytes_to_iq(buffer)
        +iq_to_bytes(complex_samples)
        -frequency
        -sample_rate
        -bandwidth
        -gain
        -if_gain
        -baseband_gain
    }
    
    class "Command" {
        STOP
        SET_FREQUENCY
        SET_SAMPLE_RATE
        SET_BANDWIDTH
        SET_RF_GAIN
        SET_IF_GAIN
        SET_BB_GAIN
        SET_DIRECT_SAMPLING_MODE
        SET_FREQUENCY_CORRECTION
        SET_CHANNEL_INDEX
        SET_ANTENNA_INDEX
        SET_BIAS_TEE_ENABLED
    }
    
    Device -- Command: contains
```

Key features of the `Device` class:

- **Standardized Command Interface**: Defines a set of standard commands for device control
- **Device Parameters**: Manages common device parameters like frequency, sample rate, and gain
- **Data Handling**: Provides methods to convert between IQ samples and byte data
- **Multiprocessing Support**: Implements process-based communication for sending/receiving data

Sources: [src/urh/dev/native/Device.py:22-103](), [src/urh/dev/native/Device.py:152-266]()

### VirtualDevice Class

The `VirtualDevice` class acts as a wrapper around different backend implementations, providing a unified interface for the application:

```mermaid
classDiagram
    class "VirtualDevice" {
        +Mode enum
        +name: str
        +mode: Mode
        +backend: Backends
        +frequency
        +sample_rate
        +bandwidth
        +gain
        +start()
        +stop(msg)
        +data
    }
    
    class "Mode" {
        receive
        send
        spectrum
    }
    
    class "Backends" {
        none
        native
        grc
        network
    }
    
    VirtualDevice -- Mode: uses
    VirtualDevice -- Backends: uses
```

The `VirtualDevice` handles:

- **Backend Selection**: Transparently manages different backend types
- **Device Configuration**: Provides uniform access to device parameters
- **Operation Modes**: Supports receive, send, and spectrum analysis modes
- **Signal Handling**: Emits signals for device events (started, stopped, errors)

Sources: [src/urh/dev/VirtualDevice.py:16-19](), [src/urh/dev/VirtualDevice.py:22-142](), [src/urh/dev/BackendHandler.py:10-14]()

### Backend Management System

The backend management system is responsible for discovering and configuring available device backends:

```mermaid
classDiagram
    class "BackendHandler" {
        +DEVICE_NAMES
        +gnuradio_is_installed: bool
        +device_backends: dict
        +get_backends()
        +set_gnuradio_installed_status()
        +num_native_backends
    }
    
    class "BackendContainer" {
        +name: str
        +avail_backends: set
        +selected_backend: Backends
        +is_enabled: bool
        +supports_rx: bool
        +supports_tx: bool
        +set_selected_backend()
        +set_enabled()
    }
    
    BackendHandler "1" -- "many" BackendContainer: contains
```

Key aspects of the backend management:

- **Device Discovery**: Identifies available device types and their capabilities
- **Backend Selection**: Allows choosing between native, GNU Radio, or network backends
- **Capability Tracking**: Maintains information about which devices support sending/receiving

Sources: [src/urh/dev/BackendHandler.py:17-80](), [src/urh/dev/BackendHandler.py:83-357]()

## Backend Types

URH supports three types of backends for communicating with SDR hardware:

| Backend Type | Description | Use Case |
|--------------|-------------|----------|
| Native | Direct communication with device through native libraries | Maximum performance, low latency |
| GNU Radio | Uses GNU Radio framework for device interaction | Extended signal processing capabilities |
| Network | Remote access to SDR devices over network | Remote devices, distributed setups |

### Native Backend

The native backend directly communicates with SDR hardware through device-specific libraries. It provides:

- Lower latency compared to GNU Radio
- Direct access to device-specific features
- Implementation through device-specific subclasses (HackRF, RTL-SDR, etc.)

Sources: [src/urh/dev/native/Device.py:22-770](), [src/urh/dev/native/HackRF.py:1-139]()

### GNU Radio Backend

The GNU Radio backend leverages the GNU Radio signal processing framework for device communication:

- More signal processing capabilities
- Support for devices without native implementations
- Python-based scripting interface

Sources: [src/urh/dev/VirtualDevice.py:91-136]()

### Network Backend

The network backend enables remote access to SDR devices:

- TCP/IP-based communication with remote devices
- Support for distributed setups
- Implementation through NetworkSDRInterfacePlugin

Sources: [src/urh/dev/VirtualDevice.py:280-288]()

## Device Selection and Configuration Flow

The following diagram illustrates how URH selects and configures devices:

```mermaid
sequenceDiagram
    participant "UI" as UI
    participant "VirtualDevice" as VD
    participant "BackendHandler" as BH
    participant "Device Implementation" as DI
    
    UI->>BH: get_backends()
    BH->>BH: discover available devices
    BH->>UI: return device_backends
    UI->>UI: user selects device
    UI->>VD: create(name, mode, freq, sample_rate, ...)
    VD->>BH: query backend for device name
    BH->>VD: return selected_backend
    
    alt native backend
        VD->>DI: instantiate specific device class
        DI->>VD: return device instance
    else GNU Radio backend
        VD->>VD: create appropriate GR thread
    else network backend
        VD->>VD: create NetworkSDRInterfacePlugin
    end
    
    UI->>VD: configure(frequency, sample_rate, bandwidth, gain)
    VD->>DI: set parameters
    UI->>VD: start()
    
    alt receive mode
        VD->>DI: start_rx_mode()
        DI->>DI: create receive process
    else send mode
        VD->>DI: start_tx_mode(samples)
        DI->>DI: create transmit process
    end
```

Sources: [src/urh/dev/VirtualDevice.py:40-293](), [src/urh/dev/native/Device.py:665-732]()

## Data Flow Through the Device Abstraction Layer

The following diagram shows how data flows from SDR hardware through the abstraction layer:

```mermaid
flowchart TD
    subgraph "Hardware"
        SDR["SDR Device"]
    end
    
    subgraph "Device Implementation"
        NativeDevice["Device Subclass\n(e.g., HackRF, RTLSDR)"]
        IQConversion["bytes_to_iq() / iq_to_bytes()"]
    end
    
    subgraph "Abstraction Layer"
        VirtualDevice["VirtualDevice"]
        Backend["Backend\n(Native/GNU Radio/Network)"]
    end
    
    subgraph "Application"
        SignalProcessing["Signal Processing"]
        UI["User Interface"]
    end
    
    SDR <--> NativeDevice
    NativeDevice <--> IQConversion
    IQConversion <--> Backend
    Backend <--> VirtualDevice
    VirtualDevice <--> SignalProcessing
    SignalProcessing <--> UI
```

Key data flow aspects:

1. **Receiving Data**:
   - SDR hardware provides raw samples
   - Device implementation converts bytes to IQ samples
   - VirtualDevice presents unified data to application

2. **Sending Data**:
   - Application provides IQ samples for transmission
   - VirtualDevice routes to appropriate backend
   - Device implementation converts IQ samples to bytes
   - Bytes are sent to SDR hardware

Sources: [src/urh/dev/native/Device.py:152-203](), [src/urh/dev/native/Device.py:764-770]()

## Device Communication Architecture

The DAL uses a multiprocessing architecture to ensure stable device communication:

```mermaid
flowchart TD
    subgraph "Main Process"
        App["Application Logic"]
        VDevice["VirtualDevice"]
        Parent_Ctrl["Parent Control Connection"]
        Parent_Data["Parent Data Connection"]
    end
    
    subgraph "Device Process"
        DeviceFunc["device_receive() or device_send()"]
        Child_Ctrl["Child Control Connection"]
        Child_Data["Child Data Connection"]
        NativeLib["Native Device Library"]
    end
    
    App <--> VDevice
    VDevice <--> Parent_Ctrl
    VDevice <--> Parent_Data
    
    Parent_Ctrl <--> Child_Ctrl
    Parent_Data <--> Child_Data
    
    Child_Ctrl <--> DeviceFunc
    Child_Data <--> DeviceFunc
    DeviceFunc <--> NativeLib
    
    NativeLib <--> SDR["SDR Hardware"]
```

Key components:

- **Control Connection**: Bidirectional pipe for commands and status messages
- **Data Connection**: Unidirectional pipe for sample data
- **Separate Process**: Isolates device communication from the main application
- **Command Handling**: Processes commands like frequency changes, gain adjustments, etc.

Sources: [src/urh/dev/native/Device.py:152-203](), [src/urh/dev/native/Device.py:204-266]()

## Implementing Device Support

Each device implementation inherits from the base `Device` class and must implement:

1. **Required Methods**:
   - `setup_device()`: Initialize the device
   - `shutdown_device()`: Close the device
   - `bytes_to_iq()`: Convert device data to IQ samples
   - `iq_to_bytes()`: Convert IQ samples to device data format

2. **Optional Methods** depending on synchronous/asynchronous operation:
   - For synchronous devices: `prepare_sync_receive()`, `receive_sync()`, etc.
   - For asynchronous devices: `enter_async_receive_mode()`, etc.

Example implementation pattern from HackRF:

```python
class HackRF(Device):
    DEVICE_LIB = hackrf  # Native library
    ASYNCHRONOUS = True  # Operates asynchronously
    
    @classmethod
    def setup_device(cls, ctrl_connection, device_identifier):
        # Initialize the device
        
    @classmethod
    def enter_async_receive_mode(cls, data_connection, ctrl_connection):
        # Start asynchronous receiving
        
    @staticmethod
    def bytes_to_iq(buffer):
        # Convert device-specific bytes to IQ samples
```

Sources: [src/urh/dev/native/HackRF.py:11-139](), [src/urh/dev/native/RTLSDR.py:12-115]()

## Device Configuration

The DAL supports a wide range of device parameters, standardized across all devices:

| Parameter | Description | Command |
|-----------|-------------|---------|
| Frequency | Center frequency in Hz | SET_FREQUENCY |
| Sample Rate | Samples per second | SET_SAMPLE_RATE |
| Bandwidth | Filter bandwidth | SET_BANDWIDTH |
| RF Gain | Radio frequency gain | SET_RF_GAIN |
| IF Gain | Intermediate frequency gain | SET_IF_GAIN |
| Baseband Gain | Baseband gain | SET_BB_GAIN |
| Direct Sampling | Direct sampling mode | SET_DIRECT_SAMPLING_MODE |
| Frequency Correction | PPM correction | SET_FREQUENCY_CORRECTION |
| Bias Tee | Bias tee power | SET_BIAS_TEE_ENABLED |

Default parameters are defined in the config module:

Sources: [src/urh/dev/config.py:8-16](), [src/urh/dev/native/Device.py:30-43]()

## Conclusion

The Device Abstraction Layer in URH provides a flexible, extensible framework for interacting with diverse SDR hardware. Its layered architecture isolates device-specific implementation details from the application logic, enabling:

1. **Unified Interface**: Consistent API regardless of underlying hardware
2. **Multiple Backends**: Support for native, GNU Radio, and network communication
3. **Extensibility**: Easy addition of new device types
4. **Robust Operation**: Process isolation for stable device communication

This architecture allows URH to support a wide range of SDR devices while maintaining a consistent user experience across all hardware platforms.

---

