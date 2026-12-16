<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [etc/unicorn/main.py](etc/unicorn/main.py)
- [model/stub.h](model/stub.h)
- [model/template.h](model/template.h)
- [model/xa2_130.h](model/xa2_130.h)
- [src/Linker.ld](src/Linker.ld)
- [src/boot.S](src/boot.S)
- [src/dump.c](src/dump.c)
- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/ff_task.h](src/ff_task.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)
- [src/main.c](src/main.c)
- [src/mem_sqlite.c](src/mem_sqlite.c)
- [src/patch.h](src/patch.h)
- [src/remap.c](src/remap.c)
- [src/screen.c](src/screen.c)
- [src/stub.S](src/stub.S)
- [src/util.c](src/util.c)
- [src/video.c](src/video.c)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the Fujihack project. It serves as a bridge between the high-level reverse-engineering concepts and their concrete implementations in the codebase.

## Core Concepts and Architecture

### GOT (Global Offset Table) Relocation
Fujihack code is designed to be Position Independent (PIE). Since the payload is often loaded into memory addresses not known at compile time (or into different regions depending on the camera model), the bootloader must perform a runtime relocation of the Global Offset Table.
*   **Implementation**: The linker script defines `_got_start` and `_got_end`. The assembly entry point iterates through these addresses and offsets them by the current program counter.
*   **Code Entities**: `_got_start`, `_got_end`, `got_top`.

### Menu Hijacking
The process of intercepting the camera's native UI loop to inject the Fujihack "Frontier" interface. This is typically achieved by patching `MEM_RUN_DEV_MODE` or `MEM_INSTAX_MENU` with a branch to Fujihack's `hijack_menu` function.
*   **Code Entities**: `hijack_menu()`, `MEM_RUN_DEV_MODE`, `MEM_INSTAX_MENU`.

### NSTUB (Native Stub)
A macro used to map Fujihack function names to absolute memory addresses within the Fujifilm firmware. This allows the C code to call proprietary RTOS functions (like `fuji_fopen`) without needing the original source code or a standard linker.
*   **Implementation**: Defined in `model/stub.h`. It can operate in standard ELF mode or FPIC trampoline mode.
*   **Code Entities**: `NSTUB`, `stub.S`, `model/xa2_130.h`.

### RTOS Abstraction Layer
A set of C headers prefixed with `ff_` that provide a stable API for interacting with the camera's internal Real-Time Operating System.
*   **Code Entities**: `ff_io.h`, `ff_task.h`, `ff_screen.h`.

---

## Technical Terms and Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BSS** | Block Started by Symbol; a segment containing uninitialized global variables, zeroed out during boot. | [src/Linker.ld:32-36](), [src/boot.S:38-44]() |
| **Frontier** | The internal name for the Fujihack application framework and UI engine. | [src/main.c:19-20]() |
| **FujihackState** | A global struct tracking the lifecycle of the hack (loaded vs. active). | [src/main.c:19-20]() |
| **GPIO Remap** | A background task that polls SoC pins to trigger firmware actions (e.g., remapping a dial to the shutter). | [src/remap.c:13-23]() |
| **OpenGL Buffers**| The memory addresses for the camera's display framebuffers, typically used in a triple-buffering scheme. | [model/xa2_130.h:36](), [src/screen.c:30-37]() |
| **PTP Hijack** | A firmware patch (0x9805) that allows arbitrary memory read/write/exec over USB via the Picture Transfer Protocol. | [model/xa2_130.h:33](), [usb/ptp.c]() |
| **S3 File** | A specific firmware resource format used by Fujifilm, often containing image processing tables. | [model/xa2_130.h:11]() |
| **SQLite Hijack** | The process of overriding the firmware's internal SQLite memory allocator to prevent crashes or monitor DB usage. | [model/xa2_130.h:100](), [src/mem_sqlite.c]() |

---

## System Flow: From Boot to Hijack

The following diagram illustrates the relationship between the hardware entry point, the relocation logic, and the eventual hijacking of the camera's native menu system.

### Boot and Injection Sequence
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Camera Power On / PTP Load"]
        B["Relocate Addresses"]
        C["Clear Memory"]
        D["Inject Menu Hook"]
    end

    subgraph "Code Entity Space"
        E["_start (src/boot.S:9)"]
        F["got_top (src/boot.S:23)"]
        G["l2 loop (src/boot.S:42)"]
        H["entry() (src/main.c:134)"]
        I["MEM_RUN_DEV_MODE (model/xa2_130.h:45)"]
        J["hijack_menu() (src/main.c:60)"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -- "On Menu Press" --> J
```
**Sources**: [src/boot.S:1-49](), [src/main.c:134-158](), [model/xa2_130.h:41-45]()

---

## Memory and Hardware Mapping

Fujihack relies on model-specific memory maps to interact with hardware registers and firmware variables.

### Hardware Interaction Mapping
```mermaid
graph LR
    subgraph "Fujifilm Hardware / RTOS"
        HW_LCD["Display Panel"]
        HW_GPIO["SoC GPIO Pins"]
        FW_FS["File System"]
        FW_TSK["Task Scheduler"]
    end

    subgraph "Fujihack Abstraction (ff_*.h)"
        direction TB
        API_SCR["ff_screen.h / bmp_pixel"]
        API_REM["src/remap.c / GpioPort"]
        API_IO["ff_io.h / fuji_fopen"]
        API_TSK["ff_task.h / fuji_create_task"]
    end

    subgraph "Code Pointers"
        PTR_LCD["MEM_OPENGL_BUFFERS (0x007fd324)"]
        PTR_GPIO["0xfff89000"]
        PTR_IO["fuji_fwrite (0x006f0f5c)"]
    end

    API_SCR --> PTR_LCD
    PTR_LCD --> HW_LCD
    API_REM --> PTR_GPIO
    PTR_GPIO --> HW_GPIO
    API_IO --> PTR_IO
    PTR_IO --> FW_FS
    API_TSK --> FW_TSK
```
**Sources**: [src/screen.c:27-37](), [src/remap.c:14-23](), [model/xa2_130.h:36-75](), [src/util.c:11-37]()

---

## Specific Abbreviations

*   **ADR**: ARM instruction to get a PC-relative address. Used extensively in `src/boot.S` and `src/main.c` for position-independent code. [src/boot.S:25]()
*   **BSS**: Block Started by Symbol. A section of the binary that is filled with zeros by the startup code. [src/Linker.ld:32]()
*   **EEP**: EEPROM. Used for persistent configuration storage on the camera. [src/ff_eeprom.h](), [src/util.c:42]()
*   **FPIC**: Flexible Position Independent Code. A compilation flag and macro used to generate code that can run anywhere in memory. [Makefile:67](), [model/stub.h:8]()
*   **PTP**: Picture Transfer Protocol. The standard USB protocol used by cameras, which Fujihack extends for debugging. [README.md:27](), [model/xa2_130.h:33]()
*   **RST**: Rasterizer. Part of the camera's graphics hardware/software stack for drawing primitives. [model/xa2_130.h:21](), [src/main.c:125]()

**Sources**: [Makefile:1-77](), [src/Linker.ld:1-64](), [model/stub.h:1-32](), [src/main.c:1-158](), [src/util.c:1-86]()