# Page: MicroPython Introduction

# MicroPython Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/develop/extendingmicropython.rst](docs/develop/extendingmicropython.rst)
- [docs/develop/img/bitmap.png](docs/develop/img/bitmap.png)
- [docs/develop/img/collision.png](docs/develop/img/collision.png)
- [docs/develop/img/linprob.png](docs/develop/img/linprob.png)
- [docs/develop/index.rst](docs/develop/index.rst)
- [docs/develop/library.rst](docs/develop/library.rst)
- [docs/develop/maps.rst](docs/develop/maps.rst)
- [docs/develop/memorymgt.rst](docs/develop/memorymgt.rst)
- [docs/develop/optimizations.rst](docs/develop/optimizations.rst)
- [docs/develop/qstr.rst](docs/develop/qstr.rst)
- [docs/develop/support_tiers.rst](docs/develop/support_tiers.rst)
- [docs/esp8266/tutorial/intro.rst](docs/esp8266/tutorial/intro.rst)
- [docs/index.rst](docs/index.rst)
- [docs/library/gc.rst](docs/library/gc.rst)
- [docs/library/machine.Pin.rst](docs/library/machine.Pin.rst)
- [docs/library/machine.UART.rst](docs/library/machine.UART.rst)
- [docs/library/micropython.rst](docs/library/micropython.rst)
- [docs/library/neopixel.rst](docs/library/neopixel.rst)
- [docs/psoc-edge/general.rst](docs/psoc-edge/general.rst)
- [docs/psoc-edge/img/kit-pse84-ai.png](docs/psoc-edge/img/kit-pse84-ai.png)
- [docs/psoc-edge/img/kit_pse84_ai_pinout.png](docs/psoc-edge/img/kit_pse84_ai_pinout.png)
- [docs/psoc-edge/installation.rst](docs/psoc-edge/installation.rst)
- [docs/psoc-edge/links.rst](docs/psoc-edge/links.rst)
- [docs/psoc-edge/quickref.rst](docs/psoc-edge/quickref.rst)
- [docs/pyboard/tutorial/lcd160cr_skin.rst](docs/pyboard/tutorial/lcd160cr_skin.rst)
- [docs/reference/constrained.rst](docs/reference/constrained.rst)
- [docs/reference/glossary.rst](docs/reference/glossary.rst)
- [docs/reference/speed_python.rst](docs/reference/speed_python.rst)
- [docs/templates/topindex.html](docs/templates/topindex.html)
- [examples/hwapi/README.md](examples/hwapi/README.md)
- [ports/esp8266/README.md](ports/esp8266/README.md)
- [py/modmicropython.c](py/modmicropython.c)
- [tests/micropython/const_alltypes.py](tests/micropython/const_alltypes.py)
- [tests/micropython/const_alltypes.py.exp](tests/micropython/const_alltypes.py.exp)
- [tests/micropython/schedule_kbd_intr.py](tests/micropython/schedule_kbd_intr.py)
- [tests/micropython/schedule_kbd_intr.py.exp](tests/micropython/schedule_kbd_intr.py.exp)
- [tests/ports/psoc-edge/signal.py](tests/ports/psoc-edge/signal.py)
- [tests/ports/psoc-edge/signal.py.exp](tests/ports/psoc-edge/signal.py.exp)

</details>



MicroPython is a lean and efficient implementation of the Python 3 programming language that is optimized to run on microcontrollers and in constrained environments [README.md:9-10](). It implements the entire Python 3.4 syntax (including exceptions, `with`, `yield from`, etc., and additionally `async`/`await` keywords from Python 3.5 and select features from later versions) [README.md:13-15]().

This page provides a high-level overview of MicroPython as an embedded Python implementation, its purpose, and scope.

Sources: [README.md:9-15]()

## System Architecture Overview

The following diagram illustrates how high-level components of MicroPython map to their corresponding code entities in the repository structure.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CoreRuntime["Core Python Runtime"]
        CrossCompiler["Cross Compiler"]
        HardwarePorts["Hardware Ports"]
        ExtModules["Extended C Modules"]
    end
    
    subgraph "CodeEntitySpace"
        PyDir["py/ (Compiler, VM, GC, Objects)"]
        MpyCrossDir["mpy-cross/ (Bytecode compilation)"]
        PortsDir["ports/ (STM32, ESP32, RP2, Unix)"]
        ExtmodDir["extmod/ (Network, Storage, USB)"]
    end
    
    CoreRuntime --> PyDir
    CrossCompiler --> MpyCrossDir
    HardwarePorts --> PortsDir
    ExtModules --> ExtmodDir
```
Sources: [README.md:104-115]()

## 1.1. Core Features and Capabilities

MicroPython provides core data types (`str`, `bytes`, `bytearray`, `tuple`, `list`, `dict`, `set`, `frozenset`, `array.array`, `collections.namedtuple`, classes, and instances) [README.md:16-18]() and built-in modules (`os`, `sys`, `time`, `re`, `struct`, etc.) [README.md:18-19](). It also includes MicroPython-specific modules to access hardware functionality and peripherals such as GPIO, Timers, ADC, DAC, PWM, SPI, I2C, CAN, Bluetooth, and USB [README.md:28-30]().

For details on MicroPython's object model, memory management, and runtime capabilities, see [Core Features and Capabilities](#1.1).

Sources: [README.md:16-30]()

## 1.2. Supported Platforms

MicroPython runs on a wide range of microcontrollers, as well as on Unix-like systems (including Linux, BSD, macOS, WSL) and Windows systems [README.md:124-125](). Microcontroller targets can be as small as 256kiB flash + 16kiB RAM [README.md:127](). Ports exist for architectures such as ARM STM32, ESP32, ESP8266, Raspberry Pi RP2040/RP2350 (RP2), nRF, MIMXRT, SAMD, Zephyr, and others [docs/index.rst:4-21](), [docs/templates/topindex.html:46-93]().

For a survey of hardware platforms supported by MicroPython ports, see [Supported Platforms](#1.2).

Sources: [README.md:124-127](), [docs/index.rst:4-21](), [docs/templates/topindex.html:46-93]()

## 1.3. Getting Started and Contributing

MicroPython source code is organized into a clean repository layout, including the core Python implementation in `py/`, the cross-compiler in `mpy-cross/`, port-specific code in `ports/`, external dependencies in `lib/`, tests in `tests/`, documentation in `docs/`, additional C modules in `extmod/`, and tools in `tools/` [README.md:104-115](). Building components is typically performed using `make` (or `gmake` on BSD) along with a C compiler and Python 3.3+ [README.md:117-118](), while some ports like RP2 and ESP32 additionally use CMake [README.md:119]().

MicroPython is an open-source project licensed under the MIT license and welcomes contributions following the code conventions and contributor guidelines [README.md:94-99]().

For details on building MicroPython for the first time, repository layout, code conventions, and the contribution workflow, see [Getting Started and Contributing](#1.3).

Sources: [README.md:94-119]()

---

# Page: Core Features and Capabilities

# Core Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/develop/extendingmicropython.rst](docs/develop/extendingmicropython.rst)
- [docs/develop/img/bitmap.png](docs/develop/img/bitmap.png)
- [docs/develop/img/collision.png](docs/develop/img/collision.png)
- [docs/develop/img/linprob.png](docs/develop/img/linprob.png)
- [docs/develop/index.rst](docs/develop/index.rst)
- [docs/develop/library.rst](docs/develop/library.rst)
- [docs/develop/maps.rst](docs/develop/maps.rst)
- [docs/develop/memorymgt.rst](docs/develop/memorymgt.rst)
- [docs/develop/optimizations.rst](docs/develop/optimizations.rst)
- [docs/develop/qstr.rst](docs/develop/qstr.rst)
- [docs/esp8266/tutorial/intro.rst](docs/esp8266/tutorial/intro.rst)
- [docs/library/gc.rst](docs/library/gc.rst)
- [docs/library/micropython.rst](docs/library/micropython.rst)
- [docs/library/neopixel.rst](docs/library/neopixel.rst)
- [docs/library/sys.rst](docs/library/sys.rst)
- [docs/pyboard/tutorial/lcd160cr_skin.rst](docs/pyboard/tutorial/lcd160cr_skin.rst)
- [docs/reference/constrained.rst](docs/reference/constrained.rst)
- [docs/reference/glossary.rst](docs/reference/glossary.rst)
- [docs/reference/speed_python.rst](docs/reference/speed_python.rst)
- [examples/hwapi/README.md](examples/hwapi/README.md)
- [ports/esp8266/README.md](ports/esp8266/README.md)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modmicropython.c](py/modmicropython.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)
- [tests/micropython/const_alltypes.py](tests/micropython/const_alltypes.py)
- [tests/micropython/const_alltypes.py.exp](tests/micropython/const_alltypes.py.exp)
- [tests/micropython/schedule_kbd_intr.py](tests/micropython/schedule_kbd_intr.py)
- [tests/micropython/schedule_kbd_intr.py.exp](tests/micropython/schedule_kbd_intr.py.exp)

</details>



This page provides an overview of MicroPython's core features and capabilities, focusing on the fundamental components that make up the MicroPython runtime. It covers the object model, memory management, runtime execution environment, and other essential features that enable Python code to run on microcontrollers and other resource-constrained environments.

For information about specific hardware platforms supported by MicroPython, see [Supported Platforms](#1.2). For a deeper dive into the internal architecture, see [Core Architecture](#2).

Sources: [py/runtime.c:71-195](), [py/mpconfig.h:1-114]()

## Object Representation

MicroPython implements a Python object system optimized for memory-constrained environments. The object representation is configurable at build time to balance memory usage against performance.

### Object Types

MicroPython objects are represented using a tagged pointer scheme that allows efficient storage and manipulation of different types of data. The object representation is defined in `[py/obj.h:37-46]()`. There are four possible object representation schemes (A, B, C, and D), which can be selected at build time via the `MICROPY_OBJ_REPR` configuration option (`[py/mpconfig.h:126-143]()`).

Title: Object Representation Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        OBJ["mp_obj_t"]
        SMALL["mp_obj_is_small_int"]
        QSTR["mp_obj_is_qstr"]
        IMM["mp_obj_is_immediate_obj"]
        PTR["mp_obj_is_obj"]
    end

    subgraph "Natural Language Space"
        O["MicroPython Object"] --> OBJ
        OBJ --> |"xxxx...xxx1"| SMALL
        OBJ --> |"xxxx...x010"| QSTR
        OBJ --> |"xxxx...x110"| IMM
        OBJ --> |"xxxx...xx00"| PTR
    end
```

Sources: [py/obj.h:37-128](), [py/mpconfig.h:126-144]()

### Base Object Structure

All heap-allocated objects in MicroPython have a common base structure `mp_obj_base_t` that includes a pointer to the object's type (`[py/obj.h:52-57]()`).

Title: Base Object Structure
```mermaid
graph TD
    subgraph "Code Entity Space"
        BASE["mp_obj_base_t"]
        TYPE["mp_obj_type_t *type"]
    end

    subgraph "Natural Language Space"
        BASE -->|"Contains"| TYPE
    end
```

Sources: [py/obj.h:52-57]()

## Type System

MicroPython implements a type system that supports Python's object-oriented features while minimizing memory usage.

### Type Objects

Type objects defined by `mp_obj_type_t` specify the behavior of objects through function pointers and slots, handling operations like attribute access, method calls, and arithmetic operations (`[py/objtype.c:47-149]()`).

Title: Type Object Structure and Lookup
```mermaid
graph TD
    subgraph "Code Entity Space"
        TYPE["mp_obj_type_t"]
        LOOKUP["mp_obj_class_lookup"]
        MAKE_NEW["make_new"]
        PRINT["print"]
        UNARY["unary_op"]
    end

    subgraph "Natural Language Space"
        TYPE -->|"Defines Slots"| MAKE_NEW
        TYPE -->|"Defines Slots"| PRINT
        TYPE -->|"Defines Slots"| UNARY
        LOOKUP -->|"Searches Type Hierarchy"| TYPE
    end
```

Sources: [py/objtype.c:47-149](), [py/obj.h:48-57]()

## Memory Management

MicroPython includes a garbage collector and memory allocation system designed for embedded systems with limited RAM.

### Garbage Collection and Allocation

The memory management subsystem tracks heap memory allocations using `mp_state_mem_t` and `mp_state_mem_area_t` structures (`[py/mpstate.h:103-166]()`). Functions such as `m_malloc`, `m_new`, and `m_new_obj` interface directly with the memory allocator (`[py/misc.h:101-134]`).

Title: Memory Allocation and GC Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        MALLOC["m_malloc"]
        NEW["m_new"]
        NEW_OBJ["m_new_obj"]
        MEM_STATE["mp_state_mem_t"]
    end

    subgraph "Natural Language Space"
        NEW -->|"Wraps"| MALLOC
        NEW_OBJ -->|"Allocates Type"| NEW
        MALLOC -->|"Managed By"| MEM_STATE
    end
```

Sources: [py/mpstate.h:103-166](), [py/misc.h:101-134](), [py/gc.c:39-100]()

## Runtime Environment

MicroPython's runtime environment manages execution contexts, name resolution, and startup initialization via `mp_init()` (`[py/runtime.c:71-128]()`).

### State Management

Global VM and thread state is organized into `mp_state_vm_t`, `mp_state_thread_t`, and managed context structures (`[py/mpstate.h:170-195]()`).

Title: Runtime State Context
```mermaid
graph TD
    subgraph "Code Entity Space"
        VM_STATE["mp_state_vm_t"]
        GLOBALS["mp_globals_get"]
        LOCALS["mp_locals_get"]
        INIT["mp_init"]
    end

    subgraph "Natural Language Space"
        INIT -->|"Initializes VM"| VM_STATE
        GLOBALS -->|"Retrieves Active Globals"| VM_STATE
        LOCALS -->|"Retrieves Active Locals"| VM_STATE
    end
```

Sources: [py/runtime.c:71-128](), [py/mpstate.h:170-195]()

## Core Data Types

MicroPython implements essential data types like strings, lists, dicts, and numeric objects with low overhead.

### String and Numeric Operations

Strings and byte sequences are handled via `mp_obj_str_t` and manipulated using functions like `get_substring_data` (`[py/objstr.c:79-97]()`).

Title: String and Object Handling
```mermaid
graph TD
    subgraph "Code Entity Space"
        STR_PRINT["mp_str_print_quoted"]
        STR_JSON["mp_str_print_json"]
        GET_TYPE["mp_obj_get_type"]
    end

    subgraph "Natural Language Space"
        STR_PRINT -->|"Formats Raw Bytes"| STR_JSON
        GET_TYPE -->|"Identifies Object Type"| STR_PRINT
    end
```

Sources: [py/objstr.c:79-174](), [py/obj.c:56-112]()

## Exception Handling

MicroPython implements exceptions via `mp_obj_exception_t` and non-local jumps (`nlr`), supporting emergency buffers when memory is exhausted (`[py/objexcept.c:56-127]()`).

Title: Exception Handling Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space"
        EXC_PRINT["mp_obj_exception_print"]
        GET_EXC["get_native_exception"]
        EMG_BUF["mp_init_emergency_exception_buf"]
    end

    subgraph "Natural Language Space"
        EXC_PRINT -->|"Inspects Instance"| GET_EXC
        EMG_BUF -->|"Fallback Allocation"| EXC_PRINT
    end
```

Sources: [py/objexcept.c:56-165]()

## Module System

Modules are registered and tracked in global registries such as `mp_loaded_modules_dict` and `mp_module___main__` (`[py/runtime.c:62-67]()`).

Title: Module Loading and Execution
```mermaid
graph TD
    subgraph "Code Entity Space"
        MAIN_MOD["mp_module___main__"]
        SYS_VER["mp_sys_version_obj"]
        SYS_EXIT["mp_sys_exit"]
    end

    subgraph "Natural Language Space"
        MAIN_MOD -->|"Registers Globals"| SYS_VER
        SYS_EXIT -->|"Raises SystemExit"| SYS_VER
    end
```

Sources: [py/runtime.c:62-67](), [py/modsys.c:58-196]()

## Scheduler and Multitasking

MicroPython features a cooperative scheduling system (`py/scheduler.c`) allowing asynchronous task execution and exception scheduling via `mp_sched_schedule` (`[py/scheduler.c:163-172]()`).

Title: Scheduler and Task Execution
```mermaid
graph TD
    subgraph "Code Entity Space"
        SCHED["mp_sched_schedule"]
        RUN["mp_sched_run_pending"]
        LOCK["mp_sched_lock"]
    end

    subgraph "Natural Language Space"
        SCHED -->|"Queues Callback"| RUN
        LOCK -->|"Protects Critical Sections"| RUN
    end
```

Sources: [py/scheduler.c:34-172]()

## Configuration System

MicroPython uses compile-time configuration flags in `[py/mpconfig.h:84-114]()` and port-specific headers to set feature ROM levels (`MICROPY_CONFIG_ROM_LEVEL_CORE_FEATURES`, etc.).

Title: Build Configuration Hierarchy
```mermaid
graph TD
    subgraph "Code Entity Space"
        MPCONFIG["py/mpconfig.h"]
        PORTCONFIG["mpconfigport.h"]
    end

    subgraph "Natural Language Space"
        MPCONFIG -->|"Defines Defaults"| PORTCONFIG
    end
```

Sources: [py/mpconfig.h:84-114]()

## Summary of Core Capabilities

| Feature | Description | Code Pointer |
|---------|-------------|--------------|
| Object System | Tagged pointer representation | `[py/obj.h]()` |
| Memory Allocation | Garbage collection and heap management | `[py/mpstate.h](), [py/misc.h]()` |
| Runtime Environment | State initialization and execution context | `[py/runtime.c]()` |
| Scheduler | Cooperative task scheduling | `[py/scheduler.c]()` |
| Exception Handling | NLR-based exceptions and emergency buffers | `[py/objexcept.c]()` |

Sources: [py/mpconfig.h](), [py/obj.h](), [py/runtime.c](), [py/gc.c]()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/develop/support_tiers.rst](docs/develop/support_tiers.rst)
- [docs/esp32/quickref.rst](docs/esp32/quickref.rst)
- [docs/esp8266/general.rst](docs/esp8266/general.rst)
- [docs/esp8266/quickref.rst](docs/esp8266/quickref.rst)
- [docs/esp8266/tutorial/apa102.rst](docs/esp8266/tutorial/apa102.rst)
- [docs/esp8266/tutorial/index.rst](docs/esp8266/tutorial/index.rst)
- [docs/esp8266/tutorial/network_basics.rst](docs/esp8266/tutorial/network_basics.rst)
- [docs/esp8266/tutorial/ssd1306.rst](docs/esp8266/tutorial/ssd1306.rst)
- [docs/index.rst](docs/index.rst)
- [docs/library/machine.Pin.rst](docs/library/machine.Pin.rst)
- [docs/library/machine.UART.rst](docs/library/machine.UART.rst)
- [docs/library/network.LAN.rst](docs/library/network.LAN.rst)
- [docs/library/network.USBD_NCM.rst](docs/library/network.USBD_NCM.rst)
- [docs/library/network.WIZNET5K.rst](docs/library/network.WIZNET5K.rst)
- [docs/library/network.WLAN.rst](docs/library/network.WLAN.rst)
- [docs/library/network.WLANWiPy.rst](docs/library/network.WLANWiPy.rst)
- [docs/library/network.rst](docs/library/network.rst)
- [docs/psoc-edge/general.rst](docs/psoc-edge/general.rst)
- [docs/psoc-edge/img/kit-pse84-ai.png](docs/psoc-edge/img/kit-pse84-ai.png)
- [docs/psoc-edge/img/kit_pse84_ai_pinout.png](docs/psoc-edge/img/kit_pse84_ai_pinout.png)
- [docs/psoc-edge/installation.rst](docs/psoc-edge/installation.rst)
- [docs/psoc-edge/links.rst](docs/psoc-edge/links.rst)
- [docs/psoc-edge/quickref.rst](docs/psoc-edge/quickref.rst)
- [docs/pyboard/hardware/index.rst](docs/pyboard/hardware/index.rst)
- [docs/pyboard/quickref.rst](docs/pyboard/quickref.rst)
- [docs/pyboard/tutorial/fading_led.rst](docs/pyboard/tutorial/fading_led.rst)
- [docs/pyboard/tutorial/index.rst](docs/pyboard/tutorial/index.rst)
- [docs/rp2/quickref.rst](docs/rp2/quickref.rst)
- [docs/templates/topindex.html](docs/templates/topindex.html)
- [extmod/network_usbd_ncm.c](extmod/network_usbd_ncm.c)
- [extmod/network_usbd_ncm.h](extmod/network_usbd_ncm.h)
- [tests/ports/psoc-edge/signal.py](tests/ports/psoc-edge/signal.py)
- [tests/ports/psoc-edge/signal.py.exp](tests/ports/psoc-edge/signal.py.exp)

</details>



This page surveys the hardware platforms, microcontrollers, and host operating systems supported by MicroPython ports. It details port architectures, configuration hierarchies, hardware abstraction layer (HAL) mappings, board-specific pin configurations, and runtime execution environments.

## Overview of MicroPython Port Architecture

MicroPython is structured to isolate platform-agnostic interpreter code from hardware-specific implementations [README.md:104-115](). The core execution engine interacts with hardware through defined port directories (`ports/`), which implement target-specific initialization, memory management, and peripheral drivers.

```mermaid
flowchart TB
    subgraph Core_Space ["Core MicroPython Execution"]
        mp_exec_src["py/gc.c"]
        mp_VM["py/vm.c"]
        mp_compile["py/compile.c"]
    end
    
    subgraph Port_Space ["Hardware Ports & Host Environments"]
        stm32_main["ports/stm32/main.c"]
        esp32_main["ports/esp32/main.c"]
        rp2_main["ports/rp2/main.c"]
        unix_main["ports/unix/main.c"]
        windows_main["ports/windows/main.c"]
    end
    
    mp_exec_src --> stm32_main
    mp_exec_src --> esp32_main
    mp_exec_src --> rp2_main
    mp_exec_src --> unix_main
    mp_exec_src --> windows_main
    
    mp_VM --> stm32_main
    mp_VM --> esp32_main
    mp_VM --> rp2_main
    mp_VM --> unix_main
    
    mp_compile --> stm32_main
    mp_compile --> esp32_main
    mp_compile --> rp2_main
```

Sources: [README.md:104-115](), [docs/index.rst:1-21]()

## Main Port Families

MicroPython targets a wide spectrum of hardware, ranging from resource-constrained microcontrollers (`256kiB` flash, `16kiB` RAM) to desktop operating systems [README.md:121-127]().

### STM32 Port

The STM32 port targets STMicroelectronics ARM Cortex-M microcontrollers [docs/templates/topindex.html:46-93](), offering comprehensive peripheral access via the STM32Cube HAL.

- **Supported Families**: STM32F0, STM32F4, STM32F7, STM32G0, STM32G4, STM32H5, STM32H7, STM32L0, STM32L1, STM32L4, STM32WB, STM32WL, STM32N6 [docs/pyboard/quickref.rst:3-10]().
- **Key Features**: High-speed GPIO via `machine.Pin`, hardware duplex serial communication via `machine.UART`, SPI, I2C, real-time clock `machine.RTC`, and USB device support [docs/pyboard/quickref.rst:32-236]().

Sources: [docs/pyboard/quickref.rst:3-236](), [docs/templates/topindex.html:46-93]()

### ESP32 Port

The ESP32 port targets Espressif Systems SoCs (ESP32, ESP32-S2, ESP32-S3, ESP32-C3, ESP32-C6) [docs/esp32/quickref.rst:21-23]().

- **Key Features**: Integrated Wi-Fi and Bluetooth managed through `network.WLAN` and bluetooth stacks, ultra-low power co-processor access via `esp32.ULP()`, internal temperature monitoring (`esp32.mcu_temperature()`), and Ethernet MAC support [docs/esp32/quickref.rst:45-176]().

```mermaid
flowchart LR
    py_net["network.WLAN"] --> esp_wlan_driver["ports/esp32/network_wlan.c"]
    py_machine["machine.Pin"] --> esp_gpio_driver["ports/esp32/machine_pin.c"]
    py_uart["machine.UART"] --> esp_uart_driver["ports/esp32/machine_uart.c"]
    
    esp_wlan_driver --> esp_idf_wifi["ESP-IDF Wi-Fi Driver"]
    esp_gpio_driver --> esp_idf_gpio["ESP-IDF GPIO Driver"]
    esp_uart_driver --> esp_idf_uart["ESP-IDF UART Driver"]
```

Sources: [docs/esp32/quickref.rst:21-176](), [docs/library/network.WLAN.rst:4-25]()

### Raspberry Pi RP2 Port

The RP2 port targets RP2040 and RP2350 microcontrollers [docs/rp2/quickref.rst:12-13]().

- **Key Features**: Programmable I/O (`rp2.PIO`) for custom low-level state machines, system timer control via `machine.Timer`, flexible clock frequency management using `machine.freq()`, and Wi-Fi/Bluetooth on Pico W variants [docs/rp2/quickref.rst:36-191]().

Sources: [docs/rp2/quickref.rst:12-191]()

### Unix and Windows Ports

The Unix and Windows host ports execute MicroPython within desktop OS environments [docs/templates/topindex.html:77-79]().

- **Key Features**: Full access to host filesystems, standard BSD sockets, REPL command-line interface, multi-threading via `_thread`, and continuous integration test runner support [README.md:1-22]().

Sources: [README.md:1-22](), [docs/templates/topindex.html:77-79]()

## Port Configuration System

MicroPython uses a hierarchical C preprocessor configuration structure to determine enabled modules, memory heap layouts, and board parameters.

```mermaid
flowchart TD
    py_config["py/mpconfig.h"] --> port_config["ports/[port]/mpconfigport.h"]
    port_config --> variant_config["ports/[port]/mpconfigvariant.h"]
    variant_config --> board_config["boards/[board]/mpconfigboard.h"]
    board_config --> final_build["Firmware Binary Compilation"]
```

Sources: [README.md:104-120](), [docs/library/network.rst:8-37]()

## Hardware Abstraction Layer & Common Interfaces

Ports expose low-level microcontrollers through unified Python modules (`machine`, `network`, `time`). While underlying drivers differ per architecture, they implement standard abstract signatures (e.g., `machine.Pin`, `machine.UART`, `network.WLAN`) [docs/library/machine.Pin.rst:4-18](), [docs/library/machine.UART.rst:4-18](), [docs/library/network.WLAN.rst:4-25]().

```mermaid
flowchart TB
    subgraph Python_API ["Python Application Interface"]
        py_pin["machine.Pin(id, mode, pull)"]
        py_uart["machine.UART(id, baudrate)"]
        py_wlan["network.WLAN(interface_id)"]
    end
    
    subgraph HAL_Layer ["Hardware Abstraction Layer"]
        hal_pin["mp_hal_pin_config()"]
        hal_uart["uart_init0()"]
        hal_wlan["wlan_sta_connect()"]
    end
    
    subgraph Hardware_Drivers ["Target Peripherals / ESP-IDF / STM32Cube"]
        hw_gpio["GPIO Registers"]
        hw_usart["USART Peripheral"]
        hw_wifi["Wi-Fi MAC / PHY"]
    end
    
    py_pin --> hal_pin --> hw_gpio
    py_uart --> hal_uart --> hw_usart
    py_wlan --> hal_wlan --> hw_wifi
```

Sources: [docs/library/machine.Pin.rst:4-107](), [docs/library/machine.UART.rst:4-96](), [docs/library/network.WLAN.rst:4-25](), [docs/library/network.rst:47-151]()

## Additional Embedded Ports

In addition to primary microcontroller architectures, MicroPython supports secondary embedded platforms such as ESP8266 [docs/esp8266/quickref.rst:3-4](), PSOC™ Edge [docs/psoc-edge/quickref.rst:5-6](), Zephyr, Renesas RA, SAMD21/SAMD51, NXP i.MXRT, and CC3200 WiPy [docs/templates/topindex.html:61-91]().

- **ESP8266**: Provides single-chip Wi-Fi integration with `machine.Pin`, `machine.PWM`, and `network.WLAN` [docs/esp8266/quickref.rst:21-82]().
- **PSOC™ Edge**: Infineon edge AI platforms featuring flexible pin naming (`P<port>_<pin>` or `Pin.cpu.<pin>`), configurable multi-level drive strengths (`DRIVE_0` through `DRIVE_7`), and hardware RTC triggers [docs/psoc-edge/quickref.rst:31-188]().

Sources: [docs/esp8266/quickref.rst:3-82](), [docs/psoc-edge/quickref.rst:5-188](), [docs/templates/topindex.html:61-91]()

---

# Page: Getting Started and Contributing

# Getting Started and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODECONVENTIONS.md](CODECONVENTIONS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/develop/gettingstarted.rst](docs/develop/gettingstarted.rst)
- [docs/develop/writingtests.rst](docs/develop/writingtests.rst)
- [docs/library/array.rst](docs/library/array.rst)
- [docs/library/binascii.rst](docs/library/binascii.rst)
- [docs/library/builtins.rst](docs/library/builtins.rst)
- [docs/library/collections.rst](docs/library/collections.rst)
- [docs/library/cryptolib.rst](docs/library/cryptolib.rst)
- [docs/library/errno.rst](docs/library/errno.rst)
- [docs/library/hashlib.rst](docs/library/hashlib.rst)
- [docs/library/heapq.rst](docs/library/heapq.rst)
- [docs/library/io.rst](docs/library/io.rst)
- [docs/library/json.rst](docs/library/json.rst)
- [docs/reference/isr_rules.rst](docs/reference/isr_rules.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [ports/cc3200/main.c](ports/cc3200/main.c)
- [ports/cc3200/serverstask.c](ports/cc3200/serverstask.c)
- [ports/cc3200/tools/smoke.py](ports/cc3200/tools/smoke.py)
- [ports/esp8266/uart_register.h](ports/esp8266/uart_register.h)
- [ports/mimxrt/boards/PHYBOARD_RT1170/board.json](ports/mimxrt/boards/PHYBOARD_RT1170/board.json)
- [ports/mimxrt/boards/PHYBOARD_RT1170/manifest.py](ports/mimxrt/boards/PHYBOARD_RT1170/manifest.py)
- [ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.mk](ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.mk)
- [ports/mimxrt/boards/PHYBOARD_RT1170/pins.csv](ports/mimxrt/boards/PHYBOARD_RT1170/pins.csv)
- [ports/nrf/gccollect.c](ports/nrf/gccollect.c)
- [pyproject.toml](pyproject.toml)
- [tests/cmdline/repl_ctrl_c_interrupt_execution.py](tests/cmdline/repl_ctrl_c_interrupt_execution.py)
- [tests/cmdline/repl_ctrl_c_interrupt_execution.py.exp](tests/cmdline/repl_ctrl_c_interrupt_execution.py.exp)
- [tools/codeformat.py](tools/codeformat.py)
- [tools/uncrustify.cfg](tools/uncrustify.cfg)
- [tools/verifygitlog.py](tools/verifygitlog.py)

</details>



## Purpose and Scope
This page serves as a comprehensive guide for setting up your development environment, building MicroPython from source for the first time, understanding the repository layout, adhering to code conventions, and following the contribution workflow. It bridges the gap between the high-level codebase design and developer operations.

Sources: `[docs/develop/gettingstarted.rst:1-8]()`, `[CODECONVENTIONS.md:1-25]()`

---

## Repository Layout and Directory Structure
The MicroPython source tree is organized into logical components separating core runtime logic, target-specific hardware ports, shared modules, and developer tools.

| Directory | Description |
| :--- | :--- |
| `py/` | Core runtime implementation, including the compiler, virtual machine, object model, and garbage collector. |
| `ports/` | Hardware- and OS-specific implementations (e.g., `unix/`, `stm32/`, `esp32/`, `rp2/`). |
| `extmod/` | Extended modules independent of core architecture (networking, storage, graphics). |
| `mpy-cross/` | Standalone MicroPython cross-compiler for generating bytecode `.mpy` files. |
| `drivers/` | Shared peripheral drivers (sensors, displays, radios). |
| `shared/` | Shared code across ports (e.g., runtime utilities, tinyusb stack, readline). |
| `tools/` | Build scripts, code formatting utilities (`codeformat.py`), and commit validators (`verifygitlog.py`). |
| `tests/` | Comprehensive test suite for regression and compliance verification. |

```mermaid
graph TD
    Root["Micropython Repository Root"] --> Py["py/ (Core VM & Compiler)"]
    Root --> Ports["ports/ (Hardware Ports)"]
    Root --> Extmod["extmod/ (Shared Modules)"]
    Root --> MpyCross["mpy-cross/ (Bytecode Compiler)"]
    Root --> Tools["tools/ (Formatters & Scripts)"]
    Root --> Tests["tests/ (Test Suite)"]
    
    Ports --> UnixPort["ports/unix/"]
    Ports --> Stm32Port["ports/stm32/"]
    Ports --> Esp32Port["ports/esp32/"]
    
    subclass Py,Ports,Extmod,MpyCross,Tools,Tests code_entity
```
*Figure 1: High-level repository structure mapping directories to core system components.*

Sources: `[tools/codeformat.py:35-45]()`, `[docs/develop/gettingstarted.rst:1-8]()`

---

## Getting the Code and Building from Source

### Source Control Setup
MicroPython is hosted on GitHub and uses Git for version control `[docs/develop/gettingstarted.rst:10-14]()`. Developers are encouraged to maintain a fork and configure remote tracking `[docs/develop/gettingstarted.rst:32-67]()`:

```bash
$ git clone https://github.com/<your-user-name>/micropython
$ cd micropython
$ git remote add upstream https://github.com/micropython/micropython
$ git checkout -b dev-branch
```

Sources: `[docs/develop/gettingstarted.rst:10-77]()`

### Required Dependencies (Linux)
To compile MicroPython and its host tools on a Linux environment (e.g., Ubuntu/Debian), install the essential build dependencies:

```bash
$ sudo apt-get install build-essential libffi-dev git pkg-config
```
For specific embedded ports such as `stm32`, the ARM cross-compiler toolchain is required:
```bash
$ sudo apt-get install gcc-arm-none-eabi libnewlib-arm-none-eabi
```

Sources: `[docs/develop/gettingstarted.rst:88-108]()`

### Building the MicroPython Cross-Compiler (`mpy-cross`)
Almost all embedded ports require building `mpy-cross` first to pre-compile Python source files into frozen bytecode modules:

```bash
$ cd mpy-cross
$ make
```
Alternatively, you can build it in a single command using `make -C mpy-cross` `[docs/develop/gettingstarted.rst:123-151]()`.

Sources: `[docs/develop/gettingstarted.rst:123-151]()`

### Building the Unix Port
The Unix port runs on Linux, macOS, and POSIX-compliant systems, providing an interactive REPL environment for rapid testing without target hardware:

```bash
$ cd ports/unix
$ make submodules
$ make
```
Upon a successful build, the `micropython` executable is generated at `ports/unix/micropython` `[docs/develop/gettingstarted.rst:152-186]()`.

Sources: `[docs/develop/gettingstarted.rst:152-186]()`

---

## Code Conventions and Style Enforcement
To maintain consistency across the codebase, MicroPython enforces strict formatting guidelines for both C and Python source files `[CODECONVENTIONS.md:53-66]()`.

### C Code Formatting (`uncrustify`)
C source files located in `py/`, `ports/`, `extmod/`, and `drivers/` are formatted using `tools/codeformat.py` driven by `uncrustify` version `v0.71` or `v0.72` `[tools/codeformat.py:35-45](), [CODECONVENTIONS.md:57-73]()`. Newer versions of uncrustify are incompatible `[CODECONVENTIONS.md:70-73]`.

To format modified C files:
```bash
$ tools/codeformat.py -c
```

Sources: `[tools/codeformat.py:35-74](), [CODECONVENTIONS.md:53-73]()`

### Python Code Formatting (`ruff`)
Python files and scripts are linted and formatted using `ruff` and `ruff format` `[CODECONVENTIONS.md:59-62]()`. Configuration rules, line length limits (99 characters), and ignored warnings are defined in `pyproject.toml` `[pyproject.toml:24-80]()`.

Sources: `[pyproject.toml:24-80](), [CODECONVENTIONS.md:59-65]()`

### Spell Checking (`codespell`)
Spelling is verified across the repository using `codespell`, configured via `pyproject.toml` to prevent false positives `[CODECONVENTIONS.md:99-107]()`.

Sources: `[pyproject.toml:1-6](), [CODECONVENTIONS.md:99-114]()`

---

## Contribution Workflow and Git Conventions

### Commit Message Guidelines
Every commit message must begin with a file path or subdirectory prefix followed by a concise description ending with a full stop `[CODECONVENTIONS.md:1-15]()`. The subject line must not exceed 72 characters `[tools/verifygitlog.py:96-97]()`.

Examples of valid commit prefixes:
* `py/objstr: Add splitlines() method.` `[CODECONVENTIONS.md:17()`
* `ports/unix: Fix readline signal handling.`

Sources: `[CODECONVENTIONS.md:1-29](), [tools/verifygitlog.py:81-120]()`

### Sign-Off Requirement
Contributors must sign-off their commits using `git commit -s`, certifying adherence to the project's licensing (MIT) and authorship terms `[CODECONVENTIONS.md:30-52]()`.

Sources: `[CODECONVENTIONS.md:30-52]()`

### Automated Git Log Verification
The script `tools/verifygitlog.py` automatically checks commit message structure, capitalization, and sign-offs against `CODECONVENTIONS.md` `[tools/verifygitlog.py:81-120](), [CODECONVENTIONS.md:1-52]()`.

Sources: `[tools/verifygitlog.py:81-196](), [CODECONVENTIONS.md:1-52]()`

---

## Pre-Commit Hook Integration
To automate quality checks locally prior to pushing code, `pre-commit` hooks can be registered inside the repository `[CODECONVENTIONS.md:115-146]()`.

```bash
$ pre-commit install --hook-type pre-commit --hook-type commit-msg
```

The configuration `.pre-commit-config.yaml` orchestrates local hooks for C formatting (`tools/codeformat.py`), commit log validation (`tools/verifygitlog.py`), Python linting (`ruff`), and spellchecking (`codespell`) `[.pre-commit-config.yaml:1-29]()`.

```mermaid
graph TD
    UserCommit["git commit"] --> PreCommitHook["pre-commit framework"]
    
    PreCommitHook --> CodeFormat["tools/codeformat.py (-c)"]
    PreCommitHook --> RuffLint["ruff-pre-commit (ruff & ruff format)"]
    PreCommitHook --> CodeSpell["codespell (Spellcheck)"]
    PreCommitHook --> VerifyLog["tools/verifygitlog.py (commit-msg stage)"]
    
    CodeFormat --> PassCheck["Commit Allowed"]
    RuffLint --> PassCheck
    CodeSpell --> PassCheck
    VerifyLog --> PassCheck

    subclass UserCommit,PreCommitHook,CodeFormat,RuffLint,CodeSpell,VerifyLog code_entity
```
*Figure 2: Automated pre-commit verification pipeline enforcing coding and commit conventions.*

Sources: `[.pre-commit-config.yaml:1-29](), [CODECONVENTIONS.md:115-156]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/sys.rst](docs/library/sys.rst)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)

</details>



This document provides a high-level overview of MicroPython's internal architecture, covering its object model, runtime environment, memory management, stream protocols, and module import machinery. As a parent overview, this page summarizes core subsystems; for comprehensive technical details, see the child pages:
- [Object Model and Runtime](#2.1) — Detailed explanation of MicroPython's object system, type system, and runtime execution environment
- [Memory Management](#2.2) — Garbage collection, heap management, and memory allocation strategies
- [Streams, Imports and Built-in Modules](#2.3) — Stream protocol, module import machinery, QSTRs at runtime, and core built-in modules

---

## 2.1. Object Model and Runtime

MicroPython represents all Python entities uniformly via the opaque type `mp_obj_t` (`[py/obj.h:38-46]()`). To achieve high memory efficiency on resource-constrained devices, small integers, interned strings (`qstr`), and immediate values (such as `None`, `True`, `False`) are directly tagged and encoded within the pointer word itself (`[py/obj.h:84-144]()`). Concrete heap-allocated objects all begin with an `mp_obj_base_t` header containing a pointer to their respective `mp_obj_type_t` descriptor (`[py/obj.h:48-57]()`).

The runtime coordinates state through thread-local and virtual machine state structures (`[py/mpstate.h:124-175]()`), handling name resolution (`mp_load_name`, `mp_store_name`), arithmetic operations (`mp_binary_op`, `mp_unary_op`), and function dispatches (`[py/runtime.h:102-165]()`).

```mermaid
graph TD
    subgraph "Natural Space to Code Entity Space"
        OpaqueObj["mp_obj_t\n(py/obj.h)"] --> Tagged["Small Int / Qstr / Immediate\n(py/obj.h)"]
        OpaqueObj --> HeapObject["mp_obj_base_t\n(py/obj.h)"]
        HeapObject --> TypeDesc["mp_obj_type_t\n(py/objtype.h)"]
        TypeDesc --> Lookup["mp_obj_class_lookup()\n(py/objtype.c)"]
        
        RuntimeEnv["Runtime Environment\n(py/runtime.c)"] --> Init["mp_init()\n(py/runtime.c)"]
        RuntimeEnv --> StateCtx["mp_state_ctx\n(py/mpstate.h)"]
    end
```
Sources: [py/obj.h:38-57](), [py/objtype.c:137-149](), [py/runtime.c:71-123]()

For detailed information on type slots, method resolution orders, and execution loops, see [Object Model and Runtime](#2.1).

---

## 2.2. Memory Management

Memory management in MicroPython is tailored for embedded devices through a custom mark-sweep garbage collector operating over a managed heap pool (`[py/gc.c:26-137]()`). The allocator relies on an Allocation Table (`gc_alloc_table_start`) that tracks block allocations (using 2 bits per block) to distinguish between free blocks, head blocks, tail blocks, and marked blocks (`[py/mpstate.h:103-121]()`).

```mermaid
graph TD
    subgraph "Memory Subsystem Entities"
        MemState["mp_state_mem_t\n(py/mpstate.h)"] --> Area["mp_state_mem_area_t\n(py/mpstate.h)"]
        Area --> ATB["gc_alloc_table_start\n(py/gc.c)"]
        Area --> Pool["gc_pool_start\n(py/gc.c)"]
        
        Collector["gc_collect()\n(py/gc.c)"] --> Mark["gc_collect_start()\n(py/gc.c)"]
        Collector --> Sweep["gc_sweep_free_blocks()\n(py/gc.c)"]
        
        Allocator["m_malloc()\n(py/misc.h)"] --> Trigger["gc_auto_collect_enabled\n(py/mpstate.h)"]
    end
```
Sources: [py/mpstate.h:103-166](), [py/gc.c:26-137]()

The garbage collection cycle runs a mark phase starting from root pointers in thread and VM states (`[py/mpstate.h:170-220]()`), followed by a sweep phase that reclaims unmarked blocks (`[py/gc.c:410-571]()`). 

For full details on heap configurations, finalizers, and collection thresholds, see [Memory Management](#2.2).

---

## 2.3. Streams, Imports and Built-in Modules

I/O operations in MicroPython use a standardized stream protocol defined by `mp_stream_p_t` function tables, allowing disparate modules (files, sockets, UARTs) to share unified read, write, and poll interfaces (`[py/stream.h:30-80]()`). 

String interning (QSTRs) provides compact identifier storage across the runtime, while the import machinery looks up modules through loaded module dictionaries and virtual filesystems (`[py/runtime.c:114-115]()`, `[py/runtime.c:139-143]()`). Core built-in modules (`sys`, `builtins`, `micropython`) expose runtime inspection tools and system parameters (`[py/modsys.c:47-196]()`).

```mermaid
graph TD
    subgraph "I/O and Import Entities"
        Stream["mp_stream_p_t\n(py/stream.h)"] --> Read["stream_read()\n(py/stream.h)"]
        Stream --> Write["stream_write()\n(py/stream.h)"]
        
        ImportSys["mp_loaded_modules_dict\n(py/runtime.c)"] --> SysMod["mp_module___main__\n(py/runtime.c)"]
        QStrSystem["qstr_init()\n(py/runtime.c)"] --> Intern["qstr_compute_hash()\n(py/objexcept.c)"]
    end
```
Sources: [py/stream.h:30-80](), [py/runtime.c:62-115]()

For deeper exploration of the stream protocol, import path resolution, and built-in module registration, see [Streams, Imports and Built-in Modules](#2.3).

---

# Page: Object Model and Runtime

# Object Model and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/re.rst](docs/library/re.rst)
- [docs/library/sys.rst](docs/library/sys.rst)
- [extmod/modcryptolib.c](extmod/modcryptolib.c)
- [extmod/modhashlib.c](extmod/modhashlib.c)
- [extmod/modre.c](extmod/modre.c)
- [ports/nrf/boards/MICROBIT/modules/microbitimage.c](ports/nrf/boards/MICROBIT/modules/microbitimage.c)
- [py/map.c](py/map.c)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modmath.c](py/modmath.c)
- [py/modsys.c](py/modsys.c)
- [py/modthread.c](py/modthread.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/mpz.c](py/mpz.c)
- [py/mpz.h](py/mpz.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objarray.c](py/objarray.c)
- [py/objarray.h](py/objarray.h)
- [py/objattrtuple.c](py/objattrtuple.c)
- [py/objclosure.c](py/objclosure.c)
- [py/objcomplex.c](py/objcomplex.c)
- [py/objdeque.c](py/objdeque.c)
- [py/objdict.c](py/objdict.c)
- [py/objexcept.c](py/objexcept.c)
- [py/objfloat.c](py/objfloat.c)
- [py/objgetitemiter.c](py/objgetitemiter.c)
- [py/objint.c](py/objint.c)
- [py/objint.h](py/objint.h)
- [py/objint_longlong.c](py/objint_longlong.c)
- [py/objint_mpz.c](py/objint_mpz.c)
- [py/objmap.c](py/objmap.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objobject.c](py/objobject.c)
- [py/objrange.c](py/objrange.c)
- [py/objset.c](py/objset.c)
- [py/objslice.c](py/objslice.c)
- [py/objstr.c](py/objstr.c)
- [py/objstr.h](py/objstr.h)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/objzip.c](py/objzip.c)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/builtin_pow3.py](tests/basics/builtin_pow3.py)
- [tests/basics/builtin_pow3_intbig.py](tests/basics/builtin_pow3_intbig.py)
- [tests/basics/bytearray_add.py](tests/basics/bytearray_add.py)
- [tests/basics/bytearray_add_self.py](tests/basics/bytearray_add_self.py)
- [tests/basics/bytearray_add_self.py.exp](tests/basics/bytearray_add_self.py.exp)
- [tests/basics/bytearray_center.py](tests/basics/bytearray_center.py)
- [tests/basics/bytearray_construct.py](tests/basics/bytearray_construct.py)
- [tests/basics/bytearray_count.py](tests/basics/bytearray_count.py)
- [tests/basics/bytearray_decode.py](tests/basics/bytearray_decode.py)
- [tests/basics/bytearray_partition.py](tests/basics/bytearray_partition.py)
- [tests/basics/bytearray_slice_assign.py](tests/basics/bytearray_slice_assign.py)
- [tests/basics/bytes_center.py](tests/basics/bytes_center.py)
- [tests/basics/class_delattr_setattr.py](tests/basics/class_delattr_setattr.py)
- [tests/basics/deque1.py](tests/basics/deque1.py)
- [tests/basics/deque2.py](tests/basics/deque2.py)
- [tests/basics/deque_micropython.py](tests/basics/deque_micropython.py)
- [tests/basics/deque_micropython.py.exp](tests/basics/deque_micropython.py.exp)
- [tests/basics/deque_slice.py](tests/basics/deque_slice.py)
- [tests/basics/dict_union.py](tests/basics/dict_union.py)
- [tests/basics/dict_union.py.exp](tests/basics/dict_union.py.exp)
- [tests/basics/dict_views.py](tests/basics/dict_views.py)
- [tests/basics/gen_yield_from_stopped.py](tests/basics/gen_yield_from_stopped.py)
- [tests/basics/generator_pend_throw.py](tests/basics/generator_pend_throw.py)
- [tests/basics/generator_pend_throw.py.exp](tests/basics/generator_pend_throw.py.exp)
- [tests/basics/int_64_basics.py](tests/basics/int_64_basics.py)
- [tests/basics/int_big_zeroone.py](tests/basics/int_big_zeroone.py)
- [tests/basics/int_bytes.py](tests/basics/int_bytes.py)
- [tests/basics/int_bytes_int64.py](tests/basics/int_bytes_int64.py)
- [tests/basics/int_bytes_intbig.py](tests/basics/int_bytes_intbig.py)
- [tests/basics/memoryview_slice_size.py](tests/basics/memoryview_slice_size.py)
- [tests/basics/memoryview_slice_size.py.exp](tests/basics/memoryview_slice_size.py.exp)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/ordereddict1.py](tests/basics/ordereddict1.py)
- [tests/basics/ordereddict_fromkeys.py](tests/basics/ordereddict_fromkeys.py)
- [tests/basics/set_intersection.py](tests/basics/set_intersection.py)
- [tests/basics/slice_indices.py](tests/basics/slice_indices.py)
- [tests/basics/slice_op.py](tests/basics/slice_op.py)
- [tests/basics/slice_op.py.exp](tests/basics/slice_op.py.exp)
- [tests/basics/stopiteration.py](tests/basics/stopiteration.py)
- [tests/basics/subclass_native_exc_new.py](tests/basics/subclass_native_exc_new.py)
- [tests/basics/subclass_native_exc_new.py.exp](tests/basics/subclass_native_exc_new.py.exp)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)
- [tests/cpydiff/types_float_implicit_conversion.py](tests/cpydiff/types_float_implicit_conversion.py)
- [tests/extmod/re_start_end_pos.py](tests/extmod/re_start_end_pos.py)
- [tests/extmod/uctypes_addressof.py](tests/extmod/uctypes_addressof.py)
- [tests/extmod/uctypes_addressof.py.exp](tests/extmod/uctypes_addressof.py.exp)
- [tests/float/cmath_dunder.py](tests/float/cmath_dunder.py)
- [tests/float/complex_dunder.py](tests/float/complex_dunder.py)
- [tests/float/float_dunder.py](tests/float/float_dunder.py)
- [tests/float/int_64_float.py](tests/float/int_64_float.py)
- [tests/float/math_domain.py](tests/float/math_domain.py)
- [tests/float/math_domain_python311.py](tests/float/math_domain_python311.py)
- [tests/float/math_domain_python311.py.exp](tests/float/math_domain_python311.py.exp)
- [tests/float/math_domain_special.py](tests/float/math_domain_special.py)
- [tests/float/math_dunder.py](tests/float/math_dunder.py)
- [tests/float/math_fun.py](tests/float/math_fun.py)
- [tests/float/math_fun_special.py](tests/float/math_fun_special.py)
- [tests/micropython/viper_addr.py](tests/micropython/viper_addr.py)
- [tests/micropython/viper_addr.py.exp](tests/micropython/viper_addr.py.exp)
- [tests/unicode/unicode_slice.py](tests/unicode/unicode_slice.py)

</details>



The object model and runtime system form the core of MicroPython, defining how Python objects are represented in memory, how they behave, and how they interact with each other. This document provides a technical overview of MicroPython's object representation, type system, and runtime execution environment.

For memory management details, see [Memory Management](2.2).

## Object Representation Overview

MicroPython provides multiple object representation options optimized for different platforms and memory constraints. These representations are configured at compile time using the `MICROPY_OBJ_REPR` setting (`[py/mpconfig.h:120-144]()`).

Title: "MicroPython Object Representation Architecture"
```mermaid
graph TD
    subgraph "Object Model (`py/obj.h`)"
        mp_obj_t["mp_obj_t (basic object representation)"]
        mp_obj_base_t["mp_obj_base_t (base structure)"]
        ConcreteObjects["Concrete Objects (`_mp_obj_base_t`)"]
        
        mp_obj_t --> SmallInt["Small Integer (`mp_obj_is_small_int`)"]
        mp_obj_t --> QStr["Interned String / QStr (`mp_obj_is_qstr`)"]
        mp_obj_t --> ImmObj["Immediate Object (`mp_obj_is_immediate_obj`)"]
        mp_obj_t --> ObjPointer["Object Pointer (`mp_obj_is_obj`)"]
        
        ObjPointer --> mp_obj_base_t
        mp_obj_base_t --> ConcreteObjects
        
        ConcreteObjects --> Dict["Dictionary (`mp_obj_dict_t`)"]
        ConcreteObjects --> List["List (`mp_obj_list_t`)"]
        ConcreteObjects --> Str["String (`mp_obj_str_t`)"]
        ConcreteObjects --> UserObj["User-defined objects (`mp_obj_instance_t`)"]
    end
```
Sources: [py/obj.h:37-58](), [py/mpconfig.h:110-162]()

### Object Representation Options

MicroPython supports four different object representation schemes, each optimized for different architectures (`[py/mpconfig.h:120-144]()`, `[py/obj.h:84-304]()`):

Title: "Bit Layouts for MICROPY_OBJ_REPR Options"
```mermaid
graph TD
    subgraph "MICROPY_OBJ_REPR_A (`py/mpconfig.h`)"
        A_SmallInt["Small Int: xxxx...xxx1"]
        A_Qstr["QStr: xxxx...x010"]
        A_Immediate["Immediate: xxxx...x110"]
        A_Pointer["Pointer: xxxx...xx00"]
    end

    subgraph "MICROPY_OBJ_REPR_B (`py/mpconfig.h`)"
        B_SmallInt["Small Int: xxxx...xx01"]
        B_Qstr["QStr: xxxx...x011"]
        B_Immediate["Immediate: xxxx...x111"]
        B_Pointer["Pointer: xxxx...xxx0"]
    end
```
Sources: [py/mpconfig.h:110-152](), [py/obj.h:84-304]()

The representation scheme is chosen based on the target platform's constraints:
- **`MICROPY_OBJ_REPR_A`**: Default, optimized for 32-bit systems with 4-byte alignment (`[py/mpconfig.h:125-126]()`)
- **`MICROPY_OBJ_REPR_B`**: For systems with 2-byte alignment (`[py/mpconfig.h:128-133]()`)
- **`MICROPY_OBJ_REPR_C`**: For 32-bit systems with direct floating-point support (`[py/mpconfig.h:135-144]()`)
- **`MICROPY_OBJ_REPR_D`**: 64-bit representation supporting larger integers and full precision floats (`[py/obj.h:40-46]()`)

Sources: [py/mpconfig.h:120-144](), [py/obj.h:40-46]()

## Base Object Structure

All concrete MicroPython objects (excluding small ints, qstrs, and immediate objects) must start with the `mp_obj_base_t` structure (`[py/obj.h:52-58]()`).

Title: "Class Diagram for mp_obj_base_t and mp_obj_type_t"
```mermaid
classDiagram
    class mp_obj_base_t {
        +const mp_obj_type_t *type MICROPY_OBJ_BASE_ALIGNMENT
    }
    
    class mp_obj_type_t {
        +mp_obj_base_t base
        +uint16_t flags
        +uint16_t name
        +slot_index_make_new
        +slot_index_print
        +slot_index_call
        +slot_index_unary_op
        +slot_index_binary_op
        +slot_index_attr
        +slot_index_subscr
        +slot_index_iter
        +const void *slots[]
    }
    
    mp_obj_base_t --> mp_obj_type_t : "points to type"
    mp_obj_type_t --|> mp_obj_base_t : "inherits via base"
```
Sources: [py/obj.h:52-58](), [py/obj.h:629-708]()

Key points about the base object structure:
- `mp_obj_base_t` contains only a pointer to the object's type (`[py/obj.h:54-56]()`).
- The type pointer determines the object's behavior and available operations.
- All concrete objects must have this structure as their first member.
- The alignment of this structure can be controlled with `MICROPY_OBJ_BASE_ALIGNMENT` (`[py/obj.h:55]()`).

Sources: [py/obj.h:52-58]()

## Types and the Type System

The MicroPython type system centers around the `mp_obj_type_t` structure, which represents a Python type (`[py/obj.h:50]()`). This structure contains slots for various operations (`[py/obj.h:629-708]()`).

Title: "Type System Hierarchy and Built-in Types"
```mermaid
graph TD
    subgraph "Type System Hierarchy (`py/objtype.c`)"
        TypeType["mp_type_type (type)"]
        Object["mp_type_object (object)"]
        Int["mp_type_int (int)"]
        Float["mp_type_float (float)"]
        Str["mp_type_str (str)"]
        List["mp_type_list (list)"]
        Dict["mp_type_dict (dict)"]
        UserClass["User-defined classes"]
        
        TypeType --> Object
        Object --> Int
        Object --> Float
        Object --> Str
        Object --> List
        Object --> Dict
        Object --> UserClass
    end
```
Sources: [py/objtype.c:46-57](), [py/obj.h:629-708]()

The type structure's slots define how the object behaves for various operations:
- `make_new`: Creates a new instance of the type (corresponds to `__new__` and `__init__`) (`[py/objtype.c:93]()`)
- `print`: Formats the object for printing (corresponds to `__repr__`/`__str__`) (`[py/objarray.c:73]()`)
- `call`: Allows calling the object (corresponds to `__call__`) (`[py/runtime.h:141]()`)
- `binary_op`: Handles binary operations like addition, comparison, etc. (`[py/runtime.h:100]()`)
- `unary_op`: Handles unary operations like negation, absolute value, etc. (`[py/runtime.h:99]()`)
- `attr`: Handles attribute access (getting, setting, and deleting attributes) (`[py/objtype.c:137-243]()`)
- `subscr`: Handles subscripting operations (item access) (`[py/objarray.c:67]()`)

Sources: [py/obj.h:629-708](), [py/objtype.c:137-243]()

## Method Resolution and Attribute Lookup

When a method is called or an attribute is accessed, MicroPython performs a lookup process via `mp_obj_class_lookup()` (`[py/objtype.c:137-243]()`).

Title: "Method and Attribute Lookup Sequence"
```mermaid
sequenceDiagram
    participant Code as "Python Code"
    participant Instance as "mp_obj_instance_t"
    participant Type as "mp_obj_type_t"
    participant BaseType as "Native/Base Types"
    
    Code->>Instance: Access attribute or method
    activate Instance
    Instance->>Type: mp_obj_class_lookup() in locals_dict
    activate Type
    Type-->>Instance: Return if found
    deactivate Type
    
    alt Attribute not found in type
        Instance->>BaseType: Search inheritance chain via instance_count_native_bases()
        activate BaseType
        BaseType-->>Instance: Return if found
        deactivate BaseType
        
        alt Not found in inheritance chain
            Instance-->>Code: Raise AttributeError
        end
    end
    
    Instance-->>Code: Return attribute/method
    deactivate Instance
```
Sources: [py/objtype.c:54-85](), [py/objtype.c:137-243]()

The lookup process:
1. Checks the object's type for the attribute in its locals dictionary (`[py/objtype.c:137-141]()`).
2. If not found, recurses through the base classes according to MRO (`[py/objtype.c:64-83]()`).
3. For multiple inheritance, uses depth-first left-to-right search (`[py/objtype.c:67-79]()`).
4. Special methods check for corresponding slots in native types (`[py/objtype.c:146-150]()`).

Sources: [py/objtype.c:54-150]()

## Instance Structure and Creation

User-defined instances in MicroPython are represented by the `mp_obj_instance_t` structure (`[py/objtype.c:100-113]()`).

Title: "Instance Structure Layout"
```mermaid
classDiagram
    class mp_obj_base_t {
        +const mp_obj_type_t *type
    }
    
    class mp_obj_instance_t {
        +mp_obj_base_t base
        +mp_map_t members
        +mp_obj_t subobj[]
    }
    
    mp_obj_instance_t --|> mp_obj_base_t : "inherits base"
```
Sources: [py/objtype.c:100-113]()

Instance structure components:
- `base`: The base structure with a pointer to the instance's type (`[py/obj.h:54-58]()`).
- `members`: A map storing the instance's attributes (`[py/objtype.c:105]()`).
- `subobj`: A variable-length array holding native base class instances (`[py/objtype.c:104]()`).

When a new instance is created via `mp_obj_new_instance()` (`[py/objtype.c:101-113]()`):
1. Native base counts are evaluated (`[py/objtype.c:54-85]()`).
2. Memory is allocated using `mp_obj_malloc_var()` (`[py/objtype.c:104]()`).
3. Member maps are initialized (`[py/objtype.c:105]()`).

Sources: [py/objtype.c:54-113]()

## Object Model Operations

MicroPython provides functions to perform common operations on objects, using the slots in the type structure (`[py/runtime.h:98-101]()`).

Title: "Runtime Object Operations Mapping"
```mermaid
graph TD
    subgraph "Runtime Operations (`py/runtime.c`)"
        BinaryOp["Binary operations (`mp_binary_op`)"]
        UnaryOp["Unary operations (`mp_unary_op`)"]
        AttrAccess["Attribute access (`mp_load_attr`, `mp_store_attr`)"]
        CallFunc["Function calling (`mp_call_function_*`)"]
        Iteration["Iteration (`mp_getiter`, `mp_iternext`)"]
        Subscript["Subscripting (`mp_obj_subscr`)"]
    end
    
    BinaryOp --> TypeSlot["Type binary_op slot"]
    UnaryOp --> TypeSlot2["Type unary_op slot"]
    AttrAccess --> TypeSlot3["Type attr slot"]
    CallFunc --> TypeSlot4["Type call slot"]
    Iteration --> TypeSlot5["Type iter slot"]
    Subscript --> TypeSlot6["Type subscr slot"]
```
Sources: [py/runtime.h:98-101](), [py/objtype.c:128-150]()

Key operations include unary/binary operations, attribute loading/storing, and function calling managed by runtime helper functions.

Sources: [py/runtime.h:98-101]()

## Small Integers and Immediate Objects

MicroPython optimizes small integers and certain singleton objects by encoding them directly in the object reference (`[py/obj.h:84-148]`, `[py/mpconfig.h:120-144]()`).

Title: "Immediate Object Representation"
```mermaid
graph LR
    subgraph "Immediate Encodings (`py/obj.h`)"
        SmallInt["Small Integer (`mp_obj_is_small_int`)"]
        QStrObj["QStr (`mp_obj_is_qstr`)"]
        Immediate["Immediate Object (`mp_obj_is_immediate_obj`)"]
    end
    
    SmallInt --> Encoded["Encoded directly in mp_obj_t word"]
    QStrObj --> Encoded
    Immediate --> Encoded
```
Sources: [py/obj.h:84-148](), [py/mpconfig.h:120-144]()

Benefits of immediate representation:
- No heap allocation needed, saving RAM (`[py/obj.h:84-148]()`).
- Faster operations due to direct value decoding (`[py/obj.h:89-95]()`).
- Reduced garbage collection overhead.

Sources: [py/obj.h:84-148]()

## String Representation

MicroPython supports multiple string and binary sequence implementations (`[py/objstr.c:100-139]`, `[py/objarray.c:70-94]()`).

Title: "String and Array Object Hierarchy"
```mermaid
graph TD
    subgraph "String & Sequence Objects (`py/objstr.c`, `py/objarray.c`)"
        QStr["QStr (Interned String)"]
        Str["Regular String (`mp_type_str`)"]
        Bytes["Bytes (`mp_type_bytes`)"]
        ByteArray["ByteArray (`mp_type_bytearray`)"]
        Array["Array (`mp_type_array`)"]
    end
    
    QStr --> Pool["QStr Pool"]
    Str --> VStr["VStr / Buffer"]
    Bytes --> ImmutableBuffer["Immutable buffer data"]
    ByteArray --> MutableBuffer["Mutable buffer data"]
    Array --> TypedData["Typed underlying array items"]
```
Sources: [py/objstr.c:45-77](), [py/objarray.c:70-113]()

String optimization techniques:
- Interned strings (`qstrs`) for identifiers and constants.
- Efficient buffer protocol implementation for `bytes`, `bytearray`, and `memoryview` (`[py/objarray.c:37-68]()`).

Sources: [py/objstr.c:45-77](), [py/objarray.c:37-68]()

## Runtime System Architecture

The MicroPython runtime system coordinates execution state, thread environments, memory management, and asynchronous scheduling (`[py/runtime.c:71-195]`, `[py/mpstate.h:170-190]()`).

Title: "Runtime and VM State Architecture"
```mermaid
graph TD
    subgraph "Runtime Environment (`py/runtime.c`, `py/mpstate.h`)"
        mp_init["mp_init()"] --> StateVM["MP_STATE_VM (Virtual Machine State)"]
        mp_init --> StateMem["MP_STATE_MEM (Memory / GC State)"]
        mp_init --> StateThread["MP_STATE_THREAD (Thread Local State)"]
        
        StateVM --> LoadedModules["mp_loaded_modules_dict"]
        StateVM --> MainDict["dict_main"]
        StateVM --> Scheduler["Scheduler (`py/scheduler.c`)"]
        
        Scheduler --> PendingExc["mp_pending_exception"]
        Scheduler --> SchedQueue["sched_queue"]
    end
```
Sources: [py/runtime.c:71-195](), [py/mpstate.h:170-190](), [py/scheduler.c:34-45]()

The runtime system consists of:
1. **State Initialization**: `mp_init()` sets up global dictionaries, loaded modules, and exception buffers (`[py/runtime.c:71-119]()`).
2. **Scheduler**: Manages pending exceptions, callbacks, and cooperative/preemptive task scheduling (`[py/scheduler.c:34-123]()`).
3. **Thread State**: Manages local evaluation stacks, NLR jump buffers, and globals/locals pointers (`[py/runtime.h:167-181]()`).

Sources: [py/runtime.c:71-195](), [py/mpstate.h:170-190](), [py/scheduler.c:34-123]()

## Conclusion

MicroPython's object model and runtime provide a robust, highly optimized execution environment tailored for embedded systems. Through flexible object representations, efficient type slot dispatch, and robust state management, it successfully bridges high-level Python semantics with constrained hardware.

Sources: [py/obj.h](), [py/objtype.c](), [py/runtime.c](), [py/mpstate.h](), [py/scheduler.c]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extmod/moductypes.c](extmod/moductypes.c)
- [ports/esp8266/gccollect.c](ports/esp8266/gccollect.c)
- [ports/esp8266/gccollect.h](ports/esp8266/gccollect.h)
- [ports/esp8266/posix_helpers.c](ports/esp8266/posix_helpers.c)
- [ports/stm32/mpconfigport_nanbox.h](ports/stm32/mpconfigport_nanbox.h)
- [ports/unix/Makefile](ports/unix/Makefile)
- [ports/unix/alloc.c](ports/unix/alloc.c)
- [ports/unix/coverage.c](ports/unix/coverage.c)
- [ports/unix/gccollect.c](ports/unix/gccollect.c)
- [ports/unix/main.c](ports/unix/main.c)
- [ports/unix/modffi.c](ports/unix/modffi.c)
- [ports/unix/modjni.c](ports/unix/modjni.c)
- [ports/unix/modtime.c](ports/unix/modtime.c)
- [ports/unix/mpconfigport.h](ports/unix/mpconfigport.h)
- [ports/unix/variants/coverage/frzmpy/frzmpy4.py](ports/unix/variants/coverage/frzmpy/frzmpy4.py)
- [ports/unix/variants/coverage/mpconfigvariant.h](ports/unix/variants/coverage/mpconfigvariant.h)
- [ports/unix/variants/minimal/mpconfigvariant.h](ports/unix/variants/minimal/mpconfigvariant.h)
- [ports/unix/variants/nanbox/mpconfigvariant.h](ports/unix/variants/nanbox/mpconfigvariant.h)
- [ports/unix/variants/standard/mpconfigvariant.h](ports/unix/variants/standard/mpconfigvariant.h)
- [ports/windows/Makefile](ports/windows/Makefile)
- [ports/windows/mpconfigport.h](ports/windows/mpconfigport.h)
- [py/binary.c](py/binary.c)
- [py/binary.h](py/binary.h)
- [py/frozenmod.h](py/frozenmod.h)
- [py/gc.c](py/gc.c)
- [py/gc.h](py/gc.h)
- [py/malloc.c](py/malloc.c)
- [py/modcmath.c](py/modcmath.c)
- [py/modcollections.c](py/modcollections.c)
- [py/modgc.c](py/modgc.c)
- [py/modstruct.c](py/modstruct.c)
- [py/modweakref.c](py/modweakref.c)
- [shared/runtime/pyexec.c](shared/runtime/pyexec.c)
- [shared/runtime/pyexec.h](shared/runtime/pyexec.h)
- [tests/basics/struct1.py](tests/basics/struct1.py)
- [tests/basics/struct_endian.py](tests/basics/struct_endian.py)
- [tests/ports/unix/extra_coverage.py](tests/ports/unix/extra_coverage.py)
- [tests/ports/unix/extra_coverage.py.exp](tests/ports/unix/extra_coverage.py.exp)

</details>



This page documents the memory management system in MicroPython, including Python stack management, object representation, memory allocation strategies, heap management, and garbage collection.

## Python Stack Management

MicroPython can optionally use a separate stack for Python execution when `MICROPY_ENABLE_PYSTACK` is enabled. This provides better control over Python stack usage and helps prevent C stack overflows on resource-constrained embedded targets.

```mermaid
graph TD
    subgraph "PythonStackManagement"
        PyStack["mp_pystack_init()"]
        CStack["MICROPY_STACK_CHECK"]
        Stackless["MICROPY_STACKLESS"]
    end
    
    subgraph "StackState"
        Start["pystack_start"]
        End["pystack_end"]
        Current["pystack_cur"]
    end
    
    PyStack --> Start
    PyStack --> End
    PyStack --> Current
    
    subgraph "StackOperations"
        Init["mp_pystack_init()"]
        Alloc["mp_pystack_alloc()"]
        Set["mp_pystack_set_top()"]
        Limit["mp_pystack_get_limit()"]
    end
    
    PyStack --> Init
    Init --> Alloc
    Alloc --> Set
    Set --> Limit
    
    CStack --> StackCheck["mp_stack_check()"]
    Stackless --> NoRecursion["Avoid C stack recursion"]
```

Sources: [py/pystack.h:25-50](), [py/pystack.c:25-56](), [py/mpstate.h:275-280](), [py/runtime.h:155-187]()

## Memory Model Overview

MicroPython implements an efficient memory model designed for constrained environments. It consists of a heap for dynamically allocated objects, a garbage collector to manage memory, and object representation optimizations.

```mermaid
graph TD
    subgraph "MemoryManagementCore"
        Heap["Heap Management"]
        GC["gc_collect() / gc_alloc()"]
        Alloc["m_malloc() / m_new_obj()"]
        ObjRepr["MICROPY_OBJ_REPR_A/B/C/D"]
        Optim["Small int / QSTR / Immediate objs"]
    end
    
    Heap --> GC
    GC --> Alloc
    Alloc --> ObjRepr
    ObjRepr --> Optim
    
    subgraph "MemoryConsumption"
        Objects["mp_obj_t Objects"]
        Stack["Python Stack"]
        Modules["MP_STATE_VM(mp_loaded_modules_dict)"]
    end
    
    Alloc --> Objects
    ObjRepr --> Objects
    Heap --> Stack
    Heap --> Modules
```

Sources: [py/mpconfig.h:165-202](), [py/gc.c:35-137](), [py/obj.h:37-56](), [py/runtime.c:71-196](), [py/mpstate.h:92-141]()

## Object Representation

MicroPython uses different memory representations for objects, controlled at compile time by the `MICROPY_OBJ_REPR` configuration option.

```mermaid
graph LR
    subgraph "ObjectRepresentationOptions"
        ObjA["MICROPY_OBJ_REPR_A"]
        ObjB["MICROPY_OBJ_REPR_B"]
        ObjC["MICROPY_OBJ_REPR_C"]
        ObjD["MICROPY_OBJ_REPR_D"]
    end
    
    subgraph "ObjectEncodingStrategies"
        SmallInt["mp_obj_is_small_int()"]
        QStrObj["QSTR Interning"]
        ImmObj["Immediate Objects"]
        PtrObj["mp_obj_base_t Pointer"]
        FloatObj["Direct Float Encoding"]
    end
    
    ObjA --> SmallInt
    ObjA --> QStrObj
    ObjA --> ImmObj
    ObjA --> PtrObj
    
    ObjC --> FloatObj
    ObjD --> FloatObj
    
    subgraph "MemorySavings"
        direct["Direct value storage"]
    end
    
    SmallInt --> direct
    QStrObj --> direct
    ImmObj --> direct
    FloatObj --> direct
```

Any object with a base structure contains a type pointer:
```c
struct _mp_obj_base_t {
    const mp_obj_type_t *type MICROPY_OBJ_BASE_ALIGNMENT;
};
```

Sources: [py/obj.h:52-57](), [py/obj.h:84-304](), [py/mpconfig.h:110-155]()

## Memory Allocation

MicroPython provides various functions and macros for memory allocation:

| Macro/Function | Description |
|----------------|-------------|
| `m_malloc(size)` | Allocate memory of specified size |
| `m_malloc_maybe(size)` | Allocate memory or return NULL if out of memory |
| `m_new(type, num)` | Allocate array of objects of given type |
| `m_new_obj(type)` | Allocate a single object of given type |
| `m_new_obj_var(obj_type, var_field, var_type, var_num)` | Allocate variable-sized object |
| `m_renew(type, ptr, old_num, new_num)` | Reallocate memory block |
| `m_free(ptr)` | Free allocated memory |
| `mp_obj_malloc_helper(num_bytes, type)` | Helper for object allocation with type |

```mermaid
graph TD
    App["Application Code"] --> HighLevel["m_new_obj(), m_new_obj_var()"]
    HighLevel --> MidLevel["m_malloc(), m_realloc()"]
    MidLevel --> GC["gc_alloc(), gc_realloc()"]
    
    subgraph "AllocationTypes"
        Regular["Regular Objects"]
        Variable["Variable Objects"]
        Finalizer["m_malloc_with_finaliser()"]
    end
    
    m_new_obj --> Regular
    m_new_obj_var --> Variable
    MICROPY_ENABLE_FINALISER --> Finalizer
    
    subgraph "MemoryFailureHandling"
        OOM["Out of Memory"]
        GCTrigger["Trigger gc_collect()"]
        Fail["m_malloc_fail() -> MemoryError"]
    end
    
    MidLevel --> OOM
    OOM --> GCTrigger
    GCTrigger --> MidLevel
    OOM --> Fail
```

Sources: [py/misc.h:70-115](), [py/malloc.c:25-108](), [py/gc.c:1000-1100](), [py/obj.c:40-54]()

## Heap Management and Garbage Collection

MicroPython uses a mark-and-sweep garbage collector implemented in `py/gc.c` to manage memory and automatically free unused objects.

### Memory Organization

```mermaid
graph TD
    subgraph "HeapMemoryLayout"
        AT["Allocation Table ATB"]
        GAP["Gap Byte"]
        FT["Finalizer Table FTB"]
        MP["Memory Pool gc_pool_start"]
    end
    
    AT --> GAP
    GAP --> FT
    FT --> MP
    
    subgraph "BlockStatusCodes"
        Free["AT_FREE (0)"]
        Head["AT_HEAD (1)"]
        Tail["AT_TAIL (2)"]
        Mark["AT_MARK (3)"]
    end
    
    AT --> Free
    AT --> Head
    AT --> Tail
    AT --> Mark
    
    MP --> Objects["Allocated Heap Objects"]
    
    subgraph "mp_state_mem_area_t"
        Area["mp_state_mem_area_t"]
        ATBStart["gc_alloc_table_start"]
        ATBLen["gc_alloc_table_byte_len"]
        FTBStart["gc_finaliser_table_start"]
        PoolStart["gc_pool_start"]
        PoolEnd["gc_pool_end"]
    end
    
    Area --> ATBStart
    Area --> ATBLen
    Area --> FTBStart
    Area --> PoolStart
    Area --> PoolEnd
```

### Garbage Collection Code Entity Flow

```mermaid
graph TB
    subgraph "GarbageCollectionExecution"
        GCCollect["gc_collect()"] --> GCEligible["GC_ENTER()"]
        GCEligible --> CollectStart["gc_collect_start_common()"]
        CollectStart --> MarkRoots["Mark Root Pointers (MP_STATE_THREAD, MP_STATE_VM)"]
        MarkRoots --> MarkSubtree["gc_mark_subtree()"]
        MarkSubtree --> RunFinalizers["gc_sweep_run_finalisers()"]
        RunFinalizers --> SweepFree["gc_sweep_free_blocks()"]
        SweepFree --> GCExit["GC_EXIT()"]
    end
```

Sources: [py/gc.c:35-137](), [py/gc.c:607-772](), [py/gc.c:1000-1100](), [py/mpstate.h:92-110](), [py/modgc.c:25-100]()

## Memory Optimization Techniques

MicroPython employs several techniques to optimize memory usage:

- **Small Integer Optimization**: Integers within a specific range are stored directly within the object pointer (`mp_obj_is_small_int()`), avoiding heap allocations.
- **String Interning**: Identifiers and attribute names are interned via the QSTR system.
- **Immediate Objects**: `None`, `True`, and `False` are stored as immediate tagged values.
- **Map Lookup Cache & Load Attribute Fast Path**: Speeds up attribute and dictionary lookups while reducing transient allocations.

Sources: [py/obj.h:85-125](), [py/obj.h:160-172](), [py/qstr.h:25-50](), [py/mpconfig.h:165-195](), [py/mpconfig.h:570-586]()

## Split Heap

MicroPython supports a split heap via `MICROPY_GC_SPLIT_HEAP`, enabling memory allocation across discontinuous memory regions tracked by linked `mp_state_mem_area_t` structures.

```mermaid
graph TD
    subgraph "SplitHeapConfiguration"
        MainHeap["mp_state_mem_area_t (Main)"]
        SplitHeap1["mp_state_mem_area_t (Area 1)"]
        SplitHeap2["mp_state_mem_area_t (Area 2)"]
        
        MainHeap -->|next| SplitHeap1
        SplitHeap1 -->|next| SplitHeap2
    end
    
    GC["Garbage Collector"] --> MainHeap
    GC --> SplitHeap1
    GC --> SplitHeap2
    
    Alloc["gc_alloc()"] --> FindArea["Find Free Area"]
    FindArea --> AllocInArea["Allocate Block in Pool"]
```

Sources: [py/gc.c:230-307](), [py/gc.c:1200-1300](), [py/mpstate.h:92-110](), [py/gc.c:139-187]()

## Memory-Related Configuration

Key options in `py/mpconfig.h` control memory layout, GC thresholds, and stack features:

| Option | Description | Default |
|--------|-------------|---------|
| `MICROPY_BYTES_PER_GC_BLOCK` | Size of memory blocks managed by GC | 4 * MP_BYTES_PER_OBJ_WORD |
| `MICROPY_ENABLE_GC` | Enable garbage collection | 0 |
| `MICROPY_GC_SPLIT_HEAP` | Enable split heap support | 0 |
| `MICROPY_ENABLE_FINALISER` | Enable finalizers (`__del__`) | Port/Level specific |
| `MICROPY_ENABLE_PYSTACK` | Enable separate Python stack | 0 |

Sources: [py/mpconfig.h:167-202](), [py/mpconfig.h:644-706](), [py/mpconfig.h:76-104]()

## Memory Information and Diagnostics

MicroPython exposes diagnostic utilities via the `micropython` built-in module:

```python
import micropython

micropython.mem_info()
total = micropython.mem_total()
current = micropython.mem_current()
peak = micropython.mem_peak()
micropython.gc_collect()
```

Sources: [py/modmicropython.c](), [docs/library/micropython.rst]()

---

# Page: Streams, Imports and Built-in Modules

# Streams, Imports and Built-in Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extmod/machine_uart.c](extmod/machine_uart.c)
- [extmod/modplatform.h](extmod/modplatform.h)
- [extmod/modtime.h](extmod/modtime.h)
- [extmod/modwebrepl.c](extmod/modwebrepl.c)
- [extmod/modwebsocket.h](extmod/modwebsocket.h)
- [extmod/vfs_reader.c](extmod/vfs_reader.c)
- [ports/cc3200/bootmgr/bootloader.mk](ports/cc3200/bootmgr/bootloader.mk)
- [ports/cc3200/ftp/ftp.c](ports/cc3200/ftp/ftp.c)
- [ports/cc3200/mods/pybuart.c](ports/cc3200/mods/pybuart.c)
- [py/builtin.h](py/builtin.h)
- [py/builtinhelp.c](py/builtinhelp.c)
- [py/builtinimport.c](py/builtinimport.c)
- [py/compile.h](py/compile.h)
- [py/emitcommon.c](py/emitcommon.c)
- [py/make_root_pointers.py](py/make_root_pointers.py)
- [py/makecompresseddata.py](py/makecompresseddata.py)
- [py/makemoduledefs.py](py/makemoduledefs.py)
- [py/makeqstrdata.py](py/makeqstrdata.py)
- [py/makeqstrdefs.py](py/makeqstrdefs.py)
- [py/makeversionhdr.py](py/makeversionhdr.py)
- [py/modarray.c](py/modarray.c)
- [py/objmodule.c](py/objmodule.c)
- [py/objmodule.h](py/objmodule.h)
- [py/qstr.c](py/qstr.c)
- [py/qstr.h](py/qstr.h)
- [py/repl.c](py/repl.c)
- [py/scope.c](py/scope.c)
- [py/scope.h](py/scope.h)
- [py/stream.c](py/stream.c)
- [py/stream.h](py/stream.h)
- [shared/readline/readline.c](shared/readline/readline.c)
- [tests/basics/scope_class.py](tests/basics/scope_class.py)
- [tests/basics/scope_implicit.py](tests/basics/scope_implicit.py)
- [tests/extmod/vfs_userfs.py](tests/extmod/vfs_userfs.py)
- [tests/extmod/vfs_userfs.py.exp](tests/extmod/vfs_userfs.py.exp)
- [tests/import/builtin_import.py](tests/import/builtin_import.py)
- [tests/import/import_override2.py](tests/import/import_override2.py)
- [tests/micropython/builtin_execfile.py](tests/micropython/builtin_execfile.py)
- [tests/micropython/builtin_execfile.py.exp](tests/micropython/builtin_execfile.py.exp)

</details>



## Purpose and Scope

This page provides an in-depth technical examination of three core subsystems in MicroPython: the **Stream Protocol** (standardized I/O interfaces), the **Module Import Machinery** (file, bytecode, and frozen module loading), the **QSTR (Quark String) Runtime Subsystem** (string interning and lookup), and **Core Built-in Modules** (module definitions and registry macros).

Sources: `py/stream.h`, `py/builtinimport.c`, `py/qstr.c`, `py/objmodule.c`

---

## 1. The Stream Protocol

MicroPython implements a generalized stream abstraction analogous to Python's `io` module. Objects that support binary or text I/O attach a stream protocol structure (`mp_stream_p_t`) to their type object via the type's `protocol` slot.

### The Stream Protocol Structure

The `mp_stream_p_t` structure defines function pointers for reading, writing, and performing control operations (`ioctl`) [py/stream.h:74-85]():

```c
typedef struct _mp_stream_p_t {
    mp_uint_t (*read)(mp_obj_t obj, void *buf, mp_uint_t size, int *errcode);
    mp_uint_t (*write)(mp_obj_t obj, const void *buf, mp_uint_t size, int *errcode);
    mp_uint_t (*ioctl)(mp_obj_t obj, mp_uint_t request, uintptr_t arg, int *errcode);
    mp_uint_t is_text : 1;
} mp_stream_p_t;
```

- `read`: Reads up to `size` bytes into `buf`. Returns the number of bytes read, `0` on EOF, or `MP_STREAM_ERROR` on failure.
- `write`: Writes up to `size` bytes from `buf`. Returns the number of bytes written or `MP_STREAM_ERROR`.
- `ioctl`: Handles control operations such as flushing (`MP_STREAM_FLUSH`), seeking (`MP_STREAM_SEEK`), polling (`MP_STREAM_POLL`), closing (`MP_STREAM_CLOSE`), and timeout configuration (`MP_STREAM_TIMEOUT`) [py/stream.h:37-50]().

### Stream Helper Functions

The runtime exposes helper APIs to interact with streams safely, validating capabilities before invocation:

- `mp_get_stream_raise(mp_obj_t self_in, int flags)`: Verifies that an object implements the stream protocol and possesses the requested operation flags (`MP_STREAM_OP_READ`, `MP_STREAM_OP_WRITE`, `MP_STREAM_OP_IOCTL`), raising an `OSError` if unsupported [py/stream.h:102-112]().
- `mp_stream_rw(mp_obj_t stream, void *buf_, mp_uint_t size, int *errcode, byte flags)`: Loops until the requested read or write size is fully satisfied or an error/non-blocking condition occurs [py/stream.c:46-83]().
- `mp_stream_seek(mp_obj_t stream, mp_off_t offset, int whence, int *errcode)`: Dispatches a seek request via the `ioctl` slot using the `mp_stream_seek_t` argument structure [py/stream.c:85-95](), [py/stream.h:60-66]().

### Diagram: Stream Protocol Dispatch Architecture

```mermaid
graph TD
    subgraph "Python Runtime Space"
        A["mp_stream_read_obj / mp_stream_write_obj"] --> B["mp_get_stream_raise()"]
    end
    subgraph "Stream Core Logic"
        B --> C["mp_stream_rw()"]
        C --> D["Concrete Stream Object"]
    end
    subgraph "Protocol Implementation"
        D --> E["mp_stream_p_t protocol"]
        E --> F["read()"]
        E --> G["write()"]
        E --> H["ioctl()"]
    end
```

Sources: `py/stream.h`, `py/stream.c`

---

## 2. Module Import Machinery

The import machinery resolves module names to executable code across built-in tables, frozen modules, and filesystem paths.

### Import Resolution Flow

When a Python script executes an `import` statement, `mp_builtin___import__()` is invoked [py/builtin.h:68-72](). Under default configurations (`MICROPY_ENABLE_EXTERNAL_IMPORT`), the import process follows this sequence:

1. **Top-Level Search**: `stat_top_level()` iterates over entries in `sys.path` [py/builtinimport.c:117-139]().
2. **Stat Path Evaluation**: `stat_module()` appends `.py` extensions and checks for file or directory existence using `stat_file_py_or_mpy()` [py/builtinimport.c:78-112]().
3. **Frozen Modules**: If the path starts with the virtual prefix `.frozen/`, lookup is routed directly to `mp_find_frozen_module()` [py/builtinimport.c:54-68]().
4. **Persistent Code Loading**: If `.py` files are absent, `.mpy` bytecode files are checked by swapping file extensions [py/builtinimport.c:84-93]().

### Diagram: Module Import Resolution Pipeline

```mermaid
graph TD
    subgraph "Entry Point"
        A["mp_builtin___import__()"] --> B["stat_top_level()"]
    end
    subgraph "sys.path Iteration"
        B --> C["sys.path loop"]
        C --> D["stat_module()"]
    end
    subgraph "Extension & File Stat"
        D --> E["stat_file_py_or_mpy()"]
        E --> F{"File Type Check"}
        F -->|"\".frozen/\" prefix"| G["mp_find_frozen_module()"]
        F -->|Filesystem| H["mp_import_stat() / mp_vfs_import_stat()"]
    end
```

Sources: `py/builtinimport.c`, `py/builtin.h`

---

## 3. QSTR (Quark String) Subsystem at Runtime

QSTRs (Quark Strings) provide string interning, replacing string pointers with small integer IDs (`qstr`). This optimizes dictionary lookups, attribute access, and bytecode instruction decoding.

### Hash Computation and Storage Pools

QSTR strings are hashed at compile-time or runtime using the djb2 hashing algorithm implemented in `qstr_compute_hash()` [py/qstr.c:64-76]():

```c
size_t qstr_compute_hash(const byte *data, size_t len) {
    size_t hash = 5381;
    for (const byte *top = data + len; data < top; data++) {
        hash = ((hash << 5) + hash) ^ (*data);
    }
    hash &= Q_HASH_MASK;
    if (hash == 0) {
        hash++;
    }
    return hash;
}
```

QSTR data is structured across hierarchical memory pools:
- **Static Constant Pool (`mp_qstr_const_pool_static`)**: Base strings generated from core definitions [py/qstr.c:106-125]().
- **Firmware Constant Pool (`mp_qstr_const_pool`)**: Additional sorted QSTRs declared across firmware components [py/qstr.c:151-170]().
- **Dynamic Pools**: Allocated on the heap at runtime for user-defined strings and dynamic imports.

Sources: `py/qstr.c`, `py/makeqstrdefs.py`

---

## 4. Core Built-in Modules and Registration

Modules in MicroPython are represented by `mp_obj_module_t` instances backed by a dictionary of global symbols [py/objmodule.c:37-58]().

### Module Registration Macros

Built-in C modules are declared statically using registration macros processed by `py/makemoduledefs.py`:

- `MP_REGISTER_MODULE(MP_QSTR_module_name, obj_module)`: Registers a standard built-in module [py/makemoduledefs.py:3-4]().
- `MP_REGISTER_EXTENSIBLE_MODULE(MP_QSTR_module_name, obj_module)`: Registers an extensible module that can be overridden by user files on the filesystem [py/makemoduledefs.py:12-14]().

These generate entries in `mp_builtin_module_map` and `mp_builtin_extensible_module_map` [py/objmodule.c:149-161]().

### Module Creation Function

At runtime, new modules are instantiated via `mp_obj_new_module()` [py/objmodule.c:122-144]():

```c
mp_obj_t mp_obj_new_module(qstr module_name) {
    mp_map_t *mp_loaded_modules_map = &MP_STATE_VM(mp_loaded_modules_dict).map;
    mp_map_elem_t *el = mp_map_lookup(mp_loaded_modules_map, MP_OBJ_NEW_QSTR(module_name), MP_MAP_LOOKUP_ADD_IF_NOT_FOUND);
    if (el->value != MP_OBJ_NULL) {
        return el->value;
    }

    mp_module_context_t *o = m_new_obj(mp_module_context_t);
    o->module.base.type = &mp_type_module;
    o->module.globals = MP_OBJ_TO_PTR(mp_obj_new_dict(MICROPY_MODULE_DICT_SIZE));
    mp_obj_dict_store(MP_OBJ_FROM_PTR(o->module.globals), MP_OBJ_NEW_QSTR(MP_QSTR___name__), MP_OBJ_NEW_QSTR(module_name));
    el->value = MP_OBJ_FROM_PTR(o);
    return MP_OBJ_FROM_PTR(o);
}
```

Sources: `py/objmodule.c`, `py/makemoduledefs.py`, `py/builtin.h`

---

# Page: Compilation and Execution

# Compilation and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/bc.c](py/bc.c)
- [py/bc.h](py/bc.h)
- [py/bc0.h](py/bc0.h)
- [py/compile.c](py/compile.c)
- [py/emit.h](py/emit.h)
- [py/emitbc.c](py/emitbc.c)
- [py/emitnative.c](py/emitnative.c)
- [py/grammar.h](py/grammar.h)
- [py/objfun.c](py/objfun.c)
- [py/objfun.h](py/objfun.h)
- [py/objgenerator.c](py/objgenerator.c)
- [py/parse.c](py/parse.c)
- [py/parse.h](py/parse.h)
- [py/showbc.c](py/showbc.c)
- [py/vm.c](py/vm.c)
- [py/vmentrytable.h](py/vmentrytable.h)
- [tests/basics/int_constfolding.py](tests/basics/int_constfolding.py)
- [tests/cmdline/cmd_parsetree.py.exp](tests/cmdline/cmd_parsetree.py.exp)
- [tests/cmdline/cmd_showbc.py.exp](tests/cmdline/cmd_showbc.py.exp)
- [tests/cmdline/cmd_verbose.py.exp](tests/cmdline/cmd_verbose.py.exp)
- [tests/float/float_parse_doubleprec.py](tests/float/float_parse_doubleprec.py)
- [tests/micropython/const_error.py](tests/micropython/const_error.py)
- [tests/micropython/const_error.py.exp](tests/micropython/const_error.py.exp)
- [tests/micropython/const_float.py](tests/micropython/const_float.py)
- [tests/micropython/const_float.py.exp](tests/micropython/const_float.py.exp)
- [tests/micropython/const_math.py](tests/micropython/const_math.py)

</details>



This document describes how MicroPython transforms Python source code into executable form and how that code is subsequently executed. It provides a high-level overview of the compilation pipeline, virtual machine execution, and persistent code formats.

For deep technical details, see the following child pages:
- [Compiler and Code Generation](#3.1) — The compilation pipeline from Python source to bytecode and native code, including lexer, parser and assemblers
- [Virtual Machine and Bytecode](#3.2) — Bytecode execution, VM operation, and the execution loop
- [MPY Format and Persistent Code](#3.3) — The .mpy file format, persistent code storage, and native module loading

For information about the memory model and garbage collection, see [Memory Management](#2.2). For details on the build system and how to configure compilation options, see [Build System](#5).

Sources: [py/compile.c:227-238](py/compile.c:227-238), [py/emit.h:32-47](py/emit.h:32-47)

---

## Compiler and Code Generation

The compilation pipeline in MicroPython transforms Python source text into executable instructions via lexical analysis, parsing, scope analysis, and code emission (`py/compile.c`, `py/emitbc.c`, `py/emitnative.c`).

```mermaid
flowchart TD
    src["Python Source Code"] --> lexer["mp_lexer_new"]
    lexer --> parser["mp_parse"]
    parser --> ast["Abstract Syntax Tree"]
    ast --> scope["mp_parse_node_compile"]
    scope --> compiler["compiler_t"]
    
    compiler -->|Bytecode| bytecode["emit_bc\n(emitbc.c)"]
    bytecode --> bc_obj["mp_raw_code_t"]
    
    compiler -->|Native| native["emit_native\n(emitnative.c)"]
    native --> nat_obj["Native Code Object"]
```
*Figure 1: Compilation Pipeline Code Entities*

For comprehensive details on the compilation passes, lexer, parser, and code generation backends, see [Compiler and Code Generation](#3.1).

Sources: [py/compile.c:46-60](py/compile.c:46-60), [py/emitbc.c:78-82](py/emitbc.c:78-82), [py/emitnative.c:64-89](py/emitnative.c:64-89)

---

## Virtual Machine and Bytecode

MicroPython executes compiled bytecode through a compact stack-based virtual machine (`py/vm.c`). The VM fetches instructions, decodes operands, and manipulates the execution stack and local variable states.

```mermaid
flowchart TD
    start["fun_bc_call"] --> setup["mp_setup_code_state"]
    setup --> loop["mp_execute_bytecode"]
    
    subgraph "VM Execution Loop"
        fetch["Fetch Instruction\nip++"] --> decode["Decode Opcode"]
        decode --> execute["Execute Operation"]
        execute --> update["Update Stack\nsp++/sp--"]
    end
    
    loop --> fetch
    loop --> exit["Return Value / Exception"]
```
*Figure 2: VM Execution Flow Entities*

For deep technical details on bytecode instructions, VM operation, exception handling, and the execution loop, see [Virtual Machine and Bytecode](#3.2).

Sources: [py/vm.c:204-353](py/vm.c:204-353), [py/objfun.c:255-353](py/objfun.c:255-353)

---

## MPY Format and Persistent Code

MicroPython supports cross-compilation via `mpy-cross` to produce `.mpy` persistent bytecode and native files (`tools/mpy-tool.py`, `py/persistentcode.c`). These files contain headers, QSTR tables, constant object tables, and compiled raw codes that can be efficiently loaded directly into target memory.

```mermaid
flowchart LR
    source["Python Source (.py)"] --> mpy_cross["mpy-cross Compiler"]
    mpy_cross --> mpy_file[".mpy File"]
    mpy_file --> load["mp_raw_code_load"]
    load --> execute["Execution Engine"]
```
*Figure 3: MPY Loading Pipeline*

For details on the `.mpy` binary layout, versioning, header structures, and native module loading, see [MPY Format and Persistent Code](#3.3).

Sources: [tools/mpy-tool.py:67-134](tools/mpy-tool.py:67-134), [py/persistentcode.c:458-556](py/persistentcode.c:458-556)

---

# Page: Compiler and Code Generation

# Compiler and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/asmarm.c](py/asmarm.c)
- [py/asmarm.h](py/asmarm.h)
- [py/asmrv32.c](py/asmrv32.c)
- [py/asmrv32.h](py/asmrv32.h)
- [py/asmthumb.c](py/asmthumb.c)
- [py/asmthumb.h](py/asmthumb.h)
- [py/asmx64.c](py/asmx64.c)
- [py/asmx64.h](py/asmx64.h)
- [py/asmx86.c](py/asmx86.c)
- [py/asmx86.h](py/asmx86.h)
- [py/asmxtensa.c](py/asmxtensa.c)
- [py/asmxtensa.h](py/asmxtensa.h)
- [py/bc.c](py/bc.c)
- [py/bc.h](py/bc.h)
- [py/bc0.h](py/bc0.h)
- [py/compile.c](py/compile.c)
- [py/emit.h](py/emit.h)
- [py/emitbc.c](py/emitbc.c)
- [py/emitnative.c](py/emitnative.c)
- [py/grammar.h](py/grammar.h)
- [py/lexer.c](py/lexer.c)
- [py/lexer.h](py/lexer.h)
- [py/objfun.c](py/objfun.c)
- [py/objfun.h](py/objfun.h)
- [py/objgenerator.c](py/objgenerator.c)
- [py/parse.c](py/parse.c)
- [py/parse.h](py/parse.h)
- [py/parsenum.c](py/parsenum.c)
- [py/parsenum.h](py/parsenum.h)
- [py/parsenumbase.c](py/parsenumbase.c)
- [py/runtime_utils.c](py/runtime_utils.c)
- [py/showbc.c](py/showbc.c)
- [py/smallint.c](py/smallint.c)
- [py/smallint.h](py/smallint.h)
- [py/vm.c](py/vm.c)
- [py/vmentrytable.h](py/vmentrytable.h)
- [tests/basics/int1.py](tests/basics/int1.py)
- [tests/basics/int_constfolding.py](tests/basics/int_constfolding.py)
- [tests/basics/lexer.py](tests/basics/lexer.py)
- [tests/basics/string_fstring.py](tests/basics/string_fstring.py)
- [tests/basics/string_fstring_debug.py](tests/basics/string_fstring_debug.py)
- [tests/cmdline/cmd_parsetree.py.exp](tests/cmdline/cmd_parsetree.py.exp)
- [tests/cmdline/cmd_showbc.py.exp](tests/cmdline/cmd_showbc.py.exp)
- [tests/cmdline/cmd_verbose.py.exp](tests/cmdline/cmd_verbose.py.exp)
- [tests/cpydiff/core_fstring_concat.py](tests/cpydiff/core_fstring_concat.py)
- [tests/cpydiff/core_fstring_parser.py](tests/cpydiff/core_fstring_parser.py)
- [tests/cpydiff/core_fstring_repr.py](tests/cpydiff/core_fstring_repr.py)
- [tests/cpydiff/modules_random_getrandbits.py](tests/cpydiff/modules_random_getrandbits.py)
- [tests/cpydiff/modules_random_randint.py](tests/cpydiff/modules_random_randint.py)
- [tests/cpydiff/syntax_arg_unpacking.py](tests/cpydiff/syntax_arg_unpacking.py)
- [tests/cpydiff/syntax_spaces.py](tests/cpydiff/syntax_spaces.py)
- [tests/cpydiff/types_int_bit_length.py](tests/cpydiff/types_int_bit_length.py)
- [tests/float/complex1.py](tests/float/complex1.py)
- [tests/float/complex1_micropython.py](tests/float/complex1_micropython.py)
- [tests/float/complex1_micropython.py.exp](tests/float/complex1_micropython.py.exp)
- [tests/float/float1.py](tests/float/float1.py)
- [tests/float/float2int_doubleprec_intbig.py](tests/float/float2int_doubleprec_intbig.py)
- [tests/float/float2int_fp30_intbig.py](tests/float/float2int_fp30_intbig.py)
- [tests/float/float2int_intbig.py](tests/float/float2int_intbig.py)
- [tests/float/float_parse_doubleprec.py](tests/float/float_parse_doubleprec.py)
- [tests/float/inf_nan_arith.py](tests/float/inf_nan_arith.py)
- [tests/float/int_big_float.py](tests/float/int_big_float.py)
- [tests/float/int_divzero.py](tests/float/int_divzero.py)
- [tests/float/int_power.py](tests/float/int_power.py)
- [tests/float/string_fstring.py](tests/float/string_fstring.py)
- [tests/micropython/const_error.py](tests/micropython/const_error.py)
- [tests/micropython/const_error.py.exp](tests/micropython/const_error.py.exp)
- [tests/micropython/const_float.py](tests/micropython/const_float.py)
- [tests/micropython/const_float.py.exp](tests/micropython/const_float.py.exp)
- [tests/micropython/const_math.py](tests/micropython/const_math.py)

</details>



This document describes the compiler architecture of MicroPython, covering how Python source code is transformed into bytecode or native machine code. It details the compilation pipeline, pass structure, code generation strategies, and the formats used for storing compiled code. For information about the virtual machine that executes the compiled code, see [Virtual Machine and Bytecode](#3.2).

## Overview

MicroPython's compiler translates Python source code into either bytecode or native machine code. It employs a multi-pass compilation strategy to efficiently analyze and generate code, with various emission targets to support different execution models across a wide range of hardware platforms.

Title: "MicroPython Compilation Pipeline Architecture"
```mermaid
graph TD
    subgraph "Compilation Pipeline"
        PySource["Python Source Code"] --> Lexer["mp_lexer_new_from_file\npy/lexer.c"]
        Lexer --> Parser["mp_parse\npy/parse.c"]
        Parser --> AST["Abstract Syntax Tree"]
        AST --> Compiler["mp_compile\n(py/compile.c)"]
        
        Compiler -->|"Bytecode"| EmitBC["emit_bc_new\n(py/emitbc.c)"]
        Compiler -->|"Native"| EmitNative["Native Emitter\n(py/emitnative.c)"]
        Compiler -->|"ASM"| EmitASM["Inline Assembler\n(py/compile.c)"]
        
        EmitBC --> BytecodeObj["Bytecode Object"]
        EmitNative --> NativeCodeObj["Native Code Object"]
        EmitASM --> ASMCodeObj["ASM Code Object"]
    end
```

Sources: [py/compile.c:1-290](), [py/emit.h:1-40](), [py/emitbc.c:78-92]()

## Compilation Passes

The MicroPython compiler uses a multi-pass approach (`pass_kind_t`) to compile source code efficiently:

1. **Scope Analysis (`MP_PASS_SCOPE`)** - Identifies variables, their scopes, and number of labels [py/emit.h:42-47]().
2. **Stack Size Calculation (`MP_PASS_STACK_SIZE`)** - Determines the maximum stack space needed [py/emit.h:42-47]().
3. **Code Size Calculation (`MP_PASS_CODE_SIZE`)** - Computes code size and label offsets [py/emit.h:42-47]().
4. **Code Emission (`MP_PASS_EMIT`)** - Generates the actual bytecode or machine code [py/emit.h:42-47]().

Title: "Compiler Pass Execution Flow"
```mermaid
flowchart LR
    subgraph "Pass Sequence"
        direction LR
        Pass1["MP_PASS_SCOPE\nScope Analysis"] --> Pass2["MP_PASS_STACK_SIZE\nStack Calculation"]
        Pass2 --> Pass3["MP_PASS_CODE_SIZE\nCode Size & Labels"]
        Pass3 --> Pass4["MP_PASS_EMIT\nCode Emission"]
    end
```

Sources: [py/emit.h:42-47](), [py/compile.c:380-433](), [py/emitbc.c:283-308]()

## Compiler State and Data Structures

The compiler's state during compilation is maintained in the `compiler_t` structure (`[py/compile.c:175-207]()`), which tracks passes, error states, labels, scopes, and emitters.

Title: "Compiler Core Data Structures"
```mermaid
classDiagram
    class compiler_t {
        +uint8_t pass
        +uint8_t is_repl
        +mp_obj_t compile_error
        +uint next_label
        +scope_t* scope_head
        +scope_t* scope_cur
        +emit_t* emit
        +emit_method_table_t* emit_method_table
        +emit_inline_asm_t* emit_inline_asm
    }
    
    class emit_t {
        +pass_kind_t pass
        +bool suppress
        +int stack_size
        +mp_emit_common_t* emit_common
        +scope_t* scope
    }
    
    class scope_t {
        +scope_kind_t kind
        +qstr simple_name
        +uint16_t scope_flags
        +uint16_t num_pos_args
        +uint16_t num_locals
        +uint16_t stack_size
        +uint16_t exc_stack_size
    }
    
    compiler_t --> emit_t: "emit"
    compiler_t --> scope_t: "scope_cur"
```

Sources: [py/compile.c:174-207](), [py/emitbc.c:43-76](), [py/emitnative.c:250-288]()

## Code Generation Options

MicroPython supports several code generation strategies, selected via compiler configuration or function decorators:

| Emission Option | Value | Description |
|-----------------|-------|-------------|
| `MP_EMIT_OPT_NONE` | 0 | No specific optimizations [py/compile.c:835-872]() |
| `MP_EMIT_OPT_BYTECODE` | 1 | Generate bytecode (default) [py/compile.c:835-872]() |
| `MP_EMIT_OPT_NATIVE_PYTHON` | 2 | Generate native code for Python functions [py/compile.c:835-872]() |
| `MP_EMIT_OPT_VIPER` | 3 | Generate optimized native code with type specialization [py/compile.c:835-872]() |
| `MP_EMIT_OPT_ASM` | 4 | Generate inline assembly code [py/compile.c:835-872]() |

These options correspond to python decorators:
```python
@micropython.bytecode
@micropython.native
@micropython.viper
@micropython.asm_thumb
```

Sources: [py/compile.c:835-872](), [py/emit.h:274-279]()

## Bytecode Structure

The bytecode generated by MicroPython and handled by `emit_t` (`[py/emitbc.c:43-76]()`) consists of:
1. **Function Signature**: Encodes argument counts and signature flags [py/objfun.c:135-153]().
2. **Prelude Size**: Indicates structural sizes for source info and closure sections [py/objfun.c:135-153]().
3. **Source Info Section**: Maps bytecode offsets to source lines [py/emitbc.c:116-143]().
4. **Closure Section**: Manages closed-over variables [py/emit.h:163]().
5. **Bytecode Instructions**: Executed by the virtual machine loop [py/vm.c:59-115]().

Title: "Bytecode Emission and Finalization Flow"
```mermaid
flowchart TD
    subgraph "Bytecode Emission Process"
        Start["emit_bc_start_pass\n(py/emitbc.c)"] --> Prelude["Emit Prelude Information\n(py/emitbc.c)"]
        Prelude --> Instructions["Emit Bytecode Instructions\n(emit_write_bytecode_byte)"]
        Instructions --> End["emit_bc_end_pass\n(py/emitbc.c)"]
        End --> |"Size Changed"| Prelude
        End --> |"Size Stable"| Finish["Finalize Code Base"]
    end
```

Sources: [py/bc0.h:32-62](), [py/emitbc.c:283-414](), [py/emitbc.c:95-144]()

## Native Code Generation

For platforms supporting native execution, MicroPython emits native machine code directly using architecture-specific backends defined in files like `emitnative.c`, `asmthumb.c`, `asmxtensa.c`, `asmx64.c`, `asmx86.c`, and `asmrv32.c`.

Title: "Native Code Architecture Routing"
```mermaid
flowchart TD
    subgraph "Native Code Generation Pipeline"
        Compiler["mp_compile\n(py/compile.c)"] --> NativeEmitter["emit_native_alloc\n(py/emitnative.c)"]
        NativeEmitter --> ArchSelect{"Architecture Selection"}
        ArchSelect --> |"ARM Thumb"| AsmThumb["asm_thumb_entry\n(py/asmthumb.c)"]
        ArchSelect --> |"Xtensa"| AsmXtensa["asm_xtensa_entry\n(py/asmxtensa.c)"]
        ArchSelect --> |"x64"| AsmX64["asm_x64_entry\n(py/asmx64.c)"]
        ArchSelect --> |"RISC-V"| AsmRV32["asm_rv32_entry\n(py/asmrv32.c)"]
    end
```

Sources: [py/emitnative.c:60-130](), [py/asmthumb.c:30-45](), [py/asmxtensa.c:30-45](), [py/asmx64.c:30-45](), [py/asmrv32.c:30-45]()

## MPY File Format

MicroPython uses a custom file format (`.mpy`) to store precompiled bytecode or native code persistently [py/persistentcode.c:458-557](). It contains a binary header, QSTR interning tables, object tables, and the raw code section.

Sources: [py/persistentcode.c:458-557](), [tools/mpy-tool.py:89-102]()

## Compiler Flags and Scope Management

The compiler utilizes scope flags (`scope_t`) to govern how functions handle variable lookups, generators, and reference globals [py/compile.c:616-656]().

Title: "Scope Flag Evaluation"
```mermaid
flowchart TD
    subgraph "Scope Management"
        Compiler["Compiler Pass 1\nMP_PASS_SCOPE"] --> ScopeAnalysis["scope_new\n(py/scope.c)"]
        ScopeAnalysis --> ScopeFlags["Set scope_flags"]
        ScopeFlags --> |"MP_SCOPE_FLAG_GENERATOR"| GenFlag["Generator Setup"]
        ScopeFlags --> |"MP_SCOPE_FLAG_REFGLOBALS"| GlobalsFlag["Globals Reference"]
        ScopeFlags --> CodeGen["Code Generation"]
    end
```

Sources: [py/compile.c:616-656](), [py/emitnative.c:124-132](), [py/objgenerator.c:52-127]()

## Optimization Features

MicroPython implements optimizations such as small integer caching/encoding, fast local variable access opcodes (`LOAD_FAST`, `STORE_FAST`), and Viper type specialization (`VTYPE_PYOBJ`, `VTYPE_INT`, `VTYPE_PTR`, etc.) [py/emitnative.c:188-235](), [py/emitbc.c:486-496]().

Sources: [py/emitnative.c:188-235](), [py/emitbc.c:486-496](), [py/bc0.h:70-93]()

---

# Page: Virtual Machine and Bytecode

# Virtual Machine and Bytecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py/bc.c](py/bc.c)
- [py/bc.h](py/bc.h)
- [py/bc0.h](py/bc0.h)
- [py/compile.c](py/compile.c)
- [py/emit.h](py/emit.h)
- [py/emitbc.c](py/emitbc.c)
- [py/emitnative.c](py/emitnative.c)
- [py/grammar.h](py/grammar.h)
- [py/objfun.c](py/objfun.c)
- [py/objfun.h](py/objfun.h)
- [py/objgenerator.c](py/objgenerator.c)
- [py/parse.c](py/parse.c)
- [py/parse.h](py/parse.h)
- [py/showbc.c](py/showbc.c)
- [py/vm.c](py/vm.c)
- [py/vmentrytable.h](py/vmentrytable.h)
- [tests/basics/int_constfolding.py](tests/basics/int_constfolding.py)
- [tests/cmdline/cmd_parsetree.py.exp](tests/cmdline/cmd_parsetree.py.exp)
- [tests/cmdline/cmd_showbc.py.exp](tests/cmdline/cmd_showbc.py.exp)
- [tests/cmdline/cmd_verbose.py.exp](tests/cmdline/cmd_verbose.py.exp)
- [tests/float/float_parse_doubleprec.py](tests/float/float_parse_doubleprec.py)
- [tests/micropython/const_error.py](tests/micropython/const_error.py)
- [tests/micropython/const_error.py.exp](tests/micropython/const_error.py.exp)
- [tests/micropython/const_float.py](tests/micropython/const_float.py)
- [tests/micropython/const_float.py.exp](tests/micropython/const_float.py.exp)
- [tests/micropython/const_math.py](tests/micropython/const_math.py)

</details>



The purpose of this section is to document the internal architecture, operation, and instruction set of the MicroPython Virtual Machine (VM) and bytecode execution loop. The VM acts as a compact, stack-based interpreter designed to execute MicroPython bytecode efficiently on constrained microcontroller and host architectures.

For details on how source code translates into bytecode, see [Compiler and Code Generation](3.1). For details on serialized bytecode and loading precompiled modules, see [MPY Format and Persistent Code](3.3).

---

## 1. VM Architecture and Code State

The MicroPython VM manages execution via the `mp_code_state_t` structure, which consolidates the instruction pointer, stack pointers, local variable storage, and exception tracking [py/runtime.h:40-45](). 

### Code State Structure and Memory Layout

```mermaid
graph TD
    subgraph "mp_code_state_t"
        Header[""fun_bc, ip, sp, n_state, exc_sp_idx"""]
        Locals[""Local Variables (reversed index)""]
        Stack[""Python Value Stack (grows upward)""]
    end
    Header --> Locals
    Locals --> Stack

    subgraph "Execution Context"
        IP[""ip (Instruction Pointer)""] --> Header
        SP[""sp (Stack Pointer)""] --> Stack
    end
```
Sources: [py/runtime.h:40-45](), [py/vm.c:268-270](), [py/objfun.c:221-221]()

The value stack grows upward (pre-incremented, `*++sp = val`), aligning with Python's left-to-right evaluation semantics [py/vm.c:52-56](). The local variables and temporary expression stack share a single contiguous allocation buffer (`state[]`) defined per code block.

---

## 2. Bytecode Format and Prelude

MicroPython bytecode files and functions are prefixed with a compact **prelude** that encodes function signatures, prelude lengths, argument names, line number mappings, and cell variables for closures [py/bc.h:32-62]().

### Bytecode Layout Structure

```mermaid
graph LR
    subgraph "Bytecode Function Layout"
        Sig[""Function Signature (var uint)""]
        Size[""Prelude Size (var uint)""]
        Info[""Source Info & QSTRs""]
        Cells[""Closure Cells""]
        Code[""Bytecode Instructions""]
    end
    Sig --> Size --> Info --> Cells --> Code
```
Sources: [py/bc.h:32-62](), [py/persistentcode.c:56-64]()

The function signature bit-interleaves stack size (`n_state`), exception stack size (`n_exc_stack`), scope flags (`scope_flags`), positional arguments (`n_pos_args`), keyword-only arguments (`n_kwonly_args`), and default positional arguments (`n_def_pos_args`) using custom variable-length integer encoding macros (`MP_BC_PRELUDE_SIG_DECODE_INTO`) [py/bc.h:104-125]().

---

## 3. Bytecode Execution Loop and Dispatch

The main execution engine resides in `mp_execute_bytecode()`, which implements the interpreter's dispatch loop [py/vm.c:204-1177]().

### Dispatch Loop Execution Flow

```mermaid
flowchart TD
    Start[""mp_execute_bytecode()""] --> Init[""Initialize code_state & sp""]
    Init --> Dispatch[""Fetch *ip++ Opcode""]
    Dispatch --> Exec[""Execute Instruction Handler""]
    Exec --> CheckExc[""Check Exception / Trace Tick""]
    CheckExc -->|""No Exception""| Dispatch
    CheckExc -->|""Pending Exception""| HandleExc[""Search Exception Stack""]
    Exec -->|""Return / Yield""| Exit[""Return mp_vm_return_kind_t""]
    HandleExc -->|""Caught""| Dispatch
    HandleExc -->|""Uncaught""| ExitException[""Return MP_VM_RETURN_EXCEPTION""]
```
Sources: [py/vm.c:204-1177](), [py/runtime.c:1-1000]()

Depending on compiler support and configuration, the dispatch loop utilizes either a standard `switch` statement or a high-performance computed goto mechanism via `entry_table` [py/vm.c:229-245]().

---

## 4. Function Execution, Closures, and Generators

When Python functions, closures, or generators are invoked, the runtime prepares the code state and delegates execution to the VM or native emitter bindings [py/objfun.c:217-296](), [py/objgenerator.c:153-247]().

### Generator Resume Data Flow

```mermaid
graph TD
    subgraph "mp_obj_gen_resume()"
        ResumeCall[""Generator Resume/Send/Throw""]
        CheckState[""Check ip != 0 (active?)""]
        ExecBC[""mp_execute_bytecode()""]
        EvalReturn[""Evaluate mp_vm_return_kind_t""]
    end
    ResumeCall --> CheckState
    CheckState -->|""Valid""| ExecBC
    ExecBC --> EvalReturn
    EvalReturn -->|""MP_VM_RETURN_YIELD""| YieldState[""Preserve ip and sp""]
    EvalReturn -->|""MP_VM_RETURN_NORMAL""| Complete[""Mark ip = 0, StopIteration""]
```
Sources: [py/objgenerator.c:153-247](), [py/runtime.h:40-45]()

For closures, `MAKE_CLOSURE` packages local variables into reference cells (`cell_var`), permitting inner scopes to read and write shared variables even after the parent stack frame has exited [py/compile.c:616-656](), [py/emitbc.c:600-750]().

---

## 5. Exception Handling and VM Return Types

The VM tracks active exception blocks (`try-except-finally`) using an exception stack (`exc_stack`) stored alongside the value stack [py/vm.c:122-128]().

### Return Kinds
The VM execution loop returns a status code of type `mp_vm_return_kind_t` [py/runtime.h:40-45]():
- `MP_VM_RETURN_NORMAL`: Normal execution completion with a return value.
- `MP_VM_RETURN_EXCEPTION`: Uncaught exception propagated upward.
- `MP_VM_RETURN_YIELD`: Generator yielded control temporarily.

Sources: [py/runtime.h:40-45](), [py/vm.c:1098-1155]()

---

## 6. VM Performance Optimizations

MicroPython incorporates several architecture-level features to maximize execution speed and minimize memory footprint:
1. **Computed Goto**: Replaces switch-case branching with direct pointer jumps via `entry_table`, yielding roughly a 10% performance increase [py/vm.c:229-245](), [py/mpconfig.h:559-566]().
2. **Bytecode Multi-opcodes**: Optimizes common instructions (such as loading small integers or fast locals) into specialized compact byte ranges [py/bc.h:197-207](), [py/emitbc.c:200-300]().
3. **Native Emitters**: Bypasses the VM interpreter entirely for functions decorated with `@micropython.native` or `@micropython.viper`, targeting architectures such as x64, ARM, Thumb, and RISC-V [py/emitnative.c:289-433](), [py/mpconfig.h:434-436]().

Sources: [py/vm.c:229-245](), [py/bc.h:197-207](), [py/emitnative.c:289-433](), [py/mpconfig.h:559-566]()

---

# Page: MPY Format and Persistent Code

# MPY Format and Persistent Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/develop/natmod.rst](docs/develop/natmod.rst)
- [docs/reference/mpyfiles.rst](docs/reference/mpyfiles.rst)
- [examples/natmod/features1/features1.c](examples/natmod/features1/features1.c)
- [examples/natmod/features2/Makefile](examples/natmod/features2/Makefile)
- [examples/natmod/features2/main.c](examples/natmod/features2/main.c)
- [examples/natmod/features2/prod.c](examples/natmod/features2/prod.c)
- [examples/natmod/features2/prod.h](examples/natmod/features2/prod.h)
- [extmod/modvfs.c](extmod/modvfs.c)
- [extmod/vfs_rom.c](extmod/vfs_rom.c)
- [extmod/vfs_rom.h](extmod/vfs_rom.h)
- [extmod/vfs_rom_file.c](extmod/vfs_rom_file.c)
- [mpy-cross/main.c](mpy-cross/main.c)
- [ports/nrf/.gitignore](ports/nrf/.gitignore)
- [py/dynruntime.h](py/dynruntime.h)
- [py/dynruntime.mk](py/dynruntime.mk)
- [py/emitglue.c](py/emitglue.c)
- [py/emitglue.h](py/emitglue.h)
- [py/emitnarm.c](py/emitnarm.c)
- [py/emitnthumb.c](py/emitnthumb.c)
- [py/emitnx64.c](py/emitnx64.c)
- [py/emitnx86.c](py/emitnx86.c)
- [py/emitnxtensa.c](py/emitnxtensa.c)
- [py/emitnxtensawin.c](py/emitnxtensawin.c)
- [py/nativeglue.c](py/nativeglue.c)
- [py/nativeglue.h](py/nativeglue.h)
- [py/persistentcode.c](py/persistentcode.c)
- [py/persistentcode.h](py/persistentcode.h)
- [py/runtime0.h](py/runtime0.h)
- [tests/extmod/vfs_rom.py](tests/extmod/vfs_rom.py)
- [tests/micropython/import_mpy_invalid.py](tests/micropython/import_mpy_invalid.py)
- [tests/micropython/import_mpy_invalid.py.exp](tests/micropython/import_mpy_invalid.py.exp)
- [tests/micropython/import_mpy_native.py](tests/micropython/import_mpy_native.py)
- [tests/micropython/import_mpy_native_gc.py](tests/micropython/import_mpy_native_gc.py)
- [tests/micropython/import_mpy_native_gc.py.exp](tests/micropython/import_mpy_native_gc.py.exp)
- [tests/micropython/import_mpy_native_gc_module/Makefile](tests/micropython/import_mpy_native_gc_module/Makefile)
- [tests/micropython/import_mpy_native_gc_module/test.c](tests/micropython/import_mpy_native_gc_module/test.c)
- [tests/micropython/viper_binop_arith_uint.py](tests/micropython/viper_binop_arith_uint.py)
- [tests/micropython/viper_binop_arith_uint.py.exp](tests/micropython/viper_binop_arith_uint.py.exp)
- [tests/micropython/viper_binop_bitwise_uint.py](tests/micropython/viper_binop_bitwise_uint.py)
- [tests/micropython/viper_binop_bitwise_uint.py.exp](tests/micropython/viper_binop_bitwise_uint.py.exp)
- [tests/micropython/viper_binop_comp_uint.py](tests/micropython/viper_binop_comp_uint.py)
- [tests/micropython/viper_binop_comp_uint.py.exp](tests/micropython/viper_binop_comp_uint.py.exp)
- [tests/micropython/viper_error.py](tests/micropython/viper_error.py)
- [tests/micropython/viper_error.py.exp](tests/micropython/viper_error.py.exp)
- [tests/micropython/viper_unop.py](tests/micropython/viper_unop.py)
- [tests/micropython/viper_unop.py.exp](tests/micropython/viper_unop.py.exp)
- [tests/perf_bench/core_import_mpy_multi.py](tests/perf_bench/core_import_mpy_multi.py)
- [tests/perf_bench/core_import_mpy_single.py](tests/perf_bench/core_import_mpy_single.py)
- [tools/ar_util.py](tools/ar_util.py)
- [tools/mpy-tool.py](tools/mpy-tool.py)
- [tools/mpy_ld.py](tools/mpy_ld.py)

</details>



This document describes the MPY file format and the persistent code system in MicroPython. It covers how Python code is compiled into bytecode or native machine code, stored in `.mpy` files, and loaded at runtime. For information about native modules and how to build them, see [Native machine code in .mpy files](#natmod).

## 1. Overview of MPY Files

MPY files are a compiled format for MicroPython code that can contain bytecode and/or native machine code. They offer several advantages over raw Python files:

1. **Faster loading**: Pre-compiled code loads faster than parsing Python source
2. **Reduced memory usage**: Bytecode requires less memory than source code
3. **Code protection**: Source code is not directly visible
4. **Native code support**: Can include optimized machine code for specific architectures

```mermaid
flowchart TB
    subgraph "MPYFileFormat"
        header["Header Section"]
        qstr["QSTR Table Section"]
        obj["Object Table Section"]
        code["Code Section"]
    end

    header --> qstr
    qstr --> obj
    obj --> code

    subgraph "HeaderDetails"
        magic["Magic Number ('M')"]
        version["Version (MPY_VERSION)"]
        features["Features Byte (Architecture)"]
        smallint["Small Int Bits"]
    end

    header -.-> magic
    header -.-> version
    header -.-> features
    header -.-> smallint
```

Sources: [py/persistentcode.h:33-56](), [py/persistentcode.c:39-56](), [tools/mpy-tool.py:89-95]()

## 2. MPY File Structure

An MPY file consists of four main sections:

### 2.1 Header Section

The header is 4 bytes long and contains:

1. **Magic byte**: Always 'M' (0x4D) to identify MPY files
2. **Version byte**: Current version is 6 (`MPY_VERSION`)
3. **Features byte**: Encodes architecture and sub-version
4. **Small int bits**: Number of bits used for small integers (typically 31)

The features byte is particularly important as it encodes:
- **Sub-version** (bits 0-1): Current sub-version is 3 (`MPY_SUB_VERSION`)
- **Architecture** (bits 2-7): Identifies the target architecture for native code

```
Header format: [Magic][Version][Features][SmallIntBits]
```

Sources: [py/persistentcode.c:465-473](), [py/persistentcode.h:33-56](), [tools/mpy-tool.py:672-681]()

### 2.2 QSTR Table Section

The QSTR table contains string literals used in the code. It starts with a variable-length integer indicating the number of QSTRs, followed by the QSTR data:

1. For static QSTRs (built into MicroPython), only the QSTR ID is stored
2. For dynamic QSTRs, the string length and data are stored

```mermaid
flowchart LR
    n_qstr["Number of QSTRs\n(var-length uint)"]
    
    subgraph "QSTREntry"
        qstr_len["Length\n(var-length uint)"]
        qstr_data["String Data\n(+ null terminator)"]
    end
    
    n_qstr --> qstr_len
    qstr_len --> qstr_data
```

Sources: [py/persistentcode.c:177-199](), [py/persistentcode.c:490-493](), [tools/mpy-tool.py:551-561]()

### 2.3 Object Table Section

The object table contains constant objects used in the code. It starts with a variable-length integer indicating the number of objects, followed by the serialized objects:

1. **Simple constants**: `None`, `False`, `True`, `Ellipsis`
2. **Numbers**: Integers, floats, complex numbers
3. **Strings and bytes**: Length and data
4. **Tuples**: Length and contained objects (recursively serialized)

Each object is prefixed with a type byte that identifies its type.

```mermaid
flowchart LR
    n_obj["Number of Objects\n(var-length uint)"]
    
    subgraph "ObjectEntry"
        obj_type["Type Byte"]
        obj_data["Object Data\n(type-specific format)"]
    end
    
    n_obj --> obj_type
    obj_type --> obj_data
```

Sources: [py/persistentcode.c:219-284](), [py/persistentcode.c:496-498](), [tools/mpy-tool.py:563-627]()

### 2.4 Code Section

The code section contains the compiled bytecode or native code. It starts with the raw code for the top-level module, which may reference child raw codes.

Each raw code entry includes:
1. **Kind and length**: Encoded as a variable-length integer
2. **Function data**: Bytecode or native code
3. **Additional metadata**: For native code (prelude offset, scope flags, etc.)
4. **Children**: Number of child raw codes and their data

```mermaid
flowchart TB
    subgraph "RawCodeEntry"
        kind_len["Kind & Length\n(var-length uint)"]
        fun_data["Function Data\n(bytecode or native code)"]
        metadata["Additional Metadata\n(for native code)"]
        n_children["Number of Children\n(var-length uint)"]
        children["Child Raw Codes\n(recursive)"]
    end
    
    kind_len --> fun_data
    fun_data --> metadata
    metadata --> n_children
    n_children --> children
```

Sources: [py/persistentcode.c:287-458](), [py/persistentcode.c:500-502](), [tools/mpy-tool.py:633-664]()

## 3. Code Kinds and Representations

MicroPython supports multiple kinds of compiled code, each with its own representation in MPY files:

### 3.1 Bytecode

Bytecode is the default compilation target and is portable across all platforms. It consists of:

1. **Prelude**: Contains function signature, stack sizes, and other metadata
2. **Source info**: Function name, argument names, and line number info
3. **Closure info**: Information about closed-over variables
4. **Opcodes**: The actual bytecode instructions

```mermaid
flowchart TB
    subgraph "BytecodeStructure"
        prelude["Prelude\n(signature & sizes)"]
        source_info["Source Info Section\n(names & line numbers)"]
        closure["Closure Section\n(cell variables)"]
        opcodes["Bytecode Instructions"]
    end
    
    prelude --> source_info
    source_info --> closure
    closure --> opcodes
```

Sources: [py/bc.h:32-69](), [py/persistentcode.c:308-320](), [tools/mpy-tool.py:871-874]()

### 3.2 Native Code

Native code is architecture-specific machine code generated for performance-critical functions. MPY files can contain several types of native code:

1. `MP_CODE_NATIVE_PY`: Python function compiled to native code
2. `MP_CODE_NATIVE_VIPER`: Viper function (statically typed Python)
3. `MP_CODE_NATIVE_ASM`: Inline assembly function

Native code sections may include additional data:
- **Prelude offset**: Location of function metadata within the code
- **Scope flags**: Special flags for native code (`VIPERRELOC`, `VIPERRODATA`, `VIPERBSS`)
- **Relocation info**: For position-independent code
- **BSS and rodata**: For Viper functions

Sources: [py/emitglue.h:48-55](), [py/persistentcode.c:321-456](), [tools/mpy-tool.py:640-664]()

## 4. Loading and Executing MPY Files

When an MPY file is imported, MicroPython loads and processes it through several stages:

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        direction TB
        NL_Load["MPY File Loading Pipeline"] --> NL_Parse["Parse Header and Tables"]
        NL_Parse --> NL_Reloc["Native Code Relocation"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        CE_Load["mp_raw_code_load()"] --> CE_Qstr["load_qstr()"]
        CE_Qstr --> CE_Reloc["mp_native_relocate()"]
    end

    NL_Load -.-> CE_Load
    NL_Parse -.-> CE_Qstr
    NL_Reloc -.-> CE_Reloc
```

Sources: [py/persistentcode.h:136-144](), [py/persistentcode.c:177-203](), [py/persistentcode.c:102-155]()

### 4.1 Loading Process

1. **Header validation**: Check magic number, version, and architecture compatibility
2. **QSTR table loading**: Load string constants
3. **Object table loading**: Deserialize constant objects
4. **Raw code loading**: Load bytecode or native code
5. **Relocation**: For native code, perform any necessary relocations

Sources: [py/persistentcode.c:460-517](), [py/persistentcode.c:68-151]()

### 4.2 Native Code Relocation

Native code often contains references to addresses that need to be adjusted when loaded. The relocation process:

1. Reads relocation entries from the MPY file
2. Adjusts addresses in the loaded code to point to the correct locations
3. Handles different types of relocations (text, rodata, bss, function table)

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        direction TB
        N_RelocDesc["Native Relocation Processing"] --> N_Adjust["Adjust Code and Data Pointers"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        C_Reloc["mp_native_relocate()"] --> C_Struct["reloc_info_t"]
    end

    N_RelocDesc -.-> C_Reloc
    N_Adjust -.-> C_Struct
```

Sources: [py/persistentcode.c:95-155](), [tools/mpy_ld.py:98-151]()

### 4.3 Execution

Once loaded, the code can be executed:

1. **Bytecode**: Interpreted by the MicroPython virtual machine
2. **Native code**: Executed directly by the processor

For bytecode, the VM fetches and executes instructions one by one. For native code, MicroPython calls into the compiled function directly.

Sources: [py/vm.c:204-354](), [py/objfun.c:255-354](), [py/nativeglue.c:365]()

## 5. Creating MPY Files

MPY files can be created in several ways:

### 5.1 Using mpy-cross

The `mpy-cross` tool compiles Python source files to MPY files:

```
mpy-cross source.py -o output.mpy
```

Options include:
- `-march=<arch>`: Target architecture for native code
- `-O<level>`: Optimization level (0-3)

Sources: [tools/mpy-tool.py:1-95]()

### 5.2 Using mpy_ld.py

For native modules written in C or other languages, the `mpy_ld.py` tool links object files into an MPY file:

```
python tools/mpy_ld.py -o output.mpy input.o
```

This process involves:
1. Compiling C code to object files
2. Extracting QSTRs from the source
3. Linking object files with the MicroPython runtime
4. Creating the MPY file structure

Sources: [tools/mpy_ld.py:27-65](), [py/dynruntime.mk:1-20]()

## 6. Architecture Support

MPY files with native code are architecture-specific. Supported architectures include:

| Architecture | Feature Value | Description |
|--------------|---------------|-------------|
| NONE         | 0             | Bytecode only (no native code) |
| X86          | 1             | x86 32-bit |
| X64          | 2             | x86 64-bit |
| ARMV6M       | 4             | ARM Cortex-M0/M0+ |
| ARMV7M       | 5             | ARM Cortex-M3 |
| ARMV7EMSP    | 7             | ARM Cortex-M4F (single precision) |
| ARMV7EMDP    | 8             | ARM Cortex-M7 (double precision) |
| XTENSA       | 9             | Xtensa (ESP8266) |
| XTENSAWIN    | 10            | Xtensa Windowed (ESP32) |
| RV32IMC      | 11            | RISC-V 32-bit |

When loading an MPY file with native code, MicroPython checks that the architecture matches the current platform.

Sources: [py/persistentcode.h:88-102](), [tools/mpy_ld.py:40-57](), [py/persistentcode.c:474-484]()

## 7. Persistent Code API

The persistent code API provides functions for loading and saving MPY files:

### 7.1 Loading API

- `mp_raw_code_load`: Load an MPY file from a reader
- `mp_raw_code_load_mem`: Load an MPY file from memory
- `mp_raw_code_load_file`: Load an MPY file from the filesystem

Sources: [py/persistentcode.c:460-527]()

### 7.2 Saving API

- `mp_raw_code_save`: Save a compiled module to an MPY file
- `mp_raw_code_save_file`: Save a compiled module to a file

Sources: [py/persistentcode.c:633-700](), [py/persistentcode.c:710-730]()

## 8. MPY Format Versioning

The MPY format uses versioning to ensure compatibility:

- `MPY_VERSION`: Main version number (currently 6)
- `MPY_SUB_VERSION`: Sub-version for native code ABI (currently 3)

When loading an MPY file:
- For bytecode-only files, only the main version needs to match
- For files with native code, both main version and sub-version must match

This allows updating the native code ABI without changing the bytecode format.

Sources: [py/persistentcode.h:33-38](), [py/persistentcode.c:468-473]()

## 9. Memory Management Considerations

When working with MPY files containing native code, several memory management considerations apply:

### 9.1 Memory-Mapped Files

On systems that support it, MicroPython can memory-map MPY files to reduce RAM usage:

```mermaid
flowchart LR
    subgraph "MemoryMappedMPY"
        file["MPY File\n(Flash/Storage)"]
        bytecode["Bytecode\n(Executed in-place)"]
        qstr["QSTR Table\n(Referenced directly)"]
    end
    
    file --> bytecode
    file --> qstr
```

Sources: [py/persistentcode.c:185-191](), [py/persistentcode.c:250-271](), [py/persistentcode.c:309-312]()

### 9.2 Native Code Tracking

Native code loaded from MPY files must be tracked to prevent garbage collection:

1. **Function data**: The machine code itself
2. **BSS/rodata**: Static data used by Viper functions

MicroPython maintains a list of root pointers to ensure this memory is not reclaimed.

Sources: [py/persistentcode.c:77-87](), [py/persistentcode.c:418-423]()

## 10. Limitations and Considerations

When working with MPY files, be aware of these limitations:

1. **Architecture compatibility**: Native code MPY files are architecture-specific
2. **Version compatibility**: MPY files must match the MicroPython version
3. **Feature differences**: Some features may not be available on all platforms
4. **Memory constraints**: Native code requires more memory than bytecode

Sources: [py/persistentcode.c:468-484](), [docs/develop/natmod.rst:27-65]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/index.rst](docs/library/index.rst)
- [docs/library/lcd160cr.rst](docs/library/lcd160cr.rst)
- [docs/library/machine.ADCWiPy.rst](docs/library/machine.ADCWiPy.rst)
- [docs/library/machine.DAC.rst](docs/library/machine.DAC.rst)
- [docs/library/machine.I2CTarget.rst](docs/library/machine.I2CTarget.rst)
- [docs/library/machine.I2S.rst](docs/library/machine.I2S.rst)
- [docs/library/machine.RTC.rst](docs/library/machine.RTC.rst)
- [docs/library/machine.SD.rst](docs/library/machine.SD.rst)
- [docs/library/machine.Timer.rst](docs/library/machine.Timer.rst)
- [docs/library/machine.TimerWiPy.rst](docs/library/machine.TimerWiPy.rst)
- [docs/library/machine.USBDevice.rst](docs/library/machine.USBDevice.rst)
- [docs/library/machine.WDT.rst](docs/library/machine.WDT.rst)
- [docs/library/machine.rst](docs/library/machine.rst)
- [docs/library/wm8960.rst](docs/library/wm8960.rst)
- [docs/library/zephyr.DiskAccess.rst](docs/library/zephyr.DiskAccess.rst)
- [docs/library/zephyr.FlashArea.rst](docs/library/zephyr.FlashArea.rst)
- [docs/pyboard/general.rst](docs/pyboard/general.rst)
- [docs/pyboard/tutorial/leds.rst](docs/pyboard/tutorial/leds.rst)
- [docs/pyboard/tutorial/repl.rst](docs/pyboard/tutorial/repl.rst)
- [docs/renesas-ra/quickref.rst](docs/renesas-ra/quickref.rst)
- [docs/wipy/general.rst](docs/wipy/general.rst)
- [docs/wipy/quickref.rst](docs/wipy/quickref.rst)
- [docs/wipy/tutorial/repl.rst](docs/wipy/tutorial/repl.rst)
- [extmod/extmod.cmake](extmod/extmod.cmake)
- [extmod/extmod.mk](extmod/extmod.mk)
- [extmod/machine_mem.c](extmod/machine_mem.c)
- [extmod/modmachine.c](extmod/modmachine.c)
- [extmod/modmachine.h](extmod/modmachine.h)
- [ports/alif/machine_mem_backup.c](ports/alif/machine_mem_backup.c)
- [ports/esp32/main/CMakeLists.txt](ports/esp32/main/CMakeLists.txt)
- [ports/mimxrt/machine_rtc.c](ports/mimxrt/machine_rtc.c)
- [ports/pic16bit/main.c](ports/pic16bit/main.c)
- [ports/pic16bit/mpconfigport.h](ports/pic16bit/mpconfigport.h)
- [ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json](ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json)
- [ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json](ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json)
- [ports/unix/coverage_backup.c](ports/unix/coverage_backup.c)
- [ports/unix/modmachine.c](ports/unix/modmachine.c)
- [tests/extmod/machine1.py](tests/extmod/machine1.py)
- [tests/extmod/machine_mem_backup.py](tests/extmod/machine_mem_backup.py)
- [tests/extmod/machine_mem_backup.py.exp](tests/extmod/machine_mem_backup.py.exp)
- [tests/extmod/machine_timer.py](tests/extmod/machine_timer.py)

</details>



The Hardware Abstraction Layer (HAL) in MicroPython provides a consistent interface for accessing hardware peripherals across diverse microcontroller platforms. It bridges the gap between the MicroPython core runtime and the specific hardware implementations for each supported port.

For details on the unified hardware control API, see the [Machine Module](#4.1) page. For architecture and peripherals on specific platforms, see the [STM32 Port](#4.2), [ESP32 Port](#4.3), [RP2 Port](#4.4), and [Other Ports](#4.5) pages.

## Architecture Overview

MicroPython abstracts hardware through a layered architecture [extmod/modmachine.c:30-67](). At the top level, user code interacts with high-level Python modules like `machine` [docs/library/machine.rst:1-12]() and `network` [docs/library/index.rst:108](). These modules delegate requests to low-level HAL functions (`mp_hal_*`), which are implemented per-port in `mphalport.c` and `mphalport.h`.

### HAL Architecture and Code Mapping

```mermaid
graph TD
    subgraph "Python API Space"
        MachineModule["modmachine.c\n(machine module)"]
        NetworkModule["modnetwork.c\n(network module)"]
    end
    
    subgraph "HAL Interface Space"
        HALFuncs["mp_hal_* Functions\n(mphalport.h)"]
    end
    
    subgraph "Port Implementation Space"
        STM32Port["ports/stm32/mphalport.c"]
        ESP32Port["ports/esp32/mphalport.c"]
        RP2Port["ports/rp2/mphalport.c"]
    end
    
    MachineModule --> HALFuncs
    NetworkModule --> HALFuncs
    HALFuncs --> STM32Port
    HALFuncs --> ESP32Port
    HALFuncs --> RP2Port
```

Sources:
- [extmod/modmachine.c:30-67]()
- [docs/library/machine.rst:1-12]()
- [docs/library/index.rst:100-112]()

## HAL Components and Peripherals

The HAL standardizes core operations such as GPIO pin control, microsecond/millisecond delays, tick counters, and standard input/output streaming [extmod/extmod.mk:4-21](). Higher-level drivers (such as ADC, SPI, I2C, UART, and timers) are built using shared extmod components [extmod/extmod.mk:4-21]() or port-specific wrappers [extmod/extmod.cmake:10-24]().

### Hardware Peripherals Mapping

```mermaid
graph LR
    subgraph "Extmod Drivers"
        ADC["machine_adc.c"]
        I2C["machine_i2c.c"]
        SPI["machine_spi.c"]
        UART["machine_uart.c"]
        Timer["machine_timer.c"]
    end
    
    subgraph "Port HAL"
        PortHAL["mphalport.c"]
    end
    
    subgraph "Hardware Silicon"
        MCU["Microcontroller Peripherals"]
    end
    
    ADC --> PortHAL
    I2C --> PortHAL
    SPI --> PortHAL
    UART --> PortHAL
    Timer --> PortHAL
    PortHAL --> MCU
```

Sources:
- [extmod/extmod.mk:4-21]()
- [extmod/extmod.cmake:10-24]()

## Port Overview and Child Pages

MicroPython supports a wide range of hardware ports. Each port configures its features via `mpconfigport.h` [ports/esp32/main/CMakeLists.txt:1-11]() and implements board-specific definitions.

- **[Machine Module](#4.1)** — The machine module interface for hardware control across different ports, exposing memory access (`mem8`, `mem16`, `mem32`, `mem_backup`), clocks, and timers [docs/library/machine.rst:1-122]().
- **[STM32 Port](#4.2)** — Comprehensive coverage of the STM32 port including peripherals, bootloader (`mboot`), and hardware abstraction [docs/library/index.rst:134-143]().
- **[ESP32 Port](#4.3)** — ESP32 port implementation including network stack, FreeRTOS integration, and hardware features [docs/library/index.rst:160-170]().
- **[RP2 Port](#4.4)** — Raspberry Pi RP2040/RP2350 port including PIO support, DMA, and unique features [docs/library/index.rst:187-195]().
- **[Other Ports](#4.5)** — Coverage of additional hardware ports including nRF, MIMXRT, SAMD, Alif, Renesas-RA, Zephyr, ESP8266, QEMU, and Unix [docs/library/index.rst:177-205]().

Sources:
- [docs/library/machine.rst:1-122]()
- [docs/library/index.rst:134-205]()
- [ports/esp32/main/CMakeLists.txt:1-11]()

---

# Page: Machine Module

# Machine Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/index.rst](docs/library/index.rst)
- [docs/library/lcd160cr.rst](docs/library/lcd160cr.rst)
- [docs/library/machine.ADCWiPy.rst](docs/library/machine.ADCWiPy.rst)
- [docs/library/machine.DAC.rst](docs/library/machine.DAC.rst)
- [docs/library/machine.I2C.rst](docs/library/machine.I2C.rst)
- [docs/library/machine.I2CTarget.rst](docs/library/machine.I2CTarget.rst)
- [docs/library/machine.I2S.rst](docs/library/machine.I2S.rst)
- [docs/library/machine.RTC.rst](docs/library/machine.RTC.rst)
- [docs/library/machine.SD.rst](docs/library/machine.SD.rst)
- [docs/library/machine.SPI.rst](docs/library/machine.SPI.rst)
- [docs/library/machine.Timer.rst](docs/library/machine.Timer.rst)
- [docs/library/machine.TimerWiPy.rst](docs/library/machine.TimerWiPy.rst)
- [docs/library/machine.USBDevice.rst](docs/library/machine.USBDevice.rst)
- [docs/library/machine.WDT.rst](docs/library/machine.WDT.rst)
- [docs/library/machine.rst](docs/library/machine.rst)
- [docs/library/pyb.ADC.rst](docs/library/pyb.ADC.rst)
- [docs/library/pyb.Accel.rst](docs/library/pyb.Accel.rst)
- [docs/library/pyb.CAN.rst](docs/library/pyb.CAN.rst)
- [docs/library/pyb.DAC.rst](docs/library/pyb.DAC.rst)
- [docs/library/pyb.ExtInt.rst](docs/library/pyb.ExtInt.rst)
- [docs/library/pyb.I2C.rst](docs/library/pyb.I2C.rst)
- [docs/library/pyb.LCD.rst](docs/library/pyb.LCD.rst)
- [docs/library/pyb.LED.rst](docs/library/pyb.LED.rst)
- [docs/library/pyb.Pin.rst](docs/library/pyb.Pin.rst)
- [docs/library/pyb.RTC.rst](docs/library/pyb.RTC.rst)
- [docs/library/pyb.SPI.rst](docs/library/pyb.SPI.rst)
- [docs/library/pyb.Timer.rst](docs/library/pyb.Timer.rst)
- [docs/library/pyb.UART.rst](docs/library/pyb.UART.rst)
- [docs/library/pyb.USB_HID.rst](docs/library/pyb.USB_HID.rst)
- [docs/library/pyb.USB_VCP.rst](docs/library/pyb.USB_VCP.rst)
- [docs/library/wm8960.rst](docs/library/wm8960.rst)
- [docs/library/zephyr.DiskAccess.rst](docs/library/zephyr.DiskAccess.rst)
- [docs/library/zephyr.FlashArea.rst](docs/library/zephyr.FlashArea.rst)
- [docs/pyboard/general.rst](docs/pyboard/general.rst)
- [docs/pyboard/tutorial/amp_skin.rst](docs/pyboard/tutorial/amp_skin.rst)
- [docs/pyboard/tutorial/lcd_skin.rst](docs/pyboard/tutorial/lcd_skin.rst)
- [docs/pyboard/tutorial/leds.rst](docs/pyboard/tutorial/leds.rst)
- [docs/pyboard/tutorial/repl.rst](docs/pyboard/tutorial/repl.rst)
- [docs/renesas-ra/quickref.rst](docs/renesas-ra/quickref.rst)
- [docs/wipy/general.rst](docs/wipy/general.rst)
- [docs/wipy/quickref.rst](docs/wipy/quickref.rst)
- [docs/wipy/tutorial/repl.rst](docs/wipy/tutorial/repl.rst)
- [extmod/extmod.cmake](extmod/extmod.cmake)
- [extmod/extmod.mk](extmod/extmod.mk)
- [extmod/machine_i2c.c](extmod/machine_i2c.c)
- [extmod/machine_mem.c](extmod/machine_mem.c)
- [extmod/modmachine.c](extmod/modmachine.c)
- [extmod/modmachine.h](extmod/modmachine.h)
- [ports/alif/machine_mem_backup.c](ports/alif/machine_mem_backup.c)
- [ports/esp32/main/CMakeLists.txt](ports/esp32/main/CMakeLists.txt)
- [ports/mimxrt/machine_rtc.c](ports/mimxrt/machine_rtc.c)
- [ports/pic16bit/main.c](ports/pic16bit/main.c)
- [ports/pic16bit/mpconfigport.h](ports/pic16bit/mpconfigport.h)
- [ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json](ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json)
- [ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json](ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json)
- [ports/unix/coverage_backup.c](ports/unix/coverage_backup.c)
- [ports/unix/modmachine.c](ports/unix/modmachine.c)
- [tests/extmod/machine1.py](tests/extmod/machine1.py)
- [tests/extmod/machine_mem_backup.py](tests/extmod/machine_mem_backup.py)
- [tests/extmod/machine_mem_backup.py.exp](tests/extmod/machine_mem_backup.py.exp)
- [tests/extmod/machine_timer.py](tests/extmod/machine_timer.py)

</details>



## Purpose and Scope
The `machine` module is a core component of MicroPython that provides direct hardware access functionality for embedded systems. It offers a hardware abstraction layer (HAL) that exposes low-level interfaces to control physical peripherals while maintaining a consistent API across different platforms and microcontrollers [docs/library/machine.rst:7-12](). 

This page documents the architecture, memory access mechanisms, and peripheral components of the `machine` module in MicroPython, focusing on how it is implemented across ports such as STM32, ESP32, and RP2.

Sources:
- [docs/library/machine.rst:1-12]()
- [extmod/modmachine.c:1-42]()

---

## Architecture Overview

The Machine module follows a layered architecture that enables hardware control while maintaining cross-platform compatibility. Common logic resides in `extmod/modmachine.c` [extmod/modmachine.c:1-267]() and port-specific hooks or implementations are pulled in via configuration [extmod/modmachine.c:63-67]().

### Machine Module Architecture

```mermaid
graph TD
    subgraph "User Code"
        App["Application Code"]
    end
    
    subgraph "MicroPython API Layer"
        Machine["machine Module API\nextmod/modmachine.c"]
        App --> Machine
    end
    
    subgraph "Hardware Abstraction Components"
        Pin["machine.Pin"]
        ADC["machine.ADC"]
        I2C["machine.I2C"]
        SPI["machine.SPI"]
        UART["machine.UART"]
        Timer["machine.Timer"]
        RTC["machine.RTC"]
        PWM["machine.PWM"]
        WDT["machine.WDT"]
        PowerMgmt["Power Management\n(reset, sleep, etc.)"]
        
        Machine --> Pin
        Machine --> ADC
        Machine --> I2C
        Machine --> SPI
        Machine --> UART
        Machine --> Timer
        Machine --> RTC
        Machine --> PWM
        Machine --> WDT
        Machine --> PowerMgmt
    end
    
    subgraph "Port-Specific Implementations"
        ESP32["ESP32 Implementation\nports/esp32/modmachine.c"]
        STM32["STM32 Implementation\nports/stm32/modmachine.c"]
        RP2["RP2 Implementation\nports/rp2/modmachine.c"]
    end
    
    Pin --> ESP32
    Pin --> STM32
    Pin --> RP2
    ADC --> ESP32
    ADC --> STM32
    ADC --> RP2
    I2C --> ESP32 
    I2C --> STM32
    I2C --> RP2
    SPI --> ESP32
    SPI --> STM32
    SPI --> RP2
    UART --> ESP32
    UART --> STM32
    UART --> RP2
    Timer --> ESP32
    Timer --> STM32
    Timer --> RP2
    PowerMgmt --> ESP32
    PowerMgmt --> STM32
    PowerMgmt --> RP2
```

Sources:
- [extmod/modmachine.c:1-267]()
- [ports/esp32/modmachine.c:1-255]()
- [ports/stm32/modmachine.c:1-100]()
- [ports/rp2/modmachine.c:1-100]()

---

## Memory Access

The `machine` module provides direct memory access objects (`mem8`, `mem16`, `mem32`) as well as persistent backup memory management (`mem_backup`) [docs/library/machine.rst:17-88](). These objects allow reading and writing raw memory addresses and peripheral registers [docs/library/machine.rst:31-50]().

- **`mem8`**, **`mem16`**, **`mem32`**: Indexable objects using byte addresses to read/write 8-bit, 16-bit, and 32-bit values respectively [docs/library/machine.rst:17-33](). Defined via `extmod/machine_mem.c` [extmod/machine_mem.c:1-1]().
- **`mem_backup(region=0)`**: Returns a writable `memoryview` over a persistent hardware memory region that survives soft resets and (on battery-backed ports) power-off [docs/library/machine.rst:68-80]().

Sources:
- [docs/library/machine.rst:17-144]()
- [extmod/machine_mem.c:1-100]()
- [extmod/modmachine.c:147-155]()

---

## Core Components

The machine module consists of several key components providing interfaces to hardware peripherals.

### Pin

The `machine.Pin` class provides an interface to GPIO pins, allowing configuration as inputs/outputs, state control, and interrupt handling [ports/esp32/machine_pin.c:1-100]().

### ADC (Analog-to-Digital Converter)

The `machine.ADC` class interfaces with analog-to-digital converters to sample analog voltages [docs/library/machine.rst:1-10](). Features vary by port, supporting attenuation, resolution configuration, and block reads [extmod/modmachine.h:37-65]().

### I2C (Inter-Integrated Circuit)

The `machine.I2C` class provides hardware and software (bit-banging) I2C controller protocols [docs/library/machine.I2C.rst:15-22](). It supports methods like `scan()`, `readfrom()`, `writeto()`, and transactional primitives defined in `extmod/machine_i2c.c` [extmod/machine_i2c.c:187-216]() and `extmod/modmachine.h` [extmod/modmachine.h:147-171]().

### SPI, UART, Timer, RTC, PWM, WDT

These classes encapsulate serial communication, timing, real-time clock functions, pulse-width modulation, and watchdog resets.

Sources:
- [extmod/modmachine.h:33-175]()
- [extmod/machine_i2c.c:1-216]()
- [docs/library/machine.I2C.rst:1-163]()
- [docs/library/machine.Timer.rst:1-112]()
- [docs/library/machine.RTC.rst:1-123]()

---

## Power Management Functions

Power management functions in `extmod/modmachine.c` [extmod/modmachine.c:70-141]() allow control over CPU sleep states, resets, and interrupt masks:
- `machine.reset()` [extmod/modmachine.c:84-87]()
- `machine.soft_reset()` (`mp_sys_exit_obj`) [extmod/modmachine.c:162-162]()
- `machine.lightsleep()` / `machine.deepsleep()` [extmod/modmachine.c:113-122]()
- `machine.disable_irq()` / `machine.enable_irq()` [extmod/modmachine.c:126-140]()

Sources:
- [extmod/modmachine.c:70-184]()

---

# Page: STM32 Port

# STM32 Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pyboard/tutorial/usb_mouse.rst](docs/pyboard/tutorial/usb_mouse.rst)
- [extmod/modbinascii.c](extmod/modbinascii.c)
- [ports/cc3200/mptask.c](ports/cc3200/mptask.c)
- [ports/minimal/uart_core.c](ports/minimal/uart_core.c)
- [ports/pic16bit/board.c](ports/pic16bit/board.c)
- [ports/stm32/Makefile](ports/stm32/Makefile)
- [ports/stm32/adc.c](ports/stm32/adc.c)
- [ports/stm32/adc.h](ports/stm32/adc.h)
- [ports/stm32/boardctrl.c](ports/stm32/boardctrl.c)
- [ports/stm32/boardctrl.h](ports/stm32/boardctrl.h)
- [ports/stm32/boards/NUCLEO_G474RE/mpconfigboard.h](ports/stm32/boards/NUCLEO_G474RE/mpconfigboard.h)
- [ports/stm32/boards/common_isr_ram/common_isr.ld](ports/stm32/boards/common_isr_ram/common_isr.ld)
- [ports/stm32/extint.c](ports/stm32/extint.c)
- [ports/stm32/extint.h](ports/stm32/extint.h)
- [ports/stm32/factoryreset.c](ports/stm32/factoryreset.c)
- [ports/stm32/factoryreset.h](ports/stm32/factoryreset.h)
- [ports/stm32/flash.c](ports/stm32/flash.c)
- [ports/stm32/flash.h](ports/stm32/flash.h)
- [ports/stm32/flashbdev.c](ports/stm32/flashbdev.c)
- [ports/stm32/irq.c](ports/stm32/irq.c)
- [ports/stm32/irq.h](ports/stm32/irq.h)
- [ports/stm32/led.c](ports/stm32/led.c)
- [ports/stm32/machine_adc.c](ports/stm32/machine_adc.c)
- [ports/stm32/machine_uart.c](ports/stm32/machine_uart.c)
- [ports/stm32/main.c](ports/stm32/main.c)
- [ports/stm32/modmachine.c](ports/stm32/modmachine.c)
- [ports/stm32/modmachine.h](ports/stm32/modmachine.h)
- [ports/stm32/modpyb.c](ports/stm32/modpyb.c)
- [ports/stm32/mpbthciport.c](ports/stm32/mpbthciport.c)
- [ports/stm32/mpbthciport.h](ports/stm32/mpbthciport.h)
- [ports/stm32/mpconfigboard_common.h](ports/stm32/mpconfigboard_common.h)
- [ports/stm32/mphalport.c](ports/stm32/mphalport.c)
- [ports/stm32/mphalport.h](ports/stm32/mphalport.h)
- [ports/stm32/mpmetalport.c](ports/stm32/mpmetalport.c)
- [ports/stm32/mpmetalport.h](ports/stm32/mpmetalport.h)
- [ports/stm32/mpnimbleport.c](ports/stm32/mpnimbleport.c)
- [ports/stm32/pendsv.c](ports/stm32/pendsv.c)
- [ports/stm32/pendsv.h](ports/stm32/pendsv.h)
- [ports/stm32/pin.c](ports/stm32/pin.c)
- [ports/stm32/pin_named_pins.c](ports/stm32/pin_named_pins.c)
- [ports/stm32/powerctrl.c](ports/stm32/powerctrl.c)
- [ports/stm32/powerctrl.h](ports/stm32/powerctrl.h)
- [ports/stm32/powerctrlboot.c](ports/stm32/powerctrlboot.c)
- [ports/stm32/pybthread.c](ports/stm32/pybthread.c)
- [ports/stm32/pybthread.h](ports/stm32/pybthread.h)
- [ports/stm32/resethandler.s](ports/stm32/resethandler.s)
- [ports/stm32/resethandler_m0.s](ports/stm32/resethandler_m0.s)
- [ports/stm32/resethandler_m3.s](ports/stm32/resethandler_m3.s)
- [ports/stm32/rfcore.c](ports/stm32/rfcore.c)
- [ports/stm32/rfcore.h](ports/stm32/rfcore.h)
- [ports/stm32/rtc.c](ports/stm32/rtc.c)
- [ports/stm32/sdcard.c](ports/stm32/sdcard.c)
- [ports/stm32/sdcard.h](ports/stm32/sdcard.h)
- [ports/stm32/spibdev.c](ports/stm32/spibdev.c)
- [ports/stm32/stm32_it.c](ports/stm32/stm32_it.c)
- [ports/stm32/storage.c](ports/stm32/storage.c)
- [ports/stm32/storage.h](ports/stm32/storage.h)
- [ports/stm32/system_stm32.c](ports/stm32/system_stm32.c)
- [ports/stm32/systick.c](ports/stm32/systick.c)
- [ports/stm32/systick.h](ports/stm32/systick.h)
- [ports/stm32/timer.c](ports/stm32/timer.c)
- [ports/stm32/timer.h](ports/stm32/timer.h)
- [ports/stm32/uart.c](ports/stm32/uart.c)
- [ports/stm32/uart.h](ports/stm32/uart.h)
- [ports/stm32/usb.c](ports/stm32/usb.c)
- [ports/stm32/usb.h](ports/stm32/usb.h)
- [ports/stm32/usbd_cdc_interface.c](ports/stm32/usbd_cdc_interface.c)
- [ports/stm32/usbd_cdc_interface.h](ports/stm32/usbd_cdc_interface.h)
- [ports/stm32/usbd_conf.c](ports/stm32/usbd_conf.c)
- [ports/stm32/usbd_conf.h](ports/stm32/usbd_conf.h)
- [ports/stm32/usbd_hid_interface.c](ports/stm32/usbd_hid_interface.c)
- [ports/stm32/usbd_hid_interface.h](ports/stm32/usbd_hid_interface.h)
- [ports/stm32/usbd_msc_interface.c](ports/stm32/usbd_msc_interface.c)
- [ports/stm32/usbd_msc_interface.h](ports/stm32/usbd_msc_interface.h)
- [ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid.h](ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid.h)
- [ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid0.h](ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid0.h)
- [ports/stm32/usbdev/class/src/usbd_cdc_msc_hid.c](ports/stm32/usbdev/class/src/usbd_cdc_msc_hid.c)
- [ports/stm32/usbdev/class/src/usbd_msc_scsi.c](ports/stm32/usbdev/class/src/usbd_msc_scsi.c)
- [ports/stm32/usbdev/core/src/usbd_ctlreq.c](ports/stm32/usbdev/core/src/usbd_ctlreq.c)
- [ports/unix/mphalport.h](ports/unix/mphalport.h)
- [ports/unix/unix_mphal.c](ports/unix/unix_mphal.c)
- [ports/windows/windows_mphal.c](ports/windows/windows_mphal.c)

</details>



This page provides a comprehensive high-level overview of the STM32 port in MicroPython, detailing how the runtime interacts with STM32 microcontrollers, peripherals, bootloaders, and board configurations. 

For deep technical dives into specific sub-topics, refer to the child pages:
- For information on DFU, filesystem loading, and packed firmware updates, see [STM32 Bootloader (mboot)](#4.2.1).
- For details on how boards are configured via `mpconfigboard.h`, `pins.csv`, linker scripts, and HAL configurations, see [STM32 Board Definitions](#4.2.2).

Sources: [ports/stm32/main.c:26-102](), [ports/stm32/Makefile:1-40]()

## Architecture Overview

The STM32 port bridges the core MicroPython interpreter with STM32 hardware through peripheral drivers, module wrappers, and system management services built on top of the STMicroelectronics HAL.

```mermaid
graph TD
    subgraph "MicroPython Core"
        pyRuntime["Python Runtime"]
        vmExec["Virtual Machine\nvm.c"]
        gcMem["Garbage Collector\ngc.c"]
    end
    
    subgraph "STM32 Port"
        hal["Hardware Abstraction\nmphalport.c"]
        modules["Module Implementations"]
        drivers["Peripheral Drivers"]
    end
    
    subgraph "Hardware Abstraction Layer"
        stm32Hal["STM32 HAL Library"]
        peripherals["Hardware Peripherals"]
    end
    
    pyRuntime --> vmExec
    vmExec --> gcMem
    pyRuntime --> hal
    hal --> modules
    modules --> drivers
    drivers --> stm32Hal
    stm32Hal --> peripherals
```

Sources: [ports/stm32/main.c:26-102](), [ports/stm32/modmachine.c:1-30]()

## Supported Hardware

The STM32 port supports a wide range of MCU families spanning Cortex-M0, M3, M4, M7, M33, and M55 cores.

| Family | Core | Key Features |
|--------|------|-------------|
| STM32F0 | Cortex-M0 | Basic entry-level MCU |
| STM32F4 | Cortex-M4 | High performance with FPU |
| STM32F7 | Cortex-M7 | High performance with D/I-Cache |
| STM32G0 / G4 | Cortex-M0+ / M4 | Low power and mixed-signal |
| STM32H5 / H7 | Cortex-M33 / M7 | High performance and security |
| STM32L4 / U5 | Cortex-M4 / Cortex-M33 | Ultra-low power |
| STM32N6 | Cortex-M55 | AI acceleration and security |
| STM32WB / WL | Cortex-M4 | Wireless BLE / Sub-GHz |

Sources: [ports/stm32/mphalport.h:7-32](), [ports/stm32/mpconfigboard_common.h:33-72]()

## Bootloader and Boot Process

The boot sequence configures clocks, sets up memory protection, initializes system handlers, and mounts storage filesystems before handing control over to `boot.py`, `main.py`, or the interactive REPL.

```mermaid
sequenceDiagram
    participant Reset as "Reset Vector"
    participant SysInit as "SystemInit"
    participant Main as "stm32_main"
    participant MP as "MicroPython Runtime"
    participant REPL as "Interactive REPL"
    
    Reset->>SysInit: MCU starts execution
    SysInit->>Main: Initialize system clocks and MPU
    Main->>MP: Initialize MicroPython heap and runtime
    Main->>Main: Mount flash/SD card filesystems
    Main->>MP: Execute boot.py and main.py
    alt Application completes
        MP->>REPL: Enter interactive REPL
    end
```

For advanced firmware update mechanisms, DFU modes, and packed updates, see [STM32 Bootloader (mboot)](#4.2.1).

Sources: [ports/stm32/main.c:326-717](), [ports/stm32/powerctrl.c:118-176]()

## Board Definitions

Board-specific parameters—such as microcontroller selection, clock tree values, memory layouts, pinout tables (`pins.csv`), and enabled peripheral features—are managed modularly via the build system. 

For a complete guide on defining custom hardware variants, overriding configuration options in `mpconfigboard.h`, and linking scripts, see [STM32 Board Definitions](#4.2.2).

Sources: [ports/stm32/Makefile:1-40](), [ports/stm32/mpconfigboard_common.h:27-128]()

## Hardware Abstraction and Peripherals

The port exposes native hardware interfaces through the `machine` and `pyb` modules, mapping Python objects directly to underlying STM32 hardware peripherals (GPIO, ADC, UART, SPI, I2C, Timers, and RTC).

```mermaid
graph TB
    subgraph "Python APIs"
        machinePin["machine.Pin"]
        machineUART["machine.UART"]
        machineSPI["machine.SPI"]
    end
    
    subgraph "Port Drivers"
        pinImpl["pin.c"]
        uartImpl["uart.c"]
        spiImpl["spi.c"]
    end
    
    subgraph "STM32 HAL"
        halLib["HAL & LL Drivers"]
    end
    
    machinePin --> pinImpl
    machineUART --> uartImpl
    machineSPI --> spiImpl
    
    pinImpl --> halLib
    uartImpl --> halLib
    spiImpl --> halLib
```

Sources: [ports/stm32/pin.c:1-25](), [ports/stm32/uart.c:148-200](), [ports/stm32/spi.c:70-102]()

---

# Page: STM32 Bootloader (mboot)

# STM32 Bootloader (mboot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ports/stm32/i2cslave.c](ports/stm32/i2cslave.c)
- [ports/stm32/i2cslave.h](ports/stm32/i2cslave.h)
- [ports/stm32/mboot/Makefile](ports/stm32/mboot/Makefile)
- [ports/stm32/mboot/README.md](ports/stm32/mboot/README.md)
- [ports/stm32/mboot/adc.c](ports/stm32/mboot/adc.c)
- [ports/stm32/mboot/dfu.h](ports/stm32/mboot/dfu.h)
- [ports/stm32/mboot/fsload.c](ports/stm32/mboot/fsload.c)
- [ports/stm32/mboot/fwupdate.py](ports/stm32/mboot/fwupdate.py)
- [ports/stm32/mboot/gzstream.h](ports/stm32/mboot/gzstream.h)
- [ports/stm32/mboot/main.c](ports/stm32/mboot/main.c)
- [ports/stm32/mboot/mboot.h](ports/stm32/mboot/mboot.h)
- [ports/stm32/mboot/mphalport.h](ports/stm32/mboot/mphalport.h)
- [ports/stm32/mboot/pack.c](ports/stm32/mboot/pack.c)
- [ports/stm32/mboot/pack.h](ports/stm32/mboot/pack.h)
- [ports/stm32/mboot/stm32_memory_n6.ld](ports/stm32/mboot/stm32_memory_n6.ld)
- [ports/stm32/mboot/stm32_sections.ld](ports/stm32/mboot/stm32_sections.ld)
- [ports/stm32/mboot/ui.c](ports/stm32/mboot/ui.c)
- [ports/stm32/mboot/version.c](ports/stm32/mboot/version.c)
- [ports/stm32/mboot/vfs.h](ports/stm32/mboot/vfs.h)
- [ports/stm32/mboot/vfs_fat.c](ports/stm32/mboot/vfs_fat.c)
- [ports/stm32/mboot/vfs_lfs.c](ports/stm32/mboot/vfs_lfs.c)
- [ports/stm32/mboot/vfs_raw.c](ports/stm32/mboot/vfs_raw.c)

</details>



## Purpose and Scope

`mboot` is a lightweight, custom bootloader designed specifically for MicroPython's STM32 port (supporting families such as STM32F4xx, STM32F7xx, STM32H7xx, and STM32WBxx) [ports/stm32/mboot/README.md:1-10](). It provides a dual-interface firmware update mechanism via USB DFU (Device Firmware Upgrade) and a custom I2C slave protocol, alongside filesystem-based firmware loading (`.dfu.gz`) supporting FAT, LittleFS v1/v2, and raw storage configurations [ports/stm32/mboot/README.md:4-8](). Furthermore, `mboot` supports cryptographic packing, signing, and encryption (`lib/libhydrogen`) for secure firmware delivery [ports/stm32/mboot/Makefile:19-23]().

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/Makefile`, `ports/stm32/mboot/main.c`

---

## Architecture and Boot Sequence

`mboot` occupies the lowest region of flash memory (typically starting at `0x08000000`), protecting itself via linker settings while the main application firmware resides at `APPLICATION_ADDR` (e.g., `0x08008000` or higher) [ports/stm32/mboot/README.md:14-19](). 

The bootloader can be invoked via several paths:
1. **Hardware Reset / Button:** Holding the user button (`MICROPY_HW_USRSW_PIN`) during boot cycles through reset modes and forces entry into `mboot` [ports/stm32/mboot/ui.c:141-196]().
2. **Programmatic Entry:** Running `machine.bootloader()` from MicroPython application code [ports/stm32/mboot/README.md:155-157]() triggers a direct jump by loading `r0` with specific control keys [ports/stm32/mboot/README.md:123-143]().

```mermaid
graph TD
    Reset["Hardware Reset or USR Button"] --> CheckButton["ui.c: usrbtn_state()"]
    App["Application machine.bootloader()"] --> LoadR0["Load r0 with MBOOT_INITIAL_R0_KEY"]
    CheckButton -->|Button Active| MbootEntry["mboot Initialization"]
    LoadR0 --> MbootEntry
    MbootEntry --> InitSys["main.c: systick_init()"]
    InitSys --> InitUSB["usbd_core.h: USB DFU Init"]
    InitSys --> InitI2C["i2cslave.h: I2C Slave Init"]
    InitUSB --> DFUState["dfu_context_t Active"]
    InitI2C --> DFUState
```

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/ui.c`, `ports/stm32/mboot/main.c`, `ports/stm32/mboot/mboot.h`

To enter `mboot` programmatically from application code, the application disables interrupts, configures register `r0` with `0x70ad0000` (optionally bitwise-OR'd with an I2C address or `0x80` to pass data payload elements), loads the Main Stack Pointer (MSP) from `0x08000000`, and branches to the reset vector at `0x08000004` [ports/stm32/mboot/README.md:123-143]().

Sources: `ports/stm32/mboot/README.md`, `ports/stm32/mboot/mboot.h`

---

## USB DFU and I2C Protocols

`mboot` implements a standard-compliant USB DFU protocol stack alongside a custom master-slave I2C interface [ports/stm32/mboot/README.md:4-7](). 

* **USB DFU:** Managed via `dfu_context_t` defined in `ports/stm32/mboot/dfu.h`. It processes control requests such as `DFU_DNLOAD`, `DFU_UPLOAD`, `DFU_GETSTATUS`, and vendor-specific commands like `DFU_CMD_DNLOAD_SET_ADDRESS` and `DFU_CMD_DNLOAD_ERASE` [ports/stm32/mboot/dfu.h:51-83]().
* **I2C Slave:** Handled by `i2c_slave_irq_handler` in `ports/stm32/i2cslave.c`, which decodes incoming master write/read transactions, manages address matching (`I2C_ISR_ADDR`), and drives low-level data transfers (`TXDR`/`RXDR`) [ports/stm32/i2cslave.c:89-120]().

```mermaid
graph TD
    Incoming["Incoming Interface Request"] -->|USB Endpoint Control| DFUReq["dfu.h: DFU Class Requests"]
    Incoming -->|I2C Bus Interrupt| I2CReq["i2cslave.c: i2c_slave_irq_handler"]
    
    DFUReq --> DFUState["dfu_context (dfu_context_t)"]
    I2CReq --> DFUState
    
    DFUState -->|DFU_DNLOAD| FlashWrite["flash.c / hw_write()"]
    DFUState -->|DFU_DNLOAD_ERASE| FlashErase["flash.c / hw_page_erase()"]
    DFUState -->|DFU_UPLOAD| FlashRead["hw_read()"]
```

Sources: `ports/stm32/mboot/dfu.h`, `ports/stm32/i2cslave.c`, `ports/stm32/mboot/main.c`

---

## Filesystem Firmware Loading (`fsload`)

When `MBOOT_FSLOAD` is enabled, `mboot` can scan attached filesystems (FAT, LittleFS v1, LittleFS v2, or raw sectors) for update firmware files (typically `.dfu.gz`) [ports/stm32/mboot/README.md:69-80]().

The firmware loading pipeline executes a two-pass validation and programming sequence implemented in `fsload.c` [ports/stm32/mboot/fsload.c:198-207]().

```mermaid
graph TD
    StartFS["fsload_validate_and_program_file()"] --> OpenPass["Open Firmware Stream (Pass 0 & 1)"]
    OpenPass --> InitStream["input_stream_init()"]
    InitStream --> DecompGZ["gz_stream_init_from_stream()"]
    DecompGZ --> ParseDFU["fsload_program_file()"]
    
    ParseDFU --> CheckHeader["Validate DfuSe Header & CRC32"]
    CheckHeader --> ElementLoop["Parse DFU Target & Elements"]
    
    ElementLoop -->|Pass 0: write_to_flash = false| VerifyOnly["Verify CRC and Structure"]
    ElementLoop -->|Pass 1: write_to_flash = true| EraseAndProgram["do_page_erase() & do_write()"]
    
    VerifyOnly --> Complete["Pass Finished Successfully"]
    EraseAndProgram --> Complete
```

Sources: `ports/stm32/mboot/fsload.c`, `ports/stm32/mboot/mboot.h`, `ports/stm32/mboot/README.md`

### Element Data Structures in RAM
Additional configuration or payload data can be passed to `mboot` from application code or filesystem scripts via a RAM data region located right after the bootloader stack (`ELEM_DATA_START`) [ports/stm32/mboot/mboot.h:35-37](). Data in this region consists of sequential type-length-value elements [ports/stm32/mboot/README.md:144-154]():

* `ELEM_TYPE_END` (`1`): Terminates the element sequence [ports/stm32/mboot/mboot.h:176]().
* `ELEM_TYPE_MOUNT` (`2`): Specifies filesystem mount configurations (`ELEM_MOUNT_FAT`, `ELEM_MOUNT_LFS1`, `ELEM_MOUNT_LFS2`, `ELEM_MOUNT_RAW`) [ports/stm32/mboot/mboot.h:177-187]().
* `ELEM_TYPE_FSLOAD` (`3`): Triggers filesystem load operations [ports/stm32/mboot/mboot.h:178]().
* `ELEM_TYPE_STATUS` (`4`): Conveys status updates [ports/stm32/mboot/mboot.h:179]().

Sources: `ports/stm32/mboot/mboot.h`, `ports/stm32/mboot/README.md`

---

## Packed Firmware Updates and Security

When `MBOOT_ENABLE_PACKING` is set to `1`, `mboot` incorporates cryptographic verification using `libhydrogen` (`lib/libhydrogen/hydrogen.c`) [ports/stm32/mboot/Makefile:163-167](). 

* **Signature Verification:** The function `mboot_pack_handle_full_sig()` computes a cryptographic signature state over incoming memory blocks using `hydro_sign_init()` and `hydro_sign_update()` [ports/stm32/mboot/pack.c:141-160]().
* **Final Verification:** `hydro_sign_final_verify()` validates the full firmware block against the embedded public key (`mboot_pack_sign_public_key`) [ports/stm32/mboot/pack.c:164](). If verification fails, `dfu_context.status` is set to `DFU_STATUS_ERROR_VERIFY` and error code `MBOOT_ERROR_STR_INVALID_SIG_IDX` is raised [ports/stm32/mboot/pack.c:166-168]().
* **Delayed Flash Commit:** To prevent half-flashed corrupted states, the starting bytes of firmware (`firmware_head`) are cached in RAM and only committed to `APPLICATION_ADDR` via `hw_write()` after the entire signature check passes successfully [ports/stm32/mboot/pack.c:70-75, 173-177]().

Sources: `ports/stm32/mboot/pack.c`, `ports/stm32/mboot/Makefile`, `ports/stm32/mboot/dfu.h`

---

## User Interface and State Management

`mboot` features a built-in UI layer (`ui.c`) that controls board LEDs and interprets user button presses during system startup [ports/stm32/mboot/ui.c:30-196](). 

State transitions during DFU operations or filesystem loading invoke `mboot_state_change()` (defaulting to `mboot_state_change_default()`), which updates LED flash patterns (such as `LED0_STATE_SLOW_FLASH` during `MBOOT_STATE_DFU_START`) [ports/stm32/mboot/ui.c:203-208]() to provide visual feedback to the user [ports/stm32/mboot/mboot.h:120-140]().

Sources: `ports/stm32/mboot/ui.c`, `ports/stm32/mboot/mboot.h`

---

# Page: STM32 Board Definitions

# STM32 Board Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/ninaw10/machine_pin_nina.c](drivers/ninaw10/machine_pin_nina.c)
- [ports/esp32/boards/ARDUINO_NANO_ESP32/pins.csv](ports/esp32/boards/ARDUINO_NANO_ESP32/pins.csv)
- [ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py](ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py)
- [ports/esp32/boards/LOLIN_S2_PICO/manifest.py](ports/esp32/boards/LOLIN_S2_PICO/manifest.py)
- [ports/esp32/boards/manifest.py](ports/esp32/boards/manifest.py)
- [ports/esp8266/boards/manifest.py](ports/esp8266/boards/manifest.py)
- [ports/esp8266/hspi.h](ports/esp8266/hspi.h)
- [ports/mimxrt/boards/manifest.py](ports/mimxrt/boards/manifest.py)
- [ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/pins.csv](ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/pins.csv)
- [ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py](ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py)
- [ports/renesas-ra/boards/manifest.py](ports/renesas-ra/boards/manifest.py)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/board.json](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/board.json)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/manifest.py](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/manifest.py)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.cmake](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.cmake)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.h](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/mpconfigboard.h)
- [ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/pins.csv](ports/rp2/boards/ARDUINO_NANO_RP2040_CONNECT/pins.csv)
- [ports/rp2/boards/manifest.py](ports/rp2/boards/manifest.py)
- [ports/stm32/README.md](ports/stm32/README.md)
- [ports/stm32/boards/ARDUINO_GIGA/bdev.c](ports/stm32/boards/ARDUINO_GIGA/bdev.c)
- [ports/stm32/boards/ARDUINO_GIGA/board.json](ports/stm32/boards/ARDUINO_GIGA/board.json)
- [ports/stm32/boards/ARDUINO_GIGA/board_init.c](ports/stm32/boards/ARDUINO_GIGA/board_init.c)
- [ports/stm32/boards/ARDUINO_GIGA/deploy.md](ports/stm32/boards/ARDUINO_GIGA/deploy.md)
- [ports/stm32/boards/ARDUINO_GIGA/manifest.py](ports/stm32/boards/ARDUINO_GIGA/manifest.py)
- [ports/stm32/boards/ARDUINO_GIGA/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_GIGA/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.h](ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.mk](ports/stm32/boards/ARDUINO_GIGA/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_GIGA/pins.csv](ports/stm32/boards/ARDUINO_GIGA/pins.csv)
- [ports/stm32/boards/ARDUINO_GIGA/stm32h747.ld](ports/stm32/boards/ARDUINO_GIGA/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_GIGA/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_GIGA/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/bdev.c](ports/stm32/boards/ARDUINO_NICLA_VISION/bdev.c)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/board.json](ports/stm32/boards/ARDUINO_NICLA_VISION/board.json)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/board_init.c](ports/stm32/boards/ARDUINO_NICLA_VISION/board_init.c)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/deploy.md](ports/stm32/boards/ARDUINO_NICLA_VISION/deploy.md)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/manifest.py](ports/stm32/boards/ARDUINO_NICLA_VISION/manifest.py)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_NICLA_VISION/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.h](ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.mk](ports/stm32/boards/ARDUINO_NICLA_VISION/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv](ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h747.ld](ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_NICLA_VISION/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/ARDUINO_OPTA/mpconfigboard.h](ports/stm32/boards/ARDUINO_OPTA/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/bdev.c](ports/stm32/boards/ARDUINO_PORTENTA_H7/bdev.c)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/board.json](ports/stm32/boards/ARDUINO_PORTENTA_H7/board.json)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/deploy.md](ports/stm32/boards/ARDUINO_PORTENTA_H7/deploy.md)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/manifest.py](ports/stm32/boards/ARDUINO_PORTENTA_H7/manifest.py)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mbedtls_config_board.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/mbedtls_config_board.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.mk](ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.mk)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv](ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h747.ld](ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h747.ld)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h7xx_hal_conf.h](ports/stm32/boards/ARDUINO_PORTENTA_H7/stm32h7xx_hal_conf.h)
- [ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.h](ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.h)
- [ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.mk](ports/stm32/boards/B_L072Z_LRWAN1/mpconfigboard.mk)
- [ports/stm32/boards/B_L072Z_LRWAN1/pins.csv](ports/stm32/boards/B_L072Z_LRWAN1/pins.csv)
- [ports/stm32/boards/B_L072Z_LRWAN1/stm32l0xx_hal_conf.h](ports/stm32/boards/B_L072Z_LRWAN1/stm32l0xx_hal_conf.h)
- [ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.h](ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.h)
- [ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.mk](ports/stm32/boards/ESPRUINO_PICO/mpconfigboard.mk)
- [ports/stm32/boards/LEGO_HUB_NO6/appupdate.py](ports/stm32/boards/LEGO_HUB_NO6/appupdate.py)
- [ports/stm32/boards/LEGO_HUB_NO6/bdev.c](ports/stm32/boards/LEGO_HUB_NO6/bdev.c)
- [ports/stm32/boards/LEGO_HUB_NO6/bluetooth_init_cc2564C_1.5.c](ports/stm32/boards/LEGO_HUB_NO6/bluetooth_init_cc2564C_1.5.c)
- [ports/stm32/boards/LEGO_HUB_NO6/board_init.c](ports/stm32/boards/LEGO_HUB_NO6/board_init.c)
- [ports/stm32/boards/LEGO_HUB_NO6/cc2564.c](ports/stm32/boards/LEGO_HUB_NO6/cc2564.c)
- [ports/stm32/boards/LEGO_HUB_NO6/hub_display.c](ports/stm32/boards/LEGO_HUB_NO6/hub_display.c)
- [ports/stm32/boards/LEGO_HUB_NO6/hub_display.h](ports/stm32/boards/LEGO_HUB_NO6/hub_display.h)
- [ports/stm32/boards/LEGO_HUB_NO6/manifest.py](ports/stm32/boards/LEGO_HUB_NO6/manifest.py)
- [ports/stm32/boards/LEGO_HUB_NO6/mboot_memory.ld](ports/stm32/boards/LEGO_HUB_NO6/mboot_memory.ld)
- [ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.h](ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.h)
- [ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.mk](ports/stm32/boards/LEGO_HUB_NO6/mpconfigboard.mk)
- [ports/stm32/boards/LEGO_HUB_NO6/pins.csv](ports/stm32/boards/LEGO_HUB_NO6/pins.csv)
- [ports/stm32/boards/LEGO_HUB_NO6/spiflash.c](ports/stm32/boards/LEGO_HUB_NO6/spiflash.c)
- [ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.h](ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.mk](ports/stm32/boards/NUCLEO_F091RC/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.h](ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.mk](ports/stm32/boards/NUCLEO_G0B1RE/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_G0B1RE/pins.csv](ports/stm32/boards/NUCLEO_G0B1RE/pins.csv)
- [ports/stm32/boards/NUCLEO_G0B1RE/stm32g0xx_hal_conf.h](ports/stm32/boards/NUCLEO_G0B1RE/stm32g0xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.h](ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.mk](ports/stm32/boards/NUCLEO_L073RZ/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_L073RZ/pins.csv](ports/stm32/boards/NUCLEO_L073RZ/pins.csv)
- [ports/stm32/boards/NUCLEO_L073RZ/stm32l0xx_hal_conf.h](ports/stm32/boards/NUCLEO_L073RZ/stm32l0xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.h](ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.mk](ports/stm32/boards/NUCLEO_L432KC/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_L432KC/pins.csv](ports/stm32/boards/NUCLEO_L432KC/pins.csv)
- [ports/stm32/boards/NUCLEO_L432KC/stm32l4xx_hal_conf.h](ports/stm32/boards/NUCLEO_L432KC/stm32l4xx_hal_conf.h)
- [ports/stm32/boards/NUCLEO_WB55/mboot_keys.h](ports/stm32/boards/NUCLEO_WB55/mboot_keys.h)
- [ports/stm32/boards/NUCLEO_WB55/mpconfigboard.h](ports/stm32/boards/NUCLEO_WB55/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_WB55/mpconfigboard.mk](ports/stm32/boards/NUCLEO_WB55/mpconfigboard.mk)
- [ports/stm32/boards/NUCLEO_WB55/pins.csv](ports/stm32/boards/NUCLEO_WB55/pins.csv)
- [ports/stm32/boards/NUCLEO_WB55/stm32wbxx_hal_conf.h](ports/stm32/boards/NUCLEO_WB55/stm32wbxx_hal_conf.h)
- [ports/stm32/boards/PYBD_SF2/bdev.c](ports/stm32/boards/PYBD_SF2/bdev.c)
- [ports/stm32/boards/PYBD_SF2/board_init.c](ports/stm32/boards/PYBD_SF2/board_init.c)
- [ports/stm32/boards/PYBD_SF2/f722_qspi.ld](ports/stm32/boards/PYBD_SF2/f722_qspi.ld)
- [ports/stm32/boards/PYBD_SF2/manifest.py](ports/stm32/boards/PYBD_SF2/manifest.py)
- [ports/stm32/boards/PYBD_SF2/mpconfigboard.h](ports/stm32/boards/PYBD_SF2/mpconfigboard.h)
- [ports/stm32/boards/PYBD_SF2/mpconfigboard.mk](ports/stm32/boards/PYBD_SF2/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF3/mpconfigboard.mk](ports/stm32/boards/PYBD_SF3/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF6/board_init.c](ports/stm32/boards/PYBD_SF6/board_init.c)
- [ports/stm32/boards/PYBD_SF6/f767.ld](ports/stm32/boards/PYBD_SF6/f767.ld)
- [ports/stm32/boards/PYBD_SF6/mpconfigboard.h](ports/stm32/boards/PYBD_SF6/mpconfigboard.h)
- [ports/stm32/boards/PYBD_SF6/mpconfigboard.mk](ports/stm32/boards/PYBD_SF6/mpconfigboard.mk)
- [ports/stm32/boards/STM32F769DISC/f769_qspi.ld](ports/stm32/boards/STM32F769DISC/f769_qspi.ld)
- [ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.h](ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.h)
- [ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.mk](ports/stm32/boards/USBDONGLE_WB55/mpconfigboard.mk)
- [ports/stm32/boards/USBDONGLE_WB55/pins.csv](ports/stm32/boards/USBDONGLE_WB55/pins.csv)
- [ports/stm32/boards/USBDONGLE_WB55/stm32wbxx_hal_conf.h](ports/stm32/boards/USBDONGLE_WB55/stm32wbxx_hal_conf.h)
- [ports/stm32/boards/common_basic.ld](ports/stm32/boards/common_basic.ld)
- [ports/stm32/boards/common_bl.ld](ports/stm32/boards/common_bl.ld)
- [ports/stm32/boards/common_blifs.ld](ports/stm32/boards/common_blifs.ld)
- [ports/stm32/boards/common_extratext_data_in_flash.ld](ports/stm32/boards/common_extratext_data_in_flash.ld)
- [ports/stm32/boards/common_ifs.ld](ports/stm32/boards/common_ifs.ld)
- [ports/stm32/boards/manifest.py](ports/stm32/boards/manifest.py)
- [ports/stm32/boards/manifest_pyboard.py](ports/stm32/boards/manifest_pyboard.py)
- [ports/stm32/boards/stm32f0xx_hal_conf_base.h](ports/stm32/boards/stm32f0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32f4xx_hal_conf_base.h](ports/stm32/boards/stm32f4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32f7xx_hal_conf_base.h](ports/stm32/boards/stm32f7xx_hal_conf_base.h)
- [ports/stm32/boards/stm32g0b1_af.csv](ports/stm32/boards/stm32g0b1_af.csv)
- [ports/stm32/boards/stm32g0b1xe.ld](ports/stm32/boards/stm32g0b1xe.ld)
- [ports/stm32/boards/stm32g0xx_hal_conf_base.h](ports/stm32/boards/stm32g0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32g4xx_hal_conf_base.h](ports/stm32/boards/stm32g4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32h573_af.csv](ports/stm32/boards/stm32h573_af.csv)
- [ports/stm32/boards/stm32h573xi.ld](ports/stm32/boards/stm32h573xi.ld)
- [ports/stm32/boards/stm32h5xx_hal_conf_base.h](ports/stm32/boards/stm32h5xx_hal_conf_base.h)
- [ports/stm32/boards/stm32h7xx_hal_conf_base.h](ports/stm32/boards/stm32h7xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l0xx_hal_conf_base.h](ports/stm32/boards/stm32l0xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l1xx_hal_conf_base.h](ports/stm32/boards/stm32l1xx_hal_conf_base.h)
- [ports/stm32/boards/stm32l4xx_hal_conf_base.h](ports/stm32/boards/stm32l4xx_hal_conf_base.h)
- [ports/stm32/boards/stm32u5xx_hal_conf_base.h](ports/stm32/boards/stm32u5xx_hal_conf_base.h)
- [ports/stm32/boards/stm32wb55xg.ld](ports/stm32/boards/stm32wb55xg.ld)
- [ports/stm32/boards/stm32wbxx_hal_conf_base.h](ports/stm32/boards/stm32wbxx_hal_conf_base.h)
- [ports/stm32/mboot/stm32_memory.ld](ports/stm32/mboot/stm32_memory.ld)
- [ports/stm32/ulpi.c](ports/stm32/ulpi.c)
- [ports/stm32/ulpi.h](ports/stm32/ulpi.h)

</details>



The STM32 port in MicroPython supports a wide array of target development boards and custom hardware. To accommodate diverse clock configurations, memory architectures, pinout maps, and peripheral feature sets, each supported board is encapsulated in its own subdirectory under `ports/stm32/boards/`. 

This section covers the core files that constitute an STM32 board definition: `mpconfigboard.h`, `mpconfigboard.mk`, `pins.csv`, board-specific linker scripts (`*.ld`), and hardware abstraction layer (HAL) configurations.

---

## 1. Board Directory Structure

Each board definition resides in a dedicated directory named after the board (e.g., `ARDUINO_PORTENTA_H7`, `PYBD_SF2`, `LEGO_HUB_NO6`). The build system locates these directories when passed the `BOARD=<BOARD_NAME>` argument during compilation.

A typical board directory contains:
*   `mpconfigboard.h`: Preprocessor definitions for board features, clock trees, and peripheral mappings.
*   `mpconfigboard.mk`: Make variables specifying MCU series, build flags, and linker script selection.
*   `pins.csv`: A comma-separated mapping of physical package pins to MicroPython pin objects and alternate functions.
*   Linker script(s) (`*.ld`): Memory layout definitions mapping flash regions, RAM segments, and external memories.
*   Optional source files (`board_init.c`, `manifest.py`): Early startup hooks and frozen package manifests.

```mermaid
graph TD
    sub-dir[""ports/stm32/boards/<BOARD_NAME>/""]
    mp_h[""mpconfigboard.h""] -->|"Defines features & clocks"| build_sys[""MicroPython Build System""]
    mp_mk[""mpconfigboard.mk""] -->|"Sets MCU & linker flags"| build_sys
    pins_csv[""pins.csv""] -->|"Generates pin table"| build_sys
    ld_script[""*.ld""] -->|"Defines memory regions"| linker[""GNU Linker (arm-none-eabi-ld)""]
    
    Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:1-160](), [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:1-55]()
```

---

## 2. Board Configuration (`mpconfigboard.h` and `mpconfigboard.mk`)

### Compile-Time Options (`mpconfigboard.h`)
The `mpconfigboard.h` header file acts as the primary configuration nexus for the board. It defines hardware capabilities, peripheral defaults, USB attributes, and clock multipliers.

For instance, the Arduino Portenta H7 configures its MCU name, storage options, and PLL clock settings via preprocessor macros:
*   `MICROPY_HW_BOARD_NAME` and `MICROPY_HW_MCU_NAME` identify the target [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:7-8]().
*   Enabling subsystems like USB, RTC, RNG, ADC, and DAC [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:17-21]().
*   Clock tree multipliers (`MICROPY_HW_CLK_PLLM`, `MICROPY_HW_CLK_PLLN`, etc.) configuring internal Phase-Locked Loops [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:60-88]().

Similarly, `PYBD_SF2` configures dual SPI flash chips and peripheral pins [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:75-109]().

### Build Variables (`mpconfigboard.mk`)
The `mpconfigboard.mk` file configures Makefile-level properties, such as the target STM32 series (`MCU_SERIES`), transport protocols, and floating-point unit (FPU) configurations.

Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/mpconfigboard.h:1-160](), [ports/stm32/boards/PYBD_SF2/mpconfigboard.h:1-163]()

---

## 3. Pin Definitions (`pins.csv`)

The `pins.csv` file defines the hardware pin mapping exposed to the Python environment via the `machine.Pin` class. Each row maps a physical pin name to its corresponding port, pin number, alternate functions, and channel capabilities (such as ADC or DAC).

When building the port, MicroPython's build scripts parse `pins.csv` to automatically generate C structures defining `pyb_pin_obj_t` instances and associated alternate function mappings.

Sources: [ports/stm32/boards/ARDUINO_PORTENTA_H7/pins.csv](), [ports/stm32/boards/ARDUINO_NICLA_VISION/pins.csv]()

---

## 4. Linker Scripts (`*.ld`)

Linker scripts define the memory map of the target MCU, directing the GNU linker on how to allocate sections (`.text`, `.data`, `.bss`, `.isr_vector`) across internal Flash, internal SRAM, and external memory spaces (such as QSPI or external SDRAM).

For example, the `PYBD_SF2` QSPI linker script (`f722_qspi.ld`) divides memory into internal application flash, external QSPI flash, QSPI ROMFS, and RAM [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:19-26]():

```c
MEMORY
{
    FLASH (rx)      : ORIGIN = 0x08000000, LENGTH = 512K
    FLASH_APP (rx)  : ORIGIN = 0x08008000, LENGTH = 480K    /* sectors 2-7 */
    FLASH_EXT (rx)  : ORIGIN = 0x90000000, LENGTH = 1024K   /* external QSPI */
    FLASH_ROMFS (rx): ORIGIN = 0x90100000, LENGTH = 1024K   /* external QSPI */
    RAM (rwx)       : ORIGIN = 0x20000000, LENGTH = 256K    /* DTCM+SRAM1+SRAM2 */
}
```

Specialised output sections can be targeted to external Flash via the script [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:48-63]():
```ld
SECTIONS
{
    .text_ext :
    {
        . = ALIGN(4);
        *py/asmthumb.o(.text* .rodata*)
        *lib/mbedtls/*(.text* .rodata*)
        . = ALIGN(4);
    } >FLASH_EXT
}
```

```mermaid
graph TD
    sub-id[""f722_qspi.ld Memory Regions""]
    vector["".isr_vector & .text""] -->|"Placed in"| flash_app[""FLASH_APP (0x08008000)""]
    emitters[""asmthumb.o / mbedtls""] -->|"Placed in"| flash_ext[""FLASH_EXT (0x90000000)""]
    romfs[""Filesystem Data""] -->|"Placed in"| flash_romfs[""FLASH_ROMFS (0x90100000)""]
    variables["".data, .bss, .heap, .stack""] -->|"Placed in"| ram[""RAM (0x20000000)""]

    Sources: [ports/stm32/boards/PYBD_SF2/f722_qspi.ld:1-65]()
```

---

## 5. Hardware Abstraction Layer (HAL) Configurations

STM32 boards rely on ST's Hardware Abstraction Layer (HAL). MicroPython provides baseline configuration headers per MCU series (e.g., `stm32h7xx_hal_conf_base.h`) which enable specific HAL modules (ADC, DAC, DMA, GPIO, RCC, SPI, UART) and define timeout and oscillator defaults.

For instance, `stm32h7xx_hal_conf_base.h` explicitly enables required peripheral modules and sets up internal oscillator values [ports/stm32/boards/stm32h7xx_hal_conf_base.h:29-59]():

```c
#define HAL_ADC_MODULE_ENABLED
#define HAL_CORTEX_MODULE_ENABLED
#define HAL_DMA_MODULE_ENABLED
#define HAL_GPIO_MODULE_ENABLED
#define HAL_SPI_MODULE_ENABLED
#define HAL_UART_MODULE_ENABLED

#define CSI_VALUE (4000000)
#define HSI_VALUE (64000000)
```

Board definitions can override or extend these configurations to fine-tune interrupt priorities, ticker configurations, and low-power behavior.

Sources: [ports/stm32/boards/stm32h7xx_hal_conf_base.h:1-113]()

---

# Page: ESP32 Port

# ESP32 Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/esp32.rst](docs/library/esp32.rst)
- [docs/library/espnow.rst](docs/library/espnow.rst)
- [docs/library/network.PPP.rst](docs/library/network.PPP.rst)
- [extmod/network_ppp_lwip.c](extmod/network_ppp_lwip.c)
- [ports/cc3200/mpconfigport.h](ports/cc3200/mpconfigport.h)
- [ports/esp32/CMakeLists.txt](ports/esp32/CMakeLists.txt)
- [ports/esp32/README.md](ports/esp32/README.md)
- [ports/esp32/boards/make-pins.py](ports/esp32/boards/make-pins.py)
- [ports/esp32/boards/sdkconfig.base](ports/esp32/boards/sdkconfig.base)
- [ports/esp32/esp32_common.cmake](ports/esp32/esp32_common.cmake)
- [ports/esp32/esp32_ldo.c](ports/esp32/esp32_ldo.c)
- [ports/esp32/esp32_nvs.c](ports/esp32/esp32_nvs.c)
- [ports/esp32/esp32_partition.c](ports/esp32/esp32_partition.c)
- [ports/esp32/esp32_rmt.c](ports/esp32/esp32_rmt.c)
- [ports/esp32/esp32_ulp.c](ports/esp32/esp32_ulp.c)
- [ports/esp32/fatfs_port.c](ports/esp32/fatfs_port.c)
- [ports/esp32/lockfiles/dependencies.lock.esp32](ports/esp32/lockfiles/dependencies.lock.esp32)
- [ports/esp32/lockfiles/dependencies.lock.esp32c2](ports/esp32/lockfiles/dependencies.lock.esp32c2)
- [ports/esp32/lockfiles/dependencies.lock.esp32c3](ports/esp32/lockfiles/dependencies.lock.esp32c3)
- [ports/esp32/lockfiles/dependencies.lock.esp32c5](ports/esp32/lockfiles/dependencies.lock.esp32c5)
- [ports/esp32/lockfiles/dependencies.lock.esp32c6](ports/esp32/lockfiles/dependencies.lock.esp32c6)
- [ports/esp32/lockfiles/dependencies.lock.esp32h2](ports/esp32/lockfiles/dependencies.lock.esp32h2)
- [ports/esp32/lockfiles/dependencies.lock.esp32p4](ports/esp32/lockfiles/dependencies.lock.esp32p4)
- [ports/esp32/lockfiles/dependencies.lock.esp32s2](ports/esp32/lockfiles/dependencies.lock.esp32s2)
- [ports/esp32/lockfiles/dependencies.lock.esp32s3](ports/esp32/lockfiles/dependencies.lock.esp32s3)
- [ports/esp32/lwip_patch.c](ports/esp32/lwip_patch.c)
- [ports/esp32/machine_adc.c](ports/esp32/machine_adc.c)
- [ports/esp32/machine_bitstream.c](ports/esp32/machine_bitstream.c)
- [ports/esp32/machine_hw_spi.c](ports/esp32/machine_hw_spi.c)
- [ports/esp32/machine_i2c.c](ports/esp32/machine_i2c.c)
- [ports/esp32/machine_mem_backup.c](ports/esp32/machine_mem_backup.c)
- [ports/esp32/machine_pin.c](ports/esp32/machine_pin.c)
- [ports/esp32/machine_pin.h](ports/esp32/machine_pin.h)
- [ports/esp32/machine_rtc.c](ports/esp32/machine_rtc.c)
- [ports/esp32/machine_rtc.h](ports/esp32/machine_rtc.h)
- [ports/esp32/machine_timer.c](ports/esp32/machine_timer.c)
- [ports/esp32/machine_timer.h](ports/esp32/machine_timer.h)
- [ports/esp32/machine_uart.c](ports/esp32/machine_uart.c)
- [ports/esp32/main.c](ports/esp32/main.c)
- [ports/esp32/main/idf_component.yml](ports/esp32/main/idf_component.yml)
- [ports/esp32/modesp.c](ports/esp32/modesp.c)
- [ports/esp32/modesp32.c](ports/esp32/modesp32.c)
- [ports/esp32/modesp32.h](ports/esp32/modesp32.h)
- [ports/esp32/modespnow.c](ports/esp32/modespnow.c)
- [ports/esp32/modmachine.c](ports/esp32/modmachine.c)
- [ports/esp32/modmachine.h](ports/esp32/modmachine.h)
- [ports/esp32/modnetwork.h](ports/esp32/modnetwork.h)
- [ports/esp32/modnetwork_globals.h](ports/esp32/modnetwork_globals.h)
- [ports/esp32/mpconfigport.h](ports/esp32/mpconfigport.h)
- [ports/esp32/mphalport.c](ports/esp32/mphalport.c)
- [ports/esp32/mphalport.h](ports/esp32/mphalport.h)
- [ports/esp32/network_common.c](ports/esp32/network_common.c)
- [ports/esp32/network_lan.c](ports/esp32/network_lan.c)
- [ports/esp32/network_ppp.c](ports/esp32/network_ppp.c)
- [ports/esp32/network_wlan.c](ports/esp32/network_wlan.c)
- [ports/esp32/panichandler.c](ports/esp32/panichandler.c)
- [ports/esp32/partitions-4MiB-romfs.csv](ports/esp32/partitions-4MiB-romfs.csv)
- [ports/esp32/uart.c](ports/esp32/uart.c)
- [ports/esp32/uart.h](ports/esp32/uart.h)
- [ports/esp32/usb.c](ports/esp32/usb.c)
- [ports/esp32/usb.h](ports/esp32/usb.h)
- [ports/esp32/usb_serial_jtag.c](ports/esp32/usb_serial_jtag.c)
- [ports/esp32/usb_serial_jtag.h](ports/esp32/usb_serial_jtag.h)
- [ports/esp8266/machine_bitstream.c](ports/esp8266/machine_bitstream.c)
- [ports/esp8266/modespnow.c](ports/esp8266/modespnow.c)
- [ports/esp8266/modnetwork.h](ports/esp8266/modnetwork.h)
- [ports/esp8266/modnetwork_globals.h](ports/esp8266/modnetwork_globals.h)
- [ports/esp8266/mpconfigport.h](ports/esp8266/mpconfigport.h)
- [ports/esp8266/network_wlan.c](ports/esp8266/network_wlan.c)
- [ports/renesas-ra/mpconfigport.h](ports/renesas-ra/mpconfigport.h)
- [ports/stm32/mpconfigport.h](ports/stm32/mpconfigport.h)
- [py/ringbuf.c](py/ringbuf.c)
- [py/ringbuf.h](py/ringbuf.h)
- [tests/extmod/machine_disable_irq.py](tests/extmod/machine_disable_irq.py)
- [tests/extmod/machine_disable_irq.py.exp](tests/extmod/machine_disable_irq.py.exp)
- [tests/multi_espnow/10_simple_data.py](tests/multi_espnow/10_simple_data.py)
- [tests/multi_espnow/20_send_echo.py](tests/multi_espnow/20_send_echo.py)
- [tests/multi_espnow/20_send_echo.py.exp](tests/multi_espnow/20_send_echo.py.exp)
- [tests/multi_espnow/30_lmk_echo.py](tests/multi_espnow/30_lmk_echo.py)
- [tests/multi_espnow/40_recv_test.py](tests/multi_espnow/40_recv_test.py)
- [tests/multi_espnow/50_esp32_rssi_test.py](tests/multi_espnow/50_esp32_rssi_test.py)
- [tests/multi_espnow/60_irq_test.py](tests/multi_espnow/60_irq_test.py)
- [tests/multi_espnow/70_channel.py](tests/multi_espnow/70_channel.py)
- [tests/multi_espnow/70_channel.py.exp](tests/multi_espnow/70_channel.py.exp)
- [tests/multi_espnow/75_rate.py](tests/multi_espnow/75_rate.py)
- [tests/multi_espnow/75_rate.py.exp](tests/multi_espnow/75_rate.py.exp)
- [tests/multi_espnow/80_asyncio_client.py](tests/multi_espnow/80_asyncio_client.py)
- [tests/multi_espnow/81_asyncio_server.py](tests/multi_espnow/81_asyncio_server.py)
- [tests/multi_espnow/90_memory_test.py](tests/multi_espnow/90_memory_test.py)
- [tests/ports/esp32/esp32_idf_heap_info.py](tests/ports/esp32/esp32_idf_heap_info.py)
- [tools/boardgen.py](tools/boardgen.py)

</details>



This page details the MicroPython implementation for the Espressif ESP32 series of microcontrollers. It covers the architecture, key components, and specific features of the ESP32 port.

## Introduction

The ESP32 port of MicroPython is built on the Espressif ESP-IDF framework, with MicroPython running as a task under FreeRTOS [ports/esp32/README.md:1-6](). This port supports multiple variants of ESP32 microcontrollers including ESP32, ESP32-C2, ESP32-C3, ESP32-C5, ESP32-C6, ESP32-H2, ESP32-P4, ESP32-S2, and ESP32-S3 [ports/esp32/README.md:8-9]().

**ESP32 Port Architecture and Code Entities**

```mermaid
graph TD
    subgraph "Python Scripts"
        PyCode["Python Scripts"]
        REPL["REPL"]
    end
    
    subgraph "MicroPython Core"
        Runtime["mp_init() / Runtime"]
        GC["gc_init()"]
        VM["Virtual Machine"]
    end
    
    subgraph "ESP32 Port Layer [ports/esp32/]"
        MP_Task["mp_task() [ports/esp32/main.c]"]
        Machine["machine Module [ports/esp32/modmachine.c]"]
        Network["network Module [ports/esp32/network_wlan.c]"]
        Pin["machine_pin_type [ports/esp32/machine_pin.c]"]
        UART["machine_uart_type [ports/esp32/machine_uart.c]"]
    end
    
    subgraph "ESP-IDF Framework"
        FreeRTOS["FreeRTOS xTaskCreatePinnedToCore"]
        WiFi["esp_wifi [esp_wifi.h]"]
        NETIF["esp_netif"]
        Drivers["ESP-IDF Drivers [driver/gpio.h]"]
    end
    
    PyCode --> Runtime
    REPL --> Runtime
    Runtime --> MP_Task
    GC --> MP_Task
    VM --> MP_Task
    
    MP_Task --> FreeRTOS
    Machine --> Pin
    Machine --> UART
    Network --> WiFi
    Network --> NETIF
    Pin --> Drivers
    UART --> Drivers
```

Sources: [ports/esp32/main.c:74-148](), [ports/esp32/README.md:1-23](), [ports/esp32/machine_pin.c:74-90](), [ports/esp32/machine_uart.c:100-123]()

## Architecture and Initialization

The ESP32 port operates as a FreeRTOS task initialized in `app_main()` and executing in `mp_task()` [ports/esp32/main.c:107]().

**Initialization Flow and Code Execution**

```mermaid
graph TD
    app_main["app_main()"] --> create_task["xTaskCreatePinnedToCore(mp_task)"]
    create_task --> mp_task["mp_task() [ports/esp32/main.c]"]
    
    mp_task --> init_hw["machine_init() [ports/esp32/modmachine.c]"]
    init_hw --> create_event_loop["esp_event_loop_create_default()"]
    create_event_loop --> alloc_heap["MP_PLAT_ALLOC_HEAP()"]
    
    alloc_heap --> soft_reset["soft_reset label [ports/esp32/main.c]"]
    soft_reset --> init_cstack["mp_cstack_init_with_top()"]
    init_cstack --> gc_init["gc_init()"]
    gc_init --> mp_init["mp_init()"]
    
    mp_init --> init_pins["machine_pins_init() [ports/esp32/machine_pin.c]"]
    init_pins --> run_boot["pyexec_file_if_exists('boot.py')"]
    run_boot --> run_main["pyexec_file_if_exists('main.py')"]
    run_main --> repl["pyexec_friendly_repl() / pyexec_raw_repl()"]
```

Sources: [ports/esp32/main.c:107-186](), [ports/esp32/machine_pin.c:74-81]()

## Task Management and Memory

### Task Configuration

The MicroPython task runs on a dedicated core (`MP_TASK_COREID`), with core 0 typically handling Wi-Fi and BLE tasks. The task priority is set via `MP_TASK_PRIORITY`:

```c
#define MP_TASK_PRIORITY        (ESP_TASK_PRIO_MIN + 1)
```
[ports/esp32/main.c:79-80]()

### Memory Management

The ESP32 port configures initial heap sizes depending on the target architecture [ports/esp32/mpconfigport.h:30-38]():

```c
#ifndef MICROPY_GC_INITIAL_HEAP_SIZE
#if CONFIG_IDF_TARGET_ESP32
#define MICROPY_GC_INITIAL_HEAP_SIZE        (56 * 1024)
#elif CONFIG_IDF_TARGET_ESP32C2 || (CONFIG_IDF_TARGET_ESP32S2 && !CONFIG_SPIRAM)
#define MICROPY_GC_INITIAL_HEAP_SIZE        (36 * 1024)
#else
#define MICROPY_GC_INITIAL_HEAP_SIZE        (64 * 1024)
#endif
#endif
```
[ports/esp32/mpconfigport.h:30-38]()

Split heap features (`MICROPY_GC_SPLIT_HEAP` and `MICROPY_GC_SPLIT_HEAP_AUTO`) allow expanding the heap dynamically into free ESP-IDF memory regions [ports/esp32/mpconfigport.h:89-90]().

Sources: [ports/esp32/mpconfigport.h:30-91](), [ports/esp32/main.c:133-142]()

## Hardware Abstraction

The ESP32 port exposes hardware peripherals via the `machine` module (`ports/esp32/modmachine.c`) and specific peripheral drivers.

**Hardware Peripherals and Code Binding**

```mermaid
graph TD
    subgraph "Python Interface"
        PinAPI["machine.Pin [ports/esp32/machine_pin.c]"]
        UARTAPI["machine.UART [ports/esp32/machine_uart.c]"]
        TimerAPI["machine.Timer [ports/esp32/machine_timer.c]"]
        ADCAPI["machine.ADC [ports/esp32/machine_adc.c]"]
    end
    
    subgraph "C Implementation Files"
        PinC["machine_pin.c"]
        UARTC["machine_uart.c"]
        TimerC["machine_timer.c"]
        AdcC["machine_adc.c"]
    end
    
    subgraph "ESP-IDF Drivers"
        DriverGPIO["gpio_install_isr_service() [driver/gpio.h]"]
        DriverUART["uart_driver_install() [driver/uart.h]"]
        DriverTimer["gptimer API [driver/gptimer.h]"]
        DriverADC["adc_oneshot API [esp_adc/adc_oneshot.h]"]
    end
    
    PinAPI --> PinC --> DriverGPIO
    UARTAPI --> UARTC --> DriverUART
    TimerAPI --> TimerC --> DriverTimer
    ADCAPI --> AdcC --> DriverADC
```

Sources: [ports/esp32/machine_pin.c:74-90](), [ports/esp32/machine_uart.c:30-45](), [ports/esp32/machine_timer.c:1-30]()

### Key Hardware Features
- **GPIO**: Managed via `machine_pin.c`, supporting pull-ups/pull-downs, interrupts via `gpio_install_isr_service()`, and deep-sleep hold settings [ports/esp32/machine_pin.c:74-96]().
- **UART**: Managed via `machine_uart.c`, utilizing `uart_event_task()` for asynchronous event handling and buffer management [ports/esp32/machine_uart.c:116-172]().
- **SPI/I2C/ADC/PWM**: Standard hardware bindings bridging MicroPython objects to ESP-IDF drivers configured in `mpconfigport.h` [ports/esp32/mpconfigport.h:120-155]().

Sources: [ports/esp32/machine_pin.c:74-125](), [ports/esp32/machine_uart.c:100-175](), [ports/esp32/mpconfigport.h:120-155]()

## Network Connectivity

Networking is supported through `network_wlan.c`, `network_lan.c`, and `network_ppp.c`, integrating lwIP and ESP-IDF event loops.

- **WLAN**: Managed via `network_wlan.c` with `network_wlan_wifi_event_handler()` handling station and AP lifecycle events (connect, disconnect, reassociation) [ports/esp32/network_wlan.c:101-110]().
- **LAN**: Ethernet support via `network_lan.c` [ports/esp32/network_lan.c:1-50]().
- **PPP**: Serial-based PPP links via `network_ppp.c` [ports/esp32/network_ppp.c:1-50]().

Sources: [ports/esp32/network_wlan.c:100-170](), [ports/esp32/network_lan.c:1-50](), [ports/esp32/network_ppp.c:1-50]()

## USB Support

USB support includes native USB CDC (via TinyUSB stack) on ESP32-S2/S3/P4 and USB Serial/JTAG controllers on ESP32-C3/C6/H2, initialized in `mp_task()` [ports/esp32/main.c:112-117]().

Sources: [ports/esp32/main.c:112-117](), [ports/esp32/esp32_common.cmake:83-108]()

## Build System

The build infrastructure combines Make wrappers with CMake and `idf.py`, compiling firmware images defined in `esp32_common.cmake` and board configurations [ports/esp32/esp32_common.cmake:1-239]().

Sources: [ports/esp32/esp32_common.cmake:1-239](), [ports/esp32/README.md:112-177]()

---

# Page: RP2 Port

# RP2 Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/library/rp2.DMA.rst](docs/library/rp2.DMA.rst)
- [docs/library/rp2.PIO.rst](docs/library/rp2.PIO.rst)
- [docs/library/rp2.StateMachine.rst](docs/library/rp2.StateMachine.rst)
- [docs/library/rp2.rst](docs/library/rp2.rst)
- [docs/rp2/general.rst](docs/rp2/general.rst)
- [docs/rp2/tutorial/intro.rst](docs/rp2/tutorial/intro.rst)
- [docs/rp2/tutorial/pio.rst](docs/rp2/tutorial/pio.rst)
- [docs/rp2/tutorial/reset.rst](docs/rp2/tutorial/reset.rst)
- [ports/esp32/ppp_set_auth.c](ports/esp32/ppp_set_auth.c)
- [ports/esp32/ppp_set_auth.h](ports/esp32/ppp_set_auth.h)
- [ports/renesas-ra/mpthreadport.h](ports/renesas-ra/mpthreadport.h)
- [ports/rp2/CMakeLists.txt](ports/rp2/CMakeLists.txt)
- [ports/rp2/boards/make-pins.py](ports/rp2/boards/make-pins.py)
- [ports/rp2/boards/rp2040_af.csv](ports/rp2/boards/rp2040_af.csv)
- [ports/rp2/boards/rp2350_af.csv](ports/rp2/boards/rp2350_af.csv)
- [ports/rp2/boards/rp2350b_af.csv](ports/rp2/boards/rp2350b_af.csv)
- [ports/rp2/boards/rp2_prefix.c](ports/rp2/boards/rp2_prefix.c)
- [ports/rp2/clocks_extra.c](ports/rp2/clocks_extra.c)
- [ports/rp2/clocks_extra.h](ports/rp2/clocks_extra.h)
- [ports/rp2/machine_adc.c](ports/rp2/machine_adc.c)
- [ports/rp2/machine_i2c.c](ports/rp2/machine_i2c.c)
- [ports/rp2/machine_i2c.h](ports/rp2/machine_i2c.h)
- [ports/rp2/machine_pin.c](ports/rp2/machine_pin.c)
- [ports/rp2/machine_pin.h](ports/rp2/machine_pin.h)
- [ports/rp2/machine_pin_cyw43.c](ports/rp2/machine_pin_cyw43.c)
- [ports/rp2/machine_spi.c](ports/rp2/machine_spi.c)
- [ports/rp2/machine_uart.c](ports/rp2/machine_uart.c)
- [ports/rp2/main.c](ports/rp2/main.c)
- [ports/rp2/modmachine.c](ports/rp2/modmachine.c)
- [ports/rp2/modmachine.h](ports/rp2/modmachine.h)
- [ports/rp2/modrp2.c](ports/rp2/modrp2.c)
- [ports/rp2/modrp2.h](ports/rp2/modrp2.h)
- [ports/rp2/modules/rp2.py](ports/rp2/modules/rp2.py)
- [ports/rp2/mpconfigport.h](ports/rp2/mpconfigport.h)
- [ports/rp2/mphalport.c](ports/rp2/mphalport.c)
- [ports/rp2/mphalport.h](ports/rp2/mphalport.h)
- [ports/rp2/mpnetworkport.c](ports/rp2/mpnetworkport.c)
- [ports/rp2/mpthreadport.c](ports/rp2/mpthreadport.c)
- [ports/rp2/mpthreadport.h](ports/rp2/mpthreadport.h)
- [ports/rp2/mutex_extra.c](ports/rp2/mutex_extra.c)
- [ports/rp2/mutex_extra.h](ports/rp2/mutex_extra.h)
- [ports/rp2/pendsv.c](ports/rp2/pendsv.c)
- [ports/rp2/pendsv.h](ports/rp2/pendsv.h)
- [ports/rp2/rp2_dma.c](ports/rp2/rp2_dma.c)
- [ports/rp2/rp2_flash.c](ports/rp2/rp2_flash.c)
- [ports/rp2/rp2_flash.h](ports/rp2/rp2_flash.h)
- [ports/rp2/rp2_pio.c](ports/rp2/rp2_pio.c)
- [ports/stm32/mpthreadport.h](ports/stm32/mpthreadport.h)
- [tests/ports/rp2/rp2_dma_timer.py](tests/ports/rp2/rp2_dma_timer.py)
- [tests/ports/rp2/rp2_lightsleep.py](tests/ports/rp2/rp2_lightsleep.py)
- [tests/ports/rp2/rp2_lightsleep.py.exp](tests/ports/rp2/rp2_lightsleep.py.exp)
- [tests/ports/rp2/rp2_machine_idle.py](tests/ports/rp2/rp2_machine_idle.py)
- [tests/ports/rp2/rp2_machine_idle.py.exp](tests/ports/rp2/rp2_machine_idle.py.exp)
- [tests/ports/rp2/rp2_thread_reset_part1.py](tests/ports/rp2/rp2_thread_reset_part1.py)
- [tests/ports/rp2/rp2_thread_reset_part1.py.exp](tests/ports/rp2/rp2_thread_reset_part1.py.exp)
- [tests/ports/rp2/rp2_thread_reset_part2.py](tests/ports/rp2/rp2_thread_reset_part2.py)
- [tests/ports/rp2/rp2_thread_reset_part2.py.exp](tests/ports/rp2/rp2_thread_reset_part2.py.exp)
- [tests/thread/disable_irq.py](tests/thread/disable_irq.py)
- [tests/thread/disable_irq.py.exp](tests/thread/disable_irq.py.exp)

</details>



This document provides technical documentation for the MicroPython implementation specific to the Raspberry Pi RP2040 microcontroller and the newer RP2350 microcontroller. It covers the architecture, key components, and unique features of the RP2 port. For information about the general MicroPython architecture, refer to [Core Architecture](#2) or for details on other ports see [Other Ports](#4.5).

Sources: [ports/rp2/mpconfigport.h:27-46](), [ports/rp2/main.c:1-94]()

## Port Overview

The RP2 port enables MicroPython to run on Raspberry Pi Pico boards and other devices based on the RP2040 and RP2350 microcontrollers. The port integrates closely with the Pico SDK (`lib/pico-sdk`), TinyUSB (`lib/tinyusb`), lwIP (`lib/lwip`), and mbedTLS (`lib/mbedtls`).

Key features of the RP2 port include:
- Dual-core support with threading via `mp_thread_init()` (`ports/rp2/main.c:136-139`)
- PIO (Programmable I/O) state machine access and instruction memory management (`ports/rp2/rp2_pio.c:136-169`)
- Full peripheral support (I2C, SPI, UART, PWM, ADC, RTC, WDT)
- External flash and PSRAM support with runtime QMI/SSI timing adjustments (`ports/rp2/rp2_flash.c:129-166`)
- Power management including `machine.idle()`, `machine.lightsleep()`, and `machine.deepsleep()` (`ports/rp2/modmachine.c:152-205`)
- Networking and wireless capabilities via CYW43 integration (`ports/rp2/mpnetworkport.c:47-111`)

Sources: [ports/rp2/CMakeLists.txt:1-110](), [ports/rp2/mpconfigport.h:27-120]()

## System Architecture

The RP2 port is structured around the specific capabilities of the RP2040/RP2350 microcontrollers, initializing core services, memory heaps, hardware clocks, and peripheral drivers during startup.

### Initialization Flow

The initialization sequence executed by `main()` in `ports/rp2/main.c` orchestrates hardware bring-up, runtime setup, and REPL entry:

```mermaid
sequenceDiagram
    participant Boot as "Boot ROM"
    participant Main as "main (ports/rp2/main.c)"
    participant Runtime as "mp_cstack_init_with_top / gc_init"
    participant Peripherals as "machine_pin_init / rp2_pio_init"
    participant REPL as "pyexec_friendly_repl"
    
    Boot->>Main: "Jump to application entry"
    Main->>Main: "pendsv_init() & soft_timer_init()"
    Main->>Main: "set_sys_clock_khz(SYS_CLK_KHZ, false)"
    Main->>Main: "rp2_flash_set_timing()"
    Main->>Main: "mp_thread_init() (if MICROPY_PY_THREAD)"
    Main->>Runtime: "mp_cstack_init_with_top(&__StackTop, ...)"
    Main->>Runtime: "gc_init(&__GcHeapStart, &__GcHeapEnd)"
    Main->>Peripherals: "machine_pin_init()"
    Main->>Peripherals: "rp2_pio_init()"
    Main->>REPL: "pyexec_boot() and enter REPL"
```

Sources: [ports/rp2/main.c:95-170]()

### Memory Layout

Memory management on the RP2 port utilizes SRAM, external flash, and optional PSRAM:

```mermaid
graph TD
    subgraph "Physical Memory Map"
        SRAM["SRAM (264KB)"]
        FLASH["External Flash (XIP_BASE)"]
        PSRAM["Optional PSRAM"]
    end
    
    subgraph "Allocated Structures"
        HEAP["__GcHeapStart / __GcHeapEnd (gc_init)"]
        STACK["__StackTop / __StackBottom"]
        STORAGE["MICROPY_HW_FLASH_STORAGE_BYTES"]
        ROMFS["MICROPY_HW_ROMFS_BYTES"]
        SPLIT["PSRAM Heap Extension (MICROPY_GC_SPLIT_HEAP)"]
    end
    
    SRAM --> HEAP
    SRAM --> STACK
    FLASH --> STORAGE
    FLASH --> ROMFS
    PSRAM --> SPLIT
```

Memory configuration parameters:
- `MICROPY_HW_FLASH_STORAGE_BYTES`: Defaults to `1408 * 1024` bytes for read/write flash storage (`ports/rp2/mpconfigport.h:76-78`).
- `MICROPY_HW_ROMFS_BYTES`: Size of flash allocated for ROMFS partition (`ports/rp2/mpconfigport.h:70-73`).
- `MICROPY_HW_ENABLE_PSRAM`: Enables external PSRAM support (`ports/rp2/mpconfigport.h:84-86`).

Sources: [ports/rp2/mpconfigport.h:70-102](), [ports/rp2/rp2_flash.c:64-92]()

### Dual-Core Operation

MicroPython on RP2 supports executing tasks across both processor cores using `mp_thread_init()` and thread primitives (`ports/rp2/mpthreadport.c`). Inter-core synchronization relies on hardware mutexes and event signaling via `__sev()` (`ports/rp2/mphalport.h:60-67`).

Sources: [ports/rp2/main.c:136-139](), [ports/rp2/mpthreadport.c:1-120]()

## Hardware Abstraction Layer

The port implements standard MicroPython HAL interfaces by mapping Python calls to Pico SDK hardware functions.

### Pin Management

Pin configurations are defined in board directories and initialized via `machine_pin_init()` (`ports/rp2/machine_pin.c:117-124`). The HAL provides inline helpers in `ports/rp2/mphalport.h` such as `mp_hal_pin_input()`, `mp_hal_pin_output()`, and `mp_hal_pin_config()` (`ports/rp2/mphalport.h:146-178`).

Sources: [ports/rp2/machine_pin.c:117-134](), [ports/rp2/mphalport.h:114-190]()

### Peripheral Interfaces

Peripheral classes interface with hardware drivers through dedicated configuration structures:
- UART: Managed by `machine_uart_obj[]` supporting hardware flow control, baud rates, and ring buffers (`ports/rp2/machine_uart.c:103-137`).
- I2C & SPI: Configured via `machine_i2c.c` and `machine_spi.c`.
- RTC & Timers: Managed via Pico SDK timer and AON timer services (`ports/rp2/main.c:141-146`).

Sources: [ports/rp2/machine_uart.c:103-137](), [ports/rp2/modmachine.c:60-67]()

## PIO Support

The RP2 port provides comprehensive access to the Programmable I/O (PIO) blocks via the `rp2` module (`ports/rp2/modrp2.c`, `ports/rp2/rp2_pio.c`).

### PIO Architecture

```mermaid
graph TD
    subgraph "Code Entities (ports/rp2/rp2_pio.c)"
        PIO_OBJ["rp2_pio_obj_t (PIO inst, irq)"]
        SM_OBJ["rp2_state_machine_obj_t (sm id)"]
        PIO_IRQ["rp2_pio_irq_obj_t"]
        SM_IRQ["rp2_state_machine_irq_obj_t"]
        ADD_PROG["rp2_pio_add_managed_program()"]
    end
    
    subgraph "Hardware Layer"
        HW_PIO["PIO0, PIO1, PIO2"]
        HW_SM["State Machines (0-3 per PIO)"]
        HW_MEM["Instruction Memory (32 slots)"]
        HW_INT["PIO IRQ Handlers (pio0_irq0, pio1_irq0)"]
    end
    
    PIO_OBJ --> HW_PIO
    SM_OBJ --> HW_SM
    ADD_PROG --> HW_MEM
    PIO_IRQ --> HW_INT
    SM_IRQ --> HW_INT
```

Sources: [ports/rp2/rp2_pio.c:41-142]()

### PIO Programming Model

Programs are defined using `@rp2.asm_pio` and managed dynamically. `rp2_pio_add_managed_program()` tracks instruction memory usage across 32 slots per PIO block, ensuring proper allocation and cleanup (`ports/rp2/rp2_pio.c:137-149`).

Sources: [ports/rp2/rp2_pio.c:136-169]()

## Power Management

Power states are controlled through `machine.idle()`, `machine.lightsleep()`, and `machine.deepsleep()` implemented in `ports/rp2/modmachine.c`. `mp_machine_lightsleep()` disables unused clocks, handles USB and CYW43 wake states, and enters low-power waiting via WFE/dormant modes (`ports/rp2/modmachine.c:162-205`).

Sources: [ports/rp2/modmachine.c:152-205]()

## Networking Support (CYW43)

Wireless and network support on boards like the Pico W is handled via `ports/rp2/mpnetworkport.c` and `lib/cyw43-driver`. The driver configures host wake IRQs (`gpio_irq_handler`) and schedules lwIP background tasks using soft timers and PendSV dispatch (`ports/rp2/mpnetworkport.c:86-110`).

Sources: [ports/rp2/mpnetworkport.c:47-145]()

## Background Task Management

Background tasks (such as soft timers, lwIP stack checks, and CYW43 polling) are dispatched via PendSV handlers (`ports/rp2/pendsv.c`). 

```mermaid
graph TD
    subgraph "Code Entities (ports/rp2/pendsv.c)"
        INIT["pendsv_init()"]
        SCHEDULE["pendsv_schedule_dispatch(dispatch_index, callback)"]
        HANDLER["PendSV_Handler()"]
        TABLE["pendsv_dispatch_table[]"]
    end
    
    subgraph "Subsystem Callbacks"
        TIMER_CB["soft_timer_handler"]
        CYW43_CB["cyw43_poll"]
        WIZ_CB["wiznet5k_poll"]
    end
    
    INIT --> HANDLER
    SCHEDULE --> HANDLER
    HANDLER --> TABLE
    TABLE --> TIMER_CB
    TABLE --> CYW43_CB
    TABLE --> WIZ_CB
```

Sources: [ports/rp2/pendsv.c:1-100](), [ports/rp2/mpnetworkport.c:95-154]()

## Building the RP2 Port

The port uses CMake and integrates with the Pico SDK (`ports/rp2/CMakeLists.txt`). Configuration options such as `MICROPY_BOARD`, `MICROPY_FROZEN_MANIFEST`, and `MICROPY_C_HEAP_SIZE` are resolved during configuration before invoking CMake targets and generating board pin definitions (`ports/rp2/CMakeLists.txt:27-68`).

Sources: [ports/rp2/CMakeLists.txt:1-110]()

---

# Page: Other Ports

# Other Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/readthedocs/settings/local_settings.py](docs/readthedocs/settings/local_settings.py)
- [docs/samd/quickref.rst](docs/samd/quickref.rst)
- [drivers/dht/dht.c](drivers/dht/dht.c)
- [examples/SDdatalogger/datalogger.py](examples/SDdatalogger/datalogger.py)
- [examples/bluetooth/ble_uart_repl.py](examples/bluetooth/ble_uart_repl.py)
- [examples/conwaylife.py](examples/conwaylife.py)
- [extmod/machine_bitstream.c](extmod/machine_bitstream.c)
- [extmod/machine_pinbase.c](extmod/machine_pinbase.c)
- [extmod/machine_pulse.c](extmod/machine_pulse.c)
- [extmod/machine_signal.c](extmod/machine_signal.c)
- [extmod/modos.c](extmod/modos.c)
- [ports/alif/Makefile](ports/alif/Makefile)
- [ports/alif/alif.mk](ports/alif/alif.mk)
- [ports/alif/cgu_ext.c](ports/alif/cgu_ext.c)
- [ports/alif/cgu_ext.h](ports/alif/cgu_ext.h)
- [ports/alif/irq.h](ports/alif/irq.h)
- [ports/alif/lptimer_ext.c](ports/alif/lptimer_ext.c)
- [ports/alif/lptimer_ext.h](ports/alif/lptimer_ext.h)
- [ports/alif/machine_can.c](ports/alif/machine_can.c)
- [ports/alif/machine_i2c_target.c](ports/alif/machine_i2c_target.c)
- [ports/alif/machine_rtc.c](ports/alif/machine_rtc.c)
- [ports/alif/machine_wdt.c](ports/alif/machine_wdt.c)
- [ports/alif/main.c](ports/alif/main.c)
- [ports/alif/mcu/alif_cfg.json.in](ports/alif/mcu/alif_cfg.json.in)
- [ports/alif/modmachine.c](ports/alif/modmachine.c)
- [ports/alif/modmachine.h](ports/alif/modmachine.h)
- [ports/alif/mpconfigport.h](ports/alif/mpconfigport.h)
- [ports/alif/mphalport.c](ports/alif/mphalport.c)
- [ports/alif/se_services.c](ports/alif/se_services.c)
- [ports/alif/se_services.h](ports/alif/se_services.h)
- [ports/alif/system_tick.c](ports/alif/system_tick.c)
- [ports/alif/system_tick.h](ports/alif/system_tick.h)
- [ports/alif/usbd.c](ports/alif/usbd.c)
- [ports/bare-arm/Makefile](ports/bare-arm/Makefile)
- [ports/bare-arm/README.md](ports/bare-arm/README.md)
- [ports/bare-arm/lib.c](ports/bare-arm/lib.c)
- [ports/bare-arm/main.c](ports/bare-arm/main.c)
- [ports/bare-arm/mpconfigport.h](ports/bare-arm/mpconfigport.h)
- [ports/bare-arm/stm32f405.ld](ports/bare-arm/stm32f405.ld)
- [ports/bare-arm/system.c](ports/bare-arm/system.c)
- [ports/cc3200/Makefile](ports/cc3200/Makefile)
- [ports/cc3200/application.mk](ports/cc3200/application.mk)
- [ports/cc3200/boards/make-pins.py](ports/cc3200/boards/make-pins.py)
- [ports/cc3200/mods/modmachine.c](ports/cc3200/mods/modmachine.c)
- [ports/esp32/machine_dac.c](ports/esp32/machine_dac.c)
- [ports/esp32/machine_pwm.c](ports/esp32/machine_pwm.c)
- [ports/esp8266/Makefile](ports/esp8266/Makefile)
- [ports/esp8266/esp_init_data.c](ports/esp8266/esp_init_data.c)
- [ports/esp8266/esp_mphal.c](ports/esp8266/esp_mphal.c)
- [ports/esp8266/esp_mphal.h](ports/esp8266/esp_mphal.h)
- [ports/esp8266/esppwm.c](ports/esp8266/esppwm.c)
- [ports/esp8266/machine_adc.c](ports/esp8266/machine_adc.c)
- [ports/esp8266/machine_pin.c](ports/esp8266/machine_pin.c)
- [ports/esp8266/machine_pwm.c](ports/esp8266/machine_pwm.c)
- [ports/esp8266/machine_uart.c](ports/esp8266/machine_uart.c)
- [ports/esp8266/main.c](ports/esp8266/main.c)
- [ports/esp8266/modmachine.c](ports/esp8266/modmachine.c)
- [ports/esp8266/modmachine.h](ports/esp8266/modmachine.h)
- [ports/esp8266/modos.c](ports/esp8266/modos.c)
- [ports/esp8266/uart.c](ports/esp8266/uart.c)
- [ports/esp8266/uart.h](ports/esp8266/uart.h)
- [ports/mimxrt/Makefile](ports/mimxrt/Makefile)
- [ports/mimxrt/board_init.c](ports/mimxrt/board_init.c)
- [ports/mimxrt/boards/MIMXRT1010_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1010_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/MIMXRT1020_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1020_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/MIMXRT1050_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1050_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/MIMXRT1060_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1060_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/MIMXRT1064_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1064_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/MIMXRT1170_EVK/mpconfigboard.h](ports/mimxrt/boards/MIMXRT1170_EVK/mpconfigboard.h)
- [ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.h](ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.h)
- [ports/mimxrt/boards/SEEED_ARCH_MIX/mpconfigboard.h](ports/mimxrt/boards/SEEED_ARCH_MIX/mpconfigboard.h)
- [ports/mimxrt/boards/TEENSY40/mpconfigboard.h](ports/mimxrt/boards/TEENSY40/mpconfigboard.h)
- [ports/mimxrt/boards/TEENSY41/mpconfigboard.h](ports/mimxrt/boards/TEENSY41/mpconfigboard.h)
- [ports/mimxrt/machine_bitstream.c](ports/mimxrt/machine_bitstream.c)
- [ports/mimxrt/machine_mem_backup.c](ports/mimxrt/machine_mem_backup.c)
- [ports/mimxrt/main.c](ports/mimxrt/main.c)
- [ports/mimxrt/modmachine.c](ports/mimxrt/modmachine.c)
- [ports/mimxrt/modmachine.h](ports/mimxrt/modmachine.h)
- [ports/mimxrt/modos.c](ports/mimxrt/modos.c)
- [ports/mimxrt/mpconfigport.h](ports/mimxrt/mpconfigport.h)
- [ports/mimxrt/mphalport.c](ports/mimxrt/mphalport.c)
- [ports/mimxrt/mphalport.h](ports/mimxrt/mphalport.h)
- [ports/mimxrt/ticks.c](ports/mimxrt/ticks.c)
- [ports/minimal/Makefile](ports/minimal/Makefile)
- [ports/minimal/main.c](ports/minimal/main.c)
- [ports/minimal/mpconfigport.h](ports/minimal/mpconfigport.h)
- [ports/nrf/Makefile](ports/nrf/Makefile)
- [ports/nrf/README.md](ports/nrf/README.md)
- [ports/nrf/boards/make-pins.py](ports/nrf/boards/make-pins.py)
- [ports/nrf/drivers/bluetooth/ble_uart.c](ports/nrf/drivers/bluetooth/ble_uart.c)
- [ports/nrf/drivers/usb/usb_cdc.c](ports/nrf/drivers/usb/usb_cdc.c)
- [ports/nrf/examples/ssd1306_mod.py](ports/nrf/examples/ssd1306_mod.py)
- [ports/nrf/examples/ubluepy_eddystone.py](ports/nrf/examples/ubluepy_eddystone.py)
- [ports/nrf/main.c](ports/nrf/main.c)
- [ports/nrf/modules/machine/modmachine.c](ports/nrf/modules/machine/modmachine.c)
- [ports/nrf/modules/machine/modmachine.h](ports/nrf/modules/machine/modmachine.h)
- [ports/nrf/modules/os/modos.c](ports/nrf/modules/os/modos.c)
- [ports/nrf/mpconfigport.h](ports/nrf/mpconfigport.h)
- [ports/nrf/mphalport.c](ports/nrf/mphalport.c)
- [ports/nrf/mphalport.h](ports/nrf/mphalport.h)
- [ports/pic16bit/pic16bit_mphal.c](ports/pic16bit/pic16bit_mphal.c)
- [ports/qemu/Makefile](ports/qemu/Makefile)
- [ports/qemu/README.md](ports/qemu/README.md)
- [ports/qemu/boards/MPS2_AN500/mpconfigboard.mk](ports/qemu/boards/MPS2_AN500/mpconfigboard.mk)
- [ports/qemu/boards/MPS3_AN547/mpconfigboard.mk](ports/qemu/boards/MPS3_AN547/mpconfigboard.mk)
- [ports/qemu/lwip_inc/arch/cc.h](ports/qemu/lwip_inc/arch/cc.h)
- [ports/qemu/lwip_inc/arch/sys_arch.h](ports/qemu/lwip_inc/arch/sys_arch.h)
- [ports/qemu/lwip_inc/lwipopts.h](ports/qemu/lwip_inc/lwipopts.h)
- [ports/qemu/main.c](ports/qemu/main.c)
- [ports/qemu/mcu/arm/errorhandler.c](ports/qemu/mcu/arm/errorhandler.c)
- [ports/qemu/mcu/arm/startup.c](ports/qemu/mcu/arm/startup.c)
- [ports/qemu/mcu/arm/ticks.c](ports/qemu/mcu/arm/ticks.c)
- [ports/qemu/mpconfigport.h](ports/qemu/mpconfigport.h)
- [ports/qemu/mphalport.c](ports/qemu/mphalport.c)
- [ports/qemu/mphalport.h](ports/qemu/mphalport.h)
- [ports/qemu/mpnetworkport.c](ports/qemu/mpnetworkport.c)
- [ports/qemu/network_lan.c](ports/qemu/network_lan.c)
- [ports/qemu/vfs_rom_ioctl.c](ports/qemu/vfs_rom_ioctl.c)
- [ports/renesas-ra/Makefile](ports/renesas-ra/Makefile)
- [ports/renesas-ra/README.md](ports/renesas-ra/README.md)
- [ports/renesas-ra/boardctrl.h](ports/renesas-ra/boardctrl.h)
- [ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/configuration.xml](ports/renesas-ra/boards/ARDUINO_PORTENTA_C33/configuration.xml)
- [ports/renesas-ra/boards/EK_RA4M1/mpconfigboard.h](ports/renesas-ra/boards/EK_RA4M1/mpconfigboard.h)
- [ports/renesas-ra/boards/make-pins.py](ports/renesas-ra/boards/make-pins.py)
- [ports/renesas-ra/fsp_cfg/r_sci_uart_cfg.h](ports/renesas-ra/fsp_cfg/r_sci_uart_cfg.h)
- [ports/renesas-ra/machine_dac.c](ports/renesas-ra/machine_dac.c)
- [ports/renesas-ra/machine_pwm.c](ports/renesas-ra/machine_pwm.c)
- [ports/renesas-ra/machine_spi.c](ports/renesas-ra/machine_spi.c)
- [ports/renesas-ra/machine_uart.c](ports/renesas-ra/machine_uart.c)
- [ports/renesas-ra/main.c](ports/renesas-ra/main.c)
- [ports/renesas-ra/modmachine.c](ports/renesas-ra/modmachine.c)
- [ports/renesas-ra/modmachine.h](ports/renesas-ra/modmachine.h)
- [ports/renesas-ra/mphalport.c](ports/renesas-ra/mphalport.c)
- [ports/renesas-ra/mphalport.h](ports/renesas-ra/mphalport.h)
- [ports/renesas-ra/pendsv.c](ports/renesas-ra/pendsv.c)
- [ports/renesas-ra/pendsv.h](ports/renesas-ra/pendsv.h)
- [ports/renesas-ra/ra/ra_gpio.h](ports/renesas-ra/ra/ra_gpio.h)
- [ports/renesas-ra/ra/ra_i2c.c](ports/renesas-ra/ra/ra_i2c.c)
- [ports/renesas-ra/ra/ra_i2c.h](ports/renesas-ra/ra/ra_i2c.h)
- [ports/renesas-ra/ra/ra_icu.c](ports/renesas-ra/ra/ra_icu.c)
- [ports/renesas-ra/ra/ra_sci.c](ports/renesas-ra/ra/ra_sci.c)
- [ports/renesas-ra/ra/ra_sci.h](ports/renesas-ra/ra/ra_sci.h)
- [ports/renesas-ra/ra/ra_spi.c](ports/renesas-ra/ra/ra_spi.c)
- [ports/renesas-ra/systick.c](ports/renesas-ra/systick.c)
- [ports/renesas-ra/uart.c](ports/renesas-ra/uart.c)
- [ports/renesas-ra/uart.h](ports/renesas-ra/uart.h)
- [ports/samd/Makefile](ports/samd/Makefile)
- [ports/samd/clock_config.h](ports/samd/clock_config.h)
- [ports/samd/dma_manager.c](ports/samd/dma_manager.c)
- [ports/samd/dma_manager.h](ports/samd/dma_manager.h)
- [ports/samd/machine_adc.c](ports/samd/machine_adc.c)
- [ports/samd/machine_dac.c](ports/samd/machine_dac.c)
- [ports/samd/machine_i2c.c](ports/samd/machine_i2c.c)
- [ports/samd/machine_mem_backup.c](ports/samd/machine_mem_backup.c)
- [ports/samd/machine_pwm.c](ports/samd/machine_pwm.c)
- [ports/samd/machine_spi.c](ports/samd/machine_spi.c)
- [ports/samd/machine_uart.c](ports/samd/machine_uart.c)
- [ports/samd/main.c](ports/samd/main.c)
- [ports/samd/mcu/samd21/clock_config.c](ports/samd/mcu/samd21/clock_config.c)
- [ports/samd/mcu/samd21/manifest.py](ports/samd/mcu/samd21/manifest.py)
- [ports/samd/mcu/samd21/mpconfigmcu.h](ports/samd/mcu/samd21/mpconfigmcu.h)
- [ports/samd/mcu/samd21/mpconfigmcu.mk](ports/samd/mcu/samd21/mpconfigmcu.mk)
- [ports/samd/mcu/samd51/clock_config.c](ports/samd/mcu/samd51/clock_config.c)
- [ports/samd/mcu/samd51/manifest.py](ports/samd/mcu/samd51/manifest.py)
- [ports/samd/mcu/samd51/mpconfigmcu.h](ports/samd/mcu/samd51/mpconfigmcu.h)
- [ports/samd/mcu/samd51/mpconfigmcu.mk](ports/samd/mcu/samd51/mpconfigmcu.mk)
- [ports/samd/modmachine.c](ports/samd/modmachine.c)
- [ports/samd/modmachine.h](ports/samd/modmachine.h)
- [ports/samd/modos.c](ports/samd/modos.c)
- [ports/samd/mpconfigport.h](ports/samd/mpconfigport.h)
- [ports/samd/mphalport.c](ports/samd/mphalport.c)
- [ports/samd/mphalport.h](ports/samd/mphalport.h)
- [ports/samd/samd_isr.c](ports/samd/samd_isr.c)
- [ports/samd/samd_soc.c](ports/samd/samd_soc.c)
- [ports/samd/samd_soc.h](ports/samd/samd_soc.h)
- [ports/samd/tc_manager.c](ports/samd/tc_manager.c)
- [ports/samd/tc_manager.h](ports/samd/tc_manager.h)
- [ports/stm32/boards/NUCLEO_WB55/rfcore_debug.py](ports/stm32/boards/NUCLEO_WB55/rfcore_debug.py)
- [ports/stm32/boards/NUCLEO_WB55/rfcore_firmware.py](ports/stm32/boards/NUCLEO_WB55/rfcore_firmware.py)
- [ports/stm32/boards/NUCLEO_WB55/rfcore_makefirmware.py](ports/stm32/boards/NUCLEO_WB55/rfcore_makefirmware.py)
- [ports/stm32/boards/plli2svalues.py](ports/stm32/boards/plli2svalues.py)
- [ports/stm32/boards/pllvalues.py](ports/stm32/boards/pllvalues.py)
- [ports/zephyr/CMakeLists.txt](ports/zephyr/CMakeLists.txt)
- [ports/zephyr/Kconfig](ports/zephyr/Kconfig)
- [ports/zephyr/README.md](ports/zephyr/README.md)
- [ports/zephyr/boards/manifest.py](ports/zephyr/boards/manifest.py)
- [ports/zephyr/boards/nrf52840dk_nrf52840.conf](ports/zephyr/boards/nrf52840dk_nrf52840.conf)
- [ports/zephyr/machine_i2c.c](ports/zephyr/machine_i2c.c)
- [ports/zephyr/machine_pin.c](ports/zephyr/machine_pin.c)
- [ports/zephyr/machine_pwm.c](ports/zephyr/machine_pwm.c)
- [ports/zephyr/machine_spi.c](ports/zephyr/machine_spi.c)
- [ports/zephyr/machine_uart.c](ports/zephyr/machine_uart.c)
- [ports/zephyr/main.c](ports/zephyr/main.c)
- [ports/zephyr/modmachine.c](ports/zephyr/modmachine.c)
- [ports/zephyr/modmachine.h](ports/zephyr/modmachine.h)
- [ports/zephyr/modules/_boot.py](ports/zephyr/modules/_boot.py)
- [ports/zephyr/modzephyr.c](ports/zephyr/modzephyr.c)
- [ports/zephyr/modzephyr.h](ports/zephyr/modzephyr.h)
- [ports/zephyr/modzsensor.c](ports/zephyr/modzsensor.c)
- [ports/zephyr/mpconfigport.h](ports/zephyr/mpconfigport.h)
- [ports/zephyr/mpconfigport_minimal.h](ports/zephyr/mpconfigport_minimal.h)
- [ports/zephyr/mphalport.c](ports/zephyr/mphalport.c)
- [ports/zephyr/mphalport.h](ports/zephyr/mphalport.h)
- [ports/zephyr/mpthreadport.c](ports/zephyr/mpthreadport.c)
- [ports/zephyr/mpthreadport.h](ports/zephyr/mpthreadport.h)
- [ports/zephyr/prj.conf](ports/zephyr/prj.conf)
- [ports/zephyr/prj_minimal.conf](ports/zephyr/prj_minimal.conf)
- [ports/zephyr/src/usbd.c](ports/zephyr/src/usbd.c)
- [ports/zephyr/src/zephyr_getchar.c](ports/zephyr/src/zephyr_getchar.c)
- [ports/zephyr/src/zephyr_getchar.h](ports/zephyr/src/zephyr_getchar.h)
- [ports/zephyr/thread.conf](ports/zephyr/thread.conf)
- [ports/zephyr/uart_core.c](ports/zephyr/uart_core.c)
- [ports/zephyr/zephyr_device.c](ports/zephyr/zephyr_device.c)
- [ports/zephyr/zephyr_device.h](ports/zephyr/zephyr_device.h)
- [ports/zephyr/zephyr_display.c](ports/zephyr/zephyr_display.c)
- [ports/zephyr/zephyr_filesystem.c](ports/zephyr/zephyr_filesystem.c)
- [ports/zephyr/zephyr_regulator.c](ports/zephyr/zephyr_regulator.c)
- [ports/zephyr/zephyr_storage.c](ports/zephyr/zephyr_storage.c)
- [py/cstack.c](py/cstack.c)
- [py/cstack.h](py/cstack.h)
- [shared/libc/string0.c](shared/libc/string0.c)
- [shared/memzip/make-memzip.py](shared/memzip/make-memzip.py)
- [shared/runtime/softtimer.c](shared/runtime/softtimer.c)
- [shared/runtime/softtimer.h](shared/runtime/softtimer.h)
- [tests/float/cmath_fun.py](tests/float/cmath_fun.py)
- [tests/misc/rge_sm.py](tests/misc/rge_sm.py)
- [tests/perf_bench/bm_fft.py](tests/perf_bench/bm_fft.py)

</details>



## Purpose and Scope

This page provides an overview of the additional MicroPython ports beyond the primary STM32, ESP32, and RP2040 ports. These ports enable MicroPython to execute on a wide range of architectures, from ultra-low-power wireless microcontrollers and crossover processors to real-time operating systems, virtualized environments, and host operating systems. 

For information on core hardware ports, see [STM32 Port](#4.2), [ESP32 Port](#4.3), and [RP2 Port](#4.4). For comprehensive details on host environments and web runtimes, see the child pages:
- [Unix and Windows Ports](#4.5.1)
- [WebAssembly Port](#4.5.2)

---

## Port Architecture Overview

MicroPython ports share a common architectural pattern, where each port implements platform-specific hardware abstraction layers (`mphalport.c/h`) and binds them to the core virtual machine and runtime.

Title: Port Architecture and Core Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        Runtime["py/runtime.c"]
        VM["py/vm.c"]
        HAL["mphalport.c"]
        MachMod["modmachine.c"]
    end
    
    subgraph "Port Implementations"
        NRF["ports/nrf"]
        MIMXRT["ports/mimxrt"]
        SAMD["ports/samd"]
        ZEPHYR["ports/zephyr"]
        ESP8266["ports/esp8266"]
        QEMU["ports/qemu"]
    end
    
    Runtime <--> HAL
    VM <--> HAL
    HAL --> MachMod
    
    NRF --> HAL
    MIMXRT --> HAL
    SAMD --> HAL
    ZEPHYR --> HAL
    ESP8266 --> HAL
    QEMU --> HAL
```
Sources: [ports/nrf/Makefile:1-35](), [ports/mimxrt/Makefile:1-35](), [ports/samd/Makefile:1-35]()

---

## Nordic Semiconductor nRF Port

The `ports/nrf` directory targets Nordic Semiconductor's nRF51, nRF52, and nRF91 series microcontrollers, emphasizing low-power wireless applications and Bluetooth Low Energy (BLE) [ports/nrf/Makefile:108-121](). Feature sets scale dynamically according to target ROM levels configured in `mpconfigport.h` [ports/nrf/mpconfigport.h:30-55]().

Sources: [ports/nrf/Makefile:1-238](), [ports/nrf/mpconfigport.h:1-196]()

---

## NXP i.MX RT Port

The `ports/mimxrt` port supports NXP's i.MX RT crossover processors (such as the RT1010, RT1020, RT1050, RT1060, and RT1170) [ports/mimxrt/Makefile:177-184](). It interfaces with the NXP MCUXpresso SDK, managing high-speed cache, FlexRAM, and external SDRAM/QSPI flash storage [ports/mimxrt/mpconfigport.h:35-52]().

Sources: [ports/mimxrt/Makefile:1-195](), [ports/mimxrt/mpconfigport.h:1-162]()

---

## Microchip SAMD Port

The `ports/samd` directory implements support for Microchip SAMD21 (Cortex-M0+) and SAMD51 (Cortex-M4F) microcontrollers [ports/samd/Makefile:33-44](). It leverages the Microchip Advanced Software Framework (`asf4`) for hardware abstraction and driver support [ports/samd/Makefile:55-67]().

Sources: [ports/samd/Makefile:1-209](), [ports/samd/mpconfigport.h:1-180]()

---

## Alif Port

The `ports/alif` port targets Alif Semiconductor's secure, multi-core Ensemble and Bravo families featuring Arm Cortex-M55 and Ethos-U microcontrollers. It integrates specialized security sub-systems and hardware acceleration into the MicroPython runtime environment.

Sources: [ports/alif/Makefile](), [ports/alif/mpconfigport.h]()

---

## Renesas RA Port

The `ports/renesas-ra` port provides support for Renesas RA family microcontrollers based on Arm Cortex-M cores. It integrates the Renesas Flexible Software Package (FSP) to manage peripherals, clock trees, and standard hardware interfaces.

Sources: [ports/renesas-ra/Makefile](), [ports/renesas-ra/main.c]()

---

## Zephyr Port

The `ports/zephyr` port allows MicroPython to run as an application within the Zephyr RTOS ecosystem [ports/zephyr/CMakeLists.txt:25-29](). It maps MicroPython's heap and execution loops onto Zephyr threads and leverages Zephyr's device tree (`DTS`) and kernel subsystems for networking, storage, and peripheral access [ports/zephyr/main.c:130-197]().

Title: Zephyr Port Runtime Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        Main["ports/zephyr/main.c"]
        Init["init_zephyr()"]
        GC["gc_init()"]
        Thread["mp_thread_init()"]
    end
    
    subgraph "Zephyr OS"
        Kernel["k_current_get()"]
        Net["Zephyr Net Stack"]
        Drivers["Zephyr Drivers / DTS"]
    end
    
    Main --> Init
    Main --> Thread
    Main --> GC
    Thread --> Kernel
    Init --> Net
    Main --> Drivers
```
Sources: [ports/zephyr/CMakeLists.txt:1-194](), [ports/zephyr/main.c:1-265]()

---

## Espressif ESP8266 Port

The `ports/esp8266` directory supports the legacy Espressif ESP8266 Wi-Fi SoC using the RTOS SDK [ports/esp8266/Makefile:67-68](). It provides a constrained environment optimized for low memory footprint, incorporating custom task handlers (`ets_alt_task.c`) and lightweight networking stacks [ports/esp8266/Makefile:113-140]().

Sources: [ports/esp8266/Makefile:1-222](), [ports/esp8266/mpconfigport.h]()

---

## QEMU Port

The `ports/qemu` port targets processor emulation via QEMU, supporting multiple architectures including ARM, RISC-V (32-bit and 64-bit), and PowerPC [ports/qemu/Makefile:26-49](). It is heavily utilized for continuous integration testing, executing test suites and verifying native emitter behaviors (`frozen_viper.py`, `frozen_asm_thumb.py`) inside an emulated system [ports/qemu/Makefile:32-38]().

Sources: [ports/qemu/Makefile:1-368](), [ports/qemu/mpconfigport.h]()

---

## Unix and Windows Ports

The host ports (`ports/unix` and `ports/windows`) compile MicroPython as a standard application running on POSIX-compliant operating systems or Windows. They support multiple build variants (minimal, standard, coverage) and serve as the primary environment for development, REPL experimentation, and test execution.

For details, see [Unix and Windows Ports](#4.5.1).

Sources: [ports/unix/Makefile](), [ports/windows/Makefile]()

---

## WebAssembly Port

The WebAssembly port (`ports/webassembly`) compiles MicroPython via Emscripten to run inside web browsers and JavaScript runtimes. It handles asynchronous event loop bridging, module proxying, and file system binding through Emscripten IDBFS.

For details, see [WebAssembly Port](#4.5.2).

Sources: [ports/webassembly/Makefile](), [ports/webassembly/README.md]()

---

# Page: Unix and Windows Ports

# Unix and Windows Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/select.rst](docs/library/select.rst)
- [docs/unix/quickref.rst](docs/unix/quickref.rst)
- [extmod/modselect.c](extmod/modselect.c)
- [logo/vector-logo-2.ico](logo/vector-logo-2.ico)
- [mpy-cross/mpy-cross.vcxproj](mpy-cross/mpy-cross.vcxproj)
- [ports/cc3200/hal/cc3200_asm.h](ports/cc3200/hal/cc3200_asm.h)
- [ports/cc3200/hal/cc3200_hal.c](ports/cc3200/hal/cc3200_hal.c)
- [ports/cc3200/mpthreadport.c](ports/cc3200/mpthreadport.c)
- [ports/cc3200/telnet/telnet.c](ports/cc3200/telnet/telnet.c)
- [ports/esp32/mpthreadport.c](ports/esp32/mpthreadport.c)
- [ports/esp8266/posix_helpers.c](ports/esp8266/posix_helpers.c)
- [ports/renesas-ra/mpthreadport.c](ports/renesas-ra/mpthreadport.c)
- [ports/stm32/gccollect.c](ports/stm32/gccollect.c)
- [ports/stm32/mpconfigport_nanbox.h](ports/stm32/mpconfigport_nanbox.h)
- [ports/stm32/mpthreadport.c](ports/stm32/mpthreadport.c)
- [ports/unix/Makefile](ports/unix/Makefile)
- [ports/unix/README.md](ports/unix/README.md)
- [ports/unix/alloc.c](ports/unix/alloc.c)
- [ports/unix/coverage.c](ports/unix/coverage.c)
- [ports/unix/gccollect.c](ports/unix/gccollect.c)
- [ports/unix/main.c](ports/unix/main.c)
- [ports/unix/modos.c](ports/unix/modos.c)
- [ports/unix/mpconfigport.h](ports/unix/mpconfigport.h)
- [ports/unix/mpconfigport.mk](ports/unix/mpconfigport.mk)
- [ports/unix/mpthreadport.c](ports/unix/mpthreadport.c)
- [ports/unix/mpthreadport.h](ports/unix/mpthreadport.h)
- [ports/unix/stack_size.h](ports/unix/stack_size.h)
- [ports/unix/variants/coverage/frzmpy/frzmpy4.py](ports/unix/variants/coverage/frzmpy/frzmpy4.py)
- [ports/unix/variants/coverage/mpconfigvariant.h](ports/unix/variants/coverage/mpconfigvariant.h)
- [ports/unix/variants/coverage/mpconfigvariant.mk](ports/unix/variants/coverage/mpconfigvariant.mk)
- [ports/unix/variants/longlong/mpconfigvariant.h](ports/unix/variants/longlong/mpconfigvariant.h)
- [ports/unix/variants/longlong/mpconfigvariant.mk](ports/unix/variants/longlong/mpconfigvariant.mk)
- [ports/unix/variants/minimal/mpconfigvariant.h](ports/unix/variants/minimal/mpconfigvariant.h)
- [ports/unix/variants/minimal/mpconfigvariant.mk](ports/unix/variants/minimal/mpconfigvariant.mk)
- [ports/unix/variants/mpconfigvariant_common.h](ports/unix/variants/mpconfigvariant_common.h)
- [ports/unix/variants/nanbox/mpconfigvariant.h](ports/unix/variants/nanbox/mpconfigvariant.h)
- [ports/unix/variants/nanbox/mpconfigvariant.mk](ports/unix/variants/nanbox/mpconfigvariant.mk)
- [ports/unix/variants/standard/mpconfigvariant.h](ports/unix/variants/standard/mpconfigvariant.h)
- [ports/unix/variants/standard/mpconfigvariant.mk](ports/unix/variants/standard/mpconfigvariant.mk)
- [ports/windows/Makefile](ports/windows/Makefile)
- [ports/windows/README.md](ports/windows/README.md)
- [ports/windows/micropython.rc](ports/windows/micropython.rc)
- [ports/windows/micropython.vcxproj](ports/windows/micropython.vcxproj)
- [ports/windows/mpconfigport.h](ports/windows/mpconfigport.h)
- [ports/windows/mpconfigport.mk](ports/windows/mpconfigport.mk)
- [ports/windows/msvc/common.props](ports/windows/msvc/common.props)
- [ports/windows/msvc/debug.props](ports/windows/msvc/debug.props)
- [ports/windows/msvc/genhdr.targets](ports/windows/msvc/genhdr.targets)
- [ports/windows/msvc/paths.props](ports/windows/msvc/paths.props)
- [ports/windows/msvc/release.props](ports/windows/msvc/release.props)
- [ports/windows/msvc/sources.props](ports/windows/msvc/sources.props)
- [ports/windows/msvc/sys/time.h](ports/windows/msvc/sys/time.h)
- [ports/windows/variants/dev/manifest.py](ports/windows/variants/dev/manifest.py)
- [ports/windows/variants/dev/mpconfigvariant.h](ports/windows/variants/dev/mpconfigvariant.h)
- [ports/windows/variants/dev/mpconfigvariant.props](ports/windows/variants/dev/mpconfigvariant.props)
- [ports/windows/variants/manifest.py](ports/windows/variants/manifest.py)
- [ports/windows/variants/standard/mpconfigvariant.props](ports/windows/variants/standard/mpconfigvariant.props)
- [py/malloc.c](py/malloc.c)
- [py/mpthread.h](py/mpthread.h)
- [shared/runtime/pyexec.c](shared/runtime/pyexec.c)
- [shared/runtime/pyexec.h](shared/runtime/pyexec.h)
- [tests/basics/bytearray_byte_operations.py](tests/basics/bytearray_byte_operations.py)
- [tests/basics/bytes_find.py](tests/basics/bytes_find.py)
- [tests/basics/bytes_index.py](tests/basics/bytes_index.py)
- [tests/basics/string_find.py](tests/basics/string_find.py)
- [tests/basics/string_index.py](tests/basics/string_index.py)
- [tests/extmod/select_ipoll.py](tests/extmod/select_ipoll.py)
- [tests/extmod/select_poll_basic.py](tests/extmod/select_poll_basic.py)
- [tests/extmod/select_poll_custom.py](tests/extmod/select_poll_custom.py)
- [tests/extmod/select_poll_custom.py.exp](tests/extmod/select_poll_custom.py.exp)
- [tests/extmod/select_poll_eintr.py](tests/extmod/select_poll_eintr.py)
- [tests/extmod/select_poll_eintr.py.exp](tests/extmod/select_poll_eintr.py.exp)
- [tests/extmod/select_poll_fd.py](tests/extmod/select_poll_fd.py)
- [tests/extmod/select_poll_udp.py](tests/extmod/select_poll_udp.py)
- [tests/extmod/socket_udp_nonblock.py](tests/extmod/socket_udp_nonblock.py)
- [tests/extmod/tls_noleak.py](tests/extmod/tls_noleak.py)
- [tests/extmod/tls_sslcontext_micropython.py](tests/extmod/tls_sslcontext_micropython.py)
- [tests/extmod/tls_threads.py](tests/extmod/tls_threads.py)
- [tests/extmod/vfs_fat_ilistdir_del.py](tests/extmod/vfs_fat_ilistdir_del.py)
- [tests/extmod/vfs_lfs_ilistdir_del.py](tests/extmod/vfs_lfs_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_del.py](tests/extmod/vfs_posix_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py](tests/extmod/vfs_posix_ilistdir_filter.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py.exp](tests/extmod/vfs_posix_ilistdir_filter.py.exp)
- [tests/float/math_constants.py](tests/float/math_constants.py)
- [tests/float/math_constants_extra.py](tests/float/math_constants_extra.py)
- [tests/ports/unix/extra_coverage.py](tests/ports/unix/extra_coverage.py)
- [tests/ports/unix/extra_coverage.py.exp](tests/ports/unix/extra_coverage.py.exp)

</details>



## Purpose and Scope

The Unix and Windows ports of MicroPython provide a hosted execution environment, enabling MicroPython to run as an application on general-purpose operating systems including Linux, macOS, FreeBSD, and Microsoft Windows. Unlike bare-metal ports that interface directly with microcontroller hardware, host ports leverage the underlying OS kernel, standard C library, filesystem APIs, and threading libraries. 

These ports are primarily utilized for:
- Developing and testing core MicroPython features and extensions without needing physical hardware.
- Running automated test suites via `run-tests.py`.
- Utilizing MicroPython as a general-purpose scripting language inside host operating systems.
- Code coverage analysis and profiling via specialized build variants.

Sources: `ports/unix/Makefile:1-50`, `ports/unix/mpconfigport.h:1-43`, `ports/windows/Makefile:1-30`, `ports/windows/mpconfigport.h:1-40`

---

## Port Architecture and Variants

Both host ports share core runtime components from `py/` and `extmod/`, but implement port-specific configuration layers (`mpconfigport.h`) and build definitions (`Makefile`). 

The Unix port supports multiple **variants** defined under `ports/unix/variants/` (such as `standard`, `minimal`, `coverage`, `longlong`, and `nanbox`) [ports/unix/Makefile:1-10]. Each variant overrides compile-time feature flags via `mpconfigvariant.h` and `mpconfigvariant.mk`. For instance, the `coverage` variant enables all possible features, split heaps, and memory backup mechanisms to maximize test coverage `[ports/unix/variants/coverage/mpconfigvariant.h:27-59]()`.

```mermaid
graph TD
    sub5["Host OS Environment"] -->|Invocation| sub4["main.c"]
    sub4 --> sub3["mpconfigport.h / mpconfigvariant.h"]
    sub3 --> sub2["MicroPython Core (py/)"]
    sub2 --> sub1["VFS & POSIX Layer (extmod/)"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Host port structural dependency and configuration flow.*

Sources: `ports/unix/Makefile:1-30`, `ports/unix/mpconfigport.h:35-65`, `ports/unix/variants/coverage/mpconfigvariant.h:27-60`

---

## REPL, Initialization, and Execution Loop

The entry point for both Unix and Windows host ports resides in `ports/unix/main.c` [ports/unix/main.c:1-60, ports/windows/Makefile:68-75]. The initialization sequence performs the following steps:
1. Allocates and initializes the garbage collection heap (`heap_size`) [ports/unix/main.c:64-68].
2. Initializes the MicroPython runtime via `mp_init()` (invoked via core startup paths).
3. Mounts the virtual file system (`VFS`) using the POSIX backend (`MICROPY_VFS_POSIX`) [ports/unix/mpconfigport.h:117-123].
4. Parses command-line arguments, sets up `sys.argv` and `sys.path`.
5. Executes scripts provided via arguments, stdin, or enters the Read-Eval-Print Loop (`do_repl()`) [ports/unix/main.c:190-206].

The REPL loop delegates interaction modes to `shared/runtime/pyexec.c`, supporting both raw REPL (`pyexec_raw_repl`) and friendly interactive REPL (`pyexec_friendly_repl`) [ports/unix/main.c:190-206, shared/runtime/pyexec.c:43-60].

```mermaid
graph TD
    A["main() [ports/unix/main.c]"] --> B["gc_init() / mp_init()"]
    B --> C["mp_obj_list_init(sys.argv)"]
    C --> D{"Arguments Provided?"}
    D -->|Yes| E["execute_from_lexer() [ports/unix/main.c]"]
    D -->|No| F["do_repl() [ports/unix/main.c]"]
    F --> G{"Repl Mode"}
    G -->|Raw| H["pyexec_raw_repl() [shared/runtime/pyexec.c]"]
    G -->|Friendly| I["pyexec_friendly_repl() [shared/runtime/pyexec.c]"]
    H --> J["parse_compile_execute() [shared/runtime/pyexec.c]"]
    I --> J

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Execution initialization and REPL flow bridging host main entry to core execution functions.*

Sources: `ports/unix/main.c:60-206`, `shared/runtime/pyexec.c:43-125`

---

## Threading and Garbage Collection Integration

When multi-threading is enabled (`MICROPY_PY_THREAD=1`), the Unix port implements POSIX threads (`pthread`) in `ports/unix/mpthreadport.c` [ports/unix/mpthreadport.c:36-70]. 

Because MicroPython's garbage collector must scan all active thread stacks and CPU registers for root pointers, the Unix port utilizes a POSIX signal-based mechanism (`MP_THREAD_GC_SIGNAL`, typically configured to `SIGRTMIN + 5` or `SIGUSR1`) [ports/unix/mpthreadport.c:45-58]. 

### Garbage Collection Root Scanning Workflow
1. When a garbage collection cycle requires scanning other threads, `mp_thread_gc_others()` broadcasts `MP_THREAD_GC_SIGNAL` to all active `pthread` instances.
2. The registered signal handler `mp_thread_gc()` intercepts the signal on target threads [ports/unix/mpthreadport.c:96-115].
3. The handler invokes `gc_helper_collect_regs_and_stack()` to push CPU registers onto the stack and scan the active stack range [ports/unix/mpthreadport.c:96-103].
4. Pystack roots are inspected if pystack is enabled [ports/unix/mpthreadport.c:105-108].
5. A POSIX semaphore (`sem_post`) is signaled to unblock the collector thread [ports/unix/mpthreadport.c:110-113].

```mermaid
graph TD
    A["gc_collect() [py/gc.c]"] --> B["mp_thread_gc_others() [ports/unix/mpthreadport.c]"]
    B -->|pthread_kill| C["MP_THREAD_GC_SIGNAL"]
    C --> D["mp_thread_gc() [ports/unix/mpthreadport.c]"]
    D --> E["gc_helper_collect_regs_and_stack()"]
    E --> F["sem_post(&thread_signal_done) [ports/unix/mpthreadport.c]"]
    F --> G["Resume Collector Thread"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: POSIX thread signal-based root scanning data flow during garbage collection.*

Sources: `ports/unix/mpthreadport.c:36-115`, `ports/unix/mpconfigport.h:141-146`

---

## Build Systems and MSVC Compilation

### Unix Build System
The Unix port uses a standard GNU Make infrastructure [ports/unix/Makefile:1-50]. It evaluates host system flags via `uname -s` [ports/unix/Makefile:40-41], sets compiler warnings (`-Wall -Wextra`) [ports/unix/Makefile:54-55], links against `libm` and `-lpthread` [ports/unix/Makefile:125-128], and manages optional submodules like `libffi` or `btstack` [ports/unix/Makefile:157-194].

### Windows Build System
The Windows port supports two primary compilation workflows:
1. **MinGW-w64 / GCC**: Driven via `ports/windows/Makefile`, utilizing POSIX emulation layers and Win32 system libraries (`-lws2_32`, `-lbcrypt`) [ports/windows/Makefile:49-96].
2. **Microsoft Visual Studio (MSVC)**: Driven via MSBuild solution and project files under `ports/windows/msvc/` [ports/windows/msvc/genhdr.targets:1-10]. 

The MSVC build process relies on custom MSBuild targets (`GenerateHeaders`, `MakeQstrDefs`, `CollectCompressedData`) defined in `ports/windows/msvc/genhdr.targets` [ports/windows/msvc/genhdr.targets:7-15]. Preprocessed C source files are filtered and passed through Python scripts (`makeqstrdefs.py`) to generate `qstrdefs.generated.h` and `moduledefs.h` prior to compiling object files [ports/windows/msvc/genhdr.targets:36-115].

Sources: `ports/unix/Makefile:40-128`, `ports/windows/Makefile:45-96`, `ports/windows/msvc/genhdr.targets:1-35`

---

# Page: WebAssembly Port

# WebAssembly Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ports/webassembly/Makefile](ports/webassembly/Makefile)
- [ports/webassembly/README.md](ports/webassembly/README.md)
- [ports/webassembly/api.js](ports/webassembly/api.js)
- [ports/webassembly/asyncio/core.py](ports/webassembly/asyncio/core.py)
- [ports/webassembly/lexer_dedent.c](ports/webassembly/lexer_dedent.c)
- [ports/webassembly/lexer_dedent.h](ports/webassembly/lexer_dedent.h)
- [ports/webassembly/library.h](ports/webassembly/library.h)
- [ports/webassembly/library.js](ports/webassembly/library.js)
- [ports/webassembly/main.c](ports/webassembly/main.c)
- [ports/webassembly/modjs.c](ports/webassembly/modjs.c)
- [ports/webassembly/modjsffi.c](ports/webassembly/modjsffi.c)
- [ports/webassembly/mpconfigport.h](ports/webassembly/mpconfigport.h)
- [ports/webassembly/mphalport.c](ports/webassembly/mphalport.c)
- [ports/webassembly/mphalport.h](ports/webassembly/mphalport.h)
- [ports/webassembly/objjsproxy.c](ports/webassembly/objjsproxy.c)
- [ports/webassembly/proxy_c.c](ports/webassembly/proxy_c.c)
- [ports/webassembly/proxy_c.h](ports/webassembly/proxy_c.h)
- [ports/webassembly/proxy_js.js](ports/webassembly/proxy_js.js)
- [ports/webassembly/qstrdefsport.h](ports/webassembly/qstrdefsport.h)
- [tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs](tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs)
- [tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs.exp](tests/ports/webassembly/asyncio_await_resolve_no_arg.mjs.exp)
- [tests/ports/webassembly/asyncio_top_level_await.mjs](tests/ports/webassembly/asyncio_top_level_await.mjs)
- [tests/ports/webassembly/asyncio_top_level_await.mjs.exp](tests/ports/webassembly/asyncio_top_level_await.mjs.exp)
- [tests/ports/webassembly/await_error_handling.mjs](tests/ports/webassembly/await_error_handling.mjs)
- [tests/ports/webassembly/await_error_handling.mjs.exp](tests/ports/webassembly/await_error_handling.mjs.exp)
- [tests/ports/webassembly/fun_proxy.mjs](tests/ports/webassembly/fun_proxy.mjs)
- [tests/ports/webassembly/fun_proxy.mjs.exp](tests/ports/webassembly/fun_proxy.mjs.exp)
- [tests/ports/webassembly/gc_behaviour.mjs](tests/ports/webassembly/gc_behaviour.mjs)
- [tests/ports/webassembly/gc_behaviour.mjs.exp](tests/ports/webassembly/gc_behaviour.mjs.exp)
- [tests/ports/webassembly/jsffi_create_proxy.mjs.exp](tests/ports/webassembly/jsffi_create_proxy.mjs.exp)
- [tests/ports/webassembly/jsffi_to_js.mjs](tests/ports/webassembly/jsffi_to_js.mjs)
- [tests/ports/webassembly/jsffi_to_js.mjs.exp](tests/ports/webassembly/jsffi_to_js.mjs.exp)
- [tests/ports/webassembly/method_bind_behaviour.mjs](tests/ports/webassembly/method_bind_behaviour.mjs)
- [tests/ports/webassembly/method_bind_behaviour.mjs.exp](tests/ports/webassembly/method_bind_behaviour.mjs.exp)
- [tests/ports/webassembly/py_proxy_dict_undefined.mjs](tests/ports/webassembly/py_proxy_dict_undefined.mjs)
- [tests/ports/webassembly/py_proxy_dict_undefined.mjs.exp](tests/ports/webassembly/py_proxy_dict_undefined.mjs.exp)
- [tests/ports/webassembly/py_proxy_to_js.mjs.exp](tests/ports/webassembly/py_proxy_to_js.mjs.exp)
- [tests/ports/webassembly/register_js_module.js](tests/ports/webassembly/register_js_module.js)
- [tests/ports/webassembly/register_js_module.js.exp](tests/ports/webassembly/register_js_module.js.exp)
- [tests/ports/webassembly/run_python_async.mjs.exp](tests/ports/webassembly/run_python_async.mjs.exp)
- [tests/ports/webassembly/run_python_async_no_await.mjs](tests/ports/webassembly/run_python_async_no_await.mjs)
- [tests/ports/webassembly/run_python_async_no_await.mjs.exp](tests/ports/webassembly/run_python_async_no_await.mjs.exp)

</details>



## Purpose and Scope

The WebAssembly (Wasm) port enables MicroPython to run within WebAssembly-compatible environments, specifically browsers and Node.js, via the Emscripten toolchain [ports/webassembly/README.md:1-4](). This port provides a robust, bi-directional proxying mechanism (`PyProxy` and `JsProxy`) allowing seamless interaction between Python and JavaScript objects, types, and functions, alongside a customized `asyncio` integration for non-blocking asynchronous execution and promise resolution.

---

## 1. Build System and Runtime Initialization

The WebAssembly port compiles MicroPython into an ES module (`micropython.mjs`) and a WebAssembly binary (`micropython.wasm`) using `emcc` [ports/webassembly/Makefile:38-140](). The build infrastructure exports key runtime functions and runtime methods such as `_mp_js_init`, `_mp_js_do_exec`, and `_mp_js_do_import` [ports/webassembly/Makefile:81-92]().

Runtime initialization is orchestrated on the C side by `mp_js_init()`, which sets up the call stack, Python stack (`pystack`), GC heap, and mounts the host filesystem via POSIX VFS (`mp_type_vfs_posix`) [ports/webassembly/main.c:76-111]().

```mermaid
graph TD
    sub5 ["JavaScript Environment"]
    sub5 -->|Calls `loadMicroPython()`| sub4["ports/webassembly/api.js"]
    sub4 -->|Calls `_mp_js_init`| sub1["ports/webassembly/main.c"]
    sub1 -->|Initializes C Stack| sub2["mp_cstack_init_with_sp_here"]
    sub1 -->|Initializes GC Heap| sub3["gc_init"]
    sub1 -->|Mounts VFS| sub6["mp_vfs_mount"]

    style sub1 fill:none,stroke:black,stroke-width:2px
    style sub4 fill:none,stroke:black,stroke-width:2px
```
*Diagram 1: Runtime Initialization Flow*

Sources: `ports/webassembly/Makefile:38-140](), [ports/webassembly/mpconfigport.h:37-68](), [ports/webassembly/main.c:76-111]()`

---

## 2. Bi-Directional Proxying Layer (`proxy_c` and `proxy_js`)

To bridge the distinct memory models and type systems of JavaScript and MicroPython, the port implements a dual-sided proxy layer:
* **`proxy_c.c` / `objjsproxy.c`**: Manages references to JavaScript objects (`mp_obj_jsproxy_t`) inside the C runtime, maintaining tracking lists (`proxy_c_ref`) and lookup dictionaries (`proxy_c_dict`) [ports/webassembly/proxy_c.c:35-124](). Attributes accessed on a `JsProxy` trigger Emscripten `EM_JS` helper functions like `lookup_attr`, `store_attr`, and function invocation handlers (`call0`, `call1`, `calln`) [ports/webassembly/objjsproxy.c:35-176]().
* **`proxy_js.js`**: Manages references to Python objects (`PyProxy`) on the JavaScript side, utilizing `proxy_js_ref`, `proxy_js_map`, and a `FinalizationRegistry` (`pyProxyFinalizationRegistry`) to automatically release Python-side references when JavaScript proxies are garbage collected [ports/webassembly/proxy_js.js:55-76]().

```mermaid
graph TD
    sub0 ["JavaScript Side"]
    sub0 -->|JS Object / Function| sub1["ports/webassembly/proxy_js.js"]
    sub1 -->|`proxy_convert_js_to_mp_obj_cside`| sub2["ports/webassembly/proxy_c.c"]
    sub2 -->|`mp_obj_jsproxy_t`| sub3["MicroPython VM"]
    
    sub3 -->|Python Object| sub4["ports/webassembly/objjsproxy.c"]
    sub4 -->|`proxy_convert_mp_to_js_obj_jsside`| sub5["ports/webassembly/proxy_js.js"]
    sub5 -->|`PyProxy` instance| sub0

    style sub2 fill:none,stroke:black,stroke-width:2px
    style sub5 fill:none,stroke:black,stroke-width:2px
```
*Diagram 2: Bi-Directional Object Proxying Architecture*

Sources: `ports/webassembly/proxy_c.c:35-124](), [ports/webassembly/proxy_js.js:27-123](), [ports/webassembly/objjsproxy.c:35-176]()`

---

## 3. High-Level JavaScript API

The high-level JavaScript API is exported by `ports/webassembly/api.js` via the `loadMicroPython()` asynchronous factory function [ports/webassembly/api.js:37-108](). It configures stdin/stdout/stderr streaming handlers, initializes memory pools, and returns an interpreter handle containing:
* `runPython(code)`: Executes synchronous MicroPython code [ports/webassembly/api.js:136-149]().
* `runPythonAsync(code)`: Executes asynchronous code, supporting top-level `await` and promise resolution [ports/webassembly/api.js:150-167]().
* `pyimport(name)`: Imports a Python module and returns a proxied handle [ports/webassembly/api.js:91-100]().
* `registerJsModule(name, module)`: Registers a JavaScript object to be importable directly from Python via `import name` [ports/webassembly/api.js:124-134]().

Sources: `ports/webassembly/api.js:37-185]()`

---

## 4. Asyncio and Promise Integration

The port features a custom `asyncio` runtime (`ports/webassembly/asyncio/core.py`) tailored for JavaScript and WebAssembly concurrency models [ports/webassembly/asyncio/core.py:1-8](). 

Key components include:
* **`ThenableEvent`**: Wraps JavaScript Promises / Thenables (`thenable.then(self.set, self.cancel)`) to yield control back to the MicroPython task queue while awaiting asynchronous JavaScript operations (such as `js.fetch`) [ports/webassembly/asyncio/core.py:80-116]().
* **`_run_iter()`**: Manages the event loop task queue (`_task_queue`), scheduling timeouts via browser/Node.js `setTimeout` (`_schedule_run_iter`) when execution delays are required [ports/webassembly/asyncio/core.py:123-150]().

```mermaid
graph TD
    sub0 ["MicroPython Coroutine"] -->|Awaits JS Promise| sub1["ports/webassembly/asyncio/core.py:ThenableEvent"]
    sub1 -->|Registers callbacks| sub2["JavaScript Promise / Thenable"]
    sub2 -->|Resolves / Rejects| sub1
    sub1 -->|`_task_queue.push(waiting)`| sub3["ports/webassembly/asyncio/core.py:_run_iter"]
    sub3 -->|Resumes Task Execution| sub0

    style sub1 fill:none,stroke:black,stroke-width:2px
    style sub3 fill:none,stroke:black,stroke-width:2px
```
*Diagram 3: Asyncio Promise Interoperability Flow*

Sources: `ports/webassembly/asyncio/core.py:1-198]()`

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ports/esp32/Makefile](ports/esp32/Makefile)
- [ports/rp2/Makefile](ports/rp2/Makefile)
- [ports/rp2/README.md](ports/rp2/README.md)
- [py/manifest.cmake](py/manifest.cmake)
- [py/manifest.mk](py/manifest.mk)
- [py/mkenv.mk](py/mkenv.mk)
- [py/mkrules.cmake](py/mkrules.cmake)
- [py/mkrules.mk](py/mkrules.mk)
- [py/nlr.c](py/nlr.c)
- [py/nlr.h](py/nlr.h)
- [py/nlrloong64.c](py/nlrloong64.c)
- [py/nlrrv32.c](py/nlrrv32.c)
- [py/nlrrv64.c](py/nlrrv64.c)
- [py/py.cmake](py/py.cmake)
- [py/py.mk](py/py.mk)
- [py/usermod.cmake](py/usermod.cmake)
- [py/verbose.mk](py/verbose.mk)

</details>



MicroPython's build system orchestrates the compilation of the core interpreter and port-specific code into executable firmware binaries. It handles configuration management across diverse hardware architectures, processes special MicroPython constructs like interned strings (QSTRs) and dynamic module definitions, freezes Python bytecode into firmware images, and coordinates external build tools such as CMake and GNU Make.

As a parent page, this section provides a high-level architectural overview of the build infrastructure. For deep technical details, see the respective child pages:
- [Build Process and Tools](#5.1) — Core build process, makefiles, CMake rules, build orchestration, and autobuild scripts.
- [Configuration System](#5.2) — Multi-layered configuration hierarchy using `mpconfigport.h`, `mpconfigboard.h`, and ROM feature levels.
- [QSTR and Module Management](#5.3) — String interning (QSTR) pipeline, module definitions, frozen manifests, and user C modules.

## Architecture and Build Flow

The build infrastructure combines standard GNU Make environments (`[py/mkenv.mk](), [py/mkrules.mk]()`) with CMake wrappers used by ports such as RP2 (`[ports/rp2/Makefile]()`) and ESP32 (`[ports/esp32/Makefile]()`). Before compiling C source files into object files, the build system executes preprocessing scripts to generate header files for versioning, QSTRs, and module registries (`[py/py.mk]()`).

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        CoreConfig["py/mpconfig.h"]
        PortConfig["mpconfigport.h"]
        BoardConfig["mpconfigboard.h"]
    end
    
    subgraph "Build Infrastructure"
        MakeEnv["py/mkenv.mk"]
        PyMk["py/py.mk"]
        MkRules["py/mkrules.mk"]
    end
    
    subgraph "Code Generation Tools"
        QStrPy["makeqstrdefs.py"]
        ManifestPy["makemanifest.py"]
        MpyCross["mpy-cross"]
    end
    
    PortConfig --> PyMk
    BoardConfig --> PyMk
    MakeEnv --> PyMk
    PyMk --> MkRules
    MkRules --> QStrPy
    MkRules --> ManifestPy
    ManifestPy --> MpyCross
```

Sources: [py/mkenv.mk](), [py/py.mk](), [py/mkrules.mk](), [py/makeqstrdefs.py](), [tools/makemanifest.py]()

---

## 5.1. Build Process and Tools

The build process relies on GNU Make rules (`[py/mkrules.mk]()`) or CMake modules (`[py/mkrules.cmake]()`) to manage dependencies, invoke the C preprocessor, and compile core source files listed in `[py/py.cmake]()`. Ports provide wrapper Makefiles (such as `[ports/rp2/Makefile]()` and `[ports/esp32/Makefile]`) that delegate build targets to CMake while handling board selection, variable passing, and submodule verification.

Auxiliary tools like `mpy-cross` (`[py/mkenv.mk]()`) are built automatically to compile Python source files into compact `.mpy` bytecode for embedding.

For details, see [Build Process and Tools](#5.1).

Sources: [py/mkrules.mk:1-190](), [py/mkrules.cmake:1-100](), [py/py.cmake:1-150](), [ports/rp2/Makefile:1-88](), [ports/esp32/Makefile:1-118]()

---

## 5.2. Configuration System

MicroPython uses a hierarchical configuration system to enable or disable features, adjust memory limits, and target specific hardware capabilities. Core defaults are defined in `py/mpconfig.h`, which are overridden or specialized by port-specific headers (`mpconfigport.h`), board definitions (`mpconfigboard.h`), and optional variant files (`mpconfigvariant.mk`).

Feature levels and memory parameters (such as heap sizes and garbage collection limits) are controlled via C preprocessor macros passed consistently through both Makefile and CMake build paths (`[py/mkrules.cmake:21-58]()`).

For details, see `[Configuration System](#5.2)`.

Sources: [py/mkrules.cmake:21-58](), [ports/unix/mpconfigport.h:26-35](), [ports/windows/mpconfigport.h:27-31]()

---

## 5.3. QSTR and Module Management

Efficient execution and dynamic extension require specialized preprocessing passes. The QSTR (Quoted String) system (`[py/makeqstrdefs.py]()`) scans source files during preprocessing to intern strings into a unified global table (`[py/mkrules.mk:142-169]()`). Similarly, module definitions registered via `MP_REGISTER_MODULE` are collected into `moduledefs.h` (`[py/mkrules.mk:160-169]()`).

Frozen manifests (`[tools/makemanifest.py]()`) and user C modules (`[py/usermod.cmake]()`) allow developers to bundle custom Python scripts and C/C++ extensions directly into the compiled firmware image.

For details, see [QSTR and Module Management](#5.3).

Sources: [py/mkrules.mk:142-170](), [py/makeqstrdefs.py:95-172](), [py/usermod.cmake:1-73](), [tools/makemanifest.py:70-212]()

---

# Page: Build Process and Tools

# Build Process and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/conf.py](docs/conf.py)
- [docs/library/stm.rst](docs/library/stm.rst)
- [docs/reference/manifest.rst](docs/reference/manifest.rst)
- [docs/templates/layout.html](docs/templates/layout.html)
- [ports/cc3200/FreeRTOS/Source/tasks.c](ports/cc3200/FreeRTOS/Source/tasks.c)
- [ports/cc3200/tools/uniflash.py](ports/cc3200/tools/uniflash.py)
- [ports/cc3200/tools/update-wipy.py](ports/cc3200/tools/update-wipy.py)
- [ports/esp32/Makefile](ports/esp32/Makefile)
- [ports/esp32/boards/ESP32_GENERIC/board.json](ports/esp32/boards/ESP32_GENERIC/board.json)
- [ports/esp32/boards/ESP32_GENERIC_C3/board.json](ports/esp32/boards/ESP32_GENERIC_C3/board.json)
- [ports/esp32/boards/ESP32_GENERIC_S2/board.json](ports/esp32/boards/ESP32_GENERIC_S2/board.json)
- [ports/esp32/boards/LOLIN_S2_MINI/board.json](ports/esp32/boards/LOLIN_S2_MINI/board.json)
- [ports/esp32/boards/UM_FEATHERS2/board.json](ports/esp32/boards/UM_FEATHERS2/board.json)
- [ports/esp32/boards/UM_FEATHERS2NEO/board.json](ports/esp32/boards/UM_FEATHERS2NEO/board.json)
- [ports/esp32/boards/UM_TINYPICO/board.json](ports/esp32/boards/UM_TINYPICO/board.json)
- [ports/esp32/boards/UM_TINYS2/board.json](ports/esp32/boards/UM_TINYS2/board.json)
- [ports/esp32/boards/deploy.md](ports/esp32/boards/deploy.md)
- [ports/nrf/examples/powerup.py](ports/nrf/examples/powerup.py)
- [ports/rp2/Makefile](ports/rp2/Makefile)
- [ports/rp2/README.md](ports/rp2/README.md)
- [ports/stm32/boards/NUCLEO_WL55/mpconfigboard.h](ports/stm32/boards/NUCLEO_WL55/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_WL55/pins.csv](ports/stm32/boards/NUCLEO_WL55/pins.csv)
- [ports/stm32/make-stmconst.py](ports/stm32/make-stmconst.py)
- [ports/stm32/modstm.c](ports/stm32/modstm.c)
- [ports/stm32/subghz.c](ports/stm32/subghz.c)
- [ports/stm32/subghz.h](ports/stm32/subghz.h)
- [py/manifest.cmake](py/manifest.cmake)
- [py/manifest.mk](py/manifest.mk)
- [py/mkenv.mk](py/mkenv.mk)
- [py/mkrules.cmake](py/mkrules.cmake)
- [py/mkrules.mk](py/mkrules.mk)
- [py/nlr.c](py/nlr.c)
- [py/nlr.h](py/nlr.h)
- [py/nlrloong64.c](py/nlrloong64.c)
- [py/nlrrv32.c](py/nlrrv32.c)
- [py/nlrrv64.c](py/nlrrv64.c)
- [py/py.cmake](py/py.cmake)
- [py/py.mk](py/py.mk)
- [py/usermod.cmake](py/usermod.cmake)
- [py/verbose.mk](py/verbose.mk)
- [tests/tools/test_manifestfile.py](tests/tools/test_manifestfile.py)
- [tools/autobuild/autobuild.sh](tools/autobuild/autobuild.sh)
- [tools/autobuild/build-boards.sh](tools/autobuild/build-boards.sh)
- [tools/autobuild/remove_old_firmware.py](tools/autobuild/remove_old_firmware.py)
- [tools/file2h.py](tools/file2h.py)
- [tools/insert-usb-ids.py](tools/insert-usb-ids.py)
- [tools/makemanifest.py](tools/makemanifest.py)
- [tools/manifestfile.py](tools/manifestfile.py)
- [tools/mpremote/.gitignore](tools/mpremote/.gitignore)
- [tools/mpremote/LICENSE](tools/mpremote/LICENSE)
- [tools/mpremote/mpremote.py](tools/mpremote/mpremote.py)
- [tools/mpremote/mpremote/__init__.py](tools/mpremote/mpremote/__init__.py)
- [tools/mpremote/pyproject.toml](tools/mpremote/pyproject.toml)
- [tools/mpremote/requirements.txt](tools/mpremote/requirements.txt)
- [tools/pydfu.py](tools/pydfu.py)
- [tools/uf2conv.py](tools/uf2conv.py)
- [tools/uf2families.json](tools/uf2families.json)

</details>



The MicroPython build process is responsible for compiling the MicroPython firmware for various target platforms. It handles everything from building the cross-compiler to generating header files, compiling the core Python interpreter, and creating the final firmware with optional frozen Python modules.

## Overview

MicroPython's build system consists of Makefiles and Python scripts that work together to compile the firmware. There are two main build frameworks:

1. **Make-based system** - Used by most ports, including Unix and STM32 (`ports/esp32/Makefile`, `ports/rp2/Makefile`)
2. **CMake-based system** - Used by newer ports like RP2 and ESP32 (`py/mkrules.cmake`)

Both systems follow similar patterns and use the same tools for processing QSTRs (interned strings) and frozen code (`tools/makemanifest.py`).

```mermaid
graph TD
    Start["BuildProcessStart"] --> BuildMpyCross["BuildMpyCrossCompiler"]
    BuildMpyCross --> GenHeaders["GenHeaders\n(mpversion.h qstrdefs.generated.h)"]
    GenHeaders --> CompileCore["CompileMicroPythonCore\n(py/py.mk)"]
    CompileCore --> CompileExtmod["CompileExtendedModules\n(extmod/)"]
    CompileExtmod --> PortSpecific["PortSpecificCompilation\n(ports/X/)"]
    
    subgraph "FrozenCodeProcessing"
        FrozenManifest["ProcessFrozenManifest\n(tools/makemanifest.py)"] --> FrozenCompile["CompileToMpy\n(mpy-cross)"]
        FrozenCompile --> FrozenEmbed["EmbedInFirmware"]
    end
    
    PortSpecific --> Frozen{"FrozenCodeEnabled?"}
    Frozen -- Yes --> FrozenManifest
    Frozen -- No --> Link["LinkObjects"]
    FrozenEmbed --> Link
    
    Link --> Output["FinalFirmware"]
```

Sources: [py/mkrules.mk](), [tools/autobuild/autobuild.sh]()

## Makefile Structure

The MicroPython build system uses a structured Makefile approach across core components and ports:

```mermaid
graph TD
    mkenv["py/mkenv.mk\n(EnvironmentSetup)"] --> py["py/py.mk\n(CorePythonFiles)"]
    py --> mkrules["py/mkrules.mk\n(BuildRules)"]
    mkrules --> portmk["ports/esp32/Makefile\n(PortSpecificRules)"]
    
    cmake["py/py.cmake\n(CorePythonFiles)"] --> mkrulescmake["py/mkrules.cmake\n(BuildRules)"]
    mkrulescmake --> portcmake["ports/rp2/Makefile\n(PortSpecificRules)"]
    
    subgraph "MakeBasedSystem"
        mkenv
        py
        mkrules
        portmk
    end
    
    subgraph "CMakeBasedSystem"
        cmake
        mkrulescmake
        portcmake
    end
```

Sources: [ports/esp32/Makefile](), [py/py.mk](), [py/mkrules.mk](), [py/mkrules.cmake](), [ports/rp2/Makefile]()

## Build Environment

The build environment is set up by `py/mkenv.mk`, which defines default tools, paths, and variables:

```
# Default settings from py/mkenv.mk
PY_SRC ?= $(TOP)/py
BUILD ?= build

# Tools
CC = $(CROSS_COMPILE)gcc
LD = $(CROSS_COMPILE)ld
PYTHON = python3
```

These settings provide the foundation for the build process, defining the compiler, linker, and other tools needed for building. The environment also sets up important paths like `MPY_LIB_DIR` for the micropython-lib repository and `MICROPY_MPYCROSS` for the cross-compiler.

Sources: [tools/autobuild/autobuild.sh:1-37]()

## Key Components

### mpy-cross Compiler

The `mpy-cross` tool is a cross-compiler that compiles Python (.py) files to MicroPython bytecode (.mpy) files. It's built first in the build process:

```bash
make -C mpy-cross
```

This creates the `mpy-cross` executable (or `mpy-cross.exe` on Windows) which runs on the host machine and is used later to compile Python files for freezing into the firmware. The build system automatically checks for and builds mpy-cross when needed (`tools/makemanifest.py`).

```mermaid
graph TD
    FrozenCode["FrozenCodeProcessing"] --> CheckMpyCross["CheckIfMpyCrossExists"]
    CheckMpyCross -- "No" --> BuildMpyCross["BuildMpyCross"]
    CheckMpyCross -- "Yes" --> UseMpyCross["UseExistingMpyCross"]
    BuildMpyCross --> UseMpyCross
    UseMpyCross --> CompilePy["CompilePyToMpy"]
```

Sources: [tools/makemanifest.py:31-36](), [tools/autobuild/autobuild.sh:64-66]()

### QSTR Processing

QSTRs (interned strings) are an essential part of MicroPython's memory optimization. The build process extracts all QSTR definitions from the source code and processes them to generate header files (`py/mkrules.mk`, `py/mkrules.cmake`).

```mermaid
graph TD
    QSTRInputs["SourceFiles\n(.c .h)"] --> Preprocess["CPreprocessor"]
    Preprocess --> ExtractQSTR["ExtractQSTRDefinitions\n(makeqstrdefs.py pp)"]
    ExtractQSTR --> SplitQSTR["SplitQSTRsByFile\n(makeqstrdefs.py split)"]
    SplitQSTR --> CollectQSTR["CollectAllQSTRs\n(makeqstrdefs.py cat)"]
    CollectQSTR --> PreprocessQSTR["PreprocessQSTRDefinitions"]
    PreprocessQSTR --> GenerateQSTRData["GenerateQSTRData\n(makeqstrdata.py)"]
    GenerateQSTRData --> HeaderOutput["qstrdefs.generated.h"]
```

The QSTR processing happens in several stages:
1. `makeqstrdefs.py pp` preprocesses source files to extract QSTR definitions [py/mkrules.mk:147-149]()
2. These are split by file using `py/makeqstrdefs.py split qstr` [py/mkrules.mk:151-154]()
3. The split files are collected with `py/makeqstrdefs.py cat qstr` [py/mkrules.mk:156-159]()
4. The collected QSTRs are preprocessed again [py/mkrules.cmake:152-160]()
5. `makeqstrdata.py` generates the final header file with all QSTR definitions [py/mkrules.cmake:162-168]()

Sources: [py/mkrules.mk:147-159](), [py/mkrules.cmake:125-168]()

### Module Definitions

The build process extracts module definitions (using `MP_REGISTER_MODULE` macros) from the source code to generate `moduledefs.h`, which lists all registered modules (`py/mkrules.mk`, `py/mkrules.cmake`).

```mermaid
graph TD
    SourceFiles["SourceFiles"] --> ExtractModules["ExtractModuleRegistrations\n(makeqstrdefs.py)"]
    ExtractModules --> SplitModules["SplitModulesByFile\n(makeqstrdefs.py split module)"]
    SplitModules --> CollectModules["CollectAllModules\n(makeqstrdefs.py cat module)"]
    CollectModules --> GenerateModuleDefs["GenerateModuleDefinitions"]
    GenerateModuleDefs --> ModuleDefsHeader["moduledefs.h"]
```

This process allows modules to be automatically included in the MicroPython runtime via the `MICROPY_REGISTERED_MODULES` macro without having to manually register them in a central location.

Sources: [py/mkrules.mk:160-169](), [py/mkrules.cmake:170-182]()

### Frozen Code

Frozen code allows Python modules to be embedded directly in the firmware, saving RAM and improving startup time. The frozen code system uses manifest files to specify which Python files should be frozen (`tools/makemanifest.py`, `tools/manifestfile.py`).

```mermaid
graph TD
    Manifest["ManifestFile\n(manifest.py)"] --> MakeManifest["makemanifest.py"]
    PythonFiles["PythonFiles (.py)"] --> MpyCross["mpy-cross"]
    MpyCross --> MPYFiles["MPYFiles (.mpy)"]
    MakeManifest --> ProcessPY["ProcessPyFiles\n(KIND_FREEZE_AS_STR or KIND_FREEZE_AS_MPY)"]
    MakeManifest --> ProcessMPY["ProcessMpyFiles\n(KIND_FREEZE_MPY)"]
    MPYFiles --> ProcessMPY
    PythonFiles --> ProcessPY
    ProcessPY --> FrozenContent["frozen_content.c"]
    ProcessMPY --> FrozenContent
    FrozenContent --> Build["BuildProcess"]
```

The frozen code processing involves parsing the manifest file via `tools/makemanifest.py` [tools/makemanifest.py:125-172](), compiling Python files to bytecode using `mpy-cross` [tools/makemanifest.py:183-186](), and embedding bytecode into the firmware (`tools/manifestfile.py`).

Sources: [tools/makemanifest.py:73-122](), [tools/manifestfile.py:47-62]()

## Build Flow

Here are the key steps in the build process:

1. **Set up environment** - Define variables and tools via `py/mkenv.mk`
2. **Build mpy-cross** - Compile the cross-compiler for the host system
3. **Generate headers** - Process QSTRs, module definitions, and version headers (`mpversion.h`, `qstrdefs.generated.h`, `moduledefs.h`, `root_pointers.h`)
4. **Compile core Python files** - Compile the core Python interpreter files from `py/` (`py/py.mk`)
5. **Compile extmod files** - Compile extended modules from `extmod/`
6. **Process frozen code** (if enabled) - Process manifest, compile Python files, generate frozen code (`tools/makemanifest.py`)
7. **Compile port-specific files** - Compile port-specific code from `ports/X/`
8. **Link everything** - Link all object files to produce the final firmware

```mermaid
graph TD
    Setup["1.SetupEnvironment"] --> MpyCross["2.BuildMpyCross"]
    MpyCross --> Headers["3.GenerateHeaders"]
    Headers --> CorePy["4.CompileCorePython\n(py/py.mk)"]
    CorePy --> ExtMod["5.CompileExtendedModules"]
    ExtMod --> FrozenCheck{"6.FrozenCodeEnabled?"}
    FrozenCheck -- Yes --> ProcessFrozen["ProcessFrozenCode\n(manifest.py)"]
    FrozenCheck -- No --> PortSpecific["7.CompilePortSpecificCode"]
    ProcessFrozen --> PortSpecific
    PortSpecific --> Link["8.LinkObjects"]
    Link --> Firmware["FinalFirmware"]
```

Sources: [py/py.mk:1-105](), [py/mkrules.mk:17-29]()

## Port-Specific Builds

Each port has its own specific build requirements and process managed via Makefiles or CMake scripts.

### STM32 Port

The STM32 port builds firmware for STM32 microcontrollers using the ARM GCC toolchain and handles DFU flashing utilities (`tools/pydfu.py`, `ports/stm32/make-stmconst.py`).

```bash
# Build for a specific board
make -C ports/stm32 BOARD=PYBV11
```

The output is a firmware file (`.hex` or `.dfu`) that can be flashed to the microcontroller.

Sources: [tools/pydfu.py:7-22](), [ports/stm32/make-stmconst.py:1-10]()

### ESP32 Port

The ESP32 port uses the ESP-IDF framework and CMake wrappers (`ports/esp32/Makefile`).

```bash
make -C ports/esp32 submodules
make -C ports/esp32 BOARD=ESP32_GENERIC
```

The ESP32 build process initializes submodules and invokes `idf.py` through `ports/esp32/Makefile` [ports/esp32/Makefile:72-85]().

Sources: [ports/esp32/Makefile:1-118]()

### RP2 Port

The RP2 port uses CMake with the Raspberry Pi Pico SDK (`ports/rp2/Makefile`).

```bash
make -C ports/rp2 submodules
make -C ports/rp2
```

The output is a `firmware.uf2` file generated in the build directory [ports/rp2/Makefile:70-74]().

Sources: [ports/rp2/Makefile:1-88]()

## Autobuild Scripts

MicroPython provides automated build scripts under `tools/autobuild/` to batch-build firmware for multiple boards across different ports (`tools/autobuild/autobuild.sh`, `tools/autobuild/build-boards.sh`).

```mermaid
graph TD
    AutoBuild["autobuild.sh"] --> SourceBoards["source build-boards.sh"]
    SourceBoards --> BuildBoardsFn["build_boards()\n(Find all board.json files)"]
    BuildBoardsFn --> BuildBoard["build_board()\n(Iterate variants and execute make)"]
    BuildBoard --> CopyArtefacts["copy_artefacts()\n(Collect .dfu .hex .uf2 .bin)"]
```

The autobuild orchestration script iterates through target ports, handles git repository states, executes board builds via `build_board` [tools/autobuild/build-boards.sh:37-74](), and packages binaries into destination release paths.

Sources: [tools/autobuild/autobuild.sh:1-126](), [tools/autobuild/build-boards.sh:1-140]()

## Customizing the Build

The build process can be customized using environment variables and flags passed to `make` or `cmake`:
- `CFLAGS_EXTRA` - Extra C compiler flags [py/mkrules.cmake:81-86]()
- `FROZEN_MANIFEST` - Path to a frozen manifest file [ports/esp32/Makefile:54-56]()
- `USER_C_MODULES` - Path to user C modules [ports/esp32/Makefile:48-50]()
- `BOARD` - Target board name [ports/esp32/Makefile:14]()
- `BOARD_VARIANT` - Board variant identifier [ports/esp32/Makefile:27-31]()
- `MICROPY_PREVIEW_VERSION_2` - Enable breaking/in-progress features [ports/esp32/Makefile:62-64]()

Sources: [ports/esp32/Makefile:48-64](), [py/mkrules.cmake:81-86]()

## User C Modules

User C modules are integrated into the build through `py/py.mk`, which scans directories listed in `USER_C_MODULES` for `micropython.mk` files and sets up include paths and build targets [py/py.mk:50-103]().

Sources: [py/py.mk:26-103]()

## Conclusion

The MicroPython build process is a robust infrastructure supporting multiple toolchains, automated manifest processing, string interning, and cross-compilation across diverse embedded microcontroller ports.

Sources: [py/py.mk](), [py/mkrules.mk](), [tools/autobuild/autobuild.sh]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/select.rst](docs/library/select.rst)
- [docs/library/sys.rst](docs/library/sys.rst)
- [extmod/modselect.c](extmod/modselect.c)
- [ports/unix/variants/mpconfigvariant_common.h](ports/unix/variants/mpconfigvariant_common.h)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/bytearray_byte_operations.py](tests/basics/bytearray_byte_operations.py)
- [tests/basics/bytes_find.py](tests/basics/bytes_find.py)
- [tests/basics/bytes_index.py](tests/basics/bytes_index.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/string_find.py](tests/basics/string_find.py)
- [tests/basics/string_index.py](tests/basics/string_index.py)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)
- [tests/extmod/select_ipoll.py](tests/extmod/select_ipoll.py)
- [tests/extmod/select_poll_basic.py](tests/extmod/select_poll_basic.py)
- [tests/extmod/select_poll_custom.py](tests/extmod/select_poll_custom.py)
- [tests/extmod/select_poll_custom.py.exp](tests/extmod/select_poll_custom.py.exp)
- [tests/extmod/select_poll_eintr.py](tests/extmod/select_poll_eintr.py)
- [tests/extmod/select_poll_eintr.py.exp](tests/extmod/select_poll_eintr.py.exp)
- [tests/extmod/select_poll_fd.py](tests/extmod/select_poll_fd.py)
- [tests/extmod/select_poll_udp.py](tests/extmod/select_poll_udp.py)
- [tests/extmod/socket_udp_nonblock.py](tests/extmod/socket_udp_nonblock.py)
- [tests/extmod/tls_noleak.py](tests/extmod/tls_noleak.py)
- [tests/extmod/tls_threads.py](tests/extmod/tls_threads.py)
- [tests/extmod/vfs_fat_ilistdir_del.py](tests/extmod/vfs_fat_ilistdir_del.py)
- [tests/extmod/vfs_lfs_ilistdir_del.py](tests/extmod/vfs_lfs_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_del.py](tests/extmod/vfs_posix_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py](tests/extmod/vfs_posix_ilistdir_filter.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py.exp](tests/extmod/vfs_posix_ilistdir_filter.py.exp)

</details>



The MicroPython configuration system provides mechanisms for customizing and adapting firmware across ports (`mpconfigport.h`), boards (`mpconfigboard.h`), and ROM feature levels (`py/mpconfig.h`). This page covers the configuration hierarchy, feature levels, build system integration, and runtime configuration flags.

## Overview of Configuration Hierarchy

MicroPython configuration follows a layered override mechanism where core defaults in `py/mpconfig.h` are progressively specialized by port-level headers, common board files, and specific board definitions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CoreDefaults"] --> B["PortSettings"]
        B --> C["BoardFamilyCommon"]
        C --> D["BoardSpecificConfig"]
    end
    subgraph "CodeEntitySpace"
        E["py/mpconfig.h"] --> F["ports/stm32/mpconfigport.h"]
        F --> G["ports/stm32/mpconfigboard_common.h"]
        G --> H["boards/PYBV10/mpconfigboard.h"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Figure 1: Configuration Hierarchy bridging Natural Language Space to Code Entity Space.*

Sources: [py/mpconfig.h:71-106](), [ports/stm32/mpconfigport.h:27-32]()

## Configuration Files and Their Roles

MicroPython utilizes several categories of configuration files during compilation:

- **Core Defaults (`py/mpconfig.h`)**: Defines platform-independent default settings for the core runtime, memory allocation, object representation, and fallback macros [py/mpconfig.h:71-106]().
- **Port Configuration (`mpconfigport.h`)**: Located under each port directory (e.g., `ports/stm32/mpconfigport.h` or `ports/esp32/mpconfigport.h`), this file configures port-specific capabilities, memory limits, and default ROM feature levels [py/mpconfig.h:71-103]().
- **Board Configuration (`mpconfigboard.h`)**: Located in board subdirectories (e.g., `boards/PYBV10/mpconfigboard.h`), this defines target-specific hardware mappings, crystal frequencies, pin configurations, and flash storage layouts.

Sources: [py/mpconfig.h:71-106]()

## ROM Feature Levels

To target devices with highly constrained flash memory, MicroPython defines discrete ROM feature levels in `py/mpconfig.h`. These levels automatically enable or disable predefined sets of features.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MinimumFeatures"] --> B["CoreFeatures"]
        B --> C["BasicFeatures"]
        C --> D["ExtraFeatures"]
        D --> E["FullFeatures"]
        E --> F["Everything"]
    end
    subgraph "CodeEntitySpace"
        G["MICROPY_CONFIG_ROM_LEVEL_MINIMUM"] --> H["MICROPY_CONFIG_ROM_LEVEL_CORE_FEATURES"]
        H --> I["MICROPY_CONFIG_ROM_LEVEL_BASIC_FEATURES"]
        I --> J["MICROPY_CONFIG_ROM_LEVEL_EXTRA_FEATURES"]
        J --> K["MICROPY_CONFIG_ROM_LEVEL_FULL_FEATURES"]
        K --> L["MICROPY_CONFIG_ROM_LEVEL_EVERYTHING"]
    end
    A -.-> G
    B -.-> H
    C -.-> I
    D -.-> J
    E -.-> K
    F -.-> L
```
*Figure 2: ROM Feature Levels from Natural Language Space to Code Entity Space.*

The available ROM levels defined in `py/mpconfig.h` are:
- `MICROPY_CONFIG_ROM_LEVEL_MINIMUM` (`0`): Disables all optional features for minimal builds [py/mpconfig.h:84-85]().
- `MICROPY_CONFIG_ROM_LEVEL_CORE_FEATURES` (`10`): Enables only core features for highly constrained flash devices like STM32L072 [py/mpconfig.h:86-87]().
- `MICROPY_CONFIG_ROM_LEVEL_BASIC_FEATURES` (`20`): Enables common features for small on-device flash such as STM32F411 [py/mpconfig.h:88-89]().
- `MICROPY_CONFIG_ROM_LEVEL_EXTRA_FEATURES` (`30`): Enables convenience features for medium flash devices like STM32F405 [py/mpconfig.h:90-91]().
- `MICROPY_CONFIG_ROM_LEVEL_FULL_FEATURES` (`40`): Enables all common features for large or external flash targets (RP2, Unix) [py/mpconfig.h:92-93]().
- `MICROPY_CONFIG_ROM_LEVEL_EVERYTHING` (`50`): Enables everything for test and coverage builds [py/mpconfig.h:94-95]().

Ports and boards set `MICROPY_CONFIG_ROM_LEVEL`, which defaults to `MICROPY_CONFIG_ROM_LEVEL_CORE_FEATURES` if unspecified [py/mpconfig.h:103-106](). Helper macros like `MICROPY_CONFIG_ROM_LEVEL_AT_LEAST_CORE_FEATURES` test feature thresholds [py/mpconfig.h:108-113]().

Sources: [py/mpconfig.h:84-114]()

## Build System Integration

The build system incorporates these configuration files via Makefile or CMake logic. Configuration variables determine which source files are compiled and which headers are generated.

```mermaid
flowchart TD
    A["MakeOrCMakeInvocation"] --> B["LoadMpConfigPort"]
    B --> C["LoadMpConfigBoard"]
    C --> D["ProcessPyMk"]
    D --> E["GenerateHeaders"]
    E --> F["CompileFirmwareBinary"]
```
*Figure 3: Build System Configuration Flow.*

Sources: [py/py.mk:241-249](), [py/mkrules.mk:41-47]()

## Board Selection and Configuration

Board selection is driven by environment variables or command-line parameters (`BOARD` or `MICROPY_BOARD`), which direct the build system to include the correct board directory containing `mpconfigboard.h`, `mpconfigboard.mk` (or `.cmake`), and pin definitions [ports/stm32/Makefile:1-39](), [ports/rp2/CMakeLists.txt:27-46]().

Sources: [ports/stm32/Makefile:1-39](), [ports/rp2/CMakeLists.txt:27-46]()

## Configuration Macros and Their Impact

Configuration macros control object representation, memory allocation, and module availability. For instance, `MICROPY_OBJ_REPR` determines how `mp_obj_t` values are packed into machine words [py/mpconfig.h:126-144](). Functions like `mp_obj_get_type()` in `py/obj.c` adapt their type-checking logic based on these representation macros [py/obj.c:56-112]().

Sources: [py/mpconfig.h:126-144](), [py/obj.c:56-112]()

## Configuration Flow and Override Mechanism

Preprocessing follows a strict sequence: `py/mpconfig.h` sets defaults, `mpconfigport.h` applies port constraints, and `mpconfigboard.h` applies board-specific overrides [py/mpconfig.h:71-101](). Conditional preprocessor checks (`#ifndef`) ensure lower-priority settings do not overwrite explicit customizations [py/mpconfig.h:103-106]().

Sources: [py/mpconfig.h:71-106]()

## Generated Configuration Files

During compilation, scripts such as `py/makeqstrdefs.py`, `py/makemoduledefs.py`, and `py/make_root_pointers.py` parse configuration headers and source files to produce generated artifacts including `qstrdefs.generated.h`, `moduledefs.h`, and `root_pointers.h` [py/py.mk:245-264]().

Sources: [py/py.mk:245-264](), [py/mkrules.mk:130-172]()

## Configuration Categories

Configuration settings are grouped into functional categories:
- **Core Python**: `MICROPY_LONGINT_IMPL`, `MICROPY_ENABLE_EMERGENCY_EXCEPTION_BUF` [py/mpstate.h:188-190]()
- **Memory Management**: `MICROPY_GC_STACK_ENTRY_TYPE`, `MICROPY_ALLOC_PATH_MAX` [py/mpstate.h:138-138]()
- **Module Inclusion**: `MICROPY_PY_NETWORK`, `MICROPY_PY_BLUETOOTH` [py/runtime.h:177-179]()
- **Hardware Control**: `MICROPY_HW_ENABLE_RTC`, `MICROPY_HW_ENABLE_SDCARD` [ports/stm32/mpconfigport.h:38-146]()

Sources: [py/mpstate.h:138-190](), [ports/stm32/mpconfigport.h:38-146]()

## Runtime Configuration Effects

At runtime, initialization functions such as `mp_init()` in `py/runtime.c` check configuration macros to allocate dictionaries, configure soft reset behavior, and initialize sub-systems like VFS or the scheduler [py/runtime.c:71-195]().

Sources: [py/runtime.c:71-195]()

## Frozen Modules Configuration

Freezing Python modules into firmware is governed by `MICROPY_MODULE_FROZEN_MPY` and manifest files processed by `tools/makemanifest.py` during build orchestration [py/mkrules.mk:193-227](), [tools/makemanifest.py:1-10]().

Sources: [py/mkrules.mk:193-227](), [tools/makemanifest.py:1-10]()

## Development and Debugging Configurations

Debugging flags like `MICROPY_DEBUG_PRINTERS` and `MICROPY_STACK_CHECK` can be enabled in `mpconfigport.h` or via compiler flags (`DEBUG=1`) to activate verbose logging and stack overflow protection [ports/stm32/Makefile:177-188](), [py/py.mk:266-286]().

Sources: [ports/stm32/Makefile:177-188](), [py/py.mk:266-286]()

## Customizing the Configuration

Developers create custom board configurations by duplicating existing board directories, editing `mpconfigboard.h` for preprocessor macros, and adjusting `pins.csv` for hardware mapping [ports/stm32/Makefile:1-39]().

Sources: [ports/stm32/Makefile:1-39]()

## Cross-Platform Configuration Patterns

Ports share consistent configuration naming patterns (`MICROPY_PY_*` for modules, `MICROPY_HW_*` for board peripherals, and `MICROPY_CONFIG_ROM_LEVEL` for feature sets), ensuring cross-platform predictability [py/mpconfig.h:84-114](), [ports/stm32/mpconfigport.h:38-146]().

Sources: [py/mpconfig.h:84-114](), [ports/stm32/mpconfigport.h:38-146]()

---

# Page: QSTR and Module Management

# QSTR and Module Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/develop/cmodules.rst](docs/develop/cmodules.rst)
- [examples/usercmodule/cexample/examplemodule.c](examples/usercmodule/cexample/examplemodule.c)
- [examples/usercmodule/cexample/micropython.mk](examples/usercmodule/cexample/micropython.mk)
- [examples/usercmodule/cppexample/examplemodule.c](examples/usercmodule/cppexample/examplemodule.c)
- [examples/usercmodule/subpackage/README.md](examples/usercmodule/subpackage/README.md)
- [examples/usercmodule/subpackage/micropython.cmake](examples/usercmodule/subpackage/micropython.cmake)
- [examples/usercmodule/subpackage/micropython.mk](examples/usercmodule/subpackage/micropython.mk)
- [examples/usercmodule/subpackage/modexamplepackage.c](examples/usercmodule/subpackage/modexamplepackage.c)
- [examples/usercmodule/subpackage/qstrdefsexamplepackage.h](examples/usercmodule/subpackage/qstrdefsexamplepackage.h)
- [extmod/modwebrepl.c](extmod/modwebrepl.c)
- [extmod/modwebsocket.h](extmod/modwebsocket.h)
- [ports/cc3200/bootmgr/bootloader.mk](ports/cc3200/bootmgr/bootloader.mk)
- [ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py](ports/esp32/boards/LILYGO_TTGO_LORA32/manifest.py)
- [ports/esp32/boards/LOLIN_S2_PICO/manifest.py](ports/esp32/boards/LOLIN_S2_PICO/manifest.py)
- [ports/esp32/boards/manifest.py](ports/esp32/boards/manifest.py)
- [ports/esp8266/boards/manifest.py](ports/esp8266/boards/manifest.py)
- [ports/mimxrt/boards/manifest.py](ports/mimxrt/boards/manifest.py)
- [ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py](ports/renesas-ra/boards/RA4M1_CLICKER/manifest.py)
- [ports/renesas-ra/boards/manifest.py](ports/renesas-ra/boards/manifest.py)
- [ports/rp2/boards/manifest.py](ports/rp2/boards/manifest.py)
- [ports/stm32/boards/PYBD_SF2/manifest.py](ports/stm32/boards/PYBD_SF2/manifest.py)
- [ports/stm32/boards/PYBD_SF2/mpconfigboard.mk](ports/stm32/boards/PYBD_SF2/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF3/mpconfigboard.mk](ports/stm32/boards/PYBD_SF3/mpconfigboard.mk)
- [ports/stm32/boards/PYBD_SF6/mpconfigboard.mk](ports/stm32/boards/PYBD_SF6/mpconfigboard.mk)
- [ports/stm32/boards/manifest.py](ports/stm32/boards/manifest.py)
- [ports/stm32/boards/manifest_pyboard.py](ports/stm32/boards/manifest_pyboard.py)
- [py/builtin.h](py/builtin.h)
- [py/builtinhelp.c](py/builtinhelp.c)
- [py/builtinimport.c](py/builtinimport.c)
- [py/compile.h](py/compile.h)
- [py/emitcommon.c](py/emitcommon.c)
- [py/make_root_pointers.py](py/make_root_pointers.py)
- [py/makecompresseddata.py](py/makecompresseddata.py)
- [py/makemoduledefs.py](py/makemoduledefs.py)
- [py/makeqstrdata.py](py/makeqstrdata.py)
- [py/makeqstrdefs.py](py/makeqstrdefs.py)
- [py/makeversionhdr.py](py/makeversionhdr.py)
- [py/modarray.c](py/modarray.c)
- [py/objmodule.c](py/objmodule.c)
- [py/objmodule.h](py/objmodule.h)
- [py/qstr.c](py/qstr.c)
- [py/qstr.h](py/qstr.h)
- [py/repl.c](py/repl.c)
- [py/scope.c](py/scope.c)
- [py/scope.h](py/scope.h)
- [shared/readline/readline.c](shared/readline/readline.c)
- [tests/basics/scope_class.py](tests/basics/scope_class.py)
- [tests/basics/scope_implicit.py](tests/basics/scope_implicit.py)
- [tests/import/builtin_import.py](tests/import/builtin_import.py)
- [tests/import/import_override2.py](tests/import/import_override2.py)
- [tests/misc/cexample_class.py](tests/misc/cexample_class.py)
- [tests/misc/cexample_class.py.exp](tests/misc/cexample_class.py.exp)
- [tests/misc/cexample_module.py](tests/misc/cexample_module.py)
- [tests/misc/cexample_module.py.exp](tests/misc/cexample_module.py.exp)

</details>



This page details MicroPython's string interning system (QSTR) and module management infrastructure. These core subsystems govern how string constants are efficiently stored, indexed, and compared, as well as how built-in, frozen, extensible, and user C modules are declared, registered, and loaded at runtime.

Sources: [py/qstr.h](), [py/objmodule.c]()

## QSTR System Overview

The QSTR (interned string) system is a core optimization in MicroPython. It maps strings to small integer identifiers (`qstr`), ensuring that identical text strings are stored only once. This reduces memory footprint, speeds up comparisons (which reduce to integer checks), and optimizes attribute and dictionary lookups.

| Benefit | Description |
|---------|-------------|
| Memory Efficiency | Unique string data is stored once across pools |
| Fast Comparisons | String equality checks become fast integer comparisons (`q1 == q2`) |
| Optimized Lookups | Attribute and global dictionary lookups use QSTR IDs directly |
| ABI Compatibility | Static QSTR pools maintain deterministic ordering for `.mpy` persistent code |

Sources: [py/qstr.h:38-58](), [py/qstr.c:42-76]()

## QSTR Build Process & Code Entity Mapping

During compilation, python scripts scan source files for `MP_QSTR_` macros and generate static lookup headers.

```mermaid
flowchart TD
    subgraph Natural Language Space
        A["Python/C Source Files"] --> B["Preprocessed Source Code"]
    end
    
    subgraph Code Entity Space
        B --> C["makeqstrdefs.py"]
        C --> D["genhdr/qstrdefs.generated.h"]
        D --> E["qstr.c / mp_qstr_const_pool_static"]
    end
```

The multi-stage build pipeline executes:
1. **Preprocessing**: The C compiler preprocessor emits lines containing `MP_QSTR_` identifiers.
2. **`makeqstrdefs.py`**: Extracts and formats string tokens into individual chunk files [py/makeqstrdefs.py:17-154]().
3. **`makeqstrdata.py`**: Computes hashes using djb2 (`qstr_compute_hash`), lengths, and emits `qstrdefs.generated.h`.
4. **Compilation**: `py/qstr.c` compiles `mp_qstr_const_pool_static` and `mp_qstr_const_pool` using these generated definitions [py/qstr.c:85-170]().

Sources: [py/makeqstrdefs.py:1-154](), [py/qstr.c:64-170]()

## QSTR Implementation Details

QSTR storage is organized into linked pools (`qstr_pool_t`) supporting static ROM pools and dynamic RAM extension pools.

```mermaid
classDiagram
    class qstr_pool_t {
        +const qstr_pool_t *prev
        +size_t total_prev_len
        +size_t is_sorted
        +size_t alloc
        +size_t len
        +qstr_hash_t *hashes
        +qstr_len_t *lengths
        +const char *qstrs[]
    }
    
    qstr_pool_t --> qstr_pool_t : "prev"
```

Each pool structure (`qstr_pool_t`) holds an array of hashes, string lengths, and null-terminated string pointers [py/qstr.h:81-92](). Lookups traverse backwards through the `prev` pool pointers starting from `MP_STATE_VM(last_pool)` [py/qstr.c:182-200]().

Sources: [py/qstr.h:81-92](), [py/qstr.c:182-200]()

## Module Management System & Code Entity Mapping

MicroPython manages module resolution through a combination of built-in tables, frozen bytecode modules, VFS imports, and user C modules.

```mermaid
flowchart TD
    subgraph Natural Language Space
        A["Import Request python import mod"] --> B{"Check Loaded Modules"}
    end
    
    subgraph Code Entity Space
        B -->|"Found"| C["mp_loaded_modules_dict"]
        B -->|"Not Found"| D["mp_builtin_module_map"]
        D -->|"Found"| E["mp_obj_new_module"]
        D -->|"Not Found"| F["mp_builtin___import___default"]
    end
```

The import flow checks `mp_loaded_modules_dict` [py/objmodule.c:123-124](), queries `mp_builtin_module_map` [py/objmodule.c:149-153](), and falls back to filesystem / frozen search via `mp_builtin___import___default` [py/builtinimport.c:117-152]().

Sources: [py/objmodule.c:122-154](), [py/builtinimport.c:117-152]()

## Module Registration and Definitions

Built-in modules are registered at compile time using macros processed by `makemoduledefs.py`.

| Registration Macro | Target Table / Behavior |
|--------------------|-------------------------|
| `MP_REGISTER_MODULE` | `mp_builtin_module_map` (Static built-in modules) [py/makemoduledefs.py:23-26]() |
| `MP_REGISTER_EXTENSIBLE_MODULE` | `mp_builtin_extensible_module_map` (Can be overridden by filesystem) [py/makemoduledefs.py:23-26]() |
| `MP_REGISTER_MODULE_DELEGATION` | `mp_builtin_module_delegation_table` (Custom attribute lookup delegation) [py/objmodule.c:169-172]() |

Each module instance is encapsulated by `mp_obj_module_t`, binding a base type (`mp_type_module`) and a globals dictionary holding the module namespace [py/objmodule.c:114-144]().

Sources: [py/makemoduledefs.py:23-45](), [py/objmodule.c:114-144]()

## External and User C Modules

Users can incorporate custom C or C++ modules into firmware builds using Makefile (`micropython.mk`) or CMake (`micropython.cmake`) integration.

```mermaid
flowchart TD
    subgraph Build Configuration
        A["USER_C_MODULES Path"] --> B["micropython.mk / micropython.cmake"]
    end
    
    subgraph Source Integration
        B --> C["SRC_USERMOD_C"]
        B --> D["SRC_USERMOD_CXX"]
        C --> E["Preprocessor / makemoduledefs.py"]
        D --> E
        E --> F["Firmware Binary"]
    end
```

When `USER_C_MODULES` is specified, the build system discovers subdirectories, adds C sources to `SRC_USERMOD_C`, links usermod libraries, and automatically executes `makemoduledefs.py` to incorporate user modules into `mp_builtin_module_table`.

Sources: [docs/develop/cmodules.rst:32-90](), [py/makemoduledefs.py:34-45]()

---

# Page: Extended Modules

# Extended Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extmod/extmod.cmake](extmod/extmod.cmake)
- [extmod/extmod.mk](extmod/extmod.mk)
- [extmod/machine_mem.c](extmod/machine_mem.c)
- [extmod/modmachine.c](extmod/modmachine.c)
- [extmod/modmachine.h](extmod/modmachine.h)
- [ports/esp32/main/CMakeLists.txt](ports/esp32/main/CMakeLists.txt)
- [ports/unix/coverage_backup.c](ports/unix/coverage_backup.c)
- [ports/unix/modmachine.c](ports/unix/modmachine.c)
- [tests/extmod/machine1.py](tests/extmod/machine1.py)
- [tests/extmod/machine_mem_backup.py](tests/extmod/machine_mem_backup.py)
- [tests/extmod/machine_mem_backup.py.exp](tests/extmod/machine_mem_backup.py.exp)

</details>



Extended modules in MicroPython provide optional functionality beyond the core language runtime [extmod/extmod.mk:1-76](). Located primarily in the `extmod/` directory, these modules cover hardware control, networking, Bluetooth communication, filesystems, USB device stacks, and utility libraries. They are designed to be modular and configurable, allowing ports to selectively include only what is needed to fit within target memory constraints.

For build integration details, see [Build System](#5), and for core architecture, see [Core Architecture](#2).

## Architecture and Organization

Extended modules bridge the core VM with hardware ports and external libraries. They are enabled via configuration flags in `mpconfigport.h` and wired into the build via makefile fragments (`extmod/extmod.mk`) and CMake components (`extmod/extmod.cmake`).

```mermaid
graph TD
    subgraph "Extended Modules Big Picture"
        Core["MicroPython Core Runtime"]
        ExtMod["extmod/ (Extended Modules Layer)"]
        Net["Network Stack & lwIP"]
        BT["Bluetooth (NimBLE / BTstack)"]
        Periph["Peripheral Drivers (ADC, SPI, I2C, UART)"]
        VFS["Filesystems & Storage (FAT, littlefs, VFS)"]
        USB["USB Device Support (TinyUSB)"]
        Misc["Graphics & Utils (framebuf, uctypes, select)"]
        
        Core --> ExtMod
        ExtMod --> Net
        ExtMod --> BT
        ExtMod --> Periph
        ExtMod --> VFS
        ExtMod --> USB
        ExtMod --> Misc
    end
```

Sources: [extmod/extmod.mk:4-76](), [extmod/extmod.cmake:6-72]()

---

## 6.1 Network Stack

The network stack provides TCP/IP networking, socket abstractions, TLS encryption, and Wi-Fi/Ethernet interface drivers. It centers around lwIP integration and common network drivers (`CYW43`, `NINA-W10`, `WIZNET5K`) managed through the `network` and `socket` modules.

For deep technical details, configuration options, and driver architecture, see [Network Stack](#6.1).

Sources: [extmod/extmod.mk:32-60](), [extmod/extmod.cmake:27-57]()

---

## 6.2 Bluetooth Support

Bluetooth Low Energy (BLE) functionality is implemented via pluggable backends: Apache Mynewt NimBLE (`extmod/nimble/modbluetooth_nimble.c`) and BTstack (`extmod/btstack/modbluetooth_btstack.c`), exposed uniformly through the `bluetooth` module [extmod/extmod.mk:24](), [extmod/extmod.cmake:9-25]().

For implementation details, GATT server/client examples, and event loops, see [Bluetooth Support](#6.2).

Sources: [extmod/extmod.mk:24](), [extmod/extmod.cmake:9-25]()

---

## 6.3 Peripheral Drivers

Hardware peripheral drivers implement standard interfaces for `machine.ADC`, `machine.SPI`, `machine.I2C`, `machine.UART`, `machine.I2S`, `machine.PWM`, and `machine.WDT` [extmod/extmod.mk:5-21](), [extmod/extmod.cmake:10-24](). Shared low-level driver implementations and bus protocols reside in the top-level `drivers/` directory.

For architecture, pin mapping, and transfer protocols, see [Peripheral Drivers](#6.3).

Sources: [extmod/extmod.mk:5-21](), [extmod/extmod.cmake:10-24]()

---

## 6.4 Filesystems and Storage

MicroPython implements a Virtual Filesystem (VFS) layer (`extmod/vfs.c`) that supports backends such as `littlefs` (`extmod/vfs_lfs.c`), FAT (`extmod/vfs_fat.c`), POSIX (`extmod/vfs_posix.c`), and ROMFS (`extmod/vfs_rom.c`) [extmod/extmod.mk:62-72](), [extmod/extmod.cmake:59-69](). Block devices provide raw sector access for storage media.

For mount mechanics, block device protocols, and flash configuration, see [Filesystems and Storage](#6.4).

Sources: [extmod/extmod.mk:62-72](), [extmod/extmod.cmake:59-69]()

---

## 6.5 USB Device Support

USB device capabilities are driven by TinyUSB integration, providing a shared device stack (`extmod/machine_usb_device.c`) supporting CDC (virtual serial), MSC (mass storage), HID, and NCM networking classes [extmod/extmod.mk:20,59](), [extmod/extmod.cmake:23,56]().

For endpoint configurations, descriptor setups, and class handlers, see [USB Device Support](#6.5).

Sources: [extmod/extmod.mk:20,59](), [extmod/extmod.cmake:23,56]()

---

## 6.6 Graphics and Misc Modules

A variety of utility modules provide lightweight features: `framebuf` (`extmod/modframebuf.c`) for framebuffer graphics, `uctypes` (`extmod/moductypes.c`) for structured binary data parsing, `hashlib`, `re`, `select`, and `json` [extmod/extmod.mk:22-53](), [extmod/extmod.cmake:26-51]().

For API usage and helper module internals, see [Graphics and Misc Modules](#6.6).

Sources: [extmod/extmod.mk:22-53](), [extmod/extmod.cmake:26-51]()

---

# Page: Network Stack

# Network Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/asyncio.rst](docs/library/asyncio.rst)
- [docs/library/ssl.rst](docs/library/ssl.rst)
- [drivers/ninaw10/nina_bsp.h](drivers/ninaw10/nina_bsp.h)
- [drivers/ninaw10/nina_wifi_bsp.c](drivers/ninaw10/nina_wifi_bsp.c)
- [drivers/ninaw10/nina_wifi_drv.c](drivers/ninaw10/nina_wifi_drv.c)
- [drivers/ninaw10/nina_wifi_drv.h](drivers/ninaw10/nina_wifi_drv.h)
- [extmod/cyw43_config_common.h](extmod/cyw43_config_common.h)
- [extmod/lwip-include/lwipopts_common.h](extmod/lwip-include/lwipopts_common.h)
- [extmod/mbedtls/mbedtls_config_common.h](extmod/mbedtls/mbedtls_config_common.h)
- [extmod/modlwip.c](extmod/modlwip.c)
- [extmod/modnetwork.c](extmod/modnetwork.c)
- [extmod/modnetwork.h](extmod/modnetwork.h)
- [extmod/modsocket.c](extmod/modsocket.c)
- [extmod/modtls_axtls.c](extmod/modtls_axtls.c)
- [extmod/modtls_mbedtls.c](extmod/modtls_mbedtls.c)
- [extmod/mpbthci.h](extmod/mpbthci.h)
- [extmod/network_cyw43.c](extmod/network_cyw43.c)
- [extmod/network_esp_hosted.c](extmod/network_esp_hosted.c)
- [extmod/network_lwip.c](extmod/network_lwip.c)
- [extmod/network_ninaw10.c](extmod/network_ninaw10.c)
- [extmod/network_wiznet5k.c](extmod/network_wiznet5k.c)
- [ports/alif/cyw43_configport.h](ports/alif/cyw43_configport.h)
- [ports/alif/cyw43_port_spi.c](ports/alif/cyw43_port_spi.c)
- [ports/alif/machine_i2c.c](ports/alif/machine_i2c.c)
- [ports/alif/machine_spi.c](ports/alif/machine_spi.c)
- [ports/alif/mpbthciport.c](ports/alif/mpbthciport.c)
- [ports/alif/mpbthciport.h](ports/alif/mpbthciport.h)
- [ports/alif/mpnimbleport.c](ports/alif/mpnimbleport.c)
- [ports/alif/mpnimbleport.h](ports/alif/mpnimbleport.h)
- [ports/alif/mpuart.c](ports/alif/mpuart.c)
- [ports/alif/mpuart.h](ports/alif/mpuart.h)
- [ports/cc3200/mods/modsocket.c](ports/cc3200/mods/modsocket.c)
- [ports/esp32/modsocket.c](ports/esp32/modsocket.c)
- [ports/mimxrt/cyw43_configport.h](ports/mimxrt/cyw43_configport.h)
- [ports/mimxrt/eth.c](ports/mimxrt/eth.c)
- [ports/mimxrt/eth.h](ports/mimxrt/eth.h)
- [ports/mimxrt/hal/phy/device/phydp83825/fsl_phydp83825.c](ports/mimxrt/hal/phy/device/phydp83825/fsl_phydp83825.c)
- [ports/mimxrt/hal/phy/device/phydp83848/fsl_phydp83848.c](ports/mimxrt/hal/phy/device/phydp83848/fsl_phydp83848.c)
- [ports/mimxrt/hal/phy/device/phydp83848/fsl_phydp83848.h](ports/mimxrt/hal/phy/device/phydp83848/fsl_phydp83848.h)
- [ports/mimxrt/hal/phy/device/phydp83867/fsl_phydp83867.c](ports/mimxrt/hal/phy/device/phydp83867/fsl_phydp83867.c)
- [ports/mimxrt/hal/phy/device/phydp83867/fsl_phydp83867.h](ports/mimxrt/hal/phy/device/phydp83867/fsl_phydp83867.h)
- [ports/mimxrt/hal/phy/device/phylan8720/fsl_phylan8720.c](ports/mimxrt/hal/phy/device/phylan8720/fsl_phylan8720.c)
- [ports/mimxrt/hal/pwm_backport.c](ports/mimxrt/hal/pwm_backport.c)
- [ports/mimxrt/hal/pwm_backport.h](ports/mimxrt/hal/pwm_backport.h)
- [ports/mimxrt/led.c](ports/mimxrt/led.c)
- [ports/mimxrt/led.h](ports/mimxrt/led.h)
- [ports/mimxrt/lwip_inc/lwipopts.h](ports/mimxrt/lwip_inc/lwipopts.h)
- [ports/mimxrt/machine_led.c](ports/mimxrt/machine_led.c)
- [ports/mimxrt/machine_pwm.c](ports/mimxrt/machine_pwm.c)
- [ports/mimxrt/machine_sdcard.c](ports/mimxrt/machine_sdcard.c)
- [ports/mimxrt/mimxrt_flash.c](ports/mimxrt/mimxrt_flash.c)
- [ports/mimxrt/modmimxrt.c](ports/mimxrt/modmimxrt.c)
- [ports/mimxrt/modmimxrt.h](ports/mimxrt/modmimxrt.h)
- [ports/mimxrt/mpnetworkport.c](ports/mimxrt/mpnetworkport.c)
- [ports/mimxrt/msc_disk.c](ports/mimxrt/msc_disk.c)
- [ports/mimxrt/network_lan.c](ports/mimxrt/network_lan.c)
- [ports/mimxrt/pendsv.h](ports/mimxrt/pendsv.h)
- [ports/mimxrt/pin.c](ports/mimxrt/pin.c)
- [ports/mimxrt/sdcard.c](ports/mimxrt/sdcard.c)
- [ports/mimxrt/systick.c](ports/mimxrt/systick.c)
- [ports/mimxrt/systick.h](ports/mimxrt/systick.h)
- [ports/renesas-ra/lwip_inc/arch/cc.h](ports/renesas-ra/lwip_inc/arch/cc.h)
- [ports/renesas-ra/lwip_inc/arch/sys_arch.h](ports/renesas-ra/lwip_inc/arch/sys_arch.h)
- [ports/renesas-ra/lwip_inc/lwipopts.h](ports/renesas-ra/lwip_inc/lwipopts.h)
- [ports/renesas-ra/mpnetworkport.c](ports/renesas-ra/mpnetworkport.c)
- [ports/rp2/cyw43_configport.h](ports/rp2/cyw43_configport.h)
- [ports/rp2/lwip_inc/lwipopts.h](ports/rp2/lwip_inc/lwipopts.h)
- [ports/stm32/boards/ARDUINO_PORTENTA_H7/board_init.c](ports/stm32/boards/ARDUINO_PORTENTA_H7/board_init.c)
- [ports/stm32/cyw43_configport.h](ports/stm32/cyw43_configport.h)
- [ports/stm32/eth.c](ports/stm32/eth.c)
- [ports/stm32/eth.h](ports/stm32/eth.h)
- [ports/stm32/eth_phy.c](ports/stm32/eth_phy.c)
- [ports/stm32/eth_phy.h](ports/stm32/eth_phy.h)
- [ports/stm32/lwip_inc/lwipopts.h](ports/stm32/lwip_inc/lwipopts.h)
- [ports/stm32/mboot/Particle.h](ports/stm32/mboot/Particle.h)
- [ports/stm32/mpnetworkport.c](ports/stm32/mpnetworkport.c)
- [ports/stm32/network_lan.c](ports/stm32/network_lan.c)
- [ports/stm32/rng.c](ports/stm32/rng.c)
- [ports/stm32/rng.h](ports/stm32/rng.h)
- [ports/zephyr/modsocket.c](ports/zephyr/modsocket.c)
- [ports/zephyr/modtime.c](ports/zephyr/modtime.c)
- [shared/netutils/netutils.c](shared/netutils/netutils.c)
- [tests/extmod/tls_dtls.py](tests/extmod/tls_dtls.py)
- [tests/extmod/tls_dtls.py.exp](tests/extmod/tls_dtls.py.exp)
- [tests/multi_net/ssl_cert_rsa.py.exp](tests/multi_net/ssl_cert_rsa.py.exp)
- [tests/net_inet/ssl_cert.py.exp](tests/net_inet/ssl_cert.py.exp)

</details>



The MicroPython Network Stack provides a unified API for networking across different hardware platforms and connection types. It implements a layered architecture consisting of network interfaces, socket APIs, and hardware-specific drivers. This page describes the overall architecture, components, and implementation details of the networking subsystem.

For information about specific network interface implementations, see their respective pages such as [WLAN](4.1) or [Bluetooth Support](6.2).

## Architecture Overview

The MicroPython network stack is designed with a modular, layered architecture that provides abstraction from hardware-specific implementations while maintaining a consistent API for users (`[extmod/modnetwork.c:1-78]`).

```mermaid
graph TD
    subgraph "Application Layer"
        app["Python Application"]
    end
    
    subgraph "Network Module"
        net["network Module"] --> nic["Network Interfaces"]
        sock["socket Module"] --> sockimpl["Socket Implementation"]
    end
    
    subgraph "Protocol Layer"
        tcp["TCP/IP Stack (lwIP)"]
        ppp["PPP Protocol"]
    end
    
    subgraph "Hardware Abstraction"
        drivers["Hardware Drivers"]
    end
    
    app --> net
    app --> sock
    nic --> tcp
    nic --> ppp
    sockimpl --> tcp
    tcp --> drivers
    ppp --> drivers
```

Sources: `[extmod/modnetwork.c:1-187]()`, `[extmod/modnetwork.h:1-152]()`, `[extmod/modlwip.c:38-54]()`.

### Network Interface Registration

Network interfaces are registered with the core network module through `mod_network_register_nic()`, maintaining an internal list of active network cards (`[extmod/modnetwork.c:102-111]()`).

```mermaid
sequenceDiagram
    participant NIC as "Network Interface"
    participant NM as "Network Module"
    participant App as "Application"
    
    NIC->>NM: mod_network_register_nic()
    Note over NM: Add NIC to internal list
    App->>NM: Get registered interfaces
    NM->>App: Return interface objects
```

Sources: `[extmod/modnetwork.c:102-111]()`, `[extmod/modnetwork.h:145-150]()`.

## Network Interfaces

MicroPython supports several network interface types, each implementing a common API for configuration and connectivity (`[extmod/modnetwork.h:104-123]()`).

```mermaid
graph TD
    subgraph "Network Interfaces"
        netmod["network Module"]
        netmod --> wlan["WLAN (WiFi)"]
        netmod --> lan["LAN (Ethernet)"]
        netmod --> ppp["PPP (Serial)"]
        netmod --> nina["NINA-W10"]
        netmod --> cyw["CYW43"]
        netmod --> wiznet["WIZNET5K"]
    end
    
    wlan --> sta["STA Mode"]
    wlan --> ap["AP Mode"]
    
    lan --> eth["Ethernet Driver"]
    
    ppp --> serial["Serial Connection"]
    
    nina --> nina_sta["STA Mode"]
    nina --> nina_ap["AP Mode"]
    
    cyw --> cyw_sta["STA Mode"]
    cyw --> cyw_ap["AP Mode"]
    
    wiznet --> spi["SPI Connection"]
```

Sources: `[extmod/network_ninaw10.c:52-88]()`, `[extmod/network_cyw43.c:54-61]()`, `[extmod/network_wiznet5k.c:99-118]()`, `[extmod/modnetwork.h:76-143]()`.

### Common Interface API

All network interfaces implement a common set of methods defined either via lwIP helpers or the `mod_network_nic_protocol_t` table (`[extmod/modnetwork.h:104-123]()`):

| Method | Description |
|--------|-------------|
| `active(is_active=None)` | Get or set the active state of the interface |
| `connect(...)` | Connect to a network (WLAN in STA mode) |
| `disconnect()` | Disconnect from the current network |
| `isconnected()` | Check if the interface is connected |
| `ifconfig(...)` | Get or set the interface configuration (IP, subnet, gateway, DNS) |
| `ipconfig(...)` | Advanced IP configuration (DNS, DHCP, etc.) |
| `status()` | Get the current status of the interface |
| `scan()` | Scan for available networks (WLAN only) |
| `config(...)` | Get or set interface-specific configuration |

Sources: `[extmod/modnetwork.h:90-95]()`, `[extmod/network_cyw43.c:140-153]()`, `[extmod/network_ninaw10.c:52-60]()`.

## Socket API

MicroPython provides a BSD-like socket API similar to CPython's `socket` module, supporting TCP, UDP, and raw sockets (`[extmod/modnetwork.h:29-37]()`).

```mermaid
graph TD
    subgraph "Socket API"
        socm["socket Module"]
        socm --> tcp["TCP Sockets"]
        socm --> udp["UDP Sockets"]
        socm --> raw["Raw Sockets"]
    end
    
    tcp --> conn["Connection-Oriented"]
    conn --> tcpops["socket(), connect(), accept(), send(), recv(), close()"]
    
    udp --> dgram["Datagram-Oriented"]
    dgram --> udpops["socket(), bind(), sendto(), recvfrom(), close()"]
    
    raw --> rawp["Raw Packet"]
    rawp --> rawops["Low-level network access"]
    
    socm --> sockopt["Socket Options"]
    sockopt --> opts["setsockopt(), settimeout(), setblocking()"]
    
    socm --> poll["Polling"]
    poll --> pollops["poll(), select()"]
```

Sources: `[extmod/modlwip.c:66-90]()`, `[ports/esp32/modsocket.c:69-87]()`, `[extmod/modnetwork.h:29-55]()`.

### Socket Implementation

Socket operations are implemented via different backends:
1. **lwIP-based implementation (`[extmod/modlwip.c]`)**: Integrates directly with the lwIP TCP/IP stack.
2. **ESP32 socket implementation (`[ports/esp32/modsocket.c]`)**: Uses ESP-IDF lwIP wrappers and event loops.
3. **NINA-W10 implementation (`[extmod/network_ninaw10.c]`)**: Delegates socket state machine execution over SPI commands (`[drivers/ninaw10/nina_wifi_drv.c:135-151]()`).
4. **WIZNET5K implementation (`[extmod/network_wiznet5k.c]`)**: Can use lwIP in MACRAW mode or the chip's internal TCP stack (`[extmod/network_wiznet5k.c:48-54]()`).

Sources: `[extmod/modlwip.c:38-54]()`, `[ports/esp32/modsocket.c:52-57]()`, `[extmod/network_ninaw10.c:117-140]()`, `[extmod/network_wiznet5k.c:48-79]()`.

## LWIP Integration and Buffering

The lightweight IP (lwIP) stack handles TCP, UDP, raw sockets, IPv4/IPv6, DNS, and DHCP (`[extmod/modlwip.c:42-47]()`). Ports configure lwIP settings through `lwipopts.h` files (e.g., `[ports/stm32/lwip_inc/lwipopts.h:1-28]()`).

```mermaid
graph TD
    subgraph "lwIP Architecture in MicroPython"
        app["Application Layer (Socket API)"]
        transp["Transport Layer (TCP/UDP)"]
        net["Network Layer (IP)"]
        link["Link Layer Interfaces"]
        
        app --> transp
        transp --> net
        net --> link
        
        link --> eth["Ethernet (STM32, MIMXRT, WIZNET5K)"]
        link --> ppp["PPP (Serial)"]
        link --> wifi["WiFi (CYW43, NINA-W10)"]
    end
```

Sources: `[extmod/modlwip.c:38-54]()`, `[ports/stm32/lwip_inc/lwipopts.h:1-28]()`.

## Platform-Specific Interface Drivers

### STM32 and MIMXRT Ethernet (`eth.c`)
Ports like STM32 and MIMXRT implement high-performance Ethernet MAC drivers interfacing directly with lwIP via DMA descriptor rings and PHY state machines (`[ports/stm32/eth.c:134-171]`, `[ports/mimxrt/eth.c:62-66]()`).

```mermaid
graph TD
    subgraph "Ethernet Driver Architecture"
        eth_drv["eth.c / eth_phy.c"] --> dma["DMA Descriptors (RX/TX Buffers)"]
        dma --> lwip_netif["lwIP netif Structure"]
        lwip_netif --> etharp["Ethernet ARP / IP Layer"]
    end
```

Sources: `[ports/stm32/eth.c:134-186]()`, `[ports/mimxrt/eth.c:62-66]()`.

### CYW43xx Implementation (`network_cyw43.c`)
Used heavily on Raspberry Pi Pico W (`[ports/rp2/cyw43_configport.h:1-35]()`), integrating the `cyw43-driver` library with lwIP network interfaces (`[extmod/network_cyw43.c:35-61]()`).

Sources: `[extmod/network_cyw43.c:35-61]`, `[ports/rp2/cyw43_configport.h:1-106]()`.

## Error Handling and Concurrency

lwIP and port-specific error codes are mapped cleanly to standard MicroPython `errno` values (e.g., `MP_EINPROGRESS`, `MP_EWOULDBLOCK`, `MP_ENOMEM`) (`[extmod/modlwip.c:202-281]()`). Concurrency and asynchronous tasks are coordinated using background poll timers, scheduler nodes, and thread locks where applicable (`[extmod/network_ninaw10.c:117-140]()`).

Sources: `[extmod/modlwip.c:202-281]`, `[extmod/network_ninaw10.c:117-140]()`.

---

# Page: Bluetooth Support

# Bluetooth Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/bluetooth.rst](docs/library/bluetooth.rst)
- [examples/bluetooth/ble_advertising.py](examples/bluetooth/ble_advertising.py)
- [examples/bluetooth/ble_bonding_peripheral.py](examples/bluetooth/ble_bonding_peripheral.py)
- [examples/bluetooth/ble_simple_central.py](examples/bluetooth/ble_simple_central.py)
- [examples/bluetooth/ble_simple_peripheral.py](examples/bluetooth/ble_simple_peripheral.py)
- [examples/bluetooth/ble_temperature.py](examples/bluetooth/ble_temperature.py)
- [examples/bluetooth/ble_temperature_central.py](examples/bluetooth/ble_temperature_central.py)
- [examples/bluetooth/ble_uart_peripheral.py](examples/bluetooth/ble_uart_peripheral.py)
- [extmod/btstack/btstack.mk](extmod/btstack/btstack.mk)
- [extmod/btstack/btstack_config.h](extmod/btstack/btstack_config.h)
- [extmod/btstack/btstack_config_common.h](extmod/btstack/btstack_config_common.h)
- [extmod/btstack/btstack_hci_uart.c](extmod/btstack/btstack_hci_uart.c)
- [extmod/btstack/btstack_hci_uart.h](extmod/btstack/btstack_hci_uart.h)
- [extmod/btstack/modbluetooth_btstack.c](extmod/btstack/modbluetooth_btstack.c)
- [extmod/btstack/modbluetooth_btstack.h](extmod/btstack/modbluetooth_btstack.h)
- [extmod/modbluetooth.c](extmod/modbluetooth.c)
- [extmod/modbluetooth.h](extmod/modbluetooth.h)
- [extmod/nimble/hal/hal_uart.c](extmod/nimble/hal/hal_uart.c)
- [extmod/nimble/hal/hal_uart.h](extmod/nimble/hal/hal_uart.h)
- [extmod/nimble/modbluetooth_nimble.c](extmod/nimble/modbluetooth_nimble.c)
- [extmod/nimble/modbluetooth_nimble.h](extmod/nimble/modbluetooth_nimble.h)
- [extmod/nimble/nimble.mk](extmod/nimble/nimble.mk)
- [extmod/nimble/nimble/nimble_npl_os.c](extmod/nimble/nimble/nimble_npl_os.c)
- [extmod/nimble/nimble/nimble_npl_os.h](extmod/nimble/nimble/nimble_npl_os.h)
- [extmod/nimble/syscfg/syscfg.h](extmod/nimble/syscfg/syscfg.h)
- [ports/esp32/boards/sdkconfig.ble](ports/esp32/boards/sdkconfig.ble)
- [ports/esp32/mpnimbleport.c](ports/esp32/mpnimbleport.c)
- [ports/nrf/boards/s132_6.1.1.ld](ports/nrf/boards/s132_6.1.1.ld)
- [ports/nrf/boards/s140_6.1.1.ld](ports/nrf/boards/s140_6.1.1.ld)
- [ports/nrf/boards/s140_7.3.0.ld](ports/nrf/boards/s140_7.3.0.ld)
- [ports/nrf/drivers/bluetooth/ble_drv.c](ports/nrf/drivers/bluetooth/ble_drv.c)
- [ports/nrf/drivers/bluetooth/bluetooth_common.mk](ports/nrf/drivers/bluetooth/bluetooth_common.mk)
- [ports/nrf/drivers/bluetooth/download_ble_stack.sh](ports/nrf/drivers/bluetooth/download_ble_stack.sh)
- [ports/nrf/drivers/flash.c](ports/nrf/drivers/flash.c)
- [ports/nrf/drivers/softpwm.c](ports/nrf/drivers/softpwm.c)
- [ports/nrf/drivers/softpwm.h](ports/nrf/drivers/softpwm.h)
- [ports/nrf/drivers/ticker.c](ports/nrf/drivers/ticker.c)
- [ports/nrf/drivers/ticker.h](ports/nrf/drivers/ticker.h)
- [ports/nrf/modules/music/modmusic.c](ports/nrf/modules/music/modmusic.c)
- [ports/stm32/mpbtstackport.c](ports/stm32/mpbtstackport.c)
- [ports/unix/modsocket.c](ports/unix/modsocket.c)
- [ports/unix/modtermios.c](ports/unix/modtermios.c)
- [ports/unix/mpbthciport.c](ports/unix/mpbthciport.c)
- [ports/unix/mpbtstackport_common.c](ports/unix/mpbtstackport_common.c)
- [ports/unix/mpbtstackport_h4.c](ports/unix/mpbtstackport_h4.c)
- [ports/unix/mpbtstackport_usb.c](ports/unix/mpbtstackport_usb.c)
- [ports/unix/mpnimbleport.c](ports/unix/mpnimbleport.c)
- [ports/zephyr/modbluetooth_zephyr.c](ports/zephyr/modbluetooth_zephyr.c)
- [tests/extmod/socket_badconstructor.py](tests/extmod/socket_badconstructor.py)
- [tests/extmod/socket_fileno.py](tests/extmod/socket_fileno.py)
- [tests/multi_bluetooth/ble_characteristic.py](tests/multi_bluetooth/ble_characteristic.py)
- [tests/multi_bluetooth/ble_characteristic.py.exp](tests/multi_bluetooth/ble_characteristic.py.exp)
- [tests/multi_bluetooth/ble_gap_advertise.py](tests/multi_bluetooth/ble_gap_advertise.py)
- [tests/multi_bluetooth/ble_gap_advertise.py.exp](tests/multi_bluetooth/ble_gap_advertise.py.exp)
- [tests/multi_bluetooth/ble_gap_connect.py](tests/multi_bluetooth/ble_gap_connect.py)
- [tests/multi_bluetooth/ble_gap_connect.py.exp](tests/multi_bluetooth/ble_gap_connect.py.exp)
- [tests/multi_bluetooth/ble_gap_device_name.py](tests/multi_bluetooth/ble_gap_device_name.py)
- [tests/multi_bluetooth/ble_gap_device_name.py.exp](tests/multi_bluetooth/ble_gap_device_name.py.exp)
- [tests/multi_bluetooth/ble_gatt_data_transfer.py](tests/multi_bluetooth/ble_gatt_data_transfer.py)
- [tests/multi_bluetooth/ble_gatt_data_transfer.py.exp](tests/multi_bluetooth/ble_gatt_data_transfer.py.exp)
- [tests/multi_bluetooth/ble_gattc_discover_services.py](tests/multi_bluetooth/ble_gattc_discover_services.py)
- [tests/multi_bluetooth/ble_gattc_discover_services.py.exp](tests/multi_bluetooth/ble_gattc_discover_services.py.exp)
- [tests/multi_bluetooth/ble_irq_calls.py](tests/multi_bluetooth/ble_irq_calls.py)
- [tests/multi_bluetooth/ble_irq_calls.py.exp](tests/multi_bluetooth/ble_irq_calls.py.exp)
- [tests/multi_bluetooth/ble_mtu.py](tests/multi_bluetooth/ble_mtu.py)
- [tests/multi_bluetooth/ble_mtu.py.exp](tests/multi_bluetooth/ble_mtu.py.exp)
- [tests/multi_bluetooth/ble_mtu_peripheral.py](tests/multi_bluetooth/ble_mtu_peripheral.py)
- [tests/multi_bluetooth/ble_mtu_peripheral.py.exp](tests/multi_bluetooth/ble_mtu_peripheral.py.exp)
- [tests/multi_net/tcp_sendall.py](tests/multi_net/tcp_sendall.py)
- [tools/hci_trace_to_pcap.py](tools/hci_trace_to_pcap.py)

</details>



This page provides a technical overview of MicroPython's Bluetooth Low Energy (BLE) implementation. MicroPython supports Bluetooth Low Energy in multiple roles (Central, Peripheral, Broadcaster, and Observer) with GATT Server and Client capabilities, as well as L2CAP connection-oriented channels. Pairing and bonding are supported on compatible ports.

For information about using the Bluetooth API in your MicroPython code, see the [bluetooth module documentation](https://docs.micropython.org/en/latest/library/bluetooth.html). For most applications, we recommend using the higher-level [aioble library](https://github.com/micropython/micropython-lib/tree/master/micropython/bluetooth/aioble) which provides an asyncio-based interface on top of this low-level API [docs/library/bluetooth.rst:16-17]().

## Architecture Overview

MicroPython's Bluetooth implementation follows a layered architecture with a common API that abstracts underlying Bluetooth stack implementations.

### BLE System Architecture

```mermaid
graph TD
    UserCode["User Python Code"] --> BLEModule["bluetooth Module\n(Python API)"]
    BLEModule --> ModBluetooth["extmod/modbluetooth.c\n(Common API)"]
    
    ModBluetooth --> BackendImpl["Backend Implementation"]
    
    BackendImpl --> NimBLE["NimBLE\n(extmod/nimble/modbluetooth_nimble.c)"]
    BackendImpl --> BTstack["BTstack\n(extmod/btstack/modbluetooth_btstack.c)"]
    BackendImpl --> Zephyr["Zephyr\n(ports/zephyr/modbluetooth_zephyr.c)"]
    
    NimBLE --> HCIUNI["HCI Interface\n(ports/unix/mpbthciport.c)"]
    BTstack --> HCIBTSTACK["HCI Interface\n(extmod/btstack/btstack_hci_uart.c)"]
    Zephyr --> HCIZephyr["HCI Interface\n(Zephyr)"]
    
    HCIUNI --> Controller["Bluetooth Controller"]
    HCIBTSTACK --> Controller
    HCIZephyr --> Controller
```

Sources: [extmod/modbluetooth.h:28-80](), [extmod/modbluetooth.c:28-92](), [extmod/nimble/modbluetooth_nimble.c:32-115](), [extmod/btstack/modbluetooth_btstack.c:31-108](), [extmod/btstack/btstack.mk:13-68]()

### Component Structure

MicroPython's Bluetooth implementation consists of several key components:

1. **Core Bluetooth Module** (`extmod/modbluetooth.c`/`extmod/modbluetooth.h`): Defines the common API, constants, and types that all backend implementations must support. This includes the UUID implementation, event handling, and the interface that backend implementations must provide [extmod/modbluetooth.c:28-92](), [extmod/modbluetooth.h:28-80]().

2. **Backend Implementations**:
   - **NimBLE Backend** (`extmod/nimble/modbluetooth_nimble.c`): Uses Apache Mynewt NimBLE stack, the most feature-complete implementation [extmod/nimble/modbluetooth_nimble.c:32-115]().
   - **BTstack Backend** (`extmod/btstack/modbluetooth_btstack.c`): Uses BTstack library, an alternative implementation [extmod/btstack/modbluetooth_btstack.c:31-108]().
   - **Zephyr Backend** (`ports/zephyr/modbluetooth_zephyr.c`): Port-specific for Zephyr RTOS, used on Zephyr-based boards.

3. **HCI Layer**: Hardware Controller Interface that communicates with the physical Bluetooth controller:
   - Unix/STM32: `ports/unix/mpbthciport.c` for UART communication with controllers.
   - ESP32: Uses ESP-IDF's built-in Bluetooth stack (`ports/esp32/mpnimbleport.c`) [ports/esp32/boards/sdkconfig.ble:1-24]().
   - Zephyr: Uses Zephyr's native Bluetooth stack.

4. **Python API** (`docs/library/bluetooth.rst`): Provides the user-facing Python interface through the `bluetooth` module with the `BLE` class as the main entry point [docs/library/bluetooth.rst:4-30]().

Sources: [extmod/modbluetooth.h:28-80](), [extmod/modbluetooth.c:28-92](), [extmod/nimble/modbluetooth_nimble.c:32-115](), [extmod/btstack/modbluetooth_btstack.c:31-108](), [docs/library/bluetooth.rst:4-30]()

## Supported Features

### BLE Roles and Profiles

```mermaid
graph TD
    subgraph "MicroPython BLE Capabilities"
        subgraph "Roles"
            Peripheral["Peripheral\n(GATTS)"]
            Central["Central\n(GATTC)"]
            Broadcaster["Broadcaster\n(Advertising)"]
            Observer["Observer\n(Scanning)"]
        end
        
        subgraph "Profiles"
            GATT["GATT"]
            GAP["GAP"]
            L2CAP["L2CAP"]
        end
        
        subgraph "GATT"
            GATTServer["GATT Server\n(mp_bluetooth_gatts_*)"]
            GATTClient["GATT Client\n(mp_bluetooth_gattc_*)"]
        end
        
        subgraph "Security"
            Pairing["Pairing\n(gap_pair)"]
            Bonding["Bonding\n(config bond=True)"]
            MITM["MITM Protection\n(config mitm=True)"]
            LESecure["LE Secure\n(config le_secure=True)"]
            IOCap["I/O Capabilities\n(config io=...)"]
        end
    end
    
    GATT --> GATTServer
    GATT --> GATTClient
    
    Peripheral --> GATTServer
    Central --> GATTClient
```

Sources: [extmod/modbluetooth.h:92-188](), [docs/library/bluetooth.rst:5-15](), [docs/library/bluetooth.rst:86-103]()

MicroPython's Bluetooth implementation supports:

1. **BLE Roles**:
   - **Peripheral**: Act as a GATT server, connectable by central devices [docs/library/bluetooth.rst:7-11]().
   - **Central**: Connect to and interact with peripheral devices [docs/library/bluetooth.rst:7-11]().
   - **Broadcaster**: Non-connectable advertising [docs/library/bluetooth.rst:7-11]().
   - **Observer**: Scanning for other devices [docs/library/bluetooth.rst:7-11]().

2. **GATT Server Features**:
   - Service registration [extmod/nimble/modbluetooth_nimble.c:105-115]().
   - Characteristic and descriptor operations.
   - Notifications and indications.
   - Read/write operations [docs/library/bluetooth.rst:133-147]().

3. **GATT Client Features**:
   - Service discovery [examples/bluetooth/ble_temperature_central.py:115-116]().
   - Characteristic discovery [examples/bluetooth/ble_temperature_central.py:133-135]().
   - Read/write operations.
   - Notification/indication handling [examples/bluetooth/ble_temperature_central.py:167-173]().

4. **Security Features** (when enabled):
   - Pairing and bonding [extmod/modbluetooth.h:50-52](), [docs/library/bluetooth.rst:86-88]().
   - MITM protection [docs/library/bluetooth.rst:90]().
   - LE Secure mode [docs/library/bluetooth.rst:102-103]().
   - Configurable I/O capabilities [docs/library/bluetooth.rst:92-101]().

5. **L2CAP Channels**:
   - Connection-oriented channels for custom protocols [extmod/modbluetooth.h:46-48]().

Sources: [extmod/modbluetooth.h:46-67](), [docs/library/bluetooth.rst:5-11](), [examples/bluetooth/ble_temperature_central.py:115-173]()

## Implementation Details

### Event Flow

```mermaid
sequenceDiagram
    participant Controller as "BT Controller"
    participant HCI as "HCI Layer"
    participant Backend as "Backend (NimBLE/BTstack)"
    participant ModBT as "extmod/modbluetooth.c"
    participant BLE as "bluetooth Module"
    participant User as "User Code"

    Controller->>HCI: Event (e.g., connection)
    HCI->>Backend: Process event
    
    alt Synchronous Mode (NimBLE)
        Backend->>ModBT: Direct call to event handler
        ModBT->>BLE: Prepare IRQ data
        BLE->>User: Call user IRQ handler
    else Asynchronous Mode (BTstack)
        Backend->>ModBT: Queue event in ringbuffer
        Note over ModBT: Later, in scheduler context
        ModBT->>BLE: Prepare IRQ data from ringbuffer
        BLE->>User: Call user IRQ handler
    end
    
    User->>User: Handle event
    User->>BLE: Call BLE methods (e.g., gatts_write)
    BLE->>Backend: Execute BLE operation
    Backend->>HCI: Send command to controller
    HCI->>Controller: Forward command
```

Sources: [extmod/modbluetooth.c:42-82](), [extmod/nimble/modbluetooth_nimble.c:107-116](), [extmod/btstack/modbluetooth_btstack.c:152-167]()

### Backend Implementations

MicroPython provides backend implementations for NimBLE, BTstack, and Zephyr.

#### 1. NimBLE Backend

The NimBLE backend uses Apache Mynewt NimBLE as the underlying BLE stack. It is the most feature-complete implementation and is used on STM32, Unix, and ESP32 ports [extmod/nimble/nimble.mk:3-33]().

Key components:
- Event handling through callbacks like `central_gap_event_cb` and `common_gap_event_cb` [extmod/nimble/modbluetooth_nimble.c:107-116]().
- GATT operations via NimBLE's GATT API.
- GAP operations for advertising, scanning, and connections.
- Security features including pairing and bonding (enabled via `MICROPY_PY_BLUETOOTH_ENABLE_PAIRING_BONDING`) [extmod/nimble/nimble.mk:29-32]().

NimBLE implementation uses a synchronous event model (`MICROPY_PY_BLUETOOTH_USE_SYNC_EVENTS=1`) which allows it to support pairing and bonding directly inside the stack execution context [extmod/nimble/nimble.mk:27]().

#### 2. BTstack Backend

Uses BlueKitchen BTstack as the underlying BLE stack [extmod/btstack/btstack.mk:1-90]().

Key components:
- Event handling through BTstack's packet handler system [extmod/btstack/modbluetooth_btstack.c:152-167]().
- GATT and GAP operations via BTstack's API.
- Uses an asynchronous event model with a ringbuffer by default, or synchronous events when configured [extmod/btstack/btstack.mk:19]().

Sources: [extmod/nimble/modbluetooth_nimble.c:32-140](), [extmod/btstack/modbluetooth_btstack.c:31-120](), [extmod/nimble/nimble.mk:3-33](), [extmod/btstack/btstack.mk:3-30]()

## Configuration and Features

MicroPython's Bluetooth implementation is configurable through compiler flags and runtime options.

### Compile-Time Configuration

Important configuration options defined in [extmod/modbluetooth.h:38-73]():

| Configuration | Description | Default |
|---------------|-------------|---------|
| `MICROPY_PY_BLUETOOTH_ENABLE_CENTRAL_MODE` | Enables central mode capabilities | `0` [extmod/modbluetooth.h:42-44]() |
| `MICROPY_PY_BLUETOOTH_ENABLE_GATT_CLIENT` | Enables GATT client functionality | `MICROPY_PY_BLUETOOTH_ENABLE_CENTRAL_MODE` [extmod/modbluetooth.h:46-50]() |
| `MICROPY_PY_BLUETOOTH_USE_SYNC_EVENTS` | Uses synchronous event model (required for pairing/bonding) | `0` [extmod/modbluetooth.h:52-56]() |
| `MICROPY_PY_BLUETOOTH_ENABLE_L2CAP_CHANNELS` | Enables L2CAP connection-oriented channels | `0` [extmod/modbluetooth.h:58-61]() |
| `MICROPY_PY_BLUETOOTH_ENABLE_PAIRING_BONDING` | Enables pairing and bonding support | `0` [extmod/modbluetooth.h:63-67]() |
| `MICROPY_PY_BLUETOOTH_ENABLE_HCI_CMD` | Enables direct HCI command interface | `0` [extmod/modbluetooth.h:69-73]() |
| `MICROPY_PY_BLUETOOTH_RINGBUF_SIZE` | Size of the event ringbuffer for async mode | `128` [extmod/modbluetooth.h:38-40]() |

For ESP32, configuration is provided in [ports/esp32/boards/sdkconfig.ble:1-24]() which sets task stack sizes and connection counts for NimBLE [ports/esp32/boards/sdkconfig.ble:1-24]().

Sources: [extmod/modbluetooth.h:38-73](), [ports/esp32/boards/sdkconfig.ble:1-24]()

### Runtime Configuration

The `BLE.config()` method allows runtime configuration of various BLE parameters such as `gap_name`, `addr_mode`, `mtu`, `bond`, `mitm`, `io`, `le_secure`, and `rxbuf` [docs/library/bluetooth.rst:42-103]().

Sources: [docs/library/bluetooth.rst:42-103]()

## UUID Handling

Bluetooth UUIDs are represented using the `bluetooth.UUID` class [docs/library/bluetooth.rst:4-20](). MicroPython supports:
- 16-bit UUIDs (2 bytes) [extmod/modbluetooth.c:105-112]()
- 32-bit UUIDs (4 bytes) [extmod/modbluetooth.c:116-119]()
- 128-bit UUIDs (16 bytes) [extmod/modbluetooth.c:116-148]()

The implementation is defined in [extmod/modbluetooth.c:98-152]() with the `mp_obj_bluetooth_uuid_t` structure [extmod/modbluetooth.c:79]().

Sources: [extmod/modbluetooth.c:79-152](), [docs/library/bluetooth.rst:4-20]()

## Event Handling

Events from the Bluetooth stack are passed to user code through an IRQ handler registered with `BLE.irq()` [docs/library/bluetooth.rst:108-112](). Key events include `_IRQ_CENTRAL_CONNECT`, `_IRQ_CENTRAL_DISCONNECT`, `_IRQ_GATTS_WRITE`, `_IRQ_SCAN_RESULT`, `_IRQ_PERIPHERAL_CONNECT`, `_IRQ_GATTC_READ_RESULT`, and `_IRQ_GATTC_NOTIFY` [docs/library/bluetooth.rst:133-174]().

Sources: [extmod/modbluetooth.h:132-152](), [docs/library/bluetooth.rst:108-174]()

## Debugging, Troubleshooting, and Testing

### HCI Tracing

The Bluetooth implementation includes HCI tracing capabilities that can be enabled by setting `HCI_TRACE=1` in:
- [extmod/nimble/hal/hal_uart.c:41]()
- [ports/unix/mpbthciport.c:50]()

When enabled, this prints all HCI packets:
```
< [   12345] 01:0c:20:00  # Host to controller
> [   12346] 04:0e:04:01:0c:20:00  # Controller to host
```

These traces can be converted to Wireshark-compatible PCAP files using `tools/hci_trace_to_pcap.py`:
```bash
python tools/hci_trace_to_pcap.py trace.log > trace.pcap
```

### Testing

MicroPython includes Bluetooth tests in the `tests/multi_bluetooth/` directory verifying various aspects of the implementation:
- `ble_irq_calls.py`: Tests calling BLE methods from within IRQ handlers [tests/multi_bluetooth/ble_irq_calls.py:1-200]()
- `ble_gap_device_name.py`: Tests setting and getting the GAP device name
- `ble_characteristic.py`: Tests GATT characteristic operations
- `ble_advertising.py`: Tests advertising functionality

Sources: [extmod/nimble/hal/hal_uart.c:41-50](), [ports/unix/mpbthciport.c:50-60](), [tests/multi_bluetooth/ble_irq_calls.py:1-200]()

---

# Page: Peripheral Drivers

# Peripheral Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/esp32/tutorial/pwm.rst](docs/esp32/tutorial/pwm.rst)
- [docs/library/machine.Counter.rst](docs/library/machine.Counter.rst)
- [docs/library/machine.Encoder.rst](docs/library/machine.Encoder.rst)
- [docs/library/machine.PWM.rst](docs/library/machine.PWM.rst)
- [docs/mimxrt/pinout.rst](docs/mimxrt/pinout.rst)
- [docs/mimxrt/quickref.rst](docs/mimxrt/quickref.rst)
- [drivers/bus/qspi.h](drivers/bus/qspi.h)
- [drivers/bus/softqspi.c](drivers/bus/softqspi.c)
- [drivers/bus/softspi.c](drivers/bus/softspi.c)
- [drivers/esp-hosted/README.md](drivers/esp-hosted/README.md)
- [drivers/esp-hosted/esp_hosted.proto](drivers/esp-hosted/esp_hosted.proto)
- [drivers/esp-hosted/esp_hosted_bthci_uart.c](drivers/esp-hosted/esp_hosted_bthci_uart.c)
- [drivers/esp-hosted/esp_hosted_hal.c](drivers/esp-hosted/esp_hosted_hal.c)
- [drivers/esp-hosted/esp_hosted_hal.h](drivers/esp-hosted/esp_hosted_hal.h)
- [drivers/esp-hosted/esp_hosted_internal.h](drivers/esp-hosted/esp_hosted_internal.h)
- [drivers/esp-hosted/esp_hosted_netif.c](drivers/esp-hosted/esp_hosted_netif.c)
- [drivers/esp-hosted/esp_hosted_netif.h](drivers/esp-hosted/esp_hosted_netif.h)
- [drivers/esp-hosted/esp_hosted_queue.h](drivers/esp-hosted/esp_hosted_queue.h)
- [drivers/esp-hosted/esp_hosted_wifi.c](drivers/esp-hosted/esp_hosted_wifi.c)
- [drivers/esp-hosted/esp_hosted_wifi.h](drivers/esp-hosted/esp_hosted_wifi.h)
- [drivers/memory/spiflash.c](drivers/memory/spiflash.c)
- [drivers/memory/spiflash.h](drivers/memory/spiflash.h)
- [extmod/machine_i2s.c](extmod/machine_i2s.c)
- [extmod/machine_pwm.c](extmod/machine_pwm.c)
- [ports/alif/ospi_ext.c](ports/alif/ospi_ext.c)
- [ports/alif/ospi_ext.h](ports/alif/ospi_ext.h)
- [ports/alif/ospi_flash.c](ports/alif/ospi_flash.c)
- [ports/alif/ospi_flash.h](ports/alif/ospi_flash.h)
- [ports/alif/ospi_flash_settings.h](ports/alif/ospi_flash_settings.h)
- [ports/esp32/machine_i2s.c](ports/esp32/machine_i2s.c)
- [ports/mimxrt/boards/MIMXRT1011_af.csv](ports/mimxrt/boards/MIMXRT1011_af.csv)
- [ports/mimxrt/boards/MIMXRT1015_EVK/board.json](ports/mimxrt/boards/MIMXRT1015_EVK/board.json)
- [ports/mimxrt/boards/MIMXRT1015_af.csv](ports/mimxrt/boards/MIMXRT1015_af.csv)
- [ports/mimxrt/boards/MIMXRT1021_af.csv](ports/mimxrt/boards/MIMXRT1021_af.csv)
- [ports/mimxrt/boards/MIMXRT1052_af.csv](ports/mimxrt/boards/MIMXRT1052_af.csv)
- [ports/mimxrt/boards/MIMXRT1062_af.csv](ports/mimxrt/boards/MIMXRT1062_af.csv)
- [ports/mimxrt/boards/MIMXRT1064_af.csv](ports/mimxrt/boards/MIMXRT1064_af.csv)
- [ports/mimxrt/boards/MIMXRT1176_af.csv](ports/mimxrt/boards/MIMXRT1176_af.csv)
- [ports/mimxrt/boards/make-flexram-config.py](ports/mimxrt/boards/make-flexram-config.py)
- [ports/mimxrt/boards/make-pins.py](ports/mimxrt/boards/make-pins.py)
- [ports/mimxrt/boards/mimxrt_prefix.c](ports/mimxrt/boards/mimxrt_prefix.c)
- [ports/mimxrt/irq.h](ports/mimxrt/irq.h)
- [ports/mimxrt/machine_adc.c](ports/mimxrt/machine_adc.c)
- [ports/mimxrt/machine_i2c.c](ports/mimxrt/machine_i2c.c)
- [ports/mimxrt/machine_i2s.c](ports/mimxrt/machine_i2s.c)
- [ports/mimxrt/machine_pin.c](ports/mimxrt/machine_pin.c)
- [ports/mimxrt/machine_spi.c](ports/mimxrt/machine_spi.c)
- [ports/mimxrt/machine_uart.c](ports/mimxrt/machine_uart.c)
- [ports/mimxrt/pendsv.c](ports/mimxrt/pendsv.c)
- [ports/mimxrt/pin.h](ports/mimxrt/pin.h)
- [ports/nrf/modules/machine/adc.c](ports/nrf/modules/machine/adc.c)
- [ports/nrf/modules/machine/adc.h](ports/nrf/modules/machine/adc.h)
- [ports/nrf/modules/machine/i2c.c](ports/nrf/modules/machine/i2c.c)
- [ports/nrf/modules/machine/pin.c](ports/nrf/modules/machine/pin.c)
- [ports/nrf/modules/machine/pin.h](ports/nrf/modules/machine/pin.h)
- [ports/nrf/modules/machine/pwm.c](ports/nrf/modules/machine/pwm.c)
- [ports/nrf/modules/machine/pwm.h](ports/nrf/modules/machine/pwm.h)
- [ports/nrf/modules/machine/rtcounter.c](ports/nrf/modules/machine/rtcounter.c)
- [ports/nrf/modules/machine/soft_pwm.c](ports/nrf/modules/machine/soft_pwm.c)
- [ports/nrf/modules/machine/spi.c](ports/nrf/modules/machine/spi.c)
- [ports/nrf/modules/machine/spi.h](ports/nrf/modules/machine/spi.h)
- [ports/nrf/modules/machine/temp.c](ports/nrf/modules/machine/temp.c)
- [ports/nrf/modules/machine/timer.c](ports/nrf/modules/machine/timer.c)
- [ports/nrf/modules/machine/uart.c](ports/nrf/modules/machine/uart.c)
- [ports/nrf/modules/machine/uart.h](ports/nrf/modules/machine/uart.h)
- [ports/rp2/machine_i2s.c](ports/rp2/machine_i2s.c)
- [ports/rp2/machine_pwm.c](ports/rp2/machine_pwm.c)
- [ports/samd/boards/make-pins.py](ports/samd/boards/make-pins.py)
- [ports/samd/boards/pins_prefix.c](ports/samd/boards/pins_prefix.c)
- [ports/samd/boards/samd21x18a.ld](ports/samd/boards/samd21x18a.ld)
- [ports/samd/boards/samd51x19a.ld](ports/samd/boards/samd51x19a.ld)
- [ports/samd/boards/samd51x20a.ld](ports/samd/boards/samd51x20a.ld)
- [ports/samd/machine_pin.c](ports/samd/machine_pin.c)
- [ports/samd/modsamd.c](ports/samd/modsamd.c)
- [ports/samd/pin_af.c](ports/samd/pin_af.c)
- [ports/samd/pin_af.h](ports/samd/pin_af.h)
- [ports/samd/samd_flash.c](ports/samd/samd_flash.c)
- [ports/stm32/boards/STM32F769DISC/board_init.c](ports/stm32/boards/STM32F769DISC/board_init.c)
- [ports/stm32/boards/STM32F769DISC/mpconfigboard.h](ports/stm32/boards/STM32F769DISC/mpconfigboard.h)
- [ports/stm32/boards/STM32F769DISC/pins.csv](ports/stm32/boards/STM32F769DISC/pins.csv)
- [ports/stm32/boards/STM32F769DISC/stm32f7xx_hal_conf.h](ports/stm32/boards/STM32F769DISC/stm32f7xx_hal_conf.h)
- [ports/stm32/boards/STM32F7DISC/mpconfigboard.h](ports/stm32/boards/STM32F7DISC/mpconfigboard.h)
- [ports/stm32/boards/STM32F7DISC/pins.csv](ports/stm32/boards/STM32F7DISC/pins.csv)
- [ports/stm32/boards/STM32F7DISC/stm32f7xx_hal_conf.h](ports/stm32/boards/STM32F7DISC/stm32f7xx_hal_conf.h)
- [ports/stm32/boards/STM32H7B3I_DK/pins.csv](ports/stm32/boards/STM32H7B3I_DK/pins.csv)
- [ports/stm32/boards/make-pins.py](ports/stm32/boards/make-pins.py)
- [ports/stm32/boards/stm32f469xi.ld](ports/stm32/boards/stm32f469xi.ld)
- [ports/stm32/boards/stm32f4xx_prefix.c](ports/stm32/boards/stm32f4xx_prefix.c)
- [ports/stm32/boards/stm32g474_af.csv](ports/stm32/boards/stm32g474_af.csv)
- [ports/stm32/boards/stm32h723.ld](ports/stm32/boards/stm32h723.ld)
- [ports/stm32/boards/stm32h723_af.csv](ports/stm32/boards/stm32h723_af.csv)
- [ports/stm32/boards/stm32h743_af.csv](ports/stm32/boards/stm32h743_af.csv)
- [ports/stm32/boards/stm32h7b3_af.csv](ports/stm32/boards/stm32h7b3_af.csv)
- [ports/stm32/boards/stm32n657_af.csv](ports/stm32/boards/stm32n657_af.csv)
- [ports/stm32/boards/stm32n657x0.ld](ports/stm32/boards/stm32n657x0.ld)
- [ports/stm32/boards/stm32n6xx_hal_conf_base.h](ports/stm32/boards/stm32n6xx_hal_conf_base.h)
- [ports/stm32/can.c](ports/stm32/can.c)
- [ports/stm32/can.h](ports/stm32/can.h)
- [ports/stm32/dac.c](ports/stm32/dac.c)
- [ports/stm32/dac.h](ports/stm32/dac.h)
- [ports/stm32/dma.c](ports/stm32/dma.c)
- [ports/stm32/dma.h](ports/stm32/dma.h)
- [ports/stm32/fdcan.c](ports/stm32/fdcan.c)
- [ports/stm32/i2c.c](ports/stm32/i2c.c)
- [ports/stm32/i2c.h](ports/stm32/i2c.h)
- [ports/stm32/machine_i2c.c](ports/stm32/machine_i2c.c)
- [ports/stm32/machine_i2c_target.c](ports/stm32/machine_i2c_target.c)
- [ports/stm32/machine_i2s.c](ports/stm32/machine_i2s.c)
- [ports/stm32/machine_spi.c](ports/stm32/machine_spi.c)
- [ports/stm32/mpu.h](ports/stm32/mpu.h)
- [ports/stm32/octospi.c](ports/stm32/octospi.c)
- [ports/stm32/octospi.h](ports/stm32/octospi.h)
- [ports/stm32/pin.h](ports/stm32/pin.h)
- [ports/stm32/pin_defs_stm32.h](ports/stm32/pin_defs_stm32.h)
- [ports/stm32/pin_static_af.h](ports/stm32/pin_static_af.h)
- [ports/stm32/pyb_can.c](ports/stm32/pyb_can.c)
- [ports/stm32/pyb_i2c.c](ports/stm32/pyb_i2c.c)
- [ports/stm32/pyb_spi.c](ports/stm32/pyb_spi.c)
- [ports/stm32/qspi.c](ports/stm32/qspi.c)
- [ports/stm32/qspi.h](ports/stm32/qspi.h)
- [ports/stm32/sdram.c](ports/stm32/sdram.c)
- [ports/stm32/sdram.h](ports/stm32/sdram.h)
- [ports/stm32/spi.c](ports/stm32/spi.c)
- [ports/stm32/spi.h](ports/stm32/spi.h)
- [ports/stm32/vfs_rom_ioctl.c](ports/stm32/vfs_rom_ioctl.c)

</details>



This document describes the peripheral driver architecture in MicroPython, focusing on hardware peripheral drivers including ADC, SPI, I2C, UART, I2S, PWM, DMA, and the shared drivers infrastructure located in the `drivers/` directory.

## Overview and Purpose

MicroPython provides a robust hardware abstraction and peripheral driver subsystem that enables portable, efficient access to microcontroller peripherals across various hardware ports (STM32, ESP32, RP2, nRF, MIMXRT, etc.). The design bridges high-level Python abstractions (`machine` module and port-specific `pyb` modules) with low-level vendor SDKs and CMSIS-standard hardware control.

### Peripheral Driver Architecture

```mermaid
graph TD
    subgraph "PythonSpace"
        PythonCode["PyMachineCode\n(machine.ADC, machine.SPI, machine.I2C, machine.UART)"]
    end

    subgraph "ExtmodLayer"
        ExtmodUART["extmod/machine_uart.c\nExtmod Wrapper"]
        ExtmodI2S["extmod/machine_i2s.c\nExtmod Wrapper"]
    end

    subgraph "PortLayer"
        PortSPI["ports/stm32/spi.c\nspi_init() / spi_transfer()"]
        PortDMA["ports/stm32/dma.c\ndma_init() / dma_descr_t"]
        PortUART["ports/nrf/modules/machine/uart.c\nuart_event_handler()"]
    end

    subgraph "HardwareAbstraction"
        HAL["Vendor SDK / CMSIS / LL\nHAL_SPI_Transmit / HAL_ADC_Start"]
    end

    PythonCode --> ExtmodUART
    PythonCode --> ExtmodI2S
    PythonCode --> PortSPI
    PortSPI --> PortDMA
    ExtmodUART --> PortUART
    PortSPI --> HAL
    PortDMA --> HAL
```

Sources: [ports/stm32/dma.c:81-92](), [ports/stm32/spi.c:70-103](), [ports/nrf/modules/machine/uart.c:104-124]()

---

## Shared Drivers Directory (`drivers/`)

The top-level `drivers/` directory contains device-agnostic and chip-independent drivers for external components such as SPI flash memories, sensors, displays, and bus helpers. These drivers are shared across multiple ports.

### Shared Bus and Memory Drivers

- **SPI Flash (`drivers/memory/spiflash.c`, `drivers/memory/spiflash.h`)**: Implements generic command sets for JEDEC-compatible SPI and QSPI flash chips, handling read, write, and sector erase operations independently of the host microcontroller.
- **Bus Helpers (`drivers/bus/`)**: Provides low-level transaction helpers for protocols like QSPI and I2C sub-devices.

```mermaid
graph TD
    subgraph "SharedDriversSpace"
        SPIFlash["drivers/memory/spiflash.c\nspiflash_read() / spiflash_write()"]
        BusQSPI["drivers/bus/qspi.h\nQSPI Protocol Definitions"]
    end

    subgraph "PortStorageLayer"
        PortQSPI["ports/stm32/qspi.c\nqspi_init()"]
        PortOSPI["ports/alif/ospi_flash.c\nospi_flash_issi_init()"]
    end

    PortQSPI --> SPIFlash
    PortOSPI --> SPIFlash
    SPIFlash --> BusQSPI
```

Sources: [drivers/memory/spiflash.c:1-50](), [ports/stm32/qspi.c:109-150](), [ports/alif/ospi_flash.c:146-161]()

---

## Core Peripheral Drivers

### ADC (Analog-to-Digital Converter)
The ADC driver manages analog input channels, supporting single-ended readings, internal channels (temperature, VREF, VBAT), and multi-channel sampling linked to hardware timers and DMA.
- **Implementation**: Typically found in `ports/<port>/machine_adc.c` or port-specific HAL files.
- **Key Capabilities**: Configurable resolution (8-bit to 16-bit), sample time selection, and continuous buffer filling via DMA.

### SPI (Serial Peripheral Interface)
The SPI driver supports high-speed synchronous serial communication in master and slave configurations.
- **Implementation**: Managed via `ports/stm32/spi.c` [ports/stm32/spi.c:70-103](), `ports/nrf/modules/machine/spi.c`, and `ports/mimxrt/machine_spi.c`.
- **Key Capabilities**: Configurable clock polarity (`CPOL`), phase (`CPHA`), baud rate, bit order, and DMA integration for non-blocking bulk transfers.

### I2C (Inter-Integrated Circuit)
The I2C driver provides master and slave multi-master serial communication over SCL and SDA lines.
- **Implementation**: Managed via `ports/stm32/i2c.c`, `ports/stm32/machine_i2c.c`, and equivalent port files.
- **Key Capabilities**: Standard mode (100 kHz), Fast mode (400 kHz), Fast+ (1 MHz), hardware timeout management, and memory buffer transfers.

### UART (Universal Asynchronous Receiver-Transmitter)
The UART driver implements serial asynchronous communication, often sharing logic through `extmod/machine_uart.c` while utilizing port-specific backends like `ports/nrf/modules/machine/uart.c` [ports/nrf/modules/machine/uart.c:29-31]() or `ports/mimxrt/machine_uart.c` [ports/mimxrt/machine_uart.c:28-30]().
- **Key Capabilities**: Baud rate configuration, hardware flow control (RTS/CTS), character inversion, ring buffer management, REPL attachment, and asynchronous user IRQ callbacks (`UART_IRQ_RXIDLE`, `UART_IRQ_TXIDLE`).

```mermaid
graph TD
    subgraph "UARTEventFlow"
        ExtmodUART["extmod/machine_uart.c"] --> PortUART["ports/nrf/modules/machine/uart.c\nuart_event_handler()"]
        PortUART --> CheckREPL{"attached_to_repl?"}
        CheckREPL -- Yes --> REPLBuffer["ringbuf_put(&stdin_ringbuf)"]
        CheckREPL -- No --> UserRingBuf["ringbuf_put(&self->buf.rx_ringbuf)"]
        PortUART --> TriggerIRQ{"mp_irq_trigger & flags"}
        TriggerIRQ -- Yes --> CallHandler["mp_irq_handler(self->mp_irq_obj)"]
    end
```

Sources: [ports/nrf/modules/machine/uart.c:132-181](), [ports/mimxrt/machine_uart.c:28-39]()

### I2S (Inter-IC Sound)
The I2S driver handles digital audio streaming interfaces.
- **Implementation**: Found in `ports/esp32/machine_i2s.c` [ports/esp32/machine_i2s.c:27-29](), `ports/stm32/machine_i2s.c`, and `ports/mimxrt/machine_i2s.c`.
- **Key Capabilities**: Configurable sample rates, data bit widths (16-bit, 32-bit), mono/stereo formats, DMA buffer chaining, and background FreeRTOS tasks for non-blocking / asyncio audio transfers.

### PWM (Pulse Width Modulation)
The PWM driver controls timer channels to generate square wave outputs with variable duty cycle and frequency.
- **Implementation**: Located in `ports/<port>/machine_pwm.c` (e.g., `ports/rp2/machine_pwm.c`, `ports/nrf/modules/machine/pwm.c`).
- **Key Capabilities**: Frequency and duty cycle setting, fractional clock dividers, and synchronized channel output.

Sources: [ports/stm32/spi.c:70-103](), [ports/nrf/modules/machine/uart.c:132-181](), [ports/esp32/machine_i2s.c:27-89]()

---

## DMA Integration and Data Flow

Direct Memory Access (DMA) is critical for high-throughput peripheral operations (SPI, I2C, I2S, ADC, SDCard) without consuming CPU cycles.

### DMA Controller Structures

In the STM32 port (`ports/stm32/dma.c`), DMA streams and channels are managed using descriptor structures (`dma_descr_t`) and default initialization profiles (`dma_init_struct_spi_i2c`) [ports/stm32/dma.c:81-111]().

```mermaid
graph TD
    subgraph "DMADataFlow"
        TransferReq["Peripheral Request\n(SPI_TX / I2C_RX / I2S)"] --> InitDMA["dma_init()\nConfigure Stream/Channel"]
        InitDMA --> Descr["dma_descr_t\ninstance, sub_instance, id, init"]
        Descr --> HAL_DMA["HAL DMA Handler\nHAL_DMA_Start_IT()"]
        HAL_DMA --> MemBuffer["Memory Buffer (RAM)"]
        MemBuffer --> CompleteIRQ["DMA Transfer Complete IRQ"]
        CompleteIRQ --> Callback["Release Channel / Notify Stream"]
    end
```

Sources: [ports/stm32/dma.c:81-112](), [ports/stm32/spi.c:70-103]()

---

## Port-Specific Peripheral Highlights

### STM32 Advanced Peripherals
- **FDCAN (`ports/stm32/fdcan.c`)**: Manages modern CAN FD controllers, message RAM allocation (`FDCAN_MESSAGE_RAM_SIZE`), bit timing calculations, and filter configurations [ports/stm32/fdcan.c:34-71]().
- **QSPI / OctoSPI (`ports/stm32/qspi.c`, `ports/stm32/octospi.c`)**: Configures Quad-SPI and Octo-SPI flash interfaces, integrating with the Memory Protection Unit (`mpu_config_region`) to protect memory-mapped execution regions [ports/stm32/qspi.c:61-107]().
- **SDRAM (`ports/stm32/sdram.c`)**: Initialises FMC SDRAM controllers with custom timing parameters and MPU caching regions [ports/stm32/sdram.c:63-114]().

Sources: [ports/stm32/fdcan.c:34-71](), [ports/stm32/qspi.c:61-107](), [ports/stm32/sdram.c:63-114]()

---

# Page: Filesystems and Storage

# Filesystems and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/machine.SDCard.rst](docs/library/machine.SDCard.rst)
- [docs/library/os.rst](docs/library/os.rst)
- [docs/library/pyb.Flash.rst](docs/library/pyb.Flash.rst)
- [docs/library/pyb.rst](docs/library/pyb.rst)
- [docs/library/rp2.Flash.rst](docs/library/rp2.Flash.rst)
- [docs/library/vfs.rst](docs/library/vfs.rst)
- [docs/library/zephyr.Display.rst](docs/library/zephyr.Display.rst)
- [docs/library/zephyr.rst](docs/library/zephyr.rst)
- [docs/library/zephyr.zsensor.rst](docs/library/zephyr.zsensor.rst)
- [docs/reference/filesystem.rst](docs/reference/filesystem.rst)
- [docs/reference/index.rst](docs/reference/index.rst)
- [docs/reference/micropython2_migration.rst](docs/reference/micropython2_migration.rst)
- [docs/reference/romfs.rst](docs/reference/romfs.rst)
- [docs/zephyr/quickref.rst](docs/zephyr/quickref.rst)
- [docs/zephyr/tutorial/storage.rst](docs/zephyr/tutorial/storage.rst)
- [drivers/bus/spi.h](drivers/bus/spi.h)
- [extmod/berkeley-db/berkeley_db_config_port.h](extmod/berkeley-db/berkeley_db_config_port.h)
- [extmod/littlefs-include/lfs2_defines.h](extmod/littlefs-include/lfs2_defines.h)
- [extmod/machine_spi.c](extmod/machine_spi.c)
- [extmod/machine_timer.c](extmod/machine_timer.c)
- [extmod/modvfs.c](extmod/modvfs.c)
- [extmod/vfs.c](extmod/vfs.c)
- [extmod/vfs.h](extmod/vfs.h)
- [extmod/vfs_blockdev.c](extmod/vfs_blockdev.c)
- [extmod/vfs_fat.c](extmod/vfs_fat.c)
- [extmod/vfs_fat_diskio.c](extmod/vfs_fat_diskio.c)
- [extmod/vfs_fat_file.c](extmod/vfs_fat_file.c)
- [extmod/vfs_lfs.c](extmod/vfs_lfs.c)
- [extmod/vfs_lfsx.c](extmod/vfs_lfsx.c)
- [extmod/vfs_lfsx_file.c](extmod/vfs_lfsx_file.c)
- [extmod/vfs_posix.c](extmod/vfs_posix.c)
- [extmod/vfs_posix_file.c](extmod/vfs_posix_file.c)
- [extmod/vfs_rom.c](extmod/vfs_rom.c)
- [extmod/vfs_rom.h](extmod/vfs_rom.h)
- [extmod/vfs_rom_file.c](extmod/vfs_rom_file.c)
- [lib/littlefs/README.md](lib/littlefs/README.md)
- [lib/littlefs/lfs2.c](lib/littlefs/lfs2.c)
- [lib/littlefs/lfs2.h](lib/littlefs/lfs2.h)
- [lib/littlefs/lfs2_util.c](lib/littlefs/lfs2_util.c)
- [lib/littlefs/lfs2_util.h](lib/littlefs/lfs2_util.h)
- [ports/esp32/machine_sdcard.c](ports/esp32/machine_sdcard.c)
- [ports/esp32/machine_sdcard.h](ports/esp32/machine_sdcard.h)
- [ports/zephyr/machine_adc.c](ports/zephyr/machine_adc.c)
- [py/modstring.c](py/modstring.c)
- [py/objtemplate.c](py/objtemplate.c)
- [py/qstrdefs.h](py/qstrdefs.h)
- [shared/libc/__errno.c](shared/libc/__errno.c)
- [shared/libc/printf.c](shared/libc/printf.c)
- [shared/memzip/README.md](shared/memzip/README.md)
- [shared/memzip/import.c](shared/memzip/import.c)
- [shared/memzip/lexermemzip.c](shared/memzip/lexermemzip.c)
- [shared/memzip/memzip.c](shared/memzip/memzip.c)
- [shared/memzip/memzip.h](shared/memzip/memzip.h)
- [shared/netutils/dhcpserver.c](shared/netutils/dhcpserver.c)
- [shared/netutils/dhcpserver.h](shared/netutils/dhcpserver.h)
- [tests/basics/string_tstring_basic.py](tests/basics/string_tstring_basic.py)
- [tests/basics/string_tstring_basic.py.exp](tests/basics/string_tstring_basic.py.exp)
- [tests/cmdline/repl_paste.py](tests/cmdline/repl_paste.py)
- [tests/extmod/vfs_basic.py](tests/extmod/vfs_basic.py)
- [tests/extmod/vfs_basic.py.exp](tests/extmod/vfs_basic.py.exp)
- [tests/extmod/vfs_blockdev_invalid.py](tests/extmod/vfs_blockdev_invalid.py)
- [tests/extmod/vfs_blockdev_invalid.py.exp](tests/extmod/vfs_blockdev_invalid.py.exp)
- [tests/extmod/vfs_blockdev_invalid2.py](tests/extmod/vfs_blockdev_invalid2.py)
- [tests/extmod/vfs_blockdev_invalid2.py.exp](tests/extmod/vfs_blockdev_invalid2.py.exp)
- [tests/extmod/vfs_lfs.py](tests/extmod/vfs_lfs.py)
- [tests/extmod/vfs_lfs.py.exp](tests/extmod/vfs_lfs.py.exp)
- [tests/extmod/vfs_lfs_corrupt.py](tests/extmod/vfs_lfs_corrupt.py)
- [tests/extmod/vfs_lfs_corrupt.py.exp](tests/extmod/vfs_lfs_corrupt.py.exp)
- [tests/extmod/vfs_lfs_error.py](tests/extmod/vfs_lfs_error.py)
- [tests/extmod/vfs_lfs_error.py.exp](tests/extmod/vfs_lfs_error.py.exp)
- [tests/extmod/vfs_lfs_file.py](tests/extmod/vfs_lfs_file.py)
- [tests/extmod/vfs_lfs_file.py.exp](tests/extmod/vfs_lfs_file.py.exp)
- [tests/extmod/vfs_lfs_mount.py](tests/extmod/vfs_lfs_mount.py)
- [tests/extmod/vfs_lfs_mount.py.exp](tests/extmod/vfs_lfs_mount.py.exp)
- [tests/extmod/vfs_posix.py](tests/extmod/vfs_posix.py)
- [tests/extmod/vfs_posix.py.exp](tests/extmod/vfs_posix.py.exp)
- [tests/extmod/vfs_posix_paths.py](tests/extmod/vfs_posix_paths.py)
- [tests/extmod/vfs_posix_paths.py.exp](tests/extmod/vfs_posix_paths.py.exp)
- [tests/extmod/vfs_rom.py](tests/extmod/vfs_rom.py)
- [tests/micropython/heapalloc_traceback.py](tests/micropython/heapalloc_traceback.py)
- [tests/micropython/heapalloc_traceback.py.exp](tests/micropython/heapalloc_traceback.py.exp)
- [tests/micropython/heapalloc_traceback.py.native.exp](tests/micropython/heapalloc_traceback.py.native.exp)
- [tests/micropython/import_mpy_invalid.py](tests/micropython/import_mpy_invalid.py)
- [tests/micropython/import_mpy_invalid.py.exp](tests/micropython/import_mpy_invalid.py.exp)
- [tests/micropython/import_mpy_native.py](tests/micropython/import_mpy_native.py)
- [tests/micropython/viper_binop_arith_uint.py](tests/micropython/viper_binop_arith_uint.py)
- [tests/micropython/viper_binop_arith_uint.py.exp](tests/micropython/viper_binop_arith_uint.py.exp)
- [tests/micropython/viper_binop_bitwise_uint.py](tests/micropython/viper_binop_bitwise_uint.py)
- [tests/micropython/viper_binop_bitwise_uint.py.exp](tests/micropython/viper_binop_bitwise_uint.py.exp)
- [tests/micropython/viper_binop_comp_uint.py](tests/micropython/viper_binop_comp_uint.py)
- [tests/micropython/viper_binop_comp_uint.py.exp](tests/micropython/viper_binop_comp_uint.py.exp)
- [tests/micropython/viper_error.py](tests/micropython/viper_error.py)
- [tests/micropython/viper_error.py.exp](tests/micropython/viper_error.py.exp)
- [tests/micropython/viper_unop.py](tests/micropython/viper_unop.py)
- [tests/micropython/viper_unop.py.exp](tests/micropython/viper_unop.py.exp)
- [tests/perf_bench/core_import_mpy_multi.py](tests/perf_bench/core_import_mpy_multi.py)
- [tests/perf_bench/core_import_mpy_single.py](tests/perf_bench/core_import_mpy_single.py)
- [tests/ports/esp32/check_err_str.py](tests/ports/esp32/check_err_str.py)
- [tests/ports/esp32/check_err_str.py.exp](tests/ports/esp32/check_err_str.py.exp)
- [tests/thread/thread_exc2.py.exp](tests/thread/thread_exc2.py.exp)
- [tests/thread/thread_exc2.py.native.exp](tests/thread/thread_exc2.py.native.exp)

</details>



This page documents MicroPython's Virtual File System (VFS) layer, storage backends (littlefs, FAT, POSIX, and ROMFS), the block device abstraction interface, and underlying flash/SD card storage integrations.

---

## 1. The Virtual File System (VFS) Layer

MicroPython implements a pluggable Virtual File System architecture that allows multiple filesystems to be mounted at arbitrary mount points under a unified root directory structure. The VFS core handles path routing, proxying method calls to mounted volume objects, and managing file stat operations and imports.

### Mount Table and Path Resolution

File paths passed to standard functions (e.g., `open()`, `os.stat()`) are intercepted by the VFS layer. The function `mp_vfs_lookup_path` parses absolute or relative paths against the active VM mount table (`mp_vfs_mount_table`), returning the corresponding VFS mount entry and the stripped sub-path [extmod/vfs.c:61-97]().

```mermaid
graph TD
    A["Python path string"] --> B["mp_vfs_lookup_path(path, &path_out)"]
    B --> C{"Absolute path?"}
    C -->|Yes| D["Search mp_vfs_mount_table"]
    C -->|No| E["Use MP_STATE_VM(vfs_cur)"]
    D --> F{"Match mount prefix?"}
    F -->|Found| G["Return mp_vfs_mount_t* and relative path"]
    F -->|Not Found| H["Return MP_VFS_NONE / Error"]
    E --> G
```
*Figure 1: VFS path resolution data flow mapping path strings to mount points.*

**Sources:** [extmod/vfs.c:61-97](), [extmod/vfs.h:93-98]()

### Block Device Protocol

Filesystems that sit on top of raw storage interact via the block device abstraction (`mp_vfs_blockdev_t`). This structure binds low-level block operations (`readblocks`, `writeblocks`, and `ioctl`) to high-level filesystem engines [extmod/vfs.h:78-91](). 

The block device initialization function (`mp_vfs_blockdev_init`) inspects the underlying storage object for modern `ioctl`-based protocols or falls back to older method signatures [extmod/vfs_blockdev.c:35-47]().

```mermaid
graph LR
    A["Filesystem Backend (lfs2 / fatfs)"] --> B["mp_vfs_blockdev_t"]
    B --> C["mp_vfs_blockdev_read / write"]
    C --> D["bdev.readblocks / writeblocks"]
    B --> E["mp_vfs_blockdev_ioctl"]
    E --> F["bdev.ioctl(cmd, arg)"]
```
*Figure 2: Interaction pipeline between filesystem engines and block device driver methods.*

**Sources:** [extmod/vfs.h:78-91](), [extmod/vfs_blockdev.c:35-47]()

---

## 2. Storage Backends

MicroPython supports multiple filesystem backends depending on the target resource constraints and host operating system.

### FAT Filesystem (`VfsFat`)

The FAT backend utilizes an optimized ChanFAT implementation (`oofatfs`) wrapped by MicroPython's VFS integration layer [extmod/vfs_fat.c:42-52](). 
* **Key Functions:** `fat_vfs_make_new` initializes the FAT filesystem context over a block device [extmod/vfs_fat.c:69-91](), and `fat_vfs_mkfs` formats the underlying block device with FAT16/FAT32 structures [extmod/vfs_fat.c:103-123]().
* **Directory Iteration:** `mp_vfs_fat_ilistdir_it_iternext` iterates through directory records using `f_readdir`, yielding tuples of file metadata [extmod/vfs_fat.c:135-173]().

**Sources:** [extmod/vfs_fat.c:42-173](), [extmod/vfs_fat_file.c]()

### littlefs (`VfsLfs1` and `VfsLfs2`)

Designed specifically for flash memory microcontrollers, littlefs offers power-loss resilience and wear leveling. MicroPython implements support for both littlefs v1 and v2 via template code included through `extmod/vfs_lfsx.c` [extmod/vfs_lfsx.c:27-28]().
* **Caching Layer:** Block device reads and writes route through caching functions like `lfs2_bd_read` and `lfs2_bd_flush` to reduce physical flash write cycles [lib/littlefs/lfs2.c:44-126](), [lib/littlefs/lfs2.c:177-208]().
* **Initialization:** `MP_VFS_LFSx(init_config)` sets up the littlefs configuration structure, binding block erase, program, read, and sync callbacks to MicroPython's block device methods [extmod/vfs_lfsx.c:71-114]().

**Sources:** [extmod/vfs_lfs.c](), [extmod/vfs_lfsx.c:46-114](), [lib/littlefs/lfs2.c:44-224]()

### POSIX VFS (`VfsPosix`)

The POSIX VFS backend maps MicroPython file system operations directly to host system calls, primarily used on Unix, Linux, Windows, and macOS host ports [extmod/vfs_posix.c:34-52]().
* **Path Translation:** `vfs_posix_get_path_str` prepends the configured root directory path to incoming virtual paths [extmod/vfs_posix.c:60-69]().
* **File Operations:** `mp_vfs_posix_file_open` processes mode strings (`r`, `w`, `a`, `+`, `b`, `t`) and wraps low-level file descriptors (`fd`) using system `open()`, `read()`, `write()`, and `fsync()` calls [extmod/vfs_posix_file.c:65-109](), [extmod/vfs_posix_file.c:118-175]().

**Sources:** [extmod/vfs_posix.c:33-143](), [extmod/vfs_posix_file.c:44-175]()

### ROMFS

ROMFS provides a read-only filesystem directly out of flash memory regions or binary segments. It uses `rom_ioctl` commands (`MP_VFS_ROM_IOCTL_xxx`) to query segments, prepare writes, and retrieve data without requiring an intermediate block device driver [extmod/vfs.h:57-65](), [extmod/vfs.h:146-152]().

**Sources:** [extmod/vfs.h:57-65](), [extmod/vfs.h:146-152](), [extmod/vfs_rom.c]()

---

## 3. Block Devices and Hardware Storage

Ports provide specific block device drivers to bridge physical storage media (such as SD cards and SPI flash chips) with the VFS layer.

### SD Card Driver (`machine.SDCard`)

The ESP32 port implements an SD Card driver supporting both SDMMC and SPI host modes [ports/esp32/machine_sdcard.c:37-61]().
* **Abstraction Layers:** The driver relies on three distinct layers: Host controller, Slot configuration, and Card state (`sdmmc_card_t`) [ports/esp32/machine_sdcard.c:56-70]().
* **Card Initialization:** `sdcard_ensure_card_init` lazily negotiates bus parameters and initializes the physical card via ESP-IDF components (`sdmmc_card_init`) when first accessed [ports/esp32/machine_sdcard.c:155-173]().

**Sources:** [ports/esp32/machine_sdcard.c:37-173](), [ports/esp32/machine_sdcard.h]()

### Zephyr Disk and Flash Area Integration

On platforms running the Zephyr RTOS, storage integration is exposed through Python classes (`DiskAccess` and `FlashArea`) that wrap Zephyr disk drivers and flash partitions into VFS-compatible block devices [docs/zephyr/quickref.rst:135-174]().

**Sources:** [docs/zephyr/quickref.rst:135-174]()

---

# Page: USB Device Support

# USB Device Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/pyboard/tutorial/usb_mouse.rst](docs/pyboard/tutorial/usb_mouse.rst)
- [extmod/machine_usb_device.c](extmod/machine_usb_device.c)
- [extmod/modbinascii.c](extmod/modbinascii.c)
- [ports/alif/tinyusb_port/alif_dcd_reg.h](ports/alif/tinyusb_port/alif_dcd_reg.h)
- [ports/alif/tinyusb_port/tusb_alif_dcd.c](ports/alif/tinyusb_port/tusb_alif_dcd.c)
- [ports/cc3200/mptask.c](ports/cc3200/mptask.c)
- [ports/renesas-ra/usbd.c](ports/renesas-ra/usbd.c)
- [ports/rp2/msc_disk.c](ports/rp2/msc_disk.c)
- [ports/rp2/usbd.c](ports/rp2/usbd.c)
- [ports/stm32/Makefile](ports/stm32/Makefile)
- [ports/stm32/boards/NUCLEO_G474RE/mpconfigboard.h](ports/stm32/boards/NUCLEO_G474RE/mpconfigboard.h)
- [ports/stm32/factoryreset.c](ports/stm32/factoryreset.c)
- [ports/stm32/factoryreset.h](ports/stm32/factoryreset.h)
- [ports/stm32/main.c](ports/stm32/main.c)
- [ports/stm32/modmachine.c](ports/stm32/modmachine.c)
- [ports/stm32/modmachine.h](ports/stm32/modmachine.h)
- [ports/stm32/modos.c](ports/stm32/modos.c)
- [ports/stm32/modpyb.c](ports/stm32/modpyb.c)
- [ports/stm32/mpconfigboard_common.h](ports/stm32/mpconfigboard_common.h)
- [ports/stm32/powerctrl.c](ports/stm32/powerctrl.c)
- [ports/stm32/powerctrl.h](ports/stm32/powerctrl.h)
- [ports/stm32/powerctrlboot.c](ports/stm32/powerctrlboot.c)
- [ports/stm32/resethandler.s](ports/stm32/resethandler.s)
- [ports/stm32/resethandler_m0.s](ports/stm32/resethandler_m0.s)
- [ports/stm32/resethandler_m3.s](ports/stm32/resethandler_m3.s)
- [ports/stm32/sdcard.c](ports/stm32/sdcard.c)
- [ports/stm32/sdcard.h](ports/stm32/sdcard.h)
- [ports/stm32/stm32_it.c](ports/stm32/stm32_it.c)
- [ports/stm32/system_stm32.c](ports/stm32/system_stm32.c)
- [ports/stm32/usb.c](ports/stm32/usb.c)
- [ports/stm32/usb.h](ports/stm32/usb.h)
- [ports/stm32/usbd.c](ports/stm32/usbd.c)
- [ports/stm32/usbd_cdc_interface.c](ports/stm32/usbd_cdc_interface.c)
- [ports/stm32/usbd_cdc_interface.h](ports/stm32/usbd_cdc_interface.h)
- [ports/stm32/usbd_conf.c](ports/stm32/usbd_conf.c)
- [ports/stm32/usbd_conf.h](ports/stm32/usbd_conf.h)
- [ports/stm32/usbd_hid_interface.c](ports/stm32/usbd_hid_interface.c)
- [ports/stm32/usbd_hid_interface.h](ports/stm32/usbd_hid_interface.h)
- [ports/stm32/usbd_msc_interface.c](ports/stm32/usbd_msc_interface.c)
- [ports/stm32/usbd_msc_interface.h](ports/stm32/usbd_msc_interface.h)
- [ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid.h](ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid.h)
- [ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid0.h](ports/stm32/usbdev/class/inc/usbd_cdc_msc_hid0.h)
- [ports/stm32/usbdev/class/src/usbd_cdc_msc_hid.c](ports/stm32/usbdev/class/src/usbd_cdc_msc_hid.c)
- [ports/stm32/usbdev/class/src/usbd_msc_scsi.c](ports/stm32/usbdev/class/src/usbd_msc_scsi.c)
- [ports/stm32/usbdev/core/src/usbd_ctlreq.c](ports/stm32/usbdev/core/src/usbd_ctlreq.c)
- [shared/tinyusb/mp_usbd.c](shared/tinyusb/mp_usbd.c)
- [shared/tinyusb/mp_usbd.h](shared/tinyusb/mp_usbd.h)
- [shared/tinyusb/mp_usbd_cdc.c](shared/tinyusb/mp_usbd_cdc.c)
- [shared/tinyusb/mp_usbd_cdc.h](shared/tinyusb/mp_usbd_cdc.h)
- [shared/tinyusb/mp_usbd_descriptor.c](shared/tinyusb/mp_usbd_descriptor.c)
- [shared/tinyusb/mp_usbd_runtime.c](shared/tinyusb/mp_usbd_runtime.c)
- [shared/tinyusb/tusb_config.h](shared/tinyusb/tusb_config.h)
- [tests/thread/thread_stdin.py](tests/thread/thread_stdin.py)

</details>



## Purpose and Scope

The USB Device subsystem in MicroPython enables microcontroller ports to act as USB peripheral devices connecting to a host system. It supports standard device classes such as Communication Device Class (CDC / Virtual COM Port), Mass Storage Class (MSC), and Human Interface Device (HID), alongside flexible runtime-configurable USB devices. MicroPython primarily integrates the **TinyUSB** stack through a shared architecture layer, while some ports maintain legacy stack alternatives.

This page covers the shared USB device stack architecture, TinyUSB integration routines, core device classes, runtime USB device structures, and port-level realization.

---

## 1. TinyUSB Integration and Shared Stack Architecture

MicroPython abstracts platform-specific USB controller drivers by utilizing TinyUSB as the underlying protocol engine. The shared architecture layer in `shared/tinyusb/` provides unified initialization helpers, task handlers, scheduling integration, and configuration descriptor builders.

The core interface is defined in `shared/tinyusb/mp_usbd.h` [shared/tinyusb/mp_usbd.h:1-181](), which exposes initialization routines like `mp_usbd_init()` and periodic task hooks like `mp_usbd_task()`.

```mermaid
graph TD
    subgraph "Python Runtime"
      A["mp_usbd_task_callback"] --> B["mp_usbd_task"]
    end
    subgraph "TinyUSB Stack"
      B --> C["tusb_init"]
      C --> D["dcd_init"]
    end
    subgraph "Hardware Layer"
      D --> E["USB Controller PHY"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 1: TinyUSB Initialization and Task Execution Pipeline linking runtime entrypoints to hardware control drivers.*

Sources: `shared/tinyusb/mp_usbd.h` [shared/tinyusb/mp_usbd.h:64-126]()

---

## 2. Standard Device Classes (CDC, MSC, and HID)

MicroPython pre-configures standard device classes to provide out-of-the-box functionality like the primary REPL via a Virtual COM Port (CDC), filesystem access via Mass Storage (MSC), and interface peripherals via HID.

The built-in configuration descriptors are assembled dynamically based on active enablement flags. The configuration descriptor length and layout are computed via helper macros:

```c
#define MP_USBD_BUILTIN_DESC_CFG_LEN ( \
    (CFG_TUD_CDC ? (TUD_CDC_DESC_LEN) : 0) + \
    (CFG_TUD_MSC ? (TUD_MSC_DESC_LEN) : 0) + \
    (CFG_TUD_NCM ? (TUD_CDC_NCM_DESC_LEN) : 0) + \
    TUD_CONFIG_DESC_LEN)
```
*Cited from [shared/tinyusb/mp_usbd.h:94-99]()*

- **CDC (Virtual COM Port)**: Manages command and data endpoints for serial stream redirection.
- **MSC (Mass Storage Class)**: Exposes block devices (such as internal flash or SD cards) as USB drives to the host.
- **HID (Human Interface Device)**: Implements reports for keyboards, mice, or custom generic input/output devices.

```mermaid
graph TD
    subgraph "USB Host"
      Host["Host OS Driver Stack"] -->|Control / Bulk Transfers| Endpoint["Endpoint FIFO"]
    end
    subgraph "MicroPython USB Stack"
      Endpoint -->|Parsed by| TUSB["TinyUSB Core (tusb_init)"]
      TUSB -->|Callbacks| CDC["mp_usbd_cdc.c"]
      TUSB -->|Callbacks| MSC["Storage / Block Device"]
      TUSB -->|Callbacks| HID["HID Report Handlers"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 2: Standard Device Class Data Flow mapping host transfers through TinyUSB core down to specific class modules.*

Sources: `shared/tinyusb/mp_usbd.h` [shared/tinyusb/mp_usbd.h:93-102](), `shared/tinyusb/mp_usbd_cdc.c` [shared/tinyusb/mp_usbd_cdc.c:1-40]()

---

## 3. Runtime USB Devices and Custom Configurations

When `MICROPY_HW_ENABLE_USB_RUNTIME_DEVICE` is enabled, MicroPython allows user scripts or advanced configurations to dynamically define USB device descriptors, string tables, and endpoint callback handlers at runtime without recompiling firmware.

The state for a runtime USB device is encapsulated in the `mp_obj_usb_device_t` structure:

```c
typedef struct {
    mp_obj_base_t base;

    mp_obj_t desc_dev; // Device descriptor bytes
    mp_obj_t desc_cfg; // Configuration descriptor bytes
    mp_obj_t desc_strs; // List/dict for string descriptors

    // Runtime device driver callback functions
    mp_obj_t open_itf_cb;
    mp_obj_t reset_cb;
    mp_obj_t control_xfer_cb;
    mp_obj_t xfer_cb;

    mp_obj_t builtin_driver; 

    bool active; 
    bool trigger; 

    mp_obj_t xfer_data[CFG_TUD_ENDPPOINT_MAX][2];
    mp_obj_array_t *control_data;

    mp_uint_t num_pend_excs;
    mp_obj_t pend_excs[MP_USBD_MAX_PEND_EXCS];
} mp_obj_usb_device_t;
```
*Cited from [shared/tinyusb/mp_usbd.h:132-164]()*

This object model lets Python bindings interact with low-level control transfers and intercept endpoint requests via Python callback functions.

```mermaid
graph TD
    subgraph "Python Script Space"
      PyDev["usb.Device(...)"] -->|Configures Descriptors| UsbdObj["mp_obj_usb_device_t"]
    end
    subgraph "C Runtime Layer"
      UsbdObj -->|Registers Callbacks| RuntimeCB["mp_usbd_init / mp_usbd_deinit"]
      RuntimeCB -->|Interceps Control Transfers| ControlXfer["control_xfer_cb"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 3: Runtime USB Device Architecture bridging Python user instantiation objects (`mp_obj_usb_device_t`) to low-level TinyUSB control transfer callbacks.*

Sources: `shared/tinyusb/mp_usbd.h` [shared/tinyusb/mp_usbd.h:122-177](), `extmod/machine_usb_device.c` [extmod/machine_usb_device.c:1-50]()

---

## 4. Port-Specific Implementation Example: STM32

Ports integrate the USB hardware using either proprietary vendor stacks (such as ST's Cube HAL USB Device library) or TinyUSB. For instance, the STM32 port configures low-level USB FS/HS peripherals, GPIO alternate functions, and FIFO buffer allocations within `ports/stm32/usb.c` and `ports/stm32/usbd_conf.c`.

Low-level initialization configures the physical pins and interrupts:

```c
#if MICROPY_HW_USB_FS
static void mp_usbd_ll_init_fs(void) {
    // Configure USB GPIOs, VBUS detection, and enable peripheral clocks
    ...
}
#endif
```
*Cited from [ports/stm32/usbd_conf.c:92-95]()*

FIFO sizing for multiple endpoints and VCP channels is statically partitioned to maximize packet throughput depending on whether Full-Speed (FS) or High-Speed (HS) PHY is selected [ports/stm32/usb.c:100-186]().

```mermaid
graph TD
    subgraph "STM32 Port Layer"
      Main["main.c"] --> InitUSB["usb.c: usb_init()"]
      InitUSB --> Conf["usbd_conf.c: mp_usbd_ll_init_fs()"]
      Conf --> HAL["STM32 PCD HAL Driver"]
    end
    subgraph "Hardware PHY"
      HAL --> USBRegs["USB_OTG_FS / USB_DRD_FS Registers"]
    end

    classDef default stroke:#333,fill:none;
```
*Diagram 4: STM32 USB Initialization Flow mapping port startup routines to hardware peripheral register configurations.*

Sources: `ports/stm32/usb.c` [ports/stm32/usb.c:84-186](), `ports/stm32/usbd_conf.c` [ports/stm32/usbd_conf.c:41-110]()

---

# Page: Graphics and Misc Modules

# Graphics and Misc Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/esp8266/tutorial/repl.rst](docs/esp8266/tutorial/repl.rst)
- [docs/library/framebuf.rst](docs/library/framebuf.rst)
- [docs/library/re.rst](docs/library/re.rst)
- [docs/library/select.rst](docs/library/select.rst)
- [docs/reference/repl.rst](docs/reference/repl.rst)
- [extmod/modcryptolib.c](extmod/modcryptolib.c)
- [extmod/modframebuf.c](extmod/modframebuf.c)
- [extmod/modhashlib.c](extmod/modhashlib.c)
- [extmod/modre.c](extmod/modre.c)
- [extmod/modselect.c](extmod/modselect.c)
- [ports/nrf/boards/MICROBIT/modules/microbitimage.c](ports/nrf/boards/MICROBIT/modules/microbitimage.c)
- [ports/unix/variants/mpconfigvariant_common.h](ports/unix/variants/mpconfigvariant_common.h)
- [py/modthread.c](py/modthread.c)
- [py/objattrtuple.c](py/objattrtuple.c)
- [py/objclosure.c](py/objclosure.c)
- [py/objgetitemiter.c](py/objgetitemiter.c)
- [py/objmap.c](py/objmap.c)
- [py/objobject.c](py/objobject.c)
- [py/objrange.c](py/objrange.c)
- [py/objslice.c](py/objslice.c)
- [py/objzip.c](py/objzip.c)
- [tests/basics/bytearray_byte_operations.py](tests/basics/bytearray_byte_operations.py)
- [tests/basics/bytes_find.py](tests/basics/bytes_find.py)
- [tests/basics/bytes_index.py](tests/basics/bytes_index.py)
- [tests/basics/class_delattr_setattr.py](tests/basics/class_delattr_setattr.py)
- [tests/basics/gen_yield_from_stopped.py](tests/basics/gen_yield_from_stopped.py)
- [tests/basics/slice_indices.py](tests/basics/slice_indices.py)
- [tests/basics/slice_op.py](tests/basics/slice_op.py)
- [tests/basics/slice_op.py.exp](tests/basics/slice_op.py.exp)
- [tests/basics/stopiteration.py](tests/basics/stopiteration.py)
- [tests/basics/string_find.py](tests/basics/string_find.py)
- [tests/basics/string_index.py](tests/basics/string_index.py)
- [tests/extmod/framebuf1.py](tests/extmod/framebuf1.py)
- [tests/extmod/framebuf1.py.exp](tests/extmod/framebuf1.py.exp)
- [tests/extmod/framebuf2.py](tests/extmod/framebuf2.py)
- [tests/extmod/framebuf_blit.py](tests/extmod/framebuf_blit.py)
- [tests/extmod/framebuf_blit.py.exp](tests/extmod/framebuf_blit.py.exp)
- [tests/extmod/framebuf_bounds.py](tests/extmod/framebuf_bounds.py)
- [tests/extmod/framebuf_bounds.py.exp](tests/extmod/framebuf_bounds.py.exp)
- [tests/extmod/framebuf_ellipse.py](tests/extmod/framebuf_ellipse.py)
- [tests/extmod/framebuf_ellipse.py.exp](tests/extmod/framebuf_ellipse.py.exp)
- [tests/extmod/framebuf_palette.py](tests/extmod/framebuf_palette.py)
- [tests/extmod/framebuf_palette.py.exp](tests/extmod/framebuf_palette.py.exp)
- [tests/extmod/framebuf_polygon.py](tests/extmod/framebuf_polygon.py)
- [tests/extmod/framebuf_polygon.py.exp](tests/extmod/framebuf_polygon.py.exp)
- [tests/extmod/re_start_end_pos.py](tests/extmod/re_start_end_pos.py)
- [tests/extmod/select_ipoll.py](tests/extmod/select_ipoll.py)
- [tests/extmod/select_poll_basic.py](tests/extmod/select_poll_basic.py)
- [tests/extmod/select_poll_custom.py](tests/extmod/select_poll_custom.py)
- [tests/extmod/select_poll_custom.py.exp](tests/extmod/select_poll_custom.py.exp)
- [tests/extmod/select_poll_eintr.py](tests/extmod/select_poll_eintr.py)
- [tests/extmod/select_poll_eintr.py.exp](tests/extmod/select_poll_eintr.py.exp)
- [tests/extmod/select_poll_fd.py](tests/extmod/select_poll_fd.py)
- [tests/extmod/select_poll_udp.py](tests/extmod/select_poll_udp.py)
- [tests/extmod/socket_udp_nonblock.py](tests/extmod/socket_udp_nonblock.py)
- [tests/extmod/tls_noleak.py](tests/extmod/tls_noleak.py)
- [tests/extmod/tls_threads.py](tests/extmod/tls_threads.py)
- [tests/extmod/vfs_fat_ilistdir_del.py](tests/extmod/vfs_fat_ilistdir_del.py)
- [tests/extmod/vfs_lfs_ilistdir_del.py](tests/extmod/vfs_lfs_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_del.py](tests/extmod/vfs_posix_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py](tests/extmod/vfs_posix_ilistdir_filter.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py.exp](tests/extmod/vfs_posix_ilistdir_filter.py.exp)
- [tests/unicode/unicode_slice.py](tests/unicode/unicode_slice.py)

</details>



This section details the implementation and internal architecture of MicroPython's extended utility modules residing in the `extmod/` directory. These modules provide high-performance graphics manipulation (`framebuf`), asynchronous I/O multiplexing (`select`), regular expression matching (`re`), and cryptographic hashing (`hashlib`), tailored specifically for resource-constrained embedded systems.

---

## 6.6.1 Frame Buffer Manipulation (`framebuf`)

The `framebuf` module provides a pixel-addressable memory buffer designed for bitmap graphics generation, supporting various monochrome, grayscale, and color formats. It allows direct manipulation of a byte array using geometric primitives, text rendering, and image blitting before transmitting the frame to physical displays.

### Core Data Structures and Formats

The core state of a frame buffer is managed by `mp_obj_framebuf_t`, which tracks the underlying buffer object, direct memory pointers, dimensions, stride, and color format [extmod/modframebuf.c:37-43]().

```c
typedef struct _mp_obj_framebuf_t {
    mp_obj_base_t base;
    mp_obj_t buf_obj; // store to prevent GC reclamation
    void *buf;
    uint16_t width, height, stride;
    uint8_t format;
} mp_obj_framebuf_t;
```
*(Sources: [extmod/modframebuf.c:37-43]())*

Supported pixel formats include:
- `FRAMEBUF_MVLSB` (0): Monochrome vertical LSB-first [extmod/modframebuf.c:60]()
- `FRAMEBUF_RGB565` (1): 16-bit color format (5-6-5 bits for R-G-B) [extmod/modframebuf.c:61]()
- `FRAMEBUF_GS4_HMSB` (2): 4-bit grayscale, horizontal most-significant-bit [extmod/modframebuf.c:63]()
- `FRAMEBUF_MHLSB` (3) / `FRAMEBUF_MHMSB` (4): Monochrome horizontal LSB/MSB [extmod/modframebuf.c:65-66]()
- `FRAMEBUF_GS2_HMSB` (5): 2-bit grayscale, horizontal MSB [extmod/modframebuf.c:62]()
- `FRAMEBUF_GS8` (6): 8-bit grayscale [extmod/modframebuf.c:64]()

### Dispatcher Pattern

To execute drawing routines efficiently across different memory layouts without runtime conditional overhead per pixel, MicroPython uses a function pointer protocol table (`mp_framebuf_p_t`) containing format-specific implementations for `setpixel`, `getpixel`, and `fill_rect` [extmod/modframebuf.c:49-57]().

```c
typedef void (*setpixel_t)(const mp_obj_framebuf_t *, unsigned int, unsigned int, uint32_t);
typedef uint32_t (*getpixel_t)(const mp_obj_framebuf_t *, unsigned int, unsigned int);
typedef void (*fill_rect_t)(const mp_obj_framebuf_t *, unsigned int, unsigned int, unsigned int, unsigned int, uint32_t);

typedef struct _mp_framebuf_p_t {
    setpixel_t setpixel;
    getpixel_t getpixel;
    fill_rect_t fill_rect;
} mp_framebuf_p_t;
```
*(Sources: [extmod/modframebuf.c:49-57]())*

### Drawing Primitives and Methods

The `FrameBuffer` class exposes methods defined in documentation [docs/library/framebuf.rst:10-150]():
- **Geometric Primitives**: `fill(c)` [docs/library/framebuf.rst:61](), `pixel(x, y[, c])` [docs/library/framebuf.rst:65](), `hline`, `vline`, `line` [docs/library/framebuf.rst:70-72](), `rect` [docs/library/framebuf.rst:80](), `ellipse` [docs/library/framebuf.rst:87](), and `poly` [docs/library/framebuf.rst:101]().
- **Text Rendering**: `text(s, x, y[, c])` uses a built-in 8x8 bitmap font (`font_petme128_8x8.h`) [extmod/modframebuf.c:35]().
- **Compositing**: `scroll(xstep, ystep)` [docs/library/framebuf.rst:126]() and `blit(fbuf, x, y, key=-1, palette=None)` [docs/library/framebuf.rst:131]() supporting cross-format rendering via palette lookups.

```mermaid
title "FrameBuffer Pixel Mapping & Dispatch Architecture"
graph TD
    A["Python FrameBuffer API"] --> B["mp_obj_framebuf_t"]
    B --> C{Format Type}
    C -->|FRAMEBUF_RGB565| D["rgb565_setpixel()"]
    C -->|FRAMEBUF_MVLSB| E["mvlsb_setpixel()"]
    C -->|FRAMEBUF_MHMSB| F["mono_horiz_setpixel()"]
    D --> G["Raw Memory Buffer (bytearray)"]
    E --> G
    F --> G
```
*(Sources: [extmod/modframebuf.c:37-138](), [docs/library/framebuf.rst:31-51]())*

---

## 6.6.2 Multiplexing I/O (`select`)

The `select` module provides asynchronous stream polling capabilities via `select.poll` and `select.select` (when enabled), bridging underlying file descriptors and stream object protocols [extmod/modselect.c:36-112]().

### Internal Data Structures

Polling is structured around two key types defined in `extmod/modselect.c`:
1. `poll_obj_t`: Represents a single pollable entity, containing the MicroPython object reference, an `ioctl` stream method pointer, and event/revents bitmasks [extmod/modselect.c:66-83]().
2. `poll_set_t`: Maintains a dictionary mapping active objects to their corresponding `poll_obj_t` entries, alongside POSIX `pollfd` arrays when optimizations are active [extmod/modselect.c:85-97]().

```c
typedef struct _poll_obj_t {
    mp_obj_t obj;
    mp_uint_t (*ioctl)(mp_obj_t obj, mp_uint_t request, uintptr_t arg, int *errcode);
    #if MICROPY_PY_SELECT_POSIX_OPTIMISATIONS
    struct pollfd *pollfd;
    uint16_t nonfd_events;
    uint16_t nonfd_revents;
    #else
    mp_uint_t events;
    mp_uint_t revents;
    #endif
} poll_obj_t;

typedef struct _poll_set_t {
    mp_map_t map;
    #if MICROPY_PY_SELECT_POSIX_OPTIMISATIONS
    unsigned short alloc;
    unsigned short max_used;
    unsigned short used;
    struct pollfd *pollfds;
    #endif
} poll_set_t;
```
*(Sources: [extmod/modselect.c:66-97]())*

### POSIX Optimisations

When `MICROPY_PY_SELECT_POSIX_OPTIMISATIONS` is enabled (common on Unix and OS-backed ports), MicroPython maps `MP_STREAM_POLL_*` flags directly to standard POSIX `poll.h` (`POLLIN`, `POLLOUT`, `POLLERR`, `POLLHUP`, `POLLNVAL`), avoiding translation overhead during system calls [extmod/modselect.c:42-53](). Objects possessing real file descriptors are grouped into a contiguous `struct pollfd` array for direct kernel polling via `poll()`, while non-file-descriptor stream objects are polled iteratively via `ioctl(MP_STREAM_POLL)` [extmod/modselect.c:55-58]().

```mermaid
title "Select Polling Set and File Descriptor Management"
graph TD
    A["select.poll()"] --> B["poll_set_t"]
    B --> C{Has File Descriptor?}
    C -->|Yes| D["poll_set_add_fd()"]
    D --> E["struct pollfd Array"]
    E --> F["Native poll() System Call"]
    C -->|No| G["Non-FD Stream Object"]
    G --> H["Periodic ioctl(MP_STREAM_POLL)"]
```
*(Sources: [extmod/modselect.c:85-180]())*

---

## 6.6.3 Regular Expressions (`re`)

The `re` module embeds the lightweight `re1.5` regular expression engine to provide regular expression pattern matching and extraction [extmod/modre.c:40-44]().

### Object Representation

- `mp_obj_re_t`: Encapsulates a compiled bytecode program structure (`ByteProg`) representing the parsed regular expression [extmod/modre.c:48-51]().
- `mp_obj_match_t`: Encapsulates search results, containing the match count, source subject string object, and an array of pointer captures (`caps`) [extmod/modre.c:53-58]().

```c
typedef struct _mp_obj_re_t {
    mp_obj_base_t base;
    ByteProg re;
} mp_obj_re_t;

typedef struct _mp_obj_match_t {
    mp_obj_base_t base;
    int num_matches;
    mp_obj_t str;
    const char *caps[0];
} mp_obj_match_t;
```
*(Sources: [extmod/modre.c:48-58]())*

### Methods and Operations

The compiled regex object exposes matching methods (`match`, `search`), while the resulting match object exposes group retrieval (`group()`, `groups()`) [extmod/modre.c:71-103]() and positional slicing (`span()`, `start()`, `end()`) with UTF-8 index conversion support [extmod/modre.c:105-164]().

---

## 6.6.4 Hashing and Cryptography (`hashlib`)

The `hashlib` module (`extmod/modhashlib.c`) exposes common cryptographic hash algorithms (such as SHA256, SHA1, and MD5 depending on build configuration) optimized for microcontrollers. It wraps underlying cryptographic primitives into standard MicroPython stream-compatible objects supporting `.update(data)` and `.digest()` methods.

---

## Summary of Configuration Flags

| Module | Configuration Macro | Description |
| :--- | :--- | :--- |
| `framebuf` | `MICROPY_PY_FRAMEBUF` | Enables the `framebuf` module and `FrameBuffer` class. |
| `select` | `MICROPY_PY_SELECT` | Enables the `select` module. |
| `select` | `MICROPY_PY_SELECT_POSIX_OPTIMISATIONS` | Uses native `poll.h` structures for file descriptors. |
| `re` | `MICROPY_PY_RE` | Enables the `re` module utilizing the `re1.5` engine. |
| `hashlib` | `MICROPY_PY_HASHLIB` | Enables cryptographic hashing functions. |

*(Sources: [extmod/modframebuf.c:33](), [extmod/modselect.c:36](), [extmod/modselect.c:42](), [extmod/modre.c:40]())*

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/mpremote.rst](docs/reference/mpremote.rst)
- [docs/reference/packages.rst](docs/reference/packages.rst)
- [docs/reference/pyboard.py.rst](docs/reference/pyboard.py.rst)
- [examples/network/http_server_simplistic.py](examples/network/http_server_simplistic.py)
- [ports/stm32/mboot/mboot.py](ports/stm32/mboot/mboot.py)
- [tools/mpremote/README.md](tools/mpremote/README.md)
- [tools/mpremote/mpremote/commands.py](tools/mpremote/mpremote/commands.py)
- [tools/mpremote/mpremote/console.py](tools/mpremote/mpremote/console.py)
- [tools/mpremote/mpremote/main.py](tools/mpremote/mpremote/main.py)
- [tools/mpremote/mpremote/mip.py](tools/mpremote/mpremote/mip.py)
- [tools/mpremote/mpremote/mp_errno.py](tools/mpremote/mpremote/mp_errno.py)
- [tools/mpremote/mpremote/repl.py](tools/mpremote/mpremote/repl.py)
- [tools/mpremote/mpremote/transport.py](tools/mpremote/mpremote/transport.py)
- [tools/mpremote/mpremote/transport_serial.py](tools/mpremote/mpremote/transport_serial.py)
- [tools/mpremote/tests/README.md](tools/mpremote/tests/README.md)
- [tools/mpremote/tests/_test_mount_readinto_array.py](tools/mpremote/tests/_test_mount_readinto_array.py)
- [tools/mpremote/tests/_test_mount_write_array.py](tools/mpremote/tests/_test_mount_write_array.py)
- [tools/mpremote/tests/run-mpremote-tests.sh](tools/mpremote/tests/run-mpremote-tests.sh)
- [tools/mpremote/tests/test_errno.sh](tools/mpremote/tests/test_errno.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh](tools/mpremote/tests/test_eval_exec_run.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh.exp](tools/mpremote/tests/test_eval_exec_run.sh.exp)
- [tools/mpremote/tests/test_filesystem.sh](tools/mpremote/tests/test_filesystem.sh)
- [tools/mpremote/tests/test_filesystem.sh.exp](tools/mpremote/tests/test_filesystem.sh.exp)
- [tools/mpremote/tests/test_fs_tree.sh](tools/mpremote/tests/test_fs_tree.sh)
- [tools/mpremote/tests/test_fs_tree.sh.exp](tools/mpremote/tests/test_fs_tree.sh.exp)
- [tools/mpremote/tests/test_mip_local_install.sh](tools/mpremote/tests/test_mip_local_install.sh)
- [tools/mpremote/tests/test_mip_local_install.sh.exp](tools/mpremote/tests/test_mip_local_install.sh.exp)
- [tools/mpremote/tests/test_mount.sh](tools/mpremote/tests/test_mount.sh)
- [tools/mpremote/tests/test_mount.sh.exp](tools/mpremote/tests/test_mount.sh.exp)
- [tools/mpremote/tests/test_recursive_cp.sh](tools/mpremote/tests/test_recursive_cp.sh)
- [tools/mpremote/tests/test_recursive_cp.sh.exp](tools/mpremote/tests/test_recursive_cp.sh.exp)
- [tools/mpremote/tests/test_resume.sh](tools/mpremote/tests/test_resume.sh)
- [tools/mpremote/tests/test_resume.sh.exp](tools/mpremote/tests/test_resume.sh.exp)
- [tools/mpremote/tests/test_unicode.sh](tools/mpremote/tests/test_unicode.sh)
- [tools/mpremote/tests/test_unicode.sh.exp](tools/mpremote/tests/test_unicode.sh.exp)
- [tools/pyboard.py](tools/pyboard.py)

</details>



This page documents the utilities and infrastructure provided by MicroPython for interacting with devices, managing code, testing, cross-compilation, and building documentation. These tools bridge the gap between host-side development and execution on target hardware.

As a parent page, this document provides a high-level overview. For detailed technical information, see the respective child pages:
- Remote Development Tools: [Remote Development Tools](#7.1)
- Testing and CI: [Testing and CI](#7.2)
- Cross-compilation and MPY Tools: [Cross-compilation and MPY Tools](#7.3)
- Documentation System: [Documentation System](#7.4)

```mermaid
graph TD
    subgraph "Development Tools Ecosystem"
        RemoteTools["Remote Development Tools"]
        TestTools["Testing and CI"]
        CrossCompTools["Cross-compilation and MPY Tools"]
        DocTools["Documentation System"]
    end
    
    RemoteTools -->|"mpremote / pyboard.py / mip"| Device["MicroPython Device"]
    TestTools -->|"run-tests.py / ci.sh"| TestExec["Test Suite & Quality Assurance"]
    CrossCompTools -->|"mpy-cross / mpy-tool.py"| Bytecode[".mpy Bytecode Files"]
    DocTools -->|"Sphinx / cpydiff"| Documentation["User & Reference Docs"]
```
Sources: [tools/pyboard.py:1-70,] [tools/mpremote/mpremote/main.py:1-45,] [tools/ci.sh:1-50]()

## Remote Development Tools

MicroPython offers robust host-side tools for communicating with connected devices over serial, network, or process channels (`tools/pyboard.py` and `tools/mpremote/mpremote/main.py`). These utilities handle raw REPL interactions, script execution, file management, and package installation via `mip` (`tools/mpremote/mpremote/mip.py`).

For complete details on device interaction, transport classes (`SerialTransport` in `tools/mpremote/mpremote/transport_serial.py`), mounting local directories, and package management, see [Remote Development Tools](#7.1).

```mermaid
graph TD
    subgraph "Remote Tools Space"
        PyboardScript["Pyboard Class\ntools/pyboard.py"]
        MPRemoteMain["mpremote Main Module\ntools/mpremote/mpremote/main.py"]
        MipModule["mip Package Installer\ntools/mpremote/mpremote/mip.py"]
    end
    
    PyboardScript -->|"Executes via Raw REPL"| TargetDevice["Target Device"]
    MPRemoteMain -->|"Manages Transports"| SerialTrans["SerialTransport\ntools/mpremote/mpremote/transport_serial.py"]
    MPRemoteMain -->|"Integrates"| MipModule
    MipModule -->|"Installs Packages"| TargetDevice
```
Sources: [tools/pyboard.py:28-68,] [tools/mpremote/mpremote/main.py:1-45,] [tools/mpremote/mpremote/mip.py:1-15,] [tools/mpremote/mpremote/transport_serial.py:49-65]()

## Testing and CI

Quality assurance in MicroPython relies on automated test suites and continuous integration pipelines. The primary test runner (`tests/run-tests.py`) discovers and executes tests against the Unix port, target hardware via `pyboard.py` / `mpremote`, or QEMU emulators. Additionally, `tools/ci.sh` coordinates build and test steps across all supported architectures within GitHub Actions workflows.

For detailed documentation on writing tests, running benchmarks, test wiring, and CI configurations, see [Testing and CI](#7.2).

```mermaid
graph TD
    subgraph "Testing & CI Space"
        CIScript["CI Script\ntools/ci.sh"]
        TestRunner["Test Runner\ntests/run-tests.py"]
        Workflows["GitHub Actions\n.github/workflows/"]
    end
    
    Workflows -->|"Invokes"| CIScript
    CIScript -->|"Executes Tests"| TestRunner
    TestRunner -->|"Runs Against"| UnixPort["Unix Port / Target Device"]
```
Sources: [tools/ci.sh:1-100,] [tests/run-tests.py:1-100]()

## Cross-compilation and MPY Tools

To optimize memory usage and execution speed on constrained hardware, MicroPython provides cross-compilation infrastructure. The `mpy-cross` compiler translates Python source files into compact bytecode files (`.mpy`), while utility scripts like `tools/mpy-tool.py` inspect, disassemble, and merge bytecode and native modules.

For examples of compiling native modules (`.mpy`), format versions, and tool usage, see [Cross-compilation and MPY Tools](#7.3).

```mermaid
graph TD
    subgraph "Cross-compilation Space"
        SourcePy["Python Source .py"]
        MPYCross["mpy-cross Compiler"]
        MPYTool["MPY Inspection Tool\ntools/mpy-tool.py"]
        MPYFile["Persistent Code .mpy"]
    end
    
    SourcePy -->|"Compiled by"| MPYCross
    MPYCross -->|"Produces"| MPYFile
    MPYFile -->|"Inspected by"| MPYTool
```
Sources: [tools/ci.sh:126-154,] [py/makeversionhdr.py:1-50]()

## Documentation System

MicroPython's documentation is built using Sphinx (`docs/`), providing comprehensive library references, quick reference guides, and port-specific documentation. The ecosystem also includes helper scripts for tracking CPython compatibility differences (`cpydiff`) and integrating package indices with `micropython-lib`.

For details on the Sphinx document layout, configuration, and writing documentation, see [Documentation System](#7.4).

```mermaid
graph TD
    subgraph "Documentation Space"
        SphinxDocs["Sphinx Documentation\ndocs/"]
        LibraryRef["Library Reference"]
        CpydiffGen["Cpydiff Generator"]
        MicropythonLib["micropython-lib Repository"]
    end
    
    SphinxDocs -->|"Includes"| LibraryRef
    SphinxDocs -->|"Generates"| CpydiffGen
    SphinxDocs -->|"References"| MicropythonLib
```
Sources: [docs/reference/packages.rst:1-50,] [docs/reference/mpremote.rst:1-40]()

---

# Page: Remote Development Tools

# Remote Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/mpremote.rst](docs/reference/mpremote.rst)
- [docs/reference/packages.rst](docs/reference/packages.rst)
- [docs/reference/pyboard.py.rst](docs/reference/pyboard.py.rst)
- [examples/network/http_server_simplistic.py](examples/network/http_server_simplistic.py)
- [ports/stm32/mboot/mboot.py](ports/stm32/mboot/mboot.py)
- [tools/mpremote/README.md](tools/mpremote/README.md)
- [tools/mpremote/mpremote/commands.py](tools/mpremote/mpremote/commands.py)
- [tools/mpremote/mpremote/console.py](tools/mpremote/mpremote/console.py)
- [tools/mpremote/mpremote/main.py](tools/mpremote/mpremote/main.py)
- [tools/mpremote/mpremote/mip.py](tools/mpremote/mpremote/mip.py)
- [tools/mpremote/mpremote/mp_errno.py](tools/mpremote/mpremote/mp_errno.py)
- [tools/mpremote/mpremote/repl.py](tools/mpremote/mpremote/repl.py)
- [tools/mpremote/mpremote/transport.py](tools/mpremote/mpremote/transport.py)
- [tools/mpremote/mpremote/transport_serial.py](tools/mpremote/mpremote/transport_serial.py)
- [tools/mpremote/tests/README.md](tools/mpremote/tests/README.md)
- [tools/mpremote/tests/_test_mount_readinto_array.py](tools/mpremote/tests/_test_mount_readinto_array.py)
- [tools/mpremote/tests/_test_mount_write_array.py](tools/mpremote/tests/_test_mount_write_array.py)
- [tools/mpremote/tests/run-mpremote-tests.sh](tools/mpremote/tests/run-mpremote-tests.sh)
- [tools/mpremote/tests/test_errno.sh](tools/mpremote/tests/test_errno.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh](tools/mpremote/tests/test_eval_exec_run.sh)
- [tools/mpremote/tests/test_eval_exec_run.sh.exp](tools/mpremote/tests/test_eval_exec_run.sh.exp)
- [tools/mpremote/tests/test_filesystem.sh](tools/mpremote/tests/test_filesystem.sh)
- [tools/mpremote/tests/test_filesystem.sh.exp](tools/mpremote/tests/test_filesystem.sh.exp)
- [tools/mpremote/tests/test_fs_tree.sh](tools/mpremote/tests/test_fs_tree.sh)
- [tools/mpremote/tests/test_fs_tree.sh.exp](tools/mpremote/tests/test_fs_tree.sh.exp)
- [tools/mpremote/tests/test_mip_local_install.sh](tools/mpremote/tests/test_mip_local_install.sh)
- [tools/mpremote/tests/test_mip_local_install.sh.exp](tools/mpremote/tests/test_mip_local_install.sh.exp)
- [tools/mpremote/tests/test_mount.sh](tools/mpremote/tests/test_mount.sh)
- [tools/mpremote/tests/test_mount.sh.exp](tools/mpremote/tests/test_mount.sh.exp)
- [tools/mpremote/tests/test_recursive_cp.sh](tools/mpremote/tests/test_recursive_cp.sh)
- [tools/mpremote/tests/test_recursive_cp.sh.exp](tools/mpremote/tests/test_recursive_cp.sh.exp)
- [tools/mpremote/tests/test_resume.sh](tools/mpremote/tests/test_resume.sh)
- [tools/mpremote/tests/test_resume.sh.exp](tools/mpremote/tests/test_resume.sh.exp)
- [tools/mpremote/tests/test_unicode.sh](tools/mpremote/tests/test_unicode.sh)
- [tools/mpremote/tests/test_unicode.sh.exp](tools/mpremote/tests/test_unicode.sh.exp)
- [tools/pyboard.py](tools/pyboard.py)

</details>



This document provides a detailed overview of the two main tools for interacting with MicroPython devices: `mpremote` and `pyboard.py`. These tools allow you to remotely control, manage files, execute code, and interact with MicroPython devices over serial connections.

## Purpose and Scope

`mpremote` and `pyboard.py` serve as bridges between your development machine and MicroPython devices. While they share some functionality, they have different capabilities and use cases:

- **pyboard.py**: A standalone Python script that provides basic interaction with MicroPython devices, including code execution and filesystem operations.
- **mpremote**: A more comprehensive command-line tool with advanced features like local directory mounting, package management, and a rich command set.

Sources: [tools/pyboard.py:28-68](), [tools/mpremote/mpremote/main.py:1-18]()

## Tools Overview

### Remote Development Architecture

```mermaid
graph TD
    subgraph "Communication Tools"
        mpremote["tools/mpremote/mpremote/main.py"]
        pyboard["tools/pyboard.py"]
    end
    
    subgraph "MicroPython Device"
        rawREPL["Raw REPL Mode"]
        friendlyREPL["Friendly REPL Mode"]
        fs["Device Filesystem"]
        python["Python Interpreter"]
    end
    
    mpremote -->|"connects to"| rawREPL
    mpremote -->|"manages"| fs
    mpremote -->|"executes code on"| python
    mpremote -->|"switches to"| friendlyREPL
    
    pyboard -->|"connects to"| rawREPL
    pyboard -->|"manages"| fs
    pyboard -->|"executes code on"| python
```

Sources: [tools/mpremote/mpremote/main.py:1-45](), [tools/pyboard.py:28-68]()

### Communication Protocol

Both tools use a similar approach to communicate with MicroPython devices:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "Tool (tools/mpremote/mpremote/transport_serial.py)"
    participant Device as "MicroPython Device"
    
    User->>Tool: Run command
    Tool->>Device: Connect to device
    Tool->>Device: Enter raw REPL mode
    Tool->>Device: Send command/script
    Device->>Tool: Return result
    Tool->>User: Display output
    
    alt If interactive REPL requested
        Tool->>Device: Enter friendly REPL
        loop Until exit
            User->>Tool: Input
            Tool->>Device: Forward input
            Device->>Tool: Return output
            Tool->>User: Display output
        end
    end
    
    Tool->>Device: Disconnect
```

Sources: [tools/pyboard.py:380-420](), [tools/mpremote/mpremote/transport_serial.py:144-178]()

## pyboard.py: Basic Device Interaction

The `pyboard.py` tool is a standalone Python script that provides basic interaction with MicroPython devices. It can be used as a command-line tool or imported as a Python module in your scripts.

### Key Components

```mermaid
classDiagram
    class Pyboard {
        +enter_raw_repl()
        +exit_raw_repl()
        +exec_(command)
        +execfile(filename)
        +fs_ls(path)
        +fs_cat(path)
        +fs_cp(src, dest)
        +fs_mkdir(path)
        +fs_rmdir(path)
        +fs_rm(path)
    }
    
    class TelnetToSerial {
        +read()
        +write()
        +inWaiting()
    }
    
    class ProcessToSerial {
        +read()
        +write()
        +inWaiting()
    }
    
    class ProcessPtyToTerminal {
        +read()
        +write()
        +inWaiting()
    }
    
    Pyboard --> TelnetToSerial: uses
    Pyboard --> ProcessToSerial: uses
    Pyboard --> ProcessPtyToTerminal: uses
```

Sources: [tools/pyboard.py:268-694](), [tools/pyboard.py:104-167](), [tools/pyboard.py:169-218](), [tools/pyboard.py:221-266]()

### Usage Examples

```
# Run a script on the device
pyboard.py --device /dev/ttyACM0 script.py

# Execute a command on the device
pyboard.py --device /dev/ttyACM0 -c "import machine; machine.reset()"

# File operations
pyboard.py --device /dev/ttyACM0 -f cp main.py :main.py
pyboard.py --device /dev/ttyACM0 -f ls
pyboard.py --device /dev/ttyACM0 -f cat boot.py
```

The `pyboard.py` tool provides a Python API that can be used in scripts:

```python
import pyboard
pyb = pyboard.Pyboard('/dev/ttyACM0', 115200)
pyb.enter_raw_repl()
result = pyb.exec('print(1+1)')
print(result)
pyb.exit_raw_repl()
pyb.close()
```

Sources: [tools/pyboard.py:805-954](), [docs/reference/pyboard.py.rst:55-146]()

## mpremote: Advanced Device Management

`mpremote` is a comprehensive tool for interacting with MicroPython devices. It provides a rich set of commands for device management, file operations, code execution, and more.

### Command Structure and Flow

```mermaid
graph TB
    User["User"]-->|"issues command"| MPRemote
    
    subgraph "mpremote Command Flow"
        MPRemote["tools/mpremote/mpremote/main.py"]-->|"parses"| Commands["Command Parser"]
        Commands-->|"resolves"| Expansions["Command Expansions\n(Shortcuts)"]
        Expansions-->|"executes"| Handlers["Command Handlers"]
        
        Handlers-->Connect["do_connect()"]
        Handlers-->Exec["do_exec()"]
        Handlers-->FS["do_filesystem()"]
        Handlers-->Mount["do_mount()"]
        Handlers-->REPL["do_repl()"]
        Handlers-->MIP["do_mip()"]
        Handlers-->Other["Other Commands"]
    end
    
    Connect-->|"establishes"| Transport["tools/mpremote/mpremote/transport_serial.py"]
    Transport-->|"communicates with"| Device["MicroPython Device"]
    
    Exec-->Transport
    FS-->Transport
    Mount-->Transport
    REPL-->Transport
    MIP-->Transport
    Other-->Transport
```

Sources: [tools/mpremote/mpremote/main.py:561-637](), [tools/mpremote/mpremote/commands.py:20-205]()

### Key Components

`mpremote` consists of several key components that work together to provide its functionality:

| Component | Description | Source |
|-----------|-------------|--------|
| `main.py` | Main entry point and command processing | [tools/mpremote/mpremote/main.py]() |
| `commands.py` | Implementation of commands | [tools/mpremote/mpremote/commands.py]() |
| `transport.py` | Base transport interface | [tools/mpremote/mpremote/transport.py]() |
| `transport_serial.py` | Serial communication implementation | [tools/mpremote/mpremote/transport_serial.py]() |
| `repl.py` | REPL interface implementation | [tools/mpremote/mpremote/repl.py]() |
| `mip.py` | Package management implementation | [tools/mpremote/mpremote/mip.py]() |
| `console.py` | Terminal handling | [tools/mpremote/mpremote/console.py]() |
| `romfs.py` | ROM filesystem management | [tools/mpremote/mpremote/romfs.py]() |

Sources: [tools/mpremote/mpremote/main.py](), [tools/mpremote/mpremote/commands.py](), [tools/mpremote/mpremote/transport.py](), [tools/mpremote/mpremote/transport_serial.py](), [tools/mpremote/mpremote/repl.py](), [tools/mpremote/mpremote/mip.py](), [tools/mpremote/mpremote/console.py](), [tools/mpremote/mpremote/romfs.py]()

### Key Commands

`mpremote` supports a wide range of commands:

```mermaid
graph LR
    MPRemote["tools/mpremote/mpremote/main.py"]
    
    subgraph "Connection Commands"
        MPRemote --> Connect["connect"]
        MPRemote --> Disconnect["disconnect"]
        MPRemote --> Resume["resume"]
        MPRemote --> SoftReset["soft-reset"]
    end
    
    subgraph "Execution Commands"
        MPRemote --> Eval["eval"]
        MPRemote --> Exec["exec"]
        MPRemote --> Run["run"]
        MPRemote --> REPL["repl"]
    end
    
    subgraph "Filesystem Commands"
        MPRemote --> FS["fs"]
        MPRemote --> CP["cp"]
        MPRemote --> LS["ls"]
        MPRemote --> Cat["cat"]
        MPRemote --> Mkdir["mkdir"]
        MPRemote --> RM["rm"]
        MPRemote --> Rmdir["rmdir"]
        MPRemote --> Tree["tree"]
        MPRemote --> DF["df"]
    end
    
    subgraph "Advanced Features"
        MPRemote --> Mount["mount"]
        MPRemote --> Umount["umount"]
        MPRemote --> MIP["mip"]
        MPRemote --> ROMFS["romfs"]
        MPRemote --> RTC["rtc"]
        MPRemote --> Edit["edit"]
    end
    
    subgraph "Shortcuts"
        MPRemote --> Shortcuts["a0, a1, u0, u1..."]
        MPRemote --> Reset["reset"]
        MPRemote --> Bootloader["bootloader"]
    end
```

Sources: [tools/mpremote/mpremote/main.py:283-355](), [docs/reference/mpremote.rst:65-86]()

### Command Execution Process

```mermaid
sequenceDiagram
    participant User
    participant MPRemote as "tools/mpremote/mpremote/main.py"
    participant State as "State Object"
    participant Transport
    participant Device as "MicroPython Device"
    
    User->>MPRemote: Run command (e.g., mpremote ls)
    MPRemote->>MPRemote: Parse command
    MPRemote->>MPRemote: Expand shortcuts if necessary
    
    alt No existing connection
        MPRemote->>State: ensure_connected()
        State->>Transport: Create connection
        Transport->>Device: Connect
        State->>State: ensure_raw_repl()
        Transport->>Device: Enter raw REPL
        Device->>Transport: Acknowledge
    end
    
    MPRemote->>State: Execute command handler
    State->>Transport: Execute command
    Transport->>Device: Send command
    Device->>Transport: Return result
    Transport->>State: Pass result
    State->>MPRemote: Pass result
    MPRemote->>User: Display output
    
    alt No further commands
        MPRemote->>State: do_disconnect()
        State->>Transport: Disconnect
        Transport->>Device: Exit raw REPL
        Transport->>Device: Close connection
    end
```

Sources: [tools/mpremote/mpremote/main.py:561-637](), [tools/mpremote/mpremote/commands.py:20-87](), [tools/mpremote/mpremote/main.py:532-559]()

### Mounting Local Directories

One of `mpremote`'s most powerful features is the ability to mount a local directory on the device:

```mermaid
graph TD
    subgraph "Host Computer"
        LocalDir["Local Directory"]
        MPRemote["tools/mpremote/mpremote/main.py"]
        SerialIntercept["SerialIntercept"]
        PyboardCommand["PyboardCommand"]
    end
    
    subgraph "MicroPython Device"
        RemoteFS["RemoteFS Handler"]
        VFS["Virtual Filesystem"]
        RemoteMount["/remote Mount Point"]
        FSHook["fs_hook_code"]
    end
    
    MPRemote -->|"calls"| MountCommand["do_mount()"]
    MountCommand -->|"injects"| FSHook
    MountCommand -->|"creates"| PyboardCommand
    MountCommand -->|"creates"| SerialIntercept
    LocalDir -->|"exposed via"| PyboardCommand
    SerialIntercept -->|"intercepts serial commands"| FSHook
    FSHook -->|"registers with"| VFS
    VFS -->|"mounts at"| RemoteMount
    
    User["Python Code on Device"] -->|"accesses files via"| RemoteMount
```

Sources: [tools/mpremote/mpremote/commands.py:517-528](), [tools/mpremote/mpremote/transport_serial.py:301-404](), [docs/reference/mpremote.rst:333-366]()

### Package Management with MIP

`mpremote` includes MIP (MicroPython package installer) for installing packages from micropython-lib or third-party sources:

```mermaid
graph TD
    User["User"] -->|"runs"| MIPCommand["mpremote mip install <package>"]
    
    MIPCommand -->|"processes"| MIPModule["tools/mpremote/mpremote/mip.py"]
    
    subgraph "MIP Operation"
        MIPModule -->|"calls"| InstallPackage["_install_package()"]
        InstallPackage -->|"resolves"| PackageSource["Package Source"]
        PackageSource -->|"from"| MicroPythonLib["micropython-lib Index"]
        PackageSource -->|"or"| GitHub["github:org/repo"]
        PackageSource -->|"or"| GitLab["gitlab:org/repo"]
        PackageSource -->|"or"| HTTP["http(s):// URL"]
        PackageSource -->|"or"| LocalFile["Local File"]
        
        InstallPackage -->|"calls"| InstallJSON["_install_json()"]
        InstallJSON -->|"calls"| DownloadFile["_download_file()"]
        InstallJSON -->|"resolves"| Dependencies["Dependencies"]
    end
    
    MIPModule -->|"installs to"| TargetDir["Target Directory on Device"]
```

Sources: [tools/mpremote/mpremote/mip.py:14-212](), [docs/reference/mpremote.rst:323-331](), [docs/reference/packages.rst:6-23]()

### Shortcuts and Configuration

`mpremote` supports shortcuts for common commands and device paths:

```
# Device shortcuts
mpremote a0          # Connect to /dev/ttyACM0
mpremote u1          # Connect to /dev/ttyUSB1
mpremote c2          # Connect to COM2

# Command shortcuts
mpremote ls          # List files (equivalent to 'mpremote fs ls')
mpremote cp file :   # Copy file to device (equivalent to 'mpremote fs cp file :')
mpremote reset       # Reset the device
```

Custom shortcuts can be defined in a configuration file at `.config/mpremote/config.py`:

```python
commands = {
    "c33": "connect id:334D335C3138",  # Connect to a specific device by ID
    "devs": "connect list",            # List available devices
    "runtest": ["mount", ".", "run", "test.py"]  # Mount current directory and run test.py
}
```

The shortcut system is implemented through command expansions, which are processed before command execution:

```mermaid
graph TD
    Command["User Command"] -->|"input to"| CommandExpansion["do_command_expansion()"]
    CommandExpansion -->|"looks up in"| ExpansionTable["_command_expansions"]
    ExpansionTable -->|"contains"| BuiltinExpansions["_BUILTIN_COMMAND_EXPANSIONS"]
    ExpansionTable -->|"contains"| UserExpansions["config.commands"]
    CommandExpansion -->|"outputs"| ExpandedCommand["Expanded Command"]
    ExpandedCommand -->|"processed by"| CommandHandler["Command Handler"]
```

Sources: [tools/mpremote/mpremote/main.py:363-486](), [docs/reference/mpremote.rst:473-536]()

## Comparison of Tools

| Feature | pyboard.py | mpremote |
|---------|------------|----------|
| Run Python code on device | ✓ | ✓ |
| Execute scripts from local machine | ✓ | ✓ |
| File operations (ls, cp, etc.) | ✓ | ✓ |
| Interactive REPL | ✓ | ✓ |
| Mount local directory on device | ✗ | ✓ |
| Package management | ✗ | ✓ |
| Command shortcuts | ✗ | ✓ |
| User configuration | ✗ | ✓ |
| Programmatic API | ✓ | ✗ |
| ROM filesystem management | ✗ | ✓ |
| Device RTC management | ✗ | ✓ |
| File editing | ✗ | ✓ |

Sources: [tools/pyboard.py:27-68](), [tools/mpremote/mpremote/main.py:1-18](), [docs/reference/mpremote.rst:6-9](), [docs/reference/pyboard.py.rst:6-14]()

## Common Use Cases

### Running Scripts on a Device

Both tools can run scripts on a device without copying them to the device's filesystem:

```
# Using pyboard.py
pyboard.py --device /dev/ttyACM0 script.py

# Using mpremote
mpremote run script.py
```

The implementation of script execution in both tools involves:
1. Establishing a connection to the device
2. Entering raw REPL mode
3. Reading the script file from the local filesystem
4. Sending the script content to the device for execution
5. Capturing and displaying the output

Sources: [tools/pyboard.py:805-935](), [tools/mpremote/mpremote/commands.py:498-515]()

### File Operations

Both tools provide similar file operations, but with different syntax:

```
# List files
pyboard.py --device /dev/ttyACM0 -f ls
mpremote ls

# Copy file to device
pyboard.py --device /dev/ttyACM0 -f cp local_file.py :remote_file.py
mpremote cp local_file.py :remote_file.py

# Copy file from device
pyboard.py --device /dev/ttyACM0 -f cp :remote_file.py local_file.py
mpremote cp :remote_file.py local_file.py

# Recursive operations (mpremote only)
mpremote cp -r local_dir/ :remote_dir/
mpremote rm -r :directory_to_remove
```

`mpremote` provides additional filesystem operations not available in `pyboard.py`:

```
# Display directory tree
mpremote tree

# Show disk usage
mpremote df

# Calculate file hash
mpremote sha256sum :file.py
```

Sources: [tools/pyboard.py:706-774](), [tools/mpremote/mpremote/commands.py:134-396]()

### Interactive REPL

Both tools provide access to the interactive REPL:

```
# Using pyboard.py
pyboard.py --device /dev/ttyACM0

# Using mpremote
mpremote repl
```

`mpremote` offers additional REPL features:

```
# Capture REPL session to a file
mpremote repl --capture session.log

# Inject code when Ctrl-J is pressed
mpremote repl --inject-code "import machine; print(machine.freq())"

# Inject file content when Ctrl-K is pressed
mpremote repl --inject-file test.py
```

Sources: [tools/pyboard.py:940-951](), [tools/mpremote/mpremote/repl.py:59-103](), [docs/reference/mpremote.rst:149-179]()

## Conclusion

Both MPRemote and pyboard.py are powerful tools for interacting with MicroPython devices, with pyboard.py providing a simpler, more programmatic interface and MPRemote offering a more comprehensive set of features. The choice between them depends on your specific needs:

- Use **pyboard.py** when you need a lightweight tool or want to incorporate device interaction into your Python scripts.
- Use **MPRemote** when you need advanced features like mounting local directories, package management, or a rich set of commands.

In many development workflows, both tools might be used at different stages or for different purposes.

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_formatting.yml](.github/workflows/code_formatting.yml)
- [.github/workflows/code_size.yml](.github/workflows/code_size.yml)
- [.github/workflows/code_size_comment.yml](.github/workflows/code_size_comment.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/commit_formatting.yml](.github/workflows/commit_formatting.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/mpremote.yml](.github/workflows/mpremote.yml)
- [.github/workflows/mpy_format.yml](.github/workflows/mpy_format.yml)
- [.github/workflows/ports_cc3200.yml](.github/workflows/ports_cc3200.yml)
- [.github/workflows/ports_esp32.yml](.github/workflows/ports_esp32.yml)
- [.github/workflows/ports_esp8266.yml](.github/workflows/ports_esp8266.yml)
- [.github/workflows/ports_mimxrt.yml](.github/workflows/ports_mimxrt.yml)
- [.github/workflows/ports_nrf.yml](.github/workflows/ports_nrf.yml)
- [.github/workflows/ports_renesas-ra.yml](.github/workflows/ports_renesas-ra.yml)
- [.github/workflows/ports_rp2.yml](.github/workflows/ports_rp2.yml)
- [.github/workflows/ports_samd.yml](.github/workflows/ports_samd.yml)
- [.github/workflows/ports_stm32.yml](.github/workflows/ports_stm32.yml)
- [.github/workflows/ports_unix.yml](.github/workflows/ports_unix.yml)
- [.github/workflows/ports_webassembly.yml](.github/workflows/ports_webassembly.yml)
- [.github/workflows/ports_windows.yml](.github/workflows/ports_windows.yml)
- [.github/workflows/ports_zephyr.yml](.github/workflows/ports_zephyr.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODECONVENTIONS.md](CODECONVENTIONS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/differences/modules_preamble.txt](docs/differences/modules_preamble.txt)
- [docs/reference/isr_rules.rst](docs/reference/isr_rules.rst)
- [ports/cc3200/main.c](ports/cc3200/main.c)
- [ports/cc3200/serverstask.c](ports/cc3200/serverstask.c)
- [ports/esp8266/uart_register.h](ports/esp8266/uart_register.h)
- [ports/mimxrt/boards/PHYBOARD_RT1170/board.json](ports/mimxrt/boards/PHYBOARD_RT1170/board.json)
- [ports/mimxrt/boards/PHYBOARD_RT1170/manifest.py](ports/mimxrt/boards/PHYBOARD_RT1170/manifest.py)
- [ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.mk](ports/mimxrt/boards/PHYBOARD_RT1170/mpconfigboard.mk)
- [ports/mimxrt/boards/PHYBOARD_RT1170/pins.csv](ports/mimxrt/boards/PHYBOARD_RT1170/pins.csv)
- [ports/nrf/gccollect.c](ports/nrf/gccollect.c)
- [pyproject.toml](pyproject.toml)
- [tests/cmdline/repl_ctrl_c_interrupt_execution.py](tests/cmdline/repl_ctrl_c_interrupt_execution.py)
- [tests/cmdline/repl_ctrl_c_interrupt_execution.py.exp](tests/cmdline/repl_ctrl_c_interrupt_execution.py.exp)
- [tests/extmod/machine_i2s_rate.py](tests/extmod/machine_i2s_rate.py)
- [tests/extmod/machine_i2s_rate.py.exp](tests/extmod/machine_i2s_rate.py.exp)
- [tests/extmod/machine_spi_rate.py](tests/extmod/machine_spi_rate.py)
- [tests/extmod/machine_spi_rate.py.exp](tests/extmod/machine_spi_rate.py.exp)
- [tests/extmod/machine_uart_irq_txidle.py](tests/extmod/machine_uart_irq_txidle.py)
- [tests/extmod/machine_uart_irq_txidle.py.exp](tests/extmod/machine_uart_irq_txidle.py.exp)
- [tests/extmod/machine_uart_tx.py](tests/extmod/machine_uart_tx.py)
- [tests/extmod/machine_uart_tx.py.exp](tests/extmod/machine_uart_tx.py.exp)
- [tests/extmod_hardware/machine_counter.py](tests/extmod_hardware/machine_counter.py)
- [tests/extmod_hardware/machine_encoder.py](tests/extmod_hardware/machine_encoder.py)
- [tests/extmod_hardware/machine_pwm.py](tests/extmod_hardware/machine_pwm.py)
- [tests/extmod_hardware/machine_uart_irq_break.py](tests/extmod_hardware/machine_uart_irq_break.py)
- [tests/extmod_hardware/machine_uart_irq_break.py.exp](tests/extmod_hardware/machine_uart_irq_break.py.exp)
- [tests/extmod_hardware/machine_uart_irq_rx.py](tests/extmod_hardware/machine_uart_irq_rx.py)
- [tests/extmod_hardware/machine_uart_irq_rx.py.exp](tests/extmod_hardware/machine_uart_irq_rx.py.exp)
- [tests/extmod_hardware/machine_uart_irq_rxidle.py](tests/extmod_hardware/machine_uart_irq_rxidle.py)
- [tests/extmod_hardware/machine_uart_irq_rxidle.py.exp](tests/extmod_hardware/machine_uart_irq_rxidle.py.exp)
- [tests/feature_check/target_info.py](tests/feature_check/target_info.py)
- [tests/multi_wlan/01_ap_sta.py](tests/multi_wlan/01_ap_sta.py)
- [tests/multi_wlan/01_ap_sta.py.exp](tests/multi_wlan/01_ap_sta.py.exp)
- [tests/perf_bench/benchrun.py](tests/perf_bench/benchrun.py)
- [tests/ports/esp32/esp32_nvs.py](tests/ports/esp32/esp32_nvs.py)
- [tests/run-internalbench.py](tests/run-internalbench.py)
- [tests/run-multitests.py](tests/run-multitests.py)
- [tests/run-natmodtests.py](tests/run-natmodtests.py)
- [tests/run-perfbench.py](tests/run-perfbench.py)
- [tests/run-tests.py](tests/run-tests.py)
- [tests/serial_test.py](tests/serial_test.py)
- [tests/target_wiring/EK_RA6M2.py](tests/target_wiring/EK_RA6M2.py)
- [tests/target_wiring/NUCLEO_WB55.py](tests/target_wiring/NUCLEO_WB55.py)
- [tests/target_wiring/PYBx.py](tests/target_wiring/PYBx.py)
- [tests/target_wiring/README.md](tests/target_wiring/README.md)
- [tests/target_wiring/alif.py](tests/target_wiring/alif.py)
- [tests/target_wiring/esp32.py](tests/target_wiring/esp32.py)
- [tests/target_wiring/esp8266.py](tests/target_wiring/esp8266.py)
- [tests/target_wiring/mimxrt.py](tests/target_wiring/mimxrt.py)
- [tests/target_wiring/nrf.py](tests/target_wiring/nrf.py)
- [tests/target_wiring/renesas-ra.py](tests/target_wiring/renesas-ra.py)
- [tests/target_wiring/rp2.py](tests/target_wiring/rp2.py)
- [tests/target_wiring/samd.py](tests/target_wiring/samd.py)
- [tests/target_wiring/stm32.py](tests/target_wiring/stm32.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/tools/manifest_c_module.py](tests/tools/manifest_c_module.py)
- [tools/ci.sh](tools/ci.sh)
- [tools/codeformat.py](tools/codeformat.py)
- [tools/codestats.sh](tools/codestats.sh)
- [tools/gen-cpydiff.py](tools/gen-cpydiff.py)
- [tools/uncrustify.cfg](tools/uncrustify.cfg)
- [tools/verifygitlog.py](tools/verifygitlog.py)

</details>



## Purpose and Scope

This document details the testing infrastructure, Continuous Integration (CI) pipelines, test runners, performance benchmarks, hardware target wiring, and quality assurance workflows used across the MicroPython codebase. The testing apparatus ensures behavioral correctness, API compatibility with CPython, binary code size stability, and cross-platform reliability for all supported ports.

---

## 1. Continuous Integration (CI) Infrastructure

MicroPython uses GitHub Actions workflows for continuous integration. The orchestration hub is located in `.github/workflows/`, which triggers shell-based execution tasks defined in `tools/ci.sh`. The script exposes modular functions responsible for installing compiler toolchains, building target ports, checking formatting rules, and executing test suites.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        WF_Unix[".github/workflows/ports_unix.yml"]
        WF_ESP32[".github/workflows/ports_esp32.yml"]
        WF_Size[".github/workflows/code_size.yml"]
    end
    
    subgraph "CI Shell Script [tools/ci.sh]"
        Setup["ci_gcc_arm_setup\nci_picotool_setup"]
        Build["ci_unix_standard_build\nei_esp32_build_*"]
        Metrics["ci_code_size_build\nci_code_size_report"]
        Format["ci_c_code_formatting_run\nei_commit_formatting_run"]
    end
    
    WF_Unix -->|"Executes"| Build
    WF_ESP32 -->|"Executes"| Build
    WF_Size -->|"Executes"| Metrics
    WF_Unix -->|"Executes"| Format
    Setup --> Build
```

Sources: [.github/workflows/ports_unix.yml:1-460](), [.github/workflows/ports_esp32.yml:1-63](), [.github/workflows/code_size.yml:1-70](), [tools/ci.sh:1-185]()

---

## 2. Test Runners and Execution Engines

MicroPython maintains specialized test runner scripts inside the `tests/` directory. These tools execute the `.py` test files against a compiled MicroPython target or a reference CPython interpreter (`python3`).

### Main Test Suite (`run-tests.py`)
The primary test harness `tests/run-tests.py` iterates through test directories (`basics/`, `extmod/`, `micropython/`, etc.), spawning the target executable (`MICROPYTHON`) and comparing its output against expected results or CPython truth.

```mermaid
flowchart TD
    subgraph "Test Execution Engine [tests/run-tests.py]"
        CLI["CLI Args & Environment\nMICROPY_MICROPYTHON"] --> Discover["Test Discovery\nbasics/, extmod/, math/"]
        Discover --> Filter["Platform & Emitter Filtering\nvia_mpy_tests_to_skip\nemitter_tests_to_skip"]
        Filter --> Exec["Target Invocation\nrun_script_on_target"]
        Exec --> Compare["Output Diff Check\ndiff -u"]
        Compare --> Report["create_test_report()"]
    end
```

Sources: [tests/run-tests.py:1-187]()

### Multi-Device Testing (`run-multitests.py`)
Multi-instance test scenarios (e.g., networking, Bluetooth, and device-to-device communication) are driven by `tests/run-multitests.py`. This script spins up two or more MicroPython processes (`PyInstanceSubProcess`) or serial connections, synchronizing them via simulated input/output channels and a built-in `multitest` framework class [tests/run-multitests.py:53-111]().

### Native Module Testing (`run-natmodtests.py`)
Native `.mpy` module integration is verified using `tests/run-natmodtests.py`. It inspects target platform architectures via `detect_architecture()` [tests/run-natmodtests.py:125-141](), injects virtual filesystem hooks [tests/run-natmodtests.py:57-86](), and tests pre-compiled native modules across varied ABIs (`x64`, `armv7emsp`, `rv32imc`, etc.) [tests/run-natmodtests.py:28-52]().

Sources: [tests/run-multitests.py:1-122](), [tests/run-natmodtests.py:1-214]()

---

## 3. Benchmarking Framework

Performance regressions are tracked using the performance benchmark runner `tests/run-perfbench.py`. 

### Benchmark Pipeline
1. **Feature Detection:** Probes the target device's capability to run advanced features like complex numbers or native/viper emitters (`run_feature_test`) [tests/run-perfbench.py:73-81]().
2. **Script Assembly:** Combines benchmark code from `perf_bench/` with harness logic from `benchrun.py` [tests/run-perfbench.py:116-122]().
3. **Execution & Statistical Sampling:** Runs benchmarks over `n_average` iterations, computing averages and standard deviations using `compute_stats()` [tests/run-perfbench.py:38-46](), [tests/run-perfbench.py:153-197]().

Sources: [tests/run-perfbench.py:1-205]()

---

## 4. Hardware Test Wiring and Target Emulation

While host ports (Unix, Windows) run tests directly in software, embedded ports require physical or emulated hardware wiring interfaces.
- **Serial / Raw REPL Protocol:** Communication with physical microcontrollers (STM32, RP2, ESP32) is managed by `test_utils.py` and the `pyboard` module, which drops the target into raw REPL mode via Ctrl-A/Ctrl-B sequences.
- **Target Wiring Scripts:** Target-specific configuration scripts (e.g., `tests/target_wiring/esp32.py`, `tests/target_wiring/mimxrt.py`) map test harness expectations to physical pins, UART channels, and power control lines.

Sources: [tests/run-tests.py:17-34](), [tests/run-natmodtests.py:12-20]()

---

## 5. Quality Assurance, Formatting, and Code Size Monitoring

Quality assurance gates run automatically on every pull request to enforce clean code conventions and binary footprint constraints.

### Code and Commit Formatting
- **C Formatting:** Enforced via `tools/codeformat.py`, which utilizes `uncrustify` configured via `tools/uncrustify.cfg` alongside custom post-processing rules (`fixup_c()`) [tools/codeformat.py:74-133]().
- **Python Linting:** Governed by `pyproject.toml`, utilizing `ruff` for static linting and formatting exclusions [pyproject.toml:24-105]().
- **Commit Verification:** Pull request commit histories are validated for adherence to repository conventions using `tools/verifygitlog.py` [tools/ci.sh:63-76]().

### Code Size Tracking
To prevent memory bloat on constrained microcontrollers, `.github/workflows/code_size.yml` builds multiple reference ports (`bmus3xpdv`) on both the base branch and the PR branch, comparing sections via `tools/metrics.py` [tools/ci.sh:94-154]().

```mermaid
flowchart TD
    subgraph "Quality Assurance Pipeline"
        PR["Pull Request / Push"] --> Lint["Ruff Python Linting\npyproject.toml"]
        PR --> Uncrustify["C Code Formatting\ntools/codeformat.py"]
        PR --> GitLog["Commit Message Check\ntools/verifygitlog.py"]
        PR --> CodeSize["Binary Size Comparison\ntools/metrics.py"]
    end
```

Sources: [tools/ci.sh:63-154](), [pyproject.toml:1-105](), [tools/codeformat.py:1-173](), [.github/workflows/code_size.yml:1-70]()

---

# Page: Cross-compilation and MPY Tools

# Cross-compilation and MPY Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/develop/natmod.rst](docs/develop/natmod.rst)
- [docs/reference/mpyfiles.rst](docs/reference/mpyfiles.rst)
- [examples/natmod/README.md](examples/natmod/README.md)
- [examples/natmod/btree/Makefile](examples/natmod/btree/Makefile)
- [examples/natmod/btree/btree_c.c](examples/natmod/btree/btree_c.c)
- [examples/natmod/deflate/Makefile](examples/natmod/deflate/Makefile)
- [examples/natmod/deflate/deflate.c](examples/natmod/deflate/deflate.c)
- [examples/natmod/features0/Makefile](examples/natmod/features0/Makefile)
- [examples/natmod/features1/Makefile](examples/natmod/features1/Makefile)
- [examples/natmod/features1/features1.c](examples/natmod/features1/features1.c)
- [examples/natmod/features2/Makefile](examples/natmod/features2/Makefile)
- [examples/natmod/features2/main.c](examples/natmod/features2/main.c)
- [examples/natmod/features2/prod.c](examples/natmod/features2/prod.c)
- [examples/natmod/features2/prod.h](examples/natmod/features2/prod.h)
- [examples/natmod/features3/Makefile](examples/natmod/features3/Makefile)
- [examples/natmod/features4/Makefile](examples/natmod/features4/Makefile)
- [examples/natmod/features4/features4.c](examples/natmod/features4/features4.c)
- [examples/natmod/framebuf/Makefile](examples/natmod/framebuf/Makefile)
- [examples/natmod/framebuf/framebuf.c](examples/natmod/framebuf/framebuf.c)
- [examples/natmod/heapq/Makefile](examples/natmod/heapq/Makefile)
- [examples/natmod/random/Makefile](examples/natmod/random/Makefile)
- [examples/natmod/random/random.c](examples/natmod/random/random.c)
- [examples/natmod/re/Makefile](examples/natmod/re/Makefile)
- [examples/natmod/re/re.c](examples/natmod/re/re.c)
- [mpy-cross/gccollect.c](mpy-cross/gccollect.c)
- [mpy-cross/main.c](mpy-cross/main.c)
- [mpy-cross/mpconfigport.h](mpy-cross/mpconfigport.h)
- [ports/nrf/.gitignore](ports/nrf/.gitignore)
- [py/dynruntime.h](py/dynruntime.h)
- [py/dynruntime.mk](py/dynruntime.mk)
- [py/emitglue.c](py/emitglue.c)
- [py/emitglue.h](py/emitglue.h)
- [py/emitinlinethumb.c](py/emitinlinethumb.c)
- [py/emitinlinextensa.c](py/emitinlinextensa.c)
- [py/emitnarm.c](py/emitnarm.c)
- [py/emitnthumb.c](py/emitnthumb.c)
- [py/emitnx64.c](py/emitnx64.c)
- [py/emitnx86.c](py/emitnx86.c)
- [py/emitnxtensa.c](py/emitnxtensa.c)
- [py/emitnxtensawin.c](py/emitnxtensawin.c)
- [py/nativeglue.c](py/nativeglue.c)
- [py/nativeglue.h](py/nativeglue.h)
- [py/persistentcode.c](py/persistentcode.c)
- [py/persistentcode.h](py/persistentcode.h)
- [py/runtime0.h](py/runtime0.h)
- [tests/inlineasm/xtensa/asmargs.py](tests/inlineasm/xtensa/asmargs.py)
- [tests/inlineasm/xtensa/asmargs.py.exp](tests/inlineasm/xtensa/asmargs.py.exp)
- [tests/inlineasm/xtensa/asmarith.py](tests/inlineasm/xtensa/asmarith.py)
- [tests/inlineasm/xtensa/asmarith.py.exp](tests/inlineasm/xtensa/asmarith.py.exp)
- [tests/inlineasm/xtensa/asmbranch.py](tests/inlineasm/xtensa/asmbranch.py)
- [tests/inlineasm/xtensa/asmbranch.py.exp](tests/inlineasm/xtensa/asmbranch.py.exp)
- [tests/inlineasm/xtensa/asmjump.py](tests/inlineasm/xtensa/asmjump.py)
- [tests/inlineasm/xtensa/asmloadstore.py](tests/inlineasm/xtensa/asmloadstore.py)
- [tests/inlineasm/xtensa/asmloadstore.py.exp](tests/inlineasm/xtensa/asmloadstore.py.exp)
- [tests/micropython/import_mpy_native_gc.py](tests/micropython/import_mpy_native_gc.py)
- [tests/micropython/import_mpy_native_gc.py.exp](tests/micropython/import_mpy_native_gc.py.exp)
- [tests/micropython/import_mpy_native_gc_module/Makefile](tests/micropython/import_mpy_native_gc_module/Makefile)
- [tests/micropython/import_mpy_native_gc_module/test.c](tests/micropython/import_mpy_native_gc_module/test.c)
- [tools/ar_util.py](tools/ar_util.py)
- [tools/mpy-tool.py](tools/mpy-tool.py)
- [tools/mpy_ld.py](tools/mpy_ld.py)

</details>



This page details MicroPython's cross-compilation infrastructure, binary container formats, toolchain components, and native dynamic module compilation. It covers the architecture of `mpy-cross`, the `.mpy` binary layout, the `mpy-tool.py` and `mpy_ld.py` utilities, and how native C modules are built and dynamically loaded using `py/dynruntime.mk` and `py/dynruntime.h`.

---

## 1. The `mpy-cross` Compiler Pipeline

The `mpy-cross` compiler is a standalone host executable built from `mpy-cross/main.c` and core parsing/compilation units. Its primary responsibility is taking Python source files (`.py`) and emitting precompiled bytecode or native raw code structures inside an `.mpy` file container.

### Compilation Control Flow

The entry point for compilation and serialization is `compile_and_save()` in `mpy-cross/main.c`, which coordinates lexing, parsing, module context configuration, raw code generation, and serialization.

```mermaid
flowchart TD
    subgraph "Host Execution Space [mpy-cross/main.c]"
        cli["compile_and_save()"] --> lex["mp_lexer_new_from_file()"]
        lex --> parse["mp_parse()"]
        parse --> compile["mp_compile_to_raw_code()"]
        compile --> save["mp_raw_code_save_file()"]
    end
    
    subgraph "Core Compilation [py/compile.c]"
        compile --> parseTree["mp_parse_tree_t"]
        parseTree --> rawCode["mp_raw_code_t"]
    end
    
    subgraph "Serialization Space [py/persistentcode.c]"
        save --> persistentSave["mp_raw_code_save()"]
    end
```

Sources: [mpy-cross/main.c:77-135](), [py/persistentcode.c:140-142]()

---

## 2. The `.mpy` File Format and Persistence

MicroPython defines `.mpy` files as binary containers holding serialized raw code hierarchies (bytecode or native code), qstr tables, and object tables (`docs/reference/mpyfiles.rst`). 

### File Header and Versioning

The `.mpy` file starts with a magic header:
- Byte 0: `0x4d` (`'M'`)
- Byte 1: MPY major version number (`MPY_VERSION`)
- Byte 2: Feature byte containing sub-version (`MPY_SUB_VERSION`) and architecture ID (`MPY_FEATURE_ARCH`)
- Byte 3+: Architecture-specific flags (`MPY_FEATURE_ARCH_FLAGS`) if present.

```mermaid
flowchart TD
    subgraph "Binary Container [docs/reference/mpyfiles.rst]"
        hdr["Header (Version, Sub-version, Arch)"] --> qstr["QSTR Table"]
        qstr --> obj["Object Table"]
        obj --> code["Raw Code Hierarchy (Bytecode / Native)"]
    end
    
    subgraph "Persistence Engine [py/persistentcode.c]"
        code --> loadFn["mp_raw_code_load()"]
        code --> saveFn["mp_raw_code_save()"]
        code --> relocFn["mp_native_relocate()"]
    end
```

Sources: [py/persistentcode.h:33-120](), [docs/reference/mpyfiles.rst:124-165]()

---

## 3. Native Module Compilation and Dynamic Runtime

For performance-critical code or external C libraries, MicroPython supports native `.mpy` modules compiled via C toolchains and linked using `mpy_ld.py`.

### Dynamic Runtime Architecture (`dynruntime.h`)

Dynamic native modules do not link directly against static MicroPython symbols; instead, they interact with the core runtime through a function pointer table (`mp_fun_table`) defined in `py/dynruntime.h` and `py/nativeglue.c`.

```mermaid
flowchart TD
    subgraph "C Source [examples/natmod/]"
        cCode["User C Module"] --> dynHeader["py/dynruntime.h"]
    end
    
    subgraph "Runtime Glue [py/nativeglue.c]"
        dynHeader --> funTable["mp_fun_table"]
        funTable --> runtimeFuncs["mp_call_function_n_kw()\nmp_native_to_obj()\nmp_native_from_obj()"]
    end
    
    subgraph "Build Infrastructure [py/dynruntime.mk]"
        makeFile["dynruntime.mk"] --> crossCompiler["$(CROSS)gcc -fpic"]
        crossCompiler --> linker["tools/mpy_ld.py"]
        linker --> finalMpy["Native .mpy Module"]
    end
```

Sources: [py/dynruntime.h:26-55](), [py/nativeglue.c:44-90](), [py/dynruntime.mk:1-35]()

---

## 4. MPY Development Tools

MicroPython includes powerful script utilities in `tools/` for inspecting, testing, and linking precompiled code.

### Tool Utility Map

```mermaid
flowchart LR
    subgraph "Tool Utilities [tools/]"
        mpyTool["mpy-tool.py\n(Inspect, Disassemble, Freeze)"]
        mpyLd["mpy_ld.py\n(ELF Linker & Relocator)"]
        arUtil["ar_util.py\n(Archive/Library Utility)"]
    end
    
    subgraph "Input / Output Artifacts"
        pyFile[".py / .mpy Files"] --> mpyTool
        elfObj[".o / .a ELF Objects"] --> mpyLd
        mpyLd --> nativeMpy["Native .mpy Module"]
    end
```

Sources: [tools/mpy-tool.py:1-70](), [tools/mpy_ld.py:27-60]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [docs/README.md](docs/README.md)
- [docs/conf.py](docs/conf.py)
- [docs/develop/gettingstarted.rst](docs/develop/gettingstarted.rst)
- [docs/develop/writingtests.rst](docs/develop/writingtests.rst)
- [docs/library/array.rst](docs/library/array.rst)
- [docs/library/binascii.rst](docs/library/binascii.rst)
- [docs/library/builtins.rst](docs/library/builtins.rst)
- [docs/library/collections.rst](docs/library/collections.rst)
- [docs/library/cryptolib.rst](docs/library/cryptolib.rst)
- [docs/library/errno.rst](docs/library/errno.rst)
- [docs/library/hashlib.rst](docs/library/hashlib.rst)
- [docs/library/heapq.rst](docs/library/heapq.rst)
- [docs/library/index.rst](docs/library/index.rst)
- [docs/library/io.rst](docs/library/io.rst)
- [docs/library/json.rst](docs/library/json.rst)
- [docs/library/lcd160cr.rst](docs/library/lcd160cr.rst)
- [docs/library/machine.ADCWiPy.rst](docs/library/machine.ADCWiPy.rst)
- [docs/library/machine.DAC.rst](docs/library/machine.DAC.rst)
- [docs/library/machine.I2CTarget.rst](docs/library/machine.I2CTarget.rst)
- [docs/library/machine.I2S.rst](docs/library/machine.I2S.rst)
- [docs/library/machine.RTC.rst](docs/library/machine.RTC.rst)
- [docs/library/machine.SD.rst](docs/library/machine.SD.rst)
- [docs/library/machine.Timer.rst](docs/library/machine.Timer.rst)
- [docs/library/machine.TimerWiPy.rst](docs/library/machine.TimerWiPy.rst)
- [docs/library/machine.USBDevice.rst](docs/library/machine.USBDevice.rst)
- [docs/library/machine.WDT.rst](docs/library/machine.WDT.rst)
- [docs/library/machine.rst](docs/library/machine.rst)
- [docs/library/stm.rst](docs/library/stm.rst)
- [docs/library/wm8960.rst](docs/library/wm8960.rst)
- [docs/library/zephyr.DiskAccess.rst](docs/library/zephyr.DiskAccess.rst)
- [docs/library/zephyr.FlashArea.rst](docs/library/zephyr.FlashArea.rst)
- [docs/pyboard/general.rst](docs/pyboard/general.rst)
- [docs/pyboard/tutorial/leds.rst](docs/pyboard/tutorial/leds.rst)
- [docs/pyboard/tutorial/repl.rst](docs/pyboard/tutorial/repl.rst)
- [docs/reference/manifest.rst](docs/reference/manifest.rst)
- [docs/renesas-ra/quickref.rst](docs/renesas-ra/quickref.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/wipy/general.rst](docs/wipy/general.rst)
- [docs/wipy/quickref.rst](docs/wipy/quickref.rst)
- [docs/wipy/tutorial/repl.rst](docs/wipy/tutorial/repl.rst)
- [ports/alif/machine_mem_backup.c](ports/alif/machine_mem_backup.c)
- [ports/cc3200/FreeRTOS/Source/tasks.c](ports/cc3200/FreeRTOS/Source/tasks.c)
- [ports/cc3200/tools/smoke.py](ports/cc3200/tools/smoke.py)
- [ports/cc3200/tools/uniflash.py](ports/cc3200/tools/uniflash.py)
- [ports/mimxrt/machine_rtc.c](ports/mimxrt/machine_rtc.c)
- [ports/nrf/examples/powerup.py](ports/nrf/examples/powerup.py)
- [ports/pic16bit/main.c](ports/pic16bit/main.c)
- [ports/pic16bit/mpconfigport.h](ports/pic16bit/mpconfigport.h)
- [ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json](ports/samd/boards/SPARKFUN_SAMD51_THING_PLUS/board.json)
- [ports/stm32/boards/NUCLEO_WL55/mpconfigboard.h](ports/stm32/boards/NUCLEO_WL55/mpconfigboard.h)
- [ports/stm32/boards/NUCLEO_WL55/pins.csv](ports/stm32/boards/NUCLEO_WL55/pins.csv)
- [ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json](ports/stm32/boards/SPARKFUN_MICROMOD_STM32/board.json)
- [ports/stm32/make-stmconst.py](ports/stm32/make-stmconst.py)
- [ports/stm32/modstm.c](ports/stm32/modstm.c)
- [ports/stm32/subghz.c](ports/stm32/subghz.c)
- [ports/stm32/subghz.h](ports/stm32/subghz.h)
- [tests/extmod/machine_timer.py](tests/extmod/machine_timer.py)
- [tests/tools/test_manifestfile.py](tests/tools/test_manifestfile.py)
- [tools/file2h.py](tools/file2h.py)
- [tools/insert-usb-ids.py](tools/insert-usb-ids.py)
- [tools/makemanifest.py](tools/makemanifest.py)
- [tools/manifestfile.py](tools/manifestfile.py)
- [tools/pydfu.py](tools/pydfu.py)
- [tools/uf2conv.py](tools/uf2conv.py)
- [tools/uf2families.json](tools/uf2families.json)

</details>



## Purpose and Scope
This page details the documentation infrastructure of MicroPython, covering the Sphinx-based documentation layout, the library reference structure, CPython feature differential tracking (`cpydiff`), and package/manifest management for `micropython-lib` and frozen code via `tools/makemanifest.py` and `tools/manifestfile.py`.

---

## 1. Sphinx Documentation Layout and Configuration

MicroPython documentation is written in reStructuredText (`.rst`) and compiled using Sphinx (`sphinx-quickstart`). The master configuration is located in `docs/conf.py`. 

Key configuration aspects include:
- **Extensions**: Configured with standard Sphinx extensions (`sphinx.ext.autodoc`, `sphinx.ext.doctest`, `sphinx.ext.intersphinx`, `sphinx.ext.todo`, `sphinx.ext.coverage`) and ReadTheDocs theme support (`sphinx_rtd_theme`) [docs/conf.py:43-60]().
- **Global Inclusions**: Uses `rst_epilog` to globally include template replacements from `/templates/replace.inc` [docs/conf.py:123-128]().
- **Output Formats**: Supports HTML output with `sphinx_rtd_theme` and custom CSS/static files under `docs/static/`, alongside PDF generation via LaTeX [docs/conf.py:30-37, 130-168]().

```mermaid
title "Sphinx Documentation Build Pipeline"

subgraph "Source Space"
  RSTFiles["docs/**/*.rst"]
  ConfPy["docs/conf.py"]
  Templates["docs/templates/"]
end

subgraph "Build Engine"
  SphinxCLI["sphinx-build"]
  AutodocExt["sphinx.ext.autodoc"]
end

subgraph "Output Space"
  HTMLOut["HTML Documentation"]
  PDFOut["micropython-docs.pdf"]
end

RSTFiles --> SphinxCLI
ConfPy --> SphinxCLI
Templates --> SphinxCLI
SphinxCLI --> AutodocExt
SphinxCLI --> HTMLOut
SphinxCLI --> PDFOut
```
Sources: [docs/conf.py:22-168](), [docs/develop/gettingstarted.rst:1-8]()

---

## 2. Library Reference Structure and Extensibility

The library reference is structured under `docs/library/index.rst` and divides built-in functionality into three primary categories:
1. **Python Standard Libraries and Micro-libraries**: Drop-in micro-replacements for CPython standard modules (e.g., `array`, `asyncio`, `os`, `sys`, `time`) [docs/library/index.rst:46-88]().
2. **MicroPython-Specific Libraries**: Hardware and runtime control modules unique to MicroPython (e.g., `machine`, `bluetooth`, `network`, `vfs`) [docs/library/index.rst:89-112]().
3. **Port-Specific Libraries**: Hardware-specific extensions for individual ports (e.g., `pyb` and `stm` for STM32, `esp32` for ESP32, `rp2` for RP2040) [docs/library/index.rst:121-206]().

A subset of built-in modules can be extended or overridden from the filesystem by placing a Python module of the same name on the device.

```mermaid
title "Library Reference and Code Entity Mapping"

subgraph "Natural Language Space"
  DocIndex["docs/library/index.rst"]
  DocMachine["docs/library/machine.rst"]
  DocRTC["docs/library/machine.RTC.rst"]
end

subgraph "Code Entity Space"
  ModMachine["extmod/modmachine.c"]
  PortRTC["ports/mimxrt/machine_rtc.c"]
  TypeRTC["machine_rtc_type"]
end

DocIndex --> DocMachine
DocMachine --> DocRTC
DocMachine -.-> ModMachine
DocRTC -.-> PortRTC
PortRTC -.-> TypeRTC
```
Sources: [docs/library/index.rst:1-228](), [docs/library/machine.rst:1-50](), [docs/library/machine.RTC.rst:1-50](), [ports/mimxrt/machine_rtc.c:160-194]()

---

## 3. Manifests and `micropython-lib` Integration

The build system integrates `micropython-lib` packages and frozen modules using manifest files parsed by `tools/manifestfile.py` and orchestrated by `tools/makemanifest.py`.

`ManifestFile` supports multiple execution modes:
- `MODE_FREEZE`: Evaluates `freeze()`, `package()`, and `module()` commands to generate C-array representations of Python bytecode or source strings [tools/manifestfile.py:38-59]() [tools/makemanifest.py:69-122]().
- `MODE_COMPILE`: Restricts execution to structural commands (`include`, `require`, `module`, `package`) for cross-compiling `.py` to `.mpy` [tools/manifestfile.py:40-41]().
- `MODE_LIST_C_MODULES`: Acts as a lightweight pass to collect C module paths without checking file existence on freeze targets [tools/makemanifest.py:156-180]().

```mermaid
title "Manifest Processing Architecture"

subgraph "Configuration Space"
  InputManifest["board manifest.py"]
  BaseLibs["BASE_LIBRARY_NAMES"]
end

subgraph "Tooling Space"
  MakeManifest["tools/makemanifest.py"]
  ManifestParser["tools/manifestfile.py:ManifestFile"]
  MpyCross["mpy-cross"]
end

subgraph "Firmware Artifacts"
  FrozenStr["mp_frozen_str_content"]
  FrozenMpy["Frozen .mpy Bytecode"]
  CModules["C Extensions"]
end

InputManifest --> MakeManifest
MakeManifest --> ManifestParser
ManifestParser --> MpyCross
MakeManifest --> FrozenStr
MakeManifest --> FrozenMpy
MakeManifest --> CModules
```
Sources: [tools/makemanifest.py:1-186](), [tools/manifestfile.py:38-192]()

---

## 4. CPython Compatibility Tracking (`cpydiff`)

MicroPython maintains documentation tracking feature and behavioral differences against CPython. While the core language subset aims for high compatibility, memory and resource constraints in microcontrollers lead to deliberate omissions or deviations in standard library modules. These gaps are documented across the reference tree and tracked via differential documentation generators (such as `tools/gen-cpydiff.py`), ensuring contributors and users can audit CPython compatibility per module.

Sources: [docs/conf.py:22-120](), [.git-blame-ignore-revs:37-38]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/develop/extendingmicropython.rst](docs/develop/extendingmicropython.rst)
- [docs/develop/img/bitmap.png](docs/develop/img/bitmap.png)
- [docs/develop/img/collision.png](docs/develop/img/collision.png)
- [docs/develop/img/linprob.png](docs/develop/img/linprob.png)
- [docs/develop/index.rst](docs/develop/index.rst)
- [docs/develop/library.rst](docs/develop/library.rst)
- [docs/develop/maps.rst](docs/develop/maps.rst)
- [docs/develop/memorymgt.rst](docs/develop/memorymgt.rst)
- [docs/develop/natmod.rst](docs/develop/natmod.rst)
- [docs/develop/optimizations.rst](docs/develop/optimizations.rst)
- [docs/develop/qstr.rst](docs/develop/qstr.rst)
- [docs/esp8266/tutorial/intro.rst](docs/esp8266/tutorial/intro.rst)
- [docs/library/gc.rst](docs/library/gc.rst)
- [docs/library/micropython.rst](docs/library/micropython.rst)
- [docs/library/neopixel.rst](docs/library/neopixel.rst)
- [docs/library/sys.rst](docs/library/sys.rst)
- [docs/pyboard/tutorial/lcd160cr_skin.rst](docs/pyboard/tutorial/lcd160cr_skin.rst)
- [docs/reference/constrained.rst](docs/reference/constrained.rst)
- [docs/reference/glossary.rst](docs/reference/glossary.rst)
- [docs/reference/mpyfiles.rst](docs/reference/mpyfiles.rst)
- [docs/reference/speed_python.rst](docs/reference/speed_python.rst)
- [examples/hwapi/README.md](examples/hwapi/README.md)
- [examples/natmod/features1/features1.c](examples/natmod/features1/features1.c)
- [examples/natmod/features2/Makefile](examples/natmod/features2/Makefile)
- [examples/natmod/features2/main.c](examples/natmod/features2/main.c)
- [examples/natmod/features2/prod.c](examples/natmod/features2/prod.c)
- [examples/natmod/features2/prod.h](examples/natmod/features2/prod.h)
- [extmod/vfs.c](extmod/vfs.c)
- [extmod/vfs.h](extmod/vfs.h)
- [extmod/vfs_blockdev.c](extmod/vfs_blockdev.c)
- [extmod/vfs_fat_diskio.c](extmod/vfs_fat_diskio.c)
- [mpy-cross/main.c](mpy-cross/main.c)
- [ports/esp8266/README.md](ports/esp8266/README.md)
- [ports/nrf/.gitignore](ports/nrf/.gitignore)
- [py/dynruntime.h](py/dynruntime.h)
- [py/dynruntime.mk](py/dynruntime.mk)
- [py/emitglue.c](py/emitglue.c)
- [py/emitglue.h](py/emitglue.h)
- [py/emitnarm.c](py/emitnarm.c)
- [py/emitnthumb.c](py/emitnthumb.c)
- [py/emitnx64.c](py/emitnx64.c)
- [py/emitnx86.c](py/emitnx86.c)
- [py/emitnxtensa.c](py/emitnxtensa.c)
- [py/emitnxtensawin.c](py/emitnxtensawin.c)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modmicropython.c](py/modmicropython.c)
- [py/modstring.c](py/modstring.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/nativeglue.c](py/nativeglue.c)
- [py/nativeglue.h](py/nativeglue.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtemplate.c](py/objtemplate.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/persistentcode.c](py/persistentcode.c)
- [py/persistentcode.h](py/persistentcode.h)
- [py/qstrdefs.h](py/qstrdefs.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/runtime0.h](py/runtime0.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/string_tstring_basic.py](tests/basics/string_tstring_basic.py)
- [tests/basics/string_tstring_basic.py.exp](tests/basics/string_tstring_basic.py.exp)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)
- [tests/cmdline/repl_paste.py](tests/cmdline/repl_paste.py)
- [tests/extmod/vfs_basic.py](tests/extmod/vfs_basic.py)
- [tests/extmod/vfs_basic.py.exp](tests/extmod/vfs_basic.py.exp)
- [tests/extmod/vfs_blockdev_invalid.py](tests/extmod/vfs_blockdev_invalid.py)
- [tests/extmod/vfs_blockdev_invalid.py.exp](tests/extmod/vfs_blockdev_invalid.py.exp)
- [tests/extmod/vfs_blockdev_invalid2.py](tests/extmod/vfs_blockdev_invalid2.py)
- [tests/extmod/vfs_blockdev_invalid2.py.exp](tests/extmod/vfs_blockdev_invalid2.py.exp)
- [tests/micropython/const_alltypes.py](tests/micropython/const_alltypes.py)
- [tests/micropython/const_alltypes.py.exp](tests/micropython/const_alltypes.py.exp)
- [tests/micropython/heapalloc_traceback.py](tests/micropython/heapalloc_traceback.py)
- [tests/micropython/heapalloc_traceback.py.exp](tests/micropython/heapalloc_traceback.py.exp)
- [tests/micropython/heapalloc_traceback.py.native.exp](tests/micropython/heapalloc_traceback.py.native.exp)
- [tests/micropython/import_mpy_native_gc.py](tests/micropython/import_mpy_native_gc.py)
- [tests/micropython/import_mpy_native_gc.py.exp](tests/micropython/import_mpy_native_gc.py.exp)
- [tests/micropython/import_mpy_native_gc_module/Makefile](tests/micropython/import_mpy_native_gc_module/Makefile)
- [tests/micropython/import_mpy_native_gc_module/test.c](tests/micropython/import_mpy_native_gc_module/test.c)
- [tests/micropython/schedule_kbd_intr.py](tests/micropython/schedule_kbd_intr.py)
- [tests/micropython/schedule_kbd_intr.py.exp](tests/micropython/schedule_kbd_intr.py.exp)
- [tests/ports/esp32/check_err_str.py](tests/ports/esp32/check_err_str.py)
- [tests/ports/esp32/check_err_str.py.exp](tests/ports/esp32/check_err_str.py.exp)
- [tests/thread/thread_exc2.py.exp](tests/thread/thread_exc2.py.exp)
- [tests/thread/thread_exc2.py.native.exp](tests/thread/thread_exc2.py.native.exp)
- [tools/ar_util.py](tools/ar_util.py)
- [tools/mpy-tool.py](tools/mpy-tool.py)
- [tools/mpy_ld.py](tools/mpy_ld.py)

</details>



## Purpose and Scope
This page provides a comprehensive reference of MicroPython-specific technical terms, jargon, abbreviations, data structures, and architectural concepts. Each entry includes detailed descriptions of its runtime role, implementation mechanics, and direct code pointers to the MicroPython repository.

---

## 1. QSTR (Quark String / Quick String)
* **Definition**: An interned string system used throughout MicroPython to reduce memory usage and speed up identifier lookups (such as variable names, attribute lookups, and keywords). Strings are mapped to unique integer IDs (of type `qstr`), allowing symbol comparisons to occur via fast integer operations rather than string character matching.
* **Implementation Details**: QSTRs are stored in compressed memory pools (`qstr_pool_t`). Static QSTRs are generated at compile-time by `makeqstrdata.py`, while dynamic QSTRs are added to the pool at runtime via `qstr_from_strn()` [py/persistentcode.h]().
* **Code Pointers**:
  - Definition & pool management: `py/qstr.h`
  - Runtime initialization: `py/runtime.h:102-103`

Sources: `py/qstr.h`, `py/runtime.h`

---

## 2. `mp_obj_t`
* **Definition**: The fundamental, opaque data type representing any MicroPython object instance [py/obj.h:37-46](). 
* **Implementation Details**: Depending on the object representation configuration (`MICROPY_OBJ_REPR` A, B, C, or D), an `mp_obj_t` is either a pointer-sized machine word (where low bits are used for type tagging) or a 64-bit value [py/mpconfig.h:120-144](). Concrete objects have `mp_obj_base_t` as their first member, containing a pointer to an `mp_obj_type_t` [py/obj.h:52-57]().
* **Code Pointers**:
  - Object type definition: `py/obj.h:37-46`
  - Base object layout: `py/obj.h:52-57`
  - Object representation macros: `py/mpconfig.h:120-144`

Sources: `py/obj.h`, `py/mpconfig.h`

---

## 3. Small Int (Small Integer)
* **Definition**: An integer optimization where small integer values are stored directly inside the `mp_obj_t` word rather than allocating a heap object (`mp_obj_int_t`) [py/mpconfig.h:120-144]().
* **Implementation Details**: Small integers are identified via low-bit tagging (e.g., ending with bit `1` in `MICROPY_OBJ_REPR_A`) [py/mpconfig.h:120-144](). The remaining bits hold the signed integer value shifted left, providing 31 bits of integer range on 32-bit platforms [py/obj.h:84-91]().
* **Code Pointers**:
  - Small int predicates and value extraction: `py/obj.h:84-91`
  - Configuration details: `py/mpconfig.h:120-144`

Sources: `py/obj.h`, `py/mpconfig.h`

---

## 4. NLR (Non-Local Return)
* **Definition**: MicroPython’s custom exception handling and stack-unwinding mechanism [py/mpstate.h:34]().
* **Implementation Details**: NLR replaces standard C library `setjmp`/`longjmp` or heavy platform-specific exception handling. An `nlr_buf_t` saves registers, the stack pointer, and the previous NLR buffer pointer. When an exception is raised, MicroPython unwinds the stack to the nearest active `nlr_buf_t` without depending on OS-level exception handling.
* **Code Pointers**:
  - NLR buffer structures: `py/mpstate.h:34`
  - Jump callbacks: `py/runtime.h:33-39`

Sources: `py/mpstate.h`, `py/runtime.h`

---

## 5. MPY File and Persistent Code
* **Definition**: A compiled binary file format (`.mpy`) containing precompiled MicroPython bytecode, native code, or Viper blocks, along with associated constant tables and QSTR maps [tools/mpy-tool.py:81-85]().
* **Implementation Details**: `.mpy` files allow source files to be cross-compiled offline using `mpy-cross` and loaded directly onto constrained microcontrollers. The loader parses the file header, resolves static QSTRs, and allocates executable memory or internal structures [py/persistentcode.c:102-155]().
* **Code Pointers**:
  - MPY tool definitions: `tools/mpy-tool.py:81-85`
  - Native relocation logic: `py/persistentcode.c:102-155`
  - Compilation execution: `mpy-cross/main.c:108-112`

Sources: `tools/mpy-tool.py`, `py/persistentcode.c`, `mpy-cross/main.c`

---

## 6. VFS (Virtual File System)
* **Definition**: An abstraction layer that permits MicroPython to mount and interact with multiple underlying filesystem backends (such as `littlefs`, `FAT`, or `ROMFS`) using a unified standard interface [extmod/vfs.h]().
* **Implementation Details**: The VFS subsystem hooks into Python's built-in `open`, `os`, and import machinery, routing file operations to the currently active filesystem or mount table entry [py/runtime.c:139-143]().
* **Code Pointers**:
  - VFS interface declarations: `extmod/vfs.h`
  - VFS subsystem initialization: `py/runtime.c:139-143`

Sources: `extmod/vfs.h`, `py/runtime.c`

---

## 7. Viper and Native Emitters
* **Definition**: High-performance execution modes that compile Python functions into CPU-specific native machine code instead of standard bytecode [mpy-cross/main.c:159-163]().
* **Implementation Details**: 
  - **Native Emitter**: Compiles standard Python syntax into native machine instructions, leveraging boxed MicroPython objects.
  - **Viper Emitter**: A restricted subset of Python with explicit C-like type annotations (`int`, `uint`, `ptr`), bypassing object boxing to achieve near-C execution speeds.
* **Code Pointers**:
  - Emitter definitions and options: `tools/mpy-tool.py:81-85`
  - Compiler command-line setup: `mpy-cross/main.c:159-163`

Sources: `tools/mpy-tool.py`, `mpy-cross/main.c`

---

## 8. ROM Feature Levels
* **Definition**: Predefined feature sets used at compile-time to scale MicroPython's footprint depending on target microcontroller flash size (`MICROPY_CONFIG_ROM_LEVEL_*`) [py/mpconfig.h:85-95]().
* **Implementation Details**: Levels range from `MICROPY_CONFIG_ROM_LEVEL_MINIMUM` (0) up to `MICROPY_CONFIG_ROM_LEVEL_EVERYTHING` (50). Each level automatically enables or disables standard libraries and built-in features [py/mpconfig.h:85-95]().
* **Code Pointers**:
  - ROM level definitions: `py/mpconfig.h:85-95`
  - Level checking macros: `py/mpconfig.h:108-113`

Sources: `py/mpconfig.h`

---

## 9. Root Pointer
* **Definition**: A pointer referenced in global state, thread state, or VM state that must be scanned during garbage collection to prevent active objects from being reclaimed [py/mpstate.h:170-176]().
* **Implementation Details**: Because MicroPython uses a conservative/precise garbage collector over designated heap pools, any object references held outside the heap (in VM registers, global dicts, or thread contexts) must be explicitly registered as root pointers [py/mpstate.h:170-176]().
* **Code Pointers**:
  - VM state and root pointer section: `py/mpstate.h:170-176`
  - Persistent code root tracking: `py/persistentcode.c:84-91`

Sources: `py/mpstate.h`, `py/persistentcode.c`

---

## Architectural Mapping Diagrams

### Object Tagging and Representation Architecture
The following diagram maps natural language concepts of MicroPython's object tagging model to the corresponding C structures and evaluation functions defined in `py/obj.h` and `py/mpconfig.h`.

```mermaid
graph TD
    NL_Obj[""MicroPython_Object_Word""] --> C_Obj[""mp_obj_t (py/obj.h)""]
    
    C_Obj --> Tag_SmallInt[""Small_Integer (Bit 0 = 1)""]
    C_Obj --> Tag_Qstr[""QSTR_ID (Bits 0-2 = 010)""]
    C_Obj --> Tag_Imm[""Immediate_Object (Bits 0-2 = 110)""]
    C_Obj --> Tag_Ptr[""Heap_Pointer (Bits 0-1 = 00)""]

    Tag_SmallInt --> Fn_SI[""mp_obj_is_small_int / MP_OBJ_SMALL_INT_VALUE (py/obj.h)""]
    Tag_Qstr --> Fn_QS[""mp_obj_is_qstr / MP_OBJ_QSTR_VALUE (py/obj.h)""]
    Tag_Ptr --> Struct_Base[""mp_obj_base_t type pointer (py/obj.h)""]

    style NL_Obj fill:#fff,stroke:#333,stroke-width:2px
    style C_Obj fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `py/obj.h`, `py/mpconfig.h`

---

### Compilation and Persistent Code Pipeline Architecture
The following diagram connects the natural language workflow of cross-compiling Python source files into `.mpy` persistent modules to the code entities responsible for compilation and loading.

```mermaid
graph TD
    NL_Source[""Python_Source_Code""] --> Lexer[""mp_lexer_t (mpy-cross/main.c)""]
    Lexer --> Parser[""mp_parse_tree_t (mpy-cross/main.c)""]
    Parser --> Compiler[""mp_compile_to_raw_code (mpy-cross/main.c)""]
    
    Compiler --> RawCode[""mp_compiled_module_t (py/persistentcode.c)""]
    RawCode --> Saver[""mp_raw_code_save_file (mpy-cross/main.c)""]
    Saver --> MPYFile[""Binary_MPY_File""]

    MPYFile --> Loader[""mp_native_relocate (py/persistentcode.c)""]
    Loader --> VM[""Virtual_Machine_Execution""]

    style NL_Source fill:#fff,stroke:#333,stroke-width:2px
    style MPYFile fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `mpy-cross/main.c`, `py/persistentcode.c`