<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/index.rst](doc/advanced/index.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/profession.rst](doc/profession.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/reference/index.rst](doc/reference/index.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/mddatas.rst](doc/usage/mddatas.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [doc/version.rst](doc/version.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tqsdk/__init__.py](tqsdk/__init__.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/auth.py](tqsdk/auth.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_extension.py](tqsdk/data_extension.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/demo/ta_option.py](tqsdk/demo/ta_option.py)
- [tqsdk/diff.py](tqsdk/diff.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/multiaccount.py](tqsdk/multiaccount.py)
- [tqsdk/objs.py](tqsdk/objs.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/ta.py](tqsdk/ta.py)
- [tqsdk/tafunc.py](tqsdk/tafunc.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/tradeable/__init__.py](tqsdk/tradeable/__init__.py)
- [tqsdk/tradeable/otg/__init__.py](tqsdk/tradeable/otg/__init__.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)
- [tqsdk/web/index.html](tqsdk/web/index.html)
- [tqsdk/web/service-worker.js](tqsdk/web/service-worker.js)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the TqSdk codebase. It serves as a reference for onboarding engineers to understand the underlying architecture and domain-specific logic.

## Core System Concepts

### Diff Protocol
The fundamental data synchronization mechanism used by TqSdk. Instead of sending full data snapshots, the server (Market Data or Trading Gateway) sends only the "diffs" (changes) to the client. The client maintains a local memory image of the business data by merging these diffs.

*   **Implementation**: Handled primarily via `_merge_diff` and `_simple_merge_diff` functions.
*   **Data Flow**: Gateway -> `TqConnect` -> `TqApi` -> `_merge_diff` -> Local Data Entity.

Sources: [tqsdk/diff.py:1-100](), [tqsdk/api.py:63-63](), [README.md:65-68]()

### Wait Update (`wait_update`)
The central event loop driver in TqSdk. It is a blocking call that suspends the strategy execution until a new data packet (diff) is received from the server and merged into the local memory.

*   **Key Function**: `TqApi.wait_update(deadline=None)`
*   **Behavior**: Triggers the processing of all pending coroutines and returns `True` when data has changed.

Sources: [tqsdk/api.py:46-46](), [doc/quickstart.rst:85-88]()

### Entity
The base class for all data objects in TqSdk that are automatically synchronized via the Diff protocol. Any class inheriting from `Entity` can be updated dynamically when the underlying data in the API changes.

*   **Base Class**: `tqsdk.entity.Entity`
*   **Subclasses**: `Quote`, `Order`, `Position`, `Account`, `Kline`, `Tick`.

Sources: [tqsdk/entity.py:1-50](), [tqsdk/objs.py:10-13]()

---

## Code Entity Space Mapping

The following diagram bridges the natural language domain concepts to the specific classes and files within the TqSdk codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Data"]
        B["Trading Operations"]
        C["Strategy Control"]
        D["Data Analysis"]
    end

    subgraph "Code Entity Space"
        A --> E["tqsdk.objs.Quote"]
        A --> F["tqsdk.objs.Kline"]
        B --> G["tqsdk.tradeable.TqAccount"]
        B --> H["tqsdk.objs.Order"]
        C --> I["tqsdk.api.TqApi"]
        C --> J["tqsdk.lib.TargetPosTask"]
        D --> K["tqsdk.tafunc"]
        D --> L["tqsdk.data_series.DataSeries"]
    end

    I -- "manages" --> E
    I -- "executes" --> G
    J -- "uses" --> I
```
Sources: [tqsdk/api.py:92-104](), [tqsdk/objs.py:13-225](), [tqsdk/lib/target_pos_task.py:1-50](), [tqsdk/tafunc.py:1-10]()

---

## Domain Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Auth** | Authentication object containing user credentials for ShinnyTech services. | `tqsdk.auth.TqAuth` |
| **Backtest** | Simulation mode using historical data to validate strategy performance. | `tqsdk.backtest.TqBacktest` |
| **K-Line** | Candlestick data (Open, High, Low, Close, Volume) for a specific duration. | `tqsdk.objs.Kline` |
| **Quote** | Real-time market snapshot including best bid/ask and last price. | `tqsdk.objs.Quote` |
| **TargetPos** | A high-level task that automates orders to reach a target position volume. | `tqsdk.lib.TargetPosTask` |
| **TqSim** | Local simulation trading account that performs matching internally. | `tqsdk.tradeable.TqSim` |
| **Web GUI** | A built-in web server providing a visual dashboard for the strategy. | `tqsdk.tqwebhelper.TqWebHelper` |
| **Duration** | The time interval for K-lines, represented in nanoseconds (e.g., 60s = 60,000,000,000). | `tqsdk/api.py` |

Sources: [tqsdk/auth.py:1-20](), [tqsdk/backtest.py:34-68](), [tqsdk/objs.py:224-230](), [tqsdk/lib/target_pos_task.py:1-20](), [tqsdk/tqwebhelper.py:25-30]()

---

## Technical Architecture Components

### Communication Layer
TqSdk uses WebSockets to maintain persistent connections to market and trade gateways.

**Data Flow Architecture**
```mermaid
graph LR
    subgraph "Server Side"
        MD["Market Data Gateway"]
        TD["Trade Relay Gateway"]
    end

    subgraph "TqSdk Client"
        Conn["TqConnect"]
        Api["TqApi"]
        LocalData["Local Data Image (Entity)"]
    end

    MD -- "Diff Stream (WS)" --> Conn
    TD -- "Diff Stream (WS)" --> Conn
    Conn -- "Raw Packets" --> Api
    Api -- "_merge_diff()" --> LocalData
    Api -- "wait_update()" --> Strategy["User Strategy"]
```
Sources: [tqsdk/connect.py:1-100](), [tqsdk/api.py:63-63](), [README.md:47-52]()

### Tradeable Types
The SDK supports various "Tradeable" backends. These are classes that implement the trading interface for different account types.

*   **Real Accounts**: `TqAccount` (Brokerage), `TqCtp` (Direct CTP), `TqRohon` (Rohon).
*   **Simulation**: `TqSim` (Local), `TqKq` (ShinnyTech Demo Server).
*   **Management**: `TqMultiAccount` (Aggregator), `TqTradingUnit` (Strategy isolation).

Sources: [tqsdk/api.py:75-75](), [tqsdk/api.py:89-89](), [tqsdk/tradeable/__init__.py:1-10]()

### Data Series & Pandas Integration
TqSdk heavily utilizes `pandas` for data representation.
*   **`get_kline_serial`**: Returns a `TqDataFrame` which is a standard pandas DataFrame that updates in real-time.
*   **`tafunc`**: A library of technical analysis functions (MA, EMA, MACD) designed to work directly with these DataFrames.

Sources: [tqsdk/api.py:39-41](), [tqsdk/tafunc.py:7-10](), [tqsdk/objs_not_entity.py:69-70]()

---

## Specialized Abbreviations

*   **aid**: Action ID. A string field in every JSON packet sent between client and server (e.g., `subscribe_quote`, `insert_order`, `peek_message`).
*   **ins_list**: Instrument List. A comma-separated string of symbols (e.g., `"SHFE.rb2305,DCE.m2305"`).
*   **dur_nano**: Duration in nanoseconds. Used to identify K-line timeframes.
*   **snapshot**: A full data state sent at the beginning of a connection before incremental diffs start.

Sources: [tqsdk/api.py:121-143](), [tqsdk/backtest.py:147-150](), [tqsdk/tqwebhelper.py:120-130]()