<!-- source: DeepWiki mcp.deepwiki.com · repo bigbigmdm/IMSProg · page 4 Chip Database (IMSProg.Dat) · fetched 2026-11-16 -->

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

