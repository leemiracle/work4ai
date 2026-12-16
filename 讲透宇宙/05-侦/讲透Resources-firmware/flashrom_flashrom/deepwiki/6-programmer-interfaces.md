<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 6 Programmer Interfaces · fetched 2026-11-16 -->

# Programmer Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitbang_spi.c](bitbang_spi.c)
- [buspirate_spi.c](buspirate_spi.c)
- [dediprog.c](dediprog.c)
- [digilent_spi.c](digilent_spi.c)
- [dummyflasher.c](dummyflasher.c)
- [ft2232_spi.c](ft2232_spi.c)
- [jlink_spi.c](jlink_spi.c)
- [linux_spi.c](linux_spi.c)
- [mstarddc_spi.c](mstarddc_spi.c)
- [ni845x_spi.c](ni845x_spi.c)
- [pickit2_spi.c](pickit2_spi.c)
- [raiden_debug_spi.c](raiden_debug_spi.c)
- [realtek_mst_i2c_spi.c](realtek_mst_i2c_spi.c)
- [serial.c](serial.c)
- [serprog.c](serprog.c)
- [tests/dediprog.c](tests/dediprog.c)
- [tests/io_mock.c](tests/io_mock.c)
- [tests/linux_spi.c](tests/linux_spi.c)
- [tests/mediatek_i2c_spi.c](tests/mediatek_i2c_spi.c)
- [tests/nicrealtek.c](tests/nicrealtek.c)
- [tests/parade_lspcon.c](tests/parade_lspcon.c)
- [tests/realtek_mst_i2c_spi.c](tests/realtek_mst_i2c_spi.c)
- [usbblaster_spi.c](usbblaster_spi.c)

</details>



This page documents the programmer interfaces in the flashrom project. Programmer interfaces are the hardware-level abstraction layer that allows flashrom to communicate with SPI flash chips using various hardware devices and protocols. This document explains the architecture, implementation, and usage of these interfaces.

For information about specific flash chip operations, see [Flash Chip Database and Operations](#2). For details on how to use the command-line interface with different programmers, see [Command-Line Interface](#7).

## Architecture Overview

Programmer interfaces bridge the flashrom core functionality with the physical flash chips. Each programmer implements specific protocols to communicate with the flash hardware through different bus types.

```mermaid
classDiagram
    class "programmer_entry" {
        +name: string
        +type: enum
        +devs: struct
        +init(): int
    }
    
    class "spi_master" {
        +features: unsigned int
        +max_data_read: size_t
        +max_data_write: size_t
        +command(): int
        +read(): int
        +write_256(): int
        +shutdown(): int
    }
    
    class "opaque_master" {
        +probe(): int
        +read(): int
        +write(): int
        +erase(): int
    }
    
    class "Dummy_Flasher" {
        +implements all masters
    }
    
    class "Dediprog" {
        +USB-based programmer
    }
    
    class "FT2232_SPI" {
        +FTDI-based programmer
    }
    
    class "Serprog" {
        +Serial port protocol
    }
    
    class "BusPirate_SPI" {
        +Serial-based programmer
    }
    
    class "RaidenDebug_SPI" {
        +USB-based programmer
    }
    
    programmer_entry <|-- Dummy_Flasher: implements
    programmer_entry <|-- Dediprog: implements
    programmer_entry <|-- FT2232_SPI: implements
    programmer_entry <|-- Serprog: implements
    programmer_entry <|-- BusPirate_SPI: implements
    programmer_entry <|-- RaidenDebug_SPI: implements
    
    Dummy_Flasher --> spi_master: registers
    Dummy_Flasher --> opaque_master: registers
    Dediprog --> spi_master: registers
    FT2232_SPI --> spi_master: registers
    Serprog --> spi_master: registers
    BusPirate_SPI --> spi_master: registers
    RaidenDebug_SPI --> spi_master: registers
```

Sources: [dummyflasher.c:962-997](), [ft2232_spi.c:293-301](), [dediprog.c:1431-1453](), [serprog.c:460-469](), [buspirate_spi.c:175-183]()

## Common Interface Structure

All programmer interfaces follow a common structure, implementing one or more of these interfaces:

```mermaid
classDiagram
    class "programmer_entry" {
        +name: string
        +type: enum programmer_type
        +devs: struct dev_entry*
        +init(const struct programmer_cfg*): int
    }
    
    class "spi_master" {
        +features: unsigned int
        +max_data_read: size_t
        +max_data_write: size_t
        +command(const struct flashctx*, unsigned int, unsigned int, const unsigned char*, unsigned char*): int
        +read(struct flashctx*, uint8_t*, unsigned int, unsigned int): int
        +write_256(struct flashctx*, const uint8_t*, unsigned int, unsigned int): int
        +shutdown(void*): int
    }
    
    class "opaque_master" {
        +probe(struct flashctx*): int
        +read(struct flashctx*, uint8_t*, unsigned int, unsigned int): int
        +write(struct flashctx*, const uint8_t*, unsigned int, unsigned int): int
        +erase(struct flashctx*, unsigned int, unsigned int): int
        +shutdown(void*): int
    }
    
    programmer_entry --> spi_master: may register
    programmer_entry --> opaque_master: may register
```

### Programmer Entry

Each programmer provides a `programmer_entry` structure that contains:

| Field | Purpose |
|-------|---------|
| `name` | Identifier of the programmer (used with `-p` CLI option) |
| `type` | Interface type (USB, PCI, etc.) |
| `devs` | List of supported devices |
| `init` | Initialization function |

The initialization function typically:
1. Parses programmer-specific parameters
2. Opens/configures hardware devices
3. Registers one or more master interfaces (SPI, etc.)

Sources: [ft2232_spi.c:705-710](), [dediprog.c:1536-1541](), [serprog.c:864-869](), [buspirate_spi.c:799-804]()

### SPI Master Interface

The SPI master interface is the most common interface. It provides functions for:

| Function | Purpose |
|----------|---------|
| `command` | Sends SPI commands to the chip |
| `read` | Reads data from the flash chip |
| `write_256` | Writes data up to 256 bytes |
| `shutdown` | Cleans up resources |

Sources: [dummyflasher.c:961-974](), [ft2232_spi.c:293-301](), [dediprog.c:1431-1453](), [serprog.c:460-469]()

## Communication Flow

The following diagram shows how a typical SPI command flows through the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Core as "Flashrom Core"
    participant Prog as "Programmer Interface"
    participant Hardware as "Hardware Device"
    participant Chip as "Flash Chip"
    
    User->>Core: Invoke operation
    Core->>Prog: spi_send_command()
    Prog->>Hardware: Format command packet
    Hardware->>Chip: Send SPI signals
    Chip-->>Hardware: Response
    Hardware-->>Prog: Raw data
    Prog-->>Core: Formatted response
    Core-->>User: Operation result
```

Sources: [ft2232_spi.c:219-291](), [dediprog.c:734-763](), [serprog.c:394-422](), [buspirate_spi.c:207-259]()

## Programmer Types

Flashrom supports several types of programmer interfaces:

### External USB Programmers

These programmers connect through USB and implement vendor-specific protocols:

1. **Dediprog** - Commercial programmers (SF100, SF600, etc.)
   - USB-based programming
   - Supports high-speed transfers
   - Multiple protocols based on firmware version

2. **FT2232 SPI** - FTDI-based programmers
   - Uses MPSSE mode to implement SPI
   - Compatible with various devices (FT2232H, FT4232H, etc.)
   - Configurable SPI speed and pin assignments

3. **CH347 SPI** - Similar to FT2232 but with CH347 chip

4. **Raiden Debug SPI** - Google Chromium OS programmer
   - USB-based programmer with custom protocol
   - Used in Google Servo debug boards

Sources: [dediprog.c:149-199](), [ft2232_spi.c:62-82](), [raiden_debug_spi.c:37-127]()

### Serial Port Programmers

These programmers communicate over serial ports:

1. **Serprog** - Serial programmer protocol
   - Vendor-agnostic protocol
   - Can work over TCP/IP or real serial ports
   - Implemented by various hardware like Arduino-based programmers

2. **Bus Pirate SPI** - Multi-tool hardware interface
   - Serial port communication
   - Multiple SPI speed options
   - Configurable pin settings

Sources: [serprog.c:42-68](), [buspirate_spi.c:26-65]()

### Linux System Interfaces

1. **Linux SPI** - Linux kernel's SPI interface
   - Uses `/dev/spidevX.Y` devices
   - Provides direct hardware access on Linux systems
   - Works with SoCs like Raspberry Pi, BeagleBone, etc.

Sources: [linux_spi.c:39-49](), [linux_spi.c:113-121]()

### Testing and Development Interfaces

1. **Dummy Flasher** - Simulation interface for testing
   - Can emulate various flash chips
   - Useful for development and testing
   - Can save/restore flash contents to/from files

Sources: [dummyflasher.c:31-107]()

## SPI Command Implementation

SPI communication is the most common method for accessing flash chips. The implementation typically involves:

```mermaid
flowchart TD
    A["Prepare SPI Command"] --> B["Assert CS# (Chip Select)"]
    B --> C["Send Command Bytes"]
    C --> D["Send Address Bytes (if needed)"]
    D --> E["Send/Receive Data"]
    E --> F["Deassert CS#"]
    
    subgraph "USB Programmers"
        G["Format USB Control/Bulk Transfer"]
        H["Handle USB Protocol"]
    end
    
    subgraph "Serial Programmers"
        I["Format Serial Protocol Command"]
        J["Parse Response"]
    end
    
    C -.-> G
    D -.-> G
    E -.-> G
    G -.-> H
    
    C -.-> I
    D -.-> I
    E -.-> I
    I -.-> J
```

### Common Patterns

Most SPI implementations follow these patterns:

1. **Command Structure**:
   - First byte is the SPI opcode (READ, WRITE, etc.)
   - Next bytes are address (if needed)
   - Followed by data (for writes)

2. **Data Chunking**:
   - Large transfers are broken into chunks (typically 512 bytes or device-specific limits)
   - Each chunk is sent as a separate hardware transaction

3. **Error Handling**:
   - Status checking after each command
   - Timeouts for unresponsive devices
   - Validation of returned data

Sources: [dediprog.c:394-437](), [ft2232_spi.c:219-291](), [serprog.c:394-422]()

## Adding New Programmers

To add a new programmer interface to flashrom:

1. Create a new file for your programmer implementation
2. Define the `programmer_entry` structure with initialization function
3. Implement an appropriate master interface (typically `spi_master`)
4. Register the master interface in your initialization function
5. Add your programmer to the global programmer list

The typical structure for a new programmer implementation is:

```
my_programmer_init() {
    // Parse parameters
    // Open/configure hardware
    // Allocate resources
    
    // Register programmer interface
    return register_spi_master(&spi_master_my_programmer, my_data);
}

const struct programmer_entry programmer_my_programmer = {
    .name = "my_programmer",
    .type = MY_TYPE,
    .devs = my_devices,
    .init = my_programmer_init,
};
```

Sources: [dummyflasher.c:3192-3197](), [ft2232_spi.c:705-710](), [dediprog.c:1536-1541]()

## Feature Support Matrix

Different programmers support different features. Here's a summary of key features:

| Programmer | 4-Byte Address | DMA | High Speed | Write Protection |
|------------|----------------|-----|------------|------------------|
| Dediprog | Yes | Yes | Yes | Yes |
| FT2232 SPI | Yes | No | Yes | No |
| Serprog | Yes | No | Protocol-dependent | Limited |
| Bus Pirate | Yes | No | No | No |
| Linux SPI | Yes | Yes | Hardware-dependent | No |
| Dummy Flasher | Yes | No | N/A | Yes (simulated) |

Sources: [dummyflasher.c:962-964](), [ft2232_spi.c:294](), [dediprog.c:1432](), [serprog.c:462](), [buspirate_spi.c:176](), [linux_spi.c:114]()

## Troubleshooting

Common issues with programmer interfaces:

1. **USB Communication Failures**
   - Check device permissions
   - Verify USB cables and connections
   - Try different USB ports

2. **SPI Clock Speed Issues**
   - Reduce speed for problematic devices
   - Some chips cannot operate at maximum speeds

3. **Write Protection**
   - Ensure hardware write protection is disabled
   - Some programmers can control WP pins directly

4. **Device Detection**
   - Verify correct programmer parameters
   - Check physical connections
   - Some programmers need specific initialization sequences

Sources: [ft2232_spi.c:593-626](), [dediprog.c:300-330](), [serprog.c:150-209]()

---

