<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 5 USB Proxy and MITM · fetched 2026-11-16 -->

# USB Proxy and MITM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/facedancer_examples.rst](docs/source/facedancer_examples.rst)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/using_usb_proxy.rst](docs/source/using_usb_proxy.rst)
- [facedancer/backends/base.py](facedancer/backends/base.py)
- [facedancer/backends/moondancer.py](facedancer/backends/moondancer.py)
- [facedancer/filters/__init__.py](facedancer/filters/__init__.py)
- [facedancer/filters/base.py](facedancer/filters/base.py)
- [facedancer/filters/logging.py](facedancer/filters/logging.py)
- [facedancer/filters/standard.py](facedancer/filters/standard.py)
- [facedancer/proxy.py](facedancer/proxy.py)

</details>



This document covers the USB proxy and man-in-the-middle (MITM) functionality in Facedancer, which enables intercepting, analyzing, and modifying USB traffic between a real USB device and a target host. For information about emulating custom USB devices from scratch, see [Development Guide](#6). For ready-to-use device implementations, see [Device Examples and Applications](#4).

## Purpose and Architecture

The USB proxy system allows Facedancer to act as a transparent intermediary between a real USB device (the "proxied device") and a target host. This enables security research, protocol analysis, and traffic manipulation without modifying the target host or the real device.

### System Architecture

```mermaid
graph TB
    subgraph "Target Host"
        TH["Target Host<br/>Application"]
    end
    
    subgraph "Control Host (Facedancer)"
        FD["USBProxyDevice"]
        FL["Filter Chain"]
        LU["LibUSB1Device"]
    end
    
    subgraph "Hardware Layer"
        FB["Facedancer<br/>Hardware"]
        RD["Real USB Device<br/>(Proxied)"]
    end
    
    TH <-->|"USB Protocol"| FB
    FB <-->|"Control Interface"| FD
    FD <-->|"Filter Processing"| FL
    FL <-->|"libusb1 API"| LU
    LU <-->|"USB Protocol"| RD
    
    FB -.->|"Physical USB"| FD
    LU -.->|"Physical USB"| RD
```

Sources: [facedancer/proxy.py:1-485](), [docs/source/using_usb_proxy.rst:10-22]()

## Core Components

### USBProxyDevice Class

The `USBProxyDevice` class serves as the main proxy implementation, inheriting from `USBBaseDevice` and managing the entire proxy operation.

```mermaid
classDiagram
    class USBProxyDevice {
        +filter_list: List
        +proxied_device: LibUSB1Device
        +__init__(index, quirks, scheduler, **kwargs)
        +add_filter(filter_object, head)
        +connect()
        +handle_request(request)
        +handle_data_available(ep_num, data)
        +handle_nak(ep_num)
        +_proxy_in_control_request(request)
        +_proxy_out_control_request(request)
        +_proxy_in_transfer(endpoint)
    }
    
    class LibUSB1Device {
        +context: USBContext
        +device_handle: USBDeviceHandle
        +find(idVendor, idProduct, find_all)
        +open(device, detach)
        +controlRead(request_type, request, value, index, length)
        +controlWrite(request_type, request, value, index, data)
        +read(endpoint_number, length, timeout)
        +write(endpoint_number, data, timeout)
        +device_speed()
    }
    
    class USBProxyFilter {
        <<abstract>>
        +filter_control_in_setup(request, stalled)
        +filter_control_in(request, data, stalled)
        +filter_control_out(request, data)
        +filter_in_token(ep_num)
        +filter_in(ep_num, data)
        +filter_out(ep_num, data)
    }
    
    USBProxyDevice --> LibUSB1Device : uses
    USBProxyDevice --> USBProxyFilter : contains list of
```

Sources: [facedancer/proxy.py:21-327](), [facedancer/proxy.py:329-460](), [facedancer/filters/base.py:6-139]()

### Key Proxy Methods

| Method | Purpose | Direction |
|--------|---------|-----------|
| `_proxy_in_control_request()` | Handles control requests from target to device | Target → Device |
| `_proxy_out_control_request()` | Handles control requests with data to device | Target → Device |
| `_proxy_in_transfer()` | Handles bulk/interrupt IN transfers | Device → Target |
| `handle_data_available()` | Handles bulk/interrupt OUT transfers | Target → Device |

Sources: [facedancer/proxy.py:206-253](), [facedancer/proxy.py:255-287](), [facedancer/proxy.py:289-326](), [facedancer/proxy.py:157-179]()

## Filter System

The proxy uses a filter chain architecture where each filter can intercept, modify, or block USB traffic. Filters are processed in order and can transform requests and data at multiple stages.

### Standard Filters

```mermaid
graph LR
    subgraph "Standard Filter Types"
        SF["USBProxySetupFilters<br/>Configuration Management"]
        LF["USBProxyPrettyPrintFilter<br/>Traffic Logging"]
        CF["Custom Filters<br/>User-Defined Logic"]
    end
    
    subgraph "Filter Chain Processing"
        CR["Control Request"] --> SF
        SF --> LF
        LF --> CF
        CF --> RD["Real Device"]
        
        RD --> CF2["Custom Filters"]
        CF2 --> LF2["Logging Filter"]
        LF2 --> SF2["Setup Filter"]
        SF2 --> TR["Target Response"]
    end
```

Sources: [facedancer/filters/standard.py:14-107](), [facedancer/filters/logging.py:12-117]()

### USBProxySetupFilters

The `USBProxySetupFilters` class handles essential USB configuration requests:

- **SET_ADDRESS**: Manages device addressing
- **SET_CONFIGURATION**: Applies device configurations
- **SET_INTERFACE**: Handles interface alternate settings
- **GET_DESCRIPTOR**: Captures and stores device descriptors

Sources: [facedancer/filters/standard.py:14-107]()

### Filter Methods by Transfer Type

| Transfer Type | Setup Stage | Data Stage | Status/Error Handling |
|---------------|-------------|------------|----------------------|
| Control IN | `filter_control_in_setup()` | `filter_control_in()` | N/A |
| Control OUT | N/A | `filter_control_out()` | `handle_out_request_stall()` |
| Bulk/Interrupt IN | `filter_in_token()` | `filter_in()` | N/A |
| Bulk/Interrupt OUT | N/A | `filter_out()` | `handle_out_stall()` |

Sources: [facedancer/filters/base.py:11-139]()

## Traffic Flow

### Control Request Flow

The following diagram shows how control requests flow through the proxy system:

```mermaid
sequenceDiagram
    participant TH as "Target Host"
    participant PD as "USBProxyDevice"
    participant FC as "Filter Chain"
    participant LD as "LibUSB1Device"
    participant RD as "Real Device"
    
    Note over TH,RD: Control IN Request Flow
    
    TH->>PD: Control Request (SETUP)
    PD->>FC: filter_control_in_setup()
    FC-->>PD: Modified request or stall
    
    alt Request not stalled/filtered
        PD->>LD: controlRead()
        LD->>RD: USB Control Transfer
        RD-->>LD: Response data
        LD-->>PD: Response data
        PD->>FC: filter_control_in()
        FC-->>PD: Modified data or stall
        PD->>TH: Response (or stall)
    else Request stalled
        PD->>TH: STALL
    end
```

Sources: [facedancer/proxy.py:206-253](), [facedancer/proxy.py:138-147]()

### Data Transfer Flow

```mermaid
sequenceDiagram
    participant TH as "Target Host"
    participant PD as "USBProxyDevice"
    participant FC as "Filter Chain"
    participant LD as "LibUSB1Device"
    participant RD as "Real Device"
    
    Note over TH,RD: Bulk/Interrupt Transfer Flow
    
    alt OUT Transfer (Host to Device)
        TH->>PD: Data packet
        PD->>FC: filter_out()
        FC-->>PD: Modified data
        PD->>LD: write()
        LD->>RD: USB transfer
    else IN Transfer (Device to Host)
        PD->>FC: filter_in_token()
        FC-->>PD: Modified endpoint
        PD->>LD: read()
        LD->>RD: USB transfer
        RD-->>LD: Data
        LD-->>PD: Data
        PD->>FC: filter_in()
        FC-->>PD: Modified data
        PD->>TH: Data packet
    end
```

Sources: [facedancer/proxy.py:157-179](), [facedancer/proxy.py:181-199](), [facedancer/proxy.py:289-326]()

## LibUSB1Device Backend

The `LibUSB1Device` class provides the interface to the real USB device using the libusb1 library:

### Device Management

| Method | Purpose |
|--------|---------|
| `find()` | Locates devices by vendor/product ID |
| `open()` | Opens device handle and claims interfaces |
| `device_speed()` | Returns device speed capability |

### Transfer Methods

| Method | Transfer Type | Direction |
|--------|---------------|-----------|
| `controlRead()` | Control | Device → Host |
| `controlWrite()` | Control | Host → Device |
| `read()` | Bulk/Interrupt | Device → Host |
| `write()` | Bulk/Interrupt | Host → Device |

Sources: [facedancer/proxy.py:329-460]()

## Usage Patterns

### Basic Proxy Setup

```python
# Create proxy for specific device
device = USBProxyDevice(idVendor=0x1234, idProduct=0x5678)

# Add essential filters
device.add_filter(USBProxySetupFilters(device, verbose=2))
device.add_filter(USBProxyPrettyPrintFilter(verbose=5))
```

### Custom Filter Implementation

Custom filters inherit from `USBProxyFilter` and override specific methods:

```python
class CustomFilter(USBProxyFilter):
    def filter_in(self, ep_num, data):
        # Modify incoming data
        return ep_num, modified_data
    
    def filter_control_out(self, request, data):
        # Intercept control requests
        return request, data
```

Sources: [facedancer/proxy.py:461-485](), [docs/source/using_usb_proxy.rst:50-84]()

---

