<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · page 4 User Interfaces · fetched 2026-11-12 -->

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

