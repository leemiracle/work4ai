<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · extra page TA-Lib and Extended Indicators · fetched 2026-11-12 -->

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

