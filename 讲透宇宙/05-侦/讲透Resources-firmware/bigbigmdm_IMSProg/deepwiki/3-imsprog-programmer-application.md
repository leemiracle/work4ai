<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 3 IMSProg Programmer Application · fetched 2026-11-16 -->

# IMSProg Programmer Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/main.cpp](IMSProg_database_update/main.cpp)
- [IMSProg_programmer/dialogabout.cpp](IMSProg_programmer/dialogabout.cpp)
- [IMSProg_programmer/language/chipProgrammer_de_DE.ts](IMSProg_programmer/language/chipProgrammer_de_DE.ts)
- [IMSProg_programmer/language/chipProgrammer_es_ES.ts](IMSProg_programmer/language/chipProgrammer_es_ES.ts)
- [IMSProg_programmer/language/chipProgrammer_hu_HU.ts](IMSProg_programmer/language/chipProgrammer_hu_HU.ts)
- [IMSProg_programmer/language/chipProgrammer_it_IT.ts](IMSProg_programmer/language/chipProgrammer_it_IT.ts)
- [IMSProg_programmer/language/chipProgrammer_pt_BR.ts](IMSProg_programmer/language/chipProgrammer_pt_BR.ts)
- [IMSProg_programmer/language/chipProgrammer_ru_RU.ts](IMSProg_programmer/language/chipProgrammer_ru_RU.ts)
- [IMSProg_programmer/language/chipProgrammer_uk_UA.ts](IMSProg_programmer/language/chipProgrammer_uk_UA.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_CN.ts](IMSProg_programmer/language/chipProgrammer_zh_CN.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_TW.ts](IMSProg_programmer/language/chipProgrammer_zh_TW.ts)
- [IMSProg_programmer/main.cpp](IMSProg_programmer/main.cpp)
- [IMSProg_programmer/mainwindow.cpp](IMSProg_programmer/mainwindow.cpp)
- [IMSProg_programmer/mainwindow.h](IMSProg_programmer/mainwindow.h)
- [IMSProg_programmer/mainwindow.ui](IMSProg_programmer/mainwindow.ui)

</details>



The IMSProg Programmer application is the primary graphical interface for interacting with hardware programmers (CH341A, CH347T, and FT232H) to read, write, and manage various memory chips including SPI NOR Flash, SPI NAND Flash, and various EEPROMs. It provides a centralized hub for chip selection, hex data manipulation, and hardware operation execution.

### Window Layout and UI Components

The application is built using the Qt framework, with the `MainWindow` class serving as the central controller for the UI and operation pipelines. The layout is defined in `mainwindow.ui` and managed by `mainwindow.cpp`.

*   **Chip Selection Group:** A `QGroupBox` containing `QComboBox` widgets for selecting chip Type, Manufacturer, Name, and Size [IMSProg_programmer/mainwindow.ui:49-214]().
*   **Hardware Status:** A status bar that displays the current programmer type (e.g., "CH341A", "FT232H"), JEDEC ID, and CRC of the current buffer [IMSProg_programmer/mainwindow.cpp:64-72]().
*   **Hex Editor:** The central area features an integrated `QHexEdit` widget for direct manipulation of the `chipData` buffer [IMSProg_programmer/mainwindow.cpp:183-188]().
*   **Operation Toolbar:** Actions for standard operations: Detect, Read, Write, Erase, Verify, and Auto [IMSProg_programmer/mainwindow.ui:392-516]().

**Entity Mapping: UI to Code**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main Window"]
        B["Hex View"]
        C["Chip Selector"]
        D["Status Bar"]
    end

    subgraph "Code Entity Space"
        A1["class MainWindow"]
        B1["class QHexEdit"]
        C1["ui->comboBox_name"]
        D1["ui->statusBar"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -- "contains" --> B1
    A1 -- "manages" --> C1
    A1 -- "updates" --> D1
```
*Sources: [IMSProg_programmer/mainwindow.h:60-65](), [IMSProg_programmer/mainwindow.cpp:185-188](), [IMSProg_programmer/mainwindow.ui:176-205]().*

### Core Operation Pipeline

The application handles hardware operations through a structured pipeline. Most operations involve initializing the hardware via the HAL, performing the data transfer, and then closing the device handle.

1.  **Database Loading (`progInit`):** Upon startup or manual trigger, the application parses the binary `IMSProg.Dat` database into a `chip_data` structure array [IMSProg_programmer/mainwindow.h:157-174]().
2.  **Chip Detection:** Triggered by `on_actionDetect_triggered()`, this routine calls hardware-specific detection logic to identify JEDEC IDs and match them against the internal `chips` array [IMSProg_programmer/mainwindow.h:85]().
3.  **Data Buffering:** Memory contents are stored in `QByteArray chipData`. This buffer is synchronized with the `QHexEdit` widget for user visualization [IMSProg_programmer/mainwindow.h:147]().
4.  **Hardware Interaction:** The GUI calls functions from the `spi_controller.h` and `snorcmd_api.h` headers to perform SPI/I2C transactions [IMSProg_programmer/mainwindow.h:41-53]().

**Operation Execution Flow**

```mermaid
sequenceDiagram
    participant UI as MainWindow (GUI)
    participant BUF as chipData (QByteArray)
    participant HAL as spi_controller (C API)
    participant HW as Hardware (USB)

    UI->>HAL: ProgDeviceInit(type, chipType, speed)
    HAL->>HW: USB Command (Open)
    UI->>HAL: snor_read_param(...) / nand_page_read(...)
    HAL->>HW: SPI Transaction
    HW-->>HAL: Byte Stream
    HAL-->>UI: Data Buffer
    UI->>BUF: setDate(buffer)
    UI->>HAL: ProgDeviceClose()
```
*Sources: [IMSProg_programmer/mainwindow.cpp:180-182](), [IMSProg_programmer/mainwindow.h:49-52](), [IMSProg_programmer/mainwindow.h:147]().*

### Application Subsystems

The programmer application is divided into several specialized modules covered in detail in the child pages:

*   **Core Operations:** Details the `progInit` sequence, JEDEC detection logic, and the Read/Write/Erase/Verify pipeline. It also covers file format support (Binary, Intel HEX, and ASUS CAP). For details, see [Main Window and Core Operations](#3.1).
*   **Specialized Dialogs:** The application includes numerous auxiliary tools for advanced chip features, such as SFDP parsing, Status/Security Register editing, and NAND Bad Block Management (BBM). For details, see [Specialized Dialogs and Tools](#3.2).
*   **Hex Editor Integration:** Documents the integration of the `QHexEdit2` widget, including its undo/redo commands and how it manages large memory buffers efficiently. For details, see [Hex Editor Integration (QHexEdit2)](#3.3).

### Localization (i18n)

The application supports multiple languages via Qt's `QTranslator` system. During initialization in `main.cpp`, the application searches for `.qm` files matching the system locale (e.g., `chipProgrammer_ru_RU.ts`) in standard application data locations [IMSProg_programmer/main.cpp:23-43]().

Supported locales include:
*   Russian (ru_RU) [IMSProg_programmer/language/chipProgrammer_ru_RU.ts]()
*   German (de_DE) [IMSProg_programmer/language/chipProgrammer_de_DE.ts]()
*   Spanish (es_ES) [IMSProg_programmer/language/chipProgrammer_es_ES.ts]()
*   Portuguese (pt_BR) [IMSProg_programmer/language/chipProgrammer_pt_BR.ts]()
*   Italian (it_IT) [IMSProg_programmer/language/chipProgrammer_it_IT.ts]()
*   Ukrainian (uk_UA) [IMSProg_programmer/language/chipProgrammer_uk_UA.ts]()
*   Chinese (zh_CN/zh_TW) [IMSProg_programmer/language/chipProgrammer_zh_CN.ts]()
*   Hungarian (hu_HU) [IMSProg_programmer/language/chipProgrammer_hu_HU.ts]()

*Sources: [IMSProg_programmer/main.cpp:23-43](), [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:3]().*

---

