<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · page 2 Core Systems · fetched 2026-11-12 -->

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

