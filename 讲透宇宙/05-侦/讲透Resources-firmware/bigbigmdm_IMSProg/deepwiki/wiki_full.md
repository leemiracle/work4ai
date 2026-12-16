# Page: IMSProg Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)
- [build_all.sh](build_all.sh)
- [create_macos_appbundles.sh](create_macos_appbundles.sh)
- [uninstall.sh](uninstall.sh)

</details>



This guide provides technical instructions for building, installing, and configuring the IMSProg suite on Linux and macOS. The suite consists of three primary components: the main programmer (`IMSProg`), the chip database editor (`IMSProg_editor`), and the automated database updater (`IMSProg_database_update`).

## Build Dependencies

IMSProg requires a C++17 compliant compiler and several system libraries for hardware communication and GUI rendering. The build system is based on CMake and supports both Qt5 and Qt6.

### Linux (Debian/Ubuntu/Fedora)
The following packages are required for a successful build:
*   **Build Tools**: `cmake`, `g++`, `pkg-config`.
*   **Hardware Libraries**: `libusb-1.0`, `libftdi1`.
*   **GUI Framework**: `qtbase` (5 or 6) and `qttools` (for Linguist/translations).

**Sources:** [.github/workflows/build.yml:36-44](), [IMSProg_programmer/CMakeLists.txt:13-15]()

### macOS
Installation on macOS typically utilizes Homebrew for dependency management.
*   **Command**: `brew install qt@6 libusb pkg-config libftdi`
*   **Note**: The build script specifically looks for Homebrew paths like `/opt/homebrew/lib/pkgconfig` or `/usr/local/opt/qt`.

**Sources:** [.github/workflows/build.yml:130-133](), [IMSProg_programmer/CMakeLists.txt:30-42]()

---

## Build and Installation Process

The project provides a unified `build_all.sh` script to compile all three sub-projects sequentially.

### Automated Build (Linux/macOS)
1.  **Clone the repository.**
2.  **Execute the build script**:
    ```bash
    sudo ./build_all.sh
    ```
    *Note: Root privileges are required on Linux to install binaries to `/usr/bin` and reload `udev` rules.*

**Sources:** [build_all.sh:1-36]()

### Manual CMake Workflow
Each component can be built individually using the standard CMake workflow:
```bash
cmake -S . -B build/ -DCMAKE_BUILD_TYPE=Release
cmake --build build/ --parallel
cmake --install build/
```

### Installation Targets and Paths
The build system defines specific installation paths based on the operating system:

| Asset Type | Linux Default Path | macOS Default Path |
| :--- | :--- | :--- |
| Binaries | `/usr/bin` | `/usr/local/bin` |
| Database/Translations | `/usr/share/imsprog` | `/usr/local/share/imsprog` |
| Desktop Files | `/usr/share/applications` | N/A (Uses .app bundles) |
| Man Pages | `/usr/share/man/man1` | `/usr/local/share/man/man1` |
| Udev Rules | `/usr/lib/udev/rules.d` | N/A |

**Sources:** [IMSProg_programmer/CMakeLists.txt:45-62](), [IMSProg_editor/CMakeLists.txt:34-48](), [IMSProg_database_update/CMakeLists.txt:34-48]()

---

## Hardware Configuration (udev Rules)

On Linux, standard users do not have permission to access raw USB devices (CH341A, CH347, FT232H) by default. IMSProg provides a udev rules file to grant access via the `uaccess` tag.

### Applying Rules
The file `71-CH341.rules` must be placed in `/etc/udev/rules.d/`.

**Device IDs Managed:**
*   **CH341/CH347**: Vendor `1a86`, Products `5512` and `55db`.
*   **FT232H**: Vendor `0403`, Product `6014`.

**Sources:** [IMSProg_programmer/other/71-CH341.rules:1-5](), [build_all.sh:36]()

---

## Post-Installation & First Run

### Data Flow and Initialization
When `IMSProg` starts, it initializes the hardware backend through `ProgDeviceInit`. This function dispatches initialization calls to the specific driver based on the selected `deviceType`.

### Component Initialization Logic
The following diagram illustrates the relationship between the build system, the installed binaries, and the hardware initialization sequence.

**Build to Hardware Execution Flow**
```mermaid
graph TD
    subgraph "Build Space"
        CM["CMakeLists.txt"] -->|Compiles| B1["IMSProg (Programmer)"]
        CM -->|Compiles| B2["IMSProg_editor"]
        CM -->|Compiles| B3["IMSProg_database_update"]
    end

    subgraph "Execution Space (mainwindow.cpp)"
        B1 -->|Calls| PDI["ProgDeviceInit(deviceType, chipType)"]
        PDI -->|deviceType 0/1| CH341["ch341a_init()"]
        PDI -->|deviceType 2/3| CH347["ch347_spi_init()"]
        PDI -->|deviceType 4| FT232["initFt232h()"]
    end

    subgraph "Hardware Space"
        CH341 --> HW1["CH341A/B USB"]
        CH347 --> HW2["CH347T USB"]
        FT232 --> HW3["FT232H USB (MPSSE)"]
    end
```
**Sources:** [IMSProg_programmer/spi_controller.c:44-97](), [IMSProg_programmer/ft232all.cpp:70-93](), [IMSProg_programmer/CMakeLists.txt:156-186]()

### Configuration Files
IMSProg stores user-specific data and a local copy of the chip database in the home directory:
*   **Path**: `~/.local/share/imsprog/`
*   **Key Files**:
    *   `IMSProg.Dat`: The main binary chip database.
    *   `settings.ini`: Stores UI preferences and last-used hardware settings.

**Sources:** [uninstall.sh:35]()

---

## macOS Application Bundles
On macOS, the project uses a post-build script `create_macos_appbundles.sh` to wrap the command-line binaries into standard `.app` bundles.

1.  **Directory Structure**: Creates `Contents/MacOS` and `Contents/Resources` for each app.
2.  **Icon Generation**: Uses `sips` and `iconutil` to convert PNG/SVG assets into `.icns` format.
3.  **Info.plist**: Injects `CFBundleExecutable` and `CFBundleIconFile` keys using `PlistBuddy`.

**Sources:** [create_macos_appbundles.sh:7-62](), [.github/workflows/build.yml:150-179]()

### Summary of Binaries and Entities
The following diagram maps the high-level system components to their specific code implementations and configuration entities.

**System Entity Mapping**
```mermaid
classDiagram
    class IMSProg_Binaries {
        +IMSProg (Main UI)
        +IMSProg_editor (DB Edit)
        +IMSProg_database_update (Network)
    }
    
    class Hardware_Drivers {
        +ch341a_spi.c
        +ch347.c
        +ft232all.cpp
    }

    class Configuration_Entities {
        +71-CH341.rules (USB Access)
        +IMSProg.Dat (Binary DB)
        +chipProgrammer_*.ts (i18n)
    }

    IMSProg_Binaries --> Hardware_Drivers : Uses via spi_controller.c
    IMSProg_Binaries --> Configuration_Entities : Reads/Writes
```
**Sources:** [IMSProg_programmer/spi_controller.c:37-40](), [IMSProg_programmer/CMakeLists.txt:136-146](), [IMSProg_programmer/other/71-CH341.rules:1-5]()

---

# Page: Supported Hardware Programmers

# Supported Hardware Programmers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_editor/other/IMSProg_editor.desktop](IMSProg_editor/other/IMSProg_editor.desktop)
- [IMSProg_programmer/ch341a_gpio.c](IMSProg_programmer/ch341a_gpio.c)
- [IMSProg_programmer/ch341a_spi.c](IMSProg_programmer/ch341a_spi.c)
- [IMSProg_programmer/ch341a_spi.h](IMSProg_programmer/ch341a_spi.h)
- [IMSProg_programmer/ch347.c](IMSProg_programmer/ch347.c)
- [IMSProg_programmer/ch347.h](IMSProg_programmer/ch347.h)
- [IMSProg_programmer/ch34x_i2c.c](IMSProg_programmer/ch34x_i2c.c)
- [IMSProg_programmer/ch34x_i2c.h](IMSProg_programmer/ch34x_i2c.h)
- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/img/FT232H_45_3v3.png](IMSProg_programmer/img/FT232H_45_3v3.png)
- [IMSProg_programmer/img/FT232H_NAND_1v8.png](IMSProg_programmer/img/FT232H_NAND_1v8.png)
- [IMSProg_programmer/img/FT232H_NAND_3v3.png](IMSProg_programmer/img/FT232H_NAND_3v3.png)
- [IMSProg_programmer/img/FT232H_i2c_3v3.png](IMSProg_programmer/img/FT232H_i2c_3v3.png)
- [IMSProg_programmer/img/FT232H_i2c_5v0.png](IMSProg_programmer/img/FT232H_i2c_5v0.png)
- [IMSProg_programmer/img/FT232H_mw_3v3.png](IMSProg_programmer/img/FT232H_mw_3v3.png)
- [IMSProg_programmer/img/FT232H_spi_1v8.png](IMSProg_programmer/img/FT232H_spi_1v8.png)
- [IMSProg_programmer/img/FT232H_spi_2v5.png](IMSProg_programmer/img/FT232H_spi_2v5.png)
- [IMSProg_programmer/img/FT232H_spi_3v3.png](IMSProg_programmer/img/FT232H_spi_3v3.png)
- [IMSProg_programmer/img/ch347_45_3v3.png](IMSProg_programmer/img/ch347_45_3v3.png)
- [IMSProg_programmer/img/ch347_NAND_3v3.png](IMSProg_programmer/img/ch347_NAND_3v3.png)
- [IMSProg_programmer/img/ch347_i2c_3v3.png](IMSProg_programmer/img/ch347_i2c_3v3.png)
- [IMSProg_programmer/img/ch347_mv_3v3.png](IMSProg_programmer/img/ch347_mv_3v3.png)
- [IMSProg_programmer/img/ch347_spi_18_wson.png](IMSProg_programmer/img/ch347_spi_18_wson.png)
- [IMSProg_programmer/img/ch347_spi_1v8.png](IMSProg_programmer/img/ch347_spi_1v8.png)
- [IMSProg_programmer/img/ch347_spi_3v3.png](IMSProg_programmer/img/ch347_spi_3v3.png)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/other/IMSProg.desktop](IMSProg_programmer/other/IMSProg.desktop)
- [IMSProg_programmer/other/index.html](IMSProg_programmer/other/index.html)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)
- [README.md](README.md)
- [img/ch347_v1_1_150.png](img/ch347_v1_1_150.png)

</details>



IMSProg supports a range of USB-to-serial bridge controllers that implement SPI, I2C, and MicroWire protocols. The software interacts with these devices primarily through `libusb` and `libftdi` to perform low-level memory operations.

## Supported Families and Hardware Revisions

IMSProg classifies hardware into three main families based on the underlying chipset and driver implementation. The dispatcher function `ProgDeviceInit` in [IMSProg_programmer/spi_controller.c:44-97]() routes protocol requests to the appropriate backend.

| Family | Hardware Revisions | USB Vendor ID | USB Product ID | Supported Protocols |
| :--- | :--- | :--- | :--- | :--- |
| **CH341A** | v1.2 (Black/Green), v1.7 | `0x1A86` | `0x5512` | SPI NOR, SPI NAND, I2C, MicroWire, DataFlash |
| **CH347T** | v1.0, v1.1 | `0x1A86` | `0x55DB` | SPI NOR, SPI NAND, I2C, DataFlash |
| **FT232H** | v1.2 | `0x0403` | `0x6014` | SPI NOR, SPI NAND, I2C, MicroWire, DataFlash |

> [!NOTE]
> MicroWire (93Cxx) protocol is currently not supported by the CH347 family [README.md:166-168]().

### Sources:
- [README.md:21-23]() (Hardware identification)
- [IMSProg_programmer/spi_controller.c:44-97]() (Device initialization logic)
- [IMSProg_programmer/other/71-CH341.rules:4-5]() (USB IDs for udev)

---

## Hardware Driver Implementation

The system uses a layered architecture to abstract hardware differences from the high-level memory protocols.

### System Architecture to Code Mapping

The following diagram illustrates how the logical programmer types map to specific source entities and driver functions.

**Hardware Dispatcher Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        UserDevice["User Selected Device"]
    end

    subgraph "Code Entity Space (spi_controller.c)"
        PDI["ProgDeviceInit(deviceType, chipType, ...)"]
        PDC["ProgDeviceClose(deviceType)"]
    end

    subgraph "Backends"
        CH341A["ch341a_spi.c / ch341a_init()"]
        CH347T["ch347.c / ch347_spi_init()"]
        FT232H["ft232all.cpp / initFt232h()"]
    end

    UserDevice --> PDI
    PDI -- "case 0, 1" --> CH341A
    PDI -- "case 2, 3" --> CH347T
    PDI -- "case 4" --> FT232H
    PDC -- "case 4" --> CloseFT["closeFt232h()"]
```
**Sources:**
- [IMSProg_programmer/spi_controller.c:44-97]() (`ProgDeviceInit`)
- [IMSProg_programmer/spi_controller.c:99-127]() (`ProgDeviceClose`)

### CH341A Backend
The CH341A driver utilizes asynchronous USB transfers via `libusb` to maintain stable throughput. It uses a series of command constants (e.g., `CH341A_CMD_SPI_STREAM`) to communicate with the chip's internal engine [IMSProg_programmer/ch341a_spi.c:46-52]().

*   **SPI:** Managed via `ch341a_spi_send_command` [IMSProg_programmer/ch341a_spi.c:226-268]().
*   **I2C:** Implemented in `ch34x_i2c.c` using the `ch34x_CMD_I2C_STREAM` protocol [IMSProg_programmer/ch34x_i2c.c:50-52]().

### CH347T Backend
The CH347T is a high-speed successor to the CH341A. The driver in `ch347.c` handles SPI clock prescaling (up to 60MHz) and hardware/software Chip Select (CS) management [IMSProg_programmer/ch347.h:43-45]().

*   **Initialization:** Configures `SPI_Direction`, `SPI_Mode`, and `SPI_DataSize` (8-bit) [IMSProg_programmer/ch347.c:152-162]().
*   **Data Transfer:** Uses `ch347_spi_write_packet` and `ch347_spi_read_packet` for synchronous bulk transfers [IMSProg_programmer/ch347.c:22-91]().

### FT232H Backend
The FT232H driver uses the Multi-Protocol Synchronous Serial Engine (MPSSE). Unlike the WCH chips, pin assignments are manually defined in the source code [IMSProg_programmer/ft232all.cpp:31-48]().

**FT232H MPSSE Pin Configuration**
```mermaid
graph LR
    subgraph "ADBUS Pins"
        Pin0["ADBUS0 (SK/SCL)"]
        Pin1["ADBUS1 (DO/SDA_OUT)"]
        Pin2["ADBUS2 (DI/SDA_IN)"]
        Pin3["ADBUS3 (CS)"]
    end

    subgraph "MPSSE Logic"
        MPSSE["ft232all.cpp"]
        Dir["dirWrite = SCL | SDA_OUT"]
    end

    MPSSE --> Pin0
    MPSSE --> Pin1
    MPSSE --> Pin2
    MPSSE --> Pin3
    Dir -.-> Pin0
    Dir -.-> Pin1
```

*   **I2C Emulation:** Manually generates Start/Stop conditions by bit-banging the ADBUS state via MPSSE command `0x80` [IMSProg_programmer/ft232all.cpp:157-203]().
*   **SPI Speed:** Configurable via `ft232hSetSpeedSPI`, setting the MPSSE clock divisor [IMSProg_programmer/ft232all.cpp:269-291]().

### Sources:
- [IMSProg_programmer/ch341a_spi.c:79-93]() (CH341A transfer queues)
- [IMSProg_programmer/ch347.c:137-150]() (CH347 frequency control)
- [IMSProg_programmer/ft232all.cpp:70-93]() (FT232H MPSSE init)

---

## Wiring and Connectivity

Hardware must be connected to the programmer according to the chip type. IMSProg provides specific wiring diagrams for different voltages and packages.

### Connection Requirements

| Chip Type | Connection Method |
| :--- | :--- |
| **24xxx / 25xxx** | Direct insertion into PCB slots [README.md:156-157](). |
| **93xxx (MicroWire)** | Requires `93xxx adapter` inserted into `25xxx` slot [README.md:158-160](). |
| **AT45DBxxx** | Requires `SOP-8 DIP-8` adapter inserted into `45xxx` adapter [README.md:160-162](). |
| **SPI NAND** | Requires `WSON-8 DIP-8` adapter [README.md:163-164](). |
| **1.8V Chips** | Requires a `1.8 volt adapter` to prevent overvoltage [README.md:174-177](). |

### Pinout Reference (FT232H)
The FT232H implementation uses the following ADBUS mapping:
*   **SK (Clock):** ADBUS0 [IMSProg_programmer/ft232all.cpp:38]()
*   **DO (Data Out):** ADBUS1 [IMSProg_programmer/ft232all.cpp:39]()
*   **DI (Data In):** ADBUS2 [IMSProg_programmer/ft232all.cpp:40]()
*   **CS (Chip Select):** ADBUS3 [IMSProg_programmer/ft232all.cpp:41]()

### Sources:
- [README.md:155-185]() (Adapter and connection instructions)
- [IMSProg_programmer/ft232all.cpp:31-48]() (Pin definitions)
- [IMSProg_programmer/other/index.html:125-138]() (HTML documentation for adapters)

---

# Page: Architecture Overview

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

# Page: Hardware Abstraction Layer (HAL)

# Hardware Abstraction Layer (HAL)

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
- [IMSProg_programmer/dialogcompare.cpp](IMSProg_programmer/dialogcompare.cpp)
- [IMSProg_programmer/dialognandsecurity.cpp](IMSProg_programmer/dialognandsecurity.cpp)
- [IMSProg_programmer/ft232all.cpp](IMSProg_programmer/ft232all.cpp)
- [IMSProg_programmer/ft232all.h](IMSProg_programmer/ft232all.h)
- [IMSProg_programmer/mw_eeprom.c](IMSProg_programmer/mw_eeprom.c)
- [IMSProg_programmer/other/71-CH341.rules](IMSProg_programmer/other/71-CH341.rules)
- [IMSProg_programmer/spi_controller.c](IMSProg_programmer/spi_controller.c)
- [IMSProg_programmer/spi_controller.h](IMSProg_programmer/spi_controller.h)

</details>



The Hardware Abstraction Layer (HAL) in IMSProg provides a unified interface for the higher-level memory protocols to communicate with various USB programmer hardware. It abstracts the specifics of USB communication, vendor-specific commands, and bit-level protocol emulation (MPSSE or Bit-bang).

## Overview and Dispatching

The core of the HAL is the SPI controller dispatcher, primarily implemented in `spi_controller.c`. This layer acts as a router, taking high-level requests (like "Initialize Device" or "Write Byte") and directing them to the specific driver backend based on the `deviceType` selected in the UI.

### Device Routing Logic
The function `ProgDeviceInit` is the primary entry point for hardware setup. It routes initialization calls to the CH341A, CH347T, or FT232H backends based on the following mapping:

| `deviceType` | Hardware Target | Backend Function |
| :--- | :--- | :--- |
| 0 | CH341A v1.2 | `ch341a_init` [IMSProg_programmer/spi_controller.c:50-52]() |
| 1 | CH341A v1.7 | `ch341a_init` [IMSProg_programmer/spi_controller.c:53-55]() |
| 2 | CH347T v1.0 | `ch347_spi_init` [IMSProg_programmer/spi_controller.c:56-58]() |
| 3 | CH347T v1.1 | `ch347_spi_init` [IMSProg_programmer/spi_controller.c:59-61]() |
| 4 | FT232H v1.2 | `initFt232h` [IMSProg_programmer/spi_controller.c:62-68]() |

### Code-to-System Mapping: Initialization Flow
This diagram illustrates how the `spi_controller.c` dispatcher connects the Natural Language concepts of "Programmers" to the specific C entities in the codebase.

Title: IMSProg Hardware Dispatcher Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects Programmer Type"]
        Action["Initialize Hardware"]
    end

    subgraph "Code Entity Space (spi_controller.c)"
        Dispatch["ProgDeviceInit(deviceType, chipType, i2cSpeed)"]
        Close["ProgDeviceClose(deviceType)"]
    end

    subgraph "Driver Backends"
        CH341["ch341a_spi.c: ch341a_init()"]
        CH347["ch347.c: ch347_spi_init()"]
        FTDI["ft232all.cpp: initFt232h()"]
    end

    UserChoice --> Dispatch
    Dispatch -- "case 0/1" --> CH341
    Dispatch -- "case 2/3" --> CH347
    Dispatch -- "case 4" --> FTDI
    Action --> Dispatch
```
**Sources:** [IMSProg_programmer/spi_controller.c:44-97](), [IMSProg_programmer/spi_controller.c:99-127]()

---

## CH341A and CH347T Drivers

The CH34x series drivers handle communication with WCH (WinChipHead) chips using `libusb`. 

*   **CH341A:** Uses a stream-based command protocol (e.g., `CH341A_CMD_SPI_STREAM` [IMSProg_programmer/ch341a_spi.c:49]()) for SPI and I2C. It manages asynchronous USB transfers via `libusb_submit_transfer` to maintain high throughput [IMSProg_programmer/ch341a_spi.c:157-181]().
*   **CH347T:** A higher-speed successor supporting clock speeds up to 60MHz [IMSProg_programmer/ch347.h:43](). It uses a packetized protocol where commands like `CH347_CMD_SPI_RD_WR` are wrapped with length headers [IMSProg_programmer/ch347.c:22-51]().
*   **I2C Support:** Both chips share logic in `ch34x_i2c.c` to handle EEPROM-specific addressing (1-byte vs 2-byte) and algorithm codes [IMSProg_programmer/ch34x_i2c.c:81-118]().

For details, see [CH341A and CH347T Drivers](#2.1.1).

**Sources:** [IMSProg_programmer/ch341a_spi.c:46-63](), [IMSProg_programmer/ch347.c:175-202](), [IMSProg_programmer/ch34x_i2c.c:59-160]()

---

## FT232H MPSSE Driver

The FT232H driver utilizes the Multi-Protocol Synchronous Serial Engine (MPSSE) to emulate hardware protocols.

*   **MPSSE Mode:** The driver switches the FTDI chip into `BITMODE_MPSSE` [IMSProg_programmer/ft232all.cpp:89]() to allow direct control of the clock and data lines using low-level opcodes.
*   **Protocol Emulation:** It manually constructs I2C Start/Stop conditions by manipulating pin states (e.g., pulling SDA low while SCL is high) [IMSProg_programmer/ft232all.cpp:157-175]().
*   **Speed Control:** Supports configurable clock divisors for both SPI and I2C [IMSProg_programmer/ft232all.cpp:117-146]().

For details, see [FT232H MPSSE Driver](#2.1.2).

**Sources:** [IMSProg_programmer/ft232all.cpp:70-93](), [IMSProg_programmer/ft232all.cpp:178-203]()

---

## GPIO Bit-Bang Layer

For protocols that the USB chips do not support natively in hardware (like MicroWire 93xxx series), IMSProg implements a GPIO bit-bang layer.

### Bit-Bang Architecture
The system uses a `gpio_cmd` structure [IMSProg_programmer/bitbang_microwire.c:29]() containing function pointers for `gpio_setbits` and `gpio_getbits`. This allows the same MicroWire logic to run on any supported hardware by simply swapping the underlying GPIO pin toggle functions.

Title: Bit-Bang Abstraction Mapping
```mermaid
graph LR
    subgraph "Protocol Logic (bitbang_microwire.c)"
        MW_Read["Read_EEPROM_3wire_param"]
        Data1["data_1()"]
        Clk1["clock_1()"]
    end

    subgraph "Function Pointer Table (bb_func)"
        SetBits["gpio_setbits"]
        GetBits["gpio_getbits"]
    end

    subgraph "Hardware Implementation"
        CH341_GPIO["ch341a_gpio.c: ch341a_set_pins()"]
        FT232_GPIO["ft232all.cpp: ft232h_set_gpio()"]
    end

    MW_Read --> Data1
    MW_Read --> Clk1
    Data1 --> SetBits
    Clk1 --> SetBits
    SetBits --> CH341_GPIO
    SetBits --> FT232_GPIO
```

**Sources:** [IMSProg_programmer/bitbang_microwire.c:55-113](), [IMSProg_programmer/bitbang_microwire.c:272-328](), [IMSProg_programmer/mw_eeprom.c:1-20]()

---

## OS Integration (udev)

To allow non-root users to access the programmer hardware on Linux, the project provides udev rules. These rules match the Vendor IDs (VID) and Product IDs (PID) of the supported chips and apply the `uaccess` tag.

| Chip | VID | PID | Rule Location |
| :--- | :--- | :--- | :--- |
| CH341A | `1a86` | `5512` | [IMSProg_programmer/other/71-CH341.rules:4]() |
| CH347 | `1a86` | `55db` | [IMSProg_programmer/other/71-CH341.rules:4]() |
| FT232H | `0403` | `6014` | [IMSProg_programmer/other/71-CH341.rules:5]() |

**Sources:** [IMSProg_programmer/other/71-CH341.rules:1-6]()

---

# Page: CH341A and CH347T Drivers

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

# Page: FT232H MPSSE Driver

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

# Page: Memory Protocol Implementations

# Memory Protocol Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/bitbang_microwire.c](IMSProg_programmer/bitbang_microwire.c)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/mw_eeprom.c](IMSProg_programmer/mw_eeprom.c)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



This page provides a high-level overview of the protocol-level implementations within the IMSProg suite. These implementations bridge the gap between the Hardware Abstraction Layer (HAL) and the application-level chip operations. IMSProg supports a wide variety of serial memory protocols including SPI NOR, SPI NAND, DataFlash, I2C, and MicroWire.

### Protocol Architecture Overview

The protocol layer is responsible for translating generic memory operations (Read, Write, Erase) into specific command sequences (Opcodes) defined by the chip's communication standard.

#### Entity Relationship: Natural Language to Code
The following diagram maps high-level memory protocols to their primary implementation files and core API functions.

```mermaid
graph TD
    subgraph "Memory Protocols"
        NOR["SPI NOR Flash"]
        NAND["SPI NAND Flash"]
        DF["DataFlash (AT45)"]
        I2C["I2C EEPROM (24xxx)"]
        MW["MicroWire (93xxx)"]
    end

    subgraph "Code Entity Space"
        SNOR_C["spi_nor_flash.c"]
        SNOR_H["snorcmd_api.h"]
        I2C_C["ch34x_i2c.c"]
        MW_C["bitbang_microwire.c"]
        MW_WRAP["mw_eeprom.c"]
    end

    NOR --> SNOR_C
    NAND --> SNOR_C
    DF --> SNOR_C
    I2C --> I2C_C
    MW --> MW_C

    SNOR_C -- "Exports" --> SNOR_H
    MW_C -- "Used by" --> MW_WRAP
    
    style SNOR_C stroke-width:2px
    style I2C_C stroke-width:2px
    style MW_C stroke-width:2px
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:4-28](), [IMSProg_programmer/snorcmd_api.h:16-53](), [IMSProg_programmer/bitbang_microwire.c:1-27](), [IMSProg_programmer/mw_eeprom.c:1-25]()

---

### SPI NOR Flash Protocol
The SPI NOR implementation is the most common protocol used in IMSProg. It handles standard JEDEC-compliant chips using common opcodes like `0x9F` (RDID), `0x02` (Page Program), and `0xD8` (Sector Erase) [IMSProg_programmer/spi_nor_flash.c:37-47](). It also manages complex tasks such as 4-byte addressing for high-capacity chips (>128Mbit) and unprotecting status register bits to allow writing [IMSProg_programmer/spi_nor_flash.c:145-159]().

For details, see [SPI NOR Flash Protocol](#2.2.1).

**Sources:** [IMSProg_programmer/spi_nor_flash.c:37-66](), [IMSProg_programmer/spi_nor_flash.c:225-242]()

---

### SPI NAND Flash Protocol
Unlike NOR flash, SPI NAND requires a two-stage process for reading and writing. Data must first be moved between the NAND array and a cache register before being transferred to the host [IMSProg_programmer/snorcmd_api.h:41-49](). This protocol also includes logic for Bad Block Management (BBM) and hardware ECC (Error Correction Code) handling [IMSProg_programmer/snorcmd_api.h:50-52]().

For details, see [SPI NAND Flash Protocol](#2.2.2).

**Sources:** [IMSProg_programmer/snorcmd_api.h:41-52](), [IMSProg_programmer/dialogbbm.cpp:62-84]()

---

### I2C and MicroWire EEPROM Protocols
These protocols are used for smaller serial EEPROMs:
*   **I2C (24xxx):** Implemented primarily for CH341A/CH347 hardware, supporting various addressing modes (1-byte vs 2-byte) based on chip capacity.
*   **MicroWire (93xxx):** Implemented via GPIO bit-banging [IMSProg_programmer/bitbang_microwire.c:3-7](). It supports both 8-bit and 16-bit organization modes, manually toggling CLK, DI, DO, and CS lines [IMSProg_programmer/mw_eeprom.c:46-53]().
*   **DataFlash (AT45):** A specialized SPI protocol with non-standard page sizes (e.g., 528 bytes), handled via specific functions like `at45_read_param` [IMSProg_programmer/snorcmd_api.h:36-40]().

For details, see [I2C EEPROM and MicroWire EEPROM Protocols](#2.2.3).

**Sources:** [IMSProg_programmer/bitbang_microwire.c:272-328](), [IMSProg_programmer/mw_eeprom.c:46-68](), [IMSProg_programmer/snorcmd_api.h:36-40]()

---

### Protocol Interaction Flow
The following diagram illustrates how the `spi_controller` dispatches calls to specific protocol implementations based on the chip type.

```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant Disp as "spi_controller.c"
    participant NOR as "spi_nor_flash.c"
    participant MW as "bitbang_microwire.c"

    App->>Disp: "ProgDeviceInit()"
    Note over Disp: "Identify Protocol Type"
    
    alt "Is SPI NOR"
        App->>NOR: "snor_read_param()"
        NOR->>Disp: "SPI_CONTROLLER_Read_NByte()"
    else "Is MicroWire"
        App->>MW: "Read_EEPROM_3wire_param()"
        MW->>Disp: "ch341a_gpio_setbits() / getbits()"
    end
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:195-196](), [IMSProg_programmer/bitbang_microwire.c:58-67](), [IMSProg_programmer/mw_eeprom.c:55-57](), [IMSProg_programmer/dialogsecurity.cpp:124-137]()

---

# Page: SPI NOR Flash Protocol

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

# Page: SPI NAND Flash Protocol

# SPI NAND Flash Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



The SPI NAND Flash protocol implementation in IMSProg manages the unique requirements of NAND memory, which differ significantly from standard SPI NOR Flash. This includes handling a two-stage data transfer process, managing Error Correction Code (ECC) engines, detecting factory-marked bad blocks, and addressing the Out-Of-Bounds (OOB) or "spare" areas used for metadata and ECC parity.

## Data Flow: Two-Stage Read/Write

Unlike NOR Flash, which allows direct random access to memory, SPI NAND requires data to be moved through an internal cache register.

### Page Read Process
Reading data from the NAND array involves two distinct SPI operations:
1.  **Page Data Read (Array to Cache):** The `0x13` opcode triggers the transfer of a physical page from the NAND array to the internal cache register [IMSProg_programmer/spi_nor_flash.c:380-384]().
2.  **Read from Cache (Cache to Host):** Once the data is in the cache, the `0x03` (Read) or `0x0B` (Fast Read) opcode is used to clock the data out to the programmer [IMSProg_programmer/spi_nor_flash.c:395-401]().

### Page Write Process
Writing data follows a similar two-stage sequence:
1.  **Load Program Data (Host to Cache):** The `0x02` opcode loads data from the host into the internal cache [IMSProg_programmer/spi_nor_flash.c:486-490]().
2.  **Program Execute (Cache to Array):** The `0x10` opcode initiates the physical programming of the cache contents into the NAND array [IMSProg_programmer/spi_nor_flash.c:498-502]().

### NAND Read/Write Pipeline
The following diagram illustrates the interaction between host functions and the NAND hardware cache.

**Title: SPI NAND Data Transfer Pipeline**
```mermaid
sequenceDiagram
    participant H as Host (nand_page_read)
    participant C as NAND Cache Register
    participant A as NAND Array
    
    Note over H, A: READ SEQUENCE
    H->>A: Opcode 0x13 (Page Data Read)
    A->>C: Transfer Page to Cache
    H->>H: nand_wait_ready()
    H->>C: Opcode 0x03 (Read from Cache)
    C->>H: Return Data Bytes
    
    Note over H, A: WRITE SEQUENCE
    H->>H: nand_write_enable()
    H->>C: Opcode 0x02 (Load Program Data)
    H->>A: Opcode 0x10 (Program Execute)
    H->>H: nand_wait_ready()
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:378-406](), [IMSProg_programmer/spi_nor_flash.c:476-508]()

## Core NAND Functions

The NAND implementation is encapsulated in `spi_nor_flash.c` and exposed via `snorcmd_api.h`.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `nand_page_read` | Reads a single page. | Executes `0x13` followed by `0x03` [IMSProg_programmer/spi_nor_flash.c:378-406](). |
| `nand_page_write` | Writes a single page. | Executes `0x02` followed by `0x10` [IMSProg_programmer/spi_nor_flash.c:476-508](). |
| `nand_block_read` | Loops over pages in a block. | Iterates using `nand_page_read` [IMSProg_programmer/spi_nor_flash.c:408-428](). |
| `nand_block_write` | Loops over pages in a block. | Iterates using `nand_page_write` [IMSProg_programmer/spi_nor_flash.c:510-530](). |
| `nand_checkBadBlock` | Checks for Bad Block Markers. | Reads the first byte of the spare area (OOB) [IMSProg_programmer/spi_nor_flash.c:575-601](). |
| `nand_ECCEnable` | Enables internal ECC. | Sets Bit 4 of Configuration Register (`0xB0`) [IMSProg_programmer/spi_nor_flash.c:532-552](). |

**Sources:** [IMSProg_programmer/spi_nor_flash.c:378-601](), [IMSProg_programmer/snorcmd_api.h:41-52]()

## Bad Block Management (BBM)

NAND Flash chips often ship with factory-marked bad blocks. IMSProg handles this through the `nand_checkBadBlock` function, which reads the specific offset in the spare area where manufacturers place the Bad Block Marker (BBM) — typically the first byte of the OOB area [IMSProg_programmer/spi_nor_flash.c:575-601]().

In the GUI, the `DialogBBM` class provides a scanning utility that iterates through all blocks and populates a table of corrupted areas by calling `nand_checkBadBlock` for each block index [IMSProg_programmer/dialogbbm.cpp:45-94]().

**Sources:** [IMSProg_programmer/spi_nor_flash.c:575-601](), [IMSProg_programmer/dialogbbm.cpp:62-84]()

## Register Management and ECC

SPI NAND chips use specific registers (Configuration, Status, and Protection) located at internal addresses (e.g., `0xA0`, `0xB0`, `0xC0`).

### ECC Control
Internal ECC is critical for data integrity but may need to be disabled for raw data recovery.
*   **Enable:** `nand_ECCEnable` writes to register `0xB0` to set the ECC-E bit [IMSProg_programmer/spi_nor_flash.c:532-552]().
*   **Disable:** `nand_ECCDisable` clears the same bit [IMSProg_programmer/spi_nor_flash.c:554-573]().

### NAND Status Register Dialog
The `DialogNANDSr` class provides a visual interface for these registers. It reads registers `0x0F` (Get Features) and displays bitwise status for WIP (Write In Progress), WEL (Write Enable Latch), and ECC status [IMSProg_programmer/dialognandsr.cpp:90-120]().

**Title: NAND Register Logic Mapping**
```mermaid
graph TD
    subgraph "Code Entities"
        F1["nand_ECCEnable()"]
        F2["nand_ECCDisable()"]
        D1["DialogNANDSr::on_pushButton_read_clicked()"]
    end

    subgraph "Hardware Protocol"
        OP1["Opcode 0x1F (Set Features)"]
        OP2["Opcode 0x0F (Get Features)"]
        REG["Reg 0xB0 (Configuration)"]
        BIT["Bit 4 (ECC-E)"]
    end

    F1 --> OP1
    F2 --> OP1
    OP1 --> REG
    REG --> BIT
    D1 --> OP2
    OP2 --> REG
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:532-573](), [IMSProg_programmer/dialognandsr.cpp:94-98]()

## Security and OTP Handling
For chips supporting One-Time Programmable (OTP) regions or security registers, IMSProg uses specialized sequences. The `DialogSecurity` class manages these via `securCommands` structures that map manufacturer-specific opcodes (e.g., Winbond vs. EON) to the `SPI_CONTROLLER` API [IMSProg_programmer/dialogsecurity.cpp:41-85]().

**Sources:** [IMSProg_programmer/dialogsecurity.cpp:41-85](), [IMSProg_programmer/spi_nor_flash.c:193-222]()

---

# Page: I2C EEPROM and MicroWire EEPROM Protocols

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

# Page: IMSProg Programmer Application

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

# Page: Main Window and Core Operations

# Main Window and Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/dialogabout.cpp](IMSProg_programmer/dialogabout.cpp)
- [IMSProg_programmer/dialogabout.h](IMSProg_programmer/dialogabout.h)
- [IMSProg_programmer/hexutility.cpp](IMSProg_programmer/hexutility.cpp)
- [IMSProg_programmer/hexutility.h](IMSProg_programmer/hexutility.h)
- [IMSProg_programmer/mainwindow.cpp](IMSProg_programmer/mainwindow.cpp)
- [IMSProg_programmer/mainwindow.h](IMSProg_programmer/mainwindow.h)
- [IMSProg_programmer/mainwindow.ui](IMSProg_programmer/mainwindow.ui)
- [IMSProg_programmer/searchdialog.cpp](IMSProg_programmer/searchdialog.cpp)
- [IMSProg_programmer/searchdialog.h](IMSProg_programmer/searchdialog.h)

</details>



The `MainWindow` class serves as the primary controller for the IMSProg application, managing the lifecycle of hardware operations, the central data buffer, and the orchestration of the chip database. It integrates the `QHexEdit` widget for direct memory visualization and handles the transition between the high-level UI and the low-level Hardware Abstraction Layer (HAL).

## Initialization and Database Parsing

The application initializes by loading configuration settings and parsing the binary chip database (`IMSProg.Dat`).

### Operation: `progInit`
The `progInit()` function is responsible for loading the chip database into the `chips` array of `chip_data` structures [IMSProg_programmer/mainwindow.h:157-174](). It resolves the database path by checking the user's local data directory before falling back to system-wide paths like `/usr/share/IMSProg/IMSProg.Dat` [IMSProg_programmer/mainwindow.cpp:244-275]().

The function iterates through the binary file, reading 68-byte records and populating UI components:
*   **`comboBox_man`**: Populated with unique manufacturer names [IMSProg_programmer/mainwindow.cpp:281-297]().
*   **`chips` Array**: Stores technical parameters such as JEDEC IDs, chip size, page size, and algorithm codes [IMSProg_programmer/mainwindow.cpp:302-316]().

### Configuration Loading
During constructor execution [IMSProg_programmer/mainwindow.cpp:48-210](), the application reads `config.ini` to restore:
*   **Programmer Type**: Sets the active hardware backend (CH341A, CH347T, or FT232H) [IMSProg_programmer/mainwindow.cpp:153-168]().
*   **Last Directory**: Restores the last used file path for Open/Save actions [IMSProg_programmer/mainwindow.cpp:150-152]().
*   **Geometry**: Restores window size and position [IMSProg_programmer/mainwindow.cpp:169-174]().

**Sources:** [IMSProg_programmer/mainwindow.cpp:48-210](), [IMSProg_programmer/mainwindow.cpp:244-320](), [IMSProg_programmer/mainwindow.h:157-174]().

## Core Operation Pipeline

Hardware operations follow a structured pipeline involving device initialization, data transfer, and UI feedback.

### JEDEC Detection
Triggered by `on_actionDetect_triggered()`, the application attempts to identify the connected chip via its JEDEC ID. It calls `ProgDeviceInit()` followed by protocol-specific identification functions (e.g., `snor_get_id` for SPI Flash) [IMSProg_programmer/mainwindow.cpp:510-530](). If a match is found in the `chips` database, the UI automatically selects the corresponding Type, Manufacturer, and Name [IMSProg_programmer/mainwindow.cpp:550-580]().

### Operation Execution Flow
Most core operations (Read, Write, Erase, Verify) follow this sequence:
1.  **Safety Lock**: `doNotDisturb()` is called to disable UI interactions [IMSProg_programmer/mainwindow.cpp:1086-1110]().
2.  **HAL Init**: `ProgDeviceInit()` opens the USB handle for the selected programmer [IMSProg_programmer/mainwindow.cpp:665]().
3.  **Data Loop**: Operations iterate over chip addresses in blocks or pages, calling `QCoreApplication::processEvents()` to keep the UI responsive [IMSProg_programmer/mainwindow.cpp:710]().
4.  **HAL Cleanup**: `ProgDeviceClose()` releases the hardware [IMSProg_programmer/mainwindow.cpp:760]().
5.  **Safety Release**: `doNotDisturbCancel()` re-enables the UI [IMSProg_programmer/mainwindow.cpp:1112-1135]().

### Entity Association: UI to Hardware Dispatch
The following diagram illustrates how `MainWindow` signals bridge to the underlying C-based HAL.

| UI Action / Entity | Logic Method (C++) | HAL / Driver Entity (C) |
| :--- | :--- | :--- |
| `actionRead` | `on_actionRead_triggered` | `snor_read_param`, `ch34x_i2c_read` |
| `actionWrite` | `on_actionWrite_triggered` | `snor_write_param`, `ch34x_i2c_write` |
| `actionErase` | `on_actionErase_triggered` | `snor_block_erase`, `snor_chip_erase` |
| `actionDetect` | `on_actionDetect_triggered` | `snor_get_id`, `spi_set_cs_low/high` |

**Sources:** [IMSProg_programmer/mainwindow.cpp:507-620](), [IMSProg_programmer/mainwindow.cpp:640-780](), [IMSProg_programmer/mainwindow.cpp:1086-1135]().

## Buffer Management (`chipData`)

The application maintains a central `QByteArray` named `chipData` to store the memory image [IMSProg_programmer/mainwindow.h:147]().

*   **Synchronization**: The `hexEdit` widget (of type `QHexEdit`) is linked to `chipData` via `hexEdit->setData(chipData)` [IMSProg_programmer/mainwindow.cpp:186]().
*   **Verification Buffer**: A secondary buffer `oldChipData` is used during "Verify" and "Compare" operations to hold data read from the chip for comparison against the current buffer [IMSProg_programmer/mainwindow.h:147]().
*   **CRC32 Calculation**: `getCRC32()` from `hexutility.cpp` is used to generate checksums of the buffer for data integrity checks [IMSProg_programmer/hexutility.cpp:61-139]().

**Sources:** [IMSProg_programmer/mainwindow.h:141-155](), [IMSProg_programmer/mainwindow.cpp:136-141](), [IMSProg_programmer/hexutility.cpp:61-139]().

## File Format Support

IMSProg supports various binary and hexadecimal formats for importing and exporting chip data.

| Format | Implementation | Description |
| :--- | :--- | :--- |
| **Binary (.bin)** | Standard `QFile` I/O | Direct raw byte-for-byte read/write of the `chipData` buffer. |
| **Intel HEX (.hex)** | `on_actionImport_from_Intel_HEX_triggered` | Parses records for address and data, populating `chipData` [IMSProg_programmer/mainwindow.cpp:1250-1300](). |
| **ASUS CAP (.cap)** | `on_actionExtract_from_ASUS_CAP_triggered` | Strips the 2048-byte (0x800) header typical of ASUS UEFI capsules before loading [IMSProg_programmer/mainwindow.cpp:1320-1350](). |

**Sources:** [IMSProg_programmer/mainwindow.cpp:1240-1360]().

## UI Safety and Concurrency

To prevent race conditions and application crashes during long-running USB transfers, `MainWindow` implements a "Do Not Disturb" mechanism.

### Method: `doNotDisturb`
This function disables the main toolbar, menu bar, and chip selection combo boxes [IMSProg_programmer/mainwindow.cpp:1086-1110](). It specifically checks the `isHalted` flag, allowing the user to click the "Stop" button to abort operations safely [IMSProg_programmer/mainwindow.cpp:1137-1145]().

### Data Flow: Operation Pipeline
```mermaid
graph TD
    subgraph "User Interface (mainwindow.cpp)"
        A["on_actionWrite_triggered"] --> B["doNotDisturb()"]
        B --> C["ProgDeviceInit()"]
        C --> D{"Loop: Page Write"}
    end

    subgraph "Hardware Abstraction (spi_controller.c)"
        D --> E["snor_write_param()"]
        E --> F["USB Transfer (libusb)"]
    end

    subgraph "Event Handling"
        D --> G["QCoreApplication::processEvents()"]
        G --> H{"isHalted?"}
        H -- "Yes" --> I["Abort Loop"]
        H -- "No" --> D
    end

    I --> J["ProgDeviceClose()"]
    D -- "Success" --> J
    J --> K["doNotDisturbCancel()"]
```

**Sources:** [IMSProg_programmer/mainwindow.cpp:1086-1110](), [IMSProg_programmer/mainwindow.cpp:1112-1135](), [IMSProg_programmer/mainwindow.cpp:1137-1145]().

---

# Page: Specialized Dialogs and Tools

# Specialized Dialogs and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialogabout.ui](IMSProg_programmer/dialogabout.ui)
- [IMSProg_programmer/dialogbbm.cpp](IMSProg_programmer/dialogbbm.cpp)
- [IMSProg_programmer/dialogbbm.ui](IMSProg_programmer/dialogbbm.ui)
- [IMSProg_programmer/dialogcompare.cpp](IMSProg_programmer/dialogcompare.cpp)
- [IMSProg_programmer/dialogcompare.ui](IMSProg_programmer/dialogcompare.ui)
- [IMSProg_programmer/dialogfill.cpp](IMSProg_programmer/dialogfill.cpp)
- [IMSProg_programmer/dialogfill.h](IMSProg_programmer/dialogfill.h)
- [IMSProg_programmer/dialogfill.ui](IMSProg_programmer/dialogfill.ui)
- [IMSProg_programmer/dialoginfo.cpp](IMSProg_programmer/dialoginfo.cpp)
- [IMSProg_programmer/dialoginfo.h](IMSProg_programmer/dialoginfo.h)
- [IMSProg_programmer/dialoginfo.ui](IMSProg_programmer/dialoginfo.ui)
- [IMSProg_programmer/dialognandsecurity.cpp](IMSProg_programmer/dialognandsecurity.cpp)
- [IMSProg_programmer/dialognandsecurity.h](IMSProg_programmer/dialognandsecurity.h)
- [IMSProg_programmer/dialognandsecurity.ui](IMSProg_programmer/dialognandsecurity.ui)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)
- [IMSProg_programmer/dialogrp.cpp](IMSProg_programmer/dialogrp.cpp)
- [IMSProg_programmer/dialogrp.ui](IMSProg_programmer/dialogrp.ui)
- [IMSProg_programmer/dialogsecurity.cpp](IMSProg_programmer/dialogsecurity.cpp)
- [IMSProg_programmer/dialogsecurity.ui](IMSProg_programmer/dialogsecurity.ui)
- [IMSProg_programmer/dialogsetaddr.cpp](IMSProg_programmer/dialogsetaddr.cpp)
- [IMSProg_programmer/dialogsetaddr.ui](IMSProg_programmer/dialogsetaddr.ui)
- [IMSProg_programmer/dialogsfdp.cpp](IMSProg_programmer/dialogsfdp.cpp)
- [IMSProg_programmer/dialogsfdp.h](IMSProg_programmer/dialogsfdp.h)
- [IMSProg_programmer/dialogsfdp.ui](IMSProg_programmer/dialogsfdp.ui)
- [IMSProg_programmer/dialogsp.cpp](IMSProg_programmer/dialogsp.cpp)
- [IMSProg_programmer/dialogsp.ui](IMSProg_programmer/dialogsp.ui)
- [IMSProg_programmer/dialogsr.cpp](IMSProg_programmer/dialogsr.cpp)
- [IMSProg_programmer/dialogsr.h](IMSProg_programmer/dialogsr.h)
- [IMSProg_programmer/searchdialog.ui](IMSProg_programmer/searchdialog.ui)
- [IMSProg_programmer/snorcmd_api.h](IMSProg_programmer/snorcmd_api.h)
- [IMSProg_programmer/spi_controller.h](IMSProg_programmer/spi_controller.h)
- [IMSProg_programmer/spi_nor_flash.c](IMSProg_programmer/spi_nor_flash.c)

</details>



This page documents the auxiliary dialogs and specialized tools within the IMSProg programmer application. These components handle protocol-specific features such as Serial Flash Discoverable Parameters (SFDP) parsing, NAND status monitoring, Bad Block Management (BBM), and data manipulation utilities like block filling and address setting.

## Dialog and Hardware Interaction Overview

The specialized dialogs bridge the gap between the high-level Qt GUI and the low-level SPI/I2C controllers. Most dialogs follow a pattern of initializing the hardware via `ProgDeviceInit` and then executing specific opcodes defined in `snorcmd_api.h`.

### Data Flow Architecture

Title: Specialized Dialog Data Flow
```mermaid
graph TD
    subgraph "GUI Layer (Qt)"
        DialogSFDP["DialogSFDP (SFDP Reader)"]
        DialogNANDSr["DialogNANDSr (NAND Status)"]
        DialogSecurity["DialogSecurity (Security Regs)"]
        DialogBBM["DialogBBM (Bad Block Mgmt)"]
    end

    subgraph "Core API"
        SnorAPI["snorcmd_api.h / spi_nor_flash.c"]
    end

    subgraph "Hardware Layer"
        HAL["spi_controller.c"]
        CH341["ch341a_spi.c"]
        CH347["ch347.c"]
    end

    DialogSFDP -->|Calls| SnorAPI
    DialogNANDSr -->|Direct SPI| HAL
    DialogSecurity -->|Direct SPI| HAL
    DialogBBM -->|nand_checkBadBlock| SnorAPI
    SnorAPI --> HAL
    HAL --> CH341
    HAL --> CH347
```
**Sources:** [IMSProg_programmer/spi_nor_flash.c:24-25](), [IMSProg_programmer/dialogsfdp.h:21-25](), [IMSProg_programmer/dialognandsr.cpp:87-98]()

---

## Flash Diagnostics and Metadata Tools

### SFDP Reader (DialogSFDP)
`DialogSFDP` implements the JEDEC JESD216 standard for Serial Flash Discoverable Parameters. It allows the programmer to query the chip for its internal capabilities without relying solely on the local database.

*   **Operation**: It sends opcode `0x5a` (Read SFDP) followed by a 24-bit address (0x000000) and one dummy byte [IMSProg_programmer/dialogsfdp.cpp:95-99]().
*   **Parsing**: It identifies the "SFDP" signature and parses the parameter headers to extract:
    *   Minimum and Maximum VCC [IMSProg_programmer/dialogsfdp.cpp:141-146]().
    *   Chip and Block sizes [IMSProg_programmer/dialogsfdp.cpp:160-166]().
    *   Supported SPI modes (Single, Dual, Quad) [IMSProg_programmer/dialogsfdp.cpp:171-173]().
*   **Visual Feedback**: Uses a `legendPrint` function to highlight basic, extended, and manufacturer-specific areas in a hex dump [IMSProg_programmer/dialogsfdp.cpp:41-54]().

**Sources:** [IMSProg_programmer/dialogsfdp.cpp:56-176](), [IMSProg_programmer/dialogsfdp.h:30-57]()

### Status Register Editor (DialogSR)
Allows manual modification of SPI NOR Status Registers (SR1, SR2, SR3).
*   **Implementation**: Uses `snor_read_rg` and `snor_write_rg` from `spi_nor_flash.c` [IMSProg_programmer/spi_nor_flash.c:189-222]().
*   **Functionality**: Users can toggle bits like WIP (Write In Progress), WEL (Write Enable Latch), and Block Protection (BP0-BP2) [IMSProg_programmer/spi_nor_flash.c:67-74]().

### NAND Status and Parameter Reader (DialogNANDSr)
Specifically for SPI NAND, this dialog reads the internal status registers and the **Parameter Page**.
*   **Parameter Page**: Uses the `0x13` opcode to load the parameter page into the chip's internal cache, then `0x03` to read it into the host [IMSProg_programmer/dialognandsr.cpp:150-162]().
*   **ONFI Support**: Checks for the "ONFI" signature at the start of the buffer [IMSProg_programmer/dialognandsr.cpp:170]().
*   **Register Mapping**: Maps specific bits to GUI `QLineEdit` fields using a regex-based filter `lineEdit_sr\d+` [IMSProg_programmer/dialognandsr.cpp:58-67]().

**Sources:** [IMSProg_programmer/dialognandsr.cpp:70-170](), [IMSProg_programmer/dialognandsr.h:30-46]()

---

## Security and Memory Management

### Security Register Manager (DialogSecurity)
Handles specialized "Security Registers" (OTP areas) found in many modern SPI Flash chips (Winbond, Gigadevice, MXIC, etc.).
*   **Command Patterns**: Maintains a `securCommands` table containing opcodes for `RDSCUR` (Read), `WRSCUR` (Write), and `ERSCUR` (Erase) for different manufacturers [IMSProg_programmer/dialogsecurity.cpp:41-49]().
*   **Algorithm Selection**: Maps chip IDs to specific register layouts (number of registers, size, and address offsets) [IMSProg_programmer/dialogsecurity.cpp:50-85]().
*   **Data View**: Integrates a `QHexEdit` widget to allow direct editing of the security register content before writing [IMSProg_programmer/dialogsecurity.cpp:104-110]().

**Sources:** [IMSProg_programmer/dialogsecurity.cpp:37-111](), [IMSProg_programmer/dialogsecurity.h:23-35]()

### Bad Block Management (DialogBBM)
Crucial for SPI NAND operations, this tool scans the flash for manufacturer bad block markers.
*   **Scanning**: Iterates through blocks and calls `nand_checkBadBlock` [IMSProg_programmer/snorcmd_api.h:52]().
*   **Marker Detection**: Typically checks the first byte of the Spare Area (OOB) in the first page of a block.

---

## Utility Dialogs

### Data Manipulation
| Dialog | Class | Purpose |
| :--- | :--- | :--- |
| **Compare** | `DialogCompare` | Performs a byte-by-byte comparison between the `chipData` buffer and the physical chip. |
| **Fill** | `DialogFill` | Fills a specified range in the hex editor with a constant byte value or a pattern. |
| **Set Address** | `DialogSetAddr` | Moves the cursor in the `QHexEdit` widget to a specific offset. |

### Connection Info (DialogInfo)
Provides visual wiring diagrams to the user based on the selected chip type and programmer hardware.
*   **Logic**: Uses `setChip` and `setProgrammer` to select the correct `QPixmap` from resources [IMSProg_programmer/dialoginfo.cpp:128-185]().
*   **Supported Visuals**: Includes diagrams for CH341A (v1.2/v1.7), CH347T, and FT232H at various voltages (1.8V, 3.3V, 5.0V) [IMSProg_programmer/dialoginfo.cpp:24-70]().

**Sources:** [IMSProg_programmer/dialoginfo.cpp:1-122](), [IMSProg_programmer/dialoginfo.h:24-91]()

---

## Mapping Code Entities to System Tools

Title: Code Entity to Tool Mapping
```mermaid
classDiagram
    class DialogSFDP {
        +on_pushButton_clicked()
        +legendPrint()
        -programmerType
    }
    class DialogSecurity {
        +setAlgorithm()
        +on_toolButton_read_clicked()
        -curCommands
        -curSettings
    }
    class DialogInfo {
        +setChip()
        +setProgrammer()
        -pix25v718
        -pix24x347_3v3_0
    }
    class DialogNANDSr {
        +on_pushButton_read_clicked()
        -setLineEditFilter()
    }

    DialogSFDP ..> snorcmd_api : uses
    DialogSecurity ..> QHexEdit : contains
    DialogNANDSr ..> spi_controller : direct_access
```
**Sources:** [IMSProg_programmer/dialogsfdp.cpp:24-34](), [IMSProg_programmer/dialogsecurity.cpp:37-40](), [IMSProg_programmer/dialoginfo.h:31-68](), [IMSProg_programmer/dialognandsr.cpp:30-46]()

---

# Page: Hex Editor Integration (QHexEdit2)

# Hex Editor Integration (QHexEdit2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/dialogabout.cpp](IMSProg_programmer/dialogabout.cpp)
- [IMSProg_programmer/mainwindow.cpp](IMSProg_programmer/mainwindow.cpp)
- [IMSProg_programmer/mainwindow.h](IMSProg_programmer/mainwindow.h)
- [IMSProg_programmer/mainwindow.ui](IMSProg_programmer/mainwindow.ui)
- [IMSProg_programmer/qhexedit2/src/chunks.cpp](IMSProg_programmer/qhexedit2/src/chunks.cpp)
- [IMSProg_programmer/qhexedit2/src/chunks.h](IMSProg_programmer/qhexedit2/src/chunks.h)
- [IMSProg_programmer/qhexedit2/src/color_manager.cpp](IMSProg_programmer/qhexedit2/src/color_manager.cpp)
- [IMSProg_programmer/qhexedit2/src/color_manager.h](IMSProg_programmer/qhexedit2/src/color_manager.h)
- [IMSProg_programmer/qhexedit2/src/commands.cpp](IMSProg_programmer/qhexedit2/src/commands.cpp)
- [IMSProg_programmer/qhexedit2/src/commands.h](IMSProg_programmer/qhexedit2/src/commands.h)
- [IMSProg_programmer/qhexedit2/src/qhexedit.cpp](IMSProg_programmer/qhexedit2/src/qhexedit.cpp)
- [IMSProg_programmer/qhexedit2/src/qhexedit.h](IMSProg_programmer/qhexedit2/src/qhexedit.h)
- [IMSProg_programmer/resource.qrc](IMSProg_programmer/resource.qrc)

</details>



The IMSProg programmer integrates **QHexEdit2**, a specialized binary editor widget, to provide a high-performance view and interface for manipulating raw chip data. It serves as the bridge between the hardware-level buffers and the user interface.

## Core Architecture

The hex editor is not a simple text box but a complex widget based on a "chunk-based" memory management system. This allows IMSProg to handle very large flash images (e.g., SPI NAND) without loading the entire dataset into contiguous RAM for every edit operation.

### Data Storage and Efficiency
The integration uses a tiered storage approach:
1.  **`QByteArray chipData`**: The primary buffer in `MainWindow` that stores the data read from or prepared for the hardware [IMSProg_programmer/mainwindow.h:147]().
2.  **`Chunks` Class**: The storage backend for the widget. It uses a `QIODevice` interface to access data. When a user edits a byte, `Chunks` creates a local 4KB copy (a "chunk") to track modifications without altering the original source immediately [IMSProg_programmer/qhexedit2/src/chunks.h:24-36]().
3.  **`UndoStack`**: Manages `QUndoCommand` objects to provide multi-step undo/redo functionality [IMSProg_programmer/qhexedit2/src/commands.h:28-44]().

### Code Entity Mapping: Editor Components
The following diagram maps the high-level editor features to their respective implementation classes in the `qhexedit2/src` directory.

| System Concept | Code Entity (Class/Struct) | File Reference |
| :--- | :--- | :--- |
| **Main Widget** | `QHexEdit` | [IMSProg_programmer/qhexedit2/src/qhexedit.h:78]() |
| **Memory Backend** | `Chunks` | [IMSProg_programmer/qhexedit2/src/chunks.h:47]() |
| **Data Segment** | `struct Chunk` | [IMSProg_programmer/qhexedit2/src/chunks.h:40]() |
| **Undo/Redo Logic** | `UndoStack` | [IMSProg_programmer/qhexedit2/src/commands.h:46]() |
| **Visual Styling** | `ColorManager` | [IMSProg_programmer/qhexedit2/src/color_manager.h:80]() |

**Sources:** [IMSProg_programmer/qhexedit2/src/qhexedit.h:78-154](), [IMSProg_programmer/qhexedit2/src/chunks.h:24-45](), [IMSProg_programmer/qhexedit2/src/commands.h:46-61]().

## Hardware Synchronization Flow

When a hardware operation (Read/Write) occurs, data must flow between the physical chip, the `chipData` buffer, and the `QHexEdit` widget.

### Data Flow Diagram: Hardware to UI
This diagram illustrates how data retrieved via the HAL is propagated to the Hex Editor.

```mermaid
graph TD
    subgraph "Hardware Layer"
        HAL["spi_controller / ch341a_spi"]
    end

    subgraph "Application Layer (MainWindow)"
        Buffer["chipData (QByteArray)"]
        OldBuffer["oldChipData (QByteArray)"]
    end

    subgraph "UI Layer (QHexEdit2)"
        Widget["QHexEdit Widget"]
        Backend["Chunks Storage"]
    end

    HAL -- "Read Operation" --> Buffer
    Buffer -- "setData()" --> Widget
    Widget -- "Internal Update" --> Backend
    Backend -- "dataChanged()" --> Widget
```
**Sources:** [IMSProg_programmer/mainwindow.cpp:185-186](), [IMSProg_programmer/mainwindow.h:147](), [IMSProg_programmer/qhexedit2/src/qhexedit.cpp:243-248]().

### Synchronization Points
*   **Initialization**: During `MainWindow` construction, the `hexEdit` widget is instantiated and linked to `chipData` [IMSProg_programmer/mainwindow.cpp:185-186]().
*   **Loading Data**: When a file is opened or a chip is read, `hexEdit->setData(chipData)` is called to refresh the view [IMSProg_programmer/mainwindow.cpp:186]().
*   **Applying Edits**: If a user modifies bytes in the editor, the `data()` method of `QHexEdit` retrieves the modified stream from the `Chunks` backend to update `chipData` before a "Write" operation [IMSProg_programmer/qhexedit2/src/qhexedit.cpp:250-253]().

## Highlighting and Search

### Color Management
The `ColorManager` class handles the visual representation of different data states. It prioritizes colors in the following order:
1.  **Selection**: Data currently highlighted by the user.
2.  **Highlighting**: Bytes that have been changed but not yet saved (stored in `Chunk::dataChanged`) [IMSProg_programmer/qhexedit2/src/color_manager.cpp:129-137]().
3.  **User Areas**: Custom ranges defined by the application.
4.  **Standard Colors**: Default colors for Address, Hex, and ASCII areas [IMSProg_programmer/qhexedit2/src/color_manager.cpp:150-164]().

### Search and Replace
The widget provides high-level search APIs that operate directly on the `Chunks` backend to maintain performance:
*   **`indexOf()`**: Searches forward for a `QByteArray` pattern [IMSProg_programmer/qhexedit2/src/chunks.cpp:194-207]().
*   **`lastIndexOf()`**: Searches backward from a specific position [IMSProg_programmer/qhexedit2/src/chunks.cpp:209-225]().

IMSProg triggers these via the `on_actionFind_Replace_triggered()` slot in the main window [IMSProg_programmer/mainwindow.h:100]().

**Sources:** [IMSProg_programmer/qhexedit2/src/color_manager.cpp:126-148](), [IMSProg_programmer/qhexedit2/src/chunks.cpp:194-225]().

## Configuration and Display
The editor's appearance is configured in `MainWindow::MainWindow` to ensure readability:
*   **Font**: Set to `Monospace, 10` for fixed-width alignment [IMSProg_programmer/mainwindow.cpp:183-184]().
*   **Address Width**: Dynamically calculated based on the size of the loaded chip [IMSProg_programmer/qhexedit2/src/qhexedit.cpp:114-125]().
*   **Layout**: The widget is embedded into `ui->frame` and responds to resize events to adjust the number of bytes shown per line [IMSProg_programmer/mainwindow.cpp:185]().

**Sources:** [IMSProg_programmer/mainwindow.cpp:183-188](), [IMSProg_programmer/qhexedit2/src/qhexedit.cpp:31-70]().

---

# Page: Chip Database (IMSProg.Dat)

# Chip Database (IMSProg.Dat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml](IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml](IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)
- [IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml](IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml)
- [rpm/imsprog.spec](rpm/imsprog.spec)

</details>



The `IMSProg.Dat` file serves as the central source of truth for the entire IMSProg suite. It is a compact binary database containing technical specifications, timing parameters, and command sets for thousands of EEPROM, Flash, and DataFlash chips. This shared resource ensures that the programmer, editor, and updater applications operate on a consistent set of device definitions.

### System Role and Resolution Strategy
The system employs a dual-path resolution strategy to balance system-wide defaults with user-specific updates. When an application starts, it searches for the database in two primary locations:
1.  **System-wide:** Typically `/usr/share/imsprog/IMSProg.Dat`. This is the read-only default installed by the package manager.
2.  **User-specific:** `~/.local/share/imsprog/IMSProg.Dat`. This location is used for updates and manual edits, allowing the software to function without root permissions [ChangeLog:95-99]().

### Database Interaction Flow
The following diagram illustrates how the three main components of the suite interact with the binary database.

**Component Interaction with IMSProg.Dat**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Online Server"]
        B["User Interface"]
        C["Hardware Device"]
    end

    subgraph "Code Entity Space"
        D["IMSProg_database_update"]
        E["IMSProg_editor"]
        F["IMSProg_programmer"]
        G[("IMSProg.Dat (Binary)")]
    end

    A -- "HTTP Download" --> D
    D -- "Atomic Write" --> G
    E -- "QStandardItemModel" --> G
    F -- "progInit()" --> G
    F -- "ProgDeviceInit()" --> C
    B -- "Modify Records" --> E
    B -- "Trigger Operations" --> F
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:144-145](), [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml:20-30](), [IMSProg_programmer/dialognandsr.cpp:87-87]()

---

### Database Record Format
The database consists of a series of fixed-length **68-byte (0x44)** records. Each record contains all necessary metadata for a specific chip, including its JEDEC ID, storage capacity, and the specific communication algorithm required.

| Offset | Field Description | Type/Size |
| :--- | :--- | :--- |
| `0x00` | Chip Type / Manufacturer / Name | String (Null-terminated) |
| `0x30` | JEDEC ID Byte 1 | 1 Byte |
| `0x31` | JEDEC ID Byte 2 | 1 Byte |
| `0x32` | JEDEC ID Byte 3 | 1 Byte |
| `0x34` | Chip Size (in bytes) | 4 Bytes (Little Endian) |
| `0x3A` | Type Code (e.g., SPI, I2C) | 1 Byte |
| `0x3B` | Algorithm Code | 1 Byte |
| `0x43` | VCC Voltage | 1 Byte |

For a full breakdown of every bit-field and flag, see [Database Record Format and Field Reference](#4.1).

**Sources:** [IMSProg_programmer/database/IMSProg.Dat:1-5]() (Binary structure analysis).

---

### Management Tools

#### IMSProg_editor
The editor provides a graphical interface to view, modify, and extend the chip database. It maps the raw binary records to a `QStandardItemModel`, allowing users to add new chips by defining their parameters or importing them from CSV files. It also handles the serialization of these records back into the `0x44` byte format.

For details, see [IMSProg_editor: Database Editor Application](#4.2).

#### IMSProg_database_update
This utility maintains the currency of the database by synchronizing with an external web server. It performs a background download, validates the record count, and replaces the user's local `IMSProg.Dat` copy. This ensures users have access to the latest chip definitions without needing to manually edit binary files.

For details, see [IMSProg_database_update: Online Update Utility](#4.3).

**Sources:** [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml:19-30](), [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml:19-30](), [ChangeLog:22-23]()

---

# Page: Database Record Format and Field Reference

# Database Record Format and Field Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_editor/delegates.cpp](IMSProg_editor/delegates.cpp)
- [IMSProg_editor/delegates.h](IMSProg_editor/delegates.h)
- [IMSProg_editor/ezp_chip_editor.cpp](IMSProg_editor/ezp_chip_editor.cpp)
- [IMSProg_editor/ezp_chip_editor.h](IMSProg_editor/ezp_chip_editor.h)
- [IMSProg_editor/main.cpp](IMSProg_editor/main.cpp)
- [IMSProg_programmer/database/IMSProg.Dat](IMSProg_programmer/database/IMSProg.Dat)
- [IMSProg_programmer/dialognandsr.cpp](IMSProg_programmer/dialognandsr.cpp)
- [IMSProg_programmer/dialognandsr.h](IMSProg_programmer/dialognandsr.h)
- [IMSProg_programmer/dialognandsr.ui](IMSProg_programmer/dialognandsr.ui)

</details>



This page provides a detailed technical specification of the `IMSProg.Dat` binary database format. The database serves as the central source of truth for chip parameters across the IMSProg suite, including the programmer, editor, and update utility [IMSProg_editor/main.cpp:77-78]().

## Record Structure Overview

The database is composed of fixed-length binary records. Each record is exactly **68 bytes (0x44)** in size [IMSProg_editor/ezp_chip_editor.cpp:172](). Records are stored contiguously without padding between them.

### Data Flow: Binary to GUI Model
The following diagram illustrates how the `ezp_chip_editor` parses the raw binary data into the internal `chip_data` structure and the `QStandardItemModel` for display.

**Figure 1: Database Parsing Data Flow**
```mermaid
graph TD
    subgraph "File System"
        DB_FILE["IMSProg.Dat (Binary)"]
    end

    subgraph "IMSProg_editor Logic"
        READ["on_actionOpen_triggered()"]
        PARSE["Record Parsing Loop (0x44 steps)"]
        STRUCT["struct chip_data chips[2000]"]
    end

    subgraph "Qt GUI Space"
        MODEL["QStandardItemModel"]
        VIEW["QTableView"]
    end

    DB_FILE -->|file.readAll()| READ
    READ -->|data[recNo * 0x44 + offset]| PARSE
    PARSE -->|Populate fields| STRUCT
    STRUCT -->|setItem()| MODEL
    MODEL -->|Display| VIEW
```
**Sources:** [IMSProg_editor/ezp_chip_editor.cpp:89-175](), [IMSProg_editor/ezp_chip_editor.h:47-62]()

---

## Field Reference Table

The following table defines the byte offsets and purposes for every field within a single 68-byte record.

| Offset (Hex) | Size (Bytes) | Field Name | Description / Logic |
|:---|:---|:---|:---|
| `0x00 - 0x0F` | 16 | **Chip Type** | ASCII string (e.g., `SPI_FLASH`, `SPI_NAND`) terminated by a comma or null [IMSProg_editor/ezp_chip_editor.cpp:98-104](). |
| `0x10 - 0x2F` | 32 | **Manufacturer** | ASCII string terminated by a comma or null [IMSProg_editor/ezp_chip_editor.cpp:111-117](). |
| `0x30` | 1 | **JEDEC Size ID** | The third byte of the JEDEC ID (Capacity ID) [IMSProg_editor/ezp_chip_editor.cpp:132](). |
| `0x31` | 1 | **JEDEC Device ID** | The second byte of the JEDEC ID [IMSProg_editor/ezp_chip_editor.cpp:133](). |
| `0x32` | 1 | **JEDEC Manuf ID** | The first byte of the JEDEC ID [IMSProg_editor/ezp_chip_editor.cpp:134](). |
| `0x34 - 0x37` | 4 | **Chip Size** | Little-endian 32-bit integer representing total capacity in bytes [IMSProg_editor/ezp_chip_editor.cpp:136-143](). |
| `0x38 - 0x39` | 2 | **Sector Size** | Little-endian 16-bit integer [IMSProg_editor/ezp_chip_editor.cpp:145-148](). |
| `0x3A` | 1 | **Type Code** | Hexadecimal code identifying the chip protocol family [IMSProg_editor/ezp_chip_editor.cpp:150-151](). |
| `0x3B` | 1 | **Algorithm Code** | Specifies the specific programming algorithm to use [IMSProg_editor/ezp_chip_editor.cpp:152-153](). |
| `0x3C - 0x3D` | 2 | **Delay** | Little-endian 16-bit integer for protocol timing delays [IMSProg_editor/ezp_chip_editor.cpp:154-158](). |
| `0x3E` | 1 | **Extended Flags** | Addressing flags (e.g., 4-byte addressing for SPI > 16MB) [IMSProg_editor/ezp_chip_editor.cpp:159-160](). |
| `0x3F - 0x40` | 2 | **EEPROM Info** | Reserved/EEPROM specific parameters [IMSProg_editor/ezp_chip_editor.cpp:161-164](). |
| `0x42` | 1 | **EEPROM Pages** | Page configuration for EEPROM types [IMSProg_editor/ezp_chip_editor.cpp:165-166](). |
| `0x43` | 1 | **VCC Voltage** | Voltage level code: `0x00`=3.3V, `0x01`=1.8V, `0x02`=5.0V, `0x03`=2.5V [IMSProg_editor/ezp_chip_editor.cpp:167-171](). |

**Sources:** [IMSProg_editor/ezp_chip_editor.cpp:98-172](), [IMSProg_programmer/database/IMSProg.Dat:1]()

---

## Detailed Field Implementation

### JEDEC ID Construction
The JEDEC ID is stored in the database in a non-standard order compared to the physical read sequence. The application reconstructs the display string as follows:
`"0x" + bytePrint(ManufacturerID) + bytePrint(DeviceID) + bytePrint(SizeID)` [IMSProg_editor/ezp_chip_editor.cpp:135]().

### Voltage Codes (VCC)
The byte at offset `0x43` is mapped to human-readable strings via a lookup in the editor:
*   `0x00` -> `3.3 V`
*   `0x01` -> `1.8 V`
*   `0x02` -> `5.0 V`
*   `0x03` -> `2.5 V`

**Sources:** [IMSProg_editor/ezp_chip_editor.cpp:168-171](), [IMSProg_editor/delegates.cpp:54-62]()

### Chip Type Delegation
The editor uses `chTypeDelegate` to ensure only valid protocol types are entered into the `0x00` field. Supported types include:
*   `SPI_FLASH`
*   `25_EEPROM`
*   `93_EEPROM`
*   `24_EEPROM`
*   `95_EEPROM`
*   `45_EEPROM`
*   `SPI_NAND`

**Sources:** [IMSProg_editor/delegates.cpp:20-32](), [IMSProg_editor/ezp_chip_editor.h:46]()

---

## Technical Mapping: Logic to Fields

This diagram maps the high-level concepts used in the GUI to the specific offsets in the `IMSProg.Dat` record.

**Figure 2: GUI Concept to Binary Offset Mapping**
```mermaid
classDiagram
    class DatabaseRecord {
        +Offset 0x00: chipTypeTxt (16 bytes)
        +Offset 0x10: chipManuf (32 bytes)
        +Offset 0x30: JEDEC_Size
        +Offset 0x31: JEDEC_Device
        +Offset 0x32: JEDEC_Manufacturer
        +Offset 0x34: chipSize (uint32_le)
        +Offset 0x3A: typeCode_HEX
        +Offset 0x3B: algorithmCode
        +Offset 0x43: VCC_Code
    }

    class chip_data_struct {
        <<struct>>
        +QString chipManuf
        +QString chipName
        +QString chipJedecID
        +QString chipVCC
    }

    DatabaseRecord --|> chip_data_struct : "Parsed via on_actionOpen_triggered"
```
**Sources:** [IMSProg_editor/ezp_chip_editor.h:47-61](), [IMSProg_editor/ezp_chip_editor.cpp:98-172]()

---

# Page: IMSProg_editor: Database Editor Application

# IMSProg_editor: Database Editor Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_editor/delegates.cpp](IMSProg_editor/delegates.cpp)
- [IMSProg_editor/delegates.h](IMSProg_editor/delegates.h)
- [IMSProg_editor/ezp_chip_editor.cpp](IMSProg_editor/ezp_chip_editor.cpp)
- [IMSProg_editor/ezp_chip_editor.h](IMSProg_editor/ezp_chip_editor.h)
- [IMSProg_editor/ezp_chip_editor.ui](IMSProg_editor/ezp_chip_editor.ui)
- [IMSProg_editor/language/chipEditor_de_DE.ts](IMSProg_editor/language/chipEditor_de_DE.ts)
- [IMSProg_editor/language/chipEditor_es_ES.ts](IMSProg_editor/language/chipEditor_es_ES.ts)
- [IMSProg_editor/language/chipEditor_hu_HU.ts](IMSProg_editor/language/chipEditor_hu_HU.ts)
- [IMSProg_editor/language/chipEditor_it_IT.ts](IMSProg_editor/language/chipEditor_it_IT.ts)
- [IMSProg_editor/language/chipEditor_pt_BR.ts](IMSProg_editor/language/chipEditor_pt_BR.ts)
- [IMSProg_editor/language/chipEditor_ru_RU.ts](IMSProg_editor/language/chipEditor_ru_RU.ts)
- [IMSProg_editor/language/chipEditor_uk_UA.ts](IMSProg_editor/language/chipEditor_uk_UA.ts)
- [IMSProg_editor/language/chipEditor_zh_CN.ts](IMSProg_editor/language/chipEditor_zh_CN.ts)
- [IMSProg_editor/language/chipEditor_zh_TW.ts](IMSProg_editor/language/chipEditor_zh_TW.ts)
- [IMSProg_editor/main.cpp](IMSProg_editor/main.cpp)

</details>



The `IMSProg_editor` is a standalone GUI utility designed to manage the `IMSProg.Dat` binary database. It provides a spreadsheet-like interface for adding, modifying, and organizing chip definitions used by the main programmer application. It handles the complexities of the 68-byte binary record format, providing human-readable translations for technical fields like VCC, chip types, and memory sizes.

### Core Architecture and UI Binding

The application is built using the Qt framework, utilizing a Model/View architecture to manage database records. The `MainWindow` class (defined in `ezp_chip_editor.h`) manages a `QStandardItemModel` which is bound to a `QTableView` in the UI [IMSProg_editor/ezp_chip_editor.h:25-27](), [IMSProg_editor/ezp_chip_editor.h:42]().

#### Data Flow: Binary to View
When a database file is opened via `on_actionOpen_triggered`, the application reads the raw bytes and parses them into a `chip_data` structure [IMSProg_editor/ezp_chip_editor.cpp:46-54](), [IMSProg_editor/ezp_chip_editor.h:47-61]().

| Code Entity | Role |
| :--- | :--- |
| `MainWindow::model` | The central `QStandardItemModel` holding the grid data [IMSProg_editor/ezp_chip_editor.h:42](). |
| `MainWindow::chips` | A fixed-size array of 2000 `chip_data` structs for internal buffering [IMSProg_editor/ezp_chip_editor.h:62](). |
| `QTableView` | The UI widget displaying the database records [IMSProg_editor/ezp_chip_editor.ui:26-38](). |

**Sources:** [IMSProg_editor/ezp_chip_editor.cpp:30-172](), [IMSProg_editor/ezp_chip_editor.h:19-62](), [IMSProg_editor/ezp_chip_editor.ui:26-38]()

### Custom Delegates for Data Entry

To ensure data integrity and provide a user-friendly editing experience, `IMSProg_editor` uses custom `QItemDelegate` implementations for specific columns. These delegates replace standard text inputs with `QComboBox` widgets containing valid options.

*   **`chTypeDelegate`**: Restricts the "Type" column to valid memory categories: `SPI_FLASH`, `25_EEPROM`, `93_EEPROM`, `24_EEPROM`, `95_EEPROM`, `45_EEPROM`, and `SPI_NAND` [IMSProg_editor/delegates.cpp:20-31]().
*   **`chVCCDelegate`**: Limits voltage selection to `5.0 V`, `2.5 V`, `3.3 V`, and `1.8 V` [IMSProg_editor/delegates.cpp:53-61]().
*   **`chBlSizeDelegate`**: Provides a list of standard sector/block sizes (e.g., 1, 2, 4... 4096) [IMSProg_editor/delegates.cpp:111-130]().
*   **`chPagesDelegate`**: Manages EEPROM page count codes (0x00, 0x01, 0x02, 0x04) [IMSProg_editor/delegates.cpp:82-90]().

**Sources:** [IMSProg_editor/delegates.cpp:1-150](), [IMSProg_editor/ezp_chip_editor.cpp:17-23]()

### Database Serialization Logic

The editor performs manual binary serialization to maintain compatibility with the 68-byte (0x44) record format.

#### Deserialization (Open)
The `on_actionOpen_triggered` function iterates through the `QByteArray` in 68-byte increments [IMSProg_editor/ezp_chip_editor.cpp:91-172]().
1.  **String Parsing**: Chip Type, Manufacturer, and IC Name are read until a comma or null terminator is reached [IMSProg_editor/ezp_chip_editor.cpp:98-131]().
2.  **JEDEC ID**: Three bytes at offsets `0x30`, `0x31`, and `0x32` are combined into a hex string [IMSProg_editor/ezp_chip_editor.cpp:132-135]().
3.  **Size Calculation**: The chip size is stored as a 4-byte little-endian integer at offsets `0x34` to `0x37` [IMSProg_editor/ezp_chip_editor.cpp:136-143]().
4.  **VCC Mapping**: The byte at offset `0x43` is mapped to voltage strings: `0x00` -> 3.3V, `0x01` -> 1.8V, `0x02` -> 5.0V, `0x03` -> 2.5V [IMSProg_editor/ezp_chip_editor.cpp:167-171]().

#### Visualization (Color Coding)
The editor applies background colors to rows based on the `chipTypeTxt` to help users visually distinguish between different memory protocols [IMSProg_editor/ezp_chip_editor.cpp:176-184]():
*   **SPI_FLASH**: Light Cyan (`0xCCFFFF`)
*   **25_EEPROM**: Light Yellow (`0xFFFFCC`)
*   **SPI_NAND**: Light Green (`0xCCFFCC`)

**Sources:** [IMSProg_editor/ezp_chip_editor.cpp:91-184]()

### CSV Import and Export

The editor supports CSV interoperability to allow mass editing in external tools like LibreOffice Calc or Excel.
*   **Export**: The application generates a CSV file using either semicolon (`;`) or comma (`,`) delimiters, including a standard header [IMSProg_editor/ezp_chip_editor.h:44-45]().
*   **Import**: The `on_actionImport_from_CSV_triggered` function parses CSV lines and populates the model, ensuring the data matches the expected database fields [IMSProg_editor/ezp_chip_editor.h:85]().

**Sources:** [IMSProg_editor/ezp_chip_editor.h:44-45](), [IMSProg_editor/ezp_chip_editor.h:83-85](), [IMSProg_editor/ezp_chip_editor.ui:207-230]()

### Application Initialization and Paths

The `main.cpp` file initializes the application environment and determines the location of the database file [IMSProg_editor/main.cpp:82-97]().

#### Path Resolution Strategy
The `initPaths` function establishes a hierarchy for locating `IMSProg.Dat` [IMSProg_editor/main.cpp:58-79]():
1.  **User Path**: `~/.local/share/imsprog/IMSProg.Dat` (Primary for writing).
2.  **System Path**: `/usr/share/imsprog/IMSProg.Dat` (Fallback for reading).

```mermaid
graph TD
    subgraph "Initialization Logic (main.cpp)"
    A["main()"] --> B["initPaths()"]
    B --> C["findSystemChipDBFile()"]
    B --> D["setUpTranslation()"]
    end

    subgraph "Path Hierarchy"
    C --> E{"Check User Dir"}
    E -- "Exists" --> F["app/userChipDatabaseFile"]
    E -- "Not Exists" --> G{"Check System Dir"}
    G -- "Exists" --> H["app/systemChipDatabaseFile"]
    end

    subgraph "Editor UI (ezp_chip_editor.cpp)"
    I["on_actionOpen_triggered"] --> J{"File Exists?"}
    J -- "Uses Path" --> K["QFile::readAll()"]
    K --> L["Parse 0x44 Byte Records"]
    end
```
**Sources:** [IMSProg_editor/main.cpp:23-79](), [IMSProg_editor/ezp_chip_editor.cpp:34-54]()

### Class Interaction Diagram

This diagram illustrates how the UI components interact with the underlying data structures and delegates.

```mermaid
classDiagram
    class MainWindow {
        -Ui::MainWindow *ui
        +QStandardItemModel *model
        +chip_data chips[2000]
        +on_actionOpen_triggered()
        +on_actionSave_triggered()
        +on_actionExport_to_CSV_triggered()
    }

    class chTypeDelegate {
        +createEditor()
        +setEditorData()
        +setModelData()
    }

    class chVCCDelegate {
        +createEditor()
        +setEditorData()
        +setModelData()
    }

    class chip_data {
        +QString chipTypeTxt
        +QString chipManuf
        +QString chipName
        +QString chipJedecID
        +QString chipVCC
    }

    MainWindow "1" *-- "1" QStandardItemModel : manages
    MainWindow "1" *-- "2000" chip_data : buffers
    QTableView "1" ..> "1" chTypeDelegate : uses for Col 0
    QTableView "1" ..> "1" chVCCDelegate : uses for Col 12
    MainWindow "1" --> "1" QTableView : displays data in
```
**Sources:** [IMSProg_editor/ezp_chip_editor.h:35-69](), [IMSProg_editor/delegates.h:1-50](), [IMSProg_editor/ezp_chip_editor.ui:26-38]()

---

# Page: IMSProg_database_update: Online Update Utility

# IMSProg_database_update: Online Update Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/language/chipUpdater_de_DE.ts](IMSProg_database_update/language/chipUpdater_de_DE.ts)
- [IMSProg_database_update/language/chipUpdater_es_ES.ts](IMSProg_database_update/language/chipUpdater_es_ES.ts)
- [IMSProg_database_update/language/chipUpdater_hu_HU.ts](IMSProg_database_update/language/chipUpdater_hu_HU.ts)
- [IMSProg_database_update/language/chipUpdater_it_IT.ts](IMSProg_database_update/language/chipUpdater_it_IT.ts)
- [IMSProg_database_update/language/chipUpdater_pt_BR.ts](IMSProg_database_update/language/chipUpdater_pt_BR.ts)
- [IMSProg_database_update/language/chipUpdater_ru_RU.ts](IMSProg_database_update/language/chipUpdater_ru_RU.ts)
- [IMSProg_database_update/language/chipUpdater_uk_UA.ts](IMSProg_database_update/language/chipUpdater_uk_UA.ts)
- [IMSProg_database_update/language/chipUpdater_zh_CN.ts](IMSProg_database_update/language/chipUpdater_zh_CN.ts)
- [IMSProg_database_update/language/chipUpdater_zh_TW.ts](IMSProg_database_update/language/chipUpdater_zh_TW.ts)
- [IMSProg_database_update/mainwindow.cpp](IMSProg_database_update/mainwindow.cpp)
- [IMSProg_database_update/mainwindow.h](IMSProg_database_update/mainwindow.h)
- [IMSProg_database_update/mainwindow.ui](IMSProg_database_update/mainwindow.ui)
- [IMSProg_database_update/resource.qrc](IMSProg_database_update/resource.qrc)

</details>



The `IMSProg_database_update` utility is a dedicated component of the IMSProg suite designed to synchronize the local chip database (`IMSProg.Dat`) with the latest version available from a remote server. It leverages the Qt Network module to perform asynchronous HTTP downloads, ensuring the user's database remains current with new chip definitions and algorithm parameters.

## Core Functionality and Workflow

The utility follows a staged update pattern to ensure data integrity. It downloads data into a temporary file, validates the content size, and then atomically replaces the user's local database file.

### Data Flow and Lifecycle
1.  **Initialization**: The application retrieves the remote URL (`app/urlDataFile`) and local destination path (`app/userChipDatabaseFile`) from the application properties [IMSProg_database_update/mainwindow.cpp:28-29]().
2.  **Pre-check**: It calculates the current record count in the existing local database by dividing the file size by the 68-byte (0x44) record size [IMSProg_database_update/mainwindow.cpp:73-78]().
3.  **Download**: A `QTemporaryFile` is created in the system temp directory [IMSProg_database_update/mainwindow.cpp:96-97](). `QNetworkAccessManager` initiates a GET request [IMSProg_database_update/mainwindow.cpp:107]().
4.  **Watchdog Monitoring**: A `QTimer` acts as a watchdog, checking `totalBytesReceived` every 5 seconds to detect stalled connections [IMSProg_database_update/mainwindow.cpp:111-127]().
5.  **Staging**: As data arrives, `onReadyRead` writes segments to the temporary file [IMSProg_database_update/mainwindow.cpp:141-151]().
6.  **Atomic Replacement**: Upon successful completion, the old file is removed, and the temporary file is copied to the final destination [IMSProg_database_update/mainwindow.cpp:187-188]().

### Network Update State Machine
The following diagram illustrates the interaction between the UI, the network manager, and the filesystem during an update cycle.

**Update Utility Logic Flow**
```mermaid
sequenceDiagram
    participant UI as "MainWindow (GUI)"
    participant Net as "QNetworkAccessManager"
    participant WD as "Watchdog QTimer"
    participant FS as "QTemporaryFile / FileSystem"

    UI->>UI: "startDownload()"
    UI->>FS: "open() temporary file"
    UI->>Net: "get(request)"
    Net-->>UI: "currentReply"
    UI->>WD: "start(5000ms)"
    
    loop Data Reception
        Net->>UI: "readyRead()"
        UI->>FS: "write(data)"
        UI->>UI: "update totalBytesReceived"
    end

    loop Watchdog Check
        WD->>UI: "timeout()"
        alt bytesAtLastCheck == totalBytesReceived
            UI->>Net: "abort() frozen connection"
        else Active
            UI->>UI: "bytesAtLastCheck = totalBytesReceived"
        end
    end

    Net->>UI: "finished()"
    UI->>FS: "close()"
    alt size > 0x88 (Valid)
        UI->>FS: "copy(fileName)"
        UI->>UI: "Show Success & Record Count"
    else Corrupted
        UI->>UI: "showError()"
    end
```
**Sources:** [IMSProg_database_update/mainwindow.cpp:54-139](), [IMSProg_database_update/mainwindow.cpp:161-201]()

## Key Classes and Implementation Details

### MainWindow Class
The `MainWindow` class manages the entire update lifecycle, handling both UI updates (progress bars, status messages) and low-level network signals.

| Member / Function | Role | Source |
|:---|:---|:---|
| `manager` | `QNetworkAccessManager` instance for HTTP requests. | [IMSProg_database_update/mainwindow.h:32]() |
| `tempFile` | `QTemporaryFile` used to stage data before committing to disk. | [IMSProg_database_update/mainwindow.h:34]() |
| `bytesAtLastCheck` | Used by the watchdog to detect if the download has stalled. | [IMSProg_database_update/mainwindow.h:41]() |
| `startDownload()` | Resets counters, opens temp file, and triggers the GET request. | [IMSProg_database_update/mainwindow.cpp:54]() |
| `onReadyRead()` | Appends incoming network buffers to the `tempFile`. | [IMSProg_database_update/mainwindow.cpp:141]() |
| `onFinished()` | Validates download size (> 0x88 bytes) and replaces the local DB. | [IMSProg_database_update/mainwindow.cpp:161]() |

### Stalled Connection Watchdog
To handle scenarios where a TCP connection remains open but data flow ceases (e.g., intermediate proxy failure), the utility implements a manual watchdog [IMSProg_database_update/mainwindow.cpp:114-125](). It compares `totalBytesReceived` against `bytesAtLastCheck` every 5 seconds. If the values are identical, it calls `currentReply->abort()` to force a failure state and allow the user to retry.

**Class Relationship Diagram**
```mermaid
classDiagram
    class "MainWindow" {
        -QNetworkAccessManager* manager
        -QNetworkReply* currentReply
        -QTemporaryFile* tempFile
        -qint64 totalBytesReceived
        +startDownload()
        +onReadyRead()
        +onFinished()
        -showError(QString)
    }
    class "QNetworkReply" {
        <<Qt Class>>
        +abort()
        +readAll()
    }
    class "QTemporaryFile" {
        <<Qt Class>>
        +write()
        +copy(newName)
    }

    "MainWindow" o-- "QNetworkReply" : manages
    "MainWindow" o-- "QTemporaryFile" : stages data to
    "MainWindow" ..> "QNetworkReply" : connects signals (readyRead, finished)
```
**Sources:** [IMSProg_database_update/mainwindow.h:14-45](), [IMSProg_database_update/mainwindow.cpp:96-108]()

## Database Integrity and Atomic Replacement

The utility ensures the database is not corrupted during the update process through several checks:

1.  **Minimum Size Check**: The database must contain at least a header and one record. The utility checks if `totalBytesReceived > 0x88` (136 bytes) before attempting replacement [IMSProg_database_update/mainwindow.cpp:184]().
2.  **Record Counting**: After the update, the utility calculates the new record count using the formula `(fileSize / 0x44) - 1` and displays a comparison between the `oldRecords` and `newRecords` to the user [IMSProg_database_update/mainwindow.cpp:190-194]().
3.  **Atomic Move**: By using `QFile::remove(fileName)` followed by `tempFile->copy(fileName)`, the application minimizes the window where the database file is missing or incomplete [IMSProg_database_update/mainwindow.cpp:187-188]().

## Localization (i18n)

The updater supports extensive localization across the same nine locales as the main programmer. Translation files (e.g., `chipUpdater_it_IT.ts`, `chipUpdater_zh_CN.ts`) handle UI strings and dynamic error messages [IMSProg_database_update/language/chipUpdater_it_IT.ts:3-79]().

Key translatable strings include:
*   **Success Notification**: `"The database has been updated! The old database contained %1 chips, The new database contains %2 chips."` [IMSProg_database_update/mainwindow.cpp:192-193]().
*   **Error States**: `"Invalid URL"`, `"Cannot create temporary file"`, and `"Downloaded file is too small"` [IMSProg_database_update/mainwindow.cpp:90, 99, 199]().

**Sources:** [IMSProg_database_update/mainwindow.cpp:192-194](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:43-52](), [IMSProg_database_update/language/chipUpdater_zh_CN.ts:44-53]()

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/language/chipUpdater_de_DE.ts](IMSProg_database_update/language/chipUpdater_de_DE.ts)
- [IMSProg_database_update/language/chipUpdater_es_ES.ts](IMSProg_database_update/language/chipUpdater_es_ES.ts)
- [IMSProg_database_update/language/chipUpdater_hu_HU.ts](IMSProg_database_update/language/chipUpdater_hu_HU.ts)
- [IMSProg_database_update/language/chipUpdater_it_IT.ts](IMSProg_database_update/language/chipUpdater_it_IT.ts)
- [IMSProg_database_update/language/chipUpdater_pt_BR.ts](IMSProg_database_update/language/chipUpdater_pt_BR.ts)
- [IMSProg_database_update/language/chipUpdater_ru_RU.ts](IMSProg_database_update/language/chipUpdater_ru_RU.ts)
- [IMSProg_database_update/language/chipUpdater_uk_UA.ts](IMSProg_database_update/language/chipUpdater_uk_UA.ts)
- [IMSProg_database_update/language/chipUpdater_zh_CN.ts](IMSProg_database_update/language/chipUpdater_zh_CN.ts)
- [IMSProg_database_update/language/chipUpdater_zh_TW.ts](IMSProg_database_update/language/chipUpdater_zh_TW.ts)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_editor/language/chipEditor_de_DE.ts](IMSProg_editor/language/chipEditor_de_DE.ts)
- [IMSProg_editor/language/chipEditor_es_ES.ts](IMSProg_editor/language/chipEditor_es_ES.ts)
- [IMSProg_editor/language/chipEditor_hu_HU.ts](IMSProg_editor/language/chipEditor_hu_HU.ts)
- [IMSProg_editor/language/chipEditor_it_IT.ts](IMSProg_editor/language/chipEditor_it_IT.ts)
- [IMSProg_editor/language/chipEditor_pt_BR.ts](IMSProg_editor/language/chipEditor_pt_BR.ts)
- [IMSProg_editor/language/chipEditor_ru_RU.ts](IMSProg_editor/language/chipEditor_ru_RU.ts)
- [IMSProg_editor/language/chipEditor_uk_UA.ts](IMSProg_editor/language/chipEditor_uk_UA.ts)
- [IMSProg_editor/language/chipEditor_zh_CN.ts](IMSProg_editor/language/chipEditor_zh_CN.ts)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [IMSProg_programmer/language/chipProgrammer_de_DE.ts](IMSProg_programmer/language/chipProgrammer_de_DE.ts)
- [IMSProg_programmer/language/chipProgrammer_es_ES.ts](IMSProg_programmer/language/chipProgrammer_es_ES.ts)
- [IMSProg_programmer/language/chipProgrammer_hu_HU.ts](IMSProg_programmer/language/chipProgrammer_hu_HU.ts)
- [IMSProg_programmer/language/chipProgrammer_it_IT.ts](IMSProg_programmer/language/chipProgrammer_it_IT.ts)
- [IMSProg_programmer/language/chipProgrammer_pt_BR.ts](IMSProg_programmer/language/chipProgrammer_pt_BR.ts)
- [IMSProg_programmer/language/chipProgrammer_ru_RU.ts](IMSProg_programmer/language/chipProgrammer_ru_RU.ts)
- [IMSProg_programmer/language/chipProgrammer_uk_UA.ts](IMSProg_programmer/language/chipProgrammer_uk_UA.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_CN.ts](IMSProg_programmer/language/chipProgrammer_zh_CN.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_TW.ts](IMSProg_programmer/language/chipProgrammer_zh_TW.ts)

</details>



IMSProg utilizes the Qt Linguist-based internationalization (i18n) system to provide a localized user experience across its three primary applications. The system supports nine locales and automates the translation workflow from source strings to compiled binary resources during the build process.

## Supported Locales

The suite is translated into the following languages, identified by their standard locale codes:

| Locale | Language |
| :--- | :--- |
| `ru_RU` | Russian |
| `de_DE` | German |
| `es_ES` | Spanish |
| `pt_BR` | Portuguese (Brazil) |
| `it_IT` | Italian |
| `uk_UA` | Ukrainian |
| `zh_CN` | Chinese (Simplified) |
| `zh_TW` | Chinese (Traditional) |
| `hu_HU` | Hungarian |

Sources: [IMSProg_programmer/CMakeLists.txt:136-146](), [IMSProg_editor/CMakeLists.txt:97-107]()

## Translation Workflow and Build Integration

The i18n system relies on XML-based `.ts` (Translation Source) files which are compiled into binary `.qm` (Qt Message) files at build time. This process is managed by `LinguistTools` within the CMake configuration.

### Build-Time Compilation
The build system detects either Qt5 or Qt6 and uses the appropriate macro (`qt5_add_translation` or `qt_add_translation`) to compile the source files.

1.  **Source Files**: Located in the `language/` subdirectory of each project (e.g., `chipProgrammer_*.ts`).
2.  **Compilation**: CMake invokes `lrelease` to generate `.qm` files.
3.  **Deployment**: Compiled `.qm` files are installed to the system data directory (typically `/usr/share/imsprog/`) so they can be discovered by the applications at runtime.

### Translation Architecture
The following diagram illustrates the relationship between source UI files, translation sources, and the final compiled artifacts.

**Translation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TS["*.ts Files (XML)"]
        Linguist["Qt Linguist GUI"]
    end

    subgraph "Code Entity Space"
        UI["*.ui Files"]
        CPP["*.cpp (tr() calls)"]
        QM["*.qm Files (Binary)"]
        Main["main.cpp (QTranslator)"]
    end

    UI -- "lupdate" --> TS
    CPP -- "lupdate" --> TS
    Linguist -- "Manual Translation" --> TS
    TS -- "lrelease (via CMake)" --> QM
    QM -- "QTranslator::load()" --> Main
```

Sources: [IMSProg_programmer/CMakeLists.txt:148-154](), [IMSProg_editor/CMakeLists.txt:109-115](), [IMSProg_editor/CMakeLists.txt:144-144]()

## Runtime Loading Mechanism

Each application in the suite (Programmer, Editor, and Updater) follows a standard pattern in its `main.cpp` to initialize the translation engine before the main window is displayed.

1.  **System Locale Detection**: The application queries the operating system for the default locale settings.
2.  **Translator Initialization**: A `QTranslator` object is created.
3.  **Resource Discovery**: The application attempts to load the `.qm` file corresponding to the detected locale from the installation path.
4.  **Application Injection**: The translator is installed into the `QApplication` instance, enabling dynamic string replacement in all UI elements.

**Component Interaction Diagram**
```mermaid
graph LR
    subgraph "System Environment"
        Locale["System Locale (e.g., ru_RU)"]
    end

    subgraph "IMSProg Application"
        Main["main.cpp"]
        Translator["QTranslator Instance"]
        App["QApplication"]
        UI["MainWindow / Dialogs"]
    end

    subgraph "Filesystem"
        QM["/usr/share/imsprog/chipProgrammer_ru_RU.qm"]
    end

    Locale -- "Detected by" --> Main
    Main -- "Instantiates" --> Translator
    Translator -- "load()" --> QM
    Main -- "installTranslator()" --> App
    App -- "Applies tr() to" --> UI
```

Sources: [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:4-63](), [IMSProg_editor/language/chipEditor_it_IT.ts:4-21]()

## Sub-Project Translation Details

The translation effort is divided into two main categories based on application complexity and user interaction frequency.

### Programmer Application Translations
The primary GUI (`IMSProg`) contains the most extensive translation set, covering complex hardware management dialogs, bad block management (BBM) logic, and SFDP parsing results.

For details, see [Programmer Application Translations](#5.1).

### Editor and Updater Translations
The auxiliary tools (`IMSProg_editor` and `IMSProg_database_update`) use a separate set of translation domains. These focus on database field headers (e.g., JEDEC ID, Algorithm, Delay) and network update status messages.

For details, see [Editor and Updater Translations](#5.2).

Sources: [IMSProg_editor/ezp_chip_editor.cpp:82-90](), [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:65-75]()

---

# Page: Programmer Application Translations

# Programmer Application Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/language/chipProgrammer_de_DE.ts](IMSProg_programmer/language/chipProgrammer_de_DE.ts)
- [IMSProg_programmer/language/chipProgrammer_es_ES.ts](IMSProg_programmer/language/chipProgrammer_es_ES.ts)
- [IMSProg_programmer/language/chipProgrammer_hu_HU.ts](IMSProg_programmer/language/chipProgrammer_hu_HU.ts)
- [IMSProg_programmer/language/chipProgrammer_it_IT.ts](IMSProg_programmer/language/chipProgrammer_it_IT.ts)
- [IMSProg_programmer/language/chipProgrammer_pt_BR.ts](IMSProg_programmer/language/chipProgrammer_pt_BR.ts)
- [IMSProg_programmer/language/chipProgrammer_ru_RU.ts](IMSProg_programmer/language/chipProgrammer_ru_RU.ts)
- [IMSProg_programmer/language/chipProgrammer_uk_UA.ts](IMSProg_programmer/language/chipProgrammer_uk_UA.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_CN.ts](IMSProg_programmer/language/chipProgrammer_zh_CN.ts)
- [IMSProg_programmer/language/chipProgrammer_zh_TW.ts](IMSProg_programmer/language/chipProgrammer_zh_TW.ts)

</details>



The IMSProg programmer application utilizes the Qt Linguist framework for internationalization (i18n). This system ensures that all user-facing strings in the GUI—including main windows, complex hardware dialogs, and error messages—can be localized into multiple languages without modifying the core logic.

## Supported Locales

IMSProg currently supports nine distinct locales. These are managed via XML-based `.ts` (Translation Source) files located in the `IMSProg_programmer/language/` directory.

| Locale Code | Language | Source File |
|:---|:---|:---|
| `ru_RU` | Russian | [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:3]() |
| `de_DE` | German | [IMSProg_programmer/language/chipProgrammer_de_DE.ts:3]() |
| `es_ES` | Spanish | [IMSProg_programmer/language/chipProgrammer_es_ES.ts:3]() |
| `pt_BR` | Portuguese (Brazil) | [IMSProg_programmer/language/chipProgrammer_pt_BR.ts:3]() |
| `it_IT` | Italian | [IMSProg_programmer/language/chipProgrammer_it_IT.ts:3]() |
| `uk_UA` | Ukrainian | [IMSProg_programmer/language/chipProgrammer_uk_UA.ts:3]() |
| `zh_CN` | Chinese (Simplified) | [IMSProg_programmer/language/chipProgrammer_zh_CN.ts:3]() |
| `hu_HU` | Hungarian | [IMSProg_programmer/language/chipProgrammer_hu_HU.ts:3]() |
| `zh_TW` | Chinese (Traditional) | [IMSProg_programmer/language/chipProgrammer_zh_TW.ts:3]() |

**Sources:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_de_DE.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_es_ES.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_pt_BR.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_it_IT.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_uk_UA.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_zh_CN.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_hu_HU.ts:1-3](), [IMSProg_programmer/language/chipProgrammer_zh_TW.ts:1-3]()

## Translation Data Flow

The translation process follows the standard Qt workflow: source strings are extracted from `.ui` files and C++ code into `.ts` files, translated by contributors, and compiled into binary `.qm` files for runtime loading.

### Translation Architecture Diagram
This diagram illustrates the relationship between the GUI definitions (Natural Language Space) and the translation source entities.

```mermaid
graph TD
    subgraph "Natural Language Space (UI Definitions)"
        A["dialogabout.ui"]
        B["dialogbbm.ui"]
        C["dialogsfdp.ui"]
        D["dialognandsr.ui"]
    end

    subgraph "Code Entity Space (Translation Contexts)"
        E["context: DialogAbout"]
        F["context: DialogBBM"]
        G["context: DialogSFDP"]
        H["context: DialogNANDSr"]
    end

    A -->|"source text extraction"| E
    B -->|"source text extraction"| F
    C -->|"source text extraction"| G
    D -->|"source text extraction"| H

    E -->|"ru_RU translation"| RU[".ts File: ru_RU"]
    F -->|"de_DE translation"| DE[".ts File: de_DE"]
    G -->|"zh_CN translation"| CN[".ts File: zh_CN"]
```

**Sources:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:4-70](), [IMSProg_programmer/language/chipProgrammer_de_DE.ts:4-70]()

## Key Translation Contexts

Translations are organized by "Contexts," which typically map directly to the class names of the dialogs or windows defined in the application.

### DialogAbout
Contains the application description and credits. This context tracks version increments and supported hardware evolution. For example, descriptions evolved from supporting only `CH341a` to adding `CH347T` and finally `FT232H`.
* **Key String:** "About IMSProg"
* **Implementation Reference:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:5-63]()

### DialogBBM (Bad Block Management)
Critical for NAND flash operations. This context includes technical terminology for scanning and skipping defective memory blocks.
* **Key Strings:** "Chip scan", "Skip bad blocks", "BBM table (Winbond)"
* **Implementation Reference:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:64-150]()

### DialogSFDP (Serial Flash Discoverable Parameters)
Used for reading JEDEC SFDP tables from SPI NOR chips. It contains highly technical labels corresponding to the SFDP standard headers.
* **Implementation Reference:** Found in the context definitions within [IMSProg_programmer/language/chipProgrammer_ru_RU.ts]() and other locale files.

### DialogNANDSr (NAND Status Register)
Handles bits and flags specific to NAND flash status registers, including ECC status and protection bits.
* **Implementation Reference:** Referenced as a context within the `.ts` files.

## Handling Vanished Strings

The `.ts` files maintain a history of strings that were previously present in the codebase but have since been removed or modified. These are marked with `type="vanished"`. 

This mechanism is used to track changes in hardware support. For instance, early versions of IMSProg only listed `CH341a` [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:12-14](). As `CH347T` support was added, the old description was marked `vanished` [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:16-18](), and eventually updated to include `FT232H` [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:20-23]().

### Hardware Support Evolution in Translations
This diagram maps the vanished string types to the evolving hardware support levels in the code.

```mermaid
graph LR
    subgraph "Version 1.0 (Vanished)"
        V1["CH341a Support Only"]
    end
    
    subgraph "Version 1.1 (Vanished)"
        V2["CH341A + CH347T Support"]
    end
    
    subgraph "Current Version (Active)"
        V3["CH341A + CH347T + FT232H Support"]
    end

    V1 -.->|"Marked vanished"| V2
    V2 -.->|"Marked vanished"| V3
    V3 ---|"Reference: DialogAbout"| Context["chipProgrammer_*.ts"]
```

**Sources:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:11-23](), [IMSProg_programmer/language/chipProgrammer_zh_CN.ts:11-23]()

## Technical Implementation Details

### UI File Association
Each translation entry contains a location attribute pointing back to the specific `.ui` file and line number that generated the string:
* Example: `<location filename="../dialogabout.ui" line="14"/>` [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:7]().

### Rich Text Handling
Translations frequently include HTML formatting for URLs and styling in "About" dialogs. The translator must preserve the `<a href="...">` tags while translating the inner text.
* Example: [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:26-27]()

### Source and Target Languages
While most files default to English as the source, some (like the Chinese locales) explicitly define the `sourcelanguage` attribute.
* Example: `sourcelanguage="en"` [IMSProg_programmer/language/chipProgrammer_zh_CN.ts:3]()

**Sources:** [IMSProg_programmer/language/chipProgrammer_ru_RU.ts:1-30](), [IMSProg_programmer/language/chipProgrammer_zh_CN.ts:1-30]()

---

# Page: Editor and Updater Translations

# Editor and Updater Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/language/chipUpdater_de_DE.ts](IMSProg_database_update/language/chipUpdater_de_DE.ts)
- [IMSProg_database_update/language/chipUpdater_es_ES.ts](IMSProg_database_update/language/chipUpdater_es_ES.ts)
- [IMSProg_database_update/language/chipUpdater_hu_HU.ts](IMSProg_database_update/language/chipUpdater_hu_HU.ts)
- [IMSProg_database_update/language/chipUpdater_it_IT.ts](IMSProg_database_update/language/chipUpdater_it_IT.ts)
- [IMSProg_database_update/language/chipUpdater_pt_BR.ts](IMSProg_database_update/language/chipUpdater_pt_BR.ts)
- [IMSProg_database_update/language/chipUpdater_ru_RU.ts](IMSProg_database_update/language/chipUpdater_ru_RU.ts)
- [IMSProg_database_update/language/chipUpdater_uk_UA.ts](IMSProg_database_update/language/chipUpdater_uk_UA.ts)
- [IMSProg_database_update/language/chipUpdater_zh_CN.ts](IMSProg_database_update/language/chipUpdater_zh_CN.ts)
- [IMSProg_database_update/language/chipUpdater_zh_TW.ts](IMSProg_database_update/language/chipUpdater_zh_TW.ts)
- [IMSProg_editor/language/chipEditor_de_DE.ts](IMSProg_editor/language/chipEditor_de_DE.ts)
- [IMSProg_editor/language/chipEditor_es_ES.ts](IMSProg_editor/language/chipEditor_es_ES.ts)
- [IMSProg_editor/language/chipEditor_hu_HU.ts](IMSProg_editor/language/chipEditor_hu_HU.ts)
- [IMSProg_editor/language/chipEditor_it_IT.ts](IMSProg_editor/language/chipEditor_it_IT.ts)
- [IMSProg_editor/language/chipEditor_pt_BR.ts](IMSProg_editor/language/chipEditor_pt_BR.ts)
- [IMSProg_editor/language/chipEditor_ru_RU.ts](IMSProg_editor/language/chipEditor_ru_RU.ts)
- [IMSProg_editor/language/chipEditor_uk_UA.ts](IMSProg_editor/language/chipEditor_uk_UA.ts)
- [IMSProg_editor/language/chipEditor_zh_CN.ts](IMSProg_editor/language/chipEditor_zh_CN.ts)
- [IMSProg_editor/language/chipEditor_zh_TW.ts](IMSProg_editor/language/chipEditor_zh_TW.ts)

</details>



This page documents the localization system for the **IMSProg_editor** and **IMSProg_database_update** components. Localization is implemented using the Qt Linguist framework, utilizing `.ts` (XML-based source) files that are compiled into binary `.qm` files during the build process.

## Supported Locales

Both the Editor and Updater applications support a consistent set of locales to ensure a unified user experience across the IMSProg suite.

### Editor Locales (`chipEditor_*.ts`)
The Editor localization covers the chip database management interface, including table headers for JEDEC IDs, algorithm codes, and memory sizes [IMSProg_editor/language/chipEditor_it_IT.ts:150-185]().

| Locale Code | Language | Source File Example |
|:---|:---|:---|
| `ru_RU` | Russian | [IMSProg_editor/language/chipEditor_ru_RU.ts:3]() |
| `de_DE` | German | [IMSProg_editor/language/chipEditor_de_DE.ts:3]() |
| `es_ES` | Spanish | [IMSProg_editor/language/chipEditor_es_ES.ts:3]() |
| `it_IT` | Italian | [IMSProg_editor/language/chipEditor_it_IT.ts:3]() |
| `pt_BR` | Portuguese (Brazil) | [IMSProg_editor/language/chipEditor_pt_BR.ts:3]() |
| `uk_UA` | Ukrainian | [IMSProg_editor/language/chipEditor_uk_UA.ts:3]() |
| `zh_CN` | Chinese (Simplified) | [IMSProg_editor/language/chipEditor_zh_CN.ts:3]() |
| `hu_HU` | Hungarian | [IMSProg_editor/language/chipEditor_hu_HU.ts:3]() |

### Updater Locales (`chipUpdater_*.ts`)
The Updater localization focuses on network status, file I/O errors, and database version comparisons [IMSProg_database_update/language/chipUpdater_it_IT.ts:28-63]().

| Locale Code | Language | Source File Example |
|:---|:---|:---|
| `es_ES` | Spanish | [IMSProg_database_update/language/chipUpdater_es_ES.ts:3]() |
| `de_DE` | German | [IMSProg_database_update/language/chipUpdater_de_DE.ts:3]() |
| `hu_HU` | Hungarian | [IMSProg_database_update/language/chipUpdater_hu_HU.ts:3]() |
| `it_IT` | Italian | [IMSProg_database_update/language/chipUpdater_it_IT.ts:3]() |

**Sources:** [IMSProg_editor/language/chipEditor_it_IT.ts:1-200](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:1-79](), [IMSProg_editor/language/chipEditor_zh_CN.ts:1-205]().

---

## Translation Implementation

The translation system bridges the natural language strings presented to the user with the underlying Qt UI objects and C++ logic.

### Editor Translation Mapping
The Editor translations primarily target the `MainWindow` context, which encompasses both the UI generated from `ezp_chip_editor.ui` and dynamic strings in `ezp_chip_editor.cpp`.

**Translation Data Flow: Editor**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'IMSProg chip database editor'"]
        B["'Delete lines'"]
        C["'JEDEC ID'"]
    end

    subgraph "Code Entity Space (IMSProg_editor)"
        direction LR
        UI_FILE["ezp_chip_editor.ui"]
        CPP_FILE["ezp_chip_editor.cpp"]
        TS_FILE["chipEditor_*.ts"]
    end

    A -- "source" --> TS_FILE
    TS_FILE -- "translation (it_IT)" --> D["'Editor del database...'"]
    
    UI_FILE -- "defines source" --> A
    CPP_FILE -- "defines source" --> C
    
    D -- "loads into" --> MainWindow["MainWindow Class"]
```
**Sources:** [IMSProg_editor/language/chipEditor_it_IT.ts:5-10](), [IMSProg_editor/language/chipEditor_it_IT.ts:163-167](), [IMSProg_editor/language/chipEditor_it_IT.ts:53-56]().

### Updater Translation Mapping
The Updater translations handle the workflow of downloading `IMSProg.Dat`. It includes specific handling for the `MainWindow` context and dynamic messages regarding chip counts.

**Translation Data Flow: Updater**
```mermaid
graph TD
    subgraph "Natural Language Space"
        E["'Downloading file IMSProg.Dat'"]
        F["'The database has been updated!'"]
        G["'Invalid URL'"]
    end

    subgraph "Code Entity Space (IMSProg_database_update)"
        direction LR
        U_UI["mainwindow.ui"]
        U_CPP["mainwindow.cpp"]
        U_TS["chipUpdater_*.ts"]
    end

    E -- "tr() call" --> U_CPP
    F -- "tr() call" --> U_CPP
    
    U_TS -- "it_IT translation" --> H["'Scaricamento del file...'"]
    U_TS -- "it_IT translation" --> I["'Il database è stato aggiornato!'"]
    
    H -- "UI Update" --> U_MW["MainWindow::onDownloadProgress"]
    I -- "Final Dialog" --> U_MW
```
**Sources:** [IMSProg_database_update/language/chipUpdater_it_IT.ts:28-31](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:43-52](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:33-36]().

---

## Key Translation Domains

### Chip Editor Domain (`MainWindow`)
The editor translations are critical for ensuring users correctly input chip parameters into the binary database format. Key translated entities include:

*   **Grid Headers:** `Type`, `Manufacturer`, `IC Name`, `JEDEC ID`, `Size`, `Sector size`, `Algorithm`, `Delay` [IMSProg_editor/language/chipEditor_it_IT.ts:150-184]().
*   **Menu Actions:** `Open` (Ctrl+O), `Save` (Ctrl+S), `Export to CSV`, `Import from CSV` [IMSProg_editor/language/chipEditor_it_IT.ts:23-126]().
*   **Operational Strings:** Messages for opening files and displaying the current active database path [IMSProg_editor/language/chipEditor_it_IT.ts:133-147]().

### Chip Updater Domain (`MainWindow`)
The updater translations guide the user through the risk of overwriting their local database.

*   **Safety Warnings:** The warning that `IMSProg.Dat` will be replaced and changes may be lost [IMSProg_database_update/language/chipUpdater_it_IT.ts:12-15]().
*   **Progress Feedback:** Strings for "Downloading file...", "Invalid URL", and "Cannot create temporary file" [IMSProg_database_update/language/chipUpdater_it_IT.ts:28-41]().
*   **Success Reporting:** A formatted string reporting the chip count difference between the old and new database versions (`%1` vs `%2` placeholders) [IMSProg_database_update/language/chipUpdater_it_IT.ts:43-52]().

**Sources:** [IMSProg_editor/language/chipEditor_it_IT.ts:82-90](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:13-14](), [IMSProg_database_update/language/chipUpdater_it_IT.ts:44-47]().

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/img/IMSProg_database_update.png](IMSProg_database_update/img/IMSProg_database_update.png)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)

</details>



This section provides a high-level overview of the infrastructure used to compile, package, and validate the IMSProg suite. The project utilizes a modular **CMake** build system to manage its three primary components and leverages **GitHub Actions** for automated cross-platform quality assurance and artifact generation.

## Build System Architecture

IMSProg employs a hierarchical CMake structure. A top-level `CMakeLists.txt` acts as the entry point, orchestrating the build of the three sub-projects through `add_subdirectory` calls [CMakeLists.txt:1-6]().

### Component Breakdown
| Project | Directory | Binary Name | Role |
| :--- | :--- | :--- | :--- |
| **Programmer** | `IMSProg_programmer/` | `IMSProg` | Main hardware interface and SPI/I2C/MicroWire logic. |
| **Editor** | `IMSProg_editor/` | `IMSProg_editor` | Binary database record management. |
| **Updater** | `IMSProg_database_update/` | `IMSProg_database_update` | Network-based database synchronization. |

### Core Build Logic
The build system is designed for flexibility across Linux and macOS:
*   **Qt Compatibility:** The system automatically detects and supports both **Qt5** and **Qt6**, with a fallback mechanism if the newer version is missing [IMSProg_programmer/CMakeLists.txt:86-109]().
*   **Dependency Management:** It uses `pkg-config` to locate and link critical hardware libraries, specifically `libusb-1.0` and `libftdi1` [IMSProg_programmer/CMakeLists.txt:12-14]().
*   **Localization:** It integrates `LinguistTools` to compile `.ts` translation source files into binary `.qm` files during the build process [IMSProg_programmer/CMakeLists.txt:148-154]().
*   **Platform Defaults:** It intelligently sets install prefixes, defaulting to `/usr` on Linux and `/usr/local` on macOS, while handling specific Homebrew paths for Qt on Darwin systems [IMSProg_programmer/CMakeLists.txt:23-47]().

For detailed configuration options, dependency lists, and installation targets, see **[CMake Build Configuration](#6.1)**.

---

## CI/CD and Automation

The project uses GitHub Actions to ensure code quality and provide ready-to-use binaries for multiple operating systems.

### Build Workflow Entity Mapping
The following diagram maps the CI/CD pipeline stages to the specific code entities and tools involved in the process.

**Diagram: CI/CD Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Triggers [.github/workflows/build.yml]"
        A["git push/pull_request"] --> B["build.yml"]
    end

    subgraph "Quality Control"
        B --> C["codespell.yml"]
        C --> D["codespell-project/actions-codespell"]
    end

    subgraph "Linux Pipeline [Ubuntu/Fedora]"
        B --> E["cmake -S . -B build/"]
        E --> F["cpack -G DEB"]
        E --> G["rpmbuild -ba"]
        F --> H["dist-deb/imsprog-*.deb"]
        G --> I["RPMS/*.rpm"]
    end

    subgraph "macOS Pipeline [macOS-15]"
        B --> J["cmake -DCMAKE_OSX_ARCHITECTURES=arm64"]
        J --> K["macdeployqt"]
        K --> L["hdiutil create IMSProg.dmg"]
    end

    H -- "Artifacts" --> M["GitHub Releases/Actions"]
    I -- "Artifacts" --> M
    L -- "Artifacts" --> M
```
*Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/codespell.yml:1-17]()*

### Automation Features
*   **Multi-Distro Testing:** The `amd64` job runs a matrix build across Ubuntu 22.04, 24.04, and 26.04 to verify compatibility with different Qt and system library versions [.github/workflows/build.yml:24-44]().
*   **Packaging:** 
    *   **Debian/Ubuntu:** Uses `cpack` to generate `.deb` packages with automatic shared library dependency detection [.github/workflows/build.yml:71-83]().
    *   **Fedora:** Utilizes `spectool` and `rpmbuild` against the project's `.spec` file to create RPMs [.github/workflows/build.yml:94-113]().
    *   **macOS:** Bundles all three `.app` units into a single `.dmg` using `macdeployqt` and `hdiutil` [.github/workflows/build.yml:148-179]().
*   **Linting:** A dedicated `codespell` workflow checks for typos in the source code, ignoring specific technical acronyms like `DOUT` and `WEL` [.github/workflows/codespell.yml:11-17]().

For details on workflow triggers, matrix configurations, and packaging scripts, see **[GitHub Actions Workflows and Packaging](#6.2)**.

---

## Build System Data Flow

This diagram illustrates how the CMake system processes source files and assets to produce the final installed environment.

**Diagram: Build System Data Flow**
```mermaid
graph LR
    subgraph "Source Inputs"
        SRC["*.cpp / *.c"]
        HDR["*.h"]
        UI["*.ui"]
        TS["*.ts (Translations)"]
    end

    subgraph "CMake Processing [IMSProg_programmer/CMakeLists.txt]"
        MOC["AUTOMOC / AUTOUIC"]
        LTools["qt_add_translation"]
        Pkg["pkg_check_modules"]
    end

    subgraph "Output Artifacts"
        BIN["Executables (IMSProg, etc.)"]
        QM["*.qm (Binary Translations)"]
        MAN["*.1.gz (Man Pages)"]
        UDEV["99-imsprog.rules"]
    end

    SRC --> MOC
    UI --> MOC
    TS --> LTools
    Pkg --> BIN
    MOC --> BIN
    LTools --> QM
    
    BIN --> INST["/usr/bin"]
    QM --> INST_DATA["/usr/share/imsprog"]
    MAN --> INST_MAN["/usr/share/man"]
```
*Sources: [IMSProg_programmer/CMakeLists.txt:6-8](), [IMSProg_programmer/CMakeLists.txt:148-156](), [IMSProg_programmer/CMakeLists.txt:238-255]()*

### Key Installation Paths
The build system populates the following system directories (on Linux):
*   **Binaries:** `${CMAKE_INSTALL_BINDIR}` (e.g., `/usr/bin`) [IMSProg_programmer/CMakeLists.txt:238]().
*   **Translations & Data:** `${CMAKE_INSTALL_DATAROOTDIR}/imsprog` (e.g., `/usr/share/imsprog`) [IMSProg_programmer/CMakeLists.txt:249]().
*   **Hardware Access:** `/usr/lib/udev/rules.d` for the `99-imsprog.rules` file [IMSProg_programmer/CMakeLists.txt:255]().
*   **Desktop Integration:** `/usr/share/applications` for `.desktop` files and `/usr/share/metainfo` for AppStream data [IMSProg_editor/CMakeLists.txt:139-147]().

---
**Sources:**
*   [CMakeLists.txt:1-6]()
*   [.github/workflows/build.yml:1-179]()
*   [.github/workflows/codespell.yml:1-17]()
*   [IMSProg_programmer/CMakeLists.txt:1-255]()
*   [IMSProg_editor/CMakeLists.txt:1-147]()
*   [IMSProg_database_update/CMakeLists.txt:1-148]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [IMSProg_database_update/CMakeLists.txt](IMSProg_database_update/CMakeLists.txt)
- [IMSProg_database_update/img/IMSProg_database_update.png](IMSProg_database_update/img/IMSProg_database_update.png)
- [IMSProg_editor/CMakeLists.txt](IMSProg_editor/CMakeLists.txt)
- [IMSProg_programmer/CMakeLists.txt](IMSProg_programmer/CMakeLists.txt)
- [build_all.sh](build_all.sh)
- [create_macos_appbundles.sh](create_macos_appbundles.sh)

</details>



This page details the build system for the IMSProg suite. The project utilizes a modular CMake configuration to manage three distinct sub-projects, handle cross-platform dependencies, and facilitate the generation of localized resources and installation targets.

## 1. Project Structure and Sub-projects
The root `CMakeLists.txt` serves as the entry point, defining the project and delegating build logic to the three functional components of the suite via `add_subdirectory`.

*   **IMSProg**: The main programmer GUI.
*   **IMSProg_editor**: The chip database editor.
*   **IMSProg_database_update**: The utility for online database synchronization.

**Sources:** [CMakeLists.txt:1-6]()

## 2. Qt Framework Detection and Fallback
The build system supports both **Qt5** and **Qt6**. By default, it attempts to find Qt6; if not found, it falls back to Qt5. Users can explicitly force Qt5 using the `FORCE_QT5` option.

### 2.1 Implementation Logic
The detection mechanism is consistent across all three sub-projects. It uses `find_package` to locate required modules: `Core`, `Widgets`, and (for the updater) `Network`.

| Feature | Implementation Detail |
| :--- | :--- |
| **Default Search** | Searches for `Qt6` components quietly [IMSProg_programmer/CMakeLists.txt:87-88](). |
| **Fallback** | If Qt6 targets are missing, searches for `Qt5` as `REQUIRED` [IMSProg_programmer/CMakeLists.txt:106](). |
| **Major Version Variable** | Sets `QT_VERSION_MAJOR` to `5` or `6` to conditionally load Linguist tools and link libraries [IMSProg_programmer/CMakeLists.txt:90-107](). |
| **Manual Override** | `option(FORCE_QT5 "Force using Qt5 instead of Qt6" OFF)` [IMSProg_programmer/CMakeLists.txt:67](). |

### 2.2 macOS Homebrew Path Handling
Since Homebrew often installs Qt in non-standard prefixes (e.g., `/usr/local/opt/qt@6`), the CMake script includes logic to automatically populate `CMAKE_PREFIX_PATH` on Darwin systems.

**Sources:** [IMSProg_programmer/CMakeLists.txt:23-43](), [IMSProg_editor/CMakeLists.txt:13-33]()

## 3. Dependency Integration (libusb & libftdi)
The programmer component requires low-level USB access for CH34x and FT232H hardware. It uses `FindPkgConfig` to integrate these libraries.

*   **libusb-1.0**: Required for the CH341A/CH347 drivers.
*   **libftdi1**: Required for the FT232H MPSSE driver.

```cmake
pkg_check_modules(LIBUSB REQUIRED IMPORTED_TARGET libusb-1.0)
pkg_check_modules(LIBFTDI REQUIRED IMPORTED_TARGET libftdi1)
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:12-14]()

## 4. LinguistTools and Localization
Localization is handled through Qt's Linguist subsystem. The build system automates the conversion of `.ts` (source) files to `.qm` (binary) files during the build process.

### Translation Flow
1.  **File List**: A `TS_FILES` list contains paths to locale-specific files (e.g., `language/chipProgrammer_ru_RU.ts`) [IMSProg_programmer/CMakeLists.txt:136-146]().
2.  **Conversion**: Depending on the Qt version, `qt5_add_translation` or `qt_add_translation` is called to generate `QM_FILES` [IMSProg_programmer/CMakeLists.txt:148-152]().
3.  **Custom Target**: An `add_custom_target(translations ...)` ensures translation binaries are rebuilt when source strings change [IMSProg_programmer/CMakeLists.txt:154]().

**Sources:** [IMSProg_programmer/CMakeLists.txt:135-154](), [IMSProg_editor/CMakeLists.txt:96-115]()

## 5. Build and Install Workflow
The project provides a `build_all.sh` script to automate the sequential building of all components.

### 5.1 System Path Logic
The installation prefix defaults to `/usr` on Linux and `/usr/local` on macOS [IMSProg_programmer/CMakeLists.txt:23-47]().

### 5.2 Build Entity Mapping
The following diagram maps the logical build components to their respective source entities and installation paths.

**Entity Mapping: Build to Filesystem**
```mermaid
graph TD
    subgraph "Source Space"
        A["IMSProg_programmer/main.cpp"]
        B["IMSProg_editor/ezp_chip_editor.cpp"]
        C["IMSProg_database_update/mainwindow.cpp"]
        D["TS_FILES (.ts)"]
    end

    subgraph "CMake Build Targets"
        E["executable: IMSProg"]
        F["executable: IMSProg_editor"]
        G["executable: IMSProg_database_update"]
        H["custom_target: translations"]
    end

    subgraph "System Installation"
        E --> I["/usr/bin/IMSProg"]
        F --> J["/usr/bin/IMSProg_editor"]
        G --> K["/usr/bin/IMSProg_database_update"]
        H --> L["/usr/share/imsprog/*.qm"]
        M["udev/90-imsprog.rules"] --> N["/lib/udev/rules.d/"]
    end

    A -- "add_executable" --> E
    B -- "add_executable" --> F
    C -- "add_executable" --> G
    D -- "qt_add_translation" --> H
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:156-186](), [IMSProg_programmer/CMakeLists.txt:245-255](), [build_all.sh:1-36]()

## 6. Installation Targets
The CMake configuration defines several `install` commands to ensure the application integrates correctly with the host OS.

### 6.1 Binaries and Data
*   **Binaries**: Installed to `CMAKE_INSTALL_BINDIR` (defaults to `bin`) [IMSProg_programmer/CMakeLists.txt:245]().
*   **Database**: The binary `IMSProg.Dat` is placed in `${CMAKE_INSTALL_DATAROOTDIR}/imsprog` [IMSProg_programmer/CMakeLists.txt:256]().
*   **Translations**: All `.qm` files are installed to the shared `imsprog` data directory [IMSProg_programmer/CMakeLists.txt:257]().

### 6.2 Linux Integration
On non-Darwin systems, the build system installs:
*   **Udev Rules**: Detects the system `udevdir` via `pkg-config` (falling back to `/usr/lib/udev`) to install `90-imsprog.rules` [IMSProg_programmer/CMakeLists.txt:111-132]().
*   **Desktop Files**: `.desktop` launchers for GUI integration [IMSProg_programmer/CMakeLists.txt:249]().
*   **Man Pages**: Compressed documentation in `/share/man/man1` [IMSProg_programmer/CMakeLists.txt:259]().
*   **Metainfo**: AppStream XML files for software centers [IMSProg_programmer/CMakeLists.txt:261]().

### 6.3 macOS App Bundles
On macOS, the script `create_macos_appbundles.sh` is used post-install to wrap the binaries into standard `.app` bundles, generating icons via `sips` and `iconutil`, and creating a `Info.plist` via `PlistBuddy`.

**Sources:** [IMSProg_programmer/CMakeLists.txt:111-133](), [IMSProg_programmer/CMakeLists.txt:245-265](), [create_macos_appbundles.sh:7-46]()

## 7. Configuration Data Flow
The following diagram illustrates how the CMake configuration variables flow into the build and installation phases.

**Data Flow: CMake Configuration**
```mermaid
graph LR
    subgraph "Input Variables"
        P1["CMAKE_INSTALL_PREFIX"]
        P2["FORCE_QT5"]
        P3["CMAKE_BUILD_TYPE"]
    end

    subgraph "Logic Processing"
        L1["FindPkgConfig: libusb/libftdi"]
        L2["Qt Detection: find_package"]
        L3["Udev Path: execute_process"]
    end

    subgraph "Output Properties"
        O1["target_link_libraries"]
        O2["target_compile_definitions"]
        O3["install DESTINATION"]
    end

    P1 --> O3
    P2 --> L2
    L2 --> O1
    L1 --> O1
    L3 --> O3
    P3 -- "Debug" --> O2
```
**Sources:** [IMSProg_programmer/CMakeLists.txt:12-18](), [IMSProg_programmer/CMakeLists.txt:118-132](), [IMSProg_programmer/CMakeLists.txt:232-243]()

---

# Page: GitHub Actions Workflows and Packaging

# GitHub Actions Workflows and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.clang-format](.clang-format)
- [.github/ISSUE_TEMPLATE/Bug_report.yml](.github/ISSUE_TEMPLATE/Bug_report.yml)
- [.github/ISSUE_TEMPLATE/Feature_request.yml](.github/ISSUE_TEMPLATE/Feature_request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)

</details>



The IMSProg project utilizes GitHub Actions for continuous integration, automated multi-platform builds, and distribution packaging. The CI/CD pipeline ensures that the software remains compatible with various Linux distributions (Ubuntu, Fedora) and macOS while maintaining code quality through automated linting.

## Build Workflow Overview

The primary CI pipeline is defined in `.github/workflows/build.yml`. It is triggered by pushes and pull requests to any branch except those prefixed with `debian/`, and ignores changes to documentation files `[.github/workflows/build.yml:3-17]()`.

### Workflow Architecture
The workflow is divided into three main jobs targeting different operating systems and packaging formats:
1.  **`amd64`**: Handles Ubuntu matrix builds and `.deb` package generation using `cpack`.
2.  **`fedora-rpm`**: Handles Fedora builds and `.rpm` package generation using `rpmbuild`.
3.  **`macos`**: Handles Apple Silicon builds and `.dmg` disk image creation.

### Code-to-Entity Mapping: Build Pipeline
The following diagram maps the logical build stages to the specific tools and commands defined in the YAML configuration.

Title: CI/CD Execution Flow
```mermaid
graph TD
    subgraph "Trigger [build.yml]"
        A["push/PR"] --> B{"Filter Paths"}
        B -- "Exclude README" --> C["Start Jobs"]
    end

    subgraph "Ubuntu Job [amd64]"
        C --> D1["apt-get install matrix.deps"]
        D1 --> D2["cmake --build"]
        D2 --> D3["cpack -G DEB"]
        D3 --> D4["upload-artifact: deb"]
    end

    subgraph "Fedora Job [fedora-rpm]"
        C --> E1["dnf builddep rpm/*.spec"]
        E1 --> E2["spectool -g -R"]
        E2 --> E3["rpmbuild -ba"]
        E3 --> E4["upload-artifact: rpm"]
    end

    subgraph "macOS Job [macos]"
        C --> F1["brew install qt@6"]
        F1 --> F2["cmake -DCMAKE_OSX_ARCHITECTURES=arm64"]
        F2 --> F3["macdeployqt"]
        F3 --> F4["hdiutil create"]
    end
```
**Sources:** `[.github/workflows/build.yml:1-125]()`

---

## Linux Packaging

### Ubuntu Matrix and DEB Generation
The `amd64` job uses a strategy matrix to build against Ubuntu 22.04, 24.04, and 26.04 `[.github/workflows/build.yml:26-44]()`. 
*   **Dependency Management**: Ubuntu 22 uses `qtbase5-dev`, while 24 and 26 transition to `qt6-base-dev` and associated tools `[.github/workflows/build.yml:36-44]()`.
*   **Packaging**: After the standard `cmake --build` and `cmake --install` steps, `cpack` is invoked with the `DEB` generator. It explicitly defines metadata such as `CPACK_PACKAGE_VERSION` (currently "1.8.6") and `CPACK_DEBIAN_PACKAGE_SHLIBDEPS=ON` to automatically calculate runtime library dependencies `[.github/workflows/build.yml:71-83]()`.

### Fedora RPM Generation
The `fedora-rpm` job runs in a `fedora:44` container `[.github/workflows/build.yml:96-97]()`.
*   **Spectool**: The workflow uses `spectool -g -R` to download sources defined in the project's `.spec` file `[.github/workflows/build.yml:110]()`.
*   **Rpmbuild**: The package is built using `rpmbuild -ba`, which generates both binary RPMs and Source RPMs (SRPMS) `[.github/workflows/build.yml:113]()`.
*   **Linting**: `rpmlint` is executed against the resulting packages to ensure compliance with Fedora packaging guidelines `[.github/workflows/build.yml:115-116]()`.

**Sources:** `[.github/workflows/build.yml:24-93]()`, `[.github/workflows/build.yml:94-122]()`

---

## macOS Deployment and DMG Creation

The macOS workflow targets `macos-15` runners and focuses on creating a unified Disk Image (DMG) containing all three suite components: `IMSProg`, `IMSProg_editor`, and `IMSProg_database_update`.

### Staging and Dependency Bundling
1.  **Multi-App Staging**: A `dmg_staging` directory is created where all three `.app` bundles are collected using `find` `[.github/workflows/build.yml:151-157]()`.
2.  **Icon Integration**: PNG icons from the source tree are copied into the respective `.app/Contents/Resources` directories `[.github/workflows/build.yml:162-170]()`.
3.  **Standalone Bundling**: The `macdeployqt` utility is called for each application. This tool copies required Qt frameworks and plugins into the bundle and uses `install_name_tool` to fix dynamic link paths, making the applications "drag-and-drop" ready `[.github/workflows/build.yml:175-180]()`.
4.  **DMG Creation**: Finally, `hdiutil` creates a compressed read-only disk image named `IMSProg-macOS-arm64.dmg` `[.github/workflows/build.yml:185-190]()`.

Title: macOS Packaging Logic
```mermaid
graph LR
    subgraph "Build Phase"
        B1["cmake --build"] --> B2["IMSProg.app"]
        B1 --> B3["IMSProg_editor.app"]
        B1 --> B4["IMSProg_database_update.app"]
    end

    subgraph "Deployment Phase"
        B2 & B3 & B4 --> S1["dmg_staging/"]
        S1 --> D1["macdeployqt"]
        D1 --> D2["hdiutil create"]
        D2 --> D3["IMSProg-macOS-arm64.dmg"]
    end
```
**Sources:** `[.github/workflows/build.yml:124-190]()`

---

## Code Quality and Linting

### Codespell
The `codespell.yml` workflow runs on every pull request to detect common misspellings in the source code `[.github/workflows/codespell.yml:1-12]()`.
*   **Configuration**: It is configured to only warn (`only_warn: 1`) and skips translation files (`*.ts`) to avoid false positives in localized strings `[.github/workflows/codespell.yml:15-16]()`.
*   **Exclusions**: Specific technical abbreviations like `DOUT` (Data Out) and `WEL` (Write Enable Latch) are ignored via the `ignore_words_list` `[.github/workflows/codespell.yml:17]()`.

### Clang-Format
The project includes a `.clang-format` file to enforce a consistent C++ coding style. Key configurations include:
*   **Style**: `BreakBeforeBraces: Allman` `[.clang-format:112]()`.
*   **Indentation**: `IndentWidth: 4` `[.clang-format:154]()`.
*   **Column Limit**: `ColumnLimit: 120` `[.clang-format:120]()`.
*   **Qt Integration**: Specific `IncludeCategories` are set to prioritize Qt headers (Regex `^<Q.*`) `[.clang-format:140-143]()`.

**Sources:** `[.github/workflows/codespell.yml:1-17]()`, `[.clang-format:1-240]()`

---

## Legacy and Alternative CI
The repository maintains a `.circleci/config.yml` file, primarily used for building Debian-specific branches (`debian/*`) `[.circleci/config.yml:5-9]()`. It uses `dpkg-buildpackage` within Docker containers ranging from `debian:buster` (Debian 10) to `debian:trixie` (Debian 13) and various Ubuntu LTS releases `[.circleci/config.yml:38-77]()`.

**Sources:** `[.circleci/config.yml:1-93]()`

---

# Page: Documentation and Assets

# Documentation and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_database_update/other/IMSProg_database_update.1.gz](IMSProg_database_update/other/IMSProg_database_update.1.gz)
- [IMSProg_editor/other/IMSProg_editor.1.gz](IMSProg_editor/other/IMSProg_editor.1.gz)
- [IMSProg_editor/other/IMSProg_editor.desktop](IMSProg_editor/other/IMSProg_editor.desktop)
- [IMSProg_programmer/other/IMSProg.1.gz](IMSProg_programmer/other/IMSProg.1.gz)
- [IMSProg_programmer/other/IMSProg.desktop](IMSProg_programmer/other/IMSProg.desktop)
- [img/IMSProg.png](img/IMSProg.png)
- [img/IMSProg_1.png](img/IMSProg_1.png)
- [img/bbm_chip_scan_en.png](img/bbm_chip_scan_en.png)
- [img/bbm_settings_en.png](img/bbm_settings_en.png)
- [img/ch347_v1_1_150.png](img/ch347_v1_1_150.png)
- [img/logo_IMSProg.svg](img/logo_IMSProg.svg)
- [img/sr0_en.png](img/sr0_en.png)
- [img/sr_nand_en.png](img/sr_nand_en.png)

</details>



This page provides an overview of the non-code resources that support the IMSProg project, including end-user documentation (man pages), system integration files, and the extensive library of image assets used for hardware wiring and the graphical user interface.

## System Integration and Help
IMSProg is designed to integrate seamlessly into Linux desktop environments. This integration is handled through standard `.desktop` files, AppStream metadata, and manual pages that provide command-line usage instructions.

The project provides three distinct entry points for users:
*   **IMSProg**: The main programmer interface.
*   **IMSProg_editor**: The database management utility. [IMSProg_editor/other/IMSProg_editor.desktop:1-43]()
*   **IMSProg_database_update**: The automated synchronization tool for chip definitions.

For a detailed breakdown of desktop entry keys, icon paths, and man page syntax, see **[Man Pages and Desktop Integration](#7.1)**.

### Application Metadata
The desktop files define localization for various languages, ensuring that the applications appear correctly in system menus across different locales. For example, `IMSProg_editor.desktop` includes translated comments for English, Russian, Spanish, German, and several others. [IMSProg_editor/other/IMSProg_editor.desktop:11-21]()

**Sources:**
* [IMSProg_editor/other/IMSProg_editor.desktop]()
* [IMSProg_programmer/other/IMSProg.desktop]()
* [IMSProg_programmer/other/IMSProg.1.gz]()
* [IMSProg_editor/other/IMSProg_editor.1.gz]()
* [IMSProg_database_update/other/IMSProg_database_update.1.gz]()

---

## Visual Assets and Hardware Documentation
The `img/` directories contain the visual identity of the project and essential technical diagrams. These assets are divided into three categories:

1.  **UI Components**: High-resolution icons (64x64 PNGs) and SVG logos [img/logo_IMSProg.svg:1-43]() used within the Qt applications and for desktop launchers. [IMSProg_programmer/other/IMSProg.desktop:5-6]()
2.  **Documentation Screenshots**: Images demonstrating application features like the Bad Block Management (BBM) settings [img/bbm_settings_en.png]() and the Status Register editor [img/sr0_en.png]().
3.  **Hardware Wiring Diagrams**: Technical illustrations showing how to connect various programmers (CH341A, CH347T, FT232H) to different memory chips (SPI, I2C, MicroWire).

For a complete catalog of these assets and high-level descriptions of the wiring requirements, see **[Image Assets and Wiring Diagrams](#7.2)**.

### Component Relationship Diagram
This diagram illustrates how documentation assets and system files link the compiled binaries to the end-user environment.

**Documentation to System Mapping**
```mermaid
graph TD
    subgraph "Filesystem Space"
        BIN_PROG["/usr/bin/IMSProg"]
        BIN_EDIT["/usr/bin/IMSProg_editor"]
        ICON_PROG["/usr/share/pixmaps/IMSProg64.png"]
        ICON_EDIT["/usr/share/pixmaps/chipEdit64.png"]
    end

    subgraph "Integration Assets"
        DESK_PROG["IMSProg.desktop"]
        DESK_EDIT["IMSProg_editor.desktop"]
        MAN_PROG["IMSProg.1.gz"]
    end

    DESK_PROG -- "Exec" --> BIN_PROG
    DESK_PROG -- "Icon" --> ICON_PROG
    DESK_EDIT -- "Exec" --> BIN_EDIT
    DESK_EDIT -- "Icon" --> ICON_EDIT
    MAN_PROG -- "Documents" --> BIN_PROG
```
**Sources:**
* [IMSProg_programmer/other/IMSProg.desktop:1-7]()
* [IMSProg_editor/other/IMSProg_editor.desktop:1-7]()

---

## UI Documentation Assets
The following diagram maps specific image assets to the UI logic they document within the application codebase.

**UI Feature to Asset Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        DialogBBM["DialogBBM Class"]
        DialogSR["DialogSR Class"]
        MainWindow["MainWindow (Detect)"]
    end

    subgraph "Image Assets"
        BBM_IMG["bbm_settings_en.png"]
        SR_IMG["sr0_en.png"]
        SCAN_IMG["bbm_chip_scan_en.png"]
    end

    DialogBBM -- "Visual Documentation" --> BBM_IMG
    DialogSR -- "Status Register View" --> SR_IMG
    MainWindow -- "Chip Detection UI" --> SCAN_IMG
```
**Sources:**
* [img/bbm_settings_en.png]()
* [img/sr0_en.png]()
* [img/bbm_chip_scan_en.png]()

---

## Summary of Resources

| Resource Type | Location | Purpose |
| :--- | :--- | :--- |
| **Desktop Launchers** | `IMSProg_*/other/*.desktop` | System menu integration and MIME type handling. |
| **Man Pages** | `IMSProg_*/other/*.1.gz` | Command-line help and parameter definitions. |
| **Application Icons** | `img/*.png` | Visual representation in UI and taskbars. |
| **Logos** | `img/*.svg` | Scalable graphics for READMEs and About dialogs. |
| **Wiring Diagrams** | `IMSProg_programmer/img/` | Instructions for physical chip-to-programmer connections. |

**Sources:**
* [IMSProg_programmer/other/IMSProg.desktop]()
* [IMSProg_programmer/other/IMSProg.1.gz]()
* [img/logo_IMSProg.svg]()
* [img/IMSProg.png]()

---

# Page: Man Pages and Desktop Integration

# Man Pages and Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [IMSProg_database_update/other/IMSProg_database_update.1.gz](IMSProg_database_update/other/IMSProg_database_update.1.gz)
- [IMSProg_database_update/other/IMSProg_database_update.desktop](IMSProg_database_update/other/IMSProg_database_update.desktop)
- [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml](IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml)
- [IMSProg_editor/other/IMSProg_editor.1.gz](IMSProg_editor/other/IMSProg_editor.1.gz)
- [IMSProg_editor/other/IMSProg_editor.desktop](IMSProg_editor/other/IMSProg_editor.desktop)
- [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml](IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml)
- [IMSProg_programmer/other/IMSProg.1.gz](IMSProg_programmer/other/IMSProg.1.gz)
- [IMSProg_programmer/other/IMSProg.desktop](IMSProg_programmer/other/IMSProg.desktop)
- [IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml](IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml)
- [img/ch347_v1_1_150.png](img/ch347_v1_1_150.png)
- [rpm/imsprog.spec](rpm/imsprog.spec)

</details>



This page details the integration of the IMSProg suite into Linux desktop environments and the system-wide documentation provided via man pages. It covers the metadata required for application launchers, AppStream software centers, and the RPM packaging specification used for Fedora distributions.

## Desktop Entry Configuration

IMSProg provides three `.desktop` files to integrate the programmer, database editor, and update utility into the system application menu. These files follow the XDG Desktop Entry Specification and are installed to `/usr/share/applications/` by the build system.

| Application | Desktop File | Executable | Icon |
|:---|:---|:---|:---|
| **Programmer** | `IMSProg.desktop` | `/usr/bin/IMSProg` | `IMSProg64.png` |
| **Editor** | `IMSProg_editor.desktop` | `/usr/bin/IMSProg_editor` | `chipEdit64.png` |
| **Updater** | `IMSProg_database_update.desktop` | `/usr/bin/IMSProg_database_update` | `IMSProg_database_update.png` |

The files include extensive localization for `Comment`, `GenericName`, and `Keywords` across languages such as Russian, German, Spanish, Portuguese, Italian, Ukrainian, Hungarian, and Chinese [IMSProg_programmer/other/IMSProg.desktop:13-44](), [IMSProg_editor/other/IMSProg_editor.desktop:12-43](), [IMSProg_database_update/other/IMSProg_database_update.desktop:13-44]().

### Launcher Data Flow
The following diagram illustrates how the Linux desktop environment uses these files to present the IMSProg suite to the user.

**Desktop Integration Logic**
```mermaid
graph TD
    subgraph "Desktop Environment (GNOME/KDE/XFCE)"
        AppMenu["Application Menu / Launcher"]
        MimeHandler["MIME Type Handler"]
    end

    subgraph "Desktop Files"
        P_Desktop["IMSProg.desktop"]
        E_Desktop["IMSProg_editor.desktop"]
        U_Desktop["IMSProg_database_update.desktop"]
    end

    subgraph "System Binaries"
        IMSProg["/usr/bin/IMSProg"]
        IMSProg_editor["/usr/bin/IMSProg_editor"]
        IMSProg_update["/usr/bin/IMSProg_database_update"]
    end

    AppMenu --> P_Desktop
    AppMenu --> E_Desktop
    AppMenu --> U_Desktop

    P_Desktop -->|Exec| IMSProg
    E_Desktop -->|Exec| IMSProg_editor
    U_Desktop -->|Exec| IMSProg_update

    E_Desktop -.->|Provides| MimeHandler
```
**Sources:**
- [IMSProg_programmer/other/IMSProg.desktop:1-44]()
- [IMSProg_editor/other/IMSProg_editor.desktop:1-43]()
- [IMSProg_database_update/other/IMSProg_database_update.desktop:1-44]()

## AppStream Metainfo

The project includes AppStream XML files for all three components. These files allow software managers (like GNOME Software or Discover) to display rich metadata, including screenshots, release history, and developer information.

- **IMSProg Metainfo**: Describes the core programmer capabilities for CH341A and CH347T devices [IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml:20-29]().
- **Editor Metainfo**: Details the chip database modification and CSV import/export features [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml:20-29]().
- **Updater Metainfo**: Explains the online update process and its interaction with the user's local directory (`~/.local/share/imsprog`) [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml:20-29]().

These files are validated during the RPM build process using `appstream-util validate-relax` [rpm/imsprog.spec:177-177]().

**Sources:**
- [IMSProg_programmer/other/io.github.bigbigmdm.imsprog.metainfo.xml:1-85]()
- [IMSProg_editor/other/io.github.bigbigmdm.imsprog_editor.metainfo.xml:1-97]()
- [IMSProg_database_update/other/io.github.bigbigmdm.imsprog_database_update.metainfo.xml:1-83]()

## Man Pages

Technical documentation is provided via compressed man pages in the `man1` section. These files provide command-line usage instructions and brief descriptions of the utilities.

- `IMSProg.1.gz`: Documentation for the main programmer [IMSProg_programmer/other/IMSProg.1.gz:1-2]().
- `IMSProg_editor.1.gz`: Documentation for the database editor [IMSProg_editor/other/IMSProg_editor.1.gz:1-4]().
- `IMSProg_database_update.1.gz`: Documentation for the update utility [IMSProg_database_update/other/IMSProg_database_update.1.gz:1-4]().

**Sources:**
- [IMSProg_programmer/other/IMSProg.1.gz:1-2]()
- [IMSProg_editor/other/IMSProg_editor.1.gz:1-4]()
- [IMSProg_database_update/other/IMSProg_database_update.1.gz:1-4]()

## RPM Packaging (imsprog.spec)

The `imsprog.spec` file defines the build and packaging requirements for Fedora-based distributions. It manages dependencies, build phases, and file installations.

### Build Dependencies
The spec file identifies critical system libraries and tools required for compilation:
- `pkgconfig(Qt6Core)` and `pkgconfig(Qt6Widgets)`: Core UI framework [rpm/imsprog.spec:24-25]().
- `cmake(Qt6LinguistTools)`: Used for `lrelease-qt6` to compile `.ts` files into `.qm` at build time [rpm/imsprog.spec:26-26](), [rpm/imsprog.spec:143-145]().
- `pkgconfig(libusb-1.0)`: Required for hardware communication [rpm/imsprog.spec:27-27]().

### Build and Install Phases
The build process uses CMake for each sub-project, ensuring that the system configuration directory is set correctly via `-DCMAKE_INSTALL_SYSCONFDIR=%_sysconfdir` [rpm/imsprog.spec:148-160](). The `%files` section ensures that binaries, documentation, icons, and desktop files are correctly tracked by the package manager [rpm/imsprog.spec:179-195]().

### Packaging Structure
The following diagram maps the RPM build process to the resulting system entities.

**RPM Build to System Entity Mapping**
```mermaid
graph LR
    subgraph "Build Phase (rpmbuild)"
        Spec["imsprog.spec"]
        Lrelease["lrelease-qt6"]
        CMake["cmake_build"]
    end

    subgraph "System Directories (Entity Space)"
        BinDir["/usr/bin/"]
        DataDir["/usr/share/imsprog/"]
        PixmapDir["/usr/share/pixmaps/"]
        DesktopDir["/usr/share/applications/"]
        ManDir["/usr/share/man/man1/"]
    end

    Spec -->|Generates| BinDir
    Spec -->|Installs| DataDir
    Spec -->|Installs| PixmapDir
    Spec -->|Installs| DesktopDir
    Spec -->|Installs| ManDir

    Lrelease -->|Produces| DataDir
    CMake -->|Compiles| BinDir
```
**Sources:**
- [rpm/imsprog.spec:1-200]()
- [ChangeLog:73-74]() (Translation compilation history)
- [ChangeLog:95-98]() (Path history for database files)

---

# Page: Image Assets and Wiring Diagrams

# Image Assets and Wiring Diagrams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [IMSProg_programmer/img/FT232H_45_3v3.png](IMSProg_programmer/img/FT232H_45_3v3.png)
- [IMSProg_programmer/img/FT232H_NAND_1v8.png](IMSProg_programmer/img/FT232H_NAND_1v8.png)
- [IMSProg_programmer/img/FT232H_NAND_3v3.png](IMSProg_programmer/img/FT232H_NAND_3v3.png)
- [IMSProg_programmer/img/FT232H_i2c_3v3.png](IMSProg_programmer/img/FT232H_i2c_3v3.png)
- [IMSProg_programmer/img/FT232H_i2c_5v0.png](IMSProg_programmer/img/FT232H_i2c_5v0.png)
- [IMSProg_programmer/img/FT232H_mw_3v3.png](IMSProg_programmer/img/FT232H_mw_3v3.png)
- [IMSProg_programmer/img/FT232H_spi_1v8.png](IMSProg_programmer/img/FT232H_spi_1v8.png)
- [IMSProg_programmer/img/FT232H_spi_2v5.png](IMSProg_programmer/img/FT232H_spi_2v5.png)
- [IMSProg_programmer/img/FT232H_spi_3v3.png](IMSProg_programmer/img/FT232H_spi_3v3.png)
- [IMSProg_programmer/img/ch347_45_3v3.png](IMSProg_programmer/img/ch347_45_3v3.png)
- [IMSProg_programmer/img/ch347_NAND_3v3.png](IMSProg_programmer/img/ch347_NAND_3v3.png)
- [IMSProg_programmer/img/ch347_i2c_3v3.png](IMSProg_programmer/img/ch347_i2c_3v3.png)
- [IMSProg_programmer/img/ch347_mv_3v3.png](IMSProg_programmer/img/ch347_mv_3v3.png)
- [IMSProg_programmer/img/ch347_spi_18_wson.png](IMSProg_programmer/img/ch347_spi_18_wson.png)
- [IMSProg_programmer/img/ch347_spi_1v8.png](IMSProg_programmer/img/ch347_spi_1v8.png)
- [IMSProg_programmer/img/ch347_spi_3v3.png](IMSProg_programmer/img/ch347_spi_3v3.png)
- [IMSProg_programmer/img/v1_1_45_3v3.png](IMSProg_programmer/img/v1_1_45_3v3.png)
- [IMSProg_programmer/img/v1_1_NAND_1v8.png](IMSProg_programmer/img/v1_1_NAND_1v8.png)
- [IMSProg_programmer/img/v1_1_NAND_3v3.png](IMSProg_programmer/img/v1_1_NAND_3v3.png)
- [IMSProg_programmer/img/v1_1_i2c_3v3.png](IMSProg_programmer/img/v1_1_i2c_3v3.png)
- [IMSProg_programmer/img/v1_1_mw_3v3.png](IMSProg_programmer/img/v1_1_mw_3v3.png)
- [IMSProg_programmer/img/v1_1_spi_1v8.png](IMSProg_programmer/img/v1_1_spi_1v8.png)
- [IMSProg_programmer/img/v1_1_spi_3v3.png](IMSProg_programmer/img/v1_1_spi_3v3.png)
- [img/1_8_adapter.png](img/1_8_adapter.png)
- [img/93xxx_adapter.png](img/93xxx_adapter.png)
- [img/IMSProg.png](img/IMSProg.png)
- [img/IMSProg_1.png](img/IMSProg_1.png)
- [img/arrow.png](img/arrow.png)
- [img/bbm_chip_scan_en.png](img/bbm_chip_scan_en.png)
- [img/bbm_settings_en.png](img/bbm_settings_en.png)
- [img/ch341_black150.png](img/ch341_black150.png)
- [img/ch341_green150.png](img/ch341_green150.png)
- [img/del.png](img/del.png)
- [img/erase64.png](img/erase64.png)
- [img/excel.png](img/excel.png)
- [img/exit.png](img/exit.png)
- [img/ezp_editor.png](img/ezp_editor.png)
- [img/ft232h_150.png](img/ft232h_150.png)
- [img/hexsearch64.png](img/hexsearch64.png)
- [img/import.png](img/import.png)
- [img/loadBlock64.png](img/loadBlock64.png)
- [img/logo_IMSProg.svg](img/logo_IMSProg.svg)
- [img/open.png](img/open.png)
- [img/open64.png](img/open64.png)
- [img/plus.jpeg](img/plus.jpeg)
- [img/plus.png](img/plus.png)
- [img/read64.png](img/read64.png)
- [img/redo.png](img/redo.png)
- [img/redo64.png](img/redo64.png)
- [img/sr0_en.png](img/sr0_en.png)
- [img/sr_nand_en.png](img/sr_nand_en.png)

</details>



This page catalogs the graphical assets and technical wiring diagrams used within the IMSProg suite. These assets serve three primary functions: providing the User Interface (UI) iconography, documenting hardware connections for end-users, and providing visual aids for the documentation.

## Application Iconography and Branding

The project maintains high-resolution branding and toolbar assets. The primary logo is available in both raster (PNG) and vector (SVG) formats.

### Core Branding Assets
*   **Logo (SVG):** `img/logo_IMSProg.svg` [img/logo_IMSProg.svg:1-43](). This vector asset defines the project's visual identity, featuring a stylized chip and the "IMSProg" text.
*   **Main Icon (PNG):** `img/IMSProg.png` [img/IMSProg.png:1-23](). A high-density raster version of the logo used for desktop shortcuts and window icons.

### Toolbar Icon Sets
The applications utilize 64px PNG icons for their primary toolbars. These are located in the `img/` directory.

| Icon File | Purpose | Application |
| :--- | :--- | :--- |
| `img/open64.png` | Open data file | IMSProg |
| `img/read64.png` | Read chip memory | IMSProg |
| `img/erase64.png` | Erase chip memory | IMSProg |
| `img/loadBlock64.png` | Load specific memory block | IMSProg |
| `img/hexsearch64.png` | Search within hex editor | IMSProg |
| `img/redo64.png` | Redo operation | IMSProg / Editor |
| `img/import.png` | CSV Import | IMSProg_editor |
| `img/excel.png` | CSV Export | IMSProg_editor |

**Sources:** `img/` directory contents.

---

## Hardware Wiring Diagrams

A critical component of the `IMSProg_programmer` is the visual guidance provided to users for connecting various memory chips to supported programmers (CH341A, CH347T, FT232H). These diagrams are stored in `IMSProg_programmer/img/`.

### Programmer Visual References
The system provides photos and diagrams to help identify hardware revisions:
*   **CH341A v1.7 (Black):** `img/ch341_black150.png` [img/ch341_black150.png]().
*   **FT232H:** `img/ft232h_150.png` [img/ft232h_150.png]().

### Connection Logic Flow
The following diagram illustrates how the UI selects and displays the correct wiring diagram based on the selected programmer and chip type.

**Diagram: Wiring Diagram Resolution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserSelect["User selects Chip & Programmer"]
        UI_Display["Display Connection Info Dialog"]
    end

    subgraph "Code Entity Space"
        DialogInfo["DialogInfo Class"]
        ProgType["spi_controller.h: enum programmer_t"]
        ChipType["IMSProg.Dat: Algorithm Code"]
        
        UserSelect --> DialogInfo
        DialogInfo -->|queries| ProgType
        DialogInfo -->|queries| ChipType
        DialogInfo -->|loads| ImageAsset["IMSProg_programmer/img/*.png"]
    end

    ImageAsset --> UI_Display
```
**Sources:** [IMSProg_programmer/img/]() directory, `DialogInfo` implementation.

### Diagram Categorization by Hardware

#### 1. FT232H (MPSSE Mode)
Diagrams for the FT232H focus on mapping the MPSSE pins (AD0-AD4) to memory protocols at various voltages.
*   **SPI (3.3V/2.5V/1.8V):** `FT232H_spi_3v3.png`, `FT232H_spi_2v5.png` [IMSProg_programmer/img/FT232H_spi_2v5.png:1-40](), `FT232H_spi_1v8.png`.
*   **I2C (3.3V/5.0V):** `FT232H_i2c_3v3.png` [IMSProg_programmer/img/FT232H_i2c_3v3.png:1-42](), `FT232H_i2c_5v0.png`.
*   **MicroWire (93xxx):** `FT232H_mw_3v3.png` [IMSProg_programmer/img/FT232H_mw_3v3.png:1-42]().
*   **NAND Flash:** `FT232H_NAND_3v3.png`, `FT232H_NAND_1v8.png`.

#### 2. CH341A (v1.2 and v1.7)
These diagrams differentiate between the standard 3.3V output of the v1.2 and the selectable/fixed voltages of the v1.7 black edition.
*   **Standard SPI/I2C:** `v1_1_spi_3v3.png`, `v1_1_i2c_3v3.png`.
*   **Specialty:** `v1_1_mw_3v3.png` (MicroWire), `v1_1_45_3v3.png` (DataFlash AT45).

#### 3. CH347T
Covers the high-speed CH347T interface.
*   **SPI WSON8:** `ch347_spi_18_wson.png`.
*   **Standard SPI:** `ch347_spi_3v3.png`, `ch347_spi_1v8.png`.

**Sources:** `IMSProg_programmer/img/` directory.

---

## Documentation Screenshots and UI Previews

The `img/` directory contains screenshots used in the `README.md` and wiki to explain complex dialogs.

### Specialized Dialog Previews
*   **Main Window:** `img/IMSProg_1.png` [img/IMSProg_1.png:1-34]().
*   **Status Register Editor:** `img/sr0_en.png` [img/sr0_en.png:1-32](). This image is used to document the `DialogSR` class.
*   **NAND Status Register:** `img/sr_nand_en.png` [img/sr_nand_en.png:1-20](). Documents the `DialogNANDSr` class.
*   **Bad Block Management:** `img/bbm_settings_en.png` [img/bbm_settings_en.png:1-38]() and `img/bbm_chip_scan_en.png` [img/bbm_chip_scan_en.png:1-23](). These assets visualize the `DialogBBM` functionality.

### Hardware Adapters
Photos are provided for specialized physical adapters required for certain operations:
*   **1.8V Level Shifter:** `img/1_8_adapter.png`.
*   **93xxx MicroWire Adapter:** `img/93xxx_adapter.png` [img/93xxx_adapter.png:1-10]().

**Sources:** `img/` directory.

---

## Asset Integration in Code

The association between memory algorithms and images is handled within the UI layer.

**Diagram: Entity Association**
```mermaid
graph LR
    subgraph "Database (IMSProg.Dat)"
        Rec["Chip Record"]
        Alg["Algorithm Code"]
    end

    subgraph "GUI Logic (mainwindow.cpp)"
        OnInfo["on_actionInfo_triggered()"]
        Map["Algorithm to Image Map"]
    end

    subgraph "Assets (img/)"
        Diagram["Wiring Diagram PNG"]
    end

    Rec --> Alg
    Alg --> OnInfo
    OnInfo --> Map
    Map --> Diagram
```

**Sources:**
*   Algorithm codes defined in `ezp_chip_editor.cpp` [IMSProg_editor/ezp_chip_editor.cpp]().
*   Information dialog trigger in `mainwindow.cpp` [IMSProg_programmer/mainwindow.cpp]().
*   Binary record format for Algorithm Code (Offset 0x3B) [IMSProg.Dat]().

---

# Page: Glossary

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