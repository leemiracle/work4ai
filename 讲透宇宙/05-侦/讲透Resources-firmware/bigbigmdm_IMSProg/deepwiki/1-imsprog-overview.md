<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 1 IMSProg Overview · fetched 2026-11-16 -->

# IMSProg Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml](IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml](IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/other/index.html](IMSProg_programmer/other/index.html)
- [IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml](IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml)
- [README.md](README.md)
- [rpm/imsprog.spec](rpm/imsprog.spec)

</details>



IMSProg is a comprehensive technical suite designed for reading, writing, and erasing EEPROM and Flash memory chips using low-cost USB programmers. It provides a specialized environment for handling various memory protocols including I2C, MicroWire, SPI, SPI NOR, and SPI NAND [README.md:16-19]().

The suite is primarily developed for Linux and macOS, utilizing the Qt framework (Qt5/Qt6) for its graphical interfaces and `libusb`/`libftdi` for hardware communication [README.md:49-61]().

### Project Components

IMSProg is architected as a collection of three distinct binaries that work together to manage the programming lifecycle:

1.  **IMSProg**: The primary application used for hardware operations (Read, Write, Verify, Erase) [README.md:32]().
2.  **IMSProg_editor**: A database management utility for modifying or adding new chip definitions to the system [README.md:34]().
3.  **IMSProg_database_update**: A networking utility that synchronizes the local chip definitions with a remote server [README.md:36-37]().

### System Architecture

The following diagram illustrates the relationship between the core applications and the shared data/hardware layers.

**System Component Interaction**
```mermaid
graph TD
    subgraph "User Space Applications"
        [IMSProg_Binary] --> |"Reads/Writes"| [IMSProg_Dat]
        [IMSProg_editor] --> |"Modifies"| [IMSProg_Dat]
        [IMSProg_database_update] --> |"Atomic Update"| [IMSProg_Dat]
    end

    subgraph "Data Layer"
        [IMSProg_Dat] --> |"Chip Params"| [SPI_Controller]
    end

    subgraph "Code Entity Space (HAL)"
        [SPI_Controller] --> [ch341a_spi_c]
        [SPI_Controller] --> [ch347_c]
        [SPI_Controller] --> [ft232all_cpp]
    end

    subgraph "Hardware Drivers"
        [ch341a_spi_c] --> [libusb]
        [ch347_c] --> [libusb]
        [ft232all_cpp] --> [libftdi]
    end
```
**Sources:** [README.md:30-37](), [IMSProg_programmer/CMakeLists.txt:156-186]()

### Supported Hardware

The suite abstracts the differences between several common USB-to-Serial/Parallel bridge chips, allowing them to function as universal memory programmers. For detailed specifications and wiring diagrams, see **[Supported Hardware Programmers](#1.2)**.

| Programmer Family | Revisions Supported | Interface Capabilities |
| :--- | :--- | :--- |
| **CH341A** | v1.2 (Black/Green), v1.7 | I2C, SPI, MicroWire (via adapter) |
| **CH347T** | v1.0, v1.1 | High-speed SPI, I2C |
| **FT232H** | v1.2 | Multi-Protocol Synchronous Serial Engine (MPSSE) |

**Sources:** [README.md:18-23](), [ChangeLog:1-2]()

### Software Logic Flow

When a user initiates an operation, the software traverses from the UI layer down to the bit-level hardware registers.

**Logic Traversal: UI to Hardware**
```mermaid
sequenceDiagram
    participant UI as "mainwindow_cpp"
    participant HAL as "spi_controller_c"
    participant Driver as "ch341a_spi_c / ft232all_cpp"
    participant USB as "libusb / libftdi"

    UI->>UI: on_actionDetect_triggered()
    UI->>HAL: spi_controller_command()
    HAL->>Driver: ch341a_spi_transfer()
    Driver->>USB: usb_bulk_write/read()
    Note over USB: Physical SPI Transaction
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:156-186]()

### Navigation and Setup

To begin using or developing for the IMSProg suite, refer to the following sub-pages:

*   **[Getting Started: Installation and Configuration](#1.1)**: Detailed build instructions for various Linux distributions (Debian, Fedora, OpenSUSE) and macOS, including dependency management and `udev` rule installation for non-root hardware access [README.md:43-142]().
*   **[Supported Hardware Programmers](#1.2)**: A technical guide to hardware selection, voltage levels (1.8V vs 3.3V/5V), and the specific limitations of each programmer revision [README.md:155-177]().

**Sources:** [README.md:43-142](), [IMSProg_programmer/CMakeLists.txt:1-110]()

---

