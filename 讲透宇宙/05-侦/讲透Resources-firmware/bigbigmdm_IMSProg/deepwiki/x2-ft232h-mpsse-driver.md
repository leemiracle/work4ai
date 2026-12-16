<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · extra page FT232H MPSSE Driver · fetched 2026-11-16 -->

# FT232H MPSSE Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)

</details>



The FT232H driver provides the interface between the IMSProg hardware abstraction layer and FTDI chips operating in **Multi-Protocol Synchronous Serial Engine (MPSSE)** mode. It enables high-speed communication for SPI, I2C, and MicroWire protocols by translating high-level commands into bit-level MPSSE opcodes processed by the hardware engine.

## Overview and Initialization

The driver is implemented in `ft232all.cpp` and `ft232all.h`, utilizing `libftdi` for USB communication [IMSProg_programmer/ft232all.cpp:18-26](). It targets devices with Vendor ID `0x0403` and Product ID `0x6014` [IMSProg_programmer/ft232all.cpp:28-29]().

The initialization process [IMSProg_programmer/ft232all.cpp:70-93]() transitions the chip from a standard UART mode into `BITMODE_MPSSE`.

### Initialization Sequence
1.  **FTDI Context Init**: `ftdi_init` creates the communication handle [IMSProg_programmer/ft232all.cpp:74]().
2.  **Device Open**: Opens the USB device via `ftdi_usb_open` [IMSProg_programmer/ft232all.cpp:79]().
3.  **Mode Switch**: Resets the bitmode and then sets it to `BITMODE_MPSSE` (0x02) [IMSProg_programmer/ft232all.cpp:88-89]().
4.  **Buffer Flush**: Clears USB transfer buffers using `ftdi_tcioflush` [IMSProg_programmer/ft232all.cpp:90]().

**Sources:** [IMSProg_programmer/ft232all.cpp:28-93](), [IMSProg_programmer/ft232all.h:24-25]()

---

## Hardware Pin Mapping

The driver maps specific FT232H ADBUS pins to serial protocol signals. This mapping is defined in the `Pin` namespace [IMSProg_programmer/ft232all.cpp:31-48]().

| Pin | Function (SPI) | Function (I2C) | Function (MicroWire) | Bit Mask |
|:---|:---|:---|:---|:---|
| **ADBUS0** | SK (Clock) | SCL (Clock) | SK (Clock) | `0x01` |
| **ADBUS1** | DO (Data Out) | SDA Out | DO (Data Out) | `0x02` |
| **ADBUS2** | DI (Data In) | SDA In | DI (Data In) | `0x04` |
| **ADBUS3** | CS (Chip Select) | N/A | CS (Chip Select) | `0x08` |
| **ADBUS4-7**| GPIOL0-L3 | LED/Aux | Aux | `0x10-0x80`|

**Sources:** [IMSProg_programmer/ft232all.cpp:31-48]()

---

## Driver Architecture and HAL Integration

The FT232H driver is integrated into the `spi_controller.c` dispatcher. When a device of type `4` (FT232H v1.2) is selected, the HAL routes calls to the functions defined in `ft232all.cpp`.

### Bridge: HAL to FT232H Driver
The following diagram shows how high-level HAL requests are dispatched to specific FT232H implementation functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initialize Programmer"]
        B["Select Chip"]
        C["Read Data"]
    end

    subgraph "Code Entity Space (HAL)"
        HAL_Init["ProgDeviceInit()"]
        HAL_CS_LO["SPI_CONTROLLER_Chip_Select_Low()"]
        HAL_Read["SPI_CONTROLLER_Read_NByte()"]
    end

    subgraph "Code Entity Space (FT232H Driver)"
        FT_Init["initFt232h()"]
        FT_CS_LO["ft232h_CS_LO()"]
        FT_Read["ft232ReadNbytes()"]
        FT_I2C_Read["ft232I2cBlockRead()"]
    end

    A --> HAL_Init
    B --> HAL_CS_LO
    C --> HAL_Read

    HAL_Init -- "deviceType == 4" --> FT_Init
    HAL_CS_LO -- "deviceType == 4" --> FT_CS_LO
    HAL_Read -- "deviceType == 4" --> FT_Read
    
    style HAL_Init stroke-dasharray: 5 5
    style FT_Init stroke-width:2px
```
**Sources:** [IMSProg_programmer/spi_controller.c:62-68](), [IMSProg_programmer/spi_controller.c:176-179](), [IMSProg_programmer/spi_controller.c:222-224]()

---

## SPI Implementation

SPI operations use direct MPSSE opcodes for clocking data in and out. 

*   **Clock Configuration**: `ft232hSetSpeedSPI` calculates the divisor for the 60MHz base clock (or 12MHz if the divide-by-5 command `0x8B` is active) [IMSProg_programmer/ft232all.cpp:250-272]().
*   **CS Control**: `ft232h_CS_LO` and `ft232h_CS_HI` use the `0x80` command (Set Data Bits Low-byte) to toggle ADBUS3 [IMSProg_programmer/ft232all.cpp:283-295]().
*   **Data Transfer**: `ft232WriteNbytes` uses `MPSSE_DO_WRITE` (`0x11`) to shift data out on the falling edge [IMSProg_programmer/ft232all.cpp:300-318](). `ft232ReadNbytes` uses `MPSSE_DO_READ` (`0x20`) to shift data in on the rising edge [IMSProg_programmer/ft232all.cpp:320-339]().

**Sources:** [IMSProg_programmer/ft232all.cpp:250-339](), [IMSProg_programmer/ft232all.h:29-33]()

---

## I2C Emulation via MPSSE

Since the FT232H does not have a native I2C hardware block, the driver emulates I2C by manipulating the SCL/SDA pins using bit-level MPSSE commands.

### I2C Protocol Logic
1.  **Start/Stop Generation**: Manual bit-banging of pins via the `0x80` command. `SetI2CStart` pulls SDA low while SCL is high [IMSProg_programmer/ft232all.cpp:157-175]().
2.  **ACK Handling**: `SendByteAndCheckACK` sends 8 bits of data, then switches the SDA pin to input (`dirRead`) and uses the `0x22` opcode to read a single bit (the ACK/NACK) [IMSProg_programmer/ft232all.cpp:205-222]().
3.  **Clock Stretching**: The driver sets the I2C speed by configuring the MPSSE divisor in `ft232hSetSpeedI2C` [IMSProg_programmer/ft232all.cpp:117-146]().

```mermaid
sequenceDiagram
    participant Driver as ft232all.cpp
    participant MPSSE as FT232H Engine
    participant Chip as I2C EEPROM

    Note over Driver, Chip: I2C Write Sequence
    Driver->>MPSSE: SetI2CStart (0x80 commands)
    MPSSE->>Chip: SDA Low while SCL High
    Driver->>MPSSE: SendByteAndCheckACK (0x11, 0x22)
    MPSSE->>Chip: Shift 8 bits + Read 1 bit
    Chip-->>MPSSE: ACK (Low)
    MPSSE-->>Driver: Return ACK Status
    Driver->>MPSSE: SetI2CStop (0x80 commands)
    MPSSE->>Chip: SDA High while SCL High
```
**Sources:** [IMSProg_programmer/ft232all.cpp:117-222](), [IMSProg_programmer/ft232all.h:36-38]()

---

## MicroWire Implementation

MicroWire (used by 93xxx series EEPROMs) is implemented using a specialized initialization `initFt232hMW` [IMSProg_programmer/ft232all.cpp:453-478]().

Key characteristics:
*   **Pin Configuration**: Sets ADBUS0 (SK), ADBUS1 (DO), and ADBUS3 (CS) as outputs [IMSProg_programmer/ft232all.cpp:473]().
*   **Instruction Set**: Commands like `ft232MWWriteEnable` and `ft232MWReadBlock` construct bit-streams that include the Start Bit, Opcode, and Address [IMSProg_programmer/ft232all.cpp:480-588]().
*   **Bit-Level Shifting**: Unlike SPI, MicroWire often requires non-byte-aligned transfers. The driver handles this by shifting data bits manually to align with the EEPROM's 8-bit or 16-bit organization [IMSProg_programmer/ft232all.cpp:550-560]().

**Sources:** [IMSProg_programmer/ft232all.cpp:453-588](), [IMSProg_programmer/ft232all.h:41-46]()

---

## Buffer Management

The driver manages a local `unsigned char buf[1024]` for assembling MPSSE command packets [IMSProg_programmer/ft232all.cpp:226](). 

*   **Command Batching**: Multiple MPSSE commands (e.g., set pins, write data, read ACK) are packed into a single buffer before being sent via `ftdi_write_data` [IMSProg_programmer/ft232all.cpp:244]().
*   **Synchronous Reads**: For read operations, the driver sends a command packet and immediately follows it with `ftdi_read_data` to retrieve the results from the FT232H receive buffer [IMSProg_programmer/ft232all.cpp:333-337]().

**Sources:** [IMSProg_programmer/ft232all.cpp:226-248](), [IMSProg_programmer/ft232all.cpp:330-339]()

---

