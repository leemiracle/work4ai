<!-- source: DeepWiki mcp.deepwiki.com · repo StockSharp/StockSharp · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [BusinessEntities/ExchangeBoard_Instances.cs](BusinessEntities/ExchangeBoard_Instances.cs)
- [BusinessEntities/Exchange_Instances.cs](BusinessEntities/Exchange_Instances.cs)
- [Localization.Generator/Localization.Generator.csproj](Localization.Generator/Localization.Generator.csproj)
- [Localization/MediaIconAttribute.cs](Localization/MediaIconAttribute.cs)
- [Media/logos/Alor_logo.svg](Media/logos/Alor_logo.svg)
- [Media/logos/Tinkoff_logo.svg](Media/logos/Tinkoff_logo.svg)
- [Media/logos/bybit_logo.svg](Media/logos/bybit_logo.svg)
- [Media/logos/ctrader_logo.svg](Media/logos/ctrader_logo.svg)
- [Media/logos/devexperts_logo.svg](Media/logos/devexperts_logo.svg)
- [Media/logos/gaincapital_logo.svg](Media/logos/gaincapital_logo.svg)
- [Media/logos/rithmic_logo.svg](Media/logos/rithmic_logo.svg)
- [Media/logos/tradier_logo.svg](Media/logos/tradier_logo.svg)
- [Media/logos/trading_technologies_logo.svg](Media/logos/trading_technologies_logo.svg)
- [Messages/BoardCodes.cs](Messages/BoardCodes.cs)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh.md](README.zh.md)
- [Samples/common_connectors.props](Samples/common_connectors.props)
- [Samples/common_samples.props](Samples/common_samples.props)
- [StockSharp.sln](StockSharp.sln)
- [StockSharp_Tests.sln](StockSharp_Tests.sln)
- [Tests/Properties/usings.cs](Tests/Properties/usings.cs)
- [Tests/Tests.csproj](Tests/Tests.csproj)
- [common_target_common.props](common_target_common.props)
- [common_target_source_generator.props](common_target_source_generator.props)
- [common_target_standard.props](common_target_standard.props)
- [common_versions.props](common_versions.props)

</details>



This document provides a high-level introduction to the StockSharp trading platform, its architectural design, core components, and organizational structure. It serves as the starting point for understanding the codebase.

For detailed information about specific subsystems:
- Platform applications (Designer, Terminal, Hydra, Shell): see [Platform Components](#1.1)
- Build configuration and project dependencies: see [Build System and Project Structure](#1.2)
- Message-passing architecture: see [Message System](#2.1)
- Adapter chain details: see [Message Adapter Architecture](#3)
- Storage implementation: see [Data Storage and Persistence](#4)
- Trading strategies: see [Trading and Strategy Execution](#5)

**Sources:** [README.md:1-208]()

## What is StockSharp

StockSharp is a free, open-source .NET trading platform designed for algorithmic and manual trading across global markets including crypto exchanges, stocks, futures, options, and forex. The platform supports 100+ exchange connections and provides both end-user applications and a comprehensive API for developers.

The codebase is organized as a Visual Studio solution (`StockSharp.sln`) containing 170+ projects written in C# 12.0, targeting .NET Standard 2.0 for maximum compatibility.

**Key Capabilities:**
- **Multi-market connectivity**: Unified interface to 100+ exchanges via `IMessageAdapter` implementations
- **Strategy development**: Visual Designer, C# API, F# support, Python integration
- **Historical testing**: Backtesting with `HistoryEmulationConnector` and order matching simulation
- **Market data management**: Automatic download, storage, and retrieval via `IStorageRegistry`
- **Real-time trading**: Live order management, position tracking, risk controls

**Sources:** [README.md:9-12](), [common_target_common.props:1-60](), [common_versions.props:1-34](), [StockSharp.sln:1-5]()

## High-Level Architecture

StockSharp follows a layered architecture with message-passing between components. The central abstraction is the `Connector` class which routes messages through a chain of adapters (`IMessageAdapter`) to external systems.

```mermaid
graph TB
    subgraph "Application Layer"
        Designer["Designer<br/>(Visual Strategy Builder)"]
        Terminal["Terminal<br/>(Trading UI)"]
        Shell["Shell<br/>(Strategy Execution)"]
        Hydra["Hydra<br/>(Data Downloader)"]
        CustomApp["Custom Applications<br/>(via Connector API)"]
    end
    
    subgraph "Core Layer"
        Connector["Connector<br/>(Algo/Connector.cs)"]
        BasketAdapter["BasketMessageAdapter<br/>(Algo/BasketMessageAdapter.cs)"]
        AdapterChain["Message Adapter Chain<br/>(20+ specialized adapters)"]
    end
    
    subgraph "Data Layer"
        StorageRegistry["StorageRegistry<br/>(Algo/Storages/StorageRegistry.cs)"]
        CsvEntityRegistry["CsvEntityRegistry<br/>(Algo/Storages/Csv/CsvEntityRegistry.cs)"]
        MarketDataDrive["LocalMarketDataDrive<br/>(Algo/Storages/LocalMarketDataDrive.cs)"]
    end
    
    subgraph "Exchange Connectors"
        ExchangeAdapter1["Binance Connector<br/>(Connectors/Binance/)"]
        ExchangeAdapter2["InteractiveBrokers<br/>(via IMessageAdapter)"]
        ExchangeAdapter3["FIX Protocol<br/>(via IMessageAdapter)"]
    end
    
    Designer --> Connector
    Terminal --> Connector
    Shell --> Connector
    Hydra --> StorageRegistry
    CustomApp --> Connector
    
    Connector --> BasketAdapter
    BasketAdapter --> AdapterChain
    AdapterChain --> ExchangeAdapter1
    AdapterChain --> ExchangeAdapter2
    AdapterChain --> ExchangeAdapter3
    
    AdapterChain --> StorageRegistry
    StorageRegistry --> CsvEntityRegistry
    StorageRegistry --> MarketDataDrive
```

**Architecture Principles:**

1. **Message-Driven Communication**: All interactions use strongly-typed messages inheriting from `Message` base class. The `MessageTypes` enumeration defines 100+ message types for market data, orders, positions, etc.

2. **Adapter Chain Pattern**: Messages flow through a decorator chain where each `IMessageAdapter` adds specific functionality (subscription management, candle building, risk rules, storage, etc).

3. **Multi-Exchange Aggregation**: `BasketMessageAdapter` routes messages to multiple exchange connectors simultaneously, enabling cross-exchange strategies.

4. **Separation of Concerns**: Business logic (`BusinessEntities`), wire protocol messages (`Messages`), algorithmic trading (`Algo`), and UI (`Terminal`, `Designer`) are separate projects.

**Sources:** [README.md:66-97](), High-level diagrams (Diagram 1, Diagram 2)

## Core Components

### Business Entities Layer

The `BusinessEntities` project defines domain objects used throughout the platform:

| Class | Purpose | File |
|-------|---------|------|
| `Exchange` | Represents a trading venue (NYSE, Binance, etc) | [BusinessEntities/Exchange_Instances.cs:1-1119]() |
| `ExchangeBoard` | Specific market/board within an exchange | [BusinessEntities/ExchangeBoard_Instances.cs:1-2184]() |
| `Security` | Tradable instrument (stock, future, option, crypto) | Referenced in domain model |
| `Order` | Trade order with state tracking | Referenced in order lifecycle |
| `Trade` | Executed transaction | Referenced in execution messages |
| `Portfolio` | Account/portfolio position aggregation | Referenced in position tracking |

The platform includes pre-defined instances for 100+ global exchanges:

```mermaid
graph LR
    Exchange["Exchange"]
    
    Moex["Exchange.Moex<br/>(Moscow Exchange)"]
    Nyse["Exchange.Nyse<br/>(New York SE)"]
    Binance["Exchange.Binance<br/>(Binance)"]
    Cme["Exchange.Cme<br/>(Chicago Mercantile)"]
    
    Exchange --> Moex
    Exchange --> Nyse
    Exchange --> Binance
    Exchange --> Cme
    
    Forts["ExchangeBoard.Forts<br/>(futures board)"]
    Micex["ExchangeBoard.Micex<br/>(stock board)"]
    Nasdaq["ExchangeBoard.Nasdaq<br/>(NASDAQ board)"]
    
    Moex --> Forts
    Moex --> Micex
    Nyse --> Nasdaq
```

Each `Exchange` includes localized full names via `LocalizedStrings` and country codes. Each `ExchangeBoard` defines working hours, time zones, special holidays, and expiry times.

**Sources:** [BusinessEntities/Exchange_Instances.cs:1-1119](), [BusinessEntities/ExchangeBoard_Instances.cs:1-2184](), [Messages/BoardCodes.cs:1-836]()

### Messages Layer

The `Messages` project defines the message protocol used for all communication:

```mermaid
graph TB
    Message["Message<br/>(base class)"]
    
    MarketData["Market Data Messages"]
    Execution["Execution Messages"]
    Portfolio["Portfolio Messages"]
    Control["Control Messages"]
    
    Message --> MarketData
    Message --> Execution
    Message --> Portfolio
    Message --> Control
    
    Level1["Level1ChangeMessage<br/>(best bid/ask, last price)"]
    QuoteChange["QuoteChangeMessage<br/>(order book depth)"]
    ExecutionMsg["ExecutionMessage<br/>(trades, orders)"]
    Candle["CandleMessage<br/>(OHLCV bars)"]
    
    MarketData --> Level1
    MarketData --> QuoteChange
    MarketData --> Candle
    Execution --> ExecutionMsg
    
    Subscribe["SubscriptionCommandMessage<br/>(subscribe/unsubscribe)"]
    Connect["ConnectMessage<br/>(connection control)"]
    
    Control --> Subscribe
    Control --> Connect
```

Messages are serialized/deserialized for network transmission and storage. The `MessageTypes` enumeration provides unique identifiers for efficient routing.

**Sources:** High-level diagrams (Message System references), README example code

### Connector and Adapters

The `Connector` class in the `Algo` project is the primary API for client applications. It manages connections, subscriptions, and order routing through the adapter infrastructure:

```csharp
// From README.md:69-97
var connector = new Connector();
var security = connector.LookupById("AAPL@NASDAQ");
var subscription = new Subscription(DataType.TimeFrame(TimeSpan.FromMinutes(1)), security);
connector.CandleReceived += (sub, candle) => { /* strategy logic */ };
connector.Subscribe(subscription);
connector.Connect();
```

The `BasketMessageAdapter` aggregates multiple exchange adapters and routes messages based on security/portfolio mappings. The adapter chain includes approximately 20 specialized adapters organized into functional layers:

- **Connection Management**: `OfflineMessageAdapter`, `HeartbeatMessageAdapter`
- **Subscription**: `SubscriptionMessageAdapter`, `SubscriptionOnlineMessageAdapter`
- **Data Transformation**: `CandleBuilderMessageAdapter`, `OrderLogMessageAdapter`, `Level1DepthBuilderAdapter`
- **Risk & Position**: `RiskMessageAdapter`, `PositionMessageAdapter`, `PnLMessageAdapter`, `SlippageMessageAdapter`
- **Storage**: `StorageMessageAdapter`, `BufferMessageAdapter`
- **Security ID**: `SecurityNativeIdMessageAdapter`, `SecurityMappingMessageAdapter`

**Sources:** [README.md:69-97](), High-level diagrams (Diagram 2 - Message Adapter Chain)

## Supported Markets

StockSharp provides native connectors for 100+ exchanges and brokers. Each connector is implemented as an `IMessageAdapter` in the `Connectors/` directory or distributed as a NuGet package.

### Cryptocurrency Exchanges (Sample)

| Exchange | Package/Directory | Documentation Link |
|----------|-------------------|-------------------|
| Binance | Connectors/Binance/ | doc.stocksharp.com/topics/api/connectors/crypto_exchanges/binance.html |
| Coinbase | Connectors/Coinbase/ | doc.stocksharp.com/topics/api/connectors/crypto_exchanges/coinbase.html |
| BitStamp | Connectors/BitStamp/ | doc.stocksharp.com/topics/api/connectors/crypto_exchanges/bitstamp.html |
| Bitmex | StockSharp.Bitmex | doc.stocksharp.com/topics/api/connectors/crypto_exchanges/bitmex.html |
| OKEx | StockSharp.Okex | doc.stocksharp.com/topics/api/connectors/crypto_exchanges/okex.html |

### Traditional Markets (Sample)

| Market Type | Connector | Protocol |
|-------------|-----------|----------|
| Stocks/Futures | Interactive Brokers | Native API via IMessageAdapter |
| Stocks/Options | AlpacaMarkets | REST + WebSocket |
| Futures | Trading Technologies | Native protocol |
| FIX-based | FIX Protocol | FIX 4.2, 4.4, 5.0 |
| Forex | MT4/MT5 | MetaTrader API |
| Forex | cTrader | cTrader protocol |

The complete list includes 100+ connectors spanning crypto, equities, derivatives, and forex markets globally. Sample connector configuration is available in example projects:

**Sources:** [README.md:99-197](), [StockSharp.sln:27-42]() (Connectors folder), [Samples/common_connectors.props:1-9]()

## Application Suite

StockSharp includes four production-ready applications built on the platform:

### Designer - Visual Strategy Builder

A visual programming environment for creating trading strategies without code. Users drag-and-drop components (indicators, conditions, orders) to build strategy logic. Supports:
- Visual flow-based strategy design
- Embedded C# editor for custom logic
- Built-in debugger
- Schema import/export for team collaboration
- Connection to all supported exchanges

The `Diagram.Core` project provides the visual composition engine.

### Terminal - Trading Application

A charting and trading terminal for manual trading:
- Multi-timeframe charts (Volume, Tick, Range, P&F, Renko candles)
- Direct chart trading (click-to-trade)
- Market depth visualization
- Cluster and Box charts
- Volume Profile analysis

### Hydra - Market Data Downloader

Automated market data collection and storage:
- Scheduled downloads from 100+ sources
- High compression storage format
- CSV/Excel/XML export
- Network synchronization between Hydra instances
- Programmatic data access via `IStorageRegistry`

### Shell - Strategy Execution Framework

A customizable strategy execution environment with full source code:
- Parallel strategy execution
- Live and backtesting modes
- Performance monitoring and statistics
- Designer schema integration
- Schedule-based strategy launching

**Sources:** [README.md:15-65](), [StockSharp.sln:1-4]() (solution structure)

## Development Stack

### Technology Foundation

| Component | Version | Configuration File |
|-----------|---------|-------------------|
| Language | C# 12.0 | [common_versions.props:3]() |
| Target Framework | .NET Standard 2.0 | [common_target_standard.props:4]() |
| Company | StockSharp Platform LLC | [common_target_common.props:20]() |
| Version | 5.0.0 | [common_target_common.props:21]() |
| License | Free / Open Source | [README.md:11]() |

### Key Dependencies

The platform uses 28+ managed dependencies with centralized version control:

| Dependency | Version Variable | Purpose |
|------------|------------------|---------|
| Ecng.* | `$(EcngVer)` = 1.0.* | Foundation libraries (collections, serialization, logging) |
| Math.NET Numerics | `$(MathNumVer)` = 5.0.0 | Numerical computing for indicators |
| Protobuf-net | `$(ProtobufNetVer)` = 3.1.17 | Efficient message serialization |
| Microsoft.CodeAnalysis | `$(MicrosoftCodeAnalysisVer)` = 4.12.0 | C# compilation for Designer/Analytics |
| AWS SDK | `$(AWSSDKVer)` = 4.* | Cloud storage integration |
| GeneticSharp | `$(GeneticSharpVer)` = 3.1.4 | Genetic algorithm optimization |

**Sources:** [common_versions.props:1-34](), [common_target_common.props:1-60]()

### Project Organization

The solution contains 170+ projects organized into categories:

```mermaid
graph TB
    Solution["StockSharp.sln"]
    
    CoreProjects["Core Projects<br/>(10 projects)"]
    ConnectorProjects["Connector Projects<br/>(100+ exchanges)"]
    SampleProjects["Sample Projects<br/>(40+ examples)"]
    TestProjects["Test Projects"]
    ToolProjects["Tool Projects<br/>(generators, extractors)"]
    
    Solution --> CoreProjects
    Solution --> ConnectorProjects
    Solution --> SampleProjects
    Solution --> TestProjects
    Solution --> ToolProjects
    
    Algo["Algo<br/>(Core trading logic)"]
    Messages["Messages<br/>(Message protocol)"]
    BusinessEntities["BusinessEntities<br/>(Domain model)"]
    Localization["Localization<br/>(Multi-language)"]
    Configuration["Configuration<br/>(Settings management)"]
    
    CoreProjects --> Algo
    CoreProjects --> Messages
    CoreProjects --> BusinessEntities
    CoreProjects --> Localization
    CoreProjects --> Configuration
    
    BasicSamples["01_Basic<br/>(Connection, Orders)"]
    CandleSamples["02_Candles<br/>(Candle handling)"]
    StorageSamples["03_Storage<br/>(Data storage)"]
    StrategySamples["06_Strategies<br/>(Trading strategies)"]
    
    SampleProjects --> BasicSamples
    SampleProjects --> CandleSamples
    SampleProjects --> StorageSamples
    SampleProjects --> StrategySamples
```

Sample projects demonstrate platform features with increasing complexity:
- `01_Basic`: Connection, instrument lookup, order registration
- `02_Candles`: Real-time and historical candle processing
- `03_Storage`: Local and remote data storage
- `04_Indicators`: Technical indicator usage
- `05_Chart`: Charting integration
- `06_Strategies`: Strategy implementation patterns
- `07_Testing`: Backtesting and optimization
- `08_Misc`: Logging, unit conversion
- `09_Advanced`: Multi-connection, data persistence
- `10_CrossPlatform`: Console applications

**Sources:** [StockSharp.sln:1-945](), [Samples/common_samples.props:1-21]()

### Build System

The build uses hierarchical MSBuild property files for centralized configuration:

```mermaid
graph TB
    CommonTarget["common_target_common.props<br/>(Base configuration)"]
    CommonVersions["common_versions.props<br/>(Dependency versions)"]
    
    TargetStandard["common_target_standard.props<br/>(.NET Standard 2.0)"]
    TargetTests["common_target_tests.props<br/>(MSTest configuration)"]
    TargetGenerator["common_target_source_generator.props<br/>(Roslyn analyzers)"]
    
    SamplesCommon["Samples/common_samples.props<br/>(Sample project config)"]
    SamplesConnectors["Samples/common_connectors.props<br/>(Connector references)"]
    
    CommonTarget --> TargetStandard
    CommonTarget --> TargetTests
    CommonTarget --> TargetGenerator
    CommonTarget --> SamplesCommon
    
    CommonVersions --> CommonTarget
    
    SamplesCommon --> SamplesConnectors
    
    Projects["All .csproj files<br/>import appropriate .props"]
    
    TargetStandard --> Projects
    TargetTests --> Projects
    SamplesCommon --> Projects
```

**Key Build Properties:**
- Assembly naming: `StockSharp.$(MSBuildProjectName)` pattern ([common_target_common.props:5-8]())
- Company info: StockSharp Platform LLC ([common_target_common.props:20]())
- Copyright: Dynamic year generation ([common_target_common.props:24]())
- Versioning: 5.0.0 with UTC build timestamp ([common_target_common.props:21-25]())
- CLS compliance: Enabled for library projects ([common_target_common.props:50-52]())

### CI/CD Pipeline

Cross-platform testing via GitHub Actions:

```yaml
# From .github/workflows/dotnet.yml
on:
  push:
    branches: [ master ]
  pull_request:

jobs:
  build:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    
    steps:
      - uses: actions/setup-dotnet@v4
        with:
          dotnet-version: 9.0.x
      - run: dotnet build StockSharp_Tests.sln --configuration Release
      - run: dotnet test StockSharp_Tests.sln --no-build --configuration Release
```

The test solution (`StockSharp_Tests.sln`) contains a subset of projects for fast CI execution across Linux, Windows, and macOS.

**Sources:** [.github/workflows/dotnet.yml:1-35](), [common_target_common.props:1-60](), [common_target_tests.props]() (referenced), [StockSharp_Tests.sln:1-145]()

## Localization and Configuration

### Multi-Language Support

The `Localization` project provides 1000+ localized string resources supporting multiple languages (English, Russian, Chinese). Resources are generated at compile-time via Roslyn source generators:

- `LocalizedStrings` class: Main resource accessor with properties for each string
- `LocalizedStrings_Dots` class: Period-appended variants for UI labels
- `LocalizedStrings_Items` class: Categorized string collections
- `translation.json`: Translation data for additional languages

Exchange names, error messages, and UI text are all localized. Example usage:

```csharp
// From BusinessEntities/Exchange_Instances.cs:11
public static Exchange Test { get; } = new()
{
    Name = "TEST",
    FullNameLoc = LocalizedStrings.TestExchangeKey,
};
```

**Sources:** High-level diagrams (Diagram 5 - Localization System), [Localization.Generator/Localization.Generator.csproj:1-22]()

### Configuration Management

The `Configuration` project and `Paths` class centralize all file system paths and settings:

- Company data directory
- Application data storage
- Market data storage location
- Log file directory
- Snapshot storage
- Security ID mappings (NativeID, Mapping, Extended)

Configuration uses JSON serialization by default with automatic backup mechanisms for safe file operations.

**Sources:** High-level diagrams (Diagram 5 - Configuration System), [README.md:1-208]() (references to configuration)

## Getting Started

To begin using StockSharp:

1. **For End Users**: Download pre-built applications (Designer, Terminal, Hydra, Shell) from stocksharp.com/products/download/

2. **For Developers**: Clone the repository and reference the NuGet packages or build from source:
   ```bash
   git clone https://github.com/StockSharp/StockSharp
   cd StockSharp
   dotnet build StockSharp.sln
   ```

3. **Sample Applications**: Explore the `Samples/` directory with 40+ working examples organized by complexity level

4. **Documentation**: Comprehensive documentation available at doc.stocksharp.com

5. **Community**: Join Telegram chat at t.me/stocksharpchat for support

**Next Steps:**
- Review [Platform Components](#1.1) for application details
- Explore [Message System](#2.1) for protocol understanding
- Study [Message Adapter Architecture](#3) for connector development
- Examine [Trading and Strategy Execution](#5) for strategy creation

**Sources:** [README.md:1-208](), [StockSharp.sln:1-945](), [.github/workflows/dotnet.yml:1-35]()

---

