<!-- source: DeepWiki mcp.deepwiki.com · repo fujihack/fujihack · page 6 Frontier UI and Application Framework · fetched 2026-11-16 -->

# Frontier UI and Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/Makefile](src/Makefile)
- [src/lib.c](src/lib.c)
- [src/sys.c](src/sys.c)

</details>



The **Frontier Framework** is a portable software layer located in `src/portable/` that provides a standardized environment for building interactive user interfaces and loading external applications on Fujifilm cameras. It abstracts the underlying camera hardware and RTOS, offering a Nuklear-inspired UI engine, a BMP graphics library, and a dynamic ELF loader with symbol management.

## Framework Architecture

The framework acts as a bridge between the low-level Fujifilm RTOS (accessible via `src/sys.c`) and high-level application logic. It manages the lifecycle of the UI, handles input mapping, and provides the necessary shims to run standard C code.

### System Integration Overview
The following diagram illustrates how the Frontier components interact with the camera hardware and the core Fujihack logic.

**Frontier System Context**
```mermaid
graph TD
    subgraph "Application Space"
        APP["External ELF App"]
        UI["UI Engine (ui.c)"]
    end

    subgraph "Frontier Framework (src/portable/)"
        LOADER["ELF Loader (loader.c)"]
        SYM["Symbol Manager (sym.c)"]
        BMP["BMP Graphics (bmp.c)"]
    end

    subgraph "Hardware Abstraction (src/)"
        SYS["System Shims (sys.c)"]
        SCR["Screen Driver (screen.c)"]
        IO["IO/UART (io.c)"]
    end

    APP --> LOADER
    UI --> BMP
    BMP --> SCR
    UI --> SYS
    LOADER --> SYM
    SYS --> IO
```
Sources: [src/Makefile:6-7](), [src/sys.c:1-11]()

---

## UI Engine (Frontier)
The UI engine in `src/portable/ui.c` implements a retained-state, immediate-mode-inspired layout system. It handles the positioning of elements, user navigation via camera buttons, and the rendering lifecycle.

*   **Lifecycle**: Managed through `ui_frame()`, `ui_update()`, and `ui_reset()`.
*   **Navigation**: Uses `select_x` and `select_y` state to track focus, integrated with `sys_check_key` which maps `FujiKey` enums to physical hardware registers [src/sys.c:12-35]().
*   **Primitives**: Provides high-level widgets like `ui_button`, `ui_text`, and `ui_container`.

For details, see [UI Engine (Frontier)](#6.1).

## BMP Graphics Library
The graphics library provides the drawing backend for the UI and general-purpose image manipulation. It operates on a 32-bit RGBX color format (`bmp_pixel`).

*   **Rendering**: Supports primitives like `bmp_fill_rect` and string rendering using a built-in 5x7 monochrome font (`bmp_char`).
*   **Buffer Management**: Integrates with `src/screen.c` to implement a triple-buffer write pattern using `MEM_OPENGL_BUFFERS`, ensuring flicker-free updates on the camera display.
*   **Coordinate System**: Abstracted via `bmp_screen_width()` and `bmp_screen_height()` to support different camera models.

For details, see [BMP Graphics Library](#6.2).

## ELF Loader and Symbol Manager
The Frontier framework allows the camera to execute external code dynamically. This is handled by a custom ELF loader and a global symbol table.

*   **Loader**: `src/portable/loader.c` handles `loader_init_elf`, relocation (supporting `R_ARM_CALL`, `ABS32`, etc.), and execution via `safe_func_exec` [src/portable/loader.c:1-30]().
*   **Symbol Management**: `src/portable/sym.c` maintains a registry of firmware function addresses and framework exports, allowing external apps to call internal camera functions by name.
*   **App Lifecycle**: `src/portable/app.c` manages loading applications from the SD card via `sys_load_app`.

For details, see [ELF Loader and Symbol Manager](#6.3).

## System Abstraction and POSIX Shims
To facilitate portability, Frontier provides a set of POSIX-like shims and system abstractions in `src/sys.c` and `src/io.c`.

*   **Input**: `sys_check_key` abstracts the `FujiInputMap` located at `MEM_INPUT_MAP` [src/sys.c:29-31]().
*   **Timing**: `msleep` wraps `fuji_task_sleep`, and `sys_get_ticks` reads from the hardware timer at `MEM_MS_TIMER` [src/sys.c:37-51]().
*   **Standard IO**: `printf` and `puts` are routed through UART or the on-screen debugger via `src/io.c`.
*   **Stubs**: Provides minimal implementations for `_getpid`, `_kill`, and `_isatty` to satisfy the requirements of linked C libraries [src/sys.c:57-67]().

For details, see [System Abstraction and POSIX Shims](#6.4).

### Code Entity Mapping
This table maps the conceptual framework components to their primary implementation files and key symbols.

| Component | File Path | Key Symbols |
| :--- | :--- | :--- |
| **UI Core** | `src/portable/ui.c` | `ui_frame`, `ui_button`, `UiDimensions` |
| **Graphics** | `src/portable/bmp.c` | `bmp_pixel`, `bmp_render_bmp`, `bmp_string` |
| **ELF Loader** | `src/portable/loader.c` | `loader_relocate`, `loader_exec` |
| **Symbols** | `src/portable/sym.c` | `GlobalSyms`, `sym_new`, `_symbol_table_start` |
| **System** | `src/sys.c` | `sys_check_key`, `msleep`, `sys_get_ticks` |
| **Assembly** | `src/portable/asm.c` | `asm_gen_call` |

Sources: [src/Makefile:6-7](), [src/sys.c:1-84]()

---

