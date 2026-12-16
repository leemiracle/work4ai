<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 7 Data Ingestion · fetched 2026-11-12 -->

# Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CTPLoader/CTPLoader.cpp](src/CTPLoader/CTPLoader.cpp)
- [src/CTPLoader/TraderSpi.cpp](src/CTPLoader/TraderSpi.cpp)
- [src/CTPOptLoader/CTPOptLoader.cpp](src/CTPOptLoader/CTPOptLoader.cpp)
- [src/CTPOptLoader/TraderSpi.cpp](src/CTPOptLoader/TraderSpi.cpp)
- [src/Includes/IDataWriter.h](src/Includes/IDataWriter.h)
- [src/Includes/IParserApi.h](src/Includes/IParserApi.h)
- [src/LoaderRunner/CMakeLists.txt](src/LoaderRunner/CMakeLists.txt)
- [src/LoaderRunner/LoaderRunner.cpp](src/LoaderRunner/LoaderRunner.cpp)
- [src/LoaderRunner/LoaderRunner.vcxproj](src/LoaderRunner/LoaderRunner.vcxproj)
- [src/LoaderRunner/LoaderRunner.vcxproj.filters](src/LoaderRunner/LoaderRunner.vcxproj.filters)
- [src/QuoteFactory/main.cpp](src/QuoteFactory/main.cpp)
- [src/Share/cppcli.hpp](src/Share/cppcli.hpp)
- [src/WTSUtils/SignalHook.hpp](src/WTSUtils/SignalHook.hpp)
- [src/WTSUtils/StackTracer/StackTracer.h](src/WTSUtils/StackTracer/StackTracer.h)
- [src/WtBtRunner/WtBtRunner.cpp](src/WtBtRunner/WtBtRunner.cpp)
- [src/WtDtPorter/PorterDefs.h](src/WtDtPorter/PorterDefs.h)
- [src/WtDtPorter/WtDtPorter.cpp](src/WtDtPorter/WtDtPorter.cpp)
- [src/WtDtPorter/WtDtPorter.h](src/WtDtPorter/WtDtPorter.h)
- [src/WtDtPorter/WtDtRunner.cpp](src/WtDtPorter/WtDtRunner.cpp)
- [src/WtDtPorter/WtDtRunner.h](src/WtDtPorter/WtDtRunner.h)
- [src/WtExecMon/WtExecRunner.cpp](src/WtExecMon/WtExecRunner.cpp)
- [src/WtRunner/WtRunner.cpp](src/WtRunner/WtRunner.cpp)

</details>



## Purpose and Scope

This document describes the data ingestion system of WonderTrader, which is responsible for collecting, processing, and distributing market data. It serves as the foundation for various trading strategies by providing reliable and timely market information. For information on how to use the collected data in strategies, see [Trading Engines](#2) and [Strategy Development](#3).

## Architecture Overview

The data ingestion system in WonderTrader follows a modular architecture with several key components working together to collect and process market data.

```mermaid
graph TB
    subgraph "Data Sources"
        DS["Market Data Sources"]
    end

    subgraph "Data Collection"
        QF["QuoteFactory"]
        PA["ParserAdapter"]
        IF["IndexFactory"]
    end

    subgraph "Data Management"
        DM["DataManager"]
        BD["WTSBaseDataMgr"]
        HM["WTSHotMgr"]
        SM["StateMonitor"]
    end

    subgraph "Data Broadcasting"
        UC["UDPCaster"]
        SC["ShmCaster"]
    end

    DS --> PA
    PA --> DM
    DM --> UC
    DM --> SC
    BD --> PA
    BD --> DM
    HM --> PA
    SM --> DM
    IF --> DM
    QF -->|"coordinates"| PA
    QF -->|"coordinates"| DM
    QF -->|"coordinates"| SM
    QF -->|"coordinates"| IF
```

Sources: [src/QuoteFactory/main.cpp:21-29](), [src/WtDtPorter/WtDtRunner.h:81-90]()

## Core Components

### QuoteFactory

QuoteFactory is the main application that orchestrates the data ingestion process. It initializes all necessary components, loads configuration data, and manages the market data flow.

Key responsibilities:
- Initialize all data ingestion components
- Load market data configurations (sessions, commodities, contracts, holidays)
- Start parser adapters to collect market data
- Manage market state monitoring

```mermaid
flowchart TB
    config["Configuration Files\n(dtcfg.yaml)"]
    qf["QuoteFactory::initialize()"]
    bffiles["Base Files\n(Sessions, Commodities,\nContracts, Holidays)"]
    pa["ParserAdapterMgr"]
    sm["StateMonitor"]
    dm["DataManager"]
    
    config -->|"Load"| qf
    bffiles -->|"Load"| qf
    qf -->|"Initialize"| pa
    qf -->|"Initialize"| sm
    qf -->|"Initialize"| dm
    qf -->|"Run"| pa
    qf -->|"Run"| sm
```

Sources: [src/QuoteFactory/main.cpp:64-258](), [src/QuoteFactory/main.cpp:96-258]()

### Parser Adapters

Parser adapters connect to market data sources, subscribe to market data feeds, and forward the processed data to the DataManager. WonderTrader supports multiple parsers through a plugin architecture.

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant PAM as "ParserAdapterMgr"
    participant PA as "ParserAdapter"
    participant IPA as "IParserApi"
    participant DM as "DataManager"
    
    Config->>PAM: initParsers()
    PAM->>PA: new ParserAdapter()
    PAM->>PA: addAdapter()
    PA->>IPA: init()
    IPA->>PA: handleQuote()
    PA->>DM: handle_push_quote()
```

Sources: [src/QuoteFactory/main.cpp:70-94](), [src/WtDtPorter/WtDtRunner.cpp:257-282]()

### Data Manager

The DataManager receives data from parser adapters, organizes it, processes it according to market state, and makes it available to other system components. It also handles data persistence through data writers.

```mermaid
graph TB
    PA["ParserAdapter"]
    DM["DataManager"]
    SM["StateMonitor"]
    DW["IDataWriter"]
    BC["Casters\n(UDP/Shm)"]
    
    PA -->|"handle_push_quote()"| DM
    SM -->|"updateState()"| DM
    DM -->|"writeTick()"| DW
    DM -->|"broadcast()"| BC
```

Sources: [src/WtDtPorter/WtDtRunner.cpp:252-254](), [src/WtDtPorter/WtDtRunner.h:88]()

### State Monitor

The StateMonitor tracks the state of different markets, including trading hours, holidays, and other time-based states. This information is used by the DataManager to process market data appropriately.

```mermaid
graph TB
    SM["StateMonitor"]
    BDM["WTSBaseDataMgr"]
    DM["DataManager"]
    
    BDM -->|"session info"| SM
    SM -->|"updateState()"| DM
    SM -->|"isInTrading()"| DM
```

Sources: [src/QuoteFactory/main.cpp:193-192](), [src/WtDtPorter/WtDtRunner.cpp:189-195]()

## Data Flow

The following diagram illustrates the data flow through the ingestion system:

```mermaid
sequenceDiagram
    participant DS as "Market Data Sources"
    participant PA as "ParserAdapter"
    participant DM as "DataManager"
    participant DW as "IDataWriter"
    participant SM as "StateMonitor"
    participant UC as "UDPCaster"
    participant SC as "ShmCaster"
    participant Consumers as "Data Consumers"

    DS->>+PA: Raw Market Data
    PA->>-DM: handle_push_quote()
    SM->>DM: updateState()
    DM->>DW: writeTick()
    DM->>UC: broadcast()
    DM->>SC: broadcast()
    UC->>Consumers: Network Distribution
    SC->>Consumers: Shared Memory
```

Sources: [src/QuoteFactory/main.cpp:251-254](), [src/WtDtPorter/WtDtRunner.cpp:41-84]()

## Configuration Structure

The data ingestion system is configured through YAML configuration files, with the primary file being `dtcfg.yaml`.

### Main Configuration

```yaml
basefiles:
  session: ./config/sessions.json     # Trading session definitions
  commodity: ./config/commodities.json # Commodity specifications
  contract: ./config/contracts.json   # Contract details
  holiday: ./config/holidays.json     # Holiday calendar
  hot: ./config/hots.json            # Hot contract rules
  second: ./config/seconds.json      # Second contract rules
  rules:                            # Custom contract rules
    rule1: ./config/rule1.json

statemonitor: ./config/statemonitor.json  # Market state monitoring config
allday: false                           # Run in all-day mode (no state monitoring)

writer:                                # Data storage configuration
  path: ./storage/
  mode: 1                              # 0-Tick only, 1-Candle, 2-Both

shmcaster:                             # Shared memory broadcaster
  active: true
  module: WtShmServer
  
broadcaster:                           # UDP broadcaster
  active: true
  bport: 3997
  broadcast: 255.255.255.255
  
index: ./config/index.json             # Index calculation configuration
  
parsers: ./config/parsers.json         # Parser configuration
```

Sources: [src/QuoteFactory/main.cpp:96-249]()

### Parser Configuration

Parsers can be configured either in the main configuration file or in a separate file. Each parser has its own configuration section:

```yaml
parsers:
  - id: "ctp"            # Parser identifier
    active: true         # Whether this parser is active
    module: "ParserCTP"  # Parser module name
    front: "tcp://..." # Connection URL
    broker: "9999"       # Broker ID
    user: "user1"        # Username
    pass: "password1"    # Password
    # Additional parser-specific parameters
```

Sources: [src/QuoteFactory/main.cpp:218-246](), [src/WtDtPorter/WtDtRunner.cpp:216-247]()

## Running Modes

WonderTrader supports two main running modes for data ingestion:

### Standard Mode

In standard mode, the StateMonitor tracks market states and the system processes data according to trading sessions.

### All-day Mode

In all-day mode, the StateMonitor is disabled, and the system continuously processes data regardless of market hours. This is useful for markets that operate 24/7 like cryptocurrency exchanges.

```mermaid
graph TB
    QF["QuoteFactory::initialize()"]
    SM["StateMonitor"]
    DM["DataManager"]
    
    QF -->|"allday: false"| SM
    SM --> DM
    QF -->|"allday: true"| DM
```

Sources: [src/QuoteFactory/main.cpp:188-199](), [src/WtDtPorter/WtDtRunner.cpp:185-198]()

## Data Collection Process

The data ingestion process follows these steps:

1. **Initialization**: QuoteFactory loads configuration and initializes all components
2. **Base Data Loading**: Load sessions, commodities, contracts, holidays, hot rules
3. **Parser Setup**: Initialize and start parser adapters
4. **State Monitor**: Start market state monitoring (unless in all-day mode)
5. **Data Collection**: Parsers receive and process market data
6. **Data Processing**: Data Manager processes data according to market state
7. **Data Storage**: Data is persisted to storage
8. **Broadcasting**: Data is distributed to consumers via UDP and shared memory

Sources: [src/QuoteFactory/main.cpp:96-258]()

## Data Loading Tools

WonderTrader includes tools to fetch and load market data:

### CTPLoader / CTPOptLoader

These utilities connect to Chinese futures/options trading platforms and extract contract information.

Key features:
- Fetch contract information from CTP/CTP Option sources
- Generate standardized contract and commodity files
- Map between exchange-specific codes and WonderTrader standardized codes

```mermaid
graph TB
    LR["LoaderRunner"]
    CL["CTPLoader"]
    TS["TraderSpi"]
    CTP["CTP API"]
    JSON["JSON Files\n(commodities.json,\ncontracts.json)"]
    
    LR -->|"run()"| CL
    CL -->|"initialize"| TS
    TS -->|"connect"| CTP
    CTP -->|"contract data"| TS
    TS -->|"DumpToJson()"| JSON
```

Sources: [src/CTPLoader/CTPLoader.cpp:65-263](), [src/CTPLoader/TraderSpi.cpp:374-576](), [src/LoaderRunner/LoaderRunner.cpp:12-63]()

## Extending the System

### Custom Parsers

Custom parsers can be developed by implementing the `IParserApi` interface:

```cpp
class IParserApi {
public:
    virtual bool init(WTSVariant* config) = 0;
    virtual void release() = 0;
    virtual bool connect() = 0;
    virtual bool disconnect() = 0;
    virtual bool isConnected() = 0;
    virtual void subscribe(const CodeSet& setCodes) = 0;
    virtual void registerSpi(IParserSpi* spi) = 0;
};
```

The ParserAdapter class acts as a bridge between the IParserApi implementation and the DataManager:

```mermaid
graph TB
    IPA["IParserApi"]
    PA["ParserAdapter"]
    DM["DataManager"]
    
    IPA -->|"Implements"| PA
    PA -->|"handleQuote()"| DM
```

Sources: [src/Includes/IParserApi.h:83-135](), [src/WtDtPorter/WtDtRunner.cpp:257-282]()

### Custom Data Writers

Custom data persistence can be implemented through the `IDataWriter` interface:

```cpp
class IDataWriter {
public:
    virtual bool init(WTSVariant* params, IDataWriterSink* sink) = 0;
    virtual void release() = 0;
    virtual bool writeTick(WTSTickData* curTick, uint32_t procFlag) = 0;
    virtual WTSTickData* getCurTick(const char* code, const char* exchg = "") = 0;
    // Optional methods for additional data types
};
```

Sources: [src/Includes/IDataWriter.h:72-101]()

### Extended Dumpers

For specialized data storage needs, extended dumpers can be created:

```cpp
class IHisDataDumper {
public:
    virtual bool dumpHisBars(const char* stdCode, const char* period, WTSBarStruct* bars, uint32_t count) = 0;
    virtual bool dumpHisTicks(const char* stdCode, uint32_t uDate, WTSTickStruct* ticks, uint32_t count) = 0;
    // Optional methods for additional data types
};
```

Sources: [src/Includes/IDataWriter.h:56-65](), [src/WtDtPorter/WtDtPorter.cpp:115-128]()

## Example: Creating a Data Ingestion System

Below is a basic process to set up a data ingestion system:

1. Create base configuration files (sessions, commodities, contracts)
2. Configure the parsers for your data sources
3. Set up the state monitor configuration if using standard mode
4. Configure the data writer for your storage needs
5. Run QuoteFactory with your configuration

```mermaid
graph TD
    A["Prepare Base Files"]
    B["Configure Parsers"]
    C["Configure State Monitor"]
    D["Configure Data Writer"]
    E["Run QuoteFactory"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [src/QuoteFactory/main.cpp:261-327]()

## Integration with Other Components

The data ingestion system integrates with other WonderTrader components:

- **Trading Engines**: Consume data for strategy execution
- **Backtesting System**: Uses collected historical data
- **Data Access Services**: Provide interfaces for data retrieval

For details on these integrations, see [Trading Engines](#2) and [Data Management](#4).

Sources: [src/WtRunner/WtRunner.cpp:367-407](), [src/WtDtPorter/WtDtPorter.h:26-56]()

## Troubleshooting

The data ingestion system includes robust error handling and logging:

- Signal hooks for capturing and handling crashes
- Configurable logging levels (debug, info, warning, error)
- Structured exception handling

Common issues to check:
- Network connectivity to data sources
- Correct parser configuration
- Valid contract specifications
- Proper trading session definitions
- Sufficient disk space for data storage

Sources: [src/WTSUtils/SignalHook.hpp:1-158](), [src/QuoteFactory/main.cpp:295-307]()

---

