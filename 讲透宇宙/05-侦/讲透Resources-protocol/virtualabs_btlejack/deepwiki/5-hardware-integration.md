<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 5 Hardware Integration · fetched 2026-11-16 -->

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.rst](README.rst)

</details>



This document provides an overview of how BTLEjack integrates with hardware devices to enable Bluetooth Low Energy (BLE) sniffing, jamming, and hijacking capabilities. It focuses on the architecture and components that facilitate communication between the host system and the hardware. For specific setup instructions, see [BBC Micro:Bit Setup and Configuration](#5.1), and for firmware installation details, see [Firmware Installation and Updates](#5.2).

## Supported Hardware

BTLEjack relies on specialized hardware to interface with BLE radio signals. The system supports the following hardware devices:

1. BBC Micro:Bit - The primary and recommended hardware platform
2. Adafruit Bluefruit LE Sniffer
3. nRF51822 Evaluation Kit

Each device runs a custom firmware that enables it to function as a BLE sniffer, jammer, or hijacker under the control of the BTLEjack host software.

Sources: [README.rst:4-5]()

## Hardware Integration Architecture

BTLEjack employs a layered architecture to manage hardware integration, with clear separation between host software components and hardware interfaces. The hardware layer manages the physical radio operations while the host software coordinates sniffing strategies and data processing.

### Hardware-Host Communication Model

```mermaid
flowchart TD
    subgraph "Host System"
        CLI["Command Line Interface"]
        Supervisor["Supervisor Classes\n(AccessAddressSniffer,\nConnectionRecovery,\nConnectionSniffer)"]
        Interface["Interface Classes\n(SingleSnifferInterface,\nMultiSnifferInterface)"]
        Link["Serial Link"]
        PktRegistry["Packet Registry"]
    end

    subgraph "Hardware Devices"
        Firmware["Custom Firmware"]
        Radio["BLE Radio"]
    end

    CLI --> Supervisor
    Supervisor --> Interface
    Interface --> Link
    Link <--> PktRegistry
    Link <--> Firmware
    Firmware --> Radio
    Radio <--> BLETraffic["BLE Traffic"]

    style CLI stroke-width:2px
    style Supervisor stroke-width:2px
    style Interface stroke-width:2px
    style Link stroke-width:2px
    style Firmware stroke-width:2px
```

The diagram illustrates how BTLEjack's host components communicate with hardware devices. Commands flow from the CLI through Supervisor classes to Interface implementations, which use the Serial Link to send commands to the firmware. The firmware controls the BLE radio to interact with BLE traffic.

Sources: [README.rst:12-15]()

## Interface Abstractions

BTLEjack implements hardware abstraction through interface classes that standardize communication with different hardware devices. This abstraction allows the system to support multiple hardware types while maintaining a consistent API.

### Interface Class Hierarchy

```mermaid
classDiagram
    class AbstractInterface {
        +reset()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +get_version()
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +connect_device()
        +get_free_interface()
        +enable_jamming()
        +enable_hijacking()
    }
    
    class Link {
        +write()
        +read()
        +wait_packet()
        +reset()
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    SingleSnifferInterface --> Link : uses
    MultiSnifferInterface --> SingleSnifferInterface : contains
```

The `AbstractInterface` provides a common API that all hardware interfaces must implement. `SingleSnifferInterface` manages a single hardware device, while `MultiSnifferInterface` coordinates multiple devices for enhanced sniffing capabilities.

Sources: [README.rst:15-16]()

## Hardware Device Management

BTLEjack can manage one or multiple hardware devices, depending on the operation requirements. Using multiple devices significantly improves capture capabilities, especially when sniffing for new connections.

### Device Detection and Configuration

BTLEjack automatically detects connected compatible devices, but also allows manual specification of devices through the `-d` option:

```
btlejack -d /dev/ttyACM0 -d /dev/ttyACM2 -s
```

This flexibility enables support for custom hardware configurations and non-standard hardware devices.

Sources: [README.rst:55-67]()

## Multi-Device Parallel Operations

When using multiple BBC Micro:Bit devices, BTLEjack distributes operations across devices to accelerate connection parameter recovery and increase the probability of capturing connection requests.

```mermaid
sequenceDiagram
    participant "Host System" as Host
    participant "Device 1 (Channel 37)" as Dev1
    participant "Device 2 (Channel 38)" as Dev2
    participant "Device 3 (Channel 39)" as Dev3
    participant "BLE Devices" as BLE

    Host->>Dev1: Configure for channel 37
    Host->>Dev2: Configure for channel 38
    Host->>Dev3: Configure for channel 39
    
    par Parallel monitoring
        Dev1->>BLE: Monitor channel 37
        Dev2->>BLE: Monitor channel 38
        Dev3->>BLE: Monitor channel 39
    end
    
    BLE-->>Dev2: Connection request detected
    Dev2-->>Host: Report connection parameters
    Host->>Dev1: Reconfigure for connection following
    Host->>Dev2: Reconfigure for connection following
    Host->>Dev3: Reconfigure for connection following
    
    par Parallel parameter recovery
        Dev1->>BLE: Recover CRCInit
        Dev2->>BLE: Recover channel map
        Dev3->>BLE: Recover hop parameters
    end
    
    Dev1-->>Host: Report CRCInit
    Dev2-->>Host: Report channel map
    Dev3-->>Host: Report hop parameters
    
    Host->>Host: Synchronize with connection
```

The diagram illustrates how BTLEjack coordinates multiple devices across different BLE advertising channels (37, 38, and 39) to capture connection requests and recover connection parameters in parallel.

Sources: [README.rst:15-16](), [README.rst:112-113]()

## Hardware Capabilities and Limitations

Different hardware devices have different capabilities and limitations when working with BTLEjack:

| Hardware | BLE 4.x Support | BLE 5.x Support | Advantages | Limitations |
|----------|----------------|-----------------|------------|-------------|
| BBC Micro:Bit | Full | 1Mbps Uncoded PHY | Easy to set up, Low cost | Limited to 1Mbps PHY for BLE 5.x |
| Adafruit Bluefruit LE | Full | 1Mbps Uncoded PHY | Dedicated sniffer hardware | Requires external SWD programmer |
| nRF51822 Eval Kit | Full | 1Mbps Uncoded PHY | Development flexibility | Requires external SWD programmer |

The current hardware implementations cannot support the two new PHYs introduced in BLE 5, limiting BTLEjack to working with the 1Mbps uncoded PHY when dealing with BLE 5 connections.

Sources: [README.rst:7](), [README.rst:321-328]()

## Hardware-Specific Operations

Certain operations in BTLEjack require specific hardware configurations or have hardware-dependent behavior:

### BLE 5.x Operations

For BLE 5.x connections, hardware limitations restrict operations to the 1Mbps uncoded PHY. The `-5` flag must be specified to indicate that a BLE 5 connection is being targeted:

```
btlejack -f 0x11223344 -5
```

The hardware then attempts to recover connection parameters using a different approach specific to BLE 5's Channel Selection Algorithm #2 (CSA #2).

Sources: [README.rst:321-328](), [README.rst:337-344]()

### Multi-Device Benefits for Connection Sniffing

Using three BBC Micro:Bit devices simultaneously provides significant advantages for monitoring all advertising channels simultaneously:

```mermaid
graph TD
    subgraph "BTLEjack Host"
        MS["MultiSnifferInterface"]
    end
    
    subgraph "Hardware Devices"
        MB1["Micro:Bit #1\n(Channel 37)"]
        MB2["Micro:Bit #2\n(Channel 38)"]
        MB3["Micro:Bit #3\n(Channel 39)"]
    end
    
    subgraph "BLE Environment"
        ADV37["Advertising\nChannel 37"]
        ADV38["Advertising\nChannel 38"]
        ADV39["Advertising\nChannel 39"]
        CONN["Connection\nEvents"]
    end
    
    MS --> MB1
    MS --> MB2
    MS --> MB3
    
    MB1 --> ADV37
    MB2 --> ADV38
    MB3 --> ADV39
    
    ADV37 --> CONN
    ADV38 --> CONN
    ADV39 --> CONN
```

This configuration maximizes the chance of capturing connection requests, as these can occur on any of the three advertising channels.

Sources: [README.rst:15-16]()

## Integration with Wireshark

BTLEjack enables live analysis of captured packets through hardware by supporting FIFO pipes to Wireshark:

```
btlejack -c any -w /tmp/blepipe
```

This integration allows real-time monitoring of BLE traffic captured by the hardware devices.

Sources: [README.rst:300-315]()

## Troubleshooting Hardware Integration

When using BTLEjack on systems like Raspberry Pi, certain configurations can interfere with hardware device detection:

```
# These configurations need to be removed if using virtual ethernet over USB
# Remove from boot/config.txt:
dtoverlay=dwc2
# Remove from boot/cmdline.txt:
modules-load=dwc2,g_ether
```

Such configurations can interfere with the USB connections to the sniffer devices.

Sources: [README.rst:317-319]()

---

