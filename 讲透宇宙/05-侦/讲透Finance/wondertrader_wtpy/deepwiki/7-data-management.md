<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 7 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/WtDtServo.py](wtpy/WtDtServo.py)
- [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py)
- [wtpy/wrapper/WtDtServoApi.py](wtpy/wrapper/WtDtServoApi.py)
- [wtpy/wrapper/linux/libWtDataStorage.so](wtpy/wrapper/linux/libWtDataStorage.so)
- [wtpy/wrapper/x64/WtDataStorage.dll](wtpy/wrapper/x64/WtDataStorage.dll)
- [wtpy/wrapper/x86/WtDataStorage.dll](wtpy/wrapper/x86/WtDataStorage.dll)

</details>



The wtpy framework provides a robust data management system for storing, retrieving, and manipulating financial market data. This page documents the core components and functionality of the data management subsystem, which handles historical data, tick data, and other market information used by trading strategies.

For information about using this data in strategies, see [Strategy Development](#4).

## 1. Data Management Architecture

The data management system in wtpy consists of several key components that work together to provide efficient data storage and retrieval capabilities:

```mermaid
graph TD
    subgraph "Data Storage & Access Layer"
        WtDataStorage["WtDataStorage (C++ Libraries)"]
        WtDtHelper["WtDtHelper Class<br/>Data Conversion & Manipulation"]
        WtDtServo["WtDtServo Class<br/>High-level Data Access Service"]
    end
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        ExternalFeeds["External Data Feeds"]
    end
    
    subgraph "Data Consumers"
        Engine["Trading/Backtesting Engines"]
        Strategies["Trading Strategies"]
        Analysis["Analysis Tools"]
    end
    
    CSV --> WtDtHelper
    ExternalFeeds --> WtDtHelper
    WtDtHelper --> WtDataStorage
    WtDataStorage --> WtDtServo
    WtDtServo --> Engine
    WtDtServo --> Strategies
    WtDtServo --> Analysis
    
    WtDtHelper --> WtDtServo
```

Sources: [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py), [wtpy/WtDtServo.py](wtpy/WtDtServo.py)

### Key Components

1. **WtDataStorage** - C++ libraries that manage the physical storage of market data in binary formats
2. **WtDtHelper** - Python wrapper for data manipulation utilities that provides conversion between different data formats
3. **WtDtServo** - High-level data access service that provides a simplified interface for accessing stored data

## 2. Data Storage Formats

wtpy supports several data formats for efficient storage and retrieval of market data:

```mermaid
graph LR
    subgraph "External Formats"
        CSV["CSV Files<br/>(Human-readable)"]
    end
    
    subgraph "Internal Formats"
        DSB["DSB Format<br/>(Binary Storage)"]
        DMB["DMB Format<br/>(Binary Storage)"]
    end
    
    subgraph "Data Types"
        Bars["K-line Bars<br/>(OHLCV Data)"]
        Ticks["Tick Data<br/>(Price & Volume)"]
        OrderDetails["Order Details"]
        OrderQueues["Order Queues"]
        Transactions["Transactions"]
    end
    
    CSV <--> WtDtHelper["WtDtHelper<br/>(Format Conversion)"]
    WtDtHelper <--> DSB
    WtDtHelper <--> DMB
    
    DSB --- Bars
    DSB --- Ticks
    DSB --- OrderDetails
    DSB --- OrderQueues
    DSB --- Transactions
    
    DMB --- Bars
    DMB --- Ticks
```

Sources: [wtpy/wrapper/WtDtHelper.py:43-249](wtpy/wrapper/WtDtHelper.py:43-249)

### 2.1 Binary Storage Formats

wtpy uses two main binary formats for efficient data storage:

- **DSB (Data Storage Binary)** - Primary binary format for all data types
- **DMB (Data Memory Binary)** - Alternative binary format used for certain operations

These binary formats provide compact storage and fast retrieval compared to text-based formats like CSV.

### 2.2 Supported Data Types

The data management system handles several types of market data:

| Data Type | Description | Primary Usage |
|-----------|-------------|---------------|
| K-line Bars | OHLCV (Open, High, Low, Close, Volume) data at various timeframes | Technical analysis, strategy signals |
| Tick Data | Individual price ticks with price and volume information | Real-time trading, detailed market analysis |
| Order Details | Detailed information about orders | Market microstructure analysis |
| Order Queues | Information about order queues | Order flow analysis |
| Transactions | Records of completed transactions | Trade analysis |

## 3. WtDtHelper - Data Processing Utilities

The `WtDtHelper` class provides utilities for converting, reading, and writing market data in different formats:

```mermaid
classDiagram
    class WtDtHelper {
        +dump_bars(binFolder, csvFolder, strFilter)
        +dump_ticks(binFolder, csvFolder, strFilter)
        +trans_csv_bars(csvFolder, binFolder, period)
        +store_bars(barFile, firstBar, count, period)
        +store_ticks(tickFile, firstTick, count)
        +store_order_details(targetFile, firstItem, count)
        +store_order_queues(targetFile, firstItem, count)
        +store_transactions(targetFile, firstItem, count)
        +read_dsb_bars(barFile) WtNpKline
        +read_dmb_bars(barFile) WtNpKline
        +read_dsb_ticks(tickFile) WtNpTicks
        +read_dmb_ticks(tickFile) WtNpTicks
        +read_dsb_order_details(dataFile) WtNpOrdDetails
        +read_dsb_order_queues(dataFile) WtNpOrdQueues
        +read_dsb_transactions(dataFile) WtNpTransactions
        +resample_bars(barFile, period, times, fromTime, endTime, sessInfo)
    }
```

Sources: [wtpy/wrapper/WtDtHelper.py:18-270](wtpy/wrapper/WtDtHelper.py:18-270)

### 3.1 Data Conversion Functions

`WtDtHelper` provides functions for converting between CSV and binary formats:

- **dump_bars/dump_ticks** - Convert binary (DSB) data to CSV format
- **trans_csv_bars** - Convert CSV bars to DSB format
- **store_bars/store_ticks** - Store data directly in DSB format

### 3.2 Data Reading Functions

Functions to read data from binary storage:

- **read_dsb_bars/read_dmb_bars** - Read K-line bars from binary files
- **read_dsb_ticks/read_dmb_ticks** - Read tick data from binary files
- **read_dsb_order_details/read_dsb_order_queues/read_dsb_transactions** - Read specialized market data

### 3.3 Data Manipulation

Advanced data processing capabilities:

- **resample_bars** - Create new timeframes from existing K-line data (e.g., convert 1-minute bars to 5-minute bars)

## 4. WtDtServo - Data Access Service

`WtDtServo` provides a high-level service for accessing market data stored in the system:

```mermaid
classDiagram
    class WtDtServo {
        -__config__ dict
        -__cfg_commited__ bool
        -local_api WtDtServoApi
        -logCfg str
        +setBasefiles(folder, commfile, contractfile, sessionfile, holidayfile)
        +setStorage(path)
        +commitConfig()
        +get_bars(code, period, fromTime, endTime, session) WtNpKline
        +get_ticks(code, fromTime, endTime, count) WtNpTicks
        +get_contracts()
    }
```

Sources: [wtpy/WtDtServo.py:7-97](wtpy/WtDtServo.py:7-97)

### 4.1 Configuration

Before using `WtDtServo`, it must be configured with information about:

- **Base files** - Reference data about commodities, contracts, trading sessions, and holidays
- **Storage path** - Location where market data is stored

```python
from wtpy import WtDtServo

# Get the singleton instance
dtServo = WtDtServo()

# Set up base files
dtServo.setBasefiles(
    folder="./common/",
    commfile="commodities.json",
    contractfile="contracts.json",
    sessionfile="sessions.json",
    holidayfile="holidays.json"
)

# Set storage path
dtServo.setStorage("./storage/")

# Commit configuration
dtServo.commitConfig()
```

### 4.2 Data Retrieval

After configuration, `WtDtServo` provides methods to retrieve market data:

- **get_bars** - Retrieve historical K-line data for a given instrument and timeframe
- **get_ticks** - Retrieve historical tick data for a given instrument
- **get_contracts** - Get information about available contracts

## 5. Data Flow in wtpy

The following diagram illustrates how data flows through the wtpy system:

```mermaid
sequenceDiagram
    participant External as "External Data Source"
    participant Helper as "WtDtHelper"
    participant Storage as "WtDataStorage"
    participant Servo as "WtDtServo"
    participant Strategy as "Trading Strategy"
    
    External->>Helper: Raw market data
    Helper->>Helper: Format conversion
    Helper->>Storage: Store in binary format
    Strategy->>Servo: Request historical data
    Servo->>Storage: Retrieve data
    Storage->>Servo: Return binary data
    Servo->>Strategy: Return structured data (WtNpKline/WtNpTicks)
    
    note over Strategy: Process data for<br/>trading decisions
```

Sources: [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py), [wtpy/WtDtServo.py](wtpy/WtDtServo.py)

## 6. Data Structures

wtpy uses specialized NumPy-based data structures to efficiently handle market data:

| Class | Description | Used For |
|-------|-------------|----------|
| `WtNpKline` | Contains OHLCV data in an optimized NumPy array | K-line bar data |
| `WtNpTicks` | Contains tick data in an optimized NumPy array | Tick data |
| `WtNpOrdDetails` | Contains order details | Order details data |
| `WtNpOrdQueues` | Contains order queue information | Order queue data |
| `WtNpTransactions` | Contains transaction records | Transaction data |

These structures provide both efficient storage and convenient access to data through NumPy's powerful array manipulation capabilities.

## 7. Common Use Cases

### 7.1 Converting Historical Data

To convert historical CSV data to wtpy's binary format:

```python
from wtpy.wrapper import WtDtHelper

# Create helper instance
helper = WtDtHelper()

# Convert CSV bars to binary format
helper.trans_csv_bars(
    csvFolder="./csv_data/",
    binFolder="./storage/",
    period="m1"  # m1 = 1-minute bars, can also be m5, d (daily), etc.
)
```

### 7.2 Retrieving Data for Backtesting

To retrieve historical bar data for backtesting or analysis:

```python
from wtpy import WtDtServo

# Get the singleton instance
dtServo = WtDtServo()

# Configure (as shown in earlier example)
# ...

# Get 1-minute bars for a specific period
bars = dtServo.get_bars(
    code="SHFE.au.2106",  # Contract code
    period="m1",         # 1-minute bars
    fromTime=202101010900,  # Format: YYYYMMDDHHMM
    endTime=202101011500,
    session="TRADING"    # Session type
)

# Access the data as a numpy array
numpy_data = bars.ndarray
```

## Summary

The data management system in wtpy provides a comprehensive solution for handling market data needed for trading strategies. It uses efficient binary storage formats, provides utilities for data conversion and manipulation, and offers a high-level service for easy data access. The integration between the data management components and the trading engine enables seamless use of historical and real-time data in trading strategies.

---

