<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_editor/delegates.cpp](IMSProg_editor/delegates.cpp)
- [IMSProg_editor/delegates.h](IMSProg_editor/delegates.h)
- [IMSProg_editor/ezp_chip_editor.cpp](IMSProg_editor/ezp_chip_editor.cpp)
- [IMSProg_editor/ezp_chip_editor.h](IMSProg_editor/ezp_chip_editor.h)
- [IMSProg_editor/main.cpp](IMSProg_editor/main.cpp)
- [IMSProg_programmer/bitbang_microwire.c](IMSProg_programmer/bitbang_microwire.c)
- [IMSProg_programmer/ch341a_gpio.c](IMSProg_programmer/ch341a_gpio.c)
- [IMSProg_programmer/ch341a_spi.c](IMSProg_programmer/ch341a_spi.c)
- [IMSProg_programmer/ch341a_spi.h](IMSProg_programmer/ch341a_spi.h)
- [IMSProg_programmer/ch347.c](IMSProg_programmer/ch347.c)
- [IMSProg_programmer/ch347.h](IMSProg_programmer/ch347.h)
- [IMSProg_programmer/ch34x_i2c.c](IMSProg_programmer/ch34x_i2c.c)
- [IMSProg_programmer/ch34x_i2c.h](IMSProg_programmer/ch34x_i2c.h)
- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialogabout.cpp](IMSProg_programmer/dialogabout.cpp)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/dialogsfdp.cpp](IMSProg_programmer/dialogsfdp.cpp)
- [IMSProg_programmer/dialogsfdp.h](IMSProg_programmer/dialogsfdp.h)
- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/language/chipProgrammer_de_DE.ts](IMSProg_programmer/language/chipProgrammer_de_DE.ts)
- [IMSProg_programmer/language/chipProgrammer_es_ES.ts](IMSProg_programmer/language/chipProgrammer_es_ES.ts)
- [IMSProg_programmer/language/chipProgrammer_hu_HU.ts](IMSProg_programmer/language/chipProgrammer_hu_HU.ts)
- [IMSProg_programmer/language/chipProgrammer_it_IT.ts](IMSProg_programmer/language/chipProgrammer_it_IT.ts)
- [IMSProg_programmer/language/chipProgrammer_pt_BR.ts](IMSProg_programmer/language/chipProgrammer_pt_BR.ts)
- [IMSProg_programmer/language/chipProgrammer_ru_RU.ts](IMSProg_programmer/language/chipProgrammer_ru_RU.ts)
- [IMSProg_programmer/language/chipProgrammer_uk_UA.ts](IMSProg_programmer/language/chipProgrammer_uk_UA.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_CN.ts](IMSProg_programmer/language/chipProgrammer_zh_CN.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_TW.ts](IMSProg_programmer/language/chipProgrammer_zh_TW.ts)
- [IMSProg_programmer/mainwindow.cpp](IMSProg_programmer/mainwindow.cpp)
- [IMSProg_programmer/mainwindow.h](IMSProg_programmer/mainwindow.h)
- [IMSProg_programmer/mainwindow.ui](IMSProg_programmer/mainwindow.ui)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/other/index.html](IMSProg_programmer/other/index.html)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)
- [README.md](README.md)

</details>



This glossary defines technical terms, hardware acronyms, and codebase-specific concepts used throughout the IMSProg suite. It serves as a reference for engineers to understand the domain-specific language and implementation details of the programmer, editor, and database components.

## Hardware and Protocols

### CH341A / CH347T / FT232H
These are the primary USB interface chips supported by IMSProg. They act as bridges between the host PC (USB) and the target memory chip (SPI, I2C, or MicroWire).
*   **CH341A**: A low-cost USB interface chip. Supports SPI and I2C. The codebase distinguishes between v1.2 and v1.7 revisions [IMSProg_programmer/mainwindow.cpp:155-156]().
*   **CH347T**: A high-speed USB 2.0 interface chip supporting SPI and I2C. IMSProg handles v1.0 and v1.1 variants [IMSProg_programmer/mainwindow.cpp:157-166]().
*   **FT232H**: A multi-protocol synchronous serial engine (MPSSE) capable chip used for high-speed SPI and I2C communication [IMSProg_programmer/ft232all.cpp:21-45]().

### JEDEC ID
A 3-byte identifier (Manufacturer ID, Memory Type, Capacity) read from SPI Flash chips using the `0x9F` opcode [IMSProg_programmer/spi_nor_flash.c:46](). The `Detect` function uses this to automatically identify chips in the database [IMSProg_programmer/mainwindow.cpp:197-202]().

### SFDP (Serial Flash Discoverable Parameters)
A standard (JESD216) for describing the features and capabilities of a serial flash device in internal read-only registers. IMSProg includes a dedicated dialog to parse and display these parameters [IMSProg_programmer/dialogsfdp.cpp:18-40]().

### MPSSE (Multi-Protocol Synchronous Serial Engine)
A hardware feature of the FT232H that allows it to communicate using various synchronous serial protocols like SPI and I2C by executing bit-level command opcodes [IMSProg_programmer/ft232all.cpp:120-150]().

### Sources:
* [README.md:16-23]()
* [IMSProg_programmer/mainwindow.cpp:153-180]()
* [IMSProg_programmer/spi_nor_flash.c:37-47]()
* [IMSProg_programmer/ft232all.cpp:21-150]()

---

## Codebase Entities and Logic

### chipData and oldChipData
`QByteArray` buffers in the `MainWindow` class that store the current memory image. `chipData` is the active buffer used for reading/writing, while `oldChipData` is used for comparison operations [IMSProg_programmer/mainwindow.h:147]().

### IMSProg.Dat
The binary database file containing parameters for thousands of chips. Each record is 68 bytes long [IMSProg_programmer/database/IMSProg.Dat:1-50](). The database is parsed into the `chips` array of `chip_data` structures during application initialization [IMSProg_programmer/mainwindow.h:157-174]().

### ProgDeviceInit
The entry point for the Hardware Abstraction Layer (HAL). It initializes the selected USB programmer based on the `current_programmer` index and sets up the appropriate communication protocol [IMSProg_programmer/mainwindow.cpp:180]().

### snor_wait_ready
A critical function in `spi_nor_flash.c` that polls the Status Register of a SPI chip, waiting for the `WIP` (Write In Progress) bit to clear before proceeding with the next command [IMSProg_programmer/spi_nor_flash.c:165-184]().

### System Architecture Diagram
The following diagram maps the high-level system components to their corresponding code entities.

**Component to Code Entity Mapping**
```mermaid
graph TD
    subgraph "GUI Layer"
        MW["MainWindow (mainwindow.cpp)"]
        HE["QHexEdit (qhexedit.cpp)"]
        ED["EZP_Chip_Editor (ezp_chip_editor.cpp)"]
    end

    subgraph "Logic & Protocol Layer"
        NOR["SPI NOR (spi_nor_flash.c)"]
        I2C["I2C (ch34x_i2c.c)"]
        MWIRE["MicroWire (mw_eeprom.c)"]
        BBM["Bad Block Mgmt (dialogbbm.cpp)"]
    end

    subgraph "HAL & Driver Layer"
        SC["spi_controller.c"]
        CH341["ch341a_spi.c / ch341a_gpio.c"]
        CH347["ch347.c"]
        FT232["ft232all.cpp"]
    end

    MW --> NOR
    MW --> I2C
    MW --> MWIRE
    MW --> BBM
    MW --> HE
    ED --> MW
    
    NOR --> SC
    I2C --> CH341
    SC --> CH341
    SC --> CH347
    SC --> FT232
```

### Sources:
* [IMSProg_programmer/mainwindow.h:147-182]()
* [IMSProg_programmer/spi_nor_flash.c:165-184]()
* [IMSProg_programmer/spi_controller.c:1-50]()
* [IMSProg_programmer/database/IMSProg.Dat:1-50]()

---

## Domain Concepts

### OOB / Spare Area
In SPI NAND Flash, each page has a "spare area" (Out-Of-Band) used for ECC (Error Correction Code) and Bad Block Markers. IMSProg allows reading/writing this area via the "Data + ECC" raw mode [IMSProg_programmer/mainwindow.cpp:117-119]().

### WIP (Write In Progress)
A bit in the Status Register (SR_WIP) of most EEPROM and Flash chips. When set, the chip is busy performing an internal operation like a page program or sector erase [IMSProg_programmer/spi_nor_flash.c:68]().

### Algorithm Code
A byte in the `IMSProg.Dat` database record (`0x3B`) that determines which specific programming sequence or protocol variant to use for a particular chip [IMSProg_programmer/mainwindow.h:167]().

### Data Flow Diagram
This diagram illustrates how data moves from a physical chip through the HAL into the GUI buffer.

**Chip-to-GUI Data Flow**
```mermaid
sequenceDiagram
    participant Chip as "Physical Memory Chip"
    participant Driver as "ch341a_spi.c / ft232all.cpp"
    participant HAL as "spi_controller.c"
    participant Protocol as "spi_nor_flash.c"
    participant GUI as "mainwindow.cpp (chipData)"

    Note over Chip, GUI: on_actionRead_triggered()
    Protocol->>HAL: SPI_CONTROLLER_Chip_Select_Low()
    Protocol->>HAL: SPI_CONTROLLER_Write_One_Byte(OPCODE_READ)
    HAL->>Driver: USB/MPSSE Command
    Driver->>Chip: Pin Toggle / Clocking
    Chip-->>Driver: Data Bits
    Driver-->>HAL: Byte Buffer
    HAL-->>Protocol: NBytes Buffer
    Protocol-->>GUI: append to chipData
    GUI->>GUI: hexEdit->setData(chipData)
```

### Sources:
* [IMSProg_programmer/mainwindow.cpp:117-142]()
* [IMSProg_programmer/spi_nor_flash.c:35-74]()
* [IMSProg_programmer/mainwindow.h:147-174]()
* [IMSProg_programmer/spi_controller.c:190-200]()