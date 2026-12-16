<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · extra page CH341A and CH347T Drivers · fetched 2026-11-16 -->

# CH341A and CH347T Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/ch341a_gpio.c](IMSProg_programmer/ch341a_gpio.c)
- [IMSProg_programmer/ch341a_spi.c](IMSProg_programmer/ch341a_spi.c)
- [IMSProg_programmer/ch341a_spi.h](IMSProg_programmer/ch341a_spi.h)
- [IMSProg_programmer/ch347.c](IMSProg_programmer/ch347.c)
- [IMSProg_programmer/ch347.h](IMSProg_programmer/ch347.h)
- [IMSProg_programmer/ch34x_i2c.c](IMSProg_programmer/ch34x_i2c.c)
- [IMSProg_programmer/ch34x_i2c.h](IMSProg_programmer/ch34x_i2c.h)
- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)

</details>



This page provides a deep dive into the low-level drivers for the WCH CH341A and CH347T USB-to-Interface bridges. It covers the initialization sequences, protocol implementations for SPI and I2C, and the specific USB communication mechanisms using `libusb`.

## Overview and Dispatching

The `IMSProg` suite interacts with hardware through a Hardware Abstraction Layer (HAL). The entry point for hardware interaction is `spi_controller.c`, which routes generic SPI/I2C requests to the specific driver implementation based on the `deviceType` provided during initialization.

### Driver Routing Logic
The `ProgDeviceInit` function handles the initialization for different hardware revisions:
*   **CH341A v1.2 / v1.7**: Calls `ch341a_init` [IMSProg_programmer/spi_controller.c:50-55]().
*   **CH347T v1.0 / v1.1**: Calls `ch347_spi_init` [IMSProg_programmer/spi_controller.c:56-61]().
*   **FT232H**: Calls `initFt232h` [IMSProg_programmer/spi_controller.c:62-68]().

**Sources:** [IMSProg_programmer/spi_controller.c:44-97]()

## CH341A Driver Implementation

The CH341A driver is split into SPI (`ch341a_spi.c`), I2C (`ch34x_i2c.c`), and GPIO (`ch341a_gpio.c`) components. It utilizes asynchronous `libusb` transfers to optimize throughput.

### SPI Protocol (ch341a_spi.c)
The CH341A uses a stream-based command set. The core function `usb_transfer` manages asynchronous bulk transfers using a pool of `USB_IN_TRANSFERS` (32 transfers) to maintain high performance despite the CH341A's 32-byte packet limitation [IMSProg_programmer/ch341a_spi.c:79-92]().

*   **Command Set**:
    *   `CH341A_CMD_SPI_STREAM` (0xA8): Used for SPI data transfer [IMSProg_programmer/ch341a_spi.c:49]().
    *   `CH341A_CMD_SET_OUTPUT` (0xA1): Configures pin states [IMSProg_programmer/ch341a_spi.c:46]().
*   **Pin Management**: The `enable_pins` function controls the Chip Select (CS) line by sending `CH341A_CMD_UIO_STREAM` packets to the device [IMSProg_programmer/ch341a_spi.c:52]().

### I2C Protocol (ch34x_i2c.c)
The I2C implementation supports various addressing modes (1-byte vs 2-byte) and specialized algorithms for chips like 24LC1025 or 24LC515.

*   **Flow Control**: The driver builds a command stream starting with `ch34x_CMD_I2C_STM_STA` (Start) and ending with `ch34x_CMD_I2C_STM_STO` (Stop) [IMSProg_programmer/ch34x_i2c.c:79-125]().
*   **Speed Selection**: Supports 20K, 100K, 400K, and 750K via `CH341A_STM_I2C_*` constants [IMSProg_programmer/ch341a_spi.c:71-74]().

### GPIO Implementation (ch341a_gpio.c)
Used primarily for bit-banging or controlling auxiliary lines.
*   **Directionality**: Controlled via `ch341a_gpio_setdir` using the `DIR_MASK` (0x3F), which sets D0-D5 as output and D6-D7 as input [IMSProg_programmer/ch341a_gpio.c:38-68]().
*   **Access**: `ch341a_gpio_setbits` and `ch341a_gpio_getbits` handle the raw I/O stream [IMSProg_programmer/ch341a_gpio.c:70-101]().

**Sources:** [IMSProg_programmer/ch341a_spi.c:38-75](), [IMSProg_programmer/ch34x_i2c.c:59-160](), [IMSProg_programmer/ch341a_gpio.c:27-101]()

## CH347T Driver Implementation

The CH347T is a high-speed successor to the CH341A, supporting SPI speeds up to 60MHz [IMSProg_programmer/ch347.h:43]().

### SPI Hardware Configuration
Unlike the CH341A's bit-stream approach, the CH347T uses a structured configuration packet defined by `struct ch347_spi_hw_config` [IMSProg_programmer/ch347.h:98-121]().

*   **Initialization**: `ch347_setup_spi` configures clock polarity (`SPI_CPOL`), phase (`SPI_CPHA`), and bit order (`SPI_FirstBit`) [IMSProg_programmer/ch347.c:152-173]().
*   **Frequency Scaling**: `ch347_set_spi_freq` calculates a prescaler (0 to 7) to divide the 60MHz base clock [IMSProg_programmer/ch347.c:137-150]().

### Data Transfer
The CH347T driver implements specialized transfer functions:
1.  **Full Duplex**: `ch347_spi_trx_full_duplex` for simultaneous read/write [IMSProg_programmer/ch347.c:193-202]().
2.  **Block Write**: `ch347_spi_tx` uses `CH347_CMD_SPI_BLCK_WR` for optimized output [IMSProg_programmer/ch347.c:204-222]().
3.  **Block Read**: `ch347_spi_rx` uses `CH347_CMD_SPI_BLCK_RD` [IMSProg_programmer/ch347.c:224-242]().

**Sources:** [IMSProg_programmer/ch347.c:94-242](), [IMSProg_programmer/ch347.h:78-121]()

## USB Communication via libusb

Both drivers rely on `libusb-1.0` for cross-platform USB access.

### Endpoint Mapping
| Driver | Write Endpoint | Read Endpoint | Timeout |
| :--- | :--- | :--- | :--- |
| **CH341A** | 0x02 (`WRITE_EP`) | 0x82 (`READ_EP`) | 1000ms |
| **CH347T** | 0x06 (`CH347_EPOUT`) | 0x86 (`CH347_EPIN`) | 1000ms |

### Data Flow Diagram
This diagram illustrates the flow from the HAL down to the physical USB endpoints.

**Hardware Driver Data Flow**
```mermaid
graph TD
    subgraph "HAL Layer (spi_controller.c)"
        A["ProgDeviceInit()"] --> B{"deviceType?"}
    end

    subgraph "CH341A Driver Space"
        B -- "0 or 1" --> C["ch341a_init()"]
        C --> D["ch341a_spi_send_command()"]
        D --> E["usb_transfer()"]
        E --> F["libusb_submit_transfer()"]
    end

    subgraph "CH347T Driver Space"
        B -- "2 or 3" --> G["ch347_spi_init()"]
        G --> H["ch347_setup_spi()"]
        H --> I["ch347_spi_write_packet()"]
        I --> J["libusb_bulk_transfer()"]
    end

    subgraph "USB Hardware"
        F --> K["Endpoint 0x02 / 0x82"]
        J --> L["Endpoint 0x06 / 0x86"]
    end
```
**Sources:** [IMSProg_programmer/spi_controller.c:44-72](), [IMSProg_programmer/ch341a_spi.c:144-163](), [IMSProg_programmer/ch347.c:22-51](), [IMSProg_programmer/ch34x_i2c.h:26-29]()

## Differences: CH341A vs CH347T

| Feature | CH341A (v1.2/v1.7) | CH347T (v1.0/v1.1) |
| :--- | :--- | :--- |
| **USB PID** | 0x5512 [IMSProg_programmer/ch341a_spi.c:96]() | 0x55DB [IMSProg_programmer/ch347.h:38]() |
| **Max SPI Freq** | ~2 MHz (Bit-stream) | 60 MHz [IMSProg_programmer/ch347.h:43]() |
| **Packet Size** | 32 Bytes [IMSProg_programmer/ch341a_spi.c:42]() | 512 Bytes [IMSProg_programmer/ch347.h:45]() |
| **I2C Implementation** | Bit-stream commands | Dedicated I2C commands |
| **CS Control** | Manual pin toggling | Hardware or Software managed |

### Code Entity Mapping
This diagram maps logical programmer operations to the specific functions in the driver files.

**Operation to Entity Mapping**
```mermaid
graph LR
    subgraph "Logic Operations"
        OP_INIT["Initialize Hardware"]
        OP_CS["Toggle Chip Select"]
        OP_SPI["SPI Transfer"]
        OP_I2C["I2C Block Read"]
    end

    subgraph "Code Entities (CH341A)"
        CH341_I["ch341a_init()"]
        CH341_C["enable_pins()"]
        CH341_S["ch341a_spi_send_command()"]
        CH341_R["ch34xi2cBlockRead()"]
    end

    subgraph "Code Entities (CH347T)"
        CH347_I["ch347_spi_init()"]
        CH347_C["ch347_set_cs()"]
        CH347_S["ch347_spi_trx_full_duplex()"]
        CH347_R["ch34xi2cBlockRead()"]
    end

    OP_INIT --> CH341_I
    OP_INIT --> CH347_I
    OP_CS --> CH341_C
    OP_CS --> CH347_C
    OP_SPI --> CH341_S
    OP_SPI --> CH347_S
    OP_I2C --> CH341_R
    OP_I2C --> CH347_R
```
**Sources:** [IMSProg_programmer/ch341a_spi.c:30-36](), [IMSProg_programmer/ch347.c:125-135](), [IMSProg_programmer/ch34x_i2c.c:59-160](), [IMSProg_programmer/spi_controller.c:160-240]()

---

