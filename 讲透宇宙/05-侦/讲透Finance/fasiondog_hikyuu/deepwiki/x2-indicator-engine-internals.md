<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · extra page Indicator Engine Internals · fetched 2026-11-12 -->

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

