<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 12 Portfolio Management Module · fetched 2026-11-12 -->

# Portfolio Management Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financetoolkit/__init__.py](financetoolkit/__init__.py)
- [financetoolkit/discovery/discovery_controller.py](financetoolkit/discovery/discovery_controller.py)
- [financetoolkit/discovery/discovery_model.py](financetoolkit/discovery/discovery_model.py)
- [financetoolkit/fixedincome/__init__.py](financetoolkit/fixedincome/__init__.py)
- [financetoolkit/fixedincome/fred_model.py](financetoolkit/fixedincome/fred_model.py)
- [financetoolkit/portfolio/__init__.py](financetoolkit/portfolio/__init__.py)
- [financetoolkit/portfolio/config.yaml](financetoolkit/portfolio/config.yaml)
- [financetoolkit/portfolio/helpers.py](financetoolkit/portfolio/helpers.py)
- [financetoolkit/portfolio/overview_model.py](financetoolkit/portfolio/overview_model.py)
- [financetoolkit/portfolio/portfolio_controller.py](financetoolkit/portfolio/portfolio_controller.py)
- [financetoolkit/portfolio/portfolio_model.py](financetoolkit/portfolio/portfolio_model.py)

</details>



The Portfolio Management Module provides transaction-based portfolio analysis capabilities. It reads transaction history from Excel or CSV files, tracks positions over time, calculates profit and loss using multiple accounting methods, and integrates with the core Toolkit to apply all 150+ financial metrics to portfolio holdings.

This module operates as a standalone component that creates internal Toolkit instances for each asset. For information about the core Toolkit controller architecture, see [Toolkit Controller](#2.1). For details on the financial ratios and models applied to portfolio assets, see [Financial Ratios Module](#3) and [Financial Models Module](#4).

---

## Overview and Architecture

The Portfolio module follows a controller-model pattern with the `Portfolio` class as the central orchestrator. Unlike the main Toolkit which focuses on individual company analysis, the Portfolio module manages multi-asset positions with transaction-level granularity.

Title: Portfolio Module Architecture
```mermaid
graph TB
    User["User"]
    
    subgraph "Portfolio Controller"
        PC["Portfolio Class<br/>(portfolio_controller.py)"]
        Config["Configuration<br/>(config.yaml)"]
        Template["Transaction Template<br/>(Excel/CSV)"]
    end
    
    subgraph "Data Processing"
        ReadData["read_portfolio_dataset()"]
        HistData["collect_historical_data()"]
        BenchData["collect_benchmark_historical_data()"]
    end
    
    subgraph "Analysis Models"
        TransOver["create_transactions_overview()"]
        PortOver["create_portfolio_overview()"]
        TransPerf["create_transactions_performance()"]
        PosOver["create_positions_overview()"]
        PortPerf["create_portfolio_performance()"]
        PnL["create_profit_and_loss_overview()"]
    end
    
    subgraph "Integration Layer"
        ToolkitProp["portfolio.toolkit Property"]
        InternalTK["Internal Toolkit Instances<br/>(one per asset)"]
    end
    
    User --> PC
    PC --> Config
    PC --> Template
    
    PC --> ReadData
    PC --> HistData
    PC --> BenchData
    
    ReadData --> TransOver
    ReadData --> TransPerf
    HistData --> PortOver
    HistData --> PosOver
    HistData --> PortPerf
    BenchData --> PortOver
    
    TransOver --> PnL
    
    PC --> ToolkitProp
    ToolkitProp --> InternalTK
    InternalTK --> |"Access 150+ Metrics"| Ratios["Ratios Module"]
    InternalTK --> Models["Models Module"]
    InternalTK --> Perf["Performance Module"]
    InternalTK --> Risk["Risk Module"]
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:21-36](), [financetoolkit/portfolio/overview_model.py:42-103]()

---

## Portfolio Class Structure

The `Portfolio` class maintains extensive internal state to track transactions, positions, historical data, and calculated metrics across multiple time periods.

### Key Attributes

| Attribute Category | Internal Variables | Purpose |
|-------------------|-------------------|---------|
| Configuration | `_configuration_file`, `_cfg`, `_rounding` | YAML configuration and display settings |
| Dataset Management | `_portfolio_dataset`, `_raw_portfolio_dataset` | Transaction data storage |
| Historical Data | `_daily_historical_data`, `_weekly_historical_data`, `_monthly_historical_data` | Multi-period price data |
| Benchmark Data | `_daily_benchmark_data`, `_benchmark_prices`, `_latest_benchmark_price` | Benchmark tracking |
| Toolkit Integration | `_toolkit_instance`, `_benchmark_toolkit` | Internal Toolkit instances |

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:129-176]()

### Initialization Workflow

Title: Portfolio Initialization Flow
```mermaid
graph TD
    Init["Portfolio.__init__()"]
    
    CheckDataset{"portfolio_dataset<br/>provided?"}
    
    LoadExample["example=True<br/>Copy templates to<br/>current directory"]
    
    LoadConfig["Load config.yaml<br/>Default or custom"]
    
    ValidateYAML{"config.yaml<br/>valid?"}
    
    ReadDataset["read_portfolio_dataset()"]
    
    DetectColumns["Flexible column detection<br/>date_columns, ticker_columns<br/>price_columns, etc."]
    
    ParseDates["Parse dates with<br/>multiple format options"]
    
    ConvertISIN["ISIN to ticker conversion<br/>if needed"]
    
    SetAttributes["Set internal attributes:<br/>_tickers, _start_date"]
    
    Ready["Portfolio Ready<br/>Lazy loading for<br/>historical data"]
    
    Init --> CheckDataset
    CheckDataset -->|No| LoadExample
    CheckDataset -->|Yes| LoadConfig
    LoadExample --> LoadConfig
    
    LoadConfig --> ValidateYAML
    ValidateYAML -->|No| Error["Raise ValueError<br/>'File type not supported'"]
    ValidateYAML -->|Yes| ReadDataset
    
    ReadDataset --> DetectColumns
    DetectColumns --> ParseDates
    ParseDates --> ConvertISIN
    ConvertISIN --> SetAttributes
    SetAttributes --> Ready
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:38-96](), [financetoolkit/portfolio/portfolio_model.py:19-159]()

---

## Transaction Data Format and Template

The Portfolio module accepts transaction data in a standardized 6-column format, though column names are flexible due to the configuration-based detection system. For details, see [Portfolio Data Format](#12.1).

### Standard Template Structure

| Column | Required | Description | Example Values |
|--------|----------|-------------|----------------|
| Date | Yes | Transaction date | 2024-05-14 |
| Identifier | Yes | Asset ticker or ISIN | AAPL, US0378331005 |
| Currency | Yes | Transaction currency | USD, EUR, JPY |
| Volume | Yes | Number of shares (positive=buy, negative=sell) | 10, -5 |
| Price | Yes | Price per share | 150.25 |
| Costs | No | Transaction costs | -5.00, 0 |

**Sources:** [financetoolkit/portfolio/config.yaml:13-59](), [financetoolkit/portfolio/portfolio_model.py:39-51]()

---

## Portfolio Analysis Views

The Portfolio module provides four distinct views of portfolio data. For details, see [Portfolio Performance Analysis](#12.2).

### Transactions Overview
Calculates performance metrics for each individual transaction:
- **Invested Amount:** Initial investment including costs [financetoolkit/portfolio/overview_model.py:80-82]().
- **Current Value:** Current market value based on latest prices [financetoolkit/portfolio/overview_model.py:84-88]().
- **% Return:** Percentage return on the specific transaction [financetoolkit/portfolio/overview_model.py:92]().

### Portfolio Overview
Aggregated position-level metrics grouped by ticker, including:
- **Weighted Volatility:** Calculated using the covariance matrix to capture diversification benefits [financetoolkit/portfolio/overview_model.py:106-163]().
- **Weighted Beta:** Systematic risk relative to the benchmark [financetoolkit/portfolio/overview_model.py:217-234]().
- **Portfolio Weight:** Allocation based on current value [financetoolkit/portfolio/overview_model.py:236-241]().

**Sources:** [financetoolkit/portfolio/overview_model.py:42-266]()

---

## Profit and Loss Calculation

The module implements three inventory valuation methods for realized PnL tracking. For details, see [Profit and Loss Calculation](#12.3).

- **FIFO (First-In, First-Out):** Sells the oldest shares first.
- **LIFO (Last-In, First-Out):** Sells the newest shares first.
- **Average Cost:** Uses a running average purchase price.

Title: PnL Calculation Logic
```mermaid
graph TD
    Input["Transaction Data<br/>with Volume and Price"]
    
    Method{"PnL Method"}
    
    FIFO["FIFO<br/>(First-In, First-Out)"]
    LIFO["LIFO<br/>(Last-In, First-Out)"]
    AVG["AVERAGE<br/>(Average Cost)"]
    
    FIFOLogic["Maintain inventory queue<br/>Sell oldest lots first"]
    LIFOLogic["Maintain inventory stack<br/>Sell newest lots first"]
    AVGLogic["Track average cost<br/>Update on each buy"]
    
    CalcPnL["Calculate realized PnL<br/>on each sell transaction"]
    
    Output["DataFrame with:<br/>PnL, Cumulative PnL"]
    
    Input --> Method
    Method --> FIFO
    Method --> LIFO
    Method --> AVG
    
    FIFO --> FIFOLogic
    LIFO --> LIFOLogic
    AVG --> AVGLogic
    
    FIFOLogic --> CalcPnL
    LIFOLogic --> CalcPnL
    AVGLogic --> CalcPnL
    CalcPnL --> Output
```

**Sources:** [financetoolkit/portfolio/overview_model.py:533-642]()

---

## Integration with Core Toolkit

The `portfolio.toolkit` property creates a unified `Toolkit` instance that enables applying all 150+ financial metrics to portfolio holdings.

Title: Toolkit Property Integration
```mermaid
graph TB
    AccessProp["Access portfolio.toolkit"]
    
    CollectData["Call:<br/>collect_historical_data()<br/>collect_benchmark_historical_data()"]
    
    PrepareSymbols["symbols = list(tickers) + ['Portfolio']"]
    
    CalcWeights["Calculate portfolio_weights<br/>for each period"]
    
    CreateTK["Create Toolkit instance:<br/>tickers=symbols<br/>portfolio_weights=weights"]
    
    AccessProp --> CollectData
    CollectData --> PrepareSymbols
    PrepareSymbols --> CalcWeights
    CalcWeights --> CreateTK
```

**Sources:** [financetoolkit/portfolio/portfolio_controller.py:219-332]()

---

