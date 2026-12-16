<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 5 Indicators · fetched 2026-11-12 -->

# Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/indicator.py](src/pybroker/indicator.py)
- [src/pybroker/vect.py](src/pybroker/vect.py)
- [tests/test_indicator.py](tests/test_indicator.py)
- [tests/test_vect.py](tests/test_vect.py)

</details>



The indicator system in PyBroker provides a robust technical analysis framework designed to compute, cache, and integrate indicators across financial market data. It bridges high-level strategy definitions with low-level Numba-accelerated vectorized calculations (`vect.py`), supporting parallel processing and flexible custom indicator creation [src/pybroker/indicator.py:1-12], [src/pybroker/vect.py:1-15].

**Indicator System Architecture**

```mermaid
graph TD
    subgraph "Indicator Registration & Factory"
        indicator["indicator() in src/pybroker/indicator.py"] -->|"instantiates"| IndicatorClass["Indicator in src/pybroker/indicator.py"]
        IndicatorClass -->|"registers in"| StaticScopeClass["StaticScope in src/pybroker/scope.py"]
    end
    
    subgraph "Vectorized Backends"
        IndicatorClass -->|"calls"| VectModule["vect.py module"]
        VectModule -->|"uses @njit"| NumbaKernels["highv(), lowv(), sumv(), atr(), macd()"]
    end
```
Sources: [src/pybroker/indicator.py:90-114](), [src/pybroker/vect.py:15-1836]()

**Indicator Management and Data Flow**

```mermaid
graph TD
    subgraph "Execution Container"
        IndicatorSetClass["IndicatorSet in src/pybroker/indicator.py"] -->|"manages"| IndicatorClass["Indicator"]
        IndicatorsMixinClass["IndicatorsMixin in src/pybroker/indicator.py"] -->|"computes via"| IndicatorCacheKeyClass["IndicatorCacheKey in src/pybroker/cache.py"]
    end
    
    subgraph "Data Transformation"
        DataFrameInput["pd.DataFrame input"] -->|"converted by"| ToBarData["_to_bar_data() in src/pybroker/indicator.py"]
        ToBarData -->|"produces"| BarDataClass["BarData in src/pybroker/common.py"]
    end
```
Sources: [src/pybroker/indicator.py:55-87](), [src/pybroker/indicator.py:315-388](), [src/pybroker/cache.py:13-13]()

---

## 5.1 Built-in Indicators

PyBroker offers an extensive library of pre-built technical indicators spanning trend analysis, momentum oscillators, volatility measures, volume indicators, and basic price transformations [src/pybroker/indicator.py:391-1186]. These are backed by high-performance Numba-accelerated functions in `pybroker.vect` (`atr`, `adx`, `macd`, various RSI implementations, stochastic oscillators, regression trends, and rolling aggregators like `highv`, `lowv`, `sumv`, and `cross`) [src/pybroker/vect.py:15-2062].

For deep technical details, parameter specifications, and code examples, see [Built-in Indicators](#5.1).

Sources: [src/pybroker/indicator.py:391-1186](), [src/pybroker/vect.py:15-2061]()

---

## 5.2 Creating Custom Indicators

Users can define custom technical indicators by writing functions that accept a `BarData` container [src/pybroker/indicator.py:55-87] and return a 1D NumPy array [src/pybroker/indicator.py:173-202]. The `indicator()` factory function registers custom indicators into the global `StaticScope`, allowing them to be bundled inside `IndicatorSet` collections and evaluated seamlessly alongside built-in indicators [src/pybroker/indicator.py:90-135], [src/pybroker/indicator.py:315-388].

For step-by-step guides, `BarData` attribute access patterns, and `IndicatorSet` usage, see [Creating Custom Indicators](#5.2).

Sources: [src/pybroker/indicator.py:55-135](), [src/pybroker/indicator.py:315-388]()

---

## 5.3 Indicator Computation and Caching

Indicator computation relies on an efficient memoization and caching layer using `IndicatorCacheKey` to prevent redundant calculations across backtest iterations and walk-forward folds [src/pybroker/indicator.py:13-13]. Computations can be executed serially or distributed in parallel using `joblib` via `pybroker.parallel` [src/pybroker/indicator.py:21].

For detailed information on caching mechanics, cache keys, parallel workers, and memory layouts, see [Indicator Computation and Caching](#5.3).

Sources: [src/pybroker/indicator.py:13-21](), [src/pybroker/cache.py:13-13]()

---

