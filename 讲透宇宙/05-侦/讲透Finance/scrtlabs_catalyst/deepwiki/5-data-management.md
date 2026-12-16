<!-- source: DeepWiki mcp.deepwiki.com · repo scrtlabs/catalyst · page 5 Data Management · fetched 2026-11-12 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [catalyst/constants.py](catalyst/constants.py)
- [catalyst/marketplace/marketplace.py](catalyst/marketplace/marketplace.py)
- [catalyst/marketplace/marketplace_errors.py](catalyst/marketplace/marketplace_errors.py)
- [catalyst/marketplace/utils/__init__.py](catalyst/marketplace/utils/__init__.py)
- [catalyst/marketplace/utils/auth_utils.py](catalyst/marketplace/utils/auth_utils.py)
- [catalyst/marketplace/utils/bundle_utils.py](catalyst/marketplace/utils/bundle_utils.py)
- [catalyst/marketplace/utils/eth_utils.py](catalyst/marketplace/utils/eth_utils.py)
- [catalyst/marketplace/utils/path_utils.py](catalyst/marketplace/utils/path_utils.py)
- [tests/data/test_minute_bars.py](tests/data/test_minute_bars.py)
- [tests/data/test_resample.py](tests/data/test_resample.py)
- [tests/marketplace/__init__.py](tests/marketplace/__init__.py)
- [tests/marketplace/test_marketplace.py](tests/marketplace/test_marketplace.py)

</details>



This document covers the data management architecture in Catalyst, focusing on how market data and other financial datasets are stored, organized, accessed, and processed throughout the system. For information about the Data Access Layer specifically, see [Data Access Layer](#2.4).

## Overview

Catalyst's data management system is designed to efficiently store and retrieve large volumes of market data at different frequencies (minute, daily) while providing a unified interface for algorithms to access this data. It also integrates with the Enigma Data Marketplace to allow users to access premium datasets.

```mermaid
graph TD
    subgraph "Data Sources"
        ExchangeData["Exchange Data"]
        MarketplaceData["Marketplace Data"]
        CustomData["Custom Data"]
    end

    subgraph "Data Ingestion"
        IngestExchange["catalyst ingest-exchange"]
        IngestMarketplace["catalyst marketplace ingest"]
        CustomIngest["Custom Ingestion"]
    end

    subgraph "Data Storage"
        BcolzMinuteStorage["Bcolz Minute Storage"]
        BcolzDailyStorage["Bcolz Daily Storage"]
        SQLiteAdjustments["SQLite Adjustments"]
        SQLiteAssets["SQLite Assets"]
    end

    subgraph "Data Access"
        DataPortal["DataPortal"]
        BcolzReaders["BcolzExchangeBarReader"]
        SQLiteReaders["SQLiteAdjustmentReader"]
    end

    subgraph "Algorithm Consumption"
        Algorithm["Trading Algorithm"]
        History["data.history()"]
        Current["data.current()"]
    end

    ExchangeData --> IngestExchange
    MarketplaceData --> IngestMarketplace
    CustomData --> CustomIngest

    IngestExchange --> BcolzMinuteStorage
    IngestExchange --> BcolzDailyStorage
    IngestExchange --> SQLiteAdjustments
    IngestExchange --> SQLiteAssets
    
    IngestMarketplace --> BcolzMinuteStorage
    IngestMarketplace --> BcolzDailyStorage
    
    CustomIngest --> BcolzMinuteStorage
    CustomIngest --> BcolzDailyStorage

    BcolzMinuteStorage --> BcolzReaders
    BcolzDailyStorage --> BcolzReaders
    SQLiteAdjustments --> SQLiteReaders
    SQLiteAssets --> DataPortal

    BcolzReaders --> DataPortal
    SQLiteReaders --> DataPortal

    DataPortal --> History
    DataPortal --> Current
    History --> Algorithm
    Current --> Algorithm
```

Sources: [catalyst/data/minute_bars.py](tests/data/test_minute_bars.py), [catalyst/exchange/exchange_bcolz.py](tests/data/test_minute_bars.py)

## Storage Formats and Organization

Catalyst uses different storage formats optimized for different types of data:

### Bcolz for Time Series Data

Bcolz is a columnar storage format that provides high compression and efficient querying for large datasets. Catalyst uses Bcolz to store OHLCV (Open, High, Low, Close, Volume) price data at both minute and daily frequencies.

```mermaid
graph TD
    subgraph "Root Data Directory"
        MarketData["market_data/"]
        Marketplace["marketplace/"]
    end

    subgraph "Exchange Data"
        MarketData --> Exchange["exchange_name/"]
        Exchange --> Minute["minute/"]
        Exchange --> Daily["daily/"]
        
        Minute --> MinuteSIDs["SID directories"]
        Daily --> DailySIDs["SID directories"]
        
        MinuteSIDs --> MinuteCtables["OHLCV bcolz ctables"]
        DailySIDs --> DailyCtables["OHLCV bcolz ctables"]
    end

    subgraph "Marketplace Data"
        Marketplace --> DataSources["dataset_name/"]
        DataSources --> DataBundles["bcolz ctables"]
    end
```

Sources: [tests/data/test_minute_bars.py:95-103](tests/data/test_minute_bars.py), [catalyst/marketplace/marketplace.py:457-482](catalyst/marketplace/marketplace.py)

### Data Directory Structure

The data directory structure is organized hierarchically:

- Root data directory
  - `market_data/` - Exchange market data
    - `{exchange_name}/` - Data for a specific exchange
      - `minute/` - Minute frequency data
        - `{sid}/` - Data for a specific asset
          - Bcolz ctable files
      - `daily/` - Daily frequency data
        - `{sid}/` - Data for a specific asset
          - Bcolz ctable files
  - `marketplace/` - Data from the Enigma Marketplace
    - `{dataset_name}/` - Data for a specific dataset
      - Bcolz ctable files
    - `temp_bundles/` - Temporary storage for downloaded bundles
    - `addresses.json` - User Ethereum addresses for marketplace

Sources: [catalyst/marketplace/utils/path_utils.py:34-56](catalyst/marketplace/utils/path_utils.py), [catalyst/marketplace/utils/path_utils.py:69-87](catalyst/marketplace/utils/path_utils.py)

## Data Reading and Writing

Catalyst provides specialized classes for reading and writing data:

### Writers

- `BcolzExchangeBarWriter` - Writes OHLCV data to Bcolz files
  - Handles writing data for multiple assets
  - Manages time indexes and padding missing data
  - Supports incremental updates

### Readers

- `BcolzExchangeBarReader` - Reads OHLCV data from Bcolz files
  - Provides methods to get individual values or load arrays of data
  - Handles time indexing and lookups
  - Implements a common interface for data access

```mermaid
classDiagram
    class BcolzExchangeBarWriter {
        +write_sid(sid, data)
        +write_cols(sid, dts, cols)
        +pad(sid, date)
        +last_date_in_output_for_sid(sid)
    }
    
    class BcolzExchangeBarReader {
        +get_value(sid, dt, field)
        +load_raw_arrays(fields, start_dt, end_dt, sids)
        +sessions
        +last_available_dt
        +first_trading_day
    }
    
    class MinuteResampleSessionBarReader {
        +load_raw_arrays(fields, start_dt, end_dt, sids)
        +sessions
        +last_available_dt
        +first_trading_day
        +get_value(sid, dt, field)
    }
    
    MinuteResampleSessionBarReader --> BcolzExchangeBarReader: Uses
```

Sources: [tests/data/test_minute_bars.py:95-103](tests/data/test_minute_bars.py), [tests/data/test_resample.py:599-603](tests/data/test_resample.py)

## Data Ingestion

Catalyst provides two main methods for ingesting data:

### Exchange Data Ingestion

The `catalyst ingest-exchange` command downloads and processes historical market data from cryptocurrency exchanges. It:

1. Downloads raw market data from exchange APIs
2. Processes and converts the data into Bcolz format
3. Stores the data in the appropriate directory structure
4. Creates adjustment data if needed

### Marketplace Data Ingestion

The `catalyst marketplace ingest` command downloads and processes data from the Enigma Data Marketplace:

1. Verifies the user's subscription to the dataset
2. Downloads the dataset bundle from the marketplace server
3. Extracts and processes the bundle
4. Stores the data in the marketplace directory

```mermaid
sequenceDiagram
    participant User
    participant CLI as Catalyst CLI
    participant Marketplace as Marketplace Class
    participant Server as Auth Server
    participant Storage as Local Storage
    
    User->>CLI: catalyst marketplace ingest --dataset=name
    CLI->>Marketplace: marketplace.ingest(ds_name)
    Marketplace->>Marketplace: Verify subscription
    Marketplace->>Server: Request dataset (with signed headers)
    Server-->>Marketplace: Return dataset bundle
    Marketplace->>Storage: Extract bundle to temp folder
    Marketplace->>Storage: Process and merge bundle
    Marketplace-->>CLI: Ingest complete
    CLI-->>User: Dataset ready for use
```

Sources: [catalyst/marketplace/marketplace.py:483-600](catalyst/marketplace/marketplace.py), [catalyst/marketplace/utils/auth_utils.py:111-140](catalyst/marketplace/utils/auth_utils.py)

## Marketplace Integration

Catalyst integrates with the Enigma Data Marketplace, which allows users to subscribe to premium datasets and publish their own datasets.

### Subscribing to Datasets

The subscription process involves:

1. Listing available datasets
2. Choosing a dataset to subscribe to
3. Making a payment in ENG tokens
4. Receiving subscription confirmation

```mermaid
sequenceDiagram
    participant User
    participant CLI as Catalyst CLI
    participant Marketplace as Marketplace Class
    participant Ethereum as Ethereum Network
    participant Server as Auth Server
    
    User->>CLI: catalyst marketplace subscribe
    CLI->>Marketplace: marketplace.subscribe()
    Marketplace->>CLI: Show available datasets
    User->>CLI: Select dataset
    Marketplace->>Ethereum: Approve ENG token spending
    Marketplace->>User: Request transaction signature
    User->>Marketplace: Provide signature
    Marketplace->>Ethereum: Send signed transaction
    Ethereum-->>Marketplace: Confirm transaction
    Marketplace->>Ethereum: Subscribe to dataset
    Marketplace->>User: Request second transaction signature
    User->>Marketplace: Provide signature
    Marketplace->>Ethereum: Send signed transaction
    Ethereum-->>Marketplace: Confirm subscription
    Marketplace-->>CLI: Subscription complete
    CLI-->>User: Ready to ingest dataset
```

Sources: [catalyst/marketplace/marketplace.py:260-456](catalyst/marketplace/marketplace.py)

### Dataset Management

The marketplace provides functions for managing datasets:

- `list()` - List available datasets
- `subscribe()` - Subscribe to a dataset
- `ingest()` - Download and ingest a dataset
- `register()` - Register a new dataset
- `publish()` - Publish data to a dataset
- `clean()` - Remove local dataset data

Sources: [catalyst/marketplace/marketplace.py:234-259](catalyst/marketplace/marketplace.py), [catalyst/marketplace/marketplace.py:623-659](catalyst/marketplace/marketplace.py)

## Time Series Resampling

Catalyst supports resampling data between different frequencies, most commonly from minute to daily bars.

### Minute to Daily Aggregation

The `DailyHistoryAggregator` class handles resampling minute data to daily bars, following these aggregation rules:

- **Open**: First value of the day
- **High**: Maximum value of the day
- **Low**: Minimum value of the day
- **Close**: Last value of the day
- **Volume**: Sum of all values for the day

```mermaid
flowchart TD
    subgraph "Minute Data"
        Min1["8:30 - Open: 100, High: 100, Low: 100, Close: 100, Volume: 10"]
        Min2["8:31 - Open: 101, High: 105, Low: 99, Close: 102, Volume: 15"]
        Min3["8:32 - Open: 102, High: 107, Low: 102, Close: 105, Volume: 20"]
        MinN["... (more minute bars)"]
        MinLast["15:59 - Open: 110, High: 112, Low: 108, Close: 110, Volume: 12"]
    end
    
    Min1 --> Agg["DailyHistoryAggregator"]
    Min2 --> Agg
    Min3 --> Agg
    MinN --> Agg
    MinLast --> Agg
    
    Agg --> Daily["Daily Bar - Open: 100, High: 112, Low: 99, Close: 110, Volume: 1450"]
```

Sources: [tests/data/test_resample.py:312-326](tests/data/test_resample.py), [tests/data/test_resample.py:527-550](tests/data/test_resample.py)

### Session Frame Conversion

The `minute_frame_to_session_frame` function converts a DataFrame of minute data to daily sessions:

```python
# Example:
minute_data = DataFrame(...)  # Minute OHLCV data
daily_data = minute_frame_to_session_frame(minute_data, trading_calendar)
```

Sources: [tests/data/test_resample.py:548-564](tests/data/test_resample.py)

## Bundle Utilities

The bundle utilities module provides functions for working with data bundles:

### Merging Bundles

The `merge_bundles` function merges two Bcolz ctables:

1. Converts both ctables to DataFrames
2. Concatenates the DataFrames
3. Removes duplicate entries
4. Creates a new ctable from the merged DataFrame

### Data Frame Sanitization

The `sanitize_df` function processes DataFrames to ensure proper data types, particularly for date columns:

1. Samples rows from the DataFrame
2. Identifies columns that appear to contain date values
3. Converts those columns to datetime objects

Sources: [catalyst/marketplace/utils/bundle_utils.py:12-87](catalyst/marketplace/utils/bundle_utils.py)

## Error Handling

Catalyst provides specialized error classes for data management issues:

- `MarketplaceDatasetNotFound` - When a requested dataset isn't registered
- `MarketplaceNoAddressMatch` - When the user's address doesn't match the dataset owner
- `MarketplaceHTTPRequest` - When an HTTP request to the marketplace server fails
- `MarketplaceSubscriptionExpired` - When a dataset subscription has expired

Sources: [catalyst/marketplace/marketplace_errors.py:25-97](catalyst/marketplace/marketplace_errors.py)

## Authentication and Security

The marketplace uses Ethereum for authentication and payments:

### Key/Secret Generation

Users generate a key/secret pair by signing a message with their Ethereum private key. This pair is then used for API authentication.

### Signed Headers

API requests to the marketplace use HMAC signatures for authentication:

1. Create a signature using the secret and request data
2. Include the key, signature, and nonce in the request headers
3. The server verifies the signature before processing the request

Sources: [catalyst/marketplace/utils/auth_utils.py:16-140](catalyst/marketplace/utils/auth_utils.py)

## Summary

Catalyst's data management system provides a comprehensive approach to handling market data and other financial datasets. It supports:

- Efficient storage of large time series datasets
- Unified access to historical and real-time data
- Integration with the Enigma Data Marketplace
- Flexible data ingestion from multiple sources
- Secure authentication for marketplace interactions

This architecture enables trading algorithms to seamlessly access the data they need while providing users with options for accessing premium datasets through the marketplace.

---

