# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macosx.yml](.github/workflows/macosx.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [docs/tools/check_docs_parity.py](docs/tools/check_docs_parity.py)
- [docs/tools/check_readme_parity.py](docs/tools/check_readme_parity.py)
- [docs/tools/cjk_allowlist.txt](docs/tools/cjk_allowlist.txt)
- [docs/tools/parity_allowlist.txt](docs/tools/parity_allowlist.txt)
- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/examples/notebook/README.md](hikyuu/examples/notebook/README.md)
- [hikyuu/examples/notebook/en/__init__.py](hikyuu/examples/notebook/en/__init__.py)
- [hikyuu/examples/notebook/zh/README.md](hikyuu/examples/notebook/zh/README.md)
- [hikyuu/examples/notebook/zh/__init__.py](hikyuu/examples/notebook/zh/__init__.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu/test/test_init.py](hikyuu/test/test_init.py)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)
- [readme.md](readme.md)
- [readme.zh.md](readme.zh.md)

</details>



This document provides a high-level introduction to the Hikyuu quantitative trading framework, summarizing its core purpose, key features, and overall architecture [readme.md:1-40](), [hikyuu/__init__.py:55-80](). Hikyuu is an open-source quantitative research framework implemented in C++ with extensive Python bindings, emphasizing financial and trading correctness, portfolio-as-strategy design, and high computational performance [readme.md:1-40]().

For detailed information, please refer to the child pages:
- [Architecture Overview](#1.1) — Detailed overview of the system architecture, core components, and how they interact
- [Installation and Building](#1.2) — Guide for building and installing Hikyuu, including dependencies, docker images and build system configuration
- [Getting Started](#1.3) — Quick start guide for new users, covering basic initialization and usage patterns

## Purpose and Scope

Hikyuu is designed to address fundamental challenges in quantitative research: ensuring that strategy backtests follow complete and rigorous financial semantics rather than merely "running", and enabling efficient full-market validation without excessive waiting [readme.md:20-28](). The framework enforces strict separation across three layers—trading theory, trading rules, and mathematical calculation semantics—maintaining consistency in handling nulls, non-finite values, and ex-rights adjustments [readme.md:70-76](), [readme.zh.md:152-168]().

For deeper insights into the underlying architecture, see [Architecture Overview](#1.1).

Sources: [readme.md:1-50](), [readme.zh.md:152-168]()

## System Architecture Overview

The Hikyuu framework is structured around a high-performance C++ core engine exposed to Python via `pybind11` [hikyuu_pywrap/main.cpp:9-85](). The core manages data drivers [hikyuu_cpp/hikyuu/data_driver/DataDriverFactory.h:1-59](), technical indicators, trading system components (`SystemBase`), and multi-strategy portfolios (`Portfolio`).

```mermaid
graph TB
    subgraph "Python Interface Layer"
        Interactive["hikyuu.interactive<br/>interactive.py"]
        InitModule["hikyuu.__init__<br/>__init__.py"]
    end
    
    subgraph "Python Binding Layer"
        PywrapMain["hikyuu_pywrap/main.cpp"]
        PybindModule["pybind11 Module<br/>core"]
    end
    
    subgraph "C++ Core Engine Layer"
        StockMgr["hku::StockManager<br/>StockManager.h"]
        DataFac["hku::DataDriverFactory<br/>DataDriverFactory.h"]
        IndImp["hku::IndicatorImp<br/>IndicatorImp.h"]
        SysBase["hku::SystemBase<br/>SystemBase.h"]
    end
    
    Interactive --> InitModule
    InitModule --> PybindModule
    PybindModule --> PywrapMain
    PywrapMain --> StockMgr
    StockMgr --> DataFac
    StockMgr --> IndImp
    SysBase --> IndImp
```
*Diagram 1: Bridging Natural Language Space to C++ Code Entities in the Architecture.*

Sources: [hikyuu/__init__.py:1-85](), [hikyuu_pywrap/main.cpp:1-150](), [hikyuu_cpp/hikyuu/StockManager.h](), [hikyuu_cpp/hikyuu/data_driver/DataDriverFactory.h:1-59]()

For a comprehensive breakdown of component interactions, consult [Architecture Overview](#1.1).

## Installation and Building

Hikyuu relies on the `xmake` build system for cross-platform compilation on Windows, Linux, and macOS [xmake.lua:1-224](), [.github/workflows/windows.yml:1-38](), [.github/workflows/ubuntu.yml:1-53](). Python packaging is supported via standard tools and `pip install hikyuu` [readme.md:90-110]().

```mermaid
graph LR
    subgraph "Build Configuration"
        XMakeFile["xmake.lua"]
        Requirements["requirements.txt"]
    end
    
    subgraph "CI Pipelines"
        WinWorkflow[".github/workflows/windows.yml"]
        UbuntuWorkflow[".github/workflows/ubuntu.yml"]
        MacWorkflow[".github/workflows/macosx.yml"]
    end
    
    XMakeFile --> WinWorkflow
    XMakeFile --> UbuntuWorkflow
    XMakeFile --> MacWorkflow
    Requirements --> WinWorkflow
    Requirements --> UbuntuWorkflow
```
*Diagram 2: Build System and CI Infrastructure Code Entities.*

Sources: [xmake.lua:1-50](), [.github/workflows/windows.yml:1-40](), [.github/workflows/ubuntu.yml:1-55]()

For detailed prerequisites, building instructions, and environment configuration, see [Installation and Building](#1.2).

## Getting Started

New users can quickly initialize the framework in interactive Python environments or Jupyter notebooks using `load_hikyuu()` and `hikyuu.interactive` [hikyuu/__init__.py:55-85](), [hikyuu/interactive.py:1-29]().

For quick-start tutorials, configuration setup, and basic backtesting examples, see [Getting Started](#1.3).

Sources: [hikyuu/__init__.py:55-85](), [hikyuu/interactive.py:1-29]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config.h.in](config.h.in)
- [docs/tools/gen_part_docs.py](docs/tools/gen_part_docs.py)
- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu_cpp/demo/part_dump.cpp](hikyuu_cpp/demo/part_dump.cpp)
- [hikyuu_cpp/demo/xmake.lua](hikyuu_cpp/demo/xmake.lua)
- [hikyuu_cpp/hikyuu/GlobalInitializer.cpp](hikyuu_cpp/hikyuu/GlobalInitializer.cpp)
- [hikyuu_cpp/hikyuu/KDataShmBufferImp.h](hikyuu_cpp/hikyuu/KDataShmBufferImp.h)
- [hikyuu_cpp/hikyuu/KQuery.cpp](hikyuu_cpp/hikyuu/KQuery.cpp)
- [hikyuu_cpp/hikyuu/KQuery.h](hikyuu_cpp/hikyuu/KQuery.h)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/hikyuu/Stock.cpp](hikyuu_cpp/hikyuu/Stock.cpp)
- [hikyuu_cpp/hikyuu/Stock.h](hikyuu_cpp/hikyuu/Stock.h)
- [hikyuu_cpp/hikyuu/StockManager.cpp](hikyuu_cpp/hikyuu/StockManager.cpp)
- [hikyuu_cpp/hikyuu/StockManager.h](hikyuu_cpp/hikyuu/StockManager.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/debug.h](hikyuu_cpp/hikyuu/debug.h)
- [hikyuu_cpp/hikyuu/hikyuu.cpp](hikyuu_cpp/hikyuu/hikyuu.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.h](hikyuu_cpp/hikyuu/hikyuu.h)
- [hikyuu_cpp/hikyuu/xmake.lua](hikyuu_cpp/hikyuu/xmake.lua)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp)
- [hikyuu_cpp/unit_test/xmake.lua](hikyuu_cpp/unit_test/xmake.lua)
- [hikyuu_pywrap/_KQuery.cpp](hikyuu_pywrap/_KQuery.cpp)
- [hikyuu_pywrap/_Stock.cpp](hikyuu_pywrap/_Stock.cpp)
- [hikyuu_pywrap/_StockManager.cpp](hikyuu_pywrap/_StockManager.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)
- [hikyuu_pywrap/xmake.lua](hikyuu_pywrap/xmake.lua)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [sub_setup.py](sub_setup.py)
- [test_data/stock.db](test_data/stock.db)
- [xmake.lua](xmake.lua)

</details>



This document provides a comprehensive technical overview of the Hikyuu quantitative trading framework architecture, covering system layering, core component interactions, data management infrastructure, build configuration, Python bindings, and lifecycle management. Hikyuu is implemented as a high-performance C++ core library with Python bindings designed for quantitative trading analysis, backtesting, and live execution.

For details on specific components, see [System Components](#3.4) or [Interactive Python Interface](#4.1). For compilation instructions, see [Build System and Dependencies](#5.1).

## System Architecture Overview

Hikyuu employs a modular layered architecture separating user interfaces, trading strategies, core engines, data drivers, and infrastructure. Coordination across components flows through the `StockManager` singleton and `GlobalInitializer` routines.

### System Architecture and Code Entity Mapping

```mermaid
graph TB
    subgraph "User Interface Layer"
        PythonAPI["python package<br/>hikyuu/__init__.py"]
        GUI["Gui Modules<br/>hikyuu/gui/spot_server.py"]
    end
    
    subgraph "Strategy and Trading Layer"
        Portfolio["Portfolio Management<br/>PortfolioBase"]
        Systems["Trading Systems<br/>System"]
        TradeManager["Trade Management<br/>TradeManager"]
    end
    
    subgraph "Core Engine Layer"
        SMClass["StockManager Singleton<br/>StockManager::instance()"]
        IndEngine["Indicator Engine<br/>IndicatorImp::initEngine()"]
        ThreadPool["Global Task Groups<br/>init_global_task_group()"]
    end
    
    subgraph "Data Management Layer"
        BaseDriver["BaseInfoDriver<br/>DataDriverFactory::getBaseInfoDriver()"]
        KDriver["KDataDriver<br/>DataDriverFactory::regKDataDriver()"]
        BlockDriver["BlockDriver<br/>DataDriverFactory::getBlockDriver()"]
    end
    
    subgraph "Infrastructure Layer"
        GlobalInit["System Startup<br/>GlobalInitializer::init()"]
        GlobalClean["System Shutdown<br/>GlobalInitializer::clean()"]
        XMakeConfig["Build Configuration<br/>xmake.lua"]
    end
    
    XMakeConfig --> GlobalInit
    GlobalInit --> SMClass
    GlobalInit --> IndEngine
    GlobalInit --> ThreadPool
    SMClass --> BaseDriver
    SMClass --> KDriver
    SMClass --> BlockDriver
    PythonAPI --> SMClass
    Portfolio --> Systems
    Systems --> TradeManager
```

**System Architecture Layers**

Sources: [xmake.lua:1-224](), [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:42-122](), [hikyuu_cpp/hikyuu/StockManager.h:30-52]()

## Core Data Management Architecture

The data management subsystem centers around `StockManager` and `Stock` entities, coordinating metadata, financial reports, dividend adjustments, and K-line buffers via pluggable data drivers.

### StockManager and Data Flow Architecture

```mermaid
graph LR
    subgraph "StockManager Entity"
        SM["StockManager<br/>StockManager::instance()"]
        Init["Initialization<br/>StockManager::init()"]
        StockDict["Stock Registry<br/>m_stockDict"]
    end
    
    subgraph "Data Drivers"
        BaseInfo["BaseInfoDriver<br/>BaseInfoDriverPtr"]
        KDataDriver["KDataDriver<br/>KDataDriverConnectPool"]
        BlockInfo["BlockDriver<br/>BlockDriverPtr"]
    end
    
    subgraph "Stock Object"
        StockEntity["Stock<br/>Stock::Data"]
        KCache["K-Line Buffer<br/>pKData[ktype]"]
        Weights["Dividend Weights<br/>getWeight()"]
    end
    
    subgraph "Concurrency Controls"
        StockMutex["Stock Mutex<br/>m_stockDict_mutex"]
        KMutex["K-Type Mutex<br/>pMutex[ktype]"]
    end
    
    SM --> Init
    Init --> BaseInfo
    Init --> KDataDriver
    Init --> BlockInfo
    BaseInfo --> StockDict
    StockDict --> StockEntity
    KDataDriver --> KCache
    StockEntity --> KCache
    StockEntity --> Weights
    StockMutex -.-> StockDict
    KMutex -.-> KCache
```

**Data Driver Architecture**

Data access utilizes abstract driver interfaces instantiated via `DataDriverFactory`:
- **BaseInfoDriver**: Manages securities metadata, markets, calendar holidays, and financial records [hikyuu_cpp/hikyuu/StockManager.cpp:177-180]()
- **KDataDriver**: Handles OHLCV historical record retrieval across backends [hikyuu_cpp/hikyuu/Stock.h:22-29]()
- **BlockDriver**: Manages user-defined and system category groupings [hikyuu_cpp/hikyuu/StockManager.cpp:181-183]()

Sources: [hikyuu_cpp/hikyuu/StockManager.cpp:88-183](), [hikyuu_cpp/hikyuu/Stock.h:46-178](), [hikyuu_cpp/hikyuu/StockManager.h:30-102]()

## Build System and Configuration Architecture

Hikyuu uses `xmake` to manage multi-platform builds, linking C++ targets with external packages and configuring target outputs.

### Build Configuration and Targets

```mermaid
graph TB
    subgraph "Build System Definition"
        XMake["xmake.lua<br/>Root Build Script"]
        Options["Build Options<br/>mysql, hdf5, sqlite, ta_lib"]
        Setup["Setup Wrapper<br/>setup.py"]
    end
    
    subgraph "Compilation Targets"
        CoreLib["hikyuu (Shared Library)<br/>target('hikyuu')"]
        PyWrap["core (Python Module)<br/>target('core')"]
        UnitTest["unit-test Binary<br/>target('unit-test')"]
    end
    
    subgraph "External Packages"
        Boost["boost >=1.92.0"]
        FmtSpd["fmt, spdlog"]
        SQLite3["sqlite3, hdf5"]
        PyBind11["pybind11"]
    end
    
    XMake --> Options
    XMake --> CoreLib
    XMake --> PyWrap
    XMake --> UnitTest
    Setup --> XMake
    CoreLib --> Boost
    CoreLib --> FmtSpd
    CoreLib --> SQLite3
    PyWrap --> PyBind11
```

**Build Options and Feature Flags**

The build configuration supports fine-grained control over storage engines (`hdf5`, `mysql`, `sqlite`, `tdx`), indicator extensions (`ta_lib`), and runtime diagnostics (`leak_check`, `stacktrace`) [xmake.lua:20-60]().

Sources: [xmake.lua:1-133](), [hikyuu_cpp/hikyuu/xmake.lua:1-56](), [setup.py:108-140]()

## Python Integration Architecture

Python integration bridges the C++ core with high-level scripts through `pybind11` wrapper modules generated dynamically per Python version.

### Python Module Binding and Loading

```mermaid
graph TB
    subgraph "Python Package"
        InitPy["hikyuu/__init__.py<br/>Package Entry Point"]
        Interactive["hikyuu/interactive.py<br/>Global Context Setup"]
    end
    
    subgraph "C++ Binding Layer"
        PyBind["pybind11 Framework"]
        MainCpp["hikyuu_pywrap/main.cpp<br/>Module Definitions"]
        TargetXMake["hikyuu_pywrap/xmake.lua<br/>core.so / core.pyd"]
    end
    
    subgraph "Runtime Initialization"
        GlobalInit["GlobalInitializer::init()<br/>GlobalInitializer.cpp"]
        StockMgr["StockManager::instance()<br/>StockManager.cpp"]
    end
    
    InitPy --> Interactive
    InitPy --> TargetXMake
    TargetXMake --> MainCpp
    MainCpp --> PyBind
    Interactive --> GlobalInit
    GlobalInit --> StockMgr
```

**Python Module Generation Strategy**

The Python package initialization automatically configures library search paths (`os.add_dll_directory` on Windows, `LD_LIBRARY_PATH` on POSIX) and loads version-specific binding modules (`core310.so`, `core311.so`, etc.) [hikyuu/__init__.py:40-65]().

Sources: [hikyuu_pywrap/xmake.lua:4-154](), [hikyuu/__init__.py:35-85](), [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122]()

## Threading and Concurrency Architecture

Concurrency control in Hikyuu combines reader-writer locks (`std::shared_mutex`), atomic status flags, and background task groups to manage asynchronous operations safely.

### Thread Safety and Synchronization

```mermaid
graph TB
    subgraph "Synchronization Primitives"
        SharedMutex["Stock Registry Mutex<br/>m_stockDict_mutex"]
        KMutex["K-Type Mutexes<br/>pMutex[ktype]"]
        InitMutex["Initialization Mutex<br/>m_init_mutex"]
    end
    
    subgraph "Asynchronous Workers"
        LoadTaskGroup["Background Task Group<br/>m_load_tg"]
        GlobalTasks["Global Task Group<br/>init_global_task_group()"]
    end
    
    subgraph "Thread Safety Enforcement"
        StockManagerInit["StockManager::init()<br/>Thread Safety Guard"]
        StockManagerClean["StockManager::~StockManager()<br/>Join Preload Thread"]
    end
    
    InitMutex --> StockManagerInit
    SharedMutex -.-> StockManagerInit
    KMutex -.-> LoadTaskGroup
    LoadTaskGroup --> StockManagerClean
    GlobalTasks --> StockManagerClean
```

**Concurrency Patterns**

Critical sections protect security definitions and buffer loads using per-stock and per-K-type locking hierarchies [hikyuu_cpp/hikyuu/StockManager.cpp:45-100](). Background threads process preload operations safely prior to destruction [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:142-148]().

Sources: [hikyuu_cpp/hikyuu/StockManager.cpp:44-112](), [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:102-122](), [hikyuu_cpp/hikyuu/StockManager.h:31-81]()

## System Initialization and Lifecycle

The framework initialization follows a deterministic sequence managed by `GlobalInitializer` and `StockManager`.

### Initialization and Cleanup Sequence

```mermaid
graph TB
    subgraph "Startup Execution"
        Entry["Python / C++ Entry"]
        GlobalInit["GlobalInitializer::init()<br/>GlobalInitializer.cpp"]
        InitEngine["IndicatorImp::initEngine()"]
        InitLogger["initLogger()"]
        InitDrivers["DataDriverFactory::init()"]
        InitSM["StockManager::instance()"]
    end
    
    subgraph "Execution Phase"
        LoadData["StockManager::init(...)"]
        LoadBase["Load Base Info & Stocks"]
        LoadKData["Load K-Data Buffers"]
    end
    
    subgraph "Shutdown Execution"
        GlobalClean["GlobalInitializer::clean()"]
        JoinThread["StockManager::joinPreloadThread()"]
        StopTasks["Task Group Stop"]
        ReleaseDrivers["DataDriverFactory::release()"]
        QuitSM["StockManager::quit()"]
    end
    
    Entry --> GlobalInit
    GlobalInit --> InitEngine
    GlobalInit --> InitLogger
    GlobalInit --> InitDrivers
    GlobalInit --> InitSM
    InitSM --> LoadData
    LoadData --> LoadBase
    LoadBase --> LoadKData
    
    LoadKData --> GlobalClean
    GlobalClean --> JoinThread
    JoinThread --> StopTasks
    StopTasks --> ReleaseDrivers
    ReleaseDrivers --> QuitSM
```

**Lifecycle Control Points**

- **Startup**: `GlobalInitializer::init()` sets up memory debugging, logging, thread groups, drivers, and the `StockManager` singleton [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122]().
- **Shutdown**: `GlobalInitializer::clean()` joins background threads, halts task groups, unregisters IPC hooks, and releases driver allocations [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:124-216]().

Sources: [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-216](), [hikyuu_cpp/hikyuu/StockManager.cpp:37-185]()

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macosx.yml](.github/workflows/macosx.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [config.h.in](config.h.in)
- [docs/tools/check_docs_parity.py](docs/tools/check_docs_parity.py)
- [docs/tools/check_readme_parity.py](docs/tools/check_readme_parity.py)
- [docs/tools/cjk_allowlist.txt](docs/tools/cjk_allowlist.txt)
- [docs/tools/gen_part_docs.py](docs/tools/gen_part_docs.py)
- [docs/tools/parity_allowlist.txt](docs/tools/parity_allowlist.txt)
- [hikyuu/examples/notebook/README.md](hikyuu/examples/notebook/README.md)
- [hikyuu/examples/notebook/en/__init__.py](hikyuu/examples/notebook/en/__init__.py)
- [hikyuu/examples/notebook/zh/README.md](hikyuu/examples/notebook/zh/README.md)
- [hikyuu/examples/notebook/zh/__init__.py](hikyuu/examples/notebook/zh/__init__.py)
- [hikyuu/test/test_init.py](hikyuu/test/test_init.py)
- [hikyuu_cpp/demo/part_dump.cpp](hikyuu_cpp/demo/part_dump.cpp)
- [hikyuu_cpp/demo/xmake.lua](hikyuu_cpp/demo/xmake.lua)
- [hikyuu_cpp/hikyuu/GlobalInitializer.cpp](hikyuu_cpp/hikyuu/GlobalInitializer.cpp)
- [hikyuu_cpp/hikyuu/KDataShmBufferImp.h](hikyuu_cpp/hikyuu/KDataShmBufferImp.h)
- [hikyuu_cpp/hikyuu/debug.h](hikyuu_cpp/hikyuu/debug.h)
- [hikyuu_cpp/hikyuu/xmake.lua](hikyuu_cpp/hikyuu/xmake.lua)
- [hikyuu_cpp/unit_test/xmake.lua](hikyuu_cpp/unit_test/xmake.lua)
- [hikyuu_pywrap/xmake.lua](hikyuu_pywrap/xmake.lua)
- [readme.md](readme.md)
- [readme.zh.md](readme.zh.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [sub_setup.py](sub_setup.py)
- [xmake.lua](xmake.lua)

</details>



This guide explains how to install the Hikyuu Quant Framework through pre-built packages or by building it from source code using `xmake` and `setup.py`. For more information on using Hikyuu after installation, see [Getting Started](#1.3).

Sources: [setup.py:1-187](), [sub_setup.py:1-135]()

## Installation Methods Overview

Hikyuu can be installed via pre-built Python packages or compiled from source.

**Diagram: Hikyuu Installation Methods and Flow**
```mermaid
flowchart TD
    A["Installation Methods"] --> B["Pre-built Packages"]
    A --> C["Building from Source"]
    
    B --> D["pip install hikyuu"]
    B --> E["HikyuuTDX GUI Installer"]
    
    C --> F["Build with xmake & setup.py"]
    F --> G["target('hikyuu') C++ Core"]
    F --> H["target('core') Python Bindings"]
    
    G --> I["Install as Library"]
    H --> J["Python Package Installation sub_setup.py"]
```

Sources: [setup.py:108-142](), [sub_setup.py:69-135]()

## 1. Installing Pre-built Packages

### 1.1 Using pip (Recommended)

The simplest method to install Hikyuu is using `pip`:

```bash
# Windows/Linux/macOS
pip install hikyuu
```

This installs the latest stable version of Hikyuu from PyPI. Console entry points such as `HikyuuTDX`, `importdata`, `dataserver`, and `shmserver` are automatically registered [sub_setup.py:127-133]().

Sources: [sub_setup.py:69-135]()

### 1.2 Platform-specific Notes

- **Windows**: Packages include necessary runtime DLLs and support 64-bit Python environments [.github/workflows/windows.yml:1-52]().
- **Linux**: Requires standard system libraries for data drivers such as HDF5 and MySQL development headers [.github/workflows/ubuntu.yml:48-53]().
- **macOS**: Supports both Intel and Apple Silicon (`arm64`) architectures with dynamic lookup configuration [hikyuu_pywrap/xmake.lua:43-48]().

Sources: [xmake.lua:1-163](), [.github/workflows/ubuntu.yml:48-53]()

## 2. Building from Source

### 2.1 Build System and Dependencies

**Diagram: Hikyuu Build Dependencies and Targets**
```mermaid
flowchart TD
    subgraph "External Packages xmake.lua"
        boost["Boost (>=1.92.0)"]
        hdf5["HDF5"]
        sqlite["SQLite3"]
        mysql["MySQL / libmysqlclient"]
        fmt["fmt"]
        spdlog["spdlog"]
        nng["nng"]
        fb["flatbuffers"]
        pybind["pybind11"]
    end
    
    subgraph "Build System"
        xmake["xmake (>=3.0.0)"]
        setup["setup.py start_build"]
    end
    
    subgraph "Targets"
        core["target('hikyuu') C++ Core"]
        pywrap["target('core') Python Bindings"]
    end
    
    xmake --> core
    xmake --> pywrap
    setup --> xmake
    
    boost --> core
    hdf5 --> core
    sqlite --> core
    mysql --> core
    fmt --> core
    spdlog --> core
    nng --> core
    fb --> core
    
    core --> pywrap
    pybind --> pywrap
```

Hikyuu uses `xmake` for configuring and compiling the C++ core (`target("hikyuu")`) [hikyuu_cpp/hikyuu/xmake.lua:1-5]() and Python bindings (`target("core")`) [hikyuu_pywrap/xmake.lua:4-5]().

| Dependency | Purpose | Configuration Option |
|------------|---------|----------------------|
| Boost | Core algorithms, serialization | Mandatory |
| HDF5 | HDF5 kdata engine | `--hdf5=true/false` [xmake.lua:30]() |
| SQLite3 | SQLite storage engine | `--sqlite=true/false` [xmake.lua:31]() |
| MySQL | MySQL kdata engine | `--mysql=true/false` [xmake.lua:20]() |
| fmt / spdlog | Logging and formatting | Mandatory [hikyuu_cpp/hikyuu/xmake.lua:26]() |
| nng | Networking and IPC | Mandatory [hikyuu_cpp/hikyuu/xmake.lua:27]() |
| pybind11 | Python C++ bindings | Mandatory [hikyuu_pywrap/xmake.lua:2]() |

Sources: [xmake.lua:20-80](), [hikyuu_cpp/hikyuu/xmake.lua:1-55](), [hikyuu_pywrap/xmake.lua:1-20]()

### 2.2 Building Process

Clone the repository and run the build script via `setup.py`:

```bash
git clone https://github.com/fasiondog/hikyuu.git
cd hikyuu

# Build and install using setup.py
python setup.py build
```

Or configure and build manually using `xmake`:

```bash
# Configure xmake project
xmake f -c -y -m release -k shared

# Build C++ core and python wrapper target 'core'
xmake build core
```

Sources: [setup.py:108-142](), [.github/workflows/windows.yml:33-42]()

### 2.3 Build Configuration Options

Options defined in `xmake.lua` can be supplied during configuration:

**Diagram: Build Configuration Options Flow**
```mermaid
flowchart TB
    A["xmake f -c -y [options] xmake.lua"] --> B["Build Configuration"]
    B --> C["Storage Engine Options"]
    B --> D["Feature Switches"]
    
    C --> C1["--hdf5=true/false"]
    C --> C2["--mysql=true/false"]
    C --> C3["--sqlite=true/false"]
    C --> C4["--tdx=true/false"]
    
    D --> D1["--low_precision=true/false"]
    D --> D2["--serialize=true/false"]
    D --> D3["--ta_lib=true/false"]
    D --> D4["--async_log=true/false"]
    D --> D5["--leak_check=true/false"]
```

Sources: [xmake.lua:20-65](), [setup.py:128-132]()

### 2.4 Running Tests

Unit tests and small tests are managed through `unit_test/xmake.lua`:

```bash
# Run small test suite
xmake r small-test

# Run full unit tests
xmake r unit-test
```

Sources: [hikyuu_cpp/unit_test/xmake.lua:54-159](), [.github/workflows/windows.yml:44-48]()

## 3. Post-Installation Verification

Verify that the Python module loads successfully and initializes `GlobalInitializer` [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122]():

```python
import hikyuu
print(hikyuu.__version__)
```

Sources: [hikyuu_cpp/hikyuu/GlobalInitializer.cpp:48-122](), [sub_setup.py:25-33]()

## 4. Troubleshooting

- **Python Version Mismatch**: If switching Python environments, clear previous build caches using `python setup.py` or clear `.objs` folders [setup.py:73-103]().
- **Missing Dependencies**: Ensure development libraries (`libhdf5-dev`, `libmysqlclient-dev`) are installed on Linux [.github/workflows/ubuntu.yml:48-53]().

Sources: [setup.py:73-103](), [.github/workflows/ubuntu.yml:48-53]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/examples/Turtle_SG.py](hikyuu/examples/Turtle_SG.py)
- [hikyuu/examples/examples_init.py](hikyuu/examples/examples_init.py)
- [hikyuu/examples/quick_crtsg.py](hikyuu/examples/quick_crtsg.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu/strategy/__init__.py](hikyuu/strategy/__init__.py)
- [hikyuu/strategy/strategy_demo1.py](hikyuu/strategy/strategy_demo1.py)
- [hikyuu/strategy/strategy_demo2.py](hikyuu/strategy/strategy_demo2.py)
- [hikyuu/strategy/strategy_demo3.py](hikyuu/strategy/strategy_demo3.py)
- [hikyuu_cpp/demo/demo1.cpp](hikyuu_cpp/demo/demo1.cpp)
- [hikyuu_cpp/demo/demo2.cpp](hikyuu_cpp/demo/demo2.cpp)
- [hikyuu_cpp/demo/demo3.cpp](hikyuu_cpp/demo/demo3.cpp)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IIndex.cpp](hikyuu_cpp/hikyuu/indicator/imp/IIndex.cpp)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/TaMa.cpp](hikyuu_cpp/hikyuu/indicator_talib/imp/TaMa.cpp)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/TaMacd.cpp](hikyuu_cpp/hikyuu/indicator_talib/imp/TaMacd.cpp)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/TaMacdext.cpp](hikyuu_cpp/hikyuu/indicator_talib/imp/TaMacdext.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_CDLDARKCLOUDCOVER.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_CDLDARKCLOUDCOVER.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MA.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MA.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_PPO.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_PPO.cpp)
- [hikyuu_cpp/unit_test/hikyuu/real_data/test_INDEXX.cpp](hikyuu_cpp/unit_test/hikyuu/real_data/test_INDEXX.cpp)
- [hikyuu_cpp/unit_test/hikyuu/serialization/test_Block.cpp](hikyuu_cpp/unit_test/hikyuu/serialization/test_Block.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)

</details>



This guide provides a quick start for new users of the Hikyuu quantitative trading framework, covering basic initialization, configuration, and core usage patterns. For detailed system architecture information, see [Architecture Overview](#1.1). For installation instructions, see [Installation and Building](#1.2).

## Purpose and Scope

This document covers the essential steps to initialize Hikyuu (`load_hikyuu()` and C++ `hikyuu_init()`), load market data via `StockManager`, access stock metadata and K-line records (`KRecord`), and manage global contexts and indicators. It covers both the Python interface and C++ application patterns.

Sources: [hikyuu/__init__.py:1-85](), [hikyuu_pywrap/main.cpp:159-171]()

## Basic System Initialization

### The Initialization Functions

In Python, the primary entry point is `load_hikyuu()`, which initializes the underlying C++ singleton `StockManager` and configures environment paths, logging, and global variables [hikyuu/__init__.py:84-140](). In C++, initialization is handled via `hikyuu_init()` or direct calls to `StockManager::instance().init()` [hikyuu_pywrap/main.cpp:159-171](), [hikyuu_cpp/demo/demo3.cpp:94-96]().

```python
import hikyuu as hku

# Basic initialization with default settings
hku.load_hikyuu()

# Custom initialization with specific parameters
options = {
    "stock_list": ["sh000001", "sz399001"],  # Specific stocks only
    "ktype_list": ["day", "week"],           # Specific K-line types
    "load_history_finance": False,           # Skip financial data
    "start_spot": False                      # Disable real-time data
}
hku.load_hikyuu(**options)
```

### Initialization Architecture and Code Mapping

Below is a diagram mapping natural language initialization steps to concrete code entities in `hikyuu/__init__.py` and `hikyuu_pywrap/main.cpp`.

Title: "Initialization Flow to Code Entities"
```mermaid
graph TD
    UserPythonSpace["User Python Entry"] -->|Calls| LoadHikyuu["load_hikyuu() in hikyuu/__init__.py"]
    CppBindingSpace["C++ Pybind11 Layer"] -->|Defines| HikuInitBinding["hikyuu_init in hikyuu_pywrap/main.cpp"]
    LoadHikyuu -->|Invokes| HikuInitBinding
    HikuInitBinding -->|Calls| SmInit["StockManager::init()"]
    SmInit -->|Loads BaseInfo| BaseDriver["BaseInfoDriver (SQLite/MySQL)"]
    SmInit -->|Loads KData| KDataDriver["KDataDriver (HDF5/TDX)"]
    LoadHikyuu -->|Sets up globals| GlobalVars["sm, blocka, O, C, H, L, A, V"]
```

Sources: [hikyuu/__init__.py:84-140](), [hikyuu_pywrap/main.cpp:159-171]()

## Accessing Stock Data

### The StockManager Singleton

After initialization, the global `sm` variable (or `StockManager::instance()` in C++) provides access to the `StockManager` singleton, which serves as the central registry for all stock data and operations [hikyuu/__init__.py:84](), [hikyuu_cpp/demo/demo3.cpp:94-96]().

```python
# Access the StockManager instance
sm = hku.sm

# Get a specific stock
stock = sm["sh000001"]  # Shanghai Composite Index
stock = hku.get_stock("sz399001")  # Alternative method

# Get stock information
print(f"Stock: {stock.name} ({stock.market_code})")
print(f"Type: {stock.type}, Valid: {stock.valid}")
print(f"Start: {stock.start_datetime}, Last: {stock.last_datetime}")
```

### Stock Data Access Entity Mapping

Title: "Stock Data Access Flow"
```mermaid
graph LR
    UserCode["User Code"] -->|Indexes| StockManagerInstance["StockManager::instance() / sm"]
    StockManagerInstance -->|Returns| StockEntity["Stock Class"]
    StockEntity -->|Method| GetKData["Stock::get_kdata()"]
    GetKData -->|Returns| KDataEntity["KData Container"]
    KDataEntity -->|Contains| KRecordEntity["KRecord List"]
    StockEntity -->|Properties| StockProps["market, code, name, type, valid"]
```

Sources: [hikyuu/__init__.py:84](), [hikyuu_cpp/hikyuu/KRecord.h:20-64]()

## Working with K-line Data

### Basic K-line Data Access

K-line data is accessed through `Stock` objects using `Query` parameters to specify date ranges or record counts, returning `KData` containing `KRecord` items [hikyuu_cpp/hikyuu/KRecord.h:20-64]().

```python
# Get a stock
stock = sm["sh000001"]

# Get recent 100 days of daily K-line data
kdata = stock.get_kdata(hku.Query(-100))

# Get data for a specific date range
query = hku.Query(hku.Datetime("2023-01-01"), hku.Datetime("2023-12-31"))
kdata = stock.get_kdata(query)

# Get different K-line types
day_data = stock.get_kdata(hku.Query(-50, None, hku.Query.DAY))
week_data = stock.get_kdata(hku.Query(-20, None, hku.Query.WEEK))
min_data = stock.get_kdata(hku.Query(-1000, None, hku.Query.MIN))
```

Sources: [hikyuu_cpp/hikyuu/KRecord.h:20-64]()

## Global Context and Indicators

### Pre-configured Global Variables

After initialization, several global indicator variables (`O`, `C`, `H`, `L`, `A`, `V`) and pre-defined blocks (`blocka`, `blocksh`, `blocksz`, `blockg`) are automatically instantiated [hikyuu/__init__.py:133-157]().

```python
# Global StockManager instance
sm = hku.sm

# Pre-defined stock blocks
blocka    # All A-shares
blocksh   # Shanghai stocks  
blocksz   # Shenzhen stocks
blockg    # GEM (Growth Enterprise Market)

# Global indicator context (set to sh000001 by default)
O  # OPEN indicator
C  # CLOSE indicator  
H  # HIGH indicator
L  # LOW indicator
A  # AMOUNT indicator
V  # VOLUME indicator
```

### Setting Global Context

The global indicator context can be updated dynamically via `set_global_context()` [hikyuu/__init__.py:196-206]().

```python
# Set global context to a specific stock
stock = sm["sz399001"]
query = hku.Query(-100)  # Last 100 records
hku.set_global_context(stock, query)

# Global indicators now reference sz399001
close_prices = C  
volume_data = V   
```

Sources: [hikyuu/__init__.py:133-206]()

## Configuration Options

### Configuration File Structure

Hikyuu parses configuration settings from INI files (typically `~/.hikyuu/hikyuu.ini`) [hikyuu_cpp/demo/demo3.cpp:74-75]().

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `[hikyuu]` | General settings | `tmpdir`, `datadir`, `load_history_finance` |
| `[baseinfo]` | Stock metadata driver | `type` (sqlite3/mysql), database connection |
| `[kdata]` | K-line data driver | `type` (hdf5/mysql/tdx), data file paths |
| `[preload]` | Data preloading | K-line types to preload, maximum records |
| `[block]` | Block/sector data | Block information driver configuration |

Sources: [hikyuu_cpp/demo/demo3.cpp:71-96]()

## Basic Usage Examples

### Example: Simple Stock Analysis

```python
import hikyuu as hku

# Initialize with default configuration
hku.load_hikyuu()

# Get Shanghai Composite Index
sh_index = hku.sm["sh000001"]

# Get last 100 days of data
kdata = sh_index.get_kdata(hku.Query(-100))

print(f"Stock: {sh_index.name}")
print(f"Data records: {len(kdata)}")
print(f"Latest close: {kdata[-1].close}")
```

Sources: [hikyuu/__init__.py:84-140](), [hikyuu_cpp/hikyuu/KRecord.h:20-64]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/KData.cpp](hikyuu_cpp/hikyuu/KData.cpp)
- [hikyuu_cpp/hikyuu/KData.h](hikyuu_cpp/hikyuu/KData.h)
- [hikyuu_cpp/hikyuu/KDataImp.cpp](hikyuu_cpp/hikyuu/KDataImp.cpp)
- [hikyuu_cpp/hikyuu/KDataImp.h](hikyuu_cpp/hikyuu/KDataImp.h)
- [hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp](hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp)
- [hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h](hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h)
- [hikyuu_cpp/hikyuu/KDataSharedBufferImp.cpp](hikyuu_cpp/hikyuu/KDataSharedBufferImp.cpp)
- [hikyuu_cpp/hikyuu/KDataSharedBufferImp.h](hikyuu_cpp/hikyuu/KDataSharedBufferImp.h)
- [hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp](hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp)
- [hikyuu_cpp/hikyuu/KQuery.cpp](hikyuu_cpp/hikyuu/KQuery.cpp)
- [hikyuu_cpp/hikyuu/KQuery.h](hikyuu_cpp/hikyuu/KQuery.h)
- [hikyuu_cpp/hikyuu/Stock.cpp](hikyuu_cpp/hikyuu/Stock.cpp)
- [hikyuu_cpp/hikyuu/Stock.h](hikyuu_cpp/hikyuu/Stock.h)
- [hikyuu_cpp/hikyuu/StockManager.cpp](hikyuu_cpp/hikyuu/StockManager.cpp)
- [hikyuu_cpp/hikyuu/StockManager.h](hikyuu_cpp/hikyuu/StockManager.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.cpp](hikyuu_cpp/hikyuu/hikyuu.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.h](hikyuu_cpp/hikyuu/hikyuu.h)
- [hikyuu_cpp/hikyuu/indicator/crt/RECOVER.h](hikyuu_cpp/hikyuu/indicator/crt/RECOVER.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp](hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IRecover.h](hikyuu_cpp/hikyuu/indicator/imp/IRecover.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KData.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KData.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp)
- [hikyuu_pywrap/_KData.cpp](hikyuu_pywrap/_KData.cpp)
- [hikyuu_pywrap/_KQuery.cpp](hikyuu_pywrap/_KQuery.cpp)
- [hikyuu_pywrap/_Stock.cpp](hikyuu_pywrap/_Stock.cpp)
- [hikyuu_pywrap/_StockManager.cpp](hikyuu_pywrap/_StockManager.cpp)
- [test_data/stock.db](test_data/stock.db)

</details>



This section documents the fundamental architectural systems that form the backbone of the Hikyuu quantitative trading framework. These core systems provide the essential infrastructure for stock registry management, technical indicator computation, primitive data types, database persistence, real-time market data ingestion, and multi-backend data drivers.

As a parent page, this document provides a high-level overview of each core subsystem and links to dedicated child pages for deep technical details.

```mermaid
graph TB
    CoreSys["Core Systems"] --> StockMgmt["2.1 Stock Management"]
    CoreSys --> IndSys["2.2 Indicator System"]
    CoreSys --> Utils["2.3 Data Types and Utilities"]
    CoreSys --> DBConn["2.4 Database Connectivity"]
    CoreSys --> Realtime["2.5 Real-time Data Processing"]
    CoreSys --> Drivers["2.6 Data Drivers & Import Pipeline"]
    
    StockMgmt --> StockMgrClass["StockManager & Stock"]
    IndSys --> IndClass["Indicator & IndicatorImp"]
    Utils --> ParamClass["Parameter & Datetime"]
    DBConn --> FactoryClass["DataDriverFactory"]
    Realtime --> SpotClass["SpotAgent & ShmServer"]
    Drivers --> DriverImpl["H5 / MySQL / SQLite / TDX"]
```
Sources: [hikyuu_cpp/hikyuu/StockManager.h:30-100](), [hikyuu_cpp/hikyuu/Stock.h:43-180]()

---

## 2.1 Stock Management

The stock management system centers around the `StockManager` singleton, which coordinates security metadata, market information, sector classifications (`Block`), and query specifications (`KQuery`) [hikyuu_cpp/hikyuu/StockManager.h:30-100](). Individual securities are represented by `Stock` instances, which manage historical candlestick data via `KData` handles [hikyuu_cpp/hikyuu/Stock.h:43-180](), [hikyuu_cpp/hikyuu/KData.h:22-60]().

K-line data buffers support multiple storage implementations (private, shared, and zero-copy shared-memory views) along with automated ex-rights (price adjustment) handling [hikyuu_cpp/hikyuu/KData.cpp:50-80](), [hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:63-107]().

For comprehensive details, see [Stock Management](#2.1).

Sources: [hikyuu_cpp/hikyuu/StockManager.h:30-100](), [hikyuu_cpp/hikyuu/Stock.h:43-180](), [hikyuu_cpp/hikyuu/KData.cpp:50-80]()

---

## 2.2 Indicator System

Hikyuu features a high-performance technical indicator calculation engine built around the `Indicator` handle and `IndicatorImp` implementation hierarchy. The engine supports expression trees, buffer management, discard windows, incremental updates, cloning, and serialization. 

The catalog spans classic moving averages (MA, EMA, SMA), statistical tools, cross-sectional operators, limit-up filters, alignment utilities, TA-Lib wrappers, and plugin-provided extended indicators (`AGG_*` family).

For complete documentation, see [Indicator System](#2.2).

Sources: [hikyuu_cpp/hikyuu/StockManager.cpp:142-145]()

---

## 2.3 Data Types and Utilities

The framework defines robust foundational data types and utility structures to support cross-platform operations. This includes calendar and timestamp management via `Datetime` and `TimeDelta`, dynamic property containers via `Parameter`, null-value sentinels (`Null`), arithmetic helper functions, and spdlog-based logging wrappers.

For detailed specifications, see [Data Types and Utilities](#2.3).

Sources: [hikyuu_cpp/hikyuu/utilities/Parameter.h:1-50]()

---

## 2.4 Database Connectivity

Database connectivity is managed through a modular driver architecture supporting MySQL, SQLite, and ClickHouse backends. The system provides connection pooling (`DriverConnectPool`) for thread-safe concurrent access, automatic schema initialization, and database migration utilities.

For implementation details, see [Database Connectivity](#2.4).

Sources: [hikyuu_cpp/hikyuu/Stock.h:24-28](), [hikyuu_cpp/hikyuu/StockManager.cpp:147-175]()

---

## 2.5 Real-time Data Processing

Real-time market data ingestion and distribution are handled by the `SpotAgent`, dedicated spot servers, event schedulers, and shared-memory data servers (`ShmServerPluginInterface`). This architecture enables zero-copy inter-process communication between data feeders and trading strategies.

For architectural breakdowns, see [Real-time Data Processing](#2.5).

Sources: [hikyuu_cpp/hikyuu/StockManager.h:18-18](), [hikyuu_cpp/hikyuu/StockManager.cpp:32-33]()

---

## 2.6 Data Drivers and Import Pipeline

Data access is decoupled from business logic via `DataDriverFactory`, which manages BaseInfo, Block, and KData drivers across various formats (HDF5, MySQL, SQLite, TDX). Python-based import scripts ingest raw vendor files (such as TongDaXin data formats) into Hikyuu's native storage structures.

For driver architectures and import pipelines, see [Data Drivers and Import Pipeline](#2.6).

Sources: [hikyuu_cpp/hikyuu/StockManager.cpp:178-182](), [hikyuu_cpp/hikyuu/data_driver/DataDriverFactory.h:1-59]()

---

# Page: Stock Management

# Stock Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/Block.cpp](hikyuu_cpp/hikyuu/Block.cpp)
- [hikyuu_cpp/hikyuu/Block.h](hikyuu_cpp/hikyuu/Block.h)
- [hikyuu_cpp/hikyuu/HistoryFinanceInfo.cpp](hikyuu_cpp/hikyuu/HistoryFinanceInfo.cpp)
- [hikyuu_cpp/hikyuu/HistoryFinanceInfo.h](hikyuu_cpp/hikyuu/HistoryFinanceInfo.h)
- [hikyuu_cpp/hikyuu/KQuery.cpp](hikyuu_cpp/hikyuu/KQuery.cpp)
- [hikyuu_cpp/hikyuu/KQuery.h](hikyuu_cpp/hikyuu/KQuery.h)
- [hikyuu_cpp/hikyuu/MarketInfo.cpp](hikyuu_cpp/hikyuu/MarketInfo.cpp)
- [hikyuu_cpp/hikyuu/MarketInfo.h](hikyuu_cpp/hikyuu/MarketInfo.h)
- [hikyuu_cpp/hikyuu/Stock.cpp](hikyuu_cpp/hikyuu/Stock.cpp)
- [hikyuu_cpp/hikyuu/Stock.h](hikyuu_cpp/hikyuu/Stock.h)
- [hikyuu_cpp/hikyuu/StockManager.cpp](hikyuu_cpp/hikyuu/StockManager.cpp)
- [hikyuu_cpp/hikyuu/StockManager.h](hikyuu_cpp/hikyuu/StockManager.h)
- [hikyuu_cpp/hikyuu/StockTypeInfo.cpp](hikyuu_cpp/hikyuu/StockTypeInfo.cpp)
- [hikyuu_cpp/hikyuu/StockTypeInfo.h](hikyuu_cpp/hikyuu/StockTypeInfo.h)
- [hikyuu_cpp/hikyuu/StockWeight.h](hikyuu_cpp/hikyuu/StockWeight.h)
- [hikyuu_cpp/hikyuu/TimeLineRecord.cpp](hikyuu_cpp/hikyuu/TimeLineRecord.cpp)
- [hikyuu_cpp/hikyuu/TimeLineRecord.h](hikyuu_cpp/hikyuu/TimeLineRecord.h)
- [hikyuu_cpp/hikyuu/TransRecord.cpp](hikyuu_cpp/hikyuu/TransRecord.cpp)
- [hikyuu_cpp/hikyuu/TransRecord.h](hikyuu_cpp/hikyuu/TransRecord.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.cpp](hikyuu_cpp/hikyuu/hikyuu.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.h](hikyuu_cpp/hikyuu/hikyuu.h)
- [hikyuu_cpp/hikyuu/serialization/MarketInfo_serialization.h](hikyuu_cpp/hikyuu/serialization/MarketInfo_serialization.h)
- [hikyuu_cpp/hikyuu/serialization/StockTypeInfo_serialization.h](hikyuu_cpp/hikyuu/serialization/StockTypeInfo_serialization.h)
- [hikyuu_cpp/hikyuu/serialization/Stock_serialization.h](hikyuu_cpp/hikyuu/serialization/Stock_serialization.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Block.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Block.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp)
- [hikyuu_pywrap/_Block.cpp](hikyuu_pywrap/_Block.cpp)
- [hikyuu_pywrap/_Constant.cpp](hikyuu_pywrap/_Constant.cpp)
- [hikyuu_pywrap/_KQuery.cpp](hikyuu_pywrap/_KQuery.cpp)
- [hikyuu_pywrap/_Stock.cpp](hikyuu_pywrap/_Stock.cpp)
- [hikyuu_pywrap/_StockManager.cpp](hikyuu_pywrap/_StockManager.cpp)
- [test_data/stock.db](test_data/stock.db)

</details>



The Stock Management system forms the core data infrastructure of the Hikyuu quantitative trading framework, providing centralized access to security information, market data, and metadata across the entire system. It manages the lifecycle of `Stock` objects, sector definitions via `Block`, query formulation through `KQuery`, and data loading via pluggable drivers managed by the `StockManager` singleton.

For deep technical details regarding K-line handles, buffer implementations (private, shared, shm), and price adjustment (recovery) handling, see [KData and K-line Buffers](#2.1.1).

## Purpose and Architecture

The Stock Management system implements a centralized registry pattern where `StockManager` serves as the authoritative source for all security-related information. Data access is abstracted through driver interfaces, supporting multiple backends while providing consistent query patterns.

```mermaid
graph TB
    subgraph "StockManager Registry"
        SM["StockManager::instance()"]
        SD["m_stockDict"]
        MD["m_marketInfoDict"]
        TD["m_stockTypeInfo"]
        SM --> SD
        SM --> MD
        SM --> TD
    end
    
    subgraph "Core Entities"
        S["Stock"]
        B["Block"]
        Q["KQuery"]
        SD --> S
        SM --> B
    end
    
    subgraph "Drivers and Persistence"
        BID["BaseInfoDriver"]
        KDD["KDataDriver"]
        BKD["BlockDriver"]
        SM --> BID
        SM --> KDD
        SM --> BKD
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

**Stock Management Architecture Overview**

Sources: [hikyuu_cpp/hikyuu/StockManager.h:30-52](), [hikyuu_cpp/hikyuu/Stock.h:46-50](), [hikyuu_cpp/hikyuu/Block.cpp:25-41]()

## StockManager Singleton

The `StockManager` class manages security metadata, market rules, holidays, and data driver configurations. It is initialized at program startup via `hikyuu_init()` or directly through `StockManager::init()`.

### Initialization and Registry Management

The singleton instance is accessed via `StockManager::instance()` [hikyuu_cpp/hikyuu/StockManager.h:33](). During `init()`, the manager loads market information, stock type definitions, holidays, and security records using the configured `BaseInfoDriver` [hikyuu_cpp/hikyuu/StockManager.cpp:88-182]().

```mermaid
sequenceDiagram
    participant User as "User Code / Python API"
    participant SM as "StockManager"
    participant BID as "BaseInfoDriver"
    
    User->>SM: "init(baseInfoParam, blockParam, ...)"
    SM->>BID: "getAllMarketInfo()"
    BID-->>SM: "MarketInfo records"
    SM->>BID: "getAllStockTypeInfo()"
    BID-->>SM: "StockTypeInfo records"
    SM->>BID: "getAllStockInfo()"
    BID-->>SM: "StockInfo records"
    SM->>SM: "Populate m_stockDict"
```

**StockManager Initialization Sequence**

Sources: [hikyuu_cpp/hikyuu/StockManager.h:39-52](), [hikyuu_cpp/hikyuu/StockManager.cpp:88-182]()

Sources: [hikyuu_cpp/hikyuu/StockManager.h:30-115](), [hikyuu_cpp/hikyuu/StockManager.cpp:88-182]()

## Stock and Block Entities

### Stock Object

The `Stock` class represents an individual security (e.g., equities, indices, ETFs, or crypto) [hikyuu_cpp/hikyuu/Stock.h:46](). It holds a shared pointer `m_data` (`Stock::Data`) to minimize memory overhead while exposing market metadata such as `market()`, `code()`, `name()`, `type()`, `tick()`, and `precision()` [hikyuu_cpp/hikyuu/Stock.h:89-135]().

### Block Object

The `Block` class groups collections of `Stock` objects into categories such as industry sectors, custom watchlists, or index constituent lists [hikyuu_cpp/hikyuu/Block.cpp:25-41](). Blocks support dictionary lookup, filtering, and strong hashing (`strongHash()`) for change detection [hikyuu_cpp/hikyuu/Block.cpp:79-120,186-212]().

Sources: [hikyuu_cpp/hikyuu/Stock.h:46-135](), [hikyuu_cpp/hikyuu/Block.cpp:25-65]()

## KQuery and Query Specification

`KQuery` defines query conditions for retrieving K-line candlestick data, tick records, or time-line data from a `Stock` [hikyuu_cpp/hikyuu/KQuery.h:20-27]().

### Query Modes and Parameters

Queries can be executed either by numerical index range (`KQuery::INDEX`) or by date range (`KQuery::DATE`) over a specific K-line type (`KQuery::KType`, such as `DAY`, `MIN`, `MIN5`) with a designated price adjustment type (`KQuery::RecoverType`, such as `FORWARD`, `BACKWARD`, or `NO_RECOVER`) [hikyuu_cpp/hikyuu/KQuery.h:23-89]().

Sources: [hikyuu_cpp/hikyuu/KQuery.h:20-116](), [hikyuu_cpp/hikyuu/KQuery.cpp:15-37]()

## KData and K-line Buffers (Overview)

`Stock` objects provide methods like `getKData(query)` to retrieve candlestick series encapsulated in a `KData` handle [hikyuu_cpp/hikyuu/Stock.h:350-380](). Buffers are managed per K-type with multi-threaded synchronization (`shared_mutex`) and support lazy loading and preload limits configured via `StockManager` parameters.

For comprehensive details on `KData` handles, buffer memory implementations (`KDataImp`, shared buffers, shared-memory shm support), and ex-rights/dividend adjustment algorithms, see [KData and K-line Buffers](#2.1.1).

Sources: [hikyuu_cpp/hikyuu/Stock.h:425-458](), [hikyuu_cpp/hikyuu/KData.h:30-60]()

---

# Page: KData and K-line Buffers

# KData and K-line Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/KData.cpp](hikyuu_cpp/hikyuu/KData.cpp)
- [hikyuu_cpp/hikyuu/KData.h](hikyuu_cpp/hikyuu/KData.h)
- [hikyuu_cpp/hikyuu/KDataImp.cpp](hikyuu_cpp/hikyuu/KDataImp.cpp)
- [hikyuu_cpp/hikyuu/KDataImp.h](hikyuu_cpp/hikyuu/KDataImp.h)
- [hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp](hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp)
- [hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h](hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h)
- [hikyuu_cpp/hikyuu/KDataSharedBufferImp.cpp](hikyuu_cpp/hikyuu/KDataSharedBufferImp.cpp)
- [hikyuu_cpp/hikyuu/KDataSharedBufferImp.h](hikyuu_cpp/hikyuu/KDataSharedBufferImp.h)
- [hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp](hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp)
- [hikyuu_cpp/hikyuu/indicator/crt/RECOVER.h](hikyuu_cpp/hikyuu/indicator/crt/RECOVER.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp](hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IRecover.h](hikyuu_cpp/hikyuu/indicator/imp/IRecover.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KData.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KData.cpp)
- [hikyuu_pywrap/_KData.cpp](hikyuu_pywrap/_KData.cpp)

</details>



## Purpose and Scope
This document details the architecture and implementation of `KData` and its underlying buffer implementations (`KDataImp`) within the Hikyuu quantitative trading framework. It covers the `KData` handle interface, polymorphism through `KDataImp` subclasses (`KDataPrivatedBufferImp`, `KDataSharedBufferImp`, and `KDataShmBufferImp`), price adjustment (recovery) handling, and Python bindings.

Sources: `[hikyuu_cpp/hikyuu/KData.h:18-28]()`, `[hikyuu_cpp/hikyuu/KDataImp.h:15-19]()`

---

## 1. `KData` Handle and Interface

`KData` acts as a lightweight handle class representing a sequence of K-line (candlestick) records (`KRecord`) associated with a specific `Stock` and `KQuery` condition. It delegates all storage and query logic to an underlying polymorphic implementation pointer (`KDataImpPtr`).

### Key Handle Responsibilities
- **Lifecycle & Construction**: Constructed via `Stock::getKData()` or directly from a `Stock` and `KQuery`. If a stock has preloaded data for the queried type without buffer caching, it automatically triggers loading `[hikyuu_cpp/hikyuu/KData.cpp:50-80]`.
- **Lightweight Equality (`operator==`)**: Implements an $O(1)$ heuristic comparison that checks object identity, stock matching, query matching, size, and a comparison of the tail record (`back()`) to help downstream caches decide whether to recompute `[hikyuu_cpp/hikyuu/KData.h:41-58]`, `[hikyuu_cpp/hikyuu/KData.cpp:82-96]`.
- **Sub-slicing**: Supports slicing via `getKData()` (by date or query) and `getSubKData()` (by index position) `[hikyuu_cpp/hikyuu/KData.cpp:122-185]`.
- **Python Bindings**: Exposed to Python via pybind11 in `_KData.cpp`, offering properties like `.start_pos`, `.end_pos`, `.close`, `.open`, and sequence methods `[hikyuu_pywrap/_KData.cpp:20-179]()`.

Sources: `[hikyuu_cpp/hikyuu/KData.h:22-137]()`, `[hikyuu_cpp/hikyuu/KData.cpp:46-185]()`, `[hikyuu_pywrap/_KData.cpp:20-179]()`

---

## 2. `KDataImp` Polymorphic Architecture and Buffer Types

The engine separates the client-facing handle (`KData`) from the data storage layer via the abstract base class `KDataImp` `[hikyuu_cpp/hikyuu/KDataImp.h:15-74]`. Three concrete implementations handle different memory ownership and caching scopes.

```mermaid
classDiagram
    direction TB
    class KData {
        +KDataImpPtr m_imp
        +size_t size() const
        +KRecord getKRecord(size_t pos) const
    }
    class KDataImp {
        <<abstract>>
        #KQuery m_query
        #Stock m_stock
        +virtual size_t size() const = 0
        +virtual const KRecord& getKRecord(size_t pos) const = 0
        +virtual KDataImpPtr getOtherFromSelf(const KQuery&) const
    }
    class KDataPrivatedBufferImp {
        -KRecordList m_buffer
        -size_t m_start
        -size_t m_end
        +virtual size_t size() const override
        +virtual void _recover()
    }
    class KDataSharedBufferImp {
        -size_t m_start
        -size_t m_end
        -std::shared_ptr<KRecordList> m_buf
        +virtual const KRecord& getKRecord(size_t pos) const override
    }
    class KDataShmBufferImp {
        -size_t m_start
        -size_t m_end
        -const KRecord* m_data
        -boost::interprocess::offset_ptr m_pin
        +static KDataImpPtr create(const Stock&, const KQuery&)
    }

    KData --> KDataImp : "m_imp"
    KDataImp <|-- KDataPrivatedBufferImp : "inherits"
    KDataImp <|-- KDataSharedBufferImp : "inherits"
    KDataImp <|-- KDataShmBufferImp : "inherits"
```
*Figure 1: Polymorphic relationship bridging `KData` handle to `KDataImp` buffer implementations.*

Sources: `[hikyuu_cpp/hikyuu/KData.h:176-176]()`, `[hikyuu_cpp/hikyuu/KDataImp.h:15-74]`, `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h:15-80]`, `[hikyuu_cpp/hikyuu/KDataSharedBufferImp.h:19-75]`, `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:16-100]`

### Implementation Strategies

1. **`KDataPrivatedBufferImp` (Private Adjusted Buffer)**
   - Manages an owned `KRecordList` (`m_buffer`) copy `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.h:76]`.
   - Executes price adjustment (recovery) algorithms directly on its local buffer when `recoverType != NO_RECOVER` `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:16-18]`, `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:63-107]`.
   - Computes stock index ranges lazily using `std::once_flag` (`m_pos_once`) `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:36-57]`.

2. **`KDataSharedBufferImp` (Shared Preloaded Cache View)**
   - Used when `query.recoverType() == KQuery::NO_RECOVER` and the `Stock` has preloaded buffer data `[hikyuu_cpp/hikyuu/KData.cpp:61-66]`.
   - Pins a `std::shared_ptr<KRecordList>` (`m_buf`) snapshot from the stock cache, offering zero-copy read access by indexing directly into the shared offset `[hikyuu_cpp/hikyuu/KDataSharedBufferImp.h:47-59]`, `[hikyuu_cpp/hikyuu/KDataSharedBufferImp.h:74]`.

3. **`KDataShmBufferImp` (Shared Memory IPC Zero-Copy View)**
   - Utilized in client/server IPC modes (`StockManager::instance().isIpcClientMode()`) for raw queries (`NO_RECOVER`) `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:27-32]`.
   - Maps zero-copy views (`KRecordView`) directly from shared memory segments via `KDataDriver::getConnect()->tryGetKRecordView()` `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:92-98]`.
   - Falls back to `KDataPrivatedBufferImp` if the shared memory segment does not cover the requested range or reverse scaling is required `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:92-100]`, `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:114-119]`.

Sources: `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:16-107]`, `[hikyuu_cpp/hikyuu/KDataSharedBufferImp.h:19-75]`, `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:27-119]`

---

## 3. Price Recovery (Adjustment) Handling

Price adjustment is implemented primarily inside `KDataPrivatedBufferImp::_recover()` and through the `IRecover` indicator calculation engine `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:63-107]`, `[hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp:49-97]`.

```mermaid
flowchart TD
    Start["KDataPrivatedBufferImp::_recover"] --> CheckType{"recoverType == NO_RECOVER?"}
    CheckType -- Yes --> Skip["Return Raw Data"]
    CheckType -- No --> CheckExtra{"Is Extra KType? (e.g. DAY3)"}
    CheckExtra -- Yes --> Skip
    CheckExtra -- No --> CheckPeriod{"Period > Daily? (WEEK/MONTH)"}
    CheckPeriod -- Yes --> UpDay["Call _recoverForUpDay()"]
    CheckPeriod -- No --> SwitchType{"Switch recoverType"}
    
    SwitchType -- FORWARD --> Fwd["_recoverForward()"]
    SwitchType -- BACKWARD --> Bwd["_recoverBackward()"]
    SwitchType -- EQUAL_FORWARD --> EQF["_recoverEqualForward()"]
    SwitchType -- EQUAL_BACKWARD --> EQB["_recoverEqualBackward()"]
```
*Figure 2: Recovery execution dispatcher in `KDataPrivatedBufferImp::_recover()`.*

### Supported Recovery Types
- **`FORWARD`**: Forward adjustment anchoring prices post-ex-rights `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:187-190]`.
- **`BACKWARD`**: Backward adjustment anchoring prices at the initial baseline.
- **`EQUAL_FORWARD` / `EQUAL_BACKWARD`**: Equal-ratio adjustments using cached factor tables from `Stock`.
- **`_recoverForUpDay()`**: Aggregates and adjusts higher-period bars (WEEK, MONTH, QUARTER, YEAR) by synthesizing underlying daily bars with phase start rules (`Datetime::startOfWeek`, `Datetime::startOfMonth`, etc.) `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:109-185]`.
- **`IRecover` Indicator**: Integrates recovery into the indicator expression tree via wrapper functions like `RECOVER_FORWARD()` and `RECOVER_BACKWARD()` `[hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp:49-133]`.

Sources: `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:63-185]`, `[hikyuu_cpp/hikyuu/indicator/imp/IRecover.cpp:49-133]`

---

## 4. Performance Optimizations & Concurrency

- **Connection Pool Reuse in IPC Mode**: `KDataShmBufferImp::create()` retrieves a driver connection once to fetch both index ranges and the `KRecordView`, cutting mutex lock contention in half during high-concurrency cross-sectional calculations (e.g., Multi-Factor analysis) `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:37-44]`.
- **Lazy Position Resolution**: Position lookups (`startPos()`, `endPos()`, `lastPos()`) in `KDataPrivatedBufferImp` use `std::call_once` and `_getPosInStock()` to defer stock index binary searches until explicitly needed `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:36-57]`.

Sources: `[hikyuu_cpp/hikyuu/KDataShmBufferImp.cpp:37-44]`, `[hikyuu_cpp/hikyuu/KDataPrivatedBufferImp.cpp:36-57]`

---

# Page: Indicator System

# Indicator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/en/indicator/ind_class.rst](docs/en/indicator/ind_class.rst)
- [docs/en/indicator/index.rst](docs/en/indicator/index.rst)
- [docs/en/indicator/indicator.rst](docs/en/indicator/indicator.rst)
- [docs/en/indicator/overview.rst](docs/en/indicator/overview.rst)
- [docs/en/indicator/pyfunc.rst](docs/en/indicator/pyfunc.rst)
- [docs/zh/indicator/ind_class.rst](docs/zh/indicator/ind_class.rst)
- [docs/zh/indicator/index.rst](docs/zh/indicator/index.rst)
- [docs/zh/indicator/indicator.rst](docs/zh/indicator/indicator.rst)
- [docs/zh/indicator/overview.rst](docs/zh/indicator/overview.rst)
- [docs/zh/indicator/pyfunc.rst](docs/zh/indicator/pyfunc.rst)
- [hikyuu/indicator/__init__.py](hikyuu/indicator/__init__.py)
- [hikyuu/indicator/indicator.py](hikyuu/indicator/indicator.py)
- [hikyuu/indicator/pyind.py](hikyuu/indicator/pyind.py)
- [hikyuu_cpp/hikyuu/indicator/Indicator.cpp](hikyuu_cpp/hikyuu/indicator/Indicator.cpp)
- [hikyuu_cpp/hikyuu/indicator/Indicator.h](hikyuu_cpp/hikyuu/indicator/Indicator.h)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp](hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h](hikyuu_cpp/hikyuu/indicator/IndicatorImp.h)
- [hikyuu_cpp/hikyuu/indicator/build_in.cpp](hikyuu_cpp/hikyuu/indicator/build_in.cpp)
- [hikyuu_cpp/hikyuu/indicator/build_in.h](hikyuu_cpp/hikyuu/indicator/build_in.h)
- [hikyuu_cpp/hikyuu/indicator/crt/INSUM.h](hikyuu_cpp/hikyuu/indicator/crt/INSUM.h)
- [hikyuu_cpp/hikyuu/indicator/crt/TS_IC.h](hikyuu_cpp/hikyuu/indicator/crt/TS_IC.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IInSum.cpp](hikyuu_cpp/hikyuu/indicator/imp/IInSum.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ITsIc.cpp](hikyuu_cpp/hikyuu/indicator/imp/ITsIc.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ITsIc.h](hikyuu_cpp/hikyuu/indicator/imp/ITsIc.h)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_INSUM.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_INSUM.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp)
- [hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_components.cpp](hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_components.cpp)
- [hikyuu_pywrap/indicator/_Indicator.cpp](hikyuu_pywrap/indicator/_Indicator.cpp)
- [hikyuu_pywrap/indicator/_IndicatorImp.cpp](hikyuu_pywrap/indicator/_IndicatorImp.cpp)
- [hikyuu_pywrap/indicator/_build_in.cpp](hikyuu_pywrap/indicator/_build_in.cpp)

</details>



The Indicator System is Hikyuu's comprehensive technical analysis calculation engine. It provides high-performance computation, composition, and lifecycle management for financial indicators, supporting over 100 built-in technical indicators, custom algebraic/logical expressions, dynamic parameters, and external library integrations.

For information about the underlying market data feeding the indicators, see [Stock Management](#2.1). For strategy development utilizing indicators, see [System Components](#3.4).

---

## 1. Core Architecture Overview

The indicator system is structured around a two-layer idiom separating the user-facing handle (`Indicator`) from the polymorphic implementation hierarchy (`IndicatorImp`). This design safely manages shared buffer resources, arithmetic overloading, and dynamic execution trees.

```mermaid
graph TB
    Indicator["Indicator<br/>(User Handle)"]
    IndicatorImp["IndicatorImp<br/>(Base Implementation)"]
    IndicatorImpPtr["shared_ptr&lt;IndicatorImp&gt;"]
    
    subgraph "Expression Tree & Buffers"
        Left["m_left"]
        Right["m_right"]
        Three["m_three"]
        Buffer["m_pBuffer[MAX_RESULT_NUM]<br/>Raw Result Buffers"]
    end
    
    Indicator --> IndicatorImpPtr
    IndicatorImpPtr --> IndicatorImp
    IndicatorImp --> Left
    IndicatorImp --> Right
    IndicatorImp --> Three
    IndicatorImp --> Buffer
```
Sources: [hikyuu_cpp/hikyuu/indicator/Indicator.h:40-55](), [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:101-136]()

---

## 2. Sub-System Components

The indicator subsystem is organized into three core areas detailed in the child pages below:

### 2.2.1 Indicator Engine Internals
The internal mechanics of the calculation engine govern how indicator nodes form expression trees, manage multi-result raw buffers (`MAX_RESULT_NUM = 6`), handle warm-up discards, execute incremental updates, and support deep cloning and serialization.
- For complete details, see [Indicator Engine Internals](#2.2.1).
Sources: [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:28-100](), [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp:34-60]()

### 2.2.2 Built-in Indicator Catalog
Hikyuu provides a vast catalog of built-in technical indicators covering moving averages (MA, EMA, WMA, SMA, AMA), statistical aggregations, cross-sectional rankings, limit-up/down checks, and market alignment functions via dedicated creation factory headers (`crt/`).
- For complete details, see [Built-in Indicator Catalog](#2.2.2).
Sources: [hikyuu_cpp/hikyuu/indicator/build_in.h:1-153](), [hikyuu_pywrap/indicator/_build_in.cpp:88-150]()

### 2.2.3 TA-Lib and Extended Indicators
Integration wrappers expose TA-Lib technical functions natively within Hikyuu's indicator ecosystem. Additionally, plugin-provided extended indicator families (such as the `AGG_*` group) enrich cross-sectional and multi-factor analytical workflows.
- For complete details, see [TA-Lib and Extended Indicators](#2.2.3).
Sources: [docs/zh/indicator/indicator.rst:225-236](), [docs/en/indicator/indicator.rst:225-236]()

---

# Page: Indicator Engine Internals

# Indicator Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/others.rst](docs/en/others.rst)
- [docs/en/trade_manage/OrderBroker.rst](docs/en/trade_manage/OrderBroker.rst)
- [docs/zh/others.rst](docs/zh/others.rst)
- [hikyuu/indicator/__init__.py](hikyuu/indicator/__init__.py)
- [hikyuu/indicator/indicator.py](hikyuu/indicator/indicator.py)
- [hikyuu/indicator/pyind.py](hikyuu/indicator/pyind.py)
- [hikyuu_cpp/hikyuu/indicator/Indicator.cpp](hikyuu_cpp/hikyuu/indicator/Indicator.cpp)
- [hikyuu_cpp/hikyuu/indicator/Indicator.h](hikyuu_cpp/hikyuu/indicator/Indicator.h)
- [hikyuu_cpp/hikyuu/indicator/Indicator2InImp.cpp](hikyuu_cpp/hikyuu/indicator/Indicator2InImp.cpp)
- [hikyuu_cpp/hikyuu/indicator/Indicator2InImp.h](hikyuu_cpp/hikyuu/indicator/Indicator2InImp.h)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp](hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h](hikyuu_cpp/hikyuu/indicator/IndicatorImp.h)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.cpp](hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.cpp)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h](hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h)
- [hikyuu_cpp/hikyuu/indicator/crt/CONTEXT.h](hikyuu_cpp/hikyuu/indicator/crt/CONTEXT.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IContext.cpp](hikyuu_cpp/hikyuu/indicator/imp/IContext.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IContext.h](hikyuu_cpp/hikyuu/indicator/imp/IContext.h)
- [hikyuu_cpp/hikyuu/indicator/utils.cpp](hikyuu_cpp/hikyuu/indicator/utils.cpp)
- [hikyuu_cpp/hikyuu/indicator/utils.h](hikyuu_cpp/hikyuu/indicator/utils.h)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_CONTEXT.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_CONTEXT.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_IndicatorImpBuffer.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_IndicatorImpBuffer.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_utils.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_utils.cpp)
- [hikyuu_pywrap/indicator/_IndParam.cpp](hikyuu_pywrap/indicator/_IndParam.cpp)
- [hikyuu_pywrap/indicator/_Indicator.cpp](hikyuu_pywrap/indicator/_Indicator.cpp)
- [hikyuu_pywrap/indicator/_IndicatorImp.cpp](hikyuu_pywrap/indicator/_IndicatorImp.cpp)
- [hikyuu_pywrap/indicator/indicator_main.cpp](hikyuu_pywrap/indicator/indicator_main.cpp)

</details>



## Purpose and Scope

This document details the internal architecture, memory layout, execution semantics, incremental calculation pipelines, cloning, and serialization mechanisms of Hikyuu's technical indicator engine. The engine centers around the handle-body idiom split between `Indicator` and `IndicatorImp`, designed for high-performance vectorized time-series expression tree evaluations in C++ with transparent Python bindings.

Sources: `hikyuu_cpp/hikyuu/indicator/Indicator.h` [40-206](), `hikyuu_cpp/hikyuu/indicator/IndicatorImp.h` [69-173]()

---

## 1. Expression Tree Architecture and Operator Overloading

The indicator engine uses the handle-body design pattern. The lightweight `Indicator` class acts as a public smart handle holding a shared pointer to an underlying polymorphic implementation class, `IndicatorImp`. Composite expressions (e.g., `MA(CLOSE(), 5) + EMA(CLOSE(), 10)`) construct an expression tree of `IndicatorImp` nodes connected via left (`m_left`), right (`m_right`), and ternary (`m_three`) child pointers.

```mermaid
graph TD
    subgraph "Handle Space"
    A["Indicator"] --> B["IndicatorImpPtr"]
    end
    subgraph "Code Entity Space"
    B --> C["IndicatorImp"]
    C --> D["IContext"]
    C --> E["Indicator2InImp"]
    C --> F["PyIndicatorImp"]
    C --> G["m_left : IndicatorImpPtr"]
    C --> H["m_right : IndicatorImpPtr"]
    end
```
Sources: `hikyuu_cpp/hikyuu/indicator/Indicator.h` [40-52](), `hikyuu_cpp/hikyuu/indicator/IndicatorImp.h` [101-126]()

Arithmetic and comparison operators (`+`, `-`, `*`, `/`, `%`, `==`, `!=`, `>`, `<`, `>=`, `<=`, `&&`, `||`) are overloaded as free functions that assemble nodes into an expression tree and trigger immediate evaluation via `calculate()` [hikyuu_cpp/hikyuu/indicator/Indicator.cpp:143-194](). Node types are categorized by `OPType` [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:107-126]():

| OPType | Description |
| :--- | :--- |
| `LEAF` | Terminal node (e.g., raw price data, constant values) |
| `OP` | Unary/chained function wrapper |
| `ADD`, `SUB`, `MUL`, `DIV`, `MOD` | Arithmetic operators |
| `EQ`, `GT`, `LT`, `NE`, `GE`, `LE` | Comparison operators |
| `AND`, `OR` | Logical operators |
| `WEAVE` | Multi-indicator combination operator |
| `OP_IF` | Conditional branch operator |

Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.h` [107-126](), `hikyuu_cpp/hikyuu/indicator/Indicator.cpp` [143-194]()

---

## 2. Buffer Management and Raw Memory Layout

Each `IndicatorImp` instance manages up to `MAX_RESULT_NUM` (defined as 6) raw output result sets through the `m_pBuffer` array [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:28](). Each entry points to an `IndicatorImpBuffer` (`buffer_t`) containing contiguous memory blocks of `value_t` (either `double` or `float` depending on compile-time configuration).

Because `IndicatorImp` owns raw result buffers via `m_pBuffer`, implicit copies are strictly deleted to prevent double-free corruption; all duplications must pass through explicit `clone()` or `_clone()` overrides [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:143-146]().

```mermaid
graph TD
    subgraph "Memory Layout Space"
    I["IndicatorImp"] --> B0["m_pBuffer[0] : buffer_t*"]
    I --> B1["m_pBuffer[1] : buffer_t*"]
    B0 --> D0["Contiguous Memory: [v0, v1, v2, ..., vN]"]
    B1 --> D1["Contiguous Memory: [v0, v1, v2, ..., vN]"]
    end
```
Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.h` [28-30](), [143-146](), [184-196]()

---

## 3. Discard Semantics and Warm-up Periods

The engine tracks an explicit invalid prefix count via `m_discard` (`discard()`) [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:154-158](). Rules governing discard calculations include:
1. **Explicit Declaration**: Subclasses declare their invalid prefix via `setDiscard()` [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:72-76](); the framework never auto-derives discard bounds by scanning output values during full calculations.
2. **Window-based Formulas**: Formulas requiring full windows (e.g., `MA`, `SUM`, `STD`, `HHV`) set discard to `window - 1`.
3. **Recursive Formulas**: Seeded formulas (e.g., `EMA`, `SMA`, `MACD`) declare warm-up requirements according to their seeding rules rather than simple sliding windows [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:77-80]().
4. **NaN Propagation & Null States**: Undefined financial states yield `Null<value_t>()` (NaN), which propagates intentionally through calculations [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:81-85](). Window aggregates ignore non-finite entries in denominators while preserving position alignment.

Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.h` [72-100]()

---

## 4. Incremental Calculation Pipeline

To avoid recomputing entire historical series when new K-line data arrives, indicators support incremental updates if `supportIncrementCalculate()` returns `true` [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp:229-231]().

```mermaid
graph TD
    subgraph "Incremental Calculation Pipeline"
    Start["Indicator::extend() / New KData"] --> Check["IndicatorImp::can_inner_calculate()"]
    Check -->|Valid Context Extension| Inc["_increment_calculate(ind, start_pos)"]
    Check -->|Params Changed / Full Reset| Full["_calculate(ind)"]
    Inc --> End["Updated Buffer Output"]
    Full --> End
    end
```
Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp` [233-243](), `hikyuu_cpp/hikyuu/indicator/Indicator.cpp` [51-68]()

Process-global incremental calculation behavior can be controlled via the static switch `enable_increment_calculate`, which defaults to `true` [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp:36](). Subclasses implementing incremental updates override `min_increment_start()` and `_increment_calculate()` [hikyuu_cpp/hikyuu/pywrap/_IndicatorImp.cpp:42-53]().

Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp` [36-37](), `hikyuu_cpp/hikyuu/pywrap/_IndicatorImp.cpp` [42-53]()

---

## 5. Cloning, Serialization, and Python Interoperability

### Cloning
Every concrete indicator implementation overrides `_clone()` to perform a deep copy of its parameters, dynamic indicator parameters (`m_ind_params`), and internal state references [hikyuu_cpp/hikyuu/indicator/imp/IContext.cpp:36-40]().

### Serialization
Indicator implementations integrate with Boost Serialization via `BOOST_CLASS_EXPORT` macros (e.g., `BOOST_CLASS_EXPORT(hku::IndicatorImp)`) [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp:31-32](), enabling full expression tree serialization to XML/binary archives [hikyuu_cpp/unit_test/hikyuu/indicator/test_CONTEXT.cpp:178-201]().

### Python Integration
Python bindings use `pybind11` alongside a trampoline class `PyIndicatorImp` to allow custom indicators written in Python to override `_calculate()`, `_dyn_run_one_step()`, and incremental hooks [hikyuu_cpp/hikyuu/pywrap/_IndicatorImp.cpp:14-54](). GIL-releasing wrappers are utilized in batch operations like `batch_calculate_inds` to ensure multi-threaded scaling [hikyuu_cpp/hikyuu/pywrap/indicator_main.cpp:32-55]().

Sources: `hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp` [30-32](), `hikyuu_cpp/hikyuu/indicator/imp/IContext.cpp` [36-40](), `hikyuu_cpp/hikyuu/pywrap/_IndicatorImp.cpp` [14-54](), `hikyuu_cpp/hikyuu/pywrap/indicator_main.cpp` [32-55]()

---

# Page: Built-in Indicator Catalog

# Built-in Indicator Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/indicator/crt/ATR.h](hikyuu_cpp/hikyuu/indicator/crt/ATR.h)
- [hikyuu_cpp/hikyuu/indicator/crt/BACKSET.h](hikyuu_cpp/hikyuu/indicator/crt/BACKSET.h)
- [hikyuu_cpp/hikyuu/indicator/crt/BARSLASTCOUNT.h](hikyuu_cpp/hikyuu/indicator/crt/BARSLASTCOUNT.h)
- [hikyuu_cpp/hikyuu/indicator/crt/BARSLASTS.h](hikyuu_cpp/hikyuu/indicator/crt/BARSLASTS.h)
- [hikyuu_cpp/hikyuu/indicator/crt/BETA.h](hikyuu_cpp/hikyuu/indicator/crt/BETA.h)
- [hikyuu_cpp/hikyuu/indicator/crt/BLOCKSETNUM.h](hikyuu_cpp/hikyuu/indicator/crt/BLOCKSETNUM.h)
- [hikyuu_cpp/hikyuu/indicator/crt/CORR.h](hikyuu_cpp/hikyuu/indicator/crt/CORR.h)
- [hikyuu_cpp/hikyuu/indicator/crt/EVERY.h](hikyuu_cpp/hikyuu/indicator/crt/EVERY.h)
- [hikyuu_cpp/hikyuu/indicator/crt/EXIST.h](hikyuu_cpp/hikyuu/indicator/crt/EXIST.h)
- [hikyuu_cpp/hikyuu/indicator/crt/FILTER.h](hikyuu_cpp/hikyuu/indicator/crt/FILTER.h)
- [hikyuu_cpp/hikyuu/indicator/crt/HHV.h](hikyuu_cpp/hikyuu/indicator/crt/HHV.h)
- [hikyuu_cpp/hikyuu/indicator/crt/HHVBARS.h](hikyuu_cpp/hikyuu/indicator/crt/HHVBARS.h)
- [hikyuu_cpp/hikyuu/indicator/crt/LASTVALUE.h](hikyuu_cpp/hikyuu/indicator/crt/LASTVALUE.h)
- [hikyuu_cpp/hikyuu/indicator/crt/LLV.h](hikyuu_cpp/hikyuu/indicator/crt/LLV.h)
- [hikyuu_cpp/hikyuu/indicator/crt/LLVBARS.h](hikyuu_cpp/hikyuu/indicator/crt/LLVBARS.h)
- [hikyuu_cpp/hikyuu/indicator/crt/MA.h](hikyuu_cpp/hikyuu/indicator/crt/MA.h)
- [hikyuu_cpp/hikyuu/indicator/crt/REPLACE.h](hikyuu_cpp/hikyuu/indicator/crt/REPLACE.h)
- [hikyuu_cpp/hikyuu/indicator/crt/SPEARMAN.h](hikyuu_cpp/hikyuu/indicator/crt/SPEARMAN.h)
- [hikyuu_cpp/hikyuu/indicator/crt/STDP.h](hikyuu_cpp/hikyuu/indicator/crt/STDP.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IAtr.cpp](hikyuu_cpp/hikyuu/indicator/imp/IAtr.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IAtr.h](hikyuu_cpp/hikyuu/indicator/imp/IAtr.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IBackset.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBackset.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBackset.h](hikyuu_cpp/hikyuu/indicator/imp/IBackset.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IBarsLast.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBarsLast.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBarsLastCount.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBarsLastCount.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBarsLastCount.h](hikyuu_cpp/hikyuu/indicator/imp/IBarsLastCount.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.h](hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IBeta.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBeta.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBlockSetNum.cpp](hikyuu_cpp/hikyuu/indicator/imp/IBlockSetNum.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IBlockSetNum.h](hikyuu_cpp/hikyuu/indicator/imp/IBlockSetNum.h)
- [hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp](hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ICorr.h](hikyuu_cpp/hikyuu/indicator/imp/ICorr.h)
- [hikyuu_cpp/hikyuu/indicator/imp/ICount.cpp](hikyuu_cpp/hikyuu/indicator/imp/ICount.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ICov.cpp](hikyuu_cpp/hikyuu/indicator/imp/ICov.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IDiff.cpp](hikyuu_cpp/hikyuu/indicator/imp/IDiff.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IDiff.h](hikyuu_cpp/hikyuu/indicator/imp/IDiff.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IEvery.cpp](hikyuu_cpp/hikyuu/indicator/imp/IEvery.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IEvery.h](hikyuu_cpp/hikyuu/indicator/imp/IEvery.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IExist.cpp](hikyuu_cpp/hikyuu/indicator/imp/IExist.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IExist.h](hikyuu_cpp/hikyuu/indicator/imp/IExist.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IFilter.cpp](hikyuu_cpp/hikyuu/indicator/imp/IFilter.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IFilter.h](hikyuu_cpp/hikyuu/indicator/imp/IFilter.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IHhvbars.cpp](hikyuu_cpp/hikyuu/indicator/imp/IHhvbars.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IHhvbars.h](hikyuu_cpp/hikyuu/indicator/imp/IHhvbars.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp](hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IHighLine.h](hikyuu_cpp/hikyuu/indicator/imp/IHighLine.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IKurtosis.cpp](hikyuu_cpp/hikyuu/indicator/imp/IKurtosis.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ILastValue.cpp](hikyuu_cpp/hikyuu/indicator/imp/ILastValue.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ILastValue.h](hikyuu_cpp/hikyuu/indicator/imp/ILastValue.h)
- [hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp](hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ILowLine.h](hikyuu_cpp/hikyuu/indicator/imp/ILowLine.h)
- [hikyuu_cpp/hikyuu/indicator/imp/ILowLineBars.cpp](hikyuu_cpp/hikyuu/indicator/imp/ILowLineBars.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ILowLineBars.h](hikyuu_cpp/hikyuu/indicator/imp/ILowLineBars.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp](hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IMa.h](hikyuu_cpp/hikyuu/indicator/imp/IMa.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IRef.cpp](hikyuu_cpp/hikyuu/indicator/imp/IRef.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IRef.h](hikyuu_cpp/hikyuu/indicator/imp/IRef.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IReplace.cpp](hikyuu_cpp/hikyuu/indicator/imp/IReplace.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IReplace.h](hikyuu_cpp/hikyuu/indicator/imp/IReplace.h)
- [hikyuu_cpp/hikyuu/indicator/imp/ISkewness.cpp](hikyuu_cpp/hikyuu/indicator/imp/ISkewness.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp](hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/ISpearman.h](hikyuu_cpp/hikyuu/indicator/imp/ISpearman.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp](hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IStdev.h](hikyuu_cpp/hikyuu/indicator/imp/IStdev.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IStdp.cpp](hikyuu_cpp/hikyuu/indicator/imp/IStdp.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IStdp.h](hikyuu_cpp/hikyuu/indicator/imp/IStdp.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IVar.cpp](hikyuu_cpp/hikyuu/indicator/imp/IVar.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IVarp.cpp](hikyuu_cpp/hikyuu/indicator/imp/IVarp.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IWma.cpp](hikyuu_cpp/hikyuu/indicator/imp/IWma.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IWma.h](hikyuu_cpp/hikyuu/indicator/imp/IWma.h)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_ATR.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_ATR.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BACKSET.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BACKSET.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLAST.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLAST.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLASTCOUNT.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLASTCOUNT.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLASTS.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BARSLASTS.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BETA.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BETA.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_BLOCKSETNUM.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_BLOCKSETNUM.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_CORR.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_CORR.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_COUNT.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_COUNT.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_DIFF.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_DIFF.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_EVERY.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_EVERY.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_EXIST.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_EXIST.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_FILTER.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_FILTER.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_HHV.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_HHV.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_HHVBARS.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_HHVBARS.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_KURT.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_KURT.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_LASTVALUE.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_LASTVALUE.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_LLV.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_LLV.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_LLVBARS.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_LLVBARS.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_MA.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_MA.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_RECOVER.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_RECOVER.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_REF.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_REF.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_REPLACE.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_REPLACE.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_SKEW.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_SKEW.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_SPEARMAN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_SPEARMAN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_STDEV.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_STDEV.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_STDP.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_STDP.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_VAR.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_VAR.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_VARP.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_VARP.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_WMA.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_WMA.cpp)
- [hikyuu_cpp/unit_test/hikyuu/test_config.h](hikyuu_cpp/unit_test/hikyuu/test_config.h)

</details>



This page provides a comprehensive technical survey of Hikyuu’s built-in technical indicator implementations, detailing their C++ class architectures, algorithmic design patterns (such as Welford rolling statistics and sliding window minimum/maximum tracking), creation factory headers, and incremental calculation support.

---

## 1. Indicator Catalog Overview & Factory Architecture

Hikyuu organizes built-in indicators under the `hku` namespace within `hikyuu_cpp/hikyuu/indicator/`. Each indicator inherits from `IndicatorImp` (or specialized base classes like `Indicator2InImp`) and exposes creation functions via clean Concrete Resource Template (CRT) factory headers located in `hikyuu/indicator/crt/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_MA["Moving Average"]
        NL_LLV["Lowest Low Value"]
        NL_HHV["Highest High Value"]
    end
    subgraph "CodeEntitySpace"
        CE_IMa["hku::IMa"]
        CE_LLV["hku::ILowLine"]
        CE_HHV["hku::IHighLine"]
        CE_Header["hikyuu/indicator/crt/MA.h"]
    end
    NL_MA --> CE_IMa
    NL_LLV --> CE_LLV
    NL_HHV --> CE_HHV
    CE_IMa -.-> CE_Header
```
*Sources: `hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:17-19` [()](hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:17-19), `hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:19-21` [()](hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:19-21), `hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:19-21` [()](hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:19-21)*

---

## 2. Moving Averages and Extremum Indicators

### Moving Average (`IMa`)
The moving average indicator `IMa` computes rolling arithmetic means using Welford's algorithm for $O(1)$ enqueue and dequeue operations, ensuring numerical stability and synchronized sample counting with standard deviation estimators [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:65-103]().
- **Parameters**: `n` (window size, default `22`). If `n <= 0`, it computes an expanding cumulative mean over valid finite values [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:34-52]().
- **Incremental Calculation**: Fully supported when `n > 1`, implemented via `_increment_calculate` to resume rolling state from a given start position [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:105-154]().
- **Factory**: `MA(int n)` and `MA(const IndParam& n)` defined in `hikyuu/indicator/crt/MA.h` [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:181-191]().

### Extremum Lines (`LLV` and `HHV`)
- **`ILowLine` (LLV)**: Computes the lowest low value over a rolling window of size `n` [hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:19-21](). It tracks sliding minimums efficiently and supports incremental updates via `_increment_calculate` [hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:95-138]().
- **`IHighLine` (HHV)**: Computes the highest high value over a rolling window of size `n` [hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:19-21](). Similar to `ILowLine`, it maintains extremum tracking pointers across window shifts [hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:74-92]().

Sources: 
- `hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:17-193` [()](hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:17-193)
- `hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:19-163` [()](hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:19-163)
- `hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:19-170` [()](hikyuu_cpp/hikyuu/indicator/imp/IHighLine.cpp:19-170)

---

## 3. Statistical and Correlation Indicators

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_STDEV["Standard Deviation"]
        NL_CORR["Pearson Correlation"]
        NL_SPEAR["Spearman Rank Correlation"]
    end
    subgraph "CodeEntitySpace"
        CE_IStdev["hku::IStdev"]
        CE_ICorr["hku::ICorr"]
        CE_Spear["hku::ISpearman"]
    end
    NL_STDEV --> CE_IStdev
    NL_CORR --> CE_ICorr
    NL_SPEAR --> CE_Spear
```
*Sources: `hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:18-20` [()](hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:18-20), `hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:18-20` [()](hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:18-20), `hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp:19-21` [()](hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp:19-21)*

### Standard Deviation (`IStdev`) and Variance (`IVar`)
- **Implementation**: `IStdev` uses a rolling Welford variance accumulator maintaining state `(valid_count, mean, M2)` [hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:70-75]().
- **Catastrophic Cancellation Defense**: Detects when `M2` drops below zero or degrades significantly due to floating-point cancellation, triggering an $O(n)$ single-pass local state reconstruction [hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:97-121]().

### Correlation and Covariance (`ICorr`)
- **Implementation**: `ICorr` subclasses `Indicator2InImp` to evaluate Pearson correlation coefficients and sample covariances between two input indicators [hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:18-25]().
- **Window Handling**: Supports expanding window (`n = 0`) and rolling window (`n > 0`) with NaN exclusion [hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:46-92]().

### Spearman Rank Correlation (`ISpearman`)
- **Implementation**: Computes rank-order correlation coefficients (`SPEARMAN`) over cross-sectional or rolling windows [hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp:19-26](). Handles tied ranks and missing values (`NaN`) using custom sorting helpers [hikyuu_cpp/unit_test/hikyuu/indicator/test_SPEARMAN.cpp:25-73]().

Sources:
- `hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:18-149` [()](hikyuu_cpp/hikyuu/indicator/imp/IStdev.cpp:18-149)
- `hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:18-168` [()](hikyuu_cpp/hikyuu/indicator/imp/ICorr.cpp:18-168)
- `hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp:19-102` [()](hikyuu_cpp/hikyuu/indicator/imp/ISpearman.cpp:19-102)

---

## 4. Condition, Logical, and Bar-Counting Indicators

| Indicator | Class Name | Factory Header | Description |
| :--- | :--- | :--- | :--- |
| **EXIST** | `IExist` | `EXIST.h` | Checks if a condition has been true at least once within the last `n` bars [hikyuu_cpp/hikyuu/indicator/imp/IExist.cpp:19-21]() |
| **EVERY** | `IEvery` | `EVERY.h` | Checks if a condition has been continuously true over the last `n` bars |
| **BARSLASTS** | `IBarsLasts` | `BARSLASTS.h` | Counts bars elapsed since historical condition occurrences [hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp:20-22]() |
| **HHVBARS** | `IHhvbars` | `HHVBARS.h` | Counts bars elapsed since the highest value in window `n` |

### Multi-Occurrence Bar Counting (`IBarsLasts`)
`IBarsLasts` records condition occurrence positions, handles dynamic and static window constraints, and computes distances to the $N$-th prior occurrence [hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp:58-97]().

Sources:
- `hikyuu_cpp/hikyuu/indicator/imp/IExist.cpp:19-105` [()](hikyuu_cpp/hikyuu/indicator/imp/IExist.cpp:19-105)
- `hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp:20-100` [()](hikyuu_cpp/hikyuu/indicator/imp/IBarsLasts.cpp:20-100)

---

## 5. Incremental Calculation and Dynamic Window Engine

Built-in indicators implement a uniform execution lifecycle supporting static execution, incremental calculation updates, and dynamic parameter windowing:
1. **`supportIncrementCalculate()`**: Indicates whether the indicator supports fast append-mode recalculation.
2. **`min_increment_start()`**: Returns the minimum history length required to seed incremental updates.
3. **`_dyn_run_one_step()`**: Evaluates individual steps when window parameters vary dynamically per bar (e.g., driven by another indicator series) [hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:156-179]().

Sources:
- `hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:105-179` [()](hikyuu_cpp/hikyuu/indicator/imp/IMa.cpp:105-179)
- `hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:95-149` [()](hikyuu_cpp/hikyuu/indicator/imp/ILowLine.cpp:95-149)

---

# Page: TA-Lib and Extended Indicators

# TA-Lib and Extended Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/indicator_talib/imp/TaMavp.cpp](hikyuu_cpp/hikyuu/indicator_talib/imp/TaMavp.cpp)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/TaMavp.h](hikyuu_cpp/hikyuu/indicator_talib/imp/TaMavp.h)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/ta_defines.h](hikyuu_cpp/hikyuu/indicator_talib/imp/ta_defines.h)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.cpp](hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.cpp)
- [hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.h](hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.h)
- [hikyuu_cpp/hikyuu/indicator_talib/ta_crt.h](hikyuu_cpp/hikyuu/indicator_talib/ta_crt.h)
- [hikyuu_cpp/hikyuu/plugin/extind.cpp](hikyuu_cpp/hikyuu/plugin/extind.cpp)
- [hikyuu_cpp/hikyuu/plugin/extind.h](hikyuu_cpp/hikyuu/plugin/extind.h)
- [hikyuu_cpp/hikyuu/plugin/interface/ExtendIndicatorsPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/ExtendIndicatorsPluginInterface.h)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MAX.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MAX.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MEAN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MEAN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MIN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SAMPLE_MIN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_CMO.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_CMO.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MACDFIX.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MACDFIX.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MAVP.cpp](hikyuu_cpp/unit_test/hikyuu/indicator_talib/test_TA_MAVP.cpp)
- [hikyuu_pywrap/indicator/_ta_lib.cpp](hikyuu_pywrap/indicator/_ta_lib.cpp)
- [hikyuu_pywrap/plugin/_extind.cpp](hikyuu_pywrap/plugin/_extind.cpp)

</details>



## Purpose and Scope

This page documents the technical indicator extension systems in Hikyuu: the **TA-Lib wrapper integration**, which bridges industry-standard TA-Lib C routines into Hikyuu's `IndicatorImp` evaluation framework, and the **Extended Indicators (`AGG_*` family and utility wrappers)**, which provide period conversion, date/index fixing, cross-sectional ranking, and pluggable aggregation capabilities through `ExtendIndicatorsPluginInterface`.

Sources: `[hikyuu_cpp/hikyuu/indicator_talib/ta_crt.h:1-60]()`, `[hikyuu_cpp/hikyuu/plugin/extind.h:1-41](), [hikyuu_cpp/hikyuu/plugin/interface/ExtendIndicatorsPluginInterface.h:15-36]()`

---

## TA-Lib Wrapper Integration Architecture

Hikyuu embeds TA-Lib functions by wrapping them as native `Indicator` objects. This allows seamless pipelining of TA-Lib indicators with Hikyuu's built-in mathematical operators, context management, and dynamic calculation engine.

### Core Macro Infrastructure
The TA-Lib integration relies heavily on preprocessor macros defined in `ta_defines.h`, `ta_imp.h`, and `ta_crt.h` to avoid repetitive boilerplate code for hundreds of technical indicators:

1. **Class Declarations (`ta_defines.h`)**: Macros like `TA_IN1_OUT_DEF`, `TA_IN2_OUT_N_DEF`, and `TA_K_OUT_N_DEF` declare indicator implementation subclasses inheriting from `IndicatorImp` or `Indicator2InImp`. For instance, single-input indicators declare classes named `Cls_##func` `[hikyuu_cpp/hikyuu/indicator_talib/imp/ta_defines.h:14-23]()`.
2. **Implementation Boilerplate (`ta_imp.h`)**: Macros such as `TA_IN1_OUT1_IMP` implement `_calculate(const Indicator& data)`, retrieve TA-Lib lookback periods via `func_lookback()`, check return codes using `HKU_TA_CHECK`, and copy results into the indicator buffer `[hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.h:15-43]()`.
3. **Creation Helpers (`ta_crt.h`)**: Factory functions such as `TA_ACOS()`, `TA_BBANDS()`, and `TA_MA()` construct `Indicator` instances wrapping these implementation classes `[hikyuu_cpp/hikyuu/indicator_talib/ta_crt.h:16-58]()`.

### Error Handling and Return Codes
TA-Lib execution errors are caught and translated into Hikyuu exceptions via `HKU_TA_CHECK`, which validates `TA_RetCode` values against the indicator name `[hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.h:13-13]()`:
```cpp
#define HKU_TA_CHECK(call) hku::checkTARetCode((call), m_name)
```

```mermaid
title "TA-Lib Wrapper Code Entity Space Architecture"
graph TD
    UserAPI["TA-Lib Factory Function (e.g. TA_CMO, TA_BBANDS)"] -->|Constructs| ClsImp["IndicatorImp Subclass (Cls_TA_CMO)"]
    ClsImp -->|_calculate| TALibC["Native TA-Lib C Function (TA_CMO)"]
    TALibC -->|Returns TA_RetCode| RetCheck["HKU_TA_CHECK Macro"]
    RetCheck -->|Throws on Error| Exception["Hikyuu Runtime Exception"]
    RetCheck -->|Succeeds| Buffer["Indicator Buffer Memory (this->data())"]
```
Sources: `[hikyuu_cpp/hikyuu/indicator_talib/ta_crt.h:16-58](), [hikyuu_cpp/hikyuu/indicator_talib/imp/ta_imp.h:13-78](), [hikyuu_cpp/hikyuu/indicator_talib/imp/ta_defines.h:14-88]()`

---

## Extended Indicators and the AGG_* Family

Extended indicators reside in the `hku` plugin ecosystem. They provide higher-level transformations, data period aggregations, and cross-sectional rankings that do not fit standard single-indicator pipelines.

### Plugin Interface (`ExtendIndicatorsPluginInterface`)
Extended indicators are loaded dynamically via `ExtendIndicatorsPluginInterface`, acquired through the `StockManager` singleton `[hikyuu_cpp/hikyuu/plugin/extind.cpp:15-21](), [hikyuu_cpp/hikyuu/plugin/interface/ExtendIndicatorsPluginInterface.h:15-36]()`:
- `getIndicator(const std::string& name, const Parameter& params)`
- `getIndicator(const std::string& name, const Indicator& ref_ind, const Parameter& params)`
- `getAggFuncIndicator(...)` / `getGroupFuncIndicator(...)`

### Utility and Period Extension Functions
- **Start Range Control**: `FIXED_START_INDEX` and `FIXED_START_DATE` fix the calculation starting point for path-dependent indicators (such as `AD`) `[hikyuu_cpp/hikyuu/plugin/extind.h:20-63]()`.
- **Period Conversion**: `WITHKTYPE`, `WITHDAY`, `WITHWEEK`, `WITHMONTH`, `WITHMIN` convert indicator data across different K-line periods (`KQuery::KType`), with optional missing value filling (`fill_null`) `[hikyuu_cpp/hikyuu/plugin/extind.h:65-186]()`.
- **Cross-Sectional Ranking**: `RANK` computes ranking across a given `Block` of stocks under configurable modes (ascending, descending, market filtering) `[hikyuu_cpp/hikyuu/plugin/extind.cpp:66-78]()`.

### The `AGG_*` Aggregation Family
The aggregation family (`AGG_MEAN`, `AGG_COUNT`, `AGG_SUM`, `AGG_MAX`, `AGG_MIN`, `AGG_MAD`, `AGG_MEDIAN`, `AGG_PROD`, `AGG_STD`, `AGG_VAR`, `AGG_QUANTILE`, `AGG_VWAP`, `AGG_SAMPLE`) aggregates indicator series over custom time groupings or higher-level frequency units (`unit`, `ktype`) `[hikyuu_cpp/hikyuu/plugin/extind.cpp:80-172]()`. Custom python aggregation callbacks are supported via `PyAggFunc` and `PyGroupFunc` wrapping numpy arrays with GIL locking `[hikyuu_pywrap/plugin/_extind.cpp:18-84]()`.

```mermaid
title "Extended Indicator and Plugin Dispatch Architecture"
graph TD
    PythonUser["Python / C++ Client Call"] -->|Calls API Function| ExtIndCpp["hikyuu::AGG_MEAN / WITHKTYPE / RANK"]
    ExtIndCpp -->|Queries StockManager| StockMgr["StockManager Instance"]
    StockMgr -->|Retrieves Plugin| PluginInterface["ExtendIndicatorsPluginInterface"]
    PluginInterface -->|Executes Plugin Logic| PluginImpl["Plugin Implementation / Python Callback (PyAggFunc)"]
    PluginImpl -->|Returns Calculated| IndicatorObj["Indicator Object"]
```
Sources: `[hikyuu_cpp/hikyuu/plugin/extind.h:20-186](), [hikyuu_cpp/hikyuu/plugin/extind.cpp:15-172](), [hikyuu_cpp/hikyuu/plugin/interface/ExtendIndicatorsPluginInterface.h:15-36](), [hikyuu_pywrap/plugin/_extind.cpp:18-84]()`

---

## Python Bindings

Python bindings expose both TA-Lib indicators and extended utilities to interactive scripts:
- **TA-Lib Bindings (`_ta_lib.cpp`)**: Uses preprocessor macros (`TA_IN1_OUT_PY`, `TA_K_OUT_N_PY`, etc.) to register overloaded Python functions matching C++ creation helpers `[hikyuu_pywrap/indicator/_ta_lib.cpp:17-56]()`.
- **Extended Indicator Bindings (`_extind.cpp`)**: Exports functions like `FIXED_START_INDEX`, `WITHKTYPE`, and registers custom Python callable handlers `PyAggFunc` and `PyGroupFunc` using `py::array_t` for zero-copy buffer sharing where applicable `[hikyuu_pywrap/plugin/_extind.cpp:11-84]()`.

Sources: `[hikyuu_pywrap/indicator/_ta_lib.cpp:1-56](), [hikyuu_pywrap/plugin/_extind.cpp:11-84]()`

---

# Page: Data Types and Utilities

# Data Types and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/analysis/__init__.py](hikyuu/analysis/__init__.py)
- [hikyuu/analysis/analysis.py](hikyuu/analysis/analysis.py)
- [hikyuu/core.py](hikyuu/core.py)
- [hikyuu/shell/cmdserver.py](hikyuu/shell/cmdserver.py)
- [hikyuu/shell/hkucmd.py](hikyuu/shell/hkucmd.py)
- [hikyuu/shell/hkushell.py](hikyuu/shell/hkushell.py)
- [hikyuu/test/ConvertAny.py](hikyuu/test/ConvertAny.py)
- [hikyuu/util/__init__.py](hikyuu/util/__init__.py)
- [hikyuu/util/check.py](hikyuu/util/check.py)
- [hikyuu/util/mylog.py](hikyuu/util/mylog.py)
- [hikyuu/util/notebook.py](hikyuu/util/notebook.py)
- [hikyuu/util/singleton.py](hikyuu/util/singleton.py)
- [hikyuu/util/slice.py](hikyuu/util/slice.py)
- [hikyuu/util/timeout.py](hikyuu/util/timeout.py)
- [hikyuu_cpp/hikyuu/utilities/DllLoader.h](hikyuu_cpp/hikyuu/utilities/DllLoader.h)
- [hikyuu_cpp/hikyuu/utilities/FileLock.cpp](hikyuu_cpp/hikyuu/utilities/FileLock.cpp)
- [hikyuu_cpp/hikyuu/utilities/FileLock.h](hikyuu_cpp/hikyuu/utilities/FileLock.h)
- [hikyuu_cpp/hikyuu/utilities/FilterNode.h](hikyuu_cpp/hikyuu/utilities/FilterNode.h)
- [hikyuu_cpp/hikyuu/utilities/Log.h](hikyuu_cpp/hikyuu/utilities/Log.h)
- [hikyuu_cpp/hikyuu/utilities/LruCache.h](hikyuu_cpp/hikyuu/utilities/LruCache.h)
- [hikyuu_cpp/hikyuu/utilities/Null.h](hikyuu_cpp/hikyuu/utilities/Null.h)
- [hikyuu_cpp/hikyuu/utilities/Parameter.cpp](hikyuu_cpp/hikyuu/utilities/Parameter.cpp)
- [hikyuu_cpp/hikyuu/utilities/Parameter.h](hikyuu_cpp/hikyuu/utilities/Parameter.h)
- [hikyuu_cpp/hikyuu/utilities/SpendTimer.cpp](hikyuu_cpp/hikyuu/utilities/SpendTimer.cpp)
- [hikyuu_cpp/hikyuu/utilities/SpendTimer.h](hikyuu_cpp/hikyuu/utilities/SpendTimer.h)
- [hikyuu_cpp/hikyuu/utilities/TimerManager.h](hikyuu_cpp/hikyuu/utilities/TimerManager.h)
- [hikyuu_cpp/hikyuu/utilities/arithmetic.cpp](hikyuu_cpp/hikyuu/utilities/arithmetic.cpp)
- [hikyuu_cpp/hikyuu/utilities/arithmetic.h](hikyuu_cpp/hikyuu/utilities/arithmetic.h)
- [hikyuu_cpp/hikyuu/utilities/cppdef.h](hikyuu_cpp/hikyuu/utilities/cppdef.h)
- [hikyuu_cpp/hikyuu/utilities/datetime/Datetime.cpp](hikyuu_cpp/hikyuu/utilities/datetime/Datetime.cpp)
- [hikyuu_cpp/hikyuu/utilities/datetime/Datetime.h](hikyuu_cpp/hikyuu/utilities/datetime/Datetime.h)
- [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp](hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp)
- [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.h](hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.h)
- [hikyuu_cpp/hikyuu/utilities/exception.h](hikyuu_cpp/hikyuu/utilities/exception.h)
- [hikyuu_cpp/hikyuu/utilities/ini_parser/IniParser.cpp](hikyuu_cpp/hikyuu/utilities/ini_parser/IniParser.cpp)
- [hikyuu_cpp/hikyuu/utilities/md5.cpp](hikyuu_cpp/hikyuu/utilities/md5.cpp)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginBase.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginBase.h)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginClient.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginClient.h)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h)
- [hikyuu_cpp/unit_test/hikyuu/utilities/datetime/test_Datetime.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/datetime/test_Datetime.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/datetime/test_TimeDelta.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/datetime/test_TimeDelta.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_LruCache.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_LruCache.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_Null.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_Null.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_Parameter.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_Parameter.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_TimerManager.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_TimerManager.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_arithmetic.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_arithmetic.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_iniparser.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_iniparser.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_os.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_os.cpp)
- [hikyuu_pywrap/_Datetime.cpp](hikyuu_pywrap/_Datetime.cpp)
- [hikyuu_pywrap/_Parameter.cpp](hikyuu_pywrap/_Parameter.cpp)
- [hikyuu_pywrap/_TimeDelta.cpp](hikyuu_pywrap/_TimeDelta.cpp)
- [hikyuu_pywrap/_arithmetic.cpp](hikyuu_pywrap/_arithmetic.cpp)
- [hikyuu_pywrap/convert_any.h](hikyuu_pywrap/convert_any.h)

</details>



The **Data Types and Utilities** subsystem forms the foundational bedrock of the Hikyuu quantitative trading framework. It provides essential, high-performance primitives used across all modules—ranging from microsecond-precision temporal types (`Datetime`, `TimeDelta`) and robust parameter configuration containers (`Parameter`), to sentinel values (`Null`), mathematical/string arithmetic helpers, and multi-language logging and assertion utilities.

---

## Core Temporal Types: Datetime and TimeDelta

Hikyuu implements its own high-performance date, time, and duration classes to avoid the overhead and limitations of standard libraries while maintaining seamless interoperability with Python's `datetime` module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Date and Time Representation"] --> B["Microsecond Precision Timestamp"]
        C["Time Duration Arithmetic"] --> D["Interval & Offset Calculations"]
    end

    subgraph "Code Entity Space"
        B --> E["hku::Datetime<br/>hikyuu_cpp/hikyuu/utilities/datetime/Datetime.h"]
        D --> F["hku::TimeDelta<br/>hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.h"]
        E --> G["pydatetime_to_Datetime()<br/>hikyuu_pywrap/convert_any.h"]
        F --> H["TimeDelta::fromTicks()<br/>hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp"]
    end
```

Sources: [hikyuu_cpp/hikyuu/utilities/datetime/Datetime.h](), [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.h](), [hikyuu_pywrap/convert_any.h:21-80]()

### Datetime
The `Datetime` class represents absolute points in time accurate to the microsecond, spanning from January 1, 1400 up to December 31, 9999. It supports multiple construction paths—strings, integer numeric formats (`YYYYMMDD` or `YYYYMMDDHHMMSS`), and Python `date`/`datetime` objects via `pydatetime_to_Datetime` [hikyuu_pywrap/convert_any.h:21-80]().

Key accessors and properties exposed via C++ and Python bindings include:
- Component getters: `year()`, `month()`, `day()`, `hour()`, `minute()`, `second()`, `millisecond()`, `microsecond()` [hikyuu_pywrap/_Datetime.cpp:39-46]()
- Numeric representations: `number()`, `ym()`, `ymd()`, `ymdh()`, `ymdhm()`, `ymdhms()`, `ticks()` [hikyuu_pywrap/_Datetime.cpp:47-61]()
- Temporal navigation: `start_of_day()`, `end_of_day()`, `next_day()`, `pre_month()`, `start_of_quarter()`, etc. [hikyuu_pywrap/_Datetime.cpp:70-101]()

### TimeDelta
The `TimeDelta` class wraps Boost time durations (`bt::time_duration`) to represent signed relative time intervals with microsecond granularity. 
- Constructors accept explicit days, hours, minutes, seconds, milliseconds, and microseconds with strict range validation [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp:20-37]().
- Factory functions include `Hours()`, `Minutes()`, `Seconds()`, and `Milliseconds()` [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp:144-170]().
- Supports scaling via multiplication/division operators and flooring division (`floorDiv`) [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp:172-184]().

Sources: [hikyuu_cpp/hikyuu/utilities/datetime/Datetime.h](), [hikyuu_cpp/hikyuu/utilities/datetime/Datetime.cpp](), [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.h](), [hikyuu_cpp/hikyuu/utilities/datetime/TimeDelta.cpp:20-184](), [hikyuu_pywrap/_Datetime.cpp:15-116](), [hikyuu_pywrap/_TimeDelta.cpp]()

---

## Named Parameter System (`Parameter`)

Many Hikyuu components (such as indicators, trading systems, and data drivers) rely on named configurations managed by the `Parameter` class. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        PN["Named Configuration Parameter"] --> PT["Type-Erased Storage"]
        PS["Serialization / Python Bridge"] --> PC["boost::any Conversion"]
    end

    subgraph "Code Entity Space"
        PT --> PE["hku::Parameter<br/>hikyuu_cpp/hikyuu/utilities/Parameter.h"]
        PS --> PF["ParamItemRecord<br/>hikyuu_cpp/hikyuu/utilities/Parameter.h"]
        PC --> PG["type_caster<boost::any><br/>hikyuu_pywrap/convert_any.h"]
        PE --> PH["Parameter::support()<br/>hikyuu_cpp/hikyuu/utilities/Parameter.cpp:91-97"]
    end
```

Sources: [hikyuu_cpp/hikyuu/utilities/Parameter.h:53-140,202-211](), [hikyuu_cpp/hikyuu/utilities/Parameter.cpp:91-97](), [hikyuu_pywrap/convert_any.h:82-197]()

### Implementation Details
- **Type Erasure**: Internally, `Parameter` stores configuration items in a `std::map<string, boost::any>` (`m_params`) [hikyuu_cpp/hikyuu/utilities/Parameter.cpp:25]().
- **Supported Types**: Supported underlying types include `int`, `int64_t`, `bool`, `double`, `string`, `Datetime`, `Stock`, `Block`, `KQuery`, `KData`, `PriceList`, and `DatetimeList` [hikyuu_cpp/hikyuu/utilities/Parameter.cpp:91-97]().
- **Serialization (`ParamItemRecord`)**: When serialization is enabled (`HKU_SUPPORT_SERIALIZATION`), `ParamItemRecord` maps `boost::any` values into explicit text or structured formats, preserving floating-point precision via `std::numeric_limits<double>::max_digits10` [hikyuu_cpp/hikyuu/utilities/Parameter.h:53-140].
- **Python Integration**: The custom pybind11 `type_caster<boost::any>` handles bi-directional type conversion between Python primitives/containers and C++ `boost::any` [hikyuu_pywrap/convert_any.h:82-197].

Sources: [hikyuu_cpp/hikyuu/utilities/Parameter.h:1-211](), [hikyuu_cpp/hikyuu/utilities/Parameter.cpp:1-272](), [hikyuu_pywrap/convert_any.h:82-197]()

---

## Sentinel and Null Values (`Null`)

Hikyuu defines explicit `Null` sentinel objects to represent uninitialized or invalid states across fundamental types (such as `Null<Datetime>()`, `Null<int>()`, `Null<double>()`, or `Null<Stock>()`).

- Header: `hikyuu_cpp/hikyuu/utilities/Null.h`
- Used extensively in conditional checks across Stock management, indicator data buffers, and query results to distinguish between zero/false and completely unset values.

Sources: [hikyuu_cpp/hikyuu/utilities/Null.h]()

---

## Arithmetic and String Utilities

The arithmetic and string utility module provides mathematical rounding functions tailored to financial requirements, along with cross-platform text encoding converters.

### Rounding Helpers
- `roundEx(ValueT number, int ndigits)`: Implements half-away-from-zero rounding (traditional Chinese "四舍五入") with magnitude clamping and epsilon tolerance handling to protect against floating-point binary inaccuracies [hikyuu_cpp/hikyuu/utilities/arithmetic.h:84-145]. Explicit template instantiations are provided for `double` and `float` [hikyuu_cpp/hikyuu/utilities/arithmetic.cpp:25-44].
- `roundUp` / `roundDown`: Truncate upward and downward to a specified decimal precision [hikyuu_cpp/hikyuu/utilities/arithmetic.h:158-219, hikyuu_cpp/hikyuu/utilities/arithmetic.cpp:46-49].
- `isInteger(double num)`: Checks whether a floating-point number represents an exact integer value [hikyuu_cpp/hikyuu/utilities/arithmetic.h:195-200].

### Character Encoding Conversions
- `utf8_to_gb` / `gb_to_utf8`: Handles platform-dependent string conversions between UTF-8 and GB2312/GBK encodings (using Win32 API on Windows and `iconv` on Linux/macOS) to ensure compatibility with legacy financial data sources and Chinese Windows file paths [hikyuu_cpp/hikyuu/utilities/arithmetic.h:36-78, hikyuu_cpp/hikyuu/utilities/arithmetic.cpp:51-193].

Sources: [hikyuu_cpp/hikyuu/utilities/arithmetic.h:1-219](), [hikyuu_cpp/hikyuu/utilities/arithmetic.cpp:1-410]()

---

## Logging and Assertion Utilities

Hikyuu provides logging and error-checking primitives in both C++ and Python.

### C++ Logging & Assertions
- `Log.h`: Implements formatting-based logging macros (`HKU_INFO`, `HKU_WARN`, `HKU_ERROR`, `HKU_FATAL`) backed by `spdlog` or internal formatters, capturing file names, line numbers, and function scopes.
- Assertion helpers like `HKU_CHECK`, `HKU_CHECK_THROW`, and `HKU_ASSERT` validate preconditions and throw specialized framework exceptions (`hku::exception`) upon failure [hikyuu_cpp/hikyuu/utilities/exception.h]().

### Python Logging & Checking (`mylog.py` & `check.py`)
- `mylog.py`: Configures standard Python logging handlers with rotating files (`~/.hikyuu/hikyuu_py.log`) and helper decorators like `@spend_time` and `@hku_benchmark` to profile execution performance [hikyuu/util/mylog.py:14-68].
- `check.py`: Implements Python-side assertion and exception-handling wrappers (`hku_check`, `hku_check_throw`, `hku_catch`), raising `HKUCheckError` or `HKUIngoreError` with precise stack-trace extraction [hikyuu/util/check.py:17-145].

Sources: [hikyuu_cpp/hikyuu/utilities/Log.h](), [hikyuu_cpp/hikyuu/utilities/exception.h](), [hikyuu/util/mylog.py:1-291](), [hikyuu/util/check.py:1-161]()

---

# Page: Database Connectivity

# Database Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/utilities/db_connect/AsyncDBConnectBase.h](hikyuu_cpp/hikyuu/utilities/db_connect/AsyncDBConnectBase.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/AsyncSQLResultSet.h](hikyuu_cpp/hikyuu/utilities/db_connect/AsyncSQLResultSet.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/AsyncSQLStatementBase.h](hikyuu_cpp/hikyuu/utilities/db_connect/AsyncSQLStatementBase.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/AsyncTransAction.h](hikyuu_cpp/hikyuu/utilities/db_connect/AsyncTransAction.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.h](hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBConnect.h](hikyuu_cpp/hikyuu/utilities/db_connect/DBConnect.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBConnectBase.h](hikyuu_cpp/hikyuu/utilities/db_connect/DBConnectBase.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.h](hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/SQLResultSet.h](hikyuu_cpp/hikyuu/utilities/db_connect/SQLResultSet.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h](hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/TableMacro.h](hikyuu_cpp/hikyuu/utilities/db_connect/TableMacro.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLConnect.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLConnect.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLConnect.h](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLConnect.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLStatement.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLStatement.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLStatement.h](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/AsyncMySQLStatement.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect_boost.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect_boost.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect_libmysqlclient.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect_libmysqlclient.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement.h](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement_boost.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement_boost.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement_libmysqlclient.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement_libmysqlclient.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteConnect.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteConnect.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteConnect.h](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteConnect.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteStatement.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/AsyncSQLiteStatement.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.h](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.h)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteStatement.cpp](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteStatement.cpp)
- [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteStatement.h](hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteStatement.h)
- [test_data/trader.db](test_data/trader.db)

</details>



This document covers the database connectivity layer of the Hikyuu framework, which provides a unified abstraction for accessing MySQL and SQLite databases. The system supports prepared statements, connection pooling, transaction management, type-safe parameter binding, string/identifier escaping, and automated schema upgrades via version tracking. For application-level data management, see [Stock Management](#2.1).

## Architecture Overview

The database connectivity system follows a layered architecture with abstract base classes (`DBConnectBase`, `SQLStatementBase`) and concrete implementations for MySQL and SQLite backends. It integrates parameter configuration, robust SQL escaping (`DBCondition`), table binding macros (`TableMacro`), and migration tools (`DBUpgrade`).

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application Code"]
        TableModels["Table Models<br/>TABLE_BIND0 / TABLE_BIND1"]
    end
    
    subgraph "Database Abstraction Layer"
        DBBase["DBConnectBase<br/>hikyuu::DBConnectBase"]
        StmtBase["SQLStatementBase<br/>hikyuu::SQLStatementBase"]
    end
    
    subgraph "MySQL Implementation"
        MySQLConn["MySQLConnect<br/>hikyuu::MySQLConnect"]
        MySQLStmt["MySQLStatement<br/>hikyuu::MySQLStatement"]
        MySQLAPI["MySQL C API<br/>MYSQL* / MYSQL_STMT*"]
    end
    
    subgraph "SQLite Implementation"
        SQLiteConn["SQLiteConnect<br/>hikyuu::SQLiteConnect"]
        SQLiteStmt["SQLiteStatement<br/>hikyuu::SQLiteStatement"]
        SQLiteAPI["SQLite3 API<br/>sqlite3* / sqlite3_stmt*"]
    end
    
    subgraph "Migration and Escaping"
        DBUpgradeFn["DBUpgrade<br/>hikyuu::DBUpgrade"]
        DBCond["DBCondition / sqlStringLiteral"]
    end
    
    App --> DBBase
    TableModels --> StmtBase
    DBBase <|-- MySQLConn
    DBBase <|-- SQLiteConn
    StmtBase <|-- MySQLStmt
    StmtBase <|-- SQLiteStmt
    
    MySQLConn --> MySQLStmt
    SQLiteConn --> SQLiteStmt
    MySQLStmt --> MySQLAPI
    SQLiteStmt --> SQLiteAPI
    
    DBUpgradeFn --> DBBase
    DBBase --> DBCond
```

**Database Connectivity Architecture**

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/DBConnectBase.h:28-300](), [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h:51-84](), [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.h:28-90]()

## Database Connection Implementations

### Base Connection Interface

The `DBConnectBase` class provides the core interface for all database connections, supporting parameter configurations via `PARAMETER_SUPPORT`, lifecycle pings, transactions, and execution hooks [hikyuu_cpp/hikyuu/utilities/db_connect/DBConnectBase.h:28-86]().

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `ping()` | Test connection health | `bool` |
| `transaction()` | Begin a transaction | `void` |
| `commit()` | Commit current transaction | `void` |
| `rollback()` | Rollback transaction | `void` noexcept |
| `exec()` | Execute raw SQL without results | `int64_t` |
| `getStatement()` | Create prepared statement wrapper | `SQLStatementPtr` |
| `tableExist()` | Verify table existence | `bool` |
| `resetAutoIncrement()` | Reset auto-increment table ID | `void` |

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/DBConnectBase.h:43-85]()

### MySQL Implementation

The `MySQLConnect` class implements backend-specific connectivity via the MySQL C API (`libmysqlclient`). It manages connection parameters, handles connection drop recovery, and verifies read-only queries before replay [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h:24-84]().

**Key Features:**
- **Read-Only Detection**: `detail::isReadOnlySql` identifies `SELECT`, `SHOW`, `DESC`, `DESCRIBE`, or `EXPLAIN` queries safe for replay after network timeout [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h:29-41]().
- **Connection Loss Monitoring**: Checks error codes (`CR_SERVER_GONE_ERROR` = 2006, `CR_SERVER_LOST` = 2013) to trigger automated reconnection flows [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h:43-47]().

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect.h:24-84](), [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLConnect_libmysqlclient.cpp:37-182]()

### SQLite Implementation

The `SQLiteConnect` class manages file-based SQLite databases using `sqlite3_open_v2` with thread-safe configuration (`SQLITE_OPEN_NOMUTEX`) [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp:25-36]().

**Key Features:**
- **Busy Handlers**: Implements `sqlite_busy_call_back` to yield threads on database lock contention [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp:20-23]().
- **Encryption**: Optional SQLCipher integration via `sqlite3_key` when `HKU_ENABLE_SQLCIPHER` is enabled [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp:39-47]().
- **Online Backup & Integrity**: Supports non-blocking incremental backups (`backup()`) and integrity checking (`check()`) [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp:154-198]().

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.h:28-90](), [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteConnect.cpp:25-199]()

## SQL Statement System and Binding

The `SQLStatementBase` class provides type-safe parameter binding and column value extraction across both backends [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h:50-179]().

```mermaid
graph LR
    subgraph "Statement Lifecycle"
        SQL["SQL Text"] --> DBBase["DBConnectBase::getStatement"]
        DBBase --> Stmt["SQLStatementPtr"]
    end
    
    subgraph "Parameter Binding"
        Stmt --> Bind["bind(idx, val)<br/>SQLStatementBase::bind"]
        Bind --> SubBind["sub_bindInt / sub_bindText"]
    end
    
    subgraph "Execution & Result Extraction"
        SubBind --> Exec["exec() / sub_exec()"]
        Exec --> Move["moveNext() / sub_moveNext()"]
        Move --> GetCol["getColumn(idx, out)<br/>sub_getColumnAs*"]
    end
```

**Statement Execution and Binding Flow**

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h:50-179](), [hikyuu_cpp/hikyuu/utilities/db_connect/mysql/MySQLStatement.h:25-62](), [hikyuu_cpp/hikyuu/utilities/db_connect/sqlite/SQLiteStatement.h:22-67]()

### Parameter Binding & SQL Escaping
- **Escaping Utilities**: `sqlStringLiteral` safely quotes string literals and doubles embedded quotes, while `sqlIdentifier` backtick-quotes table/column names [hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.h:38-101]().
- **Type Support**: Binds integers (`int64_t`, etc.), floating-point values, `Datetime` instances, text buffers, and BLOBs (`std::vector<char>`) [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h:73-107]().
- **NULL Mapping**: SQL `NULL` values map to type-specific sentinels (e.g., `Null<T>()` for numeric types, quiet NaN for floats, empty strings for text, or `null_blob_exception` for blobs) [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h:130-143]().

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/DBCondition.h:38-123](), [hikyuu_cpp/hikyuu/utilities/db_connect/SQLStatementBase.h:70-143]()

## Schema Upgrades and Table Binding

### Database Upgrades (`DBUpgrade`)
The `DBUpgrade` function manages incremental database schemas by checking and updating a `module_version` table [hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.cpp:58-119]().

```mermaid
graph TD
    CheckVersion["DBUpgrade() check module_version table"] --> TableExist{"Table exists?"}
    TableExist -- No --> CreateModuleVersion["Create module_version table<br/>SQLite/MySQL dialect"]
    TableExist -- Yes --> QueryVer["Query current module version"]
    CreateModuleVersion --> QueryVer
    QueryVer --> VersionZero{"Version == 0?"}
    VersionZero -- Yes --> ExecCreate["Execute create_script & set version=1"]
    VersionZero -- No --> CheckUpgrade["Iterate upgrade_scripts from current version"]
    CheckUpgrade --> UpdateVerTable["Update module_version table to target version"]
```

**Database Upgrade Flow**

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/DBUpgrade.cpp:58-158]()

### Table Binding Macros (`TableMacro.h`)
Table models use macros like `TABLE_BIND0` and `TABLE_BIND1` to bind C++ structs directly to database tables, requiring an integer primary key `id` column [hikyuu_cpp/hikyuu/utilities/db_connect/TableMacro.h:20-76](). These generate static SQL statements (`getInsertSQL()`, `getUpdateSQL()`, `getSelectSQL()`) and instance serializers (`save()`, `load()`) [hikyuu_cpp/hikyuu/utilities/db_connect/TableMacro.h:65-130]().

Sources: [hikyuu_cpp/hikyuu/utilities/db_connect/TableMacro.h:20-130]()

---

# Page: Real-time Data Processing

# Real-time Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/cpp/__init__.py](hikyuu/cpp/__init__.py)
- [hikyuu/flat/Spot.py](hikyuu/flat/Spot.py)
- [hikyuu/flat/SpotList.py](hikyuu/flat/SpotList.py)
- [hikyuu/flat/__init__.py](hikyuu/flat/__init__.py)
- [hikyuu_cpp/hikyuu/data_driver/ipc/ShmClientHook.cpp](hikyuu_cpp/hikyuu/data_driver/ipc/ShmClientHook.cpp)
- [hikyuu_cpp/hikyuu/data_driver/ipc/ShmClientHook.h](hikyuu_cpp/hikyuu/data_driver/ipc/ShmClientHook.h)
- [hikyuu_cpp/hikyuu/data_driver/ipc/ShmMirrorSink.cpp](hikyuu_cpp/hikyuu/data_driver/ipc/ShmMirrorSink.cpp)
- [hikyuu_cpp/hikyuu/data_driver/ipc/ShmMirrorSink.h](hikyuu_cpp/hikyuu/data_driver/ipc/ShmMirrorSink.h)
- [hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp](hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp)
- [hikyuu_cpp/hikyuu/global/GlobalSpotAgent.h](hikyuu_cpp/hikyuu/global/GlobalSpotAgent.h)
- [hikyuu_cpp/hikyuu/global/SpotRecord.h](hikyuu_cpp/hikyuu/global/SpotRecord.h)
- [hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp](hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp)
- [hikyuu_cpp/hikyuu/global/agent/SpotAgent.h](hikyuu_cpp/hikyuu/global/agent/SpotAgent.h)
- [hikyuu_cpp/hikyuu/global/agent/spot.fbs](hikyuu_cpp/hikyuu/global/agent/spot.fbs)
- [hikyuu_cpp/hikyuu/global/agent/spot_generated.h](hikyuu_cpp/hikyuu/global/agent/spot_generated.h)
- [hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp](hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp)
- [hikyuu_cpp/hikyuu/global/schedule/inner_tasks.h](hikyuu_cpp/hikyuu/global/schedule/inner_tasks.h)
- [hikyuu_cpp/hikyuu/global/schedule/scheduler.cpp](hikyuu_cpp/hikyuu/global/schedule/scheduler.cpp)
- [hikyuu_cpp/hikyuu/global/schedule/scheduler.h](hikyuu_cpp/hikyuu/global/schedule/scheduler.h)
- [hikyuu_cpp/hikyuu/global/sysinfo.cpp](hikyuu_cpp/hikyuu/global/sysinfo.cpp)
- [hikyuu_cpp/hikyuu/global/sysinfo.h](hikyuu_cpp/hikyuu/global/sysinfo.h)
- [hikyuu_cpp/hikyuu/plugin/dataserver.cpp](hikyuu_cpp/hikyuu/plugin/dataserver.cpp)
- [hikyuu_cpp/hikyuu/plugin/dataserver.h](hikyuu_cpp/hikyuu/plugin/dataserver.h)
- [hikyuu_cpp/hikyuu/plugin/interface/DataServerPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/DataServerPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/ShmServerPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/ShmServerPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/shmserver.h](hikyuu_cpp/hikyuu/plugin/shmserver.h)
- [hikyuu_cpp/unit_test/hikyuu/data_driver/test_shm_client_hook.cpp](hikyuu_cpp/unit_test/hikyuu/data_driver/test_shm_client_hook.cpp)
- [hikyuu_pywrap/global/_SpotAgent.cpp](hikyuu_pywrap/global/_SpotAgent.cpp)
- [hikyuu_pywrap/plugin/_dataserver.cpp](hikyuu_pywrap/plugin/_dataserver.cpp)
- [version.h.in](version.h.in)

</details>



## Purpose and Scope
This document covers the real-time market data ingestion, scheduling, and shared-memory distribution architecture in Hikyuu. The system handles live market tick/spot ingestion via `SpotAgent`, parses binary payloads through FlatBuffers, performs real-time aggregation across various K-line frequencies via `GlobalSpotAgent`, coordinates scheduled background tasks through `initInnerTask()` and `reloadHikyuuTask()`, and serves/mirrors data across processes using the shared-memory data server plugins (`ShmServerPluginInterface` and `dataserver.cpp`).

For related storage and memory mapping architecture, see [Stock Management](#2.1). For strategy execution frameworks consuming real-time feeds, see [Strategy Framework](#3.3).

---

## Core Components

### SpotAgent and IPC Ingestion

The `SpotAgent` class (`[hikyuu_cpp/hikyuu/global/agent/SpotAgent.h:28-159]()`) acts as the primary background consumer for real-time market feeds. It listens on an IPC channel (defaulting to `ipc:///tmp/hikyuu_real.ipc` via NNG's pub-sub subscription protocol) and dispatches incoming `SpotRecord` objects (`[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:20-34]`).

```mermaid
graph TB
    subgraph "SpotAgent"
        WorkThread["SpotAgent::work_thread()"]
        Socket["NNG Sub0 Socket"]
        ReceivePool["ThreadPool m_receive_data_tg"]
        ProcessPool["ThreadPool m_tg"]
        ProcessList["m_processList<br/>(Callbacks)"]
        PostProcessList["m_postProcessList<br/>(Batch Handlers)"]

        WorkThread --> Socket
        Socket --> ReceivePool
        ReceivePool --> ProcessPool
        ProcessPool --> ProcessList
        ProcessList --> PostProcessList
    end

    subgraph "External Publisher"
        Publisher["Market Publisher"]
    end

    Publisher -->|":spot:"| Socket
```
Sources: `[hikyuu_cpp/hikyuu/global/agent/SpotAgent.h:28-159]()`, `[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:36-68]()`

Incoming packets are validated via FlatBuffers verifiers (`[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:163-168]()`), parsed via `parseFlatSpot()` (`[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:91-156]()`), and wrapped inside `ProcessTask` units for asynchronous execution across a configurable thread pool `m_tg` (`[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:70-89]()`).

Sources: `[hikyuu_cpp/hikyuu/global/agent/SpotAgent.h:126-148]`, `[hikyuu_cpp/hikyuu/global/agent/SpotAgent.cpp:158-209]()`

---

## Global Spot Agent and K-Line Aggregation

`GlobalSpotAgent` wraps the singleton instance management for `SpotAgent` (`[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:21-36]()`). When market updates arrive, registered callbacks update daily, weekly, or intraday minute series directly within the stock's in-memory buffer (`[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:50-176]()`).

| Update Function | Target KType | Aggregation Behavior |
|-----------------|--------------|----------------------|
| `updateStockDayData()` | `KQuery::DAY` | Directly maps spot records into daily `KRecord` items (`[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:50-57]()`). |
| `updateStockMinData()` | `MIN`, `MIN5`, `MIN15`, `MIN30`, etc. | Calculates period buckets, accounts for trading hour boundaries, and computes delta amounts (`[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:111-176]()`). |
| `updateStockDayUpData()` | `WEEK`, `MONTH`, `QUARTER`, etc. | Aggregates volume/turnover across periodic interval boundaries (`[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:59-109]()`). |

Sources: `[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.h:22-47]()`, `[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.cpp:46-176]()`

---

## Scheduler and Automated Maintenance Tasks

Background tasks handle daily reloads and session synchronization. `initInnerTask()` configures automated reload triggers based on configuration parameters (`[hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp:15-50]()`).

```mermaid
graph LR
    subgraph "Scheduler Execution"
        Scheduler["Scheduler::addFuncAtTimeEveryDay()"]
        Task["reloadHikyuuTask()"]
        AgentStop["SpotAgent::stop()"]
        Reload["StockManager::reload()"]
        AgentRestart["startSpotAgent()"]

        Scheduler --> Task
        Task --> AgentStop
        AgentStop --> Reload
        Reload --> AgentRestart
    end
```
Sources: `[hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp:46-89]()`

When running under shared-memory IPC client mode, `reloadHikyuuTask()` coordinates clean disconnection, local data reload, and orderly agent restart sequences (`[hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp:35-44]()`, `[hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp:52-89]()`).

Sources: `[hikyuu_cpp/hikyuu/global/schedule/inner_tasks.cpp:15-89]()`

---

## Shared Memory and Data Server Integration

The real-time infrastructure supports sharing live state across multiple processes via `ShmServerPluginInterface` (`[hikyuu_cpp/hikyuu/plugin/interface/ShmServerPluginInterface.h:38-105]()`) and `dataserver.cpp` (`[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:15-124]()`).

```mermaid
graph TB
    subgraph "Main Process / Shm Server"
        DataServer["startDataServer()"]
        Plugin["DataServerPluginInterface"]
        ShmPublish["Publish Shared Memory Snapshots"]
        
        DataServer --> Plugin
        Plugin --> ShmPublish
    end

    subgraph "Client Process / IPC Mode"
        ClientCall["getDataFromBufferServer()"]
        CheckMode["StockManager::isIpcClientMode()"]
        Forward["ipc::forwardPullFromBufferServer()"]
        LocalPull["pullFromBufferServerLocal()"]

        ClientCall --> CheckMode
        CheckMode -->|Yes| Forward
        CheckMode -->|No| LocalPull
    end

    Forward -->|IPC Message| DataServer
```
Sources: `[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:15-51]`, `[hikyuu_cpp/hikyuu/plugin/interface/ShmServerPluginInterface.h:38-105]()`

- **`startDataServer()` / `stopDataServer()`**: Controls the background publishing plugin server for ticks, cache buffers, and parquet storage (`[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:15-28]()`).
- **`getDataFromBufferServer()`**: Automatically routes requests depending on whether the process operates as an IPC client or standalone server (`[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:30-51]()`).
- **`pullFromBufferServerLocal()`**: Connects via `NodeClient` to fetch incremental records via JSON-RPC, updating local preloaded buffers and shared memory mirrors (`[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:53-124]()`).

Sources: `[hikyuu_cpp/hikyuu/plugin/dataserver.h:16-43]()`, `[hikyuu_cpp/hikyuu/plugin/dataserver.cpp:15-124]()`

---

## Python Bindings and Configuration

Real-time processing functions are exposed to Python via pybind11 wrappers (`[hikyuu_pywrap/global/_SpotAgent.cpp:14-27]()`), permitting interactive control over market ingestion threads.

```python
import hikyuu as hku

# Start live market feed ingestion
hku.start_spot_agent(print=True, worker_num=2, addr="ipc:///tmp/hikyuu_real.ipc")

# Check status
is_running = hku.spot_agent_is_running()
is_connected = hku.spot_agent_is_connected()

# Stop ingestion
hku.stop_spot_agent()
```

Sources: `[hikyuu_pywrap/global/_SpotAgent.cpp:14-27]()`, `[hikyuu_cpp/hikyuu/global/GlobalSpotAgent.h:22-47]()`

---

# Page: Data Drivers and Import Pipeline

# Data Drivers and Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/data/clickhouse_upgrade/0001.sql](hikyuu/data/clickhouse_upgrade/0001.sql)
- [hikyuu/data/clickhouse_upgrade/__init__.py](hikyuu/data/clickhouse_upgrade/__init__.py)
- [hikyuu/data/clickhouse_upgrade/createdb.sql](hikyuu/data/clickhouse_upgrade/createdb.sql)
- [hikyuu/data/common.py](hikyuu/data/common.py)
- [hikyuu/data/common_clickhouse.py](hikyuu/data/common_clickhouse.py)
- [hikyuu/data/common_h5.py](hikyuu/data/common_h5.py)
- [hikyuu/data/common_mysql.py](hikyuu/data/common_mysql.py)
- [hikyuu/data/common_pytdx.py](hikyuu/data/common_pytdx.py)
- [hikyuu/data/common_sqlite3.py](hikyuu/data/common_sqlite3.py)
- [hikyuu/data/download_block.py](hikyuu/data/download_block.py)
- [hikyuu/data/em_block_to_clickhouse.py](hikyuu/data/em_block_to_clickhouse.py)
- [hikyuu/data/em_block_to_mysql.py](hikyuu/data/em_block_to_mysql.py)
- [hikyuu/data/em_block_to_sqlite.py](hikyuu/data/em_block_to_sqlite.py)
- [hikyuu/data/mysql_upgrade/0002.sql](hikyuu/data/mysql_upgrade/0002.sql)
- [hikyuu/data/mysql_upgrade/0015.sql](hikyuu/data/mysql_upgrade/0015.sql)
- [hikyuu/data/mysql_upgrade/0018.sql](hikyuu/data/mysql_upgrade/0018.sql)
- [hikyuu/data/mysql_upgrade/0029.sql](hikyuu/data/mysql_upgrade/0029.sql)
- [hikyuu/data/pytdx_finance_to_clickhouse.py](hikyuu/data/pytdx_finance_to_clickhouse.py)
- [hikyuu/data/pytdx_to_clickhouse.py](hikyuu/data/pytdx_to_clickhouse.py)
- [hikyuu/data/pytdx_to_h5.py](hikyuu/data/pytdx_to_h5.py)
- [hikyuu/data/pytdx_to_mysql.py](hikyuu/data/pytdx_to_mysql.py)
- [hikyuu/data/pytdx_weight_to_clickhouse.py](hikyuu/data/pytdx_weight_to_clickhouse.py)
- [hikyuu/data/pytdx_weight_to_mysql.py](hikyuu/data/pytdx_weight_to_mysql.py)
- [hikyuu/data/pytdx_weight_to_sqlite.py](hikyuu/data/pytdx_weight_to_sqlite.py)
- [hikyuu/data/sqlite_upgrade/0016.sql](hikyuu/data/sqlite_upgrade/0016.sql)
- [hikyuu/data/sqlite_upgrade/0019.sql](hikyuu/data/sqlite_upgrade/0019.sql)
- [hikyuu/data/sqlite_upgrade/0029.sql](hikyuu/data/sqlite_upgrade/0029.sql)
- [hikyuu/data/tdx_to_clickhouse.py](hikyuu/data/tdx_to_clickhouse.py)
- [hikyuu/data/tdx_to_h5.py](hikyuu/data/tdx_to_h5.py)
- [hikyuu/data/tdx_to_mysql.py](hikyuu/data/tdx_to_mysql.py)
- [hikyuu/data/zh_bond10_to_clickhouse.py](hikyuu/data/zh_bond10_to_clickhouse.py)
- [hikyuu/fetcher/stock/zh_block_em.py](hikyuu/fetcher/stock/zh_block_em.py)
- [hikyuu/test/test_common_sql.py](hikyuu/test/test_common_sql.py)
- [hikyuu/test/test_timeout.py](hikyuu/test/test_timeout.py)
- [hikyuu_cpp/hikyuu/DataType.h](hikyuu_cpp/hikyuu/DataType.h)
- [hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/BlockInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/BlockInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/BlockInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/BlockInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/KDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/KDataDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/KDataDriver.h](hikyuu_cpp/hikyuu/data_driver/KDataDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/block_info/mysql/MySQLBlockInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/block_info/mysql/MySQLBlockInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/block_info/mysql/MySQLBlockInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/block_info/mysql/MySQLBlockInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/block_info/qianlong/QLBlockInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/block_info/qianlong/QLBlockInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/block_info/qianlong/QLBlockInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/block_info/qianlong/QLBlockInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/block_info/sqlite/SQLiteBlockInfoDriver.cpp](hikyuu_cpp/hikyuu/data_driver/block_info/sqlite/SQLiteBlockInfoDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/block_info/sqlite/SQLiteBlockInfoDriver.h](hikyuu_cpp/hikyuu/data_driver/block_info/sqlite/SQLiteBlockInfoDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.h](hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.h](hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.h](hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.h)
- [hikyuu_cpp/unit_test/hikyuu/data_driver/test_SQLiteBlockInfoDriver.cpp](hikyuu_cpp/unit_test/hikyuu/data_driver/test_SQLiteBlockInfoDriver.cpp)
- [hikyuu_pywrap/data_driver/_BaseInfoDriver.cpp](hikyuu_pywrap/data_driver/_BaseInfoDriver.cpp)
- [hikyuu_pywrap/data_driver/_KDataDriver.cpp](hikyuu_pywrap/data_driver/_KDataDriver.cpp)

</details>



## Purpose and Scope
The data driver and import pipeline system in Hikyuu provides a modular, pluggable architecture for persisting, querying, and ingesting financial reference metadata (`BaseInfo`), classification blocks (`BlockInfo`), and time-series market quotations (`KData`, including K-line bars, time-sharing curves, and historical ticks). This subsystem decouples high-performance C++ quantitative execution engines from underlying physical storage formats—such as HDF5, MySQL, SQLite, ClickHouse, and proprietary TongDaXin (TDX) files—while supplying a robust Python-based ingestion pipeline driven by `pytdx` and `akshare` to fetch and format external market data.

Sources: `hikyuu_cpp/hikyuu/data_driver/KDataDriver.h`, `hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.h`, `hikyuu/data/pytdx_to_h5.py`

---

## 1. Driver Architecture and Factory Pattern
Hikyuu abstracts data access through three primary abstract base driver hierarchies: `BaseInfoDriver`, `BlockInfoDriver`, and `KDataDriver`. These drivers manage connection pooling, query translation, and record retrieval.

```mermaid
classDiagram
    direction TB
    class KDataDriver {
        +string m_name
        +init(Parameter) bool
        +getKRecordList(string, string, KQuery) KRecordList
        +tryGetKRecordView(string, string, KType, size_t, size_t, KRecordView) bool
        +_clone() KDataDriverPtr
    }
    class BaseInfoDriver {
        +getAllMarketInfo() vector~MarketInfo~
        +getAllStockTypeInfo() vector~StockTypeInfo~
        +getStockWeightList(string, string, Datetime, Datetime) StockWeightList
    }
    class BlockInfoDriver {
        +getBlockList(string) vector~Block~
    }
    class H5KDataDriver {
        +H5ReadRecords(DataSet, hsize_t, hsize_t, void*)
    }
    class MySQLKDataDriver {
        +MySQLConnect* m_connect
        +_getTableName(string, string, KType) string
    }
    class SQLiteBaseInfoDriver {
        +ResourcePool~SQLiteConnect>* m_pool
    }
    class MySQLBaseInfoDriver {
        +ResourcePool~MySQLConnect>* m_pool
    }

    KDataDriver <|-- H5KDataDriver : inherits
    KDataDriver <|-- MySQLKDataDriver : inherits
    BaseInfoDriver <|-- SQLiteBaseInfoDriver : inherits
    BaseInfoDriver <|-- MySQLBaseInfoDriver : inherits
```
*Figure 1: C++ Data Driver Class Hierarchies.*

Sources: `hikyuu_cpp/hikyuu/data_driver/KDataDriver.h`, `hikyuu_cpp/hikyuu/data_driver/BaseInfoDriver.h`, `hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.h`, `hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.h`

---

## 2. BaseInfo and BlockInfo Drivers
BaseInfo drivers manage static and semi-static metadata such as exchange markets (`market`), security categories (`stocktype`), transaction calendars (`holiday`), 10-year Chinese sovereign bond rates (`zhbond10`), historical financial data, and equity split/dividend rights (`stkweight`).

### SQLite and MySQL BaseInfo Implementations
- **`SQLiteBaseInfoDriver`**: Manages lightweight embedded metadata using an internal `ResourcePool<SQLiteConnect>` initialized via parameter strings (`db`) [hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.cpp:26-41]().
- **`MySQLBaseInfoDriver`**: Handles enterprise-grade relational metadata over a `ResourcePool<MySQLConnect>` connected to a central database (`hku_base`) [hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.cpp:27-48]().
- **`BlockInfoDriver`**: Categorizes securities into user-defined or sector-based groups (e.g., industry, concept), with implementations supporting SQLite (`SQLiteBlockInfoDriver`), MySQL (`MySQLBlockInfoDriver`), and Qianlong format (`QLBlockInfoDriver`).

Sources: `hikyuu_cpp/hikyuu/data_driver/base_info/sqlite/SQLiteBaseInfoDriver.cpp`, `hikyuu_cpp/hikyuu/data_driver/base_info/mysql/MySQLBaseInfoDriver.cpp`, `hikyuu_cpp/hikyuu/data_driver/BlockInfoDriver.cpp`

---

## 3. KData Drivers and Storage Backends
KData drivers retrieve historical bar data (`KRecord`), intraday time-sharing series (`TimeLineRecord`), and tick transactions (`TransRecord`) [hikyuu_cpp/hikyuu/data_driver/KDataDriver.h:116-154]().

### Backend Comparison

| Driver Name | Storage Format | Query Strategy | Zero-Copy Support | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `hdf5` | Hierarchical Data Format (.h5) | Index/Date Range via Hyperslabs | No (Buffered copy) | High-performance local backtesting |
| `mysql` | Relational Tables (MyISAM/InnoDB) | SQL `LIMIT` / Date Range Clauses | No | Centralized multi-user deployment |
| `tdx` | Proprietary TDX Binary Files (.day, .lc5) | Direct Binary Offset Calculation | Yes (`KRecordView`) | Direct integration with local stock software files |

### HDF5 and MySQL KData Drivers
- **`H5KDataDriver`**: Maps market periods (`DAY`, `MIN`, `MIN5`, `TIMELINE`, `TRANS`) to HDF5 files using composite data types (`H5Record`, `H5IndexRecord`, `H5TimeLineRecord`, `H5TransRecord`) [hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.cpp:54-86](). It opens files in read-only mode via `Hdf5FileCloser` [hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.cpp:42-52]().
- **`MySQLKDataDriver`**: Constructs dynamic table names based on market and frequency (`_getTableName`) and executes optimized queries depending on whether the requested range is closer to the beginning or end of the table [hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.cpp:37-113]().

Sources: `hikyuu_cpp/hikyuu/data_driver/kdata/hdf5/H5KDataDriver.cpp`, `hikyuu_cpp/hikyuu/data_driver/kdata/mysql/MySQLKDataDriver.cpp`, `hikyuu_cpp/hikyuu/data_driver/KDataDriver.h`

---

## 4. Python Data Import Pipeline
The Python import pipeline extracts data from online providers (Sina, AkShare) and binary broker data sources (TDX via `pytdx`), converting and loading them into target storage targets (HDF5, MySQL, ClickHouse, SQLite).

```mermaid
graph TD
    subgraph ExternalSources["External Data Sources"]
        TDXServer["TDX HQ Server"]
        AkShare["AkShare / Sina APIs"]
    end

    subgraph PythonPipeline["Python Import Scripts"]
        PytdxCommon["common_pytdx.py"]
        DataCommon["common.py"]
        ImporterH5["pytdx_to_h5.py"]
        ImporterMySQL["pytdx_to_mysql.py"]
        ImporterCH["pytdx_to_clickhouse.py"]
    end

    subgraph CppImporters["C++ Importers"]
        H5CppImp["KDataToHdf5Importer"]
        MySQLCppImp["KDataToMySQLImporter"]
        CHCppImp["KDataToClickHouseImporter"]
    end

    subgraph StorageBackends["Storage Backends"]
        HDF5File["HDF5 Files (.h5)"]
        MySQLDB["MySQL Database"]
        CHDB["ClickHouse Database"]
    end

    TDXServer --> PytdxCommon
    AkShare --> DataCommon
    PytdxCommon --> ImporterH5
    PytdxCommon --> ImporterMySQL
    PytdxCommon --> ImporterCH
    
    ImporterH5 --> H5CppImp
    ImporterMySQL --> MySQLCppImp
    ImporterCH --> CHCppImp

    H5CppImp --> HDF5File
    MySQLCppImp --> MySQLDB
    CHCppImp --> CHDB
```
*Figure 2: Data Import Pipeline and Ingestion Flow.*

### Core Import Modules and Utilities
- **`hikyuu.data.common`**: Defines market constants (`MARKET`, `MARKETID`, `STOCKTYPE`), security type filters (`get_stktype_list`), and robust scrapers for exchange stock lists and funds using `akshare` [hikyuu/data/common.py:33-90]().
- **`hikyuu.data.common_mysql` / `common_sqlite3` / `common_clickhouse`**: Manage database creation, incremental version upgrades via SQL script directories (`mysql_upgrade/`, `sqlite_upgrade/`), and holiday calendar synchronization (`get_new_holidays`) [hikyuu/data/common_mysql.py:60-98]().
- **Inbound Execution Scripts**: Scripts such as `pytdx_to_h5.py`, `pytdx_to_mysql.py`, and `pytdx_to_clickhouse.py` orchestrate multi-threading or sequential execution to synchronize stock names (`import_stock_name`), index codes (`import_index_name`), and high-frequency history bars into the target storage engines [hikyuu/data/pytdx_to_h5.py:55-165]().

Sources: `hikyuu/data/pytdx_to_h5.py`, `hikyuu/data/pytdx_to_mysql.py`, `hikyuu/data/pytdx_to_clickhouse.py`, `hikyuu/data/common.py`, `hikyuu/data/common_mysql.py`

---

# Page: Trading System

# Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/trade_portfolio/portfolio.rst](docs/en/trade_portfolio/portfolio.rst)
- [docs/en/trade_sys/system.rst](docs/en/trade_sys/system.rst)
- [docs/zh/trade_portfolio/portfolio.rst](docs/zh/trade_portfolio/portfolio.rst)
- [docs/zh/trade_sys/system.rst](docs/zh/trade_sys/system.rst)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.cpp](hikyuu_cpp/hikyuu/trade_sys/system/System.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.h](hikyuu_cpp/hikyuu/trade_sys/system/System.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp)
- [hikyuu_pywrap/trade_sys/_System.cpp](hikyuu_pywrap/trade_sys/_System.cpp)

</details>



## Purpose and Scope

The Trading System module forms the core of the Hikyuu quantitative trading framework, providing the infrastructure for strategy development, multi-strategy portfolio management, asset allocation, and trade execution. It implements a modular architecture where trading strategies are built from independent, interchangeable components such as technical signals, position sizing, risk management, and market filters.

As a parent page, this document provides a high-level architectural overview of the trading system. For in-depth technical details, implementation specifics, and advanced usage, refer to the child pages:
- [Portfolio Management](#3.1)
- [Trade Management](#3.2)
- [Strategy Framework](#3.3)
- [System Components](#3.4)
- [Factors and Multi-Factor Models](#3.5)

---

## Architecture Overview

The trading system architecture bridges high-level financial concepts with precise C++ and Python code entities. Single-instrument strategies are represented by the `System` class, while multi-instrument portfolios and aggregated hierarchies are managed through `MultiSystem`.

### Diagram: System Component Mapping
```mermaid
graph TB
    subgraph "Single Strategy [System]"
        SYS["System<br/>hikyuu::System"]
        EV["Environment<br/>EnvironmentPtr"]
        CN["Condition<br/>ConditionPtr"]
        SG["Signal<br/>SignalPtr"]
        MM["Money Manager<br/>MMPtr"]
        ST["Stoploss<br/>StoplossPtr"]
        TP["Take Profit<br/>StoplossPtr"]
        PG["Profit Goal<br/>PGPtr"]
        SP["Slippage<br/>SlippagePtr"]
        TM["Account Manager<br/>TradeManagerPtr"]
    end
    
    subgraph "Portfolio Orchestration [MultiSystem]"
        MS["MultiSystem<br/>hikyuu::MultiSystem"]
        SE["Selector<br/>SelectorBase"]
        AF["Allocate Funds<br/>AllocateFundsBase"]
    end
    
    MS --> SE
    MS --> AF
    MS --> SYS
    SYS --> EV
    SYS --> CN
    SYS --> SG
    SYS --> MM
    SYS --> ST
    SYS --> TP
    SYS --> PG
    SYS --> SP
    SYS --> TM
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:38-142](), [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:83-106]()

---

## Sub-Topics and Child Pages

### 3.1 Portfolio Management
Portfolio management handles multi-strategy and multi-security allocation using `MultiSystem`. It supports three execution modes (Mode A: Signal Aggregation, Mode B: Fund Allocation, and Mode C: Shared Account Compatibility), along with custom selector algorithms (`SelectorBase`) and asset allocation engines (`AllocateFundsBase`) supporting L1, L2, and L3 hierarchies.
For details, see [Portfolio Management](#3.1).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:83](), [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:24-60]()

### 3.2 Trade Management
Trade management handles account simulation, cash and position records, execution performance metrics, and order broker integration via the `TradeManager` interface. It records all actual trades, handles capital adjustments, and maintains position valuations.
For details, see [Trade Management](#3.2).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:84-142]()

### 3.3 Strategy Framework
The strategy framework provides runtime environments, context management (`StrategyContext`), execution dispatchers (`RunSystemInStrategy`), and walk-forward optimization tools (`WalkForwardSystem`) to train, test, and validate trading strategies across historical and out-of-sample data windows.
For details, see [Strategy Framework](#3.3).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:32-40]()

### 3.4 System Components
Individual trading systems are composed of modular components that implement specific strategy responsibilities: signal generation (`SignalBase`), position sizing (`MoneyManagerBase`), risk stops (`StoplossBase`), profit targets (`ProfitGoalBase`), system validity conditions (`ConditionBase`), market environment filters (`EnvironmentBase`), and slippage models (`SlippageBase`).
For details, see [System Components](#3.4).
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.h:16-25]()

### 3.5 Factors and Multi-Factor Models
Multi-factor models evaluate and score candidate assets across cross-sections. They utilize `Factor` and `FactorSet` abstractions synthesized through `MultiFactorBase` to compute IC, ICIR, score normalizations, and filter rules that integrate directly with selection algorithms.
For details, see [Factors and Multi-Factor Models](#3.5).
Sources: [docs/en/trade_portfolio/portfolio.rst:118-120]()

---

## Execution Flow

The execution cycle governs how market data (`KData`), queries (`KQuery`), and time moments (`runMoment`) drive trading logic, signal evaluation, risk checks, and trade submission.

### Diagram: Execution Flow Mapping
```mermaid
graph LR
    subgraph "Execution Entry"
        Query["KQuery"] --> KData["KData"]
        KData --> SysRun["System::run()<br/>hikyuu::System"]
    end
    
    subgraph "Moment Processing"
        SysRun --> Moment["runMoment()<br/>MomentResult"]
        Moment --> EV["Environment Validation<br/>_environmentIsValid()"]
        Moment --> CN["Condition Validation<br/>_conditionIsValid()"]
    end
    
    subgraph "Decision & Execution"
        EV --> SG["Signal Generation<br/>shouldBuy() / shouldSell()"]
        CN --> SG
        SG --> MM["Position Sizing<br/>_getBuyNumber()"]
        MM --> SP["Slippage & Pricing<br/>_getRealBuyPrice()"]
        SP --> TM["Order Submission<br/>TradeManager::buy()"]
    end
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/system/System.cpp:52-63](), [hikyuu_cpp/hikyuu/trade_sys/system/System.h:203-213]()

---

# Page: Portfolio Management

# Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/release.md](docs/en/release.md)
- [docs/en/trade_portfolio/allocate_funds.rst](docs/en/trade_portfolio/allocate_funds.rst)
- [docs/zh/release.md](docs/zh/release.md)
- [docs/zh/trade_portfolio/allocate_funds.rst](docs/zh/trade_portfolio/allocate_funds.rst)
- [hikyuu/test/Selector.py](hikyuu/test/Selector.py)
- [hikyuu/test/SystemWeight.py](hikyuu/test/SystemWeight.py)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_FixedWeightList.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_FixedWeightList.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_MultiFactor.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_MultiFactor.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_crt.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_crt.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/EqualWeightAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/EqualWeightAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightAllocateFunds.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightAllocateFunds.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.h)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Mode.h](hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Mode.h)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Simple.cpp](hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Simple.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Simple.h](hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_Simple.h)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_WithoutAF.cpp](hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_WithoutAF.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_WithoutAF.h](hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_WithoutAF.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h](hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/FixedSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/FixedSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/SignalSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/SignalSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/SignalSelector.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/SignalSelector.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorSelector.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorSelector.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorValueSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorValueSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorValueSelector.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/logic/OperatorValueSelector.h)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/allocatefunds/test_AllocateFunds.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/allocatefunds/test_AllocateFunds.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Fixed.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Fixed.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Operator.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Operator.cpp)
- [hikyuu_pywrap/trade_sys/_AllocateFunds.cpp](hikyuu_pywrap/trade_sys/_AllocateFunds.cpp)
- [hikyuu_pywrap/trade_sys/_Selector.cpp](hikyuu_pywrap/trade_sys/_Selector.cpp)

</details>



The Portfolio Management system in Hikyuu provides multi-strategy, multi-asset orchestration by coordinating system selection (`SelectorBase`), portfolio-level fund allocation (`AllocateFundsBase`), and execution across multiple individual trading systems through the aggregate system (`MultiSystem`). 

For details on individual trading system components (signals, money management, stoploss, profit goal), see [System Components](#3.4). For trade execution and account simulation, see [Trade Management](#3.2).

## Architecture Overview and Allocation Modes

The portfolio management framework centers around `MultiSystem` (the aggregate system), which manages a collection of sub-systems, a selector, and a fund allocation engine. Portfolio-level fund allocation is structured as a three-layer pipeline (L1/L2/L3) implemented by `AllocateFundsBase` [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:69-77]().

The running mode ("A", "B", or "C") determines the overall execution semantics and is owned by `MultiSystem` and passed into every allocation hook [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:32-35]():

| Mode | Name | Sub-account Form | Rebalancing & Execution Semantics |
|------|------|------------------|-----------------------------------|
| `"A"` | Signal Aggregation (**Default**) | Independent shadow accounts per sub-system, always running | Parent account is the sole decision maker: on rebalancing days, it reads the current intent state, synthesizes a signed net target per instrument via L1 weights, and places delta orders [docs/en/trade_portfolio/allocate_funds.rst:40-46](). |
| `"B"` | Fund Allocation | Independent shadow accounts per sub-system, starting from zero and funded only by quotas | Parent account acts as the fund allocator: L1 computes each sub-system quota and calibrates shadow accounts; sub-systems trade autonomously within quotas, and the parent continuously mirrors their instructions [docs/en/trade_portfolio/allocate_funds.rst:48-53](). |
| `"C"` | Shared Account Compatibility | No shadow accounts; sub-systems trade directly on the parent real account | Compatible with legacy semantics; parent performs no L2 conversion, and AF operates as a pass-through [docs/en/trade_portfolio/allocate_funds.rst:55-58](). |

### Portfolio Management Architecture

```mermaid
graph TB
    subgraph "Aggregate Layer"
        MultiSystem["MultiSystem<br/>Aggregate System"]
        MultiSysParams["Parameters<br/>axis_mode, adjust_cycle, adjust_mode"]
    end
    
    subgraph "Selection Layer"  
        SelectorBase["SelectorBase<br/>System Selection Engine"]
        SE_Fixed["SE_Fixed<br/>Fixed Selection"]
        SE_Signal["SE_Signal<br/>Signal-based Selection"]
        SE_MultiFactor["SE_MultiFactor<br/>Multi-factor Selection"]
        SystemWeight["SystemWeight<br/>sys + weight"]
    end
    
    subgraph "Allocation Pipeline"
        AllocateFundsBase["AllocateFundsBase<br/>L1/L2/L3 Pipeline"]
        AF_EqualWeight["AF_EqualWeight<br/>Equal Weight"]
        AF_FixedWeight["AF_FixedWeight<br/>Fixed Proportions"]
        AF_MultiFactor["AF_MultiFactor<br/>Multi-Factor Weights"]
        AF_FixedAmount["AF_FixedAmount<br/>Fixed Amount Allocation"]
    end
    
    subgraph "Execution Layer"
        TM_Main["TradeManager<br/>Parent Real Account"]
        SubSystemContext["SubSystemContextList<br/>Shadow Accounts & Quotas"]
        System1["System<br/>Sub-system A"]
        System2["System<br/>Sub-system B"]
    end
    
    MultiSystem --> SelectorBase
    MultiSystem --> AllocateFundsBase
    MultiSystem --> TM_Main
    
    SelectorBase --> SE_Fixed
    SelectorBase --> SE_Signal  
    SelectorBase --> SE_MultiFactor
    SelectorBase --> SystemWeight
    
    AllocateFundsBase --> AF_EqualWeight
    AllocateFundsBase --> AF_FixedWeight
    AllocateFundsBase --> AF_MultiFactor
    AllocateFundsBase --> AF_FixedAmount
    
    MultiSystem --> SubSystemContext
    SubSystemContext --> System1
    SubSystemContext --> System2
    System1 --> TM_Main
    System2 --> TM_Main
```

Sources: [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:69-77](), [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:25-30](), [docs/en/trade_portfolio/allocate_funds.rst:9-58]()

---

## Core Components

### System Selection (`SelectorBase`)

`SelectorBase` implementations determine which candidate systems and stocks are active at any given trading moment [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:25-96](). Key virtual interfaces include:

```cpp
virtual void _calculate() = 0;
virtual SystemWeightList _getSelected(Datetime date) = 0;
virtual void _addSystem(const SYSPtr& sys);
```

- **`SE_Fixed`**: Selects all added system prototypes statically with uniform or assigned weights [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Operator.cpp:40-42]().
- **`SE_Signal`**: Selects sub-systems dynamically based on their internal signal generation [hikyuu_cpp/hikyuu/trade_sys/selector/imp/SignalSelector.h:1-25]().
- **`SE_MultiFactor`**: Combines multi-factor models (`MultiFactorBase`) and score filters (`ScoresFilterBase`) to select top-scoring securities [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:163-183]().
- **Operator Overloads**: Supports arithmetic combinations of selectors (e.g., `se1 + se2`) for complex selection logic [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Operator.cpp:40-42]().

Sources: [hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h:116-138](), [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_Operator.cpp:40-42]()

### Fund Allocation Pipeline (`AllocateFundsBase`)

Fund allocation (`AllocateFundsBase`) is partitioned into three replaceable algorithm layers executed sequentially via `allocate()` [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:9-35]():

1. **L1 System-level Allocation (`_allocate`)**: Decides nominal weights `{System: weight}` or writes real cash quotas (`contexts[i].quota`) into sub-system contexts in mode B [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:12-17]().
2. **L2 Behavior-level Conversion (`_toTargets`)**: Converts sub-system trading suggestions into executable quantities for the parent account. In mode A, target market values are synthesized as `weight × net exposure ratio × parent net assets` and executed via delta rebalancing [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:18-24]().
3. **L3 Portfolio Risk Control (`_checkRisk`)**: Clips suggestions at the portfolio dimension, enforcing limits such as single-instrument concentration caps [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:25-28]().

Built-in allocation factories include `AF_EqualWeight()`, `AF_FixedWeight()`, `AF_FixedWeightList()`, `AF_FixedAmount()`, and `AF_MultiFactor()` [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:12-17](), [docs/zh/release.md:10]().

Sources: [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:9-35](), [hikyuu_pywrap/trade_sys/_AllocateFunds.cpp:68-100]()

### Configuration Parameters

Common parameters supported by `AllocateFundsBase` include:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_single_position` | `double` | `1.0` | L3 per-instrument concentration cap (target market value $\le$ net assets $\times$ this value; $\le 0$ disables) [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:40](), [docs/en/trade_portfolio/allocate_funds.rst:129-133]() |
| `max_total_position` | `double` | `1.0` | Total budget cap across all instruments (mode A) or sub-system quotas (mode B) [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:46](), [docs/en/trade_portfolio/allocate_funds.rst:135-140]() |
| `fixed_amount` | `double` | `0.0` | Absolute pricing unit taking precedence over weights when $>0$ [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:52](), [docs/en/trade_portfolio/allocate_funds.rst:131-135]() |
| `adjust_running_sys` | `bool` | `true` | Whether to force-adjust running sub-systems to new quotas on rebalancing days in mode B [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:60](), [docs/en/trade_portfolio/allocate_funds.rst:136-143]() |

Sources: [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:37-61](), [docs/en/trade_portfolio/allocate_funds.rst:120-143]()

---

## Execution Flow and Rebalancing

### Portfolio Run Cycle

```mermaid
sequenceDiagram
    participant Client
    participant MultiSystem
    participant Selector as "SelectorBase"
    participant AF as "AllocateFundsBase" 
    participant TM as "TradeManager"
    participant Systems as "Sub-systems"
    
    Client->>MultiSystem: "run(query)"
    MultiSystem->>MultiSystem: "readyForRun()"
    
    loop "For each trading date"
        MultiSystem->>TM: "updateWithWeight(date)"
        MultiSystem->>Selector: "getSelected(date)"
        Selector-->>MultiSystem: "SystemWeightList"
        
        alt "Is adjustment / rebalancing day"
            MultiSystem->>AF: "allocate(date, tm, suggestions, contexts, query, mode)"
            AF->>AF: "L1: allocateQuota()"
            AF->>AF: "L2: allocateTargets()"
            AF->>AF: "L3: _checkRisk()"
            AF-->>MultiSystem: "Executed trade suggestions"
        end
        
        MultiSystem->>Systems: "Run sub-systems on shadow accounts"
        Systems->>TM: "Mirror or aggregate orders"
    end
```

Sources: [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h:137-151](), [docs/en/trade_portfolio/allocate_funds.rst:9-115]()

---

## Built-in Portfolio Factories

Portfolio aggregation is initialized via factory functions matching the desired operation mode:

- **`PF_SignalAggregate` / `PF_ModeA`**: Standard mode A signal aggregation portfolio.
- **`PF_ModeB`**: Mode B fund allocation portfolio with shadow account quota calibration.
- **`PF_ModeC` / `PF_WithoutAF`**: Mode C shared account compatibility portfolio without shadow accounts or L2 fund conversion.

Sources: [docs/zh/release.md:9-13](), [hikyuu_cpp/hikyuu/trade_sys/portfolio/crt/PF_WithoutAF.h]()

---

# Page: Trade Management

# Trade Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/base/index.rst](docs/en/base/index.rst)
- [docs/en/indicator/talib.rst](docs/en/indicator/talib.rst)
- [docs/en/reference.rst](docs/en/reference.rst)
- [docs/en/trade_manage/performance_indicator.rst](docs/en/trade_manage/performance_indicator.rst)
- [docs/en/trade_manage/trade_manage.rst](docs/en/trade_manage/trade_manage.rst)
- [docs/en/trade_sys/trade_sys.rst](docs/en/trade_sys/trade_sys.rst)
- [docs/zh/trade_manage/performance_indicator.rst](docs/zh/trade_manage/performance_indicator.rst)
- [docs/zh/trade_manage/trade_manage.rst](docs/zh/trade_manage/trade_manage.rst)
- [hikyuu/test/Misc.py](hikyuu/test/Misc.py)
- [hikyuu/trade_manage/__init__.py](hikyuu/trade_manage/__init__.py)
- [hikyuu/trade_manage/broker.py](hikyuu/trade_manage/broker.py)
- [hikyuu/trade_manage/broker_easytrader.py](hikyuu/trade_manage/broker_easytrader.py)
- [hikyuu/trade_manage/broker_mail.py](hikyuu/trade_manage/broker_mail.py)
- [hikyuu/trade_manage/trade.py](hikyuu/trade_manage/trade.py)
- [hikyuu/trade_sys/__init__.py](hikyuu/trade_sys/__init__.py)
- [hikyuu_cpp/hikyuu/misc.cpp](hikyuu_cpp/hikyuu/misc.cpp)
- [hikyuu_cpp/hikyuu/misc.h](hikyuu_cpp/hikyuu/misc.h)
- [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp](hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp)
- [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.h](hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.h)
- [hikyuu_cpp/hikyuu/trade_manage/BorrowRecord.cpp](hikyuu_cpp/hikyuu/trade_manage/BorrowRecord.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/CostRecord.cpp](hikyuu_cpp/hikyuu/trade_manage/CostRecord.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/FundsRecord.cpp](hikyuu_cpp/hikyuu/trade_manage/FundsRecord.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/FundsRecord.h](hikyuu_cpp/hikyuu/trade_manage/FundsRecord.h)
- [hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.cpp](hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.h](hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.h)
- [hikyuu_cpp/hikyuu/trade_manage/Performance.cpp](hikyuu_cpp/hikyuu/trade_manage/Performance.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/Performance.h](hikyuu_cpp/hikyuu/trade_manage/Performance.h)
- [hikyuu_cpp/hikyuu/trade_manage/PositionExtInfo.h](hikyuu_cpp/hikyuu/trade_manage/PositionExtInfo.h)
- [hikyuu_cpp/hikyuu/trade_manage/PositionRecord.cpp](hikyuu_cpp/hikyuu/trade_manage/PositionRecord.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/PositionRecord.h](hikyuu_cpp/hikyuu/trade_manage/PositionRecord.h)
- [hikyuu_cpp/hikyuu/trade_manage/RecordCompare.h](hikyuu_cpp/hikyuu/trade_manage/RecordCompare.h)
- [hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp](hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/TradeManager.h](hikyuu_cpp/hikyuu/trade_manage/TradeManager.h)
- [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.cpp](hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h](hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h)
- [hikyuu_cpp/hikyuu/trade_manage/TradeRecord.cpp](hikyuu_cpp/hikyuu/trade_manage/TradeRecord.cpp)
- [hikyuu_cpp/hikyuu/trade_manage/TradeRecord.h](hikyuu_cpp/hikyuu/trade_manage/TradeRecord.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/SystemPart.cpp](hikyuu_cpp/hikyuu/trade_sys/system/SystemPart.cpp)
- [hikyuu_cpp/unit_test/hikyuu/strategy/test_BrokerTradeManager.cpp](hikyuu_cpp/unit_test/hikyuu/strategy/test_BrokerTradeManager.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_manage/test_Performance.cpp](hikyuu_cpp/unit_test/hikyuu/trade_manage/test_Performance.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_manage/test_PositionExtInfo.cpp](hikyuu_cpp/unit_test/hikyuu/trade_manage/test_PositionExtInfo.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_manage/test_PositionRecord.cpp](hikyuu_cpp/unit_test/hikyuu/trade_manage/test_PositionRecord.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_manage/test_TradeManager.cpp](hikyuu_cpp/unit_test/hikyuu/trade_manage/test_TradeManager.cpp)
- [hikyuu_pywrap/_misc.cpp](hikyuu_pywrap/_misc.cpp)
- [hikyuu_pywrap/gil_policy.h](hikyuu_pywrap/gil_policy.h)
- [hikyuu_pywrap/trade_manage/_BorrowRecord.cpp](hikyuu_pywrap/trade_manage/_BorrowRecord.cpp)
- [hikyuu_pywrap/trade_manage/_OrderBroker.cpp](hikyuu_pywrap/trade_manage/_OrderBroker.cpp)
- [hikyuu_pywrap/trade_manage/_Performance.cpp](hikyuu_pywrap/trade_manage/_Performance.cpp)
- [hikyuu_pywrap/trade_manage/_PositionRecord.cpp](hikyuu_pywrap/trade_manage/_PositionRecord.cpp)
- [hikyuu_pywrap/trade_manage/_TradeManager.cpp](hikyuu_pywrap/trade_manage/_TradeManager.cpp)
- [hikyuu_pywrap/trade_manage/_TradeRecord.cpp](hikyuu_pywrap/trade_manage/_TradeRecord.cpp)

</details>



The Trade Management system handles trade execution, account simulation, and order broker integration within the Hikyuu framework. This system provides the core mechanism for executing buy/sell operations, maintaining account state, and interfacing with external trading platforms.

The system supports three primary modes of operation:
- **Simulation Mode**: Using `TradeManager` for backtesting with full position and cash tracking [hikyuu_cpp/hikyuu/trade_manage/TradeManager.h:36-487]()
- **Live Trading Mode**: Using `BrokerTradeManager` that synchronizes with real broker accounts [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:25-119]()
- **Walk-Forward Mode**: Using `WalkForwardTradeManager` for time-controlled strategy optimization

For higher-level portfolio management and multi-strategy coordination, see [Portfolio Management](#3.1).

## System Architecture

The Trade Management system is built around the `TradeManagerBase` abstract class, which defines the interface for all trade management functionality. Multiple concrete implementations provide different execution modes.

### TradeManager Hierarchy

```mermaid
classDiagram
    class TradeManagerBase {
        <<abstract>>
        +name() string
        +precision() int
        +costFunc() TradeCostPtr
        +buy()
        +sell()
        +sellShort()
        +buyShort()
        +checkin()
        +checkout()
        +getPosition()
        +getFunds()
        +cash()
        +currentCash()
        +getTradeList()
        +getPositionList()
        +regBroker()
        +fetchAssetInfoFromBroker()
    }
    
    class TradeManager {
        -m_init_datetime: Datetime
        -m_init_cash: price_t
        -m_cash: price_t
        -m_trade_list: TradeRecordList
        -m_position: position_map_type
        -m_position_history: PositionRecordList
        -m_broker_list: list~OrderBrokerPtr~
        +buy()
        +sell()
        +updateWithWeight()
        +_saveAction()
    }
    
    class BrokerTradeManager {
        -m_datetime: Datetime
        -m_cash: price_t
        -m_position: position_map_type
        +buy()
        +sell()
        +fetchAssetInfoFromBroker()
    }
    
    class WalkForwardTradeManager {
        -m_tm: TMPtr
        -m_run_start: Datetime
        +buy()
        +sell()
    }
    
    class TradeCostBase {
        <<abstract>>
        +getBuyCost()
        +getSellCost()
        +getBorrowCashCost()
        +getReturnCashCost()
    }
    
    class OrderBrokerBase {
        <<abstract>>
        +buy()
        +sell()
        +_buy()
        +_sell()
        +getAssetInfo()
        +_getAssetInfo()
    }
    
    TradeManagerBase <|-- TradeManager : "inherits"
    TradeManagerBase <|-- BrokerTradeManager : "inherits"
    TradeManagerBase <|-- WalkForwardTradeManager : "inherits"
    TradeManagerBase --> TradeCostBase : "uses"
    TradeManagerBase --> OrderBrokerBase : "registers"
    WalkForwardTradeManager --> TradeManagerBase : "wraps"
```

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h:35-180](), [hikyuu_cpp/hikyuu/trade_manage/TradeManager.h:36-186](), [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:25-119]()

### Trade Record Types

```mermaid
classDiagram
    class TradeRecord {
        +stock: Stock
        +datetime: Datetime
        +business: BUSINESS
        +planPrice: price_t
        +realPrice: price_t
        +goalPrice: price_t
        +number: double
        +cost: CostRecord
        +stoploss: price_t
        +cash: price_t
        +from: SystemPart
        +remark: string
    }
    
    class PositionRecord {
        +stock: Stock
        +takeDatetime: Datetime
        +cleanDatetime: Datetime
        +number: double
        +stoploss: price_t
        +goalPrice: price_t
        +totalNumber: double
        +buyMoney: price_t
        +totalCost: price_t
        +totalRisk: price_t
        +sellMoney: price_t
    }
    
    class FundsRecord {
        +cash: price_t
        +market_value: price_t
        +short_market_value: price_t
        +base_cash: price_t
        +base_asset: price_t
        +borrow_cash: price_t
        +borrow_asset: price_t
    }
    
    class CostRecord {
        +commission: price_t
        +stamptax: price_t
        +transferfee: price_t
        +others: price_t
        +total: price_t
    }
    
    class BorrowRecord {
        +stock: Stock
        +number: double
        +value: price_t
    }
    
    class LoanRecord {
        +datetime: Datetime
        +value: price_t
    }
    
    TradeRecord --> CostRecord : "contains"
    PositionRecord --> Stock : "references"
    BorrowRecord --> Stock : "references"
```

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h:10-17]()

## Core Components

### TradeManagerBase

The abstract base class defining the interface for all trade management functionality (`[hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h:35-180]`). It provides:

- Parameter management (`precision`, `support_borrow_cash`, `support_borrow_stock`)
- Trade operation definitions (`buy`, `sell`, `sellShort`, `buyShort`)
- Position and cash tracking interface
- Order broker registration (`regBroker`, `clearBroker`)
- Asset synchronization (`fetchAssetInfoFromBroker`)

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h:35-180]()

### TradeManager - Simulation Mode

The primary implementation for backtesting and simulation (`[hikyuu_cpp/hikyuu/trade_manage/TradeManager.h:36-186]`). Maintains complete transaction history and account state:

```mermaid
flowchart TD
    subgraph "TradeManagerState"
        InitCash["m_init_cash"]
        InitDate["m_init_datetime"]
        Cash["m_cash"]
        TradeList["m_trade_list"]
        Position["m_position"]
        PositionHistory["m_position_history"]
    end
    
    subgraph "CoreOperations"
        BuyOp["buy()"]
        SellOp["sell()"]
        UpdateWeight["updateWithWeight()"]
        SaveAction["_saveAction()"]
    end
    
    BuyOp --> Cash
    BuyOp --> Position
    BuyOp --> TradeList
    
    SellOp --> Cash
    SellOp --> Position
    SellOp --> PositionHistory
    SellOp --> TradeList
    
    UpdateWeight --> Position
    UpdateWeight --> TradeList
    
    SaveAction --> TradeList
```

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp:92-140](), [hikyuu_cpp/hikyuu/trade_manage/TradeManager.h:36-186]()

### BrokerTradeManager - Live Trading Mode

Specialized implementation for live trading that synchronizes with real broker accounts (`[hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:25-119]`).

```mermaid
flowchart TD
    subgraph "BrokerTradeManager"
        DateTime["m_datetime"]
        Cash["m_cash"]
        Position["m_position"]
    end
    
    subgraph "BrokerIntegration"
        FetchAsset["fetchAssetInfoFromBroker()"]
        ParseJSON["nlohmann::json parse"]
        UpdateState["Update internal state"]
    end
    
    FetchAsset --> ParseJSON
    ParseJSON --> UpdateState
    UpdateState --> DateTime
    UpdateState --> Cash
    UpdateState --> Position
```

Sources: [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:25-119]()

## Trade Execution Flow

### Simulation Mode Execution (TradeManager)

```mermaid
sequenceDiagram
    participant Client
    participant TM as TradeManager
    participant CF as TradeCostBase
    participant Broker as OrderBrokerBase

    Client->>+TM: buy(datetime, stock, realPrice, number)
    TM->>TM: Validate parameters
    TM->>TM: updateWithWeight(datetime)
    TM->>+CF: getBuyCost(datetime, stock, realPrice, number)
    CF-->>-TM: CostRecord
    TM->>TM: Update m_cash and m_position
    TM->>TM: Add to m_trade_list
    TM-->>-Client: TradeRecord
```

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp:92-140]()

## Account Simulation

The `TradeManager` provides comprehensive account simulation with cash management (`[hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp:421-763]`), margin trading support, and performance tracking via `Performance` (`[hikyuu_cpp/hikyuu/trade_manage/Performance.h:22-107]`).

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp:421-763](), [hikyuu_cpp/hikyuu/trade_manage/Performance.h:22-107]()

## Position Management

The `TradeManager` maintains current positions in `m_position` and historical closed positions in `m_position_history`. Methods like `getHoldNumber()`, `getPosition()`, and `getPositionList()` allow granular inspection.

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManager.h:36-186]()

## Trading Cost Calculation

Trading costs are delegated to `TradeCostPtr` implementations such as `TC_Zero` or `TC_FixedA`, calculating commissions, stamp taxes, and transfer fees.

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManagerBase.h:77-148]()

## Corporate Actions Handling

Corporate actions such as dividends and stock splits are processed chronologically via `updateWithWeight(datetime)`, ensuring backtest accuracy.

Sources: [hikyuu_cpp/hikyuu/trade_manage/TradeManager.cpp:355-365]()

## Order Broker Integration

Order brokers integrate through `OrderBrokerBase` (`[hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.h]`) to route orders and fetch JSON asset data (`[hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:45-119]`).

Sources: [hikyuu_cpp/hikyuu/trade_manage/OrderBrokerBase.h](), [hikyuu_cpp/hikyuu/strategy/BrokerTradeManager.cpp:45-119]()

## Performance Analysis

Performance statistics are generated using the `Performance` class (`[hikyuu_cpp/hikyuu/trade_manage/Performance.h:22-107]`), covering returns, drawdowns, Sharpe ratios, and win rates (`[docs/en/trade_manage/performance_indicator.rst:1-108]`).

Sources: [hikyuu_cpp/hikyuu/trade_manage/Performance.h:22-107](), [docs/en/trade_manage/performance_indicator.rst:1-108]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/strategy.rst](docs/en/strategy.rst)
- [docs/en/trade_portfolio/selector.rst](docs/en/trade_portfolio/selector.rst)
- [docs/zh/strategy.rst](docs/zh/strategy.rst)
- [docs/zh/trade_portfolio/selector.rst](docs/zh/trade_portfolio/selector.rst)
- [hikyuu_cpp/hikyuu/StrategyContext.cpp](hikyuu_cpp/hikyuu/StrategyContext.cpp)
- [hikyuu_cpp/hikyuu/StrategyContext.h](hikyuu_cpp/hikyuu/StrategyContext.h)
- [hikyuu_cpp/hikyuu/analysis/analysis_sys.cpp](hikyuu_cpp/hikyuu/analysis/analysis_sys.cpp)
- [hikyuu_cpp/hikyuu/analysis/analysis_sys.h](hikyuu_cpp/hikyuu/analysis/analysis_sys.h)
- [hikyuu_cpp/hikyuu/analysis/combinate.cpp](hikyuu_cpp/hikyuu/analysis/combinate.cpp)
- [hikyuu_cpp/hikyuu/analysis/combinate.h](hikyuu_cpp/hikyuu/analysis/combinate.h)
- [hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.cpp](hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.cpp)
- [hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.h](hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.h)
- [hikyuu_cpp/hikyuu/strategy/Strategy.cpp](hikyuu_cpp/hikyuu/strategy/Strategy.cpp)
- [hikyuu_cpp/hikyuu/strategy/Strategy.h](hikyuu_cpp/hikyuu/strategy/Strategy.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/SystemWeight.h](hikyuu_cpp/hikyuu/trade_sys/selector/SystemWeight.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/crt/SYS_WalkForward.h](hikyuu_cpp/hikyuu/trade_sys/system/crt/SYS_WalkForward.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.cpp](hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.h](hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardTradeManager.h](hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardTradeManager.h)
- [hikyuu_cpp/unit_test/hikyuu/analysis/test_analysis_sys.cpp](hikyuu_cpp/unit_test/hikyuu/analysis/test_analysis_sys.cpp)
- [hikyuu_cpp/unit_test/hikyuu/analysis/test_combinate.cpp](hikyuu_cpp/unit_test/hikyuu/analysis/test_combinate.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_HistoryFinanceInfo.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_HistoryFinanceInfo.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StrategyContext.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StrategyContext.cpp)
- [hikyuu_cpp/unit_test/hikyuu/strategy/test_Strategy.cpp](hikyuu_cpp/unit_test/hikyuu/strategy/test_Strategy.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_MaxFundsOptimal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_MaxFundsOptimal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_PerformanceOptimal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_PerformanceOptimal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_SYS_WalkForward.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_SYS_WalkForward.cpp)
- [hikyuu_pywrap/_StrategyContext.cpp](hikyuu_pywrap/_StrategyContext.cpp)
- [hikyuu_pywrap/analysis/_analysis.cpp](hikyuu_pywrap/analysis/_analysis.cpp)
- [hikyuu_pywrap/analysis/analysis_main.cpp](hikyuu_pywrap/analysis/analysis_main.cpp)
- [hikyuu_pywrap/strategy/_Strategy.cpp](hikyuu_pywrap/strategy/_Strategy.cpp)

</details>



The Strategy Framework provides a runtime environment for executing quantitative trading strategies in real-time or simulation mode. This framework handles real-time data processing, event scheduling, trade execution, and strategy optimization through walk-forward analysis and combinatory analysis tools. For information about individual trading system components, see [System Components](#3.4). For portfolio management capabilities, see [Portfolio Management](#3.1).

## Overview

The Strategy Framework consists of several core subsystems that bridge natural language strategy concepts to concrete C++ and Python code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1[""Strategy Runtime Controller""]
        S2[""Walk-Forward Optimizer""]
        S3[""Combinatory Analysis Engine""]
    end

    subgraph "CodeEntitySpace"
        C1[""hku::Strategy<br/>hikyuu_cpp/hikyuu/strategy/Strategy.h""]
        C2[""hku::WalkForwardSystem<br/>hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.h""]
        C3[""hku::combinateIndicatorAnalysis<br/>hikyuu_cpp/hikyuu/analysis/combinate.cpp""]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
```

Sources: [hikyuu_cpp/hikyuu/strategy/Strategy.h:44-56](), [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.h](), [hikyuu_cpp/hikyuu/analysis/combinate.cpp:38-74]()

## Strategy Class and Runtime Environment

The `Strategy` class (`hku::Strategy`) serves as the main runtime controller [hikyuu_cpp/hikyuu/strategy/Strategy.h:44]() for strategy execution. It manages initialization via `StrategyContext`, handles configuration files, integrates with the global spot agent, and drives the event-loop.

```mermaid
graph TD
    subgraph "StrategyLifecycle"
        Init[""Strategy::_init()<br/>hikyuu_cpp/hikyuu/strategy/Strategy.cpp:104""]
        Start[""Strategy::start()<br/>hikyuu_cpp/hikyuu/strategy/Strategy.cpp:136""]
        Loop[""Strategy::_startEventLoop()<br/>Event Queue Polling""]
        Stop[""Strategy::stop()<br/>hikyuu_cpp/hikyuu/strategy/Strategy.cpp:188""]
    end

    Init --> Start --> Loop --> Stop
```

Sources: [hikyuu_cpp/hikyuu/strategy/Strategy.cpp:104-201](), [hikyuu_cpp/hikyuu/strategy/Strategy.h:44-124]()

## Walk-Forward Optimization System

The `WalkForwardSystem` (`hku::WalkForwardSystem`) implements adaptive strategy selection using walk-forward analysis. It relies on `OptimalSelectorBase` subclasses (such as `SE_MaxFundsOptimal` and `SE_PerformanceOptimal`) to evaluate candidate systems over rolling training windows (`train_len`) and execute them over testing windows (`test_len`).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Train[""Training Window Evaluation""]
        NL_Test[""Test Period Execution""]
    end

    subgraph "CodeEntitySpace"
        CE_Sel[""hku::OptimalSelectorBase::_calculate_parallel<br/>OptimalSelectorBase.cpp:174""]
        CE_WF[""hku::WalkForwardSystem::ensureWindows<br/>WalkForwardSystem.cpp:170""]
        CE_Perf[""hku::PerformanceOptimalSelector<br/>PerformanceOptimalSelector.cpp:17""]
    end

    NL_Train --> CE_Sel
    NL_Sel --> CE_Perf
    NL_Test --> CE_WF
```

Sources: [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.cpp:40-190](), [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.cpp:108-172](), [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.cpp:17-128]()

### Walk-Forward Parameters

| Parameter Name | C++ Class / File | Purpose | Default Value |
|----------------|------------------|---------|---------------|
| `train_len` | `WalkForwardSystem` / `OptimalSelectorBase` | Number of bars in the training window | `100` |
| `test_len` | `WalkForwardSystem` / `OptimalSelectorBase` | Number of bars in the testing window | `20` |
| `clean_hold_when_select_changed` | `WalkForwardSystem` | Clear positions when active system changes | `true` |
| `key` | `PerformanceOptimalSelector` | Performance metric used for system ranking | `"Account Avg Annual Return %"` |

Sources: [hikyuu_cpp/hikyuu/trade_sys/system/imp/WalkForwardSystem.cpp:61-70](), [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/OptimalSelectorBase.cpp:31-38](), [hikyuu_cpp/hikyuu/trade_sys/selector/imp/optimal/PerformanceOptimalSelector.cpp:17-21]()

## Strategy Execution Wrappers

### RunSystemInStrategy and RunPortfolioInStrategy

The framework provides execution wrappers (`RunSystemInStrategy` and `RunPortfolioInStrategy`) that wrap individual trading systems (`System`) or portfolios (`Portfolio`) for execution within the strategy runtime environment or live brokers.

- **`RunSystemInStrategy`**: Manages delayed order processing, broker synchronization, and query parameters for single systems.
- **`RunPortfolioInStrategy`**: Handles multi-strategy portfolio allocations, rebalancing cycles, and account synchronization across asset pools.

Sources: [hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.h](), [hikyuu_cpp/hikyuu/strategy/RunSystemInStrategy.cpp:13-94]()

## Real-Time Data Integration

The strategy runtime integrates with `GlobalSpotAgent` to receive tick and spot market data asynchronously. Callbacks registered via `onChange()` and `onReceivedSpot()` push tasks into a thread-safe event queue (`ThreadSafeQueue<event_type>`).

```mermaid
graph TD
    subgraph "DataFeed"
        Agent[""hku::GlobalSpotAgent<br/>GlobalSpotAgent.h""]
    end

    subgraph "Queue"
        TSQ[""hku::ThreadSafeQueue<event_type><br/>Strategy.h:19""]
    end

    subgraph "Execution"
        Cb[""hku::Strategy::_receivedSpot<br/>Strategy.cpp""]
    end

    Agent -->|addProcess| Cb
    Cb -->|push| TSQ
    TSQ -->|dispatch| Loop[""Event Loop""]
```

Sources: [hikyuu_cpp/hikyuu/strategy/Strategy.h:15-20](), [hikyuu_cpp/hikyuu/strategy/Strategy.cpp:152-186]()

## Strategy Analysis and Combination Tools

The analysis module provides utilities for systematic evaluation and combinatory testing of indicators and trading systems across individual stocks or blocks.

| Function | File Path | Purpose |
|----------|-----------|---------|
| `combinateIndicatorAnalysis` | `hikyuu_cpp/hikyuu/analysis/combinate.cpp:38` | Evaluates combinations of buy/sell indicators on a single security. |
| `combinateIndicatorAnalysisWithBlock` | `hikyuu_cpp/hikyuu/analysis/combinate.cpp:76` | Parallelized analysis of indicator combinations across an entire stock `Block`. |
| `analysisSystemList` | `hikyuu_cpp/hikyuu/analysis/analysis_sys.cpp:54` | Runs multiple independent system instances concurrently and compiles performance metrics. |
| `findOptimalSystem` | `hikyuu_cpp/hikyuu/analysis/analysis_sys.cpp:129` | Searches a system list for the optimal instance based on a given performance key. |

Sources: [hikyuu_cpp/hikyuu/analysis/combinate.cpp:38-153](), [hikyuu_cpp/hikyuu/analysis/analysis_sys.cpp:54-175]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/trade_sys/environment.rst](docs/en/trade_sys/environment.rst)
- [docs/en/trade_sys/money_manager.rst](docs/en/trade_sys/money_manager.rst)
- [docs/en/trade_sys/profitgoal.rst](docs/en/trade_sys/profitgoal.rst)
- [docs/en/trade_sys/signal.rst](docs/en/trade_sys/signal.rst)
- [docs/en/trade_sys/slippage.rst](docs/en/trade_sys/slippage.rst)
- [docs/en/trade_sys/stoploss.rst](docs/en/trade_sys/stoploss.rst)
- [docs/en/trade_sys/walkforward.rst](docs/en/trade_sys/walkforward.rst)
- [docs/zh/trade_sys/environment.rst](docs/zh/trade_sys/environment.rst)
- [docs/zh/trade_sys/money_manager.rst](docs/zh/trade_sys/money_manager.rst)
- [docs/zh/trade_sys/profitgoal.rst](docs/zh/trade_sys/profitgoal.rst)
- [docs/zh/trade_sys/signal.rst](docs/zh/trade_sys/signal.rst)
- [docs/zh/trade_sys/slippage.rst](docs/zh/trade_sys/slippage.rst)
- [docs/zh/trade_sys/stoploss.rst](docs/zh/trade_sys/stoploss.rst)
- [docs/zh/trade_sys/walkforward.rst](docs/zh/trade_sys/walkforward.rst)
- [hikyuu/test/Signal.py](hikyuu/test/Signal.py)
- [hikyuu/test/Stoploss.py](hikyuu/test/Stoploss.py)
- [hikyuu/test/test.py](hikyuu/test/test.py)
- [hikyuu_cpp/hikyuu/trade_sys/condition/ConditionBase.cpp](hikyuu_cpp/hikyuu/trade_sys/condition/ConditionBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/condition/ConditionBase.h](hikyuu_cpp/hikyuu/trade_sys/condition/ConditionBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/condition/imp/BoolCondition.cpp](hikyuu_cpp/hikyuu/trade_sys/condition/imp/BoolCondition.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/condition/imp/OPLineCondition.cpp](hikyuu_cpp/hikyuu/trade_sys/condition/imp/OPLineCondition.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/condition/imp/OPLineCondition.h](hikyuu_cpp/hikyuu/trade_sys/condition/imp/OPLineCondition.h)
- [hikyuu_cpp/hikyuu/trade_sys/environment/EnvironmentBase.cpp](hikyuu_cpp/hikyuu/trade_sys/environment/EnvironmentBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/environment/EnvironmentBase.h](hikyuu_cpp/hikyuu/trade_sys/environment/EnvironmentBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/environment/imp/BoolEnvironment.cpp](hikyuu_cpp/hikyuu/trade_sys/environment/imp/BoolEnvironment.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/environment/imp/TwoLineEnvironment.cpp](hikyuu_cpp/hikyuu/trade_sys/environment/imp/TwoLineEnvironment.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.cpp](hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.h](hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/profitgoal/ProfitGoalBase.h](hikyuu_cpp/hikyuu/trade_sys/profitgoal/ProfitGoalBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h](hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/BandSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/BandSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/BandSignal2.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/BandSignal2.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/BoolSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/BoolSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/CrossGoldSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/CrossGoldSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/CrossSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/CrossSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/OneSideSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/OneSideSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/SingleSignal.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/SingleSignal.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/signal/imp/SingleSignal2.cpp](hikyuu_cpp/hikyuu/trade_sys/signal/imp/SingleSignal2.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/SlippageBase.cpp](hikyuu_cpp/hikyuu/trade_sys/slippage/SlippageBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/SlippageBase.h](hikyuu_cpp/hikyuu/trade_sys/slippage/SlippageBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/build_in.h](hikyuu_cpp/hikyuu/trade_sys/slippage/build_in.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/crt/SP_TruncNormal.h](hikyuu_cpp/hikyuu/trade_sys/slippage/crt/SP_TruncNormal.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/LogNormalSlippage.cpp](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/LogNormalSlippage.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/LogNormalSlippage.h](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/LogNormalSlippage.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/NormalSlippage.cpp](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/NormalSlippage.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/NormalSlippage.h](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/NormalSlippage.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/TruncNormalSlippage.cpp](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/TruncNormalSlippage.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/TruncNormalSlippage.h](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/TruncNormalSlippage.h)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/UniformSlippage.cpp](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/UniformSlippage.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/slippage/imp/UniformSlippage.h](hikyuu_cpp/hikyuu/trade_sys/slippage/imp/UniformSlippage.h)
- [hikyuu_cpp/hikyuu/trade_sys/stoploss/StoplossBase.h](hikyuu_cpp/hikyuu/trade_sys/stoploss/StoplossBase.h)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/condition/test_Condition.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/condition/test_Condition.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/condition/test_OPLineCondition.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/condition/test_OPLineCondition.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/environment/test_Environment.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/environment/test_Environment.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/environment/test_export.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/environment/test_export.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MM_FixedCount.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MM_FixedCount.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MM_FixedCountTps.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MM_FixedCountTps.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MoneyManager.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/moneymanager/test_MoneyManager.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/signal/test_SG_Logic.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/signal/test_SG_Logic.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/signal/test_Signal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/signal/test_Signal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_LogNormal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_LogNormal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_Normal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_Normal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_TruncNormal.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_TruncNormal.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_Uniform.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_SP_Uniform.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_Slippage.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_Slippage.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_Slippage_audit.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/slippage/test_Slippage_audit.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_base.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_base.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_short.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_short.cpp)
- [hikyuu_pywrap/pybind_utils.cpp](hikyuu_pywrap/pybind_utils.cpp)
- [hikyuu_pywrap/pybind_utils.h](hikyuu_pywrap/pybind_utils.h)
- [hikyuu_pywrap/trade_sys/_Condition.cpp](hikyuu_pywrap/trade_sys/_Condition.cpp)
- [hikyuu_pywrap/trade_sys/_Environment.cpp](hikyuu_pywrap/trade_sys/_Environment.cpp)
- [hikyuu_pywrap/trade_sys/_MoneyManager.cpp](hikyuu_pywrap/trade_sys/_MoneyManager.cpp)
- [hikyuu_pywrap/trade_sys/_ProfitGoal.cpp](hikyuu_pywrap/trade_sys/_ProfitGoal.cpp)
- [hikyuu_pywrap/trade_sys/_Signal.cpp](hikyuu_pywrap/trade_sys/_Signal.cpp)
- [hikyuu_pywrap/trade_sys/_Slippage.cpp](hikyuu_pywrap/trade_sys/_Slippage.cpp)
- [hikyuu_pywrap/trade_sys/_Stoploss.cpp](hikyuu_pywrap/trade_sys/_Stoploss.cpp)

</details>



## Purpose and Scope
This page documents the modular components that make up a Hikyuu trading system (`System`). A trading system delegates its behavioral logic to specialized abstract base classes: Signal Generators (`SG`), Money Management (`MM`), System Conditions (`CN`), Market Environment (`EV`), Stop-Loss (`ST`), Profit Goals (`TP`), and Slippage Models (`SP`). Each component provides standard C++ interfaces with full Python binding support via `pybind11`, allowing custom implementations in both languages.

---

## 1. Signal Generators (`SG`)

The signal generator is responsible for evaluating market data and generating buy and sell signals. The base class `SignalBase` manages signal tables (`m_buySig`, `m_sellSig`), alternation rules, and trading objects (`KData`).

```mermaid
classDiagram
direction TB
    class SignalBase {
        #string m_name
        #KData m_kdata
        #bool m_is_python_object
        #std::map~Datetime, double~ m_buySig
        #std::map~Datetime, double~ m_sellSig
        +setTO(KData kdata)
        +shouldBuy(Datetime datetime) bool
        +shouldSell(Datetime datetime) bool
        +getBuyValue(Datetime datetime) double
        +getSellValue(Datetime datetime) double
        +_calculate(KData kdata)* void
        +_clone()* SignalPtr
        +_reset()* void
    }

    class PySignalBase {
        +_calculate(KData kdata) void
        +_clone() SignalPtr
        +_reset() void
    }

    SignalBase <|-- PySignalBase : implements
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h:24-165](), [hikyuu_pywrap/trade_sys/_Signal.cpp:15-38]()

### Key Classes and Data Flow
- **`SignalBase`**: The core C++ base class defining signal state, parameter storage via `PARAMETER_SUPPORT_WITH_CHECK`, and signal query interfaces [hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h:24-120]().
- **`PySignalBase`**: Trampoline class for Python overrides, handling GIL release policies and virtual method routing (`_calculate`, `_clone`, `_reset`) [hikyuu_pywrap/trade_sys/_Signal.cpp:15-38]().

Sources: [hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h:24-165](), [hikyuu_pywrap/trade_sys/_Signal.cpp:15-38]()

---

## 2. Money Management (`MM`)

Money managers determine position sizes (`_getBuyNumber`, `_getSellNumber`) based on account state (`TradeManager`), stock constraints, risk metrics, and price data.

```mermaid
classDiagram
direction TB
    class MoneyManagerBase {
        #string m_name
        #TradeManagerPtr m_tm
        #KQuery m_query
        #bool m_support_mult_buy_sell
        +getBuyNumber(Datetime datetime, Stock stock, price_t price, price_t risk, SystemPart from) double
        +getSellNumber(Datetime datetime, Stock stock, price_t price, price_t risk, SystemPart from) double
        +_getBuyNumber(Datetime datetime, Stock stock, price_t price, price_t risk, SystemPart from)* double
        +_getSellNumber(Datetime datetime, Stock stock, price_t price, price_t risk, SystemPart from) double
        +_clone()* MoneyManagerPtr
        +_reset() void
    }

    class PyMoneyManagerBase {
        +_getBuyNumber(...) double
        +_getSellNumber(...) double
        +_clone() MoneyManagerPtr
    }

    MoneyManagerBase <|-- PyMoneyManagerBase : implements
```
Sources: [hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.cpp:32-155](), [hikyuu_pywrap/trade_sys/_MoneyManager.cpp:14-72]()

### Key Classes and Data Flow
- **`MoneyManagerBase`**: Implements position sizing validation, `max_stock` limits, `auto_checkin` cash deposits, and force-clean position hooks when environment or condition checks fail [hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.cpp:32-125]().
- **`PyMoneyManagerBase`**: Python wrapper enabling custom position sizing logic and multi-position building flags (`support_mult_buy_sell`) [hikyuu_pywrap/trade_sys/_MoneyManager.cpp:14-72]().

Sources: [hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.cpp:32-155](), [hikyuu_pywrap/trade_sys/_MoneyManager.cpp:14-72]()

---

## 3. System Valid Conditions (`CN`)

System conditions (`ConditionBase`) evaluate whether a trading system is allowed to operate on a given date based on external indicators or rules (e.g., `CN_OPLine`).

```mermaid
classDiagram
direction TB
    class ConditionBase {
        #string m_name
        #TradeManagerPtr m_tm
        #SignalPtr m_sg
        #KData m_kdata
        +isValid(Datetime datetime) bool
        +_isValid(Datetime datetime, price_t value) bool
        +_calculate()* void
        +_clone()* ConditionPtr
        +_reset() void
    }

    class PyConditionBase {
        +_calculate() void
        +_is_valid(Datetime datetime, price_t value) bool
        +_clone() ConditionPtr
    }

    ConditionBase <|-- PyConditionBase : implements
```
Sources: [hikyuu_pywrap/trade_sys/_Condition.cpp:15-42]()

### Key Classes and Data Flow
- **`ConditionBase`**: Manages validity date lists, evaluates validity values through `_isValid`, and supports logical operator combinations (`&`, `|`, `+`, `-`, `*`, `/`) [hikyuu_pywrap/trade_sys/_Condition.cpp:45-165]().
- **`PyConditionBase`**: Trampoline class for Python-defined custom conditions [hikyuu_pywrap/trade_sys/_Condition.cpp:15-42]().

Sources: [hikyuu_pywrap/trade_sys/_Condition.cpp:15-42]()

---

## 4. Market Environment (`EV`), Stop-Loss (`ST`), Profit Goal (`TP`), and Slippage (`SP`)

Other execution and risk components follow parallel architectural patterns with their respective base classes:
- **`EnvironmentBase` (`EV`)**: Assesses overall market or sector conditions to gate system execution.
- **`StoplossBase` (`ST`)**: Computes stop-loss price thresholds to protect capital against adverse price movements.
- **`ProfitGoalBase` (`TP`)**: Determines profit target thresholds for taking gains.
- **`SlippageBase` (`SP`)**: Models execution slippage (e.g., fixed, percentage, normal distribution) to simulate realistic transaction friction.

Sources: [hikyuu/test/test.py:23-30]()

---

# Page: Factors and Multi-Factor Models

# Factors and Multi-Factor Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/trade_portfolio/mf_example.ipynb](docs/en/trade_portfolio/mf_example.ipynb)
- [docs/en/trade_portfolio/multifactor.rst](docs/en/trade_portfolio/multifactor.rst)
- [docs/en/trade_portfolio/normalize.md](docs/en/trade_portfolio/normalize.md)
- [docs/en/trade_portfolio/scfilter.md](docs/en/trade_portfolio/scfilter.md)
- [docs/zh/trade_portfolio/multifactor.rst](docs/zh/trade_portfolio/multifactor.rst)
- [docs/zh/trade_portfolio/normalize.md](docs/zh/trade_portfolio/normalize.md)
- [docs/zh/trade_portfolio/scfilter.md](docs/zh/trade_portfolio/scfilter.md)
- [hikyuu/test/Factor.py](hikyuu/test/Factor.py)
- [hikyuu/test/MultiFactor.py](hikyuu/test/MultiFactor.py)
- [hikyuu_cpp/hikyuu/factor/Factor.cpp](hikyuu_cpp/hikyuu/factor/Factor.cpp)
- [hikyuu_cpp/hikyuu/factor/Factor.h](hikyuu_cpp/hikyuu/factor/Factor.h)
- [hikyuu_cpp/hikyuu/factor/FactorSet.cpp](hikyuu_cpp/hikyuu/factor/FactorSet.cpp)
- [hikyuu_cpp/hikyuu/factor/FactorSet.h](hikyuu_cpp/hikyuu/factor/FactorSet.h)
- [hikyuu_cpp/hikyuu/indicator/crt/IC.h](hikyuu_cpp/hikyuu/indicator/crt/IC.h)
- [hikyuu_cpp/hikyuu/indicator/crt/ICIR.h](hikyuu_cpp/hikyuu/indicator/crt/ICIR.h)
- [hikyuu_cpp/hikyuu/indicator/crt/IR.h](hikyuu_cpp/hikyuu/indicator/crt/IR.h)
- [hikyuu_cpp/hikyuu/indicator/imp/IIc.cpp](hikyuu_cpp/hikyuu/indicator/imp/IIc.cpp)
- [hikyuu_cpp/hikyuu/indicator/imp/IIc.h](hikyuu_cpp/hikyuu/indicator/imp/IIc.h)
- [hikyuu_cpp/hikyuu/plugin/factor.cpp](hikyuu_cpp/hikyuu/plugin/factor.cpp)
- [hikyuu_cpp/hikyuu/plugin/factor.h](hikyuu_cpp/hikyuu/plugin/factor.h)
- [hikyuu_cpp/hikyuu/plugin/interface/DataDriverPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/DataDriverPluginInterface.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/NormalizeBase.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/NormalizeBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/NormalizeBase.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/NormalizeBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/ScoresFilerBase.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/ScoresFilerBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/ScoresFilterBase.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/ScoresFilterBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/buildin_norm.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/buildin_norm.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/buildin_scfilter.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/buildin_scfilter.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/GroupSCFilter.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/GroupSCFilter.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/MinAmountPercentSCFilter.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/MinAmountPercentSCFilter.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/PriceSCFilter.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/filter/PriceSCFilter.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/EqualWeightMultiFactor.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/EqualWeightMultiFactor.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/ICIRMultiFactor.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/ICIRMultiFactor.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/ICMultiFactor.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/ICMultiFactor.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/WeightMultiFactor.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/imp/WeightMultiFactor.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormMinMax.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormMinMax.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormQuantile.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormQuantile.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormQuantileUniform.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormQuantileUniform.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormZScore.cpp](hikyuu_cpp/hikyuu/trade_sys/multifactor/normalize/NormZScore.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/build_in.h](hikyuu_cpp/hikyuu/trade_sys/selector/build_in.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/crt/SE_MultiFactor.h](hikyuu_cpp/hikyuu/trade_sys/selector/crt/SE_MultiFactor.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/crt/SE_MultiFactor2.h](hikyuu_cpp/hikyuu/trade_sys/selector/crt/SE_MultiFactor2.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.h)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector2.cpp](hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector2.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector2.h](hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector2.h)
- [hikyuu_cpp/unit_test/hikyuu/factor/test_Factor.cpp](hikyuu_cpp/unit_test/hikyuu/factor/test_Factor.cpp)
- [hikyuu_cpp/unit_test/hikyuu/factor/test_FactorSet.cpp](hikyuu_cpp/unit_test/hikyuu/factor/test_FactorSet.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_IC.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_IC.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormMinMax.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormMinMax.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormQuantile.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormQuantile.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormZScore.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/normalize/test_NormZScore.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_GroupSCFilter.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_GroupSCFilter.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_EqualWeight.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_EqualWeight.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ICIRWeight.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ICIRWeight.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ICWeight.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ICWeight.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_Weight.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_Weight.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_SCFilter_AmountLimit.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_SCFilter_AmountLimit.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_ScoresFilterBase.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_ScoresFilterBase.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_MultiFactor.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/selector/test_SE_MultiFactor.cpp)
- [hikyuu_pywrap/factor/_Factor.cpp](hikyuu_pywrap/factor/_Factor.cpp)
- [hikyuu_pywrap/factor/_FactorSet.cpp](hikyuu_pywrap/factor/_FactorSet.cpp)
- [hikyuu_pywrap/factor/factor_main.cpp](hikyuu_pywrap/factor/factor_main.cpp)
- [hikyuu_pywrap/trade_sys/_MultiFactor.cpp](hikyuu_pywrap/trade_sys/_MultiFactor.cpp)
- [hikyuu_pywrap/trade_sys/_SCFilter.cpp](hikyuu_pywrap/trade_sys/_SCFilter.cpp)
- [hikyuu_pywrap/trade_sys/trade_sys_main.cpp](hikyuu_pywrap/trade_sys/trade_sys_main.cpp)

</details>



## Purpose and Scope
This page documents Hikyuu's quantitative factor framework, multi-factor model synthesis engine, cross-sectional evaluation pipeline, Information Coefficient (IC/ICIR) calculations, factor normalization methods, and score-based portfolio selection mechanisms. The subsystem bridges raw indicator formulas and portfolio allocation via cross-sectional analysis.

---

## 1. Factor and FactorSet Objects

The foundational building blocks of the factor framework are `Factor` (representing a single alpha factor with metadata and calculation logic) and `FactorSet` (a managed collection of factors applied across a universe of securities).

### Factor Metadata and Evaluation
A `Factor` combines an indicator formula (`Indicator`) with metadata including K-line frequency (`ktype`), adjustment type (`recover_type`), persistence flags (`need_save_value`), and security scope (`Block`) [hikyuu_cpp/hikyuu/factor/Factor.h:15-45]().

```
+-----------------------------------------------------------------+
|                       Factor                                    |
| - m_data->name: string                                          |
| - m_data->formula: Indicator                                    |
| - m_data->ktype: KQuery::KType                                  |
| - m_data->block: Block                                          |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
|             getValue(...) / getValues(...)                      |
| Evaluates formula over Stock/KData with optional date alignment |
+-----------------------------------------------------------------+
```
*Sources:* `[hikyuu_cpp/hikyuu/factor/Factor.h:15-106]()`, `[hikyuu_cpp/hikyuu/factor/Factor.cpp:89-136]()`

### FactorSet Collection Management
`FactorSet` provides a container to group multiple `Factor` objects, ensuring matching K-line types (`ktype`) and facilitating batch evaluation across stock lists [hikyuu_cpp/hikyuu/factor/FactorSet.h:16-89](). It maintains internal name indexing (`nameIndexMap`) to support name-based lookup and deduplication [hikyuu_cpp/hikyuu/factor/FactorSet.cpp:93-115]().

```mermaid
graph TD
    sub5 ["FactorSet"] --> |"add(Factor)"| sub6 ["FactorList"]
    sub5 --> |"getValues(stocks, query)"| sub7 ["vector<IndicatorList>"]
    sub6 --> sub8 ["Factor (MA5)"]
    sub6 --> sub9 ["Factor (EMA10)"]
```
*Sources:* `[hikyuu_cpp/hikyuu/factor/FactorSet.h:16-114](), [hikyuu_cpp/hikyuu/factor/FactorSet.cpp:93-146]()`

---

## 2. Multi-Factor Synthesis Engine (`MultiFactorBase`)

`MultiFactorBase` is the core base class for multi-factor synthesis models (e.g., equal weight, IC-weighted, ICIR-weighted). It aligns factor values across a reference security's calendar, executes normalization, synthesizes a composite score per stock, and produces cross-sectional score records.

### Architecture and Data Flow

```mermaid
graph TD
    sub1 ["MultiFactorBase"] --> |"setRefFactorSet"| sub2 ["FactorSet"]
    sub1 --> |"setStockList"| sub3 ["StockList"]
    sub1 --> |"_checkData()"| sub4 ["DatetimeList (m_ref_dates)"]
    sub2 --> |"getValues"| sub5 ["Raw Factor Matrix"]
    sub4 --> sub5
    sub5 --> |"NormalizeBase::normalize"| sub6 ["Normalized Factors"]
    sub6 --> |"_calculate"| sub7 ["Composite Scores / getAllScores()"]
```
*Sources:* `[hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.h:22-152](), [hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.cpp:126-181]()`

### Python Subclassing and Trampoline
Python integration is achieved via `PyMultiFactor`, allowing custom multi-factor models written in Python to override `_calculate` and `_reset` [hikyuu_pywrap/trade_sys/_MultiFactor.cpp:23-55](). GIL scoping is explicitly handled during callback execution [hikyuu_pywrap/trade_sys/_MultiFactor.cpp:44-50]().

*Sources:* `[hikyuu_pywrap/trade_sys/_MultiFactor.cpp:23-75]()`

---

## 3. Performance Metrics: IC and ICIR

Factor efficacy is evaluated using the Information Coefficient (IC) and Information Coefficient Information Ratio (ICIR).

### Information Coefficient (`IIc`)
`IIc` computes the cross-sectional correlation between a factor's values at time $t-n$ and the asset's $n$-period return at time $t$ [hikyuu_cpp/hikyuu/indicator/imp/IIc.cpp:80-120](). It supports both Pearson correlation (`detail::cross_section_pearson`) and Spearman rank correlation (`detail::cross_section_spearman`) [hikyuu_cpp/hikyuu/indicator/imp/IIc.cpp:124-142]().

```
+-----------------------------------------------------------------+
|                            IIc                                  |
| - Input: Indicator (Factor values)                              |
| - Parameters: n (return horizon), use_spearman, strict          |
+-----------------------------------------------------------------+
                                |
                                v
+-----------------------------------------------------------------+
| Cross-Sectional Evaluation:                                     |
| ALIGN(REF(ind, n)) vs ALIGN(ROCP(CLOSE(), n))                   |
+-----------------------------------------------------------------+
```
*Sources:* `[hikyuu_cpp/hikyuu/indicator/imp/IIc.h](), [hikyuu_cpp/hikyuu/indicator/imp/IIc.cpp:25-159]()`

---

## 4. Normalization and Score Filters

### Normalization (`NormalizeBase`)
Before synthesis, individual factor distributions are processed via normalizers (e.g., `NormZScore`, `NormQuantile`, `NormMinMax`) to remove scale distortions across cross-sections.

### Score Filters (`ScoresFilterBase`)
`ScoresFilterBase` and its concrete implementations (such as `GroupSCFilter`, `MinAmountPercentSCFilter`) filter cross-sectional `ScoreRecord` lists based on liquidity, industry grouping, or absolute score thresholds.

*Sources:* `[hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.h:12-145]()`

---

## 5. Portfolio Integration (`MultiFactorSelector`)

`MultiFactorSelector` connects multi-factor models to Hikyuu's trade system selector framework (`SelectorBase`). At each rebalance date, it queries the underlying `MultiFactorBase` for scores, applies filters (`ignore_null`, `ignore_le_zero`, `only_should_buy`), selects the top-$N$ securities, and allocates weights [hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.cpp:19-58, 166-177]().

```mermaid
graph TD
    sub1 ["MultiFactorSelector"] --> |"getScores"| sub2 ["MultiFactorBase"]
    sub2 --> |"ScoreRecordList"| sub3 ["filterTopN / filterOnlyShouldBuy"]
    sub3 --> |"SystemWeightList"| sub4 ["Portfolio Management"]
```
*Sources:* `[hikyuu_cpp/hikyuu/trade_sys/selector/imp/MultiFactorSelector.cpp:19-58, 166-177]()`

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)

</details>



The user interface layer in Hikyuu bridges the high-performance C++ quantitative core with interactive Python environments, Jupyter notebooks, multi-engine charting systems, and graphical data management utilities `[hikyuu_pywrap/main.cpp:84-149]()`. Through pybind11-based bindings, users can execute complex backtests, manage securities via the `StockManager` singleton, process real-time market streams, and visualize indicators or trading performance `[hikyuu/__init__.py:84-170]`.

For detailed information on specific components, refer to the following child pages:
- [Interactive Python Interface](#4.1)
- [Data Visualization](#4.2)
- [GUI Data Import System](#4.3)

---

## 4.1. Interactive Python Interface

The interactive Python interface serves as the primary gateway for users interacting with Hikyuu `[hikyuu/__init__.py:35-170]()`. When imported, the package initializes global singletons, detects whether it is running within an interactive shell or a Jupyter frontend via `in_ipython_frontend()`, and sets up C++ output redirection `[hikyuu/__init__.py:152-162]()`. The `hikyuu_init` function handles configuration loading, IPC negotiation, and preloading while releasing the Global Interpreter Lock (GIL) to prevent deadlocks during long-running startup tasks `[hikyuu_pywrap/main.cpp:159-171]()`.

Convenience variables and global K-line context objects (such as `O`, `C`, `H`, `L`, `V`, `A`, and `K`) are automatically instantiated to support concise, MATLAB-like or vectorised indicator expressions in interactive sessions `[hikyuu/__init__.py:196-206]()`.

Title: Interactive Session Initialization Flow
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserScript["UserPythonScript"]
        JupyterNotebook["JupyterFrontend"]
    end
    
    subgraph "CodeEntitySpace"
        InitFunction["hikyuu_init()"]
        StockMgr["StockManager::instance()"]
        JupyterCheck["in_ipython_frontend()"]
        RedirectIO["iodog::open()"]
    end
    
    UserScript --> InitFunction
    JupyterNotebook --> JupyterCheck
    JupyterCheck -->|True| RedirectIO
    InitFunction --> StockMgr
```
Sources: [hikyuu/__init__.py:152-170](), [hikyuu_pywrap/main.cpp:159-171]()

For details, see [Interactive Python Interface](#4.1).

---

## 4.2. Data Visualization

Hikyuu provides a unified multi-engine charting framework supporting `matplotlib`, `bokeh`, and `echarts` backends `[hikyuu/__init__.py:169-170]()`. The drawing engine manager dynamically binds plotting methods (such as `kplot()`, `iplot()`, and `sysplot()`) to core classes like `KData`, `Indicator`, `SignalBase`, and `System` based on the active backend configured via `use_draw_engine()` `[hikyuu/__init__.py:169]`.

This abstraction allows users to seamlessly switch between static publication-grade charts generated through Matplotlib and interactive web-ready dashboards without altering their core analysis code.

Title: Visualization Engine Dispatch
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ChartCommand["UserPlotCommand"]
    end
    
    subgraph "CodeEntitySpace"
        EngineSelector["use_draw_engine()"]
        MatplotlibBackend["matplotlib_draw"]
        BokehBackend["bokeh_draw"]
        EchartsBackend["echarts_draw"]
    end
    
    ChartCommand --> EngineSelector
    EngineSelector --> MatplotlibBackend
    EngineSelector --> BokehBackend
    EngineSelector --> EchartsBackend
```
Sources: [hikyuu/__init__.py:169-170](), [hikyuu_pywrap/main.cpp:52-148]()

For details, see [Data Visualization](#4.2).

---

## 4.3. GUI Data Import System

The GUI data import system and companion background utilities manage market data ingestion from external sources such as TDX, pytdx, and QMT (`xtquant`) `[hikyuu/fetcher/stock/zh_stock_a_qmt.py:11-48]`, `[hikyuu/gui/start_qmt.py:90-105]()`. Background worker threads like `CollectSpotThread` coordinate periodic polling of real-time quotes, serialize records using FlatBuffers (`create_fb_spot`), and publish updates over NNG (`pynng.Pub0`) IPC/TCP channels (`[hikyuu/gui/spot_server.py:73-94]`, `[hikyuu/gui/spot_server.py:168-192]`, `[hikyuu/gui/data/CollectSpotThread.py:35-40]()`).

These tools provide graphical interfaces and automated routines to keep local databases and shared-memory servers synchronized with live exchange feeds.

Title: Real-Time Data Ingestion Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MarketDataFeed["ExchangeQuotes"]
    end
    
    subgraph "CodeEntitySpace"
        QmtFetcher["get_spot()"]
        Parser["parse_one_result_qmt()"]
        Serializer["create_fb_spot()"]
        Publisher["get_nng_ipc_sender()"]
    end
    
    MarketDataFeed --> QmtFetcher
    QmtFetcher --> Parser
    Parser --> Serializer
    Serializer --> Publisher
```
Sources: [hikyuu/fetcher/stock/zh_stock_a_qmt.py:42-48](), [hikyuu/gui/spot_server.py:73-94](), [hikyuu/gui/spot_server.py:168-192](), [hikyuu/gui/data/CollectSpotThread.py:35-40]()

For details, see [GUI Data Import System](#4.3).

---

# Page: Interactive Python Interface

# Interactive Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/hub.rst](docs/en/hub.rst)
- [docs/zh/hub.rst](docs/zh/hub.rst)
- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/extend.py](hikyuu/extend.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/hub.py](hikyuu/hub.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu/part_bridge.py](hikyuu/part_bridge.py)
- [hikyuu/test/Condition.py](hikyuu/test/Condition.py)
- [hikyuu/test/Datetime.py](hikyuu/test/Datetime.py)
- [hikyuu/test/Environment.py](hikyuu/test/Environment.py)
- [hikyuu/test/Indicator.py](hikyuu/test/Indicator.py)
- [hikyuu/test/KData.py](hikyuu/test/KData.py)
- [hikyuu/test/MarketInfo.py](hikyuu/test/MarketInfo.py)
- [hikyuu/test/MoneyManager.py](hikyuu/test/MoneyManager.py)
- [hikyuu/test/Parameter.py](hikyuu/test/Parameter.py)
- [hikyuu/test/Part.py](hikyuu/test/Part.py)
- [hikyuu/test/ProfitGoal.py](hikyuu/test/ProfitGoal.py)
- [hikyuu/test/Slippage.py](hikyuu/test/Slippage.py)
- [hikyuu/test/Stock.py](hikyuu/test/Stock.py)
- [hikyuu/test/StockTypeInfo.py](hikyuu/test/StockTypeInfo.py)
- [hikyuu/trade_sys/trade_sys.py](hikyuu/trade_sys/trade_sys.py)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/hikyuu/part/PartRegister.cpp](hikyuu_cpp/hikyuu/part/PartRegister.cpp)
- [hikyuu_cpp/hikyuu/part/PartRegistry.cpp](hikyuu_cpp/hikyuu/part/PartRegistry.cpp)
- [hikyuu_cpp/hikyuu/part/PartRegistry.h](hikyuu_cpp/hikyuu/part/PartRegistry.h)
- [hikyuu_cpp/hikyuu/trade_manage/crt/crtTM.cpp](hikyuu_cpp/hikyuu/trade_manage/crt/crtTM.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/portfolio/build_in.cpp](hikyuu_cpp/hikyuu/trade_sys/portfolio/build_in.cpp)
- [hikyuu_cpp/tools/check_part_registration.py](hikyuu_cpp/tools/check_part_registration.py)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry.cpp](hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry.cpp)
- [hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_builtin.cpp](hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_builtin.cpp)
- [hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_create.cpp](hikyuu_cpp/unit_test/hikyuu/part/test_PartRegistry_create.cpp)
- [hikyuu_pywrap/_DataType.cpp](hikyuu_pywrap/_DataType.cpp)
- [hikyuu_pywrap/_KRecord.cpp](hikyuu_pywrap/_KRecord.cpp)
- [hikyuu_pywrap/_StockWeight.cpp](hikyuu_pywrap/_StockWeight.cpp)
- [hikyuu_pywrap/_TimeLineRecord.cpp](hikyuu_pywrap/_TimeLineRecord.cpp)
- [hikyuu_pywrap/_TransRecord.cpp](hikyuu_pywrap/_TransRecord.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)
- [hikyuu_pywrap/part/_PythonPart.cpp](hikyuu_pywrap/part/_PythonPart.cpp)

</details>



This document covers the Interactive Python Interface system of Hikyuu, which provides a Python API for quantitative trading analysis, strategy development, initialization functions, extensions, hub/part registry, and shell utilities. The interface serves as the primary entry point for users to interact with the Hikyuu framework through Python scripts, Jupyter notebooks, and interactive sessions.

For information about the underlying C++ core systems, see [Core Systems](#2). For details about data visualization capabilities, see [Data Visualization](#4.2). For GUI-based data import tools, see [GUI Data Import System](#4.3).

## System Overview

The Interactive Python Interface consists of several key components working together to expose the C++ core to Python environments:

```mermaid
graph TB
    subgraph "InteractiveInterfaceLayer"
        Interactive["hikyuu.interactive"]
        LoadFunc["load_hikyuu"]
        GlobalVars["GlobalVars"]
    end
    
    subgraph "PythonAPILayer" 
        InitModule["hikyuu.__init__.py"]
        ExtendModule["hikyuu.extend.py"]
        CoreBinding["C++ Core Bindings"]
    end
    
    subgraph "RegistryAndHub"
        PartRegistry["hikyuu.part.PartRegistry"]
        HubManager["hikyuu.hub"]
    end
    
    Interactive --> LoadFunc
    LoadFunc --> InitModule
    InitModule --> ExtendModule
    InitModule --> CoreBinding
    InitModule --> PartRegistry
    InitModule --> HubManager
    
    style Interactive fill:none
    style LoadFunc fill:none
    style GlobalVars fill:none
```

Sources: [hikyuu/interactive.py:1-29](), [hikyuu/__init__.py:35-82](), [hikyuu/hub.py:1-201]()

## Core Initialization System

The initialization pipeline starts when `hikyuu` is imported, setting up platform-specific DLL search paths on Windows (`os.add_dll_directory`) or `LD_LIBRARY_PATH` on POSIX systems [hikyuu/__init__.py:40-52](). The function `hikyuu_init` exposed via pybind11 handles low-level core initialization, while `load_hikyuu()` manages configuration loading and preloading parameters [hikyuu_pywrap/main.cpp:159-171]().

### Initialization Flow

```mermaid
graph TD
    Start["load_hikyuu"] --> CheckConfig["Config check"]
    CheckConfig --> LoadConfig["Load hikyuu.ini"]
    LoadConfig --> ParseSections["Parse Sections"]
    ParseSections --> SMInit["StockManager::init"]
    SMInit --> RegisterClean["atexit.register(hku_cleanup)"]
    
    style Start fill:none
    style SMInit fill:none
```

Sources: [hikyuu/__init__.py:87-101](), [hikyuu_pywrap/main.cpp:159-171]()

### Configuration Parameters and Cleanup

During shutdown, `hku_cleanup()` calls `StockManager.cancel_load()`, waits for data readiness, releases extra K-type threads, and unloads Python-implemented parts to prevent GIL-related deadlocks [hikyuu/__init__.py:87-101]().

Sources: [hikyuu/__init__.py:87-101]()

## Hub and Part Registry System

The hub and part registry system manages strategy components (such as indicators, signal generators, money managers) through `PartRegistry` and `hikyuu.hub` [hikyuu/hub.py:1-100](), [hikyuu/test/Part.py:20-56]().

### Registry Architecture

```mermaid
graph LR
    subgraph "RegistrySpace"
        PartRegistry["hikyuu.part.PartRegistry"]
        GetPart["hikyuu.get_part"]
        HubModel["hikyuu.hub.HubModel"]
    end
    
    PartRegistry --> GetPart
    HubModel --> PartRegistry
    
    style PartRegistry fill:none
    style GetPart fill:none
```

`PartRegistry` singleton registers all built-in and plugin-provided system parts. Users can retrieve parts dynamically using dot-notation strings like `core.ind.ma` or instantiate them via `get_part()` [hikyuu/test/Part.py:20-110]().

Sources: [hikyuu/hub.py:1-150](), [hikyuu/test/Part.py:20-120]()

## Global Context and Predefined Variables

The interactive session injects global variables and indicator wrappers into the module namespace.

### Global Indicators and Context

```mermaid
graph LR
    subgraph "GlobalContext"
        SetGlobalContext["set_global_context"]
        KVar["K"]
        OVar["O = OPEN()"]
        CVar["C = CLOSE()"]
    end
    
    SetGlobalContext --> KVar
    KVar --> OVar
    KVar --> CVar
    
    style SetGlobalContext fill:none
    style KVar fill:none
```

Global functions such as `set_global_context(stk, query)` initialize context variables (`K`, `O`, `C`, `H`, `L`, `A`, `V`) for quick interactive calculations [hikyuu/__init__.py:196-206]().

Sources: [hikyuu/__init__.py:196-206]()

## Interactive Utilities and Helper Functions

The interface supplies utilities for object serialization (`hku_save`, `hku_load`) using `pickle` [hikyuu/__init__.py:172-194](), and live market data updates through `realtime_update()` and spot server integrations [hikyuu/gui/spot_server.py:1-70]().

Sources: [hikyuu/__init__.py:172-194](), [hikyuu/gui/spot_server.py:1-70]()

## Python Extensions and Enhancements

The `hikyuu.extend` module [hikyuu/extend.py:1-20]() monkey-patches and enhances core C++ classes:
- **`Datetime` & `TimeDelta`**: Adds hash support, Python `datetime`/`date` interconversion, and flexible arithmetic operators [hikyuu/extend.py:24-156]().
- **`Query`**: Redefines constants (`Query.DAY`, `Query.WEEK`, `Query.NO_RECOVER`, etc.) and simplifies initialization [hikyuu/extend.py:160-195]().

Sources: [hikyuu/extend.py:1-195]()

## Integration with Interactive Environments

The framework detects execution contexts (Jupyter notebooks vs. standard interactive terminals) via `in_ipython_frontend()` and `in_interactive_session()` [hikyuu/__init__.py:152-162](). In Jupyter environments, standard output and error streams from C++ are redirected to Python using the `iodog` wrapper class [hikyuu/__init__.py:141-162]().

Sources: [hikyuu/__init__.py:141-162]()

## C++ Core Integration

Python bindings are compiled via pybind11 into version-specific core modules (e.g., `core38`, `core39`, `core310`) [hikyuu_pywrap/main.cpp:58-82](). Signal handling is integrated via `ipc::setInterruptChecker()` to catch `KeyboardInterrupt` (`Ctrl+C`) during long-running C++ blocking tasks [hikyuu_pywrap/main.cpp:94-102]().

Sources: [hikyuu_pywrap/main.cpp:58-102]()

---

# Page: Data Visualization

# Data Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/draw/__init__.py](hikyuu/draw/__init__.py)
- [hikyuu/draw/drawplot/__init__.py](hikyuu/draw/drawplot/__init__.py)
- [hikyuu/draw/drawplot/bokeh_draw.py](hikyuu/draw/drawplot/bokeh_draw.py)
- [hikyuu/draw/drawplot/common.py](hikyuu/draw/drawplot/common.py)
- [hikyuu/draw/drawplot/echarts_draw.py](hikyuu/draw/drawplot/echarts_draw.py)
- [hikyuu/draw/drawplot/matplotlib_draw.py](hikyuu/draw/drawplot/matplotlib_draw.py)
- [hikyuu/draw/elder.py](hikyuu/draw/elder.py)
- [hikyuu/draw/kaufman.py](hikyuu/draw/kaufman.py)
- [hikyuu/draw/volume.py](hikyuu/draw/volume.py)

</details>



The Hikyuu data visualization system provides multi-engine charting capabilities for financial data analysis. The system implements a unified API across matplotlib, bokeh, and echarts backends, with dynamic method injection into core Hikyuu classes for seamless integration.

## Multi-Engine Architecture

The visualization system uses a plugin-based architecture where drawing engines can be switched at runtime. The `g_draw_engine` global variable tracks the current engine, and functions route to engine-specific implementations.

**Core Architecture Diagram**
```mermaid
graph TD
    subgraph "Engine Management"
        engineManager["g_draw_engine"]
        useEngine["use_draw_engine()"]
        getCurrentEngine["get_current_draw_engine()"]
        setEngine["set_current_draw_engine()"]
    end

    subgraph "Engine Implementations"
        mplModule["matplotlib_draw.py"]
        bokehModule["bokeh_draw.py"]
        echartsModule["echarts_draw.py"]
    end

    subgraph "Core Class Extensions"
        KDataPlot["KData.plot, KData.kplot, KData.mkplot"]
        IndicatorPlot["Indicator.plot, Indicator.bar, Indicator.heatmap"]
        SignalPlot["SignalBase.plot"]
        SystemPlot["System.plot, System.performance, System.heatmap"]
        PortfolioPlot["Portfolio.performance, Portfolio.heatmap"]
        TMPlot["TradeManager.performance, TradeManager.heatmap"]
    end

    useEngine --> engineManager
    engineManager --> mplModule
    engineManager --> bokehModule
    engineManager --> echartsModule

    mplModule --> KDataPlot
    mplModule --> IndicatorPlot
    mplModule --> SignalPlot
    mplModule --> SystemPlot
    mplModule --> PortfolioPlot
    mplModule --> TMPlot
```

Sources: [hikyuu/draw/drawplot/__init__.py:79-155](), [hikyuu/draw/drawplot/matplotlib_draw.py:1-30](), [hikyuu/draw/drawplot/bokeh_draw.py:1-20]()

## Engine Implementation Details

### Dynamic Method Injection

The visualization system dynamically injects plotting methods into core classes based on the selected engine. This occurs in the `use_draw_with_*` functions:

```python
# matplotlib injection
KData.plot = mpl_kplot
KData.kplot = mpl_kplot  
KData.mkplot = mpl_mkplot

Indicator.plot = mpl_iplot
Indicator.bar = mpl_ibar
Indicator.heatmap = mpl_iheatmap

System.plot = mpl_sysplot
System.performance = mpl_sys_performance
```

**Engine Capabilities Matrix**

| Function | Matplotlib | Bokeh | ECharts | Implementation Files |
|----------|------------|-------|---------|---------------------|
| `kplot()` | ✓ | ✓ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/bokeh_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `mkplot()` | ✓ | ✗ | ✗ | [hikyuu/draw/drawplot/matplotlib_draw.py]() |
| `iplot()` | ✓ | ✓ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/bokeh_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `ibar()` | ✓ | ✓ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/bokeh_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `sgplot()` | ✓ | ✓ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/bokeh_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `sysplot()` | ✓ | ✗ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `sys_performance()` | ✓ | ✗ | ✓ | [hikyuu/draw/drawplot/matplotlib_draw.py](), [hikyuu/draw/drawplot/echarts_draw.py]() |
| `*_heatmap()` | ✓ | ✗ | ✗ | [hikyuu/draw/drawplot/matplotlib_draw.py]() |

Sources: [hikyuu/draw/drawplot/__init__.py:103-155](), [hikyuu/draw/drawplot/matplotlib_draw.py:1-1800](), [hikyuu/draw/drawplot/bokeh_draw.py:1-588](), [hikyuu/draw/drawplot/echarts_draw.py:1-633]()

## Engine Switching and Configuration

The visualization system supports runtime engine switching through the `use_draw_engine()` dispatcher function, which calls engine-specific setup functions:

```python
# Engine selection
use_draw_engine('matplotlib')  # calls use_draw_with_matplotlib()
use_draw_engine('bokeh')       # calls use_draw_with_bokeh()  
use_draw_engine('echarts')     # calls use_draw_with_echarts()
```

### Matplotlib Engine (`matplotlib_draw.py`)

The default and most feature-complete engine. Includes font configuration for Chinese display via `set_mpl_params()` and comprehensive chart types:

- **Figure Creation**: `create_one_axes_figure()`, `create_two_axes_figure()`, `create_three_axes_figure()`, `create_four_axes_figure()`
- **K-line Charts**: `kplot()` (candlestick), `mkplot()` (American OHLC lines)
- **Indicator Charts**: `iplot()` (line), `ibar()` (bar), `iheatmap()` (heatmap)
- **TongDaXin Functions**: `STICKLINE()`, `DRAWBAND()`, `DRAWLINE()`, `DRAWTEXT()`, `RGB()`

### Bokeh Engine (`bokeh_draw.py`)

Interactive web-based engine with hover tooltips and zoom functionality. Uses global variables `g_figure` and `g_axes` for state management:

- **Interactive Features**: `HoverTool`, `DatetimeTickFormatter`, zoom/pan
- **Notebook Integration**: `use_bokeh_in_notebook()` with `output_notebook()`
- **Color Translation**: `trans_color()` converts matplotlib colors to bokeh equivalents
- **Limitations**: No American K-line charts, no performance/heatmap functions

### ECharts Engine (`echarts_draw.py`)

JavaScript-based engine using pyecharts library with advanced web visualization features:

- **Grid Layouts**: `Grid()` for multi-chart arrangements
- **Interactive Elements**: Brush selection, toolbox, data zoom
- **Custom Charts**: `MultiLineTextChart` for complex text layouts
- **JavaScript Integration**: Direct JavaScript data variable injection

Sources: [hikyuu/draw/drawplot/__init__.py:79-155](), [hikyuu/draw/drawplot/matplotlib_draw.py:30-58](), [hikyuu/draw/drawplot/bokeh_draw.py:34-45](), [hikyuu/draw/drawplot/echarts_draw.py:15-97]()

## Basic Chart Creation

### Figure and Axes Management

Figures are managed through a collection of utility functions that create and manipulate figure objects:

```mermaid
flowchart TD
    createFigure["create_figure(n, figsize)"] -->|n=1| oneAxis["create_one_axes_figure()"]
    createFigure -->|n=2| twoAxes["create_two_axes_figure()"]
    createFigure -->|n=3| threeAxes["create_three_axes_figure()"]
    createFigure -->|n=4| fourAxes["create_four_axes_figure()"]
    
    gca["gca()"] -->|"Get current axis"| currentAxis
    gcf["gcf()"] -->|"Get current figure"| currentFigure
    
    showGcf["show_gcf()"] -->|"Display current figure"| render["Render to screen/notebook"]
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:60-144](), [hikyuu/draw/drawplot/__init__.py:156-191]()

### K-Line Charts

The most fundamental chart type in financial analysis is the K-line (candlestick) chart. Hikyuu provides two variants:

1. **Standard K-line Chart** (`kplot`): Traditional candlestick display
2. **American K-line Chart** (`mkplot`): Open-high-low-close lines style

```python
# Plot K-line chart of a stock
stock.get_kdata(Query(-100)).plot()  # Last 100 bars

# Or use the function directly
from hikyuu.draw import create_figure
kdata = stock.get_kdata(Query(-100))
ax = create_figure()
kplot(kdata, axes=ax)
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:229-337](), [hikyuu/draw/drawplot/bokeh_draw.py:134-223](), [hikyuu/draw/drawplot/echarts_draw.py:172-264]()

### Indicator Plots

Technical indicators can be visualized with line or bar charts:

```python
# Create and plot an indicator
from hikyuu import MA, CLOSE
kdata = stock.get_kdata(Query(-100))
ma = MA(CLOSE(kdata), 20)
ma.plot()  # Line plot
ma.bar()   # Bar plot
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:340-499](), [hikyuu/draw/drawplot/bokeh_draw.py:246-433](), [hikyuu/draw/drawplot/echarts_draw.py:313-397]()

## Advanced Visualization

### Trading Signals

Trading signals can be visualized with buy/sell markers on price charts:

```python
# Create a signal and plot it
from hikyuu import SG_Cross, MA, CLOSE
kdata = stock.get_kdata(Query(-100))
sg = SG_Cross(MA(CLOSE(), 5), MA(CLOSE(), 20))
sg.to = kdata
sg.plot()
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:653-711](), [hikyuu/draw/drawplot/bokeh_draw.py:516-583](), [hikyuu/draw/drawplot/echarts_draw.py:430-523]()

### Trading System Visualization

Complete trading systems can be visualized with price, indicators, and actual trades:

```python
# Plot a trading system
system.plot()

# Plot system performance
system.performance()
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:774-845](), [hikyuu/draw/drawplot/echarts_draw.py:430-584]()

### Performance Analysis

Performance metrics and return heatmaps provide insights into trading results:

```python
# Plot performance metrics
system.performance()

# Create a monthly returns heatmap
system.heatmap()
```

Sources: [hikyuu/draw/drawplot/matplotlib_draw.py:928-1071](), [hikyuu/draw/drawplot/echarts_draw.py:526-584]()

## Visualization Data Flow

The following diagram illustrates how data flows through the visualization system:

```mermaid
flowchart TD
    subgraph "Data Sources"
        kdata["KData (Price Data)"]
        indicator["Indicator (Technical Analysis)"]
        signals["SignalBase (Trade Signals)"]
        trades["TradeManager (Trade History)"]
    end

    subgraph "Chart Generation"
        kplot["kplot/mkplot (K-line Charts)"]
        iplot["iplot/ibar (Indicator Charts)"]
        sgplot["sgplot (Signal Charts)"]
        sysplot["sysplot (System Charts)"]
        performance["sys_performance/tm_performance"]
        heatmap["heatmap (Return Heatmaps)"]
    end

    subgraph "Rendering Engines"
        mpl["Matplotlib Renderer"]
        bokeh["Bokeh Renderer"]
        echarts["ECharts Renderer"]
    end

    kdata --> kplot
    indicator --> iplot
    signals --> sgplot
    kdata --> sysplot
    trades --> sysplot
    trades --> performance
    trades --> heatmap

    kplot --> mpl
    kplot --> bokeh
    kplot --> echarts
    
    iplot --> mpl
    iplot --> bokeh
    iplot --> echarts
    
    sgplot --> mpl
    sgplot --> bokeh
    sgplot --> echarts
    
    sysplot --> mpl
    sysplot --> echarts
    
    performance --> mpl
    performance --> echarts
    
    heatmap --> mpl
```

Sources: [hikyuu/draw/drawplot/__init__.py:32-155](), [hikyuu/draw/drawplot/matplotlib_draw.py:1-1800]()

## Specialized Visualization Modules

Hikyuu includes specialized modules for specific visualization techniques:

### Volume Analysis

The volume module provides tools for visualizing volume-price relationships:

```python
from hikyuu.draw import vl

# Draw price with volume
vl.draw(stock, Query(-100))

# Draw price with volume and MACD
vl.draw2(stock, Query(-100))
```

Sources: [hikyuu/draw/volume.py:42-122]()

### Elder Trading System

Visualization of Alexander Elder's trading system:

```python
from hikyuu.draw import el

# Draw Elder trading system chart
el.draw(stock, Query(-100))
```

Sources: [hikyuu/draw/elder.py:107-140]()

### Kaufman AMA System

Visualization of Perry J. Kaufman's Adaptive Moving Average system:

```python
from hikyuu.draw import kf

# Draw Kaufman AMA system chart
kf.draw(stock, Query(-100))
```

Sources: [hikyuu/draw/kaufman.py:43-103]()

## TradingView/TDX-Style Drawing Functions

Hikyuu provides functions similar to those in TradingView or TongDaXin (TDX) platforms:

```python
from hikyuu.draw import DRAWBAND, STICKLINE, RGB

# Draw band between two indicators
DRAWBAND(ma1, 'r', ma2, 'b', kdata=kdata)

# Draw stick lines based on condition
STICKLINE(cond, price1, price2, width=2.0, color='r', kdata=kdata)
```

These functions provide familiar drawing capabilities for users transitioning from other platforms.

Sources: [hikyuu/draw/drawplot/__init__.py:57-59](), [hikyuu/draw/drawplot/matplotlib_draw.py:1-1800]()

## Integration with Jupyter Notebooks

The visualization system integrates well with Jupyter notebooks, with special support for interactive visualization using Bokeh:

```python
from hikyuu.draw import use_draw_engine
from hikyuu.draw.drawplot import use_bokeh_in_notebook

# Setup bokeh for notebook use
use_bokeh_in_notebook(True)
use_draw_engine('bokeh')
```

Sources: [hikyuu/draw/drawplot/bokeh_draw.py:40-45](), [hikyuu/draw/drawplot/__init__.py:71-71]()

## Component Structure and Data Flow

The following diagram provides a detailed view of how the different components of the visualization system interact:

```mermaid
classDiagram
    class DrawEngine {
        +name: string
        +use_draw_engine(engine)
        +get_current_draw_engine()
    }
    
    class Figure {
        +create_figure(n, figsize)
        +gca()
        +gcf()
        +show_gcf()
    }
    
    class BasicCharts {
        +kplot(kdata, ...)
        +mkplot(kdata, ...)
        +iplot(indicator, ...)
        +ibar(indicator, ...)
    }
    
    class AdvancedCharts {
        +sgplot(sg, ...)
        +sysplot(system, ...)
        +sys_performance(system, ...)
        +tm_performance(tm, ...)
        +tm_heatmap(tm, ...)
        +sys_heatmap(system, ...)
    }
    
    class TDXCharts {
        +STICKLINE(cond, price1, price2, ...)
        +DRAWBAND(val1, color1, val2, color2, ...)
        +DRAWLINE(price1, price2, ...)
        +DRAWTEXT(price, text, ...)
    }
    
    class SpecializedModules {
        +volume
        +elder
        +kaufman
    }
    
    class HikyuuCore {
        +KData
        +Indicator
        +SignalBase
        +System
        +Portfolio
        +TradeManager
    }
    
    HikyuuCore --> DrawEngine : extends with plot methods
    DrawEngine --> Figure : manages
    DrawEngine --> BasicCharts : provides
    DrawEngine --> AdvancedCharts : provides
    DrawEngine --> TDXCharts : provides
    SpecializedModules --> DrawEngine : uses
```

Sources: [hikyuu/draw/drawplot/__init__.py:32-155](), [hikyuu/draw/__init__.py:32-65]()

## Practical Examples

Here are some common visualization examples:

1. **Basic price chart with moving averages**:
   ```python
   from hikyuu import *
   stock = get_stock("sh000001")
   kdata = stock.get_kdata(Query(-100))
   ma5 = MA(CLOSE(kdata), 5)
   ma20 = MA(CLOSE(kdata), 20)
   
   ax = create_figure()
   kdata.plot(axes=ax)
   ma5.plot(axes=ax, legend_on=True)
   ma20.plot(axes=ax, legend_on=True)
   ```

2. **Indicator comparison**:
   ```python
   from hikyuu import *
   stock = get_stock("sh000001")
   kdata = stock.get_kdata(Query(-100))
   macd = MACD(CLOSE(kdata))
   
   ax1, ax2 = create_figure(2)
   kdata.plot(axes=ax1)
   ax_draw_macd(ax2, kdata)
   ```

3. **Trading system performance visualization**:
   ```python
   from hikyuu import *
   # Assume system is a previously defined trading system
   system.run()
   system.performance()
   system.heatmap()
   ```

## Summary

The data visualization system in Hikyuu provides a flexible and comprehensive framework for visualizing financial data and analysis results. With support for multiple rendering engines and a wide range of chart types, it serves the needs of both basic and advanced users.

The system's ability to integrate with core Hikyuu objects makes visualization seamless, allowing users to quickly analyze and interpret their trading strategies and market data.

---

# Page: GUI Data Import System

# GUI Data Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu/data/hku_config_template.py](hikyuu/data/hku_config_template.py)
- [hikyuu/gui/HikyuuTDX.py](hikyuu/gui/HikyuuTDX.py)
- [hikyuu/gui/data/ImportBlockInfoTask.py](hikyuu/gui/data/ImportBlockInfoTask.py)
- [hikyuu/gui/data/ImportHistoryFinanceTask.py](hikyuu/gui/data/ImportHistoryFinanceTask.py)
- [hikyuu/gui/data/ImportPytdxTimeToH5Task.py](hikyuu/gui/data/ImportPytdxTimeToH5Task.py)
- [hikyuu/gui/data/ImportPytdxToH5Task.py](hikyuu/gui/data/ImportPytdxToH5Task.py)
- [hikyuu/gui/data/ImportPytdxTransToH5Task.py](hikyuu/gui/data/ImportPytdxTransToH5Task.py)
- [hikyuu/gui/data/ImportQmtToH5Task.py](hikyuu/gui/data/ImportQmtToH5Task.py)
- [hikyuu/gui/data/ImportTdxToH5Task.py](hikyuu/gui/data/ImportTdxToH5Task.py)
- [hikyuu/gui/data/ImportWeightToSqliteTask.py](hikyuu/gui/data/ImportWeightToSqliteTask.py)
- [hikyuu/gui/data/ImportZhBond10Task.py](hikyuu/gui/data/ImportZhBond10Task.py)
- [hikyuu/gui/data/MainWindow.py](hikyuu/gui/data/MainWindow.py)
- [hikyuu/gui/data/MainWindow.ui](hikyuu/gui/data/MainWindow.ui)
- [hikyuu/gui/data/SchedImportThread.py](hikyuu/gui/data/SchedImportThread.py)
- [hikyuu/gui/data/UsePytdxImportToH5Thread.py](hikyuu/gui/data/UsePytdxImportToH5Thread.py)
- [hikyuu/gui/data/UseQmtImportToH5Thread.py](hikyuu/gui/data/UseQmtImportToH5Thread.py)
- [hikyuu/gui/data/UseTdxImportToH5Thread.py](hikyuu/gui/data/UseTdxImportToH5Thread.py)
- [hikyuu/gui/dataserver.py](hikyuu/gui/dataserver.py)
- [hikyuu/gui/importdata.py](hikyuu/gui/importdata.py)
- [hikyuu/gui/shmserver.py](hikyuu/gui/shmserver.py)

</details>



This document describes the graphical user interface for importing market data in Hikyuu. The GUI Data Import System provides a comprehensive interface for downloading and importing financial market data from multiple sources into various storage backends. For information about the underlying data management and storage systems, see [Stock Management](#2.1) and [Database Connectivity](#2.4).

Sources: [hikyuu/gui/HikyuuTDX.py:1-45]()

## Purpose and Scope

The GUI Data Import System serves as the primary interface for data acquisition and management in Hikyuu. It handles:

- Configuration of data sources (`Pytdx` servers, `TDX` local files, `QMT` integration) [hikyuu/gui/data/MainWindow.ui:100-183]()
- Selection of storage backends (`HDF5`, `MySQL`, `ClickHouse`) [hikyuu/data/hku_config_template.py:86-105]()
- Management of import settings (quotation types, K-line types, date ranges) [hikyuu/gui/data/MainWindow.ui:32-150]()
- Execution of multi-threaded import operations [hikyuu/gui/data/UsePytdxImportToH5Thread.py:60-89]()
- Real-time progress monitoring and logging [hikyuu/gui/HikyuuTDX.py:92-100]()
- Scheduled automatic imports [hikyuu/gui/HikyuuTDX.py:37-37]()

Sources: [hikyuu/gui/HikyuuTDX.py:1-45](), [hikyuu/gui/data/MainWindow.ui:100-183](), [hikyuu/gui/data/UsePytdxImportToH5Thread.py:60-89]()

## System Architecture

The GUI Data Import System follows a layered architecture with clear separation between the user interface (`hikyuu.gui.HikyuuTDX.MyMainWindow`), threading management (`UsePytdxImportToH5Thread`, `UseTdxImportToH5Thread`), and data import tasks (`ImportPytdxToH5`, `ImportWeightToSqliteTask`).

### Main Architecture Components

```mermaid
graph TB
    subgraph "GUI Layer"
        MW["MyMainWindow<br/>hikyuu/gui/HikyuuTDX.py:136"]
        UI["Ui_MainWindow<br/>hikyuu/gui/data/MainWindow.py:26"]
        Config["ConfigParser<br/>hikyuu/gui/importdata.py:8"]
    end
    
    subgraph "Threading Layer"
        PytdxThread["UsePytdxImportToH5Thread<br/>hikyuu/gui/data/UsePytdxImportToH5Thread.py:60"]
        TdxThread["UseTdxImportToH5Thread<br/>hikyuu/gui/data/UseTdxImportToH5Thread.py:57"]
        SchedThread["SchedImportThread<br/>hikyuu/gui/HikyuuTDX.py:37"]
        CollectThread["CollectSpotThread<br/>hikyuu/gui/HikyuuTDX.py:36"]
    end
    
    subgraph "Task Layer"
        PytdxTask["ImportPytdxToH5<br/>hikyuu/gui/data/ImportPytdxToH5Task.py:45"]
        WeightTask["ImportWeightToSqliteTask<br/>hikyuu/gui/data/ImportWeightToSqliteTask.py:47"]
        FinanceTask["ImportHistoryFinanceTask<br/>hikyuu/gui/data/ImportHistoryFinanceTask.py:38"]
        BlockTask["ImportBlockInfoTask<br/>hikyuu/gui/data/UsePytdxImportToH5Thread.py:37"]
    end
    
    subgraph "Data Sources"
        PytdxAPI["TdxHq_API<br/>pytdx.hq.TdxHq_API"]
        SearchTdx["search_best_tdx()<br/>hikyuu.data.common_pytdx"]
    end
    
    subgraph "Storage Backends"
        HDF5["HDF5/SQLite<br/>sqlite3.connect()"]
        MySQL["MySQL Database<br/>mysql.connector"]
        ClickHouse["ClickHouse<br/>clickhouse_connect"]
    end
    
    MW --> UI
    MW --> Config
    MW --> PytdxThread
    MW --> TdxThread
    MW --> SchedThread
    MW --> CollectThread
    
    PytdxThread --> PytdxTask
    PytdxThread --> WeightTask
    PytdxThread --> FinanceTask
    PytdxThread --> BlockTask
    
    PytdxTask --> PytdxAPI
    PytdxThread --> SearchTdx
    
    PytdxTask --> HDF5
    PytdxTask --> MySQL
    PytdxTask --> ClickHouse
    WeightTask --> HDF5
    WeightTask --> MySQL
    WeightTask --> ClickHouse
```

Sources: [hikyuu/gui/HikyuuTDX.py:28-44](), [hikyuu/gui/data/UsePytdxImportToH5Thread.py:60-125](), [hikyuu/gui/data/ImportWeightToSqliteTask.py:47-95]()

### Data Flow and Processing Pipeline

```mermaid
graph LR
    subgraph "Configuration"
        UserConfig["ConfigParser<br/>importdata-gui.ini"]
        Template["hku_config_template<br/>hikyuu/data/hku_config_template.py:25"]
    end
    
    subgraph "Server Discovery"
        Search["search_best_tdx()<br/>hikyuu/data/common_pytdx.py:35"]
        API["TdxHq_API<br/>pytdx.hq.TdxHq_API"]
    end
    
    subgraph "Tasks Execution"
        Finance["ImportHistoryFinanceTask<br/>hikyuu/gui/data/ImportHistoryFinanceTask.py:38"]
        Weight["ImportWeightToSqliteTask<br/>hikyuu/gui/data/ImportWeightToSqliteTask.py:47"]
        KData["ImportPytdxToH5<br/>hikyuu/gui/data/ImportPytdxToH5Task.py:45"]
    end
    
    subgraph "Storage Output"
        DB["sqlite3 / mysql / clickhouse"]
    end
    
    UserConfig --> Template
    Template --> Search
    Search --> API
    API --> Finance
    API --> Weight
    API --> KData
    Finance --> DB
    Weight --> DB
    KData --> DB
```

Sources: [hikyuu/gui/data/UsePytdxImportToH5Thread.py:90-125](), [hikyuu/gui/data/ImportWeightToSqliteTask.py:61-125](), [hikyuu/data/hku_config_template.py:25-40]()

## Main GUI Components

The primary user interface is instantiated via `MyMainWindow` in `hikyuu/gui/HikyuuTDX.py`, which loads widgets defined in `Ui_MainWindow` (`hikyuu/gui/data/MainWindow.py`).

### Core Window Structure

The interface contains multiple tabs managed by `QTabWidget` (`hikyuu/gui/data/MainWindow.ui:19`):
- **Import Settings (`tab_4`)**: Language selection [hikyuu/gui/data/MainWindow.ui:32-35](), data source toggles (`pytdx_radioButton`, `tdx_radioButton`) [hikyuu/gui/data/MainWindow.ui:113-120](), and concurrent download thread counters (`use_tdx_number_spinBox`) [hikyuu/gui/data/MainWindow.ui:133-143]().
- **Storage Settings**: Selection between HDF5, MySQL, and ClickHouse backends [hikyuu/gui/data/UsePytdxImportToH5Thread.py:67-94]().
- **Execution & Monitoring**: Real-time logging via `EmittingStream` [hikyuu/gui/HikyuuTDX.py:92-101]() and progress queues.

Sources: [hikyuu/gui/HikyuuTDX.py:92-149](), [hikyuu/gui/data/MainWindow.py:26-50]()

## Data Source Configuration

Data sources are managed through configuration parameters read by `UsePytdxImportToH5Thread` and `UseTdxImportToH5Thread`.

### Pytdx Network Download
- **Best Server Discovery**: Automatically invokes `search_best_tdx()` to latency-test available servers [hikyuu/gui/data/UsePytdxImportToH5Thread.py:122]()
- **Parallelism**: Distributes market data tasks across `use_tdx_number` connections [hikyuu/gui/data/UsePytdxImportToH5Thread.py:132-142]()
- **Task Dispatch**: Spawns specific task runners such as `ImportPytdxToH5` [hikyuu/gui/data/ImportPytdxToH5Task.py:45](), `ImportWeightToSqliteTask` [hikyuu/gui/data/ImportWeightToSqliteTask.py:47](), and `ImportHistoryFinanceTask` [hikyuu/gui/data/ImportHistoryFinanceTask.py:38]().

Sources: [hikyuu/gui/data/UsePytdxImportToH5Thread.py:90-156](), [hikyuu/gui/data/ImportWeightToSqliteTask.py:47-60]()

## Storage Backend Options

The system supports multiple database targets as specified in configuration templates (`hikyuu/data/hku_config_template.py`) [hikyuu/data/hku_config_template.py:25-213]():

- **HDF5 / SQLite Backend (`hdf5_template`)**: Uses `sqlite3.connect()` for metadata/weights (`stock.db`) and HDF5 files for K-line arrays [hikyuu/data/hku_config_template.py:25-105]().
- **MySQL Backend (`mysql_template`)**: Connects via `mysql.connector` using host, port, username, and password parameters [hikyuu/data/hku_config_template.py:107-174]().
- **ClickHouse Backend (`clickhouse_template`)**: Utilizes `clickhouse_connect` for high-performance columnar data ingestion [hikyuu/data/hku_config_template.py:176-213]().

Sources: [hikyuu/gui/data/UsePytdxImportToH5Thread.py:67-95](), [hikyuu/data/hku_config_template.py:25-213]()

## Import Execution Workflow

The import execution is managed by background QThreads (`UsePytdxImportToH5Thread`, `UseTdxImportToH5Thread`) emitting status signals back to the main UI thread via `EmittingStream` and multiprocessing queues.

```mermaid
graph TD
    Start["User Clicks Start"] --> ConfigCheck["Validate Config & Dirs<br/>hikyuu/gui/importdata.py:127"]
    ConfigCheck --> ThreadInit["Spawn Import Thread<br/>UsePytdxImportToH5Thread"]
    ThreadInit --> ServerSearch["search_best_tdx()<br/>hikyuu/gui/data/UsePytdxImportToH5Thread.py:122"]
    ServerSearch --> TaskBatch["Initialize Tasks<br/>ImportPytdxToH5 / ImportWeightToSqliteTask"]
    TaskBatch --> ExecuteTasks["Run Tasks & Put Queue Messages<br/>queue.put()"]
    ExecuteTasks --> UIUpdate["Signal to Main Window<br/>message.emit()"]
```

Sources: [hikyuu/gui/HikyuuTDX.py:136-160](), [hikyuu/gui/data/UsePytdxImportToH5Thread.py:60-125](), [hikyuu/gui/importdata.py:125-159]()

Sources: [hikyuu/gui/HikyuuTDX.py:1-45](), [hikyuu/gui/data/UsePytdxImportToH5Thread.py:60-125](), [hikyuu/gui/importdata.py:125-159]()

---

# Page: Development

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

# Page: Build System and Dependencies

# Build System and Dependencies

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



## Purpose and Scope

This document details the build system architecture, external dependency management, configuration options, cross-platform compilation rules, and Python packaging workflows for the Hikyuu quantitative trading framework. It covers the xmake build specification files, `setup.py` orchestration scripts, and compiler settings required to build both the C++ core engine and its Python extension bindings.

Sources: [xmake.lua](), [setup.py]()

## Build System Architecture

Hikyuu uses **xmake** as its primary cross-platform build system. The build hierarchy is organized around a root configuration that delegates targets to sub-projects for the core C++ library, Python wrapper bindings, unit tests, and demo applications.

```mermaid
flowchart TD
    subgraph "Build_Configuration"
        ROOT["xmake.lua"] --> CORE["hikyuu_cpp/hikyuu/xmake.lua"]
        ROOT --> PYWRAP["hikyuu_pywrap/xmake.lua"]
        ROOT --> TEST["hikyuu_cpp/unit_test/xmake.lua"]
        ROOT --> DEMO["hikyuu_cpp/demo/xmake.lua"]
    end
    
    subgraph "Python_Packaging"
        ROOT --> SETUP["setup.py"]
        SETUP --> SUB["sub_setup.py"]
    end
    
    subgraph "Build_Targets"
        CORE --> TARGET_CORE["libhikyuu"]
        PYWRAP --> TARGET_PY["core.pyd/so"]
        TEST --> TARGET_TESTS["unit-test"]
        DEMO --> TARGET_DEMO["demo1"]
    end
```

Sources: [xmake.lua](), [hikyuu_cpp/hikyuu/xmake.lua](), [hikyuu_pywrap/xmake.lua](), [hikyuu_cpp/unit_test/xmake.lua](), [hikyuu_cpp/demo/xmake.lua](), [setup.py](), [sub_setup.py]()

## Build Configuration Options

The root configuration defines numerous switches and options to tailor the build features, storage engines, memory checks, and performance characteristics:

| Option Name | Default | Description |
|-------------|---------|-------------|
| `mysql` | `true` | Enable MySQL K-data engine and database drivers [xmake.lua:20-28]() |
| `hdf5` | `true` | Enable HDF5 K-data storage engine [xmake.lua:30]() |
| `sqlite` | `true` | Enable SQLite storage backend [xmake.lua:31]() |
| `tdx` | `true` | Enable TongDaXin (TDX) local K-data engine [xmake.lua:32]() |
| `sql_trace` | `false` | Enable SQL query execution tracing [xmake.lua:33]() |
| `stacktrace` | `false` | Enable assertions with stack trace information [xmake.lua:36]() |
| `spend_time` | `true` | Enable execution time instrumentation [xmake.lua:37]() |
| `feedback` | `true` | Enable sending anonymous usage feedback [xmake.lua:38]() |
| `low_precision` | `false` | Use `float` precision instead of `double` for indicators [xmake.lua:39]() |
| `log_level` | `2` | Set active logging severity level (1-6) [xmake.lua:40]() |
| `async_log` | `false` | Use asynchronous spdlog logging backend [xmake.lua:41]() |
| `leak_check` | `false` | Enable memory leak detection for tests [xmake.lua:42]() |
| `omp` | `false` | Enable OpenMP parallel execution support [xmake.lua:46]() |
| `serialize` | `true` | Enable object serialization and Python pickling [xmake.lua:55]() |
| `ta_lib` | `true` | Enable TA-Lib technical analysis wrapper integration [xmake.lua:67-80]() |
| `disable_libmysqlclient` | `false` | Bypass libmysqlclient in favor of alternative drivers [xmake.lua:64]() |

Sources: [xmake.lua:20-80]()

## Dependency Management

External dependencies are automatically fetched and resolved via xmake package management using a dedicated extern library repository (`hikyuu_extern_libs`).

```mermaid
flowchart TD
    subgraph "Repository_Source"
        REPO["hikyuu-repo\n(github.com/fasiondog/hikyuu_extern_libs)"]
    end
    
    subgraph "Package_Declarations"
        XMAKE_ROOT["xmake.lua"]
        CORE_XMAKE["hikyuu_cpp/hikyuu/xmake.lua"]
        PY_XMAKE["hikyuu_pywrap/xmake.lua"]
    end
    
    subgraph "Resolved_Packages"
        BOOST["boost"]
        FMT["fmt"]
        SPDLOG["spdlog"]
        FLATBUFFERS["flatbuffers"]
        NNG["nng"]
        SQLITE3["sqlite3"]
        MYSQL_PKG["mysql"]
        HDF5_PKG["hdf5"]
        TALIB_PKG["ta-lib"]
        PYBIND["pybind11"]
    end
    
    REPO --> XMAKE_ROOT
    XMAKE_ROOT --> BOOST
    CORE_XMAKE --> FMT
    CORE_XMAKE --> SPDLOG
    CORE_XMAKE --> FLATBUFFERS
    CORE_XMAKE --> NNG
    CORE_XMAKE --> SQLITE3
    CORE_XMAKE --> MYSQL_PKG
    CORE_XMAKE --> HDF5_PKG
    CORE_XMAKE --> TALIB_PKG
    PY_XMAKE --> PYBIND
```

Sources: [xmake.lua:140-168](), [hikyuu_cpp/hikyuu/xmake.lua:22-40](), [hikyuu_pywrap/xmake.lua:2-17]()

### Key Package Bindings

- **Boost**: Core utilities, containers, and serialization support [xmake.lua:159-168]()
- **fmt & spdlog**: High-performance logging and string formatting [hikyuu_cpp/hikyuu/xmake.lua:26]()
- **FlatBuffers & NNG**: Inter-process communication, RPC, and serialization [hikyuu_cpp/hikyuu/xmake.lua:27]()
- **Database Drivers**: `sqlite3`, `mysql`, and `hdf5` [hikyuu_cpp/hikyuu/xmake.lua:29-36]()
- **Python Bindings**: `pybind11` for seamless C++ to Python type conversion [hikyuu_pywrap/xmake.lua:2]()

Sources: [xmake.lua:140-168](), [hikyuu_cpp/hikyuu/xmake.lua:22-40](), [hikyuu_pywrap/xmake.lua:2-17]()

## Cross-Platform Support

Hikyuu configures platform-specific toolchains, compilation flags, and linking behaviors for Windows, Linux, and macOS.

```mermaid
flowchart TD
    subgraph "Platform_Dispatch"
        OS_CHECK["Platform Detection"]
        OS_CHECK -->|Windows| WIN["Windows (clang-cl / MSVC)"]
        OS_CHECK -->|Linux| LIN["Linux (GCC / Clang)"]
        OS_CHECK -->|macOS| MAC["macOS (AppleClang)"]
    end
    
    subgraph "Platform_Handling"
        WIN --> WIN_CFG["- NOMINMAX defines\n- __declspec(dllexport/dllimport)\n- /bigobj flag"]
        LIN --> LIN_CFG["- -fPIC code generation\n- Rpath $ORIGIN configuration\n- Visibility attributes"]
        MAC --> MAC_CFG["- -undefined dynamic_lookup\n- Framework CoreFoundation\n- Headerpad max install names"]
    end
```

Sources: [xmake.lua:16-18](), [hikyuu_cpp/hikyuu/xmake.lua:66-104](), [hikyuu_pywrap/xmake.lua:18-48]()

### Platform Details
- **Windows**: Uses `clang-cl` toolchain by default [xmake.lua:17](), applies `/bigobj` [hikyuu_cpp/hikyuu/xmake.lua:67](), and defines symbol export macros `HKU_API` [hikyuu_cpp/hikyuu/xmake.lua:85]().
- **Linux**: Applies Position Independent Code (`-fPIC`) [hikyuu_cpp/hikyuu/xmake.lua:91]() and sets relative `rpath` directories (`$ORIGIN`) [hikyuu_cpp/hikyuu/xmake.lua:75]().
- **macOS**: Configures `_shared` linker flags with `-Wl,-flat_namespace,-undefined,dynamic_lookup` to resolve Python symbols at runtime [hikyuu_cpp/hikyuu/xmake.lua:101]().

Sources: [xmake.lua:16-18](), [hikyuu_cpp/hikyuu/xmake.lua:66-104](), [hikyuu_pywrap/xmake.lua:18-48]()

## Python Integration

The Python extension module `core` is built as a shared library (`core.pyd` on Windows, `core.so` on Linux/macOS) [hikyuu_pywrap/xmake.lua:18-24]() and placed into the package hierarchy.

```mermaid
flowchart TB
    subgraph "Source_Files"
        CPP_SRC["hikyuu_cpp/\n(C++ Core Engine)"]
        PYWRAP_SRC["hikyuu_pywrap/\n(pybind11 Bindings)"]
    end
    
    subgraph "Build_Execution"
        XMAKE_PY["xmake build core"]
        PYTHON_CFG["Python Include / Lib Detection\n(python3-config / CONDA_PREFIX)"]
    end
    
    subgraph "Output_Artifacts"
        MODULE["core311.so / core.pyd"]
        PKG_DIR["hikyuu/cpp/"]
    end
    
    CPP_SRC --> PYWRAP_SRC
    PYWRAP_SRC --> XMAKE_PY
    PYTHON_CFG --> XMAKE_PY
    XMAKE_PY --> MODULE
    MODULE --> PKG_DIR
```

Sources: [hikyuu_pywrap/xmake.lua:4-154](), [setup.py:108-142]()

## Build Process

Build orchestration is managed via `setup.py`, which validates the environment, invokes `xmake`, and packages the output artifacts.

```mermaid
flowchart TB
    START["python setup.py build"] --> CHECK["check_xmake()"]
    CHECK --> INFO["get_current_compile_info()"]
    INFO --> HIST{"Compare with\nhistory_compile_info"}
    
    HIST -->|Changed| CLEAN["clear_with_python_changed()"]
    HIST -->|Unchanged| CONFIG["xmake f -c -y -m release ..."]
    CLEAN --> CONFIG
    
    CONFIG --> BUILD["xmake build core"]
    BUILD --> COPY["Copy Binaries to hikyuu/cpp/"]
    COPY --> DONE["Build Complete"]
```

Sources: [setup.py:16-142]()

## Common Build Commands

### Configuration and Compilation
```bash
# Build in release mode with custom parameters
python setup.py build --mode=release -j 4

# Direct xmake configuration and build
xmake f -m release --mysql=y --hdf5=y
xmake build core
```

### Testing and Cleaning
```bash
# Run unit test suite via xmake
xmake build unit-test
xmake run unit-test

# Clean build artifacts
python setup.py clean
```

Sources: [setup.py:153-182](), [hikyuu_cpp/unit_test/xmake.lua:54-146]()

## Build Artifacts and Output

The compilation pipeline outputs libraries, extensions, and headers mapped into the installation tree:
- **C++ Shared Libraries**: `libhikyuu.so`, `libhikyuu.dylib`, or `hikyuu.dll` [hikyuu_cpp/hikyuu/xmake.lua:4](), [hikyuu_pywrap/xmake.lua:141-149]()
- **Python Extension Modules**: `core{version}.so` or `core.pyd` [hikyuu_pywrap/xmake.lua:19-23](), [hikyuu_pywrap/xmake.lua:138-142]()
- **Python Package Data**: Configured via `sub_setup.py` including `.mo` translation files, initialization scripts, and third-party binaries [sub_setup.py:86-92]()

Sources: [sub_setup.py:86-92](), [hikyuu_pywrap/xmake.lua:19-154](), [.gitignore:1-31]()

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macosx.yml](.github/workflows/macosx.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [cppcheck.cppcheck](cppcheck.cppcheck)
- [docs/tools/check_docs_parity.py](docs/tools/check_docs_parity.py)
- [docs/tools/check_readme_parity.py](docs/tools/check_readme_parity.py)
- [docs/tools/cjk_allowlist.txt](docs/tools/cjk_allowlist.txt)
- [docs/tools/parity_allowlist.txt](docs/tools/parity_allowlist.txt)
- [hikyuu/examples/notebook/README.md](hikyuu/examples/notebook/README.md)
- [hikyuu/examples/notebook/en/__init__.py](hikyuu/examples/notebook/en/__init__.py)
- [hikyuu/examples/notebook/zh/README.md](hikyuu/examples/notebook/zh/README.md)
- [hikyuu/examples/notebook/zh/__init__.py](hikyuu/examples/notebook/zh/__init__.py)
- [hikyuu/test/test_init.py](hikyuu/test/test_init.py)
- [hikyuu_cpp/hikyuu/data_driver/kdata/mysql/KRecordTable.h](hikyuu_cpp/hikyuu/data_driver/kdata/mysql/KRecordTable.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/sqlite/SQLiteKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/sqlite/SQLiteKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/data_driver/kdata/sqlite/SQLiteKDataDriver.h](hikyuu_cpp/hikyuu/data_driver/kdata/sqlite/SQLiteKDataDriver.h)
- [hikyuu_cpp/unit_test/doc.h](hikyuu_cpp/unit_test/doc.h)
- [hikyuu_cpp/unit_test/hikyuu/data_driver/test_SQLiteKDataDriver.cpp](hikyuu_cpp/unit_test/hikyuu/data_driver/test_SQLiteKDataDriver.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock_extra.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock_extra.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_COUNT.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_COUNT.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MAD.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MAD.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MAX.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MAX.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MEAN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MEAN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MEDIAN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MEDIAN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MIN.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_MIN.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_QUANTILE.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_QUANTILE.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_STD.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_STD.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SUM.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_SUM.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_VAR.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_AGG_VAR.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_RANK.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_RANK.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_WITHKTYPE.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_WITHKTYPE.cpp)
- [hikyuu_cpp/unit_test/hikyuu/test_main.cpp](hikyuu_cpp/unit_test/hikyuu/test_main.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/profitgoal/test_export.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/profitgoal/test_export.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_cn.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_cn.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_ev.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_ev.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_pg.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_pg.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_st.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_st.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_tp.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_Simple_SYS_for_tp.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_sys.h](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_sys.h)
- [readme.md](readme.md)
- [readme.zh.md](readme.zh.md)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure of the Hikyuu Quant Framework. This infrastructure ensures that code changes are automatically built, tested, and validated across multiple platforms and configurations. For information about the build system itself and dependency management, see [Build System and Dependencies](#5.1).

## Overview of Hikyuu's CI/CD Architecture

Hikyuu uses GitHub Actions as its primary CI/CD platform. The project maintains workflows for Windows, Ubuntu, and macOS environments, alongside tests, static analysis (`cppcheck`), and automated documentation parity checks.

```mermaid
flowchart TD
    PR["GitHub Pull Request/
    Push to master"] --> GHA["GitHub Actions"]
    
    subgraph "CI Workflows"
        WB["win-build
        (Windows native build)"]
        UB["ubuntu-build
        (Ubuntu native build & docs)"]
        MB["macosx-build
        (macOS ARM64 build)"]
    end
    
    GHA --> WB
    GHA --> UB
    GHA --> MB
    
    UB --> CheckReg["Check Part Registration
    check_part_registration.py"]
    UB --> DocCheck["Docs Parity & Sphinx Build
    check_docs_parity.py / check_readme_parity.py"]
    
    WB --> Test["Small Tests & Python Tests"]
    UB --> Test
    MB --> Test
```

Sources: [.github/workflows/windows.yml](), [.github/workflows/ubuntu.yml](), [.github/workflows/macosx.yml]()

## Workflow Trigger Events

All CI workflows are configured to run on two specific Git events:

1. Push to the `master` branch
2. Pull requests targeting the `master` branch

This ensures that all code changes proposed through pull requests are validated before merging and the master branch remains in a consistently buildable state.

```mermaid
stateDiagram-v2
    [*] --> PullRequest: Developer creates PR
    [*] --> PushToMaster: Direct push to master
    
    PullRequest --> CITriggered: GitHub Actions detect event
    PushToMaster --> CITriggered
    
    CITriggered --> BuildsStarted: All workflows begin
    
    BuildsStarted --> BuildsSucceed: All tests pass
    BuildsStarted --> BuildsFail: Any test fails
    
    BuildsSucceed --> MergePR: For pull requests
    BuildsSucceed --> [*]: For direct pushes
    
    BuildsFail --> FixIssues: Developer notified
    FixIssues --> PullRequest: New commits
```

Sources: [.github/workflows/windows.yml:3-9](), [.github/workflows/ubuntu.yml:3-9](), [.github/workflows/macosx.yml:3-10]()

## Build Matrix Strategy

Hikyuu employs a build matrix strategy to test across multiple environments and operating systems.

| Workflow | Operating Systems | Architectures | Purpose |
|----------|-------------------|---------------|---------|
| win-build | Windows 2022, Windows 2025 | x64 | Core native build, small-test, and `test.py` |
| ubuntu-build | Ubuntu (latest) | x86_64, aarch64 | Native build, registration check, small tests, and Sphinx docs |
| macosx-build | macOS (macos-26) | arm64 | Python binding and native build checks across Python versions |

Sources: [.github/workflows/windows.yml:14-18](), [.github/workflows/ubuntu.yml:14-18](), [.github/workflows/macosx.yml:13-21]()

## Concurrency Control

To optimize resource usage, the workflows implement concurrency groups that prevent redundant builds when multiple commits are pushed in quick succession.

```mermaid
flowchart TD
    C1["Commit 1"] --> WF1["Workflow Instance 1"]
    C2["Commit 2 (shortly after)"] --> WF2["Workflow Instance 2"]
    
    WF1 --> CG{{"Concurrency Group Check"}}
    WF2 --> CG
    
    CG --> |"Same group, cancel-in-progress=true"| Cancel["Cancel older workflow"]
    Cancel --> Run["Run only newest workflow"]
```

The concurrency group is defined by a combination of GitHub references, base/head references, operating system, and architecture information.

Sources: [.github/workflows/windows.yml:20-22](), [.github/workflows/ubuntu.yml:20-22](), [.github/workflows/macosx.yml:25-27]()

## Testing Suites and Validation Scripts

The CI pipeline executes various testing suites and validation checks to guarantee framework correctness:

1. **Small Tests (`small-test`)**: Lightweight unit tests executed via XMake (`xmake r small-test`) that validate core logic without requiring heavy external databases.
2. **Python Test Suite**: Validates C++ to Python bindings using `hikyuu/test/test.py` [hikyuu_cpp/unit_test/hikyuu/test_main.cpp](), [.github/workflows/windows.yml:49-52](), [.github/workflows/ubuntu.yml:58-61](), [.github/workflows/macosx.yml:65-71]().
3. **Part Registration Check**: Ensures all system components/parts are correctly registered via `python3 hikyuu_cpp/tools/check_part_registration.py` [.github/workflows/ubuntu.yml:26-28]().
4. **Documentation Parity**: Checks structural and translation parity between English and Chinese documentation and README files using `docs/tools/check_docs_parity.py` and `docs/tools/check_readme_parity.py` [docs/tools/check_readme_parity.py:1-40](), [.github/workflows/ubuntu.yml:92-98]().
5. **Static Analysis (`cppcheck`)**: Code analysis configured via `cppcheck.cppcheck` to detect potential bugs, uninitialized variables, and style issues across core headers and plugins [cppcheck.cppcheck:1-45]().

```mermaid
flowchart TD
    BuildPass["Build Successful"] --> SmallTest["xmake r small-test"]
    BuildPass --> PyTest["python3 hikyuu/test/test.py"]
    BuildPass --> RegCheck["check_part_registration.py"]
    BuildPass --> DocChecks["check_docs_parity.py & check_readme_parity.py"]
    
    SmallTest --> CIResult["CI Status"]
    PyTest --> CIResult
    RegCheck --> CIResult
    DocChecks --> CIResult
```

Sources: [.github/workflows/ubuntu.yml:26-98](), [cppcheck.cppcheck:1-45]()

Sources: [.github/workflows/windows.yml](), [.github/workflows/ubuntu.yml](), [.github/workflows/macosx.yml](), [cppcheck.cppcheck](), [docs/tools/check_readme_parity.py]()

---

# Page: Threading and Performance

# Threading and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_utils.h.in](config_utils.h.in)
- [hikyuu_cpp/demo/thread_bench.cpp](hikyuu_cpp/demo/thread_bench.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/StyleRegression.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/StyleRegression.h)
- [hikyuu_cpp/hikyuu/trade_sys/multifactor/industry_neutralize.h](hikyuu_cpp/hikyuu/trade_sys/multifactor/industry_neutralize.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h](hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceHybridPool.h](hikyuu_cpp/hikyuu/utilities/ResourceHybridPool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceHybridVersionPool.h](hikyuu_cpp/hikyuu/utilities/ResourceHybridVersionPool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourcePool.h](hikyuu_cpp/hikyuu/utilities/ResourcePool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceTlsPool.h](hikyuu_cpp/hikyuu/utilities/ResourceTlsPool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceTlsVersionPool.h](hikyuu_cpp/hikyuu/utilities/ResourceTlsVersionPool.h)
- [hikyuu_cpp/hikyuu/utilities/ResourceVersionTraits.h](hikyuu_cpp/hikyuu/utilities/ResourceVersionTraits.h)
- [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp](hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp)
- [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.h](hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.h)
- [hikyuu_cpp/hikyuu/utilities/moFileReader.h](hikyuu_cpp/hikyuu/utilities/moFileReader.h)
- [hikyuu_cpp/hikyuu/utilities/net.h](hikyuu_cpp/hikyuu/utilities/net.h)
- [hikyuu_cpp/hikyuu/utilities/thread/FuncWrapper.h](hikyuu_cpp/hikyuu/utilities/thread/FuncWrapper.h)
- [hikyuu_cpp/hikyuu/utilities/thread/GlobalStealThreadPool.h](hikyuu_cpp/hikyuu/utilities/thread/GlobalStealThreadPool.h)
- [hikyuu_cpp/hikyuu/utilities/thread/InterruptFlag.h](hikyuu_cpp/hikyuu/utilities/thread/InterruptFlag.h)
- [hikyuu_cpp/hikyuu/utilities/thread/MQStealQueue.h](hikyuu_cpp/hikyuu/utilities/thread/MQStealQueue.h)
- [hikyuu_cpp/hikyuu/utilities/thread/MQStealThreadPool.h](hikyuu_cpp/hikyuu/utilities/thread/MQStealThreadPool.h)
- [hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h](hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h)
- [hikyuu_cpp/hikyuu/utilities/thread/StealThreadPool.h](hikyuu_cpp/hikyuu/utilities/thread/StealThreadPool.h)
- [hikyuu_cpp/hikyuu/utilities/thread/ThreadPool.h](hikyuu_cpp/hikyuu/utilities/thread/ThreadPool.h)
- [hikyuu_cpp/hikyuu/utilities/thread/ThreadSafeQueue.h](hikyuu_cpp/hikyuu/utilities/thread/ThreadSafeQueue.h)
- [hikyuu_cpp/hikyuu/utilities/thread/WorkStealQueue.h](hikyuu_cpp/hikyuu/utilities/thread/WorkStealQueue.h)
- [hikyuu_cpp/hikyuu/utilities/thread/algorithm.cpp](hikyuu_cpp/hikyuu/utilities/thread/algorithm.cpp)
- [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h](hikyuu_cpp/hikyuu/utilities/thread/algorithm.h)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_IndustryNeutralize.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_IndustryNeutralize.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ThreadSafe.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_MF_ThreadSafe.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_style_regression.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/multifactor/test_style_regression.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/thread/test_algorithm.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/thread/test_algorithm.cpp)

</details>



This document covers the threading models, parallel algorithms, resource pools, and asynchronous HTTP client utilities used in the Hikyuu Quant Framework. Hikyuu employs specialized thread pool implementations, work-stealing queues, asynchronous resource pools, and non-blocking networking primitives to parallelize computational backtests and data ingestion. For information about Python bindings, see [Python Bindings](#5.4).

---

## Thread Pool Implementations

Hikyuu provides multiple thread pool architectures tailored for uniform workloads, distributed task queues, and recursive work-stealing patterns.

### Standard Thread Pool (`ThreadPool`)

The `ThreadPool` class implements a centralized task queue model where all worker threads pull tasks from a single `ThreadSafeQueue`.

**ThreadPool Architecture and Code Entities**
```mermaid
graph LR
    Client["ClientCode"] -->|"submit(FunctionType&& f)"| m_master_work_queue["hku::ThreadPool::m_master_work_queue"]
    m_master_work_queue -->|"wait_and_pop(task)"| worker_thread["hku::ThreadPool::worker_thread"]
    worker_thread -->|"executes"| FuncWrapper["hku::FuncWrapper"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/thread/ThreadPool.h:36-195]()

### Multi-Queue Thread Pool (`MQThreadPool`)

`MQThreadPool` maintains a separate `ThreadSafeQueue` for each worker thread, reducing contention. Task submission uses load balancing to select the queue with the minimum pending tasks [hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h:131-150]().

**MQThreadPool Load Balancing**
```mermaid
graph TD
    Sub["MQThreadPool::submit"] --> FindMin["Find Minimum Queue Size"]
    FindMin --> Q0["m_queues[0]"]
    FindMin --> Q1["m_queues[1]"]
    FindMin --> Qn["m_queues[n]"]
    Q0 --> Worker0["worker_thread(0)"]
    Q1 --> Worker1["worker_thread(1)"]
    Qn --> Workern["worker_thread(n)"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h:38-232]()

### Stealing Thread Pools (`StealThreadPool` and `GlobalStealThreadPool`)

For recursive or uneven workloads, Hikyuu provides work-stealing thread pools (`StealThreadPool`, `MQStealThreadPool`, and the global singleton `GlobalStealThreadPool`). Workers push local tasks to the front of their own deque (`WorkStealQueue::push_front`) and steal from other queues when idle (`WorkStealQueue::try_steal`) [hikyuu_cpp/hikyuu/utilities/thread/WorkStealQueue.h:38-101](), [hikyuu_cpp/hikyuu/utilities/thread/StealThreadPool.h:122-160]().

**WorkStealQueue Data Flow**
```mermaid
graph TD
    Owner["OwnerThread"] -->|"push_front / try_pop"| Front["WorkStealQueue Front (LIFO)"]
    Thief["ThiefThread"] -->|"try_steal"| Back["WorkStealQueue Back (FIFO)"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/thread/WorkStealQueue.h:23-101](), [hikyuu_cpp/hikyuu/utilities/thread/GlobalStealThreadPool.h:39-142]()

---

## Parallel Algorithms and Performance Utilities

The `algorithm.h` header supplies high-level parallel iteration functions that divide work over index ranges [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h:43-147]().

### Parallel Index Ranges

`parallelIndexRange()` splits `[start, end)` into chunks based on available hardware concurrency [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h:45-73]().

**Parallel Range Distribution**
```mermaid
graph TD
    Range["parallelIndexRange(start, end, cpu_num)"] --> Concurrency["std::thread::hardware_concurrency()"]
    Concurrency --> Calc["Compute chunk size = total / cpu_num"]
    Calc --> Vector["Return std::vector<range_t>"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h:45-73]()

### Parallel Execution Functions

Functions like `parallel_for_index_void`, `parallel_for_index`, and `parallel_for_range` submit chunks to a configurable `TaskGroup` (defaulting to `MQThreadPool`) [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h:75-147]().

Sources: [hikyuu_cpp/hikyuu/utilities/thread/algorithm.h:24-147]()

---

## Resource Pools (`ResourceAsioPool`)

Hikyuu provides asynchronous resource pools (`ResourceAsioPool`, `ResourceAsioVersionPool`) designed for coroutine-based asynchronous environments using Boost.Asio [hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h:57-171]().

**Resource Pool Architecture**
```mermaid
graph TD
    Client["Coroutine / Task"] -->|"acquire() / co_spawn"| Pool["hku::ResourceAsioPool"]
    Pool -->|"Idle Queue check"| HasIdle{Has Idle Resource?}
    HasIdle -->|Yes| ReturnRes["Return ResourcePtr"]
    HasIdle -->|No| WaitQueue["Push to WaiterRegistry"]
    WaitQueue -->|"Resource returned"| Resume["Resume Coroutine"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h:57-171]()

---

## HTTP Client Utilities (`AsioHttpClient`)

`AsioHttpClient` provides a high-performance asynchronous HTTP and HTTPS client built on Boost.Beast and Boost.Asio, incorporating connection pooling via `ResourceAsioVersionPool` [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp:99-227]().

**AsioHttpClient Connection Flow**
```mermaid
graph LR
    Client["AsioHttpClient"] --> Pool["ResourceAsioVersionPool<HttpConnection>"]
    Pool -->|"Acquire socket"| Conn["HttpConnection"]
    Conn -->|"Boost.Beast HTTP/HTTPS"| Server["Remote Server"]
```
Sources: [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp:99-227]()

---

## Summary of Threading Primitives

| Component | Class Name | Description |
|-----------|------------|-------------|
| Centralized Pool | `ThreadPool` | Single shared task queue with mutex protection [hikyuu_cpp/hikyuu/utilities/thread/ThreadPool.h:36-195]() |
| Multi-Queue Pool | `MQThreadPool` | Per-worker queues with load balancing [hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h:38-232]() |
| Work-Stealing Pool | `GlobalStealThreadPool` / `StealThreadPool` | Distributed work-stealing queues for recursive tasks [hikyuu_cpp/hikyuu/utilities/thread/GlobalStealThreadPool.h:39-142]() |
| Resource Pool | `ResourceAsioPool` | Coroutine-compatible resource pool [hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h:57-171]() |
| HTTP Client | `AsioHttpClient` | Boost.Asio/Beast based asynchronous HTTP client [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp:99-227]() |

Sources: [hikyuu_cpp/hikyuu/utilities/thread/ThreadPool.h:36-195](), [hikyuu_cpp/hikyuu/utilities/thread/MQThreadPool.h:38-232](), [hikyuu_cpp/hikyuu/utilities/thread/GlobalStealThreadPool.h:39-142](), [hikyuu_cpp/hikyuu/utilities/ResourceAsioPool.h:57-171](), [hikyuu_cpp/hikyuu/utilities/http_client/AsioHttpClient.cpp:99-227]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/others.rst](docs/en/others.rst)
- [docs/en/trade_manage/OrderBroker.rst](docs/en/trade_manage/OrderBroker.rst)
- [docs/zh/others.rst](docs/zh/others.rst)
- [hikyuu/__init__.py](hikyuu/__init__.py)
- [hikyuu/fetcher/stock/zh_stock_a_qmt.py](hikyuu/fetcher/stock/zh_stock_a_qmt.py)
- [hikyuu/fetcher/stock/zh_stock_a_sina_qq.py](hikyuu/fetcher/stock/zh_stock_a_sina_qq.py)
- [hikyuu/gui/data/CollectSpotThread.py](hikyuu/gui/data/CollectSpotThread.py)
- [hikyuu/gui/data/EscapetimeThread.py](hikyuu/gui/data/EscapetimeThread.py)
- [hikyuu/gui/data/tool.py](hikyuu/gui/data/tool.py)
- [hikyuu/gui/spot_server.py](hikyuu/gui/spot_server.py)
- [hikyuu/gui/start_qmt.py](hikyuu/gui/start_qmt.py)
- [hikyuu/interactive.py](hikyuu/interactive.py)
- [hikyuu/test/ExtInd.py](hikyuu/test/ExtInd.py)
- [hikyuu/test/ExtraKType.py](hikyuu/test/ExtraKType.py)
- [hikyuu/test/GilSafe.py](hikyuu/test/GilSafe.py)
- [hikyuu_cpp/hikyuu/KRecord.cpp](hikyuu_cpp/hikyuu/KRecord.cpp)
- [hikyuu_cpp/hikyuu/KRecord.h](hikyuu_cpp/hikyuu/KRecord.h)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.cpp](hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.cpp)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h](hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h)
- [hikyuu_cpp/hikyuu/indicator/utils.cpp](hikyuu_cpp/hikyuu/indicator/utils.cpp)
- [hikyuu_cpp/hikyuu/indicator/utils.h](hikyuu_cpp/hikyuu/indicator/utils.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_KRecord.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_IndicatorImpBuffer.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_IndicatorImpBuffer.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_utils.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_utils.cpp)
- [hikyuu_pywrap/indicator/_IndParam.cpp](hikyuu_pywrap/indicator/_IndParam.cpp)
- [hikyuu_pywrap/indicator/indicator_main.cpp](hikyuu_pywrap/indicator/indicator_main.cpp)
- [hikyuu_pywrap/main.cpp](hikyuu_pywrap/main.cpp)
- [test_data/hikyuu_linux.ini](test_data/hikyuu_linux.ini)
- [test_data/hikyuu_win.ini](test_data/hikyuu_win.ini)

</details>



This page details the technical implementation of the Python bindings for the Hikyuu C++ core using `pybind11`. The bindings provide a comprehensive Python interface to the underlying C++ quantitative trading framework, including data management, technical indicators, strategy execution, and multi-threaded parallelization.

For information about the C++ core systems being bound, see [Core Systems](#2). For details about interactive Python usage, see [Interactive Python Interface](#4.1).

## Architecture Overview

The Python bindings system uses `pybind11` to expose C++ functionality to Python through a multi-layered architecture that handles dynamic loading, type conversion, GIL management, and Python-specific extensions.

### Core Binding Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PythonAPI["hikyuu Python API"]
        Extensions["Python Extensions<br/>indicator.py"]
        CoreLoader["Dynamic Core Loader<br/>core.py"]
    end
    
    subgraph "Binding Layer"
        PyBind["pybind11 Bindings<br/>main.cpp"]
        FuncPtrs["Function Pointer Arrays<br/>Overload Resolution"]
        TypeConv["Type Converters<br/>Python to CPlusPlus"]
    end
    
    subgraph "CPlusPlus Core"
        Indicators["IndicatorImp Classes"]
        DateTime["Datetime/TimeDelta"]
        TradeSys["Trading System Classes"]
        DataMgmt["Data Management"]
    end
    
    PythonAPI --> Extensions
    Extensions --> CoreLoader
    CoreLoader --> PyBind
    PyBind --> FuncPtrs
    PyBind --> TypeConv
    FuncPtrs --> Indicators
    TypeConv --> DateTime
    PyBind --> TradeSys
    PyBind --> DataMgmt
```

Sources: [hikyuu/__init__.py:1-79](), [hikyuu_pywrap/main.cpp:1-150]()

### Dynamic Module Loading and Version Matching

The system supports multiple Python minor versions by dynamically compiling and loading version-specific extension modules (`core38`, `core39`, `core310`, `core311`, `core312`, `core313`, etc.) while sharing the underlying C++ implementation [hikyuu_pywrap/main.cpp:58-82]().

```mermaid
graph LR
    Python38["Python 3.8"] --> Core38["cpp.core38"]
    Python39["Python 3.9"] --> Core39["cpp.core39"]
    Python310["Python 3.10"] --> Core310["cpp.core310"]
    Python311["Python 3.11"] --> Core311["cpp.core311"]
    Python312["Python 3.12"] --> Core312["cpp.core312"]
    Python313["Python 3.13"] --> Core313["cpp.core313"]
    PythonOther["Other Versions"] --> CoreDefault["cpp.core"]
    
    Core38 --> SharedCore["Shared CPlusPlus Implementation"]
    Core39 --> SharedCore
    Core310 --> SharedCore
    Core311 --> SharedCore
    Core312 --> SharedCore
    Core313 --> SharedCore
    CoreDefault --> SharedCore
```

Sources: [hikyuu_pywrap/main.cpp:58-82]()

---

## GIL Policy and Concurrency Management

To prevent blocking the Python interpreter during long-running C++ operations (such as IPC data server handshakes, heavy indicator preloading, or multi-threaded indicator calculations), Hikyuu enforces a strict Global Interpreter Lock (GIL) release policy.

### GIL Release During Initialization and Heavy Computations

- **Initialization**: `hikyuu_init` releases the GIL using `py::call_guard<py::gil_scoped_release>()` to avoid freezing other Python threads or appearing unresponsive during IPC waits [hikyuu_pywrap/main.cpp:159-171]().
- **Parallel Indicator Batches**: `batch_calculate_inds` checks whether any indicator contains Python-implemented parts (`ind.hasPythonPart()`). If all indicators are pure C++, it executes parallel loops via `ScopeGilRelease` to maximize throughput [hikyuu_pywrap/indicator/indicator_main.cpp:32-54]().
- **Interrupt Checking**: During long IPC blocking waits, an interrupt checker re-acquires the GIL via `py::gil_scoped_acquire` to poll `PyErr_CheckSignals()`, allowing prompt response to `KeyboardInterrupt` (`Ctrl+C`) [hikyuu_pywrap/main.cpp:94-102]().

```mermaid
graph TD
    subgraph "Python Execution"
        CallInit["hikyuu_init() or Batch Calc"]
    end
    
    subgraph "Binding Layer"
        ReleaseGIL["py::gil_scoped_release<br/>ScopeGilRelease"]
    end
    
    subgraph "CPlusPlus Core Worker Threads"
        HeavyTask["IPC Negotiation / Preload /<br/>global_parallel_for_index"]
        CheckSignal["ipc::setInterruptChecker<br/>py::gil_scoped_acquire"]
    end
    
    CallInit --> ReleaseGIL
    ReleaseGIL --> HeavyTask
    HeavyTask --> CheckSignal
    CheckSignal -->|Ctrl+C Detected| RaiseKeyboardInt["throw py::error_already_set"]
```

Sources: [hikyuu_pywrap/main.cpp:94-102](), [hikyuu_pywrap/main.cpp:159-171](), [hikyuu_pywrap/indicator/indicator_main.cpp:32-54]()

---

## Function Overloading and Export System

Handling C++ function overloads in Python requires explicit function pointer casts and systematic binding patterns, particularly in the indicator calculation engine.

### Indicator Function Overloading

```mermaid
graph TD
    subgraph "CPlusPlus Overloaded Functions"
        MA_1["MA(int n)"]
        MA_2["MA(const IndParam& n)"]
        MA_3["MA(const Indicator&, int n)"]
        MA_4["MA(const Indicator&, const IndParam&)"]
        MA_5["MA(const Indicator&, const Indicator&)"]
    end
    
    subgraph "Function Pointer Declarations"
        MAPtr1["MAPtr1 = MA (overload 1)"]
        MAPtr2["MAPtr2 = MA (overload 2)"]
        MAPtr3["MAPtr3 = MA (overload 3)"]
        MAPtr4["MAPtr4 = MA (overload 4)"]
        MAPtr5["MAPtr5 = MA (overload 5)"]
    end
    
    subgraph "Python Module Definition"
        PyDef1["m.def('MA', MAPtr1, ...)"]
        PyDef2["m.def('MA', MAPtr2, ...)"]
        PyDef3["m.def('MA', MAPtr3, ...)"]
        PyDef4["m.def('MA', MAPtr4, ...)"]
        PyDef5["m.def('MA', MAPtr5, ...)"]
    end
    
    MA_1 --> MAPtr1
    MA_2 --> MAPtr2
    MA_3 --> MAPtr3
    MA_4 --> MAPtr4
    MA_5 --> MAPtr5
    
    MAPtr1 --> PyDef1
    MAPtr2 --> PyDef2
    MAPtr3 --> PyDef3
    MAPtr4 --> PyDef4
    MAPtr5 --> PyDef5
```

Sources: [hikyuu_pywrap/indicator/indicator_main.cpp:17-31]()

| Pattern | Example | Purpose |
|---------|---------|---------|
| `FUNC_1` | `MA_1` | Function with basic integer/scalar parameters |
| `FUNC_2` | `MA_2` | Function with dynamic `IndParam` |
| `FUNC_3` | `MA_3` | Function taking an `Indicator` and scalar |
| `FUNC_4` | `MA_4` | Function taking an `Indicator` and `IndParam` |
| `FUNC_5` | `MA_5` | Function taking multiple `Indicator` inputs |

Sources: [hikyuu_pywrap/indicator/indicator_main.cpp:17-31]()

---

## Core Binding Components and Type Conversion

### Type Conversion System

```mermaid
graph LR
    subgraph "Python Types"
        PyDateTime["datetime.datetime"]
        PyDate["datetime.date"]
        PyTimeDelta["datetime.timedelta"]
        PyInt["int"]
        PyFloat["float"]
        PyList["list/tuple"]
    end
    
    subgraph "Conversion Functions"
        PyDateTimeConv["pydatetime_to_Datetime()"]
        AutoConv["Automatic pybind11<br/>conversions"]
        ListConv["python_list_to_vector()"]
    end
    
    subgraph "CPlusPlus Types"
        HKUDateTime["hku::Datetime"]
        HKUTimeDelta["hku::TimeDelta"]
        ValueT["IndicatorImp::value_type"]
        VectorT["std::vector<T>"]
    end
    
    PyDateTime --> PyDateTimeConv
    PyDate --> PyDateTimeConv
    PyDateTimeConv --> HKUDateTime
    
    PyTimeDelta --> AutoConv
    AutoConv --> HKUTimeDelta
    
    PyInt --> AutoConv
    PyFloat --> AutoConv
    AutoConv --> ValueT
    
    PyList --> ListConv
    ListConv --> VectorT
```

Sources: [hikyuu_pywrap/main.cpp:1-50](), [hikyuu_pywrap/indicator/indicator_main.cpp:32-54]()

---

## Advanced Binding Features and Memory Management

### Indicator Implementation Buffers

To ensure high performance in numerical computations, `IndicatorImpBuffer` customizes memory allocation (compatible with standard `malloc` and `mi_malloc`) while exposing a standard `std::vector`-like interface [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h:34-52]().

- **Capacity & Allocation**: Manages raw data pointers, element counts, and allocated capacity without unnecessary overhead [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h:55-68]().
- **Constructors & Assignment**: Supports value initialization, copy/move constructors, initializer lists, and iterator range construction [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h:73-190]().

Sources: [hikyuu_cpp/hikyuu/indicator/IndicatorImpBuffer.h:34-210]()

---

## Error Handling and Interpreter Safety

The Python binding layer integrates robust exception translation and cleanup handlers to prevent segmentation faults during interpreter shutdown:

- **Exception Translation**: C++ exceptions of type `hku::exception` are automatically mapped to Python `HKUException` via `py::register_exception<hku::exception>(m, "HKUException")` [hikyuu_pywrap/main.cpp:86]()
- **Interpreter Shutdown Safety**: `hku_cleanup()` releases extra K-type data and Python part factories prior to interpreter shutdown [hikyuu/__init__.py:87-101](). Background-thread deleters utilize a `Py_AtExit` finalization flag to safely skip `decref` calls during shutdown [hikyuu/test/GilSafe.py:7-10]().

Sources: [hikyuu/__init__.py:87-101](), [hikyuu_pywrap/main.cpp:86](), [hikyuu/test/GilSafe.py:1-20]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hikyuu_cpp/hikyuu/plugin/KDataToClickHouseImporter.cpp](hikyuu_cpp/hikyuu/plugin/KDataToClickHouseImporter.cpp)
- [hikyuu_cpp/hikyuu/plugin/KDataToClickHouseImporter.h](hikyuu_cpp/hikyuu/plugin/KDataToClickHouseImporter.h)
- [hikyuu_cpp/hikyuu/plugin/KDataToHdf5Importer.cpp](hikyuu_cpp/hikyuu/plugin/KDataToHdf5Importer.cpp)
- [hikyuu_cpp/hikyuu/plugin/KDataToHdf5Importer.h](hikyuu_cpp/hikyuu/plugin/KDataToHdf5Importer.h)
- [hikyuu_cpp/hikyuu/plugin/KDataToMySQLImporter.cpp](hikyuu_cpp/hikyuu/plugin/KDataToMySQLImporter.cpp)
- [hikyuu_cpp/hikyuu/plugin/KDataToMySQLImporter.h](hikyuu_cpp/hikyuu/plugin/KDataToMySQLImporter.h)
- [hikyuu_cpp/hikyuu/plugin/backtest.cpp](hikyuu_cpp/hikyuu/plugin/backtest.cpp)
- [hikyuu_cpp/hikyuu/plugin/backtest.h](hikyuu_cpp/hikyuu/plugin/backtest.h)
- [hikyuu_cpp/hikyuu/plugin/checkdata.cpp](hikyuu_cpp/hikyuu/plugin/checkdata.cpp)
- [hikyuu_cpp/hikyuu/plugin/device.cpp](hikyuu_cpp/hikyuu/plugin/device.cpp)
- [hikyuu_cpp/hikyuu/plugin/device.h](hikyuu_cpp/hikyuu/plugin/device.h)
- [hikyuu_cpp/hikyuu/plugin/hkuextra.cpp](hikyuu_cpp/hikyuu/plugin/hkuextra.cpp)
- [hikyuu_cpp/hikyuu/plugin/hkuextra.h](hikyuu_cpp/hikyuu/plugin/hkuextra.h)
- [hikyuu_cpp/hikyuu/plugin/interface/BackTestPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/BackTestPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/DevicePluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/DevicePluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/HkuExtraPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/HkuExtraPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToClickHousePluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToClickHousePluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToHdf5PluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToHdf5PluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToMySQLPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/ImportKDataToMySQLPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/TMReportPluginInterface.h](hikyuu_cpp/hikyuu/plugin/interface/TMReportPluginInterface.h)
- [hikyuu_cpp/hikyuu/plugin/interface/plugins.h](hikyuu_cpp/hikyuu/plugin/interface/plugins.h)
- [hikyuu_cpp/hikyuu/utilities/DllLoader.h](hikyuu_cpp/hikyuu/utilities/DllLoader.h)
- [hikyuu_cpp/hikyuu/utilities/Null.h](hikyuu_cpp/hikyuu/utilities/Null.h)
- [hikyuu_cpp/hikyuu/utilities/TimerManager.h](hikyuu_cpp/hikyuu/utilities/TimerManager.h)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginBase.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginBase.h)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginClient.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginClient.h)
- [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h](hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_Null.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_Null.cpp)
- [hikyuu_cpp/unit_test/hikyuu/utilities/test_TimerManager.cpp](hikyuu_cpp/unit_test/hikyuu/utilities/test_TimerManager.cpp)
- [hikyuu_pywrap/df_to_ks.cpp](hikyuu_pywrap/df_to_ks.cpp)
- [hikyuu_pywrap/df_to_ks.h](hikyuu_pywrap/df_to_ks.h)
- [hikyuu_pywrap/plugin/_KDataToClickHouseImporter.cpp](hikyuu_pywrap/plugin/_KDataToClickHouseImporter.cpp)
- [hikyuu_pywrap/plugin/_KDataToHdf5Importer.cpp](hikyuu_pywrap/plugin/_KDataToHdf5Importer.cpp)
- [hikyuu_pywrap/plugin/_KDataToMySQLImporte.cpp](hikyuu_pywrap/plugin/_KDataToMySQLImporte.cpp)
- [hikyuu_pywrap/plugin/_backtest.cpp](hikyuu_pywrap/plugin/_backtest.cpp)
- [hikyuu_pywrap/plugin/_checkdata.cpp](hikyuu_pywrap/plugin/_checkdata.cpp)
- [hikyuu_pywrap/plugin/_device.cpp](hikyuu_pywrap/plugin/_device.cpp)
- [hikyuu_pywrap/plugin/_hkuextra.cpp](hikyuu_pywrap/plugin/_hkuextra.cpp)
- [hikyuu_pywrap/plugin/_plugin_main.cpp](hikyuu_pywrap/plugin/_plugin_main.cpp)
- [hikyuu_pywrap/plugin/_shmserver.cpp](hikyuu_pywrap/plugin/_shmserver.cpp)

</details>



## Purpose and Scope
The plugin system in Hikyuu provides a dynamic library loading architecture (`PluginLoader` and `PluginBase`) that decouples the core quantitative trading engine from optional, specialized, or commercial features. These modules include device licensing, extended indicators, market data importers (HDF5, MySQL, ClickHouse), shared-memory servers, and event-driven backtesting wrappers. This page details the internal loading mechanism, defined plugin interfaces, and their corresponding Python bindings.

---

## 1. PluginLoader and PluginBase Architecture

Hikyuu implements a lightweight cross-platform dynamic library loader (`PluginLoader`) designed to load concrete implementations derived from `PluginBase`. 

The `PluginLoader` class manages the lifecycle of dynamic libraries (`.dll` on Windows, `.so` on Linux, and `.dylib` on macOS) [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:86-94] and retrieves the entry point function symbol `createPlugin` to instantiate the underlying plugin interface [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:67-75].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["StockManager"] -->|getPlugin| B["PluginLoader"]
        B -->|Platform API| C["dlopen / LoadLibrary"]
        C -->|dlsym / GetProcAddress| D["createPlugin"]
        D -->|returns| E["PluginBase"]
        E -->|dynamic_cast| F["SpecificPluginInterface"]
    end
```
*Sources: `hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:29-126`*

Key responsibilities of `PluginLoader`:
- **Path Resolution**: Constructs platform-specific filenames using `getFileName()` [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:86-94].
- **Symbol Binding**: Locates and invokes the C-style factory symbol `createPlugin` to yield a `PluginBase*` instance [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:67-75].
- **Safe Cleanup**: Automatically unloads libraries and releases memory via `unload()` in the destructor [hikyuu_cpp/hikyuu/utilities/plugin/PluginLoader.h:37-39, 97-107].

---

## 2. Plugin Interfaces Catalog

Hikyuu defines a centralized list of plugin identifiers and interface headers under `hikyuu/plugin/interface/plugins.h` [hikyuu_cpp/hikyuu/plugin/interface/plugins.h:27-38].

| Macro Definition | Plugin Name String | Description |
| :--- | :--- | :--- |
| `HKU_PLUGIN_BACKTEST` | `"backtest"` | Event-driven backtesting execution engine |
| `HKU_PLUGIN_DEVICE` | `"device"` | Device activation and license verification |
| `HKU_PLUGIN_DATASERVER` | `"dataserver"` | Real-time / historical data server |
| `HKU_PLUGIN_IMPORTKDATATOHDF5` | `"import2hdf5"` | HDF5 K-line and tick data importer |
| `HKU_PLUGIN_IMPORTKDATATOCLICKHOUSE`| `"import2ch"` | ClickHouse K-line data importer |
| `HKU_PLUGIN_IMPORTKDATATOMYSQL` | `"import2mysql"` | MySQL K-line data importer |
| `HKU_PLUGIN_EXTEND_INDICATOR` | `"extind"` | Extended third-party technical indicators |
| `HKU_PLUGIN_TMREPORT` | `"tmreport"` | Trade Manager reporting tools |
| `HKU_PLUGIN_CLICKHOUSE_DRIVER` | `"clickhousedriver"` | ClickHouse database driver plugin |
| `HKU_PLUGIN_HKU_EXTRA` | `"hkuextra"` | Dynamic custom K-type registration & buffers |
| `HKU_PLUGIN_CHECK_DATA` | `"checkdata"` | Data integrity and error checking utilities |
| `HKU_PLUGIN_SHM_SERVER` | `"shmserver"` | Shared-memory server interface |

*Sources: `hikyuu_cpp/hikyuu/plugin/interface/plugins.h:27-38`*

### Device Plugin Interface
The device plugin governs user licensing and device authorization. Functions such as `bindEmail()`, `activeDevice()`, and `isValidLicense()` query the `DevicePluginInterface` dynamically through `StockManager` [hikyuu_cpp/hikyuu/plugin/device.cpp:14-60].

### HkuExtra Plugin Interface
The `hkuextra` plugin provides advanced features like dynamic K-line period synthesis (e.g., custom minute or bar-count K-types) and specialized memory buffer management (`KDataImp`) [hikyuu_cpp/hikyuu/plugin/hkuextra.cpp:14-110].

```mermaid
graph TD
    subgraph "Code Entity Space"
        G["registerExtraKType"] -->|invokes| H["HkuExtraPluginInterface"]
        H -->|registerKTypeExtra| I["Custom K-Line Engine"]
        J["getKDataImp"] -->|delegates to| H
        H -->|returns| K["KDataImpPtr"]
    end
```
*Sources: `hikyuu_cpp/hikyuu/plugin/hkuextra.cpp:14-95`*

---

## 3. Python Bindings and GIL Management

Python bindings for the plugin system are exposed under `hikyuu_pywrap/plugin/`. Because plugins frequently interact with user-defined Python callbacks (e.g., strategy `on_bar` events or custom phase-end functions), proper Global Interpreter Lock (GIL) handling is critical to prevent deadlocks or interpreter crashes.

### Backtest and Callback GIL Handling
The event-driven `backtest` binding wraps Python callables into thread-safe `std::function` wrappers that acquire the GIL during execution and release it during C++ crunching [hikyuu_pywrap/plugin/_backtest.cpp:18-45]:

```cpp
auto c_func = make_gil_safe(on_bar.attr("__call__"));
auto new_func = [=](Strategy* stg) {
    py::gil_scoped_acquire gil;
    try {
        (*c_func)(stg);
    } catch (py::error_already_set& e) {
        // Exception handling
    }
};
py::gil_scoped_release release;
backtest(context, new_func, tm, ...);
```
*Sources: `hikyuu_pywrap/plugin/_backtest.cpp:21-45`*

### Extended K-Type Phase-End Binding
Similarly, `register_extra_ktype` wraps Python date-conversion functions (`get_phase_end`) to ensure safety when invoked from core C++ worker threads [hikyuu_pywrap/plugin/_hkuextra.cpp:20-27]:

```mermaid
graph TD
    subgraph "Code Entity Space"
        L["Python Call: register_extra_ktype"] -->|wraps with| M["make_gil_safe"]
        M -->|creates| N["std::function Datetime(const Datetime&)"]
        N -->|acquires GIL via| O["py::gil_scoped_acquire"]
        O -->|invokes| P["Python get_phase_end callback"]
    end
```
*Sources: `hikyuu_pywrap/plugin/_hkuextra.cpp:16-29`*

---

# Page: Internationalization and Docs Tooling

# Internationalization and Docs Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macosx.yml](.github/workflows/macosx.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)
- [docs/tools/check_docs_parity.py](docs/tools/check_docs_parity.py)
- [docs/tools/check_readme_parity.py](docs/tools/check_readme_parity.py)
- [docs/tools/cjk_allowlist.txt](docs/tools/cjk_allowlist.txt)
- [docs/tools/parity_allowlist.txt](docs/tools/parity_allowlist.txt)
- [hikyuu/examples/notebook/README.md](hikyuu/examples/notebook/README.md)
- [hikyuu/examples/notebook/en/__init__.py](hikyuu/examples/notebook/en/__init__.py)
- [hikyuu/examples/notebook/zh/README.md](hikyuu/examples/notebook/zh/README.md)
- [hikyuu/examples/notebook/zh/__init__.py](hikyuu/examples/notebook/zh/__init__.py)
- [hikyuu/test/test_init.py](hikyuu/test/test_init.py)
- [hikyuu_cpp/hikyuu/lang.cpp](hikyuu_cpp/hikyuu/lang.cpp)
- [hikyuu_cpp/hikyuu/lang.h](hikyuu_cpp/hikyuu/lang.h)
- [hikyuu_cpp/hikyuu/utilities/os.cpp](hikyuu_cpp/hikyuu/utilities/os.cpp)
- [hikyuu_cpp/hikyuu/utilities/os.h](hikyuu_cpp/hikyuu/utilities/os.h)
- [i18n/hikyuu.pot](i18n/hikyuu.pot)
- [i18n/zh_CN.po](i18n/zh_CN.po)
- [i18n/zh_CN/hikyuu.mo](i18n/zh_CN/hikyuu.mo)
- [readme.md](readme.md)
- [readme.zh.md](readme.zh.md)

</details>



## Purpose and Scope

This page documents the internationalization (i18n) and documentation tooling infrastructure within the Hikyuu quantitative trading framework. Hikyuu maintains native multi-language support across its C++ kernel, Python wrappers, charting subsystems, and user documentation. The subsystem is divided into two primary pillars:
1. **Runtime Gettext-based I18n**: A compiled binary message catalog (`.mo`) and singleton reader architecture (`moFileReader`, `lang.cpp`) providing localized strings via lookup macros (`lang_htr`, `lang_hctr`).
2. **Bilingual Documentation & Parity Tooling**: Sphinx-based documentation pipelines (`docs/en`, `docs/zh`) backed by automated structural parity scripts (`check_docs_parity.py`, `check_readme_parity.py`) enforced in continuous integration workflows.

---

## 1. Gettext-Based C++ and Python I18n Architecture

Hikyuu uses GNU gettext-compatible message catalogs to translate user-facing messages, logging outputs, and chart labels. The raw translation definitions reside in portable object (`.po`) files, which are compiled into binary machine object (`.mo`) files for efficient runtime querying.

### Key Components and Data Structures

* **Translation Template (`.pot`)**: Located at `i18n/hikyuu.pot`, this template defines translatable strings extracted from source trees using keywords such as `htr`, `hctr`, `lang_htr`, and `lang_hctr` [i18n/hikyuu.pot:1-17]().
* **Portable Object Files (`.po`)**: Localized dictionaries (e.g., `i18n/zh_CN.po`) map message IDs (`msgid`) to translated strings (`msgstr`) [i18n/zh_CN.po:1-32]().
* **Compiled Catalogs (`.mo`)**: Binary files (e.g., `i18n/zh_CN/hikyuu.mo`) loaded into memory at startup [i18n/zh_CN/hikyuu.mo:1-20]().
* **Localization Loader (`lang.cpp`)**: Manages locale detection, catalog registration, and runtime lookups [hikyuu_cpp/hikyuu/lang.cpp:24-41]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
      PO["Portable Object File i18n/zh_CN.po"]
      POT["Translation Template i18n/hikyuu.pot"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      MO["Compiled Binary Catalog i18n/zh_CN/hikyuu.mo"]
      READER["moFileLib::moFileReaderSingleton"]
      LANG["hku::loadLocalLanguage() lang.cpp"]
      HTR["hku::lang_htr() lang.cpp"]
      HCTR["hku::lang_hctr() lang.cpp"]
    end

    POT --> PO
    PO -->|"Compilation"| MO
    MO -->|"ReadFile()"| READER
    LANG -->|"Invokes"| READER
    HTR -->|"Lookup(id)"| READER
    HCTR -->|"LookupWithContext(ctx, id)"| READER

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [i18n/zh_CN.po:1-32](), [i18n/hikyuu.pot:1-17](), [i18n/zh_CN/hikyuu.mo:1-20](), [hikyuu_cpp/hikyuu/lang.cpp:24-41]()*.

---

## 2. Runtime Initialization and Lookup Flow

At application startup, the framework detects the active system language using platform utilities and initializes the message catalog via `loadLocalLanguage()` [hikyuu_cpp/hikyuu/lang.cpp:24-33]().

### Localization Execution Flow

1. **System Language Detection**: `getSystemLanguage()` queries the operating system locale environment [hikyuu_cpp/hikyuu/utilities/os.h:113](), [hikyuu_cpp/hikyuu/lang.cpp:25]().
2. **Catalog Registration**: If the language matches `zh_cn`, `loadLocalLanguage` obtains the `moFileReaderSingleton` instance and reads plugin catalogs (`hikyuu_plugin.mo`) followed by core catalogs (`hikyuu.mo`) [hikyuu_cpp/hikyuu/lang.cpp:26-31](). Later registrations override duplicated keys, ensuring core terminology takes precedence.
3. **String Resolution**: Functions `lang_htr(const char *id)` and `lang_hctr(const char *ctx, const char *id)` delegate directly to the singleton's `Lookup` and `LookupWithContext` methods [hikyuu_cpp/hikyuu/lang.cpp:35-41]().

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant OS as "hku::getSystemLanguage() os.h"
    participant Lang as "hku::loadLocalLanguage() lang.cpp"
    participant Reader as "moFileLib::moFileReaderSingleton"
    participant Caller as "Runtime Code / UI"

    App->>Lang: loadLocalLanguage(path)
    Lang->>OS: getSystemLanguage()
    OS-->>Lang: return "zh_cn"
    Lang->>Reader: GetInstance()
    Lang->>Reader: ReadFile("zh_CN/hikyuu_plugin.mo")
    Lang->>Reader: ReadFile("zh_CN/hikyuu.mo")
    
    Note over Caller,Reader: Runtime String Translation
    Caller->>Reader: Lookup("Date")
    Reader-->>Caller: return "日期"
```
*Sources: [hikyuu_cpp/hikyuu/lang.cpp:24-41](), [hikyuu_cpp/hikyuu/utilities/os.h:113]()*.

---

## 3. Bilingual Documentation and Parity Tooling

Hikyuu maintains strict structural parity between its English (`docs/en`) and Chinese (`docs/zh`) documentation trees, as well as its root README files (`readme.md` and `readme.zh.md`). Automated tools enforce this parity during continuous integration checks.

### Parity Checking Mechanisms

* **README Parity (`check_readme_parity.py`)**: Asserts that `readme.md` and `readme.zh.md` share identical ATX heading level sequences, image filename sequences, and correct localized documentation link segments (`/en/latest/` vs `/zh-cn/latest/`) [docs/tools/check_readme_parity.py:3-12](). Certain sections (such as donation/sponsorship and quick-links) are explicitly exempted due to language-specific resource allocation [docs/tools/check_readme_parity.py:15-24]().
* **Documentation Parity (`check_docs_parity.py`)**: Validates the structural synchronization of Sphinx source files across language trees.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
      EN_README["readme.md (English)"]
      ZH_README["readme.zh.md (Chinese)"]
      EN_DOCS["docs/en/ (Sphinx Source)"]
      ZH_DOCS["docs/zh/ (Sphinx Source)"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
      PARITY_README["docs/tools/check_readme_parity.py"]
      PARITY_DOCS["docs/tools/check_docs_parity.py"]
      CI_WORKFLOW[".github/workflows/ubuntu.yml"]
    end

    EN_README --> PARITY_README
    ZH_README --> PARITY_README
    EN_DOCS --> PARITY_DOCS
    ZH_DOCS --> PARITY_DOCS

    PARITY_README --> CI_WORKFLOW
    PARITY_DOCS --> CI_WORKFLOW

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [docs/tools/check_readme_parity.py:3-38](), [.github/workflows/ubuntu.yml:67-99]()*.

---

## 4. CI Integration and Build Verification

Continuous integration pipelines execute comprehensive test suites, document compilation steps, and parity validations across multiple platforms.

| Workflow Step | Executed Tool / Script | Target File / Directory | Purpose |
| :--- | :--- | :--- | :--- |
| **Registration Check** | `check_part_registration.py` | `hikyuu_cpp/tools/check_part_registration.py` | Verifies C++ component and part registrations [.github/workflows/ubuntu.yml:26-27]() |
| **English Docs Build** | `sphinx-build` | `docs/en`, `docs/_build/en` | Compiles English Sphinx documentation [.github/workflows/ubuntu.yml:84-86]() |
| **Chinese Docs Build** | `sphinx-build` | `docs/zh`, `docs/_build/zh` | Compiles Chinese Sphinx documentation [.github/workflows/ubuntu.yml:88-90]() |
| **Docs Parity Check** | `check_docs_parity.py` | `docs/tools/check_docs_parity.py` | Asserts structural alignment between EN/ZH docs [.github/workflows/ubuntu.yml:92-94]() |
| **README Parity Check** | `check_readme_parity.py` | `docs/tools/check_readme_parity.py` | Asserts heading, image, and link parity in READMEs [.github/workflows/ubuntu.yml:96-98]() |

*Sources: [.github/workflows/ubuntu.yml:26-99]()*.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/release.md](docs/en/release.md)
- [docs/en/trade_portfolio/allocate_funds.rst](docs/en/trade_portfolio/allocate_funds.rst)
- [docs/en/trade_portfolio/portfolio.rst](docs/en/trade_portfolio/portfolio.rst)
- [docs/en/trade_sys/system.rst](docs/en/trade_sys/system.rst)
- [docs/zh/release.md](docs/zh/release.md)
- [docs/zh/trade_portfolio/allocate_funds.rst](docs/zh/trade_portfolio/allocate_funds.rst)
- [docs/zh/trade_portfolio/portfolio.rst](docs/zh/trade_portfolio/portfolio.rst)
- [docs/zh/trade_sys/system.rst](docs/zh/trade_sys/system.rst)
- [hikyuu/indicator/__init__.py](hikyuu/indicator/__init__.py)
- [hikyuu/indicator/indicator.py](hikyuu/indicator/indicator.py)
- [hikyuu/indicator/pyind.py](hikyuu/indicator/pyind.py)
- [hikyuu_cpp/hikyuu/KQuery.cpp](hikyuu_cpp/hikyuu/KQuery.cpp)
- [hikyuu_cpp/hikyuu/KQuery.h](hikyuu_cpp/hikyuu/KQuery.h)
- [hikyuu_cpp/hikyuu/Stock.cpp](hikyuu_cpp/hikyuu/Stock.cpp)
- [hikyuu_cpp/hikyuu/Stock.h](hikyuu_cpp/hikyuu/Stock.h)
- [hikyuu_cpp/hikyuu/StockManager.cpp](hikyuu_cpp/hikyuu/StockManager.cpp)
- [hikyuu_cpp/hikyuu/StockManager.h](hikyuu_cpp/hikyuu/StockManager.h)
- [hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp](hikyuu_cpp/hikyuu/data_driver/kdata/tdx/TdxKDataDriver.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.cpp](hikyuu_cpp/hikyuu/hikyuu.cpp)
- [hikyuu_cpp/hikyuu/hikyuu.h](hikyuu_cpp/hikyuu/hikyuu.h)
- [hikyuu_cpp/hikyuu/indicator/Indicator.cpp](hikyuu_cpp/hikyuu/indicator/Indicator.cpp)
- [hikyuu_cpp/hikyuu/indicator/Indicator.h](hikyuu_cpp/hikyuu/indicator/Indicator.h)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp](hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp)
- [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h](hikyuu_cpp/hikyuu/indicator/IndicatorImp.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_FixedWeightList.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_FixedWeightList.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_crt.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/crt/AF_crt.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/FixedWeightListAllocateFunds.h)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.cpp](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.h](hikyuu_cpp/hikyuu/trade_sys/allocatefunds/imp/MultiFactorAllocateFunds.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.cpp](hikyuu_cpp/hikyuu/trade_sys/system/System.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/System.h](hikyuu_cpp/hikyuu/trade_sys/system/System.h)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.cpp)
- [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h](hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_Stock.cpp)
- [hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp](hikyuu_cpp/unit_test/hikyuu/hikyuu/test_StockManager.cpp)
- [hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp](hikyuu_cpp/unit_test/hikyuu/indicator/test_Indicator.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/allocatefunds/test_AllocateFunds.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/allocatefunds/test_AllocateFunds.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_MultiSystem.cpp)
- [hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp](hikyuu_cpp/unit_test/hikyuu/trade_sys/system/test_System_audit.cpp)
- [hikyuu_pywrap/_KQuery.cpp](hikyuu_pywrap/_KQuery.cpp)
- [hikyuu_pywrap/_Stock.cpp](hikyuu_pywrap/_Stock.cpp)
- [hikyuu_pywrap/_StockManager.cpp](hikyuu_pywrap/_StockManager.cpp)
- [hikyuu_pywrap/indicator/_Indicator.cpp](hikyuu_pywrap/indicator/_Indicator.cpp)
- [hikyuu_pywrap/indicator/_IndicatorImp.cpp](hikyuu_pywrap/indicator/_IndicatorImp.cpp)
- [hikyuu_pywrap/trade_sys/_AllocateFunds.cpp](hikyuu_pywrap/trade_sys/_AllocateFunds.cpp)
- [hikyuu_pywrap/trade_sys/_System.cpp](hikyuu_pywrap/trade_sys/_System.cpp)
- [test_data/stock.db](test_data/stock.db)

</details>



This page provides definitions for Hikyuu-specific terms, core abbreviations, and domain concepts, complete with direct code pointers and structural architecture mapping.

---

## 1. Architectural Abbreviations & Core Components

Hikyuu relies on several standard abbreviations for its trading system and portfolio components. These abbreviations appear extensively throughout the C++ codebase, Python bindings, and configuration files.

| Abbreviation | Component / Class | Code Path / Definition | Role / Description |
| :--- | :--- | :--- | :--- |
| **SG** | `SignalBase` / `Signal` | `hikyuu_cpp/hikyuu/trade_sys/signal/SignalBase.h` | **Signal Generator**: Determines buy/sell timing signals based on technical indicators or custom logic. |
| **MM** | `MoneyManagerBase` / `MM` | `hikyuu_cpp/hikyuu/trade_sys/moneymanager/MoneyManagerBase.h` | **Money Manager**: Calculates the number of units to trade (position sizing) for an individual system. |
| **ST** | `StoplossBase` / `Stoploss` | `hikyuu_cpp/hikyuu/trade_sys/stoploss/StoplossBase.h` | **Stop-loss**: Computes risk management price thresholds to exit losing positions. |
| **TP** | `ProfitGoalBase` / `Stoploss` | `hikyuu_cpp/hikyuu/trade_sys/profitgoal/ProfitGoalBase.h` | **Take Profit**: Computes price thresholds for locking in profits. |
| **PG** | `ProfitGoalBase` / `PG` | `hikyuu_cpp/hikyuu/trade_sys/profitgoal/ProfitGoalBase.h` | **Profit Goal**: Alias or companion component for profit target tracking. |
| **EV** | `EnvironmentBase` / `Environment` | `hikyuu_cpp/hikyuu/trade_sys/environment/EnvironmentBase.h` | **Market Environment**: Evaluates macro or market-wide conditions to gate system operations. |
| **CN** | `ConditionBase` / `Condition` | `hikyuu_cpp/hikyuu/trade_sys/condition/ConditionBase.h` | **System Condition**: Validates internal system readiness or custom pre-requisites before trading. |
| **SP** | `SlippageBase` / `Slippage` | `hikyuu_cpp/hikyuu/trade_sys/slippage/SlippageBase.h` | **Slippage Model**: Simulates execution price deviation due to market impact or bid-ask spread. |
| **SE** | `SelectorBase` / `Selector` | `hikyuu_cpp/hikyuu/trade_sys/selector/SelectorBase.h` | **System Selector**: Selects and ranks candidate trading systems in multi-system portfolio backtests. |
| **AF** | `AllocateFundsBase` / `AF` | `hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.h` | **Allocate Funds**: Portfolio-level fund allocation engine managing L1/L2/L3 asset distribution. |
| **MF** | `MultiFactorBase` / `Factor` | `hikyuu_cpp/hikyuu/trade_sys/multifactor/MultiFactorBase.h` | **Multi-Factor Model**: Synthesizes multiple quantitative factors into composite scores for stock selection. |
| **TM** | `TradeManager` | `hikyuu_cpp/hikyuu/trade_manage/TradeManager.h` | **Trade Manager**: Simulates accounts, tracks cash, positions, order execution history, and performance metrics. |
| **IC / ICIR** | Information Coefficient | `hikyuu_cpp/hikyuu/trade_sys/multifactor/` | **Information Coefficient / IC Information Ratio**: Statistical metrics measuring factor predictive power. |

Sources: `[hikyuu_cpp/hikyuu/trade_sys/system/System.cpp:38-63]`, `[hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:1-65]`, `[hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:1-60]`

---

## 2. Natural Language to Code Entity Space

The following diagrams bridge high-level domain concepts to their concrete C++ implementation classes within the Hikyuu framework.

### Trading System Composition Architecture

```mermaid
graph TD
    System["System (Base/Simple)"] --> SG["SG: SignalBase"]
    System --> MM["MM: MoneyManagerBase"]
    System --> ST["ST: StoplossBase"]
    System --> TP["TP: ProfitGoalBase"]
    System --> CN["CN: ConditionBase"]
    System --> EV["EV: EnvironmentBase"]
    System --> SP["SP: SlippageBase"]
    System --> TM["TM: TradeManager"]

    classDef core fill:none,stroke:#000,stroke-width:2px;
    class System,TM core;
```
Sources: `[hikyuu_cpp/hikyuu/trade_sys/system/System.cpp:38-63]`, `[hikyuu_cpp/hikyuu/trade_sys/system/System.h:1-50]`

### Portfolio & Multi-System Execution Architecture

```mermaid
graph TD
    MultiSys["MultiSystem (Portfolio Aggregate)"] --> SE["SE: SelectorBase"]
    MultiSys --> AF["AF: AllocateFundsBase (L1/L2/L3)"]
    MultiSys --> SubSys["SystemList (Sub-systems)"]
    MultiSys --> TM["TM: TradeManager (Real Account)"]
    
    AF --> L1["L1: Quota / Weight Allocation"]
    AF --> L2["L2: Intent / Target Conversion"]
    AF --> L3["L3: Concentration & Risk Clipping"]

    classDef multi fill:none,stroke:#000,stroke-width:2px;
    class MultiSys multi;
```
Sources: `[hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:1-130]`, `[hikyuu_cpp/hikyuu/trade_sys/allocatefunds/AllocateFundsBase.cpp:1-150]`

---

## 3. Core Domain Concepts & Glossary Terms

### StockManager & Stock Data
- **StockManager**: The global singleton managing all security definitions, market parameters, sector blocks, and data driver bindings [hikyuu_cpp/hikyuu/StockManager.h:30-55]().
- **Stock**: Represents a tradable security (equity, index, bond, or crypto), encapsulating tick size, precision, and historical adjustment weights [hikyuu_cpp/hikyuu/Stock.h:46-135]().
- **KData**: A handle providing unified sequential access to K-line (OHLCV) records across different buffer implementations (private, shared, or shared memory) [hikyuu_cpp/hikyuu/KData.h]().
- **KQuery**: Specifies data query constraints including date ranges, K-line types (`ktype`), and ex-rights adjustment modes (`NO_RECOVER`, `FORWARD`, `BACKWARD`) [hikyuu_cpp/hikyuu/KQuery.h]().

### Indicator Engine
- **Indicator**: A light wrapper managing reference-counted shared pointers to `IndicatorImp` calculation nodes [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:101-150]().
- **IndicatorImp**: The abstract base implementation for technical indicators, supporting expression trees, incremental updates, and windowed statistical aggregation [hikyuu_cpp/hikyuu/indicator/IndicatorImp.cpp:1-165]().
- **Discard**: The leading number of bars in an indicator series that are invalid or warming up, explicitly declared by the implementation rather than auto-scanned [hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:72-90]().

### Trading System & Portfolio Modes
- **MultiSystem**: The aggregate system class supporting recursive portfolio backtesting under three distinct running modes [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:1-65]().
- **Mode A ("Signal Aggregation")**: Sub-systems run on shadow accounts as continuous signal sources; the parent aggregates net exposure intents and executes proportional target orders [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:15-25]().
- **Mode B ("Fund Allocation")**: FOF/MOM style quota allocation where selected sub-systems are calibrated to explicit cash quotas on rebalancing days [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:26-34]().
- **Mode C ("Shared Account")**: Legacy compatibility mode where multiple sub-systems execute directly against a single shared `TradeManager` account [hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:35-42]().

Sources: `[hikyuu_cpp/hikyuu/StockManager.h:30-55]`, `[hikyuu_cpp/hikyuu/Stock.h:46-135]`, `[hikyuu_cpp/hikyuu/indicator/IndicatorImp.h:101-150]`, `[hikyuu_cpp/hikyuu/trade_sys/system/imp/MultiSystem.h:1-65]`