<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 3 Camera Model Abstraction Layer · fetched 2026-11-16 -->

# Camera Model Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/stub.h](model/stub.h)
- [model/xa2_130.h](model/xa2_130.h)
- [model/xf1_101.h](model/xf1_101.h)

</details>



The Camera Model Abstraction Layer is the foundation of Fujihack's portability. It decouples the core hack logic from the hardware-specific details of various Fujifilm camera models. This is achieved through a combination of model-specific header files and a specialized assembly stub mechanism that maps high-level C function calls to absolute addresses within the camera's proprietary firmware.

## High-Level Architecture

The abstraction layer bridges the gap between the generic Fujihack source code and the specific memory layouts of different firmware versions. When the project is compiled, a specific model header is included, providing the necessary constants and function addresses for that target.

### Relationship Between Components

The following diagram illustrates how the build system uses model headers and the stub mechanism to produce a functional binary for a specific camera.

**Model Abstraction Flow**
```mermaid
graph TD
    subgraph "Source Space"
        MAIN["src/main.c"]
        FF_IO["ff_io.h"]
    end

    subgraph "Abstraction Layer"
        M_HDR["model/xt20_210.h"]
        STUB_H["model/stub.h"]
        STUB_S["src/stub.S"]
    end

    subgraph "Firmware Space"
        F_FOPEN["Firmware: fuji_fopen<br/>(0x006f0e48)"]
        F_MEM["Firmware: MEM_RUN_DEV_MODE<br/>(0x00d35774)"]
    end

    MAIN --> FF_IO
    FF_IO --> M_HDR
    M_HDR --> STUB_H
    STUB_S -- "Includes" --> M_HDR
    
    STUB_H -- "NSTUB Macro" --> STUB_S
    STUB_S -- "Maps Symbol to" --> F_FOPEN
    M_HDR -- "Defines Constant" --> F_MEM
```
Sources: [model/xa2_130.h:57-61](), [model/stub.h:13-29](), [model/xa2_130.h:45-45]()

---

## NSTUB Stub Mechanism

The `NSTUB` mechanism is the primary way Fujihack interacts with the camera's internal RTOS functions. Instead of re-implementing complex logic like file I/O or task scheduling, Fujihack calls the existing functions already present in the camera's ROM.

Because these functions exist at fixed absolute addresses that vary between models and firmware versions, the `NSTUB` macro in `model/stub.h` is used to define these entry points. 

*   **Standard Mode**: Defines a plain ELF symbol, allowing the linker to resolve function calls directly to firmware addresses [model/stub.h:25-28]().
*   **FPIC Mode**: Creates a small assembly trampoline. This is used when the code must be Position Independent (PIC), utilizing the `r9` register to jump to the target address [model/stub.h:13-22]().

For details on implementation and compilation flags, see **[NSTUB Stub Mechanism](#3.1)**.

Sources: [model/stub.h:5-31]()

---

## Supported Model Headers

Each supported camera model has a corresponding header file in the `model/` directory (e.g., `xa2_130.h`, `xf1_101.h`). These files act as a database of "magic numbers" discovered through reverse engineering.

### Key Definitions in Model Headers
| Category | Example Symbols | Description |
| :--- | :--- | :--- |
| **Hardware** | `SCREEN_WIDTH`, `SCREEN_HEIGHT` | Physical dimensions of the display buffer [model/xa2_130.h:14-15](). |
| **Memory Maps** | `MEM_UNUSED_SPACE`, `MEM_INPUT_MAP` | Safe regions for code injection and pointers to button states [model/xa2_130.h:38-41](). |
| **Firmware Hooks** | `FIRM_INSTAX_MENU`, `MEM_PTP_9805` | Locations where Fujihack patches the firmware to gain control [model/xa2_130.h:25-33](). |
| **RTOS Stubs** | `fuji_fopen`, `fuji_task_sleep` | Addresses of internal OS functions mapped via `NSTUB` [model/xa2_130.h:61-74](). |

The model headers also define model-specific capabilities, such as whether a model supports the custom firmware executor or specific UI hacks [model/xf1_101.h:13-17]().

For a full list of supported models and instructions on adding new ones, see **[Supported Model Headers](#3.2)**.

**Entity Mapping: Code to Hardware**
```mermaid
graph LR
    subgraph "Code Entities (model/*.h)"
        MEM_EEP["MEM_EEP_START"]
        MEM_SCREEN["MEM_OPENGL_BUFFERS"]
        MEM_TIMER["MEM_MS_TIMER"]
    end

    subgraph "Camera Hardware/State"
        EEPROM["EEPROM Settings Storage"]
        LCD["LCD Display Buffer"]
        RTC["System Millisecond Clock"]
    end

    MEM_EEP -- "Points to" --> EEPROM
    MEM_SCREEN -- "Points to" --> LCD
    MEM_TIMER -- "Points to" --> RTC
```
Sources: [model/xa2_130.h:36-48](), [model/xf1_101.h:49-57]()

---

## Child Pages
- **[NSTUB Stub Mechanism](#3.1)**: Deep dive into `model/stub.h`, symbol assignment, and the `STUBS` / `FPIC` preprocessor flags.
- **[Supported Model Headers](#3.2)**: Detailed breakdown of constants for X-A2, X-F1, X-T20, and others, including memory addresses for PTP and display buffers.

---

