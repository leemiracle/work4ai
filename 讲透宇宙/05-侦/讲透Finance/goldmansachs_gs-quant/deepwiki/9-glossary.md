<!-- source: DeepWiki mcp.deepwiki.com · repo goldmansachs/gs-quant · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/README.md](.claude/skills/README.md)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [gs_quant/api/gs/data.py](gs_quant/api/gs/data.py)
- [gs_quant/api/gs/risk.py](gs_quant/api/gs/risk.py)
- [gs_quant/api/gs/risk_models.py](gs_quant/api/gs/risk_models.py)
- [gs_quant/api/risk.py](gs_quant/api/risk.py)
- [gs_quant/backtests/actions.py](gs_quant/backtests/actions.py)
- [gs_quant/backtests/backtest_objects.py](gs_quant/backtests/backtest_objects.py)
- [gs_quant/backtests/generic_engine.py](gs_quant/backtests/generic_engine.py)
- [gs_quant/backtests/generic_engine_action_impls.py](gs_quant/backtests/generic_engine_action_impls.py)
- [gs_quant/backtests/triggers.py](gs_quant/backtests/triggers.py)
- [gs_quant/base.py](gs_quant/base.py)
- [gs_quant/config/utils.py](gs_quant/config/utils.py)
- [gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb](gs_quant/documentation/04_backtesting/examples/03_GenericEngine/040314_gradual_entries.ipynb)
- [gs_quant/instrument/core.py](gs_quant/instrument/core.py)
- [gs_quant/markets/core.py](gs_quant/markets/core.py)
- [gs_quant/markets/historical.py](gs_quant/markets/historical.py)
- [gs_quant/markets/screens.py](gs_quant/markets/screens.py)
- [gs_quant/mcp/README.md](gs_quant/mcp/README.md)
- [gs_quant/mcp/__init__.py](gs_quant/mcp/__init__.py)
- [gs_quant/mcp/__main__.py](gs_quant/mcp/__main__.py)
- [gs_quant/mcp/client.py](gs_quant/mcp/client.py)
- [gs_quant/mcp/config.py](gs_quant/mcp/config.py)
- [gs_quant/mcp/dependencies.py](gs_quant/mcp/dependencies.py)
- [gs_quant/mcp/middleware.py](gs_quant/mcp/middleware.py)
- [gs_quant/models/risk_model.py](gs_quant/models/risk_model.py)
- [gs_quant/models/risk_model_utils.py](gs_quant/models/risk_model_utils.py)
- [gs_quant/risk/core.py](gs_quant/risk/core.py)
- [gs_quant/risk/result_handlers.py](gs_quant/risk/result_handlers.py)
- [gs_quant/session.py](gs_quant/session.py)
- [gs_quant/target/assets.py](gs_quant/target/assets.py)
- [gs_quant/target/common.py](gs_quant/target/common.py)
- [gs_quant/target/data.py](gs_quant/target/data.py)
- [gs_quant/target/indices.py](gs_quant/target/indices.py)
- [gs_quant/target/instrument.py](gs_quant/target/instrument.py)
- [gs_quant/target/monitor.py](gs_quant/target/monitor.py)
- [gs_quant/target/portfolios.py](gs_quant/target/portfolios.py)
- [gs_quant/target/reports.py](gs_quant/target/reports.py)
- [gs_quant/target/risk.py](gs_quant/target/risk.py)
- [gs_quant/target/risk_models.py](gs_quant/target/risk_models.py)
- [gs_quant/target/trades.py](gs_quant/target/trades.py)
- [gs_quant/test/backtest/test_generic_engine.py](gs_quant/test/backtest/test_generic_engine.py)
- [gs_quant/test/models/test_risk_model.py](gs_quant/test/models/test_risk_model.py)
- [gs_quant/test/timeseries/test_measures.py](gs_quant/test/timeseries/test_measures.py)
- [gs_quant/test/timeseries/test_measures_rates.py](gs_quant/test/timeseries/test_measures_rates.py)
- [gs_quant/timeseries/measures.py](gs_quant/timeseries/measures.py)
- [gs_quant/timeseries/measures_rates.py](gs_quant/timeseries/measures_rates.py)
- [setup.py](setup.py)

</details>



This glossary defines technical terms, financial concepts, and architectural components specific to the `gs-quant` codebase. It serves as a reference for onboarding engineers to navigate the domain-specific language used in the Marquee platform and quantitative finance toolkit.

## Core Platform and Session Concepts

### Marquee
The Goldman Sachs platform for institutional clients providing data, risk analytics, and execution services. `gs-quant` acts as the Pythonic interface to Marquee's REST and WebSocket APIs [gs_quant/session.py:42-53]().

### GsSession
The primary entry point for authentication and communication with Marquee. It manages OAuth2 flows, environment selection (DEV, QA, PROD), and provides both synchronous (`.sync`) and asynchronous (`.async_`) HTTP interfaces [gs_quant/session.py:91-214]().

### Environment
An enumeration defining the target deployment of the Marquee backend.
*   `PROD`: Production environment for live data and trading.
*   `QA`: Testing environment for pre-release features.
*   `DEV`: Development environment for internal GS use [gs_quant/session.py:57-61]().

### DataContext
A context manager used to define the temporal scope (start date, end date) and frequency for data lookups and timeseries calculations [gs_quant/api/gs/data.py:36-37]().

---

## Financial Instrument Terminology

### Asset
The base class for all tradable or trackable entities. Assets are identified by a unique `mqid` and categorized by `AssetClass` and `AssetType` [gs_quant/markets/securities.py:44-45]().

### AssetClass
Broad categorization of financial instruments. Common values include `Equity`, `Rates`, `FX`, `Commod`, `Credit`, and `Cash` [gs_quant/target/common.py:55-77]().

### AssetType
A more granular classification within an `AssetClass`. Examples include `Stock`, `Index`, `Swap`, `Option`, `Future`, and `Custom Basket` [gs_quant/target/common.py:99-226]().

### Instrument
A code representation of a financial contract (e.g., `IRSwap`, `FXOption`). Unlike a static `Asset`, an `Instrument` typically contains parameters like `notional_amount`, `termination_date`, and `strike` required for pricing [gs_quant/instrument/core.py:23-24]().

### SecurityMaster
The interface for mapping identifiers (ISIN, CUSIP, Ticker) to Marquee IDs (`mqid`) and searching for asset metadata [gs_quant/markets/securities.py:44-50]().

### Mapping "Natural Language" to Code Entities (Instruments)

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["'A Stock'"]
        B["'Interest Rate Swap'"]
        C["'Foreign Exchange'"]
    end

    subgraph "Code Entity Space (gs_quant.target.instrument)"
        A --> A1["Stock (Class)"]
        B --> B1["IRSwap (Class)"]
        C --> C1["FXForward (Class)"]
        
        A1 -- "inherits" --> D["Instrument (Base)"]
        B1 -- "inherits" --> D
        C1 -- "inherits" --> D
    end

    subgraph "Enums (gs_quant.target.common)"
        A1 -.-> E["AssetClass.Equity"]
        B1 -.-> F["AssetClass.Rates"]
        C1 -.-> G["AssetClass.FX"]
    end
```
**Sources:** [gs_quant/target/instrument.py:23-102](), [gs_quant/target/common.py:55-77](), [gs_quant/instrument/core.py:23-24]()

---

## Risk and Pricing Concepts

### PricingContext
A context manager that batches risk requests. When code inside a `PricingContext` block calls a calculation, the request is queued and sent as a single bulk request to the Marquee Risk API upon exiting the block [gs_quant/markets/core.py](), [gs_quant/api/gs/risk.py:53-65]().

### RiskMeasure
A definition of a risk metric to be calculated, such as `Price`, `Delta`, `Gamma`, or `Vega`. These are passed to the `calc()` methods [gs_quant/backtests/backtest_objects.py:37-51]().

### GsRiskApi
The implementation layer for executing risk calculations. It supports standard POST requests and persistent WebSocket connections for long-running batch calculations [gs_quant/api/gs/risk.py:46-106]().

---

## Backtesting Vocabulary

### GenericEngine
An event-driven backtesting engine that processes a `Strategy` across a series of `states` (dates). It evaluates `Triggers` and executes `Actions` [gs_quant/backtests/generic_engine.py:89-137]().

### Trigger
A condition that determines when an action should be taken during a backtest.
*   `DateTrigger`: Fires on specific dates.
*   `PeriodicTrigger`: Fires at regular intervals (e.g., monthly).
*   `MktTrigger`: Fires based on market data levels [gs_quant/backtests/triggers.py]().

### Action
The operation performed when a trigger fires.
*   `AddTradeAction`: Adds a new instrument to the portfolio.
*   `HedgeAction`: Offsets specific risk exposures.
*   `ExitTradeAction`: Closes out existing positions [gs_quant/backtests/actions.py:26-36]().

### Strategy
A container for a set of triggers and their associated actions, defining the logic of a backtest [gs_quant/backtests/strategy.py:49]().

---

## Data and Timeseries Terms

### Dataset
A collection of related data points (e.g., "EDR_EOD_PRICES"). Datasets are the primary way users access historical market data [gs_quant/data/core.py:35-37]().

### Measure
A specific function decorated with `@plot_measure` that retrieves and processes data from a dataset to return a `pd.Series` (e.g., `implied_volatility`) [gs_quant/timeseries/measures.py:57-58]().

### ExtendedSeries
A subclass of `pd.Series` used in `gs-quant` to attach metadata, such as `dataset_ids`, to timeseries results [gs_quant/timeseries/measures.py:86-101]().

### Data Flow from API to Timeseries

```mermaid
graph LR
    subgraph "API Layer"
        API["GsDataApi.get_data()"]
    end

    subgraph "Processing Layer"
        M["Measure Function (e.g. tm.price)"]
        H["preprocess_implied_vol_strikes_eq"]
    end

    subgraph "Data Structures"
        DF["MarketDataResponseFrame"]
        ES["ExtendedSeries (pd.Series)"]
    end

    API --> DF
    DF --> M
    M --> H
    H --> ES
```
**Sources:** [gs_quant/api/gs/data.py:31-41](), [gs_quant/timeseries/measures.py:31-59](), [gs_quant/timeseries/measures.py:86-101]()

---

## AI and MCP Integration

### MCP (Model Context Protocol)
An open standard that allows AI models (like Claude) to access external tools and data. `gs-quant` implements an MCP server to expose financial functions to LLMs [gs_quant/mcp/README.md]().

### Claude Skill
A bundled set of instructions and tool definitions (in `.claude/skills`) that teach an AI agent how to use `gs-quant` for specific workflows like "Portfolio Construction" or "Risk Analysis" [.claude/skills/README.md]().

### mcp_tool
A decorator used in `gs_quant.mcp` to register a Python function as a tool that can be discovered and called by an MCP client [gs_quant/mcp/__init__.py]().

---

## Summary Table of Key Classes

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **GsSession** | `gs_quant.session.GsSession` | Manages connection and auth to Marquee APIs. |
| **Instrument** | `gs_quant.instrument.core.Instrument` | Base class for financial contracts with pricing parameters. |
| **PricingContext** | `gs_quant.markets.PricingContext` | Batches risk requests for efficient execution. |
| **GenericEngine** | `gs_quant.backtests.generic_engine.GenericEngine` | Event-driven engine for running strategy backtests. |
| **RiskMeasure** | `gs_quant.common.RiskMeasure` | Definition of a financial risk metric (Price, Delta, etc.). |
| **Dataset** | `gs_quant.data.Dataset` | Interface for querying Marquee data catalogs. |

**Sources:** [gs_quant/session.py:216](), [gs_quant/instrument/core.py:23](), [gs_quant/backtests/generic_engine.py:89](), [gs_quant/backtests/backtest_objects.py:37](), [gs_quant/api/gs/data.py:31]()