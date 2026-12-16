<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 4 Physical Layer Implementations · fetched 2026-11-16 -->

# Physical Layer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [umap2/phy/facedancer/max342x_phy.py](umap2/phy/facedancer/max342x_phy.py)
- [umap2/phy/gadgetfs/gadgetfs_phy.py](umap2/phy/gadgetfs/gadgetfs_phy.py)
- [umap2/phy/raspdancer/__init__.py](umap2/phy/raspdancer/__init__.py)
- [umap2/phy/raspdancer/raspdancer.py](umap2/phy/raspdancer/raspdancer.py)
- [umap2/phy/raspdancer/raspdancer_phy.py](umap2/phy/raspdancer/raspdancer_phy.py)

</details>



The Physical Layer (PHY) in Umap2 provides the hardware interface between the emulated USB device and the actual USB host. This page documents the available physical layer implementations, their architecture, and how they interact with the Umap2 system. For information about specific device implementations that utilize these PHY layers, see [Device Implementations](#3).

## Overview

In Umap2, the physical layer sits between the emulated USB device logic and the actual USB host hardware. It translates the software-defined USB device characteristics into physical signals that can be understood by a real USB host, and vice versa. Umap2 supports three different physical layer implementations, each designed for different hardware platforms:

```mermaid
graph TD
    A["Umap2 Application"] --> B["USB Device Emulation"]
    B --> C["Physical Layer Interface"]
    C --> D1["Facedancer PHY"]
    C --> D2["Raspdancer PHY"]
    C --> D3["GadgetFS PHY"]
    D1 --> E1["MAX342x Chip via Serial"]
    D2 --> E2["MAX342x Chip via SPI"]
    D3 --> E3["Linux GadgetFS Driver"]
    E1 --> F["USB Host"]
    E2 --> F
    E3 --> F
```

Sources: [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py]()

## PHY Interface Architecture

All physical layer implementations in Umap2 inherit from the common `PhyInterface` abstract class, which defines the basic operations that any PHY must support.

```mermaid
classDiagram
    class PhyInterface {
        +connect(device)
        +disconnect()
        +run()
        +send_on_endpoint(ep_num, data)
        +stall_ep0()
        +ack_status_stage()
    }
    PhyInterface <|-- Max342xPhy
    PhyInterface <|-- RaspdancerPhy
    PhyInterface <|-- GadgetFsPhy
    
    class Max342xPhy {
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +service_irqs()
    }
    
    class RaspdancerPhy {
        +read_register(reg_num, ack)
        +write_register(reg_num, value, ack)
        +read_bytes(reg, n)
        +write_bytes(reg, data)
        +service_irqs()
    }
    
    class GadgetFsPhy {
        +_handle_ep0()
        +_setup_endpoints()
        +_open_endpoint_fd(ep)
    }
```

Sources: [umap2/phy/iphy.py](), [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py]()

## PHY Implementation Comparison

| Feature | Facedancer | Raspdancer | GadgetFS |
|---------|-----------|------------|----------|
| Hardware | Facedancer board with MAX342x | Raspberry Pi with MAX342x | Linux system with USB gadget support |
| Connection | Serial | SPI | File system |
| Performance | Moderate | High | High |
| Implementation Complexity | Low | Medium | High |
| Dependencies | Serial port | SPI, GPIO | Linux GadgetFS driver |
| OS Support | Any with serial port | Raspberry Pi | Linux |
| Kernel Requirements | None | None | >= v4.8 (or patched) |

Sources: [README.rst:74-91](), [umap2/phy/facedancer/max342x_phy.py](), [umap2/phy/raspdancer/raspdancer_phy.py](), [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

## Facedancer PHY Implementation

The Facedancer PHY is the most commonly used physical layer in Umap2. It uses the MAX342x chip to communicate with the USB host via a serial port.

### Architecture

The Facedancer PHY implementation consists of two main components:
- `Facedancer` class: Handles the serial communication with the physical Facedancer board
- `Max342xPhy` class: Implements the PHY interface and controls the MAX342x chip

```mermaid
sequenceDiagram
    participant App as "Umap2 Application"
    participant PHY as "Max342xPhy"
    participant FD as "Facedancer"
    participant Host as "USB Host"
    
    App->>PHY: connect(device)
    PHY->>FD: writecmd(write_register_cmd)
    FD->>Host: USB Connect Signal
    Host->>FD: Setup Request
    FD->>PHY: IRQ (SETUP_DATA_AVAIL)
    PHY->>App: signal_setup_packet_received()
    App->>PHY: send_on_endpoint(0, data)
    PHY->>FD: writecmd(write_bytes_cmd)
    FD->>Host: Response Data
```

Sources: [umap2/phy/facedancer/max342x_phy.py:63-240]()

### MAX342x Registers

The MAX342x chip used by both Facedancer and Raspdancer has several registers that control USB communication:

| Register Name | Value | Description |
|--------------|-------|-------------|
| `ep0_fifo` | 0x00 | Endpoint 0 FIFO buffer |
| `ep1_out_fifo` | 0x01 | Endpoint 1 OUT FIFO buffer |
| `ep2_in_fifo` | 0x02 | Endpoint 2 IN FIFO buffer |
| `ep3_in_fifo` | 0x03 | Endpoint 3 IN FIFO buffer |
| `setup_data_fifo` | 0x04 | Setup data FIFO buffer |
| `endpoint_irq` | 0x0b | Endpoint interrupt register |
| `usb_control` | 0x0f | USB control register |
| `pin_control` | 0x11 | Pin control register |

Sources: [umap2/phy/facedancer/max342x_phy.py:13-38]()

## Raspdancer PHY Implementation

The Raspdancer PHY is designed for use with Raspberry Pi devices. It also uses the MAX342x chip but communicates with it via SPI instead of serial.

### Architecture

The implementation is very similar to the Facedancer PHY, with the main difference being the communication method (SPI instead of serial):

- `Raspdancer` class: Handles the SPI communication with the MAX342x chip
- `RaspdancerPhy` class: Implements the PHY interface and controls the chip

### Hardware Requirements

To use the Raspdancer PHY, you need:
- A Raspberry Pi
- The SPI-Py and GPIO Python libraries
- A properly connected MAX342x chip

```mermaid
graph TD
    A["RaspdancerPhy"] --> B["Raspdancer"]
    B --> C["SPI Communication"]
    B --> D["GPIO Control"]
    C --> E["MAX342x Chip"]
    D --> E
    E --> F["USB Host"]
```

Sources: [README.rst:210-213](), [umap2/phy/raspdancer/raspdancer.py:1-35](), [umap2/phy/raspdancer/raspdancer_phy.py:64-215]()

## GadgetFS PHY Implementation

The GadgetFS PHY uses the Linux GadgetFS driver to communicate with the USB host. This allows systems with USB hardware (like BeagleBone Black or Raspberry Pi Zero W) to directly emulate USB devices without additional hardware.

### Architecture

```mermaid
graph TD
    A["GadgetFsPhy"] --> B["Control File"]
    A --> C["Endpoint Files"]
    B --> D["Linux GadgetFS Driver"]
    C --> D
    C --> E1["InEpThread"]
    C --> E2["OutEpThread"]
    D --> F["USB Host"]
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:86-338]()

### Endpoint Threading Model

GadgetFS PHY uses separate threads for each endpoint to handle communication with the USB host. This is necessary because the endpoint files are blocking and don't support non-blocking I/O operations.

```mermaid
classDiagram
    class EndpointThread {
        +run()
        +io_op()
        +stop_evt
    }
    EndpointThread <|-- InEpThread
    EndpointThread <|-- OutEpThread
    
    class InEpThread {
        +queue
        +send(data)
        +handling_write()
        +io_op()
    }
    
    class OutEpThread {
        +read_size
        +io_op()
    }
```

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:341-401]()

### GadgetFS Requirements and Limitations

- Requires Linux kernel v4.8 or newer for proper functionality without patching
- Prior versions require a patched GadgetFS module
- Even with v4.8+, GadgetFS caches descriptors, which can limit fuzzing capabilities
- Supported platforms:
  - BeagleBone Black (Linux kernel 4.4.9+ with patched gadgetfs driver)
  - Raspberry Pi Zero W (Linux kernel 4.12.0-rc3+ without patches)
  - Other devices may work with Linux kernel 4.12.0-rc3+

Sources: [README.rst:73-91](), [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

## Common PHY Operations

All PHY implementations provide these essential operations:

| Operation | Description |
|-----------|-------------|
| `connect(device)` | Connects to a USB device and initiates physical connection to the host |
| `disconnect()` | Disconnects from the USB host |
| `run()` | Runs the main communication loop to handle host requests |
| `send_on_endpoint(ep_num, data)` | Sends data on a specific endpoint |
| `stall_ep0()` | Stalls endpoint 0 to indicate an error condition |
| `ack_status_stage()` | Acknowledges the status stage of a control transfer |

Sources: [umap2/phy/iphy.py](), [umap2/phy/facedancer/max342x_phy.py:121-176](), [umap2/phy/raspdancer/raspdancer_phy.py:103-167](), [umap2/phy/gadgetfs/gadgetfs_phy.py:143-338]()

## Troubleshooting PHY Issues

### Facedancer Issues

Common issues with the Facedancer PHY include:

1. **Outdated Firmware**: If you see errors like "struct.error: unpack requires a string argument of length 4", try updating the Facedancer firmware.
2. **Bad Driver State**: If unexpected data was sent to the Facedancer, it might lose synchronization. Remove and re-insert the USB cables on both sides of the Facedancer.
3. **Faulty USB Connection**: Sometimes the link quality is insufficient. Replace the USB cable and try a different USB port/hub.
4. **Faulty Hardware**: For hand-assembled Facedancer boards, check for loose connections or shorts.

Sources: [docs/troubleshooting.rst:1-35]()

### GadgetFS Issues

1. **Kernel Version**: Before kernel v4.8, a patched GadgetFS module is required.
2. **Descriptor Caching**: GadgetFS caches descriptors, limiting enumeration fuzzing capabilities unless using a patched kernel module.

Sources: [umap2/phy/gadgetfs/gadgetfs_phy.py:1-23]()

---

