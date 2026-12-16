<!-- source: DeepWiki mcp.deepwiki.com · repo myhhub/stock · page 1 InStock System Overview · fetched 2026-11-12 -->

# InStock System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [instock/core/tablestructure.py](instock/core/tablestructure.py)
- [instock/web/templates/index.html](instock/web/templates/index.html)

</details>



## Purpose and Scope

InStock is a comprehensive quantitative investment platform designed for capturing, analyzing, and trading stocks and ETFs. This document provides a high-level overview of the system's architecture, components, and workflows. It serves as an entry point for understanding how InStock functions and how its various modules interact.

For detailed information about specific subsystems, please refer to their respective documentation: [System Architecture](#1.1), [Data Model](#1.2), [Data Acquisition](#2), [Technical Indicators](#3.1), [Trading Strategies](#4), or [Web Interface](#5).

## System Description

InStock automates the entire stock analysis and trading workflow, including:

1. Collecting daily stock and ETF data from multiple sources
2. Calculating technical indicators (MACD, KDJ, RSI, etc.)
3. Identifying candlestick patterns
4. Analyzing chip distributions
5. Applying trading strategies
6. Backtesting performance
7. Facilitating automatic trading

The system employs a modular architecture with clearly separated layers for data acquisition, processing, analysis, and presentation. It uses scheduled jobs to process data and provides a web interface for visualization and interaction.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Data Acquisition Layer"
        StockFetch["stockfetch.py"] --> DataSource1["Eastmoney API"]
        StockFetch --> DataSource2["Sina Finance API"]
        ETFFetch["stockfetch.py (ETF)"] --> DataSource1
    end
    
    subgraph "Data Processing Layer"
        StockFetch --> Database[("MySQL Database")]
        ETFFetch --> Database
        Database --> IndicatorCalc["calculate_indicator.py"]
        Database --> PatternRecog["pattern_recognitions.py"]
        Database --> StrategyApply["strategy/*.py"]
    end
    
    subgraph "Analysis Layer"
        IndicatorCalc --> StockSelection["Stock Selection"]
        PatternRecog --> StockSelection
        StrategyApply --> StockSelection
        IndicatorCalc --> Backtesting["Backtesting"]
        PatternRecog --> Backtesting
        StrategyApply --> Backtesting
    end
    
    subgraph "Presentation Layer"
        StockSelection --> WebInterface["web_service.py"]
        Backtesting --> WebInterface
        Database --> WebInterface
    end
    
    subgraph "Execution Layer"
        StockSelection --> AutoTrading["trade_service.py"]
        Backtesting --> AutoTrading
    end
```

Sources: [README.md:8-10]()

### Core Technologies

InStock is built on a stack of Python-based technologies:

| Technology | Purpose |
|------------|---------|
| Python 3.11 | Core programming language |
| pandas, numpy | Data manipulation and numerical computing |
| TA-Lib | Technical indicator calculation |
| Bokeh | Interactive data visualization |
| PyMySQL | Database connectivity |
| Tornado | Web server |
| SpreadJS | Tabular data display |

Sources: [requirements.txt:1-17]()

## Data Processing Pipeline

InStock's data processing pipeline consists of a series of jobs that transform raw financial data into actionable insights:

```mermaid
flowchart LR
    A["Data Acquisition\nbasic_data_daily_job.py"] --> B["Basic Data Processing"]
    B --> C["Indicator Calculation\nindicators_data_daily_job.py"]
    B --> D["K-line Pattern Recognition\nklinepattern_data_daily_job.py"]
    B --> E["Strategy Execution\nstrategy_data_daily_job.py"]
    C --> F["Stock Selection"]
    D --> F
    E --> F
    C --> G["Backtesting\nbacktest_data_daily_job.py"]
    D --> G
    E --> G
    F --> G
    G --> H["Trading Decisions"]
```

Sources: [README.md:189-206]()

## Database Model

The system stores data in a relational database with tables for various types of information. Key tables include:

```mermaid
erDiagram
    CN_STOCK_SPOT ||--o{ CN_STOCK_INDICATORS : "has indicators"
    CN_STOCK_SPOT ||--o{ CN_STOCK_PATTERN : "has patterns"
    CN_STOCK_SPOT ||--o{ CN_STOCK_STRATEGIES : "has strategy results"
    CN_STOCK_SPOT ||--o{ CN_STOCK_FUND_FLOW : "has fund flow"
    CN_STOCK_SPOT ||--o{ CN_STOCK_BONUS : "has dividends"
    CN_STOCK_SPOT ||--o{ CN_STOCK_TOP : "has top rankings"
    CN_STOCK_SPOT ||--o{ CN_STOCK_BLOCKTRADE : "has block trades"
    CN_STOCK_SPOT ||--o{ CN_STOCK_BACKTEST_DATA : "has backtests"
    
    CN_ETF_SPOT ||--o{ CN_STOCK_BACKTEST_DATA : "has backtests"
    
    CN_STOCK_SELECTION ||--o{ CN_STOCK_SPOT : "selects"
    CN_STOCK_ATTENTION ||--o{ CN_STOCK_SPOT : "watches"
    
    CN_STOCK_SPOT {
        date date
        code string
        name string
        open_price float
        close_price float
        high_price float
        low_price float
        volume float
        deal_amount float
        turnoverrate float
    }
    
    CN_STOCK_INDICATORS {
        date date
        code string
        macd float
        kdjk float
        rsi float
        boll_ub float
        boll float
        boll_lb float
    }
    
    CN_STOCK_PATTERN {
        date date
        code string
        cdl2crows int
        cdl3blackcrows int
        cdlengulfing int
        cdlhammer int
    }
```

Sources: [instock/core/tablestructure.py:21-275](), [instock/core/tablestructure.py:355-391](), [instock/core/tablestructure.py:512-518]()

## Technical Indicators

InStock calculates a wide range of technical indicators to help identify trading opportunities:

| Category | Indicators |
|----------|------------|
| Trend | MACD, MA, TEMA, DMA, SAR, Supertrend |
| Momentum | RSI, KDJ, CCI, ROC, Stochastic RSI |
| Volatility | Bollinger Bands, ATR, VHF, ENE |
| Volume | OBV, VR, MFI, VWMA |
| Others | TRIX, TRMA, CR, DMI, ADX, BRAR, EMV, BIAS, PPO, WT, DPO, RVI, FI |

The indicators are calculated using TA-Lib and custom formulas to ensure accuracy and consistency with popular trading platforms.

Sources: [README.md:41-48](), [instock/core/tablestructure.py:279-353]()

## Trading Strategies

InStock implements multiple trading strategies that can be used for stock selection:

```mermaid
classDiagram
    class StrategyModule {
        +check()
    }
    
    class VolumeIncrease {
        +check_volume()
        "Identifies stocks with significant volume increase"
    }
    
    class TurtleTrade {
        +check_enter()
        "Implements the Turtle Trading System rules"
    }
    
    class ParkingApron {
        +check()
        "Identifies consolidation patterns after sharp rises"
    }
    
    class BacktraceMA250 {
        +check()
        "Identifies stocks pulling back to yearly moving average"
    }
    
    class BreakthroughPlatform {
        +check()
        "Identifies stocks breaking out of consolidation"
    }
    
    class LowATR {
        +check_low_increase()
        "Identifies low volatility growth stocks"
    }
    
    class ClimaxLimitdown {
        +check()
        "Identifies stocks with panic selling on high volume"
    }
    
    StrategyModule <|-- VolumeIncrease
    StrategyModule <|-- TurtleTrade
    StrategyModule <|-- ParkingApron
    StrategyModule <|-- BacktraceMA250
    StrategyModule <|-- BreakthroughPlatform
    StrategyModule <|-- LowATR
    StrategyModule <|-- ClimaxLimitdown
```

Sources: [instock/core/tablestructure.py:7-16](), [instock/core/tablestructure.py:368-391]()

## Operational Flow

The system operates through scheduled jobs that run at specific times to process data and update the database:

```mermaid
sequenceDiagram
    participant Cron as "Cron Scheduler"
    participant Jobs as "execute_daily_job.py"
    participant DB as "MySQL Database"
    participant Web as "web_service.py"
    participant User as "User"
    
    Cron->>Jobs: Trigger daily data processing
    Jobs->>Jobs: Determine which jobs to run
    Jobs->>DB: Fetch stock/ETF data (basic_data_daily_job.py)
    Jobs->>DB: Calculate indicators (indicators_data_daily_job.py)
    Jobs->>DB: Identify K-line patterns (klinepattern_data_daily_job.py)
    Jobs->>DB: Apply strategies (strategy_data_daily_job.py)
    Jobs->>DB: Perform backtesting (backtest_data_daily_job.py)
    
    User->>Web: Access dashboard
    Web->>DB: Query processed data
    DB->>Web: Return results
    Web->>User: Display visualizations using Bokeh
    
    User->>Web: Stock selection request
    Web->>DB: Query selection criteria
    DB->>Web: Return matching stocks
    Web->>User: Display results
    
    User->>Web: View stock details
    Web->>DB: Query stock indicators
    DB->>Web: Return indicator data
    Web->>User: Display visualizations
```

Sources: [README.md:361-385]()

## Web Interface

The system provides a web interface for users to interact with the data and visualize results:

```mermaid
graph TD
    subgraph "Web Service Components"
        WebServer["Tornado Web Server\nweb_service.py"]
        DataHandlers["Data Handlers\nControls/Requests"]
        Templates["HTML Templates\n/templates/*.html"]
        Visualizations["Bokeh Visualizations"]
    end
    
    User["User Browser"] --> WebServer
    WebServer --> DataHandlers
    DataHandlers --> Database[("MySQL Database")]
    Database --> DataHandlers
    DataHandlers --> Templates
    DataHandlers --> Visualizations
    Templates --> User
    Visualizations --> User
```

The web interface includes dashboards for:
- Stock screening and selection
- Technical indicator visualization
- K-line pattern recognition
- Strategy performance
- Backtesting results
- Trading logs

Sources: [instock/web/templates/stock_indicators.html:1-31](), [README.md:27-29](), [README.md:52-53]()

## Deployment Options

InStock can be deployed in two ways:

1. **Traditional Installation**:
   - Install Python, MySQL, TA-Lib, and dependencies
   - Configure database connection
   - Run jobs manually or schedule with cron
   - Start web server

2. **Docker Deployment**:
   - Pull the Docker image from Docker Hub
   - Configure database connection
   - Run container with appropriate environment variables
   - System automatically runs scheduled jobs

The Docker image is optimized for easy deployment and requires minimal configuration.

Sources: [README.md:231-496]()

## Conclusion

InStock provides a comprehensive platform for quantitative stock analysis and trading with a modular architecture that allows for flexibility and extensibility. The system automates data acquisition, analysis, and visualization, enabling users to make informed investment decisions based on technical indicators, pattern recognition, and backtesting results.

---

