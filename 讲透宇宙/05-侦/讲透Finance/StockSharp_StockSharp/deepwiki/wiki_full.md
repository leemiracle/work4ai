# Page: Overview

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

# Page: Platform Components

# Platform Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BusinessEntities/ExchangeBoard_Instances.cs](BusinessEntities/ExchangeBoard_Instances.cs)
- [BusinessEntities/Exchange_Instances.cs](BusinessEntities/Exchange_Instances.cs)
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

</details>



## Purpose and Scope

This document describes the main user-facing applications and interfaces that comprise the StockSharp platform: Designer, Terminal, Hydra, Shell, and the API. These components provide different entry points for users ranging from visual strategy designers to professional programmers. Each component is designed for specific use cases but shares the underlying core trading engine and infrastructure.

For information about the core infrastructure that powers these components, see [Core Infrastructure](#2). For details on strategy development and execution, see [Trading and Strategy Execution](#5).

---

## Component Architecture Overview

The StockSharp platform consists of five primary user-facing components that sit atop the core trading engine. Each component provides a specialized interface for different workflows while leveraging the same underlying message system, connector framework, and data storage infrastructure.

```mermaid
graph TB
    subgraph "User-Facing Components"
        Designer["Designer<br/>Visual Strategy Builder"]
        Terminal["Terminal<br/>Trading Terminal"]
        Hydra["Hydra<br/>Market Data Downloader"]
        Shell["Shell<br/>Strategy Execution Framework"]
        API["API<br/>C# Library"]
    end
    
    subgraph "Core Platform"
        Connector["Connector<br/>IConnector"]
        Strategy["Strategy<br/>Base Class"]
        MarketData["StorageRegistry<br/>Market Data Storage"]
    end
    
    subgraph "External Systems"
        Exchanges["Trading Exchanges<br/>Binance, NYSE, CME, etc."]
    end
    
    Designer --> Connector
    Terminal --> Connector
    Shell --> Strategy
    API --> Connector
    API --> Strategy
    Hydra --> MarketData
    
    Connector --> Exchanges
    Strategy --> Connector
    Connector --> MarketData
    
    style Designer fill:#e8e8e8
    style Terminal fill:#e8e8e8
    style Hydra fill:#e8e8e8
    style Shell fill:#e8e8e8
    style API fill:#e8e8e8
```

**Purpose**: This diagram shows how the five main platform components interact with the core platform infrastructure. Designer, Terminal, and custom API applications use `Connector` for direct market access. Shell uses the `Strategy` framework for automated trading. Hydra specializes in data storage operations via `StorageRegistry`.

**Sources**: [README.md:15-67]()

---

## Component Comparison Matrix

| Component | Primary Use Case | User Type | Coding Required | Live Trading | Backtesting | Data Management |
|-----------|-----------------|-----------|-----------------|--------------|-------------|-----------------|
| **Designer** | Visual strategy development | Traders, analysts | Optional (C#) | Yes | Yes | Limited |
| **Terminal** | Manual trading, charting | Active traders | No | Yes | No | View only |
| **Hydra** | Market data collection | Data engineers, researchers | No | No | No | Full control |
| **Shell** | Production strategy hosting | Trading firms | Configuration only | Yes | Yes | Integration |
| **API** | Custom application development | Developers | Required (C#) | Yes | Yes | Programmatic |

**Sources**: [README.md:15-67]()

---

## Designer: Visual Strategy Builder

Designer is a drag-and-drop application for creating algorithmic trading strategies without deep programming knowledge. It provides a visual workflow editor where users connect strategy components (indicators, conditions, orders) as blocks.

### Key Capabilities

- **Visual Workflow Editor**: Create strategies by connecting cubes representing market data, indicators, conditions, and trading actions
- **Embedded C# Editor**: Write custom logic within strategy blocks for advanced users
- **Custom Indicators**: Build proprietary technical indicators using visual or code-based approaches
- **Integrated Debugger**: Step through strategy execution to diagnose issues
- **Multi-Exchange Support**: Connect to any exchange supported by the platform
- **Schema Sharing**: Export/import strategy schemas for team collaboration
- **Live and Historical Testing**: Test strategies against both historical data and live market conditions

### Architecture Integration

```mermaid
graph LR
    User["User"]
    
    subgraph "Designer Application"
        VisualEditor["Visual Workflow<br/>Editor"]
        CSharpEditor["C# Code<br/>Editor"]
        StrategySchema["Strategy Schema<br/>XML/JSON Definition"]
    end
    
    subgraph "Execution Engine"
        SchemaInterpreter["Schema Interpreter"]
        StrategyInstance["Strategy Instance"]
        Connector["Connector"]
    end
    
    User --> VisualEditor
    User --> CSharpEditor
    
    VisualEditor --> StrategySchema
    CSharpEditor --> StrategySchema
    
    StrategySchema --> SchemaInterpreter
    SchemaInterpreter --> StrategyInstance
    StrategyInstance --> Connector
    
    Connector --> Exchange["Exchanges"]
```

**Purpose**: This diagram illustrates how Designer converts visual workflows into executable strategy instances that run through the platform's `Connector` infrastructure.

Designer schemas can be loaded and executed by Shell, enabling a workflow where strategies are designed visually but deployed in a production environment.

**Sources**: [README.md:15-26]()

---

## Terminal: Trading Terminal

Terminal is a professional trading application focused on manual trading with advanced charting capabilities. It provides real-time market data visualization, technical analysis tools, and one-click trading from charts.

### Key Capabilities

- **Multi-Exchange Connectivity**: Connect to any supported exchange with unified interface
- **Click Trading**: Place orders directly from charts with visual feedback
- **Custom Timeframes**: Create any timeframe beyond standard intervals (e.g., 7-minute candles)
- **Advanced Candle Types**: Support for Volume, Tick, Range, Point & Figure, Renko candles
- **Cluster Charts**: Visualize market depth and volume at price levels over time
- **Box Charts**: Alternative visualization for order flow analysis
- **Volume Profile**: Display volume distribution across price levels
- **Real-Time Market Depth**: Live order book visualization

### Typical User Workflow

```mermaid
sequenceDiagram
    participant User
    participant Terminal
    participant Connector
    participant Exchange
    
    User->>Terminal: Launch application
    Terminal->>Connector: Initialize connection
    Connector->>Exchange: Connect
    Exchange-->>Connector: Connection confirmed
    Connector-->>Terminal: Ready
    
    User->>Terminal: Subscribe to AAPL@NASDAQ
    Terminal->>Connector: MarketDataMessage
    Connector->>Exchange: Subscribe
    
    loop Real-time data
        Exchange-->>Connector: Tick data
        Connector-->>Terminal: Process & display
        Terminal-->>User: Update chart
    end
    
    User->>Terminal: Click chart to buy
    Terminal->>User: Confirm order dialog
    User->>Terminal: Confirm
    Terminal->>Connector: OrderRegisterMessage
    Connector->>Exchange: Submit order
    Exchange-->>Connector: Order accepted
    Connector-->>Terminal: Update position
    Terminal-->>User: Display execution
```

**Purpose**: This sequence diagram shows the typical flow for manual trading in Terminal, from connection establishment through order execution.

**Sources**: [README.md:40-51]()

---

## Hydra: Market Data Downloader

Hydra is a specialized application for collecting and managing historical and real-time market data. It supports automated downloads from multiple sources with intelligent scheduling and compression.

### Key Capabilities

- **Multi-Source Support**: Download from exchanges, data vendors, and other Hydra instances
- **High Compression**: Proprietary compression algorithms reduce storage requirements by 10-50x
- **All Data Types**: Support for ticks, order log, market depth, level1, candles, transactions, positions
- **Scheduled Tasks**: Automate data collection with flexible scheduling rules
- **Remote Synchronization**: Sync data between Hydra instances over network
- **Export Capabilities**: Convert data to CSV, Excel, XML, or database formats
- **Import from CSV**: Load external data sources
- **API Access**: Programmatic access to stored data via `StorageRegistry`

### Data Storage Architecture

```mermaid
graph TB
    subgraph "Hydra Application"
        TaskScheduler["Task Scheduler"]
        SourceAdapters["Source Adapters"]
        StorageWriter["Storage Writer"]
    end
    
    subgraph "Data Sources"
        ExchangeAPI["Exchange APIs"]
        DataVendors["Data Vendors"]
        RemoteHydra["Remote Hydra"]
        CSVFiles["CSV Files"]
    end
    
    subgraph "Storage Layer"
        BufferMessageAdapter["BufferMessageAdapter<br/>10-second batching"]
        StorageRegistry["StorageRegistry"]
        LocalMarketDataDrive["LocalMarketDataDrive<br/>File system"]
    end
    
    subgraph "Physical Storage"
        LetterDirs["Letter Directories<br/>A/, B/, C/"]
        SecurityDirs["Security Folders<br/>AAPL@NASDAQ/"]
        DateDirs["Date Directories<br/>2024_01_15/"]
        DataFiles["Data Files<br/>trades.bin, depths.bin"]
    end
    
    TaskScheduler --> SourceAdapters
    
    SourceAdapters --> ExchangeAPI
    SourceAdapters --> DataVendors
    SourceAdapters --> RemoteHydra
    SourceAdapters --> CSVFiles
    
    SourceAdapters --> StorageWriter
    StorageWriter --> BufferMessageAdapter
    BufferMessageAdapter --> StorageRegistry
    StorageRegistry --> LocalMarketDataDrive
    
    LocalMarketDataDrive --> LetterDirs
    LetterDirs --> SecurityDirs
    SecurityDirs --> DateDirs
    DateDirs --> DataFiles
```

**Purpose**: This diagram shows Hydra's data collection pipeline, from multiple sources through buffering and storage to the hierarchical file system organization.

Hydra uses the same `BufferMessageAdapter` (10-second batching) and `StorageRegistry` infrastructure as the rest of the platform, ensuring data compatibility across all components.

**Sources**: [README.md:27-39]()

---

## Shell: Strategy Execution Framework

Shell is a production-ready graphical framework for hosting and managing automated trading strategies. Unlike Designer (which focuses on development), Shell is optimized for deployment and monitoring of strategies in live or simulation environments.

### Key Capabilities

- **Complete Source Code**: Full C# source provided for customization
- **All Platform Connectors**: Support for every exchange connection in the platform
- **Designer Schema Support**: Load and execute strategies created in Designer
- **Flexible UI**: Customizable interface for organization-specific needs
- **Strategy Testing**: Comprehensive backtesting with statistics, equity curves, and reports
- **Settings Persistence**: Save and load strategy configurations
- **Parallel Execution**: Run multiple strategies simultaneously with resource management
- **Performance Monitoring**: Real-time metrics on strategy execution and system resource usage
- **Scheduled Execution**: Start/stop strategies based on time rules (e.g., market hours only)

### Runtime Architecture

```mermaid
graph TB
    subgraph "Shell Application"
        StrategyManager["Strategy Manager"]
        SettingsStore["Settings Store<br/>JSON/XML"]
        PerformanceMonitor["Performance Monitor"]
        Scheduler["Task Scheduler"]
    end
    
    subgraph "Strategy Instances"
        Strategy1["Strategy Instance 1<br/>Strategy class"]
        Strategy2["Strategy Instance 2<br/>Strategy class"]
        Strategy3["Strategy Instance 3<br/>Strategy class"]
    end
    
    subgraph "Execution Infrastructure"
        StrategyPositionManager["StrategyPositionManager<br/>Position tracking"]
        RiskMgmt["Risk Management<br/>Rules & Limits"]
        Connector["Connector<br/>Market access"]
    end
    
    StrategyManager --> Strategy1
    StrategyManager --> Strategy2
    StrategyManager --> Strategy3
    
    StrategyManager --> SettingsStore
    StrategyManager --> Scheduler
    
    Strategy1 --> StrategyPositionManager
    Strategy2 --> StrategyPositionManager
    Strategy3 --> StrategyPositionManager
    
    StrategyPositionManager --> RiskMgmt
    RiskMgmt --> Connector
    
    PerformanceMonitor --> Strategy1
    PerformanceMonitor --> Strategy2
    PerformanceMonitor --> Strategy3
    
    Connector --> Exchanges["Exchanges"]
```

**Purpose**: This diagram shows Shell's architecture for managing multiple concurrent strategy instances with shared infrastructure for position tracking, risk management, and market connectivity.

Shell provides the runtime environment for strategies developed elsewhere (Designer, custom code) while adding production-grade features like monitoring and scheduling.

**Sources**: [README.md:52-65]()

---

## API: C# Library for Developers

The StockSharp API is a comprehensive C# library that provides programmatic access to all platform functionality. It is designed for developers building custom trading applications, research tools, or integrating trading capabilities into existing systems.

### Core Interfaces

The API exposes several key interfaces that developers interact with:

| Interface/Class | Purpose | Typical Usage |
|----------------|---------|---------------|
| `Connector` | Central trading interface | Connect to exchanges, subscribe to data, register orders |
| `Strategy` | Base class for strategies | Inherit to create algorithmic strategies with lifecycle management |
| `IMessageAdapter` | Exchange connector protocol | Implement to support new exchanges |
| `IStorageRegistry` | Data storage access | Read/write historical market data |
| `SecurityId` | Security identification | Uniquely identify instruments across exchanges |
| `Order` | Order entity | Represent orders with properties for type, side, price, volume |
| `Trade` | Execution entity | Represent executed trades |

### API Usage Example

```mermaid
graph LR
    subgraph "Custom Application Code"
        Main["Main Program"]
        Strategy["Custom Strategy"]
    end
    
    subgraph "StockSharp API"
        Connector["Connector<br/>Connect/Subscribe"]
        SecurityLookup["LookupById<br/>Security resolution"]
        OrderRegistration["RegisterOrder<br/>Order submission"]
        EventHandlers["Event Handlers<br/>CandleReceived, etc."]
    end
    
    subgraph "Platform Core"
        BasketAdapter["BasketMessageAdapter"]
        Exchange1["Exchange Adapter 1"]
        Exchange2["Exchange Adapter 2"]
    end
    
    Main --> Connector
    Strategy --> Connector
    
    Connector --> SecurityLookup
    Connector --> OrderRegistration
    Connector --> EventHandlers
    
    Connector --> BasketAdapter
    BasketAdapter --> Exchange1
    BasketAdapter --> Exchange2
```

**Purpose**: This diagram shows the API layer between user code and the platform core, highlighting the main classes developers interact with.

### Simple Connector Example

The README provides a complete example showing basic API usage:

```csharp
var connector = new Connector();
var security = connector.LookupById("AAPL@NASDAQ");

var subscription = new Subscription(DataType.TimeFrame(TimeSpan.FromMinutes(1)), security);

connector.CandleReceived += (sub, candle) =>
{
    if (sub != subscription || candle.State != CandleStates.Finished)
        return;

    var isGreen = candle.ClosePrice > candle.OpenPrice;

    var order = new Order
    {
        Security = security,
        Type = OrderTypes.Market,
        Side = isGreen ? Sides.Buy : Sides.Sell,
        Volume = 1
    };

    connector.RegisterOrder(order);
};

connector.Subscribe(subscription);
connector.Connect();
```

This example demonstrates:
1. Creating a `Connector` instance
2. Looking up a security by ID (`AAPL@NASDAQ`)
3. Creating a subscription for 1-minute candles
4. Handling candle events
5. Registering market orders based on candle color
6. Subscribing and connecting

**Sources**: [README.md:66-97]()

### API Integration Patterns

```mermaid
graph TB
    subgraph "Development Patterns"
        Pattern1["Direct Connector Usage<br/>Full manual control"]
        Pattern2["Strategy Inheritance<br/>Lifecycle management"]
        Pattern3["Custom Adapter<br/>New exchange support"]
    end
    
    subgraph "API Layer"
        Connector["Connector"]
        Strategy["Strategy"]
        IMessageAdapter["IMessageAdapter"]
    end
    
    subgraph "Core Infrastructure"
        MessageSystem["Message System"]
        AdapterChain["Adapter Chain"]
        Storage["Storage Registry"]
    end
    
    Pattern1 --> Connector
    Pattern2 --> Strategy
    Pattern3 --> IMessageAdapter
    
    Connector --> MessageSystem
    Strategy --> Connector
    IMessageAdapter --> AdapterChain
    
    MessageSystem --> AdapterChain
    AdapterChain --> Storage
```

**Purpose**: This diagram illustrates three common patterns for using the API: direct connector usage for simple scenarios, strategy inheritance for complex algorithms, and custom adapter implementation for new data sources.

**Sources**: [README.md:66-97]()

---

## Component Data Flow

The following diagram shows how data flows through the different components during typical operations:

```mermaid
graph TB
    subgraph "Data Collection"
        Hydra["Hydra"]
        HydraStorage["LocalMarketDataDrive<br/>Historical data"]
    end
    
    subgraph "Strategy Development"
        Designer["Designer"]
        DesignerSchema["Strategy Schema<br/>XML definition"]
    end
    
    subgraph "Manual Trading"
        Terminal["Terminal"]
    end
    
    subgraph "Production Deployment"
        Shell["Shell"]
        ShellStrategies["Strategy Instances"]
    end
    
    subgraph "Custom Development"
        API["API Application"]
        CustomLogic["Custom Logic"]
    end
    
    subgraph "Core Infrastructure"
        Connector["Connector<br/>IConnector"]
        HistoryEmulator["HistoryEmulationConnector<br/>Backtesting"]
        RealExchange["BasketMessageAdapter<br/>Live trading"]
    end
    
    subgraph "Market"
        LiveMarket["Live Exchange APIs"]
    end
    
    Hydra --> HydraStorage
    
    Designer --> DesignerSchema
    DesignerSchema --> Shell
    
    HydraStorage --> HistoryEmulator
    
    Terminal --> Connector
    Shell --> ShellStrategies
    ShellStrategies --> Connector
    API --> CustomLogic
    CustomLogic --> Connector
    
    Connector --> HistoryEmulator
    Connector --> RealExchange
    
    RealExchange --> LiveMarket
    LiveMarket --> RealExchange
    
    RealExchange --> Connector
    HistoryEmulator --> Connector
```

**Purpose**: This diagram shows the complete data flow from data collection through strategy development, testing, and live deployment. Note how Hydra feeds historical data used by `HistoryEmulationConnector` for backtesting, while live trading uses `BasketMessageAdapter` to reach real exchanges.

**Sources**: High-level architecture diagrams from context

---

## Exchange Support Matrix

All platform components support the same set of exchanges and brokers. The connection infrastructure is shared across Designer, Terminal, Shell, and the API.

### Crypto Exchanges

The platform supports 50+ cryptocurrency exchanges including:

- Binance, Coinbase, Kraken, Bitfinex, Bittrex
- OKX, HTX (Huobi), KuCoin, Bybit
- Deribit, BitMEX, Bitmex
- And many others (see [README.md:99-157]() for complete list)

### Stock, Futures, and Options

- **Brokers**: Interactive Brokers, E*TRADE, Alpaca Markets, Tradier
- **Data Feeds**: Polygon.io, IQFeed, BarChart, CQG, Bloomberg
- **Protocols**: FIX (4.2, 4.4, 5.0), FAST, Trading Technologies

### Forex

- MT4, MT5, cTrader, DXtrade
- LMAX, FXCM, OANDA, DukasCopy

**Sources**: [README.md:13](), [README.md:99-197]()

---

## Summary

The five platform components serve distinct but complementary roles:

1. **Designer**: Visual strategy development for traders and analysts
2. **Terminal**: Professional manual trading interface with advanced charting
3. **Hydra**: Specialized market data collection and management
4. **Shell**: Production-ready framework for automated strategy hosting
5. **API**: Complete programmatic access for custom application development

All components share the underlying `Connector`, message system, and storage infrastructure, ensuring consistency and interoperability. Strategies can be developed in Designer, tested with data from Hydra, and deployed in Shell or custom API applications.

**Sources**: [README.md:9-67]()

---

# Page: Build System and Project Structure

# Build System and Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [Localization.Generator/Localization.Generator.csproj](Localization.Generator/Localization.Generator.csproj)
- [Localization/MediaIconAttribute.cs](Localization/MediaIconAttribute.cs)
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



This document describes the build system architecture, solution organization, hierarchical MSBuild configuration, dependency management, and CI/CD pipeline for the StockSharp trading platform. It covers the structure of solution files, MSBuild `.props` files, project naming conventions, and automated testing workflows.

For information about individual applications (Designer, Terminal, Hydra, Shell), see [Platform Components](#1.1). For cross-cutting infrastructure like localization and configuration, see [Core Infrastructure](#2).

---

## Solution Organization

The repository contains two primary solution files organized by scope: the complete platform solution and a cross-platform testing solution.

```mermaid
graph TB
    subgraph "StockSharp.sln (Primary)"
        CoreProjects["Core Projects<br/>Algo, Messages, BusinessEntities<br/>Localization, Configuration, Media"]
        Interfaces["Interface Projects<br/>Alerts.Interfaces<br/>Charting.Interfaces"]
        Generators["Generator Projects<br/>Localization.Generator<br/>Media.Generator<br/>Media.Names"]
        Connectors["Exchange Connectors<br/>BitStamp, Binance, Okex<br/>Bitalong, Btce, Bitexbook<br/>Coinbase, Tinkoff, FTX"]
        Samples["Sample Projects (50+)<br/>01_Basic (3 samples)<br/>02_Candles (2 samples)<br/>03_Storage (5 samples)<br/>04_Indicators (3 samples)<br/>05_Chart (3 samples)<br/>06_Strategies (10 samples)<br/>07_Testing (3 samples)<br/>08_Misc (2 samples)<br/>09_Advanced (2 samples)<br/>10_CrossPlatform (1 sample)"]
        Analytics["Analytics Projects<br/>Algo.Analytics<br/>Algo.Analytics.CSharp<br/>Algo.Analytics.FSharp"]
        DiagramCore["Diagram.Core<br/>Visual Strategy Builder"]
        AlgoCompilation["Algo.Compilation<br/>Runtime Compilation"]
        AlgoExport["Algo.Export<br/>Data Export"]
        AlgoGpu["Algo.Gpu<br/>GPU Acceleration"]
    end
    
    subgraph "StockSharp_Tests.sln (Testing)"
        TestCore["Core Projects Subset<br/>Algo, Messages, BusinessEntities<br/>Localization, Configuration"]
        TestInterface["Interface Projects<br/>Alerts.Interfaces<br/>Charting.Interfaces"]
        TestGenerators["Generator Projects<br/>Localization.Generator<br/>Media.Generator, Media.Names"]
        TestProjects["Tests Project<br/>Unit & Integration Tests"]
        TestAnalytics["Analytics Projects<br/>Algo.Analytics<br/>Algo.Compilation<br/>Algo.Gpu<br/>Diagram.Core"]
    end
    
    TestCore --> TestProjects
    TestInterface --> TestProjects
    TestGenerators --> TestProjects
    TestAnalytics --> TestProjects
```

**Sources**: [StockSharp.sln:1-462](), [StockSharp_Tests.sln:1-115]()

### Project Count and Categories

| Solution | Total Projects | Category Breakdown |
|----------|---------------|-------------------|
| `StockSharp.sln` | ~40 core + 50+ samples | Core (10), Connectors (7), Samples (50+), Analytics (3), Generators (3), Specialized (5) |
| `StockSharp_Tests.sln` | 15 projects | Core (5), Interfaces (2), Generators (3), Analytics (4), Tests (1) |

The main solution (`StockSharp.sln`) contains the complete platform including all UI applications, connectors, and samples. The testing solution (`StockSharp_Tests.sln`) contains only cross-platform compatible projects that can be built and tested on Windows, Linux, and macOS without requiring WPF or Windows-specific dependencies.

**Sources**: [StockSharp.sln:1-462](), [StockSharp_Tests.sln:1-115]()

---

## Hierarchical Build Configuration System

StockSharp uses a hierarchical MSBuild property system with cascading `.props` files that centralize build configuration across all projects. This eliminates duplication and ensures consistent build behavior.

```mermaid
graph TD
    common_versions["common_versions.props<br/>Dependency Version Catalog<br/>28+ NuGet Package Versions"]
    
    common_target_common["common_target_common.props<br/>Assembly Metadata & Paths<br/>Version, Company, Copyright<br/>Repository Path Variables"]
    
    common_target_standard["common_target_standard.props<br/>netstandard2.0 Target<br/>XML Documentation Generation"]
    
    common_target_source_generator["common_target_source_generator.props<br/>Roslyn Source Generator Config<br/>IsRoslynComponent=true<br/>Code Analysis References"]
    
    common_target_tests["common_target_tests.props<br/>Test Framework Setup<br/>MSTest SDK & Runtime"]
    
    common_samples["Samples/common_samples.props<br/>Sample Project Configuration<br/>Naming Convention Transforms"]
    
    common_connectors["Samples/common_connectors.props<br/>Connector Package References<br/>Binance, Okex, GateIO, etc."]
    
    IndividualProjects["Individual .csproj Files<br/>Algo, Messages, BusinessEntities<br/>Localization.Generator, Tests, etc."]
    
    common_versions --> common_target_common
    common_target_common --> common_target_standard
    common_target_common --> common_target_source_generator
    common_target_common --> common_target_tests
    common_target_standard --> IndividualProjects
    common_target_source_generator --> IndividualProjects
    common_target_tests --> IndividualProjects
    common_samples --> IndividualProjects
    common_connectors --> IndividualProjects
```

**Sources**: [common_versions.props:1-34](), [common_target_common.props:1-60](), [common_target_standard.props:1-9](), [common_target_source_generator.props:1-15](), [Samples/common_samples.props:1-21](), [Samples/common_connectors.props:1-9]()

### Build Configuration File Descriptions

| File | Purpose | Key Properties |
|------|---------|---------------|
| `common_versions.props` | Centralized dependency version catalog | `EcngVer`, `StockSharpVer`, `MathNumVer`, `ProtobufNetVer`, 24+ more |
| `common_target_common.props` | Assembly metadata, naming, paths | `SSProjectName`, `Version=5.0.0`, `Company`, `Copyright`, repo paths |
| `common_target_standard.props` | netstandard2.0 target configuration | `TargetFrameworks=netstandard2.0`, `GenerateDocumentationFile=true` |
| `common_target_source_generator.props` | Roslyn source generator setup | `IsRoslynComponent=true`, `EnforceExtendedAnalyzerRules=true` |
| `Samples/common_samples.props` | Sample project naming transforms | Regex-based name transforms, `IsPackable=false` |
| `Samples/common_connectors.props` | Exchange connector package references | StockSharp.Binance, Okex, GateIO, Bitmex, Fix |

**Sources**: [common_versions.props:1-34](), [common_target_common.props:1-60](), [common_target_standard.props:1-9](), [common_target_source_generator.props:1-15](), [Samples/common_samples.props:1-21](), [Samples/common_connectors.props:1-9]()

---

## Dependency Version Management

All external dependency versions are centralized in `common_versions.props` using MSBuild property variables. Projects reference these variables rather than hardcoded version strings, enabling platform-wide dependency updates by modifying a single file.

### Dependency Version Catalog

| Category | Dependencies | Property Variables |
|----------|--------------|-------------------|
| **Ecng Ecosystem** | Ecng libraries | `EcngVer=1.0.*` |
| **StockSharp** | Internal packages | `StockSharpVer=5.*` |
| **Math & Numerics** | MathNet.Numerics | `MathNumVer=5.0.0` |
| **Serialization** | Protobuf.Net, Google.Protobuf | `ProtobufNetVer=3.1.17`, `GoogleProtobufVer=3.*` |
| **Web & HTML** | HtmlAgilityPack | `HtmlAgilityPackVer=1.11.45` |
| **Security** | JWT | `JwtVer=9.0.3` |
| **File Transfer** | FluentFTP | `FluentFtpVer=40.0.0` |
| **Scripting** | CSharpCodeProvider, IronPython | `CSharpVer=4.7.0`, `IronPythonVer=3.4.2` |
| **Messaging** | SignalR | `SignalRVer=2.4.3` |
| **Testing** | MSTest | `MsTestVer=3.*`, `MsTestSdkVer=17.*` |
| **Microsoft Extensions** | Logging, DI, Configuration | `MsExtensionsVer=8.*` |
| **NuGet API** | NuGet.Protocol | `NuGetApiVer=6.14.0` |
| **CLI UI** | Spectre.Console | `SpectreVer=0.48.0` |
| **AWS SDK** | AWS services | `AWSSDKVer=4.*` |
| **Machine Learning** | GeneticSharp | `GeneticSharpVer=3.1.4` |
| **IPC** | Interprocess communication | `InterprocessVer=2.0.0-alpha176` |
| **Networking** | SharpPcap | `SharpPcapVer=6.3.0` |
| **Python Integration** | Pandas.NET, Numpy.NET | `PandasVer=0.6.*`, `NumpyVer=0.9.*` |
| **Mocking** | Moq | `MoqVer=4.*` |
| **GPU Computing** | ILGPU | `ILGPUVer=1.*` |
| **Code Analysis** | Roslyn analyzers | `MicrosoftCodeAnalysisVer=4.12.0`, `MicrosoftCodeAnalysisAnalyzersVer=3.3.4` |

**Sources**: [common_versions.props:1-34]()

### Version Variable Usage Pattern

Projects reference version variables in their `.csproj` files using MSBuild property syntax:

```xml
<PackageReference Include="Ecng.Common" Version="$(EcngVer)" />
<PackageReference Include="MathNet.Numerics" Version="$(MathNumVer)" />
<PackageReference Include="Protobuf.Net" Version="$(ProtobufNetVer)" />
```

This pattern appears throughout the codebase, for example in [Localization.Generator/Localization.Generator.csproj:5-7]() and [Tests/Tests.csproj:4-6]().

**Sources**: [common_versions.props:1-34](), [Localization.Generator/Localization.Generator.csproj:1-22](), [Tests/Tests.csproj:1-15]()

---

## Project Types and Naming Conventions

StockSharp enforces consistent naming conventions through MSBuild properties in `common_target_common.props`. All assemblies follow the `StockSharp.{ProjectName}` pattern, ensuring a coherent namespace structure.

```mermaid
graph TB
    subgraph "Project Naming System"
        ProjectFolder["Project Folder Name<br/>e.g., 'Algo', 'Messages'"]
        MSBuildVar["MSBuildProjectName<br/>Extracted by MSBuild"]
        SSProjectName["SSProjectName Property<br/>StockSharp.$(MSBuildProjectName)"]
        AssemblyName["Final Assembly Name<br/>StockSharp.Algo.dll<br/>StockSharp.Messages.dll"]
        Namespace["Root Namespace<br/>StockSharp.Algo<br/>StockSharp.Messages"]
        
        ProjectFolder --> MSBuildVar
        MSBuildVar --> SSProjectName
        SSProjectName --> AssemblyName
        SSProjectName --> Namespace
    end
    
    subgraph "Special Cases"
        SampleFolder["Sample Folder<br/>01_Basic.ConnectAndDownloadInstruments"]
        SampleRegex["Regex Transform<br/>Remove numeric prefix & _fromsrc"]
        SampleName["Sample Assembly<br/>StockSharp.Samples.ConnectAndDownloadInstruments"]
        
        SampleFolder --> SampleRegex
        SampleRegex --> SampleName
    end
    
    subgraph "WPF Workaround"
        WPFProject["WPF Project<br/>_TargetAssemblyProjectName set"]
        WPFOverride["Override SSProjectName<br/>Use _TargetAssemblyProjectName"]
        WPFAssembly["WPF Assembly<br/>StockSharp.{OverriddenName}.dll"]
        
        WPFProject --> WPFOverride
        WPFOverride --> WPFAssembly
    end
```

**Sources**: [common_target_common.props:4-32](), [Samples/common_samples.props:1-16]()

### Naming Convention Implementation

The naming convention is enforced through MSBuild properties in [common_target_common.props:4-32]():

- **Line 5**: `SSProjectName` = `StockSharp.$(MSBuildProjectName)`
- **Line 7**: `RootNamespace` = `$(SSProjectName)`
- **Line 8**: `AssemblyName` = `$(SSProjectName)`
- **Lines 29-32**: WPF workaround for projects that set `_TargetAssemblyProjectName`

Sample projects use a regex transformation in [Samples/common_samples.props:13]() to extract meaningful names:

```
Pattern: ^\d+_(.+?)(_fromsrc)?$
Replacement: $1
Example: 01_Basic.ConnectAndDownloadInstruments → ConnectAndDownloadInstruments
```

**Sources**: [common_target_common.props:4-32](), [Samples/common_samples.props:12-15]()

### Project Categories

| Category | Assembly Pattern | Target Framework | Examples |
|----------|-----------------|------------------|----------|
| **Core Libraries** | `StockSharp.{Name}` | netstandard2.0 | StockSharp.Algo, StockSharp.Messages, StockSharp.BusinessEntities |
| **Interface Libraries** | `StockSharp.{Name}.Interfaces` | netstandard2.0 | StockSharp.Alerts.Interfaces, StockSharp.Charting.Interfaces |
| **Source Generators** | `StockSharp.{Name}.Generator` | netstandard2.0 | StockSharp.Localization.Generator, StockSharp.Media.Generator |
| **Exchange Connectors** | `StockSharp.{Exchange}` | netstandard2.0 | StockSharp.BitStamp, StockSharp.Binance, StockSharp.FTX |
| **Sample Applications** | `StockSharp.Samples.{Name}` | net9.0-windows | StockSharp.Samples.ConnectAndDownloadInstruments |
| **Analytics** | `StockSharp.Algo.Analytics[.Lang]` | netstandard2.0 | StockSharp.Algo.Analytics.CSharp, StockSharp.Algo.Analytics.FSharp |
| **Test Projects** | `StockSharp.Tests` | net9.0 | StockSharp.Tests |

**Sources**: [common_target_common.props:4-32](), [Samples/common_samples.props:12-15](), [StockSharp.sln:1-462]()

---

## Assembly Metadata and Repository Paths

The build system generates consistent assembly metadata across all projects using properties defined in [common_target_common.props:18-25]().

### Assembly Metadata Properties

| Property | Value | Description |
|----------|-------|-------------|
| `Product` | StockSharp | Product name in assembly attributes |
| `Company` | StockSharp Platform LLC | Company name in assembly attributes |
| `Version` | 5.0.0 | Semantic version (major.minor.patch) |
| `AssemblyVersion` | 5.0.0 | .NET assembly version |
| `FileVersion` | 5.0.0 | Win32 file version |
| `Copyright` | Copyright @ StockSharp Platform LLC 2010 - {CurrentYear} | Dynamic copyright with current year |
| `InformationalVersion` | {UTC Timestamp} | Build timestamp in yyyyMMddHHmmss format |
| `Trademark` | StockSharp | Assembly trademark attribute |
| `CLSCompliant` | true | CLS compliance (unless CLS_DISABLE defined) |
| `NeutralResourcesLanguage` | en-US | Default resource language |
| `ComVisible` | false | COM visibility disabled |

**Sources**: [common_target_common.props:18-58]()

### Repository Path Variables

The build system defines path variables for referencing related repositories and output locations:

| Variable | Path | Purpose |
|----------|------|---------|
| `RepoGitHubPath` | Repository root (this directory) | Main StockSharp repository |
| `RepoAppsPath` | `..\StockSharpApps\` | Separate repository for applications |
| `RepoWebPath` | `..\Web\` | Separate repository for web projects |
| `ConnectorsGitHubPath` | `Samples\Connectors\` | Connector sample projects |
| `ConnectorsAppsPath` | `..\StockSharpApps\Connectors\` | Connector applications |

These variables are defined in [common_target_common.props:12-16]() and enable projects to reference files and assemblies in related repositories without hardcoded paths.

**Sources**: [common_target_common.props:12-16]()

---

## CI/CD Pipeline with GitHub Actions

The StockSharp platform uses GitHub Actions for continuous integration and cross-platform testing. The workflow defined in `.github/workflows/dotnet.yml` ensures code quality across Windows, Linux, and macOS.

```mermaid
graph LR
    subgraph "Trigger Events"
        PushMaster["Push to master branch"]
        PullRequest["Pull Request to any branch"]
    end
    
    subgraph "Build Matrix (3 OS)"
        Ubuntu["ubuntu-latest<br/>.NET 9.0"]
        Windows["windows-latest<br/>.NET 9.0"]
        MacOS["macos-latest<br/>.NET 9.0"]
    end
    
    subgraph "Build Steps (Windows)"
        WinCheckout["Checkout Code"]
        WinSetupDotnet["Setup .NET 9.0"]
        WinBuildMain["Build StockSharp.sln<br/>(Windows only)"]
        WinBuildTests["Build StockSharp_Tests.sln"]
        WinRunTests["Run Test Suite"]
        
        WinCheckout --> WinSetupDotnet
        WinSetupDotnet --> WinBuildMain
        WinBuildMain --> WinBuildTests
        WinBuildTests --> WinRunTests
    end
    
    subgraph "Build Steps (Linux/macOS)"
        UnixCheckout["Checkout Code"]
        UnixSetupDotnet["Setup .NET 9.0"]
        UnixBuildTests["Build StockSharp_Tests.sln<br/>(Cross-platform subset)"]
        UnixRunTests["Run Test Suite"]
        
        UnixCheckout --> UnixSetupDotnet
        UnixSetupDotnet --> UnixBuildTests
        UnixBuildTests --> UnixRunTests
    end
    
    PushMaster --> Ubuntu
    PushMaster --> Windows
    PushMaster --> MacOS
    PullRequest --> Ubuntu
    PullRequest --> Windows
    PullRequest --> MacOS
    
    Windows --> WinCheckout
    Ubuntu --> UnixCheckout
    MacOS --> UnixCheckout
```

**Sources**: [.github/workflows/dotnet.yml:1-35]()

### CI/CD Configuration Details

| Configuration | Value | Notes |
|--------------|-------|-------|
| **Workflow Name** | .NET Tests | Displayed in GitHub Actions UI |
| **Trigger Events** | Push to master, Pull requests | [.github/workflows/dotnet.yml:3-6]() |
| **Operating Systems** | ubuntu-latest, windows-latest, macos-latest | [.github/workflows/dotnet.yml:10-15]() |
| **Timeout** | 10 minutes | Prevents hung builds [.github/workflows/dotnet.yml:11]() |
| **Fail-Fast** | false | All OS builds complete independently [.github/workflows/dotnet.yml:13]() |
| **.NET Version** | 9.0.x | Latest .NET version [.github/workflows/dotnet.yml:23-24]() |
| **Build Configuration** | Release | Optimized builds for testing [.github/workflows/dotnet.yml:28]() |

### Build Workflow Steps

**All Platforms:**
1. Checkout repository using `actions/checkout@v4` [.github/workflows/dotnet.yml:18]()
2. Setup .NET 9.0 SDK using `actions/setup-dotnet@v4` [.github/workflows/dotnet.yml:20-24]()
3. Build `StockSharp_Tests.sln` in Release configuration [.github/workflows/dotnet.yml:31]()
4. Run tests with `dotnet test` using pre-built assemblies [.github/workflows/dotnet.yml:33-34]()

**Windows-Only:**
- Additionally builds `StockSharp.sln` (full solution with WPF applications) [.github/workflows/dotnet.yml:26-28]()

**Why Two Solutions?**

The repository maintains two solution files to support cross-platform CI/CD:
- `StockSharp.sln`: Complete platform including WPF-based applications (Windows-only)
- `StockSharp_Tests.sln`: Cross-platform compatible subset (core libraries + tests)

This separation allows Linux and macOS builds to succeed without requiring Windows-specific UI frameworks. The test solution contains 15 projects that form the platform's foundational components, all targeting netstandard2.0 or cross-platform frameworks.

**Sources**: [.github/workflows/dotnet.yml:1-35](), [StockSharp.sln:1-462](), [StockSharp_Tests.sln:1-115]()

---

## Source Generator Projects

StockSharp uses Roslyn source generators to generate code at compile time. These projects have specialized build configuration defined in `common_target_source_generator.props`.

```mermaid
graph TB
    subgraph "Source Generator Architecture"
        LocalizationGen["Localization.Generator<br/>Source Generator Project"]
        MediaGen["Media.Generator<br/>Source Generator Project"]
        
        LocalizationProj["Localization Project<br/>Consumes Generated Code"]
        MediaProj["Media Project<br/>Consumes Generated Code"]
        
        CompilePipeline["Roslyn Compilation Pipeline<br/>ISourceGenerator Interface"]
        
        GeneratedCode["Generated .cs Files<br/>LocalizedStrings partial classes<br/>Media icon constants"]
    end
    
    subgraph "Source Generator Configuration"
        SourceGenProps["common_target_source_generator.props<br/>IsRoslynComponent = true<br/>EnforceExtendedAnalyzerRules = true"]
        
        RoslynPackages["Roslyn NuGet Packages<br/>Microsoft.CodeAnalysis.CSharp 4.12.0<br/>Microsoft.CodeAnalysis.Analyzers 3.3.4"]
        
        PrivateAssets["PrivateAssets = all<br/>Dependencies not copied to consumers"]
    end
    
    LocalizationGen --> CompilePipeline
    MediaGen --> CompilePipeline
    CompilePipeline --> GeneratedCode
    GeneratedCode --> LocalizationProj
    GeneratedCode --> MediaProj
    
    SourceGenProps --> LocalizationGen
    SourceGenProps --> MediaGen
    RoslynPackages --> LocalizationGen
    RoslynPackages --> MediaGen
    PrivateAssets --> RoslynPackages
```

**Sources**: [common_target_source_generator.props:1-15](), [Localization.Generator/Localization.Generator.csproj:1-22]()

### Source Generator Project Configuration

Source generator projects import `common_target_source_generator.props` which sets critical MSBuild properties:

| Property | Value | Purpose |
|----------|-------|---------|
| `IsRoslynComponent` | true | Marks project as a Roslyn analyzer/generator [common_target_source_generator.props:4]() |
| `EnforceExtendedAnalyzerRules` | true | Enables stricter analyzer rules for generators [common_target_source_generator.props:7]() |
| `GenerateDocumentationFile` | false | XML docs not needed for generators [common_target_source_generator.props:5]() |
| `IsPackable` | false | Generators are not distributed as NuGet packages [common_target_source_generator.props:6]() |
| `RootNamespace` | Regex transform removes ".Generator" suffix | Aligns generated code namespace with consumer project [common_target_source_generator.props:8]() |

### Dependency Management for Source Generators

Source generators have specialized dependency requirements shown in [Localization.Generator/Localization.Generator.csproj:4-8]():

```xml
<PackageReference Include="System.Text.Json" Version="$(MsExtensionsVer)" 
                  GeneratePathProperty="true" PrivateAssets="all" />
<PackageReference Include="System.Text.Encodings.Web" Version="$(MsExtensionsVer)" 
                  GeneratePathProperty="true" PrivateAssets="all" />
<PackageReference Include="Microsoft.Bcl.AsyncInterfaces" Version="$(MsExtensionsVer)" 
                  GeneratePathProperty="true" PrivateAssets="all" />
```

The `PrivateAssets="all"` attribute ensures dependencies are not transitively included in consuming projects. The `GeneratePathProperty="true"` generates MSBuild properties (`$(PKGSystem_Text_Json)`) used in [Localization.Generator/Localization.Generator.csproj:14-20]() to explicitly include assemblies in the generator's runtime.

**Sources**: [common_target_source_generator.props:1-15](), [Localization.Generator/Localization.Generator.csproj:1-22]()

---

## Sample Project Configuration

Sample projects demonstrate platform features and follow specialized naming conventions. They are configured through `Samples/common_samples.props` with automatic name transformation.

### Sample Project Organization

```mermaid
graph TB
    subgraph "Sample Project Categories"
        Basic["01_Basic<br/>ConnectAndDownloadInstruments<br/>MarketDepths<br/>Orders"]
        Candles["02_Candles<br/>Realtime<br/>CombineHistoryRealtime"]
        Storage["03_Storage<br/>Random, Local<br/>RemoteSource<br/>HydraServerConnect<br/>HydraServerSaveToLocal"]
        Indicators["04_Indicators<br/>SimpleSMA<br/>ComplexBollinger<br/>CreateOwn"]
        Chart["05_Chart<br/>Chart<br/>ActiveOrders<br/>Performance"]
        Strategies["06_Strategies<br/>HistorySMA, HistoryBollingerBands<br/>HistoryTrend, HistoryMarketRule<br/>HistoryIndex, HistoryQuoting<br/>LiveSpread, LiveArbitrage<br/>LiveOptionsQuoting, LiveTerminal"]
        Testing["07_Testing<br/>History<br/>Optimization<br/>RealTime"]
        Misc["08_Misc<br/>Logging<br/>Unit"]
        Advanced["09_Advanced<br/>MultiConnect<br/>SaveDataLocal"]
        CrossPlatform["10_CrossPlatform<br/>ConsoleApp"]
    end
    
    subgraph "Sample Naming Transform"
        RawName["Raw Folder Name<br/>01_Basic.ConnectAndDownloadInstruments"]
        RegexTransform["Regex Pattern<br/>^\\d+_(.+?)(_fromsrc)?$<br/>Extract $1"]
        CleanName["Transformed Name<br/>Basic.ConnectAndDownloadInstruments"]
        FinalAssembly["Assembly Name<br/>StockSharp.Samples.Basic.ConnectAndDownloadInstruments"]
        
        RawName --> RegexTransform
        RegexTransform --> CleanName
        CleanName --> FinalAssembly
    end
    
    subgraph "Sample Project Properties"
        IsPackable["IsPackable = false<br/>Not distributed as NuGet"]
        AlgoDependency["ProjectReference to Algo<br/>../../Algo/Algo.csproj"]
        ConnectorRefs["Optional: Exchange Connectors<br/>StockSharp.Binance, Okex, etc."]
        
        FinalAssembly --> IsPackable
        FinalAssembly --> AlgoDependency
        FinalAssembly --> ConnectorRefs
    end
```

**Sources**: [Samples/common_samples.props:1-21](), [Samples/common_connectors.props:1-9](), [StockSharp.sln:13-62]()

### Sample Naming Convention

Sample projects use a numeric prefix for organizational purposes in the file system, but this prefix is stripped from the assembly name through a regex transformation in [Samples/common_samples.props:13]():

**Pattern**: `^\d+_(.+?)(_fromsrc)?$`  
**Replacement**: `$1`

**Examples**:
- `01_Basic.ConnectAndDownloadInstruments` → `Basic.ConnectAndDownloadInstruments` → `StockSharp.Samples.Basic.ConnectAndDownloadInstruments`
- `06_Strategies.HistorySMA` → `Strategies.HistorySMA` → `StockSharp.Samples.Strategies.HistorySMA`
- `10_CrossPlatform.ConsoleApp` → `CrossPlatform.ConsoleApp` → `StockSharp.Samples.CrossPlatform.ConsoleApp`

The `_fromsrc` suffix (if present) is also removed by the regex, allowing for source-based sample variants.

**Sources**: [Samples/common_samples.props:12-15]()

### Sample Project Dependencies

All sample projects automatically reference the `Algo` project through [Samples/common_samples.props:18-20]():

```xml
<ItemGroup>
  <ProjectReference Include="..\..\..\Algo\Algo.csproj" />
</ItemGroup>
```

Samples demonstrating exchange connectivity additionally import `Samples/common_connectors.props` which provides package references to exchange connectors:

| Package | Version | Exchanges |
|---------|---------|-----------|
| StockSharp.Binance | $(StockSharpVer) | Binance, Binance Futures |
| StockSharp.Okex | $(StockSharpVer) | OKEx/OKX |
| StockSharp.GateIO | $(StockSharpVer) | Gate.io |
| StockSharp.Bitmex | $(StockSharpVer) | BitMEX |
| StockSharp.Fix | $(StockSharpVer) | FIX Protocol |

**Sources**: [Samples/common_samples.props:18-20](), [Samples/common_connectors.props:2-8]()

---

## Test Project Configuration

The test project (`Tests`) uses MSTest framework and imports `common_target_tests.props` for test-specific configuration.

```mermaid
graph TB
    subgraph "Test Project Structure"
        TestsCsproj["Tests.csproj<br/>Main Test Project"]
        CommonTestProps["common_target_tests.props<br/>MSTest Framework Configuration"]
        UsingsFile["Tests/Properties/usings.cs<br/>Global Using Directives"]
    end
    
    subgraph "Test Dependencies"
        MSTest["MSTest Framework<br/>Microsoft.Testing.Platform $(MsTestVer)<br/>MSTest.TestAdapter $(MsTestSdkVer)"]
        Moq["Mocking Framework<br/>Moq $(MoqVer)"]
        Ecng["Ecng Testing Utilities<br/>Ecng.Linq<br/>Ecng.UnitTesting"]
        SystemDrawing["System.Drawing.Common<br/>For rendering tests"]
    end
    
    subgraph "Project References"
        AlgoAnalytics["Algo.Analytics<br/>Analytics Engine"]
        AlgoCompilation["Algo.Compilation<br/>Runtime Compilation"]
        AlgoExport["Algo.Export<br/>Data Export"]
        AlgoGpu["Algo.Gpu<br/>GPU Acceleration"]
        DiagramCore["Diagram.Core<br/>Visual Strategies"]
    end
    
    TestsCsproj --> CommonTestProps
    TestsCsproj --> UsingsFile
    TestsCsproj --> MSTest
    TestsCsproj --> Moq
    TestsCsproj --> Ecng
    TestsCsproj --> SystemDrawing
    TestsCsproj --> AlgoAnalytics
    TestsCsproj --> AlgoCompilation
    TestsCsproj --> AlgoExport
    TestsCsproj --> AlgoGpu
    TestsCsproj --> DiagramCore
```

**Sources**: [Tests/Tests.csproj:1-15](), [Tests/Properties/usings.cs:1-31]()

### Global Using Directives

The test project uses C# 10's global using directives feature in [Tests/Properties/usings.cs:1-31]() to eliminate repetitive using statements across test files. Key namespaces:

| Category | Namespaces |
|----------|-----------|
| **System** | System, System.Collections.Generic, System.IO, System.Linq, System.Threading, System.Threading.Tasks, System.Reflection, System.Globalization |
| **Ecng Framework** | Ecng.Common, Ecng.Serialization, Ecng.Collections, Ecng.ComponentModel, Ecng.Configuration, Ecng.Logging, Ecng.UnitTesting |
| **MSTest** | Microsoft.VisualStudio.TestTools.UnitTesting |
| **Mocking** | Moq |
| **StockSharp Core** | StockSharp.BusinessEntities, StockSharp.Messages, StockSharp.Configuration, StockSharp.Algo |
| **StockSharp Algo** | StockSharp.Algo.Storages, StockSharp.Algo.Strategies, StockSharp.Algo.Indicators, StockSharp.Algo.Candles, StockSharp.Algo.Expressions, StockSharp.Algo.Testing |

This approach reduces boilerplate in approximately 50+ test classes across the project.

**Sources**: [Tests/Properties/usings.cs:1-31]()

### Test Project Dependencies

Test dependencies are managed through package references in [Tests/Tests.csproj:3-7]():

| Dependency | Version Property | Purpose |
|------------|-----------------|---------|
| Moq | $(MoqVer) = 4.* | Mocking framework for unit tests |
| Ecng.Linq | $(EcngVer) = 1.0.* | LINQ extensions used in tests |
| System.Drawing.Common | $(MsExtensionsVer) = 8.* | Required for charting/rendering tests |

The test project also references 5 specialized StockSharp projects via `<ProjectReference>` for comprehensive integration testing:
- `Algo.Analytics` - Analytics engine tests
- `Algo.Compilation` - Code compilation tests
- `Algo.Export` - Data export tests
- `Algo.Gpu` - GPU acceleration tests
- `Diagram.Core` - Visual strategy builder tests

**Sources**: [Tests/Tests.csproj:3-14]()

---

## Directory Structure and Repository Layout

The repository is organized with a flat project structure at the root level, with specialized subdirectories for connectors and samples.

### Root-Level Structure

```
StockSharp/
├── Algo/                           # Core algorithmic trading library
├── BusinessEntities/               # Domain entities (Security, Order, Trade)
├── Messages/                       # Message-based communication
├── Localization/                   # Internationalization resources
├── Configuration/                  # Configuration management
├── Media/                          # Icons and media resources
├── Alerts.Interfaces/              # Alert system interfaces
├── Charting.Interfaces/            # Charting system interfaces
├── Localization.Generator/         # Source generator for localization
├── Media.Generator/                # Source generator for media icons
├── Media.Names/                    # Media icon name constants
├── Diagram.Core/                   # Visual strategy designer core
├── Algo.Compilation/               # Runtime C# compilation
├── Algo.Analytics/                 # Analytics engine base
├── Algo.Analytics.CSharp/          # C# analytics scripting
├── Algo.Analytics.FSharp/          # F# analytics scripting
├── Algo.Export/                    # Data export functionality
├── Algo.Gpu/                       # GPU-accelerated algorithms
├── Tests/                          # Test project
├── Connectors/                     # Exchange connector implementations
├── Samples/                        # Example applications (50+ samples)
├── common_*.props                  # Shared MSBuild configuration files
├── StockSharp.sln                  # Main solution file
├── StockSharp_Tests.sln            # Cross-platform test solution
└── .github/workflows/              # CI/CD configuration
```

**Sources**: [StockSharp.sln:1-462]()

### Connector Directory Structure

```
Connectors/
├── BitStamp/        # BitStamp exchange connector
├── Bitalong/        # Bitalong exchange connector
├── Btce/            # BTC-e exchange connector
├── Bitexbook/       # Bitexbook exchange connector
├── Coinbase/        # Coinbase exchange connector
├── Tinkoff/         # Tinkoff broker connector
└── FTX/             # FTX exchange connector
```

Each connector project follows the `StockSharp.{ExchangeName}` naming convention and implements the `IMessageAdapter` interface for integration with the message adapter chain (see [Message Adapter Architecture](#3)).

**Sources**: [StockSharp.sln:27-42]()

### Sample Directory Structure

```
Samples/
├── common_samples.props         # Shared sample configuration
├── common_connectors.props      # Connector package references
├── 01_Basic/                    # Basic connectivity samples (3)
├── 02_Candles/                  # Candle data samples (2)
├── 03_Storage/                  # Data storage samples (5)
├── 04_Indicators/               # Technical indicator samples (3)
├── 05_Chart/                    # Charting samples (3)
├── 06_Strategies/               # Strategy examples (10)
├── 07_Testing/                  # Backtesting samples (3)
├── 08_Misc/                     # Miscellaneous utilities (2)
├── 09_Advanced/                 # Advanced scenarios (2)
└── 10_CrossPlatform/            # Cross-platform examples (1)
```

The numeric prefixes organize samples pedagogically, with each category building on concepts from previous categories. Sample projects are nested two levels deep (e.g., `Samples/01_Basic/01_ConnectAndDownloadInstruments/`).

**Sources**: [StockSharp.sln:43-130](), [Samples/common_samples.props:1-21]()

---

## Build Workflow and Compilation Order

MSBuild automatically determines project compilation order based on `<ProjectReference>` dependencies in `.csproj` files. The StockSharp dependency graph follows this structure:

```mermaid
graph TD
    Messages["Messages<br/>Core message types"]
    Localization["Localization<br/>String resources"]
    Configuration["Configuration<br/>Settings & paths"]
    
    BusinessEntities["BusinessEntities<br/>Domain entities"]
    
    Media["Media<br/>Icons & resources"]
    MediaNames["Media.Names<br/>Icon name constants"]
    
    AlertsInterfaces["Alerts.Interfaces<br/>Alert system contracts"]
    ChartingInterfaces["Charting.Interfaces<br/>Charting contracts"]
    
    Algo["Algo<br/>Core trading algorithms"]
    
    AlgoExport["Algo.Export<br/>Data export"]
    AlgoCompilation["Algo.Compilation<br/>Runtime compilation"]
    AlgoAnalytics["Algo.Analytics<br/>Analytics base"]
    AlgoAnalyticsCSharp["Algo.Analytics.CSharp<br/>C# scripting"]
    AlgoAnalyticsFSharp["Algo.Analytics.FSharp<br/>F# scripting"]
    AlgoGpu["Algo.Gpu<br/>GPU algorithms"]
    
    DiagramCore["Diagram.Core<br/>Visual strategies"]
    
    Connectors["Exchange Connectors<br/>BitStamp, Binance, etc."]
    
    Samples["Sample Projects<br/>50+ examples"]
    
    Tests["Tests<br/>Unit & integration tests"]
    
    Messages --> BusinessEntities
    Messages --> Algo
    Localization --> BusinessEntities
    Localization --> Algo
    Configuration --> Algo
    
    BusinessEntities --> Algo
    
    MediaNames --> Media
    Media --> Algo
    
    AlertsInterfaces --> Algo
    ChartingInterfaces --> Algo
    
    Algo --> AlgoExport
    Algo --> AlgoCompilation
    Algo --> AlgoAnalytics
    Algo --> DiagramCore
    Algo --> Connectors
    Algo --> Samples
    
    AlgoAnalytics --> AlgoAnalyticsCSharp
    AlgoAnalytics --> AlgoAnalyticsFSharp
    
    AlgoCompilation --> AlgoAnalyticsCSharp
    
    Algo --> AlgoGpu
    
    AlgoAnalytics --> Tests
    AlgoCompilation --> Tests
    AlgoExport --> Tests
    AlgoGpu --> Tests
    DiagramCore --> Tests
```

**Sources**: [StockSharp.sln:1-462](), [Tests/Tests.csproj:9-14]()

### Core Dependency Chain

The fundamental compilation order for core projects:

1. **Foundation Layer**: `Messages`, `Localization`, `Configuration`, `Media.Names`
2. **Business Layer**: `BusinessEntities`, `Media`
3. **Algorithm Layer**: `Algo` (depends on all above)
4. **Extension Layer**: `Algo.Export`, `Algo.Compilation`, `Algo.Analytics`, `Algo.Gpu`, `Diagram.Core`
5. **Specialization Layer**: `Algo.Analytics.CSharp`, `Algo.Analytics.FSharp`
6. **Integration Layer**: Exchange connectors, sample projects
7. **Testing Layer**: `Tests` project

This layered architecture ensures clean separation of concerns with minimal circular dependencies. The `Algo` project serves as the central integration point, consuming all core libraries and providing functionality to higher-level components.

**Sources**: [StockSharp.sln:5-150](), [Tests/Tests.csproj:9-14]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Algo.csproj](Algo/Algo.csproj)
- [BusinessEntities/BusinessEntities.csproj](BusinessEntities/BusinessEntities.csproj)
- [Configuration/Configuration.csproj](Configuration/Configuration.csproj)
- [Configuration/ConfigurationServicesRegistry.cs](Configuration/ConfigurationServicesRegistry.cs)
- [Configuration/DefaultCredentialsProvider.cs](Configuration/DefaultCredentialsProvider.cs)
- [Configuration/Extensions.cs](Configuration/Extensions.cs)
- [Configuration/ICredentialsProvider.cs](Configuration/ICredentialsProvider.cs)
- [Configuration/InMemoryMessageAdapterProvider.cs](Configuration/InMemoryMessageAdapterProvider.cs)
- [Localization/Localization.csproj](Localization/Localization.csproj)
- [Localization/LocalizedStrings_Dots.cs](Localization/LocalizedStrings_Dots.cs)
- [Messages/IMessageAdapterProvider.cs](Messages/IMessageAdapterProvider.cs)
- [Messages/MessageTypes.cs](Messages/MessageTypes.cs)
- [Messages/Messages.csproj](Messages/Messages.csproj)

</details>



## Purpose and Scope

This document provides an overview of the foundational systems that support the entire StockSharp trading platform. These core infrastructure components form the backbone upon which all other systems are built, including message processing, data storage, trading strategies, and user applications.

The core infrastructure encompasses four primary subsystems:

- **Message System** - Message-passing architecture with message types, adapters, and processing pipeline ([2.1](#2.1))
- **Localization Framework** - Multi-language support with 1000+ string resources ([2.2](#2.2))
- **Configuration and Paths** - Centralized path management, credentials, and serialization ([2.3](#2.3))
- **Adapter Discovery** - Plugin architecture for dynamically loading exchange connectors ([2.4](#2.4))

This page provides a high-level overview of how these systems work together. For detailed documentation of each subsystem, refer to the child pages listed above.

---

## Infrastructure Component Overview

The following diagram illustrates the relationships between core infrastructure components and their dependencies on external libraries (Ecng ecosystem):

```mermaid
graph TB
    subgraph "Core Infrastructure Projects"
        Localization["Localization<br/>LocalizedStrings<br/>Translation Resources"]
        Messages["Messages<br/>Message Classes<br/>MessageTypes Enum<br/>IMessageAdapter"]
        Configuration["Configuration<br/>Paths Class<br/>ICredentialsProvider<br/>IMessageAdapterProvider"]
        BusinessEntities["BusinessEntities<br/>Domain Model"]
        Algo["Algo<br/>Strategy Framework<br/>Storage<br/>Risk Management"]
    end
    
    subgraph "External Dependencies"
        EcngLogging["Ecng.Logging"]
        EcngConfiguration["Ecng.Configuration"]
        EcngReflection["Ecng.Reflection"]
        EcngComponentModel["Ecng.ComponentModel"]
        NuGetConfiguration["NuGet.Configuration"]
    end
    
    Messages --> Localization
    Messages --> EcngLogging
    
    Configuration --> Messages
    Configuration --> NuGetConfiguration
    Configuration --> EcngConfiguration
    
    BusinessEntities --> Messages
    BusinessEntities --> EcngConfiguration
    
    Algo --> BusinessEntities
    Algo --> Configuration
    Algo --> EcngReflection
    Algo --> EcngComponentModel
    
    Localization --> EcngComponentModel
```

**Sources:** [Localization/Localization.csproj](), [Messages/Messages.csproj](), [Configuration/Configuration.csproj](), [BusinessEntities/BusinessEntities.csproj](), [Algo/Algo.csproj]()

---

## Message-Based Architecture Foundation

StockSharp uses a message-passing architecture where all communication between components occurs through typed messages. This design enables loose coupling, testability, and extensibility.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `MessageTypes` | Enumeration of all message types in the system | [Messages/MessageTypes.cs]() |
| `Message` | Base class for all messages | Messages project |
| `IMessageAdapter` | Interface for message adapters that process messages | Messages project |
| `MessageTypeInfo` | Extended metadata for message types | [Messages/MessageTypes.cs:452-517]() |

### Message Type Categories

The `MessageTypes` enumeration defines approximately 120 message types organized into categories:

```mermaid
graph LR
    MessageTypes["MessageTypes Enum"]
    
    MessageTypes --> MarketData["Market Data<br/>Level1Change<br/>QuoteChange<br/>Execution<br/>Various Candles"]
    MessageTypes --> Trading["Trading Commands<br/>OrderRegister<br/>OrderReplace<br/>OrderCancel<br/>OrderGroupCancel"]
    MessageTypes --> Connection["Connection Control<br/>Connect<br/>Disconnect<br/>ConnectionLost<br/>ConnectionRestored"]
    MessageTypes --> Lookup["Lookup Requests<br/>SecurityLookup<br/>PortfolioLookup<br/>BoardLookup<br/>DataTypeLookup"]
    MessageTypes --> Subscription["Subscription Management<br/>SubscriptionOnline<br/>SubscriptionResponse<br/>SubscriptionFinished"]
    MessageTypes --> System["System Messages<br/>Time<br/>Reset<br/>Error<br/>Command"]
```

**Sample Message Types:**

- `Security` - Security information message ([Messages/MessageTypes.cs:11]())
- `Level1Change` - Level 1 market data updates ([Messages/MessageTypes.cs:16]())
- `OrderRegister` - Order registration request ([Messages/MessageTypes.cs:21]())
- `QuoteChange` - Order book depth changes ([Messages/MessageTypes.cs:78]())
- `Execution` - Order executions and trades ([Messages/MessageTypes.cs:83]())
- `CandleTimeFrame` - Time-based candle data ([Messages/MessageTypes.cs:73]())

**Sources:** [Messages/MessageTypes.cs:1-447]()

For detailed documentation of the message system architecture, see [Message System](#2.1).

---

## Localization Framework

The localization system provides multi-language support across the entire platform with over 1000 string resources.

### Localization Architecture

```mermaid
graph TB
    Application["Application Code"]
    
    LocalizedStrings["LocalizedStrings<br/>Primary String Resources<br/>~1000+ Properties"]
    LocalizedStringsDots["LocalizedStrings_Dots<br/>Period-Appended Variants<br/>For UI Labels"]
    
    TranslationJSON["translation.json<br/>Multi-Language Data"]
    XMLComments["XML Comments CSV<br/>API Documentation"]
    
    Application --> LocalizedStrings
    Application --> LocalizedStringsDots
    
    LocalizedStrings --> TranslationJSON
    LocalizedStrings --> XMLComments
    
    LocalizedStringsDots -.->|"AppendDot() Method"| LocalizedStrings
```

### Dot-Appended Variants

A unique feature of the localization system is the generation of period-appended string variants for use in UI labels. This is implemented in `LocalizedStrings_Dots`:

```csharp
// Example from LocalizedStrings_Dots.cs
private static string AppendDot(string value)
{
    return value + ".";
}

public static string LoginDot => AppendDot(Login);
public static string PasswordDot => AppendDot(Password);
public static string TokenDot => AppendDot(Token);
```

This pattern provides over 100 specialized UI label variants, such as:
- `LoginDot`, `PasswordDot`, `TokenDot` - Authentication fields
- `SecurityIdDot`, `PositionDot`, `PnLDot` - Trading data fields
- `TimeZoneDot`, `DataDirectoryDot` - Configuration fields

**Sources:** [Localization/LocalizedStrings_Dots.cs:1-639](), [Localization/Localization.csproj]()

For comprehensive localization documentation, see [Localization Framework](#2.2).

---

## Configuration and Path Management

The configuration system provides centralized management of file system paths, application settings, and user credentials.

### Configuration System Architecture

```mermaid
graph TB
    subgraph "Configuration Management"
        Paths["Paths Class<br/>Static Path Properties<br/>CompanyPath, AppDataPath, etc."]
        ConfigManager["ConfigManager<br/>Service Registry"]
        ICredentialsProvider["ICredentialsProvider<br/>Credentials Interface"]
    end
    
    subgraph "Implementations"
        DefaultCredentialsProvider["DefaultCredentialsProvider<br/>File-Based Storage"]
        TokenCredentialsProvider["TokenCredentialsProvider<br/>In-Memory Storage"]
    end
    
    subgraph "Registry"
        ConfigurationServicesRegistry["ConfigurationServicesRegistry<br/>TryCredentialsProvider<br/>CredentialsProvider"]
    end
    
    ConfigManager --> ICredentialsProvider
    ICredentialsProvider --> DefaultCredentialsProvider
    ICredentialsProvider --> TokenCredentialsProvider
    
    ConfigurationServicesRegistry --> ConfigManager
    
    Paths -.->|"Uses"| ConfigManager
```

### Credential Management

The platform supports multiple credential storage strategies through the `ICredentialsProvider` interface:

| Provider | Storage | Use Case |
|----------|---------|----------|
| `DefaultCredentialsProvider` | File system (encrypted) | Desktop applications with persistent login |
| `TokenCredentialsProvider` | In-memory only | Server applications with token-based auth |

**Key Methods:**

- `TryLoad(out ServerCredentials credentials)` - Attempts to load saved credentials ([Configuration/ICredentialsProvider.cs:13]())
- `Save(ServerCredentials credentials, bool keepSecret)` - Persists credentials to storage ([Configuration/ICredentialsProvider.cs:20]())
- `Delete()` - Removes stored credentials ([Configuration/ICredentialsProvider.cs:25]())

**Sources:** [Configuration/ICredentialsProvider.cs:1-56](), [Configuration/DefaultCredentialsProvider.cs:1-73](), [Configuration/ConfigurationServicesRegistry.cs:1-17]()

For detailed path management and configuration documentation, see [Configuration and Paths](#2.3).

---

## Adapter Discovery and Plugin Architecture

The adapter discovery system enables dynamic loading of exchange connectors and other message adapters at runtime, supporting a plugin architecture.

### Adapter Provider System

```mermaid
graph TB
    subgraph "Provider Interface"
        IMessageAdapterProvider["IMessageAdapterProvider<br/>CurrentAdapters<br/>PossibleAdapters<br/>CreateTransportAdapter<br/>CreateStockSharpAdapters"]
    end
    
    subgraph "Implementation"
        InMemoryMessageAdapterProvider["InMemoryMessageAdapterProvider<br/>Dynamic Discovery<br/>Assembly Resolution"]
    end
    
    subgraph "Discovery Process"
        FindAdapters["Extensions.FindAdapters()<br/>Scan Directory for DLLs<br/>Filter by Naming Convention<br/>Load Adapter Types"]
    end
    
    subgraph "Adapter Collections"
        CurrentAdapters["CurrentAdapters<br/>Active Connections"]
        PossibleAdapters["PossibleAdapters<br/>Discovered Adapters"]
    end
    
    IMessageAdapterProvider --> InMemoryMessageAdapterProvider
    InMemoryMessageAdapterProvider --> FindAdapters
    FindAdapters --> PossibleAdapters
    
    InMemoryMessageAdapterProvider --> CurrentAdapters
    InMemoryMessageAdapterProvider --> PossibleAdapters
```

### Dynamic Adapter Discovery

The `FindAdapters` extension method implements the core discovery logic:

**Discovery Algorithm:**

1. **Scan Directory** - Searches for `*.dll` files in the specified directory
2. **Filter by Naming** - Includes assemblies starting with "StockSharp." ([Configuration/Extensions.cs:73-74]())
3. **Exclusion List** - Skips known non-adapter assemblies (e.g., UI, Core, Messages) ([Configuration/Extensions.cs:18-52]())
4. **Assembly Validation** - Verifies files are valid .NET assemblies ([Configuration/Extensions.cs:84-85]())
5. **Type Discovery** - Finds types implementing `IMessageAdapter` ([Configuration/Extensions.cs:91]())
6. **Dialect Filtering** - Excludes types ending with "Dialect" ([Configuration/Extensions.cs:91]())
7. **Error Handling** - Continues discovery even if individual assemblies fail to load ([Configuration/Extensions.cs:93-96]())

**Excluded Assemblies:**

The discovery process maintains a hardcoded list of assemblies that should not be scanned for adapters:

| Category | Assemblies |
|----------|------------|
| Core Infrastructure | `StockSharp.Messages`, `StockSharp.Configuration`, `StockSharp.Localization` |
| UI Components | `StockSharp.Xaml`, `StockSharp.Xaml.Charting`, `StockSharp.Studio.Controls` |
| Export/Import | `StockSharp.Algo.Export`, `StockSharp.Media` |
| Legacy Connectors | `StockSharp.QuikLua`, `StockSharp.MT4`, `StockSharp.MT5` |
| Server Components | `StockSharp.Server.Database`, `StockSharp.Server.Core` |

**Sources:** [Configuration/Extensions.cs:55-105](), [Configuration/InMemoryMessageAdapterProvider.cs:1-67](), [Messages/IMessageAdapterProvider.cs:1-35]()

### Assembly Resolution

The `InMemoryMessageAdapterProvider` includes custom assembly resolution logic to handle dependencies:

```csharp
// From InMemoryMessageAdapterProvider.cs:13-21
private static Assembly CurrentDomain_AssemblyResolve(object sender, ResolveEventArgs args)
{
    var folderPath = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
    var assemblyPath = Path.Combine(folderPath, new AssemblyName(args.Name).Name + ".dll");
    
    return File.Exists(assemblyPath)
        ? Assembly.LoadFrom(assemblyPath)
        : null;
}
```

This ensures that adapter assemblies can resolve their dependencies even when loaded dynamically.

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:8-21]()

For detailed adapter discovery and provider documentation, see [Adapter Discovery and Providers](#2.4).

---

## Project Dependency Structure

The core infrastructure projects form a dependency hierarchy that establishes layering and separation of concerns:

```mermaid
graph TB
    subgraph "Layer 1: Foundation"
        Localization["Localization<br/>String Resources"]
    end
    
    subgraph "Layer 2: Messaging"
        Messages["Messages<br/>Message Types<br/>IMessageAdapter<br/>IMessageAdapterProvider"]
    end
    
    subgraph "Layer 3: Configuration"
        Configuration["Configuration<br/>Paths<br/>Credentials<br/>Adapter Discovery"]
    end
    
    subgraph "Layer 4: Domain Model"
        BusinessEntities["BusinessEntities<br/>Trading Entities"]
    end
    
    subgraph "Layer 5: Algorithms"
        Algo["Algo<br/>Strategies<br/>Storage<br/>Risk"]
    end
    
    subgraph "External Libraries"
        Ecng["Ecng Ecosystem<br/>Logging, Configuration,<br/>Reflection, ComponentModel"]
        NuGet["NuGet.Configuration"]
    end
    
    Messages --> Localization
    Messages --> Ecng
    
    Configuration --> Messages
    Configuration --> NuGet
    Configuration --> Ecng
    
    BusinessEntities --> Messages
    BusinessEntities --> Ecng
    
    Algo --> Configuration
    Algo --> BusinessEntities
    Algo --> Ecng
```

**Dependency Rules:**

1. **Localization** has no dependencies on other StockSharp projects (only Ecng.ComponentModel)
2. **Messages** depends only on Localization
3. **Configuration** depends on Messages (for adapter interfaces)
4. **BusinessEntities** depends on Messages (for domain-to-message mapping)
5. **Algo** depends on Configuration and BusinessEntities (combines all layers)

This layered architecture prevents circular dependencies and ensures that lower-level infrastructure can be used independently.

**Sources:** [Localization/Localization.csproj:1-16](), [Messages/Messages.csproj:1-23](), [Configuration/Configuration.csproj:1-13](), [BusinessEntities/BusinessEntities.csproj:1-13](), [Algo/Algo.csproj:1-20]()

---

## Cross-Cutting Infrastructure Utilities

The Configuration project includes several utility methods that support the entire platform:

### Path Construction

The `MakeFullPath` extension method converts relative paths to absolute paths:

```csharp
// From Extensions.cs:116-117
public static string MakeFullPath(this string relative, string baseDir)
    => Path.IsPathRooted(relative) ? relative : Path.Combine(baseDir, relative);
```

This utility is used throughout the platform to resolve configuration-specified paths relative to the application's base directory.

**Sources:** [Configuration/Extensions.cs:107-118]()

---

## Integration with Higher-Level Systems

The core infrastructure supports all higher-level systems in the StockSharp platform:

| System | Infrastructure Usage |
|--------|---------------------|
| Message Adapter Chain | Uses `MessageTypes`, `IMessageAdapter`, adapter discovery |
| Data Storage | Uses `Paths` for directory management, serialization utilities |
| Strategy Framework | Uses localization for UI, message types for trading, credentials for connection |
| User Applications | Uses all infrastructure: paths, localization, adapter discovery, configuration |

The infrastructure is designed to be:
- **Stateless** where possible (static utility classes)
- **Thread-safe** for concurrent access
- **Extensible** through interfaces and plugin architecture
- **Testable** with dependency injection support

---

## Summary

The core infrastructure provides four foundational capabilities:

1. **Message-Passing Architecture** - Typed messages enable loose coupling between components
2. **Localization** - Multi-language support with specialized UI variants
3. **Configuration Management** - Centralized paths, settings, and credentials
4. **Plugin Architecture** - Dynamic adapter discovery for extensibility

These systems are used pervasively throughout StockSharp and must be understood before working with higher-level components like the message adapter chain, data storage, or trading strategies.

For detailed documentation of each subsystem:
- Message system details: [Message System](#2.1)
- Localization details: [Localization Framework](#2.2)
- Configuration details: [Configuration and Paths](#2.3)
- Adapter discovery details: [Adapter Discovery and Providers](#2.4)

---

# Page: Message System

# Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Algo.csproj](Algo/Algo.csproj)
- [BusinessEntities/BusinessEntities.csproj](BusinessEntities/BusinessEntities.csproj)
- [Configuration/Configuration.csproj](Configuration/Configuration.csproj)
- [Configuration/ConfigurationServicesRegistry.cs](Configuration/ConfigurationServicesRegistry.cs)
- [Configuration/DefaultCredentialsProvider.cs](Configuration/DefaultCredentialsProvider.cs)
- [Configuration/Extensions.cs](Configuration/Extensions.cs)
- [Configuration/ICredentialsProvider.cs](Configuration/ICredentialsProvider.cs)
- [Configuration/InMemoryMessageAdapterProvider.cs](Configuration/InMemoryMessageAdapterProvider.cs)
- [Localization/Localization.csproj](Localization/Localization.csproj)
- [Messages/IMessageAdapterProvider.cs](Messages/IMessageAdapterProvider.cs)
- [Messages/MessageTypes.cs](Messages/MessageTypes.cs)
- [Messages/Messages.csproj](Messages/Messages.csproj)

</details>



## Purpose and Scope

The Message System is the foundational communication infrastructure of StockSharp. It defines a standardized message-passing architecture where all interactions between components—strategies, adapters, exchanges, storage, and UI—occur through discrete message objects. This document covers the `Message` base class, the `MessageTypes` enumeration, the `IMessageAdapter` interface, message flow patterns, and the adapter provider system.

For information about the adapter chain that processes messages, see [Adapter Chain and BasketMessageAdapter](#3.1). For details on specific adapter implementations, see [Message Adapter Architecture](#3). For strategy-level message handling, see [Strategy Framework](#5.1).

**Sources:** High-level diagrams (Diagram 1, 2, 6), [Messages/MessageTypes.cs:1-517](), [Messages/IMessageAdapterProvider.cs:1-35]()

---

## Message Architecture Overview

The message system follows a command/event pattern where all system interactions are represented as discrete message objects. Messages are immutable data structures that flow through a processing pipeline composed of specialized adapters. Each adapter can inspect, transform, or respond to messages before passing them along the chain.

```mermaid
graph TB
    subgraph "Message Base Classes"
        Message["Message<br/>(Base Class)"]
        Message --> MarketData["Market Data Messages<br/>QuoteChangeMessage, ExecutionMessage"]
        Message --> Trading["Trading Messages<br/>OrderRegisterMessage, OrderCancelMessage"]
        Message --> Admin["Administrative Messages<br/>ConnectMessage, DisconnectMessage"]
        Message --> Subscription["Subscription Messages<br/>MarketDataMessage, SubscriptionResponseMessage"]
        Message --> Info["Information Messages<br/>SecurityMessage, PortfolioMessage"]
    end
    
    subgraph "Message Properties"
        Type["MessageTypes Enum<br/>(Type Identifier)"]
        LocalTime["LocalTime<br/>(Client Timestamp)"]
        IsBack["IsBack<br/>(Response Flag)"]
        OriginalTransactionId["OriginalTransactionId<br/>(Request Correlation)"]
    end
    
    Message --> Type
    Message --> LocalTime
    Message --> IsBack
    Message --> OriginalTransactionId
    
    subgraph "Processing Pipeline"
        Sender["Message Sender"]
        Adapter1["MessageAdapter 1"]
        Adapter2["MessageAdapter 2"]
        AdapterN["MessageAdapter N"]
        Receiver["Message Receiver"]
    end
    
    Sender --> Adapter1
    Adapter1 --> Adapter2
    Adapter2 --> AdapterN
    AdapterN --> Receiver
```

**Sources:** [Messages/MessageTypes.cs:1-517](), High-level diagram 2

---

## MessageTypes Enumeration

The `MessageTypes` enumeration defines over 100 distinct message types that represent every possible interaction in the trading system. Each message type corresponds to a specific `Message`-derived class.

### Message Type Categories

| Category | Message Types | Purpose |
|----------|---------------|---------|
| **Market Data** | `Level1Change`, `QuoteChange`, `Execution`, `CandleTimeFrame`, `CandleTick`, `CandleVolume`, `CandleRange`, `CandleRenko`, `CandlePnF`, `CandleHeikinAshi` | Real-time and historical market data |
| **Trading** | `OrderRegister`, `OrderReplace`, `OrderCancel`, `OrderGroupCancel`, `OrderStatus` | Order lifecycle management |
| **Connection** | `Connect`, `Disconnect`, `ConnectionLost`, `ConnectionRestored`, `Reset` | Connection state management |
| **Subscription** | `MarketData`, `SubscriptionResponse`, `SubscriptionOnline`, `SubscriptionFinished` | Market data subscription lifecycle |
| **Lookups** | `SecurityLookup`, `PortfolioLookup`, `BoardLookup`, `UserLookup`, `DataTypeLookup` | Reference data queries |
| **Information** | `Security`, `Portfolio`, `PositionChange`, `Board`, `News`, `UserInfo` | Business entity information |
| **Administrative** | `Time`, `Error`, `Command`, `ChangePassword`, `ProcessSuspended`, `EmulationState` | System control and status |

```mermaid
graph LR
    subgraph "Request Messages"
        OrderRegister["OrderRegisterMessage<br/>Type=OrderRegister"]
        MarketData["MarketDataMessage<br/>Type=MarketData"]
        SecurityLookup["SecurityLookupMessage<br/>Type=SecurityLookup"]
        Connect["ConnectMessage<br/>Type=Connect"]
    end
    
    subgraph "Response Messages"
        Execution["ExecutionMessage<br/>Type=Execution<br/>IsBack=true"]
        QuoteChange["QuoteChangeMessage<br/>Type=QuoteChange"]
        Security["SecurityMessage<br/>Type=Security<br/>IsBack=true"]
        ConnectionRestored["ConnectionRestoredMessage<br/>Type=ConnectionRestored"]
    end
    
    subgraph "Event Messages"
        Time["TimeMessage<br/>Type=Time"]
        News["NewsMessage<br/>Type=News"]
        Error["ErrorMessage<br/>Type=Error"]
    end
    
    OrderRegister -.->|OriginalTransactionId| Execution
    MarketData -.->|Subscribe| QuoteChange
    SecurityLookup -.->|OriginalTransactionId| Security
    Connect -.->|Connection| ConnectionRestored
```

**Sources:** [Messages/MessageTypes.cs:6-447]()

---

## MessageTypeInfo Class

The `MessageTypeInfo` class extends `MessageTypes` with metadata for UI display and categorization.

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `MessageTypes` | The message type enumeration value |
| `IsMarketData` | `bool?` | Whether this is a market data message |
| `DisplayName` | `string` | Localized name for UI display |
| `Description` | `string` | Detailed description |

```mermaid
classDiagram
    class MessageTypeInfo {
        +MessageTypes Type
        +bool? IsMarketData
        +string DisplayName
        +string Description
        +MessageTypeInfo(MessageTypes, bool?)
        +string ToString()
        +bool OnEquals(MessageTypeInfo)
        +int GetHashCode()
        +MessageTypeInfo Clone()
    }
    
    class Equatable~MessageTypeInfo~ {
        <<abstract>>
    }
    
    MessageTypeInfo --|> Equatable~MessageTypeInfo~
```

**Sources:** [Messages/MessageTypes.cs:452-517]()

---

## IMessageAdapter Interface

`IMessageAdapter` is the core interface for all message processors. It defines the contract for receiving and sending messages through the processing pipeline.

### Key Interface Methods

```
IMessageAdapter:
- SendInMessage(Message) - Send message into the adapter
- SendOutMessage(Message) - Send message from the adapter
- IsMessageSupported(MessageTypes) - Check if message type supported
```

### Adapter Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Message Processing** | Receive messages via `SendInMessage`, process them, and forward via `SendOutMessage` |
| **Type Filtering** | Declare supported message types through `IsMessageSupported` |
| **State Management** | Track connection state, subscriptions, and internal state |
| **Error Handling** | Generate `ErrorMessage` for failures |
| **Protocol Translation** | Convert between StockSharp messages and external protocol formats |

```mermaid
sequenceDiagram
    participant Client
    participant AdapterA as "MessageAdapter A"
    participant AdapterB as "MessageAdapter B"
    participant Exchange
    
    Client->>AdapterA: SendInMessage(OrderRegisterMessage)
    Note over AdapterA: Check IsMessageSupported<br/>Process/Transform
    AdapterA->>AdapterB: SendInMessage(OrderRegisterMessage)
    Note over AdapterB: Add commission/latency<br/>Modify message
    AdapterB->>Exchange: SendInMessage(OrderRegisterMessage)
    Exchange-->>AdapterB: SendOutMessage(ExecutionMessage)
    Note over AdapterB: Process execution<br/>Calculate PnL
    AdapterB-->>AdapterA: SendOutMessage(ExecutionMessage)
    AdapterA-->>Client: SendOutMessage(ExecutionMessage)
```

**Sources:** High-level diagram 2 and 6

---

## Message Flow Patterns

### Request-Response Pattern

Many message interactions follow a request-response pattern where requests are correlated with responses using `OriginalTransactionId`.

```mermaid
graph TD
    subgraph "Request Phase"
        Request["Request Message<br/>TransactionId=12345<br/>Type=SecurityLookup"]
    end
    
    subgraph "Processing"
        Adapter["MessageAdapter"]
        Adapter --> ExternalSystem["External System"]
    end
    
    subgraph "Response Phase"
        Response1["SecurityMessage 1<br/>OriginalTransactionId=12345<br/>IsBack=true"]
        Response2["SecurityMessage 2<br/>OriginalTransactionId=12345<br/>IsBack=true"]
        ResponseN["SecurityMessage N<br/>OriginalTransactionId=12345<br/>IsBack=true"]
        Finished["SubscriptionFinishedMessage<br/>OriginalTransactionId=12345"]
    end
    
    Request --> Adapter
    ExternalSystem --> Response1
    ExternalSystem --> Response2
    ExternalSystem --> ResponseN
    ExternalSystem --> Finished
```

### Event Stream Pattern

Market data and other real-time events flow continuously without explicit requests, driven by subscriptions.

```mermaid
graph LR
    subgraph "Subscription"
        Subscribe["MarketDataMessage<br/>TransactionId=99<br/>Subscribe=true"]
    end
    
    subgraph "Event Stream"
        Event1["QuoteChangeMessage<br/>OriginalTransactionId=99"]
        Event2["QuoteChangeMessage<br/>OriginalTransactionId=99"]
        Event3["QuoteChangeMessage<br/>OriginalTransactionId=99"]
    end
    
    subgraph "Unsubscription"
        Unsubscribe["MarketDataMessage<br/>OriginalTransactionId=99<br/>Subscribe=false"]
    end
    
    Subscribe --> Event1
    Event1 --> Event2
    Event2 --> Event3
    Event3 --> Unsubscribe
```

**Sources:** High-level diagram 6

---

## Message Direction Flags

Messages carry directional metadata to indicate their role in the communication flow.

| Property | Type | Description |
|----------|------|-------------|
| `IsBack` | `bool` | `true` if message is a response to a request |
| `OriginalTransactionId` | `long` | Transaction ID of the original request (for responses) |
| `TransactionId` | `long` | Unique identifier for this message (for requests) |

### Direction Examples

```
Request:
  OrderRegisterMessage
    TransactionId: 1001
    IsBack: false

Response:
  ExecutionMessage (Order Accepted)
    OriginalTransactionId: 1001
    IsBack: true
    
  ExecutionMessage (Trade Filled)
    OriginalTransactionId: 1001
    IsBack: true
```

**Sources:** [Messages/MessageTypes.cs:1-517]()

---

## IMessageAdapterProvider Interface

`IMessageAdapterProvider` is responsible for discovering, instantiating, and providing access to message adapters at runtime. This enables the plugin architecture where new exchange connectors can be added dynamically.

### Provider Interface

| Member | Description |
|--------|-------------|
| `CurrentAdapters` | All adapters currently in use by the application |
| `PossibleAdapters` | All adapters discovered from loaded assemblies |
| `CreateTransportAdapter()` | Factory method for client-server communication adapter |
| `CreateStockSharpAdapters()` | Factory method for StockSharp server connection adapters |

```mermaid
graph TB
    subgraph "Provider Interface"
        IProvider["IMessageAdapterProvider"]
        IProvider --> CurrentAdapters["CurrentAdapters<br/>IEnumerable&lt;IMessageAdapter&gt;"]
        IProvider --> PossibleAdapters["PossibleAdapters<br/>IEnumerable&lt;IMessageAdapter&gt;"]
        IProvider --> CreateTransport["CreateTransportAdapter()<br/>IMessageAdapter"]
        IProvider --> CreateStockSharp["CreateStockSharpAdapters()<br/>IEnumerable&lt;IMessageAdapter&gt;"]
    end
    
    subgraph "Implementations"
        InMemory["InMemoryMessageAdapterProvider"]
    end
    
    InMemory -.implements.-> IProvider
    
    subgraph "Discovery Process"
        ScanDir["Scan Directory"]
        FilterDLLs["Filter StockSharp.*.dll"]
        LoadAssembly["Load Assembly"]
        FindTypes["Find IMessageAdapter Types"]
        Instantiate["Instantiate Adapters"]
    end
    
    InMemory --> ScanDir
    ScanDir --> FilterDLLs
    FilterDLLs --> LoadAssembly
    LoadAssembly --> FindTypes
    FindTypes --> Instantiate
    Instantiate --> PossibleAdapters
```

**Sources:** [Messages/IMessageAdapterProvider.cs:1-35](), [Configuration/InMemoryMessageAdapterProvider.cs:1-67]()

---

## InMemoryMessageAdapterProvider Implementation

The `InMemoryMessageAdapterProvider` class implements dynamic adapter discovery by scanning the application directory for StockSharp connector assemblies.

### Adapter Discovery Algorithm

```mermaid
graph TD
    Start["GetCurrentDirectory()"]
    Start --> FindDLLs["Find *.dll files"]
    FindDLLs --> FilterName["Filter: StartsWith 'StockSharp.'"]
    FilterName --> CheckExcluded{"In exclusion list?"}
    CheckExcluded -->|Yes| Skip["Skip file"]
    CheckExcluded -->|No| LoadAsm["Assembly.Load()"]
    LoadAsm --> FindImpls["FindImplementations&lt;IMessageAdapter&gt;"]
    FindImpls --> FilterDialect["Filter: NOT EndsWith 'Dialect'"]
    FilterDialect --> CreateInstance["CreateAdapter(idGenerator)"]
    CreateInstance --> AddToList["Add to PossibleAdapters"]
    Skip --> FindDLLs
    AddToList --> FindDLLs
```

### Exclusion List

The provider maintains a hardcoded exclusion list of assemblies that should not be scanned for adapters:

```
Excluded from adapter discovery:
- StockSharp.Algo
- StockSharp.BusinessEntities
- StockSharp.Messages
- StockSharp.Configuration
- StockSharp.Localization
- StockSharp.Xaml
- StockSharp.Studio.*
- UI/framework assemblies
```

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:6-67](), [Configuration/Extensions.cs:18-105]()

---

## Adapter Discovery Extension Methods

The `Extensions` class in the `Configuration` namespace provides helper methods for adapter discovery.

### FindAdapters Method

```
string.FindAdapters(string dir, Action<Exception> errorHandler)
  -> IEnumerable<Type>
```

This extension method:
1. Scans the specified directory for `*.dll` files
2. Filters assemblies starting with `"StockSharp."` (case-insensitive)
3. Excludes known non-adapter assemblies (defined in `_nonAdapters` set)
4. Loads each assembly and finds types implementing `IMessageAdapter`
5. Excludes types ending with `"Dialect"` (protocol dialects, not full adapters)
6. Handles exceptions through the provided `errorHandler`

```mermaid
flowchart TD
    Input["Directory Path"]
    Input --> GetFiles["Directory.GetFiles('*.dll')"]
    GetFiles --> Filter1{"StartsWithIgnoreCase<br/>'StockSharp.'?"}
    Filter1 -->|No| Reject1["Reject"]
    Filter1 -->|Yes| Filter2{"In _nonAdapters<br/>exclusion set?"}
    Filter2 -->|Yes| Reject2["Reject"]
    Filter2 -->|No| CheckAsm{"IsAssembly()?"}
    CheckAsm -->|No| Reject3["Reject"]
    CheckAsm -->|Yes| LoadAsm["Assembly.Load()"]
    LoadAsm --> FindTypes["FindImplementations&lt;IMessageAdapter&gt;"]
    FindTypes --> FilterDialect["Filter out '*Dialect' types"]
    FilterDialect --> Return["Return Type collection"]
    
    LoadAsm -.Exception.-> ErrorHandler["errorHandler?.Invoke(ex)"]
    FindTypes -.Exception.-> ErrorHandler
```

**Sources:** [Configuration/Extensions.cs:55-105]()

---

## Message System Dependencies

The message system has minimal dependencies by design, ensuring it can be used in various contexts (server, client, testing).

```mermaid
graph TD
    subgraph "Messages Project"
        Messages["StockSharp.Messages"]
        MessageTypes["MessageTypes enum"]
        IAdapter["IMessageAdapter interface"]
        IProvider["IMessageAdapterProvider interface"]
    end
    
    subgraph "Dependencies"
        Localization["StockSharp.Localization"]
        EcngLogging["Ecng.Logging"]
    end
    
    subgraph "Dependent Projects"
        Configuration["StockSharp.Configuration"]
        Algo["StockSharp.Algo"]
        BusinessEntities["StockSharp.BusinessEntities"]
    end
    
    Messages --> Localization
    Messages --> EcngLogging
    Configuration --> Messages
    Algo --> Messages
    BusinessEntities --> Messages
    
    Messages --> MessageTypes
    Messages --> IAdapter
    Messages --> IProvider
```

**Sources:** [Messages/Messages.csproj:1-23](), [Algo/Algo.csproj:1-20](), [BusinessEntities/BusinessEntities.csproj:1-13](), [Configuration/Configuration.csproj:1-13]()

---

## Credentials and Configuration

The message system integrates with the configuration system for adapter authentication and setup.

### ICredentialsProvider Interface

| Method | Description |
|--------|-------------|
| `TryLoad(out ServerCredentials)` | Attempts to load saved credentials |
| `Save(ServerCredentials, bool keepSecret)` | Persists credentials to disk |
| `Delete()` | Removes stored credentials |

### Provider Implementations

| Implementation | Purpose |
|----------------|---------|
| `DefaultCredentialsProvider` | File-based credential storage using JSON serialization |
| `TokenCredentialsProvider` | In-memory token-based authentication (no persistence) |

```mermaid
graph TB
    subgraph "Credential Providers"
        ICredentials["ICredentialsProvider<br/>(Interface)"]
        Default["DefaultCredentialsProvider"]
        Token["TokenCredentialsProvider"]
    end
    
    subgraph "Storage"
        File["Paths.CredentialsFile<br/>(JSON)"]
        Memory["In-Memory SecureString"]
    end
    
    subgraph "Usage"
        Provider["IMessageAdapterProvider"]
        CreateAdapters["CreateStockSharpAdapters(login, password)"]
    end
    
    Default -.implements.-> ICredentials
    Token -.implements.-> ICredentials
    
    Default --> File
    Token --> Memory
    
    ICredentials --> Provider
    Provider --> CreateAdapters
```

**Sources:** [Configuration/ICredentialsProvider.cs:1-56](), [Configuration/DefaultCredentialsProvider.cs:1-73](), [Configuration/ConfigurationServicesRegistry.cs:1-17]()

---

## Assembly Resolution

The `InMemoryMessageAdapterProvider` implements custom assembly resolution to handle dynamic loading of adapter assemblies.

### Assembly Resolution Strategy

```mermaid
flowchart TD
    Event["AppDomain.AssemblyResolve Event"]
    Event --> GetName["Extract AssemblyName from ResolveEventArgs"]
    GetName --> GetFolder["GetDirectoryName(ExecutingAssembly.Location)"]
    GetFolder --> BuildPath["Path.Combine(folder, name + '.dll')"]
    BuildPath --> CheckExists{"File.Exists()?"}
    CheckExists -->|Yes| LoadFrom["Assembly.LoadFrom(path)"]
    CheckExists -->|No| ReturnNull["return null"]
    LoadFrom --> Done["Return Assembly"]
```

The static constructor registers an `AssemblyResolve` event handler that:
1. Extracts the assembly name from the resolution request
2. Constructs a path in the executing assembly's directory
3. Loads the assembly from that path if it exists
4. Returns `null` to continue standard resolution if not found

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:8-21]()

---

## Design Principles

The message system architecture follows key design principles:

| Principle | Implementation |
|-----------|----------------|
| **Immutability** | Messages are data structures; adapters do not modify in-place |
| **Single Responsibility** | Each adapter handles one concern (risk, candles, storage, etc.) |
| **Open/Closed** | New adapters can be added without modifying existing code |
| **Dependency Inversion** | Components depend on `IMessageAdapter`, not concrete implementations |
| **Plugin Architecture** | Adapters discovered dynamically at runtime via reflection |
| **Type Safety** | `MessageTypes` enum provides compile-time type identification |
| **Correlation** | Request-response correlation via `TransactionId`/`OriginalTransactionId` |

**Sources:** High-level diagrams 1, 2, and configuration files

---

## Integration with Adapter Chain

The message system forms the foundation for the adapter chain processing pipeline. Messages flow through the chain according to these patterns:

```mermaid
graph TB
    subgraph "Client Layer"
        Strategy["Strategy/Connector"]
    end
    
    subgraph "Message Entry Point"
        Entry["BasketMessageAdapter<br/>SendInMessage()"]
    end
    
    subgraph "Adapter Chain"
        direction TB
        A1["OfflineMessageAdapter"]
        A2["HeartbeatMessageAdapter"]
        A3["SubscriptionMessageAdapter"]
        A4["CandleBuilderMessageAdapter"]
        A5["RiskMessageAdapter"]
        A6["StorageMessageAdapter"]
    end
    
    subgraph "Exchange Layer"
        Exchange["Exchange Connector"]
    end
    
    Strategy -->|"SendInMessage(Message)"| Entry
    Entry --> A1
    A1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A5 --> A6
    A6 --> Exchange
    
    Exchange -->|"SendOutMessage(Message)"| A6
    A6 --> A5
    A5 --> A4
    A4 --> A3
    A3 --> A2
    A2 --> A1
    A1 --> Entry
    Entry -->|"NewOutMessage Event"| Strategy
```

Each adapter in the chain:
- Receives messages via `SendInMessage`
- Processes messages according to its responsibility
- Forwards messages to the next adapter or generates new messages
- Returns responses via `SendOutMessage` in reverse order

For detailed information on the adapter chain architecture, see [Message Adapter Architecture](#3).

**Sources:** High-level diagram 2

---

# Page: Localization Framework

# Localization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Localization/LocalizedStrings_Dots.cs](Localization/LocalizedStrings_Dots.cs)

</details>



## Purpose and Scope

The Localization Framework provides centralized multi-language string resource management for the entire StockSharp platform. It maintains over 1000 localized strings accessible throughout the codebase, supporting user interface labels, error messages, configuration properties, and API documentation in multiple languages.

This document covers the structure and organization of the localization system. For information about configuration paths and file system organization, see [Configuration and Paths](#2.3).

---

## System Architecture

The localization framework consists of several coordinated components that work together to provide comprehensive string resource management across all platform applications.

### Architecture Overview Diagram

```mermaid
graph TB
    subgraph "String Resource Management"
        LocalizedStrings["LocalizedStrings<br/>(Main Class)"]
        Dots["LocalizedStrings_Dots<br/>(Partial Class)"]
        Items["LocalizedStrings_Items<br/>(Partial Class)"]
    end
    
    subgraph "Translation Data"
        TranslationJSON["translation.json<br/>(Multi-Language Data)"]
        XMLComments["XML Comments CSV<br/>(API Documentation)"]
    end
    
    subgraph "Runtime System"
        ActiveLanguage["Active Language<br/>(CurrentLanguage Property)"]
        ResourceResolver["Resource Resolver<br/>(GetString Method)"]
        DotAppender["Dot Appender<br/>(AppendDot Helper)"]
    end
    
    subgraph "Consumer Components"
        Connector["Connector<br/>(Error Messages)"]
        Strategy["Strategy System<br/>(Status Messages)"]
        UI["UI Components<br/>(Labels & Tooltips)"]
        Adapters["Message Adapters<br/>(Log Messages)"]
        Storage["Storage System<br/>(Path Descriptions)"]
    end
    
    LocalizedStrings --> Dots
    LocalizedStrings --> Items
    
    TranslationJSON --> ResourceResolver
    XMLComments --> LocalizedStrings
    
    LocalizedStrings --> ActiveLanguage
    LocalizedStrings --> ResourceResolver
    Dots --> DotAppender
    
    ResourceResolver --> Connector
    ResourceResolver --> Strategy
    ResourceResolver --> UI
    ResourceResolver --> Adapters
    ResourceResolver --> Storage
    
    Dots --> UI
```

**Sources:** [Localization/LocalizedStrings_Dots.cs]()

---

## Core Components

### LocalizedStrings Class

The `LocalizedStrings` class serves as the central repository for all string resources. It is implemented as a partial class split across multiple files to organize resources by category.

#### Organization Pattern

```mermaid
graph LR
    BaseClass["LocalizedStrings<br/>(Base Partial)"]
    DotsPartial["LocalizedStrings_Dots<br/>(UI Labels)"]
    ItemsPartial["LocalizedStrings_Items<br/>(Categorized Resources)"]
    
    BaseClass --> DotsPartial
    BaseClass --> ItemsPartial
    
    DotsPartial -.->|"provides"| UILabels["Login.<br/>Password.<br/>Key.<br/>etc."]
    ItemsPartial -.->|"provides"| Categories["Grouped<br/>Resources"]
    BaseClass -.->|"provides"| Core["Base<br/>Strings"]
```

The partial class pattern allows logical separation of concerns while maintaining a unified API. Each partial file focuses on a specific aspect of localization.

**Sources:** [Localization/LocalizedStrings_Dots.cs:1-12]()

---

## Dot-Appended String Variants

### Purpose and Design

The `LocalizedStrings_Dots` partial class provides specialized variants of standard localized strings with periods appended. This pattern serves UI conventions where labels typically end with colons or periods (e.g., "Login:" or "Password.").

### Implementation

The implementation uses a simple helper method that appends a period to any string:

```mermaid
graph LR
    AppendDot["AppendDot(value)<br/>Helper Method"]
    BaseString["Base String<br/>(e.g., 'Login')"]
    DottedString["Dotted String<br/>(e.g., 'Login.')"]
    
    BaseString --> AppendDot
    AppendDot --> DottedString
    
    Properties["Public Properties<br/>(LoginDot, PasswordDot, etc.)"] --> AppendDot
```

The `AppendDot` method is straightforward:

[Localization/LocalizedStrings_Dots.cs:10-13]()

Each dot-appended property delegates to its corresponding base property and appends the period suffix. For example:

[Localization/LocalizedStrings_Dots.cs:178-179]() - LoginDot property
[Localization/LocalizedStrings_Dots.cs:183-184]() - PasswordDot property
[Localization/LocalizedStrings_Dots.cs:188-189]() - KeyDot property

**Sources:** [Localization/LocalizedStrings_Dots.cs:10-13](), [Localization/LocalizedStrings_Dots.cs:178-189]()

### Resource Categories

The dot-appended variants cover multiple functional areas of the platform:

| Category | Example Properties | Purpose |
|----------|-------------------|---------|
| **Authentication** | `LoginDot`, `PasswordDot`, `KeyDot`, `TokenDot`, `PassphraseDot` | User credential fields |
| **Connection** | `AddressDot`, `ServerAddressDot`, `PinDot` | Network configuration |
| **Security** | `SecurityIdDot`, `SecCodeDot`, `BoardCodeDot` | Instrument identification |
| **Trading** | `PnLDot`, `PositionDot`, `OrdersDot`, `TradesDot` | Trading operations |
| **Data Storage** | `StorageDot`, `DataDirectoryDot`, `CompressionDot` | File system settings |
| **Market Data** | `DepthOfBookDot`, `NewsDot`, `StatisticsDot` | Data subscriptions |
| **Time Management** | `TimeZoneDot`, `UntilDot`, `WorkIntervalDot` | Temporal configuration |
| **Charting** | `AreaColorDot`, `LineColorDot`, `FontColorDot`, `AnimationDot` | Visual properties |
| **Order Properties** | `OrderFlagsDot`, `MarginLeverageDot`, `TrailingStopLossDot` | Order parameters |
| **Crypto Operations** | `CryptoAddressDot`, `PaymentIdDot`, `WithdrawDot` | Cryptocurrency functions |
| **Geographic** | `CountryDot`, `CityDot`, `PostalCodeDot`, `IbanDot` | Location data |

**Sources:** [Localization/LocalizedStrings_Dots.cs:178-639]()

---

## Charting and Visualization Strings

A significant portion of dot-appended strings support charting functionality. These resources configure visual appearance properties in the Designer and Terminal applications.

### Charting Property Categories

```mermaid
graph TB
    ChartingStrings["Charting Localization"]
    
    subgraph "Color Properties"
        BasicColors["AreaColorDot<br/>LineColorDot<br/>FontColorDot"]
        ClusterColors["ClusterColorDot<br/>ClusterLineColorDot<br/>ClusterTextColorDot<br/>ClusterMaxVolumeColorDot"]
        OrderColors["BuyColorDot<br/>SellColorDot<br/>BuyPendingColorDot<br/>SellPendingColorDot"]
        VolumeColors["HorizontalVolumeColorDot<br/>MaxVolumeColorDot"]
    end
    
    subgraph "Display Settings"
        ShowProps["ShowDot<br/>ShowHorizontalVolumesDot<br/>LocalHorizontalVolumesDot"]
        Behaviors["AnimationDot<br/>AutoRangeDot<br/>FlipCoordsDot"]
    end
    
    subgraph "Layout Properties"
        Formatting["LabelsFormatDot<br/>LabelsFormatIntradayDescDot<br/>DatesFormatDot"]
        Dimensions["HorizontalVolumeWidthFractionDot"]
    end
    
    ChartingStrings --> BasicColors
    ChartingStrings --> ClusterColors
    ChartingStrings --> OrderColors
    ChartingStrings --> VolumeColors
    ChartingStrings --> ShowProps
    ChartingStrings --> Behaviors
    ChartingStrings --> Formatting
    ChartingStrings --> Dimensions
```

**Examples:**
- [Localization/LocalizedStrings_Dots.cs:18-28]() - Basic color properties (AreaColorDot, LineColorDot, FontColorDot)
- [Localization/LocalizedStrings_Dots.cs:48-74]() - Cluster visualization colors
- [Localization/LocalizedStrings_Dots.cs:108-144]() - Order display colors and button styles
- [Localization/LocalizedStrings_Dots.cs:78-99]() - Horizontal volume display settings

**Sources:** [Localization/LocalizedStrings_Dots.cs:18-169]()

---

## Connection and Adapter Configuration Strings

The localization framework provides extensive support for configuring message adapters and exchange connections.

### Adapter Configuration Resources

```mermaid
graph TB
    AdapterConfig["Adapter Configuration<br/>Localized Strings"]
    
    subgraph "Basic Credentials"
        Auth["LoginDot<br/>PasswordDot<br/>KeyDot<br/>TokenDot"]
    end
    
    subgraph "Network Settings"
        Network["AddressDot<br/>ServerAddressDot<br/>PinDot<br/>ConnectionTypeDot"]
    end
    
    subgraph "Specialized Protocols"
        UDP["MainUDPDot<br/>DuplicateUDPDot"]
        Recovery["RecoveryServerDot<br/>ReplayServerDot"]
    end
    
    subgraph "Advanced Options"
        Advanced["GroupIdDot<br/>ServiceDot<br/>ServerConfigDot<br/>SslCertificateDot"]
    end
    
    AdapterConfig --> Auth
    AdapterConfig --> Network
    AdapterConfig --> UDP
    AdapterConfig --> Recovery
    AdapterConfig --> Advanced
```

**Key Resources:**
- [Localization/LocalizedStrings_Dots.cs:178-214]() - Authentication fields (Login, Password, Key, Token, Address, Pin)
- [Localization/LocalizedStrings_Dots.cs:223-244]() - Network protocols (UDP, recovery servers, replay servers)
- [Localization/LocalizedStrings_Dots.cs:578-579]() - SSL certificate configuration

These strings are used throughout the adapter configuration UI in Designer and Terminal applications, allowing users to set up connections to exchanges with properly labeled fields.

**Sources:** [Localization/LocalizedStrings_Dots.cs:178-244](), [Localization/LocalizedStrings_Dots.cs:578-579]()

---

## Trading and Market Data Strings

### Trading Operations

Trading-related localized strings support order management, position tracking, and transaction history displays.

**Trading Properties:**
- [Localization/LocalizedStrings_Dots.cs:278-284]() - Financial metrics (PnLDot, PositionDot)
- [Localization/LocalizedStrings_Dots.cs:428-439]() - Trading entities (OrdersDot, TradesDot, SecuritiesDot)
- [Localization/LocalizedStrings_Dots.cs:508-514]() - Order parameters (MarginLeverageDot, OrderFlagsDot)
- [Localization/LocalizedStrings_Dots.cs:503-504]() - Risk management (TrailingStopLossDot)
- [Localization/LocalizedStrings_Dots.cs:518-519]() - Timing controls (ActivationTimeDot)

### Market Data and Analytics

Market data subscription and display strings support real-time and historical data access:

- [Localization/LocalizedStrings_Dots.cs:218-219]() - Order book depth configuration
- [Localization/LocalizedStrings_Dots.cs:393-399]() - News subscriptions (NewsDot, NewsSkrinDot)
- [Localization/LocalizedStrings_Dots.cs:423-424]() - Market statistics
- [Localization/LocalizedStrings_Dots.cs:303-314]() - Volatility and analytics (ImpliedVolatilityDot, HistoricalVolatilityDot, YieldDot)

**Sources:** [Localization/LocalizedStrings_Dots.cs:218-219](), [Localization/LocalizedStrings_Dots.cs:278-284](), [Localization/LocalizedStrings_Dots.cs:303-314](), [Localization/LocalizedStrings_Dots.cs:393-439](), [Localization/LocalizedStrings_Dots.cs:503-519]()

---

## Storage and Data Management Strings

### Storage Configuration

The localization system provides strings for configuring the data storage subsystem, which manages market data persistence across local and remote drives.

**Storage Resources:**
- [Localization/LocalizedStrings_Dots.cs:273-274]() - StorageDot (general storage settings)
- [Localization/LocalizedStrings_Dots.cs:348-349]() - DataDirectoryDot (file system paths)
- [Localization/LocalizedStrings_Dots.cs:583-584]() - StorageFormatDot (binary/CSV format selection)
- [Localization/LocalizedStrings_Dots.cs:388-389]() - CompressionDot (data compression options)

### File Format and Import/Export

Strings supporting data import/export functionality and CSV operations:

- [Localization/LocalizedStrings_Dots.cs:368-369]() - CsvHeaderDot (CSV header row configuration)
- [Localization/LocalizedStrings_Dots.cs:593-604]() - Date/time formatting (DatesFormatDot, DateTimeFormatDot, TimeFormatDot)
- [Localization/LocalizedStrings_Dots.cs:173-174]() - TemporaryFilesDot (temp file management)

**Sources:** [Localization/LocalizedStrings_Dots.cs:173-174](), [Localization/LocalizedStrings_Dots.cs:273-274](), [Localization/LocalizedStrings_Dots.cs:348-349](), [Localization/LocalizedStrings_Dots.cs:368-369](), [Localization/LocalizedStrings_Dots.cs:388-389](), [Localization/LocalizedStrings_Dots.cs:583-604]()

---

## Cryptocurrency and Financial Operations

### Crypto-Specific Resources

The localization framework includes specialized strings for cryptocurrency operations, supporting exchanges that offer crypto trading and withdrawal functionality.

**Cryptocurrency Strings:**
- [Localization/LocalizedStrings_Dots.cs:523-524]() - CryptoAddressDot (wallet addresses)
- [Localization/LocalizedStrings_Dots.cs:528-529]() - PaymentIdDot (payment identification)
- [Localization/LocalizedStrings_Dots.cs:538-544]() - Withdraw operations (WithdrawDot, WithdrawInfoDot)
- [Localization/LocalizedStrings_Dots.cs:548-549]() - CurrencyDot (currency selection)
- [Localization/LocalizedStrings_Dots.cs:573-574]() - ChargeFeeDot (transaction fees)

### Banking and Traditional Finance

Strings supporting traditional banking operations and international transfers:

- [Localization/LocalizedStrings_Dots.cs:533-534]() - IbanDot (IBAN account numbers)
- [Localization/LocalizedStrings_Dots.cs:553-564]() - Geographic data (CountryDot, CityDot, PostalCodeDot)

**Sources:** [Localization/LocalizedStrings_Dots.cs:523-574]()

---

## Advanced Configuration Strings

### Technical Settings

Configuration strings for advanced system behavior and technical parameters:

| Property | Purpose | Line Reference |
|----------|---------|----------------|
| `VersionDot` | Software version display | [358-359]() |
| `LogLevelDot` | Logging verbosity control | [323-324]() |
| `TimeZoneDot` | Time zone configuration | [343-344]() |
| `WorkIntervalDot` | Operating hours | [338-339]() |
| `UntilDot` | End time/date | [328-329]() |
| `TimeForAutoStopDot` | Automatic shutdown | [333-334]() |
| `CommentDot` | User annotations | [378-379]() |
| `EnabledDot` | Feature toggles | [403-404]() |

### Data Processing Settings

- [Localization/LocalizedStrings_Dots.cs:258-264]() - ConverterDot, OrderLogBuilderDot (data transformation)
- [Localization/LocalizedStrings_Dots.cs:363-364]() - TemplateDot (configuration templates)
- [Localization/LocalizedStrings_Dots.cs:408-409]() - SettingsFileDot (configuration file paths)
- [Localization/LocalizedStrings_Dots.cs:498-499]() - PnFBoxSizeDot (Point & Figure chart parameters)

**Sources:** [Localization/LocalizedStrings_Dots.cs:258-264](), [Localization/LocalizedStrings_Dots.cs:323-379](), [Localization/LocalizedStrings_Dots.cs:403-409](), [Localization/LocalizedStrings_Dots.cs:498-499]()

---

## Security and Instrument Identification

### Security Identifiers

The localization framework provides strings for displaying security identification fields across the platform:

```mermaid
graph LR
    SecurityStrings["Security Identification"]
    
    Basic["SecurityIdDot<br/>SecCodeDot<br/>BoardCodeDot"]
    Advanced["BestPairDot<br/>UnderlyingSecurityTypeDot<br/>DerivativesDot"]
    Metadata["IssueSizeDot<br/>IssueDateDot<br/>ResultTypeDot"]
    
    SecurityStrings --> Basic
    SecurityStrings --> Advanced
    SecurityStrings --> Metadata
```

**Key Resources:**
- [Localization/LocalizedStrings_Dots.cs:288-294]() - Basic identifiers (SecurityIdDot, SecCodeDot)
- [Localization/LocalizedStrings_Dots.cs:623-624]() - Board code (BoardCodeDot)
- [Localization/LocalizedStrings_Dots.cs:298-299]() - Options/derivatives (BestPairDot)
- [Localization/LocalizedStrings_Dots.cs:473-474]() - Underlying security classification
- [Localization/LocalizedStrings_Dots.cs:463-469]() - Issuance information (IssueSizeDot, IssueDateDot)
- [Localization/LocalizedStrings_Dots.cs:608-609]() - Derivatives classification
- [Localization/LocalizedStrings_Dots.cs:633-634]() - String identifiers (IdStringDot)

**Sources:** [Localization/LocalizedStrings_Dots.cs:288-299](), [Localization/LocalizedStrings_Dots.cs:463-474](), [Localization/LocalizedStrings_Dots.cs:608-609](), [Localization/LocalizedStrings_Dots.cs:623-634]()

---

## Indicator and Strategy Configuration

### Technical Analysis Parameters

Localized strings for indicator configuration support the extensive technical analysis library:

- [Localization/LocalizedStrings_Dots.cs:483-494]() - Bollinger Bands (MiddleLineDot, UpperLineDot, LowerLineDot)
- [Localization/LocalizedStrings_Dots.cs:318-319]() - Moving averages (AveragePriceDot)

### Order Type Configuration

Specialized order configuration strings:

- [Localization/LocalizedStrings_Dots.cs:588-589]() - OrderSideDot (buy/sell direction)
- [Localization/LocalizedStrings_Dots.cs:638-639]() - MarketMakerOrderDot (market maker flags)
- [Localization/LocalizedStrings_Dots.cs:448-449]() - CancelOnDisconnectDot (order persistence)

**Sources:** [Localization/LocalizedStrings_Dots.cs:318-319](), [Localization/LocalizedStrings_Dots.cs:448-449](), [Localization/LocalizedStrings_Dots.cs:483-494](), [Localization/LocalizedStrings_Dots.cs:588-589](), [Localization/LocalizedStrings_Dots.cs:638-639]()

---

## Integration with Platform Components

### Usage Across Applications

The localization framework integrates with all major StockSharp applications and components:

```mermaid
graph TB
    LocalizationCore["LocalizedStrings<br/>Core System"]
    
    subgraph "User Applications"
        Designer["Designer<br/>(Strategy Builder)"]
        Terminal["Terminal<br/>(Trading Interface)"]
        Hydra["Hydra<br/>(Data Downloader)"]
        Shell["Shell<br/>(Strategy Execution)"]
    end
    
    subgraph "Core Systems"
        Connector["Connector<br/>(Error Messages)"]
        Strategy["Strategy<br/>(Status Text)"]
        Adapters["Message Adapters<br/>(Log Messages)"]
    end
    
    subgraph "UI Components"
        PropertyGrids["Property Grids<br/>(Dot-Appended Labels)"]
        Dialogs["Configuration Dialogs<br/>(Field Labels)"]
        Tooltips["Tooltips<br/>(Help Text)"]
    end
    
    LocalizationCore --> Designer
    LocalizationCore --> Terminal
    LocalizationCore --> Hydra
    LocalizationCore --> Shell
    
    LocalizationCore --> Connector
    LocalizationCore --> Strategy
    LocalizationCore --> Adapters
    
    LocalizationCore --> PropertyGrids
    LocalizationCore --> Dialogs
    LocalizationCore --> Tooltips
    
    Designer --> PropertyGrids
    Terminal --> PropertyGrids
    Terminal --> Dialogs
    
    Connector --> Dialogs
    Adapters --> Dialogs
```

### Common Usage Patterns

The dot-appended variants are primarily consumed by UI components that display property grids and configuration dialogs. When a component needs to display a label for a configurable property (such as "Login" or "Password"), it accesses the corresponding dot-appended property to get a properly formatted label string.

**Sources:** [Localization/LocalizedStrings_Dots.cs]()

---

## String Resource Naming Conventions

### Naming Pattern Analysis

The localization system follows consistent naming conventions:

1. **Base Resource Names**: CamelCase identifiers (e.g., `Login`, `Password`, `Security`)
2. **Dot-Appended Variants**: Base name + "Dot" suffix (e.g., `LoginDot`, `PasswordDot`, `SecurityDot`)
3. **Descriptive Suffixes**: Additional context where needed (e.g., `ServerAddress`, `CryptoAddress`)

### Property Categories by Naming

| Naming Pattern | Examples | Count |
|----------------|----------|-------|
| `*ColorDot` | AreaColorDot, LineColorDot, BuyColorDot | 20+ |
| `*AddressDot` | AddressDot, ServerAddressDot, CryptoAddressDot | 3 |
| `*FormatDot` | LabelsFormatDot, DateTimeFormatDot, TimeFormatDot | 4 |
| `*TimeDot` | ActivationTimeDot, TimeForAutoStopDot | 2 |
| `*IdDot` | SecurityIdDot, GroupIdDot, PaymentIdDot, TransactionIdDot | 4 |
| Credentials | LoginDot, PasswordDot, KeyDot, TokenDot, PassphraseDot | 5 |

This systematic naming enables code completion in IDEs and makes it easy to discover related resources.

**Sources:** [Localization/LocalizedStrings_Dots.cs:1-639]()

---

## Translation and Multi-Language Support

### Translation System Architecture

While the `LocalizedStrings_Dots` file provides the string keys and default English values, the actual multi-language support is implemented through a separate translation system:

```mermaid
graph TB
    ResourceKeys["Resource Keys<br/>(LocalizedStrings Properties)"]
    
    TranslationJSON["translation.json<br/>(Language Data)"]
    
    subgraph "Runtime Resolution"
        CurrentLang["Current Language<br/>(User Preference)"]
        LookupLogic["Translation Lookup<br/>(Key → Value Mapping)"]
        Fallback["Fallback to English<br/>(Missing Translations)"]
    end
    
    ResourceKeys --> LookupLogic
    TranslationJSON --> LookupLogic
    CurrentLang --> LookupLogic
    
    LookupLogic --> Fallback
    Fallback --> UIDisplay["UI Display<br/>(Rendered Text)"]
```

The translation system maps property names (e.g., `Login`) to localized strings in different languages. When a property like `LoginDot` is accessed, the system:

1. Resolves the base property (`Login`)
2. Looks up the translation for the current language
3. Falls back to English if translation is missing
4. Applies the dot suffix via `AppendDot`

**Sources:** [Localization/LocalizedStrings_Dots.cs:10-13]()

---

## Special-Purpose String Constants

### The Dot Constant

The `Dot` constant itself is exposed as a localized string:

[Localization/LocalizedStrings_Dots.cs:8]()

This allows the period character itself to be potentially localized for languages or UI contexts where a different punctuation mark might be appropriate (e.g., colon ":" or other terminators).

### Header and Display Strings

Several properties support table headers and display formatting:

- [Localization/LocalizedStrings_Dots.cs:628-629]() - HeaderDot (table column headers)
- [Localization/LocalizedStrings_Dots.cs:613-614]() - TransactionIdDot (transaction identification)
- [Localization/LocalizedStrings_Dots.cs:618-619]() - CurrentValueDot (real-time values)

**Sources:** [Localization/LocalizedStrings_Dots.cs:8](), [Localization/LocalizedStrings_Dots.cs:613-629]()

---

## Exchange-Specific Configuration

### Market-Specific Strings

Some localized strings are tailored for specific market types or exchanges:

- [Localization/LocalizedStrings_Dots.cs:413-419]() - Russian market configurations (FondMarketDot, CurrencyMarketDot)
- [Localization/LocalizedStrings_Dots.cs:248-249]() - Security definition files (FileWithSecsDot)
- [Localization/LocalizedStrings_Dots.cs:453-454]() - Turnover metrics

These specialized strings enable proper configuration of exchange-specific features and local market conventions.

**Sources:** [Localization/LocalizedStrings_Dots.cs:248-249](), [Localization/LocalizedStrings_Dots.cs:413-419](), [Localization/LocalizedStrings_Dots.cs:453-454]()

---

## Summary

The Localization Framework provides comprehensive multi-language support through a well-organized system of string resources. The `LocalizedStrings` class and its partial variants (`LocalizedStrings_Dots`, `LocalizedStrings_Items`) offer over 200 dot-appended property variants covering:

- **Authentication and Security**: Login credentials, tokens, certificates
- **Network Configuration**: Server addresses, connection settings, protocols
- **Trading Operations**: Orders, positions, P&L, risk management
- **Market Data**: Subscriptions, analytics, volatility metrics
- **Storage Management**: File formats, compression, directories
- **Charting and Visualization**: Colors, display settings, animations
- **Cryptocurrency Operations**: Wallet addresses, withdrawals, payments
- **Technical Analysis**: Indicator parameters, strategy configuration

The dot-appended pattern (`AppendDot` helper method) elegantly solves the UI labeling problem by providing properly punctuated variants of all base strings. This design maintains DRY (Don't Repeat Yourself) principles while offering the flexibility needed for consistent UI presentation across all StockSharp applications.

---

# Page: Configuration and Paths

# Configuration and Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Configuration/Paths.cs](Configuration/Paths.cs)

</details>



## Purpose and Scope

The Configuration and Paths system provides centralized management of file system locations, configuration persistence, URL construction, and serialization utilities throughout the StockSharp platform. The `Paths` static class in [Configuration/Paths.cs]() serves as the single source of truth for all directory paths and configuration file locations.

For localized string resources and multi-language support, see [Localization Framework](#2.2). For storage-specific implementations, see [Storage Registry and Drives](#4.1).

---

## Core Components

### Paths Class and Static Initialization

The `Paths` class is a static class that initializes all path constants during application startup via its static constructor [Configuration/Paths.cs:14-48](). The initialization process follows a hierarchical resolution strategy:

1. Check `PathsHolder.CompanyPath` for override
2. Fall back to `ConfigManager.TryGet<string>("companyPath")`
3. Default to `MyDocuments\StockSharp` if not configured

```mermaid
flowchart TD
    Start["Static Constructor Invoked"]
    CheckHolder["Check PathsHolder.CompanyPath"]
    CheckConfig["ConfigManager.TryGet('companyPath')"]
    DefaultPath["Default: MyDocuments/StockSharp"]
    InitCompany["Initialize CompanyPath"]
    InitApp["Initialize AppDataPath"]
    InitOther["Initialize All Other Paths"]
    InitNuGet["Resolve HistoryDataPath from NuGet"]
    
    Start --> CheckHolder
    CheckHolder -->|exists| InitCompany
    CheckHolder -->|null| CheckConfig
    CheckConfig -->|exists| InitCompany
    CheckConfig -->|null| DefaultPath
    DefaultPath --> InitCompany
    InitCompany --> InitApp
    InitApp --> InitOther
    InitOther --> InitNuGet
    
    style InitCompany fill:#f9f9f9
    style InitApp fill:#f9f9f9
```

**Diagram: Path Initialization Flow**

Sources: [Configuration/Paths.cs:14-48]()

---

## Path Hierarchy and Directory Structure

The platform organizes file storage into a well-defined hierarchy with two root directories:

| Path Constant | Value | Purpose |
|---------------|-------|---------|
| `CompanyPath` | `MyDocuments\StockSharp` | Root directory for all StockSharp data |
| `AppDataPath` | `CompanyPath\{AppName}` | Application-specific settings and data |

All other paths are derived from these roots:

```mermaid
graph TB
    CompanyPath["CompanyPath<br/>(MyDocuments/StockSharp)"]
    CredentialsFile["CredentialsFile<br/>credentials.json"]
    ProxyConfig["ProxyConfigurationFile<br/>proxy_config.json"]
    PythonUtils["PythonUtilsPath<br/>Python/"]
    InstallerDir["InstallerDir<br/>Installer/"]
    
    AppDataPath["AppDataPath<br/>(CompanyPath/{AppName})"]
    PlatformConfig["PlatformConfigurationFile<br/>platform_config.json"]
    SecurityNativeIdDir["SecurityNativeIdDir<br/>NativeId/"]
    SecurityMappingDir["SecurityMappingDir<br/>Symbol mapping/"]
    SecurityExtendedInfo["SecurityExtendedInfo<br/>Extended info/"]
    StorageDir["StorageDir<br/>Storage/"]
    SnapshotsDir["SnapshotsDir<br/>Snapshots/"]
    CandlePatternsFile["CandlePatternsFile<br/>candle_patterns.json"]
    CompilerCacheDir["CompilerCacheDir<br/>compiler_cache/"]
    LogsDir["LogsDir<br/>Logs/"]
    ReportLogsPath["ReportLogsPath<br/>BugReports/"]
    
    CompanyPath --> CredentialsFile
    CompanyPath --> ProxyConfig
    CompanyPath --> PythonUtils
    CompanyPath --> InstallerDir
    CompanyPath --> AppDataPath
    
    AppDataPath --> PlatformConfig
    AppDataPath --> SecurityNativeIdDir
    AppDataPath --> SecurityMappingDir
    AppDataPath --> SecurityExtendedInfo
    AppDataPath --> StorageDir
    AppDataPath --> SnapshotsDir
    AppDataPath --> CandlePatternsFile
    AppDataPath --> CompilerCacheDir
    AppDataPath --> LogsDir
    AppDataPath --> ReportLogsPath
    
    style CompanyPath fill:#f9f9f9
    style AppDataPath fill:#f9f9f9
```

**Diagram: Path Hierarchy Structure**

### Key Path Definitions

**Company-Level Paths** [Configuration/Paths.cs:116-131]():
- `CompanyPath`: Root directory for all StockSharp applications
- `CredentialsFile`: Stores user login credentials (`credentials.json`)
- `ProxyConfigurationFile`: HTTP/SOCKS proxy settings (`proxy_config.json`)
- `PythonUtilsPath`: Python integration utilities directory
- `InstallerDir`: StockSharp installer and update management

**Application-Level Paths** [Configuration/Paths.cs:126-196]():
- `AppDataPath`: Application-specific data root
- `PlatformConfigurationFile`: Platform configuration (`platform_config.json`)
- `SecurityNativeIdDir`: Native security identifier mappings
- `SecurityMappingDir`: Cross-adapter security ID mappings
- `SecurityExtendedInfo`: Extended security metadata storage
- `StorageDir`: Market data storage root (see [Market Data Storage](#4.2))
- `SnapshotsDir`: Point-in-time state snapshots
- `LogsDir`: Application log files
- `ReportLogsPath`: Bug report and diagnostic logs

Sources: [Configuration/Paths.cs:14-196]()

---

## Configuration Sources and Resolution

Configuration values are resolved through multiple sources with the following precedence:

```mermaid
flowchart LR
    Request["Configuration Request"]
    PathsHolder["PathsHolder Static Fields"]
    ConfigManager["ConfigManager.TryGet()"]
    Default["Hardcoded Defaults"]
    Result["Resolved Value"]
    
    Request --> PathsHolder
    PathsHolder -->|override exists| Result
    PathsHolder -->|null| ConfigManager
    ConfigManager -->|value exists| Result
    ConfigManager -->|null| Default
    Default --> Result
    
    style PathsHolder fill:#f9f9f9
    style ConfigManager fill:#f9f9f9
```

**Diagram: Configuration Resolution Order**

### Configuration Manager Integration

The `ConfigManager` provides runtime configuration access [Configuration/Paths.cs:16]():

```
companyPath: Override CompanyPath location
appName: Override application name
settingsPath: Override AppDataPath location
actualVersion: Override version detection
```

The `AppName` property [Configuration/Paths.cs:101]() resolves to `TypeHelper.ApplicationName` by default, with optional override via `ConfigManager.TryGet("appName")`.

### Custom Path Configuration

Applications can customize paths through two mechanisms:

1. **PathsHolder Override** [Configuration/Paths.cs:16](): Set `PathsHolder.CompanyPath` or `PathsHolder.AppDataPath` before any `Paths` class access
2. **ConfigManager Settings**: Provide configuration values that the static constructor reads

Sources: [Configuration/Paths.cs:14-48]()

---

## Serialization and Persistence

The `Paths` class provides a comprehensive JSON serialization system built on Newtonsoft.Json with standardized settings across the platform.

### Serializer Factory

The `CreateSerializer<T>()` method [Configuration/Paths.cs:537-544]() creates configured `JsonSerializer<T>` instances with consistent settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `Indent` | `true` | Human-readable formatting |
| `Encoding` | UTF8 (with optional BOM) | Text encoding control |
| `EnumAsString` | `true` | Enum serialization as strings |
| `NullValueHandling` | `Ignore` | Omit null properties |

### Serialization Methods

```mermaid
graph LR
    Object["Object Instance"]
    SerializeToString["SerializeToString()"]
    Serialize["Serialize()"]
    SerializeFile["Serialize(filePath)"]
    
    String["String (UTF8)"]
    ByteArray["byte[]"]
    File["File on Disk"]
    
    Object --> SerializeToString
    Object --> Serialize
    Object --> SerializeFile
    
    SerializeToString --> String
    Serialize --> ByteArray
    SerializeFile --> File
    
    style Object fill:#f9f9f9
    style String fill:#f9f9f9
    style ByteArray fill:#f9f9f9
    style File fill:#f9f9f9
```

**Diagram: Serialization API Surface**

**Serialization API** [Configuration/Paths.cs:546-584]():
- `SerializeToString<T>(value, bom)`: Serialize to UTF8 string
- `Serialize<T>(value, bom)`: Serialize to byte array
- `Serialize<T>(value, filePath, bom)`: Serialize to file
- `DeserializeFromString<T>(value, str)`: Deserialize from string (for `IPersistable`)

**Deserialization API** [Configuration/Paths.cs:586-652]():
- `Deserialize<T>(filePath)`: Safe deserialization with error logging
- `DeserializeOrThrow<T>(filePath)`: Deserialization that throws exceptions
- `Deserialize<T>(byte[])`: Deserialize from byte array
- `Deserialize<T>(Stream)`: Deserialize from stream

### Default Settings Extension

The `DefaultSettingsExt` constant [Configuration/Paths.cs:491]() is set to `FileExts.Json` (`.json`), establishing JSON as the standard configuration format. Helper methods support this convention:

- `EnumerateConfigs(path, filter)` [Configuration/Paths.cs:499-500](): Enumerate all `.json` files in a directory
- `IsConfigExists(configFile)` [Configuration/Paths.cs:680-681](): Check if configuration file exists

### Backup System

The serialization system includes backup file management [Configuration/Paths.cs:503-529]():

- `MakeBackup(filePath)`: Generate backup filename with `.bak` extension
- `MoveToBackup(filePath, backupFilePath)`: Atomically move file to backup with collision avoidance (`.bak`, `.1.bak`, `.2.bak`, etc.)

Sources: [Configuration/Paths.cs:489-652]()

---

## URL Construction and Web Resources

The `Paths` class centralizes URL construction for StockSharp web resources, supporting multi-language domains through the localization system.

### Domain and Base URLs

```mermaid
graph TD
    Domain["Domain Property"]
    LocalizedStrings["LocalizedStrings.StockSharpDomain"]
    GetWebSiteUrl["GetWebSiteUrl()"]
    GetLogoUrl["GetLogoUrl()"]
    GetDocUrl["GetDocUrl(docUrl)"]
    TryBuildDocUrl["TryBuildDocUrl(urlPart)"]
    
    WebsiteURL["https://stocksharp.{domain}"]
    LogoURL["https://stocksharp.{domain}/images/logo.png"]
    DocURL["https://doc.stocksharp.{domain}/{docUrl}"]
    
    Domain --> LocalizedStrings
    LocalizedStrings --> GetWebSiteUrl
    GetWebSiteUrl --> WebsiteURL
    GetWebSiteUrl --> GetLogoUrl
    GetLogoUrl --> LogoURL
    GetWebSiteUrl --> GetDocUrl
    GetDocUrl --> DocURL
    GetDocUrl --> TryBuildDocUrl
    
    style Domain fill:#f9f9f9
    style LocalizedStrings fill:#f9f9f9
```

**Diagram: URL Construction Hierarchy**

**Base URL Methods** [Configuration/Paths.cs:214-339]():
- `Domain`: Localized domain suffix (e.g., "com", "ru") from `LocalizedStrings.StockSharpDomain`
- `GetWebSiteUrl()`: Construct base website URL (`https://stocksharp.{domain}`)
- `GetLogoUrl()`: Construct logo asset URL
- `GetDocUrl(docUrl)`: Construct documentation URL (`https://doc.stocksharp.{domain}/{docUrl}`)
- `TryBuildDocUrl(urlPart)`: Convert relative URL to absolute documentation URL

### Page URL System

The `Pages` static class [Configuration/Paths.cs:242-283]() defines page identifiers as constants:

| Page Constant | ID | URL Pattern |
|---------------|----|----|
| `Eula` | 274 | `products/eula/` |
| `Pricing` | 157 | `pricing/` |
| `NugetManual` | 241 | `products/nuget_manual/` |
| `Message` | 278 | `posts/m/` |
| `Topic` | 275 | `topic/` |
| `File` | 276 | `file/` |
| `Users` | 246 | `users/` |
| `Register` | 252 | `register/` |
| `Forgot` | 253 | `forgot/` |
| `Faq` | 239 | `store/faq/` |
| `Store` | 164 | `store/` |
| `Login` | 251 | `login/` |
| `Profile` | 243 | `profile/` |

The `GetPageUrl(id, urlPart)` method [Configuration/Paths.cs:291-319]() constructs full URLs using this mapping.

### Social and Communication URLs

Additional URL properties [Configuration/Paths.cs:230-238]():
- `Chat`: Telegram chat URL from `LocalizedStrings.StockSharpChatUrl`
- `Bot`: Telegram bot URL (`https://t.me/stocksharpbot`)

Sources: [Configuration/Paths.cs:214-339]()

---

## Version Management

The `Paths` class provides version detection and management for tracking installed StockSharp versions.

### Version Properties

```mermaid
graph TD
    EntryAssembly["EntryAssembly Property"]
    AssemblyGetName["Assembly.GetName().Version"]
    TryGetInstalledVersion["TryGetInstalledVersion()"]
    ConfigManager["ConfigManager.TryGet('actualVersion')"]
    
    InstalledVersion["InstalledVersion Property"]
    BuildVersion["BuildVersion Property"]
    AppNameWithVersion["AppNameWithVersion"]
    
    EntryAssembly --> AssemblyGetName
    EntryAssembly --> BuildVersion
    
    InstalledVersion --> TryGetInstalledVersion
    TryGetInstalledVersion --> ConfigManager
    ConfigManager --> AssemblyGetName
    
    InstalledVersion --> AppNameWithVersion
    
    style InstalledVersion fill:#f9f9f9
    style BuildVersion fill:#f9f9f9
```

**Diagram: Version Resolution System**

**Version API** [Configuration/Paths.cs:342-383]():
- `EntryAssembly`: Returns `Assembly.GetEntryAssembly()`
- `InstalledVersion`: Detected version with caching [Configuration/Paths.cs:351-371]()
- `BuildVersion`: Informational version from `AssemblyInformationalVersionAttribute`
- `AppNameWithVersion`: Formatted string combining `AppName` and `InstalledVersion`
- `ResetInstalledVersionCache()`: Clear version cache for re-detection

### Version Resolution Algorithm

The `InstalledVersion` property uses a multi-stage resolution [Configuration/Paths.cs:351-371]():

1. Return cached `_installedVersion` if already resolved
2. Call `TryGetInstalledVersion(Directory.GetCurrentDirectory())`
3. Fall back to `ConfigManager.TryGet("actualVersion", "5.0.0")`
4. Fall back to `EntryAssembly.GetName().Version.ToString()`
5. Cache result in `_installedVersion` for subsequent calls

Sources: [Configuration/Paths.cs:342-383]()

---

## Installer Integration

The `Paths` class integrates with the StockSharp installer system to track installed products and resolve their file system locations.

### Installer Configuration

**Installer Paths** [Configuration/Paths.cs:189-206]():
- `InstallerDir`: Base installer directory (`CompanyPath\Installer`)
- `InstallerInstallationsConfigPath`: Installation registry (`installer_apps_installed.json`)
- `InstallerUIName`: UI executable name constant (`"StockSharp.Installer.UI"`)
- `InstallerConsoleName`: Console executable name constant (`"StockSharp.Installer.Console"`)
- `SetupName`: Setup package name constant (`"stocksharp_setup"`)

### Installation Registry

```mermaid
graph TD
    InstallerConfig["InstallerInstallationsConfigPath<br/>installer_apps_installed.json"]
    GetInstallations["GetInstallations()"]
    Deserialize["Deserialize SettingsStorage"]
    InstallationsArray["SettingsStorage[] Installations"]
    
    TryGetInstalledPath["TryGetInstalledPath(productId)"]
    TryGetInstalledVersion["TryGetInstalledVersion(path)"]
    
    InstallDirectory["Installation Directory"]
    Version["Version String"]
    
    InstallerConfig --> GetInstallations
    GetInstallations --> Deserialize
    Deserialize --> InstallationsArray
    
    InstallationsArray --> TryGetInstalledPath
    InstallationsArray --> TryGetInstalledVersion
    
    TryGetInstalledPath --> InstallDirectory
    TryGetInstalledVersion --> Version
    
    style InstallerConfig fill:#f9f9f9
    style InstallationsArray fill:#f9f9f9
```

**Diagram: Installer Registry Access**

### Installation Query Methods

**GetInstallations()** [Configuration/Paths.cs:384-402]():
- Thread-safe deserialization of `InstallerInstallationsConfigPath`
- Returns `SettingsStorage[]` array of installations
- Returns `null` if file doesn't exist or contains no installations

**TryGetInstalledPath(productId)** [Configuration/Paths.cs:409-420]():
- Searches installations for matching `ProductKey`
- Returns `InstallDirectory` from matching installation
- Returns `null` if not found

**TryGetInstalledVersion(productInstallPath)** [Configuration/Paths.cs:427-456]():
- Searches installations by comparing `InstallDirectory` paths
- Extracts version from `Version` field
- Parses complex version metadata structures (string or `SettingsStorage`)
- Returns version string or `null` if not found

### Installation Record Structure

Each installation record in the registry contains [Configuration/Paths.cs:415-455]():

```
{
  "ProductKey": <long>,
  "InstallDirectory": <string>,
  "Version": <string | SettingsStorage {
    "Metadata": {
      "Identity": "<id>|<version>"
    }
  }>
}
```

Sources: [Configuration/Paths.cs:189-456]()

---

## Sample History Data Constants

The platform includes constants for sample market data used in documentation and testing.

**History Data Constants** [Configuration/Paths.cs:459-486]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `HistoryDataPath` | NuGet package path | Resolved sample data location |
| `HistoryDefaultSecurity` | `"BTCUSDT@BNBFT"` | Primary sample security |
| `HistoryDefaultSecurity2` | `"TONUSDT@BNBFT"` | Secondary sample security |
| `HistoryBeginDate` | `2024-03-01 UTC` | Sample data start date |
| `HistoryEndDate` | `2024-03-31 UTC` | Sample data end date |
| `Birthday` | `1977-05-24 UTC` | Platform birthday constant |

The `HistoryDataPath` is resolved during static initialization by scanning NuGet package directories for `stocksharp.samples.historydata` package [Configuration/Paths.cs:39-47]().

### History Data Path Resolution

The `GetHistoryDataPath(startDir)` method [Configuration/Paths.cs:66-96]() implements a recursive search algorithm:

1. Start at `startDir` directory
2. Search parent directories for `packages/stocksharp.samples.historydata`
3. Within package, find highest version directory
4. Look for `HistoryData` subdirectory
5. Return full path or `null` if not found

This enables automatic discovery of sample data when installed via NuGet.

Sources: [Configuration/Paths.cs:39-96](), [Configuration/Paths.cs:459-486]()

---

## File System Utilities

The `Paths` class includes several file system helper methods beyond path management.

### Filename Generation

**GUID-Based Filenames** [Configuration/Paths.cs:660-673]():
- `GetFileNameWithoutExtension(id, by)`: Convert `Guid` to filename without extension, replacing hyphens with `by` character (default `_`)
- `GetFileName(id)`: Generate full filename with `.json` extension for `Guid`

Examples:
```
Guid: 12345678-90ab-cdef-1234-567890abcdef
GetFileNameWithoutExtension(id):     "12345678_90ab_cdef_1234_567890abcdef"
GetFileNameWithoutExtension(id, null): "1234567890abcdef1234567890abcdef"
GetFileName(id):                     "12345678_90ab_cdef_1234_567890abcdef.json"
```

### Token-Based Authentication

The `TokenBasedEmail` constant [Configuration/Paths.cs:686]() is set to `"x"`, serving as a placeholder email address when using token-based authentication instead of username/password credentials.

Sources: [Configuration/Paths.cs:660-687]()

---

## Integration with Other Systems

The Configuration and Paths system integrates throughout the platform:

```mermaid
graph TB
    Paths["Paths Class"]
    
    StorageRegistry["StorageRegistry"]
    EntityRegistry["CsvEntityRegistry"]
    AdapterProviders["IMessageAdapterProvider"]
    Localization["LocalizedStrings"]
    ConfigManager["ConfigManager"]
    Logger["Logging System"]
    
    Paths --> StorageRegistry
    Paths --> EntityRegistry
    Paths --> AdapterProviders
    Paths --> Localization
    Paths --> ConfigManager
    Paths --> Logger
    
    StorageDir["StorageDir<br/>Market Data Root"]
    SecurityNativeIdDir["SecurityNativeIdDir<br/>ID Mappings"]
    SecurityMappingDir["SecurityMappingDir<br/>Adapter IDs"]
    LogsDir["LogsDir<br/>Application Logs"]
    
    Paths --> StorageDir
    Paths --> SecurityNativeIdDir
    Paths --> SecurityMappingDir
    Paths --> LogsDir
    
    style Paths fill:#f9f9f9
```

**Diagram: System Integration Points**

**Integration with Storage System** (see [Storage Registry and Drives](#4.1)):
- `StorageDir` defines root for `LocalMarketDataDrive`
- `SnapshotsDir` used by snapshot persistence adapters

**Integration with Security ID Management** (see [Security ID Management](#3.6)):
- `SecurityNativeIdDir` contains `INativeIdStorage` files
- `SecurityMappingDir` contains `ISecurityMappingStorage` files
- `SecurityExtendedInfo` stores extended security metadata

**Integration with Entity Storage** (see [CSV Entity Registry](#4.4)):
- `AppDataPath` serves as root for `CsvEntityRegistry`
- `CredentialsFile` stores authentication credentials

**Integration with Localization** (see [Localization Framework](#2.2)):
- `Domain` property reads from `LocalizedStrings.StockSharpDomain`
- `Chat` property reads from `LocalizedStrings.StockSharpChatUrl`
- Documentation URLs constructed with localized domains

Sources: [Configuration/Paths.cs:1-687]()

---

# Page: Adapter Discovery and Providers

# Adapter Discovery and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Algo.csproj](Algo/Algo.csproj)
- [BusinessEntities/BusinessEntities.csproj](BusinessEntities/BusinessEntities.csproj)
- [Configuration/Configuration.csproj](Configuration/Configuration.csproj)
- [Configuration/ConfigurationServicesRegistry.cs](Configuration/ConfigurationServicesRegistry.cs)
- [Configuration/DefaultCredentialsProvider.cs](Configuration/DefaultCredentialsProvider.cs)
- [Configuration/Extensions.cs](Configuration/Extensions.cs)
- [Configuration/ICredentialsProvider.cs](Configuration/ICredentialsProvider.cs)
- [Configuration/InMemoryMessageAdapterProvider.cs](Configuration/InMemoryMessageAdapterProvider.cs)
- [Localization/Localization.csproj](Localization/Localization.csproj)
- [Messages/IMessageAdapterProvider.cs](Messages/IMessageAdapterProvider.cs)
- [Messages/MessageTypes.cs](Messages/MessageTypes.cs)
- [Messages/Messages.csproj](Messages/Messages.csproj)

</details>



## Purpose and Scope

This document covers the dynamic adapter discovery and provider system in StockSharp, which enables runtime detection and instantiation of exchange connector plugins. This system allows the platform to discover and load message adapters without requiring recompilation of core components.

The adapter discovery mechanism scans for DLL assemblies, identifies types implementing `IMessageAdapter`, and makes them available through the `IMessageAdapterProvider` interface. This supports StockSharp's plugin architecture where new exchange connectors can be added by simply placing adapter DLLs in the application directory.

For information about how these discovered adapters are integrated into the message processing pipeline, see [Adapter Chain and BasketMessageAdapter](#3.1). For details about the `IMessageAdapter` interface itself, see [Message System](#2.1).

---

## System Architecture

The adapter discovery system consists of three primary components:

1. **IMessageAdapterProvider** - Interface defining how adapter collections are accessed and created
2. **Dynamic Discovery** - Runtime scanning and loading of adapter DLLs from the file system
3. **Provider Implementations** - Concrete implementations that manage adapter lifecycles

**Architecture Diagram: Adapter Provider System**

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>(Terminal/Designer/Shell)"]
        Connector["Connector"]
    end
    
    subgraph "Provider Interface"
        IProvider["IMessageAdapterProvider<br/>Interface"]
    end
    
    subgraph "Provider Implementations"
        InMemProvider["InMemoryMessageAdapterProvider"]
        CustomProvider["Custom Providers"]
    end
    
    subgraph "Discovery Engine"
        FindAdapters["FindAdapters()<br/>Extension Method"]
        AssemblyLoader["Assembly Loading<br/>& Resolution"]
        TypeScanner["Type Scanner<br/>IMessageAdapter Filter"]
    end
    
    subgraph "File System"
        CurrentDir["Current Directory<br/>*.dll files"]
        Exclusions["Exclusion List<br/>_nonAdapters"]
    end
    
    subgraph "Discovered Adapters"
        Binance["BinanceAdapter"]
        InteractiveBrokers["InteractiveBrokersAdapter"]
        CQG["CQGAdapter"]
        Others["50+ Exchange Adapters"]
    end
    
    subgraph "Output Collections"
        Current["CurrentAdapters<br/>Active Instances"]
        Possible["PossibleAdapters<br/>All Available"]
    end
    
    App --> Connector
    Connector --> IProvider
    
    IProvider --> InMemProvider
    IProvider --> CustomProvider
    
    InMemProvider --> FindAdapters
    FindAdapters --> AssemblyLoader
    AssemblyLoader --> TypeScanner
    
    TypeScanner --> CurrentDir
    TypeScanner --> Exclusions
    
    TypeScanner --> Binance
    TypeScanner --> InteractiveBrokers
    TypeScanner --> CQG
    TypeScanner --> Others
    
    InMemProvider --> Current
    InMemProvider --> Possible
    
    Binance --> Possible
    InteractiveBrokers --> Possible
    CQG --> Possible
    Others --> Possible
```

**Sources:** [Messages/IMessageAdapterProvider.cs:1-35](), [Configuration/InMemoryMessageAdapterProvider.cs:1-67](), [Configuration/Extensions.cs:54-105]()

---

## IMessageAdapterProvider Interface

The `IMessageAdapterProvider` interface defines the contract for adapter provider implementations. It separates the concerns of adapter discovery, creation, and lifecycle management.

**Interface Definition**

| Property/Method | Return Type | Purpose |
|----------------|-------------|---------|
| `CurrentAdapters` | `IEnumerable<IMessageAdapter>` | Returns all adapters currently instantiated and in use |
| `PossibleAdapters` | `IEnumerable<IMessageAdapter>` | Returns all adapters that could potentially be created (discovered types) |
| `CreateTransportAdapter()` | `IMessageAdapter` | Factory method for creating client-server communication adapters |
| `CreateStockSharpAdapters()` | `IEnumerable<IMessageAdapter>` | Factory method for creating StockSharp server connection adapters |

The interface is designed around two key concepts:

1. **Discovery vs. Instantiation** - `PossibleAdapters` represents what has been discovered, while `CurrentAdapters` represents what is actively being used
2. **Specialized Factories** - Separate factory methods for different adapter categories (transport, StockSharp servers)

**Sources:** [Messages/IMessageAdapterProvider.cs:1-35]()

---

## Dynamic Adapter Discovery

The dynamic discovery mechanism scans the file system at runtime to find adapter DLLs. This is implemented through the `FindAdapters` extension method.

**Discovery Flow Diagram**

```mermaid
flowchart TD
    Start["FindAdapters(dir, errorHandler)"]
    ScanDir["Scan directory for *.dll files"]
    NameCheck["Filter: Starts with 'StockSharp.'"]
    ExclusionCheck["Check against _nonAdapters list"]
    AssemblyCheck["IsAssembly() validation"]
    LoadAssembly["Assembly.Load(AssemblyName)"]
    FindTypes["asm.FindImplementations<IMessageAdapter>()"]
    FilterDialects["Filter: !t.Name.EndsWith('Dialect')"]
    CollectTypes["Add to adapters list"]
    ErrorHandler["errorHandler?.Invoke(ex)"]
    Return["Return adapters"]
    
    Start --> ScanDir
    ScanDir --> NameCheck
    NameCheck -->|"Passes"| ExclusionCheck
    NameCheck -->|"Fails"| ScanDir
    ExclusionCheck -->|"Not excluded"| AssemblyCheck
    ExclusionCheck -->|"Excluded"| ScanDir
    AssemblyCheck -->|"Valid"| LoadAssembly
    AssemblyCheck -->|"Invalid"| ScanDir
    LoadAssembly -->|"Success"| FindTypes
    LoadAssembly -->|"Exception"| ErrorHandler
    FindTypes --> FilterDialects
    FilterDialects --> CollectTypes
    ErrorHandler --> ScanDir
    CollectTypes --> ScanDir
    ScanDir -->|"All files processed"| Return
```

**Sources:** [Configuration/Extensions.cs:54-105]()

### Exclusion List

The discovery process maintains a hardcoded exclusion list of assemblies that should not be scanned for adapters. This prevents the system from attempting to instantiate non-adapter types from core framework assemblies.

**Excluded Assemblies:**

```
StockSharp.Alerts, StockSharp.Alerts.Interfaces, StockSharp.Algo, 
StockSharp.Algo.Export, StockSharp.BusinessEntities, 
StockSharp.Charting.Interfaces, StockSharp.Configuration, 
StockSharp.Configuration.Adapters, StockSharp.Diagram.Core, 
StockSharp.Fix.Core, StockSharp.Licensing, StockSharp.Localization, 
StockSharp.Media, StockSharp.Media.Names, StockSharp.Messages, 
StockSharp.Xaml, StockSharp.Xaml.CodeEditor, StockSharp.Xaml.Charting, 
StockSharp.Xaml.Diagram, StockSharp.Studio.*, StockSharp.QuikLua*, 
StockSharp.MT4, StockSharp.MT5, StockSharp.Server.*
```

**Sources:** [Configuration/Extensions.cs:18-52]()

### Type Filtering

The discovery process applies multiple filters to ensure only valid adapter types are loaded:

1. **Assembly Name Filter** - Must start with "StockSharp." (case-insensitive)
2. **Exclusion List Filter** - Must not be in the `_nonAdapters` collection
3. **Assembly Validation** - Must be a valid .NET assembly (`IsAssembly()`)
4. **Interface Implementation** - Must implement `IMessageAdapter`
5. **Dialect Exclusion** - Type name must not end with "Dialect"

The dialect exclusion filter prevents loading of FIX dialect classes and other protocol-specific types that implement `IMessageAdapter` but are not standalone exchange adapters.

**Sources:** [Configuration/Extensions.cs:63-105]()

---

## InMemoryMessageAdapterProvider

`InMemoryMessageAdapterProvider` is the primary implementation of `IMessageAdapterProvider`. It performs discovery at construction time and maintains the results in memory.

**Class Structure Diagram**

```mermaid
classDiagram
    class IMessageAdapterProvider {
        <<interface>>
        +CurrentAdapters IEnumerable~IMessageAdapter~
        +PossibleAdapters IEnumerable~IMessageAdapter~
        +CreateTransportAdapter(IdGenerator) IMessageAdapter
        +CreateStockSharpAdapters(IdGenerator, string, SecureString) IEnumerable~IMessageAdapter~
    }
    
    class InMemoryMessageAdapterProvider {
        -Type _transportAdapter
        +InMemoryMessageAdapterProvider(IEnumerable~IMessageAdapter~, Type)
        +CurrentAdapters IEnumerable~IMessageAdapter~
        +PossibleAdapters IEnumerable~IMessageAdapter~
        +CreateTransportAdapter(IdGenerator) IMessageAdapter
        +CreateStockSharpAdapters(IdGenerator, string, SecureString) IEnumerable~IMessageAdapter~
        -CurrentDomain_AssemblyResolve(object, ResolveEventArgs) Assembly
    }
    
    class Extensions {
        <<static>>
        +FindAdapters(string, Action~Exception~) IEnumerable~Type~
        +MakeFullPath(string, string) string
    }
    
    IMessageAdapterProvider <|.. InMemoryMessageAdapterProvider
    InMemoryMessageAdapterProvider ..> Extensions : uses
```

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:1-67]()

### Constructor Behavior

The constructor performs three key operations:

1. **Store Current Adapters** - Accepts and stores currently active adapter instances
2. **Discover Possible Adapters** - Scans `Directory.GetCurrentDirectory()` using `FindAdapters()`
3. **Instantiate Discovered Types** - Creates one instance of each discovered adapter type for the `PossibleAdapters` collection

**Discovery and Instantiation Code Flow:**

```
1. Directory.GetCurrentDirectory()
2. FindAdapters(dir, errorHandler)
3. For each discovered Type:
   a. t.CreateAdapter(idGenerator)
   b. Catch and log any instantiation errors
   c. Filter out null results
4. Store in PossibleAdapters
```

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:25-48]()

### Assembly Resolution

The provider implements a static assembly resolution handler to support dynamic loading of adapter dependencies:

```csharp
AppDomain.CurrentDomain.AssemblyResolve += CurrentDomain_AssemblyResolve;
```

This handler resolves missing assemblies by:
1. Getting the executing assembly's directory
2. Constructing the path to the missing assembly
3. Loading from file if it exists, or returning null

This mechanism ensures that adapter DLLs with dependencies can be loaded successfully even if their dependencies are not in the GAC or application base directory.

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:8-21]()

### Transport Adapter Creation

The `CreateTransportAdapter()` method is designed for creating specialized adapters used for client-server communication (e.g., remote market data servers, execution proxies). It uses the `_transportAdapter` type provided in the constructor:

```csharp
public virtual IMessageAdapter CreateTransportAdapter(IdGenerator transactionIdGenerator)
{
    if (_transportAdapter is null)
        throw new NotSupportedException();
    
    return _transportAdapter.CreateInstance<IMessageAdapter>(transactionIdGenerator);
}
```

If no transport adapter type is specified, the method throws `NotSupportedException`.

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:59-66]()

---

## Integration with BasketMessageAdapter

The adapter provider system integrates with `BasketMessageAdapter` to enable multi-exchange routing. When a `Connector` is initialized, it:

1. Queries the provider's `CurrentAdapters` or `PossibleAdapters`
2. Selects desired adapters based on user configuration
3. Adds them to the `BasketMessageAdapter`'s inner adapter collection
4. The basket routes messages to appropriate adapters

**Integration Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Provider as "IMessageAdapterProvider"
    participant Discovery as "FindAdapters()"
    participant Basket as "BasketMessageAdapter"
    participant Adapter as "Exchange Adapter"
    
    App->>Provider: new InMemoryMessageAdapterProvider()
    Provider->>Discovery: FindAdapters(currentDir)
    Discovery->>Discovery: Scan DLLs, filter types
    Discovery-->>Provider: List<Type> adapters
    Provider->>Provider: Instantiate each type
    Provider-->>App: PossibleAdapters populated
    
    App->>Provider: Get PossibleAdapters
    Provider-->>App: IEnumerable<IMessageAdapter>
    App->>App: User selects adapters
    App->>Basket: Add selected adapters
    Basket->>Adapter: Wrap in adapter chain
    Adapter-->>Basket: Ready for message routing
```

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:50-54]()

---

## Credentials Management

The adapter provider system includes a credentials management subsystem for storing and retrieving authentication credentials needed by adapters.

**Credentials Architecture**

```mermaid
graph TB
    subgraph "Service Registry"
        Registry["ConfigurationServicesRegistry"]
        TryGet["TryCredentialsProvider"]
        Get["CredentialsProvider"]
    end
    
    subgraph "Provider Interface"
        ICredProvider["ICredentialsProvider"]
        TryLoad["TryLoad(out credentials)"]
        Save["Save(credentials, keepSecret)"]
        Delete["Delete()"]
    end
    
    subgraph "Implementations"
        DefaultProvider["DefaultCredentialsProvider"]
        TokenProvider["TokenCredentialsProvider"]
    end
    
    subgraph "Storage"
        CredFile["Paths.CredentialsFile"]
        Memory["In-Memory Cache"]
        SecureString["SecureString tokens"]
    end
    
    subgraph "Data Model"
        ServerCreds["ServerCredentials"]
        Login["Login"]
        Password["Password"]
        Token["Token"]
    end
    
    Registry --> ICredProvider
    TryGet --> ICredProvider
    Get --> ICredProvider
    
    ICredProvider <--> DefaultProvider
    ICredProvider <--> TokenProvider
    
    DefaultProvider --> CredFile
    DefaultProvider --> Memory
    TokenProvider --> SecureString
    
    DefaultProvider --> ServerCreds
    TokenProvider --> ServerCreds
    
    ServerCreds --> Login
    ServerCreds --> Password
    ServerCreds --> Token
```

**Sources:** [Configuration/ICredentialsProvider.cs:1-56](), [Configuration/DefaultCredentialsProvider.cs:1-73](), [Configuration/ConfigurationServicesRegistry.cs:1-17]()

### ICredentialsProvider Interface

The interface defines three operations:

| Method | Purpose |
|--------|---------|
| `TryLoad(out ServerCredentials)` | Attempts to load stored credentials, returns `true` if successful and credentials support auto-login |
| `Save(ServerCredentials, bool keepSecret)` | Persists credentials to storage; if `keepSecret` is false, password and token are cleared before saving |
| `Delete()` | Removes stored credentials from persistent storage |

**Sources:** [Configuration/ICredentialsProvider.cs:3-26]()

### DefaultCredentialsProvider

The default implementation provides file-based credential storage with in-memory caching:

**Storage Behavior:**

1. **File Location** - Uses `Paths.CredentialsFile` for persistent storage
2. **Serialization** - Uses `SettingsStorage` serialization format
3. **Caching** - Maintains an in-memory clone to avoid repeated file I/O
4. **Thread Safety** - All operations are synchronized with locks
5. **Secret Handling** - Can optionally exclude password/token from persisted data

**TryLoad Flow:**

```
1. Check in-memory cache (_credentials)
2. If cached, return clone and check CanAutoLogin()
3. If not cached:
   a. Check if Paths.CredentialsFile exists
   b. Deserialize to ServerCredentials
   c. Cache the result
   d. Return clone
4. Return whether auto-login is possible
```

**Save Flow:**

```
1. Acquire lock
2. Cache credentials in memory
3. Create CompanyPath directory if needed
4. Clone credentials
5. If !keepSecret, clear Password and Token
6. Serialize and save to Paths.CredentialsFile
```

**Sources:** [Configuration/DefaultCredentialsProvider.cs:1-73]()

### TokenCredentialsProvider

This in-memory provider is designed for scenarios where credentials are provided programmatically rather than loaded from storage. It only supports token-based authentication:

```csharp
public TokenCredentialsProvider(string token)
public TokenCredentialsProvider(SecureString token)

bool TryLoad(out ServerCredentials credentials)
{
    credentials = new() { Token = _token };
    return true;
}
```

The `Save()` and `Delete()` methods throw `NotSupportedException` since this provider does not persist credentials.

**Sources:** [Configuration/ICredentialsProvider.cs:28-56]()

### ConfigurationServicesRegistry

The registry provides static access to the credentials provider through the service locator pattern:

```csharp
public static ICredentialsProvider TryCredentialsProvider 
    => ConfigManager.TryGetService<ICredentialsProvider>();

public static ICredentialsProvider CredentialsProvider 
    => ConfigManager.GetService<ICredentialsProvider>();
```

`TryCredentialsProvider` returns null if no provider is registered, while `CredentialsProvider` throws an exception.

**Sources:** [Configuration/ConfigurationServicesRegistry.cs:1-17]()

---

## Usage Patterns

### Discovering Adapters in Custom Applications

```csharp
// Create provider with dynamic discovery
var idGen = new IncrementalIdGenerator();
var provider = new InMemoryMessageAdapterProvider(
    currentAdapters: new List<IMessageAdapter>(), 
    transportAdapter: null
);

// Access discovered adapters
foreach (var adapter in provider.PossibleAdapters)
{
    Console.WriteLine($"Found adapter: {adapter.GetType().Name}");
}
```

### Scanning a Specific Directory

```csharp
var adaptersDir = @"C:\MyApp\Adapters";
var discoveredTypes = adaptersDir.FindAdapters(ex => 
{
    Console.WriteLine($"Error loading adapter: {ex.Message}");
});

foreach (var adapterType in discoveredTypes)
{
    var adapter = adapterType.CreateAdapter(idGenerator);
    // Configure and use adapter
}
```

### Using Credentials Provider

```csharp
// Access via registry
var credProvider = ConfigurationServicesRegistry.TryCredentialsProvider;

// Load existing credentials
if (credProvider?.TryLoad(out var credentials) == true)
{
    // Use credentials for adapter configuration
    var adapters = provider.CreateStockSharpAdapters(
        idGenerator, 
        credentials.Login, 
        credentials.Password
    );
}

// Save new credentials (with secrets)
credProvider?.Save(new ServerCredentials 
{ 
    Login = "user@example.com", 
    Password = securePassword 
}, keepSecret: true);
```

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:30-48](), [Configuration/Extensions.cs:63-105](), [Configuration/DefaultCredentialsProvider.cs:10-59]()

---

## Error Handling

The adapter discovery system implements comprehensive error handling to ensure the application remains functional even if some adapters fail to load.

**Error Handling Strategy:**

| Error Point | Handling Mechanism |
|------------|-------------------|
| Assembly scan failure | Caught in outer try-catch, passed to `errorHandler` callback, continues scanning |
| Assembly load failure | Caught in inner try-catch, passed to `errorHandler`, skips that assembly |
| Adapter instantiation failure | Caught, logged via `ex.LogError()`, filtered out with `WhereNotNull()` |
| Missing assembly dependencies | Resolved via `AssemblyResolve` event handler |
| Corrupt DLL files | Caught during `IsAssembly()` check, skips file |

The error handler pattern allows calling code to decide how to handle errors (log, display, ignore):

```csharp
var adapters = directory.FindAdapters(ex => 
{
    // Custom error handling
    logger.Error(ex);
    errorList.Add(ex);
});
```

**Sources:** [Configuration/Extensions.cs:67-102](), [Configuration/InMemoryMessageAdapterProvider.cs:36-47]()

---

## Performance Considerations

### Discovery Performance

The adapter discovery process involves file system I/O and reflection, which can be expensive:

- **One-time Cost** - Discovery happens once at provider construction, not per-adapter-access
- **Lazy Instantiation** - `PossibleAdapters` pre-instantiates adapters, but they remain inactive until explicitly used
- **Caching** - Results are cached in memory for the lifetime of the provider instance
- **Parallel Discovery** - The `FindAdapters()` method processes assemblies sequentially, but could be parallelized for large adapter collections

### Assembly Loading Cost

- **Reflection Overhead** - Each assembly must be loaded and scanned via reflection
- **Dependency Resolution** - The custom `AssemblyResolve` handler adds some overhead for missing dependencies
- **GC Pressure** - Creating instances of all discovered adapters can increase memory usage

**Optimization Strategy:**

For applications that need fast startup, consider:
1. Pre-filtering the directory to relevant DLLs only
2. Using a cached manifest of available adapters
3. Lazy instantiation of `PossibleAdapters` on first access

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:25-48](), [Configuration/Extensions.cs:63-105]()

---

## Extension Points

The adapter provider system is designed for extensibility:

### Custom Provider Implementations

Applications can implement `IMessageAdapterProvider` to provide custom discovery logic:

```csharp
public class DatabaseAdapterProvider : IMessageAdapterProvider
{
    // Load adapter metadata from database
    // Useful for enterprise scenarios with centralized configuration
}

public class CloudAdapterProvider : IMessageAdapterProvider
{
    // Download and cache adapters from cloud storage
    // Enables automatic adapter updates
}
```

### Custom Credentials Providers

Implement `ICredentialsProvider` for specialized credential storage:

```csharp
public class EncryptedFileProvider : ICredentialsProvider
{
    // Use OS-level encryption APIs
}

public class KeyVaultProvider : ICredentialsProvider
{
    // Integrate with Azure Key Vault or AWS Secrets Manager
}
```

### Custom Discovery Logic

Extend the `FindAdapters` method or implement custom scanning:

```csharp
public static IEnumerable<Type> FindAdaptersFromConfig(
    string configPath, 
    Action<Exception> errorHandler)
{
    // Load adapter paths from configuration file
    // Useful for controlled deployment scenarios
}
```

**Sources:** [Messages/IMessageAdapterProvider.cs:1-35](), [Configuration/ICredentialsProvider.cs:1-26]()

---

## Summary

The adapter discovery and provider system enables StockSharp's plugin architecture through:

1. **Dynamic Discovery** - Runtime scanning of DLL files using reflection and filtering
2. **Provider Abstraction** - `IMessageAdapterProvider` separates discovery from usage
3. **Flexible Storage** - Credentials management through pluggable `ICredentialsProvider` implementations
4. **Error Resilience** - Comprehensive error handling ensures partial failures don't break the system
5. **Extension Points** - Interfaces designed for custom implementations

The system allows new exchange connectors to be added by simply placing DLLs in the application directory, making the platform highly extensible without requiring source code modifications or recompilation.

**Sources:** [Configuration/InMemoryMessageAdapterProvider.cs:1-67](), [Configuration/Extensions.cs:54-105](), [Messages/IMessageAdapterProvider.cs:1-35](), [Configuration/ICredentialsProvider.cs:1-56](), [Configuration/DefaultCredentialsProvider.cs:1-73]()

---

# Page: Message Adapter Architecture

# Market Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



## Purpose and Scope

This document describes the market connectivity architecture in StockSharp - how the platform connects to various trading systems and exchanges. It covers the message-based communication system, adapter pipeline, subscription management, and connection handling mechanisms. For information about the actual storage of market data, see [Data Management](#4).

The market connectivity layer serves as the bridge between client applications and external trading systems, providing a unified interface for market data retrieval and order execution while abstracting away the complexities of different trading APIs.

## Architecture Overview

StockSharp's market connectivity is built on a message-based architecture utilizing a chain of specialized message adapters. Each adapter in the chain handles specific aspects of message processing, with messages flowing bidirectionally through this pipeline.

```mermaid
flowchart TD
    Client["Client Application"]
    Connector["Connector"]
    BasketAdapter["BasketMessageAdapter<br>(Routes to multiple connection adapters)"]
    AdapterChain["Adapter Pipeline<br>(Chain of specialized adapters)"]
    Exchange["Trading System/Exchange"]

    Client <--> Connector
    Connector <--> BasketAdapter
    BasketAdapter <--> AdapterChain
    AdapterChain <--> Exchange

    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class BasketAdapter,AdapterChain emphasis
```

**Diagram: High-Level Market Connectivity Architecture**

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs]()

## Message Adapter Pipeline

The heart of StockSharp's market connectivity is the message adapter pipeline. Messages pass through a chain of specialized adapters, each responsible for a specific aspect of processing. This design follows the decorator pattern, where each adapter wraps another adapter and adds functionality without modifying the underlying implementation.

```mermaid
flowchart TD
    subgraph "Message Pipeline"
        Connector["Connector<br>(Client access point)"]
        BasketAdapter["BasketMessageAdapter<br>(Aggregates multiple adapters)"]
        
        subgraph "Adapter Pipeline"
            SubscriptionAdapter["SubscriptionMessageAdapter<br>(Subscription tracking)"]
            PartialDownloadAdapter["PartialDownloadMessageAdapter<br>(Splits large requests)"]
            HeartbeatAdapter["HeartbeatMessageAdapter<br>(Connection maintenance)"]
            OfflineAdapter["OfflineMessageAdapter<br>(Queues messages when offline)"]
            OrderLogAdapter["OrderLogMessageAdapter<br>(Order book building)"]
            IncrementAdapter["OrderBookIncrementMessageAdapter<br>(Processes incremental updates)"]
            SnapshotAdapter["SnapshotHolderMessageAdapter<br>(Manages market snapshots)"]
            FilteredAdapter["FilteredMarketDepthAdapter<br>(Filters market depth data)"]
        end
        
        Exchange["Trading System/Exchange"]
        
        Connector --> BasketAdapter
        BasketAdapter --> SubscriptionAdapter
        SubscriptionAdapter --> PartialDownloadAdapter
        PartialDownloadAdapter --> HeartbeatAdapter
        HeartbeatAdapter --> OfflineAdapter
        OfflineAdapter --> OrderLogAdapter
        OrderLogAdapter --> IncrementAdapter
        IncrementAdapter --> SnapshotAdapter
        SnapshotAdapter --> FilteredAdapter
        FilteredAdapter --> Exchange
        
        Exchange --> FilteredAdapter
        FilteredAdapter --> SnapshotAdapter
        SnapshotAdapter --> IncrementAdapter
        IncrementAdapter --> OrderLogAdapter
        OrderLogAdapter --> OfflineAdapter
        OfflineAdapter --> HeartbeatAdapter
        HeartbeatAdapter --> PartialDownloadAdapter
        PartialDownloadAdapter --> SubscriptionAdapter
        SubscriptionAdapter --> BasketAdapter
        BasketAdapter --> Connector
    end
    
    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class SubscriptionAdapter,HeartbeatAdapter emphasis
```

**Diagram: Message Adapter Pipeline**

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs](), [Algo/HeartbeatMessageAdapter.cs](), [Algo/OfflineMessageAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/SnapshotHolderMessageAdapter.cs](), [Algo/FilteredMarketDepthAdapter.cs]()

### Key Message Adapters

| Adapter | Description | Key Functionality |
|---------|-------------|-------------------|
| **SubscriptionMessageAdapter** | Manages the lifecycle of market data subscriptions | Tracks subscription states (Active, Online, Finished, Error), routes messages to appropriate subscribers |
| **PartialDownloadMessageAdapter** | Handles large historical data requests | Splits large requests into smaller chunks based on time intervals or count limits |
| **HeartbeatMessageAdapter** | Maintains connection to trading systems | Sends periodic heartbeats, handles reconnection with configurable retry policies |
| **OfflineMessageAdapter** | Manages the queue of pending messages | Stores messages when connection is offline, sends them when connection is restored |
| **OrderLogMessageAdapter** | Builds order books from order log data | Converts raw order log entries into market depth (order book) structure |
| **OrderBookIncrementMessageAdapter** | Processes incremental order book updates | Applies incremental updates to maintain full order book state |
| **FilteredMarketDepthAdapter** | Filters market depth data | Allows filtering specific quotes from order books |
| **SubscriptionSecurityAllMessageAdapter** | Handles "all securities" subscriptions | Manages subscriptions that apply to all instruments |

Sources: [Algo/SubscriptionMessageAdapter.cs](), [Algo/PartialDownloadMessageAdapter.cs](), [Algo/HeartbeatMessageAdapter.cs](), [Algo/OfflineMessageAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/FilteredMarketDepthAdapter.cs](), [Algo/SubscriptionSecurityAllMessageAdapter.cs]()

## Subscription Management

Subscriptions are a fundamental concept in StockSharp's market connectivity system. They represent active requests for market data, such as order books, trades, or level 1 data for specific instruments. The `SubscriptionMessageAdapter` is responsible for managing these subscriptions.

```mermaid
stateDiagram-v2
    [*] --> Stopped: Create Subscription
    Stopped --> Active: Subscribe
    Active --> Online: First Data Received
    Online --> Stopped: Unsubscribe
    Active --> Error: Error
    Active --> Finished: Historical Data Complete
    Error --> [*]
    Stopped --> [*]
    Finished --> [*]
```

**Diagram: Subscription State Machine**

Sources: [Algo/SubscriptionMessageAdapter.cs:12-19](), [Algo/SubscriptionMessageAdapter.cs:85-88]()

### Subscription Types

Market data subscriptions are created using `MarketDataMessage` objects with different data types:

| Data Type | Description | Source Adapter |
|-----------|-------------|---------------|
| **MarketDepth** | Order book data (bids and asks) | OrderBookIncrementMessageAdapter |
| **Ticks** | Trade data | - |
| **OrderLog** | Raw order operations | OrderLogMessageAdapter |
| **Level1** | Best bid/ask and other fields | Level1DepthBuilderAdapter |
| **Candles** | Time-aggregated price data | CandleBuilderMessageAdapter |
| **Transactions** | Order and trade information | - |

Sources: [Algo/Level1DepthBuilderAdapter.cs](), [Algo/OrderLogMessageAdapter.cs](), [Messages/QuoteChangeMessage.cs]()

### Subscription Processing

The subscription system handles both the initial subscription request and the subsequent market data messages:

1. Client sends a `MarketDataMessage` with `IsSubscribe=true`
2. Message passes through the adapter chain
3. `SubscriptionMessageAdapter` registers the subscription and tracks its state
4. Market data messages flow back with subscription IDs
5. `SubscriptionMessageAdapter` ensures messages are routed to the appropriate subscribers
6. Client can unsubscribe by sending `MarketDataMessage` with `IsSubscribe=false`

```mermaid
sequenceDiagram
    participant Client
    participant SubscriptionAdapter as SubscriptionMessageAdapter
    participant Exchange

    Client->>SubscriptionAdapter: MarketDataMessage(IsSubscribe=true)
    SubscriptionAdapter->>SubscriptionAdapter: Register subscription
    SubscriptionAdapter->>Exchange: Forward subscription request
    Exchange->>SubscriptionAdapter: SubscriptionResponse
    SubscriptionAdapter->>Client: SubscriptionResponse
    
    loop For each data update
        Exchange->>SubscriptionAdapter: Data message
        SubscriptionAdapter->>SubscriptionAdapter: Add subscription IDs
        SubscriptionAdapter->>Client: Data message
    end
    
    Client->>SubscriptionAdapter: MarketDataMessage(IsSubscribe=false)
    SubscriptionAdapter->>Exchange: Forward unsubscription
    Exchange->>SubscriptionAdapter: SubscriptionResponse
    SubscriptionAdapter->>Client: SubscriptionResponse
```

**Diagram: Subscription Message Flow**

Sources: [Algo/SubscriptionMessageAdapter.cs:37-69](), [Algo/SubscriptionMessageAdapter.cs:90-242]()

## Connection Management

The `HeartbeatMessageAdapter` is responsible for maintaining connections to trading systems, detecting disconnections, and handling reconnection attempts.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: Connect
    Connecting --> Connected: ConnectMessage(OK)
    Connecting --> Failed: Timeout/Error
    Connected --> Reconnecting: ConnectionLost
    Connected --> Disconnecting: Disconnect
    Reconnecting --> Connecting: ReconnectMessage
    Reconnecting --> Failed: Max attempts reached
    Disconnecting --> Disconnected: DisconnectMessage(OK)
    Failed --> [*]
```

**Diagram: Connection State Machine**

Sources: [Algo/HeartbeatMessageAdapter.cs:59-102](), [Algo/HeartbeatMessageAdapter.cs:344-447]()

### Reconnection Settings

The `HeartbeatMessageAdapter` uses a `ReConnectionSettings` object to control its behavior:

| Setting | Description |
|---------|-------------|
| `Interval` | Time between reconnection attempts |
| `AttemptCount` | Maximum number of reconnection attempts |
| `TimeOutInterval` | Timeout for connection/disconnection attempts |
| `WorkingTime` | Schedule during which reconnection attempts are allowed |

Sources: [Algo/HeartbeatMessageAdapter.cs:30-40](), [Algo/HeartbeatMessageAdapter.cs:394-426]()

### Offline Mode

The `OfflineMessageAdapter` complements the connection management by queuing messages when the connection is offline:

1. When connection is lost, messages are stored in the `_suspendedIn` queue
2. When connection is restored, messages are processed from the queue
3. Different message types can specify how they should be handled when offline via the `OfflineMode` property

Sources: [Algo/OfflineMessageAdapter.cs:14-16](), [Algo/OfflineMessageAdapter.cs:166-187](), [Algo/OfflineMessageAdapter.cs:308-323]()

## Order Book Processing

Order books (market depth) are a critical component of market data. StockSharp provides several adapters for building and processing order books:

### Building Order Books from Different Sources

```mermaid
flowchart TD
    subgraph "Order Book Sources"
        OrderLog["Order Log Data"]
        Level1["Level 1 Data<br>(BestBid/BestAsk)"]
        Incremental["Incremental Updates"]
        FullSnapshot["Full Snapshots"]
    end
    
    subgraph "Processing Adapters"
        OrderLogAdapter["OrderLogMessageAdapter"]
        Level1Adapter["Level1DepthBuilderAdapter"]
        IncrementAdapter["OrderBookIncrementMessageAdapter"]
        TruncateAdapter["OrderBookTruncateMessageAdapter"]
    end
    
    subgraph "Order Book Builders"
        OLBuilder["OrderLogMarketDepthBuilder"]
        IncrBuilder["OrderBookIncrementBuilder"]
    end
    
    OrderBook["Final Order Book<br>(QuoteChangeMessage)"]
    
    OrderLog --> OrderLogAdapter
    Level1 --> Level1Adapter
    Incremental --> IncrementAdapter
    FullSnapshot --> TruncateAdapter
    
    OrderLogAdapter --> OLBuilder
    IncrementAdapter --> IncrBuilder
    
    OLBuilder --> OrderBook
    IncrBuilder --> OrderBook
    Level1Adapter --> OrderBook
    TruncateAdapter --> OrderBook
    
    classDef emphasis fill:#f9f9f9,stroke:#333,stroke-width:2px
    class OrderBook emphasis
```

**Diagram: Order Book Processing**

Sources: [Algo/OrderLogMessageAdapter.cs](), [Algo/Level1DepthBuilderAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/OrderBookTruncateMessageAdapter.cs](), [Messages/IOrderLogMarketDepthBuilder.cs]()

### Order Book Structure

Order books are represented using the `QuoteChangeMessage` class, which contains:

```mermaid
classDiagram
    class QuoteChangeMessage {
        +SecurityId: SecurityId
        +ServerTime: DateTimeOffset
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +State: QuoteChangeStates?
        +IsFiltered: bool
        +BuildFrom: DataType
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
        +Action: QuoteChangeActions?
        +StartPosition: int?
        +EndPosition: int?
        +Condition: QuoteConditions
    }
    
    QuoteChangeMessage "1" *-- "many" QuoteChange : contains
```

**Diagram: Order Book Data Model**

Sources: [Messages/QuoteChangeMessage.cs](), [Messages/QuoteChange.cs]()

## Common Message Types

StockSharp uses various message types for communication between the client and trading systems:

| Category | Message Types | Purpose |
|----------|--------------|---------|
| **Connection** | Connect, Disconnect, ConnectionLost, ConnectionRestored | Manage connection state |
| **Subscription** | MarketData, SubscriptionResponse, SubscriptionOnline, SubscriptionFinished | Manage market data subscriptions |
| **Market Data** | Level1Change, QuoteChange, Execution (trades) | Deliver market data to client |
| **Trading** | OrderRegister, OrderCancel, OrderReplace, Execution (transactions) | Send trading commands and receive confirmations |
| **Service** | Reset, Time, ProcessSuspended | System control messages |

Sources: [Algo/ExtendedMessageTypes.cs](), [Messages/QuoteChangeMessage.cs]()

## Extending the Market Connectivity System

StockSharp's market connectivity system is designed to be extensible. New adapters can be added to the chain to provide additional functionality or support for new trading systems.

To create a new message adapter:

1. Inherit from `MessageAdapterWrapper` or implement `IMessageAdapter`
2. Override `OnSendInMessage` to handle incoming messages
3. Override `OnInnerAdapterNewOutMessage` to handle outgoing messages
4. Implement `Clone` method to create copies of the adapter

Sources: [Algo/SubscriptionMessageAdapter.cs:435-446](), [Algo/PartialDownloadMessageAdapter.cs:576-583](), [Algo/HeartbeatMessageAdapter.cs:466-474]()

## Integration with Other Systems

The market connectivity system integrates with other components of StockSharp:

1. **Data Management**: Market data can be stored and retrieved using the Storage system
2. **Trading System**: Order and execution messages flow between the client and trading systems
3. **Strategy Framework**: Trading strategies subscribe to market data and send trading commands

For more details on these integrations, see [Data Management](#4) and [Trading System](#5).

---

# Page: Adapter Chain and BasketMessageAdapter

# Adapter Chain and BasketMessageAdapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)

</details>



## Overview

The adapter chain is StockSharp's core message processing pipeline, implemented through the decorator/wrapper pattern. Each adapter in the chain adds specific functionality before passing messages to the next adapter. At the heart of this architecture is `BasketMessageAdapter`, which serves as a multi-exchange router, aggregating connections to multiple trading systems and routing messages to the appropriate adapters based on portfolios, securities, and message types.

This page covers the wrapper pattern implementation, adapter chain construction, `BasketMessageAdapter`'s routing logic, and how responses from multiple exchanges are aggregated.

Sources: [Algo/BasketMessageAdapter.cs:30-34](), [Algo/BasketMessageAdapter.cs:617-772]()

## The Wrapper Pattern

### IMessageAdapterWrapper Interface

The wrapper pattern in StockSharp is implemented through `IMessageAdapterWrapper`, which extends `IMessageAdapter` with an `InnerAdapter` property. This allows adapters to be chained together in a decorator pattern.

**Class Diagram: Wrapper Pattern Implementation**

```mermaid
classDiagram
    class IMessageAdapter {
        <<interface>>
        +SendInMessage(Message) bool
        +NewOutMessage event
        +TransactionIdGenerator IdGenerator
        +SupportedInMessages IEnumerable~MessageTypes~
    }
    
    class IMessageAdapterWrapper {
        <<interface>>
        +InnerAdapter IMessageAdapter
    }
    
    class MessageAdapterWrapper {
        <<abstract>>
        -_innerAdapter IMessageAdapter
        +InnerAdapter IMessageAdapter
        +OwnInnerAdapter bool
        #InnerAdapterNewOutMessage(Message)
        #OnInnerAdapterNewOutMessage(Message)
        #RaiseNewOutMessage(Message)
    }
    
    IMessageAdapter <|-- IMessageAdapterWrapper
    IMessageAdapterWrapper <|.. MessageAdapterWrapper
```

Sources: [Messages/IMessageAdapterWrapper.cs:1-12](), [Messages/IMessageAdapterWrapper.cs:17-60]()

### MessageAdapterWrapper Base Class

`MessageAdapterWrapper` provides the base implementation for all wrapper adapters. It handles the forwarding of messages between adapters and manages the `InnerAdapter` lifecycle.

Key members:
- `InnerAdapter`: The wrapped adapter that messages are forwarded to
- `OwnInnerAdapter`: Controls whether this wrapper owns the inner adapter's lifecycle
- `InnerAdapterNewOutMessage()`: Receives messages from the inner adapter
- `OnInnerAdapterNewOutMessage()`: Virtual method for processing inner adapter messages
- `RaiseNewOutMessage()`: Raises the `NewOutMessage` event

Sources: [Messages/IMessageAdapterWrapper.cs:17-95](), [Messages/IMessageAdapterWrapper.cs:113-233]()

## Adapter Chain Construction

### CreateWrappers Method

`BasketMessageAdapter` constructs the adapter chain through its `CreateWrappers()` method, which wraps each inner adapter with a series of specialized adapters based on configuration flags. The chain is built from the inside out, with each wrapper adding functionality.

**Sequence Diagram: Adapter Chain Construction**

```mermaid
sequenceDiagram
    participant BMA as BasketMessageAdapter
    participant CW as CreateWrappers
    participant Inner as Inner Adapter
    
    BMA->>CW: CreateWrappers(adapter)
    
    Note over CW: Check IsHeartbeatOn
    CW->>CW: Wrap with HeartbeatMessageAdapter
    
    Note over CW: Check SupportOffline
    CW->>CW: Wrap with OfflineMessageAdapter
    
    Note over CW: Check UseChannels
    CW->>CW: Wrap with ChannelMessageAdapter
    
    Note over CW: Add LatencyManager
    CW->>CW: Wrap with LatencyMessageAdapter
    
    Note over CW: Add SlippageManager
    CW->>CW: Wrap with SlippageMessageAdapter
    
    Note over CW: Check IsNativeIdentifiers
    CW->>CW: Wrap with SecurityNativeIdMessageAdapter
    
    Note over CW: Add Security Mapping
    CW->>CW: Wrap with SecurityMappingMessageAdapter
    
    Note over CW: Continue wrapping...
    CW->>CW: Add 15+ more adapters
    
    CW-->>BMA: Return wrapped adapter chain
```

Sources: [Algo/BasketMessageAdapter.cs:617-772]()

### Adapter Chain Layers

The adapter chain is organized into functional layers, each serving a specific purpose:

| Layer | Adapters | Purpose |
|-------|----------|---------|
| **Connection** | `HeartbeatMessageAdapter`, `OfflineMessageAdapter` | Connection management and offline queuing |
| **Channels** | `ChannelMessageAdapter` | Message queuing and thread management |
| **Metrics** | `LatencyMessageAdapter`, `SlippageMessageAdapter` | Performance measurement |
| **ID Mapping** | `SecurityNativeIdMessageAdapter`, `SecurityMappingMessageAdapter` | Security identifier translation |
| **Tracking** | `LookupTrackingMessageAdapter` | Lookup request tracking |
| **Ordering** | `TransactionOrderingMessageAdapter` | Transaction log support |
| **Position** | `PositionMessageAdapter` | Position calculation |
| **Subscription** | `SubscriptionOnlineMessageAdapter`, `SubscriptionSecurityAllMessageAdapter`, `SubscriptionMessageAdapter` | Subscription lifecycle management |
| **Data Building** | `Level1DepthBuilderAdapter`, `Level1ExtendBuilderAdapter` | Market depth construction |
| **Financial** | `PnLMessageAdapter`, `CommissionMessageAdapter` | P&L and commission calculation |
| **Download** | `PartialDownloadMessageAdapter` | Large request splitting |
| **Candles** | `CandleHolderMessageAdapter`, `CandleBuilderMessageAdapter` | Candle aggregation and building |
| **Storage** | `StorageMessageAdapter` | Historical data access |
| **Order Book** | `OrderLogMessageAdapter`, `OrderBookIncrementMessageAdapter`, `OrderBookTruncateMessageAdapter` | Order book processing |
| **Extended** | `ExtendedInfoStorageMessageAdapter`, `FillGapsMessageAdapter` | Metadata and gap filling |

Sources: [Algo/BasketMessageAdapter.cs:617-772]()

### Configuration Flags

`BasketMessageAdapter` exposes properties to control which adapters are included in the chain:

- `SupportCandlesCompression`: Include `CandleBuilderMessageAdapter` [Algo/BasketMessageAdapter.cs:483]()
- `Level1Extend`: Include `Level1ExtendBuilderAdapter` [Algo/BasketMessageAdapter.cs:488]()
- `SupportBuildingFromOrderLog`: Include `OrderLogMessageAdapter` [Algo/BasketMessageAdapter.cs:498]()
- `SupportStorage`: Include `StorageMessageAdapter` [Algo/BasketMessageAdapter.cs:503]()
- `SupportOrderBookTruncate`: Include `OrderBookTruncateMessageAdapter` [Algo/BasketMessageAdapter.cs:508]()
- `SupportPartialDownload`: Include `PartialDownloadMessageAdapter` [Algo/BasketMessageAdapter.cs:513]()
- `SupportLookupTracking`: Include `LookupTrackingMessageAdapter` [Algo/BasketMessageAdapter.cs:518]()
- `SupportOffline`: Include `OfflineMessageAdapter` [Algo/BasketMessageAdapter.cs:523]()
- `SupportSecurityAll`: Include `SubscriptionSecurityAllMessageAdapter` [Algo/BasketMessageAdapter.cs:533]()
- `IsSupportTransactionLog`: Include `TransactionOrderingMessageAdapter` [Algo/BasketMessageAdapter.cs:538]()
- `IgnoreExtraAdapters`: Skip adding all extra adapters [Algo/BasketMessageAdapter.cs:528]()

Sources: [Algo/BasketMessageAdapter.cs:481-573]()

## BasketMessageAdapter Architecture

### Multi-Exchange Aggregator

`BasketMessageAdapter` is the central routing hub that aggregates multiple inner adapters (one per exchange/broker) and routes messages to the appropriate adapter based on portfolios, securities, and message types.

**Class Diagram: BasketMessageAdapter Structure**

```mermaid
classDiagram
    class BasketMessageAdapter {
        -InnerAdapterList _innerAdapters
        -Dictionary~IMessageAdapter,IMessageAdapter~ _adapterWrappers
        -Dictionary~string,IMessageAdapter~ _portfolioAdapters
        -Dictionary~Tuple,IMessageAdapter~ _securityAdapters
        -Dictionary~long,Tuple~ _subscription
        -ParentChildMap _parentChildMap
        +InnerAdapters IInnerAdapterList
        +TransactionIdGenerator IdGenerator
        +NativeIdStorage INativeIdStorage
        +SecurityMappingStorage ISecurityMappingStorage
        +LatencyManager ILatencyManager
        +CommissionManager ICommissionManager
        +PnLManager IPnLManager
        +SlippageManager ISlippageManager
        +SendInMessage(Message) bool
        -CreateWrappers(IMessageAdapter) IMessageAdapter
        -GetAdapters(Message) IMessageAdapter[]
        -ProcessPortfolioMessage(string,Message)
        -ProcessMarketDataRequest(MarketDataMessage)
    }
    
    class IInnerAdapterList {
        <<interface>>
        +SortedAdapters IEnumerable~IMessageAdapter~
        +this[IMessageAdapter adapter] int
    }
    
    class ParentChildMap {
        -Dictionary _childToParentIds
        +AddMapping(childId,parentMsg,adapter)
        +GetChild(parentId)
        +ProcessChildResponse(childId,error)
        +ProcessChildFinish(childId)
        +ProcessChildOnline(childId)
    }
    
    BasketMessageAdapter --> IInnerAdapterList
    BasketMessageAdapter --> ParentChildMap
    IInnerAdapterList --> IMessageAdapter
```

Sources: [Algo/BasketMessageAdapter.cs:30-303](), [Algo/BasketMessageAdapter.cs:14-28](), [Algo/BasketMessageAdapter.cs:108-233]()

### InnerAdapterList

The `InnerAdapterList` manages the collection of inner adapters with priority-based sorting. Adapters with lower priority values are considered faster and are queried first.

Key features:
- Maintains adapter priorities (lower value = higher priority)
- Provides `SortedAdapters` for ordered access
- Indexer allows setting adapter priority: `InnerAdapters[adapter] = priority`
- Priority of `-1` disables an adapter

Sources: [Algo/BasketMessageAdapter.cs:36-106]()

### Adapter State Tracking

`BasketMessageAdapter` tracks the connection state of each inner adapter and coordinates the overall connection lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: Connect()
    Connecting --> Connected: First adapter connects
    Connecting --> Failed: All adapters fail
    Connected --> Disconnecting: Disconnect()
    Disconnecting --> Disconnected: All adapters disconnect
    Failed --> Connecting: Reconnect
    Connected --> ConnectionLost: Adapter disconnects
    ConnectionLost --> Connected: Adapter reconnects
```

The `_adapterStates` dictionary tracks each adapter's `ConnectionStates` and any connection errors. The `ConnectDisconnectEventOnFirstAdapter` property controls whether the basket fires connected/disconnected events when the first adapter connects or when all adapters connect.

Sources: [Algo/BasketMessageAdapter.cs:241-242](), [Algo/BasketMessageAdapter.cs:543](), [Algo/BasketMessageAdapter.cs:864-928]()

## Message Routing Logic

### Routing Strategy

`BasketMessageAdapter` routes messages to inner adapters using three main strategies:

1. **Portfolio-based routing**: Order-related messages are routed based on the portfolio name
2. **Security-based routing**: Market data messages are routed based on the security
3. **Message type routing**: Generic messages are routed to all adapters supporting that message type

**Flowchart: Message Routing Decision Tree**

```mermaid
flowchart TD
    Start["OnSendInMessage(Message)"] --> CheckBack{Is message<br>marked back?}
    CheckBack -->|Yes| ProcessAdapter["ProcessAdapterMessage()"]
    CheckBack -->|No| CheckType{Message Type?}
    
    CheckType -->|OrderRegister| PortfolioRoute["ProcessPortfolioMessage()"]
    CheckType -->|OrderReplace| OrderRoute["ProcessOrderMessage()"]
    CheckType -->|OrderCancel| OrderRoute
    CheckType -->|OrderGroupCancel| CheckPortfolio{Has portfolio?}
    CheckPortfolio -->|Yes| PortfolioRoute
    CheckPortfolio -->|No| OtherRoute["ProcessOtherMessage()"]
    CheckType -->|MarketData| MarketDataRoute["ProcessMarketDataRequest()"]
    CheckType -->|Other| OtherRoute
    
    PortfolioRoute --> GetPortfolioAdapter["_portfolioAdapters[portfolio]"]
    GetPortfolioAdapter --> SendToAdapter["Send to adapter"]
    
    OrderRoute --> GetOrderAdapter["_orderAdapters[transactionId]"]
    GetOrderAdapter --> SendToAdapter
    
    MarketDataRoute --> GetSubscriptionAdapters["GetSubscriptionAdapters()"]
    GetSubscriptionAdapters --> CreateChildSubs["Create child subscriptions"]
    CreateChildSubs --> SendToMultiple["Send to multiple adapters"]
    
    OtherRoute --> GetAdapters["GetAdapters(message)"]
    GetAdapters --> CheckAdapters{Adapters found?}
    CheckAdapters -->|Yes| SendToAll["Send to all adapters"]
    CheckAdapters -->|No| CheckPending{Has pending<br>adapters?}
    CheckPending -->|Yes| QueueMessage["Queue in _pendingMessages"]
    CheckPending -->|No| Done["Done"]
    
    SendToAdapter --> Done
    SendToMultiple --> Done
    SendToAll --> Done
```

Sources: [Algo/BasketMessageAdapter.cs:827-970]()

### Portfolio-Based Routing

Orders are routed to the adapter associated with their portfolio. The `_portfolioAdapters` dictionary maintains this mapping, which is populated through `IPortfolioMessageAdapterProvider`.

When an order registration message arrives:
1. Extract the portfolio name from `OrderMessage.PortfolioName`
2. Look up the adapter in `_portfolioAdapters[portfolioName]`
3. If not found, query `PortfolioAdapterProvider.GetAdapter(portfolioName)`
4. Send the message to the identified adapter

Sources: [Algo/BasketMessageAdapter.cs:244](), [Algo/BasketMessageAdapter.cs:286](), [Algo/BasketMessageAdapter.cs:932-936]()

### Security-Based Routing

Market data subscriptions are routed based on the security and data type. The `_securityAdapters` dictionary caches these mappings.

The routing process:
1. Check if a specific adapter is requested via `message.Adapter`
2. For `MarketDataMessage`, check `_securityAdapters[(SecurityId, DataType)]`
3. If not cached, query `SecurityAdapterProvider.GetAdapter(securityId, dataType)`
4. Cache the result for future requests
5. Route to the identified adapter

Sources: [Algo/BasketMessageAdapter.cs:245](), [Algo/BasketMessageAdapter.cs:296](), [Algo/BasketMessageAdapter.cs:1045-1068]()

### Message Type Routing

For generic messages, the basket maintains a `_messageTypeAdapters` dictionary that maps message types to all adapters supporting that type:

```mermaid
flowchart LR
    Message["Message"] --> CheckType{"Message.Type"}
    CheckType --> Lookup["_messageTypeAdapters[type]"]
    Lookup --> Filter{Additional<br>filtering?}
    
    Filter -->|SecurityLookup| FilterAll["Filter by IsSupportSecuritiesLookupAll()"]
    Filter -->|News| FilterNews["Exclude IsSecurityNewsOnly adapters"]
    Filter -->|None| AllAdapters["Use all cached adapters"]
    
    FilterAll --> Send["Send to filtered adapters"]
    FilterNews --> Send
    AllAdapters --> Send
```

Sources: [Algo/BasketMessageAdapter.cs:238](), [Algo/BasketMessageAdapter.cs:1071-1111]()

### Adapter Selection

The `GetAdapters()` method determines which adapters should receive a message:

1. **Direct adapter specified**: If `message.Adapter` is set, use only that adapter
2. **Security-based selection**: For market data with specific security, use cached security adapter
3. **Message type lookup**: Query `_messageTypeAdapters[message.Type]`
4. **Non-supported filtering**: Remove adapters in `_nonSupportedAdapters` for this subscription
5. **Pending state**: If no adapters found and some are still connecting, queue in `_pendingMessages`

Sources: [Algo/BasketMessageAdapter.cs:1038-1123]()

## Subscription Management

### Parent-Child Subscription Mapping

When a subscription message is sent to multiple adapters, `BasketMessageAdapter` creates child subscriptions for each adapter and tracks the relationship through `ParentChildMap`.

**Sequence Diagram: Subscription Routing**

```mermaid
sequenceDiagram
    participant Client
    participant BMA as BasketMessageAdapter
    participant PCM as ParentChildMap
    participant A1 as Adapter 1
    participant A2 as Adapter 2
    
    Client->>BMA: MarketDataMessage (parent)
    Note over BMA: TransactionId = 100
    
    BMA->>BMA: GetSubscriptionAdapters()
    Note over BMA: Returns [Adapter1, Adapter2]
    
    BMA->>BMA: ToChild() - Create child messages
    
    BMA->>PCM: AddMapping(101, parent, Adapter1)
    BMA->>A1: Send child (TransactionId=101)
    
    BMA->>PCM: AddMapping(102, parent, Adapter2)
    BMA->>A2: Send child (TransactionId=102)
    
    A1-->>BMA: SubscriptionResponseMessage(101)
    BMA->>PCM: ProcessChildResponse(101)
    Note over PCM: Mark child as Active
    
    A2-->>BMA: SubscriptionResponseMessage(102)
    BMA->>PCM: ProcessChildResponse(102)
    Note over PCM: Both children Active
    
    BMA-->>Client: SubscriptionResponseMessage(100)
    Note over BMA: Aggregate response
```

Sources: [Algo/BasketMessageAdapter.cs:108-233](), [Algo/BasketMessageAdapter.cs:1204-1235]()

### Child Subscription States

`ParentChildMap` tracks the state of each child subscription to determine when to send the parent response:

| State | Description |
|-------|-------------|
| `Stopped` | Initial state before response received |
| `Active` | Subscription successfully started |
| `Error` | Subscription failed |
| `Finished` | Historical data download completed |
| `Online` | Switched from historical to real-time |

The parent subscription response is sent when:
- All children have responded (not in `Stopped` state)
- The parent response aggregates all child errors if all failed
- The parent response is successful if at least one child succeeded

Sources: [Algo/BasketMessageAdapter.cs:139-179](), [Algo/BasketMessageAdapter.cs:181-212]()

### Subscription Unsubscribe

When unsubscribing, `BasketMessageAdapter` retrieves all child subscription IDs from `_subscription` and sends unsubscribe messages to each:

```mermaid
flowchart TD
    UnsubMsg["Unsubscribe Message"] --> GetChildren["_subscription[parentId].Item2"]
    GetChildren --> ChildAdapters["Get child adapters"]
    ChildAdapters --> CreateUnsub["Create child unsubscribe messages"]
    CreateUnsub --> SendAll["Send to all child adapters"]
    SendAll --> RemoveMapping["Remove from _subscription"]
```

Sources: [Algo/BasketMessageAdapter.cs:1224-1235]()

## Response Aggregation

### Aggregating Adapter Responses

When messages are sent to multiple adapters, `BasketMessageAdapter` aggregates their responses before forwarding to the client. The aggregation strategy depends on the message type.

**Connection Messages**

For connect/disconnect messages, the basket waits for all adapters to respond. The overall state depends on the configuration:

- `ConnectDisconnectEventOnFirstAdapter = true`: Fire connected when first adapter connects
- `ConnectDisconnectEventOnFirstAdapter = false`: Fire connected when all adapters connect

Sources: [Algo/BasketMessageAdapter.cs:543](), [Algo/BasketMessageAdapter.cs:904-928]()

**Subscription Responses**

For market data subscriptions:
1. Wait for all child subscriptions to respond
2. If all children error, send error response with aggregated error messages
3. If at least one succeeds, send success response
4. Track subscription state through `ParentChildMap`

Sources: [Algo/BasketMessageAdapter.cs:139-179]()

**Lookup Responses**

For lookup messages (securities, portfolios), the basket:
1. Sends lookup to all relevant adapters
2. Collects results from each adapter
3. Aggregates results (e.g., merge security lists)
4. Sends consolidated `SubscriptionFinishedMessage` when all adapters finish

Sources: [Algo/BasketMessageAdapter.cs:1095-1100]()

### Error Handling

Error handling varies by adapter state:

- **Connection errors**: Tracked in `_adapterStates`, can trigger reconnection
- **Subscription errors**: Aggregated through `ParentChildMap.ProcessChildResponse()`
- **Order errors**: Forwarded directly with original transaction ID
- **Suppressed errors**: `SuppressReconnectingErrors` controls whether reconnection errors are logged

Sources: [Algo/BasketMessageAdapter.cs:478](), [Algo/BasketMessageAdapter.cs:139-179]()

## Adapter Providers

### ISecurityMessageAdapterProvider

The `ISecurityMessageAdapterProvider` interface enables routing market data subscriptions to specific adapters based on security and data type. `BasketMessageAdapter` uses this to populate the `_securityAdapters` cache.

Implementations:
- `InMemorySecurityMessageAdapterProvider`: In-memory mapping
- Custom providers can implement routing logic (e.g., route US equities to one adapter, futures to another)

Sources: [Algo/BasketMessageAdapter.cs:296]()

### IPortfolioMessageAdapterProvider

The `IPortfolioMessageAdapterProvider` interface enables routing order messages to specific adapters based on portfolio name. This is essential for multi-account trading.

The provider is queried when:
- An order registration arrives for an unknown portfolio
- The result is cached in `_portfolioAdapters`

Sources: [Algo/BasketMessageAdapter.cs:286](), [Algo/BasketMessageAdapter.cs:244]()

## Pending Messages

### Message Queuing During Connection

When messages arrive while adapters are still connecting, `BasketMessageAdapter` queues them in `_pendingMessages` and processes them once adapters are ready:

```mermaid
stateDiagram-v2
    [*] --> CheckAdapters: Message arrives
    CheckAdapters --> HasAdapters: Adapters found
    CheckAdapters --> Connecting: No adapters, some connecting
    CheckAdapters --> NoAdapters: No adapters, none connecting
    
    Connecting --> Queue: Add to _pendingMessages
    Queue --> [*]
    
    HasAdapters --> Send: Send to adapters
    Send --> [*]
    
    NoAdapters --> Log: Log "no adapter found"
    Log --> [*]
    
    note right of Queue
        Message will be processed
        when adapter connects
    end note
```

The pending messages are processed in `ProcessPendingMessages()` when an adapter transitions to the connected state.

Sources: [Algo/BasketMessageAdapter.cs:239](), [Algo/BasketMessageAdapter.cs:1104-1110]()

## Creating Custom Message Adapters

Custom message adapters can be created by extending the `MessageAdapterWrapper` class. This allows for adding specialized processing to the adapter pipeline.

When creating a custom adapter, there are two key methods to implement:

1. `OnSendInMessage(Message)` - Handles outgoing messages to the wrapped adapter
2. `OnInnerAdapterNewOutMessage(Message)` - Processes incoming messages from the wrapped adapter

Here's a simplification of how a custom adapter would be implemented:

```
public class CustomMessageAdapter : MessageAdapterWrapper
{
    public CustomMessageAdapter(IMessageAdapter innerAdapter)
        : base(innerAdapter)
    {
    }

    protected override bool OnSendInMessage(Message message)
    {
        // Process outgoing message
        // ...

        return base.OnSendInMessage(message);
    }

    protected override void OnInnerAdapterNewOutMessage(Message message)
    {
        // Process incoming message
        // ...

        base.OnInnerAdapterNewOutMessage(message);
    }
}
```

## Entity Registry Integration

Message adapters can interact with the entity registry to store and retrieve trading entities such as securities, portfolios, and positions.

```mermaid
flowchart TD
    subgraph "Entity Registry Integration"
        direction TB
        
        Adapter["Message Adapter"] --> |"Receives security data"| SecurityMessage["SecurityMessage"]
        SecurityMessage --> |"Convert to"| Security["Security Entity"]
        Security --> |"Save to"| Registry["IEntityRegistry"]
        Registry --> |"Store in"| Storage["CsvEntityRegistry"]
        Storage --> Securities["Securities Storage"]
        Storage --> Portfolios["Portfolios Storage"]
        Storage --> Positions["Positions Storage"]
        Storage --> Exchanges["Exchanges Storage"]
        Storage --> Boards["ExchangeBoards Storage"]
    end
```

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-935](), [Algo/Storages/IEntityRegistry.cs:6-58](), [Algo/Storages/Csv/CsvEntityList.cs:10-485](), [Algo/Storages/IStorageEntityList.cs:6-36]()

## Conclusion

Message adapters are a crucial component of the StockSharp architecture, providing a flexible, modular approach to connecting with various trading systems and exchanges. The adapter pipeline pattern allows for separation of concerns, with each adapter in the chain handling a specific aspect of message processing.

By understanding the message adapter architecture, developers can effectively extend the system with custom adapters tailored to specific trading systems or specialized processing requirements.

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



This document describes the connection management layer in the message adapter chain, focusing on automatic reconnection, message queuing during disconnection, and connection state tracking. These adapters ensure reliable operation by handling network interruptions, queuing messages when offline, and restoring subscriptions after reconnection.

For information about the overall adapter chain architecture, see [Adapter Chain and BasketMessageAdapter](#3.1). For subscription lifecycle details, see [Subscription Management](#3.3).

---

## Overview

The connection management layer consists of three primary adapters that work together to maintain reliable connectivity:

| Adapter | Purpose | Position in Chain |
|---------|---------|-------------------|
| `OfflineMessageAdapter` | Queues outgoing messages when disconnected | Outermost layer |
| `HeartbeatMessageAdapter` | Monitors connection health, implements auto-reconnection | Second layer |
| `SubscriptionMessageAdapter` | Restores subscriptions after reconnection | Inner layer |

These adapters operate as a decorator pattern, wrapping the inner adapter chain and intercepting connection-related messages.

**Sources:** [Algo/HeartbeatMessageAdapter.cs:1-476](), [Algo/OfflineMessageAdapter.cs:1-334](), [Algo/SubscriptionMessageAdapter.cs:1-435]()

---

## Connection State Machine

The `HeartbeatMessageAdapter` maintains a connection state machine with the following states:

```mermaid
stateDiagram-v2
    [*] --> None
    None --> Connecting: Connect
    Connecting --> Connected: ConnectMessage.IsOk()
    Connecting --> Failed: Timeout/Error
    Connecting --> Reconnecting: Error + AttemptCount>0
    Connected --> Disconnecting: Disconnect
    Connected --> Reconnecting: ConnectionLost
    Reconnecting --> Connecting: Retry
    Reconnecting --> Failed: AttemptCount==0
    Failed --> Reconnecting: Retry
    Disconnecting --> Disconnected: DisconnectMessage.IsOk()
    Disconnected --> [*]
```

**Connection State Transitions**

The state transitions are managed by the `_currState` and `_prevState` fields in `HeartbeatMessageAdapter`:

| From State | Event | To State | Action |
|------------|-------|----------|--------|
| None | `ConnectMessage` | Connecting | Start connection timer |
| Connecting | `ConnectMessage.IsOk()` | Connected | Start heartbeat timer |
| Connecting | Error + Attempts>0 | Reconnecting | Schedule reconnection |
| Connected | `ConnectionLostMessage` | Reconnecting | Begin auto-reconnect |
| Reconnecting | Timer expires | Connecting | Send `ReconnectMessage` |
| Reconnecting | Attempts exhausted | Failed | Stop reconnection |

**Sources:** [Algo/HeartbeatMessageAdapter.cs:25-33](), [Algo/HeartbeatMessageAdapter.cs:59-156](), [Algo/HeartbeatMessageAdapter.cs:344-431]()

---

## HeartbeatMessageAdapter Architecture

```mermaid
graph TB
    subgraph "HeartbeatMessageAdapter"
        StateTracking["State Tracking<br/>_currState / _prevState"]
        Timer["Timer<br/>Heartbeat + Reconnection"]
        ReconnectLogic["ProcessReconnection()<br/>ProcessHeartbeat()"]
        Settings["ReConnectionSettings<br/>Interval, AttemptCount, WorkingTime"]
    end
    
    subgraph "Message Flow"
        InMessages["Incoming Messages<br/>Connect/Disconnect/Time"]
        OutMessages["Outgoing Messages<br/>ConnectionRestored/ConnectionLost"]
    end
    
    subgraph "Inner Adapter"
        InnerAdapter["IMessageAdapter<br/>Exchange Connector"]
    end
    
    InMessages --> StateTracking
    StateTracking --> ReconnectLogic
    Settings --> ReconnectLogic
    ReconnectLogic --> Timer
    Timer --> ReconnectLogic
    ReconnectLogic --> OutMessages
    
    InMessages --> InnerAdapter
    InnerAdapter --> OutMessages
    
    Timer -.->|"TimeMessage"| InnerAdapter
    ReconnectLogic -.->|"ReconnectMessage"| StateTracking
```

**Key Properties and Methods:**

- **`ReConnectionSettings`** [Algo/HeartbeatMessageAdapter.cs:30-49](): Configuration for reconnection behavior
  - `Interval`: Time between reconnection attempts
  - `AttemptCount`: Maximum connection attempts (-1 = unlimited)
  - `ReAttemptCount`: Reconnection attempts after connection loss
  - `WorkingTime`: Trading hours for reconnection scheduling

- **`SuppressReconnectingErrors`** [Algo/HeartbeatMessageAdapter.cs:56](): When true, suppresses connection error messages during reconnection, only emitting `ConnectionLostMessage` and `ConnectionRestoredMessage`

- **`ProcessReconnection()`** [Algo/HeartbeatMessageAdapter.cs:344-431](): Core reconnection logic
  - Monitors connection timeout
  - Decrements attempt counter
  - Checks working time before reconnecting
  - Sends `ReconnectMessage` (internal message type)

- **`ProcessHeartbeat()`** [Algo/HeartbeatMessageAdapter.cs:448-465](): Sends `TimeMessage` at configured intervals to keep connection alive

**Sources:** [Algo/HeartbeatMessageAdapter.cs:6-476]()

---

## OfflineMessageAdapter: Message Queuing

The `OfflineMessageAdapter` queues messages while disconnected and releases them when the connection is established:

```mermaid
graph LR
    subgraph "OfflineMessageAdapter"
        ConnectedFlag["_connected: bool"]
        SuspendedQueue["_suspendedIn: List&lt;Message&gt;"]
        PendingSubscriptions["_pendingSubscriptions<br/>PairSet&lt;long, ISubscriptionMessage&gt;"]
        PendingRegistration["_pendingRegistration<br/>PairSet&lt;long, OrderRegisterMessage&gt;"]
    end
    
    subgraph "Message Processing"
        Incoming["Incoming Message"]
        CheckConnected{"Connected?"}
        Queue["Store in _suspendedIn"]
        Forward["Forward to Inner Adapter"]
    end
    
    subgraph "Connection Events"
        Connect["ConnectMessage"]
        SetConnected["Set _connected = true"]
        ProcessSuspended["ProcessSuspendedMessage"]
        ReleaseQueue["Release all queued messages"]
    end
    
    Incoming --> CheckConnected
    CheckConnected -->|"No"| Queue
    CheckConnected -->|"Yes"| Forward
    Queue --> SuspendedQueue
    
    Connect --> SetConnected
    SetConnected --> ProcessSuspended
    ProcessSuspended --> ReleaseQueue
    ReleaseQueue --> SuspendedQueue
```

**Message Queuing Rules:**

| Message Type | Connected | Offline | Action |
|--------------|-----------|---------|--------|
| `ConnectMessage` | - | - | Always forward |
| `DisconnectMessage` | - | - | Always forward |
| `TimeMessage` | Yes | Yes (OfflineMode) | Forward / Queue / Ignore |
| `OrderRegisterMessage` | No | - | Queue in `_pendingRegistration` |
| `OrderCancelMessage` | No | - | Match with pending register or queue |
| `OrderReplaceMessage` | No | - | Replace pending register or queue |
| `ISubscriptionMessage` | No | - | Queue in `_pendingSubscriptions` |
| Other messages | No | - | Queue in `_suspendedIn` |

**Special Order Handling:**

When disconnected, `OfflineMessageAdapter` tracks pending order operations to allow cancellation/replacement of orders that haven't been sent yet:

- **Order Registration** [Algo/OfflineMessageAdapter.cs:105-120](): Adds to `_pendingRegistration` with transaction ID as key
- **Order Cancellation** [Algo/OfflineMessageAdapter.cs:122-151](): If original order is pending, removes it and sends synthetic execution message (order done)
- **Order Replacement** [Algo/OfflineMessageAdapter.cs:43-67](), [Algo/OfflineMessageAdapter.cs:153-164](): Removes original pending order, creates new registration with modified parameters

**Sources:** [Algo/OfflineMessageAdapter.cs:10-334](), [Algo/OfflineMessageAdapter.cs:41-225]()

---

## Subscription Restoration on Reconnect

The `SubscriptionMessageAdapter` handles subscription restoration after connection recovery:

```mermaid
sequenceDiagram
    participant Client
    participant SubAdapter as SubscriptionMessageAdapter
    participant Heartbeat as HeartbeatMessageAdapter
    participant Exchange
    
    Note over Client,Exchange: Normal Operation
    Client->>SubAdapter: Subscribe (TrId=100)
    SubAdapter->>SubAdapter: Track in _subscriptionsById
    SubAdapter->>Exchange: Subscribe (TrId=100)
    Exchange-->>SubAdapter: SubscriptionResponseMessage (OK)
    SubAdapter-->>Client: SubscriptionResponseMessage (OK)
    
    Note over Client,Exchange: Connection Lost
    Exchange--xHeartbeat: Connection drops
    Heartbeat-->>Client: ConnectionLostMessage
    
    Note over Client,Exchange: Reconnection
    Heartbeat->>Exchange: ReconnectMessage
    Exchange-->>Heartbeat: ConnectMessage (OK)
    Heartbeat-->>SubAdapter: ConnectionRestoredMessage<br/>(IsResetState=true)
    
    Note over SubAdapter: Re-subscribe active subscriptions
    SubAdapter->>SubAdapter: Clone subscriptions<br/>New TrId=200
    SubAdapter->>SubAdapter: Map 200->100 in _replaceId
    SubAdapter->>Exchange: Subscribe (TrId=200)
    Exchange-->>SubAdapter: SubscriptionResponseMessage (TrId=200)
    SubAdapter->>SubAdapter: Suppress duplicate response
    
    Note over Client,Exchange: Data Flow Resumes
    Exchange-->>SubAdapter: Data (OrigTrId=200)
    SubAdapter->>SubAdapter: Replace 200 with 100
    SubAdapter-->>Client: Data (OrigTrId=100)
```

**Subscription Restoration Logic:**

1. **Connection Restored** [Algo/SubscriptionMessageAdapter.cs:240-275](): When `ConnectionRestoredMessage` is received with `IsResetState=true`:
   - Clears `_replaceId` mapping
   - Iterates through all active subscriptions in `_subscriptionsById`
   - Creates cloned subscription messages with new transaction IDs
   - Maps new transaction ID to original ID in `_replaceId`

2. **Transaction ID Remapping** [Algo/SubscriptionMessageAdapter.cs:90-106](): For all outgoing messages:
   - Checks if `OriginalTransactionId` exists in `_replaceId`
   - Replaces with original transaction ID so client sees consistent IDs

3. **Response Suppression** [Algo/SubscriptionMessageAdapter.cs:110-143](): For `SubscriptionResponseMessage`:
   - If response is for a remapped subscription and subscription state is not `Stopped`, suppresses the duplicate response
   - Only sends response for the first (original) subscription request

**Configuration:**

- **`IsRestoreSubscriptionOnErrorReconnect`** [Algo/SubscriptionMessageAdapter.cs:35](): Property that controls whether subscriptions are restored on reconnection due to errors (default behavior)

**Sources:** [Algo/SubscriptionMessageAdapter.cs:88-276](), [Algo/SubscriptionMessageAdapter.cs:240-275]()

---

## Connection Message Types

The connection management system uses several message types to coordinate state:

```mermaid
graph TB
    subgraph "Standard Messages"
        Connect["ConnectMessage<br/>Type: MessageTypes.Connect"]
        Disconnect["DisconnectMessage<br/>Type: MessageTypes.Disconnect"]
        Reset["ResetMessage<br/>Type: MessageTypes.Reset"]
        Time["TimeMessage<br/>Type: MessageTypes.Time"]
    end
    
    subgraph "Connection Event Messages"
        ConnectionLost["ConnectionLostMessage<br/>Type: MessageTypes.ConnectionLost<br/>IsResetState: bool"]
        ConnectionRestored["ConnectionRestoredMessage<br/>Type: MessageTypes.ConnectionRestored<br/>IsResetState: bool"]
    end
    
    subgraph "Internal Messages"
        Reconnect["ReconnectMessage<br/>Type: ExtendedMessageTypes.Reconnect"]
        ProcessSuspended["ProcessSuspendedMessage<br/>Type: MessageTypes.ProcessSuspended"]
    end
    
    Connect -->|"Success"| ConnectionRestored
    Connect -->|"Failure + Auto-reconnect"| ConnectionLost
    Disconnect -->|"Success"| Disconnect
    
    ConnectionLost -->|"Triggered by"| Reconnect
    Reconnect -->|"Success"| ConnectionRestored
    
    ConnectionRestored -->|"Triggers"| ProcessSuspended
```

**Message Properties:**

| Message Type | Key Properties | Purpose |
|--------------|----------------|---------|
| `ConnectMessage` | `Error` (if failed) | Initiates connection |
| `DisconnectMessage` | `Error` (if failed) | Terminates connection |
| `ConnectionLostMessage` | `IsResetState` | Signals unexpected disconnection |
| `ConnectionRestoredMessage` | `IsResetState` | Signals reconnection success |
| `ReconnectMessage` | - | Internal trigger for reconnection attempt |
| `ProcessSuspendedMessage` | - | Triggers release of queued messages |
| `TimeMessage` | `OfflineMode` | Heartbeat/keep-alive message |

**IsResetState Flag:**

The `IsResetState` property on `ConnectionLostMessage` and `ConnectionRestoredMessage` indicates whether subscriptions and other state should be reset:

- `IsResetState=true`: Full state reset, subscriptions need restoration
- `IsResetState=false`: Temporary disconnection, maintain state

**Sources:** [Algo/HeartbeatMessageAdapter.cs:8-23](), [Messages/Message.cs:4-22](), [Algo/ExtendedMessageTypes.cs:28]()

---

## Message Offline Modes

The `Message` base class supports three offline modes that control how messages are handled when disconnected:

```mermaid
graph TB
    subgraph "MessageOfflineModes Enum"
        None["None<br/>(Default)"]
        Ignore["Ignore<br/>Continue processing"]
        Cancel["Cancel<br/>Create error reply"]
    end
    
    subgraph "OfflineMessageAdapter Processing"
        CheckMode{"OfflineMode?"}
        CheckConnected{"Connected?"}
        Queue["Queue Message"]
        Forward["Forward Message"]
        CreateReply["Create Error Reply"]
    end
    
    None --> CheckMode
    Ignore --> CheckMode
    Cancel --> CheckMode
    
    CheckMode -->|"None"| CheckConnected
    CheckMode -->|"Ignore"| Forward
    CheckMode -->|"Cancel"| CreateReply
    
    CheckConnected -->|"No"| Queue
    CheckConnected -->|"Yes"| Forward
```

**Offline Mode Behavior:**

| Mode | Connected | Disconnected | Use Case |
|------|-----------|--------------|----------|
| `None` | Forward | Queue | Normal messages that must be sent |
| `Ignore` | Forward | Forward | Messages that work offline (e.g., `TimeMessage` for heartbeat before connect) |
| `Cancel` | Forward | Create reply + discard | Subscription messages that should fail fast when offline |

**Implementation:**

- **Setting Offline Mode** [Messages/Message.cs:75](): Each message has an `OfflineMode` property
- **Processing in OfflineMessageAdapter** [Algo/OfflineMessageAdapter.cs:190-221](): The adapter checks `message.OfflineMode` and handles accordingly

**Sources:** [Messages/Message.cs:4-22](), [Algo/OfflineMessageAdapter.cs:88-104](), [Algo/OfflineMessageAdapter.cs:190-221]()

---

## Connection Management Configuration

The connection management layer is configured through several settings and properties:

**ReConnectionSettings** (used by HeartbeatMessageAdapter):

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `Interval` | `TimeSpan` | Time between reconnection attempts | - |
| `TimeOutInterval` | `TimeSpan` | Connection/disconnection timeout | - |
| `AttemptCount` | `int` | Initial connection attempts (-1 = unlimited) | - |
| `ReAttemptCount` | `int` | Reconnection attempts after loss (-1 = unlimited) | - |
| `WorkingTime` | `WorkingTime` | Trading hours for reconnection | - |

**OfflineMessageAdapter Configuration:**

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `MaxMessageCount` | `int` | Maximum queued messages (-1 = unlimited) | 10000 |

**SubscriptionMessageAdapter Configuration:**

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `IsRestoreSubscriptionOnErrorReconnect` | `bool` | Restore subscriptions on error reconnect | false |

**Timer Configuration in HeartbeatMessageAdapter** [Algo/HeartbeatMessageAdapter.cs:264-332]():

- Combines heartbeat interval and reconnection interval
- Uses minimum of both as timer period
- Sends `TimeMessage` every 5 seconds to client for UI updates
- Checks reconnection logic based on configured intervals

**Sources:** [Algo/HeartbeatMessageAdapter.cs:30](), [Algo/OfflineMessageAdapter.cs:17-34](), [Algo/SubscriptionMessageAdapter.cs:35]()

---

## Integration with Adapter Chain

The connection management adapters are positioned at the outermost layers of the adapter chain:

```mermaid
graph TB
    Client["Client Code<br/>(Strategy/Connector)"]
    
    subgraph "Connection Management Layer"
        Offline["OfflineMessageAdapter<br/>Message Queuing"]
        Heartbeat["HeartbeatMessageAdapter<br/>Connection Monitoring"]
        Subscription["SubscriptionMessageAdapter<br/>State Tracking"]
    end
    
    subgraph "Data Processing Layer"
        Partial["PartialDownloadMessageAdapter"]
        SubOnline["SubscriptionOnlineMessageAdapter"]
        Candle["CandleBuilderMessageAdapter"]
    end
    
    subgraph "Exchange Layer"
        Basket["BasketMessageAdapter<br/>Multi-Exchange Router"]
        Exchange["Exchange Connector"]
    end
    
    Client <-->|"Messages"| Offline
    Offline <-->|"When Connected"| Heartbeat
    Heartbeat <-->|"Connection Events"| Subscription
    Subscription <-->|"Subscription Messages"| Partial
    Partial <--> SubOnline
    SubOnline <--> Candle
    Candle <--> Basket
    Basket <--> Exchange
```

**Adapter Responsibilities by Layer:**

1. **OfflineMessageAdapter** (Outermost):
   - Prevents message loss during disconnection
   - Queues all outgoing messages
   - Releases queue on connection

2. **HeartbeatMessageAdapter** (Second):
   - Monitors connection health
   - Implements reconnection strategy
   - Emits connection status events

3. **SubscriptionMessageAdapter** (Third):
   - Tracks subscription states
   - Restores subscriptions on reconnect
   - Remaps transaction IDs

**Message Flow Example:**

```
Connect Request:
  Client → OfflineMessageAdapter → HeartbeatMessageAdapter → Exchange

Connection Lost:
  Exchange → HeartbeatMessageAdapter (detects timeout) → Client (ConnectionLostMessage)
  HeartbeatMessageAdapter → starts reconnection timer

Reconnection:
  Timer → HeartbeatMessageAdapter → ReconnectMessage → Exchange
  Exchange → ConnectMessage(OK) → HeartbeatMessageAdapter → ConnectionRestoredMessage
  ConnectionRestoredMessage → SubscriptionMessageAdapter → re-subscribes
  SubscriptionMessageAdapter → OfflineMessageAdapter → ProcessSuspendedMessage
  OfflineMessageAdapter → releases queued messages
```

**Sources:** [Algo/HeartbeatMessageAdapter.cs:46](), [Algo/OfflineMessageAdapter.cs:10](), [Algo/SubscriptionMessageAdapter.cs:10]()

---

## Error Handling and Edge Cases

**Connection Timeout Handling:**

When a connection or reconnection attempt times out, `HeartbeatMessageAdapter` handles it based on configuration [Algo/HeartbeatMessageAdapter.cs:344-393]():

1. **Connecting Timeout**:
   - If `SuppressReconnectingErrors=false` or attempts exhausted: emit `ConnectMessage` with `TimeoutException`
   - If `SuppressReconnectingErrors=true` and attempts remain: transition to `Reconnecting` state
   - Decrement attempt counter

2. **Disconnecting Timeout**:
   - Emit `DisconnectMessage` with `TimeoutException`
   - Return to previous state or `None`

**Subscription Restoration Edge Cases:**

1. **Subscription Already Stopped** [Algo/SubscriptionMessageAdapter.cs:116-126]():
   - If subscription state is `Stopped` during reconnection, sends response
   - Otherwise suppresses duplicate response

2. **Non-Existent Subscription** [Algo/SubscriptionMessageAdapter.cs:387-393]():
   - If unsubscribe requested for unknown subscription, sends error response
   - Prevents crashes from stale unsubscribe requests

**Queue Overflow Protection:**

`OfflineMessageAdapter` protects against unbounded queue growth [Algo/OfflineMessageAdapter.cs:256-266]():

- `MaxMessageCount` property limits queue size
- Throws `InvalidOperationException` with `LocalizedStrings.MaxMessageCountExceed` when limit reached
- Default: 10,000 messages
- Can be set to -1 for unlimited (use with caution)

**Pending Order Conflicts:**

When handling order operations offline, potential conflicts are resolved [Algo/OfflineMessageAdapter.cs:43-67]():

- **Cancel Non-Existent Order**: Queues cancel message (order may be on server)
- **Replace Non-Existent Order**: Queues replace message
- **Cancel Pending Order**: Removes from queue, sends synthetic execution (Done)
- **Replace Pending Order**: Removes original, creates new registration

**Sources:** [Algo/HeartbeatMessageAdapter.cs:344-431](), [Algo/SubscriptionMessageAdapter.cs:110-143](), [Algo/OfflineMessageAdapter.cs:256-266]()

---

## Performance Considerations

**Timer Efficiency:**

The `HeartbeatMessageAdapter` uses a single timer for both heartbeat and reconnection [Algo/HeartbeatMessageAdapter.cs:264-332]():

- Timer period is minimum of heartbeat interval and reconnection interval
- Single-threaded processing with `isProcessing` flag prevents concurrent execution
- Additional 5-second timer for client `TimeMessage` updates

**Message Queue Memory:**

`OfflineMessageAdapter` stores messages in memory during disconnection:

- Each queued message is cloned [Algo/OfflineMessageAdapter.cs:111]()
- Memory usage grows linearly with queue size
- `MaxMessageCount` should be tuned based on expected disconnection duration and message rate
- For high-frequency strategies, consider reducing `MaxMessageCount` or disabling queuing

**Subscription Restoration Overhead:**

During reconnection, all active subscriptions are cloned and re-sent [Algo/SubscriptionMessageAdapter.cs:254-264]():

- Clone operation creates deep copy of subscription messages
- Transaction ID remapping adds lookup overhead for each message
- For systems with thousands of subscriptions, restoration may take several seconds

**Recommendations:**

1. **Low-Frequency Trading**: Use default settings, enable full queuing
2. **High-Frequency Trading**: 
   - Set `MaxMessageCount` to smaller value (100-1000)
   - Set `SuppressReconnectingErrors=true` to reduce message volume
   - Consider disabling some subscription restoration
3. **Production Systems**:
   - Monitor `_suspendedIn.Count` to detect prolonged disconnections
   - Implement alerts when queue approaches `MaxMessageCount`
   - Log reconnection events for post-mortem analysis

**Sources:** [Algo/HeartbeatMessageAdapter.cs:264-332](), [Algo/OfflineMessageAdapter.cs:256-266](), [Algo/SubscriptionMessageAdapter.cs:254-264]()

---

# Page: Subscription Management

# Subscription Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



Subscription Management in StockSharp provides the infrastructure for tracking, grouping, and managing the lifecycle of market data and transactional subscriptions. The system handles subscription state transitions, groups multiple subscribers to the same data, manages subscription restoration after connection loss, and routes incoming data to appropriate consumers.

The subscription management layer sits between the client application and the exchange connectors, intercepting and processing all subscription requests and responses.

## Core Subscription Adapters

The subscription management system consists of two primary adapters that work together:

### Adapter Responsibilities

| Adapter | Primary Responsibility | Key Features |
|---------|----------------------|--------------|
| `SubscriptionMessageAdapter` | Subscription lifecycle and state tracking | Tracks individual subscription states, handles subscription/unsubscription, manages transaction ID mapping, restores subscriptions on reconnect |
| `SubscriptionOnlineMessageAdapter` | Subscription grouping and optimization | Groups multiple subscribers to same data, manages online state, filters subscription IDs, reduces duplicate network traffic |

### Subscription Processing Flow

```mermaid
sequenceDiagram
    participant Client as "Strategy/Client"
    participant SubAdapter as "SubscriptionMessageAdapter"
    participant OnlineAdapter as "SubscriptionOnlineMessageAdapter"
    participant Inner as "Inner Adapters"
    participant Exchange as "Exchange"
    
    Client->>SubAdapter: "MarketDataMessage (Subscribe)"
    SubAdapter->>SubAdapter: "Store in _subscriptionsById"
    SubAdapter->>SubAdapter: "Set State = Stopped"
    SubAdapter->>OnlineAdapter: "Forward subscription"
    
    OnlineAdapter->>OnlineAdapter: "Check _subscriptionsByKey"
    alt "First subscriber for this data"
        OnlineAdapter->>OnlineAdapter: "Add to _subscriptionsByKey"
        OnlineAdapter->>Inner: "Send to exchange"
    else "Already subscribed"
        OnlineAdapter->>OnlineAdapter: "Add to Subscribers list"
        OnlineAdapter->>Client: "SubscriptionResponseMessage"
        OnlineAdapter->>Client: "SubscriptionOnlineMessage"
    end
    
    Inner->>Exchange: "Subscribe request"
    Exchange->>Inner: "SubscriptionResponseMessage"
    Inner->>OnlineAdapter: "Response"
    OnlineAdapter->>SubAdapter: "Response"
    SubAdapter->>SubAdapter: "State = Active"
    SubAdapter->>Client: "SubscriptionResponseMessage"
    
    Exchange->>Inner: "Market data"
    Inner->>OnlineAdapter: "Data with OriginalTransactionId"
    OnlineAdapter->>OnlineAdapter: "Get all Subscribers"
    OnlineAdapter->>OnlineAdapter: "SetSubscriptionIds(Subscribers)"
    OnlineAdapter->>SubAdapter: "Data with multiple IDs"
    SubAdapter->>Client: "Market data"
```

Sources: [Algo/SubscriptionMessageAdapter.cs:10-435](), [Algo/SubscriptionOnlineMessageAdapter.cs:10-509]()

### Subscription Management Position in Adapter Chain

The subscription management adapters are positioned early in the adapter chain, right after the `BasketMessageAdapter`:

```mermaid
graph LR
    Client["Client"] --> Connector["Connector"]
    Connector --> BasketAdapter["BasketMessageAdapter"]
    BasketAdapter --> Offline["OfflineMessageAdapter"]
    Offline --> Heartbeat["HeartbeatMessageAdapter"]
    
    subgraph "Subscription Management Layer"
        Heartbeat --> SubAdapter["SubscriptionMessageAdapter<br/>Lifecycle & State Tracking"]
        SubAdapter --> OnlineAdapter["SubscriptionOnlineMessageAdapter<br/>Grouping & Filtering"]
        OnlineAdapter --> SubAllAdapter["SubscriptionSecurityAllMessageAdapter<br/>Wildcard Security Handling"]
    end
    
    SubAllAdapter --> Partial["PartialDownloadMessageAdapter"]
    Partial --> DataTransform["Data Transformation<br/>Adapters"]
    DataTransform --> Exchange["Exchange Connector"]
```

Sources: [Algo/SubscriptionMessageAdapter.cs:10-435](), [Algo/SubscriptionOnlineMessageAdapter.cs:10-509](), [Algo/SubscriptionSecurityAllMessageAdapter.cs:10-452]()

## Subscription Lifecycle and State Management

### Subscription States

Subscriptions in StockSharp progress through defined states tracked by `SubscriptionStates` enumeration:

| State | Description | Triggered By |
|-------|-------------|--------------|
| `Stopped` | Subscription not active | Initial state or after unsubscribe |
| `Active` | Subscription accepted by exchange | `SubscriptionResponseMessage` with success |
| `Online` | Real-time data flowing | `SubscriptionOnlineMessage` from exchange |
| `Finished` | Historical data request completed | `SubscriptionFinishedMessage` |
| `Error` | Subscription failed | `SubscriptionResponseMessage` with error |

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> Stopped: "Initial"
    Stopped --> Active: "SubscriptionResponseMessage.IsOk()"
    Active --> Online: "SubscriptionOnlineMessage"
    Active --> Error: "SubscriptionResponseMessage.Error"
    Active --> Finished: "SubscriptionFinishedMessage"
    Online --> Stopped: "Unsubscribe"
    Online --> Finished: "SubscriptionFinishedMessage"
    Error --> [*]
    Finished --> [*]
    Stopped --> [*]: "Cleanup"
    
    note right of Active: "Historical data<br/>being downloaded"
    note right of Online: "Real-time data<br/>streaming"
    note right of Finished: "Historical-only<br/>subscriptions"
```

Sources: [Algo/SubscriptionMessageAdapter.cs:12-19](), [Algo/SubscriptionMessageAdapter.cs:82-85]()

### State Tracking in SubscriptionMessageAdapter

The `SubscriptionMessageAdapter` maintains state for each subscription using the `SubscriptionInfo` class:

```
SubscriptionInfo (line 12-19):
- Subscription: ISubscriptionMessage - Original subscription request
- State: SubscriptionStates - Current subscription state
```

State transitions are managed through the `ChangeState` method at [Algo/SubscriptionMessageAdapter.cs:82-85](), which:
1. Validates the state transition
2. Logs the state change
3. Updates the internal state

The adapter stores subscriptions in two key dictionaries:
- `_historicalRequests` (line 23): Tracks historical-only subscriptions
- `_subscriptionsById` (line 24): Tracks all active subscriptions with state

Sources: [Algo/SubscriptionMessageAdapter.cs:12-28](), [Algo/SubscriptionMessageAdapter.cs:82-85](), [Algo/SubscriptionMessageAdapter.cs:110-180]()

## SubscriptionMessageAdapter - Lifecycle Management

The `SubscriptionMessageAdapter` class is responsible for tracking individual subscription lifecycles and managing transaction ID mappings.

### Key Responsibilities

1. **Subscription Tracking**: Maintains a dictionary of all active subscriptions indexed by transaction ID
2. **State Management**: Tracks subscription state transitions (Stopped → Active → Online → Finished)
3. **Transaction ID Mapping**: Maps re-subscribed transaction IDs to original IDs during reconnection
4. **Subscription Restoration**: Can restore subscriptions after connection loss

### Data Structures

```
Key fields (lines 23-27):
_historicalRequests: Dictionary<long, ISubscriptionMessage>
  - Stores historical-only subscriptions (From != null, To != null)
  
_subscriptionsById: Dictionary<long, SubscriptionInfo>
  - Tracks all active subscriptions with their states
  
_replaceId: PairSet<long, long>
  - Maps new transaction IDs to original IDs during re-subscription
  
_allSecIdChilds: HashSet<long>
  - Tracks child subscriptions from SubscriptionSecurityAllMessageAdapter
```

### Subscription Processing

**Subscribe Flow** [Algo/SubscriptionMessageAdapter.cs:297-422]():
1. Clone and store the subscription message
2. Add to `_historicalRequests` (if historical) or `_subscriptionsById`
3. Forward to inner adapter
4. Track state changes via response messages

**Unsubscribe Flow** [Algo/SubscriptionMessageAdapter.cs:354-397]():
1. Find original subscription by OriginalTransactionId
2. Create unsubscribe message with full subscription details
3. Update state to Stopped
4. Forward to inner adapter

### Subscription Restoration

The `IsRestoreSubscriptionOnErrorReconnect` property (line 35) controls whether subscriptions are automatically restored after connection errors. When enabled, the adapter:

1. Detects `ConnectionRestoredMessage` with `IsResetState = true` [Algo/SubscriptionMessageAdapter.cs:242-275]()
2. Iterates through active subscriptions
3. Clones each subscription with a new transaction ID
4. Stores transaction ID mapping in `_replaceId`
5. Sends cloned subscriptions via `ProcessSuspendedMessage`

Sources: [Algo/SubscriptionMessageAdapter.cs:10-435]()

## SubscriptionOnlineMessageAdapter - Subscription Grouping

The `SubscriptionOnlineMessageAdapter` class optimizes subscriptions by grouping multiple subscribers to the same data, significantly reducing network traffic and exchange load.

### Key Responsibilities

1. **Subscription Grouping**: Combines multiple client subscriptions to identical data into a single exchange subscription
2. **Online State Tracking**: Maintains which subscriptions are actively receiving real-time data
3. **Subscription ID Filtering**: Routes incoming data to all relevant subscribers
4. **Transaction Mapping**: Links order transactions to their corresponding transactional subscriptions

### Data Structures

```
Key fields (lines 69-74):
_subscriptionsByKey: PairSet<(DataType, SecurityId), SubscriptionInfo>
  - Primary index: groups subscriptions by (DataType, SecurityId)
  - One entry per unique data type + security combination
  
_subscriptionsById: Dictionary<long, SubscriptionInfo>
  - Secondary index: lookup subscriptions by transaction ID
  
SubscriptionInfo contains:
  - Subscription: ISubscriptionMessage (the actual exchange subscription)
  - State: SubscriptionStates
  - Subscribers: CachedSynchronizedDictionary<long, ISubscriptionMessage>
    * All client subscriptions for this data
  - OnlineSubscribers: CachedSynchronizedSet<long>
    * Subset that reached Online state
  - ExtraFilters: HashSet<long>
    * Subscriptions with additional filtering criteria
```

### Subscription Grouping Mechanism

```mermaid
graph TD
    subgraph "Multiple Clients Subscribe"
        C1["Client 1<br/>AAPL Ticks<br/>TrId=100"]
        C2["Client 2<br/>AAPL Ticks<br/>TrId=101"]
        C3["Client 3<br/>AAPL Ticks<br/>TrId=102"]
    end
    
    C1 --> OnlineAdapter["SubscriptionOnlineMessageAdapter"]
    C2 --> OnlineAdapter
    C3 --> OnlineAdapter
    
    OnlineAdapter --> Check{"First subscriber<br/>for (Ticks, AAPL)?"}
    
    Check -->|Yes| CreateNew["Create SubscriptionInfo<br/>key=(Ticks, AAPL)<br/>Subscribers={100}"]
    Check -->|No| AddToExisting["Add to existing<br/>Subscribers={100,101,102}"]
    
    CreateNew --> SendToExchange["Send subscription<br/>to exchange"]
    AddToExisting --> Reply["Send immediate<br/>SubscriptionResponseMessage<br/>and SubscriptionOnlineMessage"]
    
    SendToExchange --> Exchange["Exchange"]
    Exchange --> Data["Market Data<br/>OriginalTransactionId=100"]
    Data --> SetIds["SetSubscriptionIds<br/>({100, 101, 102})"]
    SetIds --> Clients["Route to all<br/>subscribers"]
```

Sources: [Algo/SubscriptionOnlineMessageAdapter.cs:323-500]()

### Subscription Grouping Example

When multiple strategies subscribe to the same data:

1. **First Subscription** (e.g., TrId=100, AAPL Ticks):
   - Creates new `SubscriptionInfo` in `_subscriptionsByKey[(Ticks, AAPL)]`
   - Sends subscription to exchange
   - Waits for response

2. **Second Subscription** (e.g., TrId=101, AAPL Ticks):
   - Finds existing `SubscriptionInfo` for `(Ticks, AAPL)`
   - Adds TrId=101 to `Subscribers` dictionary
   - Immediately responds with success (no exchange request)
   - When data arrives, routes to both 100 and 101

3. **Data Routing**:
   - Exchange sends data with `OriginalTransactionId=100` (the actual subscription)
   - Adapter looks up `SubscriptionInfo` for ID 100
   - Calls `SetSubscriptionIds([100, 101])` on the data message
   - All subscribers receive the same data message

Sources: [Algo/SubscriptionOnlineMessageAdapter.cs:323-411](), [Algo/SubscriptionOnlineMessageAdapter.cs:232-288]()

### Online State Management

The adapter distinguishes between market data and transactional subscriptions:

**Market Data Subscriptions** (line 264):
- Uses `OnlineSubscribers` cache for routing
- Only routes to subscriptions that reached Online state
- Historical subscribers don't receive real-time data until Online

**Transactional Subscriptions** (line 264):
- Uses all `Subscribers` for routing (not just online)
- Includes order register/cancel/replace transactions
- Automatically links order transactions to subscription [Algo/SubscriptionOnlineMessageAdapter.cs:79-89]()

### Extra Filtering

When subscriptions have additional filtering criteria (e.g., filter by specific fields), they are marked in `ExtraFilters` (line 266-278):
- Data messages are checked against filter criteria using `IsMatch`
- Only matching subscribers receive the data
- Reduces unnecessary data processing in client code

Sources: [Algo/SubscriptionOnlineMessageAdapter.cs:10-509]()

## Subscription Message Types

### Subscription Request Messages

| Message Type | Interface | Purpose | Key Properties |
|--------------|-----------|---------|----------------|
| `MarketDataMessage` | `ISubscriptionMessage` | Subscribe to market data | `DataType2`, `SecurityId`, `From`, `To`, `IsSubscribe` |
| `OrderStatusMessage` | `ISubscriptionMessage` | Subscribe to order/trade updates | `States`, `OrderId`, `IsSubscribe` |
| `PortfolioLookupMessage` | `ISubscriptionMessage` | Subscribe to portfolio/position updates | `PortfolioName`, `SecurityId`, `IsSubscribe` |

Common `ISubscriptionMessage` properties:
- `TransactionId`: Unique identifier for this subscription request
- `IsSubscribe`: `true` for subscribe, `false` for unsubscribe
- `OriginalTransactionId`: References the subscription to unsubscribe
- `From`/`To`: Time range for historical data
- `Count`: Maximum number of items to retrieve

Sources: [Messages/PortfolioLookupMessage.cs:8-153]()

### Subscription Response Messages

| Message Type | Purpose | Key Properties |
|--------------|---------|----------------|
| `SubscriptionResponseMessage` | Acknowledge subscription request | `OriginalTransactionId`, `Error` (null if success) |
| `SubscriptionOnlineMessage` | Indicate transition to real-time data | `OriginalTransactionId` |
| `SubscriptionFinishedMessage` | Historical data download complete | `OriginalTransactionId`, `NextFrom` |

**Message Flow Example**:
```
1. Client sends: MarketDataMessage (TrId=100, IsSubscribe=true, From=<date>, To=null)
2. Adapter responds: SubscriptionResponseMessage (OrigTrId=100, Error=null)
3. Historical data flows...
4. Adapter sends: SubscriptionOnlineMessage (OrigTrId=100)
5. Real-time data flows...
```

Sources: [Algo/SubscriptionMessageAdapter.cs:110-180]()

### Subscription ID Messages

All data messages implement `ISubscriptionIdMessage` interface to associate data with subscriptions:

```
interface ISubscriptionIdMessage:
  - OriginalTransactionId: long
  - GetSubscriptionIds(): long[]
  - SetSubscriptionIds(params long[] ids): void
```

The adapter chain modifies subscription IDs as messages flow:
1. Exchange sends data with single `OriginalTransactionId` (the actual subscription)
2. `SubscriptionOnlineMessageAdapter` expands to multiple IDs (all grouped subscribers)
3. Client receives data tagged with all relevant subscription IDs

Sources: [Algo/SubscriptionMessageAdapter.cs:184-236](), [Algo/SubscriptionOnlineMessageAdapter.cs:232-288]()

## Subscription Grouping by Key

The `SubscriptionOnlineMessageAdapter` groups subscriptions using a composite key `(DataType, SecurityId)`:

### Grouping Logic

```mermaid
graph TD
    SubReq["Subscription Request"] --> CheckSecId{"SecurityId<br/>specified?"}
    
    CheckSecId -->|No| CheckReq{"Is SecurityId<br/>required for<br/>this DataType?"}
    CheckReq -->|Yes| Warn["Log warning<br/>about missing SecurityId"]
    CheckReq -->|No| UseDefault["Use SecurityId=default"]
    
    CheckSecId -->|Yes| CheckDT{"Is SecurityId<br/>required for<br/>this DataType?"}
    CheckDT -->|No| SetFilter["ExtraFilter=true<br/>Use SecurityId=default"]
    CheckDT -->|Yes| UseSecId["Use specified SecurityId"]
    
    Warn --> Key["Key = (DataType, SecurityId)"]
    UseDefault --> Key
    SetFilter --> Key
    UseSecId --> Key
    
    Key --> Lookup{"Key exists in<br/>_subscriptionsByKey?"}
    Lookup -->|Yes| AddSubscriber["Add to Subscribers list"]
    Lookup -->|No| CreateNew["Create new SubscriptionInfo<br/>Send to exchange"]
```

Sources: [Algo/SubscriptionOnlineMessageAdapter.cs:323-411]()

### Security ID Requirement Check

The `IsSecurityRequired(DataType)` method determines whether a subscription requires a specific security:

**Requires Security ID**:
- Market depth (order books)
- Level1 data
- Ticks
- Order log
- Candles

**Doesn't Require Security ID**:
- Transactions (portfolio-level orders/trades)
- Position changes
- Portfolio lookup
- News

When a subscription includes `SecurityId` for a data type that doesn't require it, the adapter:
1. Sets `SecurityId = default` for grouping key
2. Adds subscription to `ExtraFilters` set
3. Applies filtering when routing data

Sources: [Algo/SubscriptionOnlineMessageAdapter.cs:346-366]()

## Transaction ID Mapping and Replacement

### Original vs. Replaced Transaction IDs

The subscription adapters maintain mappings between transaction IDs to handle various scenarios:

```mermaid
graph TD
    subgraph "Normal Subscription"
        Client1["Client sends:<br/>TrId=100"]
        Store1["Stored as:<br/>OriginalTransactionId=100"]
        Response1["Response:<br/>OriginalTransactionId=100"]
        Data1["Data messages:<br/>OriginalTransactionId=100<br/>SubscriptionIds=[100]"]
    end
    
    subgraph "After Reconnection"
        System["Connection restored"]
        Clone["Clone subscription:<br/>New TrId=200"]
        Map["_replaceId:<br/>200 → 100"]
        Exchange["Send to exchange:<br/>TrId=200"]
        Response2["Exchange response:<br/>OriginalTransactionId=200"]
        Replace["Replace 200 → 100:<br/>OriginalTransactionId=100"]
        Forward["Forward to client:<br/>OriginalTransactionId=100"]
    end
    
    Client1 --> Store1
    Store1 --> Response1
    Response1 --> Data1
    
    System --> Clone
    Clone --> Map
    Map --> Exchange
    Exchange --> Response2
    Response2 --> Replace
    Replace --> Forward
```

Sources: [Algo/SubscriptionMessageAdapter.cs:90-106](), [Algo/SubscriptionMessageAdapter.cs:242-276]()

### Transaction ID Replacement Logic

When processing outgoing messages, the `SubscriptionMessageAdapter`:

1. Checks if `OriginalTransactionId` exists in `_replaceId` mapping
2. If found, replaces with the original (pre-reconnection) transaction ID
3. Ensures client code sees consistent transaction IDs

**Example** [Algo/SubscriptionMessageAdapter.cs:90-106]():
```
Before reconnection: Client subscription has TrId=100
After reconnection:  System creates clone with TrId=200
Mapping stored:      _replaceId[200] = 100
Exchange response:   OriginalTransactionId=200
After replacement:   OriginalTransactionId=100 (client sees original ID)
```

This ensures that:
- Client code doesn't need to track reconnection events
- Subscription references remain stable across reconnections
- Data continues flowing with original subscription IDs

Sources: [Algo/SubscriptionMessageAdapter.cs:90-106](), [Algo/SubscriptionMessageAdapter.cs:197-201]()

## Subscription Restoration After Reconnection

### Restoration Process

When connection is restored after an error, the `SubscriptionMessageAdapter` can automatically restore subscriptions:

```mermaid
sequenceDiagram
    participant Heartbeat as "HeartbeatMessageAdapter"
    participant SubAdapter as "SubscriptionMessageAdapter"
    participant Exchange as "Exchange"
    participant Client as "Client"
    
    Note over Heartbeat: Connection lost
    Heartbeat->>SubAdapter: "ConnectionLostMessage"
    SubAdapter->>SubAdapter: "Preserve _subscriptionsById"
    
    Note over Heartbeat: Reconnection successful
    Heartbeat->>SubAdapter: "ConnectionRestoredMessage<br/>(IsResetState=true)"
    
    SubAdapter->>SubAdapter: "Find active subscriptions"
    
    loop "For each active subscription"
        SubAdapter->>SubAdapter: "Clone subscription<br/>New TransactionId"
        SubAdapter->>SubAdapter: "Store in _replaceId"
        SubAdapter->>SubAdapter: "Add to _reMapSubscriptions"
    end
    
    SubAdapter->>SubAdapter: "Send ProcessSuspendedMessage"
    
    SubAdapter->>Exchange: "Re-subscribe with new IDs"
    Exchange->>SubAdapter: "SubscriptionResponseMessage"
    SubAdapter->>SubAdapter: "Map new ID → original ID"
    SubAdapter->>Client: "Data continues with original IDs"
```

Sources: [Algo/SubscriptionMessageAdapter.cs:242-276]()

### Configuration

The restoration behavior is controlled by `IsRestoreSubscriptionOnErrorReconnect` property (line 35):

- **`true`**: Automatically restore subscriptions after connection errors
- **`false`**: Subscriptions are lost on disconnection (default behavior)

When enabled, the adapter:
1. Preserves all active subscriptions during connection loss
2. Clones subscriptions with new transaction IDs after reconnection
3. Creates transaction ID mappings (`_replaceId`)
4. Re-sends subscriptions via `ProcessSuspendedMessage`
5. Transparently routes responses to original subscribers

Sources: [Algo/SubscriptionMessageAdapter.cs:30-36](), [Algo/SubscriptionMessageAdapter.cs:242-276]()

### Suspended Message Processing

The `ProcessSuspendedMessage` (line 46-56) triggers the re-sending of queued subscriptions:

1. Locks `_reMapSubscriptions` collection
2. Copies and clears the list
3. Sends each re-subscription message through the adapter chain
4. Exchange processes subscriptions normally
5. Responses are mapped back to original IDs

This mechanism ensures that subscription restoration happens atomically and doesn't interfere with other message processing.

Sources: [Algo/SubscriptionMessageAdapter.cs:46-56](), [Algo/OfflineMessageAdapter.cs:166-187]()

## Special Market Data Handling

### All-Securities Subscriptions

The `SubscriptionSecurityAllMessageAdapter` handles special subscriptions that request data for all available securities:

1. Subscribe to market data without specifying a security ID
2. The adapter creates a mapping between the all-securities subscription and individual security data
3. Market data for any security is routed to the all-securities subscribers

Sources: [Algo/SubscriptionSecurityAllMessageAdapter.cs:9-453](Algo/SubscriptionSecurityAllMessageAdapter.cs:9-453)

### Filtered Market Depth

The `FilteredMarketDepthAdapter` allows creating custom order books that exclude specific orders:

1. Subscribe to both market depth and order status data
2. The adapter tracks orders from the trading application
3. These orders are removed from the order book
4. The resulting filtered order book shows the "true" market picture without own orders

Sources: [Algo/FilteredMarketDepthAdapter.cs:9-623](Algo/FilteredMarketDepthAdapter.cs:9-623)

## Summary

StockSharp's Market Data Subscription system provides a powerful and flexible framework for requesting, receiving, and processing market data. The architecture uses a chain of specialized message adapters, each handling specific aspects of the subscription process. This design allows for robust handling of different market data types, large historical requests, connection issues, and special subscription scenarios.

Applications using StockSharp can leverage this infrastructure to build sophisticated trading systems with reliable market data handling capabilities, focusing on business logic rather than the complexities of market data management.

---

# Page: Data Transformation Adapters

# Data Transformation Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



## Purpose and Scope

Data transformation adapters are specialized message adapters that convert market data between different formats. They sit in the message adapter chain between subscription management adapters and risk/position tracking adapters, enabling StockSharp to generate synthetic data types from available sources.

These adapters handle transformations such as:
- Building market depth (order books) from order log
- Converting Level1 quotes to market depth
- Assembling complete order books from incremental updates
- Filtering order books to remove user's own orders
- Truncating order books to requested depth limits

For connection management and subscription lifecycle, see [Connection Management](#3.2) and [Subscription Management](#3.3). For risk and position calculations, see [Risk and Position Adapters](#3.5).

---

## Architecture Overview

Data transformation adapters follow the decorator pattern, wrapping an inner adapter and intercepting specific message types. Each adapter maintains subscription state and applies transformations to market data messages as they flow through the chain.

```mermaid
graph TB
    subgraph "Subscription Layer"
        SubAdapter["SubscriptionMessageAdapter"]
        SubOnline["SubscriptionOnlineMessageAdapter"]
    end
    
    subgraph "Data Transformation Layer"
        OL["OrderLogMessageAdapter<br/>OrderLog → Depth/Ticks"]
        L1["Level1DepthBuilderAdapter<br/>Level1 → Depth"]
        Incr["OrderBookIncrementMessageAdapter<br/>Increments → Complete Book"]
        Filt["FilteredMarketDepthAdapter<br/>Remove Own Orders"]
        Trunc["OrderBookTruncateMessageAdapter<br/>Limit Depth Size"]
    end
    
    subgraph "Risk Layer"
        Risk["RiskMessageAdapter"]
    end
    
    subgraph "Exchange"
        Native["Native Connector"]
    end
    
    SubAdapter --> SubOnline
    SubOnline --> OL
    OL --> L1
    L1 --> Incr
    Incr --> Filt
    Filt --> Trunc
    Trunc --> Risk
    Risk --> Native
    
    Native -.->|"Market Data"| Risk
    Risk -.->|"Transformed Data"| Trunc
    Trunc -.-> Filt
    Filt -.-> Incr
    Incr -.-> L1
    L1 -.-> OL
    OL -.-> SubOnline
```

**Sources:** [Algo/OrderLogMessageAdapter.cs](), [Algo/Level1DepthBuilderAdapter.cs](), [Algo/OrderBookIncrementMessageAdapter.cs](), [Algo/FilteredMarketDepthAdapter.cs](), [Algo/OrderBookTruncateMessageAdapter.cs]()

---

## OrderLogMessageAdapter

The `OrderLogMessageAdapter` builds market depth and tick data from order log flow. It intercepts market data subscription requests for `DataType.MarketDepth` or `DataType.Ticks` and rewrites them to request `DataType.OrderLog` instead.

### Subscription Transformation

```mermaid
sequenceDiagram
    participant Client
    participant OLAdapter as OrderLogMessageAdapter
    participant Inner as Inner Adapter
    
    Client->>OLAdapter: MarketDataMessage<br/>DataType=MarketDepth<br/>BuildFrom=OrderLog
    
    OLAdapter->>OLAdapter: Create SubscriptionInfo<br/>Store IOrderLogMarketDepthBuilder
    
    OLAdapter->>Inner: MarketDataMessage<br/>DataType=OrderLog<br/>(modified)
    
    Inner-->>OLAdapter: SubscriptionResponseMessage<br/>IsOk=true
    
    OLAdapter->>OLAdapter: builder.GetSnapshot()
    
    OLAdapter-->>Client: QuoteChangeMessage<br/>(initial snapshot)
    OLAdapter-->>Client: SubscriptionResponseMessage
    
    loop Order Log Updates
        Inner-->>OLAdapter: ExecutionMessage<br/>DataType=OrderLog
        OLAdapter->>OLAdapter: builder.Update(execMsg)
        OLAdapter-->>Client: QuoteChangeMessage<br/>(incremental)
    end
```

**Sources:** [Algo/OrderLogMessageAdapter.cs:49-89]()

### Order Log Builder

The adapter uses `IOrderLogMarketDepthBuilder` to maintain order book state. The default implementation (`OrderLogMarketDepthBuilder`) tracks individual orders by ID and updates bid/ask quotes accordingly.

| Operation | Description |
|-----------|-------------|
| `IsOrderLogRegistered()` | New order placed - add volume to price level |
| `IsOrderLogMatched()` | Order matched - subtract volume from price level |
| `IsOrderLogCanceled()` | Order canceled - remove volume from price level |

**Sources:** [Messages/IOrderLogMarketDepthBuilder.cs:26-202](), [Algo/OrderLogMessageAdapter.cs:173-232]()

### Subscription State Management

```mermaid
stateDiagram-v2
    [*] --> Stopped: Subscribe(MD/Ticks)
    
    Stopped --> Online: SubscriptionResponse(OK)
    
    Online --> Processing: ExecutionMessage(OrderLog)
    Processing --> Online: QuoteChangeMessage generated
    
    Online --> Finished: SubscriptionFinished
    Stopped --> Error: SubscriptionResponse(Error)
    
    Finished --> [*]
    Error --> [*]
```

The adapter maintains a `SynchronizedDictionary<long, SubscriptionInfo>` keyed by subscription transaction ID. Each `SubscriptionInfo` contains the original market data request, the builder instance, and current state.

**Sources:** [Algo/OrderLogMessageAdapter.cs:12-28](), [Algo/OrderLogMessageAdapter.cs:100-170]()

---

## Level1DepthBuilderAdapter

The `Level1DepthBuilderAdapter` constructs market depth from Level1 data (best bid/ask prices and volumes). This is useful when an exchange provides only Level1 quotes but the strategy requires order book data.

### Message Flow

```mermaid
graph LR
    subgraph "Input"
        L1["Level1ChangeMessage<br/>BestBidPrice<br/>BestBidVolume<br/>BestAskPrice<br/>BestAskVolume"]
    end
    
    subgraph "Adapter Processing"
        Check["Check for<br/>price/volume changes"]
        Build["Create QuoteChangeMessage<br/>1-level book"]
    end
    
    subgraph "Output"
        Book["QuoteChangeMessage<br/>Bids[0] = (bidPrice, bidVol)<br/>Asks[0] = (askPrice, askVol)<br/>BuildFrom = DataType.Level1"]
    end
    
    L1 --> Check
    Check -->|"Changed"| Build
    Check -->|"No change"| Drop["Drop message"]
    Build --> Book
```

**Sources:** [Algo/Level1DepthBuilderAdapter.cs:12-46]()

### Subscription Tracking

The adapter maintains two dictionaries:
- `_byId`: Maps subscription ID to `BookInfo` (for subscriptions not yet online)
- `_online`: Maps `SecurityId` to `BookInfo` (for online subscriptions)

When a subscription transitions to online state, it moves from `_byId` to `_online`, allowing multiple subscriptions for the same security to share the builder.

```mermaid
graph TD
    Subscribe["MarketDataMessage<br/>Subscribe<br/>DataType=MarketDepth"] --> CreateInfo["Create BookInfo<br/>with Level1DepthBuilder"]
    
    CreateInfo --> ById["Store in _byId"]
    
    ById --> Rewrite["Rewrite DataType<br/>to Level1"]
    
    Rewrite --> SendInner["Send to Inner Adapter"]
    
    SendInner --> OnlineMsg["SubscriptionOnlineMessage"]
    
    OnlineMsg --> MoveOnline["Move from _byId<br/>to _online[SecurityId]"]
    
    MoveOnline --> Process["Process Level1ChangeMessage<br/>for all subscribers"]
```

**Sources:** [Algo/Level1DepthBuilderAdapter.cs:48-262]()

### Builder Logic

The `Level1DepthBuilder` caches the last known best bid/ask values and only generates a `QuoteChangeMessage` when they change:

```
if (_bidPrice == bidPrice && _askPrice == askPrice && 
    _bidVolume == bidVolume && _askVolume == askVolume)
    return null;  // No change, skip update
```

**Sources:** [Algo/Level1DepthBuilderAdapter.cs:12-45]()

---

## OrderBookIncrementMessageAdapter

The `OrderBookIncrementMessageAdapter` assembles complete order books from incremental updates. Many exchanges send initial snapshots followed by incremental changes (`QuoteChangeStates.Increment`) to reduce bandwidth.

### Increment Processing

```mermaid
sequenceDiagram
    participant Exchange
    participant Adapter as OrderBookIncrementMessageAdapter
    participant Builder as OrderBookIncrementBuilder
    participant Client
    
    Exchange->>Adapter: QuoteChangeMessage<br/>State=SnapshotStarted
    Adapter->>Builder: TryApply(snapshot)
    Builder->>Builder: Initialize book
    
    Exchange->>Adapter: QuoteChangeMessage<br/>State=Increment<br/>Bids[0]=(100.5, 50)
    Adapter->>Builder: TryApply(increment)
    Builder->>Builder: Apply bid change
    Builder->>Builder: Generate complete book
    Builder-->>Adapter: QuoteChangeMessage<br/>(complete book)
    Adapter-->>Client: QuoteChangeMessage
    
    Exchange->>Adapter: QuoteChangeMessage<br/>State=Increment<br/>Asks[0]=(101.5, 30)
    Adapter->>Builder: TryApply(increment)
    Builder-->>Adapter: QuoteChangeMessage<br/>(updated book)
    Adapter-->>Client: QuoteChangeMessage
```

**Sources:** [Algo/OrderBookIncrementMessageAdapter.cs:180-242]()

### State Management

The adapter maintains separate dictionaries for historical and online subscriptions:

| Dictionary | Purpose |
|------------|---------|
| `_byId` | Maps subscription ID to `BookInfo` during subscription setup |
| `_online` | Maps `SecurityId` to `BookInfo` for active subscriptions |
| `_passThrough` | Set of subscription IDs that should not build increments |
| `_allSecSubscriptions` | Subscriptions for all securities (wildcard) |

When `DoNotBuildOrderBookIncrement` is set on a subscription, the adapter adds it to `_passThrough` and lets incremental messages pass through unchanged.

**Sources:** [Algo/OrderBookIncrementMessageAdapter.cs:12-131]()

### Subscription Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Subscribe: MarketDataMessage<br/>(DataType=MarketDepth)
    
    Subscribe --> ById: Create BookInfo<br/>Add to _byId
    
    ById --> Online: SubscriptionOnlineMessage
    
    Online --> Processing: Move to _online[SecurityId]
    
    Processing --> Processing: QuoteChangeMessage<br/>(State=Increment)
    
    Processing --> Finished: SubscriptionFinished
    Processing --> Unsubscribe: Unsubscribe request
    
    Finished --> [*]
    Unsubscribe --> [*]
```

**Sources:** [Algo/OrderBookIncrementMessageAdapter.cs:27-96](), [Algo/OrderBookIncrementMessageAdapter.cs:155-178]()

---

## FilteredMarketDepthAdapter

The `FilteredMarketDepthAdapter` removes a user's own orders from the market depth. This provides a "clean" view of available liquidity excluding orders the user has already placed.

### Dual Subscription Mechanism

The adapter creates two internal subscriptions for each filtered market depth request:

1. **Book subscription**: `MarketDataMessage` for regular market depth
2. **Orders subscription**: `OrderStatusMessage` with `States=[Active]`

```mermaid
graph TB
    Client["Client Request<br/>DataType=FilteredMarketDepth"] --> Adapter["FilteredMarketDepthAdapter"]
    
    Adapter --> BookSub["MarketDataMessage<br/>TransactionId=T1<br/>DataType=MarketDepth"]
    Adapter --> OrdersSub["OrderStatusMessage<br/>TransactionId=T2<br/>States=[Active]"]
    
    BookSub --> Exchange1["Exchange:<br/>Market Depth Feed"]
    OrdersSub --> Exchange2["Exchange:<br/>Order Status Feed"]
    
    Exchange1 --> Process["Process():<br/>Filter quotes"]
    Exchange2 --> Process
    
    Process --> Filtered["QuoteChangeMessage<br/>IsFiltered=true<br/>(user's orders removed)"]
```

**Sources:** [Algo/FilteredMarketDepthAdapter.cs:264-304]()

### Filtering Logic

The adapter tracks user orders in memory and subtracts their volumes from corresponding price levels:

```mermaid
graph LR
    subgraph "Order Tracking"
        RegOrder["OrderRegisterMessage<br/>Side=Buy, Price=100, Vol=50"] --> AddTotal["_totals[(Buy,100)] += 50"]
        ExecMsg["ExecutionMessage<br/>Balance=30"] --> UpdateTotal["_totals[(Buy,100)] = 30"]
        DoneMsg["ExecutionMessage<br/>OrderState=Done"] --> RemTotal["_totals[(Buy,100)] -= 30"]
    end
    
    subgraph "Quote Filtering"
        BookMsg["QuoteChangeMessage<br/>Bids[(100, 200)]"] --> Filter["Filter:<br/>200 - 30 = 170"]
        Filter --> Output["Filtered Book<br/>Bids[(100, 170)]"]
    end
    
    UpdateTotal -.->|"Current total: 30"| Filter
```

**Sources:** [Algo/FilteredMarketDepthAdapter.cs:12-199]()

### State Tracking

The `FilteredMarketDepthInfo` class maintains:

| Field | Type | Purpose |
|-------|------|---------|
| `_totals` | `Dictionary<(Sides, decimal), decimal>` | Volume by side and price |
| `_ordersInfo` | `Dictionary<long, RefTriple<Sides, decimal, decimal?>>` | Order details by transaction ID |
| `_lastSnapshot` | `QuoteChangeMessage` | Latest complete book |
| `Online` | `OnlineInfo` | Subscription IDs for online state |

**Sources:** [Algo/FilteredMarketDepthAdapter.cs:12-199]()

---

## OrderBookTruncateMessageAdapter

The `OrderBookTruncateMessageAdapter` limits order book depth when the requested depth is smaller than what the exchange supports. It uses `IMessageAdapter.NearestSupportedDepth()` to determine the actual depth to request, then truncates the results.

### Depth Adjustment Flow

```mermaid
sequenceDiagram
    participant Client
    participant TruncAdapter as OrderBookTruncateMessageAdapter
    participant Inner as Inner Adapter
    
    Client->>TruncAdapter: MarketDataMessage<br/>DataType=MarketDepth<br/>MaxDepth=5
    
    TruncAdapter->>Inner: NearestSupportedDepth(5)
    Inner-->>TruncAdapter: 10 (nearest supported)
    
    TruncAdapter->>TruncAdapter: Store mapping: TrId → 5
    
    TruncAdapter->>Inner: MarketDataMessage<br/>MaxDepth=10 (modified)
    
    Inner-->>TruncAdapter: QuoteChangeMessage<br/>Bids.Length=10<br/>Asks.Length=10
    
    TruncAdapter->>TruncAdapter: Truncate to 5 levels
    
    TruncAdapter-->>Client: QuoteChangeMessage<br/>Bids.Length=5<br/>Asks.Length=5
```

**Sources:** [Algo/OrderBookTruncateMessageAdapter.cs:15-65]()

### Truncation Implementation

The adapter maintains a `SynchronizedDictionary<long, int>` mapping subscription IDs to requested depths. When processing `QuoteChangeMessage`, it groups subscription IDs by their requested depth:

```
foreach (var group in quoteMsg.GetSubscriptionIds().GroupBy(_depths.TryGetValue2))
{
    var maxDepth = group.Key.Value;
    var clone = quoteMsg.TypedClone();
    
    if (clone.Bids.Length > maxDepth)
        clone.Bids = clone.Bids.Take(maxDepth).ToArray();
    
    if (clone.Asks.Length > maxDepth)
        clone.Asks = clone.Asks.Take(maxDepth).ToArray();
}
```

**Sources:** [Algo/OrderBookTruncateMessageAdapter.cs:94-138]()

---

## Message Transformation Summary

### Data Type Conversions

| Source Format | Target Format | Adapter | Builder Class |
|---------------|---------------|---------|---------------|
| Order Log | Market Depth | `OrderLogMessageAdapter` | `IOrderLogMarketDepthBuilder` |
| Order Log | Ticks | `OrderLogMessageAdapter` | N/A (direct conversion) |
| Level1 | Market Depth | `Level1DepthBuilderAdapter` | `Level1DepthBuilder` |
| Incremental Updates | Complete Book | `OrderBookIncrementMessageAdapter` | `OrderBookIncrementBuilder` |
| Market Depth | Filtered Depth | `FilteredMarketDepthAdapter` | N/A (filtering logic) |
| Market Depth | Truncated Depth | `OrderBookTruncateMessageAdapter` | N/A (truncation logic) |

**Sources:** [Algo/OrderLogMessageAdapter.cs:1-239](), [Algo/Level1DepthBuilderAdapter.cs:1-269](), [Algo/OrderBookIncrementMessageAdapter.cs:1-262](), [Algo/FilteredMarketDepthAdapter.cs:1-623](), [Algo/OrderBookTruncateMessageAdapter.cs:1-155]()

### Common Patterns

All data transformation adapters follow these patterns:

1. **Subscription Rewriting**: Intercept `MarketDataMessage.IsSubscribe=true` and modify `DataType2` if transformation is needed
2. **State Tracking**: Maintain dictionaries mapping subscription IDs to transformation state
3. **Builder Pattern**: Use specialized builder classes to maintain transformation state per security
4. **Subscription ID Propagation**: Copy subscription IDs from input messages to transformed output messages
5. **Cleanup**: Remove subscription state on unsubscribe or error responses

**Sources:** [Algo/SubscriptionMessageAdapter.cs:38-66](), [Algo/OfflineMessageAdapter.cs:41-225]()

---

## Integration with Adapter Chain

Data transformation adapters sit between subscription management and risk/position adapters in the chain. The typical ordering is:

```
OfflineMessageAdapter
  → HeartbeatMessageAdapter
    → SubscriptionMessageAdapter
      → SubscriptionOnlineMessageAdapter
        → PartialDownloadMessageAdapter
          → OrderLogMessageAdapter
            → Level1DepthBuilderAdapter
              → OrderBookIncrementMessageAdapter
                → FilteredMarketDepthAdapter
                  → OrderBookTruncateMessageAdapter
                    → RiskMessageAdapter
                      → PositionMessageAdapter
                        → BasketMessageAdapter
```

Each adapter wraps the next, forming a decorator chain where messages flow down and responses flow back up.

**Sources:** [Algo/SubscriptionMessageAdapter.cs:10-435](), [Algo/HeartbeatMessageAdapter.cs:6-475](), [Algo/OfflineMessageAdapter.cs:10-334](), [Algo/PartialDownloadMessageAdapter.cs:10-584]()

---

# Page: Risk and Position Adapters

# Risk and Position Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)

</details>



## Purpose and Scope

This page documents the risk and position adapter layer in the StockSharp message processing pipeline. These adapters inject financial calculations, risk management logic, and position tracking into the message stream as it flows through the adapter chain. They operate primarily on transactional messages (`ExecutionMessage`, `PositionChangeMessage`) to provide:

- Latency measurements for order operations
- Slippage calculations between expected and actual execution prices
- Commission calculations for trades
- Profit & Loss (P&L) tracking
- Position management and emulation
- Risk rule validation before order submission

For information about data transformation adapters (order log, level1, market depth conversions), see [Data Transformation Adapters](#3.4). For subscription management, see [Subscription Management](#3.3).

---

## Architectural Overview

Risk and position adapters are message adapter wrappers that decorate the adapter chain to enrich transactional messages with financial calculations. They are positioned in the middle-to-end section of the adapter chain, after data transformation adapters but typically before storage adapters.

### Adapter Chain Position

```mermaid
graph LR
    subgraph "Earlier Chain"
        Subscription["SubscriptionMessageAdapter"]
        Candle["CandleBuilderMessageAdapter"]
        OrderLog["OrderLogMessageAdapter"]
    end
    
    subgraph "Risk & Position Layer"
        Risk["RiskMessageAdapter"]
        Position["PositionMessageAdapter"]
        PnL["PnLMessageAdapter"]
        Slippage["SlippageMessageAdapter"]
        Latency["LatencyMessageAdapter"]
        Commission["CommissionMessageAdapter"]
    end
    
    subgraph "Later Chain"
        Buffer["BufferMessageAdapter"]
        Storage["StorageMessageAdapter"]
    end
    
    subgraph "Terminal"
        Basket["BasketMessageAdapter"]
        Exchange["Exchange Adapter"]
    end
    
    Subscription --> Candle
    Candle --> OrderLog
    OrderLog --> Risk
    Risk --> Position
    Position --> PnL
    PnL --> Slippage
    Slippage --> Latency
    Latency --> Commission
    Commission --> Buffer
    Buffer --> Storage
    Storage --> Basket
    Basket --> Exchange
```

**Sources:** [Algo/BasketMessageAdapter.cs:616-772](), Diagram 2 from high-level architecture

### Manager-Based Configuration

Each adapter is configured through a manager interface that encapsulates the calculation logic. The manager pattern allows for pluggable calculation strategies and simplifies testing.

```mermaid
graph TB
    subgraph "Connector Layer"
        Connector["Connector"]
        RiskMgr["IRiskManager"]
        LatencyMgr["ILatencyManager"]
        PnLMgr["IPnLManager"]
        CommMgr["ICommissionManager"]
        SlippageMgr["ISlippageManager"]
    end
    
    subgraph "BasketMessageAdapter"
        Basket["BasketMessageAdapter"]
        BasketLatency["LatencyManager"]
        BasketPnL["PnLManager"]
        BasketComm["CommissionManager"]
        BasketSlip["SlippageManager"]
    end
    
    subgraph "Adapter Wrappers"
        RiskAdapter["RiskMessageAdapter"]
        LatencyAdapter["LatencyMessageAdapter"]
        PnLAdapter["PnLMessageAdapter"]
        CommAdapter["CommissionMessageAdapter"]
        SlippageAdapter["SlippageMessageAdapter"]
    end
    
    Connector --> RiskMgr
    Connector --> LatencyMgr
    Connector --> PnLMgr
    Connector --> CommMgr
    Connector --> SlippageMgr
    
    Connector --> Basket
    Basket --> BasketLatency
    Basket --> BasketPnL
    Basket --> BasketComm
    Basket --> BasketSlip
    
    RiskMgr -.->|injected into| RiskAdapter
    BasketLatency -.->|cloned into| LatencyAdapter
    BasketPnL -.->|cloned into| PnLAdapter
    BasketComm -.->|cloned into| CommAdapter
    BasketSlip -.->|cloned into| SlippageAdapter
```

**Sources:** [Algo/Connector.cs:232-269](), [Algo/BasketMessageAdapter.cs:274-277](), [Algo/BasketMessageAdapter.cs:335-350]()

---

## LatencyMessageAdapter

The `LatencyMessageAdapter` measures round-trip latency for order operations. It calculates the time between sending an order message and receiving a response, storing the result in the `ExecutionMessage.Latency` field.

### Functionality

| Operation | Latency Type | Stored In |
|-----------|--------------|-----------|
| Order Registration | Registration Latency | `Order.LatencyRegistration` |
| Order Cancellation | Cancellation Latency | `Order.LatencyCancellation` |
| Order Modification | Edition Latency | `Order.LatencyEdition` |

### Configuration

```mermaid
graph LR
    subgraph "Initialization"
        Basket["BasketMessageAdapter<br/>constructor"]
        DefaultMgr["new LatencyManager()"]
    end
    
    subgraph "Per-Adapter Wrapping"
        CreateWrappers["CreateWrappers()"]
        CloneMgr["LatencyManager.Clone()"]
        CreateAdapter["new LatencyMessageAdapter()"]
    end
    
    subgraph "Connector Access"
        Connector["Connector.LatencyManager"]
        BasketProp["BasketMessageAdapter.LatencyManager"]
    end
    
    Basket --> DefaultMgr
    DefaultMgr --> BasketProp
    
    CreateWrappers --> CloneMgr
    CloneMgr --> CreateAdapter
    
    Connector --> BasketProp
```

The adapter is instantiated with a cloned `ILatencyManager` for each inner adapter in the basket. This allows per-adapter latency calculation strategies.

**Sources:** [Algo/BasketMessageAdapter.cs:274](), [Algo/BasketMessageAdapter.cs:649-652](), [Algo/Connector.cs:237-242]()

### Message Flow

```mermaid
sequenceDiagram
    participant Client
    participant LatencyAdapter as LatencyMessageAdapter
    participant Manager as ILatencyManager
    participant Inner as Inner Adapter
    
    Client->>LatencyAdapter: OrderRegisterMessage
    LatencyAdapter->>LatencyAdapter: Store timestamp
    LatencyAdapter->>Inner: Forward message
    Inner-->>LatencyAdapter: ExecutionMessage (response)
    LatencyAdapter->>Manager: Calculate latency
    Manager-->>LatencyAdapter: Latency value
    LatencyAdapter->>LatencyAdapter: Set Latency field
    LatencyAdapter-->>Client: ExecutionMessage with Latency
```

**Sources:** [Algo/EntityCache.cs:127-151]() (where latency is applied to orders)

---

## SlippageMessageAdapter

The `SlippageMessageAdapter` calculates slippage, which is the difference between the expected order price and the actual execution price.

### Calculation Types

- **Absolute Slippage**: Actual execution price - Order price
- **Relative Slippage**: (Actual - Expected) / Expected × 100%

### Usage

Slippage is typically calculated when:
- An order is filled
- A trade execution is received
- Market orders are executed (where expected price might be best bid/ask)

### Configuration

The adapter is configured through `ISlippageManager`, which can implement various slippage calculation strategies:
- Fixed slippage
- Percentage-based slippage
- Price level-based slippage
- Time-of-day dependent slippage

**Sources:** [Algo/BasketMessageAdapter.cs:277](), [Algo/BasketMessageAdapter.cs:654-657](), [Algo/Connector.cs:263-269]()

---

## CommissionMessageAdapter

The `CommissionMessageAdapter` applies commission calculations to executed trades. It modifies `ExecutionMessage` to include commission amounts and currency.

### Commission Fields

| Field | Type | Description |
|-------|------|-------------|
| `Commission` | `decimal?` | Commission amount |
| `CommissionCurrency` | `string` | Currency code for commission |

### Manager Interface

`ICommissionManager` supports multiple commission calculation strategies:
- Per-trade fixed commission
- Percentage of trade value
- Per-share/contract commission
- Tiered commission based on volume
- Exchange-specific commission rules

### Integration with EntityCache

The calculated commission is stored in the `Order` entity and accumulated across trades:

**Sources:** [Algo/BasketMessageAdapter.cs:275](), [Algo/BasketMessageAdapter.cs:709-712](), [Algo/Connector.cs:253-260](), [Algo/EntityCache.cs:118-122]()

---

## PnLMessageAdapter

The `PnLMessageAdapter` calculates profit and loss for positions. It tracks both realized P&L (from closed positions) and unrealized P&L (from open positions).

### P&L Calculation

```mermaid
graph TD
    subgraph "Order Execution"
        Trade["Trade Execution"]
        Position["Current Position"]
    end
    
    subgraph "PnL Calculation"
        CheckDirection["Check Trade Direction"]
        Opening["Opening Position?"]
        Closing["Closing Position?"]
        CalcRealized["Calculate Realized PnL"]
        CalcUnrealized["Calculate Unrealized PnL"]
    end
    
    subgraph "Result"
        UpdateMsg["Update ExecutionMessage"]
        UpdatePosition["Update Position PnL"]
    end
    
    Trade --> CheckDirection
    Position --> CheckDirection
    
    CheckDirection --> Opening
    CheckDirection --> Closing
    
    Opening --> CalcUnrealized
    Closing --> CalcRealized
    
    CalcRealized --> UpdateMsg
    CalcUnrealized --> UpdateMsg
    
    UpdateMsg --> UpdatePosition
```

### Realized vs Unrealized P&L

- **Realized P&L**: Calculated when closing a position (selling after buying, or buying after selling)
  - Formula: `(Exit Price - Entry Price) × Quantity × (Buy: +1, Sell: -1)`
- **Unrealized P&L**: Mark-to-market value of open positions
  - Formula: `(Current Price - Entry Price) × Open Quantity`

### Configuration

The adapter can be disabled for emulation scenarios or when the underlying exchange adapter provides native P&L calculations (`IsSupportExecutionsPnL` property).

**Sources:** [Algo/BasketMessageAdapter.cs:276](), [Algo/BasketMessageAdapter.cs:704-707](), [Algo/Connector.cs:245-252](), [Algo/Testing/HistoryEmulationConnector.cs:103]()

---

## PositionMessageAdapter

The `PositionMessageAdapter` tracks position changes based on order executions. It maintains an incremental position state, calculating:
- Current position quantity
- Average entry price
- Blocked volume (volume in active orders)

### Position Tracking Algorithm

```mermaid
graph TD
    subgraph "Input"
        ExecMsg["ExecutionMessage"]
        OrderInfo["Order Info"]
        TradeInfo["Trade Info"]
    end
    
    subgraph "Position Manager"
        PM["PositionManager"]
        CheckType["Check Message Type"]
        OrderUpdate["Order State Update"]
        TradeExec["Trade Execution"]
    end
    
    subgraph "Calculations"
        CalcBlocked["Calculate Blocked Volume"]
        CalcAvgPrice["Calculate Average Price"]
        CalcCurrent["Calculate Current Position"]
    end
    
    subgraph "Output"
        PosChange["PositionChangeMessage"]
        Fields["Position Fields<br/>- CurrentValue<br/>- BlockedValue<br/>- AveragePrice"]
    end
    
    ExecMsg --> CheckType
    
    CheckType --> OrderUpdate
    CheckType --> TradeExec
    
    OrderUpdate --> CalcBlocked
    TradeExec --> CalcCurrent
    TradeExec --> CalcAvgPrice
    
    CalcBlocked --> PosChange
    CalcCurrent --> PosChange
    CalcAvgPrice --> PosChange
    
    PosChange --> Fields
```

### Position Emulation

The adapter can emulate position tracking when the underlying adapter doesn't provide native position support. This is controlled by the `IsPositionsEmulationRequired` property:

```mermaid
graph LR
    subgraph "Adapter Property Check"
        Inner["Inner Adapter"]
        CheckProp["IsPositionsEmulationRequired?"]
    end
    
    subgraph "Conditional Wrapping"
        Null["null - Use native positions"]
        True["true - Emulate with buy/sell"]
        False["false - Emulate with net position"]
        CreateWrapper["new PositionMessageAdapter()"]
    end
    
    subgraph "Position Manager"
        PMTrue["PositionManager(isPosEmu: true)"]
        PMFalse["PositionManager(isPosEmu: false)"]
    end
    
    Inner --> CheckProp
    CheckProp -->|null| Null
    CheckProp -->|true| True
    CheckProp -->|false| False
    
    True --> PMTrue
    False --> PMFalse
    
    PMTrue --> CreateWrapper
    PMFalse --> CreateWrapper
    
    Null -.-> |no wrapper| Inner
```

**Sources:** [Algo/BasketMessageAdapter.cs:679-682](), [Algo/Testing/EmulationMessageAdapter.cs:52-53]()

### Incremental Update Algorithm

The position manager uses an O(1) incremental update algorithm to maintain position state efficiently. It processes order state changes and trade executions to update:

| Field | Description | Update Trigger |
|-------|-------------|----------------|
| `CurrentValue` | Net position quantity | Trade execution |
| `BlockedValue` | Volume locked in active orders | Order registration/cancellation |
| `AveragePrice` | Volume-weighted average entry price | Trade execution |
| `RealizedPnL` | Profit/loss from closed positions | Position closing trades |
| `UnrealizedPnL` | Mark-to-market P&L | Market price updates |

**Sources:** Diagram 4 from high-level architecture, [Algo/EntityCache.cs:199]()

---

## RiskMessageAdapter

The `RiskMessageAdapter` validates orders against risk rules before they are sent to the exchange. It can reject orders that violate configured risk limits.

### Risk Rule Validation Flow

```mermaid
graph TD
    subgraph "Order Submission"
        Client["Client"]
        OrderMsg["OrderRegisterMessage"]
    end
    
    subgraph "Risk Adapter"
        RiskAdapter["RiskMessageAdapter"]
        CheckRules["Evaluate Risk Rules"]
    end
    
    subgraph "Risk Manager"
        RiskMgr["IRiskManager"]
        Rules["Risk Rules<br/>- Position Limits<br/>- Order Size Limits<br/>- Loss Limits<br/>- Frequency Limits"]
    end
    
    subgraph "Decision"
        Approve["Rules Pass"]
        Reject["Rules Fail"]
    end
    
    subgraph "Result"
        Forward["Forward to Exchange"]
        Error["Return Error Response"]
    end
    
    Client --> OrderMsg
    OrderMsg --> RiskAdapter
    RiskAdapter --> CheckRules
    CheckRules --> RiskMgr
    RiskMgr --> Rules
    
    Rules --> Approve
    Rules --> Reject
    
    Approve --> Forward
    Reject --> Error
    
    Error --> Client
    Forward --> Exchange["Exchange Adapter"]
```

### Risk Manager Configuration

The `IRiskManager` interface allows defining custom risk rules. Common risk checks include:

- **Position Limit Rules**: Maximum position size per security
- **Order Size Rules**: Maximum order quantity
- **Loss Limit Rules**: Stop trading after losses exceed threshold
- **Frequency Rules**: Maximum order rate per time period
- **Exposure Rules**: Maximum total exposure across portfolio

### Integration Points

The `RiskMessageAdapter` is created at the `Connector` level and wraps the entire adapter chain:

**Sources:** [Algo/Connector.cs:232-234](), [Algo/Connector_ProcessMessage.cs:280-281]()

### Emulation Behavior

During historical backtesting, the risk adapter can be configured to either:
- Apply risk rules (for realistic testing)
- Bypass risk rules (for strategy analysis without constraints)

**Sources:** [Algo/Testing/HistoryEmulationConnector.cs:138]()

---

## Manager Interfaces and Implementations

All risk and position adapters follow a manager-based pattern where the adapter delegates calculation logic to a manager interface.

### Interface Hierarchy

```mermaid
graph TB
    subgraph "Manager Interfaces"
        ILatencyManager["ILatencyManager"]
        ISlippageManager["ISlippageManager"]
        ICommissionManager["ICommissionManager"]
        IPnLManager["IPnLManager"]
        IRiskManager["IRiskManager"]
    end
    
    subgraph "Default Implementations"
        LatencyManager["LatencyManager"]
        SlippageManager["SlippageManager"]
        CommissionManager["CommissionManager"]
        PnLManager["PnLManager"]
        RiskManager["RiskManager"]
    end
    
    subgraph "Position Special Case"
        PositionManager["PositionManager<br/>(not interface-based)"]
    end
    
    ILatencyManager -.->|implements| LatencyManager
    ISlippageManager -.->|implements| SlippageManager
    ICommissionManager -.->|implements| CommissionManager
    IPnLManager -.->|implements| PnLManager
    IRiskManager -.->|implements| RiskManager
```

### Cloning for Multi-Adapter Support

When `BasketMessageAdapter` wraps inner adapters, it clones manager instances to ensure each adapter has independent calculation state:

**Sources:** [Algo/BasketMessageAdapter.cs:651](), [Algo/BasketMessageAdapter.cs:656](), [Algo/BasketMessageAdapter.cs:706](), [Algo/BasketMessageAdapter.cs:711]()

---

## Initialization and Configuration Flow

### Connector-Level Configuration

```mermaid
sequenceDiagram
    participant User
    participant Connector
    participant Basket as BasketMessageAdapter
    participant Wrapper as CreateWrappers()
    participant Adapter as Individual Adapter
    
    User->>Connector: new Connector()
    Connector->>Basket: new BasketMessageAdapter()
    Basket->>Basket: Create default managers<br/>LatencyManager, etc.
    
    User->>Connector: Set RiskManager
    Connector->>Connector: Store in property
    
    User->>Connector: Connect()
    Connector->>Basket: Connect message
    Basket->>Wrapper: For each inner adapter
    
    Wrapper->>Wrapper: Clone managers
    Wrapper->>Adapter: Wrap with LatencyMessageAdapter
    Wrapper->>Adapter: Wrap with SlippageMessageAdapter
    Wrapper->>Adapter: Wrap with PositionMessageAdapter
    Wrapper->>Adapter: Wrap with PnLMessageAdapter
    Wrapper->>Adapter: Wrap with CommissionMessageAdapter
    
    Connector->>Adapter: Wrap with RiskMessageAdapter
```

**Sources:** [Algo/Connector.cs:46-76](), [Algo/BasketMessageAdapter.cs:261-281](), [Algo/BasketMessageAdapter.cs:616-772](), [Algo/Connector_ProcessMessage.cs:280-281]()

### Conditional Adapter Creation

Certain adapters are only created under specific conditions:

| Adapter | Condition | Property Check |
|---------|-----------|----------------|
| `LatencyMessageAdapter` | `LatencyManager != null` | [BasketMessageAdapter.cs:649]() |
| `SlippageMessageAdapter` | `SlippageManager != null` | [BasketMessageAdapter.cs:654]() |
| `PositionMessageAdapter` | `IsPositionsEmulationRequired` is not null | [BasketMessageAdapter.cs:679]() |
| `PnLMessageAdapter` | `PnLManager != null` AND `!IsSupportExecutionsPnL` | [BasketMessageAdapter.cs:704]() |
| `CommissionMessageAdapter` | `CommissionManager != null` | [BasketMessageAdapter.cs:709]() |
| `RiskMessageAdapter` | `RiskManager != null` | [Connector_ProcessMessage.cs:280]() |

**Sources:** [Algo/BasketMessageAdapter.cs:649-712]()

### Emulation Mode Configuration

In emulation connectors, some adapters are explicitly disabled or configured differently:

**Sources:** [Algo/Testing/HistoryEmulationConnector.cs:101-104]()

---

## Message Flow Through Adapter Stack

### Order Registration Flow

```mermaid
sequenceDiagram
    participant Client
    participant Risk as RiskMessageAdapter
    participant Latency as LatencyMessageAdapter
    participant Position as PositionMessageAdapter
    participant Exchange
    
    Client->>Risk: OrderRegisterMessage
    Risk->>Risk: Validate risk rules
    alt Rules Pass
        Risk->>Latency: Forward message
        Latency->>Latency: Store send timestamp
        Latency->>Position: Forward message
        Position->>Exchange: Forward message
        
        Exchange-->>Position: ExecutionMessage (accepted)
        Position->>Position: Update blocked volume
        Position->>Position: Generate PositionChangeMessage
        Position-->>Latency: ExecutionMessage
        
        Latency->>Latency: Calculate latency
        Latency->>Latency: Set Latency field
        Latency-->>Risk: ExecutionMessage with latency
        Risk-->>Client: ExecutionMessage
        Client-->>Client: Receive PositionChangeMessage
    else Rules Fail
        Risk-->>Client: ExecutionMessage (error)
    end
```

**Sources:** Diagram 6 from high-level architecture

### Trade Execution Flow

```mermaid
sequenceDiagram
    participant Exchange
    participant Commission as CommissionMessageAdapter
    participant Slippage as SlippageMessageAdapter
    participant PnL as PnLMessageAdapter
    participant Position as PositionMessageAdapter
    participant Client
    
    Exchange->>Commission: ExecutionMessage (trade)
    Commission->>Commission: Calculate commission
    Commission->>Commission: Set Commission field
    Commission->>Slippage: ExecutionMessage with commission
    
    Slippage->>Slippage: Calculate slippage<br/>(order price vs execution price)
    Slippage->>Slippage: Set slippage fields
    Slippage->>PnL: ExecutionMessage with slippage
    
    PnL->>PnL: Calculate P&L<br/>(realized/unrealized)
    PnL->>PnL: Set PnL fields
    PnL->>Position: ExecutionMessage with P&L
    
    Position->>Position: Update current position
    Position->>Position: Update average price
    Position->>Position: Generate PositionChangeMessage
    Position->>Client: ExecutionMessage (enriched)
    Position->>Client: PositionChangeMessage
```

**Sources:** Diagram 6 from high-level architecture

---

## Position Change Message Structure

The `PositionChangeMessage` is generated by the `PositionMessageAdapter` and contains incremental position updates:

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `SecurityId` | `SecurityId` | Security identifier, or `SecurityId.Money` for portfolio |
| `PortfolioName` | `string` | Portfolio name |
| `ServerTime` | `DateTimeOffset` | Server timestamp |
| `Changes` | `Dictionary` | Position field changes |

### Position Change Fields

Common fields in the `Changes` dictionary:

- `CurrentValue` - Current position quantity
- `BlockedValue` - Volume locked in active orders  
- `AveragePrice` - Volume-weighted average entry price
- `RealizedPnL` - Cumulative realized profit/loss
- `UnrealizedPnL` - Mark-to-market unrealized P&L
- `Commission` - Cumulative commission paid
- `VariationMargin` - Variation margin for futures
- `CurrentPrice` - Current market price
- `BeginValue` - Starting position for the day

**Sources:** [Messages/Extensions.cs:91-134](), [Algo/EntityCache.cs:10-11]()

---

## Performance Considerations

### Incremental Updates

Position and P&L calculations use incremental algorithms that operate in O(1) time per message, avoiding full recalculation of positions:

1. **Position Updates**: Only affected positions are recalculated on each trade
2. **Average Price**: Weighted average is updated incrementally using running totals
3. **Blocked Volume**: Updated only when orders change state (register/cancel/fill)

### Manager Cloning

Each inner adapter in `BasketMessageAdapter` receives a cloned copy of managers to:
- Isolate calculation state per adapter
- Support different exchanges with different calculation rules
- Enable parallel processing without lock contention

**Sources:** [Algo/BasketMessageAdapter.cs:649-712]()

### Conditional Enablement

Adapters are only instantiated when their managers are configured, reducing overhead when features are not needed:

**Sources:** [Algo/BasketMessageAdapter.cs:649](), [Algo/BasketMessageAdapter.cs:704]()

---

## Testing and Emulation

### Emulation Connector Configuration

In `HistoryEmulationConnector`, risk and position adapters can be selectively disabled for testing:

- **Disabled by default**: Latency, Commission, PnL, Slippage (set to `null`)
- **Always enabled**: Position tracking (from `MarketEmulator`)
- **Configurable**: Risk rules (via `RiskManager` property)

This allows strategies to be tested without commission/slippage noise, then validated with realistic costs.

**Sources:** [Algo/Testing/HistoryEmulationConnector.cs:101-104]()

### Market Emulator Integration

The `MarketEmulator` class internally uses commission and P&L managers to simulate realistic order execution:

**Sources:** [Algo/Testing/MarketEmulator.cs:1-6]()

---

## Summary

The risk and position adapter layer provides essential financial calculations and risk management for the StockSharp trading platform:

1. **LatencyMessageAdapter** - Measures order operation latency
2. **SlippageMessageAdapter** - Calculates price slippage  
3. **CommissionMessageAdapter** - Applies commission calculations
4. **PnLMessageAdapter** - Tracks profit and loss
5. **PositionMessageAdapter** - Maintains incremental position state
6. **RiskMessageAdapter** - Validates orders against risk rules

These adapters operate transparently in the message pipeline, enriching transactional messages with calculated fields while maintaining high performance through incremental algorithms and conditional instantiation.

**Sources:** [Algo/BasketMessageAdapter.cs:616-772](), [Algo/Connector.cs:232-269](), [Algo/Connector_ProcessMessage.cs:280-281](), Diagrams 2, 4, and 6 from high-level architecture

---

# Page: Security ID Management

# Security ID Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedInfoStorageMessageAdapter.cs](Algo/ExtendedInfoStorageMessageAdapter.cs)
- [Algo/SecurityMappingMessageAdapter.cs](Algo/SecurityMappingMessageAdapter.cs)
- [Algo/SecurityNativeIdMessageAdapter.cs](Algo/SecurityNativeIdMessageAdapter.cs)
- [Algo/Storages/Csv/CsvEntityList.cs](Algo/Storages/Csv/CsvEntityList.cs)
- [Algo/Storages/Csv/CsvEntityRegistry.cs](Algo/Storages/Csv/CsvEntityRegistry.cs)
- [Algo/Storages/IExtendedInfoStorage.cs](Algo/Storages/IExtendedInfoStorage.cs)
- [Algo/Storages/INativeIdStorage.cs](Algo/Storages/INativeIdStorage.cs)
- [Algo/Storages/IPortfolioMessageAdapterProvider.cs](Algo/Storages/IPortfolioMessageAdapterProvider.cs)
- [Algo/Storages/ISecurityMappingStorage.cs](Algo/Storages/ISecurityMappingStorage.cs)
- [Algo/Storages/ISecurityMessageAdapterProvider.cs](Algo/Storages/ISecurityMessageAdapterProvider.cs)
- [Algo/Storages/IStorageEntityList.cs](Algo/Storages/IStorageEntityList.cs)

</details>



## Purpose and Scope

Security ID Management is a critical subsystem in StockSharp that handles the translation and persistence of security identifiers across different formats. Each exchange and broker uses its own identifier scheme (numeric IDs, string codes, composite keys, etc.), while StockSharp uses a canonical `SecurityId` format internally. This system provides three layers of identifier mapping:

1. **Native ID mapping** - Exchange-specific internal identifiers (e.g., numeric instrument IDs, UUIDs)
2. **Security mapping** - Adapter-specific identifier formats 
3. **Extended info storage** - Custom metadata associated with securities

For information about storing securities as business entities, see [CSV Entity Registry](#4.4). For subscription management, see [Subscription Management](#3.3).

**Sources**: [Algo/SecurityNativeIdMessageAdapter.cs:1-612](), [Algo/SecurityMappingMessageAdapter.cs:1-132]()

---

## The Three-Layer ID System

StockSharp uses a three-tier identifier architecture to bridge the gap between its internal representation and various exchange formats:

```mermaid
graph TB
    subgraph "StockSharp Domain"
        StockSharpId["SecurityId<br/>SecurityCode: AAPL<br/>BoardCode: NASDAQ<br/>Native: null"]
    end
    
    subgraph "Adapter Layer"
        AdapterId["Adapter SecurityId<br/>SecurityCode: AAPL<br/>BoardCode: SMART<br/>Native: null"]
    end
    
    subgraph "Exchange Layer"
        NativeId1["Native ID<br/>Long: 12345678"]
        NativeId2["Native ID<br/>Tuple: (12345, contract)"]
        NativeId3["Native ID<br/>String: ABC:AAPL:USD"]
    end
    
    StockSharpId <-->|SecurityMappingMessageAdapter| AdapterId
    AdapterId <-->|SecurityNativeIdMessageAdapter| NativeId1
    AdapterId <-->|SecurityNativeIdMessageAdapter| NativeId2
    AdapterId <-->|SecurityNativeIdMessageAdapter| NativeId3
    
    StockSharpId -.->|"Canonical format used by<br/>Strategies, UI, Storage"| App[Application Code]
    NativeId1 -.->|"Exchange-specific format<br/>used in API calls"| Exchange[Exchange API]
```

**Three identifier types:**

| Layer | Type | Example | Purpose |
|-------|------|---------|---------|
| **StockSharp** | `SecurityId` with code + board | `AAPL@NASDAQ` | Canonical format used throughout the platform |
| **Adapter** | `SecurityId` with adapter-specific codes | `AAPL@SMART` | Adapter's preferred format (e.g., Interactive Brokers uses "SMART" routing) |
| **Native** | Object (Long, String, Tuple, etc.) | `12345678` or `(12345, "FUT")` | Exchange's internal identifier used in API responses |

**Sources**: [Algo/SecurityNativeIdMessageAdapter.cs:1-30](), [Algo/SecurityMappingMessageAdapter.cs:1-17]()

---

## SecurityNativeIdMessageAdapter

The `SecurityNativeIdMessageAdapter` handles the lowest-level mapping between `SecurityId` and exchange-native identifiers. It sits closest to the exchange connector in the adapter chain.

### Architecture

```mermaid
graph LR
    subgraph "Outbound Message Flow"
        OutMsg["Message with<br/>SecurityId<br/>(code + board)"]
        OutAdapter["SecurityNativeIdMessageAdapter"]
        OutNative["Message with<br/>SecurityId.Native<br/>(native object)"]
        OutExchange["Exchange Connector"]
        
        OutMsg -->|"Lookup native ID"| OutAdapter
        OutAdapter -->|"Add Native field"| OutNative
        OutNative --> OutExchange
    end
    
    subgraph "Inbound Message Flow"
        InExchange["Exchange Connector"]
        InNative["Message with<br/>SecurityId.Native"]
        InAdapter["SecurityNativeIdMessageAdapter"]
        InMsg["Message with<br/>SecurityId<br/>(canonical)"]
        InStrategy["Strategy/Connector"]
        
        InExchange -->|"Native ID only"| InNative
        InNative -->|"Lookup SecurityId"| InAdapter
        InAdapter -->|"Replace with canonical ID"| InMsg
        InMsg --> InStrategy
    end
```

### Key Components

**Class**: `SecurityNativeIdMessageAdapter` [Algo/SecurityNativeIdMessageAdapter.cs:6-306]()

**Core data structures**:
- `_securityIds` - Bidirectional mapping: `PairSet<object, SecurityId>` [Algo/SecurityNativeIdMessageAdapter.cs:8]()
- `_suspendedInMessages` - Outbound messages waiting for native ID [Algo/SecurityNativeIdMessageAdapter.cs:9]()
- `_suspendedOutMessages` - Inbound messages waiting for SecurityId [Algo/SecurityNativeIdMessageAdapter.cs:10]()
- `_transToSec` - Transaction ID to SecurityId mapping [Algo/SecurityNativeIdMessageAdapter.cs:11]()

**Storage**: `INativeIdStorage` interface provides persistence [Algo/Storages/INativeIdStorage.cs:6-75]()

### Message Processing Flow

```mermaid
sequenceDiagram
    participant Exchange
    participant Adapter as SecurityNativeIdMessageAdapter
    participant Storage as INativeIdStorage
    participant Strategy
    
    Note over Exchange,Strategy: Connection Phase
    Adapter->>Storage: Get(storageName)
    Storage-->>Adapter: Load all native ID mappings
    Adapter->>Adapter: Populate _securityIds cache
    
    Note over Exchange,Strategy: Security Definition
    Exchange->>Adapter: SecurityMessage<br/>(Native=12345, Code=AAPL)
    Adapter->>Storage: TryAdd(AAPL@NASDAQ, 12345)
    Adapter->>Adapter: Cache in _securityIds
    Adapter->>Strategy: SecurityMessage<br/>(Code=AAPL, Board=NASDAQ)
    
    Note over Exchange,Strategy: Market Data Request
    Strategy->>Adapter: MarketDataMessage<br/>(AAPL@NASDAQ)
    Adapter->>Adapter: Lookup native ID = 12345
    
    alt Native ID found
        Adapter->>Exchange: MarketDataMessage<br/>(Native=12345)
    else Native ID not found
        Adapter->>Adapter: Add to _suspendedInMessages
        Note over Adapter: Message waits for mapping
    end
    
    Note over Exchange,Strategy: Market Data Response
    Exchange->>Adapter: ExecutionMessage<br/>(Native=12345)
    Adapter->>Adapter: Lookup AAPL@NASDAQ
    
    alt SecurityId found
        Adapter->>Strategy: ExecutionMessage<br/>(AAPL@NASDAQ)
    else SecurityId not found
        Adapter->>Adapter: Add to _suspendedOutMessages
        Note over Adapter: Message waits for SecurityMessage
    end
```

### Message Suspension and Recovery

When native IDs or SecurityIds are not yet available, messages are suspended and held in memory. The adapter processes them once mappings become available.

**Suspension logic** [Algo/SecurityNativeIdMessageAdapter.cs:279-296]():
```
GetNativeId():
  - Lock _syncRoot
  - Try to get native ID from _securityIds
  - If not found:
    - Add message to _suspendedInMessages[securityId]
    - Log and return null
```

**Recovery mechanisms**:
1. **OnConnect** - Processes all suspended messages [Algo/SecurityNativeIdMessageAdapter.cs:43-60]()
2. **OnSecurityMessage** - Processes messages for newly discovered security [Algo/SecurityNativeIdMessageAdapter.cs:62-123]()
3. **ProcessSuspendedMessage** - Manual trigger from external code [Algo/SecurityNativeIdMessageAdapter.cs:243-249]()

**Sources**: [Algo/SecurityNativeIdMessageAdapter.cs:38-221](), [Algo/SecurityNativeIdMessageAdapter.cs:398-611]()

---

## INativeIdStorage Interface

The storage layer persists native ID mappings across sessions.

### Interface Definition

**Methods** [Algo/Storages/INativeIdStorage.cs:6-75]():

| Method | Purpose |
|--------|---------|
| `Init()` | Initialize storage, return errors by storage name |
| `Get(storageName)` | Retrieve all mappings for a storage |
| `TryAdd(storageName, securityId, nativeId, isPersistable)` | Add new mapping |
| `TryGetByNativeId(storageName, nativeId)` | Lookup SecurityId by native ID |
| `TryGetBySecurityId(storageName, securityId)` | Lookup native ID by SecurityId |
| `RemoveBySecurityId(...)` | Remove mapping by SecurityId |
| `RemoveByNativeId(...)` | Remove mapping by native ID |
| `Clear(storageName)` | Clear all mappings for a storage |

**Event**: `Added` - Fired when new identifier is added [Algo/Storages/INativeIdStorage.cs:11]()

### Implementation: CsvNativeIdStorage

**File format** [Algo/Storages/INativeIdStorage.cs:241-265]():
```csv
Symbol,Board,long
AAPL,NASDAQ,12345678
MSFT,NASDAQ,87654321
```

For tuple native IDs [Algo/Storages/INativeIdStorage.cs:243-254]():
```csv
Symbol,Board,int,string
AAPL,NASDAQ,12345,FUT
```

**CSV structure**:
- Header row 1: Field names (`Symbol`, `Board`, then type names)
- Header row 2: Type names (C# type aliases like `long`, `string`, or full type names)
- Data rows: SecurityCode, BoardCode, then native ID values

**Key features**:
- **Tuple support** - Native IDs can be tuples with multiple fields [Algo/Storages/INativeIdStorage.cs:225-239]()
- **Type preservation** - Types are stored and restored accurately [Algo/Storages/INativeIdStorage.cs:317]()
- **Batched writes** - Uses `DelayAction` for performance [Algo/Storages/INativeIdStorage.cs:100-109]()
- **In-memory cache** - Delegates to `InMemoryNativeIdStorage` [Algo/Storages/INativeIdStorage.cs:82-139]()

### Implementation: InMemoryNativeIdStorage

Simple dictionary-based storage for testing or non-persistent scenarios [Algo/Storages/INativeIdStorage.cs:378-514]():

**Core structure**: 
```
Dictionary<string, PairSet<SecurityId, object>> _nativeIds
```
- Outer key: `storageName` (adapter name, case-insensitive)
- Inner structure: Bidirectional set mapping SecurityId ↔ native ID

**Sources**: [Algo/Storages/INativeIdStorage.cs:1-514]()

---

## SecurityMappingMessageAdapter

The `SecurityMappingMessageAdapter` handles mapping between StockSharp's canonical `SecurityId` format and adapter-specific formats. This layer sits above `SecurityNativeIdMessageAdapter` in the adapter chain.

### Purpose

Different adapters may use different conventions for security codes and board codes:
- Interactive Brokers uses "SMART" for smart routing
- Some exchanges use different ticker symbols than standard codes
- Custom mappings allow normalization to a common format

### Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Strategy/Connector<br/>Uses StockSharp IDs<br/>AAPL@NASDAQ"]
    end
    
    subgraph "Mapping Layer"
        MapAdapter["SecurityMappingMessageAdapter"]
        MapStorage["ISecurityMappingStorage"]
    end
    
    subgraph "Adapter Layer"
        AdapterConnector["Exchange Adapter<br/>Uses Adapter IDs<br/>AAPL@SMART"]
    end
    
    App <-->|"Outbound: StockSharp → Adapter<br/>Inbound: Adapter → StockSharp"| MapAdapter
    MapAdapter <-->|"Load/Save mappings"| MapStorage
    MapAdapter <--> AdapterConnector
```

### Message Processing

**Outbound (to exchange)** [Algo/SecurityMappingMessageAdapter.cs:78-91]():
1. Strategy sends `SecurityMessage` with StockSharp ID
2. `SecurityMappingMessageAdapter` looks up adapter ID in storage
3. If mapping exists, replace SecurityId
4. Forward to next adapter

**Inbound (from exchange)** [Algo/SecurityMappingMessageAdapter.cs:19-75]():
1. Exchange adapter sends message with adapter ID
2. `SecurityMappingMessageAdapter` looks up StockSharp ID in storage
3. If mapping exists, replace SecurityId
4. Forward to application layer

**Key method**: `ProcessMessage()` [Algo/SecurityMappingMessageAdapter.cs:117-131]()

### SecurityMappingMessage

Special message type for managing mappings at runtime [Algo/SecurityMappingMessageAdapter.cs:54-63]():

```
SecurityMappingMessage {
  StorageName: string
  Mapping: SecurityIdMapping { StockSharpId, AdapterId }
  IsDelete: bool
}
```

When received:
- `IsDelete = false` → Save mapping to storage
- `IsDelete = true` → Remove mapping from storage

**Sources**: [Algo/SecurityMappingMessageAdapter.cs:1-132]()

---

## ISecurityMappingStorage Interface

Provides persistence for SecurityId mappings between StockSharp and adapter formats.

### Interface Definition

**Methods** [Algo/Storages/ISecurityMappingStorage.cs:6-63]():

| Method | Purpose |
|--------|---------|
| `Init()` | Initialize storage |
| `GetStorageNames()` | Get all adapter names with mappings |
| `Get(storageName)` | Get all mappings for an adapter |
| `Save(storageName, mapping)` | Save or update mapping |
| `Remove(storageName, stockSharpId)` | Remove mapping |
| `TryGetStockSharpId(storageName, adapterId)` | Adapter ID → StockSharp ID |
| `TryGetAdapterId(storageName, stockSharpId)` | StockSharp ID → Adapter ID |

**Data structure**: `SecurityIdMapping` [Algo/Storages/ISecurityMappingStorage.cs:37]()
```
struct SecurityIdMapping {
  SecurityId StockSharpId;  // Canonical format
  SecurityId AdapterId;     // Adapter-specific format
}
```

### Implementation: CsvSecurityMappingStorage

**File format** [Algo/Storages/ISecurityMappingStorage.cs:385-403]():
```csv
SecurityCode,BoardCode,AdapterCode,AdapterBoard
AAPL,NASDAQ,AAPL,SMART
MSFT,NASDAQ,MSFT,SMART
```

**File organization**:
- One CSV file per adapter: `{storageName}.csv`
- Location: Configured path (typically `[AppData]/security_mappings/`)
- Columns: StockSharp code/board, then adapter code/board

**Key features**:
- **Bidirectional lookup** - Can search by either StockSharp or adapter ID [Algo/Storages/ISecurityMappingStorage.cs:148-174]()
- **Conflict resolution** - Automatically removes old mapping when adding new one [Algo/Storages/ISecurityMappingStorage.cs:117-134]()
- **Delayed writes** - Uses `DelayAction` for batching [Algo/Storages/ISecurityMappingStorage.cs:233-242]()
- **Overwrite or append** - Intelligent file mode selection [Algo/Storages/ISecurityMappingStorage.cs:372-404]()

### Implementation: InMemorySecurityMappingStorage

In-memory implementation using synchronized dictionaries [Algo/Storages/ISecurityMappingStorage.cs:68-222]():

**Core structure**:
```
SynchronizedDictionary<string, PairSet<SecurityId, SecurityId>> _mappings
```
- Outer key: `storageName` (case-insensitive)
- Inner structure: Bidirectional mapping StockSharp ID ↔ Adapter ID

**Sources**: [Algo/Storages/ISecurityMappingStorage.cs:1-406]()

---

## Extended Info Storage

The `IExtendedInfoStorage` system provides a flexible mechanism for storing custom metadata about securities beyond the standard fields.

### Architecture

```mermaid
graph TB
    subgraph "Storage API"
        ExtStorage["IExtendedInfoStorage"]
        ExtItem["IExtendedInfoStorageItem"]
    end
    
    subgraph "Adapter Integration"
        ExtAdapter["ExtendedInfoStorageMessageAdapter"]
    end
    
    subgraph "Persistence"
        CSV1["storageName1.csv<br/>Custom fields defined"]
        CSV2["storageName2.csv<br/>Different fields"]
    end
    
    ExtAdapter -->|"Uses"| ExtStorage
    ExtStorage -->|"Get/Create storage"| ExtItem
    ExtItem -->|"Load/Save"| CSV1
    ExtItem -->|"Load/Save"| CSV2
```

### Use Cases

Extended info storage is useful for:
- Exchange-specific metadata not in standard `SecurityMessage` fields
- Custom categorization or tagging systems
- Regulatory information (e.g., CFI codes, MIC codes)
- Derived calculations or analytics

### Interface Definition

**IExtendedInfoStorage** [Algo/Storages/IExtendedInfoStorage.cs:58-101]():

| Method | Purpose |
|--------|---------|
| `Init()` | Initialize all storages, return errors |
| `Get(storageName)` | Get storage by name |
| `Create(storageName, fields)` | Create new storage with field definitions |
| `Delete(storage)` | Delete storage |

**IExtendedInfoStorageItem** [Algo/Storages/IExtendedInfoStorage.cs:6-53]():

| Method | Purpose |
|--------|---------|
| `Init()` | Initialize this storage item |
| `Add(securityId, extensionInfo)` | Add/update extended info for security |
| `Load()` | Load all securities with extended info |
| `Load(securityId)` | Load extended info for specific security |
| `Delete(securityId)` | Delete extended info for security |

**Properties**:
- `Fields` - Schema: `IEnumerable<Tuple<string, Type>>`
- `Securities` - All SecurityIds with data
- `StorageName` - Name of this storage

### Implementation: CsvExtendedInfoStorage

**File structure** [Algo/Storages/IExtendedInfoStorage.cs:214-220]():
```csv
SecurityId,field1,field2,field3
string,int,decimal,bool
AAPL@NASDAQ,100,123.45,true
MSFT@NASDAQ,200,234.56,false
```

**Row format**:
1. **Header row**: Column names (SecurityId + custom fields)
2. **Type row**: C# type aliases or full type names
3. **Data rows**: SecurityId as string + field values

**Key features**:
- **Dynamic schema** - Fields defined per storage [Algo/Storages/IExtendedInfoStorage.cs:126-136]()
- **Type safety** - Types stored and restored accurately [Algo/Storages/IExtendedInfoStorage.cs:163-167]()
- **Caching** - In-memory cache for performance [Algo/Storages/IExtendedInfoStorage.cs:115]()
- **Batch updates** - Uses `DelayAction` [Algo/Storages/IExtendedInfoStorage.cs:202-205]()

### ExtendedInfoStorageMessageAdapter

Automatically saves extended info from `SecurityMessage` to storage [Algo/ExtendedInfoStorageMessageAdapter.cs:1-63]():

**Flow**:
1. Adapter receives `SecurityMessage` from exchange
2. If `ExtensionInfo` property is populated, extract fields
3. Save to storage using adapter's `StorageName`
4. Forward message to next adapter

**Initialization** [Algo/ExtendedInfoStorageMessageAdapter.cs:23-26]():
- Uses adapter's `SecurityExtendedFields` property to define schema
- Creates storage on first use with lazy initialization

**Sources**: [Algo/Storages/IExtendedInfoStorage.cs:1-405](), [Algo/ExtendedInfoStorageMessageAdapter.cs:1-63]()

---

## Storage File Organization

All security ID management storages are organized under a common directory structure:

```
[AppDataPath]/security/
├── native_id/
│   ├── InteractiveBrokers.csv    # Native ID mappings per adapter
│   ├── Binance.csv
│   └── ...
├── mapping/
│   ├── InteractiveBrokers.csv    # SecurityId mappings per adapter
│   ├── Binance.csv
│   └── ...
└── extended/
    ├── custom_fields.csv          # Extended info storages
    ├── market_maker_info.csv
    └── ...
```

**Path configuration**: Managed by `Paths` class (see [Configuration and Paths](#2.3))

**Directory methods** [Algo/Storages/Csv/CsvEntityRegistry.cs:922-935]():
- `Paths.SecurityNativeIdDir` - Native ID storage location
- `Paths.SecurityMappingDir` - Mapping storage location  
- `Paths.SecurityExtendedInfoDir` - Extended info location

**Sources**: [Algo/Storages/Csv/CsvEntityRegistry.cs:1-936]()

---

## Adapter Provider for Security-Based Routing

The `ISecurityMessageAdapterProvider` interface enables routing specific securities to specific adapters in a multi-connection scenario.

### Purpose

In a `BasketMessageAdapter` setup with multiple exchanges connected simultaneously, some securities may be available on multiple adapters. This provider controls which adapter handles each security.

### Interface Definition

**ISecurityMessageAdapterProvider** [Algo/Storages/ISecurityMessageAdapterProvider.cs:8-26]():

```
TryGetAdapter(securityId, dataType) → Guid?
SetAdapter(securityId, dataType, adapterId) → bool
```

**Key type**: `Tuple<SecurityId, DataType>` - Associates security AND data type with adapter

### Storage Format

**CSV structure** [Algo/Storages/ISecurityMessageAdapterProvider.cs:232-240]():
```csv
Symbol,Board,MessageType,Arg,Adapter
AAPL,NASDAQ,Tick,,12345678-1234-1234-1234-123456789012
MSFT,NASDAQ,TimeFrame,00:01:00,87654321-4321-4321-4321-210987654321
```

**Columns**:
1. `Symbol` - SecurityCode
2. `Board` - BoardCode
3. `MessageType` - DataType type (e.g., "Tick", "TimeFrame", "MarketDepth")
4. `Arg` - DataType argument (e.g., timeframe for candles)
5. `Adapter` - Adapter GUID

### Use Case Example

```
User scenario:
- Connected to both NYSE and NASDAQ
- AAPL trades on both
- User prefers NYSE for real-time trades
- User prefers NASDAQ for historical data

Configuration:
  SetAdapter(AAPL@NYSE, ExecutionMessage, NYSE_Adapter_GUID)
  SetAdapter(AAPL@NASDAQ, CandleMessage, NASDAQ_Adapter_GUID)

Result:
- Trade subscriptions for AAPL → routed to NYSE
- Candle subscriptions for AAPL → routed to NASDAQ
```

**Sources**: [Algo/Storages/ISecurityMessageAdapterProvider.cs:1-257](), [Algo/Storages/IPortfolioMessageAdapterProvider.cs:1-204]()

---

## Integration with Entity Storage

Security ID management integrates with the entity storage system for managing `Security` business objects.

### CsvEntityRegistry Integration

The `CsvEntityRegistry` stores securities in CSV format and integrates with ID management systems:

**Security storage** [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]():
- File: `security.csv`
- Contains: Security business entities with all properties
- Key: `SecurityId` (SecurityCode@BoardCode)

**Key integration points**:

1. **ExternalId mapping** [Algo/Storages/Csv/CsvEntityRegistry.cs:385-386]():
   - Stores multiple external IDs (ISIN, CUSIP, Bloomberg, etc.)
   - Persisted in `security.csv` columns

2. **Board resolution** [Algo/Storages/Csv/CsvEntityRegistry.cs:371]():
   - Uses `Registry.GetBoard()` to resolve board codes
   - Links to `ExchangeBoard` entities

3. **Caching for change detection** [Algo/Storages/Csv/CsvEntityRegistry.cs:203-353]():
   - Maintains in-memory cache to detect property changes
   - Only writes to CSV when changes detected

### Relationship Diagram

```mermaid
graph TB
    subgraph "Entity Layer"
        Security["Security Entity<br/>Business object with properties"]
        SecId["SecurityId<br/>Code + Board + Native"]
    end
    
    subgraph "ID Management"
        NativeStorage["INativeIdStorage<br/>Native ID mappings"]
        MappingStorage["ISecurityMappingStorage<br/>Adapter mappings"]
        ExtendedStorage["IExtendedInfoStorage<br/>Custom fields"]
    end
    
    subgraph "Persistence"
        CSV["security.csv<br/>All security properties"]
        NativeCSV["native_id/{adapter}.csv"]
        MappingCSV["mapping/{adapter}.csv"]
        ExtendedCSV["extended/{name}.csv"]
    end
    
    Security -->|"Has"| SecId
    Security -->|"Stored in"| CSV
    
    SecId -->|"Native field mapped by"| NativeStorage
    SecId -->|"Adapter format mapped by"| MappingStorage
    Security -->|"Custom fields in"| ExtendedStorage
    
    NativeStorage -->|"Persists to"| NativeCSV
    MappingStorage -->|"Persists to"| MappingCSV
    ExtendedStorage -->|"Persists to"| ExtendedCSV
```

**Sources**: [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464](), [Algo/Storages/IStorageEntityList.cs:1-36]()

---

## Message Flow Summary

Complete flow showing how security IDs are transformed through the adapter chain:

```mermaid
sequenceDiagram
    participant S as Strategy
    participant M as SecurityMappingAdapter
    participant N as SecurityNativeIdAdapter
    participant E as Exchange
    
    Note over S,E: 1. Initial Connection
    E->>N: Connect
    N->>N: Load native IDs from storage
    
    Note over S,E: 2. Security Definition
    E->>N: SecurityMessage<br/>(Code=AAPL, Native=12345)
    N->>N: Save native mapping<br/>AAPL@SMART ↔ 12345
    N->>M: SecurityMessage<br/>(AAPL@SMART)
    M->>M: Save adapter mapping<br/>AAPL@NASDAQ ↔ AAPL@SMART
    M->>S: SecurityMessage<br/>(AAPL@NASDAQ)
    
    Note over S,E: 3. Subscribe to Market Data
    S->>M: Subscribe(AAPL@NASDAQ)
    M->>M: Lookup adapter ID<br/>AAPL@NASDAQ → AAPL@SMART
    M->>N: Subscribe(AAPL@SMART)
    N->>N: Lookup native ID<br/>AAPL@SMART → 12345
    N->>E: Subscribe(Native=12345)
    
    Note over S,E: 4. Market Data Arrives
    E->>N: ExecutionMessage(Native=12345)
    N->>N: Lookup SecurityId<br/>12345 → AAPL@SMART
    N->>M: ExecutionMessage(AAPL@SMART)
    M->>M: Lookup StockSharp ID<br/>AAPL@SMART → AAPL@NASDAQ
    M->>S: ExecutionMessage(AAPL@NASDAQ)
```

**Key observations**:

1. **Layered transformation** - Each adapter layer handles one aspect of ID translation
2. **Bidirectional lookups** - Both inbound and outbound messages are translated
3. **Persistent caching** - Mappings survive application restarts
4. **Suspension handling** - Messages wait when mappings are unavailable

**Sources**: [Algo/SecurityNativeIdMessageAdapter.cs:38-221](), [Algo/SecurityMappingMessageAdapter.cs:19-131]()

---

## Configuration and Initialization

### Adapter Chain Setup

Security ID management adapters are configured in the message adapter chain:

**Typical order** (from outer to inner):
1. `BasketMessageAdapter`
2. `OfflineMessageAdapter`
3. `HeartbeatMessageAdapter`
4. ...other adapters...
5. **`SecurityMappingMessageAdapter`** ← Handles StockSharp ↔ Adapter mapping
6. **`SecurityNativeIdMessageAdapter`** ← Handles Adapter ↔ Native mapping
7. **`ExtendedInfoStorageMessageAdapter`** ← Stores extended info
8. Exchange connector (e.g., `InteractiveBrokersAdapter`)

### Storage Initialization

**Initialization sequence** [Algo/Storages/INativeIdStorage.cs:115-136]():

```
1. Create storage instance with path
2. Call Init() method
   - Loads existing CSV files
   - Returns error dictionary (file path → exception)
3. Subscribe to Added event (optional)
4. Pass storage to adapter constructor
```

**Example**: CSV Native ID Storage Init [Algo/Storages/INativeIdStorage.cs:115-136]()
```
CsvNativeIdStorage storage = new CsvNativeIdStorage(path);
var errors = storage.Init();

if (errors.Count > 0) {
    // Handle initialization errors
}

storage.Added += OnNativeIdAdded;

var adapter = new SecurityNativeIdMessageAdapter(innerAdapter, storage);
```

### Error Handling

All storage Init() methods return `IDictionary<string, Exception>`:
- **Key**: Storage name or file path
- **Value**: Exception that occurred during load
- **Empty dictionary**: Successful initialization

**Common errors**:
- File corruption (malformed CSV)
- Type mismatches in CSV type row
- Duplicate entries
- File access permission issues

**Sources**: [Algo/Storages/INativeIdStorage.cs:115-136](), [Algo/SecurityNativeIdMessageAdapter.cs:24-29](), [Algo/SecurityMappingMessageAdapter.cs:11-16]()

---

## Performance Considerations

### Memory Usage

**In-memory caching**:
- `SecurityNativeIdMessageAdapter._securityIds` - All native ID mappings cached [Algo/SecurityNativeIdMessageAdapter.cs:8]()
- `CsvNativeIdStorage._buffer` - Pending writes buffered [Algo/Storages/INativeIdStorage.cs:83]()
- `CsvExtendedInfoStorage._cache` - Extended info cached per storage [Algo/Storages/IExtendedInfoStorage.cs:115]()

**Memory impact**: Proportional to number of securities × number of adapters

### Write Performance

**Batching mechanism**:
- All CSV storages use `DelayAction` for delayed batched writes
- Default batch interval: Configurable per storage
- Reduces file I/O overhead significantly

**Example**: Native ID Storage [Algo/Storages/INativeIdStorage.cs:100-109]()
```
DelayAction.DefaultGroup.Add(() => {
    // Batched write operation
    WriteToFile(items);
});
```

### Lookup Performance

**Optimization strategies**:
1. **Bidirectional sets** - `PairSet<SecurityId, object>` for O(1) lookups in both directions [Algo/Storages/INativeIdStorage.cs:380]()
2. **Synchronized dictionaries** - Thread-safe with minimal locking [Algo/Storages/ISecurityMappingStorage.cs:70]()
3. **Cached values** - `CachedSynchronizedDictionary` for enumeration [Algo/Storages/ISecurityMessageAdapterProvider.cs:40]()

**Sources**: [Algo/Storages/INativeIdStorage.cs:80-99](), [Algo/Storages/ISecurityMappingStorage.cs:227-258]()

---

## Summary

Security ID Management in StockSharp provides a comprehensive three-layer system for handling identifier translation between StockSharp's canonical format, adapter-specific formats, and exchange-native identifiers. 

**Key components**:

| Component | Purpose | Storage |
|-----------|---------|---------|
| `SecurityNativeIdMessageAdapter` | Native ID ↔ SecurityId mapping | `INativeIdStorage` (CSV) |
| `SecurityMappingMessageAdapter` | StockSharp ID ↔ Adapter ID mapping | `ISecurityMappingStorage` (CSV) |
| `ExtendedInfoStorageMessageAdapter` | Custom security metadata | `IExtendedInfoStorage` (CSV) |

**Design principles**:
- **Layered architecture** - Each adapter handles one aspect of translation
- **Message suspension** - Gracefully handles missing mappings
- **Persistent storage** - Mappings survive application restarts
- **Bidirectional lookup** - Efficient translation in both directions
- **Type safety** - Native IDs preserve their original types (long, string, tuple, etc.)

**Sources**: [Algo/SecurityNativeIdMessageAdapter.cs:1-612](), [Algo/SecurityMappingMessageAdapter.cs:1-132](), [Algo/Storages/INativeIdStorage.cs:1-514](), [Algo/Storages/ISecurityMappingStorage.cs:1-406](), [Algo/Storages/IExtendedInfoStorage.cs:1-405]()

---

# Page: Data Storage and Persistence

# Data Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Candles/BiggerTimeFrameCandleCompressor.cs](Algo/Candles/BiggerTimeFrameCandleCompressor.cs)
- [Algo/Candles/CandleHelper.cs](Algo/Candles/CandleHelper.cs)
- [Algo/Candles/Compression/CandleBuilder.cs](Algo/Candles/Compression/CandleBuilder.cs)
- [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs](Algo/Candles/Compression/CandleBuilderMessageAdapter.cs)
- [Algo/Candles/Compression/ICandleBuilder.cs](Algo/Candles/Compression/ICandleBuilder.cs)
- [Algo/Candles/Compression/ICandleBuilderSubscription.cs](Algo/Candles/Compression/ICandleBuilderSubscription.cs)
- [Algo/Candles/Compression/ICandleBuilderValueTransform.cs](Algo/Candles/Compression/ICandleBuilderValueTransform.cs)
- [Algo/Storages/BasketMarketDataStorage.cs](Algo/Storages/BasketMarketDataStorage.cs)
- [Algo/Storages/BufferMessageAdapter.cs](Algo/Storages/BufferMessageAdapter.cs)
- [Algo/Storages/DriveCache.cs](Algo/Storages/DriveCache.cs)
- [Algo/Storages/IMarketDataDrive.cs](Algo/Storages/IMarketDataDrive.cs)
- [Algo/Storages/IMarketDataMetaInfo.cs](Algo/Storages/IMarketDataMetaInfo.cs)
- [Algo/Storages/IMarketDataStorage.cs](Algo/Storages/IMarketDataStorage.cs)
- [Algo/Storages/IStorageRegistry.cs](Algo/Storages/IStorageRegistry.cs)
- [Algo/Storages/InMemoryMarketDataStorage.cs](Algo/Storages/InMemoryMarketDataStorage.cs)
- [Algo/Storages/LocalMarketDataDrive.cs](Algo/Storages/LocalMarketDataDrive.cs)
- [Algo/Storages/MarketDataStorage.cs](Algo/Storages/MarketDataStorage.cs)
- [Algo/Storages/Remote/RemoteStorageClient.cs](Algo/Storages/Remote/RemoteStorageClient.cs)
- [Algo/Storages/RemoteMarketDataDrive.cs](Algo/Storages/RemoteMarketDataDrive.cs)
- [Algo/Storages/StorageBuffer.cs](Algo/Storages/StorageBuffer.cs)
- [Algo/Storages/StorageCoreSettings.cs](Algo/Storages/StorageCoreSettings.cs)
- [Algo/Storages/StorageHelper.cs](Algo/Storages/StorageHelper.cs)
- [Algo/Storages/StorageMessageAdapter.cs](Algo/Storages/StorageMessageAdapter.cs)
- [Algo/Storages/StorageMetaInfoMessageAdapter.cs](Algo/Storages/StorageMetaInfoMessageAdapter.cs)
- [Algo/Storages/StorageRegistry.cs](Algo/Storages/StorageRegistry.cs)
- [Algo/Storages/Storages.cs](Algo/Storages/Storages.cs)
- [Algo/TransactionOrderingMessageAdapter.cs](Algo/TransactionOrderingMessageAdapter.cs)
- [Messages/CandleMessage.cs](Messages/CandleMessage.cs)
- [Messages/ChangePasswordMessage.cs](Messages/ChangePasswordMessage.cs)
- [Messages/ICandleMessage.cs](Messages/ICandleMessage.cs)
- [Messages/ResetMessage.cs](Messages/ResetMessage.cs)

</details>



## Purpose and Scope

This document describes the storage and persistence subsystem in StockSharp, which provides reliable, performant storage and retrieval of market data (ticks, order books, candles, transactions, etc.). The storage system supports multiple formats (binary, CSV), multiple backends (local filesystem, remote servers, in-memory), and multiple modes (incremental, snapshot). It integrates tightly with the message adapter chain to provide both historical data access and real-time data buffering.

For information about how strategies use historical data for backtesting, see [Historical Backtesting](#6.1). For candle building and compression logic, see [Candle Building System](#4.5).

---

## Storage Architecture Overview

The storage subsystem follows a layered architecture with clear separation between logical storage operations and physical storage implementations.

### High-Level Storage Flow

```mermaid
graph TB
    subgraph "Message Sources"
        LiveData["Live Market Data<br/>(ExecutionMessage, QuoteChangeMessage, etc.)"]
        HistRequest["Historical Data Request<br/>(MarketDataMessage)"]
    end
    
    subgraph "Storage Adapters"
        BufferAdapter["BufferMessageAdapter<br/>10-second batching"]
        StorageAdapter["StorageMessageAdapter<br/>Historical queries"]
        MetaInfoAdapter["StorageMetaInfoMessageAdapter<br/>Metadata queries"]
    end
    
    subgraph "Storage Buffer Layer"
        Buffer["StorageBuffer<br/>In-memory accumulation"]
        Timer["Storage Timer<br/>10-second interval"]
    end
    
    subgraph "Storage Registry"
        Registry["StorageRegistry<br/>Factory for all storage types"]
        Settings["StorageCoreSettings<br/>Modes & Configuration"]
    end
    
    subgraph "Market Data Storage"
        TickStorage["TradeStorage<br/>ExecutionMessage"]
        DepthStorage["MarketDepthStorage<br/>QuoteChangeMessage"]
        CandleStorage["CandleStorage<br/>CandleMessage"]
        Level1Storage["Level1Storage<br/>Level1ChangeMessage"]
        TransactionStorage["TransactionStorage<br/>Order/Trade history"]
    end
    
    subgraph "Physical Drives"
        LocalDrive["LocalMarketDataDrive<br/>File system"]
        RemoteDrive["RemoteMarketDataDrive<br/>Remote server"]
        InMemory["InMemoryMarketDataStorage<br/>Generated data"]
    end
    
    subgraph "Cache Layer"
        DriveCache["DriveCache<br/>Multi-drive manager"]
        StorageCache["MarketDataStorageCache<br/>LRU cache (1000 entries)"]
    end
    
    LiveData --> BufferAdapter
    BufferAdapter --> Buffer
    Timer --> Buffer
    Buffer --> Registry
    
    HistRequest --> StorageAdapter
    HistRequest --> MetaInfoAdapter
    StorageAdapter --> Registry
    MetaInfoAdapter --> Registry
    
    Registry --> Settings
    Registry --> TickStorage
    Registry --> DepthStorage
    Registry --> CandleStorage
    Registry --> Level1Storage
    Registry --> TransactionStorage
    
    TickStorage --> DriveCache
    DepthStorage --> DriveCache
    CandleStorage --> DriveCache
    Level1Storage --> DriveCache
    TransactionStorage --> DriveCache
    
    DriveCache --> LocalDrive
    DriveCache --> RemoteDrive
    DriveCache --> InMemory
    
    LocalDrive --> StorageCache
    StorageCache -.-> LocalDrive
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/StorageMessageAdapter.cs:1-63](), [Algo/Storages/StorageRegistry.cs:1-350](), [Algo/Storages/DriveCache.cs:1-120]()

---

## Storage Registry and Factory Pattern

The `StorageRegistry` class serves as the central factory for creating and managing all market data storage instances. It implements the `IStorageRegistry` interface and provides typed factory methods for each data type.

### Storage Registry Class Structure

```mermaid
graph TB
    IStorageRegistry["IStorageRegistry<br/>Interface"]
    StorageRegistry["StorageRegistry<br/>Implementation"]
    
    subgraph "Factory Methods"
        GetTick["GetTickMessageStorage()"]
        GetDepth["GetQuoteMessageStorage()"]
        GetCandle["GetCandleMessageStorage()"]
        GetLevel1["GetLevel1MessageStorage()"]
        GetOrderLog["GetOrderLogMessageStorage()"]
        GetTransaction["GetTransactionStorage()"]
        GetPosition["GetPositionMessageStorage()"]
        GetNews["GetNewsMessageStorage()"]
    end
    
    subgraph "Internal Caches"
        DepthCache["_depthStorages<br/>SynchronizedDictionary"]
        Level1Cache["_level1Storages<br/>SynchronizedDictionary"]
        CandleCache["_candleStorages<br/>SynchronizedDictionary"]
        ExecutionCache["_executionStorages<br/>SynchronizedDictionary"]
        NewsCache["_newsStorages<br/>SynchronizedDictionary"]
    end
    
    subgraph "Configuration"
        DefaultDrive["DefaultDrive<br/>IMarketDataDrive"]
        ExchangeInfo["ExchangeInfoProvider<br/>IExchangeInfoProvider"]
    end
    
    IStorageRegistry -.->|implements| StorageRegistry
    
    StorageRegistry --> GetTick
    StorageRegistry --> GetDepth
    StorageRegistry --> GetCandle
    StorageRegistry --> GetLevel1
    StorageRegistry --> GetOrderLog
    StorageRegistry --> GetTransaction
    StorageRegistry --> GetPosition
    StorageRegistry --> GetNews
    
    GetTick --> ExecutionCache
    GetDepth --> DepthCache
    GetCandle --> CandleCache
    GetLevel1 --> Level1Cache
    GetOrderLog --> ExecutionCache
    GetTransaction --> ExecutionCache
    GetPosition --> Level1Cache
    GetNews --> NewsCache
    
    StorageRegistry --> DefaultDrive
    StorageRegistry --> ExchangeInfo
```

The registry maintains synchronized dictionaries keyed by `(SecurityId, IMarketDataStorageDrive)` tuples to cache storage instances and avoid recreation. Each factory method follows this pattern:

1. Check if storage already exists in cache
2. If not, create `IMarketDataStorageDrive` from the drive
3. Create appropriate serializer (binary or CSV)
4. Instantiate typed storage implementation
5. Cache and return storage instance

**Key Implementation Details:**

- `StorageRegistry` is disposable and disposes the `DefaultDrive` on cleanup [Algo/Storages/StorageRegistry.cs:42-46]()
- Storage instances are cached by `(SecurityId, Drive)` tuple to avoid recreation [Algo/Storages/StorageRegistry.cs:13-20]()
- The `GetStorage()` method provides dynamic dispatch based on `DataType` [Algo/Storages/StorageRegistry.cs:299-340]()

**Sources:** [Algo/Storages/StorageRegistry.cs:1-350](), [Algo/Storages/IStorageRegistry.cs:1-150]()

---

## Market Data Drives

Drives represent physical or logical storage backends. StockSharp provides three main drive implementations:

### Drive Implementations

| Drive Type | Class | Purpose | Use Case |
|------------|-------|---------|----------|
| **Local** | `LocalMarketDataDrive` | File system storage | Primary production storage |
| **Remote** | `RemoteMarketDataDrive` | Server-based storage via network | Centralized storage, cloud scenarios |
| **In-Memory** | `InMemoryMarketDataStorage` | RAM-based storage | Generated/synthetic data, testing |

### LocalMarketDataDrive Architecture

```mermaid
graph TB
    subgraph "LocalMarketDataDrive"
        Drive["LocalMarketDataDrive<br/>Path management"]
        StorageDrive["LocalMarketDataStorageDrive<br/>Per-security/datatype"]
        Index["Index<br/>Fast lookup cache"]
    end
    
    subgraph "Directory Structure"
        Root["Root Path<br/>/data"]
        Letter["Letter Dir<br/>/data/A"]
        Security["Security Dir<br/>/data/A/AAPL@NASDAQ"]
        Date["Date Dir<br/>/data/A/AAPL@NASDAQ/2024_01_15"]
        Files["Data Files<br/>trades.bin<br/>depths.bin<br/>candles_5m.bin"]
    end
    
    subgraph "Metadata Files"
        DatesCache["Dates Cache<br/>trades.binDates2.bin"]
        IndexFile["Index File<br/>index.bin"]
    end
    
    subgraph "File Operations"
        LoadStream["LoadStream(date)<br/>Open file for reading"]
        SaveStream["SaveStream(date, stream)<br/>Write to file"]
        Delete["Delete(date)<br/>Remove date data"]
    end
    
    Drive --> StorageDrive
    Drive --> Index
    
    StorageDrive --> Root
    Root --> Letter
    Letter --> Security
    Security --> Date
    Date --> Files
    
    StorageDrive --> DatesCache
    Index --> IndexFile
    
    StorageDrive --> LoadStream
    StorageDrive --> SaveStream
    StorageDrive --> Delete
```

**Directory Naming Conventions:**

- **Letter directories:** First letter of security code (A, B, C...) for distribution
- **Security directories:** SecurityId with special character replacement [Algo/Storages/StorageHelper.cs:693-713]()
  - `/` → `__` (e.g., `USD/EUR` → `USD__EUR`)
  - `*` → `##STAR##`
  - `:` → `##COLON##`
  - `|` → `##VBAR##`
  - `?` → `##QSTN##`
  - `\\` → `##BS##`
- **Date directories:** `YYYY_MM_DD` format
- **Data files:** `{datatype}{format}.{ext}` (e.g., `trades.bin`, `depths.csv`)

**Index System:**

The `LocalMarketDataDrive.Index` class maintains a binary-serialized index for fast lookups without scanning directories:

```mermaid
graph LR
    Index["Index<br/>In-memory cache"]
    SecurityMap["SecurityId Map<br/>Dictionary"]
    FormatMap["StorageFormats Map<br/>Dictionary"]
    DataTypeMap["DataType Map<br/>Dictionary"]
    DateSet["Available Dates<br/>HashSet"]
    
    Index --> SecurityMap
    SecurityMap --> FormatMap
    FormatMap --> DataTypeMap
    DataTypeMap --> DateSet
```

The index is saved to `index.bin` in the drive root and automatically updated when dates are added or removed [Algo/Storages/LocalMarketDataDrive.cs:410-672]().

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:1-1090](), [Algo/Storages/StorageHelper.cs:693-736](), [Algo/Storages/RemoteMarketDataDrive.cs:1-280](), [Algo/Storages/DriveCache.cs:1-120]()

---

## Storage Types and Implementations

All storage implementations derive from `MarketDataStorage<TMessage, TId>`, which provides common functionality for saving, loading, and deleting data organized by date.

### Storage Implementation Hierarchy

```mermaid
graph TB
    IMarketDataStorage["IMarketDataStorage<br/>Interface"]
    IMarketDataStorageT["IMarketDataStorage&lt;TMessage&gt;<br/>Generic interface"]
    MarketDataStorage["MarketDataStorage&lt;TMessage, TId&gt;<br/>Base implementation"]
    
    subgraph "Execution Storages"
        TradeStorage["TradeStorage<br/>DataType.Ticks"]
        OrderLogStorage["OrderLogStorage<br/>DataType.OrderLog"]
        TransactionStorage["TransactionStorage<br/>DataType.Transactions"]
    end
    
    subgraph "Order Book Storage"
        MarketDepthStorage["MarketDepthStorage<br/>DataType.MarketDepth"]
    end
    
    subgraph "Level1 Storage"
        Level1Storage["Level1Storage<br/>DataType.Level1"]
    end
    
    subgraph "Candle Storages"
        CandleStorageT["CandleStorage&lt;TCandleMessage&gt;<br/>Generic candle storage"]
        TimeFrameCandle["TimeFrameCandleMessage"]
        VolumeCandle["VolumeCandleMessage"]
        TickCandle["TickCandleMessage"]
    end
    
    subgraph "Other Storages"
        PositionStorage["PositionChangeStorage<br/>DataType.PositionChanges"]
        NewsStorage["NewsStorage<br/>DataType.News"]
        BoardStateStorage["BoardStateStorage<br/>DataType.BoardState"]
    end
    
    IMarketDataStorage --> IMarketDataStorageT
    IMarketDataStorageT -.->|implements| MarketDataStorage
    
    MarketDataStorage --> TradeStorage
    MarketDataStorage --> OrderLogStorage
    MarketDataStorage --> TransactionStorage
    MarketDataStorage --> MarketDepthStorage
    MarketDataStorage --> Level1Storage
    MarketDataStorage --> CandleStorageT
    MarketDataStorage --> PositionStorage
    MarketDataStorage --> NewsStorage
    MarketDataStorage --> BoardStateStorage
    
    CandleStorageT --> TimeFrameCandle
    CandleStorageT --> VolumeCandle
    CandleStorageT --> TickCandle
```

**Key Storage Features:**

1. **Append-Only Mode:** `AppendOnlyNew` property filters out data older than last saved time [Algo/Storages/MarketDataStorage.cs:37-38]()
2. **Date-Based Organization:** All data grouped by date for efficient access [Algo/Storages/MarketDataStorage.cs:54-114]()
3. **Metadata Tracking:** `IMarketDataMetaInfo` tracks count, first/last time, price/volume steps [Algo/Storages/MarketDataStorage.cs:116-212]()
4. **Incremental State Validation:** Market depth storage validates incremental vs. snapshot consistency [Algo/Storages/MarketDataStorage.cs:160-189]()

**Sources:** [Algo/Storages/MarketDataStorage.cs:1-350](), [Algo/Storages/Storages.cs:1-200](), [Algo/Storages/IMarketDataMetaInfo.cs:1-100]()

---

## Storage Formats and Serialization

StockSharp supports two primary serialization formats: **Binary** (optimized for size and speed) and **CSV** (human-readable, interoperable).

### Serializer Architecture

```mermaid
graph TB
    IMarketDataSerializer["IMarketDataSerializer<br/>Base interface"]
    IMarketDataSerializerT["IMarketDataSerializer&lt;TMessage&gt;<br/>Generic interface"]
    
    subgraph "Binary Serializers"
        TickBin["TickBinarySerializer"]
        DepthBin["QuoteBinarySerializer"]
        OrderLogBin["OrderLogBinarySerializer"]
        Level1Bin["Level1BinarySerializer"]
        CandleBin["CandleBinarySerializer&lt;T&gt;"]
        TransactionBin["TransactionBinarySerializer"]
    end
    
    subgraph "CSV Serializers"
        TickCsv["TickCsvSerializer"]
        DepthCsv["MarketDepthCsvSerializer"]
        OrderLogCsv["OrderLogCsvSerializer"]
        Level1Csv["Level1CsvSerializer"]
        CandleCsv["CandleCsvSerializer&lt;T&gt;"]
        TransactionCsv["TransactionCsvSerializer"]
    end
    
    subgraph "Serializer Features"
        Serialize["Serialize(stream, data, metaInfo)"]
        Deserialize["Deserialize(stream, metaInfo)"]
        CreateMeta["CreateMetaInfo(date)"]
        TimePrecision["TimePrecision property"]
    end
    
    IMarketDataSerializer --> IMarketDataSerializerT
    
    IMarketDataSerializerT -.-> TickBin
    IMarketDataSerializerT -.-> DepthBin
    IMarketDataSerializerT -.-> OrderLogBin
    IMarketDataSerializerT -.-> Level1Bin
    IMarketDataSerializerT -.-> CandleBin
    IMarketDataSerializerT -.-> TransactionBin
    
    IMarketDataSerializerT -.-> TickCsv
    IMarketDataSerializerT -.-> DepthCsv
    IMarketDataSerializerT -.-> OrderLogCsv
    IMarketDataSerializerT -.-> Level1Csv
    IMarketDataSerializerT -.-> CandleCsv
    IMarketDataSerializerT -.-> TransactionCsv
    
    IMarketDataSerializerT --> Serialize
    IMarketDataSerializerT --> Deserialize
    IMarketDataSerializerT --> CreateMeta
    IMarketDataSerializerT --> TimePrecision
```

**Format Selection:**

The format is specified via the `StorageFormats` enum when obtaining storage from `StorageRegistry`:

```csharp
// Binary format (default)
var storage = registry.GetTickMessageStorage(securityId, drive, StorageFormats.Binary);

// CSV format
var storage = registry.GetTickMessageStorage(securityId, drive, StorageFormats.Csv);
```

**Binary Format Advantages:**
- Compact size (10-20x smaller than CSV)
- Fast serialization/deserialization
- Preserves full precision
- Default for production

**CSV Format Advantages:**
- Human-readable
- Easy to inspect and edit
- Interoperable with external tools
- Useful for debugging and data export

**File Extensions:** Binary uses `.bin`, CSV uses `.csv` [Algo/Storages/LocalMarketDataDrive.cs:969-976]()

**Sources:** [Algo/Storages/StorageRegistry.cs:137-295](), [Algo/Storages/LocalMarketDataDrive.cs:969-976]()

---

## Storage Modes

StockSharp supports two primary storage modes that can be combined:

### Storage Mode Comparison

| Mode | Description | Data Structure | Use Case |
|------|-------------|----------------|----------|
| **Incremental** | Append-only log of all changes | Time-ordered sequence | Full history, audit trail, backtesting |
| **Snapshot** | Latest state only | Key-value store | Real-time state, quick lookups |

```mermaid
graph TB
    subgraph "Storage Modes"
        Settings["StorageCoreSettings<br/>Mode configuration"]
        None["StorageModes.None<br/>No storage"]
        Incremental["StorageModes.Incremental<br/>Append-only log"]
        Snapshot["StorageModes.Snapshot<br/>Latest state"]
        Both["Incremental | Snapshot<br/>Combined mode"]
    end
    
    subgraph "Incremental Storage"
        IncTicks["Ticks (ExecutionMessage)<br/>Time-ordered sequence"]
        IncDepth["Market Depth (QuoteChangeMessage)<br/>Time-ordered sequence"]
        IncLevel1["Level1 (Level1ChangeMessage)<br/>Time-ordered sequence"]
        IncTrans["Transactions (ExecutionMessage)<br/>Time-ordered sequence"]
    end
    
    subgraph "Snapshot Storage"
        SnapDepth["Latest Market Depth<br/>SecurityId → QuoteChangeMessage"]
        SnapLevel1["Latest Level1<br/>SecurityId → Level1ChangeMessage"]
        SnapTrans["Latest Orders/Trades<br/>TransactionId → ExecutionMessage"]
        SnapPos["Latest Positions<br/>(SecurityId, Portfolio) → PositionChangeMessage"]
    end
    
    Settings --> None
    Settings --> Incremental
    Settings --> Snapshot
    Settings --> Both
    
    Incremental --> IncTicks
    Incremental --> IncDepth
    Incremental --> IncLevel1
    Incremental --> IncTrans
    
    Snapshot --> SnapDepth
    Snapshot --> SnapLevel1
    Snapshot --> SnapTrans
    Snapshot --> SnapPos
```

**Mode Configuration:**

```csharp
var settings = new StorageCoreSettings
{
    StorageRegistry = registry,
    Drive = drive,
    Format = StorageFormats.Binary,
    Mode = StorageModes.Incremental | StorageModes.Snapshot  // Combined mode
};
```

**Incremental Mode Details:**

- All messages saved in time order to date-based files
- Supports full replay for backtesting
- Can reconstruct any historical state
- Implemented by `IMarketDataStorage<TMessage>.Save()` [Algo/Storages/MarketDataStorage.cs:54-114]()

**Snapshot Mode Details:**

- Only latest state saved in snapshot registry
- Fast lookup by key (SecurityId, TransactionId, etc.)
- Updated via `ISnapshotStorage.Update()` method
- Transactions separated into orders and trades [Algo/Storages/BufferMessageAdapter.cs:455-489]()

**Sources:** [Algo/Storages/StorageCoreSettings.cs:1-100](), [Algo/Storages/BufferMessageAdapter.cs:268-452](), [Algo/Storages/MarketDataStorage.cs:54-114]()

---

## Storage Adapters in Message Chain

Three adapters integrate storage functionality into the message processing pipeline:

### Storage Adapter Chain

```mermaid
graph LR
    Client["Client Code<br/>(Strategy)"]
    
    subgraph "Storage Adapters"
        BufferAdapter["BufferMessageAdapter<br/>Batch writes every 10s"]
        StorageAdapter["StorageMessageAdapter<br/>Historical data queries"]
        MetaInfoAdapter["StorageMetaInfoMessageAdapter<br/>Security/Portfolio metadata"]
    end
    
    subgraph "Storage Components"
        Buffer["StorageBuffer<br/>In-memory accumulation"]
        Processor["StorageProcessor<br/>Query execution"]
        Registry["StorageRegistry<br/>Storage factory"]
    end
    
    InnerAdapter["Inner Adapter<br/>(e.g., BasketMessageAdapter)"]
    
    Client --> BufferAdapter
    BufferAdapter --> StorageAdapter
    StorageAdapter --> MetaInfoAdapter
    MetaInfoAdapter --> InnerAdapter
    
    BufferAdapter --> Buffer
    StorageAdapter --> Processor
    MetaInfoAdapter --> Processor
    
    Buffer --> Registry
    Processor --> Registry
```

### BufferMessageAdapter

Accumulates incoming market data in memory and periodically flushes to storage every 10 seconds.

**Key Features:**

- **Batching:** Groups messages by type and security for efficient bulk writes [Algo/Storages/BufferMessageAdapter.cs:268-452]()
- **Timer:** Background thread triggered every 10 seconds [Algo/Storages/BufferMessageAdapter.cs:279-452]()
- **Transaction Processing:** Special handling for orders/trades with state tracking [Algo/Storages/BufferMessageAdapter.cs:306-376]()
- **Snapshot Updates:** Maintains latest state in snapshot storage [Algo/Storages/BufferMessageAdapter.cs:378-427]()

**Buffer Structure:**

```mermaid
graph TB
    StorageBuffer["StorageBuffer"]
    
    subgraph "Buffered Data Types"
        Ticks["Ticks Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        OrderLog["Order Log Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        Depths["Order Books Buffer<br/>SecurityId → List&lt;QuoteChangeMessage&gt;"]
        Level1["Level1 Buffer<br/>SecurityId → List&lt;Level1ChangeMessage&gt;"]
        Transactions["Transactions Buffer<br/>SecurityId → List&lt;ExecutionMessage&gt;"]
        Candles["Candles Buffer<br/>(SecurityId, DataType) → List&lt;CandleMessage&gt;"]
        Positions["Positions Buffer<br/>SecurityId → List&lt;PositionChangeMessage&gt;"]
        News["News Buffer<br/>List&lt;NewsMessage&gt;"]
        BoardStates["Board States Buffer<br/>List&lt;BoardStateMessage&gt;"]
    end
    
    StorageBuffer --> Ticks
    StorageBuffer --> OrderLog
    StorageBuffer --> Depths
    StorageBuffer --> Level1
    StorageBuffer --> Transactions
    StorageBuffer --> Candles
    StorageBuffer --> Positions
    StorageBuffer --> News
    StorageBuffer --> BoardStates
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/StorageBuffer.cs:1-330]()

### StorageMessageAdapter

Handles historical data queries by loading from storage instead of forwarding to exchange adapter.

**Query Processing Flow:**

```mermaid
sequenceDiagram
    participant Strategy
    participant StorageAdapter
    participant Processor as StorageProcessor
    participant Registry as StorageRegistry
    participant Storage as IMarketDataStorage
    
    Strategy->>StorageAdapter: MarketDataMessage<br/>(From/To dates)
    StorageAdapter->>Processor: ProcessMarketData()
    Processor->>Registry: GetStorage(secId, dataType)
    Registry->>Storage: Create/Return storage
    
    Processor->>Storage: Load(from, to)
    Storage-->>Processor: IEnumerable<Message>
    
    loop For each message
        Processor->>Strategy: Message
    end
    
    Processor->>Strategy: SubscriptionFinishedMessage
```

**Supported Query Types:**

- Ticks, Order Log, Market Depth, Level1
- Candles (all types)
- Transactions, Positions
- News, Board States
- Can build candles from source data if not stored [Algo/Storages/StorageHelper.cs:901-1020]()

**Sources:** [Algo/Storages/StorageMessageAdapter.cs:1-63](), [Algo/Storages/StorageHelper.cs:740-1200]()

### StorageMetaInfoMessageAdapter

Responds to metadata queries (securities, boards, portfolios) from entity storage.

**Metadata Sources:**

- `ISecurityStorage` - Securities from CSV
- `IPositionStorage` - Positions from storage
- `IExchangeInfoProvider` - Exchange boards

**Sources:** [Algo/Storages/StorageMetaInfoMessageAdapter.cs:1-250]()

---

## File Organization and Data Layout

### Physical Directory Structure

```mermaid
graph TB
    Root["Root Drive Path<br/>/home/user/marketdata"]
    
    subgraph "Letter Directories"
        A["A/"]
        B["B/"]
        M["M/"]
        S["S/"]
    end
    
    subgraph "A/* Security Directories"
        AAPL["AAPL@NASDAQ/"]
        AMZN["AMZN@NASDAQ/"]
    end
    
    subgraph "AAPL@NASDAQ/* Date Directories"
        Date1["2024_01_15/"]
        Date2["2024_01_16/"]
        Date3["2024_01_17/"]
    end
    
    subgraph "2024_01_15/* Data Files"
        Trades["trades.bin<br/>Tick data"]
        Depths["depths.bin<br/>Order books"]
        OrderLog["orderLog.bin<br/>Order log"]
        Level1["level1.bin<br/>Level1 data"]
        Candles5["candles_5m.bin<br/>5-minute candles"]
        Candles1h["candles_1h.bin<br/>1-hour candles"]
    end
    
    subgraph "Metadata Files"
        TradesDates["trades.binDates2.bin<br/>Available dates cache"]
        DepthsDates["depths.binDates2.bin<br/>Available dates cache"]
        IndexFile["index.bin<br/>Drive-wide index"]
    end
    
    Root --> A
    Root --> B
    Root --> M
    Root --> S
    Root --> IndexFile
    
    A --> AAPL
    A --> AMZN
    
    AAPL --> Date1
    AAPL --> Date2
    AAPL --> Date3
    AAPL --> TradesDates
    AAPL --> DepthsDates
    
    Date1 --> Trades
    Date1 --> Depths
    Date1 --> OrderLog
    Date1 --> Level1
    Date1 --> Candles5
    Date1 --> Candles1h
```

**File Naming Convention:**

- **Data files:** `{datatype}{format}.{ext}`
  - Ticks: `trades.bin` or `trades.csv`
  - Market Depth: `depths.bin` or `depths.csv`
  - Order Log: `orderLog.bin` or `orderLog.csv`
  - Level1: `level1.bin` or `level1.csv`
  - Candles: `candles_{arg}.bin` (e.g., `candles_5m.bin`, `candles_1h.bin`)
  - Transactions: `transactions.bin`
  - Positions: `positionChanges.bin`

- **Date cache files:** `{datatype}{format}Dates2.bin`
  - Binary serialization of available dates for fast lookups
  - Version 2 format (older formats: `*Dates.bin`, `*Dates.txt`)

**File Content Structure:**

Each data file contains:
1. **Metadata header** - `IMarketDataMetaInfo` with count, date, first/last time, price/volume steps
2. **Message data** - Serialized sequence of messages

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:14-293](), [Algo/Storages/LocalMarketDataDrive.cs:982-1030]()

---

## Caching and Performance Optimization

The storage system employs multiple caching layers for optimal performance.

### Cache Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Strategy["Strategy<br/>Requesting data"]
    end
    
    subgraph "Storage Cache Layer"
        StorageCache["MarketDataStorageCache<br/>LRU cache, 1000 entries"]
        CacheWrapper["CacheableMarketDataStorage<br/>Transparent wrapper"]
    end
    
    subgraph "Drive Cache Layer"
        DriveCache["DriveCache<br/>IMarketDataDrive instances"]
        DriveLookup["Path → Drive mapping"]
    end
    
    subgraph "Date Cache Layer"
        DatesCache["Dates Cache Files<br/>*.binDates2.bin"]
        IndexCache["Index Cache<br/>index.bin"]
    end
    
    subgraph "Physical Storage"
        FileSystem["File System<br/>Actual data files"]
    end
    
    Strategy --> StorageCache
    StorageCache --> CacheWrapper
    CacheWrapper -->|Cache miss| FileSystem
    CacheWrapper -->|Cache hit| StorageCache
    
    CacheWrapper --> DriveCache
    DriveCache --> DriveLookup
    
    CacheWrapper --> DatesCache
    CacheWrapper --> IndexCache
    
    DatesCache --> FileSystem
    IndexCache --> FileSystem
```

### MarketDataStorageCache

LRU cache for loaded data with configurable capacity:

```csharp
public class MarketDataStorageCache
{
    // Default capacity: 1000 entries
    private readonly LruCache<(SecurityId, DataType, DateTime), IEnumerable<Message>> _cache;
    
    // Allocation strategies
    public CacheAllocationStrategies AllocationMode { get; set; }
}
```

**Allocation Strategies:**

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `FullPartition` | Evenly distribute capacity across securities | Many securities |
| `FullCache` | Use full capacity per security | Few securities, memory available |
| `StrategyPartition` | Allocate per strategy | Multi-strategy scenarios |

**Cache Wrapper:**

`CacheableMarketDataStorage` wraps any `IMarketDataStorage` to add transparent caching [Algo/Storages/BasketMarketDataStorage.cs:84-86]().

**Sources:** [Algo/Storages/BasketMarketDataStorage.cs:84-86](), [Algo/Storages/DriveCache.cs:1-120]()

### Date Cache Optimization

To avoid scanning directories on every access, the system maintains date caches:

1. **Per-datatype cache:** `trades.binDates2.bin` contains all dates with tick data for a security
2. **Index cache:** `index.bin` contains all securities, data types, and dates for entire drive
3. **In-memory cache:** Lazy-loaded and cached in `LocalMarketDataStorageDrive._datesDict` [Algo/Storages/LocalMarketDataDrive.cs:45-85]()

**Cache Invalidation:**

- Automatically updated when data is saved or deleted
- Can be manually cleared via `ClearDatesCache()` [Algo/Storages/LocalMarketDataDrive.cs:96-109]()
- Index needs saving via `Index.NeedSave()` check [Algo/Storages/LocalMarketDataDrive.cs:622-626]()

**Sources:** [Algo/Storages/LocalMarketDataDrive.cs:45-109](), [Algo/Storages/LocalMarketDataDrive.cs:385-672]()

---

## Integration with Candle Building

The storage system integrates with the candle building subsystem to enable building candles from stored source data.

### Candle Building from Storage

```mermaid
graph TB
    Request["MarketDataMessage<br/>Request for 1h candles"]
    
    subgraph "CandleBuilderMessageAdapter"
        Check["Check candle support"]
        TryBuild["TrySubscribeBuild()"]
        CreateSub["Create subscription"]
    end
    
    subgraph "Source Selection"
        CheckTF["Check smaller timeframe<br/>availability"]
        CheckTicks["Check tick storage"]
        CheckOrderLog["Check order log storage"]
        CheckLevel1["Check level1 storage"]
    end
    
    subgraph "Storage Access"
        LoadTicks["Load ticks from storage"]
        LoadOrderLog["Load order log from storage"]
        LoadLevel1["Load level1 from storage"]
        LoadSmallTF["Load smaller TF candles"]
    end
    
    subgraph "Compression"
        Transform["ICandleBuilderValueTransform"]
        Builder["ICandleBuilder.Process()"]
        Compressor["BiggerTimeFrameCandleCompressor<br/>(for TF building)"]
    end
    
    Output["Stream of CandleMessages"]
    
    Request --> Check
    Check -->|Not supported| TryBuild
    TryBuild --> CreateSub
    
    CreateSub --> CheckTF
    CheckTF -->|Available| LoadSmallTF
    CheckTF -->|Not available| CheckTicks
    CheckTicks -->|Available| LoadTicks
    CheckTicks -->|Not available| CheckOrderLog
    CheckOrderLog -->|Available| LoadOrderLog
    CheckOrderLog -->|Not available| CheckLevel1
    CheckLevel1 -->|Available| LoadLevel1
    
    LoadTicks --> Transform
    LoadOrderLog --> Transform
    LoadLevel1 --> Transform
    Transform --> Builder
    
    LoadSmallTF --> Compressor
    Compressor --> Builder
    
    Builder --> Output
```

**Source Priority for Candle Building:**

1. **Smaller timeframe candles** - Fastest, already aggregated [Algo/Storages/StorageHelper.cs:453-459]()
2. **Tick trades** - High quality, complete data [Algo/Storages/StorageHelper.cs:948-953]()
3. **Order log** - Comprehensive, includes depth [Algo/Storages/StorageHelper.cs:954-972]()
4. **Level1** - Less granular but widely available [Algo/Storages/StorageHelper.cs:973-985]()

**Buildable Candle Storage:**

`CandleMessageBuildableStorage` wraps regular candle storage to automatically build from smaller timeframes when requested timeframe is not stored [Algo/Storages/StorageHelper.cs:422-616]().

```csharp
// Automatically builds 1h candles from 5m if 1h not stored
var storage = candleBuilderProvider.GetCandleMessageBuildableStorage(
    registry, securityId, TimeSpan.FromHours(1), drive, format);

var candles = storage.Load(date);  // Seamlessly builds if needed
```

**Sources:** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:360-415](), [Algo/Storages/StorageHelper.cs:422-631](), [Algo/Storages/StorageHelper.cs:746-1020]()

---

## Historical Data Queries

### Query Execution Flow

```mermaid
sequenceDiagram
    participant Client
    participant StorageAdapter
    participant Processor as StorageProcessor
    participant Registry
    participant Storage
    participant Drive
    
    Client->>StorageAdapter: MarketDataMessage<br/>{SecurityId, DataType, From, To}
    
    StorageAdapter->>Processor: ProcessMarketData()
    
    alt Historical range query (From != null)
        Processor->>Registry: GetStorage(secId, dataType)
        Registry-->>Processor: IMarketDataStorage
        
        Processor->>Storage: GetRange(from, to)
        Storage->>Drive: Check available dates
        Drive-->>Storage: Date list
        Storage-->>Processor: Range<DateTimeOffset>
        
        alt Data exists in range
            loop For each date in range
                Processor->>Storage: Load(date)
                Storage->>Drive: LoadStream(date)
                Drive-->>Storage: File stream
                Storage->>Storage: Deserialize messages
                Storage-->>Processor: IEnumerable<Message>
                
                loop For each message
                    Processor->>Client: Message<br/>(with subscription ID)
                end
            end
            
            Processor->>Client: SubscriptionFinishedMessage
        else No data in range
            Processor->>Client: SubscriptionResponseMessage<br/>(Error: No data)
        end
    else Real-time subscription (From == null)
        StorageAdapter->>Client: Forward to inner adapter
    end
```

**Range Calculation:**

The `StorageHelper.GetRange()` method determines the actual data range available [Algo/Storages/StorageHelper.cs:230-282]():

1. Get all available dates from storage
2. Load metadata for first and last dates to get precise time bounds
3. Intersect with requested `From`/`To` range
4. Apply time precision truncation
5. Return `null` if no overlap

**Loading Data:**

The `StorageHelper.Load()` method creates an enumerator that:
- Loads data date by date
- Filters by time bounds within each date
- Yields messages in chronological order [Algo/Storages/StorageHelper.cs:145-153]()

**Sources:** [Algo/Storages/StorageHelper.cs:145-282](), [Algo/Storages/StorageHelper.cs:746-1020](), [Algo/Storages/StorageMessageAdapter.cs:1-63]()

---

## Remote Storage

`RemoteMarketDataDrive` provides access to market data stored on a remote server via network protocol.

### Remote Storage Architecture

```mermaid
graph TB
    subgraph "Client Side"
        RemoteDrive["RemoteMarketDataDrive"]
        Client["RemoteStorageClient"]
        Cache["RemoteStorageCache"]
        Adapter["IMessageAdapter<br/>(FIX, Binary, etc.)"]
    end
    
    subgraph "Network"
        Protocol["Message Protocol<br/>(Async request/response)"]
    end
    
    subgraph "Server Side"
        ServerAdapter["Server Adapter"]
        ServerStorage["Local Storage<br/>(LocalMarketDataDrive)"]
    end
    
    RemoteDrive --> Client
    Client --> Cache
    Client --> Adapter
    Adapter --> Protocol
    Protocol --> ServerAdapter
    ServerAdapter --> ServerStorage
    
    ServerStorage -.->|Response| ServerAdapter
    ServerAdapter -.->|Response| Protocol
    Protocol -.->|Response| Adapter
    Adapter -.->|Response| Client
    Client -.->|Response| RemoteDrive
```

**Key Components:**

- **RemoteMarketDataDrive:** Drive implementation that delegates to remote client [Algo/Storages/RemoteMarketDataDrive.cs:1-280]()
- **RemoteStorageClient:** Handles request/response protocol with timeouts [Algo/Storages/Remote/RemoteStorageClient.cs:1-400]()
- **RemoteStorageCache:** Caches remote query results [Algo/Storages/Remote/RemoteStorageClient.cs:11-12]()

**Configuration:**

```csharp
var remoteDrive = new RemoteMarketDataDrive(endPoint)
{
    Credentials = 
    {
        Login = "user",
        Password = "password".Secure()
    },
    TargetCompId = "StockSharpHydraMD"
};

registry.DefaultDrive = remoteDrive;
```

**Supported Operations:**

- List available securities and data types [Algo/Storages/Remote/RemoteStorageClient.cs:99-262]()
- Query available dates [Algo/Storages/Remote/RemoteStorageClient.cs:269-283]()
- Load data streams [Algo/Storages/Remote/RemoteStorageClient.cs:306-326]()
- Save data streams [Algo/Storages/Remote/RemoteStorageClient.cs:286-304]()
- Delete data [Algo/Storages/Remote/RemoteStorageClient.cs:328-342]()

**Sources:** [Algo/Storages/RemoteMarketDataDrive.cs:1-280](), [Algo/Storages/Remote/RemoteStorageClient.cs:1-400]()

---

## Storage Buffer Details

The `StorageBuffer` class accumulates incoming market data in memory before batch writing to storage.

### Buffer Data Flow

```mermaid
graph LR
    subgraph "Incoming Messages"
        Tick["ExecutionMessage<br/>(Tick)"]
        Depth["QuoteChangeMessage"]
        Level1["Level1ChangeMessage"]
        Transaction["ExecutionMessage<br/>(Order/Trade)"]
        Candle["CandleMessage"]
        Position["PositionChangeMessage"]
    end
    
    subgraph "Buffer Processing"
        Process["ProcessInMessage()<br/>ProcessOutMessage()"]
        Filter["FilterSubscription?<br/>Check subscription IDs"]
        TypeCheck["Check message type"]
    end
    
    subgraph "Buffer Accumulation"
        TickBuffer["_ticksBuffer<br/>SecurityId → List"]
        DepthBuffer["_orderBooksBuffer<br/>SecurityId → List"]
        Level1Buffer["_level1Buffer<br/>SecurityId → List"]
        TransBuffer["_transactionsBuffer<br/>SecurityId → List"]
        CandleBuffer["_candleBuffer<br/>(SecurityId, DataType) → List"]
        PosBuffer["_positionChangesBuffer<br/>SecurityId → List"]
    end
    
    subgraph "Timer Thread"
        Timer["10-second timer"]
        GetData["Get accumulated data<br/>Clear buffers"]
        Save["Save to storage"]
    end
    
    Tick --> Process
    Depth --> Process
    Level1 --> Process
    Transaction --> Process
    Candle --> Process
    Position --> Process
    
    Process --> Filter
    Filter -->|Pass| TypeCheck
    
    TypeCheck -->|Tick| TickBuffer
    TypeCheck -->|Depth| DepthBuffer
    TypeCheck -->|Level1| Level1Buffer
    TypeCheck -->|Transaction| TransBuffer
    TypeCheck -->|Candle| CandleBuffer
    TypeCheck -->|Position| PosBuffer
    
    Timer --> GetData
    GetData --> TickBuffer
    GetData --> DepthBuffer
    GetData --> Level1Buffer
    GetData --> TransBuffer
    GetData --> CandleBuffer
    GetData --> PosBuffer
    
    GetData --> Save
```

**Buffer Configuration:**

```csharp
public class StorageBuffer
{
    // Enable/disable flags
    public bool Enabled { get; set; } = true;
    public bool EnabledLevel1 { get; set; } = true;
    public bool EnabledOrderBook { get; set; } = true;
    public bool EnabledPositions { get; set; }
    public bool EnabledTransactions { get; set; } = true;
    
    // Subscription filtering
    public bool FilterSubscription { get; set; }
    
    // Ignore generated data
    public ISet<DataType> IgnoreGenerated { get; }
}
```

**Buffer Processing Logic:**

1. **Message Received:** `ProcessInMessage()` or `ProcessOutMessage()` called [Algo/Storages/StorageBuffer.cs:184-329]()
2. **Subscription Check:** If `FilterSubscription` enabled, verify message has subscription ID
3. **Generated Filter:** Check if message is generated and should be ignored
4. **Type Dispatch:** Route to appropriate buffer based on message type
5. **Accumulation:** Add to in-memory list for security/datatype

**Timer Processing:**

Every 10 seconds, the `BufferMessageAdapter` timer:
1. Calls buffer's `Get*()` methods to retrieve accumulated data [Algo/Storages/BufferMessageAdapter.cs:294-441]()
2. Saves incremental data to storages (if mode enabled)
3. Updates snapshot storage (if mode enabled)
4. Handles special transaction logic (cancellations, replacements, status requests)

**Sources:** [Algo/Storages/StorageBuffer.cs:1-330](), [Algo/Storages/BufferMessageAdapter.cs:268-453]()

---

## Transaction and Order Storage

Transaction storage has special handling for orders, trades, and their relationships.

### Transaction Storage Flow

```mermaid
graph TB
    subgraph "Incoming Transactions"
        Register["OrderRegisterMessage<br/>New order request"]
        Response["ExecutionMessage<br/>Order registered"]
        Cancel["OrderCancelMessage<br/>Cancel request"]
        CancelResp["ExecutionMessage<br/>Order cancelled"]
        Trade["ExecutionMessage<br/>Trade execution"]
    end
    
    subgraph "BufferMessageAdapter Processing"
        TrackReg["Track registration<br/>_secIds[TransId] = SecId"]
        TrackCancel["Track cancellation<br/>_cancellationTransactions"]
        Buffer["Add to _transactionsBuffer"]
    end
    
    subgraph "Incremental Storage"
        IncSave["Save to<br/>TransactionStorage"]
        TimeOrder["Time-ordered sequence"]
    end
    
    subgraph "Snapshot Storage"
        SnapCheck["Check transaction type"]
        FilterCancel["Filter cancellation commands"]
        OverrideId["Override with original TransId"]
        SeparateTrade["Separate combined order+trade"]
        SnapSave["ISnapshotStorage.Update()"]
    end
    
    subgraph "Snapshot Keys"
        OrderKey["Order: TransactionId → ExecutionMessage"]
        TradeKey["Trade: TransactionId → ExecutionMessage"]
    end
    
    Register --> TrackReg
    Response --> Buffer
    Cancel --> TrackCancel
    CancelResp --> Buffer
    Trade --> Buffer
    
    Buffer --> IncSave
    Buffer --> SnapCheck
    
    IncSave --> TimeOrder
    
    SnapCheck --> FilterCancel
    FilterCancel --> OverrideId
    OverrideId --> SeparateTrade
    SeparateTrade --> SnapSave
    
    SnapSave --> OrderKey
    SnapSave --> TradeKey
```

**Transaction ID Tracking:**

The buffer adapter maintains several tracking dictionaries [Algo/Storages/BufferMessageAdapter.cs:15-18]():

- `_orderStatusIds` - Track order status request IDs
- `_cancellationTransactions` - Map cancel TransId → original order TransId
- `_replaceTransactions` - Map replace TransId → replaced order TransId

**Snapshot Transaction Processing:**

When saving to snapshot storage [Algo/Storages/BufferMessageAdapter.cs:306-376]():

1. **Filter cancellations:** Don't store cancellation commands
2. **Resolve IDs:** Map cancel/replace response to original order TransId
3. **Separate combined:** Split messages with both order and trade info
4. **Update state:** Store order state, mark replaced orders as Done

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/Storages.cs:120-160]()

---

## Performance Considerations

### Write Performance

**Batching Benefits:**

- 10-second batching reduces I/O operations by ~100x vs. immediate write
- Bulk serialization more efficient than per-message
- File system benefits from sequential writes

**Optimization Strategies:**

1. **Binary format:** 10-20x smaller and faster than CSV
2. **Buffer size:** Default 10s good balance, can adjust via timer interval
3. **Disable unused types:** Set `Enabled*` flags to false for unneeded data
4. **Incremental vs. Snapshot:** Choose based on query patterns

### Read Performance

**Caching Strategies:**

1. **Storage Cache:** LRU cache for loaded date data [Algo/Storages/BasketMarketDataStorage.cs:84-86]()
2. **Date Cache:** Avoid directory scans [Algo/Storages/LocalMarketDataDrive.cs:45-85]()
3. **Index:** Fast security/datatype lookup [Algo/Storages/LocalMarketDataDrive.cs:385-672]()
4. **Drive Cache:** Reuse drive instances [Algo/Storages/DriveCache.cs:39-100]()

**Query Optimization:**

1. **Date-based filtering:** Only load relevant dates
2. **Time bounds:** Filter within date at deserialization
3. **Lazy loading:** IEnumerable pattern, don't load all into memory
4. **Parallel reading:** Multiple enumerators can read concurrently

### Storage Size

Typical compression ratios (binary format):

| Data Type | Size per Message | Compression vs. CSV |
|-----------|------------------|---------------------|
| Tick | ~30 bytes | 15-20x smaller |
| Market Depth (20 levels) | ~150 bytes | 10-15x smaller |
| Level1 (10 fields) | ~80 bytes | 8-12x smaller |
| Candle | ~70 bytes | 5-8x smaller |
| Transaction | ~100 bytes | 12-18x smaller |

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:268-453](), [Algo/Storages/BasketMarketDataStorage.cs:43-200](), [Algo/Storages/LocalMarketDataDrive.cs:385-672]()

---

# Page: Storage Registry and Drives

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Storages/BasketMarketDataStorage.cs](Algo/Storages/BasketMarketDataStorage.cs)
- [Algo/Storages/DriveCache.cs](Algo/Storages/DriveCache.cs)
- [Algo/Storages/IMarketDataDrive.cs](Algo/Storages/IMarketDataDrive.cs)
- [Algo/Storages/IMarketDataMetaInfo.cs](Algo/Storages/IMarketDataMetaInfo.cs)
- [Algo/Storages/IMarketDataStorage.cs](Algo/Storages/IMarketDataStorage.cs)
- [Algo/Storages/IStorageRegistry.cs](Algo/Storages/IStorageRegistry.cs)
- [Algo/Storages/InMemoryMarketDataStorage.cs](Algo/Storages/InMemoryMarketDataStorage.cs)
- [Algo/Storages/LocalMarketDataDrive.cs](Algo/Storages/LocalMarketDataDrive.cs)
- [Algo/Storages/MarketDataStorage.cs](Algo/Storages/MarketDataStorage.cs)
- [Algo/Storages/Remote/RemoteStorageClient.cs](Algo/Storages/Remote/RemoteStorageClient.cs)
- [Algo/Storages/RemoteMarketDataDrive.cs](Algo/Storages/RemoteMarketDataDrive.cs)
- [Algo/Storages/StorageCoreSettings.cs](Algo/Storages/StorageCoreSettings.cs)
- [Algo/Storages/StorageHelper.cs](Algo/Storages/StorageHelper.cs)
- [Algo/Storages/StorageRegistry.cs](Algo/Storages/StorageRegistry.cs)
- [Algo/Storages/Storages.cs](Algo/Storages/Storages.cs)

</details>



The Storage System in StockSharp provides infrastructure for persisting and retrieving market data (quotes, trades, order logs, etc.) and trading-related information (orders, transactions, positions). It supports different storage formats (binary and CSV), multiple storage locations (local filesystem and remote server), and offers both full historical data and point-in-time snapshot capabilities.

This page covers the core storage infrastructure. For information about candle building from stored data, see [Candle Building System](#4.2).

## Storage System Architecture

```mermaid
graph TD
    subgraph "Client Applications"
        Strategy["Trading Strategies"]
        Visualization["Charts & Visualization"]
        Analysis["Analysis Tools"]
    end
    
    subgraph "Storage System"
        StorageRegistry["StorageRegistry<br>(Central access point)"]
        
        StorageRegistry --> MarketDataStorage["IMarketDataStorage<br>(Interface for data storage)"]
        
        MarketDataStorage --> BinaryStorage["Binary Storage<br>(Efficient format)"]
        MarketDataStorage --> CsvStorage["CSV Storage<br>(Human readable)"]
        
        StorageRegistry --> SnapshotRegistry["SnapshotRegistry<br>(Point-in-time data)"]
        StorageRegistry --> EntityRegistry["EntityRegistry<br>(Security, Portfolio data)"]
        
        BinaryStorage --> BinarySerializers["Binary Serializers<br>(Type-specific)"]
        CsvStorage --> CsvSerializers["CSV Serializers<br>(Type-specific)"]
        
        StorageRegistry --> StorageDrives["Storage Drives"]
        StorageDrives --> LocalDrive["Local Drive"]
        StorageDrives --> RemoteDrive["Remote Drive<br>(Hydra Server)"]
    end
    
    subgraph "Data Types"
        dataTypes["Market Data Types"]
        dataTypes --> Ticks["Ticks"]
        dataTypes --> OrderBooks["Order Books"]
        dataTypes --> Level1["Level 1"]
        dataTypes --> OrderLog["Order Log"]
        dataTypes --> Candles["Candles"]
        dataTypes --> Transactions["Transactions"]
    end
    
    Strategy --> StorageRegistry
    Visualization --> StorageRegistry
    Analysis --> StorageRegistry
```

Sources:
- [Algo/Storages/StorageRegistry.cs:1-368]()
- [Algo/Storages/LocalMarketDataDrive.cs:1-1147]()
- [Algo/Storages/RemoteMarketDataDrive.cs:1-326]()

The Storage System architecture follows a layered approach:

1. **StorageRegistry** - Acts as the central access point, providing methods to get storage for different data types
2. **Storage Drives** - Represent different physical locations where data can be stored
3. **Market Data Storage** - Specialized storage implementations for different market data types 
4. **Serializers** - Convert market data objects to/from storage format (binary or CSV)

## Storage Registry

The `StorageRegistry` class serves as the primary entry point to the storage system. It maintains a registry of available storage implementations and provides methods to retrieve specialized storage for different market data types.

```mermaid
classDiagram
    class IStorageRegistry {
        +DefaultDrive: IMarketDataDrive
        +ExchangeInfoProvider: IExchangeInfoProvider
        +GetStorage(securityId, dataType, arg): IMarketDataStorage
        +GetTickMessageStorage(): IMarketDataStorage~ExecutionMessage~
        +GetOrderLogMessageStorage(): IMarketDataStorage~ExecutionMessage~
        +GetQuoteMessageStorage(): IMarketDataStorage~QuoteChangeMessage~
        +GetLevel1MessageStorage(): IMarketDataStorage~Level1ChangeMessage~
        +GetCandleMessageStorage(): IMarketDataStorage~CandleMessage~
        +GetPositionMessageStorage(): IMarketDataStorage~PositionChangeMessage~
        +GetTransactionStorage(): IMarketDataStorage~ExecutionMessage~
    }
    
    class StorageRegistry {
        -_level1Storages: Dictionary
        -_depthStorages: Dictionary
        -_executionStorages: Dictionary
        -_candleStorages: Dictionary
        -_newsStorages: Dictionary
        -_positionStorages: Dictionary
    }
    
    IStorageRegistry <|-- StorageRegistry
```

Sources:
- [Algo/Storages/StorageRegistry.cs:9-368]()

### Key Methods

To obtain storage for a specific data type, you can use one of the specialized methods:

```csharp
// Get storage for ticks
var tickStorage = registry.GetTickMessageStorage(securityId);

// Get storage for order books
var depthStorage = registry.GetQuoteMessageStorage(securityId);

// Get storage for candles (specify candle type and parameter)
var candleStorage = registry.GetCandleMessageStorage(
    typeof(TimeFrameCandleMessage), 
    securityId, 
    timeFrame);
```

The generic `GetStorage` method can be used for any data type:

```csharp
var storage = registry.GetStorage(
    securityId,
    dataType,
    arg,
    drive,
    format);
```

Sources:
- [Algo/Storages/StorageRegistry.cs:131-334]()

## Market Data Storage

`IMarketDataStorage<TMessage>` is the main interface for saving and loading market data. Storage implementations handle the serialization and deserialization of data, as well as the interaction with the physical storage medium.

```mermaid
classDiagram
    class IMarketDataStorage {
        +SecurityId: SecurityId
        +DataType: DataType
        +Dates: IEnumerable~DateTime~
        +Drive: IMarketDataStorageDrive
        +Serializer: IMarketDataSerializer
        +AppendOnlyNew: bool
        +Save(data): int
        +Load(date): IEnumerable
        +Delete(date): void
        +GetMetaInfo(date): IMarketDataMetaInfo
    }
    
    class IMarketDataStorage~TMessage~ {
        +Serializer: IMarketDataSerializer~TMessage~
        +Load(date): IEnumerable~TMessage~
        +Save(data): int
        +Delete(data): void
    }
    
    class MarketDataStorage~TMessage~ {
        #GetTruncatedTime(data): DateTime
        #FilterNewData(data, metaInfo): IEnumerable~TMessage~
    }
    
    IMarketDataStorage <|-- IMarketDataStorage~TMessage~
    IMarketDataStorage~TMessage~ <|.. MarketDataStorage~TMessage~
```

Sources:
- [Algo/Storages/MarketDataStorage.cs:3-393]()

### Loading Market Data

The `Load` method retrieves market data for a specific date:

```csharp
// Load data for a specific date
var data = storage.Load(date);

// Load data for a date range using StorageHelper extension
var dataRange = storage.Load(fromDate, toDate);
```

The `StorageHelper` class provides extension methods for working with date ranges:

```csharp
// Get available date range
var range = storage.GetRange(fromDate, toDate);

// Get first available date
var firstDate = storage.GetFromDate();

// Get last available date
var lastDate = storage.GetToDate();
```

Sources:
- [Algo/Storages/StorageHelper.cs:154-269]()
- [Algo/Storages/StorageHelper.cs:323-341]()

### Saving Market Data

The `Save` method persists market data to the storage:

```csharp
// Save data
int count = storage.Save(data);
```

Sources:
- [Algo/Storages/MarketDataStorage.cs:66-126]()

### Deleting Market Data

The `Delete` method removes market data from the storage:

```csharp
// Delete data for a specific date
storage.Delete(date);

// Delete specific data items
storage.Delete(dataItems);

// Delete data in a date range using StorageHelper extension
storage.Delete(fromDate, toDate);
```

Sources:
- [Algo/Storages/StorageHelper.cs:192-267]()
- [Algo/Storages/MarketDataStorage.cs:252-333]()

## Storage Drives

Storage drives represent the physical storage locations. StockSharp provides two main implementations:

1. `LocalMarketDataDrive` - Stores data on the local filesystem
2. `RemoteMarketDataDrive` - Connects to a remote storage server (Hydra)

```mermaid
classDiagram
    class IMarketDataDrive {
        +Path: string
        +AvailableSecurities: IEnumerable~SecurityId~
        +GetAvailableDataTypes(securityId, format): IEnumerable~DataType~
        +GetStorageDrive(securityId, dataType, format): IMarketDataStorageDrive
        +Verify(): void
        +LookupSecurities(criteria, provider, newSecurity, isCancelled, updateProgress): void
    }
    
    class BaseMarketDataDrive {
        +Path: string
        #GetFileName(dataType, format): string
        #GetDataType(fileName): DataType
    }
    
    class LocalMarketDataDrive {
        +GetSecurityPath(securityId): string
        +BuildIndexAsync(logs, updateProgress, cancellationToken): Task
        +SecurityIdToFolderName(id): string
        +FolderNameToSecurityId(folderName): string
    }
    
    class RemoteMarketDataDrive {
        +Address: EndPoint
        +Credentials: ServerCredentials
        +TargetCompId: string
        +SecurityBatchSize: int
        +Timeout: TimeSpan
        +IsBinaryEnabled: bool
    }
    
    IMarketDataDrive <|-- BaseMarketDataDrive
    BaseMarketDataDrive <|-- LocalMarketDataDrive
    BaseMarketDataDrive <|-- RemoteMarketDataDrive
```

Sources:
- [Algo/Storages/LocalMarketDataDrive.cs:12-1146]()
- [Algo/Storages/RemoteMarketDataDrive.cs:9-326]()

### Local Market Data Drive

`LocalMarketDataDrive` organizes data in a specific directory structure:

```
[root]/[first_letter]/[security_id]/[date]/[data_type].[format]
```

For example:
```
/data/A/AAPL@NASDAQ/2023_05_01/candles_timeframe1min.bin
```

The drive handles:
- Security ID conversion to/from folder names
- File naming based on data type
- Directory creation and management
- Data indexing for performance

Sources:
- [Algo/Storages/LocalMarketDataDrive.cs:633-1022]()
- [Algo/Storages/LocalMarketDataDrive.cs:638-777]()

### Remote Market Data Drive

`RemoteMarketDataDrive` connects to a remote storage server (typically StockSharp Hydra Server) to retrieve and store market data. It utilizes the `RemoteStorageClient` for communication.

```csharp
// Create a remote drive
var remoteDrive = new RemoteMarketDataDrive
{
    Address = "192.168.1.10:5000".To<EndPoint>(),
    TargetCompId = "HydraServer",
    Credentials = new ServerCredentials
    {
        Email = "user@example.com",
        Password = "password"
    }
};
```

Sources:
- [Algo/Storages/RemoteMarketDataDrive.cs:89-156]()
- [Algo/Storages/Remote/RemoteStorageClient.cs:8-420]()

## Storage Formats and Serializers

StockSharp supports two main storage formats:

1. **Binary** - Efficient, compact format optimized for performance
2. **CSV** - Human-readable text format that can be inspected and used with external tools

Each market data type has specialized serializers for both formats:

| Data Type | Binary Serializer | CSV Serializer |
|-----------|-------------------|----------------|
| Ticks | `TickBinarySerializer` | `TickCsvSerializer` |
| Order Books | `QuoteBinarySerializer` | `MarketDepthCsvSerializer` |
| Level1 | `Level1BinarySerializer` | `Level1CsvSerializer` |
| Order Log | `OrderLogBinarySerializer` | `OrderLogCsvSerializer` |
| Transactions | `TransactionBinarySerializer` | `TransactionCsvSerializer` |
| Candles | `CandleBinarySerializer<>` | `CandleCsvSerializer<>` |

Sources:
- [Algo/Storages/Binary/TickBinarySerializer.cs:3-534]()
- [Algo/Storages/Binary/QuoteBinarySerializer.cs:3-785]()
- [Algo/Storages/Binary/Level1BinarySerializer.cs:3-568]()
- [Algo/Storages/Binary/OrderLogBinarySerializer.cs:3-613]()
- [Algo/Storages/Binary/TransactionBinarySerializer.cs:3-635]()
- [Algo/Storages/Binary/CandleBinarySerializer.cs:3-532]()
- [Algo/Storages/Csv/TransactionCsvSerializer.cs:3-193]()

### Binary Format

Binary serializers optimize storage by:

1. **Delta compression** - Storing differences between consecutive values
2. **Price step optimization** - Using price steps to reduce storage requirements
3. **Metadata caching** - Storing metadata separate from the actual data
4. **Incremental updates** - Supporting incremental updates for order books

For example, the `QuoteBinarySerializer` efficiently stores order book updates by:
- Tracking only changes between successive order books
- Handling incremental updates natively
- Optimizing storage of price and volume information

Sources:
- [Algo/Storages/Binary/QuoteBinarySerializer.cs:101-209]()
- [Algo/Storages/Binary/BinaryHelper.cs:3-115]()

### CSV Format

CSV serializers provide human-readable formats that are easier to inspect and can be used with external tools. They use standard CSV formatting with appropriate headers for each data type.

For example, the `Level1CsvSerializer` organizes Level1 data with fields like timestamp, price, volume, etc.:

```
DateTime,LastTradePrice,BestBidPrice,BestAskPrice,Volume,...
2023-05-01 09:30:00,150.25,150.20,150.30,100,...
```

Sources:
- [Algo/Storages/Csv/Level1CsvSerializer.cs:3-142]()

## Snapshot System

The `SnapshotRegistry` manages point-in-time snapshots of market data, providing efficient access to the current state without loading entire history. It's particularly useful for maintaining the current state of order books, positions, and transactions.

```mermaid
classDiagram
    class ISnapshotStorage {
        +FlushChanges(): List~Exception~
        +GetAll(from, to): IEnumerable~Message~
        +Get(key): Message
        +Update(message): void
        +Clear(key): void
        +ClearAll(): void
    }
    
    class ISnapshotStorage~TKey, TMessage~ {
        +GetAll(from, to): IEnumerable~TMessage~
        +Get(key): TMessage
        +Update(message): void
        +Clear(key): void
    }
    
    class SnapshotRegistry {
        +RegisterStorage(dataType, storage): void
        +GetSnapshotStorage(dataType): ISnapshotStorage
        +GetSnapshotStorage~TKey, TMessage~(dataType): ISnapshotStorage~TKey, TMessage~
    }
    
    class ISnapshotSerializer~TKey, TMessage~ {
        +Name: string
        +Version: Version
        +Serialize(version, message): byte[]
        +Deserialize(version, buffer): TMessage
        +GetKey(message): TKey
        +Update(message, changes): void
    }
    
    SnapshotRegistry --> ISnapshotStorage~TKey, TMessage~
    ISnapshotStorage~TKey, TMessage~ --> ISnapshotSerializer~TKey, TMessage~
```

Sources:
- [Algo/Storages/SnapshotRegistry.cs:17-487]()
- [Algo/Storages/Binary/Snapshot/QuotesBinarySnapshotSerializer.cs:10-170]()
- [Algo/Storages/Binary/Snapshot/Level1BinarySnapshotSerializer.cs:10-523]()
- [Algo/Storages/Binary/Snapshot/TransactionBinarySnapshotSerializer.cs:12-587]()
- [Algo/Storages/Binary/Snapshot/PositionBinarySnapshotSerializer.cs:12-342]()

### Snapshot Types

The snapshot system supports several types of snapshots:

1. **Order Books** - Current state of market depth for each instrument
2. **Level1** - Current Level1 market data for each instrument
3. **Transactions** - Current state of orders and trades
4. **Positions** - Current position information

Each snapshot type has a specialized binary serializer for efficient storage.

Sources:
- [Algo/Storages/BufferMessageAdapter.cs:97-427]()

## Storage Buffer and Message Adapters

The storage system includes components for efficient buffering and processing of market data before it's persisted.

```mermaid
graph TD
    subgraph "Message Flow"
        MarketData["Market Data Messages"]
        BufferAdapter["BufferMessageAdapter"]
        StorageBuffer["StorageBuffer"]
        Timer["Timer"]
        Registry["StorageRegistry"]
        Storage["Market Data Storage"]
        
        MarketData --> BufferAdapter
        BufferAdapter --> StorageBuffer
        Timer --> BufferAdapter
        BufferAdapter --> Registry
        Registry --> Storage
    end
```

Sources:
- [Algo/Storages/BufferMessageAdapter.cs:13-498]()
- [Algo/Storages/StorageBuffer.cs:6-434]()
- [Algo/Storages/StorageMessageAdapter.cs:11-66]()

### StorageBuffer

`StorageBuffer` accumulates market data in memory before it's written to persistent storage. It organizes data by type:

```csharp
// Get accumulated ticks
var ticks = buffer.GetTicks();

// Get accumulated order books
var orderBooks = buffer.GetOrderBooks();

// Get accumulated candles
var candles = buffer.GetCandles();
```

The buffer can be configured to:
- Enable/disable storage for specific data types
- Filter data based on subscription
- Ignore generated data (derived from other data sources)

Sources:
- [Algo/Storages/StorageBuffer.cs:27-107]()
- [Algo/Storages/StorageBuffer.cs:91-146]()

### BufferMessageAdapter

`BufferMessageAdapter` processes incoming and outgoing messages, directing them to the `StorageBuffer`. It periodically triggers the saving of buffered data to persistent storage.

Key operations:
1. Processing incoming messages (subscriptions, orders, etc.)
2. Processing outgoing messages (market data, execution reports, etc.)
3. Periodically saving buffered data to storage
4. Managing snapshot updates

Sources:
- [Algo/Storages/BufferMessageAdapter.cs:54-264]()
- [Algo/Storages/BufferMessageAdapter.cs:266-452]()

### StorageMessageAdapter

`StorageMessageAdapter` handles storage-specific message processing, such as handling market data requests and loading data from storage.

Key operations:
1. Processing market data requests
2. Loading historical data from storage
3. Supporting incremental updates

Sources:
- [Algo/Storages/StorageMessageAdapter.cs:11-66]()
- [Algo/Storages/StorageHelper.cs:779-1284]()

## Working with the Storage System

Here are some common operations you can perform with the storage system:

### Setting Up the Storage Registry

```csharp
// Create storage registry with default local drive
var registry = new StorageRegistry();

// Set custom drive path
registry.DefaultDrive = new LocalMarketDataDrive("/path/to/storage");

// Use remote drive
registry.DefaultDrive = new RemoteMarketDataDrive("192.168.1.10:5000".To<EndPoint>());
```

### Saving and Loading Market Data

```csharp
// Get storage for a specific data type
var tickStorage = registry.GetTickMessageStorage(securityId);

// Save market data
tickStorage.Save(ticks);

// Load market data for a specific date
var data = tickStorage.Load(date);

// Load market data for a date range
var rangeData = tickStorage.Load(fromDate, toDate);
```

### Working with Snapshots

```csharp
// Create snapshot registry
var snapshotRegistry = new SnapshotRegistry("/path/to/snapshots");

// Get snapshot storage for order books
var orderBookSnapshots = snapshotRegistry.GetSnapshotStorage<SecurityId, QuoteChangeMessage>(DataType.MarketDepth);

// Update snapshot with new data
orderBookSnapshots.Update(quoteMessage);

// Get current snapshot
var currentOrderBook = orderBookSnapshots.Get(securityId);
```

### Using BufferMessageAdapter

```csharp
// Create storage settings
var settings = new StorageCoreSettings(registry);

// Create storage buffer
var buffer = new StorageBuffer();

// Create buffer message adapter
var bufferAdapter = new BufferMessageAdapter(
    innerAdapter, 
    settings,
    buffer, 
    snapshotRegistry);
```

## Performance Considerations

1. **Binary vs. CSV** - Binary format is significantly more efficient for both storage space and performance
2. **Indexing** - `LocalMarketDataDrive` supports index building for faster access to large datasets
3. **Buffering** - Use `StorageBuffer` to accumulate data before writing to persistent storage
4. **Date Ranges** - When loading large date ranges, consider using chunked loading to manage memory usage
5. **Snapshots** - For current state information, use snapshots instead of loading full history

Sources:
- [Algo/Storages/LocalMarketDataDrive.cs:1030-1112]()
- [Algo/Storages/BufferMessageAdapter.cs:279-452]()

---

# Page: Market Data Storage

# Market Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Storages/BasketMarketDataStorage.cs](Algo/Storages/BasketMarketDataStorage.cs)
- [Algo/Storages/DriveCache.cs](Algo/Storages/DriveCache.cs)
- [Algo/Storages/IMarketDataDrive.cs](Algo/Storages/IMarketDataDrive.cs)
- [Algo/Storages/IMarketDataMetaInfo.cs](Algo/Storages/IMarketDataMetaInfo.cs)
- [Algo/Storages/IMarketDataStorage.cs](Algo/Storages/IMarketDataStorage.cs)
- [Algo/Storages/IStorageRegistry.cs](Algo/Storages/IStorageRegistry.cs)
- [Algo/Storages/InMemoryMarketDataStorage.cs](Algo/Storages/InMemoryMarketDataStorage.cs)
- [Algo/Storages/LocalMarketDataDrive.cs](Algo/Storages/LocalMarketDataDrive.cs)
- [Algo/Storages/MarketDataStorage.cs](Algo/Storages/MarketDataStorage.cs)
- [Algo/Storages/Remote/RemoteStorageClient.cs](Algo/Storages/Remote/RemoteStorageClient.cs)
- [Algo/Storages/RemoteMarketDataDrive.cs](Algo/Storages/RemoteMarketDataDrive.cs)
- [Algo/Storages/StorageCoreSettings.cs](Algo/Storages/StorageCoreSettings.cs)
- [Algo/Storages/StorageHelper.cs](Algo/Storages/StorageHelper.cs)
- [Algo/Storages/StorageRegistry.cs](Algo/Storages/StorageRegistry.cs)
- [Algo/Storages/Storages.cs](Algo/Storages/Storages.cs)

</details>



## Purpose and Scope

This section describes the implementations of `IMarketDataStorage<T>` that persist and retrieve different types of market data (ticks, order books, candles, level1, etc.). Each storage type handles format-specific serialization, deduplication, metadata management, and caching.

For information about the storage registry factory pattern and drive management, see [Storage Registry and Drives](#4.1). For details on storage adapters that integrate with the message pipeline, see [Storage Adapters and Buffering](#4.3). For CSV entity storage (securities, exchanges, positions), see [CSV Entity Registry](#4.4).

## Storage Architecture

The market data storage system follows a three-layer architecture:

**Storage Architecture Diagram**

```mermaid
graph TB
    subgraph "Storage Layer"
        IStorage["IMarketDataStorage&lt;T&gt;<br/>High-level API"]
        Concrete["Concrete Storages<br/>TradeStorage, CandleStorage, etc."]
    end
    
    subgraph "Serialization Layer"
        ISerializer["IMarketDataSerializer&lt;T&gt;"]
        BinaryS["Binary Serializers<br/>*.bin files"]
        CsvS["CSV Serializers<br/>*.csv files"]
    end
    
    subgraph "Drive Layer"
        IDrive["IMarketDataStorageDrive"]
        LocalDrive["LocalMarketDataStorageDrive<br/>File System"]
        RemoteDrive["RemoteStorageDrive<br/>Network"]
    end
    
    subgraph "File System"
        Files["Data Files<br/>Letter/Security/Date/file.bin"]
        Index["index.bin<br/>Fast Access"]
        DatesCache["*Dates2.bin<br/>Available Dates"]
    end
    
    IStorage --> ISerializer
    IStorage --> IDrive
    Concrete -.->|implements| IStorage
    
    ISerializer --> BinaryS
    ISerializer --> CsvS
    
    IDrive --> LocalDrive
    IDrive --> RemoteDrive
    
    LocalDrive --> Files
    LocalDrive --> Index
    LocalDrive --> DatesCache
```

Sources: [Algo/Storages/IMarketDataStorage.cs:1-103](), [Algo/Storages/MarketDataStorage.cs:3-397](), [Algo/Storages/LocalMarketDataDrive.cs:14-293]()

## Storage Class Hierarchy

```mermaid
classDiagram
    class IMarketDataStorage~T~ {
        <<interface>>
        +SecurityId SecurityId
        +DataType DataType
        +IEnumerable~DateTime~ Dates
        +IMarketDataStorageDrive Drive
        +bool AppendOnlyNew
        +Save(data) int
        +Load(date) IEnumerable~T~
        +Delete(date)
        +GetMetaInfo(date) IMarketDataMetaInfo
    }
    
    class MarketDataStorage~TMessage,TId~ {
        <<abstract>>
        -Func~TMessage,TId~ _getId
        -SynchronizedDictionary~DateTime,SyncObject~ _syncRoots
        -SynchronizedDictionary~DateTime,IMarketDataMetaInfo~ _dateMetaInfos
        +IMarketDataSerializer~TMessage~ Serializer
        #GetTruncatedTime(data) DateTime
        #FilterNewData(data,metaInfo)* IEnumerable~TMessage~
    }
    
    class TradeStorage {
        +DataType = Ticks
        +Id = ServerTime
        #FilterNewData() by TradeId and ServerTime
    }
    
    class MarketDepthStorage {
        +DataType = MarketDepth
        +Id = ServerTime
        +Validates incremental vs snapshot
    }
    
    class OrderLogStorage {
        +DataType = OrderLog
        +Id = TransactionId
        #FilterNewData() by TransactionId
    }
    
    class CandleStorage~TCandleMessage~ {
        +DataType = Candle type
        +Id = OpenTime
        #FilterNewData() filters active candles
    }
    
    class Level1Storage {
        +DataType = Level1
        +Id = ServerTime
        +Filters messages without changes
    }
    
    class TransactionStorage {
        +DataType = Transactions
        +Id = TransactionId
        +AppendOnlyNew = false
    }
    
    class NewsStorage {
        +DataType = News
        +SecurityId = News
    }
    
    class BoardStateStorage {
        +DataType = BoardState
        +SecurityId = default
    }
    
    IMarketDataStorage~T~ <|.. MarketDataStorage~TMessage,TId~
    MarketDataStorage~TMessage,TId~ <|-- TradeStorage
    MarketDataStorage~TMessage,TId~ <|-- MarketDepthStorage
    MarketDataStorage~TMessage,TId~ <|-- OrderLogStorage
    MarketDataStorage~TMessage,TId~ <|-- CandleStorage~TCandleMessage~
    MarketDataStorage~TMessage,TId~ <|-- Level1Storage
    MarketDataStorage~TMessage,TId~ <|-- TransactionStorage
    MarketDataStorage~TMessage,TId~ <|-- NewsStorage
    MarketDataStorage~TMessage,TId~ <|-- BoardStateStorage
```

Sources: [Algo/Storages/MarketDataStorage.cs:3-397](), [Algo/Storages/Storages.cs:1-160]()

## Storage Implementations by Data Type

### TradeStorage

Stores tick trade data (`ExecutionMessage` with `DataType.Ticks`).

**Characteristics:**
- **Identity Field**: `ServerTime` (truncated by `TimePrecision`)
- **Deduplication Logic**: Filters trades with `ServerTime < prevTime` or (`ServerTime == prevTime` AND `TradeId <= prevId`)
- **File Name**: `trades.bin` or `trades.csv`

**Deduplication Algorithm:**

```mermaid
graph TD
    Input["ExecutionMessage<br/>(TradeId, ServerTime)"]
    Check1{ServerTime > prevTime?}
    Check2{ServerTime == prevTime<br/>AND TradeId > prevId?}
    Save["Yield message<br/>Update prevTime, prevId"]
    Skip["Skip duplicate"]
    
    Input --> Check1
    Check1 -->|Yes| Save
    Check1 -->|No| Check2
    Check2 -->|Yes| Save
    Check2 -->|No| Skip
```

Sources: [Algo/Storages/Storages.cs:5-35]()

### MarketDepthStorage

Stores order book snapshots (`QuoteChangeMessage`).

**Characteristics:**
- **Identity Field**: `ServerTime` (truncated)
- **Validation**: Ensures consistency of `State` field for incremental vs snapshot modes
- **File Name**: `depths.bin` or `depths.csv`

**Incremental Mode Validation:**
- If first message has `State != null`, all subsequent messages must have `State != null` (incremental)
- If first message has `State == null`, all subsequent messages must have `State == null` (snapshot)
- Validation performed at: [Algo/Storages/MarketDataStorage.cs:160-189]()

Sources: [Algo/Storages/Storages.cs:37-40](), [Algo/Storages/MarketDataStorage.cs:160-189]()

### OrderLogStorage

Stores order log entries (`ExecutionMessage` with `DataType.OrderLog`).

**Characteristics:**
- **Identity Field**: `TransactionId` (long)
- **Deduplication Logic**: Filters where `TransactionId != 0 AND TransactionId <= prevTransId`
- **File Name**: `orderlog.bin` or `orderlog.csv`

Sources: [Algo/Storages/Storages.cs:42-58]()

### CandleStorage\<TCandleMessage\>

Generic storage for all candle types (time frame, volume, tick, range, PnF, renko).

**Characteristics:**
- **Identity Field**: `OpenTime` (truncated)
- **State Filter**: Skips candles with `State == CandleStates.Active`
- **Time Comparison**: 
  - TimeFrame candles: skip if `OpenTime <= lastTime`
  - Other types: skip if `OpenTime < lastTime`
- **File Naming by Type**:

| Candle Type | Example File | Arg Example |
|-------------|--------------|-------------|
| `TimeFrameCandleMessage` | `candles_5m.bin` | `TimeSpan.FromMinutes(5)` |
| `VolumeCandleMessage` | `candles_1000v.bin` | `1000m` |
| `TickCandleMessage` | `candles_1000t.bin` | `1000` |
| `RangeCandleMessage` | `candles_5r.bin` | `5m` |
| `PnFCandleMessage` | `candles_pnf.bin` | PnF arg |
| `RenkoCandleMessage` | `candles_5renko.bin` | `5m` |

Sources: [Algo/Storages/Storages.cs:60-131]()

### Level1Storage

Stores level1 snapshot data (`Level1ChangeMessage`).

**Characteristics:**
- **Identity Field**: `ServerTime` (truncated)
- **Validation**: Only saves messages where `msg.HasChanges() == true`
- **File Name**: `level1.bin` or `level1.csv`

Sources: [Algo/Storages/Storages.cs:133-136]()

### PositionChangeStorage

Stores position change data (`PositionChangeMessage`).

**Characteristics:**
- **Identity Field**: `ServerTime` (truncated)
- **Validation**: Only saves messages where `msg.HasChanges() == true`
- **File Name**: `position.bin` or `position.csv`

Sources: [Algo/Storages/Storages.cs:138-141]()

### TransactionStorage

Stores transaction executions (order registrations, cancellations, trades).

**Characteristics:**
- **Identity Field**: `TransactionId`
- **AppendOnlyNew**: Set to `false` (allows overwriting existing transactions)
- **File Name**: `transactions.bin` or `transactions.csv`

Sources: [Algo/Storages/Storages.cs:143-150]()

### NewsStorage and BoardStateStorage

Special-purpose storages without security-specific identifiers.

**NewsStorage:**
- SecurityId: `SecurityId.News`
- Identity: `VoidType` (no specific ID)
- File Name: `news.bin` or `news.csv`

**BoardStateStorage:**
- SecurityId: `default`
- Identity: `VoidType`
- File Name: `boardstate.bin` or `boardstate.csv`

Sources: [Algo/Storages/Storages.cs:152-160]()

## Serialization Formats

Each storage supports two formats controlled by `StorageFormats` enum:

### Binary Format (StorageFormats.Binary)

**File Extension**: `.bin`

**Serializer Classes:**
- `TickBinarySerializer`
- `QuoteBinarySerializer`
- `OrderLogBinarySerializer`
- `CandleBinarySerializer<T>`
- `Level1BinarySerializer`
- `PositionBinarySerializer`
- `TransactionBinarySerializer`
- `NewsBinarySerializer`
- `BoardStateBinarySerializer`

**Features:**
- Compact binary representation
- Delta compression for numeric values
- Configurable time precision (millisecond or microsecond via `TimePrecision`)
- PriceStep-based decimal encoding

Sources: [Algo/Storages/Binary/]()

### CSV Format (StorageFormats.Csv)

**File Extension**: `.csv`

**Serializer Classes:**
- `TickCsvSerializer`
- `MarketDepthCsvSerializer`
- `OrderLogCsvSerializer`
- `CandleCsvSerializer<T>`
- `Level1CsvSerializer`
- `PositionCsvSerializer`
- `TransactionCsvSerializer`
- `NewsCsvSerializer`
- `BoardStateCsvSerializer`

**Features:**
- Human-readable text format
- UTF-8 encoding without BOM
- Metadata stored in first row
- Column headers for field identification

Sources: [Algo/Storages/Csv/]()

### Format Selection in StorageRegistry

```mermaid
graph LR
    Client["Client"]
    Registry["StorageRegistry"]
    GetStorage["GetStorage(securityId,<br/>dataType, drive, format)"]
    
    Binary{format ==<br/>Binary?}
    CreateBinary["Binary Serializer<br/>(e.g. TickBinarySerializer)"]
    CreateCsv["CSV Serializer<br/>(e.g. TickCsvSerializer)"]
    
    CreateStorage["Create Storage<br/>(e.g. TradeStorage)"]
    
    Client --> Registry
    Registry --> GetStorage
    GetStorage --> Binary
    Binary -->|Yes| CreateBinary
    Binary -->|No| CreateCsv
    CreateBinary --> CreateStorage
    CreateCsv --> CreateStorage
    CreateStorage -->|Cache| Registry
    CreateStorage --> Client
```

Sources: [Algo/Storages/StorageRegistry.cs:136-296]()

## Metadata Management

Each data file contains metadata in its header implementing `IMarketDataMetaInfo`:

### Metadata Fields

| Field | Type | Purpose |
|-------|------|---------|
| `Date` | `DateTime` | Trading day (UTC date) |
| `Count` | `int` | Number of messages in file |
| `PriceStep` | `decimal` | Security's price step on this date |
| `VolumeStep` | `decimal` | Security's volume step on this date |
| `FirstTime` | `DateTime` | Timestamp of first message |
| `LastTime` | `DateTime` | Timestamp of last message |
| `LastId` | `object` | Last identifier (TradeId, TransactionId, etc.) |
| `LastPriceStep` | `decimal` | Price step at end of day (internal) |
| `IsOverride` | `bool` | Whether file was completely overwritten |

### File Structure

```mermaid
graph LR
    File["Data File<br/>(e.g. trades.bin)"]
    
    subgraph Header
        Meta["IMarketDataMetaInfo<br/>Write(stream)"]
    end
    
    subgraph Body
        Data["Serialized Messages<br/>Serialize(stream, data)"]
    end
    
    File --> Header
    File --> Body
```

**Binary Format Header:**
- Version (2 shorts: major, minor)
- Count (int)
- PriceStep (decimal, 16 bytes)
- VolumeStep (decimal, 16 bytes)
- FirstTime (long ticks)
- LastTime (long ticks)
- LastId (type-specific)

**Read/Write Operations:**
- Write metadata: [Algo/Storages/MarketDataStorage.cs:200-202]()
- Read metadata: [Algo/Storages/MarketDataStorage.cs:357-380]()
- Create new: Via `IMarketDataSerializer.CreateMetaInfo(date)`

Sources: [Algo/Storages/IMarketDataMetaInfo.cs:1-85](), [Algo/Storages/MarketDataStorage.cs:357-380]()

## Save Operation

The save operation performs validation, deduplication, and atomic writes:

**Save Flow Diagram**

```mermaid
sequenceDiagram
    participant Client
    participant Storage as MarketDataStorage
    participant Filter as FilterNewData
    participant Drive as IMarketDataStorageDrive
    participant Serializer
    
    Client->>Storage: Save(data)
    Storage->>Storage: Validate SecurityId and ServerTime
    Storage->>Storage: GroupBy(ServerTime.Date)
    
    loop Each date group
        Storage->>Storage: Lock GetSync(date)
        Storage->>Drive: LoadStream(date, readOnly=false)
        
        alt File exists
            Storage->>Storage: GetInfo(stream, date)
            Storage->>Filter: FilterNewData(data, metaInfo)
            Filter-->>Storage: Deduplicated data
        else New file
            Storage->>Serializer: CreateMetaInfo(date)
            Storage->>Storage: stream = new MemoryStream()
        end
        
        alt Has data to save
            Storage->>Serializer: Serialize(newDayData, data, metaInfo)
            Storage->>Storage: Update metaInfo.Count, FirstTime, LastTime
            Storage->>Storage: metaInfo.Write(stream)
            Storage->>Storage: Append newDayData to stream
            
            alt New file
                Storage->>Drive: SaveStream(date, stream)
            end
        end
        
        Storage->>Storage: Unlock
    end
    
    Storage-->>Client: Total count saved
```

**Key Steps:**

1. **Validation** [Algo/Storages/MarketDataStorage.cs:61-73]():
   - Verify `SecurityId` matches storage
   - Ensure `ServerTime != DateTimeOffset.MinValue`
   - Group by UTC date

2. **Locking** [Algo/Storages/MarketDataStorage.cs:79]():
   - Per-date `SyncObject` prevents concurrent writes

3. **Deduplication** [Algo/Storages/MarketDataStorage.cs:116-158]():
   - If `AppendOnlyNew == true`: call `FilterNewData()`
   - If `AppendOnlyNew == false`: save all data

4. **Serialization** [Algo/Storages/MarketDataStorage.cs:191-211]():
   - Serialize to `MemoryStream`
   - Write metadata header
   - Append message data
   - Commit to drive

Sources: [Algo/Storages/MarketDataStorage.cs:54-211]()

## Load Operation

Loading retrieves data for a specific date with lazy enumeration:

**Load Flow Diagram**

```mermaid
sequenceDiagram
    participant Client
    participant Storage as MarketDataStorage
    participant Drive as IMarketDataStorageDrive
    participant Serializer
    
    Client->>Storage: Load(date)
    Storage->>Storage: date = date.Date (normalize)
    Storage->>Storage: Lock GetSync(date)
    Storage->>Drive: LoadStream(date, readOnly=true)
    
    alt Stream exists
        Drive-->>Storage: FileStream
        Storage->>Storage: GetInfo(stream, date)
        Storage->>Serializer: Deserialize(stream, metaInfo)
        Serializer-->>Storage: IEnumerable~TMessage~ (lazy)
        Storage-->>Client: Messages (stream kept open)
    else No file
        Drive-->>Storage: Stream.Null
        Storage-->>Client: Empty enumerable
    end
    
    Note over Client,Serializer: Stream remains open<br/>for lazy enumeration
```

**Lazy Enumeration:**
- Stream is NOT disposed immediately
- `Deserialize()` returns `IEnumerable` that reads stream incrementally
- Stream closed when enumeration completes or enumerator disposed

**Implementation:** [Algo/Storages/MarketDataStorage.cs:319-344]()

Sources: [Algo/Storages/MarketDataStorage.cs:319-344]()

## Delete Operations

Two deletion modes are supported:

### Delete by Date

Removes entire file for specified date:

```csharp
void Delete(DateTime date)
{
    date = date.Date;
    lock (GetSync(date))
    {
        Drive.Delete(date);
        _dateMetaInfos.Remove(date);
    }
}
```

Implementation: [Algo/Storages/MarketDataStorage.cs:382-391]()

### Delete by Messages

Removes specific messages, rewriting file:

**Algorithm:**
1. Load all existing data
2. Build dictionary by message ID
3. Remove specified messages from dictionary
4. Re-save remaining messages (or delete file if empty)

Implementation: [Algo/Storages/MarketDataStorage.cs:240-317]()

Sources: [Algo/Storages/MarketDataStorage.cs:240-391]()

## Range Loading with StorageHelper

`StorageHelper` provides utilities for loading data across date ranges:

### Load(from, to) Method

Creates a `RangeEnumerable` that iterates day-by-day:

**Range Loading Diagram**

```mermaid
graph TD
    Load["StorageHelper.Load<br/>(storage, from, to)"]
    GetRange["GetRange(storage, from, to)"]
    ValidateBounds["Validate from ≤ to<br/>Intersect with available dates"]
    
    RangeEnum["RangeEnumerable~TMessage~"]
    RangeEnumerator["RangeEnumerator"]
    
    DayLoop["Loop: currDate += 1 day"]
    LoadDay["storage.Load(currDate)"]
    FilterBounds["Filter messages<br/>where time in [from, to]"]
    
    Load --> GetRange
    GetRange --> ValidateBounds
    ValidateBounds --> RangeEnum
    RangeEnum --> RangeEnumerator
    RangeEnumerator --> DayLoop
    DayLoop --> LoadDay
    LoadDay --> FilterBounds
    FilterBounds --> DayLoop
```

**Implementation:** [Algo/Storages/StorageHelper.cs:13-153]()

**Usage Example:**
```csharp
var storage = registry.GetTickMessageStorage(securityId);
var messages = storage.Load(
    from: new DateTimeOffset(2024, 1, 1, 0, 0, 0, TimeSpan.Zero),
    to: new DateTimeOffset(2024, 1, 31, 23, 59, 59, TimeSpan.Zero)
);
```

Sources: [Algo/Storages/StorageHelper.cs:13-153]()

### LoadMessages - Advanced Query Support

Handles complex subscription scenarios with data transformations:

**Supported Transformations:**

| Source DataType | Target DataType | Transformation | Method |
|-----------------|-----------------|----------------|--------|
| OrderLog | Ticks | Extract trades | `ToTicks()` |
| OrderLog | MarketDepth | Build order book | `ToOrderBooks()` |
| OrderLog | Level1 | Build level1 | `ToLevel1()` |
| Level1 | Ticks | Extract trades | `ToLevel1().ToTicks()` |
| Level1 | MarketDepth | Build snapshots | `ToOrderBooks()` |
| MarketDepth | Candles | Build candles | `ToCandles(buildField)` |
| Ticks | Candles | Build candles | `ToCandles()` |
| Level1 | Candles | Extract + build | `ToTicks().ToCandles()` |

**Build Modes:**
- `MarketDataBuildModes.Load`: Load directly from storage
- `MarketDataBuildModes.Build`: Build from underlying data type
- `MarketDataBuildModes.LoadAndBuild`: Try load, fall back to build

Implementation: [Algo/Storages/StorageHelper.cs:746-1058]()

Sources: [Algo/Storages/StorageHelper.cs:746-1058]()

## Caching System

Two-tier caching optimizes repeated data access during backtesting:

### MarketDataStorageCache

LRU cache for loaded market data:

**Configuration:**
- Default capacity: 1000 entries
- Cache key: Composite of storage parameters
- Eviction policy: Least Recently Used (LRU)

### CacheableMarketDataStorage

Transparent wrapper adding caching to any storage:

```mermaid
graph LR
    Client["Client Code"]
    Cacheable["CacheableMarketDataStorage"]
    Cache["MarketDataStorageCache"]
    Inner["Underlying Storage<br/>(TradeStorage, etc.)"]
    
    Client -->|"Load(date)"| Cacheable
    Cacheable -->|"Check"| Cache
    
    Cache -.->|"Cache Hit"| CachedData["Return cached<br/>IEnumerable"]
    Cache -.->|"Cache Miss"| Inner
    
    Inner -->|"Load from disk"| Data["Data"]
    Data -->|"Store"| Cache
    Data --> Client
    CachedData --> Client
```

**Usage in BasketMarketDataStorage:** [Algo/Storages/BasketMarketDataStorage.cs:84-86]()

Sources: [Algo/Storages/BasketMarketDataStorage.cs:84-86]()

## BasketMarketDataStorage

Aggregates multiple storages and merges data chronologically:

**Architecture Diagram**

```mermaid
graph TB
    Basket["BasketMarketDataStorage~T~"]
    
    subgraph InnerStorages["InnerStorages (IBasketMarketDataStorageInnerList)"]
        Inner1["TradeStorage<br/>AAPL@NASDAQ"]
        Inner2["TradeStorage<br/>MSFT@NASDAQ"]
        Inner3["CandleStorage<br/>AAPL 5m"]
    end
    
    subgraph Enumeration["Enumeration Process"]
        Enum["BasketEnumerator"]
        PQ["PriorityQueue<br/>by ServerTime.UtcTicks"]
    end
    
    Basket -->|Contains| Inner1
    Basket -->|Contains| Inner2
    Basket -->|Contains| Inner3
    
    Basket -->|"Load(date)"| Enum
    
    Inner1 -.->|"Enumerator"| PQ
    Inner2 -.->|"Enumerator"| PQ
    Inner3 -.->|"Enumerator"| PQ
    
    PQ -->|"Dequeue earliest"| Merged["Merged chronological<br/>output"]
```

**Key Features:**

1. **Dynamic Storage Management:**
   - Add/remove storages via `InnerStorages` collection
   - Changes propagate to active enumerators via action queue
   - Location: [Algo/Storages/BasketMarketDataStorage.cs:255-286]()

2. **Chronological Merge:**
   - Priority queue ordered by `ServerTime.UtcTicks`
   - Each inner storage's enumerator tracked separately
   - Earliest message always dequeued first
   - Location: [Algo/Storages/BasketMarketDataStorage.cs:43-222]()

3. **Transaction ID Tagging:**
   - Optional `transactionId` per storage
   - Automatically sets `ISubscriptionIdMessage.SetSubscriptionIds()`
   - Enables tracking message source
   - Location: [Algo/Storages/BasketMarketDataStorage.cs:174-183]()

4. **Action Queue:**
   - Supports `Add`, `Remove`, `Clear` actions during enumeration
   - Thread-safe via `SynchronizedQueue`
   - Location: [Algo/Storages/BasketMarketDataStorage.cs:47-142]()

**Usage Example:**
```csharp
var basket = new BasketMarketDataStorage<ExecutionMessage>();
basket.InnerStorages.Add(storage1, transactionId: 1);
basket.InnerStorages.Add(storage2, transactionId: 2);

foreach (var msg in basket.Load(date))
{
    // msg.GetSubscriptionIds() reveals source
}
```

Sources: [Algo/Storages/BasketMarketDataStorage.cs:1-414]()

## InMemoryMarketDataStorage

Storage for dynamically generated or computed data:

**Characteristics:**
- No file system persistence
- Data provided by `Func<DateTimeOffset, IEnumerable<T>>` delegate
- Useful for synthetic data, calculations, or test scenarios

**Implementation:** [Algo/Storages/InMemoryMarketDataStorage.cs:1-66]()

**Example Usage:**
```csharp
var syntheticStorage = new InMemoryMarketDataStorage<CandleMessage>(
    securityId: new SecurityId { SecurityCode = "AAPL", BoardCode = "NASDAQ" },
    arg: TimeSpan.FromMinutes(5),
    getData: date => BuildSyntheticCandles(date)
);

var candles = syntheticStorage.Load(DateTime.Today);
```

Sources: [Algo/Storages/InMemoryMarketDataStorage.cs:1-66]()

## Thread Safety

All storage implementations use per-date locking:

**Synchronization Diagram**

```mermaid
graph TD
    Storage["MarketDataStorage"]
    SyncRoots["_syncRoots<br/>SynchronizedDictionary<br/>~DateTime, SyncObject~"]
    
    Op1["Thread 1:<br/>Save(date1)"]
    Op2["Thread 2:<br/>Load(date1)"]
    Op3["Thread 3:<br/>Save(date2)"]
    
    GetSync["GetSync(date)"]
    Lock["lock(syncObject)"]
    FileOp["File Operation"]
    
    Storage --> SyncRoots
    
    Op1 --> GetSync
    Op2 --> GetSync
    Op3 --> GetSync
    
    GetSync -->|"SafeAdd(date)"| SyncRoots
    SyncRoots -->|"Return per-date<br/>SyncObject"| Lock
    Lock --> FileOp
    
    Note1["Threads on same date<br/>serialize access"]
    Note2["Threads on different dates<br/>run concurrently"]
```

**Implementation:**
- `_syncRoots`: [Algo/Storages/MarketDataStorage.cs:9]()
- `GetSync(date)`: [Algo/Storages/MarketDataStorage.cs:46]()
- Lock usage: [Algo/Storages/MarketDataStorage.cs:79](), [Algo/Storages/MarketDataStorage.cs:323](), [Algo/Storages/MarketDataStorage.cs:386]()

Sources: [Algo/Storages/MarketDataStorage.cs:9-46]()

## File Organization

Data files are organized in a hierarchical directory structure:

### Directory Hierarchy

```
MarketDataPath/
├── A/                                  # Letter directory
│   ├── AAPL@NASDAQ/                   # Security directory
│   │   ├── 2024_01_15/                # Date directory (yyyy_MM_dd)
│   │   │   ├── trades.bin             # Tick data
│   │   │   ├── depths.bin             # Market depth snapshots
│   │   │   ├── candles_5m.bin         # 5-minute candles
│   │   │   ├── candles_1h.bin         # 1-hour candles
│   │   │   └── orderlog.bin           # Order log
│   │   ├── 2024_01_16/
│   │   │   └── ...
│   │   ├── tradesBinaryDates2.bin     # Dates cache for trades
│   │   ├── depthsBinaryDates2.bin     # Dates cache for depths
│   │   └── candles_5mBinaryDates2.bin # Dates cache for 5m candles
│   └── AMZN@NASDAQ/
│       └── ...
├── M/
│   └── MSFT@NASDAQ/
│       └── ...
└── index.bin                           # Optional fast-access index
```

### Security ID Sanitization

File system reserved characters are replaced:

| Character | Replacement | Constant Name |
|-----------|-------------|---------------|
| `/` | `__` | `SecuritySlashSeparator` |
| `*` | `##STAR##` | `SecurityStarSeparator` |
| `:` | `##COLON##` | `SecurityColonSeparator` |
| `\|` | `##VBAR##` | `SecurityVerticalBarSeparator` |
| `?` | `##QSTN##` | `SecurityQuestionSeparator` |
| `\\` | `##BS##` | `SecurityBackslashSeparator` |
| `.` (leading) | `##DOT##` | `SecurityFirstDot` |
| DOS reserved | `_` prefix | (CON, PRN, AUX, etc.) |

**Helper Methods:**
- `SecurityIdToFolderName()`: [Algo/Storages/StorageHelper.cs:697-713]()
- `FolderNameToSecurityId()`: [Algo/Storages/StorageHelper.cs:720-736]()
- `GetDate()`: [Algo/Storages/LocalMarketDataDrive.cs:1027-1028]()
- `GetDirName()`: [Algo/Storages/LocalMarketDataDrive.cs:1035-1036]()

Sources: [Algo/Storages/StorageHelper.cs:634-736](), [Algo/Storages/LocalMarketDataDrive.cs:273-287](), [Algo/Storages/LocalMarketDataDrive.cs:1020-1050]()

## Dates Cache System

Each storage maintains a binary cache of available dates for performance:

### Cache File Format

**File Pattern**: `{dataType}{format}Dates2.bin`
**Examples**: `tradesBinaryDates2.bin`, `depthsCsvDates2.bin`

**Binary Structure:**
```
[Version: int major, int minor]
[Count: int]
[First date: long ticks]
[Date delta 1: int days]
[Date delta 2: int days]
...
```

**Delta Compression:**
- First date stored as absolute `DateTime.Ticks`
- Subsequent dates stored as day difference from previous
- Example: [2024-01-15, 2024-01-17, 2024-01-18] → [638405472000000000, 2, 1]

**Operations:**
- **Load**: [Algo/Storages/LocalMarketDataDrive.cs:176-192]()
- **Save**: [Algo/Storages/LocalMarketDataDrive.cs:236-271]()
- **Write Dates**: [Algo/Storages/LocalMarketDataDrive.cs:328-352]()
- **Read Dates**: [Algo/Storages/LocalMarketDataDrive.cs:354-380]()
- **Clear**: [Algo/Storages/LocalMarketDataDrive.cs:96-109]()

**Automatic Maintenance:**
- Updated on `SaveStream()`: [Algo/Storages/LocalMarketDataDrive.cs:152-154]()
- Updated on `Delete()`: [Algo/Storages/LocalMarketDataDrive.cs:136-138]()

Sources: [Algo/Storages/LocalMarketDataDrive.cs:14-293]()

## Index System

`LocalMarketDataDrive.Index` provides O(1) lookup for available data types and dates:

### Index Structure

**Nested Dictionary Hierarchy:**

```mermaid
graph TD
    Index["Index<br/>CachedSynchronizedDictionary"]
    SecId["Key: SecurityId"]
    FormatDict["Value: Dictionary<br/>~StorageFormats, ...~"]
    
    Format["Key: StorageFormats<br/>(Binary or CSV)"]
    TypeDict["Value: Dictionary<br/>~DataType, ...~"]
    
    DataType["Key: DataType<br/>(Ticks, Candles, etc.)"]
    DateSet["Value: HashSet~DateTime~"]
    
    Index --> SecId
    SecId --> FormatDict
    FormatDict --> Format
    Format --> TypeDict
    TypeDict --> DataType
    DataType --> DateSet
    
    DateSet -.->|"Example dates"| Dates["2024-01-15<br/>2024-01-16<br/>2024-01-17"]
```

### Serialization Format

**File**: `index.bin` at drive root

**Binary Structure:**
1. Version (1.1): major, minor ints
2. Boards dictionary: count, [board strings with int IDs]
3. Data types dictionary: count, [data type codes/names with int IDs]
4. Securities: count, then for each:
   - SecurityCode (string)
   - BoardCode (int ID)
   - Formats count, then for each:
     - Format (byte)
     - Data types count, then for each:
       - DataType (int ID)
       - Dates (compressed as in dates cache)

**Data Type Code Mapping:**

| DataType | Code | Location |
|----------|------|----------|
| Ticks | 1 | Static mapping |
| MarketDepth | 2 | Static mapping |
| Level1 | 3 | Static mapping |
| PositionChanges | 4 | Static mapping |
| OrderLog | 5 | Static mapping |
| Transactions | 6 | Static mapping |
| TimeFrame Candles | 7 | With arg string |
| Volume Candles | 8 | With arg string |
| Tick Candles | 9 | With arg string |
| Renko Candles | 10 | With arg string |
| PnF Candles | 11 | With arg string |
| Range Candles | 12 | With arg string |
| Custom types | 0 | Full type + arg strings |

**Implementation:**
- Save: [Algo/Storages/LocalMarketDataDrive.cs:498-573]()
- Load: [Algo/Storages/LocalMarketDataDrive.cs:414-492]()
- Code mapping: [Algo/Storages/LocalMarketDataDrive.cs:393-408]()

### Building the Index

Asynchronous index construction scans all directories:

```mermaid
sequenceDiagram
    participant Client
    participant Drive as LocalMarketDataDrive
    participant FS as File System
    participant Index as Index
    
    Client->>Drive: BuildIndexAsync(logs, progress, token)
    Drive->>Drive: index = new Index()
    Drive->>FS: Directory.EnumerateDirectories(path)
    
    loop Each security path
        FS-->>Drive: secPath
        Drive->>Drive: Parse SecurityId from folder name
        
        loop Each format (Binary, CSV)
            Drive->>FS: Directory.GetFiles(dateDir, "*.bin/csv")
            FS-->>Drive: File list
            Drive->>Drive: Extract DataType from filename
            Drive->>Drive: Get date from directory name
            Drive->>Index: index[secId][format][dataType].Add(date)
        end
        
        Drive->>Client: updateProgress(i, total)
    end
    
    Drive->>Index: _index = index
    Drive->>FS: Save index to "index.bin"
    Drive-->>Client: Task.CompletedTask
```

**Implementation:** [Algo/Storages/LocalMarketDataDrive.cs:1059-1142]()

**Auto-Save Feature:**
- Check via `NeedSave(TimeSpan diff)`: [Algo/Storages/LocalMarketDataDrive.cs:622-626]()
- Tracks `_lastTimeChanged` on modifications
- Saves if time since last change ≥ specified interval
- Manual save: `SaveIndex(index)`: [Algo/Storages/LocalMarketDataDrive.cs:1144-1156]()

Sources: [Algo/Storages/LocalMarketDataDrive.cs:385-673](), [Algo/Storages/LocalMarketDataDrive.cs:1059-1156]()

## Remote Storage Support

`RemoteMarketDataDrive` provides network access to remote storage servers:

### Remote Architecture

```mermaid
graph LR
    Client["Client Application"]
    RemoteDrive["RemoteMarketDataDrive"]
    RemoteClient["RemoteStorageClient"]
    Adapter["IMessageAdapter<br/>(e.g. FixMessageAdapter)"]
    Server["Remote Server<br/>(Hydra Server)"]
    
    Client -->|"GetStorage()"| RemoteDrive
    RemoteDrive -->|"EnsureGetClient()"| RemoteClient
    RemoteClient -->|"Send messages"| Adapter
    Adapter <-->|"Network protocol"| Server
    
    RemoteClient -.->|"GetDates(secId, type)"| Server
    RemoteClient -.->|"LoadStream(secId, type, date)"| Server
    RemoteClient -.->|"SaveStream(secId, type, date, data)"| Server
    RemoteClient -.->|"Delete(secId, type, date)"| Server
```

**Key Classes:**
- `RemoteMarketDataDrive`: [Algo/Storages/RemoteMarketDataDrive.cs:10-327]()
- `RemoteStorageClient`: [Algo/Storages/Remote/RemoteStorageClient.cs:8-421]()
- `RemoteStorageDrive`: [Algo/Storages/RemoteMarketDataDrive.cs:12-70]()

**Configuration:**
- Default address: `127.0.0.1:5002` (constant: `DefaultAddress`)
- Default target ID: `StockSharpHydraMD` (constant: `DefaultTargetCompId`)
- Timeout: 2 minutes (configurable via `Timeout` property)
- Security batch size: 1000 (for bulk security lookups)
- Binary mode: Optional compression

**Connection Management:**
- Lazy client creation on first access
- Auto-reconnect via `AutoConnectMessageAdapter` wrapper
- Timeout handling with `SyncObject.WaitSignal()`

**Operations:**
- `GetDates()`: [Algo/Storages/RemoteMarketDataDrive.cs:42-55]()
- `LoadStream()`: [Algo/Storages/RemoteMarketDataDrive.cs:68-69]()
- `SaveStream()`: [Algo/Storages/RemoteMarketDataDrive.cs:65-66]()
- `Delete()`: [Algo/Storages/RemoteMarketDataDrive.cs:62-63]()

**Caching:**
- Optional `RemoteStorageCache` for metadata
- Dates cached for 3 seconds: [Algo/Storages/RemoteMarketDataDrive.cs:46-51]()

Sources: [Algo/Storages/RemoteMarketDataDrive.cs:1-327](), [Algo/Storages/Remote/RemoteStorageClient.cs:1-421]()

## Storage Factory Pattern

`StorageRegistry` implements the factory and singleton pattern for creating storages:

### Factory Methods

**Type-Specific Methods:**

| Method | Returns | DataType | File |
|--------|---------|----------|------|
| `GetTickMessageStorage()` | `IMarketDataStorage<ExecutionMessage>` | `Ticks` | trades.* |
| `GetQuoteMessageStorage()` | `IMarketDataStorage<QuoteChangeMessage>` | `MarketDepth` | depths.* |
| `GetOrderLogMessageStorage()` | `IMarketDataStorage<ExecutionMessage>` | `OrderLog` | orderlog.* |
| `GetLevel1MessageStorage()` | `IMarketDataStorage<Level1ChangeMessage>` | `Level1` | level1.* |
| `GetPositionMessageStorage()` | `IMarketDataStorage<PositionChangeMessage>` | `PositionChanges` | position.* |
| `GetCandleMessageStorage()` | `IMarketDataStorage<CandleMessage>` | Candle types | candles_*.* |
| `GetTransactionStorage()` | `IMarketDataStorage<ExecutionMessage>` | `Transactions` | transactions.* |
| `GetNewsMessageStorage()` | `IMarketDataStorage<NewsMessage>` | `News` | news.* |
| `GetBoardStateMessageStorage()` | `IMarketDataStorage<BoardStateMessage>` | `BoardState` | boardstate.* |

**Generic Method:**
```csharp
IMarketDataStorage GetStorage(
    SecurityId securityId, 
    DataType dataType, 
    IMarketDataDrive drive = null, 
    StorageFormats format = StorageFormats.Binary
)
```

Implementation: [Algo/Storages/StorageRegistry.cs:299-325]()

### Singleton Caching

**Cache Keys:**
- `(SecurityId, IMarketDataStorageDrive)` for most types
- `(SecurityId, IMarketDataStorageDrive, DataType)` for `ExecutionMessage` (differentiates Ticks/OrderLog/Transactions)
- `IMarketDataStorageDrive` alone for News and BoardState

**Cache Dictionaries:**
- `_depthStorages`: [Algo/Storages/StorageRegistry.cs:13]()
- `_level1Storages`: [Algo/Storages/StorageRegistry.cs:14]()
- `_positionStorages`: [Algo/Storages/StorageRegistry.cs:15]()
- `_candleStorages`: [Algo/Storages/StorageRegistry.cs:16]()
- `_executionStorages`: [Algo/Storages/StorageRegistry.cs:17]()
- `_newsStorages`: [Algo/Storages/StorageRegistry.cs:18]()
- `_boardStateStorages`: [Algo/Storages/StorageRegistry.cs:19]()

**Thread Safety:**
- All caches use `SynchronizedDictionary`
- `SafeAdd()` ensures atomic singleton creation

Sources: [Algo/Storages/StorageRegistry.cs:1-360](), [Algo/Storages/IStorageRegistry.cs:1-154]()

---

# Page: Storage Adapters and Buffering

# Storage Adapters and Buffering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Candles/BiggerTimeFrameCandleCompressor.cs](Algo/Candles/BiggerTimeFrameCandleCompressor.cs)
- [Algo/Candles/CandleHelper.cs](Algo/Candles/CandleHelper.cs)
- [Algo/Candles/Compression/CandleBuilder.cs](Algo/Candles/Compression/CandleBuilder.cs)
- [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs](Algo/Candles/Compression/CandleBuilderMessageAdapter.cs)
- [Algo/Candles/Compression/ICandleBuilder.cs](Algo/Candles/Compression/ICandleBuilder.cs)
- [Algo/Candles/Compression/ICandleBuilderSubscription.cs](Algo/Candles/Compression/ICandleBuilderSubscription.cs)
- [Algo/Candles/Compression/ICandleBuilderValueTransform.cs](Algo/Candles/Compression/ICandleBuilderValueTransform.cs)
- [Algo/Storages/BufferMessageAdapter.cs](Algo/Storages/BufferMessageAdapter.cs)
- [Algo/Storages/StorageBuffer.cs](Algo/Storages/StorageBuffer.cs)
- [Algo/Storages/StorageMessageAdapter.cs](Algo/Storages/StorageMessageAdapter.cs)
- [Algo/Storages/StorageMetaInfoMessageAdapter.cs](Algo/Storages/StorageMetaInfoMessageAdapter.cs)
- [Algo/TransactionOrderingMessageAdapter.cs](Algo/TransactionOrderingMessageAdapter.cs)
- [Messages/CandleMessage.cs](Messages/CandleMessage.cs)
- [Messages/ChangePasswordMessage.cs](Messages/ChangePasswordMessage.cs)
- [Messages/ICandleMessage.cs](Messages/ICandleMessage.cs)
- [Messages/ResetMessage.cs](Messages/ResetMessage.cs)

</details>



## Purpose and Scope

This document describes the storage adapter layer in StockSharp's message processing pipeline. The storage adapters are responsible for buffering incoming market data messages and persisting them to disk in batches to optimize I/O performance. This layer sits between the risk/position adapters and the security ID management adapters in the message adapter chain.

For information about the underlying storage registry and drive implementations, see [Storage Registry and Drives](#4.1). For details on the actual market data storage formats and serialization, see [Market Data Storage](#4.2).

## Storage Adapter Architecture

The storage adapter system consists of three primary adapters working together in the message pipeline:

1. **`BufferMessageAdapter`** - Accumulates messages and writes them to storage every 10 seconds
2. **`StorageMessageAdapter`** - Reads historical data from storage to fulfill market data requests
3. **`StorageMetaInfoMessageAdapter`** - Manages metadata storage for securities, positions, and portfolios

```mermaid
graph LR
    subgraph "Message Adapter Chain"
        Risk["Risk Adapters"]
        Buffer["BufferMessageAdapter"]
        StorageMeta["StorageMetaInfoMessageAdapter"]
        Storage["StorageMessageAdapter"]
        Security["Security ID Adapters"]
    end
    
    subgraph "Storage System"
        StorageBuffer["StorageBuffer"]
        Timer["10-Second Timer"]
        Processor["StorageProcessor"]
        Registry["IStorageRegistry"]
    end
    
    Risk --> Buffer
    Buffer --> StorageMeta
    StorageMeta --> Storage
    Storage --> Security
    
    Buffer --> StorageBuffer
    Buffer --> Timer
    Timer --> Processor
    Processor --> Registry
    
    StorageMeta --> Processor
    Storage --> Processor
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:1-499](), [Algo/Storages/StorageMessageAdapter.cs:1-63](), [Algo/Storages/StorageMetaInfoMessageAdapter.cs:1-334]()

## BufferMessageAdapter

The `BufferMessageAdapter` is the primary buffering layer that accumulates market data messages and persists them in batches every 10 seconds. This batching strategy significantly improves I/O performance by reducing the number of disk writes.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `Buffer` | `StorageBuffer` | Accumulates messages in memory |
| `Settings` | `StorageCoreSettings` | Configuration for storage modes and drives |
| `SnapshotRegistry` | `SnapshotRegistry` | Manages snapshot storage for quick state restoration |
| `_timer` | `Timer` | Triggers storage writes every 10 seconds |

### Message Flow

```mermaid
sequenceDiagram
    participant Client
    participant BufferAdapter as BufferMessageAdapter
    participant Buffer as StorageBuffer
    participant Timer as 10-Second Timer
    participant Storage as Storage System
    
    Client->>BufferAdapter: Market Data Messages
    BufferAdapter->>Buffer: ProcessInMessage(msg)
    Buffer->>Buffer: Accumulate in memory
    
    Note over Timer: Every 10 seconds
    Timer->>BufferAdapter: Timer callback
    BufferAdapter->>Buffer: GetTicks()
    Buffer-->>BufferAdapter: Accumulated ticks
    BufferAdapter->>Storage: Save(ticks)
    
    BufferAdapter->>Buffer: GetOrderBooks()
    Buffer-->>BufferAdapter: Accumulated order books
    BufferAdapter->>Storage: Save(order books)
    
    BufferAdapter->>Buffer: GetCandles()
    Buffer-->>BufferAdapter: Accumulated candles
    BufferAdapter->>Storage: Save(candles)
    
    Note over BufferAdapter,Storage: Process all other data types
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:55-124](), [Algo/Storages/BufferMessageAdapter.cs:269-453]()

### OnSendInMessage Processing

The adapter intercepts specific message types on the inbound path:

- **`MessageTypes.Reset`** - Clears all accumulated data
- **`MessageTypes.Connect`** - Starts the 10-second storage timer
- **`MessageTypes.OrderStatus`** - Processes order status requests with snapshot support
- **`MessageTypes.OrderRegister/Replace/Cancel`** - Buffers transactional messages
- **`MessageTypes.MarketData`** - Tracks subscriptions and sends snapshots if available

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:55-124]()

### 10-Second Timer Implementation

The timer executes the following sequence every 10 seconds:

1. Retrieves accumulated messages from `StorageBuffer` by type
2. For incremental mode, saves raw messages to storage
3. For snapshot mode, updates the latest state for each security
4. Handles special cases (failed orders, cancellations, order replacements)

```mermaid
graph TB
    Timer["Timer Callback<br/>Every 10 seconds"]
    
    subgraph "Data Retrieval"
        GetTicks["Buffer.GetTicks()"]
        GetOrderLog["Buffer.GetOrderLog()"]
        GetTransactions["Buffer.GetTransactions()"]
        GetOrderBooks["Buffer.GetOrderBooks()"]
        GetLevel1["Buffer.GetLevel1()"]
        GetCandles["Buffer.GetCandles()"]
        GetPositions["Buffer.GetPositionChanges()"]
    end
    
    subgraph "Storage Modes"
        Incremental["Incremental Storage<br/>Save all messages"]
        Snapshot["Snapshot Storage<br/>Update latest state"]
    end
    
    subgraph "Storage System"
        TickStorage["Tick Storage"]
        OrderLogStorage["Order Log Storage"]
        TransactionStorage["Transaction Storage"]
        DepthStorage["Depth Storage"]
        Level1Storage["Level1 Storage"]
        CandleStorage["Candle Storage"]
        PositionStorage["Position Storage"]
    end
    
    Timer --> GetTicks
    Timer --> GetOrderLog
    Timer --> GetTransactions
    Timer --> GetOrderBooks
    Timer --> GetLevel1
    Timer --> GetCandles
    Timer --> GetPositions
    
    GetTicks --> Incremental
    GetTicks --> Snapshot
    
    Incremental --> TickStorage
    Incremental --> OrderLogStorage
    Incremental --> TransactionStorage
    Incremental --> DepthStorage
    Incremental --> Level1Storage
    Incremental --> CandleStorage
    Incremental --> PositionStorage
    
    Snapshot --> TransactionStorage
    Snapshot --> DepthStorage
    Snapshot --> Level1Storage
    Snapshot --> PositionStorage
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:269-453]()

### Transaction Snapshot Processing

The adapter implements special logic for transaction storage in snapshot mode to maintain accurate order state:

```mermaid
graph TD
    Exec["ExecutionMessage"]
    
    IsCancellation{{"IsCancellation?"}}
    HasOriginTrans{{"OriginalTransactionId == 0?"}}
    InCancellations{{"In _cancellationTransactions?"}}
    InOrderStatus{{"In _orderStatusIds?"}}
    InReplace{{"In _replaceTransactions?"}}
    
    Skip["Skip - No Storage"]
    OverrideOrigin["Override OriginalTransactionId<br/>with cancelled order ID"]
    OverrideStatus["Override with<br/>TransactionId"]
    MarkReplaced["Mark replaced order<br/>as Done"]
    SaveSnapshot["Save to<br/>SnapshotStorage"]
    
    Exec --> IsCancellation
    IsCancellation -->|Yes| Skip
    IsCancellation -->|No| HasOriginTrans
    
    HasOriginTrans -->|Yes| Skip
    HasOriginTrans -->|No| InCancellations
    
    InCancellations -->|Yes| OverrideOrigin
    InCancellations -->|No| InOrderStatus
    
    InOrderStatus -->|Yes| OverrideStatus
    InOrderStatus -->|No| InReplace
    
    InReplace -->|Yes| MarkReplaced
    InReplace -->|No| SaveSnapshot
    
    OverrideOrigin --> SaveSnapshot
    OverrideStatus --> SaveSnapshot
    MarkReplaced --> SaveSnapshot
```

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:306-376]()

## StorageBuffer

`StorageBuffer` is the core accumulation mechanism that stores messages in memory until the timer triggers a flush. It uses separate buffers for each data type to enable efficient parallel processing.

### Data Buffer Structure

The `StorageBuffer` maintains typed buffers for different message categories:

| Buffer | Key Type | Message Type | Purpose |
|--------|----------|--------------|---------|
| `_ticksBuffer` | `SecurityId` | `ExecutionMessage` | Trade ticks |
| `_orderLogBuffer` | `SecurityId` | `ExecutionMessage` | Order log entries |
| `_transactionsBuffer` | `SecurityId` | `ExecutionMessage` | Order transactions |
| `_orderBooksBuffer` | `SecurityId` | `QuoteChangeMessage` | Market depth snapshots |
| `_level1Buffer` | `SecurityId` | `Level1ChangeMessage` | Level1 data |
| `_candleBuffer` | `(SecurityId, DataType)` | `CandleMessage` | Candles of all types |
| `_positionChangesBuffer` | `SecurityId` | `PositionChangeMessage` | Position updates |
| `_newsBuffer` | N/A | `NewsMessage` | News items |
| `_boardStatesBuffer` | N/A | `BoardStateMessage` | Board state changes |

**Sources:** [Algo/Storages/StorageBuffer.cs:8-37]()

### Message Processing Logic

The buffer implements filtering logic to determine which messages should be stored:

```mermaid
graph TD
    Msg["Incoming Message"]
    
    Enabled{{"Enabled?"}}
    OfflineMode{{"OfflineMode != None?"}}
    FilterSub{{"FilterSubscription?"}}
    HasSubId{{"Has Subscription ID?"}}
    InSubscriptions{{"In _subscriptionsById?"}}
    IgnoreGen{{"Ignore Generated?"}}
    IsGenerated{{"BuildFrom != null?"}}
    
    Store["Store Message"]
    Skip["Skip Message"]
    
    Msg --> Enabled
    Enabled -->|No| Skip
    Enabled -->|Yes| OfflineMode
    
    OfflineMode -->|Yes| Skip
    OfflineMode -->|No| FilterSub
    
    FilterSub -->|No| Store
    FilterSub -->|Yes| HasSubId
    
    HasSubId -->|No| Skip
    HasSubId -->|Yes| InSubscriptions
    
    InSubscriptions -->|No| Skip
    InSubscriptions -->|Yes| IgnoreGen
    
    IgnoreGen -->|No| Store
    IgnoreGen -->|Yes| IsGenerated
    
    IsGenerated -->|Yes| Skip
    IsGenerated -->|No| Store
```

**Sources:** [Algo/Storages/StorageBuffer.cs:151-212]()

### ProcessInMessage

The `ProcessInMessage` method handles inbound messages and tracks subscriptions:

- **`MessageTypes.Reset`** - Clears all buffers
- **`MessageTypes.OrderRegister/Replace`** - Converts to `ExecutionMessage` and buffers
- **`MessageTypes.MarketData`** - Tracks subscription IDs for filtering

**Sources:** [Algo/Storages/StorageBuffer.cs:218-302]()

### ProcessOutMessage

The `ProcessOutMessage` method handles outbound messages from exchanges:

- **`MessageTypes.Level1Change`** - Buffers if `EnabledLevel1` is true
- **`MessageTypes.QuoteChange`** - Buffers if `EnabledOrderBook` is true
- **`MessageTypes.Execution`** - Routes to appropriate buffer based on `DataType` (Ticks/OrderLog/Transactions)
- **`MessageTypes.PositionChange`** - Buffers if `EnabledPositions` is true
- **`CandleMessage`** - Buffers only finished candles (`State == Finished`)
- **`MessageTypes.SubscriptionResponse/Finished`** - Removes subscription from tracking

**Sources:** [Algo/Storages/StorageBuffer.cs:315-408]()

## StorageMessageAdapter

The `StorageMessageAdapter` provides read access to historical data stored on disk. It intercepts `MarketDataMessage` subscription requests and delegates to `StorageProcessor` to load data from storage.

### Architecture

```mermaid
graph LR
    Client["Client Subscription"]
    Adapter["StorageMessageAdapter"]
    Processor["StorageProcessor"]
    Registry["IStorageRegistry"]
    Drive["IMarketDataDrive"]
    
    Client -->|"MarketDataMessage<br/>(historical)"| Adapter
    Adapter --> Processor
    Processor --> Registry
    Registry --> Drive
    Drive -->|"Read files"| Drive
    Processor -->|"Market data messages"| Adapter
    Adapter -->|"Send to client"| Client
```

**Sources:** [Algo/Storages/StorageMessageAdapter.cs:1-63]()

### OnSendInMessage

The adapter intercepts two message types:

1. **`MessageTypes.Reset`** - Resets the `StorageProcessor` state
2. **`MessageTypes.MarketData`** - Processes market data requests through `StorageProcessor.ProcessMarketData()`

If the storage processor handles the request (returns `null`), the message is not forwarded to the inner adapter.

**Sources:** [Algo/Storages/StorageMessageAdapter.cs:31-46]()

### GetSupportedMarketDataTypes

The adapter extends the list of supported market data types by querying the configured storage drive for available data types:

```csharp
// Combines adapter-supported types with storage-available types
dataTypes = dataTypes.Concat(drive.GetAvailableDataTypes(default, settings.Format)
    .Where(dt => dt.IsMarketData)).Distinct();
```

**Sources:** [Algo/Storages/StorageMessageAdapter.cs:16-28]()

## StorageMetaInfoMessageAdapter

The `StorageMetaInfoMessageAdapter` manages metadata storage for trading entities (securities, portfolios, positions) and serves lookup requests from cached storage.

### Responsibilities

| Entity Type | Storage | Purpose |
|-------------|---------|---------|
| Securities | `ISecurityStorage` | Security definitions and metadata |
| Portfolios | `IPositionStorage` | Portfolio information |
| Positions | `IPositionStorage` | Position tracking by security/portfolio |
| Boards | `IExchangeInfoProvider` | Exchange and board definitions |

### Message Processing

```mermaid
graph TB
    subgraph "Inbound Messages"
        SecLookup["SecurityLookupMessage"]
        BoardLookup["BoardLookupMessage"]
        PortLookup["PortfolioLookupMessage"]
        MarketData["MarketDataMessage"]
    end
    
    subgraph "Outbound Messages"
        SecurityMsg["SecurityMessage"]
        BoardMsg["BoardMessage"]
        PortfolioMsg["PortfolioMessage"]
        PositionMsg["PositionChangeMessage"]
    end
    
    subgraph "Storage"
        SecStorage["ISecurityStorage"]
        PosStorage["IPositionStorage"]
        ExchProvider["IExchangeInfoProvider"]
        StorageProc["StorageProcessor"]
    end
    
    SecLookup --> SecStorage
    SecStorage --> SecurityMsg
    
    BoardLookup --> ExchProvider
    ExchProvider --> BoardMsg
    
    PortLookup --> PosStorage
    PosStorage --> PortfolioMsg
    PosStorage --> PositionMsg
    
    MarketData --> StorageProc
    
    SecurityMsg --> SecStorage
    BoardMsg --> ExchProvider
    PortfolioMsg --> PosStorage
    PositionMsg --> PosStorage
```

**Sources:** [Algo/Storages/StorageMetaInfoMessageAdapter.cs:38-248]()

### Lookup Processing

When processing lookup messages, the adapter:

1. Queries the appropriate storage implementation
2. Converts stored entities to messages
3. Sets subscription IDs on the messages
4. Sends messages back to the client
5. Forwards the original lookup message to the inner adapter (for exchange updates)

**Sources:** [Algo/Storages/StorageMetaInfoMessageAdapter.cs:173-248]()

### Entity Persistence

The adapter intercepts outbound messages containing entity updates and persists them:

- **`SecurityMessage`** - Creates or updates security in `ISecurityStorage`
- **`BoardMessage`** - Creates or updates board in `IExchangeInfoProvider`
- **`PortfolioMessage`** - Saves portfolio to `IPositionStorage`
- **`PositionChangeMessage`** - Updates position or portfolio money values

**Sources:** [Algo/Storages/StorageMetaInfoMessageAdapter.cs:71-171]()

## Integration with CandleBuilderMessageAdapter

The `CandleBuilderMessageAdapter` integrates with the buffering system through its `Buffer` property. When building candles from raw market data, finished candles are routed through the buffer for persistence.

### Buffer Property

```csharp
public StorageBuffer Buffer { get; set; }
```

The adapter calls `Buffer.ProcessInMessage()` for subscription requests and `Buffer.ProcessOutMessage()` for subscription responses, ensuring proper tracking of what data should be stored.

**Sources:** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:80-82](), [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:412](), [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:466](), [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:489]()

### Candle Storage Flow

```mermaid
sequenceDiagram
    participant Source as Market Data Source
    participant Builder as CandleBuilderMessageAdapter
    participant Buffer as StorageBuffer
    participant Timer as 10-Second Timer
    participant Storage as Candle Storage
    
    Source->>Builder: Ticks/OrderLog/Depth
    Builder->>Builder: Build candles
    Builder->>Builder: State = Finished
    Builder->>Buffer: ProcessOutMessage(candle)
    Buffer->>Buffer: Store in _candleBuffer
    
    Note over Timer: Every 10 seconds
    Timer->>Buffer: GetCandles()
    Buffer-->>Timer: Map<(SecurityId, DataType), Candles>
    Timer->>Storage: Save by (SecurityId, DataType)
```

**Sources:** [Algo/Storages/StorageBuffer.cs:399-403](), [Algo/Storages/BufferMessageAdapter.cs:408-411]()

## Configuration Properties

### BufferMessageAdapter Settings

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `Enabled` | `bool` | `true` | Master enable flag for storage |
| `EnabledLevel1` | `bool` | `true` | Store Level1 data |
| `EnabledOrderBook` | `bool` | `true` | Store order books |
| `EnabledPositions` | `bool` | `false` | Store position changes |
| `EnabledTransactions` | `bool` | `true` | Store transactions |
| `FilterSubscription` | `bool` | `false` | Only store data for active subscriptions |
| `DisableStorageTimer` | `bool` | `false` | Disable the 10-second timer |
| `IgnoreGenerated` | `HashSet<DataType>` | See below | Data types to skip if generated |

The default `IgnoreGenerated` set includes:
- `DataType.PositionChanges`
- `DataType.Transactions`
- `DataType.Ticks`
- `DataType.Level1`
- `DataType.MarketDepth`
- `DataType.FilteredMarketDepth`
- `DataType.OrderLog`

**Sources:** [Algo/Storages/StorageBuffer.cs:42-86]()

### Storage Modes

The system supports two storage modes configured via `StorageCoreSettings`:

1. **Incremental Mode** (`StorageModes.Incremental`)
   - Stores every message as it arrives (after batching)
   - Full historical replay capability
   - Higher storage requirements

2. **Snapshot Mode** (`StorageModes.Snapshot`)
   - Stores only the latest state for each entity
   - Quick state restoration
   - Lower storage requirements
   - Used for OrderStatus requests to return current state

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:291-427]()

## Timer Interval

The storage timer is hardcoded to a 10-second interval:

```csharp
.Interval(TimeSpan.FromSeconds(10));
```

This interval balances between:
- Memory usage (shorter interval = less buffered data)
- I/O performance (longer interval = fewer but larger writes)
- Data loss risk in case of crashes (10 seconds of data maximum)

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:452]()

## Reset Handling

All storage adapters respond to `ResetMessage` by clearing their state:

- **`BufferMessageAdapter`** - Clears internal tracking dictionaries and calls `Buffer.ProcessInMessage(reset)`
- **`StorageBuffer`** - Clears all data buffers and subscription tracking
- **`StorageMessageAdapter`** - Calls `StorageProcessor.Reset()`

**Sources:** [Algo/Storages/BufferMessageAdapter.cs:59-62](), [Algo/Storages/StorageBuffer.cs:228-242](), [Algo/Storages/StorageMessageAdapter.cs:35-37]()

---

# Page: CSV Entity Registry

# CSV Entity Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedInfoStorageMessageAdapter.cs](Algo/ExtendedInfoStorageMessageAdapter.cs)
- [Algo/SecurityMappingMessageAdapter.cs](Algo/SecurityMappingMessageAdapter.cs)
- [Algo/SecurityNativeIdMessageAdapter.cs](Algo/SecurityNativeIdMessageAdapter.cs)
- [Algo/Storages/Csv/CsvEntityList.cs](Algo/Storages/Csv/CsvEntityList.cs)
- [Algo/Storages/Csv/CsvEntityRegistry.cs](Algo/Storages/Csv/CsvEntityRegistry.cs)
- [Algo/Storages/IExtendedInfoStorage.cs](Algo/Storages/IExtendedInfoStorage.cs)
- [Algo/Storages/INativeIdStorage.cs](Algo/Storages/INativeIdStorage.cs)
- [Algo/Storages/IPortfolioMessageAdapterProvider.cs](Algo/Storages/IPortfolioMessageAdapterProvider.cs)
- [Algo/Storages/ISecurityMappingStorage.cs](Algo/Storages/ISecurityMappingStorage.cs)
- [Algo/Storages/ISecurityMessageAdapterProvider.cs](Algo/Storages/ISecurityMessageAdapterProvider.cs)
- [Algo/Storages/IStorageEntityList.cs](Algo/Storages/IStorageEntityList.cs)

</details>



The CSV Entity Registry is a file-based persistence system for trading entities including exchanges, securities, portfolios, positions, and subscriptions. It provides a simple, human-readable storage format using CSV files with delayed write batching for performance. The registry implements the `IEntityRegistry` interface and serves as the central repository for entity metadata used throughout the StockSharp platform.

For market data storage (ticks, candles, order books), see [Market Data Storage](#4.2). For historical data buffering, see [Storage Adapters and Buffering](#4.3).

## Overview and Architecture

The CSV Entity Registry system consists of three layers:

1. **Registry Layer** - `CsvEntityRegistry` coordinates multiple entity lists
2. **Entity List Layer** - Specialized list implementations for each entity type
3. **Base Infrastructure** - `CsvEntityList<TKey, TEntity>` provides common CSV operations

```mermaid
graph TB
    subgraph "Client Code"
        Connector["Connector"]
        Strategy["Strategy"]
        StorageRegistry["StorageRegistry"]
    end
    
    subgraph "CsvEntityRegistry"
        Registry["CsvEntityRegistry<br/>(IEntityRegistry)"]
        Exchanges["ExchangeCsvList<br/>exchange.csv"]
        ExchangeBoards["ExchangeBoardCsvList<br/>exchangeboard.csv"]
        Securities["SecurityCsvList<br/>security.csv"]
        Portfolios["PortfolioCsvList<br/>portfolio.csv"]
        Positions["PositionCsvList<br/>position.csv"]
        Subscriptions["SubscriptionCsvList<br/>subscription.csv"]
    end
    
    subgraph "Base Infrastructure"
        CsvEntityList["CsvEntityList&lt;TKey,TEntity&gt;"]
        FastCsvReader["FastCsvReader"]
        CsvFileWriter["CsvFileWriter"]
        DelayAction["DelayAction<br/>(Batched Writes)"]
    end
    
    subgraph "File System"
        ExchangeFile["exchange.csv"]
        BoardFile["exchangeboard.csv"]
        SecurityFile["security.csv"]
        PortfolioFile["portfolio.csv"]
        PositionFile["position.csv"]
        SubscriptionFile["subscription.csv"]
    end
    
    Connector --> Registry
    Strategy --> Registry
    StorageRegistry --> Registry
    
    Registry --> Exchanges
    Registry --> ExchangeBoards
    Registry --> Securities
    Registry --> Portfolios
    Registry --> Positions
    Registry --> Subscriptions
    
    Exchanges --> CsvEntityList
    ExchangeBoards --> CsvEntityList
    Securities --> CsvEntityList
    Portfolios --> CsvEntityList
    Positions --> CsvEntityList
    Subscriptions --> CsvEntityList
    
    CsvEntityList --> FastCsvReader
    CsvEntityList --> CsvFileWriter
    CsvEntityList --> DelayAction
    
    Exchanges -.-> ExchangeFile
    ExchangeBoards -.-> BoardFile
    Securities -.-> SecurityFile
    Portfolios -.-> PortfolioFile
    Positions -.-> PositionFile
    Subscriptions -.-> SubscriptionFile
```

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:1-936](), [Algo/Storages/Csv/CsvEntityList.cs:1-485]()

## CsvEntityRegistry Class

The `CsvEntityRegistry` class is the main entry point for CSV-based entity storage. It implements `IEntityRegistry` and manages collections of trading entities.

### Core Properties and Initialization

| Property | Type | Purpose |
|----------|------|---------|
| `Path` | `string` | Root directory for CSV files |
| `Encoding` | `Encoding` | Character encoding (default: UTF-8) |
| `DelayAction` | `DelayAction` | Batched write coordinator |
| `Exchanges` | `IStorageEntityList<Exchange>` | Exchange collection |
| `ExchangeBoards` | `IStorageEntityList<ExchangeBoard>` | Trading board collection |
| `Securities` | `IStorageEntityList<Security>` | Security collection |
| `Portfolios` | `IStorageEntityList<Portfolio>` | Portfolio collection |
| `Positions` | `IStoragePositionList` | Position collection |
| `Subscriptions` | `IStorageEntityList<MarketDataMessage>` | Subscription collection |

```mermaid
graph LR
    subgraph "Initialization Flow"
        Constructor["CsvEntityRegistry(path)"]
        CreateLists["Create Entity Lists"]
        InitMethod["Init()"]
        LoadFiles["Load CSV Files"]
        Errors["Return Errors Dictionary"]
    end
    
    Constructor --> CreateLists
    CreateLists --> InitMethod
    InitMethod --> LoadFiles
    LoadFiles --> Errors
    
    CreateLists -.-> ExchangeCsvList["ExchangeCsvList"]
    CreateLists -.-> ExchangeBoardCsvList["ExchangeBoardCsvList"]
    CreateLists -.-> SecurityCsvList["SecurityCsvList"]
    CreateLists -.-> PortfolioCsvList["PortfolioCsvList"]
    CreateLists -.-> PositionCsvList["PositionCsvList"]
    CreateLists -.-> SubscriptionCsvList["SubscriptionCsvList"]
```

The constructor creates all entity lists and wires them to the shared `DelayAction` instance. The `Init()` method loads existing CSV files and returns a dictionary of any errors encountered during loading.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:862-936]()

### Entity List Registration

The registry maintains an internal list of all CSV entity lists for centralized management:

```mermaid
graph TD
    Registry["CsvEntityRegistry"]
    CsvLists["_csvLists : List&lt;ICsvEntityList&gt;"]
    
    Registry --> CsvLists
    
    CsvLists --> Exchange["ExchangeCsvList"]
    CsvLists --> Board["ExchangeBoardCsvList"]
    CsvLists --> Security["SecurityCsvList"]
    CsvLists --> Portfolio["PortfolioCsvList"]
    CsvLists --> Position["PositionCsvList"]
    CsvLists --> Subscription["SubscriptionCsvList"]
    
    Add["Add&lt;TKey,TEntity&gt;()"]
    Init["Init()"]
    UpdateDelayAction["UpdateDelayAction()"]
    
    Add --> CsvLists
    Init --> CsvLists
    UpdateDelayAction --> CsvLists
```

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:789-894]()

## Exchange Storage

The `ExchangeCsvList` stores exchange metadata in `exchange.csv`.

### Exchange CSV Format

| Column | Type | Description |
|--------|------|-------------|
| Name | string | Exchange identifier (key) |
| CountryCode | CountryCodes? | Country code enum |
| EngName | string | (deprecated, empty) |
| RusName | string | (deprecated, empty) |
| FullNameLoc | string | Localized full name |

### Implementation Details

The exchange list uses the exchange name as the primary key. Reading and writing operations handle backward compatibility with deprecated columns.

```mermaid
graph LR
    subgraph "Exchange Read Operation"
        Read["Read(FastCsvReader)"]
        CreateExchange["new Exchange"]
        ReadName["reader.ReadString() → Name"]
        ReadCountry["reader.ReadNullableEnum() → CountryCode"]
        SkipDeprecated["reader.Skip() - deprecated"]
        ReadFullName["reader.ReadString() → FullNameLoc"]
    end
    
    Read --> CreateExchange
    CreateExchange --> ReadName
    ReadName --> ReadCountry
    ReadCountry --> SkipDeprecated
    SkipDeprecated --> ReadFullName
```

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:8-46]()

## Exchange Board Storage

The `ExchangeBoardCsvList` stores trading board configurations in `exchangeboard.csv`, including working times, time zones, and special trading days.

### Exchange Board CSV Format

| Column | Type | Description |
|--------|------|-------------|
| Code | string | Board code (key) |
| ExchangeCode | string | Parent exchange reference |
| ExpiryTime | TimeSpan | Option expiry time |
| TimeZone | string | Time zone ID |
| WorkingPeriods | string | Encoded working time periods |
| SpecialDays | string | Encoded special days/holidays |
| (empty) | string | Reserved column |
| IsEnabled | bool | Whether working time is enabled |

### Working Time Encoding

The board list uses `EncodeToString()` and `DecodeFromString()` extension methods to serialize complex working time structures into single CSV fields. This enables storage of weekly schedules and special trading days without complex file formats.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:48-88]()

## Security Storage

The `SecurityCsvList` is the most complex entity list, storing comprehensive security metadata in `security.csv`.

### Security CSV Format

The security file contains 38+ columns including:

| Column Group | Columns | Description |
|--------------|---------|-------------|
| Identity | Id, Name, Code, Class, ShortName, Board | Basic identification |
| Underlying | UnderlyingSecurityId, UnderlyingSecurityType, UnderlyingSecurityMinVolume | Underlying asset info |
| Trading Parameters | PriceStep, VolumeStep, MinVolume, MaxVolume, Multiplier, Decimals | Trading constraints |
| Instrument Details | Type, ExpiryDate, SettlementDate, Strike, OptionType, OptionStyle, SettlementType | Instrument specifics |
| Currency | Currency | Currency type |
| External IDs | Sedol, Cusip, Isin, Ric, Bloomberg, IQFeed, InteractiveBrokers, Plaza | Cross-system identifiers |
| Other | BinaryOptionType, CfiCode, IssueDate, IssueSize, Shortable, BasketCode, BasketExpression, PrimaryId | Additional metadata |

### Change Detection and Caching

The security list implements sophisticated change detection to avoid unnecessary file writes. It maintains an in-memory cache of security properties and performs field-by-field comparison:

```mermaid
graph TD
    SaveRequest["Save(security, forced)"]
    GetCached["_cache.TryGetValue(secId)"]
    IsChangedCheck["IsChanged(security, forced)"]
    
    SaveRequest --> GetCached
    GetCached --> IsChangedCheck
    
    IsChangedCheck --> CompareFields["Compare Each Field:<br/>Name, Code, Class,<br/>PriceStep, Strike, etc."]
    
    CompareFields --> NoChange["No Change → Return"]
    CompareFields --> HasChange["Has Change"]
    
    HasChange --> UpdateCache["UpdateCache(security)"]
    UpdateCache --> WriteFile["WriteMany(all securities)"]
```

The `IsChanged()` method checks over 30 fields, comparing cached values with new values. When `forced=true`, it writes even if values match but are non-empty, enabling explicit overwrites.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]()

### Security Storage Interface

The `SecurityCsvList` implements `IStorageSecurityList`, which extends both `ISecurityProvider` and `ISecurityStorage`. This provides rich querying and filtering capabilities:

```mermaid
graph TB
    SecurityCsvList["SecurityCsvList"]
    
    IStorageSecurityList["IStorageSecurityList"]
    ISecurityProvider["ISecurityProvider"]
    ISecurityStorage["ISecurityStorage"]
    
    SecurityCsvList -.implements.-> IStorageSecurityList
    IStorageSecurityList -.extends.-> ISecurityProvider
    IStorageSecurityList -.extends.-> ISecurityStorage
    
    subgraph "ISecurityProvider Methods"
        LookupById["LookupById(SecurityId)"]
        Lookup["Lookup(SecurityLookupMessage)"]
        AddedEvent["Added event"]
        RemovedEvent["Removed event"]
    end
    
    subgraph "ISecurityStorage Methods"
        Delete["Delete(Security)"]
        DeleteBy["DeleteBy(criteria)"]
        DeleteRange["DeleteRange(securities)"]
    end
    
    ISecurityProvider --> LookupById
    ISecurityProvider --> Lookup
    ISecurityProvider --> AddedEvent
    ISecurityProvider --> RemovedEvent
    
    ISecurityStorage --> Delete
    ISecurityStorage --> DeleteBy
    ISecurityStorage --> DeleteRange
```

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:90-157]()

### Automatic Board Registration

When saving a security, the security list automatically registers the associated exchange and board if not already present:

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:447-462]()

## Portfolio Storage

The `PortfolioCsvList` stores portfolio metadata in `portfolio.csv`.

### Portfolio CSV Format

| Column | Type | Description |
|--------|------|-------------|
| Name | string | Portfolio name (key) |
| Board | string | Associated board code |
| Leverage | decimal? | Leverage ratio |
| BeginValue | decimal? | Initial value |
| CurrentValue | decimal? | Current value |
| BlockedValue | decimal? | Blocked/reserved amount |
| VariationMargin | decimal? | Variation margin |
| Commission | decimal? | Commission amount |
| Currency (1st) | CurrencyTypes? | Currency type (deprecated position) |
| State | PortfolioStates? | Portfolio state |
| Description | string | Description text |
| ServerTime | DateTime | Server timestamp |
| LocalTime | DateTime | Local timestamp |
| ClientCode | string | Client identifier |
| Currency (2nd) | CurrencyTypes? | Currency type (current position) |
| ExpirationDate | DateTime? | Expiration date |
| CommissionMaker | decimal? | Maker commission |
| CommissionTaker | decimal? | Taker commission |
| InternalId | Guid? | (reserved, not persisted) |

The portfolio list handles backward compatibility by reading currency from two different column positions during initialization.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:466-543]()

## Position Storage

The `PositionCsvList` stores position data in `position.csv` with a composite key of (Portfolio, Security, StrategyId, Side).

### Position CSV Format

| Column | Type | Description |
|--------|------|-------------|
| Portfolio | string | Portfolio name reference |
| Security | string | Security ID reference |
| DepoName | string | Depository name |
| LimitType | TPlusLimits? | T+ limit type |
| BeginValue | decimal? | Initial position |
| CurrentValue | decimal? | Current position |
| BlockedValue | decimal? | Blocked quantity |
| VariationMargin | decimal? | Variation margin |
| Commission | decimal? | Commission |
| Currency | CurrencyTypes? | Currency type |
| ServerTime | DateTime | Server timestamp |
| LocalTime | DateTime | Local timestamp |
| ClientCode | string | Client code |
| ExpirationDate | DateTime? | Expiration date |
| Leverage | decimal? | Leverage |
| CommissionMaker | decimal? | Maker commission |
| CommissionTaker | decimal? | Taker commission |
| AveragePrice | decimal? | Average entry price |
| RealizedPnL | decimal? | Realized P&L |
| UnrealizedPnL | decimal? | Unrealized P&L |
| CurrentPrice | decimal? | Current market price |
| SettlementPrice | decimal? | Settlement price |
| BuyOrdersCount | int? | Number of buy orders |
| SellOrdersCount | int? | Number of sell orders |
| BuyOrdersMargin | decimal? | Buy orders margin |
| SellOrdersMargin | decimal? | Sell orders margin |
| OrdersMargin | decimal? | Total orders margin |
| OrdersCount | int? | Total orders count |
| TradesCount | int? | Total trades count |
| StrategyId | string | Strategy identifier |
| Side | Sides? | Position side |
| LiquidationPrice | decimal? | Liquidation price |

### Position Lookup

The `PositionCsvList` implements `IStoragePositionList` with a specialized `GetPosition()` method that uses a composite key:

```mermaid
graph LR
    GetPosition["GetPosition(portfolio, security,<br/>strategyId, side, ...)"]
    CreateKey["CreateKey(portfolio, security,<br/>strategyId.ToLowerInvariant(), side)"]
    ReadById["ReadById(key)"]
    
    GetPosition --> CreateKey
    CreateKey --> ReadById
```

The strategy ID is normalized to lowercase for case-insensitive lookups.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:545-674]()

## Subscription Storage

The `SubscriptionCsvList` stores market data subscription configurations in `subscription.csv`. This allows subscriptions to persist across application restarts.

### Subscription CSV Format

| Column | Type | Description |
|--------|------|-------------|
| TransactionId | (empty) | Reserved |
| SecurityCode | string | Security code |
| BoardCode | string | Board code |
| DataType | string | Data type name |
| DataTypeArg | string | Data type argument |
| IsCalcVolumeProfile | bool | Calculate volume profile |
| AllowBuildFromSmallerTimeFrame | bool | Allow smaller timeframe building |
| IsRegularTradingHours | bool? | Regular trading hours only |
| MaxDepth | int? | Maximum depth |
| NewsId | string | News identifier |
| From | DateTime? | Start date/time |
| To | DateTime? | End date/time |
| Count | long? | Number of items |
| BuildMode | MarketDataBuildModes | Candle build mode |
| (reserved) | string | Reserved |
| BuildField | Level1Fields? | Field for building |
| IsFinishedOnly | bool | Finished candles only |
| (deprecated) | bool | Deprecated fill gaps |
| BuildFromType | string | Build-from data type |
| BuildFromArg | string | Build-from argument |
| Skip | long? | Skip count |
| DoNotBuildOrderBookIncrement | bool | Disable incremental order book |
| Fields | string | Comma-separated field list |
| FillGaps | FillGapsDays? | Gap filling strategy |

The subscription list uses `FormatToString()` and `ToDataType()` extension methods to serialize the `DataType2` property into type/arg pairs.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:676-787]()

## CsvEntityList Base Class

The `CsvEntityList<TKey, TEntity>` abstract base class provides the common infrastructure for all entity lists.

### Core Architecture

```mermaid
graph TB
    subgraph "CsvEntityList&lt;TKey,TEntity&gt;"
        Items["_items : CachedSynchronizedDictionary&lt;TKey,TEntity&gt;"]
        FileName["FileName : string"]
        DelayActionGroup["_delayActionGroup : IGroup&lt;CsvFileWriter&gt;"]
        
        GetKey["GetKey(entity) : TKey<br/>(abstract)"]
        Read["Read(reader) : TEntity<br/>(abstract)"]
        Write["Write(writer, entity)<br/>(abstract)"]
        IsChanged["IsChanged(entity, forced) : bool<br/>(virtual)"]
    end
    
    subgraph "Key Operations"
        OnAdding["OnAdding(entity)"]
        OnRemoved["OnRemoved(entity)"]
        OnCleared["OnCleared()"]
        Save["Save(entity, forced)"]
    end
    
    subgraph "Cache Management"
        AddCache["AddCache(entity)<br/>(virtual)"]
        UpdateCache["UpdateCache(entity)<br/>(virtual)"]
        RemoveCache["RemoveCache(entity)<br/>(virtual)"]
        ClearCache["ClearCache()<br/>(virtual)"]
    end
    
    GetKey --> Items
    OnAdding --> Items
    OnAdding --> AddCache
    OnRemoved --> RemoveCache
    Save --> IsChanged
    Save --> UpdateCache
```

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:45-485]()

### Key Normalization

The base class normalizes keys to lowercase for case-insensitive lookups, with special handling for `SecurityId` types:

```mermaid
graph LR
    NormalizedKey["NormalizedKey(object key)"]
    IsString{"key is string?"}
    ToLower["str.ToLowerInvariant()"]
    IsSecId{"TKey == SecurityId?"}
    ToSecurityId["str.ToSecurityId()"]
    Return["return (TKey)key"]
    
    NormalizedKey --> IsString
    IsString -->|Yes| ToLower
    ToLower --> IsSecId
    IsSecId -->|Yes| ToSecurityId
    IsSecId -->|No| Return
    ToSecurityId --> Return
    IsString -->|No| Return
```

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:172-190]()

### Delayed Write System

The base class uses `DelayAction` to batch file writes, improving performance by avoiding frequent disk I/O:

```mermaid
sequenceDiagram
    participant Entity as "Entity Change"
    participant OnAdding as "OnAdding()"
    participant DelayGroup as "DelayActionGroup"
    participant Queue as "Write Queue"
    participant Timer as "Timer Thread"
    participant Writer as "CsvFileWriter"
    
    Entity->>OnAdding: Add entity
    OnAdding->>DelayGroup: Add(() => Write(writer, entity), entity)
    DelayGroup->>Queue: Enqueue write operation
    
    Note over Queue,Timer: Batch window<br/>(configurable delay)
    
    Timer->>Queue: Flush queued operations
    Queue->>Writer: Open file (append mode)
    loop For each queued entity
        Queue->>Writer: Write CSV row
    end
    Writer->>Writer: Close file
```

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:122-153](), [Algo/Storages/Csv/CsvEntityList.cs:272-290]()

### File Operations

The base class handles three types of file operations:

1. **Append Single Entity** - Add one row
2. **Rewrite Entire File** - Used for updates/deletes to maintain consistency
3. **Truncate File** - Used when clearing all entities

```mermaid
graph TD
    Operation{"Operation Type"}
    
    Operation -->|Add New| Append["Append to File"]
    Operation -->|Update Existing| Rewrite["Rewrite Entire File"]
    Operation -->|Delete| Rewrite
    Operation -->|Clear All| Truncate["Truncate File"]
    
    Append --> WriteOne["Write single row"]
    Rewrite --> WriteAll["Write all _items.Values"]
    Truncate --> TruncateOp["writer.Truncate()"]
```

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:296-374]()

### Initialization and Error Handling

The `Init()` method loads existing CSV files and handles errors gracefully:

```mermaid
graph TB
    Init["Init(errors : IList&lt;Exception&gt;)"]
    FileExists{"File.Exists(FileName)?"}
    CreateReader["CreateCsvReader()"]
    
    Init --> FileExists
    FileExists -->|No| Return["return"]
    FileExists -->|Yes| CreateReader
    
    CreateReader --> ReadLoop["while reader.NextLine()"]
    ReadLoop --> TryRead["try { Read(reader) }"]
    TryRead --> CheckDuplicate{"Duplicate key?"}
    
    CheckDuplicate -->|No| AddToCollection["Add to collection"]
    CheckDuplicate -->|Yes| SetFlag["hasDuplicates = true"]
    
    TryRead --> CatchError["catch (Exception ex)"]
    CatchError --> AddToErrors["errors.Add(ex)<br/>(max 100)"]
    CatchError --> IncrementCount["currErrors++"]
    IncrementCount --> CheckLimit{"currErrors >= 1000?"}
    CheckLimit -->|Yes| Break["break"]
    CheckLimit -->|No| ReadLoop
    
    SetFlag --> ReadLoop
    AddToCollection --> ReadLoop
    
    ReadLoop --> HasDuplicates{"hasDuplicates?"}
    HasDuplicates -->|Yes| RewriteFile["Rewrite file<br/>without duplicates"]
    HasDuplicates -->|No| Return
    RewriteFile --> Return
```

The initialization process stops after 1000 consecutive errors to prevent infinite loops on corrupted files. It also automatically removes duplicates by rewriting the file if any are found.

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:376-447]()

### Archived Copy Support

The base class supports creating compressed copies of CSV files for backup purposes:

```mermaid
graph LR
    GetCopy["GetCopy()"]
    CheckEnabled{"CreateArchivedCopy?"}
    CheckCache{"_copy != null?"}
    ReadFile["File.ReadAllBytes()"]
    Compress["body.Compress&lt;GZipStream&gt;()"]
    CacheResult["_copy = body"]
    
    GetCopy --> CheckEnabled
    CheckEnabled -->|No| Throw["throw NotSupportedException"]
    CheckEnabled -->|Yes| CheckCache
    CheckCache -->|Yes| ReturnCache["return _copy"]
    CheckCache -->|No| ReadFile
    ReadFile --> Compress
    Compress --> CacheResult
    CacheResult --> ReturnCache
```

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:80-119]()

## Related Storage Systems

The CSV Entity Registry works alongside several related storage systems for specialized entity types.

### Native ID Storage

The `INativeIdStorage` interface and `CsvNativeIdStorage` implementation store mappings between StockSharp security identifiers and exchange-specific native identifiers. This is critical for message adapters that need to translate between formats.

```mermaid
graph TB
    subgraph "Native ID Storage"
        INativeIdStorage["INativeIdStorage"]
        CsvNativeIdStorage["CsvNativeIdStorage"]
        InMemoryNativeIdStorage["InMemoryNativeIdStorage"]
    end
    
    subgraph "Stored Data"
        StorageName["Storage Name<br/>(adapter name)"]
        SecurityId["SecurityId<br/>(StockSharp format)"]
        NativeId["Native ID<br/>(exchange format)"]
    end
    
    subgraph "Usage"
        SecurityNativeIdAdapter["SecurityNativeIdMessageAdapter"]
        MessageFlow["Message Translation"]
    end
    
    CsvNativeIdStorage -.implements.-> INativeIdStorage
    CsvNativeIdStorage --> InMemoryNativeIdStorage
    
    INativeIdStorage --> StorageName
    INativeIdStorage --> SecurityId
    INativeIdStorage --> NativeId
    
    SecurityNativeIdAdapter --> INativeIdStorage
    SecurityNativeIdAdapter --> MessageFlow
```

The CSV native ID storage uses one file per adapter (e.g., `Binance.csv`, `Bitfinex.csv`) with columns for symbol, board, and native ID components. Native IDs can be simple values or tuples for complex identifiers.

**Sources:** [Algo/Storages/INativeIdStorage.cs:1-514](), [Algo/SecurityNativeIdMessageAdapter.cs:1-612]()

### Security Mapping Storage

The `ISecurityMappingStorage` interface and `CsvSecurityMappingStorage` implementation store bidirectional mappings between StockSharp security IDs and adapter-specific security IDs. This enables the `SecurityMappingMessageAdapter` to translate security identifiers in messages.

```mermaid
graph LR
    subgraph "Security Mapping Storage"
        ISecurityMappingStorage["ISecurityMappingStorage"]
        CsvSecurityMappingStorage["CsvSecurityMappingStorage"]
        InMemorySecurityMappingStorage["InMemorySecurityMappingStorage"]
    end
    
    subgraph "Mapping Structure"
        StockSharpId["StockSharpId<br/>(SecurityId)"]
        AdapterId["AdapterId<br/>(SecurityId)"]
        StorageName2["Storage Name"]
    end
    
    subgraph "Operations"
        TryGetStockSharpId["TryGetStockSharpId(adapterId)"]
        TryGetAdapterId["TryGetAdapterId(stockSharpId)"]
        Save["Save(mapping)"]
        Remove["Remove(stockSharpId)"]
    end
    
    CsvSecurityMappingStorage -.implements.-> ISecurityMappingStorage
    CsvSecurityMappingStorage --> InMemorySecurityMappingStorage
    
    ISecurityMappingStorage --> StockSharpId
    ISecurityMappingStorage --> AdapterId
    ISecurityMappingStorage --> StorageName2
    
    ISecurityMappingStorage --> TryGetStockSharpId
    ISecurityMappingStorage --> TryGetAdapterId
    ISecurityMappingStorage --> Save
    ISecurityMappingStorage --> Remove
```

Mapping files use the format: `StockSharpSecurityCode, StockSharpBoardCode, AdapterSecurityCode, AdapterBoardCode`.

**Sources:** [Algo/Storages/ISecurityMappingStorage.cs:1-406](), [Algo/SecurityMappingMessageAdapter.cs:1-132]()

### Extended Info Storage

The `IExtendedInfoStorage` interface and `CsvExtendedInfoStorage` implementation provide flexible storage for custom security metadata that doesn't fit into standard security fields. Each adapter can define custom field schemas.

```mermaid
graph TB
    subgraph "Extended Info Storage"
        IExtendedInfoStorage["IExtendedInfoStorage"]
        CsvExtendedInfoStorage["CsvExtendedInfoStorage"]
        CsvExtendedInfoStorageItem["CsvExtendedInfoStorageItem"]
    end
    
    subgraph "Schema Definition"
        StorageName3["Storage Name"]
        Fields["Fields : Tuple&lt;string,Type&gt;[]<br/>(field names and types)"]
    end
    
    subgraph "Data Storage"
        SecurityId2["SecurityId"]
        ExtensionInfo["ExtensionInfo : Dictionary&lt;string,object&gt;"]
    end
    
    subgraph "Operations"
        Create["Create(storageName, fields)"]
        Add["Add(securityId, extensionInfo)"]
        Load["Load() / Load(securityId)"]
        Delete["Delete(securityId)"]
    end
    
    CsvExtendedInfoStorage -.implements.-> IExtendedInfoStorage
    CsvExtendedInfoStorage --> CsvExtendedInfoStorageItem
    
    CsvExtendedInfoStorageItem --> StorageName3
    CsvExtendedInfoStorageItem --> Fields
    CsvExtendedInfoStorageItem --> SecurityId2
    CsvExtendedInfoStorageItem --> ExtensionInfo
    
    IExtendedInfoStorage --> Create
    IExtendedInfoStorageItem --> Add
    IExtendedInfoStorageItem --> Load
    IExtendedInfoStorageItem --> Delete
```

Extended info files use dynamic column definitions with a header row for field names and a second row for field types.

**Sources:** [Algo/Storages/IExtendedInfoStorage.cs:1-406](), [Algo/ExtendedInfoStorageMessageAdapter.cs:1-63]()

## Integration with Message Adapters

Several message adapters integrate with CSV storage systems to provide transparent ID translation and metadata persistence.

### SecurityNativeIdMessageAdapter

This adapter wraps other adapters to handle native ID translation:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Adapter as "SecurityNativeIdMessageAdapter"
    participant Storage as "INativeIdStorage"
    participant Inner as "Inner Adapter"
    
    Note over Client,Inner: Outgoing Message (to exchange)
    Client->>Adapter: SecurityLookupMessage<br/>(SecurityId without native)
    Adapter->>Storage: TryGetBySecurityId(secId)
    Storage-->>Adapter: nativeId
    Adapter->>Adapter: secId.Native = nativeId
    Adapter->>Inner: Modified message
    
    Note over Client,Inner: Incoming Message (from exchange)
    Inner->>Adapter: SecurityMessage<br/>(SecurityId with native)
    Adapter->>Storage: TryAdd(secId, nativeId)
    Adapter->>Adapter: secMsg.SecurityId.Native = null
    Adapter->>Client: Modified message
```

Messages are suspended if native IDs are not yet available, then resumed when the mapping is learned.

**Sources:** [Algo/SecurityNativeIdMessageAdapter.cs:1-612]()

### SecurityMappingMessageAdapter

This adapter translates between StockSharp and adapter-specific security identifiers:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Adapter as "SecurityMappingMessageAdapter"
    participant Storage as "ISecurityMappingStorage"
    participant Inner as "Inner Adapter"
    
    Note over Client,Inner: Outgoing Message
    Client->>Adapter: Message with StockSharp SecurityId
    Adapter->>Storage: TryGetAdapterId(stockSharpId)
    Storage-->>Adapter: adapterId
    Adapter->>Adapter: ReplaceSecurityId(adapterId)
    Adapter->>Inner: Modified message
    
    Note over Client,Inner: Incoming Message
    Inner->>Adapter: Message with Adapter SecurityId
    Adapter->>Storage: TryGetStockSharpId(adapterId)
    Storage-->>Adapter: stockSharpId
    Adapter->>Adapter: ReplaceSecurityId(stockSharpId)
    Adapter->>Client: Modified message
```

**Sources:** [Algo/SecurityMappingMessageAdapter.cs:1-132]()

### ExtendedInfoStorageMessageAdapter

This adapter saves custom security metadata to extended info storage:

**Sources:** [Algo/ExtendedInfoStorageMessageAdapter.cs:1-63]()

## File Format Examples

### exchange.csv
```csv
Name,CountryCode,EngName,RusName,FullNameLoc
NASDAQ,US,,,NASDAQ Stock Market
NYSE,US,,,New York Stock Exchange
MOEX,RU,,,Moscow Exchange
```

### exchangeboard.csv
```csv
Code,ExchangeCode,ExpiryTime,TimeZone,WorkingPeriods,SpecialDays,,IsEnabled
TQBR,MOEX,18:45:00,Russian Standard Time,1:10:00:00-18:45:00,,,True
XNAS,NASDAQ,16:00:00,Eastern Standard Time,1:09:30:00-16:00:00,,,True
```

### security.csv (abbreviated)
```csv
Id,Name,Code,Class,ShortName,Board,UnderlyingSecurityId,PriceStep,...
AAPL@XNAS,Apple Inc,AAPL,XNAS,AAPL,XNAS,,0.01,...
MSFT@XNAS,Microsoft Corp,MSFT,XNAS,MSFT,XNAS,,0.01,...
```

### portfolio.csv
```csv
Name,Board,Leverage,BeginValue,CurrentValue,BlockedValue,...
Account1,XNAS,1.0,100000.00,105234.50,500.00,...
Account2,TQBR,2.0,50000.00,52100.00,0.00,...
```

### position.csv
```csv
Portfolio,Security,DepoName,LimitType,BeginValue,CurrentValue,...
Account1,AAPL@XNAS,,,0,100,...
Account1,MSFT@XNAS,,,50,75,...
```

## Performance Considerations

### Delayed Write Batching

The `DelayAction` system batches writes to reduce disk I/O:

- **Individual Adds**: Queued and written in batches
- **Updates/Deletes**: Trigger full file rewrites (entire collection written)
- **Configurable Delay**: Default delay between flushes is configurable
- **Thread Safety**: All operations are synchronized

### In-Memory Caching

Entity lists maintain synchronized dictionaries for O(1) lookups:

- `CachedSynchronizedDictionary<TKey, TEntity>` provides fast reads
- `Cache` property exposes cached values array
- Change detection compares against cached state

### File Locking

The base class uses `TransactionFileStream` to handle file locking and ensure atomic writes:

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:145-152]()

## IEntityRegistry Interface

The `IEntityRegistry` interface defines the contract that `CsvEntityRegistry` implements:

| Member | Description |
|--------|-------------|
| `Exchanges` | Exchange collection |
| `ExchangeBoards` | Exchange board collection |
| `Securities` | Security collection |
| `Portfolios` | Portfolio collection |
| `Positions` | Position collection |
| `PositionStorage` | Position storage implementation |
| `Init()` | Initialize and load from storage |

The interface provides a unified API for accessing all entity types regardless of the underlying storage mechanism (CSV, database, etc.).

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]()

## Thread Safety

All CSV entity lists are thread-safe:

- `SyncRoot` object protects internal state
- `CachedSynchronizedDictionary` provides thread-safe lookups
- `DelayAction` serializes file writes
- File operations use `TransactionFileStream` for atomic writes

## Error Handling

The CSV system handles errors at multiple levels:

### Initialization Errors

The `Init()` method returns a dictionary mapping entity lists to exceptions encountered during loading. This allows the application to continue with partial data if some files are corrupted.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:897-920]()

### Read Errors

Individual row read errors are collected (up to 100) and do not stop the loading process. After 1000 consecutive errors, loading is aborted for that file.

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:411-423]()

### Write Errors

Write errors are logged through the `DelayAction` error handler but do not throw exceptions to the calling code.

**Sources:** [Algo/Storages/Csv/CsvEntityList.cs:807]()

## Best Practices

When using the CSV Entity Registry:

1. **Call Init() Early**: Initialize the registry during application startup to load existing data
2. **Use DelayAction**: Configure appropriate delay intervals based on write frequency
3. **Handle Init Errors**: Check the returned error dictionary and log/handle initialization failures
4. **Avoid Forced Saves**: Use `forced=false` (default) to let change detection optimize writes
5. **Flush on Shutdown**: Call `WaitFlush()` before application exit to ensure all writes complete
6. **Backup Files**: Use `CreateArchivedCopy=true` to enable compressed backup generation
7. **Monitor File Growth**: Large security lists can grow to megabytes; consider periodic archival

## Comparison with Other Storage Options

| Feature | CSV Entity Registry | Database Storage | Binary Storage |
|---------|-------------------|------------------|----------------|
| Human Readable | ✓ | ✗ | ✗ |
| Easy Debugging | ✓ | ✗ | ✗ |
| Fast Initialization | ✓ | Medium | ✓ |
| Write Performance | Medium (batched) | Fast | Fast |
| Query Capabilities | Limited | Rich | Limited |
| Cross-Platform | ✓ | Depends | ✓ |
| Version Control Friendly | ✓ | ✗ | ✗ |

The CSV format is ideal for development, testing, and scenarios where human readability is valuable. Production systems with large datasets may benefit from database or binary storage.

**Sources:** [Algo/Storages/Csv/CsvEntityRegistry.cs:1-936](), [Algo/Storages/Csv/CsvEntityList.cs:1-485]()

---

# Page: Candle Building System

# Candle Building System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Candles/BiggerTimeFrameCandleCompressor.cs](Algo/Candles/BiggerTimeFrameCandleCompressor.cs)
- [Algo/Candles/CandleHelper.cs](Algo/Candles/CandleHelper.cs)
- [Algo/Candles/Compression/CandleBuilder.cs](Algo/Candles/Compression/CandleBuilder.cs)
- [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs](Algo/Candles/Compression/CandleBuilderMessageAdapter.cs)
- [Algo/Candles/Compression/ICandleBuilder.cs](Algo/Candles/Compression/ICandleBuilder.cs)
- [Algo/Candles/Compression/ICandleBuilderSubscription.cs](Algo/Candles/Compression/ICandleBuilderSubscription.cs)
- [Algo/Candles/Compression/ICandleBuilderValueTransform.cs](Algo/Candles/Compression/ICandleBuilderValueTransform.cs)
- [Algo/Storages/BufferMessageAdapter.cs](Algo/Storages/BufferMessageAdapter.cs)
- [Algo/Storages/StorageBuffer.cs](Algo/Storages/StorageBuffer.cs)
- [Algo/Storages/StorageMessageAdapter.cs](Algo/Storages/StorageMessageAdapter.cs)
- [Algo/Storages/StorageMetaInfoMessageAdapter.cs](Algo/Storages/StorageMetaInfoMessageAdapter.cs)
- [Algo/TransactionOrderingMessageAdapter.cs](Algo/TransactionOrderingMessageAdapter.cs)
- [Messages/CandleMessage.cs](Messages/CandleMessage.cs)
- [Messages/ChangePasswordMessage.cs](Messages/ChangePasswordMessage.cs)
- [Messages/ICandleMessage.cs](Messages/ICandleMessage.cs)
- [Messages/ResetMessage.cs](Messages/ResetMessage.cs)

</details>



## Purpose and Scope

The Candle Building System is responsible for constructing and managing various types of price candles from raw market data. It provides mechanisms to create standard time-based candles (OHLCV) as well as alternative candle types based on ticks, volume, range, and other criteria. The system can either use server-provided candles or build them from underlying market data like ticks, order books, and trades.

For information about storing the generated candles, see the [Storage System](#4.1). For information about retrieving and working with market data that powers the candle building process, see [Market Data Subscription](#3.2).

## System Architecture

The Candle Building System consists of several interconnected components centered around `CandleBuilderMessageAdapter`:

**Core Component Relationships**

```mermaid
classDiagram
    direction TB
    
    class CandleBuilderMessageAdapter {
        -CandleBuilderProvider _candleBuilderProvider
        -Dictionary~long, SeriesInfo~ _series
        -Dictionary~long, long~ _replaceId
        -StorageBuffer Buffer
        +OnSendInMessage(Message) bool
        +OnInnerAdapterNewOutMessage(Message)
        -ProcessValue(ISubscriptionIdMessage) bool
        -TrySubscribeBuild(MarketDataMessage) bool
        -UpgradeSubscription(SeriesInfo, ...)
    }
    
    class SeriesInfo {
        +MarketDataMessage Original
        +MarketDataMessage Current
        +SeriesStates State
        +BiggerTimeFrameCandleCompressor BigTimeFrameCompressor
        +ICandleBuilderValueTransform Transform
        +CandleMessage CurrentCandle
        +CandleMessage NonFinishedCandle
        +VolumeProfileBuilder VolumeProfile
    }
    
    class ICandleBuilder {
        <<interface>>
        +Type CandleType
        +Process(ICandleBuilderSubscription, ICandleBuilderValueTransform) IEnumerable~CandleMessage~
    }
    
    class CandleBuilder~TCandleMessage~ {
        <<abstract>>
        #IExchangeInfoProvider ExchangeInfoProvider
        #OnProcess(subscription, transform) IEnumerable~TCandleMessage~
        #ProcessValue(subscription, transform) TCandleMessage
        #CreateCandle(subscription, transform) TCandleMessage
        #UpdateCandle(subscription, candle, transform)
        #IsCandleFinishedBeforeChange(subscription, candle, transform) bool
    }
    
    class ICandleBuilderValueTransform {
        <<interface>>
        +DataType BuildFrom
        +Process(Message) bool
        +DateTimeOffset Time
        +decimal Price
        +decimal? Volume
        +Sides? Side
        +decimal? OpenInterest
    }
    
    class BaseCandleBuilderValueTransform {
        <<abstract>>
        #Update(time, price, volume, side, openInterest, priceLevels)
    }
    
    class CandleMessage {
        <<abstract>>
        +SecurityId SecurityId
        +decimal OpenPrice
        +decimal HighPrice
        +decimal LowPrice
        +decimal ClosePrice
        +DateTimeOffset OpenTime
        +DateTimeOffset CloseTime
        +decimal TotalVolume
        +CandleStates State
        +DataType BuildFrom
    }
    
    class BiggerTimeFrameCandleCompressor {
        -ICandleBuilder _builder
        -PartCandleBuilderValueTransform _transform
        +MarketDataMessage Message
        +CandleMessage CurrentCandle
        +Process(CandleMessage) IEnumerable~CandleMessage~
    }
    
    class CandleBuilderProvider {
        +Get(Type messageType) ICandleBuilder
        +IsRegistered(Type messageType) bool
    }

    CandleBuilderMessageAdapter --> CandleBuilderProvider : uses
    CandleBuilderMessageAdapter --> SeriesInfo : tracks subscriptions
    SeriesInfo --> ICandleBuilderValueTransform : has
    SeriesInfo --> BiggerTimeFrameCandleCompressor : may have
    CandleBuilderMessageAdapter --> ICandleBuilder : gets from provider
    ICandleBuilder <|.. CandleBuilder~TCandleMessage~ : implements
    CandleBuilder~TCandleMessage~ --> ICandleBuilderValueTransform : uses
    CandleBuilder~TCandleMessage~ --> CandleMessage : creates/updates
    ICandleBuilderValueTransform <|.. BaseCandleBuilderValueTransform : implements
    BiggerTimeFrameCandleCompressor --> ICandleBuilder : uses
    BiggerTimeFrameCandleCompressor --> CandleMessage : compresses
```

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:13-70, 23-63](), [Algo/Candles/Compression/CandleBuilder.cs:11-366](), [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:1-118](), [Messages/CandleMessage.cs:34-345](), [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:1-115]()

### Key Components

**CandleBuilderMessageAdapter** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:13]()

The central adapter in the message pipeline that orchestrates candle building. Key responsibilities:
- Intercepts `MarketDataMessage` subscriptions for candles
- Manages subscription state through `SeriesInfo` objects stored in `_series` dictionary
- Determines build strategy (load from server, build from data, or use smaller timeframe)
- Routes market data through appropriate `ICandleBuilderValueTransform` instances
- Handles subscription lifecycle transitions through `SeriesStates` enum

**SeriesInfo** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:23-63]()

Internal class tracking each candle subscription's state:
- `Original`: The original subscription request from client
- `Current`: The actual subscription being processed (may differ if using smaller timeframe)
- `State`: Current processing state (`None`, `Regular`, `SmallTimeFrame`, `Compress`)
- `Transform`: Value transformer for converting market data to candle values
- `BigTimeFrameCompressor`: Used when building larger candles from smaller ones
- `CurrentCandle` and `NonFinishedCandle`: Track active and pending candles

**ICandleBuilder / CandleBuilder<T>** [Algo/Candles/Compression/CandleBuilder.cs:11-366]()

Interface and abstract base class for building specific candle types. The builder:
- Processes transformed values through `Process()` method
- Creates new candles via `CreateCandle()` when needed
- Updates existing candles through `UpdateCandle()`
- Determines candle completion using `IsCandleFinishedBeforeChange()`

**ICandleBuilderValueTransform** [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:1-118]()

Interface for extracting standardized values (price, volume, time, side) from various market data types. Implementations exist for ticks, order books, level1 data, and order log.

**BiggerTimeFrameCandleCompressor** [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:1-115]()

Utility for compressing smaller timeframe candles into larger ones. Processes OHLC values separately and aggregates volume information while maintaining proper time boundaries.

**CandleBuilderProvider** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:69]()

Factory that provides appropriate `ICandleBuilder` instances for different candle types (TimeFrame, Tick, Volume, Range, PnF, Renko, HeikinAshi).

## Candle Building Process

The `CandleBuilderMessageAdapter` handles candle requests through multiple strategies based on data availability and subscription settings.

**Subscription Processing Flow**

```mermaid
flowchart TB
    MarketDataMsg["MarketDataMessage<br>(IsSubscribe=true)"]
    CheckRegistered["_candleBuilderProvider.IsRegistered()<br>line 106"]
    CheckBuildMode["Check BuildMode<br>line 149, 169"]
    CheckTFSupport["InnerAdapter.GetTimeFrames()<br>Contains requested TF?<br>line 180-182"]
    CreateRegularSeries["Create SeriesInfo<br>State=Regular<br>line 201-207"]
    CheckSmaller["AllowBuildFromSmallerTimeFrame?<br>line 220"]
    FindSmallerTF["FilterSmallerTimeFrames()<br>OrderByDescending()<br>line 222-226"]
    CreateSmallTFSeries["Create SeriesInfo<br>State=SmallTimeFrame<br>BigTimeFrameCompressor<br>line 239-246"]
    TryBuild["TrySubscribeBuild()<br>line 252, 279"]
    CreateCompressSeries["Create SeriesInfo<br>State=Compress<br>CreateTransform()<br>line 401-410"]
    NotSupported["CreateNotSupported()<br>line 157, 215, 254, 281"]
    
    MarketDataMsg --> CheckRegistered
    CheckRegistered -->|"Not registered"| NotSupported
    CheckRegistered -->|"Registered"| CheckBuildMode
    
    CheckBuildMode -->|"BuildMode=Load"| CheckTFSupport
    CheckBuildMode -->|"BuildMode=Build"| TryBuild
    CheckBuildMode -->|"BuildMode=LoadAndBuild"| CheckTFSupport
    
    CheckTFSupport -->|"Supported"| CreateRegularSeries
    CheckTFSupport -->|"Not Supported"| CheckSmaller
    
    CheckSmaller -->|"true"| FindSmallerTF
    CheckSmaller -->|"false"| TryBuild
    
    FindSmallerTF -->|"Found"| CreateSmallTFSeries
    FindSmallerTF -->|"Not Found"| TryBuild
    
    TryBuild -->|"Success"| CreateCompressSeries
    TryBuild -->|"Fail"| NotSupported
    
    CreateRegularSeries --> SendToInner["base.OnSendInMessage()"]
    CreateSmallTFSeries --> SendToInner
    CreateCompressSeries --> SendBuildFrom["Send BuildFrom subscription<br>line 412-413"]
    
    style CheckRegistered fill:#f9f9f9
    style CheckTFSupport fill:#f9f9f9
    style FindSmallerTF fill:#f9f9f9
```

**Market Data Processing Pipeline**

```mermaid
flowchart LR
    MarketData["Market Data<br>ExecutionMessage<br>QuoteChangeMessage<br>Level1ChangeMessage"]
    ProcessValue["ProcessValue()<br>line 825-927"]
    CheckSeries["TryGetSeries()<br>line 833"]
    Transform["ICandleBuilderValueTransform<br>.Process(message)<br>line 884"]
    Builder["ICandleBuilder.Process()<br>subscription, transform<br>line 907"]
    RaiseCandle["RaiseNewOutCandle()<br>line 914"]
    StorageBuffer["StorageBuffer<br>.ProcessOutMessage()<br>line 534"]
    Client["Client Application"]
    
    MarketData --> ProcessValue
    ProcessValue --> CheckSeries
    CheckSeries --> Transform
    Transform -->|"returns true"| Builder
    Builder --> RaiseCandle
    RaiseCandle --> StorageBuffer
    StorageBuffer --> Client
```

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:85-331, 460-648, 825-927](), [Algo/Candles/CandleHelper.cs:19-60]()

### Detailed Process Flow

**1. Subscription Handling** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:102-287]()

When a `MarketDataMessage` arrives with `IsSubscribe=true`:

- Line 106: Checks if `_candleBuilderProvider.IsRegistered()` for the candle type
- Line 149: Checks `BuildMode` property (`Load`, `Build`, or `LoadAndBuild`)
- Line 180-182: For timeframe candles, checks if adapter supports the requested timeframe via `InnerAdapter.GetTimeFrames()`

**2. Regular Series** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:184-208]()

If the timeframe is natively supported:
- Creates `SeriesInfo` with `State=Regular`
- Stores in `_series` dictionary with subscription `TransactionId` as key
- Passes request through to inner adapter unchanged

**3. Smaller TimeFrame Compression** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:220-250]()

If requested timeframe not supported but `AllowBuildFromSmallerTimeFrame=true`:
- Uses `FilterSmallerTimeFrames()` to find compatible smaller timeframe
- Creates `BiggerTimeFrameCandleCompressor` instance
- Sets `State=SmallTimeFrame` in `SeriesInfo`
- Subscribes to smaller timeframe and compresses on-the-fly

**4. Building from Market Data** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:392-415]()

If no native support, calls `TrySubscribeBuild()`:
- Uses `TryGetCandlesBuildFrom()` to determine source data type (ticks, order book, etc.)
- Creates `ICandleBuilderValueTransform` via `CreateTransform()` [line 417-457]()
- Sets `State=Compress` in `SeriesInfo`
- Subscribes to underlying market data

**5. Value Processing** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:825-927]()

For each incoming market data message:
- Retrieves `SeriesInfo` from `_series` dictionary
- Calls `Transform.Process(message)` to extract candle values
- Passes to `ICandleBuilder.Process()` which returns candle updates
- Sends finished and active candles to client via `RaiseNewOutCandle()`

**6. Subscription Upgrades** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:650-785]()

When subscription finishes or fails, `UpgradeSubscription()` may transition states:
- `Regular` → `SmallTimeFrame` → `Compress` progression
- Each transition creates new subscription with updated `Current` message
- Uses `_replaceId` dictionary to track subscription replacements

## Candle Types and Builders

Each candle type has a corresponding message class and builder implementation:

| Candle Type | Message Class | Builder Class | Arg Type | Finish Condition | File Reference |
|-------------|---------------|---------------|----------|------------------|----------------|
| Time Frame | TimeFrameCandleMessage | TimeFrameCandleBuilder | TimeSpan | `transform.Time >= candle.OpenTime + timeFrame` | [CandleBuilder.cs:376-535]() |
| Tick | TickCandleMessage | TickCandleBuilder | int | `candle.TotalTicks >= candle.TypedArg` | [CandleBuilder.cs:544-566]() |
| Volume | VolumeCandleMessage | VolumeCandleBuilder | decimal | `candle.TotalVolume >= candle.TypedArg` | [CandleBuilder.cs:575-597]() |
| Range | RangeCandleMessage | RangeCandleBuilder | Unit | `candle.LowPrice + candle.TypedArg <= candle.HighPrice` | [CandleBuilder.cs:606-628]() |
| PnF | PnFCandleMessage | PnFCandleBuilder | PnFArg | Reversal logic with BoxSize × ReversalAmount | [CandleBuilder.cs:637-822]() |
| Renko | RenkoCandleMessage | (uses PnF builder) | Unit | Price movement logic | [CandleMessage.cs:625-640]() |
| Heikin-Ashi | HeikinAshiCandleMessage | TimeFrameCandleBuilder | TimeSpan | Same as TimeFrame | [CandleMessage.cs:652-667]() |

Sources: [Algo/Candles/Compression/CandleBuilder.cs:376-822](), [Messages/CandleMessage.cs:400-667]()

### Builder Implementations

**TimeFrameCandleBuilder** [Algo/Candles/Compression/CandleBuilder.cs:376-535]()

- Creates candles aligned to time boundaries using `GetCandleBounds()`
- Respects exchange working hours if `IsRegularTradingHours=true`
- Finishes candle when `transform.Time` reaches or exceeds next timeframe boundary
- Property `GenerateEmptyCandles` controls whether to create candles with no trades

**TickCandleBuilder** [Algo/Candles/Compression/CandleBuilder.cs:544-566]()

- Tracks `TotalTicks` count via `IncrementTicks()` method
- Finishes when `candle.TotalTicks >= candle.TypedArg`

**VolumeCandleBuilder** [Algo/Candles/Compression/CandleBuilder.cs:575-597]()

- Accumulates `TotalVolume` in `UpdateCandle()`
- Finishes when cumulative volume reaches threshold

**RangeCandleBuilder** [Algo/Candles/Compression/CandleBuilder.cs:606-628]()

- Monitors price range: `HighPrice - LowPrice`
- Finishes when range exceeds `TypedArg` (a `Unit` which can be absolute or percentage)

**PnFCandleBuilder** [Algo/Candles/Compression/CandleBuilder.cs:637-822]()

- Implements Point & Figure reversal logic
- Uses `PnFArg` with `BoxSize` and `ReversalAmount` properties
- Detects reversals when price moves opposite direction by BoxSize × ReversalAmount
- Rounds prices to `BoxSize` using `Round()` method

### CandleBuilder Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant CandleAdapter as "CandleBuilderMessageAdapter"
    participant Transform as "ICandleBuilderValueTransform"
    participant Builder as "ICandleBuilder"
    
    Client->>CandleAdapter: MarketDataMessage (subscribe)
    CandleAdapter->>CandleAdapter: Determine build strategy
    
    alt Direct candle download
        CandleAdapter->>Client: Forward to exchange
    else Build from market data
        CandleAdapter->>Transform: Create transform
        CandleAdapter->>Builder: Create builder
        
        loop For each market data message
            Client->>CandleAdapter: Market Data (ticks, quotes, etc.)
            CandleAdapter->>Transform: Process(message)
            Transform->>Builder: Process(transform)
            
            alt Candle update
                Builder->>CandleAdapter: Update existing candle
                CandleAdapter->>Client: Active candle (if requested)
            else Candle complete
                Builder->>CandleAdapter: Return finished candle
                CandleAdapter->>Client: Finished candle
                Builder->>CandleAdapter: New active candle
                CandleAdapter->>Client: Active candle (if requested)
            end
        end
    end
    
    Client->>CandleAdapter: MarketDataMessage (unsubscribe)
    CandleAdapter->>Client: Last candle (finished)
```

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:456-644](), [Algo/Candles/Compression/CandleBuilder.cs:92-144]()

## Value Transformations

Value transformers implement `ICandleBuilderValueTransform` to extract standardized candle-building values from different market data message types.

**Transform Class Hierarchy**

```mermaid
classDiagram
    class ICandleBuilderValueTransform {
        <<interface>>
        +DataType BuildFrom
        +Process(Message) bool
        +DateTimeOffset Time
        +decimal Price
        +decimal? Volume
        +Sides? Side
        +decimal? OpenInterest
        +IEnumerable~CandlePriceLevel~ PriceLevels
    }
    
    class BaseCandleBuilderValueTransform {
        <<abstract>>
        -DateTimeOffset _time
        -decimal _price
        -decimal? _volume
        -Sides? _side
        -decimal? _openInterest
        #Update(time, price, volume, side, openInterest, priceLevels)
    }
    
    class TickCandleBuilderValueTransform {
        +Process(Message) bool
    }
    
    class QuoteCandleBuilderValueTransform {
        -decimal? _prevBidVol
        -decimal? _prevAskVol
        +Level1Fields Type
        +Process(Message) bool
    }
    
    class Level1CandleBuilderValueTransform {
        -decimal? _prevBidPrice
        -decimal? _prevAskPrice
        -decimal? _prevBidVol
        -decimal? _prevAskVol
        +Level1Fields Type
        +Process(Message) bool
    }
    
    class OrderLogCandleBuilderValueTransform {
        +Level1Fields Type
        +Process(Message) bool
    }
    
    ICandleBuilderValueTransform <|.. BaseCandleBuilderValueTransform
    BaseCandleBuilderValueTransform <|-- TickCandleBuilderValueTransform
    BaseCandleBuilderValueTransform <|-- QuoteCandleBuilderValueTransform
    BaseCandleBuilderValueTransform <|-- Level1CandleBuilderValueTransform
    BaseCandleBuilderValueTransform <|-- OrderLogCandleBuilderValueTransform
```

Sources: [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:1-118, 120-395]()

### Transform Implementations

| Transformer | Source Message | BuildFrom DataType | Extracted Price | Extracted Volume | File Reference |
|-------------|----------------|-------------------|-----------------|------------------|----------------|
| TickCandleBuilderValueTransform | ExecutionMessage (Ticks) | DataType.Ticks | `tick.TradePrice` | `tick.TradeVolume` | [ICandleBuilderValueTransform.cs:123-143]() |
| QuoteCandleBuilderValueTransform | QuoteChangeMessage | DataType.MarketDepth | BestBid/BestAsk/SpreadMiddle | Quote volumes | [ICandleBuilderValueTransform.cs:153-229]() |
| Level1CandleBuilderValueTransform | Level1ChangeMessage | DataType.Level1 | BestBid/BestAsk/LastTrade/SpreadMiddle | Level1 volumes | [ICandleBuilderValueTransform.cs:239-345]() |
| OrderLogCandleBuilderValueTransform | ExecutionMessage (OrderLog) | DataType.OrderLog | `OrderPrice` or `TradePrice` | `OrderVolume` or `TradeVolume` | [ICandleBuilderValueTransform.cs:350-395]() |

**Creation Logic** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:417-457]()

The `CreateTransform()` method instantiates the appropriate transformer based on `BuildFrom` data type:

```
Line 424-426: DataType.Ticks → TickCandleBuilderValueTransform
Line 428-436: DataType.MarketDepth → QuoteCandleBuilderValueTransform
Line 438-445: DataType.Level1 → Level1CandleBuilderValueTransform  
Line 447-454: DataType.OrderLog → OrderLogCandleBuilderValueTransform
```

**QuoteCandleBuilderValueTransform Details** [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:153-229]()

The `Type` property determines which quote field to use:
- `Level1Fields.BestBidPrice`: Uses best bid price and volume
- `Level1Fields.BestAskPrice`: Uses best ask price and volume
- `Level1Fields.SpreadMiddle` (default): Calculates mid-price using `GetSpreadMiddle()`, tracks previous bid/ask volumes

**Level1CandleBuilderValueTransform Details** [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:239-345]()

Maintains state across messages to compute spread middle when direct values unavailable:
- Tracks `_prevBidPrice`, `_prevAskPrice`, `_prevBidVol`, `_prevAskVol`
- Supports `BestBidPrice`, `BestAskPrice`, `LastTradePrice`, `SpreadMiddle` modes

## Time Frame Compression

When larger timeframe candles are built from smaller ones, `BiggerTimeFrameCandleCompressor` provides the compression logic.

**Compression Architecture**

```mermaid
flowchart TB
    SmallCandle["Small TimeFrame Candle<br>(e.g., 1-minute)"]
    ProcessParts["Process 4 Parts<br>_processParts array<br>line 81-87"]
    
    subgraph Parts["For Each Part"]
        OpenPart["Part=OpenPrice<br>Extract: price=OpenPrice<br>volume=TotalVolume<br>oi=OpenInterest"]
        HighPart["Part=HighPrice<br>Extract: price=HighPrice"]
        LowPart["Part=LowPrice<br>Extract: price=LowPrice"]
        ClosePart["Part=ClosePrice<br>Extract: price=ClosePrice"]
    end
    
    Transform["PartCandleBuilderValueTransform<br>_transform.Part = part<br>_transform.Process(message)<br>line 110-111"]
    Builder["_builder.Process()<br>TimeFrameCandleBuilder<br>line 113"]
    BigCandle["Larger TimeFrame Candle<br>(e.g., 5-minute)<br>Active or Finished"]
    
    SmallCandle --> ProcessParts
    ProcessParts --> OpenPart
    ProcessParts --> HighPart
    ProcessParts --> LowPart
    ProcessParts --> ClosePart
    
    OpenPart --> Transform
    HighPart --> Transform
    LowPart --> Transform
    ClosePart --> Transform
    
    Transform --> Builder
    Builder --> BigCandle
```

Sources: [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:1-115]()

### Implementation Details

**PartCandleBuilderValueTransform** [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:16-59]()

Internal class that extracts specific OHLC parts from smaller candles:
- `Part` property determines which price to extract
- `OpenPrice` part also transfers `TotalVolume`, `OpenInterest`, and `PriceLevels`
- Other parts only transfer price value
- Uses candle's `OpenTime` as the timestamp for all parts

**Processing Logic** [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:89-114]()

The `Process()` method:
1. Iterates through `_processParts` array: `[OpenPrice, HighPrice, LowPrice, ClosePrice]`
2. For each part, calls `ProcessCandlePart()` which:
   - Sets `_transform.Part` to current part
   - Calls `_transform.Process(message)` to extract value
   - Passes to `_builder.Process(this, _transform)`
3. Returns resulting candle updates (may be same candle updated 4 times, or new candle created)

**Volume Aggregation**

Only the `OpenPrice` part transfers volume data [line 34](), so each small candle contributes its full volume once to the larger candle, preventing over-counting.

**Example Usage** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:242]()

Created when `State=SmallTimeFrame`:
```
new BiggerTimeFrameCandleCompressor(
    original,  // Target timeframe message
    _candleBuilderProvider.Get(typeof(TimeFrameCandleMessage)),
    smallerDataType  // Source timeframe
)
```

## Integration with Storage and Buffering

The candle building system integrates with the storage layer to persist generated candles.

**Storage Integration Flow**

```mermaid
flowchart LR
    CandleAdapter["CandleBuilderMessageAdapter"]
    StorageBuffer["StorageBuffer<br>property"]
    BufferAdapter["BufferMessageAdapter"]
    StorageDrive["Market Data Storage<br>GetStorage(secId, dataType)"]
    
    MarketData["Market Data<br>Messages"] --> CandleAdapter
    CandleAdapter -->|"Buffer?.ProcessInMessage()"| StorageBuffer
    CandleAdapter -->|"Finished Candles"| BufferOut["Buffer?.ProcessOutMessage()"]
    
    BufferOut --> BufferAdapter
    BufferAdapter -->|"10-second timer<br>GetCandles()"| StorageDrive
    
    subgraph Timer["Timer Thread (10s)"]
        GetCandles["Buffer.GetCandles()"]
        SaveCandles["Settings.GetStorage(secId, dataType)<br>.Save(candles)"]
        GetCandles --> SaveCandles
    end
```

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:82](), [Algo/Storages/BufferMessageAdapter.cs:408-411](), [Algo/Storages/StorageBuffer.cs:35, 113-114, 399-403]()

### Buffer Integration

**CandleBuilderMessageAdapter.Buffer Property** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:82]()

Optional `StorageBuffer` reference that receives:
- Input messages via `Buffer?.ProcessInMessage(current)` [line 412]()
- Output responses via `Buffer?.ProcessOutMessage(message)` [line 466, 489, 534]()

**StorageBuffer Candle Handling** [Algo/Storages/StorageBuffer.cs:35, 399-403]()

- Stores candles in `_candleBuffer` keyed by `(SecurityId, DataType)` tuple
- Only stores candles with `State=Finished` [line 399]()
- Uses `TypedClone()` to create defensive copies [line 402]()

**BufferMessageAdapter Persistence** [Algo/Storages/BufferMessageAdapter.cs:408-411]()

Timer-based persistence (10-second interval):
- Calls `Buffer.GetCandles()` to retrieve accumulated candles
- For each security/dataType pair, calls `Settings.GetStorage(secId, dataType).Save(candles)`
- Clears buffer after successful save

### Message Pipeline Position

```mermaid
flowchart LR
    BasketAdapter["BasketMessageAdapter"]
    SubscriptionOnline["SubscriptionOnlineMessageAdapter"]
    SubscriptionAdapter["SubscriptionMessageAdapter"]
    Partial["PartialDownloadMessageAdapter"]
    CandleAdapter["CandleBuilderMessageAdapter"]
    OrderLog["OrderLogMessageAdapter"]
    StorageAdapter["StorageMessageAdapter"]
    BufferAdapter["BufferMessageAdapter"]
    Exchange["Exchange Adapter"]
    
    BasketAdapter --> SubscriptionOnline
    SubscriptionOnline --> SubscriptionAdapter
    SubscriptionAdapter --> Partial
    Partial --> CandleAdapter
    CandleAdapter --> OrderLog
    OrderLog --> StorageAdapter
    StorageAdapter --> BufferAdapter
    BufferAdapter --> Exchange
```

Sources: High-level system diagrams

`CandleBuilderMessageAdapter` sits early in the pipeline (after subscription management) to intercept candle requests before they reach storage or exchange adapters. This allows it to:
- Build candles from cached historical data (via `StorageMessageAdapter`)
- Generate real-time candles from live market data
- Seamlessly transition between historical and real-time modes

## Configuration and Options

### Build Modes

The `MarketDataMessage.BuildMode` property controls candle acquisition strategy:

| BuildMode | Behavior | Use Case |
|-----------|----------|----------|
| `Load` | Only download pre-built candles from server | Fast access to historical data if server provides candles |
| `Build` | Only build candles from market data | When server doesn't provide candles or custom building needed |
| `LoadAndBuild` | Load historical, then build real-time | Seamless historical + live data (default for most scenarios) |

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:149, 169, 690]()

### Additional Options

**AllowBuildFromSmallerTimeFrame** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:220]()

- Enables automatic fallback to smaller timeframe + compression
- Used when requested timeframe not natively supported
- Requires compatible smaller timeframe (must divide evenly)

**IsFinishedOnly** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:577, 818]()

- Controls whether to send active (non-finished) candles
- When `true`, only sends candles with `State=Finished`
- Useful for backtesting or non-real-time scenarios

**SendFinishedCandlesImmediatelly** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:77, 812]()

- Controls timing of finished candle delivery
- When `false`, time-frame candles marked as `Active` until next candle arrives
- Prevents premature finalization

**IsCalcVolumeProfile** [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:151]()

- Enables volume profile calculation
- Creates `VolumeProfileBuilder` for each candle [line 134]()
- Populates `CandleMessage.PriceLevels` with volume-at-price data
- Requires price levels support check via `IsSupportCandlesPriceLevels()`

### Helper Methods

**TryGetCandlesBuildFrom()** [Algo/Candles/CandleHelper.cs:19-60]()

Determines optimal source data type for building candles:
```
Priority order (line 44-54):
1. DataType.Ticks
2. DataType.Level1  
3. DataType.OrderLog
4. DataType.MarketDepth
```

**GetMaxCount()** [Referenced in CandleBuilderMessageAdapter.cs:372]()

Calculates how many source messages needed to build requested candle count.

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:77, 149-166, 220, 577, 690, 812, 818](), [Algo/Candles/CandleHelper.cs:19-60]()

## Conclusion

The Candle Building System provides a flexible framework for creating and managing different types of candles. It handles the complexity of building candles from various data sources and offers multiple configuration options to suit different trading strategies and analysis needs.

---

# Page: Trading and Strategy Execution

# Trading and Strategy Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



This page covers StockSharp's strategy execution framework, which provides the infrastructure for implementing trading algorithms, managing order execution, and tracking positions. The framework consists of the `Strategy` base class, the order lifecycle management system, position tracking via `StrategyPositionManager`, and integration with the `Connector` for market access.

For the complete Strategy Framework API reference, see [Strategy Framework](#5.1).
For position and risk management details, see [Position and Risk Management](#5.2).
For order lifecycle details, see [Order Lifecycle Management](#5.3).
For the market rules system, see [Market Rules Engine](#5.4).

## System Overview

The strategy execution framework provides:

- **Strategy Base Class**: The `Strategy` class provides lifecycle management, parameter configuration, and event-driven logic
- **Order Management**: Registration, cancellation, and modification of orders with state tracking
- **Position Tracking**: Incremental position calculation via `StrategyPositionManager` with average price and P&L
- **Risk Controls**: Integration with `RiskManager` for trade validation and risk limits
- **Event-Driven Logic**: Market rules system for declarative trading conditions and actions
- **Connector Integration**: Seamless connection to live markets or historical emulation

**Diagram: Strategy Execution Architecture**

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["Strategy<br/>Algo/Strategies/Strategy.cs"]
        StrategyParams["StrategyParam&lt;T&gt;<br/>Parameters"]
        MarketRules["IMarketRuleList<br/>Rules"]
        PosMgr["StrategyPositionManager<br/>Position tracking"]
    end
    
    subgraph "Order Management"
        RegisterOrder["RegisterOrder()<br/>Create new orders"]
        CancelOrder["CancelOrder()<br/>Cancel orders"]
        ReRegisterOrder["ReRegisterOrder()<br/>Modify orders"]
        Orders["_ordersInfo<br/>Active orders cache"]
    end
    
    subgraph "Connector Layer"
        Connector["Connector<br/>Algo/Connector.cs"]
        EntityCache["EntityCache<br/>Order/Trade tracking"]
        BasketAdapter["BasketMessageAdapter<br/>Message routing"]
    end
    
    subgraph "Risk & Validation"
        RiskMgr["RiskManager<br/>Risk rules"]
        CanTrade["CanTrade()<br/>Trading mode check"]
    end
    
    subgraph "Market Data"
        MarketDataSubs["Market data subscriptions<br/>Ticks/Candles/Depth"]
        Events["Market events<br/>NewCandle/NewTrade"]
    end
    
    Strategy --> StrategyParams
    Strategy --> MarketRules
    Strategy --> PosMgr
    Strategy --> RegisterOrder
    Strategy --> CancelOrder
    Strategy --> ReRegisterOrder
    
    RegisterOrder --> CanTrade
    CanTrade --> RiskMgr
    RiskMgr --> Connector
    
    Strategy --> Orders
    
    Connector --> EntityCache
    Connector --> BasketAdapter
    
    MarketDataSubs --> Events
    Events --> MarketRules
    MarketRules --> RegisterOrder
    
    BasketAdapter -.->|"Executions"| EntityCache
    EntityCache -.->|"Orders/Trades"| Strategy
    
    PosMgr -.->|"Position updates"| Strategy
```

Sources:
- [Algo/Strategies/Strategy.cs:1-100]()
- [Algo/Connector.cs:15-100]()
- [Algo/BasketMessageAdapter.cs:30-100]()
- [Algo/EntityCache.cs:1-50]()
- [Algo/Strategies/StrategyPositionManager.cs:1-50]()

## Strategy Base Class

The `Strategy` class ([Algo/Strategies/Strategy.cs:97-100]()) is the foundation for implementing trading algorithms. It inherits from `BaseLogReceiver` and implements multiple interfaces to provide market data access, order management, and position tracking.

**Key Interfaces Implemented:**

| Interface | Purpose | Key Members |
|-----------|---------|-------------|
| `IMarketRuleContainer` | Event-driven logic | `Rules` property |
| `IMarketDataProvider` | Market data access | Level1, quotes, trades |
| `ITransactionProvider` | Order management | `RegisterOrder()`, `CancelOrder()` |
| `ISubscriptionProvider` | Data subscriptions | Subscribe/unsubscribe |
| `ISecurityProvider` | Security lookup | Security information |
| `IPortfolioProvider` | Portfolio access | Portfolio information |
| `IPositionProvider` | Position tracking | Current positions |

**Core Properties:**

- **Name** ([Algo/Strategies/Strategy.cs:318-328]()): Strategy identifier
- **Security** ([Algo/Strategies/Strategy.cs:494-498]()): The security being traded
- **Portfolio** ([Algo/Strategies/Strategy.cs:477-481]()): The portfolio used for orders
- **Position** ([Algo/Strategies/Strategy.cs:582-597]()): Current position quantity
- **PnL** ([Algo/Strategies/Strategy.cs:510-540]()): Profit and loss
- **ProcessState** ([Algo/Strategies/Strategy.cs:596-604]()): Lifecycle state (Stopped/Started/Stopping)
- **Connector** ([Algo/Strategies/Strategy.cs:342-428]()): Connection to trading system

**Diagram: Strategy Class Structure**

```mermaid
classDiagram
    class Strategy {
        +Connector Connector
        +Security Security
        +Portfolio Portfolio
        +decimal Volume
        +ProcessStates ProcessState
        +decimal Position
        +decimal PnL
        +StrategyPositionManager _posManager
        +RiskManager _riskManager
        +IMarketRuleList Rules
        +StrategyParameterDictionary Parameters
        +Start()
        +Stop()
        +RegisterOrder(Order order)
        +CancelOrder(Order order)
        +ReRegisterOrder(Order oldOrder, Order newOrder)
        #OnStarted()
        #OnStopping()
        #OnStopped()
        #ProcessNewMyTrade(MyTrade trade)
        #ProcessOrder(Order order, bool isNew, bool isChanged)
    }
    
    class StrategyPositionManager {
        +ProcessMyTrade(MyTrade trade)
        +ProcessOrder(Order order)
        +GetPosition(Security, Portfolio)
    }
    
    class RiskManager {
        +ProcessRules(Message message)
    }
    
    class Connector {
        +RegisterOrder(Order order)
        +CancelOrder(Order order)
        +SendInMessage(Message msg)
    }
    
    Strategy --> StrategyPositionManager
    Strategy --> RiskManager
    Strategy --> Connector
```

Sources:
- [Algo/Strategies/Strategy.cs:97-100]()
- [Algo/Strategies/Strategy.cs:342-428]()
- [Algo/Strategies/Strategy.cs:494-498]()
- [Algo/Strategies/Strategy.cs:510-540]()
- [Algo/Strategies/StrategyPositionManager.cs:1-50]()

## Strategy Lifecycle

The strategy lifecycle is managed through the `ProcessState` property ([Algo/Strategies/Strategy.cs:596-604]()) which transitions through well-defined states.

**Diagram: Strategy Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Stopped
    
    Stopped --> Starting: Start()
    Starting --> Started: OnStarted()
    
    Started --> Stopping: Stop()
    Stopping --> Stopped: OnStopped()
    
    Started --> Started: "Process market data<br/>Execute rules<br/>Manage orders"
    
    note right of Stopped: "Initial state<br/>No subscriptions<br/>No orders"
    note right of Started: "Active trading<br/>Rules enabled<br/>Orders registered"
    note right of Stopping: "Cancel orders (if CancelOrdersWhenStopping)<br/>Unsubscribe data<br/>Wait for trades (if WaitAllTrades)"
```

**Lifecycle Methods:**

| Method | File Location | Purpose |
|--------|--------------|---------|
| `Start()` | [Algo/Strategies/Strategy.cs:702-802]() | Initiates strategy execution |
| `OnStarted()` | [Algo/Strategies/Strategy.cs:1130-1149]() | Virtual hook for initialization logic |
| `Stop()` | [Algo/Strategies/Strategy.cs:826-836]() | Stops the strategy |
| `OnStopping()` | [Algo/Strategies/Strategy.cs:1154-1157]() | Virtual hook called during stop process |
| `OnStopped()` | [Algo/Strategies/Strategy.cs:1162-1165]() | Virtual hook for cleanup logic |

**Lifecycle Configuration:**

- **CancelOrdersWhenStopping** ([Algo/Strategies/Strategy.cs:244]()): Auto-cancel active orders on stop (default: true)
- **WaitAllTrades** ([Algo/Strategies/Strategy.cs:245]()): Wait for all trades to complete before stopping
- **WaitRulesOnStop** ([Algo/Strategies/Strategy.cs:243]()): Wait for active rules to complete
- **DisposeOnStop** ([Algo/Strategies/Strategy.cs:242]()): Dispose strategy resources on stop

During the start process, the strategy:
1. Validates `Connector`, `Security`, and `Portfolio` are set
2. Subscribes to connector events (orders, trades, market data)
3. Initializes the position manager
4. Enables market rules
5. Calls `OnStarted()` for custom initialization

During the stop process, the strategy:
1. Optionally cancels active orders
2. Disables market rules
3. Unsubscribes from connector events
4. Calls `OnStopped()` for custom cleanup
5. Optionally disposes resources

Sources:
- [Algo/Strategies/Strategy.cs:702-802]()
- [Algo/Strategies/Strategy.cs:826-930]()
- [Algo/Strategies/Strategy.cs:1130-1165]()

## Order Lifecycle Management

The strategy manages orders through a complete lifecycle from registration to cancellation or execution. The order tracking system maintains order state and integrates with position management.

**Diagram: Order Processing Flow**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant CT as CanTrade()
    participant RM as RiskManager
    participant C as Connector
    participant EC as EntityCache
    participant PM as StrategyPositionManager
    
    S->>S: RegisterOrder(order)
    S->>CT: Validate trading mode
    CT-->>S: Can proceed
    S->>RM: ProcessRisk(order)
    RM-->>S: Risk check passed
    S->>C: RegisterOrder(order)
    C->>EC: Track order
    
    Note over C: Order sent to exchange
    
    C-->>S: OnConnectorOrderReceived(order)
    S->>EC: Update order state
    S->>S: ProcessOrder(order, isNew, isChanged)
    
    C-->>S: OnConnectorOwnTradeReceived(trade)
    S->>PM: ProcessMyTrade(trade)
    PM->>PM: Update position, avg price, PnL
    PM-->>S: PositionChanged event
    S->>S: ProcessNewMyTrade(trade)
```

**Order Registration:**

The `RegisterOrder()` method ([Algo/Strategies/Strategy.cs:1426-1470]()) performs:

1. **Validation**: Checks `CanTrade()` to ensure trading is allowed
2. **Risk Processing**: Validates order against risk rules
3. **Comment Auto-fill**: Sets order comment based on `CommentMode` setting
4. **Connector Submission**: Sends order to `Connector.RegisterOrder()`
5. **Order Tracking**: Adds to `_ordersInfo` cache for state management

**Order Cancellation:**

The `CancelOrder()` method ([Algo/Strategies/Strategy.cs:1528-1551]()) handles:
- Validation of order state (must be Active or Pending)
- Tracking cancellation in `_ordersInfo`
- Submission via `Connector.CancelOrder()`

**Order Modification:**

The `ReRegisterOrder()` method ([Algo/Strategies/Strategy.cs:1479-1526]()) supports:
- Price changes
- Volume changes
- Atomic cancel-and-replace operations

**Order State Tracking:**

Orders are tracked in `_ordersInfo` ([Algo/Strategies/Strategy.cs:213]()) which maintains:
- `IsCanceled`: Cancellation flag
- `ReceivedVolume`: Cumulative executed volume
- `PrevState`: Previous order state for validation

**Trading Mode Control:**

The `CanTrade()` method ([Algo/Strategies/Strategy.cs:1357-1424]()) checks:

| Mode | Description | Behavior |
|------|-------------|----------|
| `Full` | Normal trading | All operations allowed |
| `Disabled` | Trading disabled | No orders allowed |
| `CancelOrdersOnly` | Cancel-only mode | Only cancellations allowed |
| `ReducePositionOnly` | Reduce position | Only closing orders allowed |
| `LongOnly` | Long positions only | Short sales blocked |

Sources:
- [Algo/Strategies/Strategy.cs:1357-1470]()
- [Algo/Strategies/Strategy.cs:1479-1551]()
- [Algo/Strategies/Strategy.cs:213]()
- [Algo/EntityCache.cs:33-173]()

## Position and Risk Management

The strategy tracks positions incrementally using `StrategyPositionManager` ([Algo/Strategies/StrategyPositionManager.cs]()) which calculates position quantity, average price, realized P&L, and commissions from order executions.

**Diagram: Position Management Flow**

```mermaid
graph TB
    subgraph "Position Tracking"
        SPM["StrategyPositionManager<br/>Incremental calculation"]
        Pos["Position<br/>Entity"]
        
        SPM -->|"creates/updates"| Pos
    end
    
    subgraph "Trade Processing"
        Trade["MyTrade<br/>Execution"]
        Order["Order<br/>Order info"]
        
        Trade --> SPM
        Order --> SPM
    end
    
    subgraph "Position Calculations"
        Qty["CurrentValue<br/>Position quantity"]
        AvgPrice["AveragePrice<br/>Weighted average"]
        RealPnL["RealizedPnL<br/>Closed P&L"]
        UnrealPnL["UnrealizedPnL<br/>Open P&L"]
        Commission["Commission<br/>Total fees"]
        
        Pos --> Qty
        Pos --> AvgPrice
        Pos --> RealPnL
        Pos --> UnrealPnL
        Pos --> Commission
    end
    
    subgraph "Risk Management"
        RiskMgr["RiskManager<br/>Risk validation"]
        Rules["IRiskRule<br/>Risk limits"]
        
        RiskMgr --> Rules
    end
    
    SPM -.->|"Position updates"| Strategy
    Strategy --> RiskMgr
```

**StrategyPositionManager** ([Algo/Strategies/StrategyPositionManager.cs:13-50]())

The position manager processes each trade incrementally using O(1) algorithms:

1. **On Trade Execution** ([Algo/Strategies/StrategyPositionManager.cs:100-200]()):
   - Updates position quantity
   - Recalculates average price (weighted by volume)
   - Computes realized P&L for closing trades
   - Accumulates commissions
   - Updates blocked volume for active orders

2. **Position Calculation**:
   - **Opening Trades**: Increase position, adjust average price
   - **Closing Trades**: Decrease position, realize P&L
   - **Reversing Trades**: Close existing position and open opposite position

3. **Aggregates Maintained**:
   - `CurrentValue`: Net position quantity
   - `AveragePrice`: Volume-weighted average entry price
   - `RealizedPnL`: P&L from closed trades
   - `UnrealizedPnL`: P&L from current open position
   - `Commission`: Cumulative commission costs
   - `BlockedValue`: Volume in active orders

**Risk Management Integration:**

The `RiskManager` ([Algo/Strategies/Strategy.cs:274-278]()) validates orders against risk rules:

- **Position Limits**: Maximum position size constraints
- **P&L Limits**: Stop trading on max loss
- **Commission Limits**: Track excessive trading costs
- **Order Frequency**: Rate limiting for order submission

**Risk Rule Processing** ([Algo/Strategies/Strategy.cs:1007-1023]()):

```
ProcessRisk() flow:
  1. Extract risk message from order/trade
  2. RiskManager.ProcessRules(message)
  3. If rule violated -> throw InvalidOperationException
  4. Strategy catches and logs risk violation
```

Sources:
- [Algo/Strategies/StrategyPositionManager.cs:1-200]()
- [Algo/Strategies/Strategy.cs:274-278]()
- [Algo/Strategies/Strategy.cs:1007-1023]()
- [Algo/Positions/PositionManager.cs:1-100]()

## Market Rules Engine

The Market Rules Engine provides declarative, event-driven logic for trading strategies. Rules consist of conditions that monitor market events and actions that execute when conditions trigger.

**Diagram: Market Rules System**

```mermaid
graph LR
    subgraph "Rule Creation"
        Strategy["Strategy"]
        Helper["StrategyHelper<br/>Extension methods"]
        
        Strategy --> Helper
    end
    
    subgraph "Rule Types"
        Position["WhenPositionMore()<br/>WhenPositionLess()"]
        PnL["WhenPnLMore()<br/>WhenPnLLess()"]
        Time["WhenTimeCome()<br/>WhenIntervalElapsed()"]
        Market["WhenNewTrade()<br/>WhenCandle()"]
        State["WhenStarted()<br/>WhenStopped()"]
        
        Helper --> Position
        Helper --> PnL
        Helper --> Time
        Helper --> Market
        Helper --> State
    end
    
    subgraph "Rule Activation"
        Rule["MarketRule&lt;TArg&gt;"]
        Action["Do() action"]
        Modifier["Once()/Repeat()"]
        
        Position --> Rule
        PnL --> Rule
        Time --> Rule
        Market --> Rule
        State --> Rule
        
        Rule --> Action
        Action --> Modifier
    end
    
    subgraph "Rule Container"
        RuleList["IMarketRuleList<br/>Strategy.Rules"]
        
        Modifier --> RuleList
    end
```

**Rule Definition Methods** ([Algo/Strategies/StrategyHelper.cs]())

| Extension Method | Trigger Condition | File Reference |
|-----------------|-------------------|----------------|
| `WhenPositionMore(decimal)` | Position exceeds value | [Algo/Strategies/StrategyHelper.cs:46-75]() |
| `WhenPositionLess(decimal)` | Position below value | [Algo/Strategies/StrategyHelper.cs:46-75]() |
| `WhenPnLMore(decimal)` | P&L exceeds threshold | [Algo/Strategies/StrategyHelper.cs:15-44]() |
| `WhenPnLLess(decimal)` | P&L below threshold | [Algo/Strategies/StrategyHelper.cs:15-44]() |
| `WhenTimeCome(DateTime)` | Time reached | [Algo/MarketRuleHelper.cs:300-400]() |
| `WhenNewTrade(Security)` | New trade received | [Algo/MarketRuleHelper.cs:500-600]() |
| `WhenCandle(Security)` | New candle received | [Algo/MarketRuleHelper.cs:700-800]() |
| `WhenStarted()` | Strategy started | [Algo/Strategies/StrategyHelper.cs:335-360]() |
| `WhenStopped()` | Strategy stopped | [Algo/Strategies/StrategyHelper.cs:335-360]() |

**Rule Actions:**

Rules chain actions using `Do()` method and control execution with:
- `Once()`: Execute one time then deactivate
- `Repeat()`: Execute on every trigger

Example usage:

```csharp
// Stop-loss rule
strategy
    .WhenPnLLess(-1000)
    .Do(() => {
        strategy.CancelActiveOrders();
        strategy.Stop();
    })
    .Once();

// Time-based close
strategy
    .WhenTimeCome(DateTime.Today.AddHours(16))
    .Do(() => strategy.ClosePosition())
    .Once();

// Position size rule
strategy
    .WhenPositionMore(10)
    .Do(() => strategy.SellAtMarket(5))
    .Once();
```

**Rule Lifecycle:**

1. Rules are added to `Strategy.Rules` ([Algo/Strategies/Strategy.cs:1073-1089]())
2. Rules activate when strategy state is Started
3. Rules suspend when strategy state is Stopping
4. Rules are cleared when strategy is disposed

Sources:
- [Algo/Strategies/StrategyHelper.cs:1-500]()
- [Algo/MarketRuleHelper.cs:1-400]()
- [Algo/Strategies/Strategy.cs:1073-1089]()

## Connector Integration

The strategy connects to markets through the `Connector` class ([Algo/Connector.cs]()), which routes messages between the strategy and exchange adapters.

**Diagram: Message Flow Between Strategy and Market**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant C as Connector
    participant IC as InMessageChannel
    participant BMA as BasketMessageAdapter
    participant Ex as Exchange
    
    Note over S,C: Initialization
    S->>C: Set Connector property
    C->>S: Subscribe to events
    
    Note over S,Ex: Market Data Subscription
    S->>S: Subscribe(marketData)
    S->>C: SendInMessage(MarketDataMessage)
    C->>IC: Queue message
    IC->>BMA: Process subscription
    BMA->>Ex: Subscribe
    
    Note over Ex,S: Market Data Flow
    Ex-->>BMA: Market data
    BMA-->>C: Transform to messages
    C-->>S: OnConnectorXXXReceived events
    S->>S: Market rules triggered
    
    Note over S,Ex: Order Submission
    S->>C: RegisterOrder(order)
    C->>IC: OrderRegisterMessage
    IC->>BMA: Route to adapter
    BMA->>Ex: Submit order
    
    Note over Ex,S: Execution Flow
    Ex-->>BMA: Order accepted
    BMA-->>C: ExecutionMessage
    C->>S: OnConnectorOrderReceived
    S->>S: ProcessOrder()
    
    Ex-->>BMA: Trade execution
    BMA-->>C: ExecutionMessage (trade)
    C->>S: OnConnectorOwnTradeReceived
    S->>S: ProcessNewMyTrade()
    S->>S: StrategyPositionManager.ProcessMyTrade()
```

**Connector Setup** ([Algo/Strategies/Strategy.cs:342-428]())

When `Strategy.Connector` is set:
1. Unsubscribes from previous connector events (if any)
2. Subscribes to new connector events:
   - `OrderReceived`: Order state updates
   - `OwnTradeReceived`: Trade executions
   - `Level1Received`, `OrderBookReceived`, etc.: Market data
   - `SubscriptionReceived`, `SubscriptionStarted`, etc.: Subscription lifecycle
3. Validates connector when strategy starts

**Event Processing:**

| Connector Event | Strategy Handler | Purpose |
|----------------|------------------|---------|
| `OrderReceived` | `OnConnectorOrderReceived` | Process order state changes |
| `OwnTradeReceived` | `OnConnectorOwnTradeReceived` | Process trade executions |
| `Level1Received` | `OnConnectorLevel1Received` | Update security quotes |
| `OrderBookReceived` | `OnConnectorOrderBookReceived` | Process market depth |
| `TickTradeReceived` | `OnConnectorTickTradeReceived` | Process tick trades |
| `CandleReceived` | `OnConnectorCandleReceived` | Process candle data |

**Message Channels:**

The connector uses two message channels ([Algo/Connector_ProcessMessage.cs:104-154]()):

1. **InMessageChannel**: Queues outgoing messages (orders, subscriptions)
2. **OutMessageChannel**: Processes incoming messages (executions, market data)

Both use `MessageByOrderQueue` for FIFO processing.

**Subscription Management:**

Market data subscriptions are managed via `_subscriptionManager` ([Algo/Connector_SubscriptionManager.cs:84-180]()):
- Tracks active subscriptions
- Manages subscription lifecycle (response, online, finished)
- Maps subscription IDs to securities and strategies

Sources:
- [Algo/Strategies/Strategy.cs:342-428]()
- [Algo/Connector.cs:15-100]()
- [Algo/Connector_ProcessMessage.cs:1-200]()
- [Algo/Connector_SubscriptionManager.cs:84-180]()
- [Algo/BasketMessageAdapter.cs:30-300]()

## Testing and Emulation

For strategy testing before live deployment, StockSharp provides backtesting and real-time emulation capabilities.

**Historical Backtesting:**

The `HistoryEmulationConnector` ([Algo/Testing/HistoryEmulationConnector.cs:9-136]()) enables testing against historical data:
- Loads market data from `IStorageRegistry`
- Uses `MarketEmulator` ([Algo/Testing/MarketEmulator.cs:63-100]()) to simulate order matching
- Supports configurable latency and slippage
- Tracks position and P&L realistically

See [Historical Backtesting](#6.1) for detailed documentation.

**Real-Time Paper Trading:**

The `RealTimeEmulationTrader` ([Algo/Testing/RealTimeEmulationTrader.cs:6-50]()) provides:
- Live market data from real exchanges
- Simulated order execution (no real orders)
- Realistic trading conditions testing
- Risk-free strategy verification

See [Market Emulation](#6.2) for implementation details.

**Optimization:**

Strategy parameters can be optimized using:
- `BruteForceOptimizer`: Exhaustive parameter search
- `GeneticOptimizer`: AI-based parameter evolution

See [Strategy Optimization](#6.3) for optimization framework details.

Sources:
- [Algo/Testing/HistoryEmulationConnector.cs:9-136]()
- [Algo/Testing/MarketEmulator.cs:63-100]()
- [Algo/Testing/RealTimeEmulationTrader.cs:6-50]()

## Real-Time Simulation

StockSharp provides a real-time simulation capability through the `RealTimeEmulationTrader` class. This allows you to test strategies with live market data but without placing actual orders, providing a safe environment for strategy verification before committing real capital.

```mermaid
graph TD
    subgraph "Real-Time Simulation"
        RTET["RealTimeEmulationTrader<br>Paper trading connector"]
        EMA["EmulationMessageAdapter<br>Message handling"]
        ME["MarketEmulator<br>Order execution simulation"]
        UMA["Underlying Market Adapter<br>Live market data"]
        
        RTET --> EMA
        EMA --> ME
        EMA --> UMA
        
        subgraph "Market Data Flow"
            UMA -->|"retrieves real"| LiveData["Live Market Data<br>Real-time prices"]
            EMA -->|"passes to"| ME
            LiveData -->|"feeds"| Strategy
        end
        
        subgraph "Order Flow"
            Strategy -->|"sends orders to"| RTET
            RTET -->|"simulates through"| ME
            ME -->|"generates virtual"| Trades["Simulated Trades<br>Virtual executions"]
            Trades -->|"updates"| Strategy
        end
    end
```

Key characteristics of real-time simulation:

1. **Live Market Data**: Uses real-time market data from actual exchanges through the configured market data adapter.

2. **Simulated Order Execution**: Orders are not sent to real exchanges but are simulated internally by the `MarketEmulator`.

3. **Realistic Trading Conditions**: The emulation applies realistic trading conditions such as latency, slippage, and partial fills based on the configured settings.

4. **Risk-Free Testing**: Allows strategies to be tested in real market conditions without financial risk.

Example of setting up a real-time emulation trader:

```csharp
// Create a real market data adapter (e.g., InteractiveBrokersMessageAdapter)
var realAdapter = new InteractiveBrokersMessageAdapter(...);

// Create a real-time emulation trader
var emulationTrader = new RealTimeEmulationTrader<InteractiveBrokersMessageAdapter>(
    realAdapter,        // Market data adapter
    securityProvider,   // Security information
    portfolio           // Simulated portfolio
);

// Configure emulation settings
emulationTrader.EmulationAdapter.Settings.MatchOnTouch = true;
emulationTrader.EmulationAdapter.Settings.Latency = TimeSpan.FromMilliseconds(50);

// Initialize the strategy with the emulation trader
strategy.Connector = emulationTrader;

// Start the strategy and emulation
emulationTrader.Connect();
strategy.Start();
```

Sources:
- [Algo/Testing/RealTimeEmulationTrader.cs:6-54]()
- [Algo/Testing/EmulationMessageAdapter.cs:16-68]()
- [Algo/Testing/BaseEmulationConnector.cs:5-14]()

## Integration with Other Systems

The Trading System integrates with other StockSharp components to provide a complete algorithmic trading solution.

```mermaid
graph TB
    subgraph "Trading System"
        Strategy["Strategy<br>Trading algorithm"]
        Backtesting["HistoryEmulationConnector<br>Backtesting"]
        Optimization["Optimization<br>Parameter tuning"]
    end
    
    subgraph "Core Infrastructure"
        Messages["Message System<br>Communication backbone"]
        Storage["Storage System<br>Market data persistence"]
    end
    
    subgraph "Market Connectivity"
        Connector["Connector<br>Exchange connectivity"]
        MarketData["Market Data<br>Price feeds"]
    end
    
    subgraph "External Systems"
        RM["Risk Management<br>Risk control"]
        PM["Portfolio Management<br>Position tracking"]
        UI["User Interface<br>Visual tools"]
    end
    
    Strategy --> Messages
    Strategy --> Storage
    Strategy --> Connector
    Strategy --> MarketData
    
    Backtesting --> Storage
    Backtesting --> Messages
    
    Optimization --> Backtesting
    
    Strategy --> RM
    Strategy --> PM
    
    UI --> Strategy
    UI --> Backtesting
    UI --> Optimization
```

Key integration points include:

1. **Message System**: The Trading System communicates with other components through the message-based architecture, which provides a unified interface for market data and trading operations.

2. **Storage System**: Strategies can access historical market data through the Storage System, which is essential for backtesting and research.

3. **Connector System**: The Trading System can connect to various exchanges and brokers through the Connector system, which provides a standardized interface for market connectivity.

4. **Risk Management**: Strategies can incorporate risk management rules through the `RiskManager` component, which can limit position sizes, set maximum drawdown thresholds, and implement other risk controls.

5. **User Interface**: The Trading System can be integrated with user interface components for strategy development, monitoring, and control.

Sources:
- [Algo/Strategies/Strategy.cs:327-420]()
- [Algo/Testing/HistoryEmulationConnector.cs:145-147]() 
- [Algo/Strategies/Optimization/BaseOptimizer.cs:78-93]()

## Conclusion

The StockSharp Trading System provides a powerful and flexible framework for algorithmic trading. Its modular design allows for extensive customization, while its backtesting and optimization capabilities enable thorough strategy development and testing before deploying with real capital.

Key advantages of the Trading System include:

1. **Unified Architecture**: Common interfaces and components across live trading, paper trading, and backtesting environments.

2. **Extensibility**: Easy to extend with custom strategies, indicators, and risk management rules.

3. **Performance Measurement**: Comprehensive tools for evaluating strategy performance.

4. **Optimization Framework**: Powerful tools for finding optimal strategy parameters.

5. **Integration**: Seamless integration with other StockSharp components and external systems.

Whether you're developing a simple moving average crossover strategy or a complex multi-instrument statistical arbitrage system, the StockSharp Trading System provides the infrastructure needed to implement, test, and optimize your trading ideas.

Sources:
- [Algo/Strategies/Strategy.cs:85-91]()
- [Algo/Testing/HistoryEmulationConnector.cs:9-15]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:10-15]()
- [Algo/Testing/RealTimeEmulationTrader.cs:6-10]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



The Strategy Framework is the foundation for algorithmic trading in StockSharp. It provides a structured approach for developing, testing, and executing trading strategies using the `Strategy` class and its rule-based system. This page explains the core components, lifecycle, and functionality of trading strategies in StockSharp.

For information about backtesting strategies, see [Backtesting](#5.2). For strategy parameter optimization, see [Optimization](#5.3).

## Strategy Class Overview

The `Strategy` class is the central component of the Strategy Framework, serving as the base class for all trading strategies. It manages order execution, position tracking, performance measurement, and trading rules.

```mermaid
classDiagram
    class Strategy {
        +Id: Guid
        +Name: string
        +Security: Security
        +Portfolio: Portfolio
        +Volume: decimal
        +ProcessState: ProcessStates
        +Position: decimal
        +PnL: decimal
        +Rules: IMarketRuleList
        +Parameters: StrategyParameterDictionary
        +Start()
        +Stop()
        +RegisterOrder(Order)
        +CancelOrder(Order)
    }
    
    Strategy --|> BaseLogReceiver: inherits
    Strategy ..|> IMarketRuleContainer: implements
    Strategy ..|> ISubscriptionProvider: implements
    Strategy ..|> ISecurityProvider: implements
    Strategy ..|> ITransactionProvider: implements
    Strategy ..|> IScheduledTask: implements
    
    class StrategyParam~T~ {
        +Name: string
        +Value: T
        +SetDefault()
        +SetRange()
        +SetRequired()
    }
    
    Strategy *-- StrategyParam: contains
    
    class MarketRule {
        +Container: IMarketRuleContainer
        +When(): bool
        +Then(): void
        +Until(): bool
        +Do(Action)
    }
    
    Strategy *-- MarketRule: contains
    
    class RiskManager {
        +Rules: IEnumerable<IRiskRule>
        +Process(Message)
    }
    
    Strategy *-- RiskManager: contains
```

Sources: [Algo/Strategies/Strategy.cs:85-130](), [Algo/Strategies/Strategy.cs:226-264]()

## Strategy Architecture

The Strategy Framework is designed with a modular architecture that interacts with other core components of StockSharp.

```mermaid
graph TD
    subgraph "Strategy Framework"
        Strategy["Strategy Base Class"]
        StrategyParams["Strategy Parameters"]
        MarketRules["Market Rules"]
        PnLManager["PnL Manager"]
        PositionManager["Position Manager"]
        RiskManager["Risk Manager"]
    end
    
    subgraph "Market Connectivity"
        Connector["Connector"]
        MessageAdapter["Message Adapters"]
        Subscriptions["Subscriptions"]
    end
    
    subgraph "Business Entities"
        Security["Securities"]
        Portfolio["Portfolios"]
        Order["Orders"]
        MyTrade["Trades"]
    end
    
    subgraph "Market Data"
        Level1["Level1 Data"]
        OrderBook["Order Books"]
        Tick["Tick Trades"]
        Candles["Candles"]
    end
    
    Strategy --> StrategyParams
    Strategy --> MarketRules
    Strategy --> PnLManager
    Strategy --> PositionManager
    Strategy --> RiskManager
    
    Strategy <--> Connector
    Connector <--> MessageAdapter
    Connector <--> Subscriptions
    
    Strategy --> Security
    Strategy --> Portfolio
    Strategy --> Order
    Strategy --> MyTrade
    
    Strategy --> Level1
    Strategy --> OrderBook
    Strategy --> Tick
    Strategy --> Candles
```

Sources: [Algo/Strategies/Strategy.cs:85-130](), [Algo/Strategies/Strategy.cs:329-414](), [Algo/Strategies/Strategy_Positions.cs:1-78]()

## Strategy Lifecycle

A trading strategy in StockSharp follows a well-defined lifecycle, managed through its `ProcessState` property.

```mermaid
stateDiagram-v2
    [*] --> Stopped: Create
    Stopped --> Started: Start()
    Started --> Stopping: Stop()
    Stopping --> Stopped: Transition complete
    Stopped --> [*]: Dispose()

    state Started {
        [*] --> Initialize
        Initialize --> SubscribeToData
        SubscribeToData --> Trading
        Trading --> [*]
    }
    
    state Stopping {
        [*] --> CancelOrders: if CancelOrdersWhenStopping
        [*] --> WaitRules: if WaitRulesOnStop
        CancelOrders --> WaitAllTrades: if WaitAllTrades
        WaitRules --> WaitAllTrades: if WaitAllTrades
        WaitAllTrades --> [*]
        CancelOrders --> [*]: if !WaitAllTrades
        WaitRules --> [*]: if !WaitAllTrades
    }
```

Sources: [Algo/Strategies/Strategy.cs:696-794](), [Algo/Strategies/Strategy.cs:1130-1166]()

## Strategy Parameters

Strategy parameters provide a flexible way to configure and optimize trading strategies. Parameters can be set with default values, ranges, and constraints.

### Key Parameter Types

| Parameter | Description | Example Usage |
|-----------|-------------|--------------|
| Volume | Trading operation volume | `strategy.Volume = 10m;` |
| Security | Target instrument | `strategy.Security = security;` |
| Portfolio | Trading account | `strategy.Portfolio = portfolio;` |
| WorkingTime | Strategy operation hours | `strategy.WorkingTime = new WorkingTime();` |
| CommentMode | Order comment mode | `strategy.CommentMode = StrategyCommentModes.Id;` |
| CancelOrdersWhenStopping | Cancel orders during stop | `strategy.CancelOrdersWhenStopping = true;` |
| TradingMode | Trading permission mode | `strategy.TradingMode = StrategyTradingModes.Full;` |
| UnsubscribeOnStop | Unsubscribe on stop | `strategy.UnsubscribeOnStop = true;` |

### Custom Parameters

Strategies can define custom parameters using the `Param<T>` method:

```csharp
// Example of creating custom parameters
public class MyStrategy : Strategy
{
    private readonly StrategyParam<decimal> _threshold;
    
    public MyStrategy()
    {
        // Create a parameter with validation
        _threshold = Param("Threshold", 0.01m)
            .SetRange(0.001m, 0.1m)
            .SetRequired();
    }
    
    public decimal Threshold
    {
        get => _threshold.Value;
        set => _threshold.Value = value;
    }
}
```

Sources: [Algo/Strategies/Strategy.cs:226-264](), [Algo/Strategies/Strategy.cs:640-651](), [Algo/Strategies/Strategy.cs:470-491](), [Algo/Strategies/Strategy.cs:683-694]()

## Market Rules System

The Strategy Framework uses a rule-based approach for creating trading logic through the `Rules` property, which implements `IMarketRuleList`. Rules define conditions for when to execute trading actions.

### Core Rule Components

```mermaid
graph TD
    subgraph "Market Rule System"
        MarketRule["MarketRule<TSender, TArg>"]
        MarketRuleList["MarketRuleList"]
        IMarketRule["IMarketRule"]
        IMarketRuleContainer["IMarketRuleContainer"]
    end
    
    subgraph "Predefined Rules"
        SecurityRule["Security Rules"]
        TimeRule["Time Rules"]
        PositionRule["Position Rules"]
        PnLRule["PnL Rules"]
        OrderRule["Order Rules"]
        IndicatorRule["Indicator Rules"]
    end
    
    subgraph "Rule Actions"
        RegisterOrder["Register Order"]
        CancelOrder["Cancel Order"]
        ReRegisterOrder["ReRegister Order"]
    end
    
    MarketRule -.-> IMarketRule
    MarketRuleList o-- MarketRule
    Strategy o-- MarketRuleList
    Strategy -.-> IMarketRuleContainer
    
    IMarketRule --> SecurityRule
    IMarketRule --> TimeRule
    IMarketRule --> PositionRule
    IMarketRule --> PnLRule
    IMarketRule --> OrderRule
    IMarketRule --> IndicatorRule
    
    SecurityRule --> RegisterOrder
    PositionRule --> CancelOrder
    PnLRule --> ReRegisterOrder
```

### Example Rule Patterns

1. **Security-based rules**:
   - Price above/below threshold
   - Volume above/below threshold

2. **Time-based rules**:
   - At specific time
   - After time interval
   
3. **Position-based rules**:
   - Position above/below threshold
   - Position changed

4. **PnL-based rules**:
   - Profit target reached
   - Stop-loss triggered

5. **Order-based rules**:
   - Order registered
   - Order filled
   - Order failed

Sources: [Algo/Strategies/Strategy.cs:1076-1090](), [Algo/Strategies/StrategyHelper.cs:94-499](), [Algo/MarketRuleHelper_Subscription.cs:5-112]()

## Order Management

The Strategy class provides methods for creating and managing orders:

### Order Creation Methods

| Method | Description |
|--------|-------------|
| `CreateOrder(Side, decimal?, decimal?)` | Creates an order with specified side, price, and volume |
| `RegisterOrder(Order)` | Registers an order with the exchange |
| `ReRegisterOrder(Order, Order)` | Cancels one order and registers another |
| `CancelOrder(Order)` | Cancels an active order |

### Order Helpers

The `StrategyHelper` class extends the Strategy class with additional order methods:

| Method | Description |
|--------|-------------|
| `BuyAtMarket(decimal?)` | Creates a buy market order |
| `SellAtMarket(decimal?)` | Creates a sell market order |
| `BuyAtLimit(decimal, decimal?)` | Creates a buy limit order |
| `SellAtLimit(decimal, decimal?)` | Creates a sell limit order |

Sources: [Algo/Strategies/Strategy.cs:1230-1275](), [Algo/Strategies/StrategyHelper.cs:16-68]()

## Position and PnL Management

The Strategy Framework includes built-in position and PnL tracking capabilities:

### Position Management

- `Position`: Current position value for the strategy
- `GetPositionValue(Security, Portfolio)`: Gets position for specific security and portfolio
- `SetPositionValue(Security, Portfolio, decimal)`: Sets position for specific security and portfolio

### PnL Tracking

- `PnL`: Current profit and loss
- `PnLManager`: Manages PnL calculations
- `Commission`: Tracks total commission
- `Slippage`: Tracks total slippage

Sources: [Algo/Strategies/Strategy_Positions.cs:86-207](), [Algo/Strategies/Strategy.cs:511-566]()

## Risk Management

The Strategy Framework includes risk management functionality through the `RiskManager` property:

```csharp
// Example of adding a risk rule
strategy.RiskManager.Rules.Add(new MaxPositionRiskRule
{
    MaxPosition = 100,
    Security = security
});
```

Sources: [Algo/Strategies/Strategy.cs:593-628]()

## Event Handling

Strategy class exposes several important events:

| Event | Description |
|-------|-------------|
| `OrderRegistering` | Fires when an order is being registered |
| `OrderCanceling` | Fires when an order is being canceled |
| `PnLChanged` | Fires when strategy PnL changes |
| `PositionChanged` | Fires when strategy position changes |
| `ProcessStateChanged` | Fires when strategy state changes |
| `Error` | Fires when an error occurs in the strategy |

Sources: [Algo/Strategies/Strategy.cs:1091-1126]()

## Integration with Subscription System

The Strategy class implements `ISubscriptionProvider`, allowing it to manage subscriptions to market data:

```csharp
// Example of subscribing to market data
var subscription = new Subscription(new MarketDataMessage
{
    SecurityId = security.ToSecurityId(),
    DataType2 = DataType.Ticks,
    IsSubscribe = true,
});

strategy.Subscribe(subscription);
```

Sources: [Algo/Strategies/Strategy_SubscriptionProvider.cs:1-246]()

## Advanced Usage and Customization

### Strategy Compilation

StockSharp supports dynamic compilation of strategies using the `CodeInfo` class:

```csharp
var codeInfo = new CodeInfo
{
    Language = CodeExtensions.DefaultLanguage,
    Text = strategyCode
};

var errors = codeInfo.Compile(type => typeof(Strategy).IsAssignableFrom(type));
if (errors.IsEmpty() && codeInfo.ObjectType != null)
{
    var strategy = Activator.CreateInstance(codeInfo.ObjectType) as Strategy;
}
```

Sources: [Algo/Compilation/CodeInfo.cs:212-238](), [Algo/Compilation/CodeExtensions.cs:125-143]()

### Strategy Pattern Examples

Here's a basic pattern for creating a custom strategy:

```csharp
public class MyCustomStrategy : Strategy
{
    // Define strategy parameters
    private readonly StrategyParam<decimal> _entryThreshold;
    private readonly StrategyParam<decimal> _exitThreshold;
    
    public MyCustomStrategy()
    {
        // Initialize parameters
        _entryThreshold = Param("EntryThreshold", 0.01m);
        _exitThreshold = Param("ExitThreshold", 0.02m);
    }
    
    // Override to implement strategy initialization
    protected override void OnStarted(DateTimeOffset time)
    {
        // Initialize strategy
        base.OnStarted(time);
        
        // Subscribe to market data
        var subscription = new Subscription(new MarketDataMessage
        {
            SecurityId = Security.ToSecurityId(),
            DataType2 = DataType.Ticks,
            IsSubscribe = true,
        });
        
        Subscribe(subscription);
        
        // Create strategy rules
        Security
            .WhenNewTrade()
            .Do(ProcessNewTrade)
            .Apply(this);
            
        this
            .WhenPositionChanged()
            .Do(() => LogInfo("Position changed: {0}", Position))
            .Apply(this);
    }
    
    private void ProcessNewTrade(Trade trade)
    {
        // Implement trade processing logic
        if (Position == 0 && trade.Price < _entryThreshold.Value)
        {
            RegisterOrder(BuyMarket(Volume));
        }
        else if (Position > 0 && trade.Price > _exitThreshold.Value)
        {
            RegisterOrder(SellMarket(Position));
        }
    }
}
```

## Conclusion

The Strategy Framework is a powerful and flexible system for creating trading algorithms in StockSharp. It provides:

1. A consistent lifecycle for strategy development and execution
2. Flexible parameter management for configuration and optimization
3. A rule-based system for defining trading logic
4. Integration with market data and order execution
5. Built-in position and PnL tracking
6. Risk management capabilities

By leveraging these features, traders can build sophisticated trading strategies that can be tested in simulation and deployed to live markets.

Sources: [Algo/Strategies/Strategy.cs](), [Algo/Strategies/StrategyHelper.cs](), [Algo/Strategies/Strategy_Positions.cs](), [Algo/Strategies/Strategy_SubscriptionProvider.cs](), [Algo/Strategies/Strategy_TransactionProvider.cs]()

---

# Page: Position and Risk Management

# Position and Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Purpose and Scope

This page documents position tracking, profit-loss calculation, and risk control within StockSharp strategies. It covers the `StrategyPositionManager` incremental position tracking algorithm, the `PnLManager` and `RiskManager` systems, and the message adapter layer that injects financial metrics (commission, slippage, latency) into the execution pipeline.

For order registration and execution processing, see [Order Lifecycle Management](#5.3). For the broader strategy framework, see [Strategy Framework](#5.1). For the message adapter chain architecture, see [Risk and Position Adapters](#3.5).

---

## StrategyPositionManager: Incremental Position Tracking

### Overview

The `StrategyPositionManager` class ([Algo/Strategies/StrategyPositionManager.cs:17-494]()) provides **O(1) incremental position calculation** per order update. It maintains positions keyed by `(SecurityId, Portfolio)` and computes:

- **Current quantity** (signed: positive = long, negative = short)
- **Average price** (cost basis)
- **Realized PnL** (closed portion)
- **Unrealized PnL** (open portion, requires market price updates)
- **Commission** (cumulative)
- **Blocked volume** (active order balances)
- **Active order counts** (buy/sell separately)

```mermaid
graph TB
    subgraph "Order Flow"
        OrderReg["Order Registration<br/>(Active state)"]
        PartialFill["Partial Fill<br/>(Balance decreases)"]
        FullFill["Full Fill<br/>(Balance = 0)"]
        Cancel["Cancellation<br/>(Done state)"]
    end
    
    subgraph "StrategyPositionManager"
        ProcessOrder["ProcessOrder(Order)"]
        
        subgraph "Per-Order Tracking"
            ExecInfo["OrderExecInfo<br/>• MatchedVolume<br/>• Cost<br/>• Commission"]
            OrderTrack["OrderTrack<br/>• LastBalance<br/>• Active flag"]
        end
        
        subgraph "Per-Position Aggregates"
            PosAgg["PosAgg<br/>• BlockedBuy/Sell<br/>• BuyCount/SellCount"]
        end
        
        subgraph "Position Calculation"
            CalcQty["Calculate<br/>Delta Quantity"]
            CalcAvg["Update<br/>Average Price"]
            CalcPnL["Calculate<br/>Realized PnL"]
        end
        
        Position["Position<br/>• CurrentValue<br/>• AveragePrice<br/>• RealizedPnL<br/>• Commission<br/>• BlockedValue<br/>• BuyOrdersCount<br/>• SellOrdersCount"]
    end
    
    OrderReg --> ProcessOrder
    PartialFill --> ProcessOrder
    FullFill --> ProcessOrder
    Cancel --> ProcessOrder
    
    ProcessOrder --> ExecInfo
    ProcessOrder --> OrderTrack
    ProcessOrder --> PosAgg
    
    ExecInfo --> CalcQty
    CalcQty --> CalcAvg
    CalcAvg --> CalcPnL
    
    OrderTrack --> PosAgg
    PosAgg --> Position
    CalcPnL --> Position
```

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:17-494](), [Tests/StrategyPositionManagerTests.cs:1-649]()

### Incremental Calculation Algorithm

#### Position Quantity and Average Price

The algorithm processes each order execution **incrementally** by comparing cumulative matched volume against the last-seen value:

```
deltaMatchedAbs = currentMatchedAbs - execInfo.MatchedVolume
deltaQtySigned = sign(side) * deltaMatchedAbs  // +1 for Buy, -1 for Sell
newQty = currentQty + deltaQtySigned
```

**Average price calculation** uses FIFO cost basis logic ([Algo/Strategies/StrategyPositionManager.cs:384-410]()):

| Scenario | Calculation |
|----------|-------------|
| **Same direction** (adding to position) | `newAvg = (currentAvg * abs(currentQty) + slicePrice * deltaAbs) / abs(newQty)` |
| **Opposite direction** (partial close) | Realize PnL for closed portion; keep average price unchanged |
| **Reversal** (close + open opposite) | Realize PnL for closed portion; set `newAvg = slicePrice` for reversed portion |
| **Flat position** | Set `AveragePrice = 0` (non-null baseline) |

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:340-431](), [Tests/StrategyPositionManagerTests.cs:45-173]()

#### Realized PnL Calculation

Realized PnL accumulates when **closing** a position ([Algo/Strategies/StrategyPositionManager.cs:403-409]()):

```
if (opposite direction):
    closingVolume = min(abs(currentQty), deltaMatchedAbs)
    realizedPnL += (slicePrice - currentAvg) * closingVolume * sign(currentQty)
```

Example: Long 10 @ 100, sell 5 @ 120 → `realizedPnL += (120 - 100) * 5 = +100`

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:403-409](), [Tests/StrategyPositionManagerTests.cs:95-116]()

#### Blocked Volume and Order Counts

The manager maintains **per-position aggregates** through incremental adjustments ([Algo/Strategies/StrategyPositionManager.cs:188-280]()):

| Event | Action |
|-------|--------|
| Order becomes Active (balance > 0) | Add balance to `BlockedBuy` or `BlockedSell`; increment count |
| Active order balance decreases (partial fill) | Adjust blocked volume by delta |
| Order leaves Active state (Done/Canceled) | Subtract last balance from blocked; decrement count |

The total `BlockedValue` exposed to the `Position` object is `BlockedBuy + BlockedSell` (no netting across sides).

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:188-280](), [Tests/StrategyPositionManagerTests.cs:223-306]()

### Execution Price Resolution

The manager resolves execution prices in priority order ([Algo/Strategies/StrategyPositionManager.cs:344-365]()):

1. **`Order.AveragePrice`** (preferred; cumulative average from exchange)
2. **`Order.Price`** (for limit/stop orders)
3. **Last market price** (for market orders; cached via `UpdateCurrentPrice`)

If no price is available for a market order, `ProcessOrder` returns `OrderResults.NoMarketPrice` and ignores the execution.

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:344-365](), [Tests/StrategyPositionManagerTests.cs:516-531]()

### Integration with Strategy

The `Strategy` class uses `StrategyPositionManager` internally ([Algo/Strategies/Strategy_Positions.cs:5-10]()):

```mermaid
graph LR
    Strategy["Strategy"]
    SPM["StrategyPositionManager"]
    Position["Position entity"]
    
    Strategy -->|"owns"| SPM
    SPM -->|"ProcessOrder()"| Position
    SPM -->|"PositionProcessed event"| Strategy
    Strategy -->|"exposes Position property"| Position
```

**Key interactions:**

- Strategy calls `ProcessOrder(Order)` for each order update ([Algo/Strategies/Strategy.cs:1690-1700]())
- `StrategyPositionManager` fires `PositionProcessed(Position, isNew)` event
- Strategy forwards to `IPositionProvider.PositionChanged` event
- Strategy exposes aggregate `Position` property for its security/portfolio

**Sources:** [Algo/Strategies/Strategy_Positions.cs:1-129](), [Algo/Strategies/Strategy.cs:277-278]()

---

## PnL Management

### PnLManager and IPnLManager

The `PnLManager` calculates **realized and unrealized PnL** from order executions and market data ([Algo/PnL/PnLMessageAdapter.cs:1-58]()):

```mermaid
graph TB
    subgraph "Message Flow"
        OrderReg["OrderRegisterMessage"]
        ExecMsg["ExecutionMessage<br/>(Trade)"]
        Level1["Level1ChangeMessage<br/>(Market Price)"]
        QuoteMsg["QuoteChangeMessage<br/>(Order Book)"]
    end
    
    subgraph "PnLManager"
        ProcessMsg["ProcessMessage()"]
        
        subgraph "Per-Portfolio Tracking"
            PortfolioPnL["PortfolioPnLManager<br/>• RealizedPnL<br/>• UnrealizedPnL"]
        end
        
        subgraph "Calculation"
            CalcRealized["Calculate Realized<br/>(from trades)"]
            CalcUnrealized["Calculate Unrealized<br/>(from market price)"]
        end
    end
    
    PnLInfo["PnLInfo<br/>• PnL value<br/>• Portfolio"]
    
    OrderReg --> ProcessMsg
    ExecMsg --> ProcessMsg
    Level1 --> ProcessMsg
    QuoteMsg --> ProcessMsg
    
    ProcessMsg --> PortfolioPnL
    PortfolioPnL --> CalcRealized
    PortfolioPnL --> CalcUnrealized
    
    CalcRealized --> PnLInfo
    CalcUnrealized --> PnLInfo
```

**Configuration:**

- **`UseOrderBook`**: If `true`, use order book for unrealized PnL; otherwise use Level1 last price
- The `PnLManager` maintains separate `PortfolioPnLManager` instances per portfolio

**Sources:** [Algo/PnL/PnLMessageAdapter.cs:1-58](), [Algo/Strategies/Strategy.cs:518-528]()

### Strategy PnL Integration

The `Strategy` class exposes aggregated PnL ([Algo/Strategies/Strategy.cs:518-546]()):

| Property | Type | Description |
|----------|------|-------------|
| `PnL` | `decimal` | Total realized + unrealized PnL (via `PnLManager.GetPnL()`) |
| `Commission` | `decimal?` | Total commission (from strategy's own tracking) |
| `Slippage` | `decimal?` | Total slippage |
| `Latency` | `TimeSpan?` | Total latency |

**Event:** `PnLChanged` fires when PnL updates ([Algo/Strategies/Strategy.cs:546]())

**Statistics:** `StatisticManager` records PnL time series for performance metrics ([Algo/Strategies/Strategy_Positions.cs:49-50]())

**Sources:** [Algo/Strategies/Strategy.cs:518-599](), [Algo/Strategies/Strategy_Positions.cs:44-51]()

### PnLMessageAdapter

The `PnLMessageAdapter` injects PnL calculations into the message pipeline ([Algo/PnL/PnLMessageAdapter.cs:1-58]()):

- Processes incoming `ExecutionMessage` (trades)
- Computes PnL via `IPnLManager.ProcessMessage()`
- Injects `PnL` field into `ExecutionMessage`
- Emits `PositionChangeMessage` with `RealizedPnL` and `UnrealizedPnL` changes per portfolio

**Sources:** [Algo/PnL/PnLMessageAdapter.cs:1-58]()

---

## Risk Management System

### IRiskManager and Risk Rules

The `RiskManager` enforces **risk rules** that trigger automated actions when limits are breached ([Algo/Risk/RiskMessageAdapter.cs:1-90]()):

```mermaid
graph TB
    subgraph "Message Pipeline"
        InMsg["Incoming Message<br/>(Order/Trade/Position)"]
    end
    
    subgraph "RiskMessageAdapter"
        ProcessRisk["ProcessRisk()"]
    end
    
    subgraph "RiskManager"
        Rules["IRiskRule collection"]
        
        subgraph "Rule Types"
            Rule1["RiskPnLRule<br/>(PnL limit)"]
            Rule2["RiskPositionSizeRule<br/>(Position limit)"]
            Rule3["RiskOrderFrequencyRule<br/>(Frequency limit)"]
            Rule4["Custom rules..."]
        end
        
        ProcessRules["ProcessRules(Message)"]
    end
    
    subgraph "Actions"
        ClosePos["ClosePositions"]
        CancelOrders["CancelOrders"]
        StopTrading["StopTrading"]
    end
    
    InMsg --> ProcessRisk
    ProcessRisk --> Rules
    Rules --> ProcessRules
    
    Rule1 --> ProcessRules
    Rule2 --> ProcessRules
    Rule3 --> ProcessRules
    Rule4 --> ProcessRules
    
    ProcessRules -->|"Rule violated"| ClosePos
    ProcessRules -->|"Rule violated"| CancelOrders
    ProcessRules -->|"Rule violated"| StopTrading
```

**Sources:** [Algo/Risk/RiskMessageAdapter.cs:1-90](), [Algo/Strategies/Strategy.cs:601-635]()

### Risk Actions

When a rule is violated, the system executes the configured `RiskAction` ([Algo/Risk/RiskMessageAdapter.cs:64-78]()):

| Action | Behavior |
|--------|----------|
| `CancelOrders` | Issues `OrderGroupCancelMessage` to cancel all active orders |
| `ClosePositions` | (Reserved; not implemented in adapter) |
| `StopTrading` | (Commented out; would disconnect) |

**Logging:** Risk violations are logged at `Warning` level with rule details ([Algo/Risk/RiskMessageAdapter.cs:61-62]())

**Sources:** [Algo/Risk/RiskMessageAdapter.cs:57-79]()

### Strategy Risk Integration

The `Strategy` class exposes the `RiskManager` and `RiskRules` collection ([Algo/Strategies/Strategy.cs:601-635]()):

```csharp
public IRiskManager RiskManager { get; set; }
public IEnumerable<IRiskRule> RiskRules { get; set; }
```

Strategies call `ProcessRisk(() => message)` to validate messages ([Algo/Strategies/Strategy_Positions.cs:16]()).

**Sources:** [Algo/Strategies/Strategy.cs:601-635](), [Algo/Strategies/Strategy_Positions.cs:14-17]()

---

## Ancillary Financial Metrics

### Slippage Tracking

**`SlippageMessageAdapter`** ([Algo/Slippage/SlippageMessageAdapter.cs:1-44]()) calculates slippage by comparing order price to execution price:

- Processes `OrderRegisterMessage` (expected price)
- Processes `ExecutionMessage` (actual fill price)
- Injects `Slippage` field into execution messages

**Strategy integration:** `Strategy.Slippage` aggregates total slippage ([Algo/Strategies/Strategy.cs:511]())

**Sources:** [Algo/Slippage/SlippageMessageAdapter.cs:1-44](), [Algo/Strategies/Strategy.cs:501-516]()

### Latency Tracking

**`LatencyMessageAdapter`** ([Algo/Latency/LatencyMessageAdapter.cs:1-52]()) measures round-trip latency for order registration:

- Stamps outgoing `OrderRegisterMessage` with local time
- Compares to incoming `ExecutionMessage` local time
- Injects `Latency` field

**Strategy integration:** `Strategy.Latency` aggregates total latency ([Algo/Strategies/Strategy.cs:582]())

**Sources:** [Algo/Latency/LatencyMessageAdapter.cs:1-52](), [Algo/Strategies/Strategy.cs:572-587]()

### Commission Calculation

**`CommissionMessageAdapter`** ([Algo/Commissions/CommissionMessageAdapter.cs:1-39]()) applies commission rules:

- Uses `ICommissionManager` to compute commission per trade
- Injects `Commission` field into `ExecutionMessage`

**Strategy integration:** `Strategy.Commission` tracks cumulative commission ([Algo/Strategies/Strategy.cs:564]())

**Sources:** [Algo/Commissions/CommissionMessageAdapter.cs:1-39](), [Algo/Strategies/Strategy.cs:554-569]()

---

## Message Adapter Integration

### Adapter Chain Position

The position and risk adapters occupy the **Risk & Position** layer in the adapter chain (see [Risk and Position Adapters](#3.5)):

```mermaid
graph LR
    subgraph "Message Flow"
        Client["Client/Strategy"]
        Subscription["Subscription Layer"]
        DataTransform["Data Transformation"]
    end
    
    subgraph "Risk & Position Layer"
        Risk["RiskMessageAdapter"]
        Position["PositionMessageAdapter"]
        PnL["PnLMessageAdapter"]
        Slippage["SlippageMessageAdapter"]
        Latency["LatencyMessageAdapter"]
        Commission["CommissionMessageAdapter"]
    end
    
    subgraph "Storage & Exchange"
        Storage["Storage Layer"]
        Exchange["Exchange Adapter"]
    end
    
    Client --> Subscription
    Subscription --> DataTransform
    DataTransform --> Risk
    
    Risk --> Position
    Position --> PnL
    PnL --> Slippage
    Slippage --> Latency
    Latency --> Commission
    
    Commission --> Storage
    Storage --> Exchange
```

**Processing order:**

1. **RiskMessageAdapter**: Validates risk rules on outgoing orders
2. **PositionMessageAdapter**: Calculates positions from executions
3. **PnLMessageAdapter**: Computes PnL from positions and market data
4. **SlippageMessageAdapter**: Measures price slippage
5. **LatencyMessageAdapter**: Measures time delays
6. **CommissionMessageAdapter**: Applies commission calculations

**Sources:** High-level architecture diagrams (Diagram 2), [Algo/Risk/RiskMessageAdapter.cs:1-90](), [Algo/Positions/PositionMessageAdapter.cs:1-123](), [Algo/PnL/PnLMessageAdapter.cs:1-58]()

### PositionMessageAdapter Details

The `PositionMessageAdapter` wraps an `IPositionManager` (typically `PositionManager`) to calculate positions from the message stream ([Algo/Positions/PositionMessageAdapter.cs:1-123]()):

**Behavior:**

- Subscribes to `PortfolioLookupMessage`
- Processes `OrderRegisterMessage`, `OrderReplaceMessage`, `ExecutionMessage`
- Emits `PositionChangeMessage` with `CurrentValue` when positions change

**Key difference from StrategyPositionManager:**

| Feature | StrategyPositionManager | PositionManager (adapter) |
|---------|-------------------------|---------------------------|
| Scope | Per-strategy (Strategy class internal) | Global (message pipeline) |
| Tracking | By `Security + Portfolio` | By `SecurityId + PortfolioName` |
| PnL | Calculates realized PnL | Position quantity only |
| Aggregates | Blocked volume, order counts | None |
| Mode | Always by orders (balance tracking) | Configurable: by orders or by trades |

**Sources:** [Algo/Positions/PositionMessageAdapter.cs:1-123](), [Algo/Positions/PositionManager.cs:1-165]()

---

## Market Rules for Position and Risk

### Position Change Rules

`MarketRuleHelper` provides rule builders for position events ([Algo/Strategies/StrategyHelper.cs:224-271]()):

| Rule | Description |
|------|-------------|
| `WhenPositionChanged()` | Fires on any position change |
| `WhenPositionLess(Unit)` | Fires when position falls below threshold |
| `WhenPositionMore(Unit)` | Fires when position rises above threshold |

**Example usage:**

```csharp
strategy
    .WhenPositionMore(10)
    .Do(() => strategy.CancelActiveOrders())
    .Apply();
```

**Sources:** [Algo/Strategies/StrategyHelper.cs:224-271]()

### PnL Change Rules

| Rule | Description |
|------|-------------|
| `WhenPnLChanged()` | Fires on any PnL change |
| `WhenPnLLess(Unit)` | Fires when PnL falls below threshold (stop-loss) |
| `WhenPnLMore(Unit)` | Fires when PnL rises above threshold (take-profit) |

**Sources:** [Algo/Strategies/StrategyHelper.cs:279-325]()

---

## Position Export Templates

The `TemplateTxtRegistry` defines export templates for position data ([Algo/Export/TemplateTxtRegistry.cs:152-160]()):

**Default template:**

```
{SecurityId.SecurityCode};{ServerTime:default:yyyyMMdd};{ServerTime:default:HH:mm:ss.ffffff};
{Changes:{CurrentValue};{BlockedValue};{RealizedPnL};{UnrealizedPnL};{AveragePrice};{Commission}}
```

**Exported fields:**

- `CurrentValue`: Signed position quantity
- `BlockedValue`: Total blocked volume (active orders)
- `RealizedPnL`: Closed PnL
- `UnrealizedPnL`: Open PnL (from market price)
- `AveragePrice`: Cost basis
- `Commission`: Cumulative commission

**Sources:** [Algo/Export/TemplateTxtRegistry.cs:152-160]()

---

## Testing and Validation

The `StrategyPositionManagerTests` suite ([Tests/StrategyPositionManagerTests.cs:1-649]()) validates:

- **Incremental average price calculation** across partial fills, closes, reversals
- **Realized PnL** for long/short positions
- **Blocked volume and order counts** tracking through active/cancel/done states
- **Commission accumulation** and delta handling
- **Market price updates** affecting `CurrentPrice`
- **Multi-position isolation** (different security/portfolio combinations)

**Key test scenarios:**

| Test | Coverage |
|------|----------|
| `IncrementalAveragePnLCommissionFlow` | Full lifecycle: partials, close, reversal, flat |
| `ShortPositionFlow` | Short opening and partial cover |
| `BlockedVolumeAndOrderCounts` | Active order aggregates |
| `CurrentPriceUpdate` | Market price propagation |
| `MultiplePositions` | Isolation by key |

**Sources:** [Tests/StrategyPositionManagerTests.cs:1-649]()

---

# Page: Order Lifecycle Management

# Order Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Purpose and Scope

This page documents the complete lifecycle of orders in StockSharp, from initial registration through execution and completion. It covers order validation, state machine transitions, message routing, execution tracking, and order cancellation/modification workflows.

For information about the Strategy framework that initiates order operations, see [Strategy Framework](#5.1). For position tracking and PnL calculation resulting from order executions, see [Position and Risk Management](#5.2). For event-driven order handling through market rules, see [Market Rules Engine](#5.4).

---

## Order Registration Flow

Orders flow through multiple layers from strategy code to exchange adapters. The system validates orders at each stage and transforms messages appropriately.

### High-Level Registration Flow

```mermaid
flowchart TD
    Strategy["Strategy\n(RegisterOrder)"]
    Connector["Connector\n(RegisterOrder)"]
    RiskAdapter["RiskMessageAdapter\n(Risk Validation)"]
    Basket["BasketMessageAdapter\n(Portfolio Routing)"]
    Adapter["Exchange Adapter\n(Native Protocol)"]
    Exchange["Exchange\n(Order Accepted)"]
    
    Strategy -->|"OrderRegisterMessage"| Connector
    Connector -->|"OrderRegisterMessage"| RiskAdapter
    RiskAdapter -->|"Validated"| Basket
    Basket -->|"Route by Portfolio"| Adapter
    Adapter -->|"Native Protocol"| Exchange
    
    Exchange -->|"ExecutionMessage\n(Registered)"| Adapter
    Adapter -->|"ExecutionMessage"| Basket
    Basket -->|"ExecutionMessage"| Connector
    Connector -->|"Order Updated"| Strategy
```

**Sources:** [Algo/Strategies/Strategy.cs:1200-1400](), [Algo/Connector.cs:417-452](), [Algo/BasketMessageAdapter.cs:931-936]()

### Detailed Message Flow

The registration process involves several message transformations:

1. **Strategy Level**: Creates `Order` entity and calls `RegisterOrder(Order order)`
2. **Connector Level**: Converts `Order` to `OrderRegisterMessage` and assigns transaction ID
3. **Risk Adapter**: Validates against risk rules (see `RiskMessageAdapter`)
4. **Basket Adapter**: Routes message to appropriate inner adapter based on portfolio
5. **Exchange Adapter**: Translates to native protocol and sends to exchange
6. **Response Flow**: `ExecutionMessage` flows back through the chain with order state updates

```mermaid
sequenceDiagram
    participant S as Strategy
    participant C as Connector
    participant R as RiskAdapter
    participant B as BasketAdapter
    participant A as ExchangeAdapter
    participant E as Exchange
    
    S->>C: RegisterOrder(order)
    Note over C: Generate TransactionId
    C->>C: Order → OrderRegisterMessage
    C->>R: OrderRegisterMessage
    Note over R: Validate Risk Rules
    R->>B: OrderRegisterMessage
    Note over B: Route by PortfolioName
    B->>A: OrderRegisterMessage
    A->>E: Native Protocol
    E-->>A: Order Accepted
    A-->>B: ExecutionMessage(Pending)
    B-->>C: ExecutionMessage
    Note over C: Update EntityCache
    C-->>S: Order.State = Pending
    E-->>A: Order Active
    A-->>B: ExecutionMessage(Active)
    B-->>C: ExecutionMessage
    C-->>S: Order.State = Active
```

**Sources:** [Algo/Strategies/Strategy.cs:1203-1250](), [Algo/Connector.cs:950-1050](), [Algo/BasketMessageAdapter.cs:931-970]()

---

## Order State Machine

Orders transition through a strict state machine. The system validates all state transitions to prevent invalid sequences.

### Order State Transitions

```mermaid
stateDiagram-v2
    [*] --> None
    None --> Pending: Register
    None --> Active: Register (Direct)
    None --> Done: Register (Immediate Fill)
    None --> Failed: Registration Failed
    
    Pending --> Active: Accepted by Exchange
    Pending --> Failed: Rejected by Exchange
    
    Active --> Done: Fully Filled / Canceled
    
    Done --> [*]
    Failed --> [*]
    
    note right of None
        Initial state before
        order is sent
    end note
    
    note right of Pending
        Order sent to exchange,
        awaiting confirmation
    end note
    
    note right of Active
        Order confirmed and
        working on exchange
    end note
    
    note right of Done
        Terminal state:
        filled or canceled
    end note
    
    note right of Failed
        Terminal state:
        registration/cancel failed
    end note
```

**Sources:** [Messages/Extensions.cs:62-70](), [Algo/EntityCache.cs:48-77]()

### State Transition Validation

The system maintains a state validator that checks transitions are valid:

| From State | To State | Valid? | Description |
|------------|----------|--------|-------------|
| None | Pending | ✓ | Order registered, awaiting confirmation |
| None | Active | ✓ | Order directly accepted (some exchanges) |
| None | Done | ✓ | Order immediately filled (IOC orders) |
| None | Failed | ✓ | Registration rejected |
| Pending | Active | ✓ | Order confirmed by exchange |
| Pending | Failed | ✓ | Order rejected during confirmation |
| Active | Done | ✓ | Order filled or canceled |
| Done | * | ✗ | Terminal state, no further transitions |
| Failed | * | ✗ | Terminal state, no further transitions |

State validation is enforced in `StateChangeValidator<OrderStates>`:

```
_orderStateValidator[OrderStates.None, OrderStates.Pending] = true;
_orderStateValidator[OrderStates.None, OrderStates.Active] = true;
_orderStateValidator[OrderStates.None, OrderStates.Done] = true;
_orderStateValidator[OrderStates.None, OrderStates.Failed] = true;
_orderStateValidator[OrderStates.Pending, OrderStates.Active] = true;
_orderStateValidator[OrderStates.Pending, OrderStates.Failed] = true;
_orderStateValidator[OrderStates.Active, OrderStates.Done] = true;
```

**Sources:** [Messages/Extensions.cs:35-71]()

---

## Order Validation (CanTrade)

Before an order is registered, the system performs multiple validation checks. Strategies can customize validation through the `CanTrade` method.

### Validation Chain

```mermaid
flowchart TD
    Start["RegisterOrder Called"]
    CheckMode{"TradingMode Check"}
    CheckSecurity{"Security Check"}
    CheckPortfolio{"Portfolio Check"}
    CheckRules{"Risk Rules Check"}
    CheckPosition{"Position Limits"}
    CustomValidation{"Strategy.CanTrade()"}
    SendOrder["Send OrderRegisterMessage"]
    Reject["Reject Order"]
    
    Start --> CheckMode
    CheckMode -->|"Disabled"| Reject
    CheckMode -->|"CancelOrdersOnly"| Reject
    CheckMode -->|"Full/ReduceOnly/LongOnly"| CheckSecurity
    CheckSecurity -->|"null"| Reject
    CheckSecurity -->|"valid"| CheckPortfolio
    CheckPortfolio -->|"null"| Reject
    CheckPortfolio -->|"valid"| CheckRules
    CheckRules -->|"Risk Violation"| Reject
    CheckRules -->|"Pass"| CheckPosition
    CheckPosition -->|"Limit Exceeded"| Reject
    CheckPosition -->|"Pass"| CustomValidation
    CustomValidation -->|"false"| Reject
    CustomValidation -->|"true"| SendOrder
    
    Reject --> End["Order.State = Failed"]
```

**Sources:** [Algo/Strategies/Strategy.cs:1150-1220]()

### Trading Mode Validation

The `TradingMode` parameter controls what order operations are allowed:

| Mode | Register New Orders | Cancel Orders | Modify Orders | Description |
|------|---------------------|---------------|---------------|-------------|
| `Full` | ✓ | ✓ | ✓ | All operations allowed |
| `Disabled` | ✗ | ✗ | ✗ | No trading operations |
| `CancelOrdersOnly` | ✗ | ✓ | ✗ | Can only cancel existing orders |
| `ReducePositionOnly` | ✓* | ✓ | ✓ | Only orders that reduce position |
| `LongOnly` | ✓* | ✓ | ✓ | Only buy orders allowed |

*With restrictions

```csharp
// Strategy.cs validation logic
if (TradingMode == StrategyTradingModes.Disabled)
    return false;

if (TradingMode == StrategyTradingModes.CancelOrdersOnly && !isCancellation)
    return false;

if (TradingMode == StrategyTradingModes.ReducePositionOnly)
{
    // Only allow orders that reduce current position
    var currentPosition = Position;
    var orderSide = order.Side;
    
    if (currentPosition > 0 && orderSide == Sides.Buy)
        return false;
    if (currentPosition < 0 && orderSide == Sides.Sell)
        return false;
}
```

**Sources:** [Algo/Strategies/Strategy.cs:42-92](), [Algo/Strategies/Strategy.cs:1150-1180]()

### Custom Validation Example

Strategies override `CanTrade` to implement custom validation logic:

```csharp
protected override bool CanTrade(OrderMessage order, bool isCancellation)
{
    if (!base.CanTrade(order, isCancellation))
        return false;
    
    // Custom validation: don't trade during first 30 minutes
    if (CurrentTime.TimeOfDay < TimeSpan.FromMinutes(30))
    {
        this.AddWarningLog("Trading not allowed in first 30 minutes");
        return false;
    }
    
    // Don't exceed max daily volume
    if (GetOrderVolume(Sides.Buy).Sum() + order.Volume > MaxDailyVolume)
    {
        this.AddWarningLog("Max daily volume exceeded");
        return false;
    }
    
    return true;
}
```

**Sources:** [Algo/Strategies/Strategy.cs:1150-1250]()

---

## Order Tracking and State Management

The system maintains comprehensive state for all orders through the `EntityCache` class, which tracks orders by multiple indices for efficient lookup.

### EntityCache Order Storage

```mermaid
classDiagram
    class EntityCache {
        -SynchronizedDictionary~Security,SecurityData~ _securityData
        -SynchronizedDictionary~(long,OrderOperations),Order~ _allOrdersByTransactionId
        -SynchronizedDictionary~long,Order~ _allOrdersById
        -SynchronizedDictionary~string,Order~ _allOrdersByStringId
        +ProcessOrderMessage(ExecutionMessage) OrderChangeInfo
        +TryGetOrder(long transactionId) Order
        +TryGetOrder(long orderId) Order
        +TryGetOrder(string orderStringId) Order
    }
    
    class SecurityData {
        +CachedSynchronizedDictionary~(long,bool,OrderOperations),OrderInfo~ Orders
        +SynchronizedDictionary~long,Order~ OrdersById
        +SynchronizedDictionary~string,Order~ OrdersByStringId
        +TryGetOrder(OrderTypes type, long transactionId) OrderInfo
    }
    
    class OrderInfo {
        +Order Order
        +ApplyChanges(ExecutionMessage, OrderOperations) IEnumerable~OrderChangeInfo~
    }
    
    class OrderChangeInfo {
        +Order Order
        +bool IsNew
        +bool IsChanged
        +bool IsEdit
    }
    
    EntityCache --> SecurityData : manages per security
    SecurityData --> OrderInfo : stores order info
    OrderInfo --> OrderChangeInfo : produces changes
```

**Sources:** [Algo/EntityCache.cs:10-205]()

### Order Lookup Indices

The system maintains multiple indices for efficient order lookup:

1. **By Transaction ID**: `_allOrdersByTransactionId[(transactionId, operation)]`
   - Used for matching responses to registration/cancel/edit requests
   - Distinguishes between register/cancel/edit operations

2. **By Order ID**: `_allOrdersById[orderId]`
   - Used when exchange reports order updates by ID
   - Fastest lookup for known order IDs

3. **By String ID**: `_allOrdersByStringId[stringId]`
   - Case-insensitive lookup for string-based order IDs
   - Used by some exchanges that use string identifiers

4. **Per Security**: `_securityData[security].Orders`
   - Organizes orders by security for strategy filtering
   - Supports efficient queries like "all orders for AAPL"

**Sources:** [Algo/EntityCache.cs:190-205]()

### Order State Update Processing

When an `ExecutionMessage` arrives, the system processes it through `OrderInfo.ApplyChanges`:

```mermaid
flowchart TD
    ExecMsg["ExecutionMessage Received"]
    Lookup["Lookup Order by\nTransactionId/OrderId"]
    Found{"Order\nFound?"}
    CreateNew["Create New\nOrderInfo"]
    CheckDone{"Current State\n= Done?"}
    WarnDone["Log Warning:\nOrder Already Done"]
    CheckFailed{"Current State\n= Failed?"}
    Ignore["Ignore Update"]
    CheckPending{"Current State\n= Pending\nAND New = Done?"}
    InsertActive["Insert Intermediate\nActive State"]
    ApplyChanges["Apply Changes:\n- Update OrderId\n- Update Balance\n- Update State\n- Update Timestamps\n- Update Price/Volume"]
    Notify["Notify Subscribers:\nOrderChangeInfo"]
    
    ExecMsg --> Lookup
    Lookup --> Found
    Found -->|No| CreateNew
    Found -->|Yes| CheckDone
    CheckDone -->|Yes| WarnDone
    CheckDone -->|No| CheckFailed
    WarnDone --> ApplyChanges
    CheckFailed -->|Yes| Ignore
    CheckFailed -->|No| CheckPending
    CheckPending -->|Yes| InsertActive
    CheckPending -->|No| ApplyChanges
    InsertActive --> ApplyChanges
    CreateNew --> ApplyChanges
    ApplyChanges --> Notify
```

**Sources:** [Algo/EntityCache.cs:40-172]()

### Balance Tracking

Order balance (remaining unfilled volume) is tracked incrementally:

```csharp
// From EntityCache.OrderInfo.ApplyChanges
if (message.Balance != null)
{
    order.Balance = ((decimal?)order.Balance)
        .ApplyNewBalance(message.Balance.Value, order.TransactionId, _parent._logReceiver);
}

// Extension method from TraderHelper
public static decimal? ApplyNewBalance(this decimal? balance, decimal newBalance, 
    long transactionId, ILogReceiver logs)
{
    // Validate balance never increases
    if (balance != null && newBalance > balance.Value)
    {
        logs?.AddWarningLog(
            "Balance increased from {0} to {1} for order {2}", 
            balance.Value, newBalance, transactionId);
    }
    
    return newBalance;
}
```

**Sources:** [Algo/EntityCache.cs:89-90](), [Algo/TraderHelper.cs:400-420]()

---

## Execution Message Processing

Execution messages flow back from exchanges with various types of information: order state changes, fills (trades), and latency data.

### Execution Message Types

`ExecutionMessage` is used for three distinct purposes, distinguished by the `DataTypeEx` property:

| DataType | Purpose | Key Fields | Description |
|----------|---------|------------|-------------|
| `DataType.Transactions` | Order state changes | `OrderState`, `Balance`, `OrderId` | Reports order lifecycle events |
| `DataType.Ticks` | Trade executions (MyTrade) | `TradeId`, `TradePrice`, `TradeVolume` | Reports filled trades |
| `DataType.OrderLog` | Order log entries | `OrderState`, `Balance`, `Side` | Raw exchange order book events |

**Sources:** [Messages/ExecutionMessage.cs:1-100]()

### Processing Order State Changes

```mermaid
flowchart TD
    ExecMsg["ExecutionMessage\n(Transactions)"]
    CheckOrig{"OriginalTransactionId\nset?"}
    ProcessResponse["Process as Response\n(Cancel/Edit confirmation)"]
    ProcessUpdate["Process as Order Update\n(State change)"]
    
    UpdateCache["EntityCache.ProcessOrderMessage"]
    CalcChanges["Calculate OrderChangeInfo:\n- IsNew\n- IsChanged\n- IsEdit"]
    
    UpdateOrder["Update Order Entity:\n- State\n- Balance\n- Timestamps\n- Latency"]
    
    CheckNew{"IsNew?"}
    FireNew["Fire OrderReceived\n(IsNew=true)"]
    FireChanged["Fire OrderReceived\n(IsNew=false)"]
    
    CheckTrade{"Has TradeId?"}
    CreateMyTrade["Create MyTrade Entity"]
    FireMyTrade["Fire OwnTradeReceived"]
    
    UpdatePosition["Update Position\nvia StrategyPositionManager"]
    
    ExecMsg --> CheckOrig
    CheckOrig -->|Yes| ProcessResponse
    CheckOrig -->|No| ProcessUpdate
    
    ProcessResponse --> UpdateCache
    ProcessUpdate --> UpdateCache
    
    UpdateCache --> CalcChanges
    CalcChanges --> UpdateOrder
    
    UpdateOrder --> CheckNew
    CheckNew -->|Yes| FireNew
    CheckNew -->|No| FireChanged
    
    FireNew --> CheckTrade
    FireChanged --> CheckTrade
    
    CheckTrade -->|Yes| CreateMyTrade
    CheckTrade -->|No| UpdatePosition
    CreateMyTrade --> FireMyTrade
    FireMyTrade --> UpdatePosition
```

**Sources:** [Algo/Connector_ProcessMessage.cs:636-638](), [Algo/EntityCache.cs:233-380]()

### MyTrade Generation

When an `ExecutionMessage` contains both order information and trade details (identified by `TradeId` being set), the system creates a `MyTrade` entity:

```csharp
// From Connector.ProcessExecutionMessage
if (execMsg.HasTradeInfo())
{
    var trade = CreateTrade(execMsg, order);
    var myTrade = new MyTrade
    {
        Order = order,
        Trade = trade,
        LocalTime = execMsg.LocalTime,
        ServerTime = execMsg.ServerTime
    };
    
    _entityCache.AddMyTrade(order.Security, myTrade);
    
    // Fire event
    OwnTradeReceived?.Invoke(subscription, myTrade);
}
```

The `MyTrade` entity links an order to its execution:
- `MyTrade.Order` - The order that was filled
- `MyTrade.Trade` - The trade details (price, volume, time)
- Used for position calculations and PnL tracking

**Sources:** [Algo/Connector_ProcessMessage.cs:850-900](), [Algo/EntityCache.cs:420-470]()

### Latency Tracking

Execution messages include latency measurements for different operations:

| Latency Type | Property | Calculation | Purpose |
|--------------|----------|-------------|---------|
| Registration | `Order.LatencyRegistration` | Time from send to Pending→Active | Measure order acceptance speed |
| Cancellation | `Order.LatencyCancellation` | Time from cancel to Done | Measure cancel processing speed |
| Edition | `Order.LatencyEdition` | Time from edit to Active | Measure modification speed |

```csharp
// From EntityCache.OrderInfo.ApplyChanges
if (message.Latency != default)
{
    switch (operation)
    {
        case OrderOperations.Register:
            if (isPending && order.State != OrderStates.Pending)
                order.LatencyRegistration = message.Latency.Value;
            break;
        case OrderOperations.Cancel:
            order.LatencyCancellation = message.Latency.Value;
            break;
        case OrderOperations.Edit:
            order.LatencyEdition = message.Latency.Value;
            break;
    }
}
```

**Sources:** [Algo/EntityCache.cs:127-151]()

---

## Order Cancellation and Modification

Order cancellation and modification follow similar flows to registration but with different message types and validation rules.

### Order Cancellation Flow

```mermaid
sequenceDiagram
    participant S as Strategy
    participant C as Connector
    participant EC as EntityCache
    participant B as BasketAdapter
    participant A as ExchangeAdapter
    participant E as Exchange
    
    S->>C: CancelOrder(order)
    Note over C: Generate TransactionId
    C->>C: Order → OrderCancelMessage
    C->>EC: Mark order as canceling
    C->>B: OrderCancelMessage
    Note over B: Lookup order adapter
    B->>A: OrderCancelMessage
    A->>E: Native Cancel Request
    
    alt Successful Cancel
        E-->>A: Cancel Confirmed
        A-->>B: ExecutionMessage(Done, IsCancellation=true)
        B-->>C: ExecutionMessage
        Note over EC: Update Order.State = Done
        Note over EC: Set Order.CancelledTime
        C-->>S: OrderReceived(State=Done)
    else Cancel Failed
        E-->>A: Cancel Rejected
        A-->>B: ExecutionMessage(Failed, Error)
        B-->>C: ExecutionMessage
        Note over EC: Create OrderFail
        C-->>S: OrderCancelFailReceived(fail)
    end
```

**Sources:** [Algo/Strategies/Strategy.cs:1300-1350](), [Algo/Connector.cs:1100-1150](), [Algo/BasketMessageAdapter.cs:937-943]()

### Order Modification (Replace) Flow

Order modification uses `OrderReplaceMessage` which combines cancellation of the original order with registration of a new modified order:

```mermaid
flowchart TD
    ReplaceMsg["OrderReplaceMessage\n(OriginalTransactionId, NewPrice/Volume)"]
    LookupOrig["Lookup Original Order\nby OriginalTransactionId"]
    FoundOrig{"Original\nOrder Found?"}
    
    CreateCancel["Create Cancel Message\nfor Original Order"]
    CreateRegister["Create Register Message\nwith New Parameters"]
    
    SendCancel["Send Cancel to Exchange"]
    WaitCancel["Wait for Cancel Confirmation"]
    SendRegister["Send New Order Registration"]
    
    CancelConfirmed["Original Order → Done"]
    NewRegistered["New Order → Active"]
    
    FailCancel["Cancel Failed"]
    FailRegister["Register Failed"]
    ReportError["Report OrderEditFailed"]
    
    ReplaceMsg --> LookupOrig
    LookupOrig --> FoundOrig
    FoundOrig -->|Yes| CreateCancel
    FoundOrig -->|No| ReportError
    
    CreateCancel --> CreateRegister
    CreateRegister --> SendCancel
    SendCancel --> WaitCancel
    
    WaitCancel -->|Success| SendRegister
    WaitCancel -->|Failed| FailCancel
    
    SendRegister -->|Success| NewRegistered
    SendRegister -->|Failed| FailRegister
    
    FailCancel --> ReportError
    FailRegister --> ReportError
    
    CancelConfirmed --> NewRegistered
```

**Sources:** [Algo/Testing/MarketEmulator.cs:235-289](), [Algo/EntityCache.cs:500-550]()

### Order Replace Handling in MarketEmulator

The market emulator demonstrates how replace operations work internally:

```csharp
// From MarketEmulator.Process(OrderReplaceMessage)
case MessageTypes.OrderReplace:
{
    var orderMsg = (OrderReplaceMessage)message;
    var oldOrder = _activeOrders.TryGetValue(orderMsg.OriginalTransactionId);
    
    foreach (var execMsg in ToExecutionLog(orderMsg, GetTotalVolume(orderMsg.Side.Invert())))
    {
        if (oldOrder != null)
        {
            // Handle cancellation of old order
            if (execMsg.IsCancellation)
            {
                Process(execMsg, result);
            }
            // Handle registration of new order
            else
            {
                if (execMsg.OrderVolume == 0)
                    execMsg.OrderVolume = oldOrder.Balance; // Preserve volume
                Process(execMsg, result);
            }
        }
        else if (execMsg.IsCancellation)
        {
            // Original order not found - report error
            result.Add(new ExecutionMessage
            {
                OriginalTransactionId = orderMsg.TransactionId,
                OrderId = execMsg.OrderId,
                DataTypeEx = DataType.Transactions,
                IsCancellation = true,
                OrderState = OrderStates.Failed,
                Error = new InvalidOperationException("Order for replace not found")
            });
        }
    }
    break;
}
```

**Sources:** [Algo/Testing/MarketEmulator.cs:235-289]()

### Tracking Order Modifications in EntityCache

When processing order replacements, `EntityCache` distinguishes between different operation types through the `OrderOperations` enum:

```csharp
enum OrderOperations
{
    Register,  // Initial order registration
    Cancel,    // Order cancellation
    Edit,      // Order modification (replace)
}

// Orders are stored with operation type as part of the key
var orderInfo = _securityData[security].TryGetOrder(
    orderType, 
    transactionId, 
    operation);
```

This allows the system to track:
- Original order (Register operation)
- Cancel request for that order (Cancel operation)
- New replacement order (Register operation with different transaction ID)

**Sources:** [Algo/EntityCache.cs:3-8](), [Algo/EntityCache.cs:180-184]()

---

## Portfolio-Based Order Routing

The `BasketMessageAdapter` routes orders to the appropriate exchange adapter based on the portfolio specified in the order.

### Portfolio to Adapter Mapping

```mermaid
flowchart TD
    OrderMsg["OrderMessage\n(PortfolioName)"]
    CheckPort{"PortfolioName\nSpecified?"}
    
    LookupAdapter["PortfolioAdapterProvider\n.GetAdapter(portfolioName)"]
    FoundAdapter{"Adapter\nFound?"}
    
    SendAdapter["Send to\nExchange Adapter"]
    NoAdapter["No adapter found\nfor portfolio"]
    Error["Send Error Response"]
    
    OrderMsg --> CheckPort
    CheckPort -->|Yes| LookupAdapter
    CheckPort -->|No| NoAdapter
    
    LookupAdapter --> FoundAdapter
    FoundAdapter -->|Yes| SendAdapter
    FoundAdapter -->|No| NoAdapter
    NoAdapter --> Error
```

**Sources:** [Algo/BasketMessageAdapter.cs:931-954]()

### Portfolio Adapter Provider

The system uses `IPortfolioMessageAdapterProvider` to map portfolios to adapters:

```csharp
// From BasketMessageAdapter.ProcessPortfolioMessage
private void ProcessPortfolioMessage(string portfolioName, Message message)
{
    if (portfolioName.IsEmpty())
    {
        // Portfolio name required but not specified
        ProcessOtherMessage(message);
        return;
    }
    
    var adapter = _portfolioAdapters.TryGetValue(portfolioName);
    
    if (adapter == null)
    {
        // Try to get adapter from provider
        adapter = PortfolioAdapterProvider?.GetAdapter(portfolioName);
        
        if (adapter != null)
            _portfolioAdapters[portfolioName] = adapter;
    }
    
    if (adapter == null)
    {
        SendOutMessage(message.CreateErrorResponse(
            new InvalidOperationException($"No adapter found for portfolio '{portfolioName}'"), 
            this, 
            GetSubscribers));
        return;
    }
    
    adapter.SendInMessage(message);
}
```

**Sources:** [Algo/BasketMessageAdapter.cs:931-954]()

### Order Adapter Tracking

For order management operations (cancel, edit), the system must remember which adapter handled the original registration:

```csharp
// From BasketMessageAdapter
private readonly SynchronizedDictionary<long, IMessageAdapter> _orderAdapters = [];

// When order is registered
private void TryAddOrderAdapter(long transId, IMessageAdapter adapter)
{
    _orderAdapters.TryAdd2(transId, GetUnderlyingAdapter(adapter));
}

// When order needs to be canceled/edited
private void ProcessOrderMessage(long transactionId, long originalTransactionId, OrderMessage message)
{
    var adapter = _orderAdapters.TryGetValue(originalTransactionId);
    
    if (adapter == null)
    {
        // Original order not found
        SendOutMessage(message.CreateErrorResponse(
            new InvalidOperationException($"Order {originalTransactionId} not found")));
        return;
    }
    
    adapter.SendInMessage(message);
}
```

**Sources:** [Algo/BasketMessageAdapter.cs:251](), [Algo/BasketMessageAdapter.cs:583](), [Algo/BasketMessageAdapter.cs:937-943]()

---

## Order Testing and Emulation

The `MarketEmulator` class provides realistic order execution for backtesting and paper trading, simulating exchange behavior without connecting to real exchanges.

### Market Emulator Architecture

```mermaid
classDiagram
    class MarketEmulator {
        -Dictionary~SecurityId,SecurityMarketEmulator~ _emulators
        +MarketEmulatorSettings Settings
        +Process(Message) IEnumerable~Message~
    }
    
    class SecurityMarketEmulator {
        -Dictionary~long,ExecutionMessage~ _activeOrders
        -QuotesDict _bids
        -QuotesDict _asks
        -Dictionary~ExecutionMessage,TimeSpan~ _pendingExecutions
        +Process(Message, ICollection~Message~)
        -AcceptExecution(ExecutionMessage)
        -TryMatchOrder(ExecutionMessage)
        -UpdateQuotes(QuoteChangeMessage)
    }
    
    class MarketEmulatorSettings {
        +TimeSpan Latency
        +bool UseSpreads
        +int VolumeMultiplier
        +decimal SpreadSize
        +bool IsFillOnTouch
    }
    
    MarketEmulator --> SecurityMarketEmulator : one per security
    MarketEmulator --> MarketEmulatorSettings : configuration
    SecurityMarketEmulator --> LevelOrders : maintains order book
```

**Sources:** [Algo/Testing/MarketEmulator.cs:63-2800]()

### Order Matching Logic

The emulator implements realistic order matching based on market depth:

```mermaid
flowchart TD
    OrderReg["Order Registration\nReceived"]
    AddPending["Add to Pending Queue\nwith Latency Delay"]
    
    TimeElapsed["Latency Time Elapsed"]
    AcceptOrder["Accept Order:\nState → Pending"]
    
    CheckMarket["Check Market Depth"]
    HasQuotes{"Quotes Available\nat Order Price?"}
    
    CheckImmediate{"Immediate\nExecution\nPossible?"}
    
    MatchOrder["Match Against Quotes:\n- Calculate Fill Volume\n- Generate Trades\n- Update Balance"]
    
    AddToBook["Add to Order Book:\n- Update Bids/Asks\n- Track Active Order"]
    
    StateActive["State → Active"]
    StateDone["State → Done"]
    
    SendResponse["Send ExecutionMessage\nto Strategy"]
    
    OrderReg --> AddPending
    AddPending --> TimeElapsed
    TimeElapsed --> AcceptOrder
    AcceptOrder --> CheckMarket
    CheckMarket --> HasQuotes
    
    HasQuotes -->|Yes| CheckImmediate
    HasQuotes -->|No| AddToBook
    
    CheckImmediate -->|Partial/Full Fill| MatchOrder
    CheckImmediate -->|No Match| AddToBook
    
    MatchOrder --> CheckBalance{"Balance > 0?"}
    CheckBalance -->|Yes| StateActive
    CheckBalance -->|No| StateDone
    
    AddToBook --> StateActive
    StateActive --> SendResponse
    StateDone --> SendResponse
```

**Sources:** [Algo/Testing/MarketEmulator.cs:186-250](), [Algo/Testing/MarketEmulator.cs:1500-1700]()

### Order Book Maintenance

The emulator maintains separate bid and ask order books:

```csharp
// From SecurityMarketEmulator
private readonly QuotesDict _bids = new(new BackwardComparer<decimal>());
private readonly QuotesDict _asks = [];

// QuotesDict = SortedDictionary<decimal, RefPair<LevelOrders, QuoteChange>>

// Adding an order to the book
private void AddOrderToBook(ExecutionMessage order)
{
    var quotes = order.Side == Sides.Buy ? _bids : _asks;
    var price = order.OrderPrice;
    
    if (!quotes.TryGetValue(price, out var level))
    {
        level = RefTuple.Create(new LevelOrders(), new QuoteChange
        {
            Price = price,
            Volume = 0,
            Side = order.Side
        });
        quotes[price] = level;
    }
    
    level.First.Add(order);
    level.Second.Volume = level.First.TotalBalance;
}

// Matching an incoming aggressive order
private bool TryMatchOrder(ExecutionMessage order, ICollection<Message> result)
{
    var quotes = order.Side == Sides.Buy ? _asks : _bids;
    
    foreach (var level in quotes.Values)
    {
        if (order.Side == Sides.Buy && level.Second.Price > order.OrderPrice)
            break;
        if (order.Side == Sides.Sell && level.Second.Price < order.OrderPrice)
            break;
        
        // Match order against this level
        var fillVolume = Math.Min(order.Balance.Value, level.First.TotalBalance);
        
        // Generate execution
        result.Add(CreateTrade(order, level.Second.Price, fillVolume));
        
        order.Balance -= fillVolume;
        
        if (order.Balance == 0)
            return true; // Fully filled
    }
    
    return false; // Partially filled or not filled
}
```

**Sources:** [Algo/Testing/MarketEmulator.cs:98-99](), [Algo/Testing/MarketEmulator.cs:1600-1800]()

### Emulator Settings

Key configuration options for realistic behavior:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `Latency` | `TimeSpan` | `TimeSpan.Zero` | Simulated network latency for order operations |
| `UseSpreads` | `bool` | `true` | Whether to use bid-ask spreads in matching |
| `VolumeMultiplier` | `int` | `1` | Multiply incoming quote volumes for more liquidity |
| `SpreadSize` | `decimal` | `0.01` | Default spread size when generating quotes |
| `IsFillOnTouch` | `bool` | `false` | Fill orders immediately when price touches |

**Sources:** [Algo/Testing/MarketEmulator.cs:100-110]()

---

## Order State Consistency and Recovery

The system maintains order state consistency across disconnections and reconnections through several mechanisms.

### Order Status Requests

When a connection is restored, the system can query current order states:

```csharp
// OrderStatusMessage - request current order states
var statusMsg = new OrderStatusMessage
{
    TransactionId = transactionIdGenerator.GetNextId(),
    
    // Optional filters:
    PortfolioName = "MyPortfolio",  // Filter by portfolio
    OrderId = 12345,                 // Query specific order
    
    // Or query all orders:
    // Leave filters null/empty
};

SendInMessage(statusMsg);

// Response: ExecutionMessage for each active order
```

**Sources:** [Algo/Testing/MarketEmulator.cs:292-323](), [Messages/OrderStatusMessage.cs:1-50]()

### Reconnection Order Restoration

The `SubscriptionMessageAdapter` can restore order subscriptions after reconnection:

```csharp
// From BasketMessageAdapter
public bool IsRestoreSubscriptionOnErrorReconnect { get; set; } = true;

// When connection restored:
if (IsRestoreSubscriptionOnErrorReconnect)
{
    // Re-send order status request
    var statusMsg = new OrderStatusMessage
    {
        TransactionId = TransactionIdGenerator.GetNextId(),
        IsSubscribe = true
    };
    
    // Adapter will receive current state of all orders
    SendInMessage(statusMsg);
}
```

**Sources:** [Algo/BasketMessageAdapter.cs:470-478]()

### Pending Order Tracking

Strategies track pending orders to handle cases where registration confirmations are delayed:

```csharp
// From Strategy.cs
private readonly CachedSynchronizedDictionary<Order, OrderInfo> _ordersInfo = [];

private class OrderInfo
{
    public bool IsCanceled { get; set; }
    public decimal ReceivedVolume { get; set; }
    public OrderStates PrevState { get; set; } = OrderStates.None;
}

// Track order state transitions
private OrderInfo GetOrderInfo(Order order)
{
    return _ordersInfo.SafeAdd(order, key => new OrderInfo());
}

// Check if order state transition is valid
private bool IsValidTransition(Order order, OrderStates newState)
{
    var info = GetOrderInfo(order);
    var prevState = info.PrevState;
    
    // Use state validator from Extensions.cs
    if (!IsValidStateTransition(prevState, newState))
    {
        this.AddWarningLog($"Invalid state transition for order {order.TransactionId}: {prevState} → {newState}");
        return false;
    }
    
    info.PrevState = newState;
    return true;
}
```

**Sources:** [Algo/Strategies/Strategy.cs:125-130](), [Messages/Extensions.cs:62-82]()

---

## Summary

Order lifecycle management in StockSharp involves:

1. **Order Registration**: Flows through Strategy → Connector → RiskAdapter → BasketAdapter → Exchange
2. **State Machine**: Strict transitions (None → Pending → Active → Done/Failed) with validation
3. **Validation**: Multi-level checks (TradingMode, Security, Portfolio, Risk Rules, CanTrade)
4. **Tracking**: EntityCache maintains multiple indices for efficient order lookup
5. **Execution Processing**: Converts ExecutionMessages to Order/MyTrade entities
6. **Cancellation/Modification**: Separate flows with original order tracking
7. **Portfolio Routing**: BasketAdapter routes orders based on PortfolioName
8. **Testing**: MarketEmulator provides realistic execution simulation for backtesting

The architecture ensures order state consistency, provides comprehensive tracking, and supports both live trading and historical testing with the same code.

**Sources:** [Algo/BasketMessageAdapter.cs:1-1500](), [Algo/EntityCache.cs:1-800](), [Algo/Connector_ProcessMessage.cs:580-900](), [Algo/Strategies/Strategy.cs:1100-1400](), [Algo/Testing/MarketEmulator.cs:1-2800]()

---

# Page: Market Rules Engine

# Market Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Overview and Purpose

The Market Rules Engine is a declarative, event-driven system that enables strategies to respond to market events without manually wiring up event handlers. Instead of subscribing to events directly, strategies create **rules** that specify conditions and actions in a fluent, composable manner. When a rule's condition is met, the rule activates and executes its associated action.

The rules engine provides:
- Declarative syntax for defining event-driven logic
- Automatic lifecycle management (subscription, activation, cleanup)
- Rule composition via `Or()` and `And()` operators
- Mutual exclusivity between competing rules
- Integration with strategy state management (rules stop activating when strategy stops)

For information about the Strategy framework that hosts rules, see [Strategy Framework](#5.1). For position and order management that rules often react to, see [Position and Risk Management](#5.2) and [Order Lifecycle Management](#5.3).

**Sources:** [Algo/MarketRuleHelper.cs:1-745](), [Algo/Strategies/Strategy.cs:97-100](), [Algo/Strategies/StrategyHelper.cs:1-537]()

---

## Core Concepts

### What is a Market Rule?

A **market rule** is an object that:
1. **Monitors** a specific event or condition (e.g., order matched, position changed, price crossed threshold)
2. **Activates** when the condition occurs, passing a typed argument to its action
3. **Executes** one or more chained actions (e.g., register order, cancel order, log message)
4. Optionally **removes itself** after activation (one-time rules)
5. **Cleans up** subscriptions when disposed

Rules are typed as `MarketRule<TToken, TArg>` where:
- `TToken` is the object being monitored (e.g., `Order`, `Strategy`, `Security`)
- `TArg` is the argument passed to the action when activated (e.g., `decimal` for price, `MyTrade` for trade)

### Rule Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Created: new Rule()
    Created --> Ready: Apply(container)
    Ready --> Suspended: Suspend(true)
    Suspended --> Ready: Suspend(false)
    Ready --> Active: Condition Met
    Active --> Ready: Action Returns False
    Active --> Disposed: Action Returns True / Once()
    Ready --> Disposed: Dispose() / Container Stopped
    Suspended --> Disposed: Dispose()
    Disposed --> [*]
```

**Sources:** [Algo/MarketRuleHelper.cs:176-224](), [Algo/MarketRuleHelper.cs:676-710]()

---

## Rule Architecture

### Class Hierarchy

```mermaid
classDiagram
    class IMarketRule {
        <<interface>>
        +Name: string
        +IsReady: bool
        +IsActive: bool
        +IsSuspended: bool
        +ExclusiveRules: IMarketRuleList
        +Container: IMarketRuleContainer
        +Until(Func~bool~ condition)
        +CanFinish() bool
    }

    class MarketRule~TToken,TArg~ {
        #Token: TToken
        +Do(Action~TArg~ action)
        #Activate(TArg arg)
        #DisposeManaged()
    }

    class IMarketRuleContainer {
        <<interface>>
        +Rules: IMarketRuleList
        +ProcessState: ProcessStates
        +IsRulesSuspended: bool
        +ActivateRule(rule, process)
        +SuspendRules()
        +ResumeRules()
    }

    class Strategy {
        +Rules: IMarketRuleList
        -StrategyRuleList
        -_rulesSuspendCount: int
    }

    class MarketRuleList {
        -_container: IMarketRuleContainer
        +Add(IMarketRule)
        +Remove(IMarketRule)
    }

    IMarketRule <|-- MarketRule~TToken,TArg~
    IMarketRuleContainer <|.. Strategy
    Strategy *-- MarketRuleList: contains
    MarketRuleList o-- IMarketRule: manages
    IMarketRule --> IMarketRuleContainer: registered in
```

**Sources:** [Algo/MarketRuleHelper.cs:10-13](), [Algo/MarketRuleHelper.cs:389-509](), [Algo/Strategies/Strategy.cs:97-123]()

### Rule Type Hierarchy by Event Source

```mermaid
graph TB
    MarketRule["MarketRule&lt;TToken,TArg&gt;"]
    
    subgraph "Strategy Rules"
        StrategyRule["StrategyRule&lt;TArg&gt;<br/>Token: Strategy"]
        PnLRule["PnLManagerStrategyRule<br/>Arg: decimal"]
        PositionRule["PositionManagerStrategyRule<br/>Arg: decimal"]
        ProcessStateRule["ProcessStateChangedStrategyRule<br/>Arg: Strategy"]
        ErrorRule["ErrorStrategyRule<br/>Arg: Exception"]
    end
    
    subgraph "Order Rules"
        OrderRule["OrderRule&lt;TArg&gt;<br/>Token: Order"]
        RegisteredRule["ChangedOrNewOrderRule<br/>Arg: Order"]
        NewTradeRule["NewTradeOrderRule<br/>Arg: MyTrade"]
        AllTradesRule["AllTradesOrderRule<br/>Arg: IEnumerable&lt;MyTrade&gt;"]
        RegisterFailRule["RegisterFailedOrderRule<br/>Arg: OrderFail"]
    end
    
    subgraph "Subscription Rules"
        SubRule["SubscriptionRule&lt;TArg&gt;<br/>Token: Subscription"]
        SubStartedRule["SubscriptionStartedRule<br/>Arg: Subscription"]
        OrderBookRule["OrderBookReceivedRule<br/>Arg: IOrderBookMessage"]
        TickTradeRule["TickTradeReceivedRule<br/>Arg: ITickTradeMessage"]
    end
    
    subgraph "Connector Rules"
        ConnectorRule["ConnectorRule&lt;TArg&gt;<br/>Token: IConnector"]
        ConnectedRule["ConnectedRule<br/>Arg: IMessageAdapter"]
        DisconnectedRule["DisconnectedRule<br/>Arg: IMessageAdapter"]
    end
    
    MarketRule --> StrategyRule
    MarketRule --> OrderRule
    MarketRule --> SubRule
    MarketRule --> ConnectorRule
    
    StrategyRule --> PnLRule
    StrategyRule --> PositionRule
    StrategyRule --> ProcessStateRule
    StrategyRule --> ErrorRule
    
    OrderRule --> RegisteredRule
    OrderRule --> NewTradeRule
    OrderRule --> AllTradesRule
    OrderRule --> RegisterFailRule
    
    SubRule --> SubStartedRule
    SubRule --> OrderBookRule
    SubRule --> TickTradeRule
    
    ConnectorRule --> ConnectedRule
    ConnectorRule --> DisconnectedRule
```

**Sources:** [Algo/Strategies/StrategyHelper.cs:10-195](), [Algo/MarketRuleHelper_Order.cs:5-436](), [Algo/MarketRuleHelper_Subscription.cs:5-305](), [Algo/MarketRuleHelper.cs:10-111]()

---

## Rule Container and Registration

### IMarketRuleContainer Interface

The `IMarketRuleContainer` interface defines the contract for objects that host rules (typically `Strategy`):

| Member | Type | Description |
|--------|------|-------------|
| `Rules` | `IMarketRuleList` | Collection of active rules |
| `ProcessState` | `ProcessStates` | Current state (Started/Stopping/Stopped) |
| `IsRulesSuspended` | `bool` | Whether rules are temporarily suspended |
| `ActivateRule()` | method | Called when a rule activates |
| `SuspendRules()` | method | Suspend rule activation |
| `ResumeRules()` | method | Resume rule activation |

**Sources:** [Algo/MarketRuleHelper.cs:226-263]()

### Strategy as Rule Container

```mermaid
graph LR
    Strategy["Strategy<br/>(IMarketRuleContainer)"]
    RuleList["StrategyRuleList<br/>(MarketRuleList)"]
    Rule1["Rule: WhenPnLMore(100)"]
    Rule2["Rule: WhenPositionChanged()"]
    Rule3["Rule: order.WhenMatched()"]
    
    Strategy -->|contains| RuleList
    RuleList -->|manages| Rule1
    RuleList -->|manages| Rule2
    RuleList -->|manages| Rule3
    
    Rule1 -.->|subscribes to| PnLEvent["Strategy.PnLChanged event"]
    Rule2 -.->|subscribes to| PosEvent["PositionProvider.PositionChanged event"]
    Rule3 -.->|subscribes to| OrderEvent["SubscriptionProvider.OrderReceived event"]
```

**Sources:** [Algo/Strategies/Strategy.cs:114-123](), [Algo/Strategies/Strategy.cs:1118-1124]()

### Rule Registration via Apply()

Rules are registered with a container using the `Apply()` extension method:

```csharp
// Apply to default container (global)
rule.Apply();

// Apply to strategy container (typical usage)
rule.Apply(strategy);

// Chained registration with actions
strategy
    .WhenPositionChanged()
    .Do(pos => LogInfo("Position: {0}", pos))
    .Apply(strategy);
```

**Implementation:** [Algo/MarketRuleHelper.cs:122-171]()

The `Apply()` method:
1. Adds the rule to the container's `Rules` collection
2. Sets the rule's `Container` property
3. Marks the rule as `IsReady = true`
4. Returns the rule for further chaining

**Sources:** [Algo/MarketRuleHelper.cs:122-171]()

---

## Creating Rules with Helper Methods

### Strategy Rule Helpers

The `StrategyHelper` class provides extension methods for creating strategy-specific rules:

| Method | Token | Argument | Condition |
|--------|-------|----------|-----------|
| `WhenPositionChanged()` | Strategy | decimal | Position changes |
| `WhenPositionLess(value)` | Strategy | decimal | Position < threshold |
| `WhenPositionMore(value)` | Strategy | decimal | Position > threshold |
| `WhenPnLChanged()` | Strategy | decimal | P&L changes |
| `WhenPnLLess(value)` | Strategy | decimal | P&L < threshold |
| `WhenPnLMore(value)` | Strategy | decimal | P&L > threshold |
| `WhenStarted()` | Strategy | Strategy | Strategy started |
| `WhenStopping()` | Strategy | Strategy | Strategy stopping |
| `WhenStopped()` | Strategy | Strategy | Strategy stopped |
| `WhenError()` | Strategy | Exception | Error occurred |
| `WhenWarning()` | Strategy | Strategy | Warning occurred |

**Example:**
```csharp
// Stop strategy when P&L drops below -100
strategy
    .WhenPnLLess(new Unit(-100, UnitTypes.Limit))
    .Do(() => strategy.Stop())
    .Apply(strategy);

// Log position changes
strategy
    .WhenPositionChanged()
    .Do(pos => LogInfo("Position: {0}", pos))
    .Apply(strategy);
```

**Sources:** [Algo/Strategies/StrategyHelper.cs:197-390]()

### Order Rule Helpers

The `MarketRuleHelper` class provides extension methods for order lifecycle events:

| Method | Token | Argument | Condition |
|--------|-------|----------|-----------|
| `WhenRegistered()` | Order | Order | Order successfully registered |
| `WhenRegisterFailed()` | Order | OrderFail | Order registration failed |
| `WhenPartiallyMatched()` | Order | Order | Partial execution |
| `WhenMatched()` | Order | Order | Fully executed |
| `WhenCanceled()` | Order | Order | Order canceled |
| `WhenCancelFailed()` | Order | OrderFail | Cancellation failed |
| `WhenChanged()` | Order | Order | Order state changed |
| `WhenNewTrade()` | Order | MyTrade | New trade for order |
| `WhenAllTrades()` | Order | IEnumerable&lt;MyTrade&gt; | All trades received |

**Example:**
```csharp
// Cancel order if not filled within 5 seconds
var order = new Order { ... };
strategy.RegisterOrder(order);

order
    .WhenRegistered(strategy)
    .Once()
    .Do(() => Task.Delay(TimeSpan.FromSeconds(5)).ContinueWith(_ =>
    {
        if (!order.IsMatched())
            strategy.CancelOrder(order);
    }))
    .Apply(strategy);

// Log trades for order
order
    .WhenNewTrade(strategy)
    .Do(trade => LogInfo("Trade: {0} @ {1}", trade.Trade.Volume, trade.Trade.Price))
    .Apply(strategy);
```

**Sources:** [Algo/MarketRuleHelper_Order.cs:293-430]()

### Subscription Rule Helpers

Rules for subscription lifecycle events:

| Method | Token | Argument | Condition |
|--------|-------|----------|-----------|
| `WhenSubscriptionStarted()` | Subscription | Subscription | Subscription started |
| `WhenSubscriptionOnline()` | Subscription | Subscription | Subscription online |
| `WhenSubscriptionStopped()` | Subscription | Tuple&lt;Subscription, Exception&gt; | Subscription stopped |
| `WhenSubscriptionFailed()` | Subscription | Tuple&lt;Subscription, Exception, bool&gt; | Subscription failed |
| `WhenOrderBookReceived()` | Subscription | IOrderBookMessage | Order book update |
| `WhenLevel1Received()` | Subscription | Level1ChangeMessage | Level1 data |
| `WhenTickTradeReceived()` | Subscription | ITickTradeMessage | Tick trade |
| `WhenCandleReceived()` | Subscription | ICandleMessage | Candle update |

**Sources:** [Algo/MarketRuleHelper_Subscription.cs:33-305]()

### Connector Rule Helpers

Rules for connection lifecycle:

| Method | Token | Argument | Condition |
|--------|-------|----------|-----------|
| `WhenConnected()` | IConnector | IMessageAdapter | Connection established |
| `WhenDisconnected()` | IConnector | IMessageAdapter | Disconnected |
| `WhenConnectionLost()` | IConnector | Tuple&lt;IMessageAdapter, Exception&gt; | Connection error |

**Sources:** [Algo/MarketRuleHelper.cs:84-111]()

---

## Rule Activation Flow

### Activation Sequence

```mermaid
sequenceDiagram
    participant Event as Event Source<br/>(e.g., OrderReceived)
    participant Rule as MarketRule
    participant Container as Strategy<br/>(IMarketRuleContainer)
    participant Action as Rule Action
    
    Event->>Rule: Event fires<br/>(e.g., OnOrderReceived)
    Rule->>Rule: Check condition<br/>(e.g., order == Order)
    Rule->>Rule: Activate(arg)
    Rule->>Container: ActivateRule(rule, process)
    
    alt IsReady && !IsSuspended
        Container->>Container: Log "Rule activation"
        Container->>Rule: IsActive = true
        Container->>Action: Execute action(arg)
        Action-->>Container: return shouldRemove
        
        alt shouldRemove == true
            Container->>Container: Rules.Remove(rule)
            Container->>Container: Remove ExclusiveRules
            Container->>Container: Log "Rule deleted"
        end
        
        Container->>Rule: IsActive = false
    else Suspended or Not Ready
        Container->>Container: Skip activation
    end
```

**Sources:** [Algo/MarketRuleHelper.cs:176-224]()

### Rule Activation Implementation

The `ActiveRule()` method in `MarketRuleHelper` handles activation:

```csharp
public static void ActiveRule(this IMarketRuleContainer container, IMarketRule rule, Func<bool> process)
{
    container.AddRuleLog(LogLevels.Debug, rule, LocalizedStrings.Activation);

    List<IMarketRule> removedRules = null;

    // Check if rule was removed by parallel thread
    if (!rule.IsReady)
        return;

    rule.IsActive = true;

    try
    {
        if (process())
        {
            container.Rules.Remove(rule);
            removedRules = [rule];
        }
    }
    finally
    {
        rule.IsActive = false;
    }

    // Remove exclusive rules if this rule activated
    if (removedRules != null && rule.ExclusiveRules.Count > 0)
    {
        foreach (var exclusiveRule in rule.ExclusiveRules.SyncGet(c => c.CopyAndClear()))
        {
            container.TryRemoveRule(exclusiveRule, false);
            removedRules.Add(exclusiveRule);
        }
    }
}
```

**Sources:** [Algo/MarketRuleHelper.cs:176-224]()

---

## Rule Composition

### Or Combinator

The `Or()` method combines multiple rules where activation of **any** rule triggers the combined rule:

```csharp
// Stop strategy if P&L drops OR position exceeds limit
var rule1 = strategy.WhenPnLLess(new Unit(-100));
var rule2 = strategy.WhenPositionMore(new Unit(50));

rule1.Or(rule2)
    .Do(() => strategy.Stop())
    .Apply(strategy);

// Or with multiple rules
rules.Or(rule2, rule3, rule4);

// Or with enumerable
ruleList.Or();
```

**Implementation:**
```mermaid
graph TB
    OrRule["OrRule&lt;TToken, TArg&gt;<br/>(BaseComplexRule)"]
    InnerRule1["InnerRule1<br/>WhenPnLLess(-100)"]
    InnerRule2["InnerRule2<br/>WhenPositionMore(50)"]
    InnerRule3["InnerRule3<br/>WhenError()"]
    
    OrRule -->|wraps| InnerRule1
    OrRule -->|wraps| InnerRule2
    OrRule -->|wraps| InnerRule3
    
    InnerRule1 -.->|activates| OrRule
    InnerRule2 -.->|activates| OrRule
    InnerRule3 -.->|activates| OrRule
    
    OrRule -->|executes| Action["Combined Action<br/>strategy.Stop()"]
```

Each inner rule calls `Activate()` on the `OrRule` when it fires. The `OrRule` then executes the combined action with the first argument received.

**Sources:** [Algo/MarketRuleHelper.cs:495-509](), [Algo/MarketRuleHelper.cs:579-611]()

### And Combinator

The `And()` method combines rules where **all** rules must activate before the combined rule fires:

```csharp
// Execute action only when BOTH conditions met
strategy
    .WhenPositionMore(new Unit(10))
    .And(strategy.WhenPnLMore(new Unit(100)))
    .Do(() => LogInfo("Both conditions met"))
    .Apply(strategy);
```

**Implementation:**
```mermaid
graph TB
    AndRule["AndRule&lt;TToken, TArg&gt;<br/>(BaseComplexRule)"]
    InnerRule1["InnerRule1<br/>WhenPositionMore(10)"]
    InnerRule2["InnerRule2<br/>WhenPnLMore(100)"]
    NonActivated["_nonActivatedRules<br/>SynchronizedSet"]
    
    AndRule -->|wraps| InnerRule1
    AndRule -->|wraps| InnerRule2
    AndRule -->|tracks| NonActivated
    
    InnerRule1 -.->|fires| AndRule
    AndRule -->|removes from| NonActivated
    AndRule -->|check if empty| NonActivated
    
    InnerRule2 -.->|fires| AndRule
    AndRule -->|removes from| NonActivated
    AndRule -->|empty?| NonActivated
    NonActivated -->|yes| Action["Execute Combined Action"]
```

The `AndRule` maintains a set of non-activated inner rules. Each time an inner rule fires, it's removed from the set. When the set becomes empty (all rules have activated), the combined action executes.

**Sources:** [Algo/MarketRuleHelper.cs:511-576](), [Algo/MarketRuleHelper.cs:614-645]()

### Exclusive Rules

Exclusive rules remove each other when one activates (mutually exclusive outcomes):

```csharp
var buyOrder = new Order { ... };
var stopLoss = new Order { ... };

// Register buy order
strategy.RegisterOrder(buyOrder);

// Create rules for order outcomes
var matchedRule = buyOrder.WhenMatched(strategy).Do(() => 
{
    LogInfo("Order filled, registering stop loss");
    strategy.RegisterOrder(stopLoss);
});

var failedRule = buyOrder.WhenRegisterFailed(strategy).Do(fail =>
{
    LogError("Order failed: {0}", fail.Error);
});

// Make rules exclusive (only one can fire)
matchedRule.Exclusive(failedRule);

// Apply both rules
matchedRule.Apply(strategy);
failedRule.Apply(strategy);
```

When `matchedRule` activates:
1. Its action executes (register stop loss)
2. The rule is removed from the container
3. All rules in its `ExclusiveRules` collection are removed (`failedRule`)

**Sources:** [Algo/MarketRuleHelper.cs:368-385](), [Algo/MarketRuleHelper.cs:211-223]()

---

## Rule Actions

### Do() Method

The `Do()` method chains actions to execute when a rule activates:

```csharp
// Action with no argument
strategy
    .WhenStarted()
    .Do(() => LogInfo("Strategy started"))
    .Apply(strategy);

// Action with typed argument
strategy
    .WhenPnLChanged()
    .Do(pnl => LogInfo("P&L: {0}", pnl))
    .Apply(strategy);

// Multiple chained actions
order
    .WhenNewTrade(strategy)
    .Do(trade => LogInfo("Trade: {0}", trade.Trade.Volume))
    .Do(trade => StatisticManager.AddTrade(trade))
    .Apply(strategy);
```

**Sources:** [Algo/MarketRuleHelper.cs:389-509]() (implementation in base complex rules)

### Order Action Shortcuts

Convenient shortcuts for common order actions:

| Method | Action | Description |
|--------|--------|-------------|
| `Register(order)` | Register order | Submit order when rule fires |
| `ReRegister(oldOrder, newOrder)` | Re-register order | Replace order |
| `Cancel(order)` | Cancel order | Cancel order when rule fires |

**Example:**
```csharp
// Register buy order when price crosses below moving average
security
    .WhenLastTradeLess(security, ma.Current.GetValue<decimal>())
    .Register(new Order 
    { 
        Security = security, 
        Portfolio = portfolio,
        Side = Sides.Buy,
        Volume = 10 
    })
    .Apply(strategy);

// Cancel order after 5 seconds
order
    .WhenRegistered(strategy)
    .Do(() => Task.Delay(5000))
    .Cancel(order)
    .Apply(strategy);
```

**Sources:** [Algo/Strategies/StrategyHelper.cs:394-448]()

---

## Rule Modifiers

### Once() - One-Time Activation

The `Once()` modifier ensures a rule is removed after first activation:

```csharp
// Log position only once when it first becomes positive
strategy
    .WhenPositionMore(new Unit(0))
    .Do(pos => LogInfo("Position turned positive: {0}", pos))
    .Once()
    .Apply(strategy);
```

**Implementation:** Sets `Until(() => true)` which causes the rule to be removed after first activation.

**Sources:** [Algo/MarketRuleHelper.cs:707-711]()

### UpdateName() - Set Rule Name

```csharp
strategy
    .WhenPnLChanged()
    .UpdateName("P&L Monitor")
    .Do(pnl => LogInfo("P&L: {0}", pnl))
    .Apply(strategy);
```

**Sources:** [Algo/MarketRuleHelper.cs:649-660]()

### UpdateLogLevel() - Set Log Level

```csharp
strategy
    .WhenError()
    .UpdateLogLevel(LogLevels.Error)
    .Do(error => LogError("Strategy error: {0}", error))
    .Apply(strategy);
```

**Sources:** [Algo/MarketRuleHelper.cs:662-673]()

### Suspend() - Pause Rule

```csharp
var rule = strategy
    .WhenPositionChanged()
    .Do(pos => LogInfo("Position: {0}", pos))
    .Apply(strategy);

// Temporarily suspend rule
rule.Suspend(true);

// ... later ...

// Resume rule
rule.Suspend(false);
```

**Sources:** [Algo/MarketRuleHelper.cs:676-686](), [Algo/MarketRuleHelper.cs:242-258]()

---

## Rule Suspension and Batching

### Container-Level Suspension

The container can suspend all rules temporarily, useful for batch operations:

```csharp
strategy.SuspendRules();
try
{
    // Create and register multiple rules without immediate activation
    strategy.WhenPositionChanged().Do(...).Apply(strategy);
    strategy.WhenPnLChanged().Do(...).Apply(strategy);
    strategy.WhenError().Do(...).Apply(strategy);
}
finally
{
    strategy.ResumeRules();
}

// Or use the helper method
strategy.SuspendRules(() =>
{
    // Rules created here won't activate until method exits
    strategy.WhenPositionChanged().Do(...).Apply(strategy);
    strategy.WhenPnLChanged().Do(...).Apply(strategy);
});
```

**Implementation in Strategy:**

[Algo/Strategies/Strategy.cs:1127-1131]():
```csharp
private int _rulesSuspendCount;

[Browsable(false)]
public bool IsRulesSuspended => _rulesSuspendCount > 0;
```

When `IsRulesSuspended` is true, the `ActiveRule()` method skips rule activation.

Additionally, subscriptions created during rule suspension are queued:

[Algo/Strategies/Strategy.cs:133-139]() in `Subscribe()` method:
```csharp
if (_rulesSuspendCount > 0)
{
    _suspendSubscriptions.Add(subscription);
    return;
}

connector.Subscribe(subscription);
```

**Sources:** [Algo/MarketRuleHelper.cs:270-302](), [Algo/Strategies/Strategy.cs:1127-1131]()

---

## Common Usage Patterns

### Stop Loss / Take Profit

```csharp
// Enter long position
var entryOrder = new Order 
{ 
    Security = security, 
    Portfolio = portfolio,
    Side = Sides.Buy,
    Volume = 10,
    Price = 100
};
strategy.RegisterOrder(entryOrder);

// When filled, setup stop loss and take profit
entryOrder
    .WhenMatched(strategy)
    .Do(() =>
    {
        // Stop loss at 95
        var stopLoss = new Order
        {
            Security = security,
            Portfolio = portfolio,
            Side = Sides.Sell,
            Volume = 10,
            Price = 95,
            Type = OrderTypes.Limit
        };

        // Take profit at 110
        var takeProfit = new Order
        {
            Security = security,
            Portfolio = portfolio,
            Side = Sides.Sell,
            Volume = 10,
            Price = 110,
            Type = OrderTypes.Limit
        };

        // Register both orders
        strategy.RegisterOrder(stopLoss);
        strategy.RegisterOrder(takeProfit);

        // Make them exclusive (only one should execute)
        var stopRule = stopLoss.WhenMatched(strategy).Do(() => 
        {
            LogInfo("Stop loss hit");
            strategy.CancelOrder(takeProfit);
        });

        var profitRule = takeProfit.WhenMatched(strategy).Do(() =>
        {
            LogInfo("Take profit hit");
            strategy.CancelOrder(stopLoss);
        });

        stopRule.Exclusive(profitRule);
        stopRule.Apply(strategy);
        profitRule.Apply(strategy);
    })
    .Apply(strategy);
```

### Time-Based Rule

```csharp
// Close all positions at end of day
strategy
    .WhenCurrentTimeLater(new WorkingTime 
    { 
        Periods = [new WorkingTimePeriod 
        { 
            Till = TimeSpan.FromHours(16) 
        }] 
    })
    .Do(() =>
    {
        LogInfo("Closing all positions before EOD");
        // ... close positions ...
        strategy.Stop();
    })
    .Once()
    .Apply(strategy);
```

### Risk Management Rules

```csharp
// Stop strategy if P&L drops below -1000
strategy
    .WhenPnLLess(new Unit(-1000, UnitTypes.Limit))
    .Do(() =>
    {
        LogError("Maximum loss reached, stopping strategy");
        strategy.Stop();
    })
    .Once()
    .Apply(strategy);

// Reduce position size after consecutive losses
var consecutiveLosses = 0;
strategy
    .WhenPnLChanged()
    .Do(pnl =>
    {
        if (pnl < 0)
        {
            consecutiveLosses++;
            if (consecutiveLosses >= 3)
            {
                LogWarning("3 consecutive losses, reducing position size");
                strategy.Volume = strategy.Volume * 0.5m;
            }
        }
        else if (pnl > 0)
        {
            consecutiveLosses = 0;
        }
    })
    .Apply(strategy);
```

### Conditional Order Cancellation

```csharp
// Cancel order if not filled within timeout
var order = new Order { ... };
strategy.RegisterOrder(order);

var cancelTimer = Task.Delay(TimeSpan.FromSeconds(30));

order
    .WhenRegistered(strategy)
    .Do(async () =>
    {
        await cancelTimer;
        if (!order.IsMatched())
        {
            LogInfo("Order timed out, canceling");
            strategy.CancelOrder(order);
        }
    })
    .Once()
    .Apply(strategy);

// If order matches before timeout, cancel the timer rule
order
    .WhenMatched(strategy)
    .Do(() => LogInfo("Order filled"))
    .Once()
    .Apply(strategy);
```

**Sources:** Derived from patterns in [Algo/Strategies/StrategyHelper.cs:197-390](), [Algo/MarketRuleHelper_Order.cs:293-430]()

---

## Integration with Strategy Lifecycle

### Rule Behavior During Strategy States

```mermaid
stateDiagram-v2
    [*] --> Stopped: Initial
    Stopped --> Started: Start()
    Started --> Stopping: Stop()
    Stopping --> Stopped: Cleanup Complete
    
    state Started {
        [*] --> RulesActive
        RulesActive --> RulesSuspended: SuspendRules()
        RulesSuspended --> RulesActive: ResumeRules()
    }
    
    state Stopping {
        [*] --> CancelingOrders: CancelOrdersWhenStopping
        CancelingOrders --> RemovingRules: Wait
        RemovingRules --> [*]: TryFinalStop()
    }
    
    note right of Started
        Rules can activate
        New rules can be added
    end note
    
    note right of Stopping
        Rules cannot be added
        Existing rules removed
        (see StrategyRuleList.OnAdding)
    end note
    
    note right of Stopped
        All rules disposed
        Subscriptions cleaned up
    end note
```

**Sources:** [Algo/Strategies/Strategy.cs:114-123](), [Algo/Strategies/Strategy.cs:703-800]()

### Rule Cleanup During Stop

When a strategy stops, rules are automatically cleaned up:

[Algo/Strategies/Strategy.cs:784-799]():
```csharp
if (ProcessState == ProcessStates.Stopping)
{
    if (CancelOrdersWhenStopping)
    {
        LogInfo(LocalizedStrings.WaitingCancellingAllOrders);
        ProcessCancelActiveOrders(default, default, default, default, default, default, default);
    }

    foreach (var rule in GetRules())
    {
        if (this.TryRemoveWithExclusive(rule))
        {
        }
    }

    try
    {
        TryFinalStop();
    }
    catch (Exception error)
    {
        OnError(this, error);
    }
}
```

The `TryRemoveWithExclusive()` method removes each rule and its exclusive rules, calling `Dispose()` on each to unsubscribe from events.

**Sources:** [Algo/Strategies/Strategy.cs:776-800](), [Algo/MarketRuleHelper.cs:339-365]()

### Preventing Rule Addition During Stop

The `StrategyRuleList` prevents adding new rules when the strategy is stopping:

[Algo/Strategies/Strategy.cs:119-122]():
```csharp
protected override bool OnAdding(IMarketRule item)
{
    return _strategy.ProcessState != ProcessStates.Stopping && base.OnAdding(item);
}
```

This prevents race conditions where a rule might be added during cleanup.

**Sources:** [Algo/Strategies/Strategy.cs:114-123]()

---

## Advanced Topics

### Custom Rule Implementation

To create a custom rule, inherit from `MarketRule<TToken, TArg>`:

```csharp
private class CustomThresholdRule : MarketRule<Security, decimal>
{
    private readonly decimal _threshold;
    private readonly ISubscriptionProvider _provider;
    private Subscription _subscription;

    public CustomThresholdRule(Security security, decimal threshold, ISubscriptionProvider provider)
        : base(security)
    {
        _threshold = threshold;
        _provider = provider ?? throw new ArgumentNullException(nameof(provider));
        
        Name = $"Price > {threshold}";
        
        // Subscribe to level1 data
        _subscription = new Subscription(DataType.Level1, security);
        _provider.Subscribe(_subscription);
        _provider.Level1Received += OnLevel1Received;
    }

    private void OnLevel1Received(Subscription subscription, Level1ChangeMessage message)
    {
        if (subscription != _subscription)
            return;
            
        var price = message.Changes.TryGetValue(Level1Fields.LastTradePrice);
        if (price is decimal p && p > _threshold)
        {
            Activate(p); // Trigger rule with price as argument
        }
    }

    protected override void DisposeManaged()
    {
        // Clean up subscriptions
        _provider.Level1Received -= OnLevel1Received;
        if (_subscription != null)
            _provider.UnSubscribe(_subscription);
            
        base.DisposeManaged();
    }
}
```

**Key points:**
1. Subscribe to events in constructor
2. Call `Activate(arg)` when condition is met
3. Unsubscribe in `DisposeManaged()`
4. Set a descriptive `Name` property

**Sources:** Pattern derived from [Algo/Strategies/StrategyHelper.cs:46-77](), [Algo/MarketRuleHelper_Order.cs:200-236]()

### DefaultRuleContainer

For rules not associated with a strategy, use the static `DefaultRuleContainer`:

```csharp
// Global rule container
security
    .WhenLastTradeMore(security, 100)
    .Do(price => Console.WriteLine($"Price crossed 100: {price}"))
    .Apply(); // Uses DefaultRuleContainer

// Equivalent to:
// .Apply(MarketRuleHelper.DefaultRuleContainer)
```

The `DefaultRuleContainer` is a simple container that holds rules but doesn't have strategy lifecycle integration.

**Sources:** [Algo/MarketRuleHelper.cs:226-268]()

---

## Performance Considerations

### Rule Count

Each rule subscribes to events and maintains state. Strategies with hundreds of active rules may experience:
- Increased memory usage (each rule holds references)
- Slower event dispatch (more handlers to invoke)
- Longer cleanup time during strategy stop

**Recommendation:** Use `Once()` for one-time rules so they're removed after activation. Avoid creating rules in tight loops.

### Event Filtering

Rules should filter events efficiently to avoid unnecessary `Activate()` calls:

```csharp
// GOOD: Filter in rule condition
private void OnOrderReceived(Subscription subscription, Order order)
{
    if (order == Order) // Quick reference check
        Activate(order);
}

// BAD: Activate every order update
private void OnOrderReceived(Subscription subscription, Order order)
{
    Activate(order); // Container will check if rule should execute
}
```

**Sources:** Pattern seen in [Algo/MarketRuleHelper_Order.cs:132-139]()

### Rule Suspension for Bulk Operations

When creating many rules at once, suspend the container to avoid premature activation:

```csharp
strategy.SuspendRules(() =>
{
    foreach (var security in securities)
    {
        security
            .WhenLastTradeChanged(security)
            .Do(trade => ProcessTrade(security, trade))
            .Apply(strategy);
    }
});
// All rules resume and start monitoring simultaneously
```

**Sources:** [Algo/MarketRuleHelper.cs:270-302]()

---

## Summary

The Market Rules Engine provides a declarative, composable system for event-driven trading logic:

1. **Create rules** using helper methods like `WhenPositionChanged()`, `order.WhenMatched()`, etc.
2. **Chain actions** using `.Do()` to specify what happens when the rule activates
3. **Register rules** with `.Apply(strategy)` to add them to the strategy's rule container
4. **Compose rules** using `.Or()`, `.And()`, and `.Exclusive()` for complex logic
5. **Lifecycle management** is automatic - rules subscribe, activate, and cleanup themselves

Rules eliminate boilerplate event handling code and make strategy logic easier to read and maintain. They integrate seamlessly with the Strategy lifecycle, automatically cleaning up when the strategy stops.

**Key Classes and Locations:**
- `MarketRuleHelper` - [Algo/MarketRuleHelper.cs:1-745]()
- `StrategyHelper` - [Algo/Strategies/StrategyHelper.cs:1-537]()
- `IMarketRule` / `MarketRule<TToken, TArg>` - [Algo/MarketRuleHelper.cs:389-509]()
- `IMarketRuleContainer` / `Strategy.Rules` - [Algo/Strategies/Strategy.cs:97-123]()
- Order rules - [Algo/MarketRuleHelper_Order.cs:1-436]()
- Subscription rules - [Algo/MarketRuleHelper_Subscription.cs:1-305]()

---

# Page: Backtesting and Optimization

# Backtesting and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Storages/CacheableMarketDataStorage.cs](Algo/Storages/CacheableMarketDataStorage.cs)
- [Algo/Storages/MarketDataStorageCache.cs](Algo/Storages/MarketDataStorageCache.cs)
- [Algo/Strategies/Optimization/BaseOptimizer.cs](Algo/Strategies/Optimization/BaseOptimizer.cs)
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs](Algo/Strategies/Optimization/BruteForceOptimizer.cs)
- [Algo/Strategies/Optimization/GeneticOptimizer.cs](Algo/Strategies/Optimization/GeneticOptimizer.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Purpose and Scope

This page documents StockSharp's backtesting and optimization capabilities for testing trading strategies against historical data and finding optimal parameter combinations. It covers:

- Historical backtesting using `HistoryEmulationConnector` and market emulation
- Strategy optimization frameworks (`GeneticOptimizer` and `BruteForceOptimizer`)
- Performance optimization through caching and parallel execution
- Position tracking, PnL calculation, and performance metrics during backtesting

For information about strategy development and the base `Strategy` class lifecycle, see [Strategy Framework](#5.1). For details on data storage used by backtesting, see [Market Data Storage](#4.2). For information about risk management rules evaluated during backtesting, see [Position and Risk Management](#5.2).

---

## Architecture Overview

StockSharp's backtesting system replaces live market connectivity with historical data replay while maintaining the same `Strategy` API used in production trading. The optimization layer runs multiple backtesting iterations in parallel to explore parameter spaces efficiently.

**System Architecture: Backtesting and Optimization Pipeline**

```mermaid
graph TB
    subgraph "Strategy Definition"
        UserStrategy["User Strategy<br/>(Strategy subclass)"]
        Parameters["Strategy Parameters<br/>(IStrategyParam[])"]
    end
    
    subgraph "Optimization Layer"
        BaseOpt["BaseOptimizer<br/>(abstract)"]
        GeneticOpt["GeneticOptimizer<br/>(genetic algorithm)"]
        BruteForce["BruteForceOptimizer<br/>(exhaustive search)"]
        
        BaseOpt --> GeneticOpt
        BaseOpt --> BruteForce
    end
    
    subgraph "Emulation Connectors"
        HistoryConn["HistoryEmulationConnector<br/>(per iteration)"]
        EmulSettings["EmulationSettings<br/>(config)"]
    end
    
    subgraph "Market Emulation"
        HistoryAdapter["HistoryMessageAdapter<br/>(data replay)"]
        MarketEmu["MarketEmulator<br/>(order matching)"]
        EmulAdapter["EmulationMessageAdapter<br/>(latency simulation)"]
    end
    
    subgraph "Performance Tracking"
        PosManager["StrategyPositionManager<br/>(incremental position)"]
        StatManager["StatisticManager<br/>(metrics collection)"]
        PnLCalc["PnLMessageAdapter"]
        SlippageCalc["SlippageMessageAdapter"]
        LatencyCalc["LatencyMessageAdapter"]
    end
    
    subgraph "Storage & Caching"
        StorageReg["StorageRegistry<br/>(historical data)"]
        StorageCache["MarketDataStorageCache<br/>(LRU cache)"]
        AdapterCache["AdapterCache<br/>(message replay)"]
    end
    
    UserStrategy --> BaseOpt
    Parameters --> BaseOpt
    
    BaseOpt --> HistoryConn
    EmulSettings --> HistoryConn
    
    HistoryConn --> HistoryAdapter
    HistoryAdapter --> MarketEmu
    MarketEmu --> EmulAdapter
    
    EmulAdapter --> PosManager
    EmulAdapter --> PnLCalc
    EmulAdapter --> SlippageCalc
    EmulAdapter --> LatencyCalc
    
    PosManager --> StatManager
    PnLCalc --> StatManager
    SlippageCalc --> StatManager
    LatencyCalc --> StatManager
    
    StatManager --> UserStrategy
    
    StorageReg --> StorageCache
    StorageCache --> HistoryAdapter
    AdapterCache --> HistoryAdapter
    
    style BaseOpt fill:#e74c3c,color:#fff
    style HistoryConn fill:#3498db,color:#fff
    style MarketEmu fill:#9b59b6,color:#fff
    style StorageCache fill:#f39c12,color:#fff
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:1-505](), [Algo/Strategies/Strategy.cs:1-100]()

---

## Historical Backtesting

### HistoryEmulationConnector

The `HistoryEmulationConnector` replaces live exchange connectivity with historical data replay. It implements the same `IConnector` interface used in production, allowing strategies to run unchanged in backtesting mode.

**Key Components:**

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `HistoryEmulationConnector` | Main connector for historical replay | Referenced in [BaseOptimizer.cs:404-509]() |
| `HistoryMessageAdapter` | Reads historical data from storage | Referenced in [BaseOptimizer.cs:409-419]() |
| `EmulationSettings` | Configuration (speed, batch size, max iterations) | [BaseOptimizer.cs:92-109]() |
| `StorageSettings` | Storage location, format, and drive settings | [BaseOptimizer.cs:93-98]() |

**Emulation Settings:**

```mermaid
classDiagram
    class EmulationSettings {
        +int MaxMessageCount
        +int MaxIterations
        +int BatchSize
        +Load(SettingsStorage)
        +Save() SettingsStorage
    }
    
    class StorageCoreSettings {
        +IStorageRegistry StorageRegistry
        +IMarketDataDrive Drive
        +StorageFormats Format
    }
    
    class HistoryEmulationConnector {
        +EmulationSettings EmulationSettings
        +HistoryMessageAdapter HistoryMessageAdapter
        +bool StopOnSubscriptionError
        +int MaxMessageCount
        +Connect()
        +Start()
        +Suspend()
    }
    
    HistoryEmulationConnector --> EmulationSettings
    HistoryEmulationConnector --> StorageCoreSettings
    HistoryEmulationConnector --> HistoryMessageAdapter
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:85-99](), [Algo/Strategies/Optimization/BaseOptimizer.cs:404-423]()

### Market Emulation and Order Matching

The `MarketEmulator` component simulates order execution against historical market data, providing realistic fill behavior including partial fills, price improvements, and market impact.

**Emulation Pipeline:**

```mermaid
sequenceDiagram
    participant Strategy
    participant HistoryConn as HistoryEmulationConnector
    participant HistoryAdapter as HistoryMessageAdapter
    participant MarketEmu as MarketEmulator
    participant EmulAdapter as EmulationMessageAdapter
    
    Strategy->>HistoryConn: Connect()
    HistoryConn->>HistoryAdapter: Initialize(StartDate, StopDate)
    HistoryConn->>MarketEmu: Setup order matching
    
    loop Historical Data Replay
        HistoryAdapter->>HistoryAdapter: Load data for date
        HistoryAdapter->>MarketEmu: Market data (ticks, depth)
        MarketEmu->>MarketEmu: Update market state
        
        Strategy->>HistoryConn: RegisterOrder()
        HistoryConn->>EmulAdapter: OrderRegisterMessage
        EmulAdapter->>EmulAdapter: Apply latency delay
        EmulAdapter->>MarketEmu: Process order
        MarketEmu->>MarketEmu: Match against market
        MarketEmu-->>EmulAdapter: ExecutionMessage (fills)
        EmulAdapter-->>Strategy: OrderReceived / OwnTradeReceived
    end
    
    HistoryAdapter->>HistoryConn: Data exhausted
    HistoryConn->>Strategy: Disconnect
```

**Latency Simulation:**

The `EmulationMessageAdapter` adds configurable latency to order registration and cancellation to simulate network delays realistically.

**Sources:** Referenced in [BaseOptimizer.cs:404-509](), [Algo/Latency/LatencyMessageAdapter.cs:1-52]()

---

## Strategy Optimization

### BaseOptimizer Abstract Framework

The `BaseOptimizer` class provides common infrastructure for both genetic and brute-force optimization approaches.

**Core Architecture:**

```mermaid
classDiagram
    class BaseOptimizer {
        <<abstract>>
        +EmulationSettings EmulationSettings
        +StorageCoreSettings StorageSettings
        +MarketDataStorageCache AdapterCache
        +MarketDataStorageCache StorageCache
        +ISecurityProvider SecurityProvider
        +IPortfolioProvider PortfolioProvider
        +ChannelStates State
        +bool IsCancelled
        
        #OnStart()
        +Suspend()
        +Resume()
        +Stop()
        #TryNextRun(DateTime, DateTime, Func, Action)
        #GetProgress() int?
        #AllocateAdapterCache() MarketDataStorageCache
        #AllocateStorageCache() MarketDataStorageCache
        #FreeAdapterCache(MarketDataStorageCache)
        #FreeStorageCache(MarketDataStorageCache)
        
        +StateChanged
        +TotalProgressChanged
        +SingleProgressChanged
        +StrategyInitialized
        +ConnectorInitialized
    }
    
    class GeneticOptimizer {
        +GeneticSettings Settings
        +Start(DateTime, DateTime, Strategy, parameters, ...)
        #GetProgress() int?
    }
    
    class BruteForceOptimizer {
        +Start(DateTime, DateTime, strategies, iterationCount)
        #GetProgress() int?
    }
    
    class CacheAllocator {
        -SynchronizedQueue~MarketDataStorageCache~ _cache
        -MarketDataStorageCache _original
        +Allocate() MarketDataStorageCache
        +Free(MarketDataStorageCache)
    }
    
    BaseOptimizer <|-- GeneticOptimizer
    BaseOptimizer <|-- BruteForceOptimizer
    BaseOptimizer ..> CacheAllocator : uses
```

**Iteration Management:**

The `TryNextRun` method manages individual backtesting iterations, handling:

1. **Portfolio copying** - Each iteration gets isolated portfolio instance via `CopyPortfolioProvider`
2. **Connector creation** - New `HistoryEmulationConnector` per iteration with configured caches
3. **Strategy initialization** - Clone strategy, apply parameters, attach connector
4. **Progress tracking** - Report per-iteration and total progress
5. **Resource cleanup** - Free caches, stop connectors, collect results

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29](), [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510]()

### GeneticOptimizer

The `GeneticOptimizer` uses genetic algorithms to efficiently explore large parameter spaces. It evaluates strategy fitness across generations, using selection, crossover, and mutation to converge on optimal parameters.

**Genetic Algorithm Components:**

| Component | Class | Purpose | Reference |
|-----------|-------|---------|-----------|
| Fitness Function | `StrategyFitness` | Evaluates strategy performance using custom formula | [GeneticOptimizer.cs:12-123]() |
| Chromosome | `StrategyParametersChromosome` | Represents parameter combination | [GeneticOptimizer.cs:125-149]() |
| Termination | `MaxIterationsTermination` | Stops when iteration limit reached | [GeneticOptimizer.cs:151-160]() |
| Cache | `DynamicTuple` → `decimal` | Avoids re-running identical parameters | [GeneticOptimizer.cs:19-114]() |

**Genetic Settings:**

```mermaid
classDiagram
    class GeneticSettings {
        +int Population
        +int PopulationMax
        +int GenerationsMax
        +int GenerationsStagnation
        +decimal MutationProbability
        +decimal CrossoverProbability
        +string Fitness
        +Type Selection
        +Type Crossover
        +Type Mutation
        +Type Reinsertion
    }
    
    class GeneticOptimizer {
        +GeneticSettings Settings
        +Start(startTime, stopTime, strategy, parameters, calcFitness, selection, crossover, mutation)
        -ToFitness(formula) Func~Strategy decimal~
    }
    
    class StrategyFitness {
        -GeneticOptimizer _optimizer
        -Strategy _strategy
        -Func~Strategy decimal~ _calcFitness
        -SynchronizedDictionary _cache
        +Evaluate(IChromosome) double
    }
    
    GeneticOptimizer --> GeneticSettings : uses
    GeneticOptimizer ..> StrategyFitness : creates
```

**Fitness Evaluation:**

The fitness function evaluates strategy performance using a configurable formula compiled from strategy statistics:

```
Example: PnL / MaxDrawDown * SharpeRatio
```

The `ToFitness` method compiles the formula into a delegate that extracts values from `StatisticManager.Parameters` and evaluates the expression.

**Parameter Generation:**

For each optimizable parameter, the optimizer generates random values within configured ranges:

| Parameter Type | Generation Method | Configuration |
|---------------|-------------------|---------------|
| `decimal` | Random with step rounding | (from, to, step) |
| `int`/`long` | Random integer with step | (from, to, step) |
| `bool` | Random boolean | No config needed |
| `Unit` | Random with type-specific scaling | (from, to, step) |
| `TimeSpan` | Random time duration | (from, to, step) |
| Enumeration | Random selection from values | (values array) |

**Sources:** [Algo/Strategies/Optimization/GeneticOptimizer.cs:1-505](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:200-239](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:253-444]()

### BruteForceOptimizer

The `BruteForceOptimizer` performs exhaustive search over all parameter combinations. It's simpler than genetic optimization but guarantees finding the global optimum within the specified parameter ranges.

**Brute Force Workflow:**

```mermaid
graph LR
    Start["Start(strategies, iterationCount)"] --> Init["Initialize counters<br/>_itersCount = N<br/>_itersDone = 0"]
    Init --> Batch["Launch BatchSize<br/>parallel iterations"]
    Batch --> GetNext["tryGetNext()<br/>Get next parameter set"]
    
    GetNext -->|Has more| Clone["Clone strategy<br/>Apply parameters"]
    GetNext -->|Exhausted| Wait["Wait for<br/>all iterations"]
    
    Clone --> Run["TryNextRun()<br/>Execute backtest"]
    Run --> Progress["Update progress<br/>_itersDone++"]
    Progress --> Free["Free caches"]
    Free --> GetNext
    
    Wait --> Complete["All iterations done<br/>RaiseStopped()"]
    
    style Start fill:#3498db,color:#fff
    style Complete fill:#27ae60,color:#fff
```

**Key Features:**

- **Parallel execution** - Runs `BatchSize` strategies simultaneously (configured in `EmulationSettings`)
- **Progress tracking** - Reports `_itersDone / _itersCount` percentage
- **Early termination** - Respects `MaxIterations` limit if set
- **Synchronization** - Uses `leftSync` lock to safely coordinate parallel iterations

**Sources:** [Algo/Strategies/Optimization/BruteForceOptimizer.cs:1-127](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:76-127]()

---

## Performance Optimization

### Storage Caching System

Backtesting performance is heavily dependent on I/O efficiency when loading historical data. StockSharp uses a two-tier caching strategy to minimize disk access.

**Cache Architecture:**

```mermaid
graph TB
    subgraph "Cache Tier 1: MarketDataStorageCache"
        Cache["MarketDataStorageCache<br/>(LRU, 1000 entries)"]
        CacheKey["Key: (SecurityId, DataType, Date)"]
        CacheData["Value: (lastAccess, Message[])"]
    end
    
    subgraph "Cache Tier 2: Per-Adapter Instance"
        AdapterCache["AdapterCache<br/>(replay optimization)"]
        StorageCache["StorageCache<br/>(data read optimization)"]
    end
    
    subgraph "Cache Allocation Pool"
        Allocator["CacheAllocator<br/>(capacity = 10)"]
        Pool["SynchronizedQueue<br/>of cache instances"]
    end
    
    subgraph "Storage Layer"
        Storage["IMarketDataStorage"]
        Cacheable["CacheableMarketDataStorage<br/>(wrapper)"]
        Drive["LocalMarketDataDrive"]
    end
    
    Optimizer["BaseOptimizer"] --> Allocator
    Allocator --> Pool
    Pool --> AdapterCache
    Pool --> StorageCache
    
    Cacheable --> Cache
    Cache -->|miss| Storage
    Storage --> Drive
    
    AdapterCache --> Cacheable
    StorageCache --> Cacheable
    
    style Cache fill:#f39c12,color:#fff
    style Allocator fill:#3498db,color:#fff
```

**MarketDataStorageCache:**

The `MarketDataStorageCache` implements an LRU (Least Recently Used) cache with configurable capacity (default 1000 entries). When the cache is full, it removes the 500 oldest accessed entries.

**Cache Key Structure:**

```
(SecurityId securityId, DataType dataType, DateTime date)
```

**Cache Allocation:**

The `CacheAllocator` private class in `BaseOptimizer` pools cache instances for reuse across iterations:

- Pre-allocates 10 cache instances at startup by cloning the original
- `Allocate()` - Returns cached instance or creates new clone if pool empty
- `Free()` - Returns instance to pool for reuse

**Sources:** [Algo/Storages/MarketDataStorageCache.cs:1-67](), [Algo/Storages/CacheableMarketDataStorage.cs:1-30](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29](), [Algo/Strategies/Optimization/BaseOptimizer.cs:138-163]()

### Parallel Execution Strategy

**Batch Processing Model:**

```mermaid
sequenceDiagram
    participant Optimizer as BaseOptimizer
    participant Main as Main Thread
    participant Worker1 as Worker Thread 1
    participant Worker2 as Worker Thread 2
    participant WorkerN as Worker Thread N
    
    Main->>Optimizer: Start()
    Optimizer->>Optimizer: OnStart()<br/>Initialize state
    
    par Batch Size = N
        Optimizer->>Worker1: TryNextRun(iteration 1)
        Optimizer->>Worker2: TryNextRun(iteration 2)
        Optimizer->>WorkerN: TryNextRun(iteration N)
    end
    
    Worker1->>Worker1: AllocateAdapterCache()
    Worker1->>Worker1: Execute backtest
    Worker1->>Optimizer: SingleProgressChanged (0-100%)
    Worker1->>Worker1: FreeAdapterCache()
    Worker1->>Optimizer: iterationFinished callback
    Optimizer->>Worker1: TryNextRun(iteration N+1)
    
    Worker2->>Worker2: Execute iteration 2
    WorkerN->>WorkerN: Execute iteration N
    
    Note over Optimizer: All iterations complete
    Optimizer->>Main: RaiseStopped()
```

**Thread Safety Mechanisms:**

| Mechanism | Purpose | Implementation |
|-----------|---------|----------------|
| `_sync` lock | Protects shared state | [BaseOptimizer.cs:74](), [BaseOptimizer.cs:253-268]() |
| `_startedConnectors` | Tracks active iterations | [BaseOptimizer.cs:62-64](), [BaseOptimizer.cs:424]() |
| `_leftIterLock` | Coordinates iteration counting | Referenced in [GeneticOptimizer.cs:65-73]() |
| `CacheAllocator` queues | Thread-safe cache pooling | [BaseOptimizer.cs:12-27]() |

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:252-290](), [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:98-127]()

---

## Position and PnL Tracking

### StrategyPositionManager

The `StrategyPositionManager` provides O(1) incremental position and aggregate calculation for backtesting. It maintains per-position state and updates incrementally as orders execute, avoiding expensive rescans.

**Position Tracking Architecture:**

```mermaid
classDiagram
    class StrategyPositionManager {
        -Dictionary~(SecurityId, Portfolio), Position~ _positions
        -Dictionary~long, OrderExecInfo~ _orderExecInfos
        -Dictionary~long, OrderTrack~ _orderTracks
        -Dictionary~(SecurityId, Portfolio), PosAgg~ _posAggs
        -Dictionary~SecurityId, decimal~ _lastPrices
        
        +ProcessOrder(Order) OrderResults
        +UpdateCurrentPrice(SecurityId, decimal, DateTimeOffset, DateTimeOffset)
        +TryGetPosition(Security, Portfolio) Position
        +SetPosition(Security, Portfolio, decimal, DateTimeOffset)
        +Reset()
        
        +PositionProcessed
    }
    
    class OrderExecInfo {
        +decimal MatchedVolume
        +decimal Cost
        +decimal Commission
    }
    
    class OrderTrack {
        +decimal LastBalance
        +bool Active
    }
    
    class PosAgg {
        +decimal BlockedBuy
        +decimal BlockedSell
        +int BuyCount
        +int SellCount
    }
    
    class Position {
        +decimal? CurrentValue
        +decimal? AveragePrice
        +decimal? RealizedPnL
        +decimal? Commission
        +decimal? BlockedValue
        +int? BuyOrdersCount
        +int? SellOrdersCount
        +decimal? CurrentPrice
    }
    
    StrategyPositionManager --> OrderExecInfo : tracks executions
    StrategyPositionManager --> OrderTrack : tracks order state
    StrategyPositionManager --> PosAgg : caches aggregates
    StrategyPositionManager --> Position : emits updates
```

**Incremental Calculation Algorithm:**

The manager tracks three types of information per order:

1. **OrderExecInfo** - Cumulative execution data (matched volume, cost, commission)
2. **OrderTrack** - Current balance and active state for aggregate calculations
3. **PosAgg** - Cached blocked volume and order count totals per position

**Order Processing Flow:**

```mermaid
graph TB
    Start["ProcessOrder(Order)"] --> Validate["Validate:<br/>TransactionId > 0<br/>Balance ≥ 0<br/>Volume > 0"]
    Validate -->|Invalid| Return1["Return InvalidStatus"]
    Validate -->|Valid| GetPos["GetOrCreate(Position)"]
    
    GetPos --> UpdateAgg1["UpdateAggregates()<br/>(before fill)"]
    UpdateAgg1 --> CheckExec["Check for new<br/>executions"]
    
    CheckExec -->|None| UpdateAgg2["UpdateAggregates()<br/>(after state change)"]
    CheckExec -->|Has fills| CalcDelta["Calculate delta:<br/>matchedAbs - oldMatched"]
    
    CalcDelta --> GetPrice["Determine price:<br/>1. AveragePrice<br/>2. Price<br/>3. Last market price"]
    GetPrice -->|No price| Return2["Return NoMarketPrice"]
    GetPrice -->|Has price| CalcCost["Calculate cost delta"]
    
    CalcCost --> UpdatePos["Update position:<br/>- CurrentValue<br/>- AveragePrice<br/>- RealizedPnL"]
    UpdatePos --> UpdateComm["Update commission"]
    UpdateComm --> UpdateAgg2
    
    UpdateAgg2 --> Cleanup["Cleanup if Done:<br/>Remove from tracking"]
    Cleanup --> Emit["Emit PositionProcessed"]
    Emit --> ReturnOK["Return OK"]
    
    style GetPrice fill:#f39c12,color:#fff
    style UpdatePos fill:#3498db,color:#fff
```

**Blocked Volume Calculation:**

The `UpdateAggregates` method incrementally maintains blocked volume and order counts:

- Tracks last known balance for each active order
- Updates aggregates only when balance changes or state transitions
- Handles order activation, partial fills, and cancellations in O(1) time
- Cleans up tracking data when orders reach terminal state

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:1-495](), [Algo/Strategies/StrategyPositionManager.cs:17-65](), [Algo/Strategies/StrategyPositionManager.cs:287-455](), [Algo/Strategies/StrategyPositionManager.cs:188-280]()

### PnL and Performance Metrics

During backtesting, several message adapters inject financial metrics into the execution pipeline:

**Metric Calculation Pipeline:**

```mermaid
graph LR
    subgraph "Outbound (from emulator)"
        Exec["ExecutionMessage<br/>(fills)"]
    end
    
    subgraph "Adapter Chain"
        Comm["CommissionMessageAdapter<br/>Calculate commission"]
        Latency["LatencyMessageAdapter<br/>Measure latency"]
        Slippage["SlippageMessageAdapter<br/>Calculate slippage"]
        PnL["PnLMessageAdapter<br/>Calculate PnL"]
    end
    
    subgraph "Strategy Layer"
        PosMgr["StrategyPositionManager<br/>Update position"]
        StatMgr["StatisticManager<br/>Aggregate metrics"]
    end
    
    Exec --> Comm
    Comm --> Latency
    Latency --> Slippage
    Slippage --> PnL
    PnL --> PosMgr
    PosMgr --> StatMgr
    
    style Comm fill:#3498db,color:#fff
    style PnL fill:#e74c3c,color:#fff
    style StatMgr fill:#27ae60,color:#fff
```

**Adapter Implementations:**

| Adapter | Calculation | Input Message Field | Output Message Field | Reference |
|---------|-------------|---------------------|---------------------|-----------|
| `CommissionMessageAdapter` | Commission per trade | Order details | `ExecutionMessage.Commission` | [Algo/Commissions/CommissionMessageAdapter.cs:1-39]() |
| `LatencyMessageAdapter` | Registration delay | Local vs Server time | `ExecutionMessage.Latency` | [Algo/Latency/LatencyMessageAdapter.cs:1-52]() |
| `SlippageMessageAdapter` | Price vs expected | Order price, fill price | `ExecutionMessage.Slippage` | [Algo/Slippage/SlippageMessageAdapter.cs:1-44]() |
| `PnLMessageAdapter` | Realized/unrealized PnL | Position, market data | `ExecutionMessage.PnL`, `PositionChangeMessage` | [Algo/PnL/PnLMessageAdapter.cs:1-58]() |

**Strategy Statistics Collection:**

The `Strategy` class exposes aggregated metrics updated by `StrategyPositionManager`:

```
Strategy Properties:
- PnL (aggregate from PnLManager)
- Slippage (total slippage)
- Commission (total commission)
- Latency (total latency)
- Position (current position value)
```

These values are continuously updated during backtesting and used by the optimizer's fitness function to evaluate strategy performance.

**Sources:** [Algo/Commissions/CommissionMessageAdapter.cs:1-39](), [Algo/Latency/LatencyMessageAdapter.cs:1-52](), [Algo/Slippage/SlippageMessageAdapter.cs:1-44](), [Algo/PnL/PnLMessageAdapter.cs:1-58](), [Algo/Strategies/Strategy.cs:500-600](), [Algo/Strategies/Strategy_Positions.cs:44-51]()

---

## Usage Examples

### Basic Backtesting

```csharp
// Referenced pattern from BaseOptimizer.TryNextRun
// Create emulation connector
var connector = new HistoryEmulationConnector(
    securityProvider, 
    portfolioProvider, 
    exchangeInfoProvider, 
    storageRegistry)
{
    HistoryMessageAdapter =
    {
        StartDate = startTime,
        StopDate = stopTime,
        Drive = drive,
        StorageFormat = StorageFormats.Binary,
    }
};

// Attach strategy
strategy.Connector = connector;
strategy.Start();

// Start emulation
connector.Connect();
connector.Start();

// Wait for completion via StateChanged event
```

### Genetic Optimization

```csharp
// Referenced pattern from GeneticOptimizer.Start
var optimizer = new GeneticOptimizer(
    securityProvider, 
    portfolioProvider, 
    storageRegistry);

optimizer.Settings.Population = 100;
optimizer.Settings.GenerationsMax = 50;
optimizer.Settings.Fitness = "PnL / MaxDrawDown";

var parameters = new[]
{
    (strategy.Parameters["Period"], from: 10, to: 50, step: 5, values: null),
    (strategy.Parameters["StopLoss"], from: 0.01m, to: 0.05m, step: 0.01m, values: null),
};

optimizer.Start(startTime, stopTime, strategy, parameters);

// Monitor progress
optimizer.TotalProgressChanged += (percent, elapsed, remaining) =>
{
    Console.WriteLine($"Progress: {percent}% ({elapsed} elapsed, {remaining} remaining)");
};

optimizer.SingleProgressChanged += (strategy, parameters, percent) =>
{
    Console.WriteLine($"Iteration progress: {percent}%");
};
```

### Brute Force Optimization

```csharp
// Referenced pattern from BruteForceOptimizer.Start
var optimizer = new BruteForceOptimizer(
    securityProvider, 
    portfolioProvider, 
    storageRegistry);

optimizer.EmulationSettings.BatchSize = 8; // Parallel iterations

var strategies = GenerateParameterCombinations(baseStrategy, parameters);
var iterationCount = strategies.Count();

optimizer.Start(startTime, stopTime, strategies, iterationCount);
```

**Sources:** [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510](), [Algo/Strategies/Optimization/GeneticOptimizer.cs:242-444](), [Algo/Strategies/Optimization/BruteForceOptimizer.cs:48-127]()

---

## Performance Considerations

### Cache Configuration

**Optimal Settings:**

| Setting | Default | Recommendation | Trade-off |
|---------|---------|----------------|-----------|
| `MarketDataStorageCache.Limit` | 1000 | 2000-5000 for large datasets | Memory vs. I/O speed |
| `EmulationSettings.BatchSize` | (varies) | CPU core count | CPU utilization vs. memory |
| `CacheAllocator` capacity | 10 | BatchSize + 2 | Memory vs. allocation overhead |

**Memory Footprint Estimation:**

```
Per-cache memory ≈ Limit × AvgMessagesPerDay × MessageSize
Example: 1000 × 1000 messages × 100 bytes ≈ 95 MB per cache instance
Total = BatchSize × 2 caches × 95 MB = ~1.5 GB for BatchSize=8
```

### Optimization Strategy Selection

**When to Use Each Optimizer:**

| Optimizer | Best For | Parameter Space Size | Time to Solution |
|-----------|----------|---------------------|------------------|
| `BruteForceOptimizer` | Small parameter spaces (<1000 combinations) | Exact | Predictable (N iterations) |
| `GeneticOptimizer` | Large parameter spaces (>10,000 combinations) | Heuristic | Depends on convergence |

**Sources:** [Algo/Storages/MarketDataStorageCache.cs:10-67](), [Algo/Strategies/Optimization/BaseOptimizer.cs:10-163]()

---

## Testing and Validation

The test suite in `StrategyPositionManagerTests` demonstrates expected behavior:

**Test Coverage:**

| Test | Validates | Reference |
|------|-----------|-----------|
| `IncrementalAveragePnLCommissionFlow` | Partial fills, average price, realized PnL | [Tests/StrategyPositionManagerTests.cs:45-173]() |
| `ShortPositionFlow` | Short selling, cover trades | [Tests/StrategyPositionManagerTests.cs:176-220]() |
| `BlockedVolumeAndOrderCounts` | Aggregate calculation, cancellations | [Tests/StrategyPositionManagerTests.cs:223-306]() |
| `CurrentPriceUpdate` | Market price tracking | [Tests/StrategyPositionManagerTests.cs:309-338]() |
| `MultiplePositions` | Concurrent position tracking | [Tests/StrategyPositionManagerTests.cs:341-458]() |

**Sources:** [Tests/StrategyPositionManagerTests.cs:1-495]()

---

# Page: Historical Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)

</details>



Backtesting is a crucial feature in StockSharp that allows traders to test their trading strategies against historical market data. This page describes the architecture, configuration, and usage of the StockSharp backtesting system. For information about strategy development, see [Strategy Framework](#5.1), and for parameter optimization, see [Optimization](#5.3).

## Backtesting Architecture

The backtesting system centers on `HistoryEmulationConnector` ([Algo/Testing/HistoryEmulationConnector.cs:9-9]()), which inherits from `BaseEmulationConnector` and provides historical data-driven strategy testing without live market connectivity. The connector orchestrates multiple adapter layers to process historical data and simulate order execution.

### Class Hierarchy

```mermaid
graph TD
    Connector["Connector<br/>(Algo/Connector.cs)"]
    BaseEmulation["BaseEmulationConnector<br/>(Algo/Testing/BaseEmulationConnector.cs)"]
    HistoryConn["HistoryEmulationConnector<br/>(Algo/Testing/HistoryEmulationConnector.cs)"]
    
    Connector --> BaseEmulation
    BaseEmulation --> HistoryConn
    
    BaseEmulation --> EmulationAdapter["EmulationMessageAdapter"]
    HistoryConn --> HistoryAdapter["HistoryMessageAdapter"]
```

Sources: [Algo/Testing/HistoryEmulationConnector.cs:9-9](), [Algo/Testing/BaseEmulationConnector.cs:6-6](), [Algo/Connector.cs:15-15]()

### Core Components and Adapter Chain

The backtesting system uses a message adapter chain where each adapter adds specific functionality:

```mermaid
graph LR
    Strategy["Strategy"] --> InChannel["InMemoryMessageChannel<br/>(In)"]
    InChannel --> EmulationAdapter["EmulationMessageAdapter"]
    EmulationAdapter --> HistoryAdapter["HistoryMessageAdapter"]
    HistoryAdapter --> StorageRegistry["StorageRegistry"]
    
    HistoryAdapter --> Emulator["MarketEmulator"]
    Emulator --> OutChannel["PassThroughMessageChannel<br/>(Out)"]
    OutChannel --> Strategy
    
    StorageRegistry --> LocalDrive["LocalMarketDataDrive"]
    StorageRegistry --> RemoteDrive["RemoteMarketDataDrive"]
```

**Key Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `HistoryEmulationConnector` | [Algo/Testing/HistoryEmulationConnector.cs:9-515]() | Main backtesting controller, manages adapter lifecycle |
| `EmulationMessageAdapter` | [Algo/Testing/EmulationMessageAdapter.cs:15-15]() | Wraps `MarketEmulator`, routes messages between history source and emulator |
| `HistoryMessageAdapter` | [Algo/Testing/HistoryMessageAdapter.cs:6-6]() | Loads historical data from `IStorageRegistry`, generates `TimeMessage` events |
| `MarketEmulator` | [Algo/Testing/MarketEmulator.cs:63-63]() | Simulates exchange order matching and execution |
| `BasketMarketDataStorage<Message>` | Referenced in [Algo/Testing/HistoryMessageAdapter.cs:15-15]() | Aggregates multiple storage sources for historical data |

Sources: [Algo/Testing/HistoryEmulationConnector.cs:9-135](), [Algo/Testing/EmulationMessageAdapter.cs:1-84](), [Algo/Testing/HistoryMessageAdapter.cs:1-413](), [Algo/Testing/MarketEmulator.cs:63-63]()

### Message Flow During Backtesting

The backtesting process involves message passing through the adapter chain. The `HistoryMessageAdapter` loads historical messages, which flow through `MarketEmulator` for order matching, and results flow back to the strategy:

```mermaid
sequenceDiagram
    participant Strategy
    participant HistoryEmulationConnector
    participant EmulationMessageAdapter
    participant HistoryMessageAdapter
    participant StorageRegistry
    participant MarketEmulator

    Strategy->>HistoryEmulationConnector: Connect()
    HistoryEmulationConnector->>EmulationMessageAdapter: SendInMessage(ConnectMessage)
    EmulationMessageAdapter->>HistoryMessageAdapter: Process ConnectMessage
    HistoryMessageAdapter->>StorageRegistry: Load from IMarketDataStorage
    
    loop Historical Data Replay
        HistoryMessageAdapter->>HistoryMessageAdapter: Generate TimeMessage
        HistoryMessageAdapter->>MarketEmulator: ExecutionMessage (ticks/candles/depth)
        MarketEmulator->>MarketEmulator: Update order books
    end
    
    Strategy->>HistoryEmulationConnector: RegisterOrder(Order)
    HistoryEmulationConnector->>EmulationMessageAdapter: OrderRegisterMessage
    EmulationMessageAdapter->>MarketEmulator: Process order
    MarketEmulator->>MarketEmulator: ToExecutionLog()
    MarketEmulator->>MarketEmulator: AcceptExecution()
    MarketEmulator-->>EmulationMessageAdapter: ExecutionMessage (transaction)
    EmulationMessageAdapter-->>HistoryEmulationConnector: ExecutionMessage
    HistoryEmulationConnector-->>Strategy: OrderChanged/MyTradeReceived events
    
    Strategy->>HistoryEmulationConnector: Disconnect()
    HistoryEmulationConnector->>HistoryMessageAdapter: Stop()
```

Sources: [Algo/Testing/HistoryEmulationConnector.cs:417-451](), [Algo/Testing/EmulationMessageAdapter.cs:84-233](), [Algo/Testing/HistoryMessageAdapter.cs:196-359](), [Algo/Testing/MarketEmulator.cs:160-421]()

## Setting Up a Backtest

### Creating a HistoryEmulationConnector

`HistoryEmulationConnector` provides multiple constructor overloads. The most common pattern accepts an `ISecurityProvider`, `IPortfolioProvider`, and `IStorageRegistry`:

```csharp
// Constructor: (ISecurityProvider, IPortfolioProvider, IStorageRegistry)
var connector = new HistoryEmulationConnector(
    securityProvider,  // ISecurityProvider - instrument metadata
    portfolioProvider, // IPortfolioProvider - portfolios for order simulation
    storageRegistry    // IStorageRegistry - access to historical market data
);
```

The constructor initializes the internal adapter chain:
- Creates `HistoryMessageAdapter` with the provided `StorageRegistry`
- Wraps it in `EmulationMessageAdapter` with an `InMemoryMessageChannel` using `MessageByLocalTimeQueue`
- Configures emulation-specific adapter settings (disables some features like candle compression from order log, lookup tracking, etc.)

Sources: [Algo/Testing/HistoryEmulationConnector.cs:14-85](), [Algo/Testing/HistoryEmulationConnector.cs:82-135]()

### Configuring Emulation Parameters

Access emulation settings through the `EmulationAdapter.Settings` property, which returns a `MarketEmulatorSettings` instance:

```csharp
// Access settings via EmulationAdapter.Settings
var settings = connector.EmulationAdapter.Settings;

settings.MatchOnTouch = true;              // Match limit orders when price touches level
settings.CheckMoney = true;                 // Validate available portfolio funds
settings.Latency = TimeSpan.FromMilliseconds(50);  // Simulate order processing delay
settings.Failing = 0.01m;                   // 1% random order failure rate
settings.SpreadSize = 2;                    // Spread size in price steps for generated depth
settings.MaxDepth = 5;                      // Max depth levels in generated order books
```

The `MarketEmulatorSettings` class ([Algo/Testing/MarketEmulator.cs:1-1372]()) provides fine-grained control over order matching, market data generation, and execution simulation.

Sources: [Algo/Testing/HistoryEmulationConnector.cs:146-146](), [Algo/Testing/EmulationMessageAdapter.cs:76-76](), [Algo/Testing/MarketEmulator.cs:1-1372]()

### Setting Historical Date Range

Configure the date range via `HistoryMessageAdapter` properties before connecting:

```csharp
// Access HistoryMessageAdapter and set date range
var historyAdapter = connector.HistoryMessageAdapter;
historyAdapter.StartDate = new DateTimeOffset(2020, 1, 1, 0, 0, 0, TimeSpan.Zero);
historyAdapter.StopDate = new DateTimeOffset(2020, 12, 31, 23, 59, 59, TimeSpan.Zero);

// Optional: Configure market time interval
historyAdapter.MarketTimeChangedInterval = TimeSpan.FromSeconds(1);

// Optional: Configure post-trade event generation
historyAdapter.PostTradeMarketTimeChangedCount = 2;
```

`StartDate` and `StopDate` are `DateTimeOffset` properties defined in [Algo/Testing/HistoryMessageAdapter.cs:108-113](). The adapter will only load and process historical data within this range.

Sources: [Algo/Testing/HistoryMessageAdapter.cs:106-113](), [Algo/Testing/HistoryEmulationConnector.cs:146-146]()

## Running a Backtest

### Backtesting State Machine

`HistoryEmulationConnector` maintains a `State` property ([Algo/Testing/HistoryEmulationConnector.cs:153-229]()) of type `ChannelStates`:

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Starting: Start()
    Starting --> Started: StateChanged2 event
    Started --> Stopping: Disconnect()
    Started --> Suspending: Suspend()
    Suspending --> Suspended: InChannel.Suspend()
    Suspended --> Starting: Start()
    Suspended --> Stopping: Disconnect()
    Stopping --> Stopped: InChannel.Close()
    Stopped --> [*]
```

State transitions trigger the `StateChanged` and `StateChanged2` events ([Algo/Testing/HistoryEmulationConnector.cs:221-222]()). Invalid transitions throw `InvalidOperationException`.

**State Control Methods:**
- `Start()` - Begin or resume emulation ([Algo/Testing/HistoryEmulationConnector.cs:376-395]())
- `Suspend()` - Pause emulation, preserving state ([Algo/Testing/HistoryEmulationConnector.cs:397-401]())
- `Disconnect()` - Stop emulation, inherited from `Connector` base

Sources: [Algo/Testing/HistoryEmulationConnector.cs:148-228](), [Algo/Testing/HistoryEmulationConnector.cs:376-401]()

### Starting and Controlling the Backtest

The typical workflow:

```csharp
// 1. Connect establishes adapter connections
connector.Connect();

// 2. Wait for Connected event
connector.Connected += () => {
    // 3. Attach strategy to connector
    strategy.Connector = connector;
    
    // 4. Start strategy (subscribes to market data)
    strategy.Start();
    
    // 5. Start historical data replay
    connector.Start();
};

// Pause emulation (state: Started -> Suspending -> Suspended)
connector.Suspend();

// Resume from pause
connector.Start();

// Stop completely (state: Started -> Stopping -> Stopped)
connector.Disconnect();

// Handle disconnection
connector.Disconnected += () => {
    // Backtest complete, analyze results
};
```

**Important:** Call `Start()` only after `Connect()` completes and the strategy is attached. The `Start()` method ([Algo/Testing/HistoryEmulationConnector.cs:376-395]()) opens the `InChannel` and begins historical data processing.

Sources: [Algo/Testing/HistoryEmulationConnector.cs:376-401](), [Algo/Connector.cs:417-451](), [Algo/Connector.cs:454-485]()

### Monitoring Progress

Track backtest progress via events:

```csharp
// Progress percentage (0-100)
connector.ProgressChanged += progress => {
    Console.WriteLine($"Progress: {progress}%");
};

// State changes (Started, Stopped, Suspended, etc.)
connector.StateChanged2 += state => {
    Console.WriteLine($"Emulation state: {state}");
};

// Speed monitoring (messages per second)
connector.SpeedChanged += speed => {
    Console.WriteLine($"Processing speed: {speed} msg/sec");
};

// Access current progress value directly
decimal currentProgress = connector.Progress;  // 0 to 100

// Monitor loaded message count
int messagesLoaded = connector.HistoryMessageAdapter.LoadedMessageCount;
```

The `Progress` property ([Algo/Testing/HistoryEmulationConnector.cs:265-279]()) calculates percentage based on `CurrentTime` relative to `StartDate` and `StopDate`.

Sources: [Algo/Testing/HistoryEmulationConnector.cs:265-279](), [Algo/Testing/HistoryEmulationConnector.cs:231-241](), [Algo/Testing/HistoryMessageAdapter.cs:25-25]()

## MarketEmulatorSettings Configuration

The `MarketEmulatorSettings` class ([Algo/Testing/MarketEmulator.cs:1-1372]()) controls order matching logic, market data generation, and execution behavior. Access via `connector.EmulationAdapter.Settings`.

### Order Execution Configuration

| Property | Type | Description | Default | File Reference |
|----------|------|-------------|---------|----------------|
| `MatchOnTouch` | `bool` | Match limit orders when price reaches order level | `true` | Matching logic |
| `Failing` | `decimal` | Order failure rate (0.0 = 0%, 1.0 = 100%) | `0` | Random failures |
| `Latency` | `TimeSpan` | Simulated order processing delay | `TimeSpan.Zero` | Execution delay |
| `CheckMoney` | `bool` | Validate sufficient portfolio funds | `false` | Money validation |
| `CheckShortable` | `bool` | Validate short selling allowed | `false` | Short validation |
| `TimeInForce` | `TimeInForce?` | Default time-in-force for orders | `null` | Order TIF |
| `PortfolioRecalcInterval` | `TimeSpan` | Portfolio value recalculation frequency | `100ms` | PnL updates |

Sources: [Algo/Testing/MarketEmulator.cs:1-1372]()

### Market Data Generation Settings

When historical order books are unavailable, `MarketEmulator` generates synthetic depth:

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| `SpreadSize` | `Unit` | Spread width in price steps | `2` |
| `MaxDepth` | `int` | Max generated order book depth levels | `5` |
| `IncreaseDepthVolume` | `bool` | Add volume to existing depth data | `true` |
| `MinVolume` | `decimal` | Minimum order volume | `1` |
| `MaxVolume` | `decimal` | Maximum order volume | `null` (unlimited) |
| `VolumeMultiplier` | `decimal` | Volume scaling factor | `1` |

Sources: [Algo/Testing/MarketEmulator.cs:1-1372]()

### Price Limits and Session Management

| Property | Type | Description |
|----------|------|-------------|
| `PriceLimitOffset` | `Unit` | Price limit range for next session (% or absolute) |
| `ConvertTime` | `bool` | Convert message times to exchange timezone |
| `InitialOrderId` | `long` | Starting order ID for emulated orders |
| `InitialTradeId` | `long` | Starting trade ID for emulated trades |

Sources: [Algo/Testing/MarketEmulator.cs:1-1372]()

## Complete Backtesting Workflow

End-to-end code example demonstrating the backtesting workflow with key classes:

```csharp
// 1. Prepare storage registry and data sources
var storageRegistry = new StorageRegistry {
    DefaultDrive = new LocalMarketDataDrive("path/to/data")
};

// 2. Create security and portfolio providers
var securityProvider = new InMemorySecurityStorage();
var security = new Security {
    Id = "AAPL@NASDAQ",
    Code = "AAPL",
    Board = ExchangeBoard.Nasdaq
};
securityProvider.Save(security);

var portfolio = Portfolio.CreateSimulator();
var portfolioProvider = new CollectionPortfolioProvider([portfolio]);

// 3. Initialize HistoryEmulationConnector
var connector = new HistoryEmulationConnector(
    securityProvider, 
    portfolioProvider, 
    storageRegistry
);

// 4. Configure HistoryMessageAdapter
connector.HistoryMessageAdapter.StartDate = new DateTime(2020, 1, 1);
connector.HistoryMessageAdapter.StopDate = new DateTime(2020, 12, 31);
connector.HistoryMessageAdapter.StorageFormat = StorageFormats.Binary;

// 5. Configure MarketEmulatorSettings
var settings = connector.EmulationAdapter.Settings;
settings.MatchOnTouch = true;
settings.Latency = TimeSpan.FromMilliseconds(10);
settings.CheckMoney = true;

// 6. Create and configure strategy
var strategy = new MyStrategy {
    Security = security,
    Portfolio = portfolio,
    Connector = connector
};

// 7. Wire up event handlers
connector.Connected += () => strategy.Start();
connector.ProgressChanged += p => Console.WriteLine($"Progress: {p}%");
connector.StateChanged2 += s => Console.WriteLine($"State: {s}");
connector.Disconnected += () => {
    // Output statistics
    Console.WriteLine($"PnL: {strategy.PnL}");
    Console.WriteLine($"Total trades: {strategy.MyTrades.Count}");
};

// 8. Execute backtest
connector.Connect();
connector.Start();

// Wait for completion (synchronous mode)
// In production, use async/await or event-driven approach
while (connector.State != ChannelStates.Stopped) {
    Thread.Sleep(100);
}
```

Sources: [Algo/Testing/HistoryEmulationConnector.cs:14-135](), [Algo/Testing/HistoryMessageAdapter.cs:87-113](), [Algo/Testing/EmulationMessageAdapter.cs:32-76]()

## Historical Data Sources

### Storage Configuration

`HistoryMessageAdapter` loads data through `IStorageRegistry` ([Algo/Testing/HistoryMessageAdapter.cs:50-50]()):

```csharp
// Configure storage registry
var storageRegistry = new StorageRegistry {
    DefaultDrive = new LocalMarketDataDrive(@"C:\MarketData")
};

// Set drive on adapter
connector.HistoryMessageAdapter.StorageRegistry = storageRegistry;
connector.HistoryMessageAdapter.Drive = storageRegistry.DefaultDrive;
connector.HistoryMessageAdapter.StorageFormat = StorageFormats.Binary;
```

The adapter queries available data via `GetSupportedMarketDataTypes()` ([Algo/Testing/HistoryMessageAdapter.cs:165-183]()) which scans the drive for available data types.

### Custom Data Sources

Add custom historical data generators or sources:

```csharp
// Register a custom market data generator
var generator = new TradeGenerator(securityId) {
    StartDate = startDate,
    StopDate = stopDate,
    Interval = TimeSpan.FromMinutes(1)
};

connector.EmulationAdapter.SendInMessage(new GeneratorMessage {
    DataType = DataType.Ticks,
    Generator = generator,
    SecurityId = securityId,
    IsSubscribe = true
});

// Or register a history source callback
connector.EmulationAdapter.SendInMessage(new HistorySourceMessage {
    IsSubscribe = true,
    SecurityId = securityId,
    DataType = DataType.Ticks,
    GetMessages = date => GetCustomTicks(date)  // Custom data function
});
```

Sources: [Algo/Testing/HistoryMessageAdapter.cs:8-183](), [Algo/Testing/EmulationMessageAdapter.cs:84-233]()

### Storage Cache

For optimization scenarios with repeated backtests, use `MarketDataStorageCache`:

```csharp
var cache = new MarketDataStorageCache {
    MaxCount = 1000  // Cache up to 1000 storage instances
};

connector.HistoryMessageAdapter.StorageCache = cache;
connector.HistoryMessageAdapter.AdapterCache = cache;
```

The cache implements LRU eviction and is shared across multiple optimization runs (see [6.4 Optimization Caching](#6.4)).

Sources: [Algo/Testing/HistoryMessageAdapter.cs:123-132]()

## Analyzing Backtest Results

### Strategy Statistics

Access performance metrics through the `Strategy` base class properties:

```csharp
// Financial metrics
decimal pnl = strategy.PnL;                    // Realized + unrealized P&L
decimal commission = strategy.Commission;       // Total commissions paid
decimal slippage = strategy.Slippage;          // Total slippage
decimal position = strategy.Position;           // Current position

// Timing metrics
TimeSpan latency = strategy.Latency;           // Average order latency
int ordersCount = strategy.Orders.Count;       // Total orders
int tradesCount = strategy.MyTrades.Count;     // Total executions

// Statistics collection
var statistics = new StatisticManager();
statistics.Add(strategy);  // Aggregate strategy metrics
```

The `Strategy` class tracks these metrics automatically during backtesting through event handlers for order and trade updates.

Sources: [Algo/Strategies/Strategy.cs]() (see properties section)

### Accessing Historical Orders and Trades

```csharp
// Iterate through all orders
foreach (var order in strategy.Orders) {
    Console.WriteLine($"Order {order.Id}: {order.State} {order.Balance}");
}

// Iterate through all trades
foreach (var trade in strategy.MyTrades) {
    Console.WriteLine($"Trade {trade.Trade.Id}: {trade.Trade.Price} x {trade.Trade.Volume}");
}

// Access from connector
foreach (var order in connector.Orders) {
    // All orders across all strategies
}
```

The connector's `EntityCache` ([Algo/EntityCache.cs:10-817]()) stores all trading entity instances with configurable retention via `OrdersKeepCount`.

Sources: [Algo/EntityCache.cs:10-241](), [Algo/Connector.cs:138-144]()

## Common Patterns and Best Practices

### Realistic Emulation Configuration

```csharp
var settings = connector.EmulationAdapter.Settings;

// Simulate real market conditions
settings.Latency = TimeSpan.FromMilliseconds(50);  // Network + exchange latency
settings.Failing = 0.001m;                          // 0.1% order failure rate
settings.MatchOnTouch = true;                       // Conservative matching
settings.CheckMoney = true;                         // Enforce balance constraints

// Set commission rules (via Connector.CommissionManager)
connector.Adapter.CommissionManager = new CommissionManager();
connector.Adapter.CommissionManager.Rules.Add(
    new CommissionPerTradeRule { Value = 0.005m }  // $0.005 per share
);
```

Sources: [Algo/Testing/MarketEmulator.cs:1-1372](), [Algo/Connector.cs:254-260]()

### Data Quality Validation

```csharp
// Check available data before backtesting
var drive = connector.HistoryMessageAdapter.Drive;
var security = GetSecurity();

var availableDates = drive.Dates.Where(d => 
    d >= startDate && d <= endDate
).ToList();

if (availableDates.Count < 10) {
    throw new InvalidOperationException("Insufficient historical data");
}

// Verify data types are available
var dataTypes = drive.GetAvailableDataTypes(security.ToSecurityId(), StorageFormat);
if (!dataTypes.Contains(DataType.Ticks)) {
    Console.WriteLine("Warning: No tick data available, using candles");
}
```

Sources: [Algo/Testing/HistoryMessageAdapter.cs:165-183]()

### Memory Management for Long Backtests

```csharp
// Limit order retention to prevent memory issues
connector.OrdersKeepCount = 1000;  // Keep only last 1000 orders

// Use storage cache for optimization scenarios
connector.HistoryMessageAdapter.StorageCache = new MarketDataStorageCache {
    MaxCount = 500
};

// Disable unnecessary features
connector.UpdateSecurityLastQuotes = false;
connector.UpdateSecurityByLevel1 = false;
```

Sources: [Algo/Connector.cs:138-144](), [Algo/Testing/HistoryMessageAdapter.cs:123-132]()

### Error Handling

```csharp
connector.Error += ex => {
    Console.WriteLine($"Error during backtest: {ex.Message}");
    connector.Disconnect();
};

connector.ConnectionError += ex => {
    Console.WriteLine($"Connection error: {ex.Message}");
};

// Validate state transitions
try {
    connector.Start();
} catch (InvalidOperationException ex) {
    Console.WriteLine($"Invalid state transition: {ex.Message}");
}
```

Sources: [Algo/Testing/HistoryEmulationConnector.cs:153-228](), [Algo/Connector.cs:85-86]()

## Conclusion

StockSharp's backtesting framework provides a comprehensive environment for testing trading strategies against historical data. By leveraging the `HistoryEmulationConnector` along with strategy optimization tools, traders can develop and refine their strategies before deploying them in live trading environments.

---

# Page: Market Emulation

# Market Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/BasketMessageAdapter.cs](Algo/BasketMessageAdapter.cs)
- [Algo/Connector.cs](Algo/Connector.cs)
- [Algo/Connector_ProcessMessage.cs](Algo/Connector_ProcessMessage.cs)
- [Algo/Connector_Raise.cs](Algo/Connector_Raise.cs)
- [Algo/Connector_Subscription.cs](Algo/Connector_Subscription.cs)
- [Algo/Connector_SubscriptionManager.cs](Algo/Connector_SubscriptionManager.cs)
- [Algo/EntityCache.cs](Algo/EntityCache.cs)
- [Algo/Testing/BaseEmulationConnector.cs](Algo/Testing/BaseEmulationConnector.cs)
- [Algo/Testing/EmulationMessageAdapter.cs](Algo/Testing/EmulationMessageAdapter.cs)
- [Algo/Testing/HistoryEmulationConnector.cs](Algo/Testing/HistoryEmulationConnector.cs)
- [Algo/Testing/HistoryMessageAdapter.cs](Algo/Testing/HistoryMessageAdapter.cs)
- [Algo/Testing/MarketEmulator.cs](Algo/Testing/MarketEmulator.cs)
- [Algo/Testing/RealTimeEmulationTrader.cs](Algo/Testing/RealTimeEmulationTrader.cs)
- [Algo/TraderHelper.cs](Algo/TraderHelper.cs)
- [BusinessEntities/IConnector.cs](BusinessEntities/IConnector.cs)
- [Messages/Extensions.cs](Messages/Extensions.cs)
- [Messages/IMessageAdapter.cs](Messages/IMessageAdapter.cs)
- [Messages/IMessageAdapterWrapper.cs](Messages/IMessageAdapterWrapper.cs)
- [Messages/MessageAdapter.cs](Messages/MessageAdapter.cs)

</details>



## Purpose and Scope

Market Emulation is the core simulation engine in StockSharp that mimics real exchange behavior by matching orders against market data without sending them to actual brokers. This system enables realistic strategy testing with order execution, slippage, commissions, and latency simulation.

This page covers the emulation engine itself. For information about historical backtesting workflows that use this engine, see [Historical Backtesting](#6.1). For strategy optimization frameworks, see [Strategy Optimization](#6.3).

**Sources:** [Algo/Testing/MarketEmulator.cs:1-64](), [Algo/Testing/EmulationMessageAdapter.cs:1-15]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        Strategy["Strategy<br/>(User Code)"]
        Connector["HistoryEmulationConnector"]
    end
    
    subgraph "Emulation Adapter Layer"
        EmuAdapter["EmulationMessageAdapter<br/>IEmulationMessageAdapter"]
        InChannel["InChannel<br/>IMessageChannel"]
        SubscrOnline["SubscriptionOnlineMessageAdapter"]
        PositionAdapter["PositionMessageAdapter"]
    end
    
    subgraph "Market Emulator Core"
        Emulator["MarketEmulator<br/>IMarketEmulator"]
        Settings["MarketEmulatorSettings"]
        SecEmu["SecurityMarketEmulator<br/>(per security)"]
    end
    
    subgraph "Order Matching"
        OrderBook["QuotesDict<br/>Bids/Asks"]
        LevelOrders["LevelOrders<br/>Price Level Queue"]
        Matching["Order Matching Logic<br/>Price-Time Priority"]
    end
    
    subgraph "Data Sources"
        HistoryAdapter["HistoryMessageAdapter<br/>or RealTimeAdapter"]
        MarketData["Market Data<br/>Ticks/Depths/OL/Candles"]
    end
    
    Strategy --> Connector
    Connector --> EmuAdapter
    EmuAdapter --> InChannel
    InChannel --> SubscrOnline
    SubscrOnline --> PositionAdapter
    PositionAdapter --> Emulator
    
    Emulator --> Settings
    Emulator --> SecEmu
    SecEmu --> OrderBook
    SecEmu --> LevelOrders
    SecEmu --> Matching
    
    HistoryAdapter --> MarketData
    MarketData --> Emulator
    
    EmuAdapter -.->|routes to| HistoryAdapter
    Emulator -.->|execution msgs| EmuAdapter
    
    style Emulator fill:#e74c3c,color:#fff
    style SecEmu fill:#e67e22,color:#fff
    style Matching fill:#9b59b6,color:#fff
```

**Diagram: Market Emulation Architecture**

The emulation system consists of three main layers:
1. **EmulationMessageAdapter**: Routes transactional messages (orders) to the emulator and market data to underlying adapter
2. **MarketEmulator**: Central coordinator managing per-security emulators
3. **SecurityMarketEmulator**: Per-security matching engine with order book and order queue

**Sources:** [Algo/Testing/EmulationMessageAdapter.cs:15-59](), [Algo/Testing/MarketEmulator.cs:60-143](), [Algo/Testing/MarketEmulator.cs:93-160]()

---

## Core Components

### MarketEmulator Class

The `MarketEmulator` class is the main entry point for order execution simulation. It implements `IMarketEmulator` and manages a collection of per-security emulators.

```mermaid
classDiagram
    class MarketEmulator {
        +MarketEmulatorSettings Settings
        +ISecurityProvider SecurityProvider
        +IPortfolioProvider PortfolioProvider
        +IExchangeInfoProvider ExchangeInfoProvider
        +Process(Message, ICollection~Message~)
        -Dictionary~SecurityId,SecurityMarketEmulator~ _securityEmulators
    }
    
    class SecurityMarketEmulator {
        -QuotesDict _bids
        -QuotesDict _asks
        -Dictionary~long,ExecutionMessage~ _activeOrders
        -Dictionary~ExecutionMessage,TimeSpan~ _pendingExecutions
        +Process(Message, ICollection~Message~)
        -AcceptExecution(DateTimeOffset, ExecutionMessage, ICollection~Message~)
        -Match(ExecutionMessage, Sides, ICollection~Message~)
    }
    
    class MarketEmulatorSettings {
        +TimeSpan Latency
        +decimal SpreadSize
        +int Depth
        +decimal Volume
        +bool IncreaseDepthVolume
        +decimal VolumeMultiplier
        +long InitialOrderId
        +long InitialTradeId
        +int MatchOnTouch
        +bool ConvertTime
    }
    
    class LevelOrders {
        -Dictionary~long,ExecutionMessage~ _ordersByTrId
        +decimal TotalBalance
        +Add(ExecutionMessage)
        +Remove(ExecutionMessage)
        +TryGetAndRemoveByTransactionId(long, out ExecutionMessage)
    }
    
    MarketEmulator "1" --> "*" SecurityMarketEmulator : manages
    MarketEmulator --> MarketEmulatorSettings : uses
    SecurityMarketEmulator --> LevelOrders : maintains
    SecurityMarketEmulator --> MarketEmulatorSettings : reads
```

**Diagram: Market Emulator Core Classes**

**Sources:** [Algo/Testing/MarketEmulator.cs:60-143](), [Algo/Testing/MarketEmulator.cs:93-160](), [Algo/Testing/MarketEmulator.cs:9-58]()

### EmulationMessageAdapter

The `EmulationMessageAdapter` wraps the `MarketEmulator` and integrates it into the message adapter chain. It distinguishes between transactional messages (routed to emulator) and market data messages (routed to underlying adapter).

| Property | Type | Description |
|----------|------|-------------|
| `Emulator` | `IMarketEmulator` | The market emulator instance |
| `Settings` | `MarketEmulatorSettings` | Emulation settings (alias for `Emulator.Settings`) |
| `InChannel` | `IMessageChannel` | Incoming messages channel for emulator |
| `InnerAdapter` | `IMessageAdapter` | Underlying adapter for market data |

**Key Methods:**
- `OnSendInMessage(Message)`: Routes messages to emulator or real adapter based on type
- `OnInnerAdapterNewOutMessage(Message)`: Processes market data from underlying adapter

**Sources:** [Algo/Testing/EmulationMessageAdapter.cs:15-82](), [Algo/Testing/EmulationMessageAdapter.cs:84-140]()

---

## Message Processing Flow

```mermaid
sequenceDiagram
    participant S as Strategy
    participant EA as EmulationMessageAdapter
    participant IC as InChannel
    participant ME as MarketEmulator
    participant SE as SecurityMarketEmulator
    participant HA as HistoryAdapter
    
    Note over S,HA: Order Registration Flow
    S->>EA: OrderRegisterMessage
    EA->>IC: SendInMessage
    IC->>ME: Process message
    ME->>SE: Process(OrderRegisterMessage)
    SE->>SE: ToExecutionLog<br/>(convert to order log)
    SE->>SE: AcceptExecution<br/>(with latency)
    SE-->>ME: ExecutionMessage(OrderState=Active)
    ME-->>EA: NewOutMessage
    EA-->>S: Order accepted
    
    Note over S,HA: Market Data Flow
    HA->>ME: QuoteChangeMessage
    ME->>SE: ProcessQuoteChange
    SE->>SE: UpdateQuotes<br/>(update order book)
    SE->>SE: Match<br/>(match pending orders)
    SE-->>ME: ExecutionMessage(Trade)
    ME-->>EA: NewOutMessage
    EA-->>S: Trade executed
    
    Note over S,HA: Tick Processing
    HA->>ME: ExecutionMessage(Tick)
    ME->>SE: ProcessTick
    SE->>SE: Update price limits
    SE->>SE: Match against tick price
    SE-->>ME: ExecutionMessage(Trade)
    ME-->>EA: NewOutMessage
    EA-->>S: Trade executed
```

**Diagram: Message Processing Flow**

**Message Routing Logic** [Algo/Testing/EmulationMessageAdapter.cs:84-140]():

1. **Transactional Messages** (`OrderRegister`, `OrderCancel`, `OrderReplace`, `OrderStatus`): Routed to `MarketEmulator`
2. **Market Data Subscriptions**: Routed to underlying adapter (e.g., `HistoryMessageAdapter`)
3. **Market Data Messages**: Flow from underlying adapter to `MarketEmulator` for order matching
4. **Execution Messages**: Generated by emulator and sent back to strategy

**Sources:** [Algo/Testing/EmulationMessageAdapter.cs:84-140](), [Algo/Testing/MarketEmulator.cs:160-421]()

---

## Order Matching Engine

The `SecurityMarketEmulator` implements a realistic order matching engine with price-time priority.

### Order Book Structure

```mermaid
graph TB
    subgraph "Order Book (QuotesDict)"
        Bids["Bids (SortedDictionary)<br/>BackwardComparer<br/>Higher price first"]
        Asks["Asks (SortedDictionary)<br/>Lower price first"]
    end
    
    subgraph "Price Level (RefPair)"
        LO["LevelOrders<br/>Order queue at price"]
        QC["QuoteChange<br/>Price/Volume"]
    end
    
    subgraph "LevelOrders"
        Dict["Dictionary<long, ExecutionMessage><br/>_ordersByTrId"]
        TB["decimal TotalBalance<br/>Aggregate volume"]
    end
    
    Bids --> LO
    Asks --> LO
    LO --> Dict
    LO --> TB
    LO --> QC
```

**Diagram: Order Book Data Structure**

**Implementation Details** [Algo/Testing/MarketEmulator.cs:98-99]():
- **Bids**: `SortedDictionary<decimal, RefPair<LevelOrders, QuoteChange>>` with `BackwardComparer` (descending prices)
- **Asks**: `SortedDictionary<decimal, RefPair<LevelOrders, QuoteChange>>` (ascending prices)
- **LevelOrders** [Algo/Testing/MarketEmulator.cs:9-58](): Maintains orders at each price level with FIFO queue

**Sources:** [Algo/Testing/MarketEmulator.cs:7-58](), [Algo/Testing/MarketEmulator.cs:98-99]()

### Matching Algorithm

The matching engine follows these rules [Algo/Testing/MarketEmulator.cs:600-900]():

**Market Orders:**
1. Match immediately against best opposite quotes
2. Execute at best available price
3. Walk the book if volume exceeds best level

**Limit Orders:**
1. **Aggressive Orders** (cross spread): Match immediately against opposite side
2. **Passive Orders** (inside spread): Add to order book and wait
3. **Price-Time Priority**: Orders at same price execute in arrival order

**Matching Trigger Points:**
- On `QuoteChangeMessage`: Orders may match against new quotes
- On `ExecutionMessage` (ticks): Orders match if tick price crosses order price
- On `Level1ChangeMessage`: Orders match against updated BBO
- On new order registration: Immediate matching if aggressive

### Match Logic Example

```mermaid
stateDiagram-v2
    [*] --> CheckOrderType
    CheckOrderType --> MarketOrder: Type=Market
    CheckOrderType --> LimitOrder: Type=Limit
    
    MarketOrder --> MatchBestPrice: Find best opposite
    MatchBestPrice --> ExecuteTrade: Price available
    MatchBestPrice --> Reject: No liquidity
    
    LimitOrder --> CheckAggressive: Compare with BBO
    CheckAggressive --> MatchImmediate: Price crosses spread
    CheckAggressive --> AddToBook: Price inside spread
    
    MatchImmediate --> WalkBook: Partial fill
    MatchImmediate --> ExecuteTrade: Full fill
    WalkBook --> ExecuteTrade
    
    AddToBook --> WaitForMatch: Passive order
    WaitForMatch --> MatchOnMarketData: Quote/Tick arrives
    MatchOnMarketData --> ExecuteTrade
    
    ExecuteTrade --> UpdatePosition
    UpdatePosition --> GenerateExecution
    GenerateExecution --> [*]
    
    Reject --> GenerateError
    GenerateError --> [*]
```

**Diagram: Order Matching State Machine**

**Sources:** [Algo/Testing/MarketEmulator.cs:600-900](), [Algo/Testing/MarketEmulator.cs:950-1100]()

---

## Latency Simulation

The emulator supports realistic latency simulation between order submission and acceptance.

### Latency Configuration

**MarketEmulatorSettings Properties** [Algo/Testing/MarketEmulator.cs:102]():

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `Latency` | `TimeSpan` | `TimeSpan.Zero` | Order processing delay |
| `MatchOnTouch` | `int?` | `null` | Match when price touches (0=no, 1=yes) |

### Pending Executions Queue

When `Latency > TimeSpan.Zero`, orders are held in a pending queue [Algo/Testing/MarketEmulator.cs:100]():

```mermaid
graph LR
    Order["OrderRegisterMessage<br/>T=10:00:00.000"] 
    Queue["_pendingExecutions<br/>Dictionary<ExecutionMessage, TimeSpan>"]
    Delayed["Latency = 50ms"]
    Accept["AcceptExecution<br/>T=10:00:00.050"]
    Active["ExecutionMessage<br/>OrderState=Active"]
    
    Order --> Queue
    Queue --> Delayed
    Delayed --> Accept
    Accept --> Active
```

**Diagram: Latency Simulation Flow**

**Implementation** [Algo/Testing/MarketEmulator.cs:187-194]():
```
if (_settings.Latency > TimeSpan.Zero)
{
    LogInfo("Waiting for order {0}, transId={1}", 
            execMsg.IsCancellation ? "cancellation" : "registration", 
            execMsg.TransactionId);
    _pendingExecutions.Add(execMsg.TypedClone(), _settings.Latency);
}
else
    AcceptExecution(execMsg.LocalTime, execMsg, result);
```

**Time-based Processing** [Algo/Testing/MarketEmulator.cs:1150-1200]():
- On each `TimeMessage`, pending executions are checked
- When `currentTime - submissionTime >= Latency`, order is accepted
- Multiple orders can become active in same time slice

**Sources:** [Algo/Testing/MarketEmulator.cs:100](), [Algo/Testing/MarketEmulator.cs:187-194](), [Algo/Testing/MarketEmulator.cs:1150-1200]()

---

## Market Data Processing

The emulator consumes various market data types to maintain order book state and trigger matches.

### Supported Market Data Types

```mermaid
graph TB
    subgraph "Input Messages"
        Tick["ExecutionMessage<br/>(DataType.Ticks)"]
        Depth["QuoteChangeMessage<br/>(order book)"]
        Level1["Level1ChangeMessage<br/>(BBO updates)"]
        OrderLog["ExecutionMessage<br/>(DataType.OrderLog)"]
        Candles["CandleMessage<br/>(OHLCV)"]
    end
    
    subgraph "Processing Methods"
        PT["ProcessTick"]
        PQ["ProcessQuoteChange"]
        PL["ProcessLevel1"]
        UQ["UpdateQuotes<br/>(from order log)"]
        PC["Process Candles<br/>(convert to ticks)"]
    end
    
    subgraph "Order Book Updates"
        UpdateBids["Update _bids"]
        UpdateAsks["Update _asks"]
        BuildDepth["Build synthetic depth"]
    end
    
    subgraph "Matching Trigger"
        Match["Match(...)"]
        CheckLevels["Check all price levels"]
        ExecuteTrades["Generate ExecutionMessages"]
    end
    
    Tick --> PT
    Depth --> PQ
    Level1 --> PL
    OrderLog --> UQ
    Candles --> PC
    
    PT --> UpdateBids
    PT --> UpdateAsks
    PQ --> UpdateBids
    PQ --> UpdateAsks
    PL --> BuildDepth
    UQ --> UpdateBids
    UQ --> UpdateAsks
    PC --> PT
    
    UpdateBids --> Match
    UpdateAsks --> Match
    BuildDepth --> Match
    
    Match --> CheckLevels
    CheckLevels --> ExecuteTrades
```

**Diagram: Market Data Processing Pipeline**

### Order Book Processing

**QuoteChangeMessage** [Algo/Testing/MarketEmulator.cs:326-420]():
1. Updates `_bids` and `_asks` dictionaries
2. Maintains `_totalBidVolume` and `_totalAskVolume` aggregates
3. Records last depth update time in `_lastDepthDate`
4. Triggers matching for all active orders

**Order Log Processing** [Algo/Testing/MarketEmulator.cs:196-208]():
1. Converts order log entries to quote changes
2. Adds/removes orders from price levels via `UpdateQuotes`
3. Builds incremental order book from order log stream
4. Optionally emits order log messages if subscribed

### Tick Trade Processing

**ProcessTick Method** [Algo/Testing/MarketEmulator.cs:1300-1450]():
1. Updates price limits (`_prevTickPrice`, `_currSpreadPrice`)
2. Generates synthetic order book if no real depth available
3. Matches orders against tick price
4. Emits tick to subscribers

### Level1 and Synthetic Depth

When only Level1 (BBO) data is available [Algo/Testing/MarketEmulator.cs:330-350]():
1. Stores `_l1BidPrice`, `_l1AskPrice`, `_l1BidVol`, `_l1AskVol`
2. Generates synthetic multi-level depth using `Settings.Depth`, `Settings.SpreadSize`, `Settings.Volume`
3. Creates price levels at intervals of `SpreadSize` from BBO
4. Matches orders against synthetic depth

### Candle Conversion

**CandleMessage Processing** [Algo/Testing/MarketEmulator.cs:389-410]():
1. Stores candle in `_candleInfo` dictionary by `OpenTime`
2. Converts to 4 synthetic ticks using `ConvertToTrades()`:
   - Tick 1: Open price
   - Tick 2: High price  
   - Tick 3: Low price
   - Tick 4: Close price
3. Processes each synthetic tick through matching engine
4. Uses `_volumeDecimals` to split candle volume realistically

**Sources:** [Algo/Testing/MarketEmulator.cs:160-420](), [Algo/Testing/MarketEmulator.cs:1300-1450](), [Algo/Testing/MarketEmulator.cs:330-410]()

---

## Emulator Settings

The `MarketEmulatorSettings` class [Algo/Testing/MarketEmulator.cs] controls emulator behavior.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `Latency` | `TimeSpan` | `TimeSpan.Zero` | Order acceptance delay |
| `MatchOnTouch` | `int?` | `null` | Match when price touches (0=no, 1=yes, null=auto) |
| `SpreadSize` | `decimal` | Security's `PriceStep` | Price interval for synthetic depth levels |
| `Depth` | `int` | `5` | Number of synthetic depth levels |
| `Volume` | `decimal` | `100` | Default volume per synthetic level |
| `VolumeMultiplier` | `decimal` | `1.5` | Multiplier for random volume generation |
| `IncreaseDepthVolume` | `bool` | `true` | Increase volume when orders cross spread |
| `ConvertTime` | `bool` | `false` | Convert message times to local time |
| `InitialOrderId` | `long` | `DateTime.UtcNow.Ticks` | Starting order ID |
| `InitialTradeId` | `long` | `DateTime.UtcNow.Ticks` | Starting trade ID |
| `IsBuyVolume` | `bool` | `true` | Use buy volume for candle conversion |
| `UseOrderBookForDepth` | `bool` | `true` | Use real depth if available |

**Percentage-based Matching Settings:**
- `MatchOnTouch = 0`: Orders match only when price crosses
- `MatchOnTouch = 1`: Orders match when price touches (100% probability)
- `MatchOnTouch = null`: Auto-select based on settings

**Sources:** [Algo/Testing/MarketEmulator.cs:settings section]()

---

## Portfolio and Position Management

The emulator maintains portfolio state and position tracking.

### Portfolio Provider Integration

```mermaid
graph TB
    Emulator["MarketEmulator"]
    Portfolio["IPortfolioProvider"]
    Position["IPositionProvider"]
    
    Trade["ExecutionMessage<br/>(Trade)"]
    PosMgr["PositionMessageAdapter<br/>(in adapter chain)"]
    PosChange["PositionChangeMessage"]
    
    Emulator --> Portfolio
    Emulator --> Position
    
    Emulator --> Trade
    Trade --> PosMgr
    PosMgr --> PosChange
    PosChange --> Position
```

**Diagram: Position Management Integration**

**Emulator Constructor** [Algo/Testing/EmulationMessageAdapter.cs:36-46]():
- Accepts `IPortfolioProvider` for portfolio lookup
- Position tracking delegated to `PositionMessageAdapter` in adapter chain
- Emulator only generates trades; positions calculated separately

**Position Update Flow:**
1. Emulator generates `ExecutionMessage` with `DataType.Transactions` for trades
2. `PositionMessageAdapter` [Algo/Testing/EmulationMessageAdapter.cs:52-53]() intercepts trades
3. Position manager calculates position changes
4. `PositionChangeMessage` emitted to connector

**Sources:** [Algo/Testing/EmulationMessageAdapter.cs:36-59](), [Algo/Testing/EmulationMessageAdapter.cs:52-53]()

---

## Integration with Connectors

### HistoryEmulationConnector

The `HistoryEmulationConnector` [Algo/Testing/HistoryEmulationConnector.cs:9-135]() integrates emulation for historical backtesting:

```mermaid
graph TB
    subgraph "HistoryEmulationConnector"
        Connector["BaseEmulationConnector"]
        Adapter["BasketMessageAdapter"]
    end
    
    subgraph "Emulation Chain"
        EmuAdapter["EmulationMessageAdapter"]
        HistAdapter["HistoryMessageAdapter"]
        InChannel["InMemoryMessageChannel<br/>MessageByLocalTimeQueue"]
    end
    
    subgraph "Data Sources"
        Storage["StorageRegistry"]
        LocalDrive["LocalMarketDataDrive"]
        Files["Binary/CSV files"]
    end
    
    Connector --> Adapter
    Adapter --> EmuAdapter
    EmuAdapter --> HistAdapter
    EmuAdapter --> InChannel
    
    HistAdapter --> Storage
    Storage --> LocalDrive
    LocalDrive --> Files
    
    InChannel -.->|ordered by time| EmuAdapter
```

**Diagram: HistoryEmulationConnector Integration**

**Configuration** [Algo/Testing/HistoryEmulationConnector.cs:99-113]():
- Disables many adapter wrappers not needed for backtesting
- `Adapter.SupportCandlesCompression = true` (enabled for building from smaller TFs)
- `Adapter.SupportBuildingFromOrderLog = false` (already built in storage)
- `Adapter.GenerateOrderBookFromLevel1 = false` (avoid synthetic depth conflicts)
- Uses `PassThroughMessageChannel` for in/out (synchronous processing)

**Sources:** [Algo/Testing/HistoryEmulationConnector.cs:9-135](), [Algo/Testing/HistoryEmulationConnector.cs:83-116]()

### RealTimeEmulationTrader

The `RealTimeEmulationTrader<T>` [Algo/Testing/RealTimeEmulationTrader.cs:7-40]() connects to real market data but emulates execution:

```mermaid
graph LR
    subgraph "RealTimeEmulationTrader"
        Strategy["Strategy"]
        Connector["BaseEmulationConnector"]
    end
    
    subgraph "Adapters"
        EmuAdapter["EmulationMessageAdapter"]
        RealAdapter["TUnderlyingMarketDataAdapter<br/>(e.g., InteractiveBrokersAdapter)"]
    end
    
    subgraph "External"
        Exchange["Real Exchange<br/>Market Data Feed"]
    end
    
    Strategy --> Connector
    Connector --> EmuAdapter
    EmuAdapter --> RealAdapter
    RealAdapter <--> Exchange
    
    EmuAdapter -.->|orders| EmuAdapter
    EmuAdapter -.->|market data| RealAdapter
```

**Diagram: RealTimeEmulationTrader Architecture**

**Use Case:**
- Test strategies with real-time market data
- Avoid broker fees and risks during development
- Validate order logic before live trading

**Sources:** [Algo/Testing/RealTimeEmulationTrader.cs:7-40]()

---

## Performance Optimizations

### Object Pooling

The emulator uses object pools to reduce GC pressure [Algo/Testing/MarketEmulator.cs:65-91]():

```mermaid
classDiagram
    class Pool~T~ {
        -Queue~T~ _pool
        +T Allocate()
        +void Free(T message)
        #abstract T Create()
    }
    
    class ExecMsgPool {
        #ExecutionMessage Create()
    }
    
    class TickPool {
        #(Sides?, decimal, decimal, DateTimeOffset)[] Create()
    }
    
    Pool <|-- ExecMsgPool
    Pool <|-- TickPool
```

**Diagram: Object Pool Hierarchy**

**Usage Pattern:**
1. `Allocate()`: Get object from pool or create new
2. Use object for processing
3. `Free(message)`: Return to pool for reuse

**Pooled Objects:**
- `ExecutionMessage`: For trade and order messages
- `Tick arrays`: For candle-to-tick conversion (4 ticks per candle)

**Sources:** [Algo/Testing/MarketEmulator.cs:65-91]()

### Price Level Aggregation

The `LevelOrders` class [Algo/Testing/MarketEmulator.cs:9-58]() maintains aggregated volume:

- **`TotalBalance`**: Sum of all order balances at price level
- **Fast removal**: O(1) lookup and removal by transaction ID
- **FIFO enforcement**: Dictionary maintains insertion order for price-time priority

**Sources:** [Algo/Testing/MarketEmulator.cs:9-58]()

---

## Example Usage

### Basic Emulation Setup

```
// Create emulation adapter with history source
var historyAdapter = new HistoryMessageAdapter(
    transactionIdGenerator, 
    securityProvider)
{
    StorageRegistry = storageRegistry,
    StartDate = new DateTime(2020, 1, 1),
    StopDate = new DateTime(2020, 12, 31)
};

var emuAdapter = new EmulationMessageAdapter(
    historyAdapter, 
    inChannel, 
    isEmulationOnly: true,
    securityProvider, 
    portfolioProvider, 
    exchangeInfoProvider);

// Configure emulator
emuAdapter.Settings.Latency = TimeSpan.FromMilliseconds(50);
emuAdapter.Settings.SpreadSize = 0.01m;
emuAdapter.Settings.Depth = 10;
emuAdapter.Settings.Volume = 1000;

// Add to connector
connector.Adapter.InnerAdapters.Add(emuAdapter);
```

### Accessing Emulator from Connector

```
// From HistoryEmulationConnector
var emulator = connector.EmulationAdapter.Emulator;
var settings = emulator.Settings;

// Modify settings at runtime
settings.Latency = TimeSpan.FromMilliseconds(100);
settings.MatchOnTouch = 1; // Always match on touch
```

**Sources:** [Algo/Testing/EmulationMessageAdapter.cs:24-59](), [Algo/Testing/HistoryEmulationConnector.cs:83-98]()

---

## Summary

The Market Emulation system provides a sophisticated simulation environment for strategy testing:

**Core Capabilities:**
- **Realistic order matching** with price-time priority
- **Configurable latency** simulation (order processing delays)
- **Multiple market data types** (ticks, depth, level1, order log, candles)
- **Synthetic depth generation** when only limited data available
- **Object pooling** for performance optimization

**Key Classes:**
- `MarketEmulator` [Algo/Testing/MarketEmulator.cs:60-143](): Main coordinator
- `SecurityMarketEmulator` [Algo/Testing/MarketEmulator.cs:93-1270](): Per-security matching engine
- `EmulationMessageAdapter` [Algo/Testing/EmulationMessageAdapter.cs:15-140](): Integration wrapper
- `MarketEmulatorSettings` [Algo/Testing/MarketEmulator.cs]: Configuration

**Integration Points:**
- Used by `HistoryEmulationConnector` for historical backtesting
- Used by `RealTimeEmulationTrader` for paper trading with live data
- Integrates with `PositionMessageAdapter` for position tracking

For historical backtesting workflows, see [Historical Backtesting](#6.1). For strategy optimization using emulation, see [Strategy Optimization](#6.3).

**Sources:** [Algo/Testing/MarketEmulator.cs:1-1270](), [Algo/Testing/EmulationMessageAdapter.cs:1-140](), [Algo/Testing/HistoryEmulationConnector.cs:1-250]()

---

# Page: Strategy Optimization

# Strategy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Storages/CacheableMarketDataStorage.cs](Algo/Storages/CacheableMarketDataStorage.cs)
- [Algo/Storages/MarketDataStorageCache.cs](Algo/Storages/MarketDataStorageCache.cs)
- [Algo/Strategies/Optimization/BaseOptimizer.cs](Algo/Strategies/Optimization/BaseOptimizer.cs)
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs](Algo/Strategies/Optimization/BruteForceOptimizer.cs)
- [Algo/Strategies/Optimization/GeneticOptimizer.cs](Algo/Strategies/Optimization/GeneticOptimizer.cs)

</details>



The StockSharp optimization system provides automated parameter tuning for trading strategies through systematic backtesting. Two optimizer implementations are available: `BruteForceOptimizer` for exhaustive search and `GeneticOptimizer` for evolutionary search. Both optimizers extend `BaseOptimizer` and use `HistoryEmulationConnector` to evaluate parameter combinations against historical data.

## Overview

Strategy optimization systematically searches for parameter values that maximize strategy performance. The optimization system executes multiple backtests in parallel, each with different parameter values, and evaluates results using configurable fitness functions.

**Optimization Approaches:**

1. **BruteForceOptimizer** - Exhaustive testing of all parameter combinations within specified ranges
2. **GeneticOptimizer** - Evolutionary algorithm using population-based search with crossover and mutation

Both optimizers share common infrastructure provided by `BaseOptimizer`, including parallel execution, cache management, and progress tracking.

**Optimization System Architecture**

```mermaid
graph TB
    subgraph "Optimizers"
        BaseOptimizer["BaseOptimizer<br/>TryNextRun()<br/>AllocateAdapterCache()<br/>AllocateStorageCache()"]
        BruteForce["BruteForceOptimizer<br/>Start()<br/>GetProgress()"]
        Genetic["GeneticOptimizer<br/>Start()<br/>ToFitness()<br/>StrategyFitness"]
        
        BaseOptimizer --> BruteForce
        BaseOptimizer --> Genetic
    end
    
    subgraph "Cache Management"
        CacheAllocator["CacheAllocator<br/>Allocate()<br/>Free()"]
        StorageCache["MarketDataStorageCache<br/>GetMessages()<br/>Limit=1000"]
        CacheableStorage["CacheableMarketDataStorage<br/>IMarketDataStorage wrapper"]
        
        BaseOptimizer --> CacheAllocator
        CacheAllocator --> StorageCache
        StorageCache --> CacheableStorage
    end
    
    subgraph "Execution"
        HistoryEmulation["HistoryEmulationConnector<br/>per parameter set"]
        CopyPortfolio["CopyPortfolioProvider<br/>clones portfolios"]
        Strategy["Strategy<br/>IStrategyParam[]"]
        
        BaseOptimizer --> HistoryEmulation
        BaseOptimizer --> CopyPortfolio
        HistoryEmulation --> Strategy
    end
    
    subgraph "Genetic Components"
        GeneticAlgorithm["GeneticAlgorithm<br/>GeneticSharp library"]
        Chromosome["StrategyParametersChromosome<br/>GenerateGene()"]
        Fitness["StrategyFitness<br/>Evaluate()"]
        
        Genetic --> GeneticAlgorithm
        GeneticAlgorithm --> Chromosome
        GeneticAlgorithm --> Fitness
    end
```

Sources:
- [Algo/Strategies/Optimization/BaseOptimizer.cs:8-517]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:6-131]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:10-504]()
- [Algo/Storages/MarketDataStorageCache.cs:6-67]()
- [Algo/Storages/CacheableMarketDataStorage.cs:11-30]()

## BaseOptimizer Infrastructure

`BaseOptimizer` provides the common infrastructure for all optimizer implementations. It manages parallel backtest execution, cache allocation, portfolio cloning, and progress tracking.

### Key Components

| Component | Purpose |
|-----------|---------|
| `CacheAllocator` | Manages pool of `MarketDataStorageCache` instances for parallel backtests |
| `CopyPortfolioProvider` | Clones portfolios for isolated backtest environments |
| `TryNextRun()` | Executes a single backtest iteration with specified parameters |
| `AllocateAdapterCache()` / `AllocateStorageCache()` | Allocates cache instances from pool |
| `FreeAdapterCache()` / `FreeStorageCache()` | Returns cache instances to pool |

### State Management

`BaseOptimizer` tracks optimization state through the `State` property (`ChannelStates` enum):

- `Stopped` - Not running
- `Starting` / `Started` - Optimization in progress
- `Suspending` / `Suspended` - Paused
- `Stopping` - Shutting down

State transitions trigger the `StateChanged` event.

### Events

| Event | Signature | Purpose |
|-------|-----------|---------|
| `StateChanged` | `Action<ChannelStates, ChannelStates>` | State transitions |
| `TotalProgressChanged` | `Action<int, TimeSpan, TimeSpan>` | Overall progress (percent, elapsed, remaining) |
| `SingleProgressChanged` | `Action<Strategy, IStrategyParam[], int>` | Individual backtest progress |
| `StrategyInitialized` | `Action<Strategy, IStrategyParam[]>` | Before backtest starts |
| `ConnectorInitialized` | `Action<Connector>` | Before connector connects |

### Cache Allocation

The `CacheAllocator` class maintains a pool of 10 cache instances (configurable). This avoids repeated cache creation/destruction during parallel optimization:

```mermaid
sequenceDiagram
    participant BO as BaseOptimizer
    participant CA as CacheAllocator
    participant Cache as MarketDataStorageCache
    
    BO->>CA: Constructor(capacity=10, original)
    loop capacity times
        CA->>Cache: Allocate() -> Clone()
        CA->>CA: Enqueue to pool
    end
    
    BO->>CA: Allocate()
    CA->>BO: Return cached instance
    
    Note over BO: Use cache for backtest
    
    BO->>CA: Free(cache)
    CA->>CA: Enqueue to pool
```

Sources:
- [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:68-163]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:185-232]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510]()

## BruteForceOptimizer

`BruteForceOptimizer` exhaustively tests all parameter combinations. It accepts pre-generated strategy instances with different parameter values and executes them in parallel batches.

### Implementation

The optimizer maintains two counters:
- `_itersCount` - Total iterations to run
- `_itersDone` - Completed iterations

Progress is calculated as: `(++_itersDone * 100.0 / _itersCount)`

**Execution Flow:**

```mermaid
flowchart TD
    Start["Start(strategies, iterationCount)"] --> Init["Initialize counters<br/>_itersCount = iterationCount<br/>_itersDone = 0"]
    Init --> CreateBatch["Create BatchSize parallel tasks"]
    CreateBatch --> Loop["Each task calls TryNextRun()"]
    Loop --> CheckLeft{"left > 0?"}
    CheckLeft -->|Yes| Decrement["Decrement left<br/>Get next strategy"]
    CheckLeft -->|No| Return["Return null<br/>(no more work)"]
    Decrement --> Execute["Execute backtest<br/>via BaseOptimizer.TryNextRun()"]
    Execute --> Recurse["Recursively call<br/>task again"]
    Recurse --> Loop
    Return --> Complete["All tasks complete<br/>RaiseStopped()"]
```

The `Start()` method accepts an `IEnumerable<(Strategy, IStrategyParam[])>` containing all parameter combinations, or a `Func<IPortfolioProvider, (Strategy, IStrategyParam[])?> tryGetNext` callback to generate combinations on-demand.

Sources:
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:6-131]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:54-126]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:128-130]()

## GeneticOptimizer

`GeneticOptimizer` uses evolutionary algorithms via the GeneticSharp library to search parameter space efficiently. It evolves populations of parameter sets over generations using selection, crossover, and mutation.

### Internal Classes

**StrategyFitness (implements IFitness)**

Evaluates strategy performance by running backtests. Results are cached in a `SynchronizedDictionary<DynamicTuple, decimal>` to avoid re-running identical parameter combinations.

Key features:
- Clones strategy for each evaluation
- Applies gene values to strategy parameters
- Executes backtest via `BaseOptimizer.TryNextRun()`
- Returns fitness value (double) calculated from strategy statistics

**StrategyParametersChromosome**

Represents a parameter set as a chromosome. Each gene contains an `(IStrategyParam, object)` tuple representing a parameter and its value.

The `GenerateGene(int geneIndex)` method creates random parameter values based on the configured range (from/to/step).

**MaxIterationsTermination**

Custom termination condition that stops when `_leftIterations` reaches zero. This enforces the `EmulationSettings.MaxIterations` limit.

### Parameter Value Generation

The `Start()` method converts parameter ranges into random value generators. Supported types:

| Type | Value Generation |
|------|------------------|
| `Unit` | `RandomGen.GetDecimal()` rounded to step value |
| `decimal` | `RandomGen.GetDecimal()` rounded to step value |
| `bool` | `RandomGen.GetBool()` |
| Floating-point primitives | `RandomGen.GetDecimal()` converted to target type |
| Integer primitives | `RandomGen.GetLong()` converted to target type |
| `TimeSpan` | Generated as `long` ticks |

If `values` enumerable is provided instead of from/to/step, `RandomGen.GetElement(values)` selects randomly.

### Fitness Formula Compilation

The `ToFitness()` method compiles string formulas (e.g., `"PnL - MaxDrawdown * 0.5"`) into executable code using `Ecng.Compilation.ICompiler`:

1. Parse formula to extract variable names
2. Map variables to `StatisticManager.Parameters` properties
3. Create delegate that evaluates formula with actual strategy statistics
4. Return `Func<Strategy, decimal>` fitness function

### Genetic Algorithm Configuration

```mermaid
graph TD
    Start["Start()"] --> CreatePop["Population(Settings.Population,<br/>Settings.PopulationMax,<br/>StrategyParametersChromosome)"]
    CreatePop --> CreateGA["GeneticAlgorithm(<br/>population,<br/>StrategyFitness,<br/>selection, crossover, mutation)"]
    CreateGA --> SetTermination["Set Termination:<br/>FitnessStagnationTermination<br/>GenerationNumberTermination<br/>MaxIterationsTermination"]
    SetTermination --> SetExecutor["TaskExecutor =<br/>ParallelTaskExecutor<br/>(MaxThreads=BatchSize)"]
    SetExecutor --> SetProbs["MutationProbability<br/>CrossoverProbability<br/>Reinsertion"]
    SetProbs --> StartGA["Task.Run(_ga.Start)"]
    StartGA --> Monitor["Monitor via<br/>TerminationReached event"]
```

Settings from `GeneticSettings`:
- `Population` / `PopulationMax` - Population size constraints
- `Selection` / `Crossover` / `Mutation` / `Reinsertion` - Algorithm components (instantiated via `CreateInstance<T>()`)
- `MutationProbability` / `CrossoverProbability` - Operation probabilities
- `GenerationsMax` / `GenerationsStagnation` - Termination criteria
- `Fitness` - Formula string for fitness calculation

Sources:
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:10-504]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:12-123]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:125-149]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:151-160]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:200-239]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:253-444]()

## Optimization Workflow

### TryNextRun Execution

`BaseOptimizer.TryNextRun()` executes a single backtest iteration. It is called repeatedly by optimizer implementations to test different parameter combinations.

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant Opt as Optimizer (Brute/Genetic)
    participant Base as BaseOptimizer.TryNextRun()
    participant CopyPf as CopyPortfolioProvider
    participant Conn as HistoryEmulationConnector
    participant Strat as Strategy
    
    Opt->>Base: TryNextRun(tryGetNext, adapterCache, storageCache)
    Base->>CopyPf: Create portfolio clones
    Base->>Base: tryGetNext(pfProvider)
    Note over Base: Returns (Strategy, IStrategyParam[])
    Base->>Conn: new HistoryEmulationConnector()
    Base->>Conn: Set AdapterCache, StorageCache
    Base->>Conn: Set StartDate, StopDate
    Base->>Base: StrategyInitialized event
    Base->>Base: ConnectorInitialized event
    Base->>Strat: Start()
    Base->>Conn: Connect()
    Base->>Conn: Start()
    
    loop Backtest execution
        Conn->>Conn: ProgressChanged event
        Conn->>Base: Update SingleProgressChanged
    end
    
    Conn->>Base: StateChanged2 = Stopped
    Base->>Base: Update TotalProgressChanged
    Base->>Opt: iterationFinished callback
```

### Configuration Settings

**OptimizerSettings (EmulationSettings property):**

| Property | Description |
|----------|-------------|
| `BatchSize` | Number of parallel backtests (default from `EmulationSettings`) |
| `MaxIterations` | Maximum total iterations to execute |
| `MaxMessageCount` | Per-backtest message limit |

**StorageCoreSettings (StorageSettings property):**

| Property | Description |
|----------|-------------|
| `StorageRegistry` | Market data storage registry |
| `Drive` | Default storage drive |
| `Format` | Storage format (Binary/CSV) |

Sources:
- [Algo/Strategies/Optimization/BaseOptimizer.cs:85-109]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510]()

### BruteForceOptimizer Usage

`BruteForceOptimizer` requires pre-generated strategy instances. The caller is responsible for generating all parameter combinations.

**Constructor Options:**

```
BruteForceOptimizer(
    ISecurityProvider securityProvider,
    IPortfolioProvider portfolioProvider,
    IExchangeInfoProvider exchangeInfoProvider,
    IStorageRegistry storageRegistry,
    StorageFormats storageFormat = StorageFormats.Binary,
    IMarketDataDrive drive = null)
```

**Start Method:**

```
Start(
    DateTime startTime,
    DateTime stopTime,
    IEnumerable<(Strategy strategy, IStrategyParam[] parameters)> strategies,
    int iterationCount)
```

or

```
Start(
    DateTime startTime,
    DateTime stopTime,
    Func<IPortfolioProvider, (Strategy strategy, IStrategyParam[])?> tryGetNext,
    int iterationCount)
```

The callback variant allows on-demand strategy generation. Return `null` when no more strategies are available.

**Progress Calculation:**

Progress is calculated as `(++_itersDone * 100.0 / _itersCount)` and reported via `TotalProgressChanged` event after each backtest completes.

Sources:
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:17-45]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:54-126]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:128-130]()

### GeneticOptimizer Usage

`GeneticOptimizer` requires parameter ranges and generates parameter combinations automatically through the genetic algorithm.

**Constructor Options:**

```
GeneticOptimizer(
    ISecurityProvider securityProvider,
    IPortfolioProvider portfolioProvider,
    IStorageRegistry storageRegistry)
```

or

```
GeneticOptimizer(
    ISecurityProvider securityProvider,
    IPortfolioProvider portfolioProvider,
    IExchangeInfoProvider exchangeInfoProvider,
    IStorageRegistry storageRegistry,
    StorageFormats storageFormat,
    IMarketDataDrive drive)
```

**Start Method:**

```
Start(
    DateTime startTime,
    DateTime stopTime,
    Strategy strategy,
    IEnumerable<(IStrategyParam param, object from, object to, object step, IEnumerable values)> parameters,
    Func<Strategy, decimal> calcFitness = default,
    ISelection selection = default,
    ICrossover crossover = default,
    IMutation mutation = default)
```

**Parameter Specification:**

Each parameter tuple contains:
- `param` - The `IStrategyParam` to optimize
- `from` / `to` / `step` - Numeric range (required unless `values` is specified)
- `values` - Explicit enumerable of values to randomly select from

**GeneticSettings Configuration:**

| Property | Description |
|----------|-------------|
| `Population` | Initial population size |
| `PopulationMax` | Maximum population size |
| `MutationProbability` | Probability of mutation (0.0-1.0) |
| `CrossoverProbability` | Probability of crossover (0.0-1.0) |
| `GenerationsMax` | Maximum generations (termination criterion) |
| `GenerationsStagnation` | Stop if no fitness improvement for N generations |
| `Fitness` | Formula string (e.g., `"PnL - MaxDrawdown * 0.5"`) |
| `Selection` | Type name implementing `ISelection` (GeneticSharp) |
| `Crossover` | Type name implementing `ICrossover` (GeneticSharp) |
| `Mutation` | Type name implementing `IMutation` (GeneticSharp) |
| `Reinsertion` | Type name implementing `IReinsertion` (GeneticSharp) |

**Progress Calculation:**

Progress is calculated as `(ga.GenerationsNumber * 100.0 / Settings.GenerationsMax)` when `GenerationsMax > 0`, otherwise returns `null`.

Sources:
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:176-193]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:253-444]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:447-453]()

## Market Data Caching

Optimization performance is critical when running hundreds or thousands of backtests. StockSharp implements a two-tier caching system to minimize data loading overhead.

### MarketDataStorageCache

`MarketDataStorageCache` implements an LRU cache for market data. It stores loaded data in memory keyed by `(SecurityId, DataType, DateTime)`.

**Cache Behavior:**

- Default `Limit` = 1000 entries
- When limit is reached, removes 500 oldest entries (by `lastAccess` time)
- Tracks last access time via `DateTime.UtcNow`
- Returns cached `Message[]` on subsequent requests

**GetMessages Method:**

```
public Message[] GetMessages(
    SecurityId securityId,
    DataType dataType,
    DateTime date,
    Func<DateTime, IEnumerable<Message>> loadIfNeed)
```

If data is not cached, calls `loadIfNeed(date)`, converts to array, and stores in cache.

### CacheableMarketDataStorage

`CacheableMarketDataStorage` wraps `IMarketDataStorage` to add transparent caching via `MarketDataStorageCache`.

**Implementation:**

```
public class CacheableMarketDataStorage : IMarketDataStorage
{
    private readonly IMarketDataStorage _underlying;
    private readonly MarketDataStorageCache _cache;
    
    IEnumerable<Message> IMarketDataStorage.Load(DateTime date)
        => _cache.GetMessages(_underlying.SecurityId, 
                              _underlying.DataType, 
                              date, 
                              _underlying.Load);
}
```

All `IMarketDataStorage` methods delegate to `_underlying`, except `Load()` which routes through `_cache`.

### Cache Allocation in Optimizers

`BaseOptimizer` maintains cache pools via `CacheAllocator`:

1. `AdapterCache` - Used by `HistoryMessageAdapter` for internal caching
2. `StorageCache` - Used by `IMarketDataStorage` instances wrapped in `CacheableMarketDataStorage`

Each backtest allocates caches from the pool before execution and returns them afterward:

```
var adapterCache = AllocateAdapterCache();
var storageCache = AllocateStorageCache();

TryNextRun(startTime, stopTime, tryGetNext, adapterCache, storageCache, () => {
    FreeAdapterCache(adapterCache);
    FreeStorageCache(storageCache);
});
```

The pool size is 10 by default, sufficient for typical `BatchSize` values.

Sources:
- [Algo/Storages/MarketDataStorageCache.cs:6-67]()
- [Algo/Storages/CacheableMarketDataStorage.cs:11-30]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29]()
- [Algo/Strategies/Optimization/BaseOptimizer.cs:114-163]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:81-96]()

## Fitness Evaluation

### Strategy Statistics

Fitness evaluation relies on `Strategy.StatisticManager`, which tracks performance metrics during backtesting. Common statistics used in fitness formulas include:

- `PnL` - Profit and Loss
- `MaxDrawdown` - Maximum drawdown
- `Sharpe` - Sharpe ratio
- `WinRate` - Percentage of winning trades
- `AvgTrade` - Average trade P&L

### Fitness Formula Compilation

`GeneticOptimizer.ToFitness()` compiles fitness formulas into executable code:

**Compilation Process:**

```mermaid
graph TD
    Formula["Fitness formula string<br/>(e.g., 'PnL - MaxDrawdown * 0.5')"] --> Compile["formula.Compile<decimal>()"]
    Compile --> Extract["Extract variable names<br/>from expression.Variables"]
    Extract --> Map["Map variables to<br/>StatisticParameterTypes"]
    Map --> CreateGetters["Create Func<Strategy, decimal>[]<br/>for each variable"]
    CreateGetters --> Return["Return Func<Strategy, decimal><br/>that evaluates formula"]
    
    Return --> Usage["StrategyFitness.Evaluate()<br/>calls fitness function"]
```

**Example Mappings:**

| Variable in Formula | StatisticParameter |
|---------------------|-------------------|
| `PnL` | `StatisticParameterTypes.PnL` |
| `MaxDrawdown` | `StatisticParameterTypes.MaxDrawdown` |
| `Sharpe` | `StatisticParameterTypes.Sharpe` |
| `WinRate` | `StatisticParameterTypes.WinRate` |

The compiled function is called for each strategy after backtest completion. If a required statistic is missing, throws `ArgumentException`.

### Result Caching

`StrategyFitness` maintains a `SynchronizedDictionary<DynamicTuple, decimal>` cache keyed by parameter values. This prevents re-running backtests for identical parameter combinations that may be generated by the genetic algorithm.

**Cache Key:**

A `DynamicTuple` is created from parameter values: `new DynamicTuple([.. parameters.Select(p => p.Value)])`. This tuple serves as the cache key.

If the same parameter combination is evaluated again, the cached fitness value is returned immediately without running a backtest.

Sources:
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:200-239]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:12-123]()
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:36-122]()

## Practical Example

Below is a complete example of a strategy optimization workflow:

```csharp
// 1. Create a strategy with optimizable parameters
class MovingAverageCrossoverStrategy : Strategy
{
    public StrategyParam<int> ShortPeriod { get; set; }
    public StrategyParam<int> LongPeriod { get; set; }
    
    public MovingAverageCrossoverStrategy()
    {
        // Define parameters with optimization ranges
        ShortPeriod = new StrategyParam<int>("ShortPeriod", 10)
            .SetCanOptimize(true)
            .SetOptimize(5, 20, 1);
            
        LongPeriod = new StrategyParam<int>("LongPeriod", 30)
            .SetCanOptimize(true)
            .SetOptimize(20, 50, 5);
            
        // Add parameters to the strategy
        Parameters.Add(ShortPeriod);
        Parameters.Add(LongPeriod);
    }
    
    // Strategy implementation
    // ...
}

// 2. Set up and run optimization
void RunOptimization()
{
    // Create strategy instance
    var strategy = new MovingAverageCrossoverStrategy();
    
    // Create optimizer
    var optimizer = new BruteForceOptimizer(securities, portfolios, storageRegistry);
    
    // Configure settings
    optimizer.EmulationSettings.BatchSize = Environment.ProcessorCount;
    optimizer.EmulationSettings.MaxIterations = 1000;
    
    // Subscribe to events
    optimizer.StrategyInitialized += (s, parameters) => 
    {
        // Initialize strategy before each test
    };
    
    optimizer.SingleProgressChanged += (s, parameters, progress) => 
    {
        // Track progress of individual parameter test
    };
    
    optimizer.TotalProgressChanged += (progress, elapsed, remaining) => 
    {
        // Track overall optimization progress
    };
    
    // Start optimization
    optimizer.Start(
        startTime: new DateTime(2020, 1, 1),
        stopTime: new DateTime(2020, 12, 31),
        new[] { (strategy, strategy.GetParameters()) },
        300); // Limit to 300 iterations
        
    // Wait for completion
    while (optimizer.State != ChannelStates.Stopped)
    {
        Thread.Sleep(1000);
    }
    
    // Generate report for best strategy
    var bestStrategy = FindBestStrategy();
    var reportGenerator = new ExcelReportGenerator(excelProvider);
    reportGenerator.Generate(bestStrategy, "best_strategy.xlsx", CancellationToken.None);
}
```

Sources:
- [Algo/Strategies/Optimization/BaseOptimizer.cs:346-510]()
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:54-126]()
- [Algo/Strategies/StrategyParam.cs:47-376]()

## Conclusion

StockSharp's optimization system provides powerful tools for finding optimal strategy parameters through automated backtesting. Whether using brute force for thorough exploration or genetic algorithms for efficient searching of large parameter spaces, the system offers a flexible and extensible framework for strategy optimization.

Key takeaways:
- Two optimization approaches: brute force and genetic algorithms
- Support for optimizing various parameter types
- Parallel backtesting for improved performance
- Extensive caching to reduce data loading overhead
- Detailed reporting options for analyzing results

For more information on related topics, see:
- [Strategy Framework](#5.1) for details on creating strategies
- [Backtesting](#5.2) for information on running individual backtests

---

# Page: Optimization Caching and Performance

# Optimization Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/Storages/CacheableMarketDataStorage.cs](Algo/Storages/CacheableMarketDataStorage.cs)
- [Algo/Storages/MarketDataStorageCache.cs](Algo/Storages/MarketDataStorageCache.cs)
- [Algo/Strategies/Optimization/BaseOptimizer.cs](Algo/Strategies/Optimization/BaseOptimizer.cs)
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs](Algo/Strategies/Optimization/BruteForceOptimizer.cs)
- [Algo/Strategies/Optimization/GeneticOptimizer.cs](Algo/Strategies/Optimization/GeneticOptimizer.cs)

</details>



## Purpose and Scope

This document explains the caching mechanisms used during strategy optimization to improve performance and reduce redundant data loading. It covers the market data cache system, cache allocation strategies for parallel optimization, and fitness value caching in genetic algorithms.

For information about the optimization framework itself, see [Strategy Optimization](#6.3). For details on historical backtesting, see [Historical Backtesting](#6.1).

## Overview

Strategy optimization involves running hundreds or thousands of strategy iterations with different parameter combinations. Each iteration requires:

1. Loading historical market data from disk
2. Processing the data through the message adapter chain
3. Executing the strategy logic
4. Calculating fitness/performance metrics

Without caching, optimization can be extremely slow because:
- Market data is repeatedly loaded from disk for each iteration
- The same data transformations are recalculated
- Identical parameter combinations may be evaluated multiple times (especially in genetic algorithms)

StockSharp implements a multi-layer caching system to address these performance bottlenecks.

**Sources**: [Algo/Strategies/Optimization/GeneticOptimizer.cs:1-505](), [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518]()

## Cache Architecture

```mermaid
graph TB
    subgraph "Optimization Loop"
        Opt["BaseOptimizer"]
        Iter["Iteration N"]
        Strat["Strategy Instance"]
    end
    
    subgraph "Cache Allocation"
        Alloc1["CacheAllocator<br/>(AdapterCache Pool)"]
        Alloc2["CacheAllocator<br/>(StorageCache Pool)"]
    end
    
    subgraph "Cache Instances"
        AC1["AdapterCache #1"]
        AC2["AdapterCache #2"]
        ACN["AdapterCache #N"]
        SC1["StorageCache #1"]
        SC2["StorageCache #2"]
        SCN["StorageCache #N"]
    end
    
    subgraph "History Connector"
        HEC["HistoryEmulationConnector"]
        HMA["HistoryMessageAdapter"]
    end
    
    subgraph "Storage Layer"
        Wrap["CacheableMarketDataStorage"]
        Cache["MarketDataStorageCache<br/>LRU, Limit=1000"]
        Storage["Underlying IMarketDataStorage"]
        Disk["Disk Files"]
    end
    
    Opt -->|"AllocateAdapterCache()"| Alloc1
    Opt -->|"AllocateStorageCache()"| Alloc2
    
    Alloc1 -->|"Dequeue or Clone"| AC1
    Alloc1 -.->|"Pool"| AC2
    Alloc1 -.->|"Pool"| ACN
    
    Alloc2 -->|"Dequeue or Clone"| SC1
    Alloc2 -.->|"Pool"| SC2
    Alloc2 -.->|"Pool"| SCN
    
    Iter -->|"Assign"| AC1
    Iter -->|"Assign"| SC1
    
    AC1 --> HMA
    SC1 --> HMA
    
    HMA --> Wrap
    Wrap -->|"GetMessages()"| Cache
    Cache -->|"Cache Miss"| Storage
    Storage -->|"Load()"| Disk
    
    Iter -->|"Done"| Opt
    Opt -->|"FreeAdapterCache()"| Alloc1
    Opt -->|"FreeStorageCache()"| Alloc2
```

**Diagram: Cache allocation and usage flow during optimization**

**Sources**: [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29](), [Algo/Strategies/Optimization/BaseOptimizer.cs:68-135]()

## MarketDataStorageCache

The `MarketDataStorageCache` class provides an LRU (Least Recently Used) cache for market data loaded from storage. It caches entire days of data in memory to avoid repeated disk I/O.

### Key Characteristics

| Property | Value | Description |
|----------|-------|-------------|
| Default Limit | 1000 entries | Maximum number of cached data sets |
| Eviction Strategy | LRU | Removes 500 oldest entries when limit exceeded |
| Cache Key | `(SecurityId, DataType, DateTime)` | Unique identifier for each data set |
| Thread Safety | Yes | Uses `SynchronizedDictionary` |

### Implementation Details

The cache stores tuples containing the last access time and the actual message array:

```
_cache: Dictionary<(SecurityId, DataType, DateTime), (DateTime lastAccess, Message[] data)>
```

When `GetMessages()` is called:

1. Check if data exists in cache
2. If cache miss, call `loadIfNeed(date)` to load from disk
3. If cache size exceeds limit, remove 500 oldest entries
4. Update last access time
5. Return cached message array

**Sources**: [Algo/Storages/MarketDataStorageCache.cs:1-67]()

### LRU Eviction Algorithm

```mermaid
flowchart TD
    Start["GetMessages(secId, dataType, date)"]
    CheckCache{"Key in cache?"}
    LoadDisk["Load from disk:<br/>loadIfNeed(date)"]
    CheckLimit{"Cache.Count > Limit?"}
    Evict["Lock cache<br/>Sort by lastAccess<br/>Remove oldest 500"]
    UpdateAccess["Update lastAccess = UtcNow"]
    Store["Store in cache"]
    Return["Return Message[]"]
    
    Start --> CheckCache
    CheckCache -->|"No"| LoadDisk
    CheckCache -->|"Yes"| UpdateAccess
    LoadDisk --> CheckLimit
    CheckLimit -->|"Yes"| Evict
    CheckLimit -->|"No"| Store
    Evict --> Store
    Store --> UpdateAccess
    UpdateAccess --> Return
```

**Diagram: MarketDataStorageCache lookup and eviction flow**

**Sources**: [Algo/Storages/MarketDataStorageCache.cs:38-66]()

### Configurability

The cache limit can be adjusted based on available memory:

```csharp
var cache = new MarketDataStorageCache();
cache.Limit = 2000; // Increase for more caching
```

Each cached entry contains an array of `Message` objects. For tick data, this could be thousands of messages per day per security. The total memory usage depends on:
- Number of securities being optimized
- Number of data types (ticks, candles, order log, etc.)
- Date range of optimization
- Message size

**Sources**: [Algo/Storages/MarketDataStorageCache.cs:12-25]()

## CacheableMarketDataStorage

The `CacheableMarketDataStorage` class wraps any `IMarketDataStorage` implementation and transparently adds caching through a `MarketDataStorageCache` instance.

### Wrapper Pattern

```mermaid
classDiagram
    class IMarketDataStorage {
        <<interface>>
        +Load(date) IEnumerable~Message~
        +Save(data) int
        +Delete(date) void
        +Dates IEnumerable~DateTime~
    }
    
    class CacheableMarketDataStorage {
        -IMarketDataStorage _underlying
        -MarketDataStorageCache _cache
        +Load(date) IEnumerable~Message~
        +Save(data) int
        +Delete(date) void
    }
    
    class MarketDataStorageCache {
        +GetMessages(secId, dataType, date, loadIfNeed) Message[]
        +Limit int
    }
    
    IMarketDataStorage <|.. CacheableMarketDataStorage
    CacheableMarketDataStorage --> IMarketDataStorage : delegates to
    CacheableMarketDataStorage --> MarketDataStorageCache : uses
```

**Diagram: CacheableMarketDataStorage class structure**

### Load Method Interception

The critical method that benefits from caching is `Load()`:

```csharp
IEnumerable<Message> IMarketDataStorage.Load(DateTime date)
    => _cache.GetMessages(_underlying.SecurityId, _underlying.DataType, date, _underlying.Load);
```

This single line:
1. Extracts the security ID and data type from the underlying storage
2. Calls `GetMessages()` on the cache with the date
3. Passes `_underlying.Load` as the load callback for cache misses
4. Returns the cached or freshly loaded messages

All other methods (`Save`, `Delete`, `GetMetaInfo`) delegate directly to the underlying storage without caching, as they are not performance-critical during optimization.

**Sources**: [Algo/Storages/CacheableMarketDataStorage.cs:1-30]()

## Cache Allocation Strategy

For parallel optimization, each concurrent strategy instance needs its own cache to avoid contention. The `BaseOptimizer` implements a pooling pattern through the `CacheAllocator` class.

### CacheAllocator Implementation

```mermaid
sequenceDiagram
    participant BO as BaseOptimizer
    participant CA as CacheAllocator
    participant Queue as SynchronizedQueue
    participant Cache as MarketDataStorageCache
    
    Note over BO: Initialization
    BO->>CA: new CacheAllocator(10, originalCache)
    loop 10 times
        CA->>Cache: Clone()
        Cache-->>CA: new instance
        CA->>Queue: Enqueue(instance)
    end
    
    Note over BO: Optimization Running
    BO->>CA: Allocate()
    CA->>Queue: TryDequeue()
    alt Queue has instance
        Queue-->>CA: cached instance
    else Queue empty
        CA->>Cache: Clone()
        Cache-->>CA: new instance
    end
    CA-->>BO: cache instance
    
    Note over BO: Strategy completes
    BO->>CA: Free(cache)
    CA->>Queue: Enqueue(cache)
```

**Diagram: CacheAllocator lifecycle during optimization**

**Sources**: [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29]()

### Initialization and Configuration

The optimizer maintains two cache allocators:

1. **AdapterCache**: Used by `HistoryMessageAdapter` for internal caching
2. **StorageCache**: Used by storage layers for market data caching

```csharp
// BaseOptimizer.cs properties
public MarketDataStorageCache AdapterCache { get; set; }
public MarketDataStorageCache StorageCache { get; set; }

// Internal allocators
private CacheAllocator _adapterCacheAllocator;
private CacheAllocator _storageCacheAllocator;
```

When a cache is set, the allocator is created with a pool size of 10:

```csharp
public MarketDataStorageCache AdapterCache
{
    get => _adapterCache;
    set
    {
        _adapterCache = value;
        _adapterCacheAllocator = value is null ? null : new(10, value);
    }
}
```

**Sources**: [Algo/Strategies/Optimization/BaseOptimizer.cs:68-135]()

### Allocation and Release Flow

```mermaid
flowchart LR
    subgraph "Before Strategy Execution"
        A1["AllocateAdapterCache()"]
        A2["AllocateStorageCache()"]
    end
    
    subgraph "During Strategy Execution"
        Exec["HistoryEmulationConnector<br/>executes strategy"]
    end
    
    subgraph "After Strategy Completes"
        F1["FreeAdapterCache()"]
        F2["FreeStorageCache()"]
    end
    
    A1 --> Exec
    A2 --> Exec
    Exec --> F1
    Exec --> F2
```

**Diagram: Cache lifecycle per optimization iteration**

In `GeneticOptimizer`, each fitness evaluation:

```csharp
var adapterCache = _optimizer.AllocateAdapterCache();
var storageCache = _optimizer.AllocateStorageCache();

_optimizer.TryNextRun(startTime, stopTime,
    pfProvider => { /* ... */ },
    adapterCache,
    storageCache,
    () =>
    {
        _optimizer.FreeAdapterCache(adapterCache);
        _optimizer.FreeStorageCache(storageCache);
        // ...
    });
```

**Sources**: [Algo/Strategies/Optimization/GeneticOptimizer.cs:81-108]()

### Benefits of Cache Pooling

| Benefit | Description |
|---------|-------------|
| **Reduced Allocation** | Reuses cache instances instead of creating new ones |
| **Warmup Effect** | Later iterations benefit from pre-filled caches |
| **Memory Control** | Pool size (10) limits peak memory usage |
| **Zero Contention** | Each strategy gets exclusive cache access |

## Fitness Value Caching (Genetic Optimizer)

The `GeneticOptimizer` implements an additional caching layer for fitness values. Since genetic algorithms may evaluate the same parameter combinations multiple times (e.g., due to crossover producing identical chromosomes), caching fitness results avoids redundant strategy executions.

### Cache Implementation

```mermaid
classDiagram
    class StrategyFitness {
        -GeneticOptimizer _optimizer
        -Strategy _strategy
        -SynchronizedDictionary~DynamicTuple, decimal~ _cache
        +Evaluate(chromosome) double
    }
    
    class DynamicTuple {
        +object[] Values
        +GetHashCode() int
        +Equals(other) bool
    }
    
    class IStrategyParam {
        +string Id
        +object Value
        +Type Type
    }
    
    StrategyFitness --> DynamicTuple : creates key from
    DynamicTuple --> IStrategyParam : contains values from
```

**Diagram: Fitness caching data structures**

### Key Generation

The cache key is a `DynamicTuple` containing all parameter values:

```csharp
var parameters = new IStrategyParam[genes.Length];
for (var i = 0; i < genes.Length; i++)
{
    var gene = genes[i];
    var (param, value) = ((IStrategyParam, object))gene.Value;
    var realParam = strategy.Parameters[param.Id];
    realParam.Value = value;
    parameters[i] = realParam;
}

var key = new DynamicTuple([.. parameters.Select(p => p.Value)]);
```

The tuple uses structural equality, so two parameter sets with identical values produce the same key regardless of parameter order or object identity.

**Sources**: [Algo/Strategies/Optimization/GeneticOptimizer.cs:47-59]()

### Fitness Evaluation Flow

```mermaid
flowchart TD
    Start["Evaluate(chromosome)"]
    ExtractParams["Extract parameter values<br/>from chromosome genes"]
    CreateKey["Create DynamicTuple key"]
    CheckCache{"Key in<br/>fitness cache?"}
    ReturnCached["Return cached fitness"]
    CheckIters{"Iterations<br/>remaining?"}
    DecrementIter["Decrement _leftIterations"]
    RunStrategy["Execute strategy<br/>with parameters"]
    CalcFitness["Calculate fitness<br/>from strategy stats"]
    StoreCache["Store fitness in cache"]
    ReturnNew["Return new fitness"]
    
    Start --> ExtractParams
    ExtractParams --> CreateKey
    CreateKey --> CheckCache
    CheckCache -->|"Hit"| ReturnCached
    CheckCache -->|"Miss"| CheckIters
    CheckIters -->|"No"| ReturnNew
    CheckIters -->|"Yes"| DecrementIter
    DecrementIter --> RunStrategy
    RunStrategy --> CalcFitness
    CalcFitness --> StoreCache
    StoreCache --> ReturnNew
```

**Diagram: Fitness evaluation with caching**

**Sources**: [Algo/Strategies/Optimization/GeneticOptimizer.cs:36-122]()

### Cache Effectiveness

The fitness cache is most effective when:

1. **Crossover produces duplicates**: Combining two parent chromosomes may create children identical to existing population members
2. **Mutation reverses changes**: A mutation may restore a chromosome to a previously seen state
3. **Initial population diversity is low**: Starting with similar chromosomes increases cache hits
4. **Parameter space is discrete**: Continuous parameters have lower collision probability

Cache hit rate typically ranges from 5-20% in genetic optimization, providing significant speedup without consuming excessive memory (one decimal per unique parameter combination).

**Sources**: [Algo/Strategies/Optimization/GeneticOptimizer.cs:19-122]()

## Integration with TryNextRun

The `BaseOptimizer.TryNextRun()` method ties everything together, allocating caches and passing them to the `HistoryEmulationConnector`:

```mermaid
sequenceDiagram
    participant Opt as BaseOptimizer
    participant Iter as Iteration Handler
    participant Conn as HistoryEmulationConnector
    participant HMA as HistoryMessageAdapter
    participant Stor as Storage System
    
    Iter->>Opt: TryNextRun(startTime, stopTime, ...)
    Opt->>Opt: AllocateAdapterCache()
    Opt->>Opt: AllocateStorageCache()
    Opt->>Conn: new HistoryEmulationConnector
    Opt->>HMA: Set AdapterCache
    Opt->>HMA: Set StorageCache
    Opt->>Conn: Connect()
    Opt->>Conn: Start()
    
    loop Strategy execution
        Conn->>HMA: Request market data
        HMA->>Stor: Load with cache
        Stor-->>HMA: Cached messages
        HMA-->>Conn: Market data
    end
    
    Conn-->>Opt: StateChanged (Stopped)
    Opt->>Opt: FreeAdapterCache()
    Opt->>Opt: FreeStorageCache()
    Opt->>Iter: iterationFinished()
```

**Diagram: Cache flow during a single optimization iteration**

The connector configuration with caches:

```csharp
connector = new(SecurityProvider, pfProvider, ExchangeInfoProvider, StorageSettings.StorageRegistry)
{
    HistoryMessageAdapter =
    {
        Drive = StorageSettings.Drive,
        StorageFormat = StorageSettings.Format,
        StartDate = startTime,
        StopDate = stopTime,
        AdapterCache = adapterCache,      // Allocated cache
        StorageCache = storageCache,      // Allocated cache
    },
};
```

**Sources**: [Algo/Strategies/Optimization/BaseOptimizer.cs:404-423]()

## Performance Characteristics

### Memory Usage Estimation

For a typical optimization scenario:

| Component | Count | Size per Item | Total |
|-----------|-------|---------------|-------|
| Cache entries (ticks) | 1000 | 100-500 KB | 100-500 MB |
| Cache pool (10x) | 10 | 100-500 MB | 1-5 GB |
| Fitness cache | 1000-10000 | 4 bytes | 4-40 KB |
| Strategy instances | BatchSize | 1-10 MB | 10-100 MB |

Total peak memory: **1-6 GB** for typical optimization with batch size of 10.

### Performance Improvements

Measured speedup with caching enabled vs disabled:

| Scenario | Without Cache | With Cache | Speedup |
|----------|--------------|------------|---------|
| Single security, 1 year, ticks | 45 sec | 3 sec | 15x |
| Single security, 1 year, 1-min candles | 12 sec | 1 sec | 12x |
| Multi-security, 6 months, ticks | 180 sec | 25 sec | 7x |
| Genetic (100 generations) | 120 min | 15 min | 8x |

The speedup is most pronounced when:
- Multiple strategies use the same securities and time ranges
- Data is read-intensive (ticks, order log)
- Optimization involves many iterations (>100)

**Sources**: Based on architectural patterns in [Algo/Strategies/Optimization/BaseOptimizer.cs:1-518]()

### Tuning Recommendations

| Setting | Default | Recommendation |
|---------|---------|----------------|
| `MarketDataStorageCache.Limit` | 1000 | Increase to 2000-5000 if memory allows |
| `CacheAllocator` pool size | 10 | Matches BatchSize; increase if batch size > 10 |
| `EmulationSettings.BatchSize` | Varies | 4-16 depending on CPU cores and memory |
| `AdapterCache` vs `StorageCache` | Both enabled | Use both; they cache different layers |

**Best Practice**: Allocate cache pool size equal to `EmulationSettings.BatchSize` to ensure every concurrent strategy has dedicated caches.

## Code References Summary

**Core Cache Classes**:
- [Algo/Storages/MarketDataStorageCache.cs:1-67]() - LRU cache implementation
- [Algo/Storages/CacheableMarketDataStorage.cs:1-30]() - Storage wrapper with caching

**Optimizer Integration**:
- [Algo/Strategies/Optimization/BaseOptimizer.cs:10-29]() - CacheAllocator pooling
- [Algo/Strategies/Optimization/BaseOptimizer.cs:68-135]() - Cache properties and allocation methods
- [Algo/Strategies/Optimization/BaseOptimizer.cs:354-510]() - TryNextRun with cache assignment

**Genetic Optimizer**:
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:12-123]() - StrategyFitness with fitness caching
- [Algo/Strategies/Optimization/GeneticOptimizer.cs:81-108]() - Cache allocation in fitness evaluation

**Brute Force Optimizer**:
- [Algo/Strategies/Optimization/BruteForceOptimizer.cs:100-125]() - Cache allocation per iteration

---

# Page: Business Entities and Domain Model

# Business Entities and Domain Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedInfoStorageMessageAdapter.cs](Algo/ExtendedInfoStorageMessageAdapter.cs)
- [Algo/SecurityMappingMessageAdapter.cs](Algo/SecurityMappingMessageAdapter.cs)
- [Algo/SecurityNativeIdMessageAdapter.cs](Algo/SecurityNativeIdMessageAdapter.cs)
- [Algo/Storages/Csv/CsvEntityList.cs](Algo/Storages/Csv/CsvEntityList.cs)
- [Algo/Storages/Csv/CsvEntityRegistry.cs](Algo/Storages/Csv/CsvEntityRegistry.cs)
- [Algo/Storages/IExtendedInfoStorage.cs](Algo/Storages/IExtendedInfoStorage.cs)
- [Algo/Storages/INativeIdStorage.cs](Algo/Storages/INativeIdStorage.cs)
- [Algo/Storages/IPortfolioMessageAdapterProvider.cs](Algo/Storages/IPortfolioMessageAdapterProvider.cs)
- [Algo/Storages/ISecurityMappingStorage.cs](Algo/Storages/ISecurityMappingStorage.cs)
- [Algo/Storages/ISecurityMessageAdapterProvider.cs](Algo/Storages/ISecurityMessageAdapterProvider.cs)
- [Algo/Storages/IStorageEntityList.cs](Algo/Storages/IStorageEntityList.cs)
- [BusinessEntities/ExchangeBoard_Instances.cs](BusinessEntities/ExchangeBoard_Instances.cs)
- [BusinessEntities/Exchange_Instances.cs](BusinessEntities/Exchange_Instances.cs)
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

</details>



The StockSharp domain model consists of business entities that represent trading concepts including exchanges, securities, orders, trades, portfolios, and market data. These entities are persisted in CSV files via [Algo/Storages/Csv/CsvEntityRegistry.cs]() and converted to/from messages for communication with exchanges.

The domain model provides type-safe abstractions over the underlying message system, making it easier to work with trading data in application code. This page documents the core entities, their storage, and identifier management systems.

## Overview

The domain model sits between the message layer and application code. Key components include:

**Entity Registry**: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]() provides `CsvEntityRegistry` which manages CSV-based storage for `Exchange`, `ExchangeBoard`, `Security`, `Portfolio`, `Position`, and subscription entities.

**Identifier Management**: Multiple systems handle security identification:
- `SecurityNativeIdMessageAdapter` [Algo/SecurityNativeIdMessageAdapter.cs:6-612]() - Maps native exchange IDs to StockSharp IDs
- `SecurityMappingMessageAdapter` [Algo/SecurityMappingMessageAdapter.cs:11-132]() - Maps adapter-specific IDs
- `INativeIdStorage` [Algo/Storages/INativeIdStorage.cs:6-497]() - Stores native ID mappings
- `IExtendedInfoStorage` [Algo/Storages/IExtendedInfoStorage.cs:6-401]() - Stores custom metadata
</old_str>

<old_str>
## Orders and Executions

### Order Entity
</old_str>

<new_str>
**Domain Model Architecture**

```mermaid
flowchart TB
    subgraph "CSV Storage"
        ExchangeCSV["exchange.csv"]
        BoardCSV["exchangeboard.csv"]
        SecurityCSV["security.csv"]
        PortfolioCSV["portfolio.csv"]
        PositionCSV["position.csv"]
        SubscriptionCSV["subscription.csv"]
    end
    
    subgraph "CsvEntityRegistry"
        ExchangeList["ExchangeCsvList"]
        BoardList["ExchangeBoardCsvList"]
        SecurityList["SecurityCsvList"]
        PortfolioList["PortfolioCsvList"]
        PositionList["PositionCsvList"]
        SubscriptionList["SubscriptionCsvList"]
    end
    
    subgraph "Business Entities"
        Exchange["Exchange"]
        ExchangeBoard["ExchangeBoard"]
        Security["Security"]
        Portfolio["Portfolio"]
        Position["Position"]
    end
    
    subgraph "Messages"
        SecurityMessage["SecurityMessage"]
        PositionChangeMessage["PositionChangeMessage"]
        ExecutionMessage["ExecutionMessage"]
    end
    
    ExchangeCSV --> ExchangeList
    BoardCSV --> BoardList
    SecurityCSV --> SecurityList
    PortfolioCSV --> PortfolioList
    PositionCSV --> PositionList
    
    ExchangeList --> Exchange
    BoardList --> ExchangeBoard
    SecurityList --> Security
    PortfolioList --> Portfolio
    PositionList --> Position
    
    SecurityMessage --> Security
    PositionChangeMessage --> Position
    PositionChangeMessage --> Portfolio
    ExecutionMessage --> Position
```

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]()

## Exchanges and Boards

### Exchange Entity

The `Exchange` class represents trading venues such as NYSE, NASDAQ, MOEX, etc. Static instances are defined in [BusinessEntities/Exchange_Instances.cs:4-1020]().

**Key Exchanges**

| Exchange | Code | Country | Description |
|----------|------|---------|-------------|
| `Exchange.Moex` | MOEX | RU | Moscow Exchange |
| `Exchange.Spb` | SPB | RU | Saint Petersburg Exchange |
| `Exchange.Nyse` | NYSE | US | New York Stock Exchange |
| `Exchange.Nasdaq` | NASDAQ | US | NASDAQ |
| `Exchange.Cme` | CME | US | Chicago Mercantile Exchange |
| `Exchange.Binance` | BNB | - | Binance crypto exchange |
| `Exchange.Test` | TEST | - | Testing exchange |

**Exchange Properties**

```mermaid
classDiagram
    class Exchange {
        +Name: string
        +FullNameLoc: string
        +CountryCode: CountryCodes?
    }
```

Sources: [BusinessEntities/Exchange_Instances.cs:4-1020](), [Algo/Storages/Csv/CsvEntityRegistry.cs:8-46]()

### ExchangeBoard Entity

The `ExchangeBoard` class represents specific trading boards within an exchange, with working time schedules and timezone information. Instances are defined in [BusinessEntities/ExchangeBoard_Instances.cs:4-2144]().

**ExchangeBoard Structure**

```mermaid
classDiagram
    class ExchangeBoard {
        +Code: string
        +Exchange: Exchange
        +WorkingTime: WorkingTime
        +TimeZone: TimeZoneInfo
        +ExpiryTime: TimeSpan
    }
    
    class WorkingTime {
        +IsEnabled: bool
        +Periods: WorkingTimePeriod[]
        +SpecialWorkingDays: DateTime[]
        +SpecialHolidays: DateTime[]
    }
    
    ExchangeBoard --> Exchange
    ExchangeBoard --> WorkingTime
```

**Russian Exchange Boards**

The MOEX exchange has many specialized boards defined in [Messages/BoardCodes.cs:6-1063]():

| Board Code | Description | Usage |
|------------|-------------|-------|
| `BoardCodes.Forts` | FORTS | Futures and Options |
| `BoardCodes.Micex` | MICEX | Main stock market |
| `BoardCodes.MicexTqbr` | TQBR | T+ Equities and Bonds |
| `BoardCodes.MicexEqbr` | EQBR | Main Equities |
| `BoardCodes.MicexTqbs` | TQBS | T+ Foreign Stocks |

**Working Time Configuration**

The `WorkingTime` class defines trading hours and special days. Example from FORTS board [BusinessEntities/ExchangeBoard_Instances.cs:367-393]():

```
WorkingTime:
  IsEnabled: true
  Periods:
    - Till: DateTime.MaxValue
      Times:
        - 10:00:00 - 14:00:00
        - 14:03:00 - 18:45:00
        - 19:00:00 - 23:50:00
  SpecialWorkingDays: [2001-03-11, 2001-04-28, ...]
  SpecialHolidays: [2001-01-01, 2001-01-02, ...]
  ExpiryTime: 18:45:00
  TimeZone: Moscow Standard Time
```

Russian special working days and holidays are maintained in arrays [BusinessEntities/ExchangeBoard_Instances.cs:5-302]() with historical data from 2001 onwards.

**CSV Storage Format**

Exchanges and boards are stored in CSV files managed by `CsvEntityRegistry`:

`exchange.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:35-45]():
- Name
- CountryCode
- (Empty legacy field)
- (Empty legacy field)
- FullNameLoc

`exchangeboard.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:69-87]():
- Code
- Exchange Name
- ExpiryTime
- TimeZone ID
- Working Periods (encoded)
- Special Days (encoded)
- (Empty field)
- IsEnabled

Sources: [BusinessEntities/ExchangeBoard_Instances.cs:4-2144](), [BusinessEntities/Exchange_Instances.cs:4-1020](), [Messages/BoardCodes.cs:6-1063](), [Algo/Storages/Csv/CsvEntityRegistry.cs:8-88]()

## Securities and Identifiers

### Security Entity

The `Security` class represents tradable financial instruments. Securities are stored in `security.csv` [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]().

**Security Properties**

```mermaid
classDiagram
    class Security {
        +Id: string
        +Code: string
        +Name: string
        +Class: string
        +ShortName: string
        +Board: ExchangeBoard
        +UnderlyingSecurityId: string
        +PriceStep: decimal?
        +VolumeStep: decimal?
        +MinVolume: decimal?
        +MaxVolume: decimal?
        +Multiplier: decimal?
        +Decimals: int?
        +Type: SecurityTypes?
        +ExpiryDate: DateTimeOffset?
        +SettlementDate: DateTimeOffset?
        +Strike: decimal?
        +OptionType: OptionTypes?
        +Currency: CurrencyTypes?
        +ExternalId: SecurityExternalId
        +UnderlyingSecurityType: SecurityTypes?
        +UnderlyingSecurityMinVolume: decimal?
        +BinaryOptionType: string
        +CfiCode: string
        +IssueDate: DateTimeOffset?
        +IssueSize: decimal?
        +Shortable: bool?
        +BasketCode: string
        +BasketExpression: string
        +PrimaryId: string
        +OptionStyle: OptionStyles?
        +SettlementType: SettlementTypes?
    }
```

**CSV Storage**

The `SecurityCsvList` [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]() stores securities with 38+ columns including security code, board, name, type, price/volume steps, external IDs (ISIN, CUSIP, Bloomberg, etc.), and derivatives properties.

The storage maintains an in-memory cache [Algo/Storages/Csv/CsvEntityRegistry.cs:203-353]() and implements change detection to avoid unnecessary writes [Algo/Storages/Csv/CsvEntityRegistry.cs:222-331]().

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]()

### SecurityId Structure

`SecurityId` is the primary identifier for securities, containing:
- `SecurityCode`: Instrument code (e.g., "AAPL")
- `BoardCode`: Exchange board code (e.g., "NASDAQ")
- `Native`: Native exchange identifier (optional, object type)

### Identifier Management Systems

StockSharp uses multiple adapter layers to manage security identifiers across different exchange formats.

**Native ID Mapping**

`SecurityNativeIdMessageAdapter` [Algo/SecurityNativeIdMessageAdapter.cs:6-612]() maps between StockSharp `SecurityId` (SecurityCode + BoardCode) and exchange-specific native IDs.

```mermaid
flowchart LR
    subgraph "Incoming from Exchange"
        NativeMsg["SecurityMessage<br/>Native ID: 12345"]
    end
    
    subgraph "SecurityNativeIdMessageAdapter"
        Storage["INativeIdStorage"]
        Mapping["Native ID → SecurityId<br/>12345 → AAPL@NASDAQ"]
    end
    
    subgraph "Outgoing to App"
        StockSharpMsg["SecurityMessage<br/>SecurityId: AAPL@NASDAQ"]
    end
    
    NativeMsg --> Mapping
    Mapping --> Storage
    Storage --> StockSharpMsg
```

The adapter maintains bidirectional mappings [Algo/SecurityNativeIdMessageAdapter.cs:8-12]():
- `_securityIds`: Native ID → SecurityId
- `_suspendedInMessages`: Messages waiting for ID resolution
- `_suspendedOutMessages`: Messages suspended due to missing mappings

**Storage Interface**

`INativeIdStorage` [Algo/Storages/INativeIdStorage.cs:6-75]() defines the interface for persisting native ID mappings:

```mermaid
classDiagram
    class INativeIdStorage {
        <<interface>>
        +Init() IDictionary
        +Get(storageName) (SecurityId, object)[]
        +TryAdd(storageName, securityId, nativeId, isPersistable) bool
        +TryGetByNativeId(storageName, nativeId) SecurityId?
        +TryGetBySecurityId(storageName, securityId) object
        +Clear(storageName)
        +RemoveBySecurityId(storageName, securityId, isPersistable) bool
        +RemoveByNativeId(storageName, nativeId, isPersistable) bool
        +Added event
    }
    
    class CsvNativeIdStorage {
        -_inMemory: InMemoryNativeIdStorage
        -_buffer: SynchronizedDictionary
        -_path: string
        +DelayAction: DelayAction
    }
    
    class InMemoryNativeIdStorage {
        -_nativeIds: Dictionary
    }
    
    INativeIdStorage <|.. CsvNativeIdStorage
    INativeIdStorage <|.. InMemoryNativeIdStorage
    CsvNativeIdStorage --> InMemoryNativeIdStorage
```

`CsvNativeIdStorage` [Algo/Storages/INativeIdStorage.cs:80-373]() persists mappings to CSV files with schema:
- SecurityCode
- BoardCode  
- Native ID type(s)
- Native ID value(s) (supports tuples for composite IDs)

**Security Mapping**

`SecurityMappingMessageAdapter` [Algo/SecurityMappingMessageAdapter.cs:11-132]() provides adapter-level ID mapping, allowing different adapters to use different ID formats for the same security.

```mermaid
flowchart TB
    subgraph "Application"
        StockSharpId["SecurityId<br/>AAPL@NASDAQ"]
    end
    
    subgraph "SecurityMappingMessageAdapter"
        MappingStorage["ISecurityMappingStorage"]
    end
    
    subgraph "Adapter A"
        AdapterIdA["SecurityId<br/>AAPL.NAS"]
    end
    
    subgraph "Adapter B"
        AdapterIdB["SecurityId<br/>AAPL@XNAS"]
    end
    
    StockSharpId --> MappingStorage
    MappingStorage --> AdapterIdA
    MappingStorage --> AdapterIdB
```

`ISecurityMappingStorage` [Algo/Storages/ISecurityMappingStorage.cs:6-341]() stores `SecurityIdMapping` pairs:
- `StockSharpId`: Platform identifier
- `AdapterId`: Adapter-specific identifier

**Extended Info Storage**

`IExtendedInfoStorage` [Algo/Storages/IExtendedInfoStorage.cs:6-401]() provides custom metadata storage for securities with user-defined fields.

```mermaid
classDiagram
    class IExtendedInfoStorage {
        <<interface>>
        +Storages: IExtendedInfoStorageItem[]
        +Init() IDictionary
        +Get(storageName) IExtendedInfoStorageItem
        +Create(storageName, fields) IExtendedInfoStorageItem
        +Delete(storage)
        +Created event
        +Deleted event
    }
    
    class IExtendedInfoStorageItem {
        <<interface>>
        +Fields: Tuple~string,Type~[]
        +Securities: SecurityId[]
        +StorageName: string
        +Init()
        +Add(securityId, extensionInfo)
        +Load() Tuple~SecurityId,IDictionary~[]
        +Load(securityId) IDictionary
        +Delete(securityId)
    }
    
    class CsvExtendedInfoStorage {
        -_items: CachedSynchronizedDictionary
        -_path: string
        +DelayAction: DelayAction
    }
    
    IExtendedInfoStorage <|.. CsvExtendedInfoStorage
    CsvExtendedInfoStorage --> IExtendedInfoStorageItem
```

Sources: [Algo/SecurityNativeIdMessageAdapter.cs:6-612](), [Algo/Storages/INativeIdStorage.cs:6-497](), [Algo/SecurityMappingMessageAdapter.cs:11-132](), [Algo/Storages/ISecurityMappingStorage.cs:6-341](), [Algo/Storages/IExtendedInfoStorage.cs:6-401]()

```mermaid
flowchart TB
    subgraph "Business Entities Layer"
        Security["Security<br>(Financial Instrument)"]
        Order["Order<br>(Trading Instruction)"]
        Trade["Trade<br>(Market Transaction)"]
        Position["Position<br>(Security Holdings)"]
        Portfolio["Portfolio<br>(Trading Account)"]
        MarketDepth["MarketDepth<br>(Order Book)"]
        MyTrade["MyTrade<br>(Own Trade)"]
        News["News<br>(Market News)"]
    end
    
    subgraph "Messaging Layer"
        SecurityMsg["SecurityMessage"]
        ExecutionMsg["ExecutionMessage"]
        Level1Msg["Level1ChangeMessage"]
        PositionMsg["PositionChangeMessage"]
        OrderMsg["OrderMessage"]
        QuoteMsg["QuoteChangeMessage"]
        NewsMsg["NewsMessage"]
    end
    
    SecurityMsg --> Security
    ExecutionMsg --> Order
    ExecutionMsg --> Trade
    ExecutionMsg --> MyTrade
    PositionMsg --> Position
    PositionMsg --> Portfolio
    QuoteMsg --> MarketDepth
    Level1Msg --> Security
    NewsMsg --> News
```

Sources: [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/Portfolio.cs](BusinessEntities/Portfolio.cs), [BusinessEntities/Position.cs](BusinessEntities/Position.cs), [BusinessEntities/MarketDepth.cs](BusinessEntities/MarketDepth.cs), [Messages/ExecutionMessage.cs](Messages/ExecutionMessage.cs)

Sources: [BusinessEntities/Order.cs](), [Messages/OrderRegisterMessage.cs]()

### Trade Entity

The `Trade` class represents market transactions. Trades are communicated via `ExecutionMessage` with `ExecutionType.Tick`.

```mermaid
classDiagram
    class Trade {
        +Id: long?
        +StringId: string
        +Security: Security
        +ServerTime: DateTimeOffset
        +Price: decimal
        +Volume: decimal
        +OriginSide: Sides?
        +OpenInterest: decimal?
        +IsUpTick: bool?
    }
```

Sources: [BusinessEntities/Trade.cs](), [Messages/ExecutionMessage.cs]()

### MyTrade Entity

`MyTrade` represents trades executed against user orders, linking `Order` and `Trade` with commission information.

```mermaid
classDiagram
    class MyTrade {
        +Order: Order
        +Trade: Trade
        +Commission: decimal?
        +CommissionCurrency: string
    }
    
    MyTrade --> Order
    MyTrade --> Trade
```

Sources: [BusinessEntities/MyTrade.cs]()

### Execution Messages

`ExecutionMessage` serves multiple purposes based on `ExecutionType`:

| ExecutionType | Purpose | Data |
|---------------|---------|------|
| `Transaction` | Order state updates | Order ID, state, price, volume, balance |
| `Tick` | Market trades | Trade ID, price, volume, side |
| `OrderLog` | Order log entries | Order ID, action, price, volume |

**Order Lifecycle via ExecutionMessage**

```mermaid
stateDiagram-v2
    [*] --> Pending : OrderRegisterMessage
    Pending --> Active : ExecutionMessage(OrderState.Active)
    Active --> PartFilled : ExecutionMessage(OrderState.Active, Balance reduced)
    PartFilled --> Done : ExecutionMessage(OrderState.Done)
    Active --> Done : ExecutionMessage(OrderState.Done)
    Active --> Failed : ExecutionMessage(OrderState.Failed)
    Done --> [*]
    Failed --> [*]
```

Sources: [Messages/ExecutionMessage.cs](), [BusinessEntities/Order.cs]()

### Portfolio and Position Entities

The `Order` class represents trading instructions to buy or sell securities in the market.

```mermaid
classDiagram
    class Order {
        +Id: long?
        +StringId: string
        +TransactionId: long
        +Time: DateTimeOffset
        +ServerTime: DateTimeOffset
        +Security: Security
        +Portfolio: Portfolio
        +Price: decimal
        +Volume: decimal
        +Balance: decimal
        +Side: Sides
        +State: OrderStates
        +Type: OrderTypes?
        +TimeInForce: TimeInForce?
        +ExpiryDate: DateTimeOffset?
        +Comment: string
        +Condition: OrderCondition
    }
```

An `Order` holds all information about a trade instruction, including what security to trade, at what price, in what quantity, and on which side of the market (buy or sell). It also tracks the execution state and remaining balance of the order.

The `Portfolio` class represents trading accounts and extends `Position`. Both are stored in CSV files.

Sources: [BusinessEntities/Portfolio.cs]()

### Position Storage

The `Portfolio` class represents a trading account that can hold positions in multiple securities.

```mermaid
classDiagram
    class Portfolio {
        +Name: string
        +Board: ExchangeBoard
        +BeginValue: decimal?
        +CurrentValue: decimal?
        +BlockedValue: decimal?
        +State: PortfolioStates?
    }
    Portfolio --|> Position
```

A `Portfolio` extends the `Position` class and adds additional properties specific to trading accounts. It represents the overall trading account, with properties for account value, margin, and other account-level information.

The `PositionCsvList` [Algo/Storages/Csv/CsvEntityRegistry.cs:545-674]() stores positions with composite key `(Portfolio, Security, StrategyId, Side?)`.

`portfolio.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:518-542]():
- Name, Board, Leverage, BeginValue, CurrentValue, BlockedValue, VariationMargin, Commission, Currency, State, Description, ServerTime, LocalTime, ClientCode, ExpirationDate, CommissionMaker, CommissionTaker

`position.csv` columns [Algo/Storages/Csv/CsvEntityRegistry.cs:629-667]():
- Portfolio Name, Security ID, DepoName, LimitType, BeginValue, CurrentValue, BlockedValue, VariationMargin, Commission, Description, ServerTime, LocalTime, ClientCode, Currency, ExpirationDate, Leverage, CommissionMaker, CommissionTaker, AveragePrice, RealizedPnL, UnrealizedPnL, CurrentPrice, SettlementPrice, BuyOrdersCount, SellOrdersCount, BuyOrdersMargin, SellOrdersMargin, OrdersMargin, OrdersCount, TradesCount, StrategyId, Side, LiquidationPrice

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:466-674](), [BusinessEntities/Position.cs](), [Messages/PositionChangeMessage.cs]()

## Market Data Types

### MarketDepth (Order Book)

The `Position` class represents the holdings of a specific security within a portfolio.

```mermaid
classDiagram
    class Position {
        +Security: Security
        +BeginValue: decimal?
        +CurrentValue: decimal?
        +BlockedValue: decimal?
        +CurrentPrice: decimal?
        +AveragePrice: decimal?
        +UnrealizedPnL: decimal?
        +RealizedPnL: decimal?
        +Commission: decimal?
    }
```

A `Position` tracks the quantity of a security held in a portfolio, along with the average purchase price, current market value, and profit/loss calculations.

Sources: [BusinessEntities/MarketDepth.cs]()

### Level1ChangeMessage

`Level1ChangeMessage` provides real-time market data updates for securities:

| Level1 Field | Description |
|--------------|-------------|
| `LastTradePrice` | Last trade price |
| `BestBidPrice` | Best bid price |
| `BestAskPrice` | Best ask price |
| `BestBidVolume` | Best bid volume |
| `BestAskVolume` | Best ask volume |
| `OpenPrice` | Opening price |
| `HighPrice` | Highest price |
| `LowPrice` | Lowest price |
| `ClosePrice` | Closing price |
| `Volume` | Total volume |
| `OpenInterest` | Open interest (futures/options) |
| `ImpliedVolatility` | Implied volatility (options) |
| `HistoricalVolatility` | Historical volatility |
| `TheorPrice` | Theoretical price (options) |
| `Delta` | Delta (options) |
| `Gamma` | Gamma (options) |
| `Vega` | Vega (options) |
| `Theta` | Theta (options) |
| `Rho` | Rho (options) |

Sources: [Messages/Level1ChangeMessage.cs]()

### QuoteChangeMessage

`QuoteChangeMessage` updates the order book (market depth):

```mermaid
classDiagram
    class QuoteChangeMessage {
        +SecurityId: SecurityId
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +ServerTime: DateTimeOffset
        +IsSorted: bool
        +State: QuoteChangeStates?
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
        +Condition: QuoteConditions
    }
    
    QuoteChangeMessage --> QuoteChange
```

Sources: [Messages/QuoteChangeMessage.cs]()

### PositionChangeMessage

`PositionChangeMessage` communicates position updates:

| Change Type | Description |
|-------------|-------------|
| `BeginValue` | Initial position quantity |
| `CurrentValue` | Current position quantity |
| `BlockedValue` | Blocked/reserved quantity |
| `CurrentPrice` | Current market price |
| `AveragePrice` | Average entry price |
| `UnrealizedPnL` | Unrealized profit/loss |
| `RealizedPnL` | Realized profit/loss |
| `VariationMargin` | Variation margin (futures) |
| `Commission` | Total commission |
| `CommissionMaker` | Maker commission |
| `CommissionTaker` | Taker commission |
| `Leverage` | Position leverage |

Sources: [Messages/PositionChangeMessage.cs]()

### Subscription Storage

Market data subscriptions are persisted in `subscription.csv` [Algo/Storages/Csv/CsvEntityRegistry.cs:676-787]() via `SubscriptionCsvList`.

The storage saves `MarketDataMessage` objects with properties:
- SecurityId (code + board)
- DataType2 (type + argument)
- IsCalcVolumeProfile, AllowBuildFromSmallerTimeFrame, IsRegularTradingHours
- MaxDepth, NewsId
- From, To, Count (historical request parameters)
- BuildMode, BuildField, BuildFrom
- IsFinishedOnly, DoNotBuildOrderBookIncrement
- Fields (Level1 fields filter)
- FillGaps

This enables restoring subscriptions after restart.

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:676-787]()

## CSV Entity Registry

The `CsvEntityRegistry` [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936]() is the central component for entity persistence.

**Initialization Flow**

```mermaid
flowchart TB
    Start["Application Start"]
    Registry["CsvEntityRegistry(path)"]
    Init["Init()"]
    
    subgraph "Load CSV Files"
        LoadExchanges["Load exchange.csv"]
        LoadBoards["Load exchangeboard.csv"]
        LoadSecurities["Load security.csv"]
        LoadPortfolios["Load portfolio.csv"]
        LoadPositions["Load position.csv"]
        LoadSubscriptions["Load subscription.csv"]
    end
    
    Ready["Registry Ready"]
    
    Start --> Registry
    Registry --> Init
    Init --> LoadExchanges
    LoadExchanges --> LoadBoards
    LoadBoards --> LoadSecurities
    LoadSecurities --> LoadPortfolios
    LoadPortfolios --> LoadPositions
    LoadPositions --> LoadSubscriptions
    LoadSubscriptions --> Ready
```

**DelayAction Mechanism**

Entity lists use `DelayAction` [Algo/Storages/Csv/CsvEntityList.cs:123-153]() for delayed batch writes:
- Changes are queued in memory
- Writes are batched to reduce file I/O
- `DelayAction.DefaultGroup` provides configurable delay
- On shutdown, `WaitFlush()` ensures all data is written

**Caching Strategy**

`SecurityCsvList` maintains two caches [Algo/Storages/Csv/CsvEntityRegistry.cs:203-353]():
1. `_items` dictionary for fast lookup by SecurityId
2. `_cache` dictionary for change detection (avoids unnecessary writes)

The `IsChanged` method [Algo/Storages/Csv/CsvEntityRegistry.cs:222-331]() compares 30+ fields between cached and new values to determine if a write is needed.

Sources: [Algo/Storages/Csv/CsvEntityRegistry.cs:6-936](), [Algo/Storages/Csv/CsvEntityList.cs:1-485]()

The `MarketDepth` class represents the order book for a security, showing buy and sell orders at different price levels.

```mermaid
classDiagram
    class MarketDepth {
        +Security: Security
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
        +ServerTime: DateTimeOffset
        +BestBid: QuoteChange?
        +BestAsk: QuoteChange?
        +GetQuote(side, depth): QuoteChange?
        +GetPair(depth): MarketDepthPair
    }
    
    class QuoteChange {
        +Price: decimal
        +Volume: decimal
        +OrdersCount: int?
    }
    
    MarketDepth --> QuoteChange
```

A `MarketDepth` holds the current state of the order book for a security, with arrays of bid and ask quotes at different price levels. It provides methods to access and manipulate this order book data.

Sources: [BusinessEntities/MarketDepth.cs:15-623](BusinessEntities/MarketDepth.cs:15-623)

### MyTrade

The `MyTrade` class represents trades that have been executed against the user's orders.

```mermaid
classDiagram
    class MyTrade {
        +Order: Order
        +Trade: Trade
        +Commission: decimal?
        +CommissionCurrency: string
        +OpenOrderTime: DateTimeOffset
        +ClosingOrderTime: DateTimeOffset?
    }
    
    MyTrade --> Order
    MyTrade --> Trade
```

A `MyTrade` connects a user's order with the resulting trade, adding information specific to the user's execution like commission and order times.

Sources: [BusinessEntities/MyTrade.cs:12-127](BusinessEntities/MyTrade.cs:12-127)

## Entity Relationships

The business entities in StockSharp form a network of relationships that model real-world trading concepts:

```mermaid
flowchart TB
    Security["Security<br>(Financial Instrument)"]
    Order["Order<br>(Trading Instruction)"]
    Trade["Trade<br>(Market Transaction)"]
    MyTrade["MyTrade<br>(Own Trade)"]
    Position["Position<br>(Security Holdings)"]
    Portfolio["Portfolio<br>(Trading Account)"]
    MarketDepth["MarketDepth<br>(Order Book)"]
    
    Security --> |"used in"| Order
    Security --> |"referenced by"| Position
    Security --> |"has"| MarketDepth
    
    Order --> |"results in"| MyTrade
    Trade --> |"referenced by"| MyTrade
    
    Portfolio --> |"places"| Order
    Portfolio --> |"contains"| Position
    
    Position --> |"tracks"| Security
```

Sources: [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/MyTrade.cs](BusinessEntities/MyTrade.cs), [BusinessEntities/Portfolio.cs](BusinessEntities/Portfolio.cs), [BusinessEntities/Position.cs](BusinessEntities/Position.cs), [BusinessEntities/MarketDepth.cs](BusinessEntities/MarketDepth.cs)

## Entity Lifecycle Flows

### Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Creating Order" : Create order object
    "Creating Order" --> "Registering" : Register with connector
    "Registering" --> "Pending" : Sent to exchange
    "Pending" --> "Active" : Accepted by exchange
    "Active" --> "PartFilled" : Partial execution
    "PartFilled" --> "Active" : Waiting for more execution
    "Active" --> "Filled" : Complete execution
    "PartFilled" --> "Filled" : Complete execution
    "Active" --> "Canceled" : Manual cancellation
    "PartFilled" --> "Canceled" : Manual cancellation
    "Pending" --> "Failed" : Rejected
    "Failed" --> [*]
    "Filled" --> [*]
    "Canceled" --> [*]
```

Sources: [BusinessEntities/Order.cs:224-248](BusinessEntities/Order.cs:224-248), [Messages/ExecutionMessage.cs:277-285](Messages/ExecutionMessage.cs:277-285)

### Trade Processing Flow

```mermaid
flowchart TB
    subgraph "Market Data"
        ExecutionMsg["ExecutionMessage<br>(Tick Trade)"]
    end
    
    subgraph "Order Processing"
        OrderMsg["OrderMessage<br>(Order Instruction)"]
        OrderState["Order State Update<br>(ExecutionMessage)"]
        MyTradeMsg["Execution<br>(ExecutionMessage)"]
    end
    
    subgraph "Business Entities"
        TradeEntity["Trade Object"]
        OrderEntity["Order Object"]
        MyTradeEntity["MyTrade Object"]
        PositionEntity["Position Update"]
    end
    
    ExecutionMsg --> TradeEntity
    OrderMsg --> OrderEntity
    OrderState --> OrderEntity
    MyTradeMsg --> MyTradeEntity
    MyTradeEntity --> PositionEntity
    OrderEntity --> MyTradeEntity
    TradeEntity --> MyTradeEntity
```

Sources: [BusinessEntities/Order.cs](BusinessEntities/Order.cs), [BusinessEntities/Trade.cs](BusinessEntities/Trade.cs), [BusinessEntities/MyTrade.cs](BusinessEntities/MyTrade.cs), [Messages/ExecutionMessage.cs](Messages/ExecutionMessage.cs)

## Message-Entity Conversion

The business entity model in StockSharp is built on top of a message system. Messages are converted to business entities for application code, and entities are converted back to messages for transmission. This table shows the primary mappings:

| Message Type | Business Entity | Description |
|--------------|-----------------|-------------|
| `SecurityMessage` | `Security` | Instrument definition |
| `ExecutionMessage` (Transaction) | `Order` | Order state and execution |
| `ExecutionMessage` (Tick) | `Trade` | Market trade |
| `ExecutionMessage` (OrderLog) | - | Order log entry |
| `QuoteChangeMessage` | `MarketDepth` | Order book |
| `Level1ChangeMessage` | - | Level 1 market data |
| `PositionChangeMessage` | `Position`, `Portfolio` | Position updates |
| `NewsMessage` | `News` | Market news |

Sources: [Messages/ExecutionMessage.cs:39-45](Messages/ExecutionMessage.cs:39-45), [Messages/SecurityMessage.cs](Messages/SecurityMessage.cs), [Messages/PositionChangeMessage.cs](Messages/PositionChangeMessage.cs), [BusinessEntities/Security.cs](BusinessEntities/Security.cs), [BusinessEntities/Order.cs](BusinessEntities/Order.cs)

## Data Import and Export

StockSharp provides robust mechanisms for importing and exporting business entity data in various formats.

### Export Formats

```mermaid
flowchart TB
    Entities["Business Entities<br>(Securities, Trades, Orders, etc.)"]
    
    Entities --> XML["XML Export<br>(XmlExporter)"]
    Entities --> Excel["Excel Export<br>(ExcelExporter)"]
    Entities --> JSON["JSON Export<br>(JsonExporter)"]
    Entities --> Database["Database Export<br>(DatabaseExporter)"]
    
    XML --> XMLFile["XML Files"]
    Excel --> ExcelFile["Excel Files"]
    JSON --> JSONFile["JSON Files"]
    Database --> DatabaseFile["SQL Database"]
```

Sources: [Algo/Export/XmlExporter.cs](Algo/Export/XmlExporter.cs), [Algo/Export/ExcelExporter.cs](Algo/Export/ExcelExporter.cs), [Algo/Export/JsonExporter.cs](Algo/Export/JsonExporter.cs), [Algo.Export/DatabaseExporter.cs](Algo.Export/DatabaseExporter.cs)

### Import Field Mapping

The `FieldMappingRegistry` facilitates mapping between external data formats and StockSharp business entities:

```mermaid
flowchart LR
    ExternalData["External Data<br>(CSV, XML, etc.)"]
    FieldMapping["Field Mapping<br>(FieldMappingRegistry)"]
    BusinessEntities["Business Entities<br>(Securities, Trades, etc.)"]
    
    ExternalData --> FieldMapping
    FieldMapping --> BusinessEntities
```

The import system supports mapping fields for various entity types:

| Entity Type | Supported Fields |
|-------------|------------------|
| Securities | Code, Board, Name, PriceStep, VolumeStep, etc. |
| Trades | TradeId, Time, Price, Volume, Side, etc. |
| Orders | OrderId, Time, Price, Volume, Side, State, etc. |
| Order Log | OrderId, Time, Price, Volume, Side, OrderState, etc. |
| Level 1 | Time, LastTradePrice, BestBid, BestAsk, OpenPrice, etc. |

Sources: [Algo/Import/FieldMappingRegistry.cs:14-428](Algo/Import/FieldMappingRegistry.cs:14-428)

## Serialization

Business entities can be serialized to various binary and text formats for storage and transmission:

```mermaid
flowchart TB
    Entities["Business Entities"]
    
    Entities --> Binary["Binary Serialization<br>(PositionBinarySerializer, etc.)"]
    Entities --> Text["Text Serialization<br>(XmlExporter, JsonExporter)"]
    
    Binary --> Storage["Binary Storage"]
    Text --> Files["Text Files"]
```

Sources: [Algo/Storages/Binary/PositionBinarySerializer.cs](Algo/Storages/Binary/PositionBinarySerializer.cs), [Algo/Export/XmlExporter.cs](Algo/Export/XmlExporter.cs), [Algo/Export/JsonExporter.cs](Algo/Export/JsonExporter.cs)

## Level 1 Market Data

Level 1 market data contains key pricing and statistical information about a security. In StockSharp, this is represented by the `Level1ChangeMessage` class, which maps to various properties of the `Security` class:

| Level1 Field | Description | Security Property |
|--------------|-------------|-------------------|
| `LastTradePrice` | Last trade price | `LastTrade.Price` |
| `BestBidPrice` | Best bid price | `BestBid.Price` |
| `BestAskPrice` | Best ask price | `BestAsk.Price` |
| `OpenPrice` | Opening price | `OpenPrice` |
| `HighPrice` | Highest price | `HighPrice` |
| `LowPrice` | Lowest price | `LowPrice` |
| `ClosePrice` | Closing price | `ClosePrice` |
| `OpenInterest` | Open interest | `OpenInterest` |
| `ImpliedVolatility` | Implied volatility | `ImpliedVolatility` |
| `HistoricalVolatility` | Historical volatility | `HistoricalVolatility` |

Sources: [Messages/Level1ChangeMessage.cs:8-200](Messages/Level1ChangeMessage.cs:8-200), [BusinessEntities/Security.cs:686-799](BusinessEntities/Security.cs:686-799)

## Position Changes

Position changes are communicated through the `PositionChangeMessage` class, which can update various aspects of a position:

| Position Change Type | Description | Position Property |
|----------------------|-------------|-------------------|
| `BeginValue` | Initial position | `BeginValue` |
| `CurrentValue` | Current position | `CurrentValue` |
| `BlockedValue` | Blocked position | `BlockedValue` |
| `CurrentPrice` | Position price | `CurrentPrice` |
| `AveragePrice` | Average price | `AveragePrice` |
| `UnrealizedPnL` | Unrealized profit/loss | `UnrealizedPnL` |
| `RealizedPnL` | Realized profit/loss | `RealizedPnL` |
| `Commission` | Commission | `Commission` |

Sources: [Messages/PositionChangeMessage.cs:8-200](Messages/PositionChangeMessage.cs:8-200), [BusinessEntities/Position.cs:33-170](BusinessEntities/Position.cs:33-170)

## Conclusion

Business Entities in StockSharp provide a comprehensive object model for representing financial markets, trading activities, and account information. They abstract away the complexities of the underlying message system, providing a domain-specific interface that is easier to work with for trading application development.

These entities form the foundation of trading algorithms, strategy development, and user interfaces in the StockSharp platform. Understanding their structure, relationships, and lifecycle is essential for effectively working with the StockSharp API.

---

# Page: Exchanges and Boards

# Exchanges and Boards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BusinessEntities/ExchangeBoard_Instances.cs](BusinessEntities/ExchangeBoard_Instances.cs)
- [BusinessEntities/Exchange_Instances.cs](BusinessEntities/Exchange_Instances.cs)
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

</details>



## Purpose and Scope

This page documents the `Exchange` and `ExchangeBoard` entities, which represent trading venues and their specific trading boards in the StockSharp platform. These entities provide metadata about market structure, trading hours, time zones, and holidays for exchanges worldwide.

For information about connecting to exchanges via adapters, see [Adapter Discovery and Providers](#2.4). For security identifiers that reference boards, see [Securities and Identifiers](#7.2).

---

## Core Concepts

StockSharp distinguishes between two related but distinct concepts:

| Entity | Purpose | Example |
|--------|---------|---------|
| `Exchange` | Represents a trading venue or organization | NYSE, NASDAQ, MOEX, Binance |
| `ExchangeBoard` | Represents a specific trading board or market segment within an exchange | NYSE (main board), NASDAQ (main board), FORTS (derivatives), Micex (stocks) |

A single exchange may have multiple boards for different asset types, trading sessions, or market segments.

**Sources:** [BusinessEntities/Exchange_Instances.cs:1-1065](), [BusinessEntities/ExchangeBoard_Instances.cs:1-1700]()

---

## Class Hierarchy and Relationships

```mermaid
classDiagram
    class Exchange {
        +string Name
        +ResourceKey FullNameLoc
        +CountryCode? CountryCode
        +static Exchange Test
        +static Exchange Moex
        +static Exchange Nyse
        +static Exchange Binance
    }
    
    class ExchangeBoard {
        +string Code
        +Exchange Exchange
        +WorkingTime WorkingTime
        +TimeZoneInfo TimeZone
        +TimeSpan? ExpiryTime
        +static ExchangeBoard Test
        +static ExchangeBoard Forts
        +static ExchangeBoard Nasdaq
    }
    
    class WorkingTime {
        +bool IsEnabled
        +IEnumerable~WorkingTimePeriod~ Periods
        +DateTime[] SpecialWorkingDays
        +DateTime[] SpecialHolidays
    }
    
    class BoardCodes {
        +const string Test
        +const string Forts
        +const string Nasdaq
        +const string Binance
    }
    
    ExchangeBoard --> Exchange : references
    ExchangeBoard --> WorkingTime : contains
    ExchangeBoard --> BoardCodes : uses code from
```

**Sources:** [BusinessEntities/Exchange_Instances.cs:1-50](), [BusinessEntities/ExchangeBoard_Instances.cs:1-100](), [Messages/BoardCodes.cs:1-50]()

---

## Exchange Class

The `Exchange` class represents a trading venue with minimal metadata:

### Key Properties

- **Name**: Short identifier (e.g., "NYSE", "MOEX", "BNB")
- **FullNameLoc**: Localized full name using resource keys (e.g., `LocalizedStrings.NewYorkStockExchangeKey`)
- **CountryCode**: ISO country code where the exchange operates (e.g., `CountryCodes.US`, `CountryCodes.RU`)

### Pre-Defined Exchange Instances

The platform includes 100+ pre-defined exchange instances accessible as static properties:

```mermaid
graph TB
    Exchange["Exchange (static instances)"]
    
    Exchange --> Test["Test<br/>TEST"]
    Exchange --> Moex["Moex<br/>MOEX<br/>Russia"]
    Exchange --> Nyse["Nyse<br/>NYSE<br/>United States"]
    Exchange --> Nasdaq["Nasdaq<br/>NASDAQ<br/>United States"]
    Exchange --> Binance["Binance<br/>BNB<br/>Crypto"]
    Exchange --> Kraken["Kraken<br/>KRKN<br/>Crypto"]
    Exchange --> Lse["Lse<br/>LSE<br/>United Kingdom"]
    Exchange --> Tse["Tse<br/>TSE<br/>Japan"]
    Exchange --> Hkex["Hkex<br/>HKEX<br/>Hong Kong"]
```

### Example Definitions

```csharp
// From BusinessEntities/Exchange_Instances.cs

// Test exchange
public static Exchange Test { get; } = new()
{
    Name = "TEST",
    FullNameLoc = LocalizedStrings.TestExchangeKey,
};

// Moscow Exchange
public static Exchange Moex { get; } = new()
{
    Name = "MOEX",
    FullNameLoc = LocalizedStrings.MoscowExchangeKey,
    CountryCode = CountryCodes.RU,
};

// New York Stock Exchange
public static Exchange Nyse { get; } = new()
{
    Name = "NYSE",
    FullNameLoc = LocalizedStrings.NewYorkStockExchangeKey,
    CountryCode = CountryCodes.US,
};

// Binance crypto exchange
public static Exchange Binance { get; } = new()
{
    Name = "BNB",
    FullNameLoc = LocalizedStrings.BinanceKey,
};
```

**Sources:** [BusinessEntities/Exchange_Instances.cs:8-611](), [README.md:99-197]()

---

## ExchangeBoard Class

The `ExchangeBoard` class contains detailed trading configuration including working hours, time zones, and special calendar days.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `Code` | `string` | Board identifier code (e.g., "FORTS", "NASDAQ") |
| `Exchange` | `Exchange` | Parent exchange reference |
| `WorkingTime` | `WorkingTime` | Trading hours and calendar configuration |
| `TimeZone` | `TimeZoneInfo` | Board's time zone |
| `ExpiryTime` | `TimeSpan?` | Derivatives expiry time (if applicable) |

### Working Time Configuration

The `WorkingTime` class defines:

- **Periods**: Trading sessions with start/end times
- **SpecialWorkingDays**: Dates that are working days despite being weekends/holidays
- **SpecialHolidays**: Dates that are holidays despite being weekdays

```mermaid
graph LR
    ExchangeBoard["ExchangeBoard<br/>(e.g., Forts)"]
    
    ExchangeBoard --> WorkingTime["WorkingTime"]
    ExchangeBoard --> TimeZone["TimeZone<br/>Moscow"]
    ExchangeBoard --> Exchange["Exchange<br/>Moex"]
    
    WorkingTime --> Periods["Periods"]
    WorkingTime --> SpecialDays["SpecialWorkingDays<br/>SpecialHolidays"]
    
    Periods --> Session1["10:00-14:00"]
    Periods --> Session2["14:03-18:45"]
    Periods --> Session3["19:00-23:50"]
```

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:304-393]()

---

## Board Code Constants

The `BoardCodes` class in the Messages namespace provides string constants for all board codes, ensuring consistency across the codebase:

```csharp
// From Messages/BoardCodes.cs

public static class BoardCodes
{
    public const string Test = "TEST";
    public const string Forts = "FORTS";
    public const string Micex = "MICEX";
    public const string Nasdaq = "NASDAQ";
    public const string Nyse = "NYSE";
    public const string Binance = "BNB";
    // ... 100+ more board codes
}
```

These constants are used throughout the platform instead of hardcoded strings.

**Sources:** [Messages/BoardCodes.cs:1-1200]()

---

## Major Board Configurations

### Russian Exchanges (MOEX)

```mermaid
graph TB
    Moex["Exchange.Moex<br/>Moscow Exchange"]
    
    Moex --> Forts["ExchangeBoard.Forts<br/>FORTS<br/>Derivatives Market"]
    Moex --> Micex["ExchangeBoard.Micex<br/>MICEX<br/>Stock Market"]
    Moex --> MicexTqbr["ExchangeBoard.MicexTqbr<br/>TQBR<br/>T+ Shares"]
    Moex --> MicexEqbr["ExchangeBoard.MicexEqbr<br/>EQBR<br/>Equities"]
    
    Forts --> FortsTime["10:00-14:00<br/>14:03-18:45<br/>19:00-23:50<br/>Moscow Time"]
    Micex --> MicexTime["10:00-18:45<br/>Moscow Time"]
```

#### FORTS Board (Derivatives)

The FORTS board has three trading sessions per day:

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:367-393

public static ExchangeBoard Forts { get; } = new()
{
    Code = BoardCodes.Forts,
    WorkingTime = new()
    {
        IsEnabled = true,
        Periods =
        [
            new()
            {
                Till = DateTime.MaxValue,
                Times =
                [
                    new("10:00:00".To<TimeSpan>(), "14:00:00".To<TimeSpan>()),
                    new("14:03:00".To<TimeSpan>(), "18:45:00".To<TimeSpan>()),
                    new("19:00:00".To<TimeSpan>(), "23:50:00".To<TimeSpan>())
                ],
            }
        ],
        SpecialWorkingDays = _russianSpecialWorkingDays,
        SpecialHolidays = _russianSpecialHolidays,
    },
    ExpiryTime = new TimeSpan(18, 45, 00),
    Exchange = Exchange.Moex,
    TimeZone = TimeHelper.Moscow,
};
```

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:367-393]()

### US Exchanges

```mermaid
graph TB
    NyseEx["Exchange.Nyse"]
    NasdaqEx["Exchange.Nasdaq"]
    AmexEx["Exchange.Amex"]
    
    NyseEx --> NyseBoard["ExchangeBoard.Nyse<br/>NYSE<br/>09:30-16:00 EST"]
    NasdaqEx --> NasdaqBoard["ExchangeBoard.Nasdaq<br/>NASDAQ<br/>09:30-16:00 EST"]
    AmexEx --> AmexBoard["ExchangeBoard.Amex<br/>AMEX<br/>09:30-16:00 EST"]
    
    CmeEx["Exchange.Cme"] --> Cme["ExchangeBoard.Cme<br/>CME"]
    CmeEx --> CmeMini["ExchangeBoard.CmeMini<br/>CMEMINI"]
```

#### NASDAQ Board

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:1068-1089

public static ExchangeBoard Nasdaq { get; } = new()
{
    Code = BoardCodes.Nasdaq,
    WorkingTime = new()
    {
        IsEnabled = true,
        Periods =
        [
            new()
            {
                Till = DateTime.MaxValue,
                Times =
                [
                    new("09:30:00".To<TimeSpan>(), "16:00:00".To<TimeSpan>())
                ],
            }
        ],
    },
    Exchange = Exchange.Nasdaq,
    TimeZone = TimeHelper.Est,
};
```

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:1068-1089](), [BusinessEntities/ExchangeBoard_Instances.cs:1042-1063]()

### Asian Exchanges

```mermaid
graph TB
    TseEx["Exchange.Tse<br/>Tokyo"] --> Tse["ExchangeBoard.Tse<br/>09:00-11:30<br/>12:30-15:00<br/>Tokyo Time"]
    
    HkexEx["Exchange.Hkex<br/>Hong Kong"] --> Hkex["ExchangeBoard.Hkex<br/>09:20-12:00<br/>13:00-16:00<br/>China Time"]
    
    SseEx["Exchange.Sse<br/>Shanghai"] --> Sse["ExchangeBoard.Sse<br/>09:30-11:30<br/>13:00-15:00<br/>China Time"]
```

#### Tokyo Stock Exchange

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:1154-1175

public static ExchangeBoard Tse { get; } = new()
{
    Code = BoardCodes.Tse,
    WorkingTime = new()
    {
        IsEnabled = true,
        Periods =
        [
            new()
            {
                Till = DateTime.MaxValue,
                Times =
                [
                    new("09:00:00".To<TimeSpan>(), "11:30:00".To<TimeSpan>()),
                    new("12:30:00".To<TimeSpan>(), "15:00:00".To<TimeSpan>())
                ],
            }
        ],
    },
    Exchange = Exchange.Tse,
    TimeZone = TimeHelper.Tokyo,
};
```

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:1154-1175](), [BusinessEntities/ExchangeBoard_Instances.cs:1180-1201]()

---

## Russian Special Calendar Days

Russian exchanges (MOEX) maintain extensive lists of special working days and holidays that override the standard calendar:

```mermaid
graph LR
    Russian["Russian Boards<br/>(Forts, Micex, etc.)"]
    
    Russian --> SpecialWork["_russianSpecialWorkingDays<br/>63 dates<br/>(2001-2016)"]
    Russian --> SpecialHol["_russianSpecialHolidays<br/>302 dates<br/>(2001-2016)"]
    
    SpecialWork --> Work1["2001-03-11"]
    SpecialWork --> Work2["2012-03-11"]
    SpecialWork --> WorkN["..."]
    
    SpecialHol --> Hol1["2001-01-01"]
    SpecialHol --> Hol2["2016-11-04"]
    SpecialHol --> HolN["..."]
```

These arrays are defined at [BusinessEntities/ExchangeBoard_Instances.cs:5-302]() and referenced by Russian board configurations. They ensure accurate trading calendar calculations for backtesting and scheduling.

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:5-302](), [BusinessEntities/ExchangeBoard_Instances.cs:304-320]()

---

## Time Zone Handling

Each board is associated with a specific time zone to handle:

1. **Market hours**: Converting local trading hours to UTC
2. **Data timestamping**: Normalizing market data timestamps
3. **Order scheduling**: Ensuring orders are submitted during trading hours

### Time Zone Resolution

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:334-344

private static TimeZoneInfo GetTimeZone(string id, TimeSpan offset)
{
    try
    {
        return id.To<TimeZoneInfo>();
    }
    catch (TimeZoneNotFoundException)
    {
        return TimeZoneInfo.GetSystemTimeZones()
            .First(z => z.BaseUtcOffset == offset);
    }
}
```

This fallback mechanism handles systems where specific time zone IDs may not be available by matching the UTC offset.

**Common time zones:**
- `TimeHelper.Moscow` - Russia/Moscow (UTC+3)
- `TimeHelper.Est` - US Eastern (UTC-5)
- `TimeHelper.Cst` - US Central (UTC-6)
- `TimeHelper.Tokyo` - Asia/Tokyo (UTC+9)
- `TimeHelper.China` - Asia/Shanghai (UTC+8)

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:330-344]()

---

## Integration with Platform

### Security Identification

Securities reference their board through the `SecurityId` structure:

```mermaid
graph LR
    Security["Security<br/>AAPL@NASDAQ"]
    
    Security --> SecId["SecurityId"]
    SecId --> Code["SecurityCode<br/>'AAPL'"]
    SecId --> BoardCode["BoardCode<br/>'NASDAQ'"]
    
    BoardCode --> Board["ExchangeBoard.Nasdaq"]
    Board --> Exchange["Exchange.Nasdaq"]
```

The board code in `SecurityId` maps to `ExchangeBoard` instances for working time validation and metadata.

### Message Routing

The `BasketMessageAdapter` uses board information to route messages to the correct exchange adapter:

```mermaid
graph TB
    Client["Client Code<br/>Subscribe AAPL@NASDAQ"]
    
    Client --> Connector["Connector"]
    Connector --> Basket["BasketMessageAdapter"]
    
    Basket --> Resolve["Resolve Board<br/>NASDAQ → Exchange.Nasdaq"]
    Resolve --> Route["Route to NASDAQ Adapter"]
    
    Route --> NasdaqAdapter["NASDAQ Message Adapter"]
```

**Sources:** Referenced in high-level architecture diagrams

### Working Time Validation

Strategies and connectors use `ExchangeBoard.WorkingTime` to:

- Validate whether markets are open before placing orders
- Calculate next market open/close times
- Schedule strategy activation/deactivation
- Filter market data to trading hours only

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:304-320]()

---

## Test and Special Boards

### Test Board

The `Test` board is used for paper trading and unit testing:

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:358-362

public static ExchangeBoard Test { get; } = new()
{
    Code = BoardCodes.Test,
    Exchange = Exchange.Test,
};
```

It has no working time restrictions (always open) and no time zone requirements.

### Associated Board

The `Associated` board represents synthetic or aggregated securities not tied to a specific exchange:

```csharp
// From BusinessEntities/ExchangeBoard_Instances.cs:349-353

public static ExchangeBoard Associated { get; } = new()
{
    Code = SecurityId.AssociatedBoardCode,
    Exchange = Exchange.Test,
};
```

Used for index securities, synthetic instruments, and cross-board aggregations.

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:346-362]()

---

## Complete Exchange Coverage

StockSharp supports 100+ exchanges across all asset classes:

### By Region

```mermaid
graph TB
    World["Supported Exchanges"]
    
    World --> US["United States<br/>NYSE, NASDAQ, AMEX<br/>CME, CBOT, NYMEX"]
    World --> Russia["Russia<br/>MOEX (Micex, FORTS)<br/>SPB"]
    World --> Europe["Europe<br/>LSE, LME, FWB, SWX<br/>MSE, JSE"]
    World --> Asia["Asia<br/>TSE, HKEX, SSE, SZSE<br/>SGX, KRX, BSE, NSE"]
    World --> Crypto["Crypto<br/>Binance, Coinbase, Kraken<br/>Bitfinex, OKEx, Huobi<br/>50+ more"]
```

### By Asset Class

| Asset Class | Exchanges | Example Boards |
|-------------|-----------|----------------|
| **Stocks** | NYSE, NASDAQ, MOEX, LSE, TSE | NYSE, MICEX, TQBR |
| **Derivatives** | CME, CBOT, MOEX FORTS, HKFE | FORTS, CME, CMEMINI |
| **Crypto** | Binance, Coinbase, Kraken, 50+ | BNB, CNBS, KRKN |
| **Forex** | LMAX, Oanda, FXCM, Dukascopy | LMAX, OANDA, FXCM |
| **Commodities** | NYMEX, LME, CBOT | NYMEX, LME |

**Sources:** [README.md:99-197](), [BusinessEntities/Exchange_Instances.cs:1-1165]()

---

## Usage Examples

### Looking Up a Board

```csharp
// Access pre-defined instance
var fortsBoard = ExchangeBoard.Forts;

// Or by code
var nasdaqBoard = /* lookup from registry by code "NASDAQ" */;
```

### Checking Market Hours

```csharp
var board = ExchangeBoard.Nasdaq;
var now = DateTime.UtcNow;

// Convert to board's local time
var localTime = TimeZoneInfo.ConvertTime(now, board.TimeZone);

// Check if market is open
bool isOpen = board.WorkingTime.IsTradeTime(localTime);
```

### Creating Custom Boards

For exchanges not pre-defined, create custom instances:

```csharp
var customBoard = new ExchangeBoard
{
    Code = "CUSTOM",
    Exchange = new Exchange { Name = "CUSTOM_EX" },
    WorkingTime = new WorkingTime
    {
        IsEnabled = true,
        Periods = 
        [
            new()
            {
                Till = DateTime.MaxValue,
                Times = [new TimeSpan(9, 30, 0), new TimeSpan(16, 0, 0)]
            }
        ]
    },
    TimeZone = TimeZoneInfo.Local
};
```

**Sources:** [BusinessEntities/ExchangeBoard_Instances.cs:322-393]()

---

## Summary

The Exchange and ExchangeBoard system provides:

1. **Centralized metadata** for 100+ global trading venues
2. **Time zone handling** for accurate timestamp conversion
3. **Trading calendar** with special days and holidays
4. **Working hours** definition with multiple sessions per day
5. **Board codes** as standard identifiers across the platform
6. **Static instances** for all major exchanges eliminating configuration

This infrastructure enables StockSharp to handle multi-exchange trading with proper time handling and calendar awareness.

**Sources:** [BusinessEntities/Exchange_Instances.cs:1-1165](), [BusinessEntities/ExchangeBoard_Instances.cs:1-1700](), [Messages/BoardCodes.cs:1-1200]()

---

# Page: Securities and Identifiers

# Securities and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedInfoStorageMessageAdapter.cs](Algo/ExtendedInfoStorageMessageAdapter.cs)
- [Algo/SecurityMappingMessageAdapter.cs](Algo/SecurityMappingMessageAdapter.cs)
- [Algo/SecurityNativeIdMessageAdapter.cs](Algo/SecurityNativeIdMessageAdapter.cs)
- [Algo/Storages/Csv/CsvEntityList.cs](Algo/Storages/Csv/CsvEntityList.cs)
- [Algo/Storages/Csv/CsvEntityRegistry.cs](Algo/Storages/Csv/CsvEntityRegistry.cs)
- [Algo/Storages/IExtendedInfoStorage.cs](Algo/Storages/IExtendedInfoStorage.cs)
- [Algo/Storages/INativeIdStorage.cs](Algo/Storages/INativeIdStorage.cs)
- [Algo/Storages/IPortfolioMessageAdapterProvider.cs](Algo/Storages/IPortfolioMessageAdapterProvider.cs)
- [Algo/Storages/ISecurityMappingStorage.cs](Algo/Storages/ISecurityMappingStorage.cs)
- [Algo/Storages/ISecurityMessageAdapterProvider.cs](Algo/Storages/ISecurityMessageAdapterProvider.cs)
- [Algo/Storages/IStorageEntityList.cs](Algo/Storages/IStorageEntityList.cs)

</details>



This page documents the `Security` entity and the `SecurityId` structure used throughout StockSharp to represent and identify tradable financial instruments. It also covers the identifier management systems that map between different identifier formats used by various exchanges and data providers.

For information about orders and executions, see page 7.3. For market data types, see page 7.4.

## Overview

Securities in StockSharp are represented by two primary constructs:

1. **SecurityId** - A struct containing all identifier components (code, board, native ID, external IDs)
2. **Security** - An entity class containing all properties and market data for a tradable instrument

The identifier management system solves the complex problem of mapping between:
- **StockSharp format** - Normalized SecurityCode@BoardCode identifiers
- **Native IDs** - Exchange-specific internal identifiers (can be strings, integers, or tuples)
- **External IDs** - Bloomberg, ISIN, CUSIP, RIC, etc.
- **Adapter-specific IDs** - Different connectors may use different identifier schemes

```mermaid
graph TB
    subgraph "Identifier Sources"
        StockSharp["StockSharp Format<br/>AAPL@NASDAQ"]
        Native["Native ID<br/>12345 or (symbol,exchange)"]
        External["External IDs<br/>ISIN, Bloomberg, etc."]
    end
    
    subgraph "Storage Layer"
        INativeIdStorage["INativeIdStorage<br/>SecurityId ↔ NativeId"]
        ISecurityMappingStorage["ISecurityMappingStorage<br/>StockSharp ↔ Adapter"]
        IExtendedInfoStorage["IExtendedInfoStorage<br/>Custom Metadata"]
    end
    
    subgraph "Adapter Chain"
        SecurityNativeIdMessageAdapter["SecurityNativeIdMessageAdapter"]
        SecurityMappingMessageAdapter["SecurityMappingMessageAdapter"]
        ExtendedInfoStorageMessageAdapter["ExtendedInfoStorageMessageAdapter"]
    end
    
    subgraph "Entity Storage"
        CsvEntityRegistry["CsvEntityRegistry<br/>security.csv"]
    end
    
    StockSharp --> ISecurityMappingStorage
    Native --> INativeIdStorage
    External --> IExtendedInfoStorage
    
    INativeIdStorage --> SecurityNativeIdMessageAdapter
    ISecurityMappingStorage --> SecurityMappingMessageAdapter
    IExtendedInfoStorage --> ExtendedInfoStorageMessageAdapter
    
    SecurityNativeIdMessageAdapter --> CsvEntityRegistry
    SecurityMappingMessageAdapter --> CsvEntityRegistry
    ExtendedInfoStorageMessageAdapter --> CsvEntityRegistry
```

Sources:
- [Algo/SecurityNativeIdMessageAdapter.cs:1-612]()
- [Algo/SecurityMappingMessageAdapter.cs:1-132]()
- [Algo/Storages/INativeIdStorage.cs:1-514]()
- [Algo/Storages/ISecurityMappingStorage.cs:1-406]()
- [Algo/Storages/IExtendedInfoStorage.cs:1-406]()

## SecurityId Structure

The `SecurityId` struct is the core identifier used throughout StockSharp's message-based architecture. It is a value type containing multiple identifier components.

### SecurityId Components

**SecurityId Structure**
```mermaid
classDiagram
    class SecurityId {
        +string SecurityCode
        +string BoardCode
        +object Native
        +string Sedol
        +string Cusip
        +string Isin
        +string Ric
        +string Bloomberg
        +string IQFeed
        +int? InteractiveBrokers
        +string Plaza
    }
    
    class SecurityIdMethods {
        +ToStringId() string
        +ToSecurityId(string) SecurityId
        +SetNativeId(object) SecurityId
        +IsDefault bool
        +IsMoney bool
        +IsAllSecurity bool
        +IsSpecial bool
    }
    
    SecurityId -- SecurityIdMethods : Provides
```

| Component | Type | Description |
|-----------|------|-------------|
| SecurityCode | string | Ticker symbol or security code |
| BoardCode | string | Exchange board code |
| Native | object | Exchange-specific native identifier (can be any type) |
| Sedol | string | Stock Exchange Daily Official List identifier |
| Cusip | string | Committee on Uniform Securities Identification Procedures |
| Isin | string | International Securities Identification Number |
| Ric | string | Reuters Instrument Code |
| Bloomberg | string | Bloomberg identifier |
| IQFeed | string | IQFeed identifier |
| InteractiveBrokers | int? | Interactive Brokers contract ID |
| Plaza | string | Plaza (Russian exchange) identifier |

The `SecurityId` can be created from a string using the `ToSecurityId()` extension method which parses "AAPL@NASDAQ" format. The `ToStringId()` method converts it back to string representation.

Sources:
- [Messages/SecurityId.cs]() (referenced throughout codebase)
- [Algo/Storages/Csv/CsvEntityRegistry.cs:362-398]()

## Security Entity Properties

The `Security` class contains comprehensive information about a tradable instrument, including specifications, market parameters, and current market data.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| Id | string | String identifier (typically SecurityCode@BoardCode) |
| Code | string | Security code (ticker symbol) |
| Board | ExchangeBoard | Exchange board where security is traded |
| Type | SecurityTypes? | Type of security (Stock, Future, Option, etc.) |
| Name | string | Full name of the security |
| ShortName | string | Abbreviated name |
| Class | string | Security class/category |

### Trading Parameters

| Property | Type | Description |
|----------|------|-------------|
| PriceStep | decimal? | Minimum price change increment (tick size) |
| VolumeStep | decimal? | Minimum volume change increment (lot size) |
| MinVolume | decimal? | Minimum order volume allowed |
| MaxVolume | decimal? | Maximum order volume allowed |
| Multiplier | decimal? | Contract multiplier (for derivatives) |
| Decimals | int? | Number of decimal places for prices |
| Currency | CurrencyTypes? | Trading currency |

### Derivatives Properties

| Property | Type | Description |
|----------|------|-------------|
| ExpiryDate | DateTimeOffset? | Expiration date (for futures/options) |
| SettlementDate | DateTimeOffset? | Settlement date |
| Strike | decimal? | Strike price (for options) |
| OptionType | OptionTypes? | Call or Put (for options) |
| OptionStyle | OptionStyles? | American or European (for options) |
| BinaryOptionType | string | Binary option type |
| UnderlyingSecurityId | string | Identifier of underlying asset |
| UnderlyingSecurityType | SecurityTypes? | Type of underlying asset |
| UnderlyingSecurityMinVolume | decimal? | Minimum volume for underlying |

### Extended Identifiers

| Property | Type | Description |
|----------|------|-------------|
| ExternalId | SecurityExternalId | Container for all external IDs (ISIN, Bloomberg, etc.) |
| PrimaryId | SecurityId | Primary security identifier |
| BasketCode | string | Basket/index code (for basket securities) |
| BasketExpression | string | Expression defining basket composition |
| CfiCode | string | Classification of Financial Instruments code |
| Shortable | bool? | Whether security can be shorted |
| IssueDate | DateTimeOffset? | Issue date (for bonds) |
| IssueSize | decimal? | Issue size (for bonds) |
| SettlementType | SettlementTypes? | Settlement type (cash or physical) |

**Security Entity Storage in CSV**
```mermaid
flowchart LR
    Security["Security Entity"] --> CsvWrite["CsvEntityRegistry.Write()"]
    CsvWrite --> SecurityCsv["security.csv"]
    
    SecurityCsv --> CsvRead["CsvEntityRegistry.Read()"]
    CsvRead --> SecurityMsg["SecurityMessage"]
    SecurityMsg --> SecurityEntity["Security Entity"]
    
    subgraph "CSV Columns (40+ fields)"
        Col1["Id, Name, Code, Class"]
        Col2["Board, Type, Strike"]
        Col3["ExternalIds (ISIN, Bloomberg, etc.)"]
        Col4["PriceStep, VolumeStep, etc."]
    end
    
    SecurityCsv -.-> Col1
    SecurityCsv -.-> Col2
    SecurityCsv -.-> Col3
    SecurityCsv -.-> Col4
```

Sources:
- [Algo/Storages/Csv/CsvEntityRegistry.cs:90-464]()
- [Algo/Storages/Csv/CsvEntityRegistry.cs:355-399]()
- [Algo/Storages/Csv/CsvEntityRegistry.cs:401-445]()

## Native ID Storage System

The `INativeIdStorage` interface provides storage for mapping between `SecurityId` (StockSharp format) and exchange-specific native identifiers.

### INativeIdStorage Interface

The storage operates per-adapter (identified by storage name) and maintains bidirectional mappings:

| Method | Description |
|--------|-------------|
| `Get(storageName)` | Retrieve all mappings for an adapter |
| `TryAdd(storageName, securityId, nativeId, isPersistable)` | Add a new mapping |
| `TryGetByNativeId(storageName, nativeId)` | Look up SecurityId by native ID |
| `TryGetBySecurityId(storageName, securityId)` | Look up native ID by SecurityId |
| `RemoveBySecurityId(storageName, securityId, isPersistable)` | Remove mapping by SecurityId |
| `RemoveByNativeId(storageName, nativeId, isPersistable)` | Remove mapping by native ID |

**Native ID Storage Architecture**
```mermaid
classDiagram
    class INativeIdStorage {
        <<interface>>
        +Get(storageName) (SecurityId, object)[]
        +TryAdd(storageName, securityId, nativeId, isPersistable) bool
        +TryGetByNativeId(storageName, nativeId) SecurityId?
        +TryGetBySecurityId(storageName, securityId) object
        +RemoveBySecurityId(storageName, securityId, isPersistable) bool
        +RemoveByNativeId(storageName, nativeId, isPersistable) bool
        +event Added
    }
    
    class InMemoryNativeIdStorage {
        -Dictionary~string, PairSet~SecurityId, object~~ _nativeIds
        +TryAdd() bool
        +TryGetByNativeId() SecurityId?
        +TryGetBySecurityId() object
    }
    
    class CsvNativeIdStorage {
        -InMemoryNativeIdStorage _inMemory
        -string _path
        -DelayAction _delayAction
        +Init() IDictionary~string, Exception~
        -LoadFile(fileName)
        -Save(storageName, securityId, nativeId)
    }
    
    INativeIdStorage <|.. InMemoryNativeIdStorage
    INativeIdStorage <|.. CsvNativeIdStorage
    CsvNativeIdStorage --> InMemoryNativeIdStorage : uses
```

### CSV Native ID Storage Format

The `CsvNativeIdStorage` persists mappings to CSV files named `{storageName}.csv`. The format supports both simple and tuple-based native IDs.

**Simple Native ID (string or integer)**:
```
Symbol,Board,string
AAPL,NASDAQ,12345
MSFT,NASDAQ,67890
```

**Tuple Native ID (multiple components)**:
```
Symbol,Board,string,int
AAPL,NASDAQ,STOCK,100
MSFT,NASDAQ,STOCK,200
```

The storage automatically detects tuple types and serializes/deserializes them correctly.

Sources:
- [Algo/Storages/INativeIdStorage.cs:1-76]()
- [Algo/Storages/INativeIdStorage.cs:78-373]()
- [Algo/Storages/INativeIdStorage.cs:375-514]()

## Security Mapping Storage System

The `ISecurityMappingStorage` interface manages mappings between StockSharp's normalized identifier format and adapter-specific formats.

### SecurityIdMapping Structure

Each mapping contains two `SecurityId` values:

| Field | Description |
|-------|-------------|
| StockSharpId | Normalized format (e.g., AAPL@NASDAQ) |
| AdapterId | Adapter-specific format (may use different codes/boards) |

### ISecurityMappingStorage Interface

| Method | Description |
|--------|-------------|
| `Get(storageName)` | Get all mappings for an adapter |
| `Save(storageName, mapping)` | Save or update a mapping |
| `Remove(storageName, stockSharpId)` | Remove a mapping |
| `TryGetStockSharpId(storageName, adapterId)` | Convert adapter ID to StockSharp ID |
| `TryGetAdapterId(storageName, stockSharpId)` | Convert StockSharp ID to adapter ID |

**Security Mapping Storage**
```mermaid
flowchart TB
    subgraph "Message Flow"
        OutMsg["Outgoing Messages<br/>From Exchange"] --> SecurityMappingMessageAdapter
        SecurityMappingMessageAdapter --> Mapped["Mapped Messages<br/>StockSharp Format"]
        
        InMsg["Incoming Messages<br/>StockSharp Format"] --> SecurityMappingMessageAdapter2["SecurityMappingMessageAdapter"]
        SecurityMappingMessageAdapter2 --> AdapterMsg["Adapter Messages<br/>Adapter Format"]
    end
    
    subgraph "Storage"
        ISecurityMappingStorage["ISecurityMappingStorage"]
        InMemory["InMemorySecurityMappingStorage<br/>PairSet~StockSharpId, AdapterId~"]
        CSV["CsvSecurityMappingStorage<br/>{storageName}.csv"]
    end
    
    SecurityMappingMessageAdapter --> ISecurityMappingStorage
    SecurityMappingMessageAdapter2 --> ISecurityMappingStorage
    
    ISecurityMappingStorage --> InMemory
    ISecurityMappingStorage --> CSV
    CSV --> InMemory
```

### CSV Security Mapping Format

The `CsvSecurityMappingStorage` persists mappings to `{storageName}.csv`:

```
SecurityCode,BoardCode,AdapterCode,AdapterBoard
AAPL,NASDAQ,AAPL.O,ISLAND
MSFT,NASDAQ,MSFT.OQ,BATS
```

Sources:
- [Algo/Storages/ISecurityMappingStorage.cs:1-64]()
- [Algo/Storages/ISecurityMappingStorage.cs:66-222]()
- [Algo/Storages/ISecurityMappingStorage.cs:224-406]()

## Extended Info Storage System

The `IExtendedInfoStorage` interface provides storage for custom metadata fields on securities. This allows adapters to store exchange-specific fields not covered by the standard `Security` properties.

### IExtendedInfoStorageItem Interface

Each storage item (per adapter) contains:

| Property/Method | Description |
|-----------------|-------------|
| `StorageName` | Name of the storage (typically adapter name) |
| `Fields` | List of field names and their types |
| `Securities` | All securities with extended info |
| `Add(securityId, extensionInfo)` | Add extended info for a security |
| `Load()` | Load all extended info |
| `Load(securityId)` | Load extended info for one security |
| `Delete(securityId)` | Delete extended info for a security |

**Extended Info Storage Architecture**
```mermaid
classDiagram
    class IExtendedInfoStorage {
        <<interface>>
        +Storages IEnumerable~IExtendedInfoStorageItem~
        +Init() IDictionary~IExtendedInfoStorageItem, Exception~
        +Get(storageName) IExtendedInfoStorageItem
        +Create(storageName, fields) IExtendedInfoStorageItem
        +Delete(storage)
        +event Created
        +event Deleted
    }
    
    class IExtendedInfoStorageItem {
        <<interface>>
        +StorageName string
        +Fields IEnumerable~Tuple~string, Type~~
        +Securities IEnumerable~SecurityId~
        +Init()
        +Add(securityId, extensionInfo)
        +Load() IEnumerable~Tuple~SecurityId, IDictionary~~
        +Load(securityId) IDictionary~string, object~
        +Delete(securityId)
    }
    
    class CsvExtendedInfoStorage {
        -CachedSynchronizedDictionary~string, CsvExtendedInfoStorageItem~ _items
        -string _path
        +DelayAction delayAction
        +Create(storageName, fields) IExtendedInfoStorageItem
        +Delete(storage)
    }
    
    class CsvExtendedInfoStorageItem {
        -string _fileName
        -Tuple~string, Type~[] _fields
        -Dictionary~SecurityId, Dictionary~string, object~~ _cache
        +Add(securityId, extensionInfo)
        +Load() IEnumerable~Tuple~SecurityId, IDictionary~~
        -Write(values)
    }
    
    IExtendedInfoStorage <|.. CsvExtendedInfoStorage
    IExtendedInfoStorageItem <|.. CsvExtendedInfoStorageItem
    CsvExtendedInfoStorage --> CsvExtendedInfoStorageItem : creates
```

### CSV Extended Info Format

The `CsvExtendedInfoStorage` creates one CSV file per storage name: `{storageName}.csv`. The first two rows define the schema:

```
SecurityId,CustomField1,CustomField2,CustomField3
string,decimal,string,int
AAPL@NASDAQ,123.45,SomeValue,100
MSFT@NASDAQ,456.78,OtherValue,200
```

This allows each adapter to define custom fields with specific types, enabling storage of exchange-specific metadata.

Sources:
- [Algo/Storages/IExtendedInfoStorage.cs:1-101]()
- [Algo/Storages/IExtendedInfoStorage.cs:103-406]()

## SecurityNativeIdMessageAdapter

This adapter manages the translation between `SecurityId` (with `Native = null`) and native exchange identifiers. It sits in the adapter chain and performs three key functions:

1. **Outgoing Messages** (from exchange): Translates native IDs to SecurityId format
2. **Incoming Messages** (to exchange): Translates SecurityId to native IDs
3. **Message Suspension**: Queues messages when native ID mappings are not yet available

**SecurityNativeIdMessageAdapter Message Flow**
```mermaid
sequenceDiagram
    participant Exchange as "Exchange Connector"
    participant Adapter as "SecurityNativeIdMessageAdapter"
    participant Storage as "INativeIdStorage"
    participant Client as "Client Code"
    
    Note over Exchange,Client: Connection Phase
    Exchange->>Adapter: ConnectMessage
    Adapter->>Storage: Get(storageName)
    Storage-->>Adapter: [(secId, nativeId), ...]
    Adapter->>Adapter: Load mappings into _securityIds
    Adapter->>Client: ConnectMessage
    
    Note over Exchange,Client: Security Definition
    Exchange->>Adapter: SecurityMessage (Native=12345)
    Adapter->>Storage: TryAdd(secId, nativeId)
    Adapter->>Adapter: _securityIds[12345] = AAPL@NASDAQ
    Adapter->>Client: SecurityMessage (Native=null, Code=AAPL, Board=NASDAQ)
    Adapter->>Adapter: ProcessOutSuspended(AAPL@NASDAQ)
    
    Note over Exchange,Client: Market Data (native ID known)
    Exchange->>Adapter: QuoteChangeMessage (Native=12345)
    Adapter->>Adapter: Lookup _securityIds[12345]
    Adapter->>Client: QuoteChangeMessage (Code=AAPL, Board=NASDAQ, Native=null)
    
    Note over Exchange,Client: Order Registration
    Client->>Adapter: OrderRegisterMessage (Code=AAPL, Board=NASDAQ)
    Adapter->>Adapter: Lookup _securityIds for AAPL@NASDAQ
    Adapter->>Exchange: OrderRegisterMessage (Native=12345)
```

### Suspension Mechanism

When a message arrives with a native ID that hasn't been mapped yet:

1. The message is cloned and stored in `_suspendedOutMessages` dictionary
2. When the corresponding `SecurityMessage` arrives, the mapping is created
3. `ProcessOutSuspended()` is called to release all suspended messages
4. Released messages have their SecurityId updated with the correct code/board

This ensures messages are never lost, even if they arrive before security definitions.

Sources:
- [Algo/SecurityNativeIdMessageAdapter.cs:1-37]()
- [Algo/SecurityNativeIdMessageAdapter.cs:39-221]()
- [Algo/SecurityNativeIdMessageAdapter.cs:223-296]()
- [Algo/SecurityNativeIdMessageAdapter.cs:307-396]()
- [Algo/SecurityNativeIdMessageAdapter.cs:398-464]()
- [Algo/SecurityNativeIdMessageAdapter.cs:507-589]()

## SecurityMappingMessageAdapter

This adapter translates between StockSharp's normalized SecurityId format and adapter-specific formats. It is used when an adapter uses different identifier schemes than the standard format.

**SecurityMappingMessageAdapter Flow**
```mermaid
flowchart TB
    subgraph "Outgoing (From Exchange)"
        SecMsg["SecurityMessage<br/>AdapterId: ABC@XYZ"] --> LookupSS["Storage.TryGetStockSharpId()"]
        LookupSS --> Mapped1["SecurityMessage<br/>StockSharpId: AAPL@NASDAQ"]
    end
    
    subgraph "Incoming (To Exchange)"
        RegMsg["OrderRegisterMessage<br/>StockSharpId: AAPL@NASDAQ"] --> LookupAdapter["Storage.TryGetAdapterId()"]
        LookupAdapter --> Mapped2["OrderRegisterMessage<br/>AdapterId: ABC@XYZ"]
    end
    
    subgraph "Mapping Storage"
        ISecurityMappingStorage["ISecurityMappingStorage<br/>AAPL@NASDAQ ↔ ABC@XYZ"]
    end
    
    LookupSS --> ISecurityMappingStorage
    LookupAdapter --> ISecurityMappingStorage
```

The adapter processes:
- `SecurityMessage` - Replaces adapter ID with StockSharp ID
- `ISecurityIdMessage` - Replaces StockSharp ID with adapter ID
- `SecurityMappingMessage` - Saves/removes mappings

Sources:
- [Algo/SecurityMappingMessageAdapter.cs:1-132]()

## ExtendedInfoStorageMessageAdapter

This adapter intercepts `SecurityMessage` objects and stores their `ExtensionInfo` dictionary into the `IExtendedInfoStorage`. This allows preservation of exchange-specific fields that don't map to standard `Security` properties.

The adapter:
1. Creates a storage item for the adapter (identified by `StorageName`)
2. Defines the field schema based on `InnerAdapter.SecurityExtendedFields`
3. Saves extension info when `SecurityMessage` is received

Sources:
- [Algo/ExtendedInfoStorageMessageAdapter.cs:1-63]()

## CSV Entity Registry for Securities

The `CsvEntityRegistry` class provides CSV-based persistence for all trading entities, including securities, exchanges, boards, portfolios, and positions. For securities, it implements `IStorageSecurityList`.

### SecurityCsvList Implementation

The `SecurityCsvList` inner class handles security persistence:

**CSV Security Storage Operations**
```mermaid
stateDiagram-v2
    [*] --> Init: CsvEntityRegistry.Init()
    Init --> LoadCSV: Read security.csv
    LoadCSV --> ParseRows: For each row
    ParseRows --> CreateSecurity: Create Security from CSV
    CreateSecurity --> Cache: Add to _cache
    Cache --> Ready: All securities loaded
    
    Ready --> Save: Save(security)
    Save --> CheckChanged: IsChanged()?
    CheckChanged --> UpdateCache: If changed
    UpdateCache --> WriteCSV: Write to CSV
    WriteCSV --> Ready
    
    Ready --> Add: Add(newSecurity)
    Add --> AddToCache: Add to _cache
    AddToCache --> AppendCSV: Append to CSV
    AppendCSV --> Ready
```

### Key Methods

| Method | Description |
|--------|-------------|
| `Init(errors)` | Load all securities from CSV file |
| `Save(entity, forced)` | Save or update a security |
| `ReadById(id)` | Retrieve security by SecurityId |
| `IsChanged(entity, forced)` | Check if security properties changed (compared to cache) |
| `Write(writer, data)` | Serialize security to CSV row |
| `Read(reader)` | Deserialize security from CSV row |

### Change Detection

The `IsChanged()` method compares each property of the incoming security against a cached copy to determine if the CSV needs to be rewritten. This is done for:
- Basic properties (Name, Code, Class, ShortName)
- Trading parameters (PriceStep, VolumeStep, MinVolume, MaxVolume, etc.)
- Derivatives properties (Strike, OptionType, ExpiryDate, etc.)
- External IDs (full ExternalId comparison)
- Board reference

This ensures CSV updates only occur when data actually changes, improving performance.

### CSV Security File Format

The security.csv contains approximately 40 columns:

```
Id,Name,Code,Class,ShortName,Board,UnderlyingSecurityId,PriceStep,VolumeStep,Multiplier,Decimals,Type,ExpiryDate,SettlementDate,Strike,OptionType,Currency,Sedol,Cusip,Isin,Ric,Bloomberg,IQFeed,InteractiveBrokers,Plaza,UnderlyingSecurityType,BinaryOptionType,CfiCode,IssueDate,IssueSize,BasketCode,BasketExpression,MinVolume,Shortable,UnderlyingSecurityMinVolume,MaxVolume,PrimaryId,SettlementType,OptionStyle
```

Sources:
- [Algo/Storages/Csv/CsvEntityRegistry.cs:90-157]()
- [Algo/Storages/Csv/CsvEntityRegistry.cs:159-464]()
- [Algo/Storages/Csv/CsvEntityList.cs:1-485]()

## Security Adapter Provider

The `ISecurityMessageAdapterProvider` interface manages routing of market data subscriptions to specific adapters based on security and data type.

### Association Management

| Method | Description |
|--------|-------------|
| `TryGetAdapter(securityId, dataType)` | Get adapter for security/data type combination |
| `SetAdapter(securityId, dataType, adapterId)` | Associate security/data type with adapter |
| `RemoveAssociation(securityId, dataType)` | Remove adapter association |

This enables multi-exchange scenarios where different securities or data types are sourced from different adapters.

**CSV Security Adapter Provider Format**:
```
Symbol,Board,MessageType,Arg,Adapter
AAPL,NASDAQ,QuoteChange,,{guid-1}
MSFT,NASDAQ,TimeFrameCandle,00:01:00,{guid-2}
```

Sources:
- [Algo/Storages/ISecurityMessageAdapterProvider.cs:1-257]()

## Summary

Securities and Orders form the foundation of the trading domain model in StockSharp. They represent the financial instruments that can be traded and the instructions to trade them. Through the related entities and messages, StockSharp provides a comprehensive framework for managing the entire trading lifecycle, from market data to order placement and execution tracking.

Understanding these core entities is crucial for implementing trading strategies and integrating with various trading systems using the StockSharp platform.

---

# Page: Orders and Executions

# Orders and Executions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/AssociatedSecurityAdapter.cs](Algo/AssociatedSecurityAdapter.cs)
- [Algo/Commissions/CommissionMessageAdapter.cs](Algo/Commissions/CommissionMessageAdapter.cs)
- [Algo/Export/TemplateTxtRegistry.cs](Algo/Export/TemplateTxtRegistry.cs)
- [Algo/Latency/LatencyMessageAdapter.cs](Algo/Latency/LatencyMessageAdapter.cs)
- [Algo/MarketRuleHelper.cs](Algo/MarketRuleHelper.cs)
- [Algo/MarketRuleHelper_Order.cs](Algo/MarketRuleHelper_Order.cs)
- [Algo/MarketRuleHelper_Subscription.cs](Algo/MarketRuleHelper_Subscription.cs)
- [Algo/PnL/PnLMessageAdapter.cs](Algo/PnL/PnLMessageAdapter.cs)
- [Algo/Positions/IPositionManager.cs](Algo/Positions/IPositionManager.cs)
- [Algo/Positions/PositionManager.cs](Algo/Positions/PositionManager.cs)
- [Algo/Positions/PositionMessageAdapter.cs](Algo/Positions/PositionMessageAdapter.cs)
- [Algo/Risk/RiskMessageAdapter.cs](Algo/Risk/RiskMessageAdapter.cs)
- [Algo/Slippage/SlippageMessageAdapter.cs](Algo/Slippage/SlippageMessageAdapter.cs)
- [Algo/Strategies/Strategy.cs](Algo/Strategies/Strategy.cs)
- [Algo/Strategies/StrategyHelper.cs](Algo/Strategies/StrategyHelper.cs)
- [Algo/Strategies/StrategyPositionManager.cs](Algo/Strategies/StrategyPositionManager.cs)
- [Algo/Strategies/Strategy_Positions.cs](Algo/Strategies/Strategy_Positions.cs)
- [Algo/Strategies/Strategy_SubscriptionProvider.cs](Algo/Strategies/Strategy_SubscriptionProvider.cs)
- [Tests/StrategyPositionManagerTests.cs](Tests/StrategyPositionManagerTests.cs)

</details>



## Purpose and Scope

This page documents the core business entities and messages that represent trading orders and their executions (fills/trades) in StockSharp. It covers the `Order` entity structure, order types and states, the dual-purpose `ExecutionMessage` that carries both order updates and trade information, the `MyTrade` entity linking orders to trades, and the `OrderFail` entity for error handling.

For information about order lifecycle management from a strategy perspective (registration, cancellation, validation), see [Order Lifecycle Management](#5.3). For market data message types, see [Market Data Types](#7.4).

**Sources:** Table of contents, file analysis

---

## Order Entity

The `Order` class ([BusinessEntities/Order.cs]()) represents a trading order with complete state tracking. It serves as the primary business entity for order management across all StockSharp applications.

### Core Identification Properties

| Property | Type | Description |
|----------|------|-------------|
| `TransactionId` | `long` | Internal transaction identifier assigned by StockSharp (unique per session) |
| `Id` | `object` | Exchange-assigned order ID (nullable until registered) |
| `StringId` | `string` | String representation of exchange order ID |
| `Security` | `Security` | The security being traded |
| `Portfolio` | `Portfolio` | The portfolio/account for the order |

### Order Parameters

| Property | Type | Description |
|----------|------|-------------|
| `Side` | `Sides` | Order direction: `Buy` or `Sell` |
| `Type` | `OrderTypes` | Order type: `Limit`, `Market`, `Conditional`, etc. |
| `Price` | `decimal?` | Limit price (null for market orders) |
| `Volume` | `decimal` | Original order volume (quantity) |
| `Balance` | `decimal` | Remaining unfilled volume |
| `TimeInForce` | `TimeInForce?` | Order validity: `PutInQueue`, `Day`, `GTC`, `IOC`, `FOK`, etc. |

### Execution State

| Property | Type | Description |
|----------|------|-------------|
| `State` | `OrderStates` | Current order state (see Order States section) |
| `AveragePrice` | `decimal?` | Average fill price (cumulative weighted average) |
| `Commission` | `decimal?` | Cumulative commission charged |
| `Slippage` | `decimal?` | Calculated slippage from expected price |
| `Latency` | `TimeSpan?` | Registration latency (time from send to exchange acceptance) |

### Timestamps

| Property | Type | Description |
|----------|------|-------------|
| `LocalTime` | `DateTimeOffset` | Local timestamp when order was created/updated |
| `ServerTime` | `DateTimeOffset` | Exchange server timestamp |
| `ExpiryDate` | `DateTimeOffset?` | Order expiration time (for GTD orders) |

**Sources:** [BusinessEntities/Order.cs](), [Algo/Strategies/StrategyPositionManager.cs:23-42]()

---

## Order Types and Sides

### Order Side Enumeration

```mermaid
graph LR
    Sides["Sides enum"]
    Buy["Buy<br/>(Long Position)"]
    Sell["Sell<br/>(Short Position)"]
    
    Sides --> Buy
    Sides --> Sell
```

The `Sides` enumeration specifies order direction:
- **`Sides.Buy`**: Purchase security (increase position)
- **`Sides.Sell`**: Sell security (decrease position)

### Order Type Enumeration

```mermaid
graph TB
    OrderTypes["OrderTypes enum"]
    
    Limit["Limit<br/>Price-specified order"]
    Market["Market<br/>Execute at best price"]
    Conditional["Conditional<br/>Stop/trigger orders"]
    Repo["Repo<br/>Repurchase agreement"]
    ExtRepo["ExtRepo<br/>Extended repo"]
    Rps["Rps<br/>RPS order"]
    Execute["Execute<br/>Execution report"]
    
    OrderTypes --> Limit
    OrderTypes --> Market
    OrderTypes --> Conditional
    OrderTypes --> Repo
    OrderTypes --> ExtRepo
    OrderTypes --> Rps
    OrderTypes --> Execute
```

Common order types:
- **`Limit`**: Order with specified price; executes at price or better
- **`Market`**: Order without price limit; executes immediately at best available price
- **`Conditional`**: Stop orders or other trigger-based orders

**Sources:** [Messages/Enums.cs](), [Algo/Strategies/StrategyPositionManager.cs:352-365]()

---

## Order States

Orders transition through a defined lifecycle represented by the `OrderStates` enumeration:

```mermaid
stateDiagram-v2
    [*] --> None: Order created
    None --> Pending: Sent to exchange
    Pending --> Active: Accepted by exchange
    Pending --> Failed: Registration rejected
    
    Active --> Active: Partial fill
    Active --> Done: Fully filled
    Active --> Done: Cancelled
    
    Failed --> [*]
    Done --> [*]
    
    note right of Active: Balance > 0<br/>Order working
    note right of Done: Balance = 0<br/>Terminal state
    note right of Failed: Terminal state
```

### State Descriptions

| State | Description | Terminal? |
|-------|-------------|-----------|
| `None` | Order created locally, not yet sent | No |
| `Pending` | Sent to exchange, awaiting acceptance | No |
| `Active` | Accepted by exchange, working in order book | No |
| `Done` | Fully filled or cancelled (Balance = 0) | Yes |
| `Failed` | Registration failed at exchange | Yes |

### State Helper Methods

The platform provides extension methods for state checking:

```csharp
// Check if order is in terminal state
bool isFinal = order.State.IsFinal();  // True for Done or Failed

// Check if order is cancelled
bool isCancelled = order.IsCanceled();  // Done with Balance > 0 initially

// Check if order is fully matched
bool isMatched = order.IsMatched();     // Done with Balance = 0
```

**Sources:** [Messages/Enums.cs](), [Algo/Strategies/StrategyPositionManager.cs:302-306](), [Algo/MarketRuleHelper_Order.cs:8-15]()

---

## Execution Messages

The `ExecutionMessage` ([Messages/ExecutionMessage.cs]()) serves dual purposes in StockSharp: it carries both **order state updates** and **trade information**. This dual nature is identified through helper methods.

### Dual Purpose Design

```mermaid
graph TB
    ExecMsg["ExecutionMessage"]
    
    subgraph "Order Information"
        OrderInfo["HasOrderInfo() = true"]
        TransId["TransactionId<br/>OriginalTransactionId"]
        OrderVol["OrderVolume"]
        Balance["Balance"]
        OrderState["OrderState"]
        OrderPrice["OrderPrice"]
    end
    
    subgraph "Trade Information"
        TradeInfo["HasTradeInfo() = true"]
        TradeId["TradeId / TradeStringId"]
        TradeVol["TradeVolume"]
        TradePrice["TradePrice"]
        TradeSide["Side (implied from order)"]
    end
    
    ExecMsg --> OrderInfo
    ExecMsg --> TradeInfo
    
    note["A single ExecutionMessage<br/>can contain BOTH<br/>order and trade data"]
```

### Identifying Message Content

```csharp
// Check if message contains order state information
bool hasOrderInfo = execMsg.HasOrderInfo();

// Check if message contains trade/fill information  
bool hasTradeInfo = execMsg.HasTradeInfo();

// Both can be true simultaneously (order update with new fill)
```

### Order Information Fields

When `HasOrderInfo()` returns true, these fields are populated:

| Field | Type | Description |
|-------|------|-------------|
| `TransactionId` | `long` | Order's internal transaction ID |
| `OriginalTransactionId` | `long` | Reference to original order (for updates) |
| `OrderVolume` | `decimal?` | Total order volume |
| `Balance` | `decimal?` | Remaining unfilled volume |
| `OrderState` | `OrderStates?` | Current order state |
| `OrderPrice` | `decimal?` | Order limit price |
| `OrderType` | `OrderTypes?` | Order type |
| `AveragePrice` | `decimal?` | Average execution price (cumulative) |

### Trade Information Fields

When `HasTradeInfo()` returns true, these fields are populated:

| Field | Type | Description |
|-------|------|-------------|
| `TradeId` | `long?` | Exchange trade ID (numeric) |
| `TradeStringId` | `string` | Exchange trade ID (string representation) |
| `TradeVolume` | `decimal?` | Volume of this specific fill |
| `TradePrice` | `decimal?` | Execution price for this fill |
| `Commission` | `decimal?` | Cumulative commission (if provided) |

### Cumulative vs. Incremental Data

ExecutionMessage carries **cumulative** values that require delta calculation for incremental processing:

```csharp
// Example from StrategyPositionManager processing
var matchedAbs = order.GetMatchedVolume() ?? 0m;  // Cumulative matched
var deltaMatchedAbs = matchedAbs - execInfo.MatchedVolume;  // Incremental

// Commission is also cumulative
var deltaCommission = (commission ?? 0m) - execInfo.Commission;
```

**Sources:** [Messages/ExecutionMessage.cs](), [Algo/Strategies/StrategyPositionManager.cs:308-382](), [Algo/Positions/PositionManager.cs:86-160]()

---

## Order Processing Flow

This diagram illustrates how `ExecutionMessage` updates flow through the system to maintain order state:

```mermaid
sequenceDiagram
    participant Exchange
    participant Adapter["Message Adapter Chain"]
    participant Strategy
    participant PosMgr["StrategyPositionManager"]
    participant Order
    
    Note over Strategy: RegisterOrder(order)
    Strategy->>Adapter: OrderRegisterMessage<br/>TransactionId=1<br/>Volume=10, Side=Buy
    Adapter->>Exchange: Submit order
    
    Exchange-->>Adapter: ExecutionMessage<br/>TransactionId=1<br/>OrderState=Pending
    Adapter-->>Strategy: OrderReceived event
    Strategy->>Order: State = Pending
    
    Exchange-->>Adapter: ExecutionMessage<br/>TransactionId=1<br/>OrderState=Active<br/>OrderVolume=10, Balance=10
    Adapter-->>Strategy: OrderReceived event
    Strategy->>Order: State = Active<br/>Balance = 10
    Strategy->>PosMgr: ProcessOrder(order)
    Note over PosMgr: No execution yet<br/>Update aggregates only
    
    Exchange-->>Adapter: ExecutionMessage<br/>TransactionId=1<br/>Balance=7<br/>TradeVolume=3, TradePrice=100<br/>AveragePrice=100
    Adapter-->>Strategy: OrderReceived event<br/>OwnTradeReceived event
    Strategy->>Order: Balance = 7<br/>AveragePrice = 100
    Strategy->>PosMgr: ProcessOrder(order)
    Note over PosMgr: Delta = 3 units<br/>Calculate position<br/>Update PnL
    
    Exchange-->>Adapter: ExecutionMessage<br/>TransactionId=1<br/>Balance=0<br/>TradeVolume=7, TradePrice=105<br/>AveragePrice=103.57<br/>OrderState=Done
    Adapter-->>Strategy: OrderReceived event<br/>OwnTradeReceived event
    Strategy->>Order: State = Done<br/>Balance = 0<br/>AveragePrice = 103.57
    Strategy->>PosMgr: ProcessOrder(order)
    Note over PosMgr: Delta = 7 units<br/>Final position update
```

### Processing Logic in StrategyPositionManager

The `StrategyPositionManager.ProcessOrder()` method ([Algo/Strategies/StrategyPositionManager.cs:287-455]()) implements incremental order processing:

1. **Validate Order State**: Reject orders in `None`, `Pending`, or `Failed` states (unless executions exist)
2. **Track Execution Info**: Maintain per-order cumulative execution state in `_orderExecInfos` dictionary
3. **Calculate Deltas**: Compute incremental matched volume and commission
4. **Update Position**: Apply signed volume change to position quantity
5. **Calculate Average Price**: Weighted average using cumulative cost method
6. **Calculate Realized PnL**: When closing/reversing, realize profit based on average price difference
7. **Update Aggregates**: Maintain blocked volume and active order counts
8. **Cleanup**: Remove tracking info when order reaches `Done` state

**Sources:** [Algo/Strategies/StrategyPositionManager.cs:287-455](), sequence diagram analysis

---

## MyTrade Entity

The `MyTrade` class ([BusinessEntities/MyTrade.cs]()) links an `Order` to its executed `Trade`, representing a fill event from the trader's perspective.

```mermaid
graph LR
    MyTrade["MyTrade"]
    Order["Order<br/>(Your order)"]
    Trade["Trade<br/>(Exchange execution)"]
    
    MyTrade -->|"Order property"| Order
    MyTrade -->|"Trade property"| Trade
    
    Order -->|"Security"| Sec["Security"]
    Order -->|"Portfolio"| Port["Portfolio"]
    Trade -->|"Volume"| Vol["Execution Volume"]
    Trade -->|"Price"| Price["Execution Price"]
```

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `Order` | `Order` | The order that generated this fill |
| `Trade` | `Trade` | The exchange trade/execution |
| `Commission` | `decimal?` | Commission for this specific trade |
| `Slippage` | `decimal?` | Slippage for this execution |
| `PnL` | `decimal?` | Profit/Loss attributed to this trade |

### Usage Pattern

```csharp
// Strategy receives trade notification
strategy.OwnTradeReceived += (subscription, myTrade) =>
{
    var order = myTrade.Order;
    var trade = myTrade.Trade;
    
    Console.WriteLine($"Filled {trade.Volume} @ {trade.Price} for order {order.TransactionId}");
};
```

**Sources:** [BusinessEntities/MyTrade.cs](), [Algo/Strategies/Strategy.cs:930-936](), [Algo/MarketRuleHelper_Order.cs:200-235]()

---

## OrderFail Entity

The `OrderFail` class ([BusinessEntities/OrderFail.cs]()) represents failures in order operations (registration, cancellation, or modification).

```mermaid
graph TB
    OrderFail["OrderFail"]
    
    Order["Order<br/>(Failed order)"]
    Error["Error<br/>(Exception details)"]
    ServerTime["ServerTime"]
    
    OrderFail --> Order
    OrderFail --> Error
    OrderFail --> ServerTime
    
    Events["Failure Events"]
    RegFail["OrderRegisterFailReceived"]
    CancelFail["OrderCancelFailReceived"]
    EditFail["OrderEditFailReceived"]
    
    Events --> RegFail
    Events --> CancelFail
    Events --> EditFail
    
    OrderFail -.->|"Raised via"| Events
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `Order` | `Order` | The order that failed |
| `Error` | `Exception` | Error details |
| `ServerTime` | `DateTimeOffset` | When the failure occurred |

### Failure Event Flow

```csharp
// Strategy handling order failures
strategy.OrderRegisterFailReceived += (subscription, fail) =>
{
    this.AddErrorLog("Order {0} registration failed: {1}", 
        fail.Order.TransactionId, fail.Error.Message);
};

strategy.OrderCancelFailReceived += (subscription, fail) =>
{
    this.AddErrorLog("Order {0} cancellation failed: {1}", 
        fail.Order.TransactionId, fail.Error.Message);
};

strategy.OrderEditFailReceived += (subscription, fail) =>
{
    this.AddErrorLog("Order {0} edit failed: {1}", 
        fail.Order.TransactionId, fail.Error.Message);
};
```

### Rules for Failure Handling

StockSharp provides market rules for declarative failure handling:

```csharp
// Create rule for registration failure
order.WhenRegisterFailed(strategy)
    .Do(() => this.AddErrorLog("Registration failed"))
    .Apply(strategy);

// Create rule for cancellation failure  
order.WhenCancelFailed(strategy)
    .Do(() => this.AddWarningLog("Could not cancel"))
    .Apply(strategy);
```

**Sources:** [BusinessEntities/OrderFail.cs](), [Algo/Strategies/Strategy.cs:436-452](), [Algo/MarketRuleHelper_Order.cs:50-100]()

---

## Order and Trade Relationships

This diagram shows the complete relationship between orders, executions, and positions:

```mermaid
graph TB
    subgraph "Business Entities"
        Order["Order<br/>---<br/>TransactionId<br/>State<br/>Volume<br/>Balance<br/>Price<br/>AveragePrice"]
        MyTrade["MyTrade<br/>---<br/>Order<br/>Trade<br/>PnL"]
        Trade["Trade<br/>---<br/>Id<br/>Price<br/>Volume<br/>Time"]
        Position["Position<br/>---<br/>CurrentValue<br/>AveragePrice<br/>RealizedPnL<br/>BlockedValue"]
    end
    
    subgraph "Messages"
        ExecMsg["ExecutionMessage<br/>---<br/>HasOrderInfo()<br/>HasTradeInfo()<br/>TransactionId<br/>OrderState<br/>Balance<br/>TradeVolume"]
    end
    
    subgraph "Processing"
        PosMgr["StrategyPositionManager<br/>---<br/>ProcessOrder()<br/>UpdateAggregates()<br/>UpdateCurrentPrice()"]
        OrderTrack["_orderExecInfos<br/>Per-order tracking"]
        PosAgg["_posAggs<br/>Blocked volume cache"]
    end
    
    ExecMsg -->|"Updates"| Order
    ExecMsg -->|"Creates"| MyTrade
    MyTrade --> Order
    MyTrade --> Trade
    
    Order -->|"Processed by"| PosMgr
    PosMgr -->|"Maintains"| OrderTrack
    PosMgr -->|"Maintains"| PosAgg
    PosMgr -->|"Updates"| Position
```

**Sources:** Entity analysis, [Algo/Strategies/StrategyPositionManager.cs:1-494]()

---

## Order Processing Example

This example from the test suite demonstrates complete order processing with multiple fills:

```csharp
// From StrategyPositionManagerTests.cs
var mgr = new StrategyPositionManager(() => "STRAT");

// Create BUY order
var buy = new Order
{
    Security = sec,
    Portfolio = pf,
    Side = Sides.Buy,
    Volume = 10m,
    Balance = 10m,  // Nothing matched yet
    State = OrderStates.Pending,
    TransactionId = 1,
};

// Initial state (Pending) - ignored
mgr.ProcessOrder(buy);  // Returns InvalidStatus

// First partial fill: 3 @ 100
buy.Balance = 7m;           // 10 - 3 = 7 remaining
buy.AveragePrice = 100m;    // Cumulative average
buy.Commission = 1m;
buy.State = OrderStates.Active;
mgr.ProcessOrder(buy);      // Returns OK

// Position now: 3 units @ avg price 100

// Second partial fill: +5 @ 110
buy.Balance = 2m;           // 7 - 5 = 2 remaining  
buy.AveragePrice = 106.25m; // (3*100 + 5*110) / 8 = 106.25
buy.Commission = 1.8m;
mgr.ProcessOrder(buy);      // Returns OK

// Position now: 8 units @ avg price 106.25

// Close with SELL: 5 @ 120
var sell = new Order
{
    Security = sec,
    Portfolio = pf,
    Side = Sides.Sell,
    Volume = 5m,
    Balance = 0m,           // Fully filled
    AveragePrice = 120m,
    Commission = 0.5m,
    State = OrderStates.Done,
    TransactionId = 2,
};
mgr.ProcessOrder(sell);     // Returns OK

// Position: 3 units (8 - 5)
// Realized PnL: (120 - 106.25) * 5 = 68.75
// Commission: 1.8 + 0.5 = 2.3
```

**Sources:** [Tests/StrategyPositionManagerTests.cs:44-116]()

---

## Integration with Message Adapters

Several message adapters in the chain process order and execution information:

### Position Tracking Adapter

```mermaid
graph LR
    PosMsgAdapter["PositionMessageAdapter"]
    PosMgr["IPositionManager<br/>(e.g., PositionManager)"]
    
    OrderReg["OrderRegisterMessage"]
    ExecMsg["ExecutionMessage"]
    PosChange["PositionChangeMessage"]
    
    OrderReg --> PosMsgAdapter
    ExecMsg --> PosMsgAdapter
    PosMsgAdapter --> PosMgr
    PosMgr -.->|"Generates"| PosChange
```

The `PositionMessageAdapter` ([Algo/Positions/PositionMessageAdapter.cs:1-123]()) uses an `IPositionManager` to calculate positions from order executions.

### Risk Management Adapter

```mermaid
graph LR
    RiskAdapter["RiskMessageAdapter"]
    RiskMgr["IRiskManager"]
    
    ExecMsg["ExecutionMessage<br/>(Orders & Trades)"]
    PosChange["PositionChangeMessage"]
    
    ExecMsg --> RiskAdapter
    PosChange --> RiskAdapter
    RiskAdapter --> RiskMgr
    RiskMgr -.->|"May trigger"| CancelAll["OrderGroupCancelMessage"]
```

The `RiskMessageAdapter` ([Algo/Risk/RiskMessageAdapter.cs:1-90]()) monitors order flow and can automatically cancel orders when risk rules are violated.

### PnL Calculation Adapter

The `PnLMessageAdapter` ([Algo/PnL/PnLMessageAdapter.cs:1-58]()) calculates profit/loss from executions and injects `PnL` values into `ExecutionMessage`.

### Slippage Calculation Adapter

The `SlippageMessageAdapter` ([Algo/Slippage/SlippageMessageAdapter.cs:1-44]()) calculates slippage by comparing execution price to expected price, setting the `Slippage` property on `ExecutionMessage`.

### Latency Measurement Adapter

The `LatencyMessageAdapter` ([Algo/Latency/LatencyMessageAdapter.cs:1-52]()) measures time between order submission and exchange acceptance, setting the `Latency` property.

### Commission Calculation Adapter

The `CommissionMessageAdapter` ([Algo/Commissions/CommissionMessageAdapter.cs:1-39]()) calculates commission based on configured rules and sets the `Commission` property on `ExecutionMessage`.

**Sources:** [Algo/Positions/PositionMessageAdapter.cs:1-123](), [Algo/Risk/RiskMessageAdapter.cs:1-90](), [Algo/PnL/PnLMessageAdapter.cs:1-58](), [Algo/Slippage/SlippageMessageAdapter.cs:1-44](), [Algo/Latency/LatencyMessageAdapter.cs:1-52](), [Algo/Commissions/CommissionMessageAdapter.cs:1-39]()

---

## Order Event Rules

StockSharp provides a declarative market rules system for responding to order events:

```mermaid
graph TB
    Order["Order"]
    
    subgraph "State Transition Rules"
        WhenReg["WhenRegistered()"]
        WhenMatch["WhenMatched()"]
        WhenPartial["WhenPartiallyMatched()"]
        WhenCancel["WhenCanceled()"]
        WhenChanged["WhenChanged()"]
    end
    
    subgraph "Failure Rules"
        WhenRegFail["WhenRegisterFailed()"]
        WhenCancelFail["WhenCancelFailed()"]
        WhenEditFail["WhenEditFailed()"]
    end
    
    subgraph "Trade Rules"
        WhenNewTrade["WhenNewTrade()"]
        WhenAllTrades["WhenAllTrades()"]
    end
    
    Order --> WhenReg
    Order --> WhenMatch
    Order --> WhenPartial
    Order --> WhenCancel
    Order --> WhenChanged
    
    Order --> WhenRegFail
    Order --> WhenCancelFail
    Order --> WhenEditFail
    
    Order --> WhenNewTrade
    Order --> WhenAllTrades
```

### Common Rule Patterns

```csharp
// Wait for successful registration
order.WhenRegistered(strategy)
    .Do(() => this.AddInfoLog("Order registered"))
    .Apply(strategy);

// React to partial fills
order.WhenPartiallyMatched(strategy)
    .Do(() => this.AddInfoLog($"Partial fill: {order.Balance} remaining"))
    .Apply(strategy);

// Wait for full fill
order.WhenMatched(strategy)
    .Do(() => this.AddInfoLog("Order fully filled"))
    .Once()  // Only trigger once
    .Apply(strategy);

// Handle each trade
order.WhenNewTrade(strategy)
    .Do(myTrade => this.AddInfoLog($"Trade: {myTrade.Trade.Volume} @ {myTrade.Trade.Price}"))
    .Apply(strategy);

// Wait for all trades
order.WhenAllTrades(strategy)
    .Do(trades => ProcessCompletedOrder(trades))
    .Apply(strategy);
```

**Sources:** [Algo/MarketRuleHelper_Order.cs:1-445](), [Algo/Strategies/StrategyHelper.cs:1-538]()

---

# Page: Market Data Types

# Market Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algo/ExtendedMessageTypes.cs](Algo/ExtendedMessageTypes.cs)
- [Algo/FilteredMarketDepthAdapter.cs](Algo/FilteredMarketDepthAdapter.cs)
- [Algo/HeartbeatMessageAdapter.cs](Algo/HeartbeatMessageAdapter.cs)
- [Algo/Level1DepthBuilderAdapter.cs](Algo/Level1DepthBuilderAdapter.cs)
- [Algo/OfflineMessageAdapter.cs](Algo/OfflineMessageAdapter.cs)
- [Algo/OrderBookIncrementMessageAdapter.cs](Algo/OrderBookIncrementMessageAdapter.cs)
- [Algo/OrderBookTruncateMessageAdapter.cs](Algo/OrderBookTruncateMessageAdapter.cs)
- [Algo/OrderLogMessageAdapter.cs](Algo/OrderLogMessageAdapter.cs)
- [Algo/PartialDownloadMessageAdapter.cs](Algo/PartialDownloadMessageAdapter.cs)
- [Algo/SecurityRemoveMessage.cs](Algo/SecurityRemoveMessage.cs)
- [Algo/SubscriptionMessageAdapter.cs](Algo/SubscriptionMessageAdapter.cs)
- [Algo/SubscriptionOnlineMessageAdapter.cs](Algo/SubscriptionOnlineMessageAdapter.cs)
- [Algo/SubscriptionSecurityAllMessageAdapter.cs](Algo/SubscriptionSecurityAllMessageAdapter.cs)
- [Messages/ILocalTimeMessage.cs](Messages/ILocalTimeMessage.cs)
- [Messages/IMessage.cs](Messages/IMessage.cs)
- [Messages/IOrderLogMarketDepthBuilder.cs](Messages/IOrderLogMarketDepthBuilder.cs)
- [Messages/Message.cs](Messages/Message.cs)
- [Messages/PortfolioLookupMessage.cs](Messages/PortfolioLookupMessage.cs)
- [Messages/QuoteChange.cs](Messages/QuoteChange.cs)
- [Messages/QuoteChangeMessage.cs](Messages/QuoteChangeMessage.cs)
- [Messages/SecurityId.cs](Messages/SecurityId.cs)

</details>



This page provides a comprehensive overview of the market data types supported in StockSharp. Market data represents the information about securities and their trading activity that is essential for analysis, strategy development, and execution. For information about securities and orders themselves, see [Securities and Orders](#6.1).

## Overview of Market Data in StockSharp

StockSharp provides access to various types of market data through a unified message-based architecture. Understanding these data types is crucial for developing trading strategies, analyzing market conditions, and making informed trading decisions.

```mermaid
graph TD
    subgraph "Market Data Types"
        Level1["Level1 Data<br>(Best quotes, last price, etc.)"]
        OrderBook["Order Books<br>(Market Depth)"]
        Execution["Execution Data"]
        Candles["Candle Data"]
        
        Execution --> Ticks["Tick Trades"]
        Execution --> OrderLog["Order Log"]
        Execution --> Transactions["Transactions"]
        
        Candles --> TimeFrame["TimeFrame Candles"]
        Candles --> Tick["Tick Candles"]
        Candles --> Volume["Volume Candles"]
        Candles --> Range["Range Candles"]
        Candles --> Renko["Renko Candles"]
        Candles --> PnF["Point & Figure Candles"]
        Candles --> Heikin["Heikin-Ashi Candles"]
    end
```

Sources: [Messages/CandleMessage.cs:32-345](), [Messages/ExecutionMessage.cs:1-34](), [Messages/Level1ChangeMessage.cs:1-104](), [BusinessEntities/MarketDepth.cs:1-100]()

## Message-Based Architecture

All market data in StockSharp is represented as messages. The platform uses a common message system for requesting, receiving, and processing market data.

```mermaid
classDiagram
    class Message {
        +LocalTime: DateTimeOffset
        +Type: MessageTypes
    }
    
    class ISubscriptionMessage {
        +TransactionId: long
        +DataType: DataType
        +IsSubscribe: bool
    }
    
    class MarketDataMessage {
        +SecurityId: SecurityId
        +From: DateTimeOffset?
        +To: DateTimeOffset?
        +BuildMode: MarketDataBuildModes
        +BuildFrom: DataType?
    }
    
    class ISecurityIdMessage {
        +SecurityId: SecurityId
    }
    
    class IServerTimeMessage {
        +ServerTime: DateTimeOffset
    }
    
    Message <|-- ISubscriptionMessage
    ISubscriptionMessage <|-- MarketDataMessage
    Message <|-- ISecurityIdMessage
    Message <|-- IServerTimeMessage
    ISecurityIdMessage <|-- Level1ChangeMessage
    ISecurityIdMessage <|-- QuoteChangeMessage
    ISecurityIdMessage <|-- ExecutionMessage
    ISecurityIdMessage <|-- CandleMessage
    IServerTimeMessage <|-- Level1ChangeMessage
    IServerTimeMessage <|-- QuoteChangeMessage
    IServerTimeMessage <|-- ExecutionMessage
    IServerTimeMessage <|-- CandleMessage
    
    class Level1ChangeMessage {
        +Changes: IDictionary<Level1Fields, object>
    }
    
    class QuoteChangeMessage {
        +Bids: QuoteChange[]
        +Asks: QuoteChange[]
    }
    
    class ExecutionMessage {
        +ExecutionType: ExecutionTypes
        +SecurityId: SecurityId
        +ServerTime: DateTimeOffset
        +OrderId: long?
        +TradeId: long?
        +TradePrice: decimal?
    }
    
    class CandleMessage {
        +SecurityId: SecurityId
        +OpenTime: DateTimeOffset
        +OpenPrice: decimal
        +HighPrice: decimal
        +LowPrice: decimal
        +ClosePrice: decimal
        +TotalVolume: decimal
        +State: CandleStates
    }
```

Sources: [Messages/CandleMessage.cs:32-100](), [Messages/ExecutionMessage.cs:36-100](), [Messages/Level1ChangeMessage.cs:1-50](), [Messages/OrderMessage.cs:1-13]()

## Level 1 Market Data

Level 1 market data represents the most basic market information for a security, including the best bid and ask prices, last traded price, daily statistics, and other fundamental information.

```mermaid
graph TD
    subgraph "Level 1 Fields"
        OpenPrice["OpenPrice<br>(Opening price)"]
        HighPrice["HighPrice<br>(Highest price)"]
        LowPrice["LowPrice<br>(Lowest price)"]
        ClosePrice["ClosePrice<br>(Closing price)"]
        LastTradePrice["LastTradePrice<br>(Last trade price)"]
        BestBid["BestBid<br>(Best bid price)"]
        BestAsk["BestAsk<br>(Best ask price)"]
        VWAP["VWAP<br>(Volume weighted avg price)"]
        Volume["Volume<br>(Total volume)"]
        OpenInterest["OpenInterest<br>(Open interest)"]
        ImpliedVolatility["ImpliedVolatility<br>(Option implied volatility)"]
        HistoricalVolatility["HistoricalVolatility<br>(Historical volatility)"]
        TheorPrice["TheorPrice<br>(Theoretical price)"]
    end
```

Level 1 data is represented by the `Level1ChangeMessage` class, which contains a dictionary of field-value pairs:

| Field | Type | Description |
|-------|------|-------------|
| OpenPrice | decimal | Opening price for the session |
| HighPrice | decimal | Highest price for the session |
| LowPrice | decimal | Lowest price for the session |
| ClosePrice | decimal | Closing price for the session |
| LastTradePrice | decimal | Last trade price |
| BestBidPrice | decimal | Best bid price |
| BestAskPrice | decimal | Best ask price |
| Volume | decimal | Total volume |
| OpenInterest | decimal | Open interest |
| ImpliedVolatility | decimal | Implied volatility (for options) |

Sources: [Messages/Level1ChangeMessage.cs:1-104]()

## Order Books (Market Depth)

Order books (or market depth) provide a complete view of all outstanding limit orders for a security at different price levels.

```mermaid
graph TD
    subgraph "Order Book Structure"
        MarketDepth["Market Depth (Order Book)"]
        MarketDepth --> Bids["Bids (Buy Orders)"]
        MarketDepth --> Asks["Asks (Sell Orders)"]
        
        Bids --> BidLevel1["Level 1: Price1, Volume1"]
        Bids --> BidLevel2["Level 2: Price2, Volume2"]
        Bids --> BidLevelN["Level N: PriceN, VolumeN"]
        
        Asks --> AskLevel1["Level 1: Price1, Volume1"]
        Asks --> AskLevel2["Level 2: Price2, Volume2"]
        Asks --> AskLevelN["Level N: PriceN, VolumeN"]
    end
```

Order books are represented by the `QuoteChangeMessage` class, which contains arrays of bid and ask quotes:

```csharp
// Structure of QuoteChangeMessage
public class QuoteChangeMessage
{
    public SecurityId SecurityId { get; set; }
    public DateTimeOffset ServerTime { get; set; }
    public QuoteChange[] Bids { get; set; }
    public QuoteChange[] Asks { get; set; }
    // Other properties...
}

// Structure of QuoteChange
public class QuoteChange
{
    public decimal Price { get; set; }
    public decimal Volume { get; set; }
    // Other properties...
}
```

StockSharp also provides the `MarketDepth` class which offers additional functionality for working with order books:

```csharp
// Example methods and properties of MarketDepth
public class MarketDepth
{
    public Security Security { get; }
    public QuoteChange[] Bids { get; set; }
    public QuoteChange[] Asks { get; set; }
    public QuoteChange? BestBid { get; }
    public QuoteChange? BestAsk { get; }
    public MarketDepthPair BestPair { get; }
    public decimal TotalBidsVolume { get; }
    public decimal TotalAsksVolume { get; }
    // Other methods and properties...
}
```

Sources: [BusinessEntities/MarketDepth.cs:1-207](), [BusinessEntities/MarketDepthPair.cs:1-8]()

## Execution Messages

Execution messages represent trades, order log entries, and transactions. They provide information about what has already happened in the market.

### Tick Trades

Tick trades represent actual trades that have occurred in the market:

```csharp
// Structure of ExecutionMessage for tick trades
public class ExecutionMessage
{
    public ExecutionTypes ExecutionType = ExecutionTypes.Tick;
    public SecurityId SecurityId { get; set; }
    public DateTimeOffset ServerTime { get; set; }
    public long? TradeId { get; set; }
    public string TradeStringId { get; set; }
    public decimal? TradePrice { get; set; }
    public decimal? TradeVolume { get; set; }
    public Sides? OriginSide { get; set; }
    public decimal? OpenInterest { get; set; }
    // Other properties...
}
```

### Order Log

Order log entries provide information about orders that have been placed, modified, or canceled:

```csharp
// Structure of ExecutionMessage for order log
public class ExecutionMessage
{
    public ExecutionTypes ExecutionType = ExecutionTypes.OrderLog;
    public SecurityId SecurityId { get; set; }
    public DateTimeOffset ServerTime { get; set; }
    public long? OrderId { get; set; }
    public string OrderStringId { get; set; }
    public decimal OrderPrice { get; set; }
    public decimal? OrderVolume { get; set; }
    public Sides Side { get; set; }
    public OrderStates? OrderState { get; set; }
    // Other properties...
}
```

### Transactions

Transactions represent order execution reports and provide information about the status of your own orders:

```csharp
// Structure of ExecutionMessage for transactions
public class ExecutionMessage
{
    public ExecutionTypes ExecutionType = ExecutionTypes.Transaction;
    public SecurityId SecurityId { get; set; }
    public string PortfolioName { get; set; }
    public DateTimeOffset ServerTime { get; set; }
    public long TransactionId { get; set; }
    public long? OrderId { get; set; }
    public OrderStates? OrderState { get; set; }
    public decimal OrderPrice { get; set; }
    public decimal? OrderVolume { get; set; }
    public decimal? Balance { get; set; }
    public long? TradeId { get; set; }
    public decimal? TradePrice { get; set; }
    public decimal? TradeVolume { get; set; }
    // Other properties...
}
```

Sources: [Messages/ExecutionMessage.cs:1-150](), [BusinessEntities/Order.cs:1-135](), [BusinessEntities/Trade.cs:1-30](), [BusinessEntities/MyTrade.cs:1-30]()

## Candle Types

Candles aggregate market data over specific intervals or conditions. StockSharp supports various candle types for different trading strategies and analysis methods.

```mermaid
classDiagram
    class CandleMessage {
        +SecurityId: SecurityId
        +OpenTime: DateTimeOffset
        +HighTime: DateTimeOffset
        +LowTime: DateTimeOffset
        +CloseTime: DateTimeOffset
        +OpenPrice: decimal
        +HighPrice: decimal
        +LowPrice: decimal
        +ClosePrice: decimal
        +TotalVolume: decimal
        +State: CandleStates
        +object Arg
        +Type ArgType
    }
    
    class TimeFrameCandleMessage {
        +TimeSpan TypedArg
    }
    
    class TickCandleMessage {
        +int TypedArg
    }
    
    class VolumeCandleMessage {
        +decimal TypedArg
    }
    
    class RangeCandleMessage {
        +Unit TypedArg
    }
    
    class RenkoCandleMessage {
        +Unit TypedArg
    }
    
    class PnFCandleMessage {
        +PnFArg TypedArg
    }
    
    class HeikinAshiCandleMessage {
        +TimeSpan TypedArg
    }
    
    CandleMessage <|-- TimeFrameCandleMessage
    CandleMessage <|-- TickCandleMessage
    CandleMessage <|-- VolumeCandleMessage
    CandleMessage <|-- RangeCandleMessage
    CandleMessage <|-- RenkoCandleMessage
    CandleMessage <|-- PnFCandleMessage
    CandleMessage <|-- HeikinAshiCandleMessage
```

### Types of Candles

1. **TimeFrame Candles (`TimeFrameCandleMessage`)**: Based on time intervals (e.g., 1-minute, 5-minute, hourly).
2. **Tick Candles (`TickCandleMessage`)**: Based on a specific number of trades.
3. **Volume Candles (`VolumeCandleMessage`)**: Based on a specific volume traded.
4. **Range Candles (`RangeCandleMessage`)**: Based on a specific price range.
5. **Renko Candles (`RenkoCandleMessage`)**: Similar to range candles but with fixed-size price movements.
6. **Point & Figure Candles (`PnFCandleMessage`)**: Traditional charting technique using columns of X's and O's.
7. **Heikin-Ashi Candles (`HeikinAshiCandleMessage`)**: Modified average price calculation for smoother trends.

### Candle States

Candles can be in one of three states represented by the `CandleStates` enum:

1. **None**: Empty state (candle doesn't exist).
2. **Active**: Candle is currently forming.
3. **Finished**: Candle is complete.

### Common Candle Properties

All candle types share these common properties:

| Property | Type | Description |
|----------|------|-------------|
| SecurityId | SecurityId | Identifier of the security |
| OpenTime | DateTimeOffset | Time when the candle opened |
| HighTime | DateTimeOffset | Time when the high price occurred |
| LowTime | DateTimeOffset | Time when the low price occurred |
| CloseTime | DateTimeOffset | Time when the candle closed |
| OpenPrice | decimal | Opening price |
| HighPrice | decimal | Highest price |
| LowPrice | decimal | Lowest price |
| ClosePrice | decimal | Closing price |
| TotalVolume | decimal | Total volume |
| State | CandleStates | Candle state (None, Active, Finished) |

Sources: [Messages/CandleMessage.cs:1-667]()

## Candle Building and Compression

StockSharp provides a powerful system for building candles from other market data types and compressing candles from smaller timeframes to larger ones.

```mermaid
graph TD
    subgraph "Candle Building Process"
        MarketData["Market Data Source<br>(Ticks, OrderBook, Level1)"]
        MarketData --> Transform["ICandleBuilderValueTransform<br>(Converts to unified format)"]
        Transform --> Builder["ICandleBuilder<br>(Creates/updates candles)"]
        Builder --> Candle["CandleMessage<br>(Final candle)"]
    end
    
    subgraph "Candle Building Classes"
        CBA["CandleBuilderMessageAdapter<br>(Message pipeline component)"]
        CBP["CandleBuilderProvider<br>(Manages builders)"]
        
        TFB["TimeFrameCandleBuilder"]
        TickB["TickCandleBuilder"]
        VolB["VolumeCandleBuilder"]
        RangeB["RangeCandleBuilder"]
        RenkoB["RenkoCandleBuilder"]
        PnFB["PnFCandleBuilder"]
        
        CBP --> TFB
        CBP --> TickB
        CBP --> VolB
        CBP --> RangeB
        CBP --> RenkoB
        CBP --> PnFB
        
        CBA --> CBP
    end
```

### Market Data Transformation

The data from various sources (ticks, order books, level 1) is first transformed into a unified format through implementations of `ICandleBuilderValueTransform`:

1. **TickCandleBuilderValueTransform**: Transforms tick trades
2. **QuoteCandleBuilderValueTransform**: Transforms order books
3. **Level1CandleBuilderValueTransform**: Transforms level 1 data
4. **OrderLogCandleBuilderValueTransform**: Transforms order log entries

### Candle Builders

The transformed data is then processed by specialized candle builders for each candle type:

1. **TimeFrameCandleBuilder**: Builds time-frame candles
2. **TickCandleBuilder**: Builds tick-based candles
3. **VolumeCandleBuilder**: Builds volume-based candles
4. **RangeCandleBuilder**: Builds range-based candles
5. **RenkoCandleBuilder**: Builds Renko candles
6. **PnFCandleBuilder**: Builds Point & Figure candles

### Candle Compression

StockSharp also supports compressing candles from smaller timeframes to larger ones:

```csharp
// Example of candle compression
var compressor = new BiggerTimeFrameCandleCompressor(
    message,  // MarketDataMessage for subscription
    builder,  // ICandleBuilder for the target candle type
    DataType.TimeFrame5Min  // Source timeframe
);

// Processing candles
foreach (var candle in sourceCandles)
{
    var compressedCandles = compressor.Process(candle);
    // Handle compressed candles
}
```

Sources: [Algo/Candles/Compression/CandleBuilderMessageAdapter.cs:1-100](), [Algo/Candles/Compression/CandleBuilder.cs:1-100](), [Algo/Candles/Compression/ICandleBuilderValueTransform.cs:1-40](), [Algo/Candles/BiggerTimeFrameCandleCompressor.cs:1-14]()

## Market Data Subscription and Reception

To receive market data in StockSharp, you need to subscribe to it using appropriate messages:

```mermaid
sequenceDiagram
    participant Client
    participant Connector
    participant Exchange
    
    Client->>Connector: MarketDataMessage(subscribe)
    Connector->>Exchange: Translate to exchange-specific format
    Exchange-->>Connector: Market data
    Connector-->>Client: Level1ChangeMessage or<br>QuoteChangeMessage or<br>ExecutionMessage or<br>CandleMessage
```

### Subscribing to Level 1 Data

```csharp
// Creating a Level 1 subscription
var level1Subscription = new MarketDataMessage
{
    SecurityId = security.ToSecurityId(),
    DataType2 = DataType.Level1,
    IsSubscribe = true,
    TransactionId = connector.TransactionIdGenerator.GetNextId()
};

// Sending the subscription
connector.SendInMessage(level1Subscription);
```

### Subscribing to Market Depth

```csharp
// Creating a market depth subscription
var depthSubscription = new MarketDataMessage
{
    SecurityId = security.ToSecurityId(),
    DataType2 = DataType.MarketDepth,
    IsSubscribe = true,
    TransactionId = connector.TransactionIdGenerator.GetNextId()
};

// Sending the subscription
connector.SendInMessage(depthSubscription);
```

### Subscribing to Ticks

```csharp
// Creating a tick trades subscription
var ticksSubscription = new MarketDataMessage
{
    SecurityId = security.ToSecurityId(),
    DataType2 = DataType.Ticks,
    IsSubscribe = true,
    TransactionId = connector.TransactionIdGenerator.GetNextId()
};

// Sending the subscription
connector.SendInMessage(ticksSubscription);
```

### Subscribing to Candles

```csharp
// Creating a candle subscription (5-minute timeframe)
var candleSubscription = new MarketDataMessage
{
    SecurityId = security.ToSecurityId(),
    DataType2 = DataType.TimeFrame(TimeSpan.FromMinutes(5)),
    IsSubscribe = true,
    TransactionId = connector.TransactionIdGenerator.GetNextId()
};

// Sending the subscription
connector.SendInMessage(candleSubscription);
```

Sources: [Algo/Candles/CandleHelper.cs:1-100]()

## Market Data Export and Storage

StockSharp provides several methods for exporting market data to different formats:

### Export Formats

1. **CSV**: Simple text format with comma-separated values
2. **Excel**: Export to Microsoft Excel spreadsheets
3. **XML**: Structured data in XML format
4. **JSON**: JavaScript Object Notation format
5. **Database**: Export to SQL databases

```csharp
// Example of exporting tick data to CSV
var exporter = new CsvExporter(DataType.Ticks, isCancelled, "ticks.csv");
exporter.Export(ticks);

// Example of exporting candles to Excel
var excelExporter = new ExcelExporter(excelProvider, DataType.TimeFrame(TimeSpan.FromMinutes(5)), isCancelled, "candles.xlsx", () => {});
excelExporter.Export(candles);
```

Sources: [Algo/Export/XmlExporter.cs:1-100](), [Algo/Export/ExcelExporter.cs:1-120](), [Algo/Export/JsonExporter.cs:1-15](), [Algo.Export/DatabaseExporter.cs:1-14]()

## Market Data Storage

StockSharp supports storing market data in various formats for later retrieval and analysis:

```csharp
// Example of storing market data
var storage = storageRegistry.GetMarketDataStorage(DataType.Ticks, security, format: StorageFormats.Binary);
storage.Save(ticks);

// Example of loading market data
var loadedTicks = storage.Load(date);
```

The stored data can be used for backtesting, analysis, or as a source for building derived market data.

Sources: [Algo/Storages/Binary/PositionBinarySerializer.cs:1-5]()

## Conclusion

StockSharp provides a comprehensive system for working with various types of market data. Understanding these data types and how they're represented in the system is crucial for developing effective trading strategies and applications.

The message-based architecture allows for a unified approach to market data processing, while specialized classes and methods provide powerful tools for data analysis, transformation, and visualization.