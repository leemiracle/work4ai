<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · page 1 Overview · fetched 2026-11-12 -->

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

