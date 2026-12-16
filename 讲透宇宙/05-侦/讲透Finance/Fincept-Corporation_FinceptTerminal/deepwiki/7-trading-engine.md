<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 7 Trading Engine · fetched 2026-11-12 -->

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp](fincept-qt/src/trading/brokers/aliceblue/AliceBlueBroker.cpp)
- [fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp](fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp)
- [fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp](fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp)
- [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp](fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp)
- [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h](fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp)
- [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h](fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h)
- [fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp](fincept-qt/src/trading/brokers/tradier/TradierBroker.cpp)
- [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp](fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp)
- [fincept-qt/src/trading/instruments/InstrumentService.cpp](fincept-qt/src/trading/instruments/InstrumentService.cpp)

</details>



## Purpose and Scope

The Fincept Terminal Trading Engine is a unified C++20/Qt6 architecture designed to handle high-performance trading across multiple asset classes and execution environments. It provides a consistent interface for paper trading, live broker connectivity (equities, options, futures), and cryptocurrency exchanges.

The engine abstracts away the complexities of different broker protocols (REST, WebSockets, OAuth2, and custom session-based gateways) and provides a centralized management system for orders, positions, and account balances via a standardized `BrokerInterface` [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.h:24-24]().

**Child Pages:**
- **[Broker Integration & Unified Trading](#7.1)**: Detail on the `BrokerInterface` abstraction, `BrokerRegistry`, and 20+ supported live brokers (Zerodha, IBKR, Fyers, Dhan, etc.).
- **[Crypto Trading](#7.2)**: Documentation for the `CryptoTradingScreen`, `ExchangeService` WebSocket sessions, and `CryptoCenterScreen`.
- **[Paper Trading & Order Matching](#7.3)**: Overview of the local `OrderMatcher`, virtual portfolio management, and the `PaperTrading` engine.

---

## High-Level Architecture

The Trading Engine follows a decoupled architecture where the UI communicates with services, which in turn delegate execution to specific broker or exchange adapters.

```mermaid
graph TB
    subgraph "UI Layer"
        EQ["EquityTradingScreen<br/>src/screens/equity_trading/"]
        CRY["CryptoTradingScreen<br/>src/screens/crypto_trading/"]
        PORT["PortfolioScreen<br/>src/screens/portfolio/"]
    end

    subgraph "Service Layer"
        UT["UnifiedTrading Facade<br/>trading/UnifiedTrading.h"]
        ES["ExchangeService<br/>trading/ExchangeService.h"]
        DSM["DataStreamManager<br/>trading/DataStreamManager.h"]
        INS["InstrumentService<br/>trading/instruments/InstrumentService.h"]
    end

    subgraph "Execution Layer"
        BR["BrokerRegistry<br/>BrokerInterface Implementations"]
        ESM["ExchangeSessionManager<br/>Crypto WS/REST Sessions"]
        PT["PaperTrading Engine<br/>OrderMatcher & PtPortfolio"]
    end

    subgraph "Data Persistence"
        DB["SQLite Database<br/>storage/sqlite/Database.h"]
        SEC["SecureStorage<br/>API Keys & Credentials"]
        REP["InstrumentRepository<br/>trading/instruments/InstrumentRepository.h"]
    end

    EQ --> UT
    CRY --> ES
    PORT --> DSM
    UT --> INS

    UT --> BR
    UT --> PT
    ES --> ESM
    ES --> PT
    
    BR --> SEC
    PT --> DB
    ESM --> SEC
    INS --> REP
```

**Diagram: Trading Engine Component Mapping**

This diagram maps high-level trading concepts to specific code entities. UI screens like `EquityTradingScreen` [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:71-85]() use the `UnifiedTrading` facade to route orders. The `InstrumentService` [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-43]() acts as the master resolver for broker-specific security IDs and tokens, ensuring that a symbol like "RELIANCE" is correctly mapped to "NSE:RELIANCE-EQ" for Fyers [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:26-30]() or a numeric `conid` for IBKR [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:191-197]().

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.cpp:1-15](), [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:26-30](), [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.cpp:191-197](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:71-85]()

---

## Unified Execution Flow

The terminal treats live trading and paper trading as swappable execution modes. The `EquityTradingScreen` supports a mode toggle that reroutes order execution from external APIs to the internal `OrderMatcher`.

### Order Routing Logic

| Component | Responsibility | Code Reference |
|-----------|----------------|----------------|
| `UnifiedTrading` | Facade for multi-broker equity/options execution. | `trading/UnifiedTrading.h` |
| `InstrumentService` | Resolves symbols to broker-specific tokens and manages master contracts. | [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-43]() |
| `BrokerHttp` | Singleton for making authenticated REST requests to broker APIs. | [fincept-qt/src/trading/brokers/fyers/FyersBroker.cpp:96-96]() |
| `OrderMatcher` | Local engine that simulates fills against real-time price data. | [fincept-qt/src/trading/ExchangeService.cpp:13-14]() |

### Instrument Normalization
A critical function of the Trading Engine is symbol normalization. Brokers have vastly different naming conventions (e.g., AngelOne uses numeric tokens, Saxo uses UIC codes, and IBKR uses contract IDs). The `InstrumentService` handles these mappings using specialized parsers like `ZerodhaInstrumentParser` and `FyersInstrumentParser` [fincept-qt/src/trading/instruments/InstrumentService.cpp:6-14]().

**Sources:** [fincept-qt/src/trading/instruments/InstrumentService.cpp:43-205](), [fincept-qt/src/trading/brokers/saxo/SaxoBankBroker.cpp:28-34](), [fincept-qt/src/trading/brokers/dhan/DhanBroker.cpp:77-85]()

---

## Core Trading Subsystems

### 1. Broker Integration & Live Trading
The terminal supports 20+ brokers. Each implementation inherits from `IBroker` and implements methods for `place_order`, `get_positions`, and `exchange_token`.
* **Zerodha**: Implements complex `AutoLogin` with TOTP generation [fincept-qt/src/trading/brokers/zerodha/ZerodhaAutoLogin.cpp:62-65]().
* **IBKR**: Connects via a local Client Portal Gateway at `https://localhost:5000` [fincept-qt/src/trading/brokers/ibkr/IBKRBroker.h:20-20]().
* **AngelOne**: Features auto-generating 6-digit TOTP from base32 secrets [fincept-qt/src/trading/brokers/angelone/AngelOneBroker.cpp:119-122]().

For details, see [Broker Integration & Unified Trading](#7.1).

### 2. Crypto Trading
The crypto subsystem is powered by `ExchangeSessionManager`, which manages individual `ExchangeSession` instances. It handles real-time data ingestion and order execution for major crypto exchanges.

For details, see [Crypto Trading](#7.2).

### 3. Paper Trading & Simulation
The `PaperTrading` system uses the `OrderMatcher` singleton to simulate execution. It listens to market data topics on the `DataHub` and matches pending virtual orders when price triggers are hit.

For details, see [Paper Trading & Order Matching](#7.3).

---

## Initialization and Lifecycle

The trading engine components are initialized in `main.cpp` during the application startup sequence.

```mermaid
sequenceDiagram
    participant M as main.cpp
    participant DH as DataHub
    participant IS as InstrumentService
    participant SR as SymbolResolver
    participant DSM as DataStreamManager

    M->>DH: register_metatypes()
    M->>IS: Initialize Instrument Database
    Note over IS: Registers Zerodha, Fyers, Dhan sources
    IS->>SR: register_source()
    M->>DSM: start_all_active()
```

**Diagram: Trading Engine Initialization Sequence**

1. **Meta-type Registration**: Ensures trading payloads (QuoteData, OrderData) can be passed through Qt's signal/slot system [fincept-qt/src/app/main.cpp:137-141]().
2. **Instrument Service**: Loads the local SQLite database for instruments and registers built-in sources (Zerodha, Fyers, Dhan) with the `SymbolResolver` [fincept-qt/src/trading/instruments/InstrumentService.cpp:205-212]().
3. **Data Streams**: `DataStreamManager` restores active account connections from the previous session [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:147-148]().

**Sources:** [fincept-qt/src/app/main.cpp:137-156](), [fincept-qt/src/trading/instruments/InstrumentService.cpp:205-215](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:130-148]()

---

## Session Persistence

The `SessionManager` and `ScreenStateManager` ensure that the trading environment (selected symbols, active accounts, and chart layouts) is preserved across restarts.

- `save_state()`: Captures the current account ID and selected symbol [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:93-103]().
- `restore_state()`: Re-establishes the UI state and resumes data streams upon screen visibility [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:105-124]().

**Sources:** [fincept-qt/src/core/session/SessionManager.h:22-28](), [fincept-qt/src/screens/equity_trading/EquityTradingScreen.cpp:93-124]()

---

