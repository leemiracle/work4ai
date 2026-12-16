<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · extra page SPI NOR Flash Protocol · fetched 2026-11-16 -->

# SPI NOR Flash Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



The SPI NOR Flash protocol implementation in IMSProg provides the core logic for interacting with standard JEDEC-compliant flash memory. It handles command encapsulation, address translation (including 4-byte mode for high-capacity chips), and hardware-level timing for operations such as page programming and sector erasure.

## Core API and Opcodes

The protocol is built around standard JEDEC opcodes defined in `spi_nor_flash.c`. These constants govern how the software communicates with the flash hardware via the SPI controller.

### Supported JEDEC Opcodes
| Command | Opcode | Description |
| :--- | :--- | :--- |
| `OPCODE_WREN` | `0x06` | Write Enable [IMSProg_programmer/spi_nor_flash.c:38]() |
| `OPCODE_WRDI` | `0x04` | Write Disable [IMSProg_programmer/spi_nor_flash.c:39]() |
| `OPCODE_RDSR` | `0x05` | Read Status Register [IMSProg_programmer/spi_nor_flash.c:40]() |
| `OPCODE_WRSR` | `0x01` | Write Status Register [IMSProg_programmer/spi_nor_flash.c:41]() |
| `OPCODE_READ` | `0x03` | Read Data Bytes [IMSProg_programmer/spi_nor_flash.c:42]() |
| `OPCODE_PP` | `0x02` | Page Program [IMSProg_programmer/spi_nor_flash.c:43]() |
| `OPCODE_SE` | `0xD8` | Sector Erase (typically 64KB) [IMSProg_programmer/spi_nor_flash.c:44]() |
| `OPCODE_BE` | `0x60` | Bulk Erase [IMSProg_programmer/spi_nor_flash.c:57]() |
| `OPCODE_RDID` | `0x9F` | Read JEDEC ID [IMSProg_programmer/spi_nor_flash.c:46]() |

**Sources:** [IMSProg_programmer/spi_nor_flash.c:35-75](), [IMSProg_programmer/snorcmd_api.h:16-53]()

## Key Functions and Data Flow

The `spi_nor_flash.c` file implements the high-level logic that interacts with the `spi_controller.h` HAL.

### 4-Byte Addressing Mode
For chips larger than 128Mbit (16MB), the standard 3-byte address is insufficient. The `snor_4byte_mode` function manages the transition to 32-bit addressing [IMSProg_programmer/spi_nor_flash.c:224-225](). This is typically triggered during initialization if the chip capacity requires it.

### Busy Polling (`snor_wait_ready`)
NOR Flash operations like erasing or programming are asynchronous and take significant time. The `snor_wait_ready` function polls the Status Register (SR) for the `SR_WIP` (Write In Progress) bit [IMSProg_programmer/spi_nor_flash.c:165-184](). It includes a timeout mechanism and small delays using `udelay(500)` to avoid flooding the SPI bus [IMSProg_programmer/spi_nor_flash.c:179]().

### Protection Management
Many flash chips power up with block protection bits set. The `snor_unprotect` function reads the Status Register and, if any Block Protect bits (`SR_BP0`, `SR_BP1`, `SR_BP2`) are set, it issues a `snor_write_sr` to clear them, enabling write operations [IMSProg_programmer/spi_nor_flash.c:145-159]().

### Protocol Entity Map
This diagram maps the high-level protocol concepts to the specific C functions and constants used in the implementation.

```mermaid
graph TD
    subgraph "NOR Protocol Logic (spi_nor_flash.c)"
        A["snor_read_param"] -- "Uses" --> B["OPCODE_READ"]
        C["snor_write_param"] -- "Loops" --> D["snor_write_enable"]
        D -- "Then" --> E["OPCODE_PP"]
        F["snor_block_erase"] -- "Uses" --> G["OPCODE_SE"]
        H["snor_wait_ready"] -- "Polls" --> I["SR_WIP (0x01)"]
    end

    subgraph "HAL Interaction"
        B -- "Calls" --> J["SPI_CONTROLLER_Read_NByte"]
        E -- "Calls" --> K["SPI_CONTROLLER_Write_NByte"]
    end
    
    subgraph "Hardware State"
        I -- "Reflects" --> L["Flash Internal Logic"]
    end
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:38-75](), [IMSProg_programmer/spi_nor_flash.c:115-120](), [IMSProg_programmer/spi_nor_flash.c:165-184]()

## Memory Operations API

The `snorcmd_api.h` defines the interface used by the GUI (`mainwindow.cpp`) to perform memory operations.

### Read and Write Parameters
The functions `snor_read_param` and `snor_write_param` are the primary entry points for data transfer.
*   **snor_read_param**: Takes the buffer, start address, length, and `addr4b` flag to determine if 3-byte or 4-byte addresses should be sent to the hardware [IMSProg_programmer/snorcmd_api.h:22]().
*   **snor_write_param**: Handles the "Page Program" logic, ensuring that data is written in `FLASH_PAGESIZE` (256 bytes) chunks and calling `snor_wait_ready` between pages [IMSProg_programmer/snorcmd_api.h:23](), [IMSProg_programmer/spi_nor_flash.c:35]().

### Erase Operations
*   **snor_block_erase**: Erases a specific sector based on the `sector_number` and `blockSize` [IMSProg_programmer/snorcmd_api.h:27]().
*   **full_erase_chip**: Sends the `OPCODE_BE` (Bulk Erase) command to wipe the entire chip at once [IMSProg_programmer/snorcmd_api.h:26]().

### Data Flow: Page Program Sequence
This diagram illustrates the sequence of operations required to write a single page of data to the NOR Flash.

```mermaid
sequenceDiagram
    participant API as snor_write_param
    participant SNOR as spi_nor_flash.c
    participant HAL as spi_controller.c
    participant HW as SPI Flash Chip

    API->>SNOR: snor_write_enable()
    SNOR->>HAL: SPI_CONTROLLER_Write_One_Byte(OPCODE_WREN)
    HAL->>HW: CS Low -> 0x06 -> CS High
    
    API->>SNOR: snor_write_rg(OPCODE_PP, data)
    SNOR->>HAL: SPI_CONTROLLER_Write_NByte(buf, 256)
    HAL->>HW: CS Low -> 0x02 -> [Addr] -> [Data] -> CS High
    
    API->>SNOR: snor_wait_ready(timeout)
    loop until SR_WIP == 0
        SNOR->>HAL: SPI_CONTROLLER_Read_NByte(SR)
        HAL->>HW: 0x05 -> [Read 1 Byte]
    end
    Note over API, HW: Page Write Complete
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:115-120](), [IMSProg_programmer/spi_nor_flash.c:165-184](), [IMSProg_programmer/snorcmd_api.h:23]()

## Security and Special Algorithms

Beyond standard NOR, `spi_nor_flash.c` contains logic for specialized variants:
*   **M95xx SPI EEPROM**: Uses `s95_read_param` and `s95_write_param` which follow a similar SPI structure but with different command sets [IMSProg_programmer/snorcmd_api.h:32-33]().
*   **Security Registers**: Managed via `DialogSecurity`, which uses patterns defined in `securCommands` to access One-Time Programmable (OTP) areas of the flash [IMSProg_programmer/dialogsecurity.cpp:41-49](). These use specific opcodes like `0x48` (Read Security Register) and `0x42` (Write Security Register) for Winbond/Gigadevice chips [IMSProg_programmer/dialogsecurity.cpp:44]().

**Sources:** [IMSProg_programmer/dialogsecurity.cpp:41-85](), [IMSProg_programmer/snorcmd_api.h:32-40]()

---

