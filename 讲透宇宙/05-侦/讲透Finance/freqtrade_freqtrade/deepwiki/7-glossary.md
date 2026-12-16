<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.freqai](docker/Dockerfile.freqai)
- [docs/configuration.md](docs/configuration.md)
- [docs/freqai.md](docs/freqai.md)
- [docs/includes/pricing.md](docs/includes/pricing.md)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [freqtrade/configuration/config_validation.py](freqtrade/configuration/config_validation.py)
- [freqtrade/configuration/deprecated_settings.py](freqtrade/configuration/deprecated_settings.py)
- [freqtrade/constants.py](freqtrade/constants.py)
- [freqtrade/enums/__init__.py](freqtrade/enums/__init__.py)
- [freqtrade/enums/marginmode.py](freqtrade/enums/marginmode.py)
- [freqtrade/enums/ordertypevalue.py](freqtrade/enums/ordertypevalue.py)
- [freqtrade/enums/pricetype.py](freqtrade/enums/pricetype.py)
- [freqtrade/enums/runmode.py](freqtrade/enums/runmode.py)
- [freqtrade/enums/signaltype.py](freqtrade/enums/signaltype.py)
- [freqtrade/enums/tradingmode.py](freqtrade/enums/tradingmode.py)
- [freqtrade/exchange/binance.py](freqtrade/exchange/binance.py)
- [freqtrade/exchange/binance_leverage_tiers.json](freqtrade/exchange/binance_leverage_tiers.json)
- [freqtrade/exchange/exchange.py](freqtrade/exchange/exchange.py)
- [freqtrade/exchange/kraken.py](freqtrade/exchange/kraken.py)
- [freqtrade/freqai/data_drawer.py](freqtrade/freqai/data_drawer.py)
- [freqtrade/freqai/data_kitchen.py](freqtrade/freqai/data_kitchen.py)
- [freqtrade/freqai/freqai_interface.py](freqtrade/freqai/freqai_interface.py)
- [freqtrade/freqai/utils.py](freqtrade/freqai/utils.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/persistence/migrations.py](freqtrade/persistence/migrations.py)
- [freqtrade/persistence/models.py](freqtrade/persistence/models.py)
- [freqtrade/persistence/trade_model.py](freqtrade/persistence/trade_model.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/templates/FreqaiExampleStrategy.py](freqtrade/templates/FreqaiExampleStrategy.py)
- [ft_client/requirements.txt](ft_client/requirements.txt)
- [requirements-freqai.txt](requirements-freqai.txt)
- [requirements-hyperopt.txt](requirements-hyperopt.txt)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/conftest_trades.py](tests/conftest_trades.py)
- [tests/exchange/test_binance.py](tests/exchange/test_binance.py)
- [tests/exchange/test_exchange.py](tests/exchange/test_exchange.py)
- [tests/exchange/test_kraken.py](tests/exchange/test_kraken.py)
- [tests/persistence/test_migrations.py](tests/persistence/test_migrations.py)
- [tests/persistence/test_persistence.py](tests/persistence/test_persistence.py)
- [tests/test_configuration.py](tests/test_configuration.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within Freqtrade. It serves as a technical reference for engineers to map natural language trading concepts to specific code entities and implementations.

## Core Bot Concepts

### FreqtradeBot
The central orchestrator of the application. It manages the internal state machine, initializes subsystems (Exchange, RPC, Wallets, Pairlists), and executes the main trading loop.
*   **Implementation**: `FreqtradeBot` class in [freqtrade/freqtradebot.py:74-78]().
*   **Initialization**: Handles configuration validation, database connection, and strategy loading [freqtrade/freqtradebot.py:80-156]().

### Worker
The process wrapper that runs the `FreqtradeBot` in a continuous loop. It handles heartbeats and ensures the bot continues processing even if non-fatal exceptions occur.
*   **Code Pointer**: `Worker` class in [freqtrade/worker.py:27]().

### Strategy (IStrategy)
The user-defined logic that dictates when to enter or exit trades. It defines indicators, entry/exit signals, and risk management parameters like stoploss and ROI.
*   **Interface**: `IStrategy` abstract base class [freqtrade/strategy/interface.py:52-61]().
*   **Lifecycle**: Includes methods for populating indicators, entry signals, and exit signals [freqtrade/strategy/interface.py:162-180]().

### DataProvider
A proxy object provided to strategies to access historical OHLCV data, orderbook information, and other market data without direct exchange interaction.
*   **Implementation**: `DataProvider` class in [freqtrade/data/dataprovider.py:20]().
*   **Usage in Strategy**: Accessible via `self.dp` within the strategy [freqtrade/strategy/interface.py:136]().

---

## Trading Domain Terms

### OHLCV
Acronym for **O**pen, **H**igh, **L**ow, **C**lose, **V**olume. This is the standard data format for "candles" in trading.
*   **Representation**: Handled as a `pandas.DataFrame` [freqtrade/exchange/exchange.py:22]().
*   **Columns**: Defined in [freqtrade/constants.py:11]() (mapping to `OHLCV_COLUMNS`).

### Pairlist
A set of tradable assets (e.g., `BTC/USDT`, `ETH/USDT`). Freqtrade uses a plugin-based system to dynamically filter and sort these pairs.
*   **Manager**: `PairListManager` [freqtrade/plugins/pairlistmanager.py:51]().
*   **Providers**: Includes `StaticPairList`, `VolumePairList`, etc. [freqtrade/constants.py:60-80]().

### Stake Currency
The currency used to buy assets. For example, in the pair `BTC/USDT`, `USDT` is the stake currency.
*   **Config**: Defined in the configuration file [freqtrade/constants.py:197]().

### ROI (Return on Investment)
A table-based exit mechanism where trades are closed automatically after a certain profit percentage is reached over a specific duration.
*   **Code Pointer**: `minimal_roi` attribute in `IStrategy` [freqtrade/strategy/interface.py:72]().

---

## Technical & Infrastructure Terms

### CCXT (CryptoCurrency eXchange Trading Library)
The underlying library used to communicate with over 100 cryptocurrency exchanges.
*   **Dependency**: [requirements.txt:11]().
*   **Abstraction**: Wrapped by the `Exchange` class [freqtrade/exchange/exchange.py:121]().

### Dry Run
A simulated trading mode where the bot executes trades against real market data but uses a local database and virtual wallet instead of sending orders to an exchange.
*   **Config**: `dry_run: true` [freqtrade/constants.py:198]().
*   **Wallet Simulation**: Uses `DRY_RUN_WALLET` constant [freqtrade/constants.py:85]().

### Backtesting
The process of testing a strategy against historical data to evaluate performance.
*   **Engine**: `Backtesting` class [freqtrade/optimize/backtesting.py:123-130]().
*   **Logic**: Simulates order fills using historical OHLCV candles [freqtrade/optimize/backtesting.py:93-120]().

### FreqAI
The machine learning subsystem that allows strategies to use models (like LightGBM, XGBoost, or Reinforcement Learning) to generate predictions.
*   **Interface**: `IFreqaiModel` [freqtrade/freqai/freqai_interface.py:36]().
*   **Data Handling**: Managed by `FreqaiDataKitchen` [freqtrade/freqai/data_kitchen.py:27]() and `FreqaiDataDrawer` [freqtrade/freqai/data_drawer.py:26]().

---

## Entity Relationship Diagrams

### Trading Execution Flow
This diagram maps natural language trading steps to the internal code entities responsible for them.

Title: "Trading Execution Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Market Movement"]
        B["Strategy Decision"]
        C["Order Execution"]
        D["Persistence"]
    end

    subgraph "Code Entity Space"
        direction LR
        E["Exchange Class"]
        F["IStrategy"]
        G["FreqtradeBot"]
        H["SQLAlchemy Models"]
    end

    A --> E
    E -- "OHLCV Data" --> F
    F -- "Entry/Exit Signal" --> G
    G -- "create_order()" --> E
    G -- "Update Trade State" --> H
    H -- "Order/Trade Records" --> D
```
**Sources**: [freqtrade/freqtradebot.py:74-126](), [freqtrade/exchange/exchange.py:121-200](), [freqtrade/persistence/trade_model.py:65-88]().

### System Component Architecture
This diagram illustrates how the different subsystems are instantiated and linked within the `FreqtradeBot` core.

Title: "Bot Component Linkage"
```mermaid
graph BT
    subgraph "FreqtradeBot [freqtradebot.py]"
        direction TB
        sub["StrategyResolver"] --> strat["IStrategy"]
        ex_res["ExchangeResolver"] --> ex["Exchange (ccxt)"]
        db["init_db()"] --> models["Trade/Order Models"]
        
        strat --> dp["DataProvider"]
        dp --> ex
        
        bot["FreqtradeBot Instance"]
        bot --> strat
        bot --> ex
        bot --> rpc["RPCManager"]
        bot --> pl["PairListManager"]
        bot --> wal["Wallets"]
    end
```
**Sources**: [freqtrade/freqtradebot.py:80-140](), [freqtrade/resolvers/exchange_resolver.py:43](), [freqtrade/strategy/interface.py:136-137]().

---

## Common Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **RPC** | Remote Procedure Call | The system used for bot control (Telegram, API). | [freqtrade/rpc/rpc_manager.py]() |
| **DCA** | Dollar Cost Averaging | Strategy of buying more of an asset as price drops. | `position_adjustment_enable` [freqtrade/strategy/interface.py:118]() |
| **TIF** | Time In Force | Instructions for how long an order remains active (GTC, FOK, IOC). | `ORDERTIF_POSSIBILITIES` [freqtrade/constants.py:30-31]() |
| **PnL** | Profit and Loss | The calculation of gains or losses on a trade. | `ProfitStruct` [freqtrade/persistence/trade_model.py:58-62]() |
| **OHLCV** | Open High Low Close Volume | Standard candle data format. | `DEFAULT_DATAFRAME_COLUMNS` [freqtrade/constants.py:11]() |

**Sources**: [freqtrade/constants.py:11-31](), [freqtrade/persistence/trade_model.py:58-62](), [freqtrade/strategy/interface.py:118]().