<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · extra page I2C EEPROM and MicroWire EEPROM Protocols · fetched 2026-11-16 -->

# I2C EEPROM and MicroWire EEPROM Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/bitbang_microwire.c](IMSProg_programmer/bitbang_microwire.c)
- [IMSProg_programmer/ch341a_gpio.c](IMSProg_programmer/ch341a_gpio.c)
- [IMSProg_programmer/ch341a_spi.c](IMSProg_programmer/ch341a_spi.c)
- [IMSProg_programmer/ch341a_spi.h](IMSProg_programmer/ch341a_spi.h)
- [IMSProg_programmer/ch347.c](IMSProg_programmer/ch347.c)
- [IMSProg_programmer/ch347.h](IMSProg_programmer/ch347.h)
- [IMSProg_programmer/ch34x_i2c.c](IMSProg_programmer/ch34x_i2c.c)
- [IMSProg_programmer/ch34x_i2c.h](IMSProg_programmer/ch34x_i2c.h)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/mw_eeprom.c](IMSProg_programmer/mw_eeprom.c)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



This page details the implementation of non-SPI serial memory protocols within the IMSProg suite. It covers the I2C protocol used by 24xxx series EEPROMs, the MicroWire (3-wire) protocol used by 93xxx series EEPROMs via GPIO bit-banging, and the specialized DataFlash (AT45) implementation.

## I2C EEPROM (24xxx Series)

The I2C implementation is primarily contained within `ch34x_i2c.c`, supporting both CH341A and CH347T hardware. The driver handles the complexities of I2C stream commands over USB bulk transfers.

### Addressing and Algorithm Codes
The implementation distinguishes between various EEPROM capacities using "Algorithm Codes" defined in the chip database. These codes determine how the I2C device address and word addresses are constructed:

*   **1-Byte Addressing (Algorithm 0x01):** Used for smaller EEPROMs (e.g., 24C01 to 24C16). The device address may include high-order address bits `[ch34x_i2c.c:81-88]()`.
*   **2-Byte Addressing (Algorithm 0x02):** Used for larger EEPROMs (e.g., 24C32 to 24C512) `[ch34x_i2c.c:89-98]()`.
*   **Special Mappings:** Specific algorithms handle chips like the **24LC1025** (0x0A) and **24LC515** (0x0E), which require bit-swapping or moving high-order bits into the control byte `[ch34x_i2c.c:99-118]()`.

### Data Flow: I2C Read/Write
The `ch34xi2cBlockRead` and `ch34xi2cBlockWrite` functions wrap I2C operations into USB packets using the `ch34x_CMD_I2C_STREAM` (0xAA) opcode `[ch34x_i2c.c:50-52]()`.

| Function | Role | Endpoint Usage |
| :--- | :--- | :--- |
| `ch34xi2cBlockRead` | Issues START, writes device/word address, issues repeated START, reads N bytes, issues STOP `[ch34x_i2c.c:59-160]()`. | Writes to `0x02` (CH341) or `0x06` (CH347); Reads from `0x82` or `0x86` `[ch34x_i2c.h:26-29]()`. |
| `ch34xi2cBlockWrite` | Issues START, writes address and data buffer, issues STOP, then waits for internal write cycle `[ch34x_i2c.c:162-246]()`. | Writes to Bulk OUT endpoint. |

**Sources:** `[ch34x_i2c.c:1-246]()`, `[ch34x_i2c.h:19-45]()`.

## MicroWire EEPROM (93xxx Series)

MicroWire EEPROMs are programmed using a bit-bang approach over the programmer's GPIO pins, implemented in `bitbang_microwire.c`.

### GPIO Bit-Bang Layer
The protocol relies on a `gpio_cmd` structure `bb_func` which provides function pointers to low-level hardware bit manipulation `[bitbang_microwire.c:29-30]()`. For CH341A, these map to functions in `ch341a_gpio.c` such as `ch341a_gpio_setbits` and `ch341a_gpio_getbits` `[ch341a_gpio.c:70-101]()`.

### Protocol Implementation
*   **Organization:** Supports both 8-bit and 16-bit organization via the `org` variable `[bitbang_microwire.c:39-40]()`.
*   **Instruction Set:** Implements standard MicroWire opcodes for READ, WRITE, EWEN (Erase/Write Enable), and ERAL (Erase All) `[bitbang_microwire.c:175-328]()`.
*   **Timing:** Controlled via `delay_ms` (utilizing `usleep`) to meet the requirements of the 93xxx series `[bitbang_microwire.c:45-53]()`.

**Logic to Code Mapping: MicroWire Operations**
| Logic Concept | Code Entity | File |
| :--- | :--- | :--- |
| Bit-Bang Dispatcher | `struct gpio_cmd bb_func` | `[bitbang_microwire.c:29]()` |
| Write Enable (EWEN) | `enable_write_3wire()` | `[bitbang_microwire.c:175]()` |
| Read Sequence | `Read_EEPROM_3wire_param()` | `[bitbang_microwire.c:272]()` |
| CH341 GPIO Backend | `ch341a_gpio_setbits()` | `[ch341a_gpio.c:70]()` |

**Sources:** `[bitbang_microwire.c:1-328]()`, `[ch341a_gpio.c:1-102]()`.

## DataFlash (AT45 Series)

DataFlash chips (Adesto/Atmel AT45xxx) are handled via specialized functions in `spi_nor_flash.c` because they use non-standard page sizes (e.g., 528 bytes) and a different command set compared to standard SPI NOR.

*   **Parameter Access:** `at45_read_param` and `at45_write_param` manage the translation between linear addresses and the page/offset addressing required by DataFlash `[snorcmd_api.h:36-37]()`.
*   **Buffer Management:** The system uses a dedicated `spi_buf` with 548 bytes to accommodate the 528-byte page size plus command overhead `[spi_nor_flash.c:80-84]()`.
*   **Status Monitoring:** `at45_read_sr` interprets the specific DataFlash status register bits (e.g., Bit 7 for Ready/Busy) `[snorcmd_api.h:40]()`.

**Sources:** `[spi_nor_flash.c:80-84]()`, `[snorcmd_api.h:36-40]()`.

## Technical Diagrams

### Protocol Interaction Diagram
This diagram shows how different memory protocols utilize the Hardware Abstraction Layer (HAL).

```mermaid
graph TD
    subgraph "Memory Protocols"
        I2C["24xxx I2C EEPROM"]
        MW["93xxx MicroWire"]
        DF["AT45 DataFlash"]
    end

    subgraph "Implementation Files"
        CH_I2C["ch34x_i2c.c"]
        BB_MW["bitbang_microwire.c"]
        SNOR["spi_nor_flash.c"]
    end

    subgraph "HAL / Drivers"
        CH341_S["ch341a_spi.c"]
        CH341_G["ch341a_gpio.c"]
        CH347["ch347.c"]
    end

    I2C --> CH_I2C
    MW --> BB_MW
    DF --> SNOR

    CH_I2C -->|libusb_bulk_transfer| CH341_S
    CH_I2C -->|libusb_bulk_transfer| CH347
    BB_MW -->|gpio_setbits| CH341_G
    SNOR -->|SPI_CONTROLLER_Write| CH341_S
```
**Sources:** `[ch34x_i2c.c:54-55]()`, `[bitbang_microwire.c:58-60]()`, `[spi_nor_flash.c:193-196]()`.

### I2C Addressing Logic Flow
Visualizing the construction of the I2C control byte and address bytes based on the algorithm code.

```mermaid
flowchart TD
    Start["ch34xi2cBlockRead()"] --> AlgCheck{"Check Algorithm"}
    AlgCheck -- "0x01 (1-byte)" --> Addr1["DevAddr = 0xA0 | ((Addr >> 8) & Mask) << 1"]
    Addr1 --> Word1["WordAddrLo = Addr & 0xFF"]
    
    AlgCheck -- "0x02 (2-byte)" --> Addr2["DevAddr = 0xA0 | ((Addr >> 16) & Mask) << 1"]
    Addr2 --> Word2H["WordAddrHi = (Addr >> 8) & 0xFF"]
    Word2H --> Word2L["WordAddrLo = Addr & 0xFF"]

    Word1 --> Stream["Build ch34x_CMD_I2C_STREAM Packet"]
    Word2L --> Stream
    Stream --> USB["libusb_bulk_transfer()"]
```
**Sources:** `[ch34x_i2c.c:81-98]()`, `[ch34x_i2c.h:32-39]()`.

---

