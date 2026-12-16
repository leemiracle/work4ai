<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · page 5 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config.h.in](config.h.in)
- [docs/tools/gen_part_docs.py](docs/tools/gen_part_docs.py)
- [hikyuu_cpp/demo/part_dump.cpp](hikyuu_cpp/demo/part_dump.cpp)
- [hikyuu_cpp/demo/xmake.lua](hikyuu_cpp/demo/xmake.lua)
- [hikyuu_cpp/hikyuu/GlobalInitializer.cpp](hikyuu_cpp/hikyuu/GlobalInitializer.cpp)
- [hikyuu_cpp/hikyuu/KDataShmBufferImp.h](hikyuu_cpp/hikyuu/KDataShmBufferImp.h)
- [hikyuu_cpp/hikyuu/debug.h](hikyuu_cpp/hikyuu/debug.h)
- [hikyuu_cpp/hikyuu/xmake.lua](hikyuu_cpp/hikyuu/xmake.lua)
- [hikyuu_cpp/unit_test/xmake.lua](hikyuu_cpp/unit_test/xmake.lua)
- [hikyuu_pywrap/xmake.lua](hikyuu_pywrap/xmake.lua)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [sub_setup.py](sub_setup.py)
- [xmake.lua](xmake.lua)

</details>



This document provides a high-level overview of the development tools, build systems, plugins, and infrastructure for contributing to the Hikyuu quantitative trading framework. Detailed technical documentation and implementation specifics are covered in the designated child pages.

```mermaid
graph TD
    subgraph "Development & Infrastructure"
        BS["Build System & Dependencies\nxmake.lua / setup.py"]
        CI["CI/CD Infrastructure\n.github/workflows/"]
        TP["Threading & Performance\nGlobalInitializer.cpp"]
        PB["Python Bindings\nhikyuu_pywrap/"]
        PL["Plugin System\nhikyuu_cpp/hikyuu/plugin/"]
        I18N["Internationalization & Docs\ni18n/"]
    end

    BS -.->|compiles| PB
    BS -.->|builds| CI
    TP -.->|powers| BS
    PL -.->|extends| BS
```

Sources: [xmake.lua:1-163](), [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122]()

---

## 5.1 Build System and Dependencies

Hikyuu uses [xmake](https://xmake.io) as its primary build system alongside Python `setuptools` wrapper scripts (`setup.py`, `sub_setup.py`) to manage compilation configurations, dependency fetching from `hikyuu_extern_libs`, and multi-platform packaging [xmake.lua:1-141](), [setup.py:108-140](), [sub_setup.py:69-135](). The build configuration supports modular components such as HDF5, MySQL, SQLite, and TDX data drivers, as well as optional features like TA-Lib integration and serialization [xmake.lua:20-80]().

For detailed instructions on configuration flags, build modes, and dependency management, see [Build System and Dependencies](#5.1).

Sources: [xmake.lua:1-163](), [setup.py:1-433](), [sub_setup.py:1-135]()

---

## 5.2 CI/CD Infrastructure

Continuous integration and automated build validation are driven by GitHub Actions workflows spanning Windows, Ubuntu, and macOS environments [.github/workflows/]. The infrastructure executes compilation checks, runs comprehensive unit and small test suites via `unit-test` and `small-test` targets [hikyuu_cpp/unit_test/xmake.lua:54-159](), and performs code quality checks and documentation parity validation.

For details on workflow definitions, test suites, and automated validation pipelines, see [CI/CD Infrastructure](#5.2).

Sources: [hikyuu_cpp/unit_test/xmake.lua:1-228]()

---

## 5.3 Threading and Performance

To accelerate intensive quantitative backtesting and real-time market data handling, Hikyuu incorporates robust concurrency utilities, including thread pools, task groups, work-stealing scheduling structures, resource pools, and optimized memory allocators (`mimalloc`) [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:102-113](), [hikyuu_cpp/hikyuu/xmake.lua:38-40]().

```mermaid
graph TD
    subgraph "Concurrency Architecture"
        GI["GlobalInitializer::init\nGlobalInitializer.cpp"] -->|allocates| TG["TaskGroup / ThreadPool\nalgorithm.h"]
        TG -->|executes| TS["Indicator / Backtest Tasks"]
        SM["StockManager\nStockManager.cpp"] -->|manages| PT["Preload Thread"]
    end
```

Sources: [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122]()

For deep-dive documentation on parallel algorithms, thread synchronization, and performance tuning flags, see [Threading and Performance](#5.3).

Sources: [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122](), [hikyuu_cpp/hikyuu/xmake.lua:1-222]()

---

## 5.4 Python Bindings

Python integration is implemented using `pybind11`, binding the C++ core engine into extension modules (`core.pyd` on Windows, `core.so` on Linux/macOS) [hikyuu_pywrap/xmake.lua:1-155](). The binding layer manages GIL policies, object conversion helpers, and seamless cross-language inheritance for indicators, strategies, and trade management components.

For technical details on binding implementation patterns and type converters, see [Python Bindings](#5.4).

Sources: [hikyuu_pywrap/xmake.lua:1-206]()

---

## 5.5 Plugin System

Hikyuu features a modular plugin architecture based on `PluginLoader` and `PluginBase` interfaces located under `hikyuu_cpp/hikyuu/plugin/`. This system supports dynamically loaded extensions for specialized hardware devices, backtest engines, extended indicators (`extind`), custom data importers, and shared-memory communication servers (`shmserver`) [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:31-37]().

For architectural details, plugin interfaces, and their corresponding Python wrappers, see [Plugin System](#5.5).

Sources: [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:1-218]()

---

## 5.6 Internationalization and Docs Tooling

Localization and internationalization across the framework rely on gettext-based translation files (`i18n/*.po`, `lang.cpp`, `moFileReader`), Qt translation mechanisms, and automated synchronization tooling to maintain parity between bilingual documentation sets [sub_setup.py:60-93](), [hikyuu_cpp/unit_test/xmake.lua:47-48]().

For comprehensive guides on translation compilation and documentation build tooling, see [Internationalization and Docs Tooling](#5.6).

Sources: [hikyuu_cpp/unit_test/xmake.lua:40-51](), [sub_setup.py:60-93]()

---

