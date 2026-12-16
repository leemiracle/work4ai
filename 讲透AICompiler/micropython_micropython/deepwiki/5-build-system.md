<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 5 Build System · fetched 2026-11-17 -->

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

