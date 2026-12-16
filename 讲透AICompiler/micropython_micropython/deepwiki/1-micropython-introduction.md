<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 1 MicroPython Introduction · fetched 2026-11-17 -->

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

