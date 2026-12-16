<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 6 Working with Data · fetched 2026-12-07 -->

# Working with Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/SGXTWsample.h5](dataset/SGXTWsample.h5)
- [trading_env/test/data/SGXTWsample.csv](trading_env/test/data/SGXTWsample.csv)

</details>



This document covers data requirements, formats, and preprocessing for TradingGym environments. It explains how to work with the provided sample datasets and how to prepare your own market data for training and backtesting. For information about the actual trading environment interface and observations, see [Core Trading Environment](#3). For API details on data-related parameters, see [trading_env.make()](#7.1).

## Data Requirements and Formats

TradingGym accepts market data in two primary formats: CSV files and HDF5 files. The data must be structured as time-series market data with specific required columns.

### Required Data Structure

The trading environments expect pandas DataFrames with datetime indexing and specific column requirements:

| Column Type | Description | Required |
|-------------|-------------|----------|
| Price data | OHLC (Open, High, Low, Close) prices | Yes |
| Volume data | Trading volume information | Yes |
| Timestamp | Datetime index for time-series alignment | Yes |
| Serial number | Day segmentation identifier | For backtesting |

### Data Processing Pipeline

```mermaid
flowchart TD
    RAW["Raw Data Sources"] --> LOAD["Data Loading"]
    SAMPLE["Sample Datasets<br/>SGXTWsample.*"] --> LOAD
    
    LOAD --> PANDAS["pandas DataFrame<br/>datetime indexing"]
    PANDAS --> VALIDATE["Data Validation<br/>required columns check"]
    VALIDATE --> SEGMENT["Data Segmentation<br/>serial_number for days"]
    
    SEGMENT --> WINDOW["Sliding Window<br/>obs_data_len parameter"]
    WINDOW --> FEATURES["Feature Selection<br/>feature_names list"]
    FEATURES --> NORMALIZE["Optional Normalization<br/>fluc_div scaling"]
    
    NORMALIZE --> STATE["Agent Observations<br/>feature arrays"]
    
    subgraph "Configuration"
        PARAMS["Environment Parameters<br/>obs_data_len, feature_names"]
        SCALING["Scaling Parameters<br/>fluc_div"]
    end
    
    PARAMS --> WINDOW
    PARAMS --> FEATURES
    SCALING --> NORMALIZE
```

**Data Processing Pipeline Overview**

Sources: Based on system architecture diagrams showing data flow from raw sources through preprocessing to agent observations.

## Sample Datasets

TradingGym includes sample datasets for getting started and testing. These datasets follow the naming pattern `SGXTWsample.*` and contain preprocessed market data.

### Sample Data Characteristics

The sample datasets demonstrate the expected data format and structure:

- **Time-series format**: Datetime-indexed pandas DataFrames
- **Market data columns**: Price and volume information
- **Segmentation**: Day-based segmentation using serial numbers
- **Feature compatibility**: Compatible with default feature extraction

### Using Sample Data

```mermaid
graph LR
    SAMPLE["Sample Data Files<br/>SGXTWsample.*"] --> FACTORY["trading_env.make()"]
    FACTORY --> ENV["Trading Environment"]
    
    subgraph "Environment Types"
        TRAIN["training_v0/v1"]
        BACKTEST["backtest_v0/v1"]
    end
    
    ENV --> TRAIN
    ENV --> BACKTEST
    
    TRAIN --> AGENT["RL Agent Training"]
    BACKTEST --> RESULTS["Backtesting Results"]
```

**Sample Data Usage Flow**

Sources: Based on system architecture diagrams showing sample data integration with environment factory.

## Data Preprocessing

### Validation and Quality Checks

The system performs several validation steps on input data:

1. **Column Validation**: Checks for required price and volume columns
2. **Index Validation**: Ensures proper datetime indexing
3. **Data Integrity**: Validates numerical data types and ranges
4. **Temporal Consistency**: Verifies chronological ordering

### Segmentation System

Data segmentation enables day-based processing for backtesting:

```mermaid
graph TD
    TIMESERIES["Time Series Data<br/>continuous timestamps"] --> SEGMENT["Day Segmentation"]
    
    SEGMENT --> DAY1["Day 1<br/>serial_number=1"]
    SEGMENT --> DAY2["Day 2<br/>serial_number=2"]
    SEGMENT --> DAYN["Day N<br/>serial_number=N"]
    
    DAY1 --> BACKTEST1["Backtest Segment 1"]
    DAY2 --> BACKTEST2["Backtest Segment 2"]
    DAYN --> BACKTESTN["Backtest Segment N"]
    
    subgraph "Segmentation Logic"
        SERIAL["serial_number column"]
        GROUPBY["DataFrame groupby operations"]
    end
    
    SERIAL --> SEGMENT
    GROUPBY --> SEGMENT
```

**Data Segmentation for Backtesting**

Sources: Based on system architecture diagrams showing data segmentation using serial_number for days.

## Feature Engineering

### Sliding Window Processing

Feature extraction uses configurable sliding windows:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `obs_data_len` | Window size for observations | Environment-specific |
| `feature_names` | List of columns to include as features | All numeric columns |
| `fluc_div` | Normalization scaling factor | Optional |

### Feature Selection and Normalization

```mermaid
flowchart LR
    INPUT["Raw Market Data<br/>OHLC, Volume, etc."] --> WINDOW["Sliding Window<br/>obs_data_len rows"]
    
    WINDOW --> SELECT["Feature Selection<br/>feature_names filter"]
    SELECT --> SCALE["Optional Scaling<br/>fluc_div normalization"]
    
    SCALE --> OUTPUT["Feature Arrays<br/>for agent observations"]
    
    subgraph "Configuration"
        OBSLEN["obs_data_len parameter"]
        FEATURES["feature_names list"]
        SCALING["fluc_div scaling"]
    end
    
    OBSLEN --> WINDOW
    FEATURES --> SELECT
    SCALING --> SCALE
```

**Feature Engineering Pipeline**

Sources: Based on system architecture diagrams showing feature extraction process with sliding windows and normalization.

## Preparing Your Own Data

### Data Format Requirements

To use custom market data with TradingGym:

1. **File Formats**: CSV or HDF5 files
2. **DataFrame Structure**: pandas DataFrame with datetime index
3. **Required Columns**: Price data (OHLC) and volume information
4. **Optional Columns**: Additional market indicators or features

### Data Preparation Checklist

| Requirement | Description | Validation |
|-------------|-------------|------------|
| Datetime Index | Proper timestamp indexing | `df.index.dtype` |
| Numeric Columns | Price and volume as numeric types | `df.dtypes` |
| No Missing Values | Handle NaN values appropriately | `df.isnull().sum()` |
| Chronological Order | Time-series sorted by datetime | `df.index.is_monotonic_increasing` |
| Consistent Frequency | Regular time intervals (optional) | `df.index.freq` |

### Integration with Environments

```mermaid
graph TD
    CUSTOM["Custom Data<br/>CSV/HDF5"] --> LOAD["pandas.read_csv()<br/>pandas.read_hdf5()"]
    
    LOAD --> VALIDATE["Data Validation<br/>check requirements"]
    VALIDATE --> PREPARE["Data Preparation<br/>format alignment"]
    
    PREPARE --> FACTORY["trading_env.make()<br/>df parameter"]
    FACTORY --> ENV["Trading Environment<br/>ready for training"]
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        HDF5["HDF5 Files"]
        DF["pandas DataFrame"]
    end
    
    CSV --> CUSTOM
    HDF5 --> CUSTOM
    DF --> FACTORY
```

**Custom Data Integration Process**

Sources: Based on system architecture diagrams showing data sources and environment factory integration.

The data preparation process ensures compatibility with TradingGym's feature extraction and environment initialization systems, enabling seamless integration of custom market data for both training and backtesting scenarios.

---

