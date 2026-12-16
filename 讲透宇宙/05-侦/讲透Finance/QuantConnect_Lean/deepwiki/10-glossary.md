<!-- source: DeepWiki mcp.deepwiki.com · repo QuantConnect/Lean · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Algorithm/QCAlgorithm.Universe.cs](Algorithm/QCAlgorithm.Universe.cs)
- [Algorithm/QCAlgorithm.cs](Algorithm/QCAlgorithm.cs)
- [AlgorithmFactory/Loader.cs](AlgorithmFactory/Loader.cs)
- [AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs](AlgorithmFactory/Python/Wrappers/AlgorithmPythonWrapper.cs)
- [Common/AlgorithmConfiguration.cs](Common/AlgorithmConfiguration.cs)
- [Common/Data/DynamicData.cs](Common/Data/DynamicData.cs)
- [Common/Data/Market/DataDictionary.cs](Common/Data/Market/DataDictionary.cs)
- [Common/Data/Slice.cs](Common/Data/Slice.cs)
- [Common/Data/UniverseSelection/FuncUniverse.cs](Common/Data/UniverseSelection/FuncUniverse.cs)
- [Common/Data/UniverseSelection/FuturesChainUniverse.cs](Common/Data/UniverseSelection/FuturesChainUniverse.cs)
- [Common/Data/UniverseSelection/OptionChainUniverse.cs](Common/Data/UniverseSelection/OptionChainUniverse.cs)
- [Common/Data/UniverseSelection/Universe.cs](Common/Data/UniverseSelection/Universe.cs)
- [Common/Data/UniverseSelection/UserDefinedUniverse.cs](Common/Data/UniverseSelection/UserDefinedUniverse.cs)
- [Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs](Common/Exceptions/AttributeErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs](Common/Exceptions/DllNotFoundPythonExceptionInterpreter.cs)
- [Common/Exceptions/IExceptionInterpreter.cs](Common/Exceptions/IExceptionInterpreter.cs)
- [Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs](Common/Exceptions/InvalidTokenPythonExceptionInterpreter.cs)
- [Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs](Common/Exceptions/KeyErrorPythonExceptionInterpreter.cs)
- [Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs](Common/Exceptions/NoMethodMatchPythonExceptionInterpreter.cs)
- [Common/Exceptions/ScheduledEventExceptionInterpreter.cs](Common/Exceptions/ScheduledEventExceptionInterpreter.cs)
- [Common/Exceptions/StackExceptionInterpreter.cs](Common/Exceptions/StackExceptionInterpreter.cs)
- [Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs](Common/Exceptions/UnsupportedOperandPythonExceptionInterpreter.cs)
- [Common/Exchange.cs](Common/Exchange.cs)
- [Common/ExtendedDictionary.cs](Common/ExtendedDictionary.cs)
- [Common/Global.cs](Common/Global.cs)
- [Common/Interfaces/IAlgorithm.cs](Common/Interfaces/IAlgorithm.cs)
- [Common/Interfaces/IExtendedDictionary.cs](Common/Interfaces/IExtendedDictionary.cs)
- [Common/Messages/Messages.Exceptions.cs](Common/Messages/Messages.Exceptions.cs)
- [Common/Messages/Messages.QuantConnect.cs](Common/Messages/Messages.QuantConnect.cs)
- [Common/Messages/Messages.Securities.cs](Common/Messages/Messages.Securities.cs)
- [Common/Packets/BacktestNodePacket.cs](Common/Packets/BacktestNodePacket.cs)
- [Common/Python/PythonData.cs](Common/Python/PythonData.cs)
- [Common/Util/CashAmountUtil.cs](Common/Util/CashAmountUtil.cs)
- [Engine/AlgorithmManager.cs](Engine/AlgorithmManager.cs)
- [Engine/DataFeeds/FileSystemDataFeed.cs](Engine/DataFeeds/FileSystemDataFeed.cs)
- [Engine/DataFeeds/IDataFeed.cs](Engine/DataFeeds/IDataFeed.cs)
- [Engine/DataFeeds/LiveTradingDataFeed.cs](Engine/DataFeeds/LiveTradingDataFeed.cs)
- [Engine/DataFeeds/SubscriptionDataReader.cs](Engine/DataFeeds/SubscriptionDataReader.cs)
- [Engine/DataFeeds/UniverseSelection.cs](Engine/DataFeeds/UniverseSelection.cs)
- [Engine/Engine.cs](Engine/Engine.cs)
- [Engine/HistoricalData/BrokerageHistoryProvider.cs](Engine/HistoricalData/BrokerageHistoryProvider.cs)
- [Engine/HistoricalData/SineHistoryProvider.cs](Engine/HistoricalData/SineHistoryProvider.cs)
- [Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs](Engine/HistoricalData/SubscriptionDataReaderHistoryProvider.cs)
- [Engine/HistoricalData/SynchronizingHistoryProvider.cs](Engine/HistoricalData/SynchronizingHistoryProvider.cs)
- [Engine/Results/BacktestingResultHandler.cs](Engine/Results/BacktestingResultHandler.cs)
- [Engine/Results/BaseResultsHandler.cs](Engine/Results/BaseResultsHandler.cs)
- [Engine/Results/IResultHandler.cs](Engine/Results/IResultHandler.cs)
- [Engine/Results/LiveTradingResultHandler.cs](Engine/Results/LiveTradingResultHandler.cs)
- [Engine/Setup/BacktestingSetupHandler.cs](Engine/Setup/BacktestingSetupHandler.cs)
- [Engine/Setup/BaseSetupHandler.cs](Engine/Setup/BaseSetupHandler.cs)
- [Engine/Setup/BrokerageSetupHandler.cs](Engine/Setup/BrokerageSetupHandler.cs)
- [Engine/Setup/ConsoleSetupHandler.cs](Engine/Setup/ConsoleSetupHandler.cs)
- [Engine/Setup/ISetupHandler.cs](Engine/Setup/ISetupHandler.cs)
- [Tests/Common/AlgorithmConfigurationTests.cs](Tests/Common/AlgorithmConfigurationTests.cs)
- [Tests/Common/Data/DynamicDataTests.cs](Tests/Common/Data/DynamicDataTests.cs)
- [Tests/Common/Data/SliceTests.cs](Tests/Common/Data/SliceTests.cs)
- [Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/AttributeErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/FakeExceptionInterpreter.cs](Tests/Common/Exceptions/FakeExceptionInterpreter.cs)
- [Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/InvalidTokenPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/KeyErrorPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/NoMethodMatchPythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/PythonExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/StackExceptionInterpreterTests.cs](Tests/Common/Exceptions/StackExceptionInterpreterTests.cs)
- [Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs](Tests/Common/Exceptions/UnsupportedOperandPythonExceptionInterpreterTests.cs)
- [Tests/Common/ExchangeTest.cs](Tests/Common/ExchangeTest.cs)
- [Tests/Common/ExtendedDictionaryTests.cs](Tests/Common/ExtendedDictionaryTests.cs)
- [Tests/Engine/AlgorithmManagerTests.cs](Tests/Engine/AlgorithmManagerTests.cs)
- [Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs](Tests/Engine/DataFeeds/LiveTradingDataFeedTests.cs)
- [Tests/Engine/Results/BaseResultsHandlerTests.cs](Tests/Engine/Results/BaseResultsHandlerTests.cs)
- [Tests/Engine/Results/LiveTradingResultHandlerTests.cs](Tests/Engine/Results/LiveTradingResultHandlerTests.cs)
- [Tests/Engine/Setup/BrokerageSetupHandlerTests.cs](Tests/Engine/Setup/BrokerageSetupHandlerTests.cs)
- [Tests/Engine/TestResultHandler.cs](Tests/Engine/TestResultHandler.cs)
- [Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py](Tests/RegressionAlgorithms/Test_PythonExceptionInterpreter.py)

</details>



This page provides definitions and technical context for codebase-specific terminology, jargon, abbreviations, and domain concepts used within the LEAN Algorithmic Trading Engine. It serves as a reference for onboarding engineers to understand how natural language trading concepts map to specific code entities.

## Purpose and Scope

The scope of this document covers critical core classes, data structures, execution components, infrastructure elements, and domain concepts. Every onboarding engineer should familiarize themselves with these terms to navigate the repository effectively.

---

## Core Engine Terminology

### QCAlgorithm
The primary user-facing base class for all trading algorithms. It exposes methods for subscribing to data, placing orders, managing indicators, scheduling events, and handling lifecycle hooks like `Initialize()` and `OnData()`.
*   **Definition**: `QCAlgorithm` base class [Algorithm/QCAlgorithm.cs:64-70]()
*   **Lifecycle Methods**: `Initialize()`, `OnData()`, `OnEndOfAlgorithm()`

### Algorithm Manager
The central execution loop that synchronizes data and invokes the algorithm's event handlers. It manages the state of the algorithm (e.g., `Running`, `Deleted`, `RuntimeError`) and ensures the algorithm does not exceed time limits per time-step.
*   **Implementation**: `AlgorithmManager.Run(...)` [Engine/AlgorithmManager.cs:120-121]()
*   **Key Function**: Processes time steps and invokes security updates, margin calls, and data updates [Engine/AlgorithmManager.cs:121-125]()

### Result Handler
A system component responsible for processing messages from the algorithm (logs, debugs, errors) and calculating performance statistics. It has different implementations for backtesting and live trading.
*   **Backtesting**: `BacktestingResultHandler` [Engine/Results/BacktestingResultHandler.cs:40]()
*   **Live**: `LiveTradingResultHandler` [Engine/Results/LiveTradingResultHandler.cs:45]()
*   **Interface**: `IResultHandler` [Engine/Results/IResultHandler.cs:1]()

### Setup Handler
Handles the initialization of the algorithm environment, including loading the algorithm assembly, setting up the brokerage connection, and establishing initial cash and holdings.
*   **Implementations**: `BrokerageSetupHandler` [Engine/Setup/BrokerageSetupHandler.cs:41](), `BacktestingSetupHandler` [Engine/Setup/BacktestingSetupHandler.cs:1]()

### Composer
LEAN's internal dependency injection and plugin composition engine. It scans loaded assemblies for component implementations (such as brokerages, data providers, factor file providers, and map file providers) using MEF (Managed Extensibility Framework) concepts.
*   **Code Pointer**: `Composer.Instance` used in setup handlers [Engine/Setup/BrokerageSetupHandler.cs:131]()

### Isolator
A security isolation and resource-limiting sandbox mechanism used to execute user algorithms safely, enforcing CPU, memory, and timeout constraints.
*   **Code Pointer**: Used via algorithm loaders [Engine/Setup/BrokerageSetupHandler.cs:107]()

---

## Data System Terminology

### Slice
A data container passed to the algorithm's `OnData` method. It contains all the data (`Tick`, `TradeBar`, `QuoteBar`, etc.) for a specific moment in time across all subscribed symbols.
*   **Code Pointer**: `Slice` class definition [Common/Data/Slice.cs:1]()

### TimeSlice
An internal engine-level structure representing a synchronized packet of data, universe changes, split events, dividend events, and transaction updates for a specific time step.
*   **Code Pointer**: Processed within `AlgorithmManager` [Engine/AlgorithmManager.cs:121-125]()

### BaseData
The foundational abstract base class for all data types in LEAN (e.g., `TradeBar`, `QuoteBar`, `Tick`, fundamental data, and custom data).
*   **Code Pointer**: `BaseData` class hierarchy

### Fill-Forward
A mechanism that repeats the last known data point when no new data arrives during a time step, ensuring continuous indicator calculations and backtest continuity.
*   **Code Pointer**: Configured via `SubscriptionDataConfig` [FileSystemDataFeed.cs:95-96]()

### Universe Selection
The process of dynamically adding or removing securities from the algorithm based on specific criteria (e.g., Coarse fundamental filters, Fine fundamental data, or custom criteria).
*   **Implementation**: `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:34]()
*   **Code Pointer**: Managed via `QCAlgorithm.UniverseSettings` [Algorithm/QCAlgorithm.cs:49-50]()

### Symbol / SecurityIdentifier
`Symbol` represents a unique tradable asset identifier containing a unique `SecurityIdentifier` which encodes asset type, market, value, and alias details.
*   **Code Pointer**: `Symbol` class definitions

---

## Trading and Portfolio Terminology

### Buying Power / Margin
The monetary capacity available to open or maintain positions, governed by asset-class specific `IBuyingPowerModel` implementations (e.g., cash accounts vs. margin accounts).
*   **Code Pointer**: `IBuyingPowerModel` implementations in `QuantConnect.Securities`

### Object Store
A persistent key-value store available to algorithms for saving parameters, machine learning weights, or state across deployments (local disk or cloud storage).
*   **Code Pointer**: Initialized in `Engine.Run()` [Engine/Engine.cs:137]()

### QuantBook
A specialized research-oriented data access library mirroring `QCAlgorithm` functionality for use inside Jupyter notebooks and research environments.
*   **Code Pointer**: QuantBook API components

---

## Mapping Natural Language to Code Entities

The following diagrams bridge the gap between common trading terminology and the specific classes or files in the LEAN codebase.

### Diagram 1: Data Flow and Synchronization
This diagram shows how raw data is transformed into the `Slice` object used by the algorithm.

```mermaid
graph TD
    subgraph "Data Sources"
        A["DataQueueHandler (Live)"] -- "Raw Data" --> B["IDataFeed"]
        C["SubscriptionDataReader (Backtest)"] -- "Raw Data" --> B
    end

    subgraph "Synchronization Logic"
        B -- "SubscriptionDataConfig" --> D["SubscriptionSynchronizer"]
        D -- "Produces" --> E["TimeSlice"]
    end

    subgraph "Algorithm Execution"
        E -- "Passes to" --> F["AlgorithmManager.Run"]
        F -- "Invokes" --> G["QCAlgorithm.OnData(Slice)"]
    end

    style G stroke-width:4px
```
**Sources**: [Engine/AlgorithmManager.cs:121-125](), [Engine/DataFeeds/LiveTradingDataFeed.cs:117-135](), [Engine/DataFeeds/FileSystemDataFeed.cs:40-56]()

### Diagram 2: Execution and Result Pipeline
This diagram maps system orchestration from startup to results reporting.

```mermaid
graph LR
    subgraph "Engine Initialization"
        A["Engine.Run"] --> B["BrokerageSetupHandler"]
        B --> C["Composer (DI)"]
    end

    subgraph "Loop Execution"
        C --> D["AlgorithmManager.Run"]
        D --> E["BacktestingResultHandler / LiveTradingResultHandler"]
    end

    subgraph "Outputs"
        E --> F["MessagingHandler"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
```
**Sourcess**: [Engine/Engine.cs:87-147](), [Engine/Setup/BrokerageSetupHandler.cs:41-141](), [Engine/AlgorithmManager.cs:121-125]()

---

## Abbreviations and Jargon

| Term | Full Name / Definition | Code Reference |
| :--- | :--- | :--- |
| **BTH** | **Brokerage Transaction Handler**: Manages order routing and fills. | `BrokerageTransactionHandler` [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:1]() |
| **MHDB** | **Market Hours Database**: Source of truth for exchange schedules. | `MarketHoursDatabase` [Algorithm/QCAlgorithm.cs:138]() |
| **SPDB** | **Symbol Properties Database**: Metadata for trading symbols. | `SymbolPropertiesDatabase` [Algorithm/QCAlgorithm.cs:143]() |
| **Coarse** | **Coarse Universe Selection**: Initial filtering of thousands of symbols by price/volume. | `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:34]() |
| **Fine** | **Fine Universe Selection**: Secondary filtering based on fundamental company data. | `UniverseSelection` [Engine/DataFeeds/UniverseSelection.cs:130-132]() |
| **FFed** | **Fill-Forward**: Repeating the previous bar if no update occurs. | `FileSystemDataFeed` [Engine/DataFeeds/FileSystemDataFeed.cs:95-96]() |

**Sources**: [Engine/TransactionHandlers/BrokerageTransactionHandler.cs:1](), [Algorithm/QCAlgorithm.cs:138-143](), [Engine/DataFeeds/UniverseSelection.cs:34](), [Engine/DataFeeds/FileSystemDataFeed.cs:95-96]()