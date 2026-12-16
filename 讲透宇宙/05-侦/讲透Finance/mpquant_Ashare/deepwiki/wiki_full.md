# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)
- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



The Ashare repository is a lightweight Python framework for retrieving and analyzing Chinese stock market data. It provides unified access to stock price information from multiple financial data sources and includes technical analysis capabilities for trading strategy development.

## Purpose and Scope

Ashare serves as a data acquisition and analysis toolkit for Chinese stock markets with these primary functions:

- Retrieving stock price data from Sina Finance and Tencent Finance APIs
- Supporting multiple stock code formats (Shanghai, Shenzhen)
- Providing data at various time frequencies (1-minute to monthly)
- Offering technical analysis indicators through the companion MyTT library

For installation instructions, see [Installation and Dependencies](#1.2). For detailed documentation of the technical analysis capabilities, see [Technical Analysis with MyTT](#3).

## System Architecture

The following diagram illustrates the high-level architecture of the Ashare repository:

```mermaid
graph TD
    subgraph "External APIs"
        SinaAPI["Sina Finance API"]
        TencentAPI["Tencent Finance API"]
    end
    
    subgraph "Core Libraries"
        Ashare["Ashare.py - Data Retrieval"]
        MyTT["MyTT.py - Technical Analysis"]
    end
    
    subgraph "User Interface"
        get_price["get_price() Function"]
        TechnicalIndicators["Technical Indicators (MACD, BOLL, etc.)"]
    end
    
    subgraph "Example Applications"
        Demo1["Demo1.py - Basic Usage"]
        Demo2["Demo2.py - Advanced Usage"]
    end
    
    SinaAPI -->|Stock Data| Ashare
    TencentAPI -->|Stock Data| Ashare
    
    Ashare -->|Unified Interface| get_price
    MyTT -->|Indicator Functions| TechnicalIndicators
    
    get_price -->|Price Data| Demo1
    get_price -->|Price Data| Demo2
    TechnicalIndicators -->|Analysis Results| Demo2
```

Sources: [Ashare.py](), [MyTT.py](), [Demo1.py](), [Demo2.py]()

## Core Components

### Ashare.py - Data Retrieval Module

The `Ashare.py` module is the primary component for retrieving stock market data. It provides:

1. The main `get_price()` function that serves as a unified interface for all data retrieval
2. Support functions for different data sources (`get_price_sina()`, `get_price_day_tx()`, `get_price_min_tx()`)
3. Automatic fallback mechanisms between data sources for reliability

```mermaid
flowchart TD
    get_price["get_price()"]
    
    get_price_sina["get_price_sina()"]
    get_price_day_tx["get_price_day_tx()"]
    get_price_min_tx["get_price_min_tx()"]
    
    SinaAPI["Sina Finance API"]
    TencentAPI["Tencent Finance API"]
    
    get_price -->|Daily/Weekly/Monthly| get_price_sina
    get_price -->|1-minute data| get_price_min_tx
    get_price -->|5m/15m/30m/60m| get_price_sina
    get_price -->|Daily fallback| get_price_day_tx
    get_price -->|Minute fallback| get_price_min_tx
    
    get_price_sina -->|API Requests| SinaAPI
    get_price_day_tx -->|API Requests| TencentAPI
    get_price_min_tx -->|API Requests| TencentAPI
```

Sources: [Ashare.py:4-60]()

### MyTT.py - Technical Analysis Module

The `MyTT.py` module provides technical analysis capabilities organized in three hierarchical layers:

1. **Level 0** (Core Utility Functions): Basic mathematical and statistical operations
2. **Level 1** (Application Functions): Higher-level functions built on core utilities
3. **Level 2** (Technical Indicators): Common stock market indicators (MACD, KDJ, RSI, BOLL, etc.)

Sources: [MyTT.py:7-152]()

## Data Flow and Processing

The following diagram illustrates how data flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant get_price as get_price()
    participant DataSources as Data Source Functions
    participant APIs as External APIs
    participant MyTT as Technical Analysis (MyTT)
    participant Demo as Visualization (Demo2.py)
    
    User->>get_price: Request stock data (code, frequency, period)
    Note over get_price: Parse stock code format
    Note over get_price: Determine appropriate data source
    
    alt Daily/Weekly/Monthly Data
        get_price->>DataSources: Call get_price_sina()
        DataSources->>APIs: Request from Sina API
        APIs-->>DataSources: Return JSON data
        
        alt Primary Source Failed
            DataSources->>APIs: Call get_price_day_tx() (Tencent)
            APIs-->>DataSources: Return JSON data
        end
    else Minute Data
        alt 1-minute Data
            get_price->>DataSources: Call get_price_min_tx() (Tencent)
        else 5/15/30/60-minute Data
            get_price->>DataSources: Call get_price_sina() (Sina)
            
            alt Primary Source Failed
                DataSources->>APIs: Call get_price_min_tx() (Tencent)
                APIs-->>DataSources: Return JSON data
            end
        end
        DataSources->>APIs: Request from selected API
        APIs-->>DataSources: Return JSON data
    end
    
    DataSources-->>get_price: Return formatted data (pandas DataFrame)
    get_price-->>User: Return stock price DataFrame
    
    User->>MyTT: Apply technical indicators (optional)
    MyTT-->>User: Return indicator values
    
    User->>Demo: Visualize data and indicators
    Demo-->>User: Display charts
```

Sources: [Ashare.py:49-60](), [Demo2.py:8-27]()

## Key Features

### 1. Unified Data Retrieval Interface

The `get_price()` function provides a consistent interface for retrieving stock data with flexible parameters:

```
get_price(code, end_date='', count=10, frequency='1d', fields=[])
```

- **code**: Stock code in various formats (e.g., 'sh000001', '000001.XSHG')
- **end_date**: Optional end date for historical data
- **count**: Number of data points to retrieve
- **frequency**: Time interval ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')

Sources: [Ashare.py:49-60]()

### 2. Data Source Redundancy

The system implements a fallback mechanism for higher reliability:

| Data Type | Primary Source | Fallback Source |
|-----------|----------------|-----------------|
| Daily/Weekly/Monthly | Sina Finance | Tencent Finance |
| 1-minute | Tencent Finance | (None) |
| 5/15/30/60-minute | Sina Finance | Tencent Finance |

Sources: [Ashare.py:53-60]()

### 3. Technical Analysis Library

The MyTT module provides over 15 technical indicators commonly used in stock market analysis:

| Category | Indicators |
|----------|------------|
| Trend | MA, EMA, MACD, BBI, DMA |
| Oscillator | RSI, KDJ, CCI, BIAS, WR, PSY |
| Volatility | BOLL, ATR |
| Momentum | MTM, ROC, TRIX |
| Volume | VR, EMV |

Sources: [MyTT.py:87-183]()

## Demonstration Applications

Two example applications demonstrate the system's capabilities:

1. **Demo1.py**: Basic usage showing how to retrieve stock data with different parameters and formats
2. **Demo2.py**: Advanced usage combining data retrieval with technical analysis and visualization

Sources: [Demo1.py:1-17](), [Demo2.py:1-27]()

## Summary

The Ashare repository provides a comprehensive yet lightweight solution for Chinese stock market data retrieval and analysis. Its modular design separates data acquisition (Ashare.py) from technical analysis (MyTT.py), making it flexible and extensible. The unified interface simplifies access to multiple data sources, while the extensive technical indicator library supports various trading strategy development and testing scenarios.

For more detailed information about specific components, please refer to:
- [Ashare Library](#2) for detailed documentation of the data retrieval functions
- [Technical Analysis with MyTT](#3) for comprehensive coverage of the technical indicators
- [Practical Examples](#4) for usage examples and implementation patterns

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [MyTT.py](MyTT.py)

</details>



## Purpose and Scope

This document describes the system architecture of the Ashare repository, focusing on the interaction between components, data flow, and the design patterns used. The architecture provides a framework for retrieving stock market data from Chinese financial data sources and performing technical analysis on that data.

For installation instructions and requirements, see [Installation and Dependencies](#1.2).

## High-Level Architecture Overview

The Ashare repository implements a simple yet effective architecture for stock market data retrieval and analysis. The system is designed with modularity and reliability in mind, consisting of two primary components and supporting demonstration applications.

### System Components Diagram

```mermaid
graph TD
    subgraph "Core Library Components"
        Ashare["Ashare.py: Data Retrieval Module"]
        MyTT["MyTT.py: Technical Analysis Module"]
    end
    
    subgraph "External Data Sources"
        Sina["Sina Finance API"]
        Tencent["Tencent Finance API"]
    end
    
    subgraph "Application Layer"
        Demo1["Demo1.py: Basic Usage"]
        Demo2["Demo2.py: Advanced Usage"]
    end
    
    Sina --> Ashare
    Tencent --> Ashare
    Ashare --> Demo1
    Ashare --> Demo2
    MyTT --> Demo2
```

Sources: [Ashare.py:1-69]()

## Core Components

### 1. Ashare.py Data Retrieval Module

The Ashare.py module serves as the data acquisition layer, responsible for retrieving stock price data from external APIs. It implements a unified interface (`get_price()`) that abstracts away the complexity of different data sources and formats.

#### Function Hierarchy

```mermaid
flowchart TD
    subgraph "Ashare.py Component Structure"
        get_price["get_price()
        Primary Interface"]
        
        get_price_sina["get_price_sina()
        Sina Finance Data Source"]
        
        get_price_day_tx["get_price_day_tx()
        Tencent Daily Data Source"]
        
        get_price_min_tx["get_price_min_tx()
        Tencent Minute Data Source"]
        
        get_price --> get_price_sina
        get_price --> get_price_day_tx
        get_price --> get_price_min_tx
    end
```

Sources: [Ashare.py:4-61]()

#### Key Features of Ashare Module

- **Unified Data Interface**: The `get_price()` function acts as the main entry point for all data retrieval operations
- **Data Source Abstraction**: Internal functions handle specific data source implementations
- **Fallback Mechanism**: Primary and backup data sources to ensure reliability
- **Flexible Time Frames**: Support for different time periods from 1-minute to monthly data
- **Standardized Output**: All functions return pandas DataFrames with consistent structure

### 2. MyTT Technical Analysis Module

The MyTT module provides technical indicators and analysis functions organized in a three-tier architecture:

#### MyTT Module Structure

```mermaid
graph TD
    subgraph "MyTT.py Component Hierarchy"
        L0["Level 0: Core Utility Functions
        MA, REF, DIFF, SUM, etc."]
        
        L1["Level 1: Application Functions
        COUNT, CROSS, EXIST, etc."]
        
        L2["Level 2: Technical Indicators
        MACD, KDJ, RSI, BOLL, etc."]
        
        L0 --> L1
        L0 --> L2
        L1 --> L2
    end
```

Sources: [MyTT.py:7-186]()

#### Layers of the MyTT Module

1. **Level 0 - Core Utility Functions**: Fundamental calculations that serve as building blocks
   - Basic mathematical operations: MA (Moving Average), REF (Reference), DIFF (Difference)
   - Statistical functions: STD (Standard Deviation), SUM, MAX/MIN operations

2. **Level 1 - Application Functions**: Mid-level functions built using Level 0 functions
   - Pattern detection: CROSS, EVERY, EXIST
   - Condition counters: COUNT, BARSLAST
   - Forecasting: FORCAST, SLOPE

3. **Level 2 - Technical Indicators**: Industry-standard technical analysis indicators
   - Trend indicators: MACD, KDJ, RSI
   - Volatility indicators: BOLL (Bollinger Bands), ATR
   - Volume indicators: VR, EMV

Sources: [MyTT.py:7-46](), [MyTT.py:56-82](), [MyTT.py:86-183]()

## Data Flow Architecture

The system follows a unidirectional data flow pattern, where data is retrieved from external sources, processed through the core modules, and consumed by the application layer.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant ExtAPIs as "External APIs (Sina/Tencent)"
    participant Ashare as "Ashare.py Module"
    participant MyTT as "MyTT.py Module"
    participant Demo as "Demo Applications"
    
    Demo->>Ashare: Request stock data via get_price()
    
    alt Primary Data Source
        Ashare->>ExtAPIs: Request from Sina Finance API
        ExtAPIs-->>Ashare: Return stock data (success)
    else Fallback Mechanism
        Ashare->>ExtAPIs: Request from Tencent Finance API
        ExtAPIs-->>Ashare: Return stock data
    end
    
    Ashare-->>Demo: Return DataFrame with stock data
    Demo->>MyTT: Send data for technical analysis
    MyTT-->>Demo: Return technical indicators
    Demo->>Demo: Visualize data with matplotlib
```

Sources: [Ashare.py:49-60]()

## Error Handling and Fallback Mechanism

The system employs a robust fallback mechanism to ensure data availability even when a primary data source fails.

### Fallback Strategy

```mermaid
flowchart TD
    start["Data Request via get_price()"]
    checkFreq["Check Requested Frequency"]
    tryDaily["Try Primary Source (Sina)"]
    tryMinute["Try Primary Source (Sina)\nExcept 1m which uses Tencent only"]
    fallbackDaily["Fallback to Tencent"]
    fallbackMinute["Fallback to Tencent"]
    returnData["Return Data"]
    
    start --> checkFreq
    
    checkFreq -->|"Daily/Weekly/Monthly\n(1d/1w/1M)"| tryDaily
    checkFreq -->|"Minute Data\n(1m/5m/15m/30m/60m)"| tryMinute
    
    tryDaily -->|"Success"| returnData
    tryDaily -->|"Error"| fallbackDaily
    
    tryMinute -->|"Success"| returnData
    tryMinute -->|"Error"| fallbackMinute
    
    fallbackDaily --> returnData
    fallbackMinute --> returnData
```

Sources: [Ashare.py:49-60]()

Key aspects of the fallback mechanism:
- For daily, weekly, and monthly data: try Sina Finance first, then Tencent
- For minute-level data (except 1-minute): try Sina Finance first, then Tencent
- For 1-minute data: only Tencent is used as it's the only reliable source

## System Integration Example

The following diagram illustrates a typical use case combining all components:

```mermaid
graph LR
    subgraph "Stock Data Analysis Flow"
        User["User/Application"] 
        GetData["get_price('sh000001', frequency='1d', count=60)"]
        DataProcessing["Data Processing with MyTT"]
        Visualization["Visualization with matplotlib"]
        
        User --> GetData
        GetData --> DataProcessing
        DataProcessing --> Visualization
        
        subgraph "Technical Analysis"
            MACD["MACD(CLOSE, 12, 26, 9)"]
            BOLL["BOLL(CLOSE, 20, 2)"]
            KDJ["KDJ(CLOSE, HIGH, LOW, 9)"]
            
            DataProcessing --> MACD
            DataProcessing --> BOLL
            DataProcessing --> KDJ
            
            MACD --> Visualization
            BOLL --> Visualization
            KDJ --> Visualization
        end
    end
```

Sources: [Ashare.py:62-67](), [MyTT.py:87-116]()

## Key Design Patterns

The system architecture incorporates several design patterns that enhance its modularity and maintainability:

1. **Facade Pattern**: The `get_price()` function acts as a facade, providing a simplified interface to the complex subsystem of data retrieval from different sources.

2. **Strategy Pattern**: Different data retrieval strategies (Sina vs. Tencent) can be switched dynamically based on data requirements and source availability.

3. **Builder Pattern**: MyTT's layered architecture allows for building complex technical indicators by composing simpler utility functions.

4. **Adapter Pattern**: The system standardizes different data formats from external APIs into a consistent pandas DataFrame format.

Sources: [Ashare.py:49-60]()

## Implementation Details

### Ashare.py Implementation

The core data retrieval function implements the following logic:

1. Normalize stock code format from various formats (including .XSHG/.XSHE notation)
2. Determine the appropriate data source based on the requested frequency
3. Try the primary data source
4. Fall back to the secondary source if needed
5. Return a standardized pandas DataFrame

The complete data retrieval workflow is encapsulated in the `get_price()` function at [Ashare.py:49-60]().

### MyTT Module Implementation

The technical analysis module is structured in a hierarchical manner, where:
- Level 0 functions are implemented using NumPy and pandas primitives
- Level 1 functions use only Level 0 functions
- Level 2 indicators are built using Level 0 and Level 1 functions

This layered architecture enables complex technical analysis while maintaining code readability and extensibility.

Sources: [MyTT.py:7-46](), [MyTT.py:56-82](), [MyTT.py:86-183]()

## Summary

The Ashare repository features a two-component architecture that separates data retrieval (Ashare.py) from technical analysis (MyTT.py). This design provides flexibility, reliability through fallback mechanisms, and a comprehensive set of technical analysis tools built in a layered approach. The architecture prioritizes simplicity and reliability, making it well-suited for stock market data analysis applications.

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



This page provides a comprehensive guide for setting up the Ashare repository and installing all required dependencies. We focus on the prerequisites needed to run the stock data retrieval and technical analysis functionalities of the system. For an overview of the system architecture, see [System Architecture](#1.1).

## System Requirements

The Ashare repository is a lightweight Python-based system with minimal requirements:

- Python 3.6 or higher
- Internet connection (to access stock market APIs)
- Basic Python package management (pip)

## Dependencies Overview

```mermaid
flowchart TD
    subgraph "External Dependencies"
        requests["requests"]
        pandas["pandas"]
        numpy["numpy"]
        matplotlib["matplotlib"]
    end
    
    subgraph "Core Components"
        Ashare["Ashare.py"]
        MyTT["MyTT.py"]
        Demo1["Demo1.py"]
        Demo2["Demo2.py"]
    end
    
    Ashare --> requests
    Ashare --> pandas
    
    MyTT --> numpy
    MyTT --> pandas
    
    Demo1 --> Ashare
    
    Demo2 --> Ashare
    Demo2 --> MyTT
    Demo2 --> matplotlib
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef dependency fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Ashare,MyTT,Demo1,Demo2 component;
    class requests,pandas,numpy,matplotlib dependency;
```

**Component Dependency Diagram: Required Libraries for Ashare System**

Sources: [Ashare.py:1-3](), [MyTT.py:1-5](), [Demo2.py:1-3](), [Demo2.py:20-20]()

The system has the following external dependencies:

| Dependency | Purpose | Required by |
|------------|---------|-------------|
| requests | For HTTP requests to financial APIs | Ashare.py |
| pandas | Data manipulation and analysis | Ashare.py, MyTT.py |
| numpy | Numerical computing | MyTT.py |
| matplotlib | Visualization (optional, for demos) | Demo2.py |

## Installation Process

Follow these steps to set up the Ashare system:

### 1. Install Python

Ensure you have Python 3.6+ installed on your system. You can check your version with:

```bash
python --version
```

### 2. Clone the Repository

Clone the repository from GitHub:

```bash
git clone https://github.com/mpquant/Ashare
cd Ashare
```

### 3. Install Dependencies

Install all required dependencies using pip:

```bash
pip install requests pandas numpy matplotlib
```

If you only need the core functionality without visualization:

```bash
pip install requests pandas numpy
```

```mermaid
flowchart LR
    start["Start Installation"] --> python["Install Python 3.6+"]
    python --> clone["Clone Repository"]
    clone --> dependencies["Install Dependencies:
    requests, pandas, numpy, matplotlib"]
    dependencies --> verify["Verify Installation
    Run Demo1.py"]
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class start,python,clone,dependencies,verify step;
```

**Installation Flow Diagram: Steps to Set Up Ashare System**

## Dependency Functionality Mapping

```mermaid
flowchart TD
    subgraph "API Access Layer"
        requests["requests"] --> get_price_sina["get_price_sina()"]
        requests --> get_price_day_tx["get_price_day_tx()"]
        requests --> get_price_min_tx["get_price_min_tx()"]
    end
    
    subgraph "Data Processing Layer"
        pandas["pandas"] --> dataframe["DataFrame Creation & Manipulation"]
        pandas --> time_handling["Time Series Handling"]
        numpy["numpy"] --> array_ops["Array Operations"]
    end
    
    subgraph "Visualization Layer"
        matplotlib["matplotlib"] --> plot["plot()"]
        matplotlib --> figure["figure()"]
        matplotlib --> grid["grid()"]
    end
    
    get_price_sina --> get_price["get_price()"]
    get_price_day_tx --> get_price
    get_price_min_tx --> get_price
    
    dataframe --> get_price
    time_handling --> get_price
    
    array_ops --> technical_indicators["Technical Indicators (MyTT)"]
    
    get_price --> demo_apps["Demo Applications"]
    technical_indicators --> demo_apps
    plot --> demo_apps
    figure --> demo_apps
    grid --> demo_apps
    
    classDef library fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef function fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef feature fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class requests,pandas,numpy,matplotlib library;
    class get_price,get_price_sina,get_price_day_tx,get_price_min_tx,technical_indicators function;
    class dataframe,time_handling,array_ops,plot,figure,grid,demo_apps feature;
```

**Dependency Function Mapping: How Libraries Support System Features**

Sources: [Ashare.py:2-2](), [MyTT.py:5-5](), [Demo2.py:20-20]()

## Verification

After installation, verify your setup by running the basic example:

```bash
python Demo1.py
```

This should retrieve stock data for the Shanghai Composite Index and display the last few rows of data. If successful, you'll see output similar to:

```
上证指数日线行情
                  open    close     high      low    volume
2023-12-01  3068.96  3031.16  3068.96  3029.73  228031.0
2023-12-04  3033.34  3022.45  3046.32  3019.24  203015.0
...
```

For a more advanced example that includes technical analysis and visualization:

```bash
python Demo2.py
```

This will generate a chart showing the Shanghai Index with Bollinger Bands and moving averages.

Sources: [Demo2.py:8-9](), [Demo2.py:20-27]()

## Troubleshooting

### Common Issues

1. **API Connection Errors**
   - The system connects to Chinese financial APIs which may be blocked in some regions
   - Solution: Consider using a VPN or proxy if you're outside of China

2. **Module Not Found Errors**
   - Ensure all dependencies are installed correctly
   - Try reinstalling with `pip install -r requirements.txt` if you have a requirements file

3. **Data Retrieval Issues**
   - The system has a fallback mechanism, trying Sina Finance first, then Tencent
   - Check your internet connection if both sources fail

Sources: [Ashare.py:53-60]()

## Python Environment Management (Optional)

For isolated environments, consider using virtual environments:

```bash
# Create virtual environment
python -m venv ashare-env

# Activate environment
# On Windows:
ashare-env\Scripts\activate
# On macOS/Linux:
source ashare-env/bin/activate

# Install dependencies
pip install requests pandas numpy matplotlib

# When finished, deactivate
deactivate
```

## Next Steps

After installation, refer to [Ashare Library](#2) for details on using the main data retrieval functions, or [Technical Analysis with MyTT](#3) for information about the technical indicators available in the system.

---

# Page: Ashare Library

# Ashare Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)

</details>



## Purpose and Scope

The Ashare Library is the core data retrieval component of the mpquant/Ashare system, providing a unified interface for accessing Chinese stock market data from multiple financial data sources. This document covers the design, structure, and functionality of the Ashare.py module, which serves as the foundation for all stock data operations within the system.

For information about technical analysis capabilities, see [Technical Analysis with MyTT](#3).
For practical usage examples, see [Practical Examples](#4).

Sources: [Ashare.py:1-1]()

## Overview

The Ashare Library is designed to fetch stock market data from Chinese financial data providers (primarily Sina Finance and Tencent Finance) and return it in a standardized pandas DataFrame format. It supports multiple time frames ranging from 1-minute data to monthly data and handles different stock code formats automatically.

```mermaid
graph TD
    User["User Application"] -->|"Calls get_price()"| Ashare["Ashare Library"]
    
    Ashare -->|"Primary Source"| Sina["Sina Finance API"]
    Ashare -->|"Backup/Alternative Source"| Tencent["Tencent Finance API"]
    
    Sina -->|"JSON Response"| DataProcessing["Data Processing"]
    Tencent -->|"JSON Response"| DataProcessing
    
    DataProcessing -->|"Pandas DataFrame"| User
    
    subgraph "Ashare.py Module"
        Ashare
        DataProcessing
    end
```

**Diagram: Ashare Library Component Overview**

Sources: [Ashare.py:1-2](), [Ashare.py:49-61]()

## Core Architecture

The Ashare Library is built around a layered architecture with a single unified entry point function (`get_price`) that delegates to specialized data retrieval functions based on the requested data frequency and availability of data sources.

```mermaid
graph TD
    get_price["get_price()\nMain Entry Point"] -->|"Daily/Weekly/Monthly"| get_price_sina["get_price_sina()\nSina Finance API"]
    get_price -->|"Daily/Weekly/Monthly\n(Fallback)"| get_price_day_tx["get_price_day_tx()\nTencent Daily API"]
    get_price -->|"1-minute data"| get_price_min_tx["get_price_min_tx()\nTencent Minutes API"]
    get_price -->|"5m/15m/30m/60m\ndata"| get_price_sina
    get_price -->|"5m/15m/30m/60m\n(Fallback)"| get_price_min_tx
    
    get_price_sina -->|"Returns"| DataFrame1["Pandas DataFrame"]
    get_price_day_tx -->|"Returns"| DataFrame2["Pandas DataFrame"]
    get_price_min_tx -->|"Returns"| DataFrame3["Pandas DataFrame"]
    
    DataFrame1 -->|"Standardized Format"| FinalOutput["Final Output"]
    DataFrame2 -->|"Standardized Format"| FinalOutput
    DataFrame3 -->|"Standardized Format"| FinalOutput
```

**Diagram: Function Call Hierarchy in Ashare Library**

Sources: [Ashare.py:4-61]()

## Key Components and Functions

### Main Interface Function

The `get_price()` function serves as the primary interface for retrieving stock data, handling various stock code formats and time frequencies.

```
get_price(code, end_date='', count=10, frequency='1d', fields=[])
```

**Parameters:**
- `code`: Stock code in either format (e.g., 'sh000001' or '000001.XSHG')
- `end_date`: End date for data retrieval (optional)
- `count`: Number of data points to retrieve (default: 10)
- `frequency`: Time frame for data ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')
- `fields`: Fields to retrieve (not currently used in implementation)

**Returns:**
- A pandas DataFrame with columns: open, high, low, close, volume

Sources: [Ashare.py:49-61]()

### Data Source Functions

#### Sina Finance Data Retrieval

```
get_price_sina(code, end_date='', count=10, frequency='60m')
```
Retrieves stock data from Sina Finance API, supporting multiple time frames including minute-level and daily/weekly/monthly data.

Sources: [Ashare.py:30-47]()

#### Tencent Finance Daily Data Retrieval

```
get_price_day_tx(code, end_date='', count=10, frequency='1d')
```
Retrieves daily, weekly, or monthly stock data from Tencent Finance API.

Sources: [Ashare.py:4-14]()

#### Tencent Finance Minute Data Retrieval

```
get_price_min_tx(code, end_date=None, count=10, frequency='1d')
```
Retrieves minute-level stock data from Tencent Finance API.

Sources: [Ashare.py:16-27]()

## Data Flow Process

The following diagram illustrates how data flows through the Ashare Library system:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant get_price as "get_price()"
    participant get_price_sina as "get_price_sina()"
    participant get_price_day_tx as "get_price_day_tx()"
    participant get_price_min_tx as "get_price_min_tx()"
    participant SinaAPI as "Sina Finance API"
    participant TencentAPI as "Tencent Finance API"
    
    User->>get_price: Request stock data
    
    alt Daily/Weekly/Monthly Data
        get_price->>get_price_sina: Try primary source
        get_price_sina->>SinaAPI: HTTP request
        
        alt Sina API Success
            SinaAPI-->>get_price_sina: JSON response
            get_price_sina-->>get_price: Pandas DataFrame
        else Sina API Failure
            get_price->>get_price_day_tx: Try fallback source
            get_price_day_tx->>TencentAPI: HTTP request
            TencentAPI-->>get_price_day_tx: JSON response
            get_price_day_tx-->>get_price: Pandas DataFrame
        end
    else 1-minute Data
        get_price->>get_price_min_tx: Direct request (only source)
        get_price_min_tx->>TencentAPI: HTTP request
        TencentAPI-->>get_price_min_tx: JSON response
        get_price_min_tx-->>get_price: Pandas DataFrame
    else 5m/15m/30m/60m Data
        get_price->>get_price_sina: Try primary source
        get_price_sina->>SinaAPI: HTTP request
        
        alt Sina API Success
            SinaAPI-->>get_price_sina: JSON response
            get_price_sina-->>get_price: Pandas DataFrame
        else Sina API Failure
            get_price->>get_price_min_tx: Try fallback source
            get_price_min_tx->>TencentAPI: HTTP request
            TencentAPI-->>get_price_min_tx: JSON response
            get_price_min_tx-->>get_price: Pandas DataFrame
        end
    end
    
    get_price-->>User: Final DataFrame result
```

**Diagram: Data Flow and Fallback Mechanism in Ashare Library**

Sources: [Ashare.py:49-61]()

## Stock Code Format Handling

The Ashare Library supports multiple stock code formats and automatically converts between them:

| Format Example | Description | Internal Conversion |
|----------------|-------------|---------------------|
| `sh000001` | Shanghai Stock Exchange, direct format | Used directly |
| `sz399001` | Shenzhen Stock Exchange, direct format | Used directly |
| `000001.XSHG` | Shanghai Stock Exchange, alternate format | Converted to `sh000001` |
| `399001.XSHE` | Shenzhen Stock Exchange, alternate format | Converted to `sz399001` |

The conversion is handled automatically in the `get_price()` function, providing flexibility for users.

Sources: [Ashare.py:50-51]()

## Supported Time Frames

The Ashare Library supports retrieving data in various time frames:

| Frequency Code | Description | Data Source Priority |
|----------------|-------------|----------------------|
| `1m` | 1-minute data | Tencent only |
| `5m` | 5-minute data | Sina (primary), Tencent (fallback) |
| `15m` | 15-minute data | Sina (primary), Tencent (fallback) |
| `30m` | 30-minute data | Sina (primary), Tencent (fallback) |
| `60m` | 60-minute data | Sina (primary), Tencent (fallback) |
| `1d` | Daily data | Sina (primary), Tencent (fallback) |
| `1w` | Weekly data | Sina (primary), Tencent (fallback) |
| `1M` | Monthly data | Sina (primary), Tencent (fallback) |

Sources: [Ashare.py:53-60]()

## Data Source Fallback Mechanism

The Ashare Library implements a robust fallback mechanism to ensure data availability:

1. For daily, weekly, and monthly data:
   - Try Sina Finance API first
   - Fall back to Tencent Finance API if Sina fails

2. For 1-minute data:
   - Use Tencent Finance API exclusively (only available source)

3. For other minute-level data (5m, 15m, 30m, 60m):
   - Try Sina Finance API first
   - Fall back to Tencent Finance API if Sina fails

This approach maximizes data availability while prioritizing the most reliable source for each data frequency.

```mermaid
flowchart TD
    start["get_price()"] --> freqCheck{"Check\nfrequency"}
    
    freqCheck -->|"1d/1w/1M"| dailyRoute["Try get_price_sina()"]
    freqCheck -->|"1m"| minuteRoute["Use get_price_min_tx()"]
    freqCheck -->|"5m/15m/30m/60m"| otherMinRoute["Try get_price_sina()"]
    
    dailyRoute --> dailyTry{"Sina\nSuccess?"}
    dailyTry -->|"Yes"| returnSina["Return Sina Data"]
    dailyTry -->|"No"| dailyFallback["Use get_price_day_tx()"]
    dailyFallback --> returnTX1["Return Tencent Data"]
    
    minuteRoute --> returnTX2["Return Tencent Data"]
    
    otherMinRoute --> otherMinTry{"Sina\nSuccess?"}
    otherMinTry -->|"Yes"| returnSina
    otherMinTry -->|"No"| otherMinFallback["Use get_price_min_tx()"]
    otherMinFallback --> returnTX3["Return Tencent Data"]
    
    returnSina --> endPoint["Return DataFrame to User"]
    returnTX1 --> endPoint
    returnTX2 --> endPoint
    returnTX3 --> endPoint
```

**Diagram: Fallback Logic in Ashare Library**

Sources: [Ashare.py:53-60]()

## Output Data Structure

All data retrieval functions in the Ashare Library return pandas DataFrames with a consistent structure:

| Column | Description | Data Type |
|--------|-------------|-----------|
| `open` | Opening price | float |
| `close` | Closing price | float |
| `high` | Highest price | float |
| `low` | Lowest price | float |
| `volume` | Trading volume | float |

The DataFrame is indexed by a datetime index representing the time period for each data point.

Sources: [Ashare.py:12-14](), [Ashare.py:22-26](), [Ashare.py:41-46]()

## Basic Usage Example

Here's a simple example of how to use the Ashare Library to retrieve stock data:

```python
from Ashare import get_price

# Get daily data for Shanghai Stock Index
df = get_price('sh000001', frequency='1d', count=10)
print(df)

# Get 15-minute data for Shanghai Stock Index using alternate code format
df = get_price('000001.XSHG', frequency='15m', count=10)
print(df)
```

For more detailed examples, see [Practical Examples](#4).

Sources: [Ashare.py:62-67]()

## Implementation Notes

- The library makes HTTP requests to public financial APIs and parses the JSON responses.
- No authentication is required for the data sources used.
- All date values are converted to pandas datetime objects for easy manipulation.
- The library automatically handles the formatting differences between different data sources.
- For real-time or near-real-time data, the most recent data point is updated with the latest available quote.

Sources: [Ashare.py:26](), [Ashare.py:1-3]()

---

# Page: get_price Function

# get_price Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)

</details>



## Purpose and Scope

The `get_price` function is the primary entry point for retrieving stock price data in the Ashare library. It provides a unified interface to access stock market data from Chinese exchanges via multiple data sources with automatic fallback mechanisms. This function handles various stock code formats, time frames, and transparently manages the complexity of retrieving data from different financial APIs.

For information about data sources and the fallback mechanism, see [Data Sources and Fallback Mechanism](#2.2).

Sources: [Ashare.py:49-60]()

## Function Signature

```
get_price(code, end_date='', count=10, frequency='1d', fields=[])
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | string | Required | Stock code in multiple supported formats (e.g., 'sh000001', '000001.XSHG') |
| `end_date` | string or datetime | `''` (current date) | The end date for historical data retrieval |
| `count` | integer | `10` | Number of data points (candles) to retrieve |
| `frequency` | string | `'1d'` | Time frame of the data (e.g., '1d', '1m', '5m', '60m', '1w', '1M') |
| `fields` | list | `[]` | Reserved for future use, currently not implemented |

Sources: [Ashare.py:49]()

## Supported Features

### Stock Code Formats

The function supports multiple stock code formats for maximum compatibility:

- Shanghai Exchange: 'sh000001' or '000001.XSHG'
- Shenzhen Exchange: 'sz399006' or '399006.XSHE'

The function automatically normalizes these formats internally before making API calls.

### Time Frames

The following time frames are supported:

| Time Frame | Code | Description |
|------------|------|-------------|
| 1 minute | '1m' | 1-minute candles (Tencent API only) |
| 5 minutes | '5m' | 5-minute candles |
| 15 minutes | '15m' | 15-minute candles |
| 30 minutes | '30m' | 30-minute candles |
| 60 minutes | '60m' | 60-minute candles |
| Daily | '1d' | Daily candles |
| Weekly | '1w' | Weekly candles |
| Monthly | '1M' | Monthly candles |

Sources: [Ashare.py:53-60](), [Demo1.py:7-17]()

## Internal Workflow

The `get_price` function acts as a façade that delegates data retrieval to specialized functions based on the requested frequency and handles failover between data sources.

```mermaid
flowchart TD
    subgraph "get_price Function"
        start["get_price() Called"]
        normalize["Normalize Stock Code"]
        check_frequency["Check Frequency Type"]
        daily_route["Daily/Weekly/Monthly Route"]
        minute_route["Minute Data Route"]
        try_sina_daily["Try get_price_sina()"]
        try_tx_daily["Fallback to get_price_day_tx()"]
        check_1m["Check if 1m"]
        get_1m["Get 1m from get_price_min_tx()"]
        try_sina_min["Try get_price_sina()"]
        try_tx_min["Fallback to get_price_min_tx()"]
        return_data["Return DataFrame"]
    end

    start --> normalize
    normalize --> check_frequency
    
    check_frequency -->|"1d/1w/1M"| daily_route
    check_frequency -->|"1m/5m/15m/30m/60m"| minute_route
    
    daily_route --> try_sina_daily
    try_sina_daily -->|"Success"| return_data
    try_sina_daily -->|"Failure"| try_tx_daily
    try_tx_daily --> return_data
    
    minute_route --> check_1m
    check_1m -->|"is 1m"| get_1m
    check_1m -->|"not 1m"| try_sina_min
    get_1m --> return_data
    try_sina_min -->|"Success"| return_data
    try_sina_min -->|"Failure"| try_tx_min
    try_tx_min --> return_data
```

Sources: [Ashare.py:49-60]()

## Data Source Selection Strategy

The function uses different data sources based on the requested time frame:

```mermaid
flowchart LR
    subgraph "Data Source Selection"
        Input["Input Parameters"]
        
        subgraph "Daily/Weekly/Monthly"
            Sina_Primary["Primary: Sina Finance API"]
            Tencent_Backup["Backup: Tencent Finance API"]
        end
        
        subgraph "Minute Data"
            Check_1m["Check if 1m"]
            Tencent_1m["Tencent API (only source for 1m)"]
            Sina_Minutes["Primary: Sina Finance API"]
            Tencent_Minutes["Backup: Tencent Finance API"]
        end
        
        Output["Pandas DataFrame"]
    end
    
    Input -->|"1d/1w/1M"| Sina_Primary
    Sina_Primary -->|"try"| Output
    Sina_Primary -->|"exception"| Tencent_Backup
    Tencent_Backup --> Output
    
    Input -->|"1m/5m/15m/30m/60m"| Check_1m
    Check_1m -->|"is 1m"| Tencent_1m
    Tencent_1m --> Output
    
    Check_1m -->|"not 1m"| Sina_Minutes
    Sina_Minutes -->|"try"| Output
    Sina_Minutes -->|"exception"| Tencent_Minutes
    Tencent_Minutes --> Output
```

Sources: [Ashare.py:53-60]()

## Implementation Details

The `get_price` function:

1. First normalizes the stock code to handle multiple formats
2. Based on the frequency parameter, selects an appropriate retrieval route
3. For daily/weekly/monthly data:
   - Tries Sina Finance API first
   - Falls back to Tencent if Sina fails
4. For minute data:
   - For 1-minute data, uses Tencent exclusively
   - For other minute intervals, tries Sina first, falls back to Tencent

The actual data retrieval is delegated to three specialized functions:

- `get_price_sina`: Primary source for most data [Ashare.py:31-47]()
- `get_price_day_tx`: Tencent daily data source [Ashare.py:5-14]()
- `get_price_min_tx`: Tencent minute data source [Ashare.py:17-27]()

Sources: [Ashare.py:49-60]()

## Return Value

The function returns a pandas DataFrame with the following structure:

| Index | open | high | low | close | volume |
|-------|------|------|-----|-------|--------|
| timestamp | float | float | float | float | float |

- The DataFrame is indexed by time (pandas DatetimeIndex)
- All price and volume values are floating point numbers
- The DataFrame includes the number of data points requested by the `count` parameter

Sources: [Ashare.py:12-14](), [Ashare.py:22-26](), [Ashare.py:42-45]()

## Usage Examples

### Basic Daily Data Retrieval

```python
# Get the most recent 5 days of daily data for the Shanghai Composite Index
df = get_price('sh000001', frequency='1d', count=5)
```

### Historical Data Retrieval

```python
# Get 5 days of data ending on April 30, 2021
df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')
```

### Intraday Data

```python
# Get the most recent 5 periods of 15-minute data for Kweichow Moutai
df = get_price('sh600519', frequency='15m', count=5)

# Get the most recent 6 periods of 60-minute data
df = get_price('600519.XSHG', frequency='60m', count=6)
```

Sources: [Demo1.py:7-17]()

## Integration with the Ashare System

The `get_price` function serves as the main interface between applications and the data sources, acting as a critical component in the Ashare system:

```mermaid
flowchart TD
    subgraph "Application Layer"
        Demo1["Demo1.py - Basic Usage"]
        Demo2["Demo2.py - Technical Analysis"]
    end
    
    subgraph "Core Library"
        get_price["get_price() Function"]
        MyTT["MyTT.py Technical Indicators"]
    end
    
    subgraph "Data Sources"
        get_price_sina["get_price_sina()"]
        get_price_day_tx["get_price_day_tx()"]
        get_price_min_tx["get_price_min_tx()"]
        
        Sina["Sina Finance API"]
        Tencent["Tencent Finance API"]
    end
    
    Demo1 -->|"Uses"| get_price
    Demo2 -->|"Uses"| get_price
    Demo2 -->|"Uses"| MyTT
    
    get_price -->|"Delegates to"| get_price_sina
    get_price -->|"Delegates to"| get_price_day_tx
    get_price -->|"Delegates to"| get_price_min_tx
    
    get_price_sina -->|"Requests"| Sina
    get_price_day_tx -->|"Requests"| Tencent
    get_price_min_tx -->|"Requests"| Tencent
    
    MyTT -->|"Processes data from"| get_price
```

Sources: [Ashare.py:49-60](), [Demo1.py:2]()

## Common Use Cases

1. **Basic market data retrieval**: Getting the latest price information for analysis
2. **Historical backtest data**: Retrieving past data for backtesting trading strategies
3. **Technical analysis input**: Providing price data for technical indicators calculation
4. **Real-time monitoring**: Regular polling for the most recent market data
5. **Creating charts and visualizations**: Getting data for plotting market trends

---

# Page: Data Sources and Fallback Mechanism

# Data Sources and Fallback Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)

</details>



## Purpose and Scope

This document describes the data sources used by the Ashare library and how its fallback mechanism ensures reliable stock data retrieval. The system uses two major Chinese financial data providers—Sina Finance and Tencent Finance—as data sources with an intelligent fallback strategy to ensure high availability of stock market data.

For information about the main data retrieval function, see [get_price Function](#2.1). For details about supported stock codes, see [Supported Stock Codes and Formats](#2.3).

## Data Sources Overview

The Ashare library utilizes two primary data sources to obtain stock market information:

1. **Sina Finance API** - The primary data source for most frequencies
2. **Tencent Finance API** - Used as a fallback and for 1-minute data

Each source has different capabilities and reliability characteristics:

| Data Source | Strength | Primary Use | URL Format |
|-------------|----------|-------------|------------|
| Sina Finance | Full time frame support (except 1m) | Primary source for daily, weekly, monthly, and most minute data | `http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData` |
| Tencent Finance | Reliable 1-minute data | Fallback for other frequencies, primary for 1-minute data | Daily: `http://web.ifzq.gtimg.cn/appstock/app/fqkline/get` <br> Minute: `http://ifzq.gtimg.cn/appstock/app/kline/mkline` |

Sources: [Ashare.py:31-47](), [Ashare.py:5-14](), [Ashare.py:17-27]()

## Data Flow and Fallback Mechanism

The data flow and fallback mechanism are implemented in the `get_price` function, which serves as the unified interface for all data requests.

```mermaid
flowchart TD
    subgraph "Entry Point"
        get_price["get_price()"]
    end
    
    subgraph "Time Frame Selection"
        daily["Daily/Weekly/Monthly\n(1d, 1w, 1M)"]
        minute["Minute Intervals\n(1m, 5m, 15m, 30m, 60m)"]
    end
    
    subgraph "Primary Data Sources"
        sina_finance["get_price_sina()\nSina Finance API"]
        tx_minute["get_price_min_tx()\nTencent Finance API"]
    end
    
    subgraph "Fallback Data Sources"
        tx_daily["get_price_day_tx()\nTencent Finance API"]
        tx_minute_fallback["get_price_min_tx()\nTencent Finance API"]
    end
    
    get_price --> daily
    get_price --> minute
    
    daily --> sina_finance
    daily -- "If Sina fails" --> tx_daily
    
    minute -- "If 1m frequency" --> tx_minute
    minute -- "If 5m, 15m, 30m, 60m" --> sina_finance
    sina_finance -- "If Sina fails" --> tx_minute_fallback
```

Title: Fallback Logic Flow in get_price Function

Sources: [Ashare.py:49-60]()

## Implementation Details

### 1. Daily, Weekly, and Monthly Data Retrieval

For daily (`1d`), weekly (`1w`), and monthly (`1M`) frequencies, the system:

1. First attempts to retrieve data from Sina Finance using `get_price_sina`
2. If that fails (exception occurs), falls back to Tencent Finance using `get_price_day_tx`

```mermaid
sequenceDiagram
    participant User
    participant get_price as "get_price()"
    participant get_price_sina as "get_price_sina()"
    participant get_price_day_tx as "get_price_day_tx()"
    participant Sina as "Sina Finance API"
    participant Tencent as "Tencent Finance API"
    
    User->>get_price: Request data with frequency='1d'/'1w'/'1M'
    get_price->>get_price_sina: Try primary source
    get_price_sina->>Sina: HTTP request
    
    alt Sina API successful
        Sina-->>get_price_sina: Return JSON data
        get_price_sina-->>get_price: Return DataFrame
        get_price-->>User: Return DataFrame
    else Sina API fails
        Sina-->>get_price_sina: Error
        get_price_sina-->>get_price: Exception
        get_price->>get_price_day_tx: Try fallback source
        get_price_day_tx->>Tencent: HTTP request
        Tencent-->>get_price_day_tx: Return JSON data
        get_price_day_tx-->>get_price: Return DataFrame
        get_price-->>User: Return DataFrame
    end
```

Title: Fallback Sequence for Daily/Weekly/Monthly Data

Sources: [Ashare.py:53-55]()

### 2. Minute Data Retrieval

For minute data frequencies (`1m`, `5m`, `15m`, `30m`, `60m`), the system has a special case:

1. For 1-minute data (`1m`), only Tencent Finance is used via `get_price_min_tx`
2. For other minute intervals:
   - First attempts to retrieve data from Sina Finance using `get_price_sina`
   - If that fails, falls back to Tencent Finance using `get_price_min_tx`

```mermaid
flowchart TD
    request["get_price(frequency=?m)"]
    
    request --> is_1m{"Is frequency '1m'?"}
    
    is_1m -- "Yes" --> tx_only["Use Tencent only\nget_price_min_tx()"]
    is_1m -- "No" --> try_sina["Try Sina first\nget_price_sina()"]
    
    try_sina --> sina_success{"Sina\nsucceeded?"}
    
    sina_success -- "Yes" --> return_sina["Return Sina data"]
    sina_success -- "No" --> fallback_tx["Fallback to Tencent\nget_price_min_tx()"]
    
    tx_only --> return_data["Return data"]
    return_sina --> return_data
    fallback_tx --> return_data
```

Title: Minute Data Retrieval Decision Logic

Sources: [Ashare.py:57-60]()

## Data Source API Endpoints

### Sina Finance API

The Sina Finance API is accessed through a URL with the following structure:

```
http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData?symbol={code}&scale={ts}&ma=5&datalen={count}
```

Where:
- `code`: Stock symbol (e.g., 'sh000001')
- `ts`: Time scale in minutes (240m for daily, 1200m for weekly, 7200m for monthly)
- `count`: Number of data points to retrieve

The `get_price_sina` function handles the conversion between common time frame names (`1d`, `1w`, `1M`) and their corresponding minute values for the API.

Sources: [Ashare.py:31-47]()

### Tencent Finance API

Tencent Finance offers two different endpoints:

1. **Daily/Weekly/Monthly Data**:
```
http://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={code},{unit},,{end_date},{count},qfq
```

Where:
- `code`: Stock symbol
- `unit`: 'day', 'week', or 'month'
- `end_date`: End date for the data
- `count`: Number of data points
- `qfq`: Forward adjustment flag

2. **Minute Data**:
```
http://ifzq.gtimg.cn/appstock/app/kline/mkline?param={code},m{ts},,{count}
```

Where:
- `code`: Stock symbol
- `ts`: Time scale in minutes (1, 5, 15, 30, 60)
- `count`: Number of data points

Sources: [Ashare.py:5-14](), [Ashare.py:17-27]()

## Data Processing

All three data retrieval functions (`get_price_sina`, `get_price_day_tx`, and `get_price_min_tx`) follow a similar pattern for data processing:

1. Construct the appropriate URL with parameters
2. Send HTTP request and receive JSON response
3. Parse the JSON data
4. Convert to a pandas DataFrame with standardized columns
5. Convert timestamp strings to datetime objects
6. Set the timestamp column as the DataFrame index
7. Ensure all numeric columns have the correct data types

```mermaid
flowchart LR
    subgraph "Data Processing Flow"
        direction TB
        request["HTTP Request"]
        json_parse["JSON Parsing"]
        create_df["Create DataFrame"]
        process_dates["Process Dates"]
        convert_types["Convert Data Types"]
        set_index["Set Time Index"]
    end
    
    request --> json_parse
    json_parse --> create_df
    create_df --> convert_types
    create_df --> process_dates
    process_dates --> set_index
    convert_types --> return["Return Standardized DataFrame"]
    set_index --> return
```

Title: Common Data Processing Workflow in All Data Retrieval Functions

Sources: [Ashare.py:5-47]()

## Unified Interface

The `get_price` function provides a unified interface, abstracting away the details of which data source is used. This design ensures:

1. **Reliability**: If one source fails, another can be used
2. **Transparency**: Users don't need to know which source is being used
3. **Simplicity**: A single function handles all data retrieval needs

This abstraction and fallback mechanism is critical for ensuring the robustness of applications built on the Ashare library, as demonstrated in the demo applications.

Sources: [Ashare.py:49-60]()

---

# Page: Supported Stock Codes and Formats

# Supported Stock Codes and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)

</details>



This document details the stock code formats supported by the Ashare library when retrieving market data. The library is designed to be flexible, supporting multiple common stock code notations used in Chinese stock markets. For information about data frequencies and time frames, see [Data Frequencies and Time Frames](#2.4).

## Supported Formats Overview

The Ashare library accepts multiple stock code formats and handles the conversion internally to ensure compatibility with the underlying data source APIs (Sina Finance and Tencent Finance).

```mermaid
flowchart LR
    subgraph "Input Formats"
        TDX["TongDaXin Format: 
        sh000001, sz399006"]
        THS["Tonghuashun Format:
        sh000001, sz399006"]
        JQ["JoinQuant Format:
        000001.XSHG, 399006.XSHE"]
    end
    
    subgraph "Ashare Internal Processing"
        converter["Code Format Converter
        get_price() function"]
    end
    
    subgraph "API Formats"
        sina["Sina Finance API
        sh000001, sz399006"]
        tencent["Tencent Finance API
        sh000001, sz399006"]
    end
    
    TDX --> converter
    THS --> converter
    JQ --> converter
    
    converter --> sina
    converter --> tencent
```

Sources: [Ashare.py:49-51]()

## Stock Code Format Standards

Ashare supports two primary stock code notation standards:

| Format Type | Example | Description | Common Usage |
|-------------|---------|-------------|-------------|
| Prefix Notation | `sh000001`, `sz399006` | Uses market prefix (`sh` for Shanghai, `sz` for Shenzhen) | TongDaXin, Tonghuashun platforms |
| Suffix Notation | `000001.XSHG`, `399006.XSHE` | Uses market suffix (`.XSHG` for Shanghai, `.XSHE` for Shenzhen) | JoinQuant, quantitative trading platforms |

Sources: [Demo1.py:4-5]()

## Market Code Segments

```mermaid
graph TB
    Root["Chinese Stock Markets"] --> SH["Shanghai Stock Exchange (SSE)"]
    Root --> SZ["Shenzhen Stock Exchange (SZSE)"]
    
    SH --> SH_Main["Main Board
    sh600xxx, sh601xxx, sh603xxx
    600xxx.XSHG, 601xxx.XSHG, 603xxx.XSHG"]
    SH --> SH_Star["STAR Market
    sh688xxx
    688xxx.XSHG"]
    SH --> SH_Index["SSE Indices
    sh000xxx
    000xxx.XSHG"]
    
    SZ --> SZ_Main["Main Board
    sz000xxx
    000xxx.XSHE"]
    SZ --> SZ_SME["SME Board
    sz002xxx
    002xxx.XSHE"]
    SZ --> SZ_ChiNext["ChiNext Board
    sz300xxx
    300xxx.XSHE"]
    SZ --> SZ_Index["SZSE Indices
    sz399xxx
    399xxx.XSHE"]
```

Sources: [Ashare.py:49-52](), [Demo1.py:4-5]()

## Code Format Conversion Process

The Ashare library automatically converts between different notation formats using the logic implemented in the `get_price` function:

```mermaid
flowchart TD
    start["Input Stock Code"] --> check{"Format Check"}
    check -->|"000001.XSHG"| replaceXSHG["Replace .XSHG with empty string"]
    check -->|"399006.XSHE"| replaceXSHE["Replace .XSHE with empty string"]
    check -->|"sh600519" or other| noChange["Keep Original Format"]
    
    replaceXSHG --> addPrefix1["Add 'sh' prefix"]
    replaceXSHE --> addPrefix2["Add 'sz' prefix"]
    
    addPrefix1 --> standardized["Standardized Format for API:
    sh000001, sz399006, etc."]
    addPrefix2 --> standardized
    noChange --> standardized
    
    standardized --> apiCall["Call Data Source API"]
```

Sources: [Ashare.py:49-51]()

## Code Format Examples

The library's flexibility with stock code formats is demonstrated in the following examples:

### Shanghai Stock Exchange

| Description | Prefix Notation | Suffix Notation |
|-------------|----------------|-----------------|
| SSE Composite Index | `sh000001` | `000001.XSHG` |
| A Large-cap Stock (Kweichow Moutai) | `sh600519` | `600519.XSHG` |

### Shenzhen Stock Exchange

| Description | Prefix Notation | Suffix Notation |
|-------------|----------------|-----------------|
| SZSE Component Index | `sz399001` | `399001.XSHE` |
| ChiNext Index | `sz399006` | `399006.XSHE` |

Sources: [Demo1.py:4-17]()

## Using Different Code Formats

The `get_price` function accepts any supported format, as shown in these examples:

### Using Prefix Notation (sh/sz)
```python
# Shanghai Composite Index using prefix notation
df = get_price('sh000001', frequency='1d', count=5)

# Kweichow Moutai using prefix notation
df = get_price('sh600519', frequency='15m', count=5)
```

### Using Suffix Notation (.XSHG/.XSHE)
```python
# Shanghai Composite Index using suffix notation
df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')

# Kweichow Moutai using suffix notation
df = get_price('600519.XSHG', frequency='60m', count=6)
```

Sources: [Demo1.py:7-17](), [Ashare.py:49-51](), [Ashare.py:62-67]()

## Internal Code Handling Process

The code conversion logic in the `get_price` function follows these steps:

1. Accept the input stock code in any supported format
2. Remove `.XSHG` or `.XSHE` suffixes if present
3. Add appropriate prefix based on the removed suffix:
   - Add `sh` prefix if `.XSHG` was present
   - Add `sz` prefix if `.XSHE` was present
4. If the code already has a valid prefix, keep it unchanged
5. Use the standardized format for API calls

Sources: [Ashare.py:49-51]()

## Best Practices

1. **Consistency**: Although the library supports multiple formats, it's recommended to use one format consistently throughout your code.

2. **API Compatibility**: If you're developing extensions that directly interact with the underlying APIs, use the prefix notation format (`sh000001`, `sz399006`) as this is what the data source APIs expect.

3. **Documentation**: When documenting stock codes in your own applications, consider providing both notations to improve clarity, for example: `sh000001 (000001.XSHG)`.

Sources: [Demo1.py:4-5](), [Ashare.py:49-51]()

---

# Page: Data Frequencies and Time Frames

# Data Frequencies and Time Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)

</details>



## Purpose and Scope

This document details the various time frames and data frequencies supported by the Ashare library. It covers how to request stock data at different intervals ranging from 1-minute to monthly data, explains the underlying implementation, and provides guidance on selecting the appropriate frequency for different analysis needs. For information about supported stock codes and formats, see [Supported Stock Codes and Formats](#2.3).

## Supported Time Frames Overview

The Ashare library supports a comprehensive range of time frames, allowing users to retrieve stock data at various intervals to suit different analysis requirements. These time frames can be specified through the `frequency` parameter in the main `get_price()` function.

```mermaid
graph TD
    subgraph "Supported Time Frames"
        A["get_price() Frequency Parameter"]
        B["Minute-level Data"]
        C["Daily/Weekly/Monthly Data"]
        
        A --> B
        A --> C
        
        B --> B1["1m (1-minute)"]
        B --> B2["5m (5-minute)"]
        B --> B3["15m (15-minute)"]
        B --> B4["30m (30-minute)"]
        B --> B5["60m (60-minute)"]
        
        C --> C1["1d (Daily)"]
        C --> C2["1w (Weekly)"]
        C --> C3["1M (Monthly)"]
    end
```

Sources: [Ashare.py:49-60]()

## Implementation Architecture

The `get_price()` function serves as the unified interface to retrieve data at different frequencies. Internally, it routes the request to specialized functions based on the requested frequency and data availability.

```mermaid
flowchart TD
    subgraph "User Interface"
        get_price["get_price()
        frequency parameter"]
    end
    
    subgraph "Internal Routing"
        decision1{"frequency
        type?"}
        
        get_price --> decision1
        
        decision1 -->|"1d, 1w, 1M"| daily_path["Daily/Weekly/Monthly Path"]
        decision1 -->|"1m, 5m, 15m, 30m, 60m"| minute_path["Minute-level Path"]
        
        daily_path --> sina_daily["get_price_sina()"]
        daily_path --> |"fallback"| tx_daily["get_price_day_tx()"]
        
        minute_path --> minute_decision{"1m data?"}
        minute_decision -->|"Yes"| tx_minute["get_price_min_tx()"]
        minute_decision -->|"No"| sina_minute["get_price_sina()"]
        sina_minute -->|"fallback"| tx_minute
    end
    
    subgraph "Data Sources"
        sina_daily --> sina_api["Sina Finance API"]
        sina_minute --> sina_api
        tx_daily --> tencent_api["Tencent Finance API"]
        tx_minute --> tencent_api
    end
```

Sources: [Ashare.py:49-60](), [Ashare.py:4-14](), [Ashare.py:17-27](), [Ashare.py:31-47]()

## Daily, Weekly, and Monthly Data

### Specifications

Ashare supports longer time frame data for trend analysis and long-term investment strategies:

| Frequency Parameter | Description | Internal Mapping (Sina) | Primary Source | Fallback Source |
|---------------------|-------------|-------------------------|----------------|-----------------|
| `'1d'` | Daily data | `'240m'` | Sina Finance | Tencent Finance |
| `'1w'` | Weekly data | `'1200m'` | Sina Finance | Tencent Finance |
| `'1M'` | Monthly data | `'7200m'` | Sina Finance | Tencent Finance |

### Implementation Details

For daily, weekly, and monthly data, the system:

1. First attempts to retrieve data from Sina Finance API
2. Falls back to Tencent Finance if Sina fails
3. Allows specification of end date for historical data retrieval
4. Supports count parameter to specify how many records to retrieve

The Sina API internally represents these longer time frames as minute equivalents:
- Daily (1d) = 240 minutes (trading day)
- Weekly (1w) = 1200 minutes
- Monthly (1M) = 7200 minutes

Sources: [Ashare.py:5-14](), [Ashare.py:31-38](), [Ashare.py:53-55]()

## Minute-level Data

### Specifications

Ashare supports various minute-level frequencies for intraday trading and short-term analysis:

| Frequency Parameter | Description | Data Source Priority |
|---------------------|-------------|----------------------|
| `'1m'` | 1-minute data | Tencent Finance only |
| `'5m'` | 5-minute data | Sina Finance (primary), Tencent Finance (fallback) |
| `'15m'` | 15-minute data | Sina Finance (primary), Tencent Finance (fallback) |
| `'30m'` | 30-minute data | Sina Finance (primary), Tencent Finance (fallback) |
| `'60m'` | 60-minute data | Sina Finance (primary), Tencent Finance (fallback) |

### Implementation Details

For minute-level data, the system:

1. For 1-minute data, uses only Tencent Finance API
2. For other minute frequencies (5m, 15m, 30m, 60m):
   - First attempts to retrieve from Sina Finance API
   - Falls back to Tencent Finance if Sina fails
3. Does not support historical end dates for minute data; retrieves from current time backward
4. Uses the count parameter to determine how many records to retrieve

```mermaid
flowchart LR
    subgraph "User Request"
        freq["frequency parameter"]
    end
    
    subgraph "Minute Data Handler Logic"
        decision{"Is 1m data?"}
        freq --> decision
        
        decision -->|"Yes"| tencent["Direct to Tencent API
        get_price_min_tx()"]
        
        decision -->|"No (5m, 15m, 30m, 60m)"| try_sina["Try Sina API
        get_price_sina()"]
        
        try_sina -->|"Success"| return_sina["Return Sina Data"]
        try_sina -->|"Failure"| fallback["Fallback to Tencent
        get_price_min_tx()"]
    end
```

Sources: [Ashare.py:17-27](), [Ashare.py:57-60]()

## Data Source and Frequency Mapping

The Ashare library intelligently maps user-friendly frequency parameters to the appropriate API calls:

```mermaid
graph TD
    subgraph "User Interface"
        get_price["get_price() function"]
        freq_param["Frequency Parameter:
        1m, 5m, 15m, 30m, 60m,
        1d, 1w, 1M"]
    end
    
    subgraph "API Mappings"
        sina["Sina Finance API"]
        tencent["Tencent Finance API"]
        
        sina_map["Sina Internal Mapping:
        1d → 240m
        1w → 1200m
        1M → 7200m"]
        
        tencent_map["Tencent Internal Mapping:
        1d → day
        1w → week
        1M → month"]
    end
    
    get_price --> freq_param
    freq_param --> sina
    freq_param --> tencent
    
    sina --> sina_map
    tencent --> tencent_map
```

Sources: [Ashare.py:6](), [Ashare.py:32]()

## Usage Examples

### Daily Data Retrieval

```python
# Get 5 days of daily data for the Shanghai Composite Index
df = get_price('sh000001', frequency='1d', count=5)

# Get 5 days of daily data ending on April 30, 2021
df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')
```

### Minute Data Retrieval

```python
# Get 5 periods of 15-minute data for Kweichow Moutai
df = get_price('sh600519', frequency='15m', count=5)

# Get 6 periods of 60-minute data for Kweichow Moutai
df = get_price('600519.XSHG', frequency='60m', count=6)
```

Sources: [Demo1.py:7-17]()

## Limitations and Considerations

1. **Historical Data Limitations**:
   - End date specification is fully supported for daily, weekly, and monthly data
   - Minute-level data can only be retrieved from the current time backward
   - Retrieval count may need adjustment to account for non-trading days

2. **Data Source Differences**:
   - 1-minute data is only available from Tencent Finance API
   - Other frequencies use Sina Finance as the primary source with Tencent as fallback
   - Data consistency between sources may vary slightly

3. **API Reliability**:
   - External APIs may have rate limits or occasional downtime
   - The fallback mechanism helps ensure data availability but may return slightly different results

4. **Performance Considerations**:
   - Higher frequency data (especially 1-minute) involves larger data volumes
   - Consider using larger timeframes when detailed granularity is not required
   - For very long historical periods, retrieving in batches may be more efficient

Sources: [Ashare.py:49-60]()

## Time Frame Selection Guidance

When choosing a time frame for analysis, consider:

| Time Frame | Typical Use Cases | Advantages | Limitations |
|------------|-------------------|------------|-------------|
| 1-minute | High-frequency trading, Immediate market reactions | Highest granularity, Real-time signals | Noise, Limited historical data |
| 5,15-minute | Day trading, Short-term trends | Good balance of detail and signal clarity | Still contains some market noise |
| 30,60-minute | Intraday pattern analysis, Swing trading | Filters out some noise, Clearer patterns | May miss quick intraday movements |
| Daily | Medium-term trends, Traditional technical analysis | Standard for most indicators, Less noise | Cannot detect intraday opportunities |
| Weekly, Monthly | Long-term investments, Macro trend analysis | Clear major trend signals, Less false signals | Slower response to market changes |

Sources: [Ashare.py:53-60]()

---

# Page: Technical Analysis with MyTT

# Technical Analysis with MyTT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



MyTT (My Technical Tools) is a Python library for technical analysis of stock market data, providing a comprehensive set of functions to calculate common technical indicators used in financial trading. It works in conjunction with the Ashare data retrieval module to analyze stock price data and generate actionable insights. For information about retrieving stock data, see [Ashare Library](#2).

## Library Overview

MyTT implements a hierarchical structure of functions organized into three logical layers, with each higher level building upon the functions provided by lower levels. This design enables both simplicity for common use cases and flexibility for advanced applications.

```mermaid
flowchart TD
    subgraph "MyTT Function Hierarchy"
        direction TB
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application Functions"]
        L2["Level 2: Technical Indicators"]
        
        L0 --> L1
        L0 --> L2
        L1 --> L2
    end
    
    subgraph "Level 0 Examples"
        MA["MA() - Moving Average"]
        EMA["EMA() - Exponential Moving Average"]
        REF["REF() - Reference/Shift Values"]
        SUM["SUM() - Summation"]
    end
    
    subgraph "Level 1 Examples"
        CROSS["CROSS() - Price Crossing"]
        COUNT["COUNT() - Condition Counting"]
        EVERY["EVERY() - Condition Check"]
    end
    
    subgraph "Level 2 Examples"
        MACD["MACD() - Moving Average Convergence Divergence"]
        KDJ["KDJ() - Stochastic Oscillator"]
        BOLL["BOLL() - Bollinger Bands"]
    end
    
    L0 --> Level0["Level 0 Examples"]
    L1 --> Level1["Level 1 Examples"]
    L2 --> Level2["Level 2 Examples"]
    
    Level0 --- MA & EMA & REF & SUM
    Level1 --- CROSS & COUNT & EVERY
    Level2 --- MACD & KDJ & BOLL
```

Sources: [MyTT.py:7-183]()

## Function Layer Architecture

### Core Utility Functions (Level 0)

These are the fundamental building blocks used to construct more complex indicators. They perform basic mathematical and data manipulation operations on price series.

| Function | Description | Example Usage |
|----------|-------------|---------------|
| `MA(S, N)` | Moving average of series S over N periods | `MA(CLOSE, 5)` for 5-day moving average |
| `EMA(S, N)` | Exponential moving average | `EMA(CLOSE, 12)` for 12-day EMA |
| `REF(S, N)` | References value N periods ago | `REF(CLOSE, 1)` for previous close |
| `SUM(S, N)` | Sum of values over N periods | `SUM(VOL, 5)` for 5-day volume sum |
| `HHV(S, N)` | Highest value over N periods | `HHV(HIGH, 10)` for 10-day high |
| `LLV(S, N)` | Lowest value over N periods | `LLV(LOW, 10)` for 10-day low |
| `STD(S, N)` | Standard deviation over N periods | `STD(CLOSE, 20)` for price volatility |
| `DIFF(S, N)` | Difference between current and past value | `DIFF(CLOSE)` for daily price change |

Sources: [MyTT.py:7-54]()

### Application Functions (Level 1)

These functions implement common technical analysis logic using the core utility functions as building blocks. They handle conditional logic and pattern recognition.

| Function | Description | Example Usage |
|----------|-------------|---------------|
| `CROSS(S1, S2)` | Detects when one series crosses above another | `CROSS(MA(CLOSE,5), MA(CLOSE,10))` for golden cross |
| `COUNT(S_BOOL, N)` | Counts how many times a condition is true | `COUNT(CLOSE>OPEN, 10)` counts positive days |
| `EVERY(S_BOOL, N)` | Tests if condition is true for all N periods | `EVERY(CLOSE>OPEN, 3)` checks for 3 up days |
| `EXIST(S_BOOL, N)` | Tests if condition is true at least once | `EXIST(CLOSE>3000, 5)` checks price threshold |
| `BARSLAST(S_BOOL)` | Periods since condition last occurred | `BARSLAST(CLOSE/REF(CLOSE)>=1.1)` days since 10% rise |

Sources: [MyTT.py:56-83]()

### Technical Indicators (Level 2)

These functions implement complete technical indicators used by traders to analyze market trends, momentum, and volatility.

```mermaid
graph TD
    subgraph "Technical Indicators Categories"
        Trend["Trend Indicators"]
        Momentum["Momentum Indicators"]
        Volatility["Volatility Indicators"]
        Volume["Volume Indicators"]
    end
    
    Trend --> MACD["MACD()"]
    Trend --> BBI["BBI()"]
    Trend --> DMA["DMA()"]
    
    Momentum --> RSI["RSI()"]
    Momentum --> KDJ["KDJ()"]
    Momentum --> ROC["ROC()"]
    Momentum --> MTM["MTM()"]
    
    Volatility --> BOLL["BOLL()"]
    Volatility --> ATR["ATR()"]
    
    Volume --> VR["VR()"]
    Volume --> EMV["EMV()"]
    
    MACD --> MACDDesc["Moving Average Convergence Divergence"]
    BOLL --> BOLLDesc["Bollinger Bands"]
    RSI --> RSIDesc["Relative Strength Index"]
    KDJ --> KDJDesc["Stochastic Oscillator"]
```

Sources: [MyTT.py:86-183]()

#### Common Technical Indicators

| Indicator | Function | Parameters | Description |
|-----------|----------|------------|-------------|
| MACD | `MACD(CLOSE, SHORT, LONG, M)` | SHORT=12, LONG=26, M=9 | Moving Average Convergence Divergence |
| Bollinger Bands | `BOLL(CLOSE, N, P)` | N=20, P=2 | Price volatility bands |
| RSI | `RSI(CLOSE, N)` | N=24 | Relative Strength Index |
| KDJ | `KDJ(CLOSE, HIGH, LOW, N, M1, M2)` | N=9, M1=3, M2=3 | Stochastic oscillator |
| DMI | `DMI(CLOSE, HIGH, LOW, M1, M2)` | M1=14, M2=6 | Directional Movement Index |
| CCI | `CCI(CLOSE, HIGH, LOW, N)` | N=14 | Commodity Channel Index |
| BIAS | `BIAS(CLOSE, L1, L2, L3)` | L1=6, L2=12, L3=24 | Bias ratio/deviation |

Sources: [MyTT.py:87-183]()

## Integration with Ashare

The MyTT library is designed to work seamlessly with data retrieved through the Ashare module. The typical workflow involves:

1. Retrieving price data using Ashare's `get_price()` function
2. Extracting price series (OPEN, HIGH, LOW, CLOSE) from the DataFrame
3. Applying MyTT technical indicators to these series
4. Analyzing or visualizing the results

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Ashare as "Ashare Module"
    participant MyTT as "MyTT Module"
    participant Visual as "Visualization (matplotlib)"
    
    App->>Ashare: Call get_price()
    Ashare-->>App: Return DataFrame with price data
    App->>App: Extract OHLC series
    App->>MyTT: Calculate technical indicators
    MyTT-->>App: Return indicator values
    App->>Visual: Plot price and indicators
    Visual-->>App: Display chart
```

Sources: [Demo2.py:2-3](), [Demo2.py:8-17]()

## Usage Example

The following example illustrates how to use MyTT with Ashare to calculate and visualize Bollinger Bands for the Shanghai Composite Index:

1. Import required modules:
```python
from Ashare import *
from MyTT import *
```

2. Retrieve stock data using Ashare:
```python
df = get_price('000001.XSHG', frequency='1d', count=120)
```

3. Extract price series:
```python
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values
```

4. Calculate technical indicators using MyTT:
```python
MA5 = MA(CLOSE, 5)                # 5-day moving average
MA10 = MA(CLOSE, 10)              # 10-day moving average
up, mid, lower = BOLL(CLOSE)      # Bollinger Bands
```

5. Visualize results (using matplotlib):
```python
import matplotlib.pyplot as plt
plt.figure(figsize=(15, 8))
plt.plot(CLOSE, label='SHZS')
plt.plot(up, label='UP')
plt.plot(mid, label='MID')
plt.plot(lower, label='LOW')
plt.legend()
plt.grid()
plt.show()
```

Sources: [Demo2.py:2-27]()

## Implementation Details

The MyTT library provides a clean implementation of technical indicators that mirrors the syntax used in popular Chinese trading platforms like TongDaXin and TongHuaShun. This familiar syntax makes it easier for traders transitioning from these platforms to Python-based analysis.

Key implementation principles:

1. **Vectorized operations**: Leverages NumPy and pandas for efficient calculations on entire price series
2. **Consistent parameter interfaces**: Similar parameter order and naming across indicators
3. **Default parameters**: Sensible defaults for common indicators based on standard practice
4. **Precision control**: Rounding function `RD()` to maintain consistent decimal precision

Sources: [MyTT.py:1-4](), [MyTT.py:185-185]()

## Performance Considerations

Some technical indicators require a minimum amount of historical data to produce accurate results:

| Function | Minimum Recommended Data Points |
|----------|--------------------------------|
| EMA | 4 × N periods (e.g., 48 data points for EMA(12)) |
| SMA | 120 periods for optimal precision |

The library documentation notes that at least 120 periods of data are recommended for accurate calculations of exponential averages. When working with indicators that use these functions (like MACD), ensure you retrieve sufficient historical data.

Sources: [MyTT.py:38-44]()

## See Also

- [Ashare Library](#2) - For details on retrieving stock market data
- [Technical Indicators](#3.3) - For in-depth documentation of individual indicators
- [Technical Analysis and Visualization (Demo2)](#4.2) - For practical examples of using MyTT

---

# Page: Core Utility Functions

# Core Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



This page documents the Level 0 core utility functions in the MyTT.py module of the Ashare repository. These fundamental functions serve as building blocks for the higher-level application functions and technical indicators. For information about application-level functions, see [Application-Level Functions](#3.2), and for technical indicators, see [Technical Indicators](#3.3).

## Overview

The core utility functions provide essential mathematical and data manipulation capabilities that are specifically designed for financial time series data. They form the foundation of the technical analysis library, enabling the implementation of more complex indicators with minimal code.

```mermaid
flowchart TD
    subgraph "MyTT Module Structure"
        direction TB
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application Functions"]
        L2["Level 2: Technical Indicators"]
        
        L0 -->|"Provides foundational operations"| L1
        L0 -->|"Used directly"| L2
        L1 -->|"Enhances"| L2
    end
```

Sources: [MyTT.py:7-55]()

## Function Categories

The core utility functions can be categorized based on their primary purposes:

```mermaid
flowchart LR
    subgraph "Core Utility Functions"
        direction TB
        Basic["Basic Operations"]
        Moving["Moving Calculations"]
        Statistical["Statistical Functions"]
        Manipulation["Series Manipulation"]
        Regression["Regression Analysis"]
    end
    
    Basic -->|"Includes"| RD["RD()\nRET()\nABS()\nMAX()\nMIN()\nIF()"]
    Moving -->|"Includes"| MA["MA()\nEMA()\nSMA()"]
    Statistical -->|"Includes"| STATS["STD()\nSUM()\nAVEDEV()"]
    Manipulation -->|"Includes"| MANIP["REF()\nDIFF()\nHHV()\nLLV()"]
    Regression -->|"Includes"| REG["SLOPE()"]
```

Sources: [MyTT.py:7-55]()

## Basic Operations

These functions provide fundamental mathematical operations that work with NumPy arrays and pandas Series.

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `RD(N, D=3)` | Rounds numbers to D decimal places | N: value to round<br>D: decimal places (default 3) | Rounded value |
| `RET(S, N=1)` | Returns the Nth value from the end of sequence | S: sequence<br>N: position from end (default 1) | Single value |
| `ABS(S)` | Returns absolute value of elements | S: sequence | Sequence of absolute values |
| `MAX(S1, S2)` | Element-wise maximum of two sequences | S1, S2: sequences | Sequence of maximum values |
| `MIN(S1, S2)` | Element-wise minimum of two sequences | S1, S2: sequences | Sequence of minimum values |
| `IF(S_BOOL, S_TRUE, S_FALSE)` | Conditional selection based on boolean sequence | S_BOOL: boolean condition<br>S_TRUE: values if true<br>S_FALSE: values if false | Conditional sequence |

Sources: [MyTT.py:8-12](), [MyTT.py:26-27]()

## Moving Calculations

These functions compute various types of moving averages, which are fundamental to many technical indicators.

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `MA(S, N)` | Simple moving average over N periods | S: sequence<br>N: period | Moving average sequence |
| `EMA(S, N)` | Exponential moving average | S: sequence<br>N: period | EMA sequence |
| `SMA(S, N, M=1)` | Chinese-style smoothed moving average | S: sequence<br>N: period<br>M: smoothing factor (default 1) | SMA sequence |

Sources: [MyTT.py:14-15](), [MyTT.py:38-44]()

### Implementation Notes for Moving Averages

- **MA**: Implemented using pandas rolling window functionality
- **EMA**: Uses pandas exponential weighted moving average with `adjust=False`
- **SMA**: Special Chinese-style implementation that uses a recursive formula:
  ```
  SMA[i] = (M * S[i] + (N - M) * SMA[i-1]) / N
  ```

## Statistical Functions

These functions provide statistical calculations commonly used in technical analysis.

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `STD(S, N)` | Standard deviation over N periods | S: sequence<br>N: period | Sequence of standard deviations |
| `SUM(S, N)` | Rolling sum over N periods | S: sequence<br>N: period | Sequence of rolling sums |
| `AVEDEV(S, N)` | Average absolute deviation | S: sequence<br>N: period | Sequence of avg. absolute deviations |

Sources: [MyTT.py:23-24](), [MyTT.py:29-30](), [MyTT.py:46-48]()

## Series Manipulation

These functions manipulate time series data in ways that are particularly useful for technical analysis.

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `REF(S, N=1)` | Shifts sequence by N positions (lookback) | S: sequence<br>N: shift value (default 1) | Shifted sequence |
| `DIFF(S, N=1)` | Difference between current and N-periods ago | S: sequence<br>N: difference period (default 1) | Sequence of differences |
| `HHV(S, N)` | Highest value over past N periods | S: sequence<br>N: period | Sequence of highest values |
| `LLV(S, N)` | Lowest value over past N periods | S: sequence<br>N: period | Sequence of lowest values |

Sources: [MyTT.py:17-21](), [MyTT.py:32-36]()

## Regression Analysis

These functions perform linear regression analysis on time series data.

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `SLOPE(S, N, RS=False)` | Linear regression slope over N periods | S: sequence<br>N: period<br>RS: return full regression sequence (default False) | Slope or (Slope, Regression Line) |

Sources: [MyTT.py:50-53]()

## Function Dependencies

The core utility functions operate at the lowest level of the MyTT module and depend primarily on NumPy and pandas. This diagram illustrates the primary dependencies:

```mermaid
flowchart TD
    subgraph "External Libraries"
        numpy["numpy"]
        pandas["pandas"]
    end
    
    subgraph "Core Utility Functions"
        Basic["Basic Operations"]
        Moving["Moving Calculations"]
        Statistical["Statistical Functions"]
        Manipulation["Series Manipulation"]
        Regression["Regression Analysis"]
    end
    
    numpy -->|"Provides array operations"| Basic
    numpy -->|"Provides math functions"| Statistical
    numpy -->|"Provides polyfit/polyval"| Regression
    pandas -->|"Provides Series.rolling()"| Moving
    pandas -->|"Provides Series.shift()"| Manipulation
    pandas -->|"Provides Series.diff()"| Manipulation
    pandas -->|"Provides statistical methods"| Statistical
```

Sources: [MyTT.py:5](), [MyTT.py:7-55]()

## Usage in Higher-Level Functions

The core utility functions are combined to create application functions (Level 1) and technical indicators (Level 2). Here's an example of how core functions are used to build the MACD indicator:

```mermaid
flowchart TD
    subgraph "MACD Indicator Implementation"
        direction TB
        
        EMA1["EMA(CLOSE, SHORT)"]
        EMA2["EMA(CLOSE, LONG)"]
        DIF["DIF = EMA1 - EMA2"]
        DEA["DEA = EMA(DIF, M)"]
        MACD["MACD = (DIF - DEA) * 2"]
        RD1["RD(DIF)"]
        RD2["RD(DEA)"]
        RD3["RD(MACD)"]
        
        EMA1 & EMA2 --> DIF
        DIF --> DEA
        DIF & DEA --> MACD
        DIF --> RD1
        DEA --> RD2
        MACD --> RD3
    end
```

Sources: [MyTT.py:87-90]()

## Performance Considerations

When using these core functions, it's important to consider their performance characteristics:

1. **EMA**: Requires at least 4*N periods for accuracy (recommended 120+ periods)
2. **SMA**: Chinese-style implementation needs at least 120 periods for precision
3. **SLOPE**: Uses polynomial fitting which can be computationally intensive for large datasets

Sources: [MyTT.py:38-39](), [MyTT.py:41-42](), [MyTT.py:50-53]()

## Implementation Details

Most core functions are implemented as thin wrappers around pandas and NumPy functionality, which ensures both efficiency and accuracy. For example:

- `MA`, `STD`, `SUM`, `HHV`, and `LLV` use pandas' rolling window functions
- `REF` and `DIFF` use pandas' shift and diff methods
- `EMA` uses pandas' exponential weighted moving average
- `IF` uses NumPy's where function
- `SLOPE` uses NumPy's polyfit and polyval functions

This approach leverages the optimized implementations provided by these libraries while providing a simplified interface tailored for technical analysis.

Sources: [MyTT.py:7-55]()

## Relationship with Indicators

The following diagram shows how core utility functions are used in selected technical indicators:

```mermaid
flowchart LR
    subgraph "Core Utility Functions"
        MA["MA()"]
        EMA["EMA()"]
        STD["STD()"]
        HHV["HHV()"]
        LLV["LLV()"]
        REF["REF()"]
        MAX["MAX()"]
        ABS["ABS()"]
        SUM["SUM()"]
    end
    
    subgraph "Technical Indicators"
        MACD["MACD()"]
        BOLL["BOLL()"]
        KDJ["KDJ()"]
        RSI["RSI()"]
        ATR["ATR()"]
    end
    
    EMA -->|"Used by"| MACD
    MA -->|"Used by"| BOLL
    STD -->|"Used by"| BOLL
    HHV & LLV -->|"Used by"| KDJ
    EMA -->|"Used by"| KDJ
    MAX & ABS & SUM -->|"Used by"| RSI
    REF -->|"Used by"| RSI
    MAX & ABS -->|"Used by"| ATR
    REF -->|"Used by"| ATR
    MA -->|"Used by"| ATR
```

Sources: [MyTT.py:87-129]()

---

# Page: Application-Level Functions

# Application-Level Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MyTT.py](MyTT.py)

</details>



## Overview

This page documents the Application-Level Functions (Level 1) in the MyTT technical analysis library. These functions form a critical middle layer that bridges the core utility functions and the higher-level technical indicators. For information about core utility functions, see [Core Utility Functions](#3.1), and for technical indicators built upon these application functions, see [Technical Indicators](#3.3).

Application-Level functions provide common operations used in technical analysis of stock market data, such as detecting crossovers, counting occurrences of conditions, and identifying patterns over specific time periods.

Sources: [MyTT.py:56-83]()

## Function Layer Architecture

The diagram below illustrates where Application-Level Functions sit in the MyTT module's architecture:

```mermaid
flowchart TD
    subgraph "MyTT.py Module"
        direction TB
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application-Level Functions"]
        L2["Level 2: Technical Indicators"]
        
        L0 -->|"Provides fundamental operations"| L1
        L1 -->|"Provides pattern detection"| L2
        L0 -->|"Also used directly"| L2
    end
    
    subgraph "External Usage"
        Demo2["Demo2.py"]
    end
    
    L1 -.->|"Can be used directly"| Demo2
    L2 -->|"Most commonly used"| Demo2
```

Sources: [MyTT.py:7-183]()

## Application-Level Functions Overview

The table below summarizes all available application-level functions in the MyTT module:

| Function | Purpose | Implementation | Input Parameters |
|----------|---------|----------------|------------------|
| `COUNT` | Count days satisfying a condition | Sums boolean values | Condition (boolean series), period (N) |
| `EVERY` | Check if condition is true for all days | Compares sum with period | Condition (boolean series), period (N) |
| `LAST` | Check if condition was true from A to B days ago | Checks sum of slice | Condition (boolean series), days A, days B |
| `EXIST` | Check if condition was true at least once | Checks if sum > 0 | Condition (boolean series), period (N) |
| `BARSLAST` | Find bars since condition last occurred | Finds last true index | Condition (boolean series) |
| `FORCAST` | Predict next value using linear regression | Uses SLOPE with extension | Series (S), period (N) |
| `CROSS` | Detect when one series crosses another | Compares consecutive days | Series 1 (S1), Series 2 (S2) |

Sources: [MyTT.py:57-82]()

## Detailed Function Documentation

### COUNT Function

The `COUNT` function calculates how many times a specified condition is true over the last N periods.

```
COUNT(S_BOOL, N)
```

**Parameters:**
- `S_BOOL`: Boolean series (e.g., `CLOSE > OPEN`)
- `N`: Number of periods to look back

**Implementation:**
- Uses the `SUM` core function to sum boolean values 
- Each True value counts as 1, False as 0

**Usage Example:**
Count the number of days with positive returns in the last 5 days: `COUNT(CLOSE > REF(CLOSE,1), 5)`

Sources: [MyTT.py:57-58]()

### EVERY Function

The `EVERY` function checks if a condition is true for all periods in the specified range.

```
EVERY(S_BOOL, N)
```

**Parameters:**
- `S_BOOL`: Boolean series (e.g., `CLOSE > MA(CLOSE, 20)`)
- `N`: Number of periods to check

**Implementation:**
- Sums the boolean values over N periods
- Returns True only if the sum equals N (condition was true every time)

**Usage Example:**
Check if price closed above its opening value for all of the last 3 days: `EVERY(CLOSE > OPEN, 3)`

Sources: [MyTT.py:60-62]()

### LAST Function

The `LAST` function checks if a condition was true for all periods from A days ago to B days ago.

```
LAST(S_BOOL, A, B)
```

**Parameters:**
- `S_BOOL`: Boolean series
- `A`: Start of the period (days ago)
- `B`: End of the period (days ago)

**Implementation:**
- Extracts a slice of the boolean series from -A to -B
- Checks if the sum of this slice equals the length of the slice

**Usage Example:**
Check if prices were rising from 5 days ago to 3 days ago: `LAST(CLOSE > REF(CLOSE,1), 5, 3)`

Sources: [MyTT.py:64-66]()

### EXIST Function

The `EXIST` function checks if a condition was true at least once during the specified period.

```
EXIST(S_BOOL, N=5)
```

**Parameters:**
- `S_BOOL`: Boolean series
- `N`: Number of periods to check (default is 5)

**Implementation:**
- Uses the `SUM` function to count occurrences
- Returns True if the sum is greater than zero

**Usage Example:**
Check if price exceeded 100 at least once in the last 10 days: `EXIST(CLOSE > 100, 10)`

Sources: [MyTT.py:68-70]()

### BARSLAST Function

The `BARSLAST` function calculates the number of bars since a condition was last true.

```
BARSLAST(S_BOOL)
```

**Parameters:**
- `S_BOOL`: Boolean series

**Implementation:**
- Uses `np.argwhere` to find indices where condition is true
- Returns the number of bars since the last occurrence

**Usage Example:**
Find how many days since the last time price increased by 10% or more: `BARSLAST(CLOSE/REF(CLOSE,1) >= 1.1)`

Sources: [MyTT.py:72-74]()

### FORCAST Function

The `FORCAST` function predicts the next value in a sequence using linear regression.

```
FORCAST(S, N)
```

**Parameters:**
- `S`: Data series
- `N`: Number of periods for regression calculation

**Implementation:**
- Uses the `SLOPE` function with `RS=True` to get both slope and regression line
- Extends the regression line to predict the next value

**Usage Example:**
Predict tomorrow's price based on the last 20 days: `FORCAST(CLOSE, 20)`

Sources: [MyTT.py:76-78]()

### CROSS Function

The `CROSS` function detects when one series crosses above another.

```
CROSS(S1, S2)
```

**Parameters:**
- `S1`: First series
- `S2`: Second series

**Implementation:**
- Compares the series to create a boolean sequence
- Checks if yesterday's value was False and today's is True

**Usage Example:**
Detect when a short-term moving average crosses above a long-term moving average: `CROSS(MA(CLOSE,5), MA(CLOSE,10))`

Sources: [MyTT.py:80-82]()

## Integration with Technical Analysis Workflow

The following diagram shows how Application-Level Functions fit into the typical technical analysis workflow:

```mermaid
graph TD
    subgraph "Data Input"
        CLOSE["CLOSE Prices"]
        HIGH["HIGH Prices"]
        LOW["LOW Prices"]
        OPEN["OPEN Prices"]
    end
    
    subgraph "Core Functions (Level 0)"
        MA["MA - Moving Average"]
        EMA["EMA - Exponential MA"]
        REF["REF - Previous Values"]
        HHV["HHV - Highest Value"]
        LLV["LLV - Lowest Value"]
    end
    
    subgraph "Application Functions (Level 1)"
        CROSS["CROSS - Series Crossover"]
        COUNT["COUNT - Condition Counter"]
        EVERY["EVERY - All True Check"]
        EXIST["EXIST - Any True Check"]
        BARSLAST["BARSLAST - Bars Since"]
        FORCAST["FORCAST - Prediction"]
    end
    
    subgraph "Technical Indicators (Level 2)"
        MACD["MACD"]
        KDJ["KDJ"]
        BOLL["Bollinger Bands"]
        RSI["RSI"]
    end
    
    CLOSE --> MA & EMA & REF
    HIGH --> HHV
    LOW --> LLV
    
    MA & EMA --> CROSS
    REF --> COUNT & EVERY & EXIST & BARSLAST
    
    CROSS --> MACD
    COUNT --> KDJ & RSI
    EVERY & EXIST --> BOLL
    FORCAST --> RSI
```

Sources: [MyTT.py:7-183]()

## Common Usage Patterns

Application-Level functions are typically used in three key scenarios:

1. **Condition Testing**: Using `COUNT`, `EVERY`, and `EXIST` to test if market conditions meet certain criteria
2. **Signal Generation**: Using `CROSS` to generate buy/sell signals
3. **Pattern Recognition**: Using `LAST` and `BARSLAST` to identify chart patterns

The example below demonstrates how to use application functions to create a simple trend-following signal:

```python
# Creating a simple trend-following system
uptrend = CLOSE > MA(CLOSE, 20)  # Price above 20-day MA indicates uptrend
strong_momentum = COUNT(CLOSE > REF(CLOSE, 1), 5) >= 3  # 3 or more up days in last 5
buy_signal = CROSS(MA(CLOSE, 5), MA(CLOSE, 20))  # Short-term MA crosses above long-term MA

# Combined signal
entry_condition = uptrend & strong_momentum & buy_signal
```

Sources: [MyTT.py:57-82]()

## Application Functions as Building Blocks

The following table shows how Level 2 Technical Indicators utilize Level 1 Application Functions:

| Technical Indicator | Application Functions Used | Usage Pattern |
|---------------------|---------------------------|---------------|
| PSY | `COUNT` | Counts price rises over N periods |
| MACD | (uses Level 0 directly) | - |
| KDJ | (uses Level 0 directly) | - |
| DMI | `IF` (Level 0), could use `COUNT` | Directional movement calculation |
| TRIX | (uses Level 0 directly) | - |
| BOLL | (uses Level 0 directly) | - |

Sources: [MyTT.py:86-183]()

## Extending Application-Level Functions

When implementing custom technical analysis strategies, you can build upon the existing application-level functions. Here's an example approach for creating a custom function:

```mermaid
flowchart LR
    subgraph "Custom Function Implementation"
        A["Identify Pattern"]
        B["Select Core/App Functions"]
        C["Combine Functions"]
        D["Test & Optimize"]
    end
    
    A --> B --> C --> D
```

**Example:** Creating a function to detect a "three white soldiers" pattern:

```python
def THREE_WHITE_SOLDIERS(OPEN, CLOSE, threshold=0.7):
    # Three consecutive rising days
    rising_days = CLOSE > OPEN  # Bullish candles
    three_rising = COUNT(rising_days, 3) == 3  # All 3 recent days are bullish
    
    # Strong closes near the high of each day
    strong_closes = (CLOSE - OPEN) / (HIGH - LOW) > threshold
    three_strong = COUNT(strong_closes, 3) >= 2  # At least 2 of 3 are strong
    
    # Current close higher than previous
    higher_closes = CLOSE > REF(CLOSE, 1)
    three_higher = COUNT(higher_closes, 3) == 3
    
    return three_rising & three_strong & three_higher
```

Sources: [MyTT.py:57-82]()

## Summary

Application-Level Functions provide essential tools for pattern detection and condition evaluation in technical analysis. They serve as a bridge between the foundational utility functions and the more complex technical indicators. By understanding and effectively using these functions, you can:

1. Detect important market conditions and signals
2. Create custom trading strategies
3. Enhance existing technical indicators
4. Implement pattern recognition systems

The modular design of the MyTT library makes these functions easy to use either directly or as building blocks for more complex indicators.

Sources: [MyTT.py:56-83]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



This page documents the technical indicators provided by the MyTT module in the Ashare repository. These indicators represent the highest level (Level 2) of functions built on top of the core utility functions and application-level functions. For information about the core utility functions, see [Core Utility Functions](#3.1), and for information about application-level functions, see [Application-Level Functions](#3.2).

## Indicator Architecture

Technical indicators in the MyTT module are organized in a hierarchical structure where higher-level functions build on lower-level ones.

```mermaid
flowchart TD
    subgraph "Level 0: Core Utility Functions"
        MA["MA() - Moving Average"]
        STD["STD() - Standard Deviation"]
        SUM["SUM() - Summation"]
        REF["REF() - Reference"]
        EMA["EMA() - Exponential MA"]
        HHV["HHV() - Highest Value"]
        LLV["LLV() - Lowest Value"]
        IF["IF() - Conditional"]
        ABS["ABS() - Absolute Value"]
    end

    subgraph "Level 1: Application Functions"
        CROSS["CROSS() - Crossover Detection"]
        COUNT["COUNT() - Count Occurrences"]
        EXIST["EXIST() - Existence Check"]
        EVERY["EVERY() - All True Check"]
        FORCAST["FORCAST() - Linear Forecast"]
    end

    subgraph "Level 2: Technical Indicators"
        MACD["MACD() - Moving Average Convergence Divergence"]
        KDJ["KDJ() - Stochastic Oscillator"]
        BOLL["BOLL() - Bollinger Bands"]
        RSI["RSI() - Relative Strength Index"]
        CCI["CCI() - Commodity Channel Index"]
        WR["WR() - Williams %R"]
        BIAS["BIAS() - Bias Ratio"]
        ATR["ATR() - Average True Range"]
        BBI["BBI() - Bull and Bear Index"]
        DMI["DMI() - Directional Movement Index"]
        TAQ["TAQ() - Turtle Average Channel"]
        TRIX["TRIX() - Triple Exponential Average"]
        VR["VR() - Volume Ratio"]
        EMV["EMV() - Ease of Movement"]
        DPO["DPO() - Detrended Price Oscillator"]
        BRAR["BRAR() - BR and AR Indicator"]
        DMA["DMA() - Different of Moving Average"]
        MTM["MTM() - Momentum"]
        ROC["ROC() - Rate of Change"]
        PSY["PSY() - Psychological Line"]
    end

    MA --> MACD
    MA --> KDJ
    MA --> BOLL
    MA --> BBI
    MA --> DMI
    MA --> TRIX
    MA --> DMA
    MA --> MTM
    MA --> ROC
    MA --> PSY
    MA --> CCI
    MA --> DPO

    EMA --> MACD
    EMA --> KDJ
    EMA --> RSI
    EMA --> TRIX

    STD --> BOLL
    
    SUM --> RSI
    SUM --> WR
    SUM --> DMI
    SUM --> BRAR
    SUM --> VR
    
    REF --> RSI
    REF --> MACD
    REF --> DMI
    REF --> TRIX
    REF --> MTM
    REF --> ROC
    
    HHV --> KDJ
    HHV --> WR
    HHV --> TAQ
    
    LLV --> KDJ
    LLV --> WR
    LLV --> TAQ
    
    IF --> RSI
    IF --> DMI
    
    ABS --> RSI
    ABS --> DMI
    ABS --> ATR
    
    COUNT --> PSY
    
    Level 1 --> Level 2
```

Sources: [MyTT.py:86-186]()

## Indicator Categories

Technical indicators in the MyTT module can be categorized based on their analytical purpose:

```mermaid
graph TD
    subgraph "Technical Indicators"
        subgraph "Trend Indicators"
            MACD["MACD() - Moving Average Convergence Divergence"]
            BOLL["BOLL() - Bollinger Bands"]
            BBI["BBI() - Bull and Bear Index"]
            TRIX["TRIX() - Triple Exponential Average"]
            DMA["DMA() - Different of Moving Average"]
            TAQ["TAQ() - Turtle Average Channel"]
        end
        
        subgraph "Momentum Indicators"
            KDJ["KDJ() - Stochastic Oscillator"]
            RSI["RSI() - Relative Strength Index"]
            WR["WR() - Williams %R"]
            PSY["PSY() - Psychological Line"]
            CCI["CCI() - Commodity Channel Index"]
            MTM["MTM() - Momentum"]
            ROC["ROC() - Rate of Change"]
            DPO["DPO() - Detrended Price Oscillator"]
        end
        
        subgraph "Volatility Indicators"
            ATR["ATR() - Average True Range"]
            BOLL["BOLL() - Bollinger Bands"]
        end
        
        subgraph "Volume Indicators"
            VR["VR() - Volume Ratio"]
            EMV["EMV() - Ease of Movement"]
        end
        
        subgraph "Sentiment Indicators"
            BIAS["BIAS() - Bias Ratio"]
            DMI["DMI() - Directional Movement Index"]
            BRAR["BRAR() - BR and AR Indicator"]
        end
    end
```

Sources: [MyTT.py:86-186]()

## Key Technical Indicators

### MACD (Moving Average Convergence Divergence)

The MACD is a trend-following momentum indicator that shows the relationship between two moving averages of a security's price.

**Function Signature:**
```
MACD(CLOSE, SHORT=12, LONG=26, M=9)
```

**Parameters:**
- `CLOSE`: The closing prices series
- `SHORT`: Period for the short-term EMA (default: 12)
- `LONG`: Period for the long-term EMA (default: 26)
- `M`: Period for the signal line EMA (default: 9)

**Returns:**
- `DIF`: MACD line (SHORT EMA - LONG EMA)
- `DEA`: Signal line (EMA of DIF)
- `MACD`: Histogram (DIF - DEA) * 2

**Implementation:**
[MyTT.py:87-90]()

### BOLL (Bollinger Bands)

Bollinger Bands consist of a middle band and two outer bands that provide relative definition of high and low prices.

**Function Signature:**
```
BOLL(CLOSE, N=20, P=2)
```

**Parameters:**
- `CLOSE`: The closing prices series
- `N`: Period for the moving average (default: 20)
- `P`: Number of standard deviations (default: 2)

**Returns:**
- `UPPER`: Upper band
- `MID`: Middle band (N-period MA)
- `LOWER`: Lower band

**Implementation:**
[MyTT.py:112-116]()

**Usage Example:**
```python
up, mid, lower = BOLL(CLOSE)  # Get Bollinger Bands
```

Sources: [Demo2.py:17](), [MyTT.py:112-116]()

### KDJ (Stochastic Oscillator)

The KDJ indicator (Stochastic Oscillator) is a momentum indicator that compares a security's closing price to its price range over a given time period.

**Function Signature:**
```
KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)
```

**Parameters:**
- `CLOSE`: The closing prices series
- `HIGH`: The high prices series
- `LOW`: The low prices series
- `N`: Period for RSV calculation (default: 9)
- `M1`: Period for K-value smoothing (default: 3)
- `M2`: Period for D-value smoothing (default: 3)

**Returns:**
- `K`: Fast line
- `D`: Slow line
- `J`: J-line (3K - 2D)

**Implementation:**
[MyTT.py:92-95]()

### RSI (Relative Strength Index)

RSI measures the magnitude of recent price changes to evaluate overbought or oversold conditions.

**Function Signature:**
```
RSI(CLOSE, N=24)
```

**Parameters:**
- `CLOSE`: The closing prices series
- `N`: Period for calculation (default: 24)

**Returns:**
- Single value representing the relative strength index

**Implementation:**
[MyTT.py:97-99]()

## Complete Technical Indicator Reference

The following table provides a comprehensive reference for all technical indicators available in the MyTT module:

| Indicator | Function | Description | Parameters | Returns |
|-----------|----------|-------------|------------|---------|
| MACD | `MACD(CLOSE, SHORT=12, LONG=26, M=9)` | Moving Average Convergence Divergence | CLOSE, SHORT, LONG, M | DIF, DEA, MACD |
| KDJ | `KDJ(CLOSE, HIGH, LOW, N=9, M1=3, M2=3)` | Stochastic Oscillator | CLOSE, HIGH, LOW, N, M1, M2 | K, D, J |
| RSI | `RSI(CLOSE, N=24)` | Relative Strength Index | CLOSE, N | RSI value |
| WR | `WR(CLOSE, HIGH, LOW, N=10, N1=6)` | Williams %R | CLOSE, HIGH, LOW, N, N1 | WR, WR1 |
| BIAS | `BIAS(CLOSE, L1=6, L2=12, L3=24)` | Bias Ratio | CLOSE, L1, L2, L3 | BIAS1, BIAS2, BIAS3 |
| BOLL | `BOLL(CLOSE, N=20, P=2)` | Bollinger Bands | CLOSE, N, P | UPPER, MID, LOWER |
| PSY | `PSY(CLOSE, N=12, M=6)` | Psychological Line | CLOSE, N, M | PSY, PSYMA |
| CCI | `CCI(CLOSE, HIGH, LOW, N=14)` | Commodity Channel Index | CLOSE, HIGH, LOW, N | CCI value |
| ATR | `ATR(CLOSE, HIGH, LOW, N=20)` | Average True Range | CLOSE, HIGH, LOW, N | ATR value |
| BBI | `BBI(CLOSE, M1=3, M2=6, M3=12, M4=20)` | Bull and Bear Index | CLOSE, M1, M2, M3, M4 | BBI value |
| DMI | `DMI(CLOSE, HIGH, LOW, M1=14, M2=6)` | Directional Movement Index | CLOSE, HIGH, LOW, M1, M2 | PDI, MDI, ADX, ADXR |
| TAQ | `TAQ(HIGH, LOW, N)` | Turtle Average Channel | HIGH, LOW, N | UP, MID, DOWN |
| TRIX | `TRIX(CLOSE, M1=12, M2=20)` | Triple Exponential Average | CLOSE, M1, M2 | TRIX, TRMA |
| VR | `VR(CLOSE, VOL, M1=26)` | Volume Ratio | CLOSE, VOL, M1 | VR value |
| EMV | `EMV(HIGH, LOW, VOL, N=14, M=9)` | Ease of Movement | HIGH, LOW, VOL, N, M | EMV, MAEMV |
| DPO | `DPO(CLOSE, M1=20, M2=10, M3=6)` | Detrended Price Oscillator | CLOSE, M1, M2, M3 | DPO, MADPO |
| BRAR | `BRAR(OPEN, CLOSE, HIGH, LOW, M1=26)` | BR and AR Indicator | OPEN, CLOSE, HIGH, LOW, M1 | AR, BR |
| DMA | `DMA(CLOSE, N1=10, N2=50, M=10)` | Different of Moving Average | CLOSE, N1, N2, M | DIF, DIFMA |
| MTM | `MTM(CLOSE, N=12, M=6)` | Momentum | CLOSE, N, M | MTM, MTMMA |
| ROC | `ROC(CLOSE, N=12, M=6)` | Rate of Change | CLOSE, N, M | ROC, MAROC |

Sources: [MyTT.py:86-186]()

## Indicator Usage Example

The following diagram illustrates the process of using technical indicators in the Ashare repository:

```mermaid
sequenceDiagram
    participant User
    participant Ashare as "Ashare.py (get_price)"
    participant MyTT as "MyTT.py (Technical Indicators)"
    participant Plot as "Matplotlib"
    
    User->>Ashare: get_price('000001.XSHG', frequency='1d', count=120)
    Ashare-->>User: Returns DataFrame with OHLCV data
    User->>User: Extract CLOSE, OPEN, HIGH, LOW values
    User->>MyTT: BOLL(CLOSE)
    MyTT-->>User: Returns up, mid, lower bands
    User->>MyTT: MA(CLOSE, 5)
    MyTT-->>User: Returns MA5 values
    User->>MyTT: MA(CLOSE, 10)
    MyTT-->>User: Returns MA10 values
    User->>Plot: Plot indicators with price data
    Plot-->>User: Displays chart with indicators
```

Sources: [Demo2.py:1-27]()

## Integration with Ashare Data

The technical indicators are designed to work seamlessly with data retrieved using the Ashare module:

```mermaid
graph TD
    subgraph "Data Acquisition"
        Ashare["Ashare.get_price()"]
        df["DataFrame with OHLCV data"]
    end
    
    subgraph "Data Preparation"
        CLOSE["CLOSE = df.close.values"]
        OPEN["OPEN = df.open.values"]
        HIGH["HIGH = df.high.values"]
        LOW["LOW = df.low.values"]
    end
    
    subgraph "Technical Analysis"
        MA5["MA5 = MA(CLOSE, 5)"]
        MA10["MA10 = MA(CLOSE, 10)"]
        BOLL_IND["up, mid, lower = BOLL(CLOSE)"]
        MACD_IND["dif, dea, macd = MACD(CLOSE)"]
        KDJ_IND["k, d, j = KDJ(CLOSE, HIGH, LOW)"]
        RSI_IND["rsi = RSI(CLOSE)"]
    end
    
    subgraph "Visualization"
        PLOT["plt.plot() for each indicator"]
        SHOW["plt.show()"]
    end
    
    Ashare --> df
    df --> CLOSE
    df --> OPEN
    df --> HIGH
    df --> LOW
    
    CLOSE --> MA5
    CLOSE --> MA10
    CLOSE --> BOLL_IND
    CLOSE --> MACD_IND
    CLOSE --> RSI_IND
    
    CLOSE --> KDJ_IND
    HIGH --> KDJ_IND
    LOW --> KDJ_IND
    
    MA5 --> PLOT
    MA10 --> PLOT
    BOLL_IND --> PLOT
    MACD_IND --> PLOT
    KDJ_IND --> PLOT
    RSI_IND --> PLOT
    
    PLOT --> SHOW
```

Sources: [Demo2.py:2-27](), [MyTT.py:86-186]()

## Implementation Notes

1. All technical indicators in MyTT are implemented using Level 0 core utility functions and Level 1 application functions.

2. Most indicators return rounded values to three decimal places using the `RD()` function.

3. Many indicators return multiple values, making them suitable for multiple assignment patterns:
   ```python
   up, mid, lower = BOLL(CLOSE)
   ```

4. The indicators are designed to work with NumPy arrays, making them efficient for large datasets.

5. Default parameter values are provided for all indicators, representing commonly used period settings in technical analysis.

Sources: [MyTT.py:1-186]()

## Best Practices

1. **Data Preparation**: Always prepare your data in the appropriate format before passing to technical indicator functions:
   ```python
   CLOSE = df.close.values  # Convert to NumPy array
   ```

2. **Parameter Selection**: While default parameters work for most cases, consider adjusting them based on the specific market and timeframe you are analyzing.

3. **Combined Analysis**: Use multiple indicators together for more reliable signals. For example, combine trend indicators (MACD) with momentum indicators (RSI) for confirmation.

4. **Performance Considerations**: Some indicators like EMA require a sufficient number of data points to be accurate (EMA needs at least 4*N data points as noted in the code comments).

5. **Visualization**: When plotting multiple indicators, consider using subplots for indicators with different scales to improve readability.

Sources: [MyTT.py:38-39](), [Demo2.py:8-27]()

---

# Page: Practical Examples

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Demo1.py](Demo1.py)
- [Demo2.py](Demo2.py)

</details>



This page documents the practical examples provided in the Ashare repository that demonstrate how to use the system for stock market data retrieval and technical analysis. These examples serve as reference implementations that showcase the core functionality of the Ashare framework.

For detailed information about the underlying Ashare library, see [Ashare Library](#2). For comprehensive documentation of the technical analysis capabilities, see [Technical Analysis with MyTT](#3).

## Overview of Example Applications

The repository includes two primary example applications that demonstrate different usage scenarios:

1. **Demo1.py**: Basic usage focused on stock data retrieval using various parameters
2. **Demo2.py**: Advanced implementation that combines data retrieval with technical analysis and visualization

The relationship between these examples and the core libraries is illustrated below:

```mermaid
graph TD
    subgraph "Example Applications"
        Demo1["Demo1.py - Basic Data Retrieval"]
        Demo2["Demo2.py - Technical Analysis & Visualization"]
    end
    
    subgraph "Core Libraries"
        Ashare["Ashare.py - Data Retrieval"]
        MyTT["MyTT.py - Technical Indicators"]
    end
    
    Demo1 -->|"Uses get_price()"| Ashare
    Demo2 -->|"Uses get_price()"| Ashare
    Demo2 -->|"Uses MA(), BOLL()"| MyTT
    Demo2 -->|"Creates Visualizations"| Matplotlib["Matplotlib"]
```

Sources: [Demo1.py:1-2](), [Demo2.py:2-3]()

## Basic Data Retrieval (Demo1.py)

Demo1.py demonstrates the fundamental capabilities of the Ashare library for retrieving stock market data. It showcases several ways to use the `get_price()` function with different parameters.

### Key Features Demonstrated

- Retrieving daily price data for indices and stocks
- Working with different stock code formats
- Retrieving historical data by specifying an end date
- Obtaining minute-resolution data at various intervals (1m, 15m, 60m)

### Usage Examples

The example file demonstrates four primary use cases:

1. **Basic daily data retrieval** - Getting recent daily data for the Shanghai Index
   ```python
   df = get_price('sh000001', frequency='1d', count=5)
   ```

2. **Historical data retrieval** - Specifying an end date to get historical data
   ```python
   df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')
   ```

3. **15-minute resolution data**
   ```python
   df = get_price('sh600519', frequency='15m', count=5)
   ```

4. **60-minute resolution data**
   ```python
   df = get_price('600519.XSHG', frequency='60m', count=6)
   ```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant Demo1 as "Demo1.py"
    participant Ashare as "get_price() Function"
    participant DataSources as "Sina/Tencent Finance APIs"
    
    User->>Demo1: Execute script
    Demo1->>Ashare: Call get_price('sh000001', frequency='1d', count=5)
    Ashare->>DataSources: Request Shanghai Index data
    DataSources-->>Ashare: Return raw data
    Ashare-->>Demo1: Return formatted DataFrame
    
    Demo1->>Ashare: Call get_price with end_date parameter
    Ashare->>DataSources: Request historical data
    DataSources-->>Ashare: Return historical data
    Ashare-->>Demo1: Return historical DataFrame
    
    Demo1->>Ashare: Call get_price with minute frequencies
    Ashare->>DataSources: Request minute-resolution data
    DataSources-->>Ashare: Return minute data
    Ashare-->>Demo1: Return minute DataFrame
    
    Demo1-->>User: Display results
```

Sources: [Demo1.py:7-17]()

## Technical Analysis and Visualization (Demo2.py)

Demo2.py provides a more sophisticated example that demonstrates:
1. Retrieving stock data
2. Calculating technical indicators
3. Visualizing the results with matplotlib

### Workflow Overview

The workflow in Demo2.py follows these steps:

1. Retrieve stock data using `get_price()`
2. Extract price data arrays (CLOSE, OPEN, HIGH, LOW)
3. Calculate technical indicators using MyTT functions
4. Plot the results using matplotlib

```mermaid
flowchart TD
    A["Data Retrieval:
    get_price('000001.XSHG', frequency='1d', count=120)"] --> B["Data Extraction:
    CLOSE = df.close.values
    OPEN = df.open.values
    etc."]
    
    B --> C["Technical Analysis:
    MA5 = MA(CLOSE, 5)
    MA10 = MA(CLOSE, 10)
    up, mid, lower = BOLL(CLOSE)"]
    
    C --> D["Visualization:
    plt.plot() for each indicator
    plt.show()"]
```

Sources: [Demo2.py:8-14](), [Demo2.py:15-17](), [Demo2.py:19-27]()

### Technical Indicators Used

Demo2.py demonstrates the use of the following technical indicators from the MyTT library:

| Indicator | Function | Purpose |
|-----------|----------|---------|
| Moving Average | `MA(CLOSE, 5)`, `MA(CLOSE, 10)` | Calculate 5-day and 10-day moving averages |
| Bollinger Bands | `BOLL(CLOSE)` | Calculate upper, middle, and lower Bollinger bands |

Sources: [Demo2.py:15-17]()

### Visualization Implementation

The example uses matplotlib to create a comprehensive chart showing:
- The closing price of the Shanghai Index
- Bollinger Bands (upper, middle, and lower bands)
- 10-day moving average

Key elements of the visualization code include:

1. Figure setup and size configuration
2. Plotting each data series with labels
3. Adding a legend and grid
4. Date formatting for the x-axis
5. Title and display

The visualization code implements best practices such as:
- Proper figure sizing
- Clear labeling of each data series
- Grid for easier visual reference
- Automatic date formatting
- Controlled x-axis tick density

Sources: [Demo2.py:19-27]()

## Implementation Details and Data Flow

The following diagram illustrates the detailed data flow in the examples, showing how data moves from financial APIs through the system components to the final visualization:

```mermaid
graph TD
    subgraph "Data Sources"
        Sina["Sina Finance API"]
        Tencent["Tencent Finance API"]
    end
    
    subgraph "Ashare.py Functions"
        get_price["get_price()"] --> get_price_sina["get_price_sina()"]
        get_price --> get_price_day_tx["get_price_day_tx()"]
        get_price --> get_price_min_tx["get_price_min_tx()"]
    end
    
    subgraph "MyTT.py Functions"
        MA["MA() - Moving Average"]
        BOLL["BOLL() - Bollinger Bands"]
    end
    
    subgraph "Demo Applications"
        Demo1["Demo1.py"]
        Demo2["Demo2.py"]
    end
    
    Sina --> get_price_sina
    Tencent --> get_price_day_tx
    Tencent --> get_price_min_tx
    
    get_price --> Demo1
    get_price --> Demo2
    
    Demo2 --> |"CLOSE=df.close.values"| MA
    Demo2 --> |"CLOSE=df.close.values"| BOLL
    
    MA --> |"Return indicator values"| Demo2
    BOLL --> |"Return indicator values"| Demo2
    
    Demo2 --> |"plt.plot()"| Visualization["Matplotlib Visualization"]
```

Sources: [Demo1.py:1-17](), [Demo2.py:2-27]()

## Key Code Patterns and Usage Tips

### Stock Code Format Compatibility

Both examples demonstrate the flexibility of the `get_price()` function in accepting different stock code formats:

- Formats compatible with TongDaXin (通达信): `sh000001`, `sz399006`, `sh600519`
- Formats compatible with JoinQuant (聚宽): `000001.XSHG`, `399006.XSHE`, `600519.XSHG`

This compatibility allows users to work with the code format they are most familiar with.

Sources: [Demo1.py:4-5](), [Demo2.py:5-6]()

### Data Frequency Options

The examples showcase different time frequency options:

- Daily data: `frequency='1d'`
- Minute-based data: `frequency='1m'`, `frequency='5m'`, `frequency='15m'`, `frequency='30m'`, `frequency='60m'`

Note that minute-based data is only supported from the current time backward, not for historical dates.

Sources: [Demo1.py:7-17]()

### Data Transformation Pattern

Demo2.py illustrates a common pattern for working with the data:

1. Retrieve data as a DataFrame
2. Extract specific columns into NumPy arrays for processing
3. Pass these arrays to technical indicator functions
4. Use the resulting indicator values for visualization or further analysis

This pattern facilitates clean, efficient code that separates data retrieval, processing, and visualization.

Sources: [Demo2.py:8-17]()

## Conclusion

The practical examples provided in the Ashare repository demonstrate both basic and advanced usage scenarios:

- **Demo1.py** provides a simple introduction to data retrieval
- **Demo2.py** shows a complete workflow from data retrieval through analysis to visualization

These examples serve as templates that can be customized for specific trading strategies, backtesting systems, or market analysis tools.

For more detailed information about the underlying components, refer to the [Ashare Library](#2) and [Technical Analysis with MyTT](#3) documentation pages.

---

# Page: Basic Data Retrieval (Demo1)

# Basic Data Retrieval (Demo1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)

</details>



This document explains how to use the basic data retrieval functionality of the Ashare library through the examples provided in Demo1.py. It covers retrieving stock and index data with different time frequencies, historical data, and demonstrates the supported stock code formats. For more advanced usage including technical analysis and visualization, see [Technical Analysis and Visualization (Demo2)](#4.2).

## Overview

Demo1.py serves as an introductory example that showcases the fundamental capabilities of the Ashare library's `get_price()` function. This example demonstrates how to retrieve:

- Daily stock/index data
- Historical data with specific end dates
- Minute-level data at various frequencies (1m, 5m, 15m, 30m, 60m)

Sources: [Demo1.py:1-18]()

## Stock Code Format Support

The Ashare library is designed to be flexible with various stock code formats used across different Chinese financial platforms.

```mermaid
graph LR
    User["User"] --> |"Input Code"| Formats["Stock Code Formats"]
    Formats --> Format1["Tongdaxin Format<br>sh000001, sz399006"]
    Formats --> Format2["Jukuan Format<br>000001.XSHG, 399006.XSHE"]
    Formats --> Format3["Tonghuashun Format<br>600519"]
    
    Format1 --> get_price["get_price() Function"]
    Format2 --> get_price
    Format3 --> get_price
    
    get_price --> |"Normalizes code internally"| DataRetrieval["Data Retrieval"]
```

As shown in the comment in Demo1.py, the function supports multiple stock code formats:
- **Tongdaxin format**: `sh000001`, `sz399006`
- **Jukuan format**: `000001.XSHG`, `399006.XSHE`
- **Tonghuashun format**: `600519`

This flexibility allows users to use whichever format they're most familiar with.

Sources: [Demo1.py:4-5](), [Ashare.py:49-51]()

## Function Call Flow in Demo1

The following diagram illustrates how Demo1.py interacts with the Ashare library to retrieve stock data:

```mermaid
sequenceDiagram
    participant Demo1 as "Demo1.py"
    participant Ashare as "Ashare.get_price()"
    participant Sina as "get_price_sina()"
    participant TencentDay as "get_price_day_tx()"
    participant TencentMin as "get_price_min_tx()"
    participant API as "External APIs"
    
    Demo1->>Ashare: get_price('sh000001', frequency='1d', count=5)
    Note over Ashare: Normalize stock code format
    
    alt Daily/Weekly/Monthly Data
        Ashare->>Sina: Try get_price_sina()
        Sina->>API: Request to Sina Finance API
        API-->>Sina: Response
        Sina-->>Ashare: DataFrame
        
        Note over Ashare: If Sina fails
        Ashare->>TencentDay: Fallback get_price_day_tx()
        TencentDay->>API: Request to Tencent Finance API
        API-->>TencentDay: Response
        TencentDay-->>Ashare: DataFrame
    else Minute-level Data
        alt 1-minute Data
            Ashare->>TencentMin: get_price_min_tx()
            TencentMin->>API: Request to Tencent Finance API
            API-->>TencentMin: Response
            TencentMin-->>Ashare: DataFrame
        else 5m/15m/30m/60m Data
            Ashare->>Sina: Try get_price_sina()
            Sina->>API: Request to Sina Finance API
            API-->>Sina: Response
            Sina-->>Ashare: DataFrame
            
            Note over Ashare: If Sina fails
            Ashare->>TencentMin: Fallback get_price_min_tx()
            TencentMin->>API: Request to Tencent Finance API
            API-->>TencentMin: Response
            TencentMin-->>Ashare: DataFrame
        end
    end
    
    Ashare-->>Demo1: Return DataFrame
```

Sources: [Ashare.py:49-60](), [Demo1.py:7-17]()

## Basic Usage Examples

### Daily Index Data Retrieval

```python
df = get_price('sh000001', frequency='1d', count=5)
```

This example retrieves the most recent 5 days of data for the Shanghai Composite Index (000001). The data is returned as a pandas DataFrame with datetime index and columns for open, high, low, close, and volume.

Sources: [Demo1.py:7-8]()

### Historical Data with Specific End Date

```python
df = get_price('000001.XSHG', frequency='1d', count=5, end_date='2021-04-30')
```

This demonstrates retrieving historical data by specifying an `end_date` parameter. This retrieves 5 days of data ending on April 30, 2021. Note that this example also shows the alternative Jukuan format for the Shanghai Composite Index.

Sources: [Demo1.py:10-11]()

### Minute-level Data Retrieval

```python
# 15-minute frequency data
df = get_price('sh600519', frequency='15m', count=5)

# 60-minute frequency data
df = get_price('600519.XSHG', frequency='60m', count=6)
```

These examples demonstrate retrieving minute-level data for Kweichow Moutai (600519), one of China's most prominent stocks. The first retrieves 5 periods of 15-minute data, while the second retrieves 6 periods of 60-minute data.

Important notes about minute-level data:
- Only supports retrieving data from the current time backward
- Available frequencies: '1m', '5m', '15m', '30m', '60m'

Sources: [Demo1.py:13-17]()

## Data Retrieval Parameters

The `get_price()` function accepts several parameters to customize the data retrieval:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| code | Stock/index code in any supported format | 'sh000001', '000001.XSHG' |
| frequency | Time frequency of the data | '1d', '1w', '1M', '1m', '5m', '15m', '30m', '60m' |
| count | Number of periods to retrieve | 5, 10, 100 |
| end_date | End date for historical data | '2021-04-30' |
| fields | Not used in Demo1 | [] |

Sources: [Ashare.py:49](), [Demo1.py:7-17]()

## Data Source Selection Logic

```mermaid
flowchart TD
    Start["get_price() Call"] --> CodeFormat["Normalize Stock Code Format"]
    CodeFormat --> FrequencyCheck{"Check Frequency"}
    
    FrequencyCheck -->|"1d/1w/1M"| DailyTry["Try Sina API"]
    FrequencyCheck -->|"1m/5m/15m/30m/60m"| MinuteCheck
    
    DailyTry -->|"Success"| ReturnData1["Return DataFrame"]
    DailyTry -->|"Failure"| TencentDay["Fallback to Tencent API"]
    TencentDay --> ReturnData2["Return DataFrame"]
    
    MinuteCheck -->|"1m"| TencentMin1m["Use Tencent API"]
    MinuteCheck -->|"Others"| MinuteTry["Try Sina API"]
    
    MinuteTry -->|"Success"| ReturnData3["Return DataFrame"]
    MinuteTry -->|"Failure"| TencentMinFallback["Fallback to Tencent API"]
    TencentMinFallback --> ReturnData4["Return DataFrame"]
    
    TencentMin1m --> ReturnData5["Return DataFrame"]
```

The `get_price()` function uses a sophisticated logic to determine which data source to use:

1. For daily, weekly, and monthly data ('1d', '1w', '1M'):
   - First attempts to use Sina Finance API
   - Falls back to Tencent if Sina fails

2. For minute-level data:
   - For 1-minute data ('1m'), uses Tencent API exclusively
   - For other frequencies ('5m', '15m', '30m', '60m'):
     - First attempts to use Sina Finance API
     - Falls back to Tencent if Sina fails

This redundancy ensures higher data availability.

Sources: [Ashare.py:49-60]()

## Data Structure

The `get_price()` function returns a pandas DataFrame with the following structure:

| Index | Column | Description |
|-------|--------|-------------|
| datetime | | Timestamp of the data point |
| | open | Opening price |
| | high | Highest price |
| | low | Lowest price |
| | close | Closing price |
| | volume | Trading volume |

Example output (from Shanghai Composite Index):

```
                open     close      high       low      volume
2023-05-15  3262.69   3251.08   3264.13   3227.79  17245000.0
2023-05-16  3251.43   3266.60   3271.68   3240.47  19309000.0
2023-05-17  3267.66   3284.92   3288.57   3262.05  20240000.0
2023-05-18  3284.41   3297.32   3301.97   3272.35  21576000.0
2023-05-19  3298.76   3283.54   3299.32   3279.90  18835000.0
```

The actual values will depend on the current market data.

Sources: [Ashare.py:12-14](), [Ashare.py:22-27](), [Ashare.py:40-46]()

## Use Cases for Basic Data Retrieval

The basic data retrieval functionality demonstrated in Demo1.py serves as a foundation for various financial analysis applications:

1. **Market monitoring**: Track daily movements of major indices
2. **Historical analysis**: Analyze past price patterns with specified date ranges
3. **Intraday analysis**: Study price movements within a trading day using minute-level data
4. **Strategy backtesting**: Collect data for testing trading strategies
5. **Portfolio tracking**: Monitor the performance of stocks in a portfolio

For more advanced applications combining technical indicators and visualization, refer to [Technical Analysis and Visualization (Demo2)](#4.2).

Sources: [Demo1.py:1-18]()

## Summary

Demo1.py showcases the basic capabilities of the Ashare library for retrieving stock market data:

- Flexible stock code format support
- Multiple time frequencies from 1-minute to monthly data
- Historical data retrieval with specified end dates
- Automatic data source fallback for higher availability

This functionality provides the foundation for more advanced financial analysis and visualization demonstrated in Demo2.py.

Sources: [Demo1.py:1-18](), [Ashare.py:49-60]()

---

# Page: Technical Analysis and Visualization (Demo2)

# Technical Analysis and Visualization (Demo2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)
- [img/sh_boll.png](img/sh_boll.png)

</details>



## Purpose and Scope

This document explains how Demo2.py demonstrates the combined use of the Ashare data retrieval library and the MyTT technical analysis library to fetch stock data, calculate technical indicators, and create visualizations. It serves as a practical example of implementing technical analysis functionality with real market data. For basic data retrieval without technical analysis, see [Basic Data Retrieval (Demo1)](#4.1).

Sources: [Demo2.py:1-27]()

## Component Overview

Demo2.py integrates three main components:
1. Ashare - For retrieving stock market data
2. MyTT - For calculating technical indicators
3. Matplotlib - For visualizing the data and indicators

```mermaid
flowchart LR
    subgraph "Demo2.py"
        direction TB
        DataRetrieval["Data Retrieval"]
        TechnicalAnalysis["Technical Analysis"]
        Visualization["Visualization"]
    end
    
    subgraph "External Libraries"
        Ashare["Ashare.py"]
        MyTT["MyTT.py"]
        Matplotlib["matplotlib"]
    end
    
    DataRetrieval --> |"Uses get_price()"| Ashare
    TechnicalAnalysis --> |"Uses MA(), BOLL()"| MyTT
    Visualization --> Matplotlib
    
    DataRetrieval --> |"Provides data"| TechnicalAnalysis
    TechnicalAnalysis --> |"Provides indicators"| Visualization
```

Sources: [Demo2.py:2-3](), [Demo2.py:20-27]()

## Data Flow Process

The Demo2.py example shows a complete workflow from data retrieval to visualization:

```mermaid
sequenceDiagram
    participant User
    participant Demo2 as "Demo2.py"
    participant Ashare as "Ashare.py"
    participant APIs as "Finance APIs (Sina/Tencent)"
    participant MyTT as "MyTT.py"
    participant Matplotlib
    
    User->>Demo2: Execute script
    Demo2->>Ashare: get_price('000001.XSHG', frequency='1d', count=120)
    Ashare->>APIs: Request data
    APIs-->>Ashare: Return stock data
    Ashare-->>Demo2: Return DataFrame with OHLC data
    
    Demo2->>Demo2: Extract CLOSE, OPEN, HIGH, LOW arrays
    Demo2->>MyTT: MA(CLOSE, 5), MA(CLOSE, 10)
    MyTT-->>Demo2: Return MA5, MA10 arrays
    Demo2->>MyTT: BOLL(CLOSE)
    MyTT-->>Demo2: Return upper, mid, lower bands
    
    Demo2->>Matplotlib: Create figure and plot
    Matplotlib-->>User: Display visualization
```

Sources: [Demo2.py:8-9](), [Demo2.py:12-17](), [Demo2.py:20-27]()

## Data Acquisition

Demo2.py retrieves stock price data using the `get_price()` function from Ashare.py. For the Shanghai Index (000001.XSHG), it fetches 120 days of daily data.

```python
df = get_price('000001.XSHG', frequency='1d', count=120)
```

This function call initiates a data retrieval process that:
1. Processes the stock code into a format compatible with the underlying APIs
2. Attempts to retrieve data from Sina Finance API first (primary source)
3. Falls back to Tencent Finance API if needed
4. Returns a pandas DataFrame with columns for date, open, high, low, close, and volume

The returned DataFrame is then used for technical analysis.

Sources: [Demo2.py:8-9](), [Ashare.py:49-60]()

## Technical Analysis Implementation

After retrieving the data, Demo2.py extracts the price series and uses the MyTT library to calculate technical indicators.

### Base Data Extraction

```python
CLOSE = df.close.values
OPEN = df.open.values
HIGH = df.high.values
LOW = df.low.values
```

### Technical Indicators Calculation

The example calculates the following technical indicators:

| Indicator | Function | Description |
|-----------|----------|-------------|
| Moving Averages | `MA(CLOSE, N)` | Simple N-period moving average |
| Bollinger Bands | `BOLL(CLOSE)` | Standard Bollinger Bands (20-period default) |

```python
MA5 = MA(CLOSE, 5)          # 5-day moving average
MA10 = MA(CLOSE, 10)        # 10-day moving average
up, mid, lower = BOLL(CLOSE) # Bollinger Bands (upper, middle, lower)
```

The MyTT library implements these indicators using a hierarchical approach:

```mermaid
graph TD
    subgraph "Level 0: Core Utilities"
        MA["MA() - Moving Average"]
        STD["STD() - Standard Deviation"]
    end
    
    subgraph "Level 2: Technical Indicators"
        BOLL["BOLL() - Bollinger Bands"]
    end
    
    MA --> BOLL
    STD --> BOLL
```

Sources: [Demo2.py:12-17](), [MyTT.py:14-15](), [MyTT.py:23-24](), [MyTT.py:112-116]()

## Visualization Process

Demo2.py creates a visualization using matplotlib to display the price data and technical indicators together:

```mermaid
flowchart TD
    subgraph "Visualization Setup"
        CreateFigure["Create figure (15x8)"]
        PlotClose["Plot CLOSE prices"]
        PlotBollinger["Plot Bollinger Bands (up, mid, lower)"]
        PlotMA10["Plot MA10"]
        AddLegend["Add legend"]
        AddGrid["Add grid"]
        FormatXAxis["Format x-axis (date rotation)"]
        SetLocator["Set major locator for x-axis"]
        AddTitle["Add title"]
        ShowPlot["Show plot"]
    end
    
    CreateFigure --> PlotClose
    PlotClose --> PlotBollinger
    PlotBollinger --> PlotMA10
    PlotMA10 --> AddLegend
    AddLegend --> AddGrid
    AddGrid --> FormatXAxis
    FormatXAxis --> SetLocator
    SetLocator --> AddTitle
    AddTitle --> ShowPlot
```

The plot shows:
- The main price line (CLOSE)
- The Bollinger Bands (upper, middle, and lower bands)
- The 10-day moving average (MA10)

Special formatting includes:
- Figure size of 15x8
- Grid with reduced opacity for better readability
- X-axis date rotation (45 degrees)
- X-axis major locator to limit displayed dates
- Legend for identifying each line

Sources: [Demo2.py:20-27]()

## Code Structure Analysis

Demo2.py follows a logical structure that can be broken down into three main sections:

1. **Data Retrieval and Preparation**:
   ```python
   from Ashare import *          # Import the Ashare library
   from MyTT import *            # Import the MyTT library
   
   df = get_price('000001.XSHG', frequency='1d', count=120)  # Get data
   
   CLOSE = df.close.values       # Extract required series
   OPEN = df.open.values
   HIGH = df.high.values
   LOW = df.low.values
   ```

2. **Technical Analysis**:
   ```python
   MA5 = MA(CLOSE, 5)            # Calculate 5-day MA
   MA10 = MA(CLOSE, 10)          # Calculate 10-day MA
   up, mid, lower = BOLL(CLOSE)  # Calculate Bollinger Bands
   ```

3. **Visualization**:
   ```python
   import matplotlib.pyplot as plt
   from matplotlib.ticker import MultipleLocator
   
   plt.figure(figsize=(15, 8))
   plt.plot(CLOSE, label='SHZS')
   plt.plot(up, label='UP')
   plt.plot(mid, label='MID')
   plt.plot(lower, label='LOW')
   plt.plot(MA10, label='MA10', linewidth=0.5, alpha=0.7)
   plt.legend()
   plt.grid(linewidth=0.5, alpha=0.7)
   plt.gcf().autofmt_xdate(rotation=45)
   plt.gca().xaxis.set_major_locator(MultipleLocator(len(CLOSE)/30))
   plt.title('SH-INDEX & BOLL SHOW', fontsize=20)
   plt.show()
   ```

Sources: [Demo2.py:1-27]()

## Customization Options

Demo2.py can be easily modified to analyze different stocks, timeframes, or technical indicators:

### Different Stock Codes

Stock codes can be provided in various formats:
- Shanghai: `sh000001` or `000001.XSHG`
- Shenzhen: `sz399006` or `399006.XSHE`
- Individual stocks: `sh600519` or `600519.XSHG`

### Different Timeframes

The `frequency` parameter can be changed to:
- Minutes: `'1m'`, `'5m'`, `'15m'`, `'30m'`, `'60m'`
- Days: `'1d'`
- Weeks: `'1w'`
- Months: `'1M'`

### Adding Different Technical Indicators

The MyTT library provides many other technical indicators that can be used:

| Category | Indicators |
|----------|------------|
| Trend | MACD, BBI, DMA, TRIX |
| Momentum | KDJ, RSI, CCI, MTM, ROC, PSY |
| Volatility | ATR, BIAS, VR, BRAR |
| Others | DMI, EMV, WR, TAQ, DPO |

To add a new indicator like MACD, you would add:

```python
DIF, DEA, MACD = MACD(CLOSE)
```

And then plot it:

```python
plt.plot(DIF, label='DIF')
plt.plot(DEA, label='DEA')
plt.bar(range(len(MACD)), MACD, label='MACD')
```

Sources: [MyTT.py:87-183]()

## Typical Output

When running Demo2.py, the console will display a preview of the Shanghai index data:

```
上证指数日线行情
             open    high     low   close   volume
2023-04-05  3316.56 3324.78 3303.95 3312.56  230456.0
2023-04-06  3309.97 3321.14 3294.65 3318.36  229456.0
2023-04-07  3318.36 3328.60 3313.26 3327.18  240872.0
2023-04-10  3327.43 3327.68 3291.72 3315.36  253268.0
2023-04-11  3320.16 3327.96 3310.38 3313.57  244124.0
```

Then a matplotlib window will open showing the visualization of the Shanghai index with Bollinger Bands and a 10-day moving average.

Sources: [Demo2.py:9](), [Demo2.py:20-27]()

## Integration with Other System Components

Demo2.py demonstrates the integration between different components of the Ashare repository:

```mermaid
graph LR
    subgraph "Core Libraries"
        Ashare["Ashare.py\nStock Data Retrieval"]
        MyTT["MyTT.py\nTechnical Indicators"]
    end
    
    subgraph "Demo Applications"
        Demo1["Demo1.py\nBasic Data Retrieval"]
        Demo2["Demo2.py\nTechnical Analysis\nVisualization"]
    end
    
    Ashare --> |"provides data"| Demo1
    Ashare --> |"provides data"| Demo2
    MyTT --> |"provides indicators"| Demo2
    
    subgraph "External Components"
        SinaAPI["Sina Finance API"]
        TencentAPI["Tencent Finance API"]
        MatplotlibLib["Matplotlib"]
    end
    
    SinaAPI --> |"primary data source"| Ashare
    TencentAPI --> |"secondary data source"| Ashare
    MatplotlibLib --> |"visualization tool"| Demo2
```

Sources: [Demo2.py:2-3](), [Demo2.py:20](), [Ashare.py:4-5](), [Ashare.py:30-60]()

## Summary

Demo2.py provides a practical example of how to use the Ashare and MyTT libraries together to perform technical analysis on stock market data. It demonstrates:

1. Data retrieval using the `get_price()` function from Ashare
2. Calculation of technical indicators using MyTT
3. Visualization of price data and indicators using matplotlib

This example can be used as a template for more complex technical analysis applications, by changing the stock code, timeframe, or indicators used.

Sources: [Demo2.py:1-27]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/qrcode.png](img/qrcode.png)
- [img/sh_boll.png](img/sh_boll.png)

</details>



This page documents the additional resources included in the Ashare repository. These resources complement the core functionality of the data retrieval and technical analysis components described in the [Overview](#1) and [Ashare Library](#2) pages.

## Image Resources

The repository includes several image files that serve both documentation and demonstration purposes. These images provide visual examples of the system's output and support materials for users.

### Repository Image Structure

```mermaid
flowchart TD
    subgraph "Repository Root"
        Core["Core Code Files"]
        ImgDir["img/ Directory"]
    end

    subgraph "Code Files"
        Core --> Ashare["Ashare.py"]
        Core --> MyTT["MyTT.py"]
        Core --> Demo1["Demo1.py"]
        Core --> Demo2["Demo2.py"]
    end

    subgraph "Image Resources"
        ImgDir --> QR["qrcode.png"]
        ImgDir --> SHBOLL["sh_boll.png"]
    end

    Ashare --> |"Generates data for"| SHBOLL
    Demo2 --> |"Creates visualizations like"| SHBOLL
    QR --> |"Points to"| Documentation["Documentation/Support"]
```

Sources: img/qrcode.png

### QR Code Resource

The repository includes a QR code image (`qrcode.png`) that appears to be used for documentation, community support, or repository access purposes. This resource provides an easy way for users to access additional information or support channels related to the project.

### Example Chart Images

The `sh_boll.png` file serves as a visual example of the technical analysis capabilities of the system. This chart demonstrates the application of Bollinger Bands to Shanghai market data, showcasing the visualization output that can be achieved using the `MyTT.py` module in conjunction with the data retrieved through `Ashare.py`.

## Resource Usage Workflow

The following diagram illustrates how the resources are utilized within the overall system workflow:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        get_price["get_price()"]
    end

    subgraph "Processing"
        MyTT["MyTT Technical Indicators"]
    end

    subgraph "Output Generation"
        Visualization["Matplotlib Visualization"]
        ImgResources["Image Resources"]
    end

    subgraph "Documentation"
        Examples["Example Images"]
        Support["QR Code for Support"]
    end

    get_price --> MyTT
    MyTT --> Visualization
    Visualization --> |"Creates similar to"| Examples
    ImgResources --> Examples
    ImgResources --> Support
```

Sources: img/qrcode.png, img/sh_boll.png

## Image Resource Details

| File | Path | Purpose | Related Code |
|------|------|---------|--------------|
| QR Code | img/qrcode.png | Provides access to documentation or support channels | Not directly referenced in code |
| Shanghai Bollinger | img/sh_boll.png | Example visualization showing Bollinger Bands applied to Shanghai market data | Demo2.py (uses similar visualization techniques) |

Sources: img/qrcode.png, img/sh_boll.png

## Community Resources

The QR code included in the repository appears to be a contact or support resource, likely pointing to a WeChat, QQ group, or other communication channel where users can get help with the library or connect with other users. This type of resource is common in Chinese open-source projects to build community around the tool.

### Resource Access Patterns

```mermaid
flowchart TD
    User["User"] --> |"Uses"| Ashare["Ashare.py"]
    User --> |"Uses"| MyTT["MyTT.py"]
    User --> |"Runs"| Demo["Demo1.py/Demo2.py"]
    User --> |"Needs help"| QRCode["img/qrcode.png"]
    QRCode --> |"Connects to"| Support["Community Support"]
    Support --> |"Provides guidance on"| Ashare
    Support --> |"Provides guidance on"| MyTT
    Demo --> |"Produces"| Visualization["Visualizations like img/sh_boll.png"]
    Visualization --> |"Serves as"| Example["Example Output"]
    User --> |"References"| Example
```

Sources: img/qrcode.png

## Integrating Resources with Code

The image resources in the repository work alongside the code components in several ways:

1. **Example Outputs**: Files like `sh_boll.png` serve as examples of what users can achieve with the library, showing the visual output of technical analysis functions.

2. **Documentation Enhancement**: The resources provide visual supplements to code documentation, making it easier for users to understand the system's capabilities.

3. **Community Support**: The QR code resource facilitates community building and support channels for users of the library.

## Resource Access for Developers

For developers looking to extend or contribute to the codebase, these resources can be valuable references for:

- Understanding the expected output format for visualization components
- Accessing community support for development questions
- Providing consistent documentation when adding new features

Additional information about extending the codebase can be found in the [Development Guide](#6).

## Relationship to Workflow Components

The following diagram shows how resources relate to the functional components of the system:

```mermaid
graph TD
    subgraph "Code Components"
        get_price["get_price() Function"]
        MyTT["MyTT Technical Indicators"]
        Demo2["Demo2.py Visualization"]
    end
    
    subgraph "Resource Components"
        QRcode["img/qrcode.png"]
        ShBoll["img/sh_boll.png"]
    end
    
    subgraph "External Resources"
        Community["Community Support"]
        Documentation["Documentation"]
    end
    
    get_price --> |"Provides data for"| MyTT
    MyTT --> |"Provides analysis for"| Demo2
    Demo2 --> |"Creates charts similar to"| ShBoll
    QRcode --> |"Links to"| Community
    QRcode --> |"Links to"| Documentation
    Community --> |"Supports users of"| get_price
    Community --> |"Supports users of"| MyTT
    Documentation --> |"Explains"| get_price
    Documentation --> |"Explains"| MyTT
```

Sources: img/qrcode.png, img/sh_boll.png

## Summary

The resources included in the Ashare repository complement the core functionality by providing examples, documentation enhancements, and community support connections. While not part of the core data retrieval and analysis logic, these resources are integral to the user experience and adoption of the system.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [MyTT.py](MyTT.py)

</details>



This guide is intended for developers who want to extend, modify, or contribute to the Ashare codebase. It covers the code structure, development practices, and guidelines for implementing new features or enhancing existing ones.

For general usage information, please refer to the [Overview](#1) and [Installation and Dependencies](#1.2) pages.

## Code Architecture

The Ashare repository consists of two main Python modules that work together to provide stock data retrieval and technical analysis capabilities.

### System Structure Overview

```mermaid
graph TD
    subgraph "Core Data Layer"
        Ashare["Ashare.py - Data Retrieval"]
        get_price["get_price() - Main Interface"]
        get_price_sina["get_price_sina() - Sina Source"]
        get_price_day_tx["get_price_day_tx() - Tencent Daily"]
        get_price_min_tx["get_price_min_tx() - Tencent Minutes"]
    end
    
    subgraph "Technical Analysis Layer"
        MyTT["MyTT.py - Technical Indicators"]
        L0["Level 0: Core Utility Functions"]
        L1["Level 1: Application Functions"]
        L2["Level 2: Technical Indicators"]
    end
    
    get_price --> get_price_sina
    get_price --> get_price_day_tx
    get_price --> get_price_min_tx
    
    L0 --> L1
    L0 --> L2
    L1 --> L2
    
    Ashare --- get_price
    MyTT --- L0
```

Sources: [Ashare.py:1-70](), [MyTT.py:1-185]()

### Ashare.py Component Structure

```mermaid
flowchart TB
    subgraph "Ashare.py"
        get_price["get_price()"]

        subgraph "Data Sources"
            get_price_sina["get_price_sina()"]
            get_price_day_tx["get_price_day_tx()"]
            get_price_min_tx["get_price_min_tx()"]
        end

        get_price -- "1d/1w/1M\nTry first" --> get_price_sina
        get_price -- "1d/1w/1M\nFallback" --> get_price_day_tx
        get_price -- "1m\nDirect" --> get_price_min_tx
        get_price -- "5m/15m/30m/60m\nTry first" --> get_price_sina
        get_price -- "5m/15m/30m/60m\nFallback" --> get_price_min_tx
    end

    get_price_sina --> sina["Sina Finance API"]
    get_price_day_tx --> tencent_day["Tencent Finance\nDaily API"]
    get_price_min_tx --> tencent_min["Tencent Finance\nMinute API"]
```

Sources: [Ashare.py:49-60](), [Ashare.py:31-47](), [Ashare.py:5-14](), [Ashare.py:17-27]()

### MyTT.py Hierarchical Structure

The MyTT module is organized into three hierarchical levels of functions:

```mermaid
graph TD
    subgraph "Level 0: Core Utility Functions"
        RD["RD() - Round Decimal"]
        MA["MA() - Moving Average"]
        REF["REF() - Reference Past Values"]
        DIFF["DIFF() - Difference"]
        STD["STD() - Standard Deviation"]
        more_utils["(More utility functions...)"]
    end
    
    subgraph "Level 1: Application Functions"
        COUNT["COUNT() - Count Occurrences"]
        CROSS["CROSS() - Detect Crossovers"]
        EVERY["EVERY() - Check Conditions"]
        more_apps["(More application functions...)"]
    end
    
    subgraph "Level 2: Technical Indicators"
        MACD["MACD() - Moving Average\nConvergence Divergence"]
        KDJ["KDJ() - Stochastic Oscillator"]
        RSI["RSI() - Relative Strength Index"]
        BOLL["BOLL() - Bollinger Bands"]
        more_indicators["(More technical indicators...)"]
    end
    
    Level0 --> Level1
    Level0 --> Level2
    Level1 --> Level2
    
    Level0 --- RD & MA & REF & DIFF & STD & more_utils
    Level1 --- COUNT & CROSS & EVERY & more_apps
    Level2 --- MACD & KDJ & RSI & BOLL & more_indicators
```

Sources: [MyTT.py:7-55](), [MyTT.py:56-83](), [MyTT.py:86-183]()

## Extending the Codebase

### Adding a New Data Source to Ashare.py

To add a new data source implementation:

1. Create a new function following the existing pattern:

```python
def get_price_new_source(code, end_date=None, count=10, frequency='1d'):
    # 1. Implement data retrieval logic for the new source
    # 2. Transform the response into a pandas DataFrame with standard columns
    # 3. Ensure proper datetime indexing
    # 4. Return the properly formatted DataFrame
    
    # Example structure:
    # URL = f'https://new-api.example.com/quote?symbol={code}&period={frequency}'
    # data = json.loads(requests.get(URL).content)
    # df = pd.DataFrame(data, columns=['time','open','close','high','low','volume'])
    # df[['open','close','high','low','volume']] = df[['open','close','high','low','volume']].astype('float')
    # df.time = pd.to_datetime(df.time)
    # df.set_index(['time'], inplace=True)
    # df.index.name = ''
    return df
```

2. Modify the `get_price()` function to use your new data source:

```python
def get_price(code, end_date='', count=10, frequency='1d', fields=[]):
    # Process code format
    xcode = code.replace('.XSHG','').replace('.XSHE','')
    xcode = 'sh'+xcode if ('XSHG' in code) else 'sz'+xcode if ('XSHE' in code) else code
    
    if frequency in ['1d', '1w', '1M']:
        try:    return get_price_sina(xcode, end_date=end_date, count=count, frequency=frequency)
        except: 
            try: return get_price_day_tx(xcode, end_date=end_date, count=count, frequency=frequency)
            except: return get_price_new_source(xcode, end_date=end_date, count=count, frequency=frequency)
        
    # Similar modifications for minute-level data
```

Sources: [Ashare.py:49-60]()

### Requirements for New Data Sources

When implementing a new data source function:

1. **Input Parameters**: 
   - `code`: Stock code (e.g., 'sh000001' or 'sz000001')
   - `end_date`: Optional end date for the data range
   - `count`: Number of data points to retrieve
   - `frequency`: Time frame for the data ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')

2. **Return Format**:
   - A pandas DataFrame with columns: 'open', 'close', 'high', 'low', 'volume'
   - Datetime index
   - Float data types for price and volume columns

3. **Error Handling**:
   - Implement proper exception handling to support the fallback mechanism

Sources: [Ashare.py:31-47](), [Ashare.py:5-14](), [Ashare.py:17-27]()

### Adding a New Technical Indicator to MyTT.py

To add a new technical indicator:

1. Determine which level your function belongs to (typically Level 2 for indicators)
2. Implement using existing lower-level functions
3. Follow the naming and parameter conventions

Example:

```python
def NEW_INDICATOR(CLOSE, HIGH, LOW, N=14, M=6):
    """
    Calculate NEW_INDICATOR technical indicator.
    
    Parameters:
    -----------
    CLOSE : array-like
        Series of closing prices
    HIGH : array-like
        Series of high prices
    LOW : array-like
        Series of low prices
    N : int, optional (default=14)
        First parameter
    M : int, optional (default=6)
        Second parameter
    
    Returns:
    --------
    tuple
        (INDICATOR_LINE1, INDICATOR_LINE2)
    """
    # Implementation using Level 0 and Level 1 functions
    # Example:
    RANGE = HIGH - LOW
    LINE1 = MA(RANGE, N)
    LINE2 = MA(LINE1, M)
    
    return RD(LINE1), RD(LINE2)  # Use RD() to round decimal values
```

Sources: [MyTT.py:86-183]()

## Implementation Guidelines

### Design Principles

1. **Single Responsibility**: Each function should have a clear, single purpose
2. **Layered Architecture**: Build higher-level functions on top of lower-level ones
3. **Consistent Interfaces**: Maintain consistent parameter names and return formats
4. **Fallback Mechanisms**: Implement robust error handling and fallbacks

### Data Flow

The following diagram illustrates the data flow in the Ashare system:

```mermaid
sequenceDiagram
    participant User
    participant get_price as get_price()
    participant DataSources as Data Source Functions
    participant APIs as External APIs
    
    User->>get_price: Request stock data
    
    alt Daily/Weekly/Monthly Data
        get_price->>DataSources: Try get_price_sina()
        DataSources->>APIs: Request from Sina
        
        alt Sina Success
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        else Sina Failure
            get_price->>DataSources: Try get_price_day_tx()
            DataSources->>APIs: Request from Tencent
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        end
    else 1-minute Data
        get_price->>DataSources: Use get_price_min_tx()
        DataSources->>APIs: Request from Tencent
        APIs-->>DataSources: Return data
        DataSources-->>get_price: Return DataFrame
    else Other Minute Data
        get_price->>DataSources: Try get_price_sina()
        DataSources->>APIs: Request from Sina
        
        alt Sina Success
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        else Sina Failure
            get_price->>DataSources: Try get_price_min_tx()
            DataSources->>APIs: Request from Tencent
            APIs-->>DataSources: Return data
            DataSources-->>get_price: Return DataFrame
        end
    end
    
    get_price-->>User: Final DataFrame
```

Sources: [Ashare.py:49-60]()

## Testing Your Changes

### Testing New Data Sources

```python
import Ashare

# Test the function directly
df = Ashare.get_price_new_source('sh000001', count=10, frequency='1d')
print(df.head())

# Test through the main interface
df = Ashare.get_price('sh000001', count=10, frequency='1d')
print(df.head())

# Test edge cases
try:
    df = Ashare.get_price('invalid_code', count=10, frequency='1d')
except Exception as e:
    print(f"Expected error: {e}")
```

### Testing New Technical Indicators

```python
import Ashare
import MyTT
import matplotlib.pyplot as plt

# Get test data
df = Ashare.get_price('sh000001', count=100, frequency='1d')

# Calculate your indicator
line1, line2 = MyTT.NEW_INDICATOR(df.close, df.high, df.low)

# Verify results with visualization
plt.figure(figsize=(12, 6))
plt.plot(df.index, df.close, label='Close Price')
plt.plot(df.index, line1, label='Indicator Line 1')
plt.plot(df.index, line2, label='Indicator Line 2')
plt.legend()
plt.title('NEW_INDICATOR Test')
plt.show()
```

### Edge Case Testing

Always test these scenarios:

1. **Small datasets**: Ensure your function works with minimal data
2. **Missing values**: Test handling of NaN values
3. **Extreme values**: Test with unusually large or small values
4. **Parameter boundaries**: Test with edge case parameters (e.g., N=1)

## Documentation Standards

### Function Documentation

All new functions should include:

1. **Docstring** explaining the purpose and behavior
2. **Parameter descriptions** with types and default values
3. **Return value descriptions**
4. **Example usage** where appropriate

Example:

```python
def CUSTOM_MA(CLOSE, N=10):
    """
    Calculate a custom moving average.
    
    Parameters:
    -----------
    CLOSE : array-like
        Series of closing prices
    N : int, optional (default=10)
        Window period
    
    Returns:
    --------
    array-like
        Custom moving average series
    
    Example:
    --------
    >>> import MyTT
    >>> ma = MyTT.CUSTOM_MA(df.close, 10)
    """
    # Implementation...
    return result
```

## Performance Optimization

### Vectorization

Always use vectorized operations instead of loops when possible:

```python
# Inefficient
result = []
for i in range(len(prices)):
    result.append(prices[i] * 2)

# Efficient
result = prices * 2
```

### Avoid Redundant Calculations

Cache results of expensive operations:

```python
# Inefficient
def INDICATOR(CLOSE, N=20):
    line1 = MA(CLOSE, N)
    line2 = MA(CLOSE, N) + STD(CLOSE, N)  # Recalculates MA(CLOSE, N)

# Efficient
def INDICATOR(CLOSE, N=20):
    ma_n = MA(CLOSE, N)
    line1 = ma_n
    line2 = ma_n + STD(CLOSE, N)
```

### Benchmarking

For performance-critical code:

```python
import time

def benchmark_function(func, *args, **kwargs):
    start_time = time.time()
    result = func(*args, **kwargs)
    execution_time = time.time() - start_time
    print(f"{func.__name__} took {execution_time:.6f} seconds")
    return result, execution_time
```

## Contribution Process

1. **Fork** the repository
2. **Create a branch** for your feature
3. **Implement** your changes following the guidelines
4. **Test** thoroughly
5. **Document** your changes
6. **Submit** a pull request with a clear description

## Data Source API Reference

| Data Source | URL Pattern | Parameters | Coverage |
|-------------|-------------|------------|----------|
| Sina Finance | `http://money.finance.sina.com.cn/quotes_service/api/json_v2.php/CN_MarketData.getKLineData` | symbol, scale, datalen | All time frames |
| Tencent (Day) | `http://web.ifzq.gtimg.cn/appstock/app/fqkline/get` | param (code,unit,end_date,count,qfq) | Day, Week, Month |
| Tencent (Min) | `http://ifzq.gtimg.cn/appstock/app/kline/mkline` | param (code,m{ts},,count) | Minute intervals |

Sources: [Ashare.py:5-14](), [Ashare.py:17-27](), [Ashare.py:31-47]()

## MyTT Function Categories

| Level | Description | Examples | Usage |
|-------|-------------|----------|-------|
| Level 0 | Core Utility Functions | MA(), REF(), DIFF(), STD(), IF() | Basic operations on data series |
| Level 1 | Application Functions | COUNT(), EVERY(), CROSS(), EXIST() | Pattern detection and condition analysis |
| Level 2 | Technical Indicators | MACD(), KDJ(), RSI(), BOLL() | Complete technical analysis indicators |

Sources: [MyTT.py:7-55](), [MyTT.py:56-83](), [MyTT.py:86-183]()

## Summary

This development guide provides the information needed to extend and contribute to the Ashare repository. Following these guidelines ensures that your contributions maintain the consistency and quality of the codebase.

Remember these key principles:
- Build on existing components rather than reinventing
- Follow established patterns and conventions
- Optimize for performance
- Document thoroughly
- Test comprehensively