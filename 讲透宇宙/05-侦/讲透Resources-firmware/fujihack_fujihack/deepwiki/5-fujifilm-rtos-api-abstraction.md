<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 5 Fujifilm RTOS API Abstraction · fetched 2026-11-16 -->

# Fujifilm RTOS API Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile_flags.txt](compile_flags.txt)
- [src/ff_eeprom.h](src/ff_eeprom.h)
- [src/ff_io.h](src/ff_io.h)
- [src/ff_ptp.h](src/ff_ptp.h)
- [src/ff_screen.h](src/ff_screen.h)
- [src/ff_soc.h](src/ff_soc.h)
- [src/ff_sqlite.h](src/ff_sqlite.h)
- [src/ff_syslog.h](src/ff_syslog.h)
- [src/ff_task.h](src/ff_task.h)
- [src/hijack.c](src/hijack.c)
- [src/hijack.h](src/hijack.h)

</details>



Fujihack interacts with the camera's proprietary RTOS through a set of abstraction headers (prefixed with `ff_`). These headers provide a C-compatible interface to the camera's internal functions, which are mapped to absolute memory addresses via the [NSTUB Stub Mechanism](#3.1). This layer covers essential system services including file I/O, task scheduling, screen rendering, and hardware-specific integrations like EEPROM and SQLite.

### System Architecture Overview

The abstraction layer bridges the gap between the high-level Fujihack application code and the low-level firmware routines.

**Fujifilm Abstraction Map**

```mermaid
graph TD
    subgraph "Fujihack Space"
        [portable_ui.c] --> [ff_screen.h]
        [loader.c] --> [ff_io.h]
        [main.c] --> [ff_task.h]
    end

    subgraph "Abstraction Layer (Code Entity Space)"
        [ff_io.h] --> fuji_fopen["fuji_fopen()"]
        [ff_task.h] --> fuji_create_task["fuji_create_task()"]
        [ff_screen.h] --> fuji_screen_write["fuji_screen_write()"]
        [ff_sqlite.h] --> fuji_init_sqlite["fuji_init_sqlite()"]
    end

    subgraph "Camera RTOS (Firmware Space)"
        fuji_fopen --> RTOS_FS["Filesystem Driver"]
        fuji_create_task --> RTOS_SCHED["Scheduler"]
        fuji_screen_write --> RTOS_GFX["VGLib / Rasterizer"]
        fuji_init_sqlite --> RTOS_DB["FFDB Engine"]
    end
```

Sources: [src/ff_io.h:1-101](), [src/ff_task.h:1-63](), [src/ff_screen.h:1-100](), [src/ff_sqlite.h:1-81]()

---

### File I/O and POSIX Layer

The `ff_io.h` header defines the primary interface for SD card access. Unlike standard POSIX calls, Fujifilm’s internal I/O is asynchronous and uses a callback-based system. Fujihack provides a shim to make these calls behave synchronously for compatibility with standard C libraries.

*   **Core Functions**: `fuji_fopen`, `fuji_fread`, `fuji_fwrite`, and `fuji_fclose` [src/ff_io.h:79-82]().
*   **Input Handling**: Defines `FujiKey` enums (e.g., `KEY_OK`, `KEY_DISPBACK`) and the `FujiInputMap` struct for processing physical button presses [src/ff_io.h:9-38]().
*   **Directory Services**: `fuji_dir_open` and `fuji_dir_next` allow iterating over files using a internal global reading state [src/ff_io.h:95-96]().

For details, see [File I/O and POSIX Layer](#5.1).

Sources: [src/ff_io.h:1-101]()

---

### Task Management and Scheduling

The camera runs a multi-tasking RTOS. Fujihack uses `ff_task.h` to spawn background processes and manage execution timing.

*   **Task Creation**: `fuji_create_task` is used to initialize new threads within the OS [src/ff_task.h:34]().
*   **Timers**: `fuji_wait_task_start` allows for delayed or repeating execution via `FUJI_TASK_TIMEOUT` or `FUJI_TASK_REPEAT` modes [src/ff_task.h:44-54]().
*   **Inter-task Communication**: `fuji_task_event` sends `FujiEventReq` packets between different system tasks [src/ff_task.h:8-16]().

For details, see [Task Management and Scheduling](#5.2).

Sources: [src/ff_task.h:1-63]()

---

### Screen and Rasterizer API

Rendering text and graphics is handled via `ff_screen.h`. This interface interacts with the camera's "VGLib" (Vector Graphics Library) and the hardware rasterizer.

*   **Text Rendering**: `fuji_screen_write` outputs permanent ASCII text to specific coordinates [src/ff_screen.h:29]().
*   **Primitive Drawing**: `fuji_rst_rect` draws rectangles with specified thickness and transparency [src/ff_screen.h:77-93]().
*   **Buffer Management**: The `OpenGLBuffers` struct tracks the triple-buffering system used by the camera at the `MEM_OPENGL_BUFFERS` memory location [src/ff_screen.h:12-18]().

For details, see [Screen and Rasterizer API](#5.3).

Sources: [src/ff_screen.h:1-100]()

---

### Memory, EEPROM, and SQLite Integration

Fujifilm cameras use SQLite (v3.6.22) for internal databases (referred to as "FFDB") and EEPROM for persistent configuration.

*   **SQLite**: `ff_sqlite.h` provides wrappers like `sqlite_exec` and `fuji_init_sqlite` [src/ff_sqlite.h:16-32](). Fujihack hijacks the memory allocator via `sqlite3_mem_methods` to manage heap usage [src/ff_sqlite.h:37-46]().
*   **EEPROM**: `ff_eeprom.h` provides macros like `GET_EEP` and `SET_EEP` to access the memory-mapped EEPROM start at `MEM_EEP_START` [src/ff_eeprom.h:20-21](). This is used to read model numbers, vendor strings, and PTP IDs [src/ff_eeprom.h:6-18]().
*   **GPIO**: Basic SoC GPIO access is defined in `ff_soc.h` for specific hardware like the FF4224 [src/ff_soc.h:1-8]().

For details, see [Memory, EEPROM, and SQLite Integration](#5.4).

Sources: [src/ff_sqlite.h:1-81](), [src/ff_eeprom.h:1-27](), [src/ff_soc.h:1-8]()

---

### Assembly Patching Utilities

To facilitate the injection of these APIs into the proprietary firmware, Fujihack includes a `hijack.h` utility layer for runtime instruction modification.

**Instruction Generation Logic**

| Function | Purpose | Instruction |
| :--- | :--- | :--- |
| `generate_branch` | Creates a relative jump | `B <target>` [src/hijack.c:4-7]() |
| `generate_call` | Creates a subroutine call | `BL <target>` [src/hijack.c:9-12]() |
| `generate_nop` | Inerts a no-operation | `NOP` (0xe320f000) [src/hijack.c:14-16]() |
| `generate_return` | Forces a function return | `BX LR` (0xe12fff1e) [src/hijack.c:18-20]() |

Sources: [src/hijack.c:1-27](), [src/hijack.h:1-26]()

---

