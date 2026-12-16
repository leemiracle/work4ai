<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/img/IMSProg_database_update.png](IMSProg_database_update/img/IMSProg_database_update.png)
- [IMSProg_database_update/main.cpp](IMSProg_database_update/main.cpp)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/main.cpp](IMSProg_programmer/main.cpp)

</details>



IMSProg is a comprehensive memory programming suite designed for a technical audience ranging from firmware engineers to hardware enthusiasts. The project is built around a modular, three-binary architecture that separates the core programming logic, database management, and maintenance utilities into distinct entities while sharing a unified hardware abstraction layer and chip database.

## System Components

The codebase is organized into three primary applications, managed by a top-level CMake configuration that orchestrates the build process for the entire suite [CMakeLists.txt:1-6]().

| Binary Name | Role | Core Technology |
| :--- | :--- | :--- |
| `IMSProg` | Main programmer application for R/W/E operations. | Qt, libusb, libftdi |
| `IMSProg_editor` | Chip database (IMSProg.Dat) management tool. | Qt, QStandardItemModel |
| `IMSProg_database_update` | Network utility for synchronizing chip definitions. | QtNetwork, SSL |

### Shared Data Infrastructure
All three applications rely on a central binary database file, `IMSProg.Dat`. The applications use a standardized path resolution strategy to locate this file, checking both system-wide directories (e.g., `/usr/share/imsprog`) and user-specific application data locations [IMSProg_programmer/main.cpp:45-56]().

## High-Level Architecture

The system follows a layered design, transitioning from high-level Qt GUI components down to low-level USB bit-banging drivers.

### Layered Design Diagram
This diagram illustrates how the software layers interact, from the user interface down to the physical USB hardware.

```mermaid
graph TD
    subgraph "Application Layer (Qt GUI)"
        IMSProg["IMSProg (Main UI)"]
        Editor["IMSProg_editor"]
        Updater["IMSProg_database_update"]
    end

    subgraph "Data & Logic Layer"
        DB[("IMSProg.Dat Database")]
        QHexEdit2["QHexEdit2 Buffer"]
        Protocols["Memory Protocols (SPI/I2C/MW)"]
    end

    subgraph "Hardware Abstraction Layer (HAL)"
        Dispatcher["spi_controller.c (Dispatcher)"]
        CH341["CH341A/CH347 Drivers"]
        FT232["FT232H (libftdi) Driver"]
    end

    IMSProg --> DB
    Editor --> DB
    Updater --> DB
    IMSProg --> QHexEdit2
    IMSProg --> Protocols
    Protocols --> Dispatcher
    Dispatcher --> CH341
    Dispatcher --> FT232
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:156-186](), [IMSProg_programmer/main.cpp:76-80](), [IMSProg_editor/main.cpp:97]()

## Modular Breakdown

### 1. Hardware Abstraction Layer (HAL)
The HAL provides a unified interface for different USB-to-Protocol bridges. It abstracts the complexities of `libusb` and `libftdi` behind a consistent API used by the memory protocols.
*   **Dispatcher:** `spi_controller.c` acts as the primary routing point for SPI commands.
*   **Backends:** Supports CH341A, CH347T, and FT232H (via MPSSE).
*   **For details, see [Hardware Abstraction Layer (HAL)](#2.1).**

### 2. Memory Protocol Implementations
Sitting above the HAL, this layer implements the specific command sets for various memory technologies. It translates high-level requests (like "Read Page") into sequences of SPI or I2C commands.
*   **SPI NOR/NAND:** Handled in `spi_nor_flash.c` [IMSProg_programmer/CMakeLists.txt:185]().
*   **EEPROM:** Specialized logic for I2C (24xxx) and MicroWire (93xxx) protocols.
*   **For details, see [Memory Protocol Implementations](#2.2).**

### 3. IMSProg Programmer Application
The flagship application provides the GUI for interacting with chips. It integrates the `QHexEdit2` widget for data visualization and manipulation [IMSProg_programmer/CMakeLists.txt:157-160]().
*   **Main Logic:** `mainwindow.cpp` manages the lifecycle of programming operations.
*   **Dialogs:** Extensive support for chip-specific features like SFDP, Status Registers, and Bad Block Management (BBM) [IMSProg_programmer/CMakeLists.txt:163-173]().
*   **For details, see [IMSProg Programmer Application](#3).**

## Data Flow: Code Entity Mapping

The following diagram bridges the functional requirements of a programming operation to the specific source files and classes responsible for the execution.

```mermaid
sequenceDiagram
    participant UI as "mainwindow.cpp"
    participant Buf as "qhexedit.cpp"
    participant Proto as "spi_nor_flash.c"
    participant HAL as "spi_controller.c"
    participant HW as "ch341a_spi.c / ft232all.cpp"

    UI->>Buf: readData() from UI Buffer
    UI->>Proto: snor_read_param() call
    Proto->>HAL: spi_nortransfer() dispatch
    HAL->>HW: Low-level USB Bulk/Control Transfer
    HW-->>UI: Update Progress Bar / Status
```
**Sources:** [IMSProg_programmer/mainwindow.cpp:94](), [IMSProg_programmer/spi_nor_flash.c:1](), [IMSProg_programmer/spi_controller.c:1](), [IMSProg_programmer/ft232all.cpp:1]()

## Build and Localization
The project uses `CMake` for cross-platform builds and `Qt Linguist` for internationalization.
*   **Build System:** The root `CMakeLists.txt` includes subdirectories for all three components [CMakeLists.txt:4-6]().
*   **I18n:** Nine languages are supported across the suite, with `.ts` files compiled to `.qm` during the build [IMSProg_programmer/CMakeLists.txt:136-152]().
*   **For details, see [Build System and CI/CD](#6) and [Localization and Internationalization](#5).**

---

