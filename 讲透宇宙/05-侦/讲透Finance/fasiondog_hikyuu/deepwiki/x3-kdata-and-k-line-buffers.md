<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · extra page KData and K-line Buffers · fetched 2026-11-12 -->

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

