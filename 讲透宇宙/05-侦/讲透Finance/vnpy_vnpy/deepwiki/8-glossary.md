<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [vnpy/__init__.py](vnpy/__init__.py)
- [vnpy/alpha/dataset/datasets/alpha_101.py](vnpy/alpha/dataset/datasets/alpha_101.py)
- [vnpy/alpha/dataset/math_function.py](vnpy/alpha/dataset/math_function.py)
- [vnpy/alpha/dataset/utility.py](vnpy/alpha/dataset/utility.py)
- [vnpy/trader/constant.py](vnpy/trader/constant.py)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po](vnpy/trader/locale/en/LC_MESSAGES/vnpy.po)
- [vnpy/trader/locale/vnpy.pot](vnpy/trader/locale/vnpy.pot)
- [vnpy/trader/object.py](vnpy/trader/object.py)
- [vnpy/trader/wechat.py](vnpy/trader/wechat.py)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the VeighNa quantitative trading framework.

## Core System Concepts

### MainEngine
The central orchestrator of the VeighNa ecosystem. It is responsible for managing the lifecycle of gateways, function engines, and applications. It serves as the primary interface for the UI or scripts to interact with the underlying trading logic [vnpy/trader/engine.py:89-148]().

### EventEngine
A dedicated engine that implements the publish-subscribe pattern. It manages a central event queue and dispatches events to registered handler functions. It is the backbone of the asynchronous architecture in VeighNa [vnpy/trader/engine.py:94-102]().

### Gateway (BaseGateway)
An abstraction layer that connects VeighNa to various exchange APIs (e.g., CTP, Binance, IB). Gateways translate exchange-specific API calls into VeighNa's standard data structures and vice versa [vnpy/trader/gateway.py:37-74]().

### App (BaseApp)
A modular unit of functionality that provides specific trading features (e.g., CTA Strategy, Spread Trading). Each app typically consists of an `Engine` for logic and a `Widget` for the GUI [vnpy/trader/engine.py:139-147]().

### OMS (Order Management System)
Implemented via the `OmsEngine`, this component maintains the real-time state of the trading account, including active orders, open positions, and account balances [vnpy/trader/engine.py:155-175]().

Sources: [vnpy/trader/engine.py:89-178](), [vnpy/trader/gateway.py:37-74]()

---

## Data Entities

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **Tick** | `TickData` | Market snapshot including last price, volume, and depth (bid/ask) [vnpy/trader/object.py:30-80](). |
| **Bar** | `BarData` | Candlestick data (OHLC) representing a specific interval like 1 minute or 1 day [vnpy/trader/object.py:88-105](). |
| **Order** | `OrderData` | Information regarding a specific order submitted to an exchange [vnpy/trader/object.py:112-130](). |
| **Trade** | `TradeData` | A fill record. One order may result in multiple trade records [vnpy/trader/object.py:154-170](). |
| **Contract** | `ContractData` | Metadata about a tradable instrument (symbol, exchange, size, pricetick) [vnpy/trader/object.py:233-245](). |
| **vt_symbol** | `str` | A unique identifier in the format `symbol.exchange` (e.g., `IF2309.CFFEX`) [vnpy/trader/object.py:84-84](). |
| **vt_orderid** | `str` | A unique identifier for an order in the format `gateway_name.orderid` [vnpy/trader/object.py:135-135](). |

Sources: [vnpy/trader/object.py:30-245]()

---

## Technical & Domain Jargon

### Offset
Defines the intent of a trade regarding position lifecycle: `OPEN` (new position), `CLOSE` (reduce position), `CLOSETODAY` (reduce today's position), or `CLOSEYESTERDAY` [vnpy/trader/constant.py:19-28]().

### OffsetConverter
A utility class used to manage and convert position offset rules, particularly handling exchange-specific requirements such as Shanghai Futures Exchange (SHFE) and INE today/yesterday position separation [vnpy/trader/engine.py:49-49]().

### BarGenerator
A utility class used to aggregate `TickData` into 1-minute `BarData`, or 1-minute bars into higher-frequency window bars (e.g., 15-minute bars).

### ArrayManager
A rolling window container used for technical analysis. It maintains a fixed-size buffer of historical bar data and provides methods to calculate indicators like SMA, RSI, and MACD using `talib`.

### RPC (Remote Procedure Call)
A mechanism provided by `RpcServer` and `RpcClient` to allow different processes to communicate, enabling distributed trading architectures.

Sources: [vnpy/trader/constant.py:19-28](), [vnpy/trader/engine.py:49-49]()

---

## AI & Alpha Research Terms

### AlphaDataset
A specialized container for machine learning feature engineering. It manages the calculation of factors and prepares data for model training [README.md:44-49]().

### DataProxy
A feature data proxy class that wraps Polars DataFrames and provides overloaded arithmetic and comparison operators for fast vectorized expression evaluation in alpha research [vnpy/alpha/dataset/utility.py:24-31]().

### AlphaModel
The base class for all machine learning models in the `vnpy.alpha` module. It defines a standard interface for `train` and `predict` operations, supporting models like `Lasso`, `LightGBM`, and `MLP` [README.md:51-59]().

### AlphaLab
A research environment designed to manage the end-to-end workflow from data acquisition to strategy backtesting [README.md:65-69]().

### IC (Information Coefficient)
A statistical measure of factor prediction accuracy, defined as the correlation between factor values and subsequent asset returns.

Sources: [README.md:44-78](), [vnpy/alpha/dataset/utility.py:24-31]()

---

## System Data Flow Diagrams

### Market Data Flow (Natural Language to Code)
This diagram illustrates how a market price update moves from the external exchange into the core code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Price Update"]
        B["Trading Strategy Logic"]
    end

    subgraph "Code Entity Space"
        C["Exchange API (C++/REST)"]
        D["BaseGateway.on_tick()"]
        E["EventEngine.put(EVENT_TICK)"]
        F["OmsEngine.update_tick()"]
        G["CtaEngine.process_tick_event()"]
    end

    A --> C
    C --> D
    D --> E
    E -- "Dispatch" --> F
    E -- "Dispatch" --> G
    G --> B
```
Sources: [vnpy/trader/gateway.py:99-106](), [vnpy/trader/engine.py:155-162]()

### Order Execution Flow (Natural Language to Code)
This diagram maps the high-level intent of sending an order to the specific classes and methods responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["'Buy 1 lot of Gold'"]
    end

    subgraph "Code Entity Space"
        direction TB
        ME["MainEngine.send_order()"]
        OR["OrderRequest"]
        GW["BaseGateway.send_order()"]
        API["External API Call"]
    end

    UserIntent --> ME
    ME --> OR
    OR --> GW
    GW --> API
```
Sources: [vnpy/trader/engine.py:207-215](), [vnpy/trader/gateway.py:203-218]()

---

## Optimization Terms

### Brute Force (BF) Optimization
A method that evaluates every possible combination of parameters defined in `OptimizationSetting`. Handled by `run_bf_optimization` [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:218-220]().

### Genetic Algorithm (GA) Optimization
An evolutionary approach to find optimal parameters by simulating natural selection (crossover, mutation, selection). Handled by `run_ga_optimization` [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:230-233]().

Sources: [vnpy/trader/locale/en/LC_MESSAGES/vnpy.po:218-233]()