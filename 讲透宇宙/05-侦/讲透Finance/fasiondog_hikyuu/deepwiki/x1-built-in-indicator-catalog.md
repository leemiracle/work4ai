<!-- source: DeepWiki mcp.deepwiki.com · repo fasiondog/hikyuu · extra page Built-in Indicator Catalog · fetched 2026-11-12 -->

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

