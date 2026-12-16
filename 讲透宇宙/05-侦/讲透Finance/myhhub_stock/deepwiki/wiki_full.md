# Page: InStock System Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [instock/core/tablestructure.py](instock/core/tablestructure.py)
- [instock/job/init_job.py](instock/job/init_job.py)
- [instock/lib/database.py](instock/lib/database.py)
- [instock/web/templates/index.html](instock/web/templates/index.html)
- [instock/web/templates/stock_indicators.html](instock/web/templates/stock_indicators.html)
- [instock/web/web_service.py](instock/web/web_service.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed technical overview of the InStock quantitative investment system's modular architecture, focusing on component relationships, data flow patterns, and the underlying technology stack. It covers the system's layered architecture from data acquisition through web presentation, including database schema design and inter-component communication patterns.

For information about specific data processing workflows, see [Daily Data Processing Jobs](#2.3). For web interface implementation details, see [Web Application Architecture](#5.1).

## Overall System Architecture

The InStock system follows a layered architecture pattern with clear separation of concerns across data acquisition, processing, storage, and presentation layers.

```mermaid
graph TB
    subgraph "External Data Sources"
        EastMoney["东方财富网 APIs"]
        SinaFinance["新浪财经 APIs"] 
        MarketAPIs["Other Market Data APIs"]
    end
    
    subgraph "Data Acquisition Layer"
        DataCrawlers["Data Crawling Modules<br/>stock_fund_em, stock_hist_em"]
        ProxyMgmt["singleton_proxy<br/>Proxy Management"]
        StockFetch["stockfetch.py<br/>Unified Data Interface"]
    end
    
    subgraph "Core Processing Engine"
        TechAnalysis["calculate_indicator.py<br/>Technical Analysis"]
        PatternRec["pattern_recognitions.py<br/>K-line Pattern Recognition"]
        Strategies["strategy modules<br/>Trading Strategy Engine"]
        Backtesting["backtest modules<br/>Performance Analysis"]
    end
    
    subgraph "Data Persistence Layer"
        DatabaseConn["database.py<br/>Connection Management"]
        TableStructure["tablestructure.py<br/>Schema Definitions"]
        MySQLDB[("MySQL Database<br/>instockdb")]
    end
    
    subgraph "Web Interface Layer"
        WebService["web_service.py<br/>Tornado Server"]
        DataHandlers["dataTableHandler.py<br/>dataIndicatorsHandler.py"]
        Templates["Jinja2 Templates<br/>HTML Generation"]
        Visualization["Bokeh Charts<br/>Interactive K-line"]
    end
    
    subgraph "Job Orchestration System" 
        JobExecutor["execute_daily_job.py<br/>Main Orchestrator"]
        DailyJobs["*_daily_job.py<br/>Batch Processing"]
        JobScheduler["run_job.sh/bat<br/>System Scripts"]
    end
    
    EastMoney --> DataCrawlers
    SinaFinance --> DataCrawlers
    MarketAPIs --> DataCrawlers
    
    DataCrawlers --> StockFetch
    ProxyMgmt --> DataCrawlers
    StockFetch --> DatabaseConn
    
    DatabaseConn --> MySQLDB
    TableStructure --> DatabaseConn
    MySQLDB --> TechAnalysis
    MySQLDB --> PatternRec
    MySQLDB --> Strategies
    
    TechAnalysis --> MySQLDB
    PatternRec --> MySQLDB
    Strategies --> Backtesting
    Backtesting --> MySQLDB
    
    MySQLDB --> DataHandlers
    DataHandlers --> WebService
    WebService --> Templates
    Templates --> Visualization
    
    JobScheduler --> JobExecutor
    JobExecutor --> DailyJobs
    DailyJobs --> StockFetch
    DailyJobs --> TechAnalysis
    DailyJobs --> PatternRec
    DailyJobs --> Strategies
```

**Sources:** [instock/core/tablestructure.py:1-565](), [instock/web/web_service.py:35-86](), [instock/lib/database.py:1-207](), [README.md:1-565]()

## Technology Stack

The system is built on a modern Python-based technology stack designed for high-performance financial data processing and web-based visualization.

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Web Framework** | Tornado 6.5.1 | Asynchronous web server and HTTP client |
| **Database** | MySQL/MariaDB | Primary data persistence |
| **Database ORM** | SQLAlchemy 2.0.41 | Database schema management and queries |
| **Database Connector** | PyMySQL 1.1.1 | MySQL database connectivity |
| **Technical Analysis** | TA-Lib 0.6.4 | Financial technical indicator calculations |
| **Data Processing** | pandas 2.3.1, numpy 2.3.1 | Data manipulation and numerical computation |
| **Web Templates** | Jinja2 (via Tornado) | HTML template rendering |
| **Visualization** | Bokeh 3.6.2 | Interactive financial charts and plots |
| **HTTP Requests** | requests 2.32.4 | External API data fetching |
| **JavaScript Engine** | py_mini_racer 0.6.0 | JavaScript execution for data parsing |
| **Logging** | Logbook 1.8.2 | Application logging and monitoring |
| **Containerization** | Docker | Application deployment and isolation |

**Sources:** [requirements.txt:1-17]()

## Core Architectural Layers

### Data Acquisition Layer

The data acquisition layer implements a unified interface for fetching financial data from multiple external sources with built-in proxy management and error handling.

```mermaid
graph LR
    subgraph "External Sources"
        EM["东方财富网<br/>Eastmoney"]
        SF["新浪财经<br/>Sina Finance"]  
        Other["Other APIs"]
    end
    
    subgraph "Acquisition Components"
        ProxyMgr["singleton_proxy<br/>Proxy Pool Management"]
        StockFetchInterface["stockfetch.py<br/>Unified Data Interface"]
        CrawlingModules["Data Crawling Modules<br/>stock_*_em.py functions"]
    end
    
    subgraph "Data Normalization"
        DataProcessing["Data Cleaning<br/>Format Standardization"]
        DataValidation["Input Validation<br/>Error Handling"]
    end
    
    EM --> CrawlingModules
    SF --> CrawlingModules
    Other --> CrawlingModules
    
    ProxyMgr --> CrawlingModules
    CrawlingModules --> StockFetchInterface
    StockFetchInterface --> DataProcessing
    DataProcessing --> DataValidation
```

**Sources:** [instock/core/tablestructure.py:7-16](), [README.md:208-210]()

### Processing Engine Layer  

The processing engine implements comprehensive financial analysis capabilities including technical indicators, pattern recognition, and trading strategy evaluation.

```mermaid
graph TB
    subgraph "Technical Analysis Engine"
        TechIndicators["calculate_indicator.py<br/>80+ Technical Indicators"]
        TALib["TA-Lib Integration<br/>MACD, RSI, BOLL, KDJ"]
        CustomIndicators["Custom Indicators<br/>CYQ, Chip Distribution"]
    end
    
    subgraph "Pattern Recognition Engine"
        KLinePatterns["pattern_recognitions.py<br/>61 K-line Patterns"]
        PatternLib["TA-Lib Pattern Functions<br/>CDL* Functions"]
        PatternResults["Pattern Classification<br/>Buy/Sell/Neutral Signals"]
    end
    
    subgraph "Strategy Engine"
        StrategyModules["Strategy Implementations<br/>enter.py, turtle_trade.py, etc."]
        StrategyFramework["Strategy Base Classes<br/>Common Strategy Interface"]
        BacktestEngine["Backtesting Framework<br/>Performance Metrics"]
    end
    
    TechIndicators --> TALib
    TechIndicators --> CustomIndicators
    
    KLinePatterns --> PatternLib
    PatternLib --> PatternResults
    
    StrategyModules --> StrategyFramework
    StrategyFramework --> BacktestEngine
    
    TechIndicators --> StrategyModules
    PatternResults --> StrategyModules
```

**Sources:** [instock/core/tablestructure.py:279-353](), [instock/core/tablestructure.py:394-467](), [instock/core/tablestructure.py:368-392]()

## Data Flow Architecture

The system implements a multi-stage data processing pipeline with clear data flow patterns from ingestion through analysis to presentation.

```mermaid
graph TD
    subgraph "Data Ingestion Pipeline"
        A["External Market APIs"] --> B["Data Crawling<br/>Modules"]
        B --> C["Data Normalization<br/>& Validation"]
        C --> D["Database Storage<br/>Raw Market Data"]
    end
    
    subgraph "Analysis Pipeline"
        D --> E["Technical Indicators<br/>calculate_indicator.py"]
        D --> F["Pattern Recognition<br/>pattern_recognitions.py"]
        D --> G["Strategy Analysis<br/>strategy modules"]
        
        E --> H["cn_stock_indicators<br/>Table Storage"]
        F --> I["cn_stock_kline_pattern<br/>Table Storage"] 
        G --> J["cn_stock_strategies*<br/>Table Storage"]
        
        H --> K["Backtesting Engine<br/>Performance Analysis"]
        I --> K
        J --> K
        
        K --> L["cn_stock_backtest_data<br/>Results Storage"]
    end
    
    subgraph "Presentation Pipeline"
        L --> M["Web API Handlers<br/>dataTableHandler.py"]
        H --> M
        I --> M
        J --> M
        
        M --> N["Template Rendering<br/>Jinja2 Templates"]
        M --> O["Data Visualization<br/>Bokeh Charts"]
        
        N --> P["Web Interface<br/>User Interaction"]
        O --> P
    end
```

**Sources:** [instock/core/tablestructure.py:45-86](), [instock/core/tablestructure.py:355-367](), [instock/core/tablestructure.py:275-277]()

## Database Schema Architecture

The system uses a comprehensive MySQL database schema designed for efficient storage and retrieval of financial market data and analysis results.

```mermaid
erDiagram
    cn_stock_spot {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        new_price FLOAT
        change_rate FLOAT
        volume BIGINT
        deal_amount BIGINT
        basic_eps FLOAT
        pe FLOAT
        total_market_cap BIGINT
    }
    
    cn_stock_indicators {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        macd FLOAT
        kdjk FLOAT
        rsi FLOAT
        boll_ub FLOAT
        cr FLOAT
        vr FLOAT
    }
    
    cn_stock_kline_pattern {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        hammer SmallInteger
        doji SmallInteger
        engulfing SmallInteger
        tow_crows SmallInteger
        three_black_crows SmallInteger
    }
    
    cn_stock_strategies_enter {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        rate_1 FLOAT
        rate_5 FLOAT
        rate_10 FLOAT
    }
    
    cn_stock_backtest_data {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        rate_1 FLOAT
        rate_3 FLOAT
        rate_5 FLOAT
    }
    
    cn_stock_attention {
        datetime DATETIME
        code VARCHAR PK
    }
    
    cn_stock_fund_flow {
        date DATE PK
        code VARCHAR PK
        name VARCHAR
        fund_amount BIGINT
        fund_rate FLOAT
    }
    
    cn_stock_spot ||--|| cn_stock_indicators : "code, date"
    cn_stock_spot ||--|| cn_stock_kline_pattern : "code, date" 
    cn_stock_spot ||--|| cn_stock_strategies_enter : "code, date"
    cn_stock_indicators ||--|| cn_stock_backtest_data : "code, date"
    cn_stock_spot ||--|| cn_stock_fund_flow : "code, date"
```

**Sources:** [instock/core/tablestructure.py:24-86](), [instock/core/tablestructure.py:355-367](), [instock/core/tablestructure.py:394-467](), [instock/core/tablestructure.py:275-277]()

## Web Application Architecture

The web interface layer implements a Tornado-based asynchronous web server with modular request handlers and template-based rendering.

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser<br/>Desktop/Mobile"]
        JavaScript["Client-side Scripts<br/>jQuery, Bokeh, SpreadJS"]
    end
    
    subgraph "Tornado Web Server"
        Application["Application<br/>web_service.py:35-60"]
        
        subgraph "Request Handlers"
            HomeHandler["HomeHandler<br/>web_service.py:63-68"]
            DataTableHandler["GetStockDataHandler<br/>dataTableHandler.py"]
            DataIndicatorsHandler["GetDataIndicatorsHandler<br/>dataIndicatorsHandler.py"]
            AttentionHandler["SaveCollectHandler<br/>dataIndicatorsHandler.py"]
        end
        
        subgraph "Template System"
            Jinja2Templates["Jinja2 Templates<br/>templates/*.html"]
            StaticAssets["Static Assets<br/>CSS, JS, Images"]
            BokehCharts["Bokeh Visualization<br/>Interactive K-line Charts"]
        end
    end
    
    subgraph "Data Access Layer"
        TornDB["torndb.Connection<br/>web_service.py:59"]
        DatabaseConfig["MYSQL_CONN_TORNDB<br/>database.py:45-46"]
    end
    
    Browser --> Application
    Application --> HomeHandler
    Application --> DataTableHandler
    Application --> DataIndicatorsHandler
    Application --> AttentionHandler
    
    HomeHandler --> Jinja2Templates
    DataTableHandler --> TornDB
    DataIndicatorsHandler --> BokehCharts
    
    Jinja2Templates --> JavaScript
    BokehCharts --> JavaScript
    JavaScript --> Browser
    
    TornDB --> DatabaseConfig
```

**Sources:** [instock/web/web_service.py:35-86](), [instock/lib/database.py:45-46](), [instock/web/templates/stock_indicators.html:1-31]()

## Database Connection and Management

The system implements a comprehensive database layer with connection pooling, transaction management, and schema automation.

```mermaid
graph TD
    subgraph "Database Configuration"
        EnvConfig["Environment Variables<br/>db_host, db_user, db_password"]
        DatabaseConfig["database.py<br/>Connection Configuration"]
        ConnStrings["Connection String Generation<br/>MYSQL_CONN_URL, MYSQL_CONN_DBAPI"]
    end
    
    subgraph "Connection Management"
        SQLAlchemyEngine["create_engine()<br/>database.py:50-56"]
        PyMySQLConn["get_connection()<br/>database.py:60-65"]
        TornDBConn["torndb.Connection<br/>web_service.py:59"]
    end
    
    subgraph "Database Operations"
        DataInsertion["insert_db_from_df()<br/>database.py:69-114"]
        DataUpdate["update_db_from_df()<br/>database.py:117-155"]
        SQLExecution["executeSql(), executeSqlFetch()<br/>database.py:172-191"]
        SchemaInspection["Table Existence Checks<br/>database.py:158-169"]
    end
    
    subgraph "Schema Management"
        TableCreation["CREATE TABLE IF NOT EXISTS<br/>init_job.py:37-43"]
        PrimaryKeyCreation["ALTER TABLE ADD PRIMARY KEY<br/>database.py:108"]
        IndexCreation["ALTER TABLE ADD INDEX<br/>database.py:111"]
    end
    
    EnvConfig --> DatabaseConfig
    DatabaseConfig --> ConnStrings
    ConnStrings --> SQLAlchemyEngine
    ConnStrings --> PyMySQLConn
    ConnStrings --> TornDBConn
    
    SQLAlchemyEngine --> DataInsertion
    PyMySQLConn --> DataUpdate
    PyMySQLConn --> SQLExecution
    PyMySQLConn --> SchemaInspection
    
    SchemaInspection --> TableCreation
    DataInsertion --> PrimaryKeyCreation
    PrimaryKeyCreation --> IndexCreation
```

**Sources:** [instock/lib/database.py:14-46](), [instock/lib/database.py:49-65](), [instock/lib/database.py:69-114](), [instock/job/init_job.py:34-44]()

---

# Page: Data Model and Database Schema

# Data Model and Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [instock/core/tablestructure.py](instock/core/tablestructure.py)
- [instock/job/init_job.py](instock/job/init_job.py)
- [instock/lib/database.py](instock/lib/database.py)
- [instock/web/templates/index.html](instock/web/templates/index.html)
- [instock/web/web_service.py](instock/web/web_service.py)

</details>



This document provides a comprehensive overview of the InStock system's database architecture, table structures, and data relationships. It covers the MySQL-based database design that stores market data, technical indicators, trading strategies, and user preferences.

For information about how data flows into these tables from external sources, see [Data Acquisition and Processing](#2). For details on how the web interface queries this data, see [Web Interface and Visualization](#5).

## Database Architecture Overview

The InStock system uses MySQL as its primary database engine, with a single database instance (`instockdb`) containing multiple related table groups. The database is designed to support both real-time data ingestion and historical analysis workflows.

```mermaid
graph TB
    subgraph "External Data Sources"
        APIs["External APIs<br/>(Eastmoney, Sina)"]
    end
    
    subgraph "InStock Database (instockdb)"
        subgraph "Core Market Data"
            SPOT["cn_stock_spot<br/>cn_etf_spot"]
            HIST["Historical Price Data"]
        end
        
        subgraph "Analysis Results" 
            INDICATORS["cn_stock_indicators"]
            PATTERNS["cn_stock_kline_pattern"]
            STRATEGIES["cn_stock_strategy_*"]
        end
        
        subgraph "Market Intelligence"
            FUNDFLOW["cn_stock_fund_flow"]
            BONUS["cn_stock_bonus"] 
            TOP["cn_stock_top"]
            BLOCKTRADE["cn_stock_blocktrade"]
        end
        
        subgraph "Performance Data"
            BACKTEST["cn_stock_backtest_data"]
            RATES["Rate Fields (1-100 days)"]
        end
        
        subgraph "User Data"
            ATTENTION["cn_stock_attention"]
        end
    end
    
    subgraph "Application Layer"
        WEBSERVICE["web_service.py<br/>TornDB Connection"]
        JOBS["Daily Job Scripts<br/>DataFrame Operations"]
    end
    
    APIs --> SPOT
    SPOT --> INDICATORS
    SPOT --> PATTERNS
    INDICATORS --> STRATEGIES
    STRATEGIES --> BACKTEST
    
    WEBSERVICE --> SPOT
    WEBSERVICE --> INDICATORS
    WEBSERVICE --> ATTENTION
    
    JOBS --> SPOT
    JOBS --> INDICATORS
    JOBS --> PATTERNS
```

**Sources:** [instock/core/tablestructure.py:1-570](), [instock/lib/database.py:14-46](), [instock/job/init_job.py:33-43]()

## Database Connection and Configuration

The system supports flexible database configuration through environment variables and provides multiple connection interfaces for different use cases.

### Connection Configuration

| Parameter | Default | Environment Variable | Purpose |
|-----------|---------|---------------------|---------|
| `db_host` | "localhost" | `db_host` | Database server host |
| `db_user` | "root" | `db_user` | Database username |
| `db_password` | "root" | `db_password` | Database password |
| `db_database` | "instockdb" | `db_database` | Database name |
| `db_port` | 3306 | `db_port` | Database port |
| `db_charset` | "utf8mb4" | - | Character encoding |

### Connection Interfaces

The system provides three distinct connection patterns:

```mermaid
graph LR
    subgraph "Connection Types"
        SQLALCHEMY["SQLAlchemy Engine<br/>create_engine()"]
        DBAPI["PyMySQL DBAPI<br/>pymysql.connect()"] 
        TORNDB["TornDB Connection<br/>tornado web framework"]
    end
    
    subgraph "Use Cases"
        PANDAS["pandas.to_sql()<br/>DataFrame operations"]
        RAWSQL["Raw SQL execution<br/>CRUD operations"]
        WEBQUERIES["Web request handlers<br/>Query operations"]
    end
    
    SQLALCHEMY --> PANDAS
    DBAPI --> RAWSQL
    TORNDB --> WEBQUERIES
```

**Sources:** [instock/lib/database.py:38-46](), [instock/web/web_service.py:59]()

## Core Table Structure Categories

The database schema is organized into logical categories based on data type and usage patterns.

### Market Data Tables

These tables store raw and processed market data from external sources:

| Table Name | Purpose | Key Fields | Update Frequency |
|------------|---------|------------|------------------|
| `cn_stock_spot` | Daily stock data | `date`, `code`, `new_price`, `volume` | Daily (real-time) |
| `cn_etf_spot` | Daily ETF data | `date`, `code`, `new_price`, `volume` | Daily (real-time) |
| `cn_stock_fund_flow` | Capital flow data | `date`, `code`, `fund_amount` | Daily |
| `cn_stock_bonus` | Dividend/split data | `date`, `code`, `bonusaward_rate` | As announced |

### Technical Analysis Tables

These tables store calculated indicators and pattern recognition results:

```mermaid
erDiagram
    cn_stock_indicators {
        DATE date PK
        VARCHAR code PK  
        VARCHAR name
        FLOAT macd
        FLOAT kdjk
        FLOAT rsi
        FLOAT boll_ub
        FLOAT cci
    }
    
    cn_stock_kline_pattern {
        DATE date PK
        VARCHAR code PK
        VARCHAR name
        SmallInteger hammer
        SmallInteger doji
        SmallInteger engulfing
        SmallInteger morning_star
    }
    
    cn_stock_spot {
        DATE date PK
        VARCHAR code PK
        VARCHAR name
        FLOAT new_price
        FLOAT change_rate
        BIGINT volume
    }
    
    cn_stock_spot ||--o{ cn_stock_indicators : "code, date"
    cn_stock_spot ||--o{ cn_stock_kline_pattern : "code, date"
```

The technical indicators table includes over 50 different indicators defined in `STOCK_STATS_DATA`:

- **Trend Indicators**: MACD, DMA, TEMA
- **Momentum Indicators**: RSI, KDJ, CCI, ROC  
- **Volatility Indicators**: BOLL, ATR, Supertrend
- **Volume Indicators**: OBV, MFI, VR

**Sources:** [instock/core/tablestructure.py:279-353](), [instock/core/tablestructure.py:355-357](), [instock/core/tablestructure.py:394-570]()

### Strategy Tables

The system maintains separate tables for each trading strategy, all following a common schema pattern:

```mermaid
graph TB
    subgraph "Strategy Table Pattern"
        BASE["Base Columns:<br/>date, code, name"]
        RATES["Rate Fields:<br/>rate_1 to rate_100<br/>(N-day returns)"]
        FOREIGN["Foreign Key Reference<br/>cn_stock_foreign_key"]
    end
    
    subgraph "Individual Strategy Tables"
        ENTER["cn_stock_strategy_enter<br/>(Volume Surge)"]
        TURTLE["cn_stock_strategy_turtle_trade<br/>(Turtle Trading)"]
        PLATFORM["cn_stock_strategy_breakthrough_platform<br/>(Platform Breakthrough)"]
        MA250["cn_stock_strategy_backtrace_ma250<br/>(MA250 Pullback)"]
    end
    
    BASE --> ENTER
    BASE --> TURTLE  
    BASE --> PLATFORM
    BASE --> MA250
    
    RATES --> ENTER
    RATES --> TURTLE
    RATES --> PLATFORM  
    RATES --> MA250
```

Each strategy table includes:
- **Identification**: `date`, `code`, `name` 
- **Performance Tracking**: `rate_1` through `rate_100` (1-100 day forward returns)
- **Strategy Logic**: Implemented in corresponding strategy modules

**Sources:** [instock/core/tablestructure.py:368-392](), [instock/core/tablestructure.py:275-277]()

## Data Types and Schema Design

### Primary Data Types

The system uses SQLAlchemy type definitions with MySQL-specific optimizations:

| SQLAlchemy Type | MySQL Mapping | Usage |
|-----------------|---------------|-------|
| `DATE` | DATE | Trading dates, record dates |
| `VARCHAR(6, utf8mb4_general_ci)` | VARCHAR(6) | Stock/ETF codes |
| `VARCHAR(20, utf8mb4_general_ci)` | VARCHAR(20) | Stock names |
| `FLOAT` | FLOAT | Prices, rates, indicators |
| `BIGINT` | BIGINT | Volumes, market caps |
| `SmallInteger` | SMALLINT | Pattern recognition results |
| `DATETIME` | DATETIME | Timestamps |

### Pattern Recognition Schema

K-line pattern tables use `SmallInteger` fields that return standardized values:

| Value | Meaning |
|-------|---------|
| `-100` to `-1` | Bearish signal strength |
| `0` | Pattern not detected |
| `1` to `100` | Bullish signal strength |

**Sources:** [instock/core/tablestructure.py:4-6](), [instock/core/tablestructure.py:22]()

## Database Operations and Data Flow

### Data Insertion Pipeline

The system uses a sophisticated data insertion pipeline that handles both initial creation and ongoing updates:

```mermaid
graph TB
    subgraph "Data Sources"
        CRAWLERS["Data Crawlers<br/>(stock_*_em modules)"]
        CALC["Calculation Engines<br/>(calculate_indicator.py)"]
    end
    
    subgraph "Processing Layer"
        DF["pandas DataFrame<br/>Data Transformation"]
        VALIDATION["Data Validation<br/>& Normalization"]
    end
    
    subgraph "Database Layer"
        ENGINE["SQLAlchemy Engine<br/>Connection Pool"]
        INSPECTION["Table Inspection<br/>Primary Key Check"]
        INSERTION["Batch Insert<br/>insert_db_from_df()"]
        INDEXING["Index Creation<br/>Primary Keys & Indexes"]
    end
    
    CRAWLERS --> DF
    CALC --> DF
    DF --> VALIDATION
    VALIDATION --> ENGINE
    ENGINE --> INSPECTION
    INSPECTION --> INSERTION
    INSERTION --> INDEXING
```

### Key Database Functions

The `database.py` module provides several critical functions:

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `insert_db_from_df()` | Insert DataFrame to table | Bulk data loading |
| `update_db_from_df()` | Update existing records | Data corrections |
| `executeSql()` | Execute raw SQL | Schema operations |
| `executeSqlFetch()` | Query with results | Data retrieval |
| `checkTableIsExist()` | Table existence check | Initialization |

**Sources:** [instock/lib/database.py:69-114](), [instock/lib/database.py:117-155](), [instock/lib/database.py:157-168]()

## Indexing and Performance Optimization

### Primary Key Strategy

All tables use composite primary keys for optimal query performance:

```sql
PRIMARY KEY (date, code)
```

### Index Patterns

Common index patterns used throughout the system:

| Index Type | Fields | Purpose |
|------------|--------|---------|
| Primary Key | `(date, code)` | Unique record identification |
| Date Index | `date` | Time-series queries |
| Code Index | `code` | Stock-specific lookups |
| Composite Index | `(code, date)` | Stock history queries |

### Auto-Index Creation

The system automatically creates indexes during table initialization:

```mermaid
graph LR
    INSERT["insert_db_from_df()"] --> INSPECT["inspect.get_pk_constraint()"]
    INSPECT --> CHECK{"Primary Key<br/>Exists?"}
    CHECK -->|No| CREATE["ALTER TABLE ADD PRIMARY KEY"]
    CREATE --> INDEXES["CREATE ADDITIONAL INDEXES"]
    CHECK -->|Yes| COMPLETE["Complete"]
    INDEXES --> COMPLETE
```

**Sources:** [instock/lib/database.py:102-113](), [instock/job/init_job.py:37-43]()

## Data Consistency and Integrity

### Foreign Key Relationships

The system maintains referential integrity through a base foreign key pattern:

```mermaid
erDiagram
    cn_stock_foreign_key {
        DATE date PK
        VARCHAR code PK
        VARCHAR name
    }
    
    cn_stock_indicators {
        DATE date PK
        VARCHAR code PK
        VARCHAR name
        FLOAT indicators
    }
    
    cn_stock_strategies {
        DATE date PK
        VARCHAR code PK  
        VARCHAR name
        FLOAT rate_fields
    }
    
    cn_stock_foreign_key ||--o{ cn_stock_indicators : "date,code"
    cn_stock_foreign_key ||--o{ cn_stock_strategies : "date,code"
```

### Data Validation

The system implements validation at multiple levels:

1. **Type Validation**: SQLAlchemy type constraints
2. **Size Constraints**: VARCHAR length limits  
3. **Null Handling**: Explicit NULL value management
4. **Duplicate Prevention**: Primary key constraints

**Sources:** [instock/core/tablestructure.py:270-273](), [instock/lib/database.py:118-119]()

## Database Initialization and Deployment

### Initialization Process

Database setup follows a structured initialization sequence:

```mermaid
graph TB
    START["init_job.py<br/>Database Check"] --> CHECK{"Database<br/>Exists?"}
    CHECK -->|No| CREATE["create_new_database()<br/>CREATE DATABASE instockdb"]
    CREATE --> TABLES["create_new_base_table()<br/>CREATE TABLE cn_stock_attention"]
    CHECK -->|Yes| READY["Database Ready"]
    TABLES --> READY
    
    subgraph "Configuration Sources"
        ENV["Environment Variables<br/>Docker -e parameters"]
        DEFAULTS["Default Values<br/>localhost:3306"]
    end
    
    ENV --> START
    DEFAULTS --> START
```

The initialization creates the core `cn_stock_attention` table as a bootstrap table, with other tables created dynamically as data is inserted.

**Sources:** [instock/job/init_job.py:19-61](), [instock/lib/database.py:21-36]()

---

# Page: Data Acquisition and Processing

# Data Acquisition and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/crawling/fund_etf_em.py](instock/core/crawling/fund_etf_em.py)
- [instock/core/crawling/stock_fund_em.py](instock/core/crawling/stock_fund_em.py)
- [instock/core/crawling/stock_hist_em.py](instock/core/crawling/stock_hist_em.py)
- [instock/core/singleton_stock_web_module_data.py](instock/core/singleton_stock_web_module_data.py)
- [instock/core/stockfetch.py](instock/core/stockfetch.py)
- [instock/job/basic_data_other_daily_job.py](instock/job/basic_data_other_daily_job.py)

</details>



## Overview

The Data Acquisition and Processing system forms the foundation of the InStock quantitative investment platform. This comprehensive system handles the complete data lifecycle from external source collection through normalized storage and processing. The system operates through three main subsystems that work together to provide clean, structured financial data for analysis and strategy execution.

The system architecture encompasses:
- **External Data Sources and Crawling** (detailed in [2.1](#2.1)): Interfaces with Eastmoney, Sina Finance, and other financial data providers
- **Stock and ETF Data Fetching** (detailed in [2.2](#2.2)): Central unified interface through `stockfetch.py` for all data retrieval operations  
- **Daily Data Processing Jobs** (detailed in [2.3](#2.3)): Automated batch processing system that coordinates data collection, transformation, and persistence

Sources: [instock/core/stockfetch.py:1-379](), [instock/job/basic_data_other_daily_job.py:1-287]()

## System Architecture Overview

The Data Acquisition and Processing system implements a layered architecture that cleanly separates external data source interfaces from internal processing logic. The following diagram illustrates the high-level system organization:

### System Component Relationships

```mermaid
flowchart TB
    subgraph "External Sources"
        eastmoney["Eastmoney APIs<br/>股票、ETF、资金流向"]
        sina["Sina Finance APIs<br/>龙虎榜数据"]
        others["Other APIs<br/>补充数据源"]
    end
    
    subgraph "Crawling Layer"
        stock_hist_em["stock_hist_em.py<br/>A股实时和历史数据"]
        fund_etf_em["fund_etf_em.py<br/>ETF数据获取"]
        stock_fund_em["stock_fund_em.py<br/>资金流向数据"]
        stock_lhb_sina["stock_lhb_sina.py<br/>龙虎榜数据"]
        other_crawlers["其他爬虫模块"]
    end
    
    subgraph "Unified Interface"
        stockfetch["stockfetch.py<br/>统一数据获取接口"]
    end
    
    subgraph "Processing Jobs"
        basic_daily["basic_data_daily_job.py<br/>实时数据处理"]
        basic_other["basic_data_other_daily_job.py<br/>非实时数据处理"]
        selection_daily["selection_data_daily_job.py<br/>股票选择数据"]
    end
    
    subgraph "Storage Layer"
        mysql_db[("MySQL Database<br/>instockdb")]
        cache_system["Disk Cache System<br/>cache/hist/"]
    end
    
    eastmoney --> stock_hist_em
    eastmoney --> fund_etf_em  
    eastmoney --> stock_fund_em
    sina --> stock_lhb_sina
    others --> other_crawlers
    
    stock_hist_em --> stockfetch
    fund_etf_em --> stockfetch
    stock_fund_em --> stockfetch
    stock_lhb_sina --> stockfetch
    other_crawlers --> stockfetch
    
    stockfetch --> basic_daily
    stockfetch --> basic_other
    stockfetch --> selection_daily
    
    basic_daily --> mysql_db
    basic_other --> mysql_db
    selection_daily --> mysql_db
    stockfetch --> cache_system
```

The system processes multiple categories of financial data:

| Data Category | Primary Functions | Storage Tables | Processing Jobs |
|---------------|------------------|----------------|-----------------|
| Real-time Stock Data | `fetch_stocks()`, `stock_zh_a_spot_em()` | `CN_STOCK_SPOT` | `basic_data_daily_job.py` |
| Historical Stock Data | `fetch_stock_hist()`, `stock_zh_a_hist()` | Cache system | On-demand |
| ETF Data | `fetch_etfs()`, `fund_etf_spot_em()` | `CN_ETF_SPOT` | `basic_data_daily_job.py` |
| Fund Flow Data | `fetch_stocks_fund_flow()`, `stock_individual_fund_flow_rank()` | `CN_STOCK_FUND_FLOW` | `basic_data_other_daily_job.py` |
| Dragon-Tiger List | `fetch_stock_top_data()`, `stock_lhb_ggtj_sina()` | `CN_STOCK_TOP` | `basic_data_other_daily_job.py` |
| Dividend Data | `fetch_stocks_bonus()`, `stock_fhps_em()` | `CN_STOCK_BONUS` | `basic_data_other_daily_job.py` |

Sources: [instock/core/stockfetch.py:11-23](), [instock/core/crawling/stock_hist_em.py:1-6](), [instock/core/crawling/fund_etf_em.py:1-8](), [instock/core/crawling/stock_fund_em.py:1-17](), [instock/job/basic_data_other_daily_job.py:13-17]()

## Data Processing Pipeline

The system implements a comprehensive data processing pipeline that transforms raw external data into normalized database records. The following diagram shows the complete data flow from external sources through processing to storage:

### Complete Data Processing Flow

```mermaid
flowchart TD
    subgraph "External APIs"
        eastmoney_push["push2.eastmoney.com<br/>实时行情API"]
        eastmoney_his["push2his.eastmoney.com<br/>历史数据API"]
        sina_finance["finance.sina.com.cn<br/>龙虎榜API"]
    end
    
    subgraph "Crawling Functions"
        stock_zh_a_spot_em["stock_zh_a_spot_em()<br/>获取A股实时数据"]
        stock_zh_a_hist["stock_zh_a_hist()<br/>获取A股历史数据"]
        stock_individual_fund_flow["stock_individual_fund_flow_rank()<br/>个股资金流向"]
        stock_lhb_ggtj_sina["stock_lhb_ggtj_sina()<br/>龙虎榜统计"]
    end
    
    subgraph "Unified Interface Layer"
        fetch_stocks["fetch_stocks()<br/>统一股票数据获取"]
        fetch_stock_hist["fetch_stock_hist()<br/>统一历史数据获取"]
        fetch_stocks_fund_flow["fetch_stocks_fund_flow()<br/>统一资金流向获取"]
        fetch_stock_top_data["fetch_stock_top_data()<br/>统一龙虎榜获取"]
    end
    
    subgraph "Data Validation & Filtering"
        is_a_stock["is_a_stock()<br/>A股代码过滤"]
        is_not_st["is_not_st()<br/>ST股票过滤"]
        is_open["is_open()<br/>停牌股票过滤"]
    end
    
    subgraph "Processing Jobs"
        save_nph_stock_fund_flow_data["save_nph_stock_fund_flow_data()<br/>资金流向数据处理"]
        save_nph_stock_top_data["save_nph_stock_top_data()<br/>龙虎榜数据处理"]
        run_check_stock_fund_flow["run_check_stock_fund_flow()<br/>多时间段数据合并"]
    end
    
    subgraph "Storage"
        CN_STOCK_SPOT["CN_STOCK_SPOT<br/>股票基础数据表"]
        CN_STOCK_FUND_FLOW["CN_STOCK_FUND_FLOW<br/>资金流向数据表"]
        CN_STOCK_TOP["CN_STOCK_TOP<br/>龙虎榜数据表"]
        cache_system["stock_hist_cache()<br/>历史数据缓存系统"]
    end
    
    eastmoney_push --> stock_zh_a_spot_em
    eastmoney_his --> stock_zh_a_hist
    eastmoney_push --> stock_individual_fund_flow
    sina_finance --> stock_lhb_ggtj_sina
    
    stock_zh_a_spot_em --> fetch_stocks
    stock_zh_a_hist --> fetch_stock_hist
    stock_individual_fund_flow --> fetch_stocks_fund_flow
    stock_lhb_ggtj_sina --> fetch_stock_top_data
    
    fetch_stocks --> is_a_stock
    fetch_stocks --> is_not_st
    fetch_stocks --> is_open
    
    fetch_stocks_fund_flow --> run_check_stock_fund_flow
    run_check_stock_fund_flow --> save_nph_stock_fund_flow_data
    fetch_stock_top_data --> save_nph_stock_top_data
    
    fetch_stocks --> CN_STOCK_SPOT
    fetch_stock_hist --> cache_system
    save_nph_stock_fund_flow_data --> CN_STOCK_FUND_FLOW
    save_nph_stock_top_data --> CN_STOCK_TOP
```

Sources: [instock/core/stockfetch.py:43-60](), [instock/core/crawling/stock_hist_em.py:14-179](), [instock/core/crawling/stock_fund_em.py:19-234](), [instock/job/basic_data_other_daily_job.py:85-111]()

## Key Subsystems Overview

### External Data Sources and Crawling

The crawling layer provides specialized modules for each external data source. These modules handle the specific API protocols, data formats, and request patterns required by each provider. The implementation abstracts the complexity of different data source interfaces behind consistent function signatures.

Key crawling modules include:
- `stock_hist_em.py`: Handles Eastmoney A-share data with functions like `stock_zh_a_spot_em()` and `stock_zh_a_hist()`
- `fund_etf_em.py`: Manages ETF data acquisition through `fund_etf_spot_em()` and `fund_etf_hist_em()`
- `stock_fund_em.py`: Processes capital flow data via `stock_individual_fund_flow_rank()` and `stock_sector_fund_flow_rank()`

For detailed information about external data sources, API interfaces, and crawling implementations, see [External Data Sources and Crawling](#2.1).

Sources: [instock/core/crawling/stock_hist_em.py:14-179](), [instock/core/crawling/fund_etf_em.py:15-107](), [instock/core/crawling/stock_fund_em.py:19-234]()

### Stock and ETF Data Fetching Interface

The `stockfetch.py` module serves as a unified facade that provides consistent access to all data acquisition functions. This module implements data validation, filtering, and caching logic that ensures data quality and system performance.

#### Core Interface Functions

| Function | Purpose | Data Source | Caching |
|----------|---------|-------------|---------|
| `fetch_stocks(date)` | Real-time A-share data | `stock_zh_a_spot_em()` | No |
| `fetch_etfs(date)` | Real-time ETF data | `fund_etf_spot_em()` | No |
| `fetch_stock_hist(data_base, date_start)` | Historical stock data | `stock_zh_a_hist()` | Yes |
| `fetch_etf_hist(data_base, date_start)` | Historical ETF data | `fund_etf_hist_em()` | Yes |
| `fetch_stocks_fund_flow(index)` | Capital flow data | `stock_individual_fund_flow_rank()` | No |
| `fetch_stock_top_data(date)` | Dragon-tiger list | `stock_lhb_ggtj_sina()` | No |

#### Data Validation and Filtering

The system implements comprehensive filtering through dedicated functions:
- `is_a_stock(code)`: Filters for A-share codes (600/601/603/605/000/001/002/003/300/301 prefixes)
- `is_not_st(name)`: Excludes ST and *ST stocks with special treatment status
- `is_open(price)`: Removes stocks with invalid pricing (NaN values indicating suspension)

For comprehensive documentation of the unified data interface, caching mechanisms, and filtering logic, see [Stock and ETF Data Fetching](#2.2).

Sources: [instock/core/stockfetch.py:43-106](), [instock/core/stockfetch.py:124-169](), [instock/core/stockfetch.py:296-379]()

### Daily Data Processing Jobs

The batch processing system coordinates data acquisition, transformation, and persistence through scheduled job execution. The system implements both sequential and concurrent processing patterns to optimize performance while maintaining data consistency.

#### Job Organization and Execution

The daily processing jobs are organized by data characteristics and timing requirements:

| Job Module | Execution Timing | Primary Functions | Concurrency |
|------------|------------------|-------------------|-------------|
| `basic_data_daily_job.py` | Market hours | Real-time data collection | Sequential |
| `basic_data_other_daily_job.py` | Post-market | Supplementary data processing | Concurrent |
| `selection_data_daily_job.py` | Post-market | Stock selection analysis | Sequential |

#### Data Processing Workflow

Each processing job follows a consistent pattern:
1. Data acquisition through `stockfetch.py` interface
2. Data validation and transformation
3. Database cleanup (deletion of existing records for the same date)
4. Batch insertion of processed data
5. Error handling and logging

For detailed information about job scheduling, execution patterns, and data processing workflows, see [Daily Data Processing Jobs](#2.3).

Sources: [instock/job/basic_data_other_daily_job.py:22-287]()

## Data Acquisition Schedule

The data acquisition process is scheduled and executed through daily jobs, as shown in the following diagram:

```mermaid
flowchart TB
    subgraph "Daily Job Execution"
        BasicDataJob["basic_data_other_daily_job.py"]
        
        subgraph "Acquisition Functions"
            StockTop["save_nph_stock_top_data()"]
            StockBonus["save_nph_stock_bonus()"]
            FundFlow["save_nph_stock_fund_flow_data()"]
            SectorFlow["save_nph_stock_sector_fund_flow_data()"]
        end
    end
    
    subgraph "Data Sources"
        StockFetch["stockfetch.py functions"]
    end
    
    subgraph "Database"
        Tables["MySQL Tables:
        - CN_STOCK_TOP
        - CN_STOCK_BONUS
        - CN_STOCK_FUND_FLOW
        - CN_STOCK_FUND_FLOW_INDUSTRY
        - CN_STOCK_FUND_FLOW_CONCEPT"]
    end
    
    BasicDataJob --> StockTop
    BasicDataJob --> StockBonus
    BasicDataJob --> FundFlow
    BasicDataJob --> SectorFlow
    
    StockTop --> StockFetch
    StockBonus --> StockFetch
    FundFlow --> StockFetch
    SectorFlow --> StockFetch
    
    StockFetch --> Tables
```

The main functions in the daily job process:

1. `save_nph_stock_top_data()`: Saves dragon-tiger list data
2. `save_nph_stock_bonus()`: Saves dividend and stock split data
3. `save_nph_stock_fund_flow_data()`: Saves fund flow data
4. `save_nph_stock_sector_fund_flow_data()`: Saves sector fund flow data

Each function follows a similar pattern:
1. Fetch data from external sources using `stockfetch.py` functions
2. Check and clean the data
3. Delete old data for the same date in the database
4. Insert the new data into the database

For most datasets, the system also implements concurrency using `concurrent.futures.ThreadPoolExecutor` to improve performance when fetching multiple related datasets.

Sources: [instock/job/basic_data_other_daily_job.py:22-238]()

## Data Validation and Filtering

The system implements several validation and filtering mechanisms to ensure data quality:

### Stock Type Filtering

The `is_a_stock()` function filters stocks to include only A-shares based on stock code prefixes:
- 600, 601, 603, 605: Shanghai A-shares
- 000, 001, 002, 003: Shenzhen A-shares
- 300, 301: ChiNext (创业板) stocks

Sources: [instock/core/stockfetch.py:32-46]()

### Stock Status Filtering

- `is_not_st()`: Filters out ST and *ST stocks (stocks with special treatment due to financial issues)
- `is_open()`: Filters out stocks that are not trading (NaN price)
- `is_open_with_line()`: Alternative filter for non-trading stocks

Sources: [instock/core/stockfetch.py:47-57]()

## Conclusion

The Data Acquisition module serves as the foundation for the entire InStock system by providing reliable, consistent access to various financial data sources. Its key features include:

1. Comprehensive data collection from multiple sources (primarily Eastmoney and Sina Finance)
2. Efficient caching mechanism to minimize redundant network requests
3. Data validation and filtering to ensure quality
4. Concurrent execution for improved performance
5. Scheduled data acquisition through daily jobs

This module provides the raw data that is further processed by the [Data Processing](#3) component to calculate technical indicators, identify patterns, and apply trading strategies.

---

# Page: External Data Sources and Crawling

# External Data Sources and Crawling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/crawling/fund_etf_em.py](instock/core/crawling/fund_etf_em.py)
- [instock/core/crawling/stock_cpbd.py](instock/core/crawling/stock_cpbd.py)
- [instock/core/crawling/stock_dzjy_em.py](instock/core/crawling/stock_dzjy_em.py)
- [instock/core/crawling/stock_fhps_em.py](instock/core/crawling/stock_fhps_em.py)
- [instock/core/crawling/stock_fund_em.py](instock/core/crawling/stock_fund_em.py)
- [instock/core/crawling/stock_hist_em.py](instock/core/crawling/stock_hist_em.py)
- [instock/core/crawling/stock_lhb_em.py](instock/core/crawling/stock_lhb_em.py)
- [instock/core/crawling/stock_lhb_sina.py](instock/core/crawling/stock_lhb_sina.py)
- [instock/core/crawling/stock_selection.py](instock/core/crawling/stock_selection.py)
- [instock/core/crawling/trade_date_hist.py](instock/core/crawling/trade_date_hist.py)

</details>



This document covers the data acquisition layer's external data source interfaces and web crawling modules. These modules form the foundation of the system's data ingestion pipeline, providing standardized access to financial market data from various external providers.

For information about the unified data fetching interface that consumes these crawling modules, see [Stock and ETF Data Fetching](#2.2). For details about automated batch processing that orchestrates these data collection operations, see [Daily Data Processing Jobs](#2.3).

## Overview

The InStock system integrates with multiple external financial data providers to gather comprehensive market information. The primary data sources are Chinese financial websites that provide both real-time and historical market data through public APIs and web scraping interfaces.

### Primary Data Sources

| Data Provider | Chinese Name | Primary Use Cases | Coverage |
|---------------|--------------|-------------------|----------|
| Eastmoney | 东方财富网 | Stock prices, fund flows, ETF data, financial metrics | Comprehensive A-share market data |
| Sina Finance | 新浪财经 | Trading calendar, dragon-tiger board data | Supplementary market data |

## Data Source Architecture

```mermaid
graph TB
    subgraph "External APIs"
        EM["Eastmoney APIs<br/>data.eastmoney.com<br/>push2.eastmoney.com"]
        SINA["Sina Finance APIs<br/>finance.sina.com<br/>vip.stock.finance.sina.com"]
    end
    
    subgraph "Crawling Infrastructure"
        PROXY["singleton_proxy<br/>Proxy Management"]
        COMMON["Common Patterns<br/>• Pagination<br/>• Error Handling<br/>• Data Normalization"]
    end
    
    subgraph "Eastmoney Crawlers"
        STOCK_HIST["stock_hist_em.py<br/>• stock_zh_a_spot_em()<br/>• stock_zh_a_hist()<br/>• code_id_map_em()"]
        FUND_FLOW["stock_fund_em.py<br/>• stock_individual_fund_flow_rank()<br/>• stock_sector_fund_flow_rank()"]
        ETF_DATA["fund_etf_em.py<br/>• fund_etf_spot_em()<br/>• fund_etf_hist_em()"]
        SELECTION["stock_selection.py<br/>• stock_selection()"]
        DIVIDEND["stock_fhps_em.py<br/>• stock_fhps_em()"]
        LHB_EM["stock_lhb_em.py<br/>• stock_lhb_detail_em()"]
        BLOCK_TRADE["stock_dzjy_em.py<br/>• stock_dzjy_sctj()<br/>• stock_dzjy_mrmx()"]
        CPBD["stock_cpbd.py<br/>• stock_cpbd_em()"]
    end
    
    subgraph "Sina Finance Crawlers"
        LHB_SINA["stock_lhb_sina.py<br/>• stock_lhb_detail_daily_sina()<br/>• stock_lhb_ggtj_sina()"]
        TRADE_DATE["trade_date_hist.py<br/>• tool_trade_date_hist_sina()"]
    end
    
    subgraph "Output"
        DATAFRAMES["Pandas DataFrames<br/>Standardized Format"]
    end
    
    EM --> STOCK_HIST
    EM --> FUND_FLOW
    EM --> ETF_DATA
    EM --> SELECTION
    EM --> DIVIDEND
    EM --> LHB_EM
    EM --> BLOCK_TRADE
    EM --> CPBD
    
    SINA --> LHB_SINA
    SINA --> TRADE_DATE
    
    PROXY --> STOCK_HIST
    PROXY --> FUND_FLOW
    PROXY --> ETF_DATA
    PROXY --> LHB_SINA
    PROXY --> TRADE_DATE
    
    COMMON --> STOCK_HIST
    COMMON --> FUND_FLOW
    COMMON --> ETF_DATA
    COMMON --> LHB_SINA
    
    STOCK_HIST --> DATAFRAMES
    FUND_FLOW --> DATAFRAMES
    ETF_DATA --> DATAFRAMES
    SELECTION --> DATAFRAMES
    DIVIDEND --> DATAFRAMES
    LHB_EM --> DATAFRAMES
    BLOCK_TRADE --> DATAFRAMES
    CPBD --> DATAFRAMES
    LHB_SINA --> DATAFRAMES
    TRADE_DATE --> DATAFRAMES
```

Sources: [instock/core/crawling/stock_hist_em.py:1-603](), [instock/core/crawling/stock_fund_em.py:1-456](), [instock/core/crawling/fund_etf_em.py:1-380](), [instock/core/crawling/stock_lhb_sina.py:1-259](), [instock/core/crawling/trade_date_hist.py:1-333]()

## Eastmoney Data Modules

Eastmoney (东方财富网) serves as the primary data source, providing comprehensive coverage of Chinese A-share market data through multiple specialized crawling modules.

### Core Market Data

The `stock_hist_em` module provides fundamental market data access:

- `stock_zh_a_spot_em()` - Real-time A-share market data including prices, volumes, financial metrics
- `stock_zh_a_hist()` - Historical daily/weekly/monthly K-line data with support for price adjustments
- `stock_zh_a_hist_min_em()` - Minute-level intraday data for detailed analysis
- `code_id_map_em()` - Market identifier mapping for Shanghai, Shenzhen, and Beijing exchanges

### Fund Flow Analysis

The `stock_fund_em` module specializes in capital flow tracking:

- `stock_individual_fund_flow_rank()` - Individual stock fund flow rankings for multiple time periods (1-day to 10-day)
- `stock_sector_fund_flow_rank()` - Sector-level fund flow analysis for industries, concepts, and regions

### ETF and Fund Data

The `fund_etf_em` module handles exchange-traded fund data:

- `fund_etf_spot_em()` - Real-time ETF market data
- `fund_etf_hist_em()` - Historical ETF price and volume data
- `fund_etf_hist_min_em()` - Intraday ETF trading data

### Specialized Financial Data

Additional modules cover specific market segments:

| Module | Primary Functions | Data Coverage |
|--------|------------------|---------------|
| `stock_fhps_em` | `stock_fhps_em()` | Dividend and stock split data |
| `stock_selection` | `stock_selection()` | Stock screening and selection tools |
| `stock_lhb_em` | `stock_lhb_detail_em()`, `stock_lhb_jgmmtj_em()` | Dragon-tiger board trading data |
| `stock_dzjy_em` | `stock_dzjy_sctj()`, `stock_dzjy_mrmx()` | Block trading statistics |
| `stock_cpbd` | `stock_cpbd_em()` | Individual stock operational metrics |

Sources: [instock/core/crawling/stock_hist_em.py:14-180](), [instock/core/crawling/stock_fund_em.py:19-234](), [instock/core/crawling/fund_etf_em.py:15-208](), [instock/core/crawling/stock_fhps_em.py:17-141](), [instock/core/crawling/stock_selection.py:15-69]()

## Sina Finance Data Modules

Sina Finance (新浪财经) provides supplementary data sources, particularly for specialized market information not available through Eastmoney.

### Dragon-Tiger Board Data

The `stock_lhb_sina` module accesses Sina's dragon-tiger board data:

- `stock_lhb_detail_daily_sina()` - Daily dragon-tiger board details with institutional trading data
- `stock_lhb_ggtj_sina()` - Individual stock listing statistics
- `stock_lhb_yytj_sina()` - Trading desk listing statistics
- `stock_lhb_jgzz_sina()` - Institutional seat tracking

### Trading Calendar

The `trade_date_hist` module provides market calendar data:

- `tool_trade_date_hist_sina()` - Historical trading dates with JavaScript decryption for data extraction

Sources: [instock/core/crawling/stock_lhb_sina.py:17-56](), [instock/core/crawling/trade_date_hist.py:306-327]()

## Common Infrastructure and Patterns

```mermaid
graph TB
    subgraph "Request Processing"
        REQUEST["HTTP Request"]
        PROXY_MGR["proxys().get_proxies()"]
        RESPONSE["API Response"]
    end
    
    subgraph "Data Processing Pipeline"
        PAGINATION["Pagination Logic<br/>• page_size calculation<br/>• page_count loops<br/>• data.extend()"]
        PARSING["Response Parsing<br/>• JSON extraction<br/>• DataFrame creation<br/>• Column mapping"]
        CONVERSION["Data Conversion<br/>• pd.to_numeric()<br/>• pd.to_datetime()<br/>• Type validation"]
    end
    
    subgraph "Output Standardization"
        DATAFRAME["Standardized DataFrame<br/>• Consistent column names<br/>• Proper data types<br/>• Error handling"]
    end
    
    REQUEST --> PROXY_MGR
    PROXY_MGR --> RESPONSE
    RESPONSE --> PAGINATION
    PAGINATION --> PARSING
    PARSING --> CONVERSION
    CONVERSION --> DATAFRAME
```

### Proxy Management

All crawling modules use the centralized `singleton_proxy` system for request routing:

```python
from instock.core.singleton_proxy import proxys

r = requests.get(url, proxies=proxys().get_proxies(), params=params)
```

This ensures consistent proxy usage across all external data access operations.

### Pagination Patterns

Most modules implement standardized pagination logic for handling large datasets:

```python
page_size = 50
page_current = 1
data_count = data_json["data"]["total"]
page_count = math.ceil(data_count/page_size)
while page_count > 1:
    page_current = page_current + 1
    # Continue fetching data
```

### Data Type Standardization

All modules perform consistent data type conversion for numerical and date fields:

```python
temp_df["最新价"] = pd.to_numeric(temp_df["最新价"], errors="coerce")
temp_df["交易日期"] = pd.to_datetime(temp_df["交易日期"]).dt.date
```

Sources: [instock/core/crawling/stock_hist_em.py:37-52](), [instock/core/crawling/stock_fund_em.py:61-73](), [instock/core/crawling/fund_etf_em.py:39-55]()

## API Integration Patterns

### Eastmoney API Structure

Eastmoney APIs follow consistent URL patterns and parameter structures:

| API Type | Base URL | Common Parameters |
|----------|----------|-------------------|
| Real-time Data | `http://push2.eastmoney.com/api/qt/clist/get` | `pn`, `pz`, `po`, `np`, `ut`, `fltt`, `invt` |
| Historical Data | `http://push2his.eastmoney.com/api/qt/stock/kline/get` | `fields1`, `fields2`, `ut`, `klt`, `fqt`, `secid` |
| Data Center | `https://datacenter-web.eastmoney.com/api/data/v1/get` | `sortColumns`, `sortTypes`, `pageSize`, `reportName` |

### Response Processing

```mermaid
graph LR
    subgraph "API Response Processing"
        JSON["JSON Response"]
        EXTRACT["Data Extraction<br/>data_json['data']['diff']<br/>data_json['result']['data']"]
        CONVERT["DataFrame Conversion<br/>pd.DataFrame(data)"]
        CLEAN["Data Cleaning<br/>• Remove invalid records<br/>• Handle missing values<br/>• Apply data filters"]
        FORMAT["Column Formatting<br/>• Rename columns<br/>• Reorder fields<br/>• Apply data types"]
    end
    
    JSON --> EXTRACT
    EXTRACT --> CONVERT
    CONVERT --> CLEAN
    CLEAN --> FORMAT
```

### Error Handling and Data Validation

Common error handling patterns across all modules:

1. **Empty Response Handling**: Check for valid data before processing
2. **Type Coercion**: Use `errors="coerce"` for safe type conversion
3. **Data Filtering**: Remove invalid records using pandas boolean indexing
4. **Column Validation**: Ensure required fields are present before operations

Sources: [instock/core/crawling/stock_hist_em.py:40-44](), [instock/core/crawling/stock_fund_em.py:62-76](), [instock/core/crawling/stock_lhb_em.py:42-54]()

---

# Page: Stock and ETF Data Fetching

# Stock and ETF Data Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/singleton_stock_web_module_data.py](instock/core/singleton_stock_web_module_data.py)
- [instock/core/stockfetch.py](instock/core/stockfetch.py)
- [instock/job/basic_data_other_daily_job.py](instock/job/basic_data_other_daily_job.py)

</details>



## Purpose and Scope

This document covers the central data fetching interface (`stockfetch.py`) that provides unified access to real-time and historical stock and ETF data from external financial data sources. This module serves as the primary abstraction layer between the crawling modules and the rest of the system, offering standardized data retrieval functions with built-in filtering, validation, and caching capabilities.

For information about the underlying data crawling modules that interface with external APIs, see [External Data Sources and Crawling](#2.1). For details about the automated daily processing that utilizes these functions, see [Daily Data Processing Jobs](#2.3).

## Core Data Fetching Functions

The `stockfetch.py` module provides specialized functions for different categories of financial data, each designed to handle specific data types and market scenarios.

```mermaid
graph TB
    subgraph "Real-time Market Data"
        fetch_stocks["fetch_stocks()<br/>Current stock prices & metrics"]
        fetch_etfs["fetch_etfs()<br/>Current ETF data"]
        fetch_stock_selection["fetch_stock_selection()<br/>Stock screening results"]
    end
    
    subgraph "Market Activity Data"
        fetch_stocks_fund_flow["fetch_stocks_fund_flow()<br/>Individual stock fund flows"]
        fetch_stocks_sector_fund_flow["fetch_stocks_sector_fund_flow()<br/>Sector fund flows"] 
        fetch_stock_top_data["fetch_stock_top_data()<br/>Dragon tiger board data"]
        fetch_stock_blocktrade_data["fetch_stock_blocktrade_data()<br/>Block trade statistics"]
    end
    
    subgraph "Corporate Actions"
        fetch_stocks_bonus["fetch_stocks_bonus()<br/>Dividend and bonus data"]
        fetch_stock_limitup_reason["fetch_stock_limitup_reason()<br/>Limit up explanations"]
    end
    
    subgraph "Trading Behavior"
        fetch_stock_chip_race_open["fetch_stock_chip_race_open()<br/>Morning chip race data"]
        fetch_stock_chip_race_end["fetch_stock_chip_race_end()<br/>End-day chip race data"]
    end
    
    subgraph "Historical Data"
        fetch_stock_hist["fetch_stock_hist()<br/>Historical stock OHLCV"]
        fetch_etf_hist["fetch_etf_hist()<br/>Historical ETF OHLCV"]
        stock_hist_cache["stock_hist_cache()<br/>Cached historical data"]
    end
    
    subgraph "Supporting Functions"
        fetch_stocks_trade_date["fetch_stocks_trade_date()<br/>Trading calendar"]
        fetch_stock_top_entity_data["fetch_stock_top_entity_data()<br/>Institutional activity filter"]
    end
    
    fetch_stock_hist --> stock_hist_cache
    fetch_etf_hist --> stock_hist_cache
```

**Sources:** [instock/core/stockfetch.py:1-379]()

## Data Source Integration Architecture

The fetching interface integrates with multiple crawling modules to access different external data providers, with each function mapping to specific crawling endpoints.

```mermaid
graph LR
    subgraph "External APIs"
        EastMoney["东方财富网<br/>Eastmoney"]
        SinaFinance["新浪财经<br/>Sina Finance"]
    end
    
    subgraph "Crawling Modules"
        stock_hist_em["stock_hist_em<br/>she.stock_zh_a_spot_em()"]
        fund_etf_em["fund_etf_em<br/>fee.fund_etf_spot_em()"]
        stock_selection["stock_selection<br/>sst.stock_selection()"]
        stock_fund_em["stock_fund_em<br/>sff.stock_individual_fund_flow_rank()"]
        stock_lhb_sina["stock_lhb_sina<br/>sls.stock_lhb_ggtj_sina()"]
        stock_dzjy_em["stock_dzjy_em<br/>sde.stock_dzjy_mrtj()"]
    end
    
    subgraph "Stockfetch Functions"
        fetch_stocks_func["fetch_stocks()"]
        fetch_etfs_func["fetch_etfs()"]
        fetch_stock_selection_func["fetch_stock_selection()"]
        fetch_stocks_fund_flow_func["fetch_stocks_fund_flow()"]
        fetch_stock_top_data_func["fetch_stock_top_data()"]
        fetch_stock_blocktrade_data_func["fetch_stock_blocktrade_data()"]
    end
    
    EastMoney --> stock_hist_em
    EastMoney --> fund_etf_em
    EastMoney --> stock_fund_em
    EastMoney --> stock_dzjy_em
    SinaFinance --> stock_lhb_sina
    
    stock_hist_em --> fetch_stocks_func
    fund_etf_em --> fetch_etfs_func
    stock_selection --> fetch_stock_selection_func
    stock_fund_em --> fetch_stocks_fund_flow_func
    stock_lhb_sina --> fetch_stock_top_data_func
    stock_dzjy_em --> fetch_stock_blocktrade_data_func
```

**Sources:** [instock/core/stockfetch.py:13-22](), [instock/core/stockfetch.py:94-108](), [instock/core/stockfetch.py:125-136]()

## Data Filtering and Validation

The module implements comprehensive filtering mechanisms to ensure data quality and consistency across all fetching operations.

| Filter Function | Purpose | Applied To | Logic |
|----------------|---------|------------|-------|
| `is_a_stock()` | A-share validation | Stock codes | Validates prefixes: 600,601,603,605,000,001,002,003,300,301 |
| `is_not_st()` | ST stock exclusion | Stock names | Excludes names starting with '*ST' or 'ST' |
| `is_open()` | Price validation | Numeric prices | Filters out NaN values |
| `is_open_with_line()` | String price validation | String prices | Filters out '-' values |

```mermaid
graph TD
    RawData["Raw Data from APIs"]
    
    subgraph "Validation Pipeline"
        CodeFilter["is_a_stock(code)<br/>A-share code validation"]
        PriceFilter["is_open(price)<br/>Valid price check"] 
        STFilter["is_not_st(name)<br/>ST stock exclusion"]
        LineFilter["is_open_with_line(price)<br/>String price validation"]
    end
    
    CleanData["Validated Data"]
    DatabaseInsert["Database Insert"]
    
    RawData --> CodeFilter
    CodeFilter --> PriceFilter
    PriceFilter --> STFilter
    STFilter --> LineFilter
    LineFilter --> CleanData
    CleanData --> DatabaseInsert
```

**Sources:** [instock/core/stockfetch.py:43-60](), [instock/core/stockfetch.py:104](), [instock/core/stockfetch.py:132]()

## Historical Data Caching System

The module implements an intelligent caching mechanism for historical data to improve performance and reduce API load.

```mermaid
graph TB
    subgraph "Cache Structure"
        CacheRoot["stock_hist_cache_path<br/>/cache/hist/"]
        MonthDir["YYYYMM/<br/>Monthly directories"]
        DayDir["YYYYMMDD/<br/>Daily directories"] 
        CacheFiles["<code><adjust>.gzip.pickle<br/>Compressed cache files"]
    end
    
    subgraph "Cache Operations"
        CheckCache["Check cache file exists"]
        ReadCache["pd.read_pickle(cache_file)"]
        FetchAPI["Fetch from API<br/>she.stock_zh_a_hist()"]
        WriteCache["stock.to_pickle(cache_file)"]
    end
    
    subgraph "Data Processing"
        AddIndicators["Add p_change using ROC()"]
        VolumeConvert["Convert volume units<br/>hands to shares (*100)"]
        SortData["Sort by date index"]
    end
    
    CacheRoot --> MonthDir
    MonthDir --> DayDir
    DayDir --> CacheFiles
    
    CheckCache --> ReadCache
    CheckCache --> FetchAPI
    FetchAPI --> AddIndicators
    AddIndicators --> VolumeConvert
    VolumeConvert --> SortData
    SortData --> WriteCache
```

**Sources:** [instock/core/stockfetch.py:29-31](), [instock/core/stockfetch.py:345-378](), [instock/core/stockfetch.py:315-317]()

## Integration with Daily Jobs

The fetching functions are extensively utilized by the daily job processing system, with different jobs calling specific combinations of fetch functions based on market timing and data requirements.

```mermaid
graph LR
    subgraph "Daily Job Categories"
        BasicData["basic_data_daily_job.py<br/>Market hours execution"]
        OtherData["basic_data_other_daily_job.py<br/>Post-market execution"]
    end
    
    subgraph "Fetch Function Usage"
        RealTime["Real-time Functions<br/>fetch_stocks()<br/>fetch_etfs()"]
        PostMarket["Post-market Functions<br/>fetch_stock_top_data()<br/>fetch_stocks_fund_flow()<br/>fetch_stocks_bonus()"]
        Specialized["Specialized Functions<br/>fetch_stock_chip_race_open()<br/>fetch_stock_limitup_reason()"]
    end
    
    subgraph "Database Tables"
        TABLE_CN_STOCK_SPOT["TABLE_CN_STOCK_SPOT"]
        TABLE_CN_ETF_SPOT["TABLE_CN_ETF_SPOT"]
        TABLE_CN_STOCK_TOP["TABLE_CN_STOCK_TOP"]
        TABLE_CN_STOCK_FUND_FLOW["TABLE_CN_STOCK_FUND_FLOW"]
    end
    
    BasicData --> RealTime
    OtherData --> PostMarket
    OtherData --> Specialized
    
    RealTime --> TABLE_CN_STOCK_SPOT
    RealTime --> TABLE_CN_ETF_SPOT
    PostMarket --> TABLE_CN_STOCK_TOP
    PostMarket --> TABLE_CN_STOCK_FUND_FLOW
```

**Sources:** [instock/job/basic_data_other_daily_job.py:23-44](), [instock/job/basic_data_other_daily_job.py:47-83](), [instock/job/basic_data_other_daily_job.py:235-252]()

## Data Structure Standardization

Each fetch function returns data in a standardized format that aligns with the database table structures defined in `tablestructure.py`.

| Function | Returns | Table Structure | Key Columns |
|----------|---------|----------------|-------------|
| `fetch_stocks()` | Current stock data | `TABLE_CN_STOCK_SPOT` | date, code, name, new_price, change_rate |
| `fetch_etfs()` | Current ETF data | `TABLE_CN_ETF_SPOT` | date, code, name, new_price, change_rate |
| `fetch_stocks_fund_flow()` | Fund flow metrics | `TABLE_CN_STOCK_FUND_FLOW` | date, code, fund_amount, fund_rate |
| `fetch_stock_hist()` | Historical OHLCV | `CN_STOCK_HIST_DATA` | date, open, high, low, close, volume |

The functions automatically insert date columns, apply column name mappings, and ensure data type consistency before returning the processed DataFrames.

**Sources:** [instock/core/stockfetch.py:100-103](), [instock/core/stockfetch.py:82-85](), [instock/core/stockfetch.py:312-317](), [instock/core/singleton_stock_web_module_data.py:31-38]()

---

# Page: Daily Data Processing Jobs

# Daily Data Processing Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/job/backtest_data_daily_job.py](instock/job/backtest_data_daily_job.py)
- [instock/job/basic_data_daily_job.py](instock/job/basic_data_daily_job.py)
- [instock/job/execute_daily_job.py](instock/job/execute_daily_job.py)
- [instock/job/indicators_data_daily_job.py](instock/job/indicators_data_daily_job.py)
- [instock/job/klinepattern_data_daily_job.py](instock/job/klinepattern_data_daily_job.py)
- [instock/job/strategy_data_daily_job.py](instock/job/strategy_data_daily_job.py)

</details>



## Purpose and Scope

The Daily Data Processing Jobs system provides automated batch processing capabilities for comprehensive financial data collection, analysis, and persistence operations. This system orchestrates the execution of multiple specialized jobs that run sequentially and in parallel to ensure efficient processing of market data, technical indicators, trading strategies, and performance analytics.

This document covers the job orchestration framework, individual processing modules, and their interdependencies. For information about the underlying data fetching mechanisms, see [Stock and ETF Data Fetching](#2.2). For details about the web-based job monitoring interface, see [Web Application Architecture](#5.1). For deployment and scheduling configuration, see [Job Execution and Scheduling](#6.2).

## Job Orchestration Architecture

The daily processing system follows a carefully designed execution sequence that balances data dependencies with processing efficiency through strategic use of parallel execution.

### Job Execution Flow

```mermaid
graph TD
    EntryPoint["execute_daily_job.py:main()"] --> InitDB["init_job.py:main()"]
    InitDB --> BasicData["basic_data_daily_job.py:main()"]
    BasicData --> Selection["selection_data_daily_job.py:main()"]
    
    Selection --> ParallelStart["Parallel Execution Block"]
    
    subgraph "Parallel Processing"
        ParallelStart --> OtherBasic["basic_data_other_daily_job.py:main()"]
        ParallelStart --> Indicators["indicators_data_daily_job.py:main()"]
        ParallelStart --> Patterns["klinepattern_data_daily_job.py:main()"]
        ParallelStart --> Strategies["strategy_data_daily_job.py:main()"]
    end
    
    OtherBasic --> SyncPoint["Synchronization Point"]
    Indicators --> SyncPoint
    Patterns --> SyncPoint
    Strategies --> SyncPoint
    
    SyncPoint --> Backtest["backtest_data_daily_job.py:main()"]
    Backtest --> AfterClose["basic_data_after_close_daily_job.py:main()"]
    
    AfterClose --> Complete["Job Completion"]
```

Sources: [instock/job/execute_daily_job.py:35-66]()

### Concurrent Execution Strategy

The system uses `concurrent.futures.ThreadPoolExecutor` to optimize processing time by running independent analysis jobs in parallel after the core market data has been collected and validated.

```mermaid
graph LR
    subgraph "Sequential Phase"
        DB["Database Init"] --> RealTime["Real-time Data Collection"]
        RealTime --> Selection["Stock Selection"]
    end
    
    subgraph "Parallel Phase"
        Selection --> Thread1["Thread 1:<br/>basic_data_other_daily_job"]
        Selection --> Thread2["Thread 2:<br/>indicators_data_daily_job"]
        Selection --> Thread3["Thread 3:<br/>klinepattern_data_daily_job"]
        Selection --> Thread4["Thread 4:<br/>strategy_data_daily_job"]
    end
    
    subgraph "Sequential Phase"
        Thread1 --> Sync["Sync Point"]
        Thread2 --> Sync
        Thread3 --> Sync
        Thread4 --> Sync
        Sync --> BackTest["Backtesting"]
        BackTest --> PostClose["Post-Market Data"]
    end
```

Sources: [instock/job/execute_daily_job.py:45-54]()

## Individual Job Components

### Database Initialization Job

The `init_job` module establishes database connections and ensures proper table structures before any data processing begins.

| Component | Purpose |
|-----------|---------|
| `init_job.py:main()` | Database schema validation and initialization |
| Database connectivity | Connection pool setup for MySQL/MariaDB |
| Table structure validation | Ensures all required tables exist with correct schemas |

### Basic Data Collection Jobs

#### Real-time Market Data Job

The `basic_data_daily_job` handles collection and persistence of current market data for stocks and ETFs during trading hours.

**Key Functions:**
- `save_nph_stock_spot_data()` - Processes real-time stock market data
- `save_nph_etf_spot_data()` - Processes real-time ETF market data

**Data Processing Flow:**
```mermaid
graph LR
    StockData["stock_data(date).get_data()"] --> Validation["Data Validation"]
    ETFData["stf.fetch_etfs(date)"] --> Validation
    
    Validation --> Delete["Delete Previous Data<br/>DELETE FROM table WHERE date = '{date}'"]
    Delete --> Insert["mdb.insert_db_from_df()"]
    
    Insert --> SpotTable["TABLE_CN_STOCK_SPOT"]
    Insert --> ETFTable["TABLE_CN_ETF_SPOT"]
```

Sources: [instock/job/basic_data_daily_job.py:22-78]()

#### Stock Selection Job

The `selection_data_daily_job` performs filtering and selection of stocks based on predefined criteria, preparing the universe of stocks for subsequent analysis.

### Technical Analysis Jobs

#### Indicators Processing Job

The `indicators_data_daily_job` calculates comprehensive technical indicators for all selected stocks and creates buy/sell signal tables based on indicator thresholds.

**Primary Functions:**
- `prepare(date)` - Orchestrates indicator calculation for all stocks
- `guess_buy(date)` - Identifies buy signals based on technical criteria
- `guess_sell(date)` - Identifies sell signals based on technical criteria

**Processing Pipeline:**
```mermaid
graph TB
    HistData["stock_hist_data(date).get_data()"] --> RunCheck["run_check() with 40 workers"]
    RunCheck --> Calculate["calculate_indicator.get_indicator()"]
    
    Calculate --> MainTable["TABLE_CN_STOCK_INDICATORS"]
    MainTable --> BuyFilter["Buy Signal Filter:<br/>KDJ >= 80, RSI >= 80<br/>CCI >= 100, etc."]
    MainTable --> SellFilter["Sell Signal Filter:<br/>KDJ < 20, RSI < 20<br/>CCI < -100, etc."]
    
    BuyFilter --> BuyTable["TABLE_CN_STOCK_INDICATORS_BUY"]
    SellFilter --> SellTable["TABLE_CN_STOCK_INDICATORS_SELL"]
```

**Technical Criteria for Buy Signals:**
- `kdjk >= 80`, `kdjd >= 70`, `kdjj >= 100`
- `rsi_6 >= 80`
- `cci >= 100`
- `cr >= 300`
- `wr_6 >= -20`
- `vr >= 160`

Sources: [instock/job/indicators_data_daily_job.py:24-166]()

#### K-line Pattern Recognition Job

The `klinepattern_data_daily_job` applies pattern recognition algorithms to identify candlestick formations and chart patterns.

**Core Processing:**
- Utilizes `pattern_recognitions.get_pattern_recognition()` for pattern detection
- Processes all stocks concurrently using ThreadPoolExecutor with 40 workers
- Stores results in `TABLE_CN_STOCK_KLINE_PATTERN`

Sources: [instock/job/klinepattern_data_daily_job.py:24-89]()

#### Strategy Application Job

The `strategy_data_daily_job` applies multiple trading strategies to historical data, with special handling for high-tight flag patterns.

**Strategy Execution Logic:**
```mermaid
graph TB
    StrategyLoop["For each strategy in TABLE_CN_STOCK_STRATEGIES"] --> HistData["stock_hist_data(date).get_data()"]
    HistData --> CheckHighTight["Is strategy 'check_high_tight'?"]
    
    CheckHighTight -->|Yes| FetchTops["fetch_stock_top_entity_data(date)"]
    CheckHighTight -->|No| StandardExec["Standard Strategy Execution"]
    
    FetchTops --> SpecialExec["strategy_fun(k, stocks[k], date, istop)"]
    StandardExec --> NormalExec["strategy_fun(k, stocks[k], date)"]
    
    SpecialExec --> ResultTable["Strategy Result Tables"]
    NormalExec --> ResultTable
```

Sources: [instock/job/strategy_data_daily_job.py:23-94]()

### Backtesting and Performance Analysis

#### Backtesting Job

The `backtest_data_daily_job` performs comprehensive backtesting analysis on all strategy and indicator signals, calculating performance metrics for different time horizons.

**Backtesting Process:**
- Processes both indicator tables (`TABLE_CN_STOCK_INDICATORS_BUY/SELL`) and all strategy tables
- Calculates returns for multiple time periods using `rate_stats.get_rates()`
- Updates existing records with performance metrics rather than creating new entries

**Key Processing Steps:**
1. Query incomplete backtest records: `SELECT * FROM table WHERE date < now() AND last_column is NULL`
2. Execute parallel backtesting using 40 worker threads
3. Update records with calculated performance metrics

Sources: [instock/job/backtest_data_daily_job.py:24-103]()

## Data Flow and Table Dependencies

The job system maintains strict data dependencies to ensure consistency and accuracy across all processing stages.

```mermaid
graph TB
    subgraph "Core Market Data"
        SpotData["CN_STOCK_SPOT<br/>CN_ETF_SPOT"]
        HistData["Historical Price Data<br/>(stock_hist_data)"]
    end
    
    subgraph "Derived Analysis Data"
        SpotData --> Indicators["CN_STOCK_INDICATORS"]
        HistData --> Indicators
        HistData --> Patterns["CN_STOCK_KLINE_PATTERN"]
        HistData --> Strategies["CN_STOCK_STRATEGIES_*"]
    end
    
    subgraph "Signal Tables"
        Indicators --> BuySignals["CN_STOCK_INDICATORS_BUY"]
        Indicators --> SellSignals["CN_STOCK_INDICATORS_SELL"]
    end
    
    subgraph "Performance Analysis"
        BuySignals --> Backtest["CN_STOCK_BACKTEST_DATA"]
        SellSignals --> Backtest
        Strategies --> Backtest
        HistData --> Backtest
    end
```

Sources: [instock/job/execute_daily_job.py:35-66](), [instock/job/backtest_data_daily_job.py:25-43]()

## Parallel Processing Implementation

The system leverages Python's `concurrent.futures` module extensively to maximize processing efficiency while respecting data dependencies.

### ThreadPool Configuration

| Job Component | Worker Pool Size | Processing Strategy |
|---------------|------------------|-------------------|
| `indicators_data_daily_job` | 40 workers | Per-stock parallel indicator calculation |
| `strategy_data_daily_job` | 40 workers | Per-stock parallel strategy evaluation |
| `klinepattern_data_daily_job` | 40 workers | Per-stock parallel pattern recognition |
| `backtest_data_daily_job` | 40 workers | Per-record parallel performance calculation |

### Synchronization Points

The system implements explicit synchronization through sequential execution of dependent jobs:

1. **Pre-parallel Phase**: Database setup, real-time data collection, stock selection
2. **Parallel Phase**: Independent analysis jobs (indicators, patterns, strategies, other data)
3. **Post-parallel Phase**: Backtesting (requires all analysis results), after-close data

Sources: [instock/job/indicators_data_daily_job.py:61-83](), [instock/job/strategy_data_daily_job.py:57-82](), [instock/job/backtest_data_daily_job.py:74-94]()

## Error Handling and Logging

The job system implements comprehensive error handling with detailed logging for monitoring and debugging purposes.

### Logging Configuration

The main orchestrator configures centralized logging to `stock_execute_job.log` with timestamp formatting. Each individual job module implements try-catch blocks around critical operations with specific error context.

**Error Handling Patterns:**
- Database operations wrapped in try-catch with table-specific error messages
- Concurrent processing includes per-worker exception handling
- Stock-specific processing errors logged with stock codes for easier debugging

### Exception Recovery

Most jobs implement graceful degradation:
- Database table existence checks before operations
- Data validation before processing
- Continuation of processing despite individual stock failures

Sources: [instock/job/execute_daily_job.py:16-21](), [instock/job/basic_data_daily_job.py:42-43](), [instock/job/indicators_data_daily_job.py:76-77]()

---

# Page: Financial Analysis Engine

# Financial Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/indicator/calculate_indicator.py](instock/core/indicator/calculate_indicator.py)
- [instock/core/kline/__init__.py](instock/core/kline/__init__.py)
- [instock/core/kline/indicator_web_dic.py](instock/core/kline/indicator_web_dic.py)
- [instock/core/pattern/pattern_recognitions.py](instock/core/pattern/pattern_recognitions.py)

</details>



The Financial Analysis Engine is the core computational component of the InStock system responsible for technical analysis calculations, pattern recognition, and quantitative metrics generation. This engine processes historical price and volume data to produce 80+ technical indicators and identify 61+ K-line patterns for investment decision support.

For information about trading strategies that utilize these analysis outputs, see [Trading Strategies](#4). For web visualization of analysis results, see [K-line Charts and Technical Visualization](#5.3).

## Core Components Overview

The Financial Analysis Engine consists of three primary modules that work together to provide comprehensive technical analysis capabilities:

```mermaid
graph TB
    subgraph "Financial Analysis Engine"
        TechIndicators["Technical Indicators<br/>calculate_indicator.py"]
        PatternRec["Pattern Recognition<br/>pattern_recognitions.py"]
        IndicatorMeta["Indicator Metadata<br/>indicator_web_dic.py"]
    end
    
    subgraph "External Dependencies"
        TALib["TA-Lib Library<br/>80+ Technical Functions"]
        NumPy["NumPy<br/>Mathematical Operations"]
        Pandas["Pandas<br/>Data Manipulation"]
    end
    
    subgraph "Input Data"
        OHLCV["OHLCV Price Data<br/>(Open, High, Low, Close, Volume)"]
        MarketData["Market Metadata<br/>(Amount, p_change)"]
    end
    
    subgraph "Output Products"
        Indicators["Technical Indicators<br/>(MACD, RSI, BOLL, etc.)"]
        Patterns["Candlestick Patterns<br/>(Hammer, Doji, Engulfing, etc.)"]
        Signals["Trading Signals<br/>(Buy/Sell Recommendations)"]
    end
    
    OHLCV --> TechIndicators
    MarketData --> TechIndicators
    
    OHLCV --> PatternRec
    
    TechIndicators --> Indicators
    PatternRec --> Patterns
    
    Indicators --> Signals
    Patterns --> Signals
    
    TALib --> TechIndicators
    NumPy --> TechIndicators
    Pandas --> TechIndicators
    
    IndicatorMeta --> TechIndicators
```

Sources: [instock/core/indicator/calculate_indicator.py:1-453](), [instock/core/pattern/pattern_recognitions.py:1-71](), [instock/core/kline/indicator_web_dic.py:1-200]()

## Technical Indicators Module

The technical indicators module implements comprehensive calculations for market analysis through the `calculate_indicator.py` module. The primary entry point is the `get_indicators()` function which processes OHLCV data and returns a DataFrame with calculated indicators.

### Indicator Calculation Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        InputData["OHLCV DataFrame"]
        DateFilter["Date Filtering<br/>(end_date parameter)"]
        ThresholdFilter["Threshold Filtering<br/>(calc_threshold parameter)"]
    end
    
    subgraph "Calculation Engine"
        TALibCalls["TA-Lib Function Calls<br/>(tl.MACD, tl.RSI, etc.)"]
        CustomCalc["Custom Calculations<br/>(Supertrend, DMI, etc.)"]
        NaNHandling["NaN/Inf Value Handling<br/>(np.errstate context)"]
    end
    
    subgraph "Indicator Categories"
        TrendInd["Trend Indicators<br/>(MACD, TRIX, DMA)"]
        MomentumInd["Momentum Indicators<br/>(RSI, KDJ, CCI)"]
        VolumeInd["Volume Indicators<br/>(OBV, VR, MFI)"]
        VolatilityInd["Volatility Indicators<br/>(ATR, BOLL, ENE)"]
    end
    
    InputData --> DateFilter
    DateFilter --> ThresholdFilter
    ThresholdFilter --> TALibCalls
    ThresholdFilter --> CustomCalc
    
    TALibCalls --> NaNHandling
    CustomCalc --> NaNHandling
    
    NaNHandling --> TrendInd
    NaNHandling --> MomentumInd
    NaNHandling --> VolumeInd
    NaNHandling --> VolatilityInd
```

Sources: [instock/core/indicator/calculate_indicator.py:13-411]()

### Key Technical Indicators

The system implements the following major indicator categories:

| Category | Indicators | TA-Lib Functions Used |
|----------|------------|----------------------|
| **Trend Following** | MACD, TRIX, DMA, TEMA | `tl.MACD()`, `tl.TRIX()`, `tl.TEMA()` |
| **Momentum Oscillators** | RSI, KDJ, CCI, W&R | `tl.RSI()`, `tl.STOCH()`, `tl.CCI()`, `tl.WILLR()` |
| **Volume Analysis** | OBV, VR, MFI, VWMA | `tl.OBV()`, `tl.MFI()` (custom VR/VWMA) |
| **Volatility Measures** | ATR, BOLL, Supertrend | `tl.ATR()`, `tl.BBANDS()` (custom Supertrend) |
| **Directional Movement** | DMI, ADX, PDI, MDI | Custom implementation based on TA-Lib ATR |

Sources: [instock/core/indicator/calculate_indicator.py:33-404](), [instock/core/kline/indicator_web_dic.py:9-199]()

### Advanced Indicator Implementations

Several indicators use custom implementations that differ from standard TA-Lib calculations:

**Supertrend Calculation** [instock/core/indicator/calculate_indicator.py:225-278]():
- Uses custom iterative logic for dynamic support/resistance levels
- Combines ATR-based volatility with price action analysis
- Implements state-based trend following logic

**DMI (Directional Movement Index)** [instock/core/indicator/calculate_indicator.py:128-152]():
- Custom implementation following stockstats methodology
- Uses EMA smoothing instead of standard Wilder's smoothing
- Calculates PDI, MDI, DX, ADX, and ADXR components

**CR (Price Momentum)** [instock/core/indicator/calculate_indicator.py:61-77]():
- Utilizes mean price calculation (`amount/volume`)
- Implements 26-period momentum analysis
- Includes multiple moving average crossovers

Sources: [instock/core/indicator/calculate_indicator.py:61-278]()

## Pattern Recognition Module

The pattern recognition system identifies candlestick patterns and chart formations through the `pattern_recognitions.py` module. This module integrates with TA-Lib's pattern recognition functions to detect 61+ different K-line patterns.

### Pattern Recognition Architecture

```mermaid
graph TB
    subgraph "Pattern Recognition Flow"
        InputOHLC["OHLC Data Input<br/>(Open, High, Low, Close)"]
        PatternEngine["Pattern Engine<br/>get_pattern_recognitions()"]
        TALibPatterns["TA-Lib Pattern Functions<br/>(CDL functions)"]
    end
    
    subgraph "Pattern Categories"
        Reversal["Reversal Patterns<br/>(Hammer, Doji, Engulfing)"]
        Continuation["Continuation Patterns<br/>(Gap patterns, Flags)"]
        Indecision["Indecision Patterns<br/>(Spinning tops, Stars)"]
    end
    
    subgraph "Pattern Output"
        PatternSignals["Pattern Signals<br/>(0, +100, -100)"]
        StockResults["Stock-specific Results<br/>get_pattern_recognition()"]
        FilteredResults["Filtered Active Patterns"]
    end
    
    InputOHLC --> PatternEngine
    PatternEngine --> TALibPatterns
    
    TALibPatterns --> Reversal
    TALibPatterns --> Continuation  
    TALibPatterns --> Indecision
    
    Reversal --> PatternSignals
    Continuation --> PatternSignals
    Indecision --> PatternSignals
    
    PatternSignals --> StockResults
    StockResults --> FilteredResults
```

Sources: [instock/core/pattern/pattern_recognitions.py:10-70]()

### Pattern Recognition Functions

The module provides two primary functions for pattern analysis:

**`get_pattern_recognitions()`** [instock/core/pattern/pattern_recognitions.py:10-34]():
- Processes full DataFrame of OHLC data
- Applies TA-Lib pattern recognition functions via `stock_column` mapping
- Returns comprehensive pattern analysis results

**`get_pattern_recognition()`** [instock/core/pattern/pattern_recognitions.py:37-70]():
- Analyzes patterns for individual stocks
- Filters results to return only active patterns (non-zero values)
- Used in daily batch processing for pattern identification

The pattern recognition system uses a dictionary-based approach where each pattern type maps to its corresponding TA-Lib CDL function, enabling dynamic pattern detection across all supported candlestick formations.

Sources: [instock/core/pattern/pattern_recognitions.py:22-66]()

## Indicator Metadata and Web Integration

The `indicator_web_dic.py` module provides comprehensive metadata for web visualization and user interface generation. This module defines the `indicators_dic` array containing structured information about each technical indicator.

### Indicator Metadata Structure

Each indicator entry contains:
- **Title**: Display name for web interface
- **Description**: HTML description with external documentation links  
- **Data Columns**: Tuple of database column names for the indicator

```mermaid
graph LR
    subgraph "Indicator Metadata System"
        MetaDict["indicators_dic Array<br/>25+ Indicator Definitions"]
        WebInterface["Web Visualization<br/>Chart Generation"]
        Documentation["External Links<br/>Technical Analysis Guides"]
    end
    
    subgraph "Indicator Categories in Metadata"
        TrendMeta["Trend Indicators<br/>(MACD, TRIX, DMA, TEMA)"]
        OscillatorMeta["Oscillators<br/>(RSI, KDJ, CCI, W&R)"] 
        VolumeMeta["Volume Indicators<br/>(OBV, VR, MFI)"]
        VolatilityMeta["Volatility Bands<br/>(BOLL, ENE, ATR)"]
    end
    
    MetaDict --> TrendMeta
    MetaDict --> OscillatorMeta
    MetaDict --> VolumeMeta
    MetaDict --> VolatilityMeta
    
    TrendMeta --> WebInterface
    OscillatorMeta --> WebInterface
    VolumeMeta --> WebInterface
    VolatilityMeta --> WebInterface
    
    MetaDict --> Documentation
```

Sources: [instock/core/kline/indicator_web_dic.py:8-199]()

### Key Indicator Definitions

The metadata system includes comprehensive definitions for major indicators:

**MACD Configuration** [instock/core/kline/indicator_web_dic.py:10-15]():
```python
{
    "title": "MACD",
    "desc": "平滑异同移动平均指标(MACD)",
    "dic": ("macd", "macds", "macdh")
}
```

**Bollinger Bands Configuration** [instock/core/kline/indicator_web_dic.py:35-39]():
```python
{
    "title": "BOLL", 
    "desc": "布林线指标(BOLL)",
    "dic": ("close", "boll_ub", "boll", "boll_lb")
}
```

This metadata structure enables dynamic web interface generation and provides consistent indicator documentation across the system.

Sources: [instock/core/kline/indicator_web_dic.py:9-198]()

## Data Processing Pipeline

The Financial Analysis Engine integrates with the broader InStock system through a structured data processing pipeline that handles both batch and real-time analysis requirements.

### Analysis Processing Flow

```mermaid
graph TB
    subgraph "Input Data Pipeline"
        StockData["Stock Historical Data<br/>(CN_STOCK_SPOT table)"]
        RealtimeData["Real-time Market Data<br/>(Live price feeds)"]
    end
    
    subgraph "Analysis Engine Processing" 
        DataValidation["Data Validation<br/>(Length checks, NaN handling)"]
        IndicatorCalc["Indicator Calculations<br/>get_indicators()"]
        PatternAnalysis["Pattern Recognition<br/>get_pattern_recognitions()"]
        ResultAggregation["Result Aggregation<br/>(DataFrame assembly)"]
    end
    
    subgraph "Output Storage"
        IndicatorTable["CN_STOCK_INDICATORS<br/>(Technical indicators)"]
        PatternTable["CN_STOCK_KLINE_PATTERN<br/>(Pattern results)"]
        StrategyInput["Strategy Analysis Input<br/>(For trading decisions)"]
    end
    
    subgraph "Error Handling"
        ExceptionLog["Exception Logging<br/>(Code-specific errors)"]
        FallbackValues["Fallback Values<br/>(Zero values for failed calculations)"]
    end
    
    StockData --> DataValidation
    RealtimeData --> DataValidation
    
    DataValidation --> IndicatorCalc
    DataValidation --> PatternAnalysis
    
    IndicatorCalc --> ResultAggregation
    PatternAnalysis --> ResultAggregation
    
    ResultAggregation --> IndicatorTable
    ResultAggregation --> PatternTable
    ResultAggregation --> StrategyInput
    
    IndicatorCalc --> ExceptionLog
    PatternAnalysis --> ExceptionLog
    ExceptionLog --> FallbackValues
```

Sources: [instock/core/indicator/calculate_indicator.py:409-452](), [instock/core/pattern/pattern_recognitions.py:67-70]()

### Batch Processing Integration

The Financial Analysis Engine integrates with daily job processing through standardized interfaces:

**Single Stock Analysis** [instock/core/indicator/calculate_indicator.py:414-452]():
- `get_indicator()` function processes individual stock data
- Handles data validation and fallback value generation
- Returns pandas Series with calculated indicator values
- Integrates with daily indicator processing jobs

**Pattern Recognition Batch Processing** [instock/core/pattern/pattern_recognitions.py:37-70]():
- `get_pattern_recognition()` function for individual stock patterns
- Filters results to return only active pattern signals
- Provides code-specific pattern analysis for daily jobs

The engine's modular design enables both real-time analysis for web interfaces and batch processing for daily data updates, ensuring comprehensive technical analysis coverage across the InStock system.

Sources: [instock/core/indicator/calculate_indicator.py:13-452](), [instock/core/pattern/pattern_recognitions.py:10-70]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/indicator/calculate_indicator.py](instock/core/indicator/calculate_indicator.py)
- [instock/core/kline/__init__.py](instock/core/kline/__init__.py)
- [instock/core/kline/indicator_web_dic.py](instock/core/kline/indicator_web_dic.py)

</details>



## Purpose and Scope

The Technical Indicators system implements comprehensive technical analysis calculations for stock market data using over 80 different technical indicators. This module processes historical stock price and volume data to generate momentum oscillators, trend indicators, volatility measures, and volume-based signals that are used throughout the InStock platform for trading strategies, pattern recognition, and investment analysis.

For information about how these indicators are used in trading strategies, see [Trading Strategies](#4). For details about pattern recognition that works alongside these indicators, see [K-line Pattern Recognition](#3.2).

## System Architecture

```mermaid
graph TB
    subgraph "Input Data Sources"
        StockData["Stock Price Data<br/>(OHLCV + Amount)"]
        HistoricalData["Historical Market Data<br/>CN_STOCK_SPOT table"]
    end
    
    subgraph "Core Indicator Engine"
        CalculateIndicator["calculate_indicator.py<br/>get_indicators()"]
        TALib["TA-Lib Library<br/>80+ Technical Functions"]
        CustomAlgorithms["Custom Calculations<br/>(Supertrend, CR, VR, etc.)"]
    end
    
    subgraph "Indicator Categories"
        TrendIndicators["Trend Indicators<br/>(MACD, TRIX, DMA)"]
        Oscillators["Momentum Oscillators<br/>(RSI, KDJ, CCI)"]
        VolatilityIndicators["Volatility Indicators<br/>(BOLL, ATR, ENE)"]
        VolumeIndicators["Volume Indicators<br/>(OBV, VR, MFI)"]
    end
    
    subgraph "Output Storage"
        IndicatorsTable["CN_STOCK_INDICATORS<br/>Database Table"]
        WebDisplay["indicator_web_dic.py<br/>Web Interface Mapping"]
    end
    
    subgraph "Downstream Usage"
        Strategies["Trading Strategies<br/>Signal Generation"]
        WebVisualization["K-line Charts<br/>Technical Overlays"]
        Backtesting["Performance Analysis<br/>Strategy Validation"]
    end
    
    StockData --> CalculateIndicator
    HistoricalData --> CalculateIndicator
    CalculateIndicator --> TALib
    CalculateIndicator --> CustomAlgorithms
    
    TALib --> TrendIndicators
    TALib --> Oscillators
    TALib --> VolatilityIndicators
    CustomAlgorithms --> VolumeIndicators
    
    TrendIndicators --> IndicatorsTable
    Oscillators --> IndicatorsTable
    VolatilityIndicators --> IndicatorsTable
    VolumeIndicators --> IndicatorsTable
    
    IndicatorsTable --> Strategies
    IndicatorsTable --> WebVisualization
    IndicatorsTable --> Backtesting
    IndicatorsTable --> WebDisplay
```

Sources: [instock/core/indicator/calculate_indicator.py:1-453](), [instock/core/kline/indicator_web_dic.py:1-200]()

## Technical Indicator Categories

The system implements 25 major indicator groups across four primary categories:

| Category | Indicators | Purpose | Key Metrics |
|----------|------------|---------|-------------|
| **Trend Indicators** | MACD, TRIX, TEMA, DMA, Supertrend | Identify trend direction and strength | `macd`, `trix`, `tema`, `supertrend` |
| **Momentum Oscillators** | RSI, KDJ, W&R, CCI, ROC, PSY | Measure price momentum and overbought/oversold conditions | `rsi`, `kdjk`, `wr_14`, `cci`, `roc` |
| **Volatility Indicators** | BOLL, ENE, ATR, VHF | Assess price volatility and trading ranges | `boll_ub`, `boll_lb`, `atr`, `vhf` |
| **Volume Indicators** | OBV, VR, MFI, VWMA, EMV, FI | Analyze volume patterns and money flow | `obv`, `vr`, `mfi`, `vwma`, `emv` |

Sources: [instock/core/kline/indicator_web_dic.py:9-199](), [instock/core/indicator/calculate_indicator.py:33-405]()

## Core Implementation Architecture

```mermaid
graph LR
    subgraph "get_indicators Function Flow"
        InputData["`data: DataFrame
        end_date: str
        threshold: int
        calc_threshold: int`"]
        
        DataPrep["Data Preparation<br/>Date filtering & copying"]
        
        subgraph "TA-Lib Calculations"
            MACD_Calc["tl.MACD()<br/>lines 34-38"]
            KDJ_Calc["tl.STOCH()<br/>lines 41-46"] 
            BOLL_Calc["tl.BBANDS()<br/>lines 49-53"]
            RSI_Calc["tl.RSI()<br/>lines 80-87"]
            Other_TALib["60+ other TA-Lib calls"]
        end
        
        subgraph "Custom Algorithms"
            CR_Custom["CR Calculation<br/>lines 61-77"]
            DMI_Custom["DMI/ADX Custom<br/>lines 129-152"]
            Supertrend_Custom["Supertrend Algorithm<br/>lines 225-278"]
        end
        
        ErrorHandling["NaN/Inf Handling<br/>np.errstate context"]
        
        OutputData["Enhanced DataFrame<br/>with 80+ new columns"]
    end
    
    InputData --> DataPrep
    DataPrep --> MACD_Calc
    DataPrep --> KDJ_Calc
    DataPrep --> BOLL_Calc
    DataPrep --> RSI_Calc
    DataPrep --> Other_TALib
    DataPrep --> CR_Custom
    DataPrep --> DMI_Custom
    DataPrep --> Supertrend_Custom
    
    MACD_Calc --> ErrorHandling
    KDJ_Calc --> ErrorHandling
    BOLL_Calc --> ErrorHandling
    RSI_Calc --> ErrorHandling
    Other_TALib --> ErrorHandling
    CR_Custom --> ErrorHandling
    DMI_Custom --> ErrorHandling
    Supertrend_Custom --> ErrorHandling
    
    ErrorHandling --> OutputData
```

Sources: [instock/core/indicator/calculate_indicator.py:13-408]()

## Key Technical Indicator Implementations

### MACD (Moving Average Convergence Divergence)
The MACD implementation uses TA-Lib's standard 12/26/9 configuration:
```python
data['macd'], data['macds'], data['macdh'] = tl.MACD(
    data['close'].values, fastperiod=12, slowperiod=26, signalperiod=9)
```

### KDJ Stochastic Oscillator
The KDJ indicator extends the standard stochastic with a J-line calculation:
```python
data['kdjk'], data['kdjd'] = tl.STOCH(
    data['high'].values, data['low'].values, data['close'].values, 
    fastk_period=9, slowk_period=5, slowd_period=5)
data['kdjj'] = 3 * data['kdjk'].values - 2 * data['kdjd'].values
```

### Custom Supertrend Algorithm
The Supertrend indicator is implemented with a custom algorithm rather than using TA-Lib:

```mermaid
graph TD
    ATRCalc["Calculate ATR * 3<br/>multiplier = 3"]
    HLAvg["HL Average<br/>(high + low) / 2"]
    BasicBands["Basic Upper/Lower Bands<br/>hl_avg ± (atr * 3)"]
    
    subgraph "Dynamic Band Logic"
        UpperBand["if curr_b_ub < last_ub OR<br/>last_close > last_ub<br/>then ub = curr_b_ub<br/>else ub = last_ub"]
        LowerBand["if curr_b_lb > last_lb OR<br/>last_close < last_lb<br/>then lb = curr_b_lb<br/>else lb = last_lb"]
    end
    
    TrendCalc["Trend Direction<br/>if last_st == last_ub<br/>follow upper logic<br/>else follow lower logic"]
    
    ATRCalc --> HLAvg
    HLAvg --> BasicBands
    BasicBands --> UpperBand
    BasicBands --> LowerBand
    UpperBand --> TrendCalc
    LowerBand --> TrendCalc
```

Sources: [instock/core/indicator/calculate_indicator.py:225-278]()

## Web Interface Integration

The `indicator_web_dic.py` module provides metadata for web visualization:

| Field | Purpose | Example |
|-------|---------|---------|
| `title` | Display name | "MACD", "RSI", "BOLL" |
| `desc` | HTML description with links | Educational links to indicator explanations |
| `dic` | Column mapping tuple | `("macd", "macds", "macdh")` for MACD |

This mapping enables the web interface to:
- Display indicators with proper names and descriptions
- Group related indicator components together
- Provide educational links for each indicator
- Structure data for chart visualization

Sources: [instock/core/kline/indicator_web_dic.py:9-199]()

## Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        RawData["Raw OHLCV Data<br/>date, open, high, low, close, volume, amount"]
        DataValidation["Data Validation<br/>Length check, null handling"]
    end
    
    subgraph "Indicator Calculation"
        NumpyContext["np.errstate<br/>divide='ignore', invalid='ignore'"]
        TALibCalls["80+ TA-Lib Functions<br/>Parallel calculation"]
        CustomLogic["Custom Algorithms<br/>Sequential processing"]
        ErrorNorm["Error Normalization<br/>NaN → 0, Inf → 0"]
    end
    
    subgraph "Output Generation"
        ColumnMapping["Column Assignment<br/>data.loc[:, 'indicator'] = values"]
        DataCopy["DataFrame Copy<br/>data.copy()"]
        Threshold["Threshold Application<br/>data.tail(n=threshold)"]
    end
    
    RawData --> DataValidation
    DataValidation --> NumpyContext
    NumpyContext --> TALibCalls
    NumpyContext --> CustomLogic
    TALibCalls --> ErrorNorm
    CustomLogic --> ErrorNorm
    ErrorNorm --> ColumnMapping
    ColumnMapping --> DataCopy
    DataCopy --> Threshold
```

Sources: [instock/core/indicator/calculate_indicator.py:31-407]()

The technical indicators system serves as a critical foundation for the InStock platform's quantitative analysis capabilities, providing reliable, standardized technical analysis metrics that feed into trading strategies, pattern recognition systems, and performance backtesting frameworks.

---

# Page: K-line Pattern Recognition

# K-line Pattern Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/pattern/pattern_recognitions.py](instock/core/pattern/pattern_recognitions.py)

</details>



## Overview

The K-line Pattern Recognition system provides automated detection of 61+ candlestick patterns and chart formations within the InStock platform. This component analyzes OHLC (Open, High, Low, Close) price data using TA-Lib pattern recognition functions to identify standard candlestick patterns that signal potential market reversals or continuations. The system processes historical price data and generates pattern indicators that are used in stock selection algorithms and backtesting strategies. For related technical analysis calculations, see [Technical Indicators](3.1).

Sources: [instock/core/pattern/pattern_recognitions.py]()

## System Context

The K-line Pattern Recognition module operates within the Core Processing Engine of the InStock system. It processes OHLC price data to identify candlestick patterns, which are then stored in the database and used by trading strategies and backtesting systems. The pattern recognition runs as part of the daily job execution pipeline.

### **System Integration Flow**
```mermaid
flowchart TD
    subgraph "Daily Job Pipeline"
        A["basic_data_daily_job.py"] --> B["OHLC Price Data"]
        B --> C["klinepattern_data_daily_job.py"]
        C --> D["get_pattern_recognitions()"]
        D --> E["CN_STOCK_KLINE_PATTERN Table"]
    end
    
    subgraph "Analysis Systems"
        E --> F["strategy_data_daily_job.py"]
        E --> G["Stock Selection"]
        E --> H["backtest_data_daily_job.py"]
    end
```

Sources: [instock/core/pattern/pattern_recognitions.py:10-34]()

## Implementation Details

The K-line Pattern Recognition system is implemented through two main functions in the `pattern_recognitions.py` file:

```mermaid
classDiagram
    class get_pattern_recognitions {
        +function(data, stock_column, end_date, threshold, calc_threshold)
        +Returns processed dataframe with pattern indicators
    }
    
    class get_pattern_recognition {
        +function(code_name, data, stock_column, date, calc_threshold)
        +Returns pattern recognition for single stock on specific date
    }
    
    get_pattern_recognition --> get_pattern_recognitions: calls
```

Sources: [instock/core/pattern/pattern_recognitions.py:10-70](instock/core/pattern/pattern_recognitions.py)

### Function: get_pattern_recognitions

This function processes a dataframe of stock price data to apply pattern recognition functions to the OHLC values.

**Parameters:**
- `data`: DataFrame containing stock price data with OHLC columns
- `stock_column`: Dictionary mapping pattern names to their calculation functions
- `end_date`: Optional cutoff date for data processing
- `threshold`: Optional limit for the number of rows to return
- `calc_threshold`: Optional number of rows to use for calculation

**Functionality:**
1. Filters data by date if `end_date` is provided
2. Limits data size if `calc_threshold` is provided
3. Applies each pattern recognition function to the OHLC data
4. Returns a subset of data based on `threshold` parameter

**Return Value:**
- DataFrame with original price data plus columns for each pattern indicator

Sources: [instock/core/pattern/pattern_recognitions.py:10-34](instock/core/pattern/pattern_recognitions.py)

### Function: get_pattern_recognition

This function gets pattern recognition results for a specific stock on a specific date.

**Parameters:**
- `code_name`: Tuple containing (date, stock_code)
- `data`: DataFrame with stock price data
- `stock_column`: Dictionary mapping pattern names to their calculation functions
- `date`: Optional date object (if not provided, uses date from code_name)
- `calc_threshold`: Number of rows to use for calculation (default: 12)

**Functionality:**
1. Determines the end date for analysis
2. Calls `get_pattern_recognitions` to process the data
3. Checks if any patterns were detected
4. If patterns exist, returns a Series with pattern indicators for the stock

**Return Value:**
- Series with pattern indicators or None if no patterns detected

Sources: [instock/core/pattern/pattern_recognitions.py:37-70](instock/core/pattern/pattern_recognitions.py)

## Data Flow

The following diagram illustrates how data flows through the K-line Pattern Recognition system:

```mermaid
flowchart TD
    A["Stock Price Data\n(OHLC values)"] --> B["get_pattern_recognitions()"]
    B --> C{"Apply Pattern\nFunctions"}
    C --> D["Processed Data\nwith Pattern Indicators"]
    E["Stock Code & Date"] --> F["get_pattern_recognition()"]
    F --> B
    D --> G{"Any Patterns\nDetected?"}
    G -- "Yes" --> H["Return Pattern\nIndicators"]
    G -- "No" --> I["Return None"]
```

Sources: [instock/core/pattern/pattern_recognitions.py:10-70](instock/core/pattern/pattern_recognitions.py)

## Pattern Recognition Function Structure

The pattern recognition functions are provided through the `stock_column` parameter, which maps pattern names to their TA-Lib calculation functions. The system supports 61+ standard candlestick patterns through TA-Lib's pattern recognition library.

### **Pattern Function Architecture**
```mermaid
classDiagram
    class stock_column {
        +Dict[str, Dict]
        +"CDL2CROWS": {func: talib.CDL2CROWS}
        +"CDL3BLACKCROWS": {func: talib.CDL3BLACKCROWS}
        +"CDLENGULFING": {func: talib.CDLENGULFING}
        +"CDLHAMMER": {func: talib.CDLHAMMER}
        +"CDLDOJI": {func: talib.CDLDOJI}
    }
    
    class talib_functions {
        +CDL2CROWS(open, high, low, close)
        +CDL3BLACKCROWS(open, high, low, close) 
        +CDLENGULFING(open, high, low, close)
        +CDLHAMMER(open, high, low, close)
        +Returns integer_array
    }
    
    stock_column --> talib_functions: "contains 61+ patterns"
```

Each TA-Lib pattern function:
1. Takes OHLC numpy arrays as input parameters
2. Returns integer array with pattern strength indicators
3. Uses values: 0 (no pattern), +100 (strong bullish), -100 (strong bearish)

Sources: [instock/core/pattern/pattern_recognitions.py:22-26]()

## Database Integration

Pattern recognition results are stored in the `CN_STOCK_KLINE_PATTERN` table. The table structure accommodates all 61+ supported candlestick patterns with standardized TA-Lib naming conventions.

### **Database Schema**
| Column | Type | Description |
|--------|------|-------------|
| date | DATE | Trading date of pattern detection |
| code | VARCHAR(20) | Stock code identifier |
| name | VARCHAR(20) | Stock name |
| cdl2crows | SMALLINT | Two Crows pattern (-100, 0, +100) |
| cdl3blackcrows | SMALLINT | Three Black Crows pattern |
| cdl3inside | SMALLINT | Three Inside Up/Down pattern |
| cdl3linestrike | SMALLINT | Three-Line Strike pattern |
| cdl3outside | SMALLINT | Three Outside Up/Down pattern |
| cdl3starsinsouth | SMALLINT | Three Stars In The South pattern |
| cdl3whitesoldiers | SMALLINT | Three Advancing White Soldiers |
| cdlabandonedbaby | SMALLINT | Abandoned Baby pattern |
| cdlengulfing | SMALLINT | Engulfing pattern |
| cdlhammer | SMALLINT | Hammer pattern |
| cdldoji | SMALLINT | Doji pattern |
| ... | ... | Additional 50+ pattern columns |

Pattern values follow TA-Lib conventions:
- **+100**: Strong bullish pattern
- **0**: No pattern detected  
- **-100**: Strong bearish pattern

Sources: [instock/core/pattern/pattern_recognitions.py:64-65]()

## Supported Pattern Categories

The system detects 61+ candlestick patterns organized into standard TA-Lib categories. These patterns provide signals for trend reversals, continuations, and market indecision.

### **Pattern Classification**
```mermaid
flowchart TD
    subgraph "Reversal Patterns"
        A["CDLHAMMER - Hammer"]
        B["CDLENGULFING - Engulfing"] 
        C["CDLMORNINGSTAR - Morning Star"]
        D["CDLEVENINGSTAR - Evening Star"]
        E["CDLHARAMI - Harami"]
    end
    
    subgraph "Continuation Patterns"
        F["CDL3WHITESOLDIERS - Three White Soldiers"]
        G["CDL3BLACKCROWS - Three Black Crows"]
        H["CDLTHRUSTING - Thrusting"]
        I["CDLSEPARATINGLINES - Separating Lines"]
    end
    
    subgraph "Indecision Patterns"
        J["CDLDOJI - Doji"]
        K["CDLSPINNINGTOP - Spinning Top"]
        L["CDLGRAVESTONEDOJI - Gravestone Doji"]
        M["CDLDRAGONFLYDOJI - Dragonfly Doji"]
    end
```

Common pattern examples:
- **Bullish Reversal**: `CDLHAMMER`, `CDLMORNINGSTAR`, `CDLPIERCING`
- **Bearish Reversal**: `CDLHANGINGMAN`, `CDLEVENINGSTAR`, `CDLDARKCLOUDCOVER`  
- **Indecision**: `CDLDOJI`, `CDLSPINNINGTOP`, `CDLHARAMI`

Sources: [instock/core/pattern/pattern_recognitions.py:22-26]()

## Usage Examples

To use the K-line Pattern Recognition system:

1. Prepare your stock data with OHLC columns
2. Define your pattern recognition functions (or use standard TA-Lib functions)
3. Call the appropriate function:

For analyzing a dataset with multiple dates:
```python
results = get_pattern_recognitions(stock_data, pattern_functions)
```

For a specific stock on a specific date:
```python
pattern = get_pattern_recognition((date_str, stock_code), stock_data, pattern_functions)
```

## Integration with Daily Job System

The K-line Pattern Recognition system integrates into the daily job execution pipeline and feeds results to downstream analysis systems.

### **Job Execution Integration**
```mermaid
flowchart TD
    subgraph "Daily Job Pipeline"
        A["execute_daily_job.py"] --> B["klinepattern_data_daily_job.py"]
        B --> C["get_pattern_recognition()"]
        C --> D["CN_STOCK_KLINE_PATTERN"]
    end
    
    subgraph "Downstream Systems"
        D --> E["strategy_data_daily_job.py"]
        D --> F["Stock Selection Algorithms"] 
        D --> G["backtest_data_daily_job.py"]
        D --> H["Web Interface Queries"]
    end
    
    subgraph "Analysis Components"
        E --> I["Trading Strategy Results"]
        F --> J["Stock Screening"]
        G --> K["Performance Backtesting"]
        H --> L["Pattern Visualization"]
    end
```

The pattern recognition results are consumed by:
- **Strategy Systems**: Pattern-based trading signal generation
- **Stock Selection**: Pattern filtering in stock screening
- **Backtesting**: Historical pattern performance analysis  
- **Web Interface**: Interactive pattern visualization and filtering

Sources: [instock/core/pattern/pattern_recognitions.py:37-70]()

## Limitations and Considerations

When using the K-line Pattern Recognition system, be aware of the following:

1. Pattern recognition requires sufficient historical data (at least as many bars as specified in `calc_threshold`)
2. False signals may occur due to market noise or unusual price movements
3. Pattern recognition is most effective when combined with other technical analysis tools
4. The system returns `None` if no patterns are detected or if there is insufficient data

Sources: [instock/core/pattern/pattern_recognitions.py:48-49](instock/core/pattern/pattern_recognitions.py), [instock/core/pattern/pattern_recognitions.py:57-65](instock/core/pattern/pattern_recognitions.py)

---

# Page: Chip Distribution (CYQ) Analysis

# Chip Distribution (CYQ) Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/kline/cyq.js](instock/core/kline/cyq.js)
- [instock/core/kline/cyq.py](instock/core/kline/cyq.py)

</details>



## Purpose and Scope

This document describes the Chip Distribution (CYQ) Analysis subsystem, which implements advanced algorithms for analyzing price-volume relationships and market psychology through chip distribution calculations. The CYQ module calculates and visualizes the distribution of trading volumes at different price levels, providing insights into where shareholders likely purchased their shares and their current profit/loss status.

The system implements a sophisticated mathematical model that tracks volume decay over time and distributes trading activity across price levels based on triangular distribution patterns. This enables analysis of market psychology, identification of support/resistance levels, and measurement of shareholder profit ratios.

For information about related technical indicators, see [Technical Indicators](#3.1). For pattern-based analysis, see [K-line Pattern Recognition](#3.2).

Sources: [instock/core/kline/cyq.py:8-13](), [instock/core/kline/cyq.js:2-8]()

## Overview

The Chip Distribution functionality calculates how trading volume has been distributed across price levels over a specified historical period (default: 210 trading days). It uses a mathematical model that:

1. Tracks the price ranges and trading volumes for each historical day
2. Applies a decay function to simulate turnover of shares
3. Builds a cost distribution map showing where most shareholders likely purchased their shares
4. Calculates key metrics including:
   - Average cost basis
   - Profit ratio (percentage of holders in profit at current price)
   - Cost concentration metrics (showing how tightly clustered shareholder costs are)

The result is visualized alongside the main stock chart, providing traders with insights about potential support and resistance levels based on actual historical trading patterns.

Sources: [instock/core/kline/cyq.py:8-13](), [instock/core/kline/cyq.js:2-26]()

## Algorithm Implementation

The Chip Distribution calculation is implemented in dual architectures: Python (`CYQCalculator` class in `cyq.py`) for server-side processing and JavaScript (`CYQCalculator` function in `cyq.js`) for client-side interactive features. Both implementations use identical mathematical algorithms.

### Core Class Structure

```mermaid
classDiagram
    class CYQCalculator {
        +klinedata: DataFrame/Array
        +fator: int
        +range: int  
        +tradingdays: int
        +__init__(kdata, accuracy_factor, crange, cyq_days)
        +calc(index) CYQData
    }
    
    class CYQData {
        +x: Array~number~
        +y: Array~number~
        +benefit_part: float
        +avg_cost: string
        +percent_chips: dict
        +b: int
        +d: date
        +t: int
        +compute_percent_chips(percent) dict
        +get_benefit_part(price) float
    }
    
    CYQCalculator --> CYQData : returns
    
    note for CYQCalculator "Python: cyq.py:13-23\nJavaScript: cyq.js:9-26"
    note for CYQData "Python: cyq.py:108-165\nJavaScript: cyq.js:153-222"
```

**CYQ Class Architecture**

### Calculation Process Flow

```mermaid
flowchart TD
    subgraph "Input_Processing" ["Input Processing"]
        A["kdata: K-line DataFrame"] --> B["CYQCalculator.__init__()"]
        B --> B1["fator: 150"]
        B --> B2["range: 120"] 
        B --> B3["tradingdays: 210"]
    end
    
    subgraph "Price_Range_Setup" ["Price Range Setup"]
        B --> C["calc(index)"]
        C --> D["maxprice/minprice calculation"]
        D --> E["accuracy = (maxprice-minprice)/(fator-1)"]
        E --> F["yrange[] price levels"]
    end
    
    subgraph "Distribution_Calculation" ["Distribution Calculation"] 
        F --> G["xdata = [0] * fator"]
        G --> H["for each trading day"]
        H --> I["xdata[n] *= (1 - turnover_rate)"]
        I --> J["triangular distribution"]
        J --> K["GPoint calculation"]
        K --> H
    end
    
    subgraph "Metrics_Generation" ["Metrics Generation"]
        G --> L["get_cost_by_chip()"]
        L --> M["CYQData.avg_cost"]
        L --> N["CYQData.benefit_part"]
        L --> O["CYQData.percent_chips"]
        L --> P["return CYQData"]
    end
```

**CYQ Algorithm Processing Pipeline**

Sources: [instock/core/kline/cyq.py:27-165](), [instock/core/kline/cyq.js:32-223]()

### Key Algorithm Components

| Component | Implementation | Code Reference |
|-----------|---------------|----------------|
| **Price Range Setup** | `maxprice`/`minprice` calculation from K-line data | [cyq.py:28-41](), [cyq.js:34-56]() |
| **Accuracy Calculation** | `accuracy = max(0.01, (maxprice-minprice)/(fator-1))` | [cyq.py:44](), [cyq.js:58]() |
| **Volume Decay** | `xdata[n] *= (1 - turnover_rate)` for each day | [cyq.py:71](), [cyq.js:85]() |
| **Triangular Distribution** | Volume distributed based on `GPoint` calculation | [cyq.py:67-90](), [cyq.js:82-113]() |
| **Cost Calculation** | `get_cost_by_chip()` function for percentile costs | [cyq.py:96-105](), [cyq.js:138-149]() |

### Volume Distribution Algorithm

The core volume distribution logic implements a triangular distribution pattern:

```mermaid
flowchart TD
    subgraph "Daily_Volume_Processing" ["Daily Volume Processing"]
        A["open, close, high, low, turnover"] --> B["avg = (open+close+high+low)/4"]
        B --> C["turnover_rate = min(1, turnover/100)"]
        C --> D["H = int((high-minprice)/accuracy)"]
        C --> E["L = int((low-minprice)/accuracy + 0.99)"]
    end
    
    subgraph "GPoint_Calculation" ["GPoint Calculation"]
        B --> F{"high == low?"}
        F -->|Yes| G["GPoint[0] = fator - 1"]
        F -->|No| H["GPoint[0] = 2/(high-low)"]
        G --> I["GPoint[1] = int((avg-minprice)/accuracy)"]
        H --> I
    end
    
    subgraph "Distribution_Logic" ["Distribution Logic"]
        F -->|"flat line"| J["xdata[GPoint[1]] += GPoint[0]*turnover_rate/2"]
        F -->|"normal"| K["for j in range(L, H+1)"]
        K --> L["curprice = minprice + accuracy * j"]
        L --> M{"curprice <= avg?"}
        M -->|Yes| N["xdata[j] += (curprice-low)/(avg-low) * GPoint[0] * turnover_rate"]
        M -->|No| O["xdata[j] += (high-curprice)/(high-avg) * GPoint[0] * turnover_rate"]
    end
```

**Volume Distribution Triangular Algorithm**

This algorithm creates maximum distribution at the average price `(open+close+high+low)/4` with linear decay toward the high and low extremes, simulating realistic trading concentration patterns.

Sources: [instock/core/kline/cyq.py:60-90](), [instock/core/kline/cyq.js:76-113]()

## Key Metrics and Interpretation

The CYQ calculation produces several important metrics:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Average Cost | The price level at which 50% of chips are above and 50% are below | Significant potential support/resistance level |
| Profit Ratio | Percentage of chips with cost basis below current price | Higher values in uptrends can signal increased selling pressure |
| 90% Cost Range | Price range containing 90% of all chips | Shows overall distribution width |
| 70% Cost Range | Price range containing 70% of all chips | Shows core distribution width |
| Concentration | Ratio of range width to average price | Lower values indicate tighter clustering of costs |

Sources: [instock/core/kline/cyq.py:92-157](), [instock/core/kline/cyq.js:114-222]()

## System Integration

The CYQ module integrates with the InStock system through multiple layers, bridging data processing, web handling, and client-side visualization:

```mermaid
graph TD
    subgraph "Web_Layer" ["Web Request Layer"]
        A["GetDataIndicatorsHandler"] --> B["GetDataIndicatorsHandler.get()"]
        B --> C["stockfetch.get_data()"]
    end
    
    subgraph "Visualization_Layer" ["Visualization Processing"]
        C --> D["get_plot_kline()"]
        D --> E["CYQCalculator(kdata)"]
        E --> F["cyq_cal.calc(index)"]
        F --> G["Bokeh Figure p_cyq"]
        G --> H["cyq_avgcost_line, cyq_up_varea, cyq_down_varea"]
    end
    
    subgraph "Template_Layer" ["Template Integration"]
        H --> I["stock_indicators.html"]
        I --> J["cyq.js included"]
        J --> K["CYQDraw(index)"]
    end
    
    subgraph "Client_Processing" ["Client-Side Processing"]
        K --> L["CYQCalculator JS constructor"]
        L --> M["cyq_cal.calc(index)"]
        M --> N["cyq_down_varea.data, cyq_up_varea.data"]
        N --> O["div_cyq.text HTML update"]
    end
    
    A --> P["tornado.web.RequestHandler"]
    G --> Q["bokeh.plotting.figure"]
    L --> R["JavaScript CYQ implementation"]
```

**CYQ System Integration Architecture**

### File Dependencies

| Component | File Path | Key Classes/Functions |
|-----------|-----------|----------------------|
| **Web Handler** | `instock/web/dataIndicatorsHandler.py` | `GetDataIndicatorsHandler.get()` |
| **Visualization** | `instock/core/kline/visualization.py` | `get_plot_kline()` |
| **Python CYQ** | `instock/core/kline/cyq.py` | `CYQCalculator`, `CYQData` |
| **JavaScript CYQ** | `instock/core/kline/cyq.js` | `CYQCalculator()`, `CYQDraw()` |
| **Template** | `instock/web/templates/stock_indicators.html` | CYQ chart integration |
| **Data Fetching** | `instock/core/stockfetch.py` | `get_data()` K-line data source |

Sources: [instock/web/dataIndicatorsHandler.py:15-40](), [instock/core/kline/visualization.py:29-271](), [instock/core/kline/cyq.py:13-165](), [instock/core/kline/cyq.js:9-365]()

### Bokeh Visualization Components

The CYQ visualization uses specific Bokeh chart components that are dynamically updated through JavaScript callbacks:

```mermaid
flowchart TB
    subgraph "Bokeh_Figure_p_cyq" ["p_cyq Bokeh Figure"]
        A["p_cyq = figure()"] --> B["cyq_avgcost_line = p_cyq.line()"]
        A --> C["cyq_avgcost_text = p_cyq.text()"]
        A --> D["cyq_down_varea = p_cyq.varea()"]
        A --> E["cyq_up_varea = p_cyq.varea()"]
    end
    
    subgraph "HTML_Div_Components" ["HTML Div Components"]
        F["div_cyq = Div()"] --> G["profit ratio display"]
        F --> H["average cost display"]
        F --> I["90%/70% cost ranges"]
        F --> J["concentration metrics"]
    end
    
    subgraph "JavaScript_Callbacks" ["JavaScript Callback System"]
        K["CrosshairTool callback"] --> L["CYQDraw(index)"]
        L --> M["cyq_cal.calc(index)"]
        M --> N["cm_result.x, cm_result.y"]
        N --> O["cyq_down_varea.data = {x: down_x, y1: cm_result.y}"]
        N --> P["cyq_up_varea.data = {x: up_x, y1: cm_result.y}"]
        N --> Q["div_cyq.text = HTML template"]
    end
    
    B --> L
    C --> L
    D --> O
    E --> P
    F --> Q
```

**CYQ Bokeh Visualization Architecture**

### Interactive Update Mechanism

| Component | Data Source | Update Trigger |
|-----------|-------------|----------------|
| `cyq_down_varea.data` | `down_x = cm_result.x.slice(0, cm_result.b)` | CrosshairTool callback |
| `cyq_up_varea.data` | `up_x = cm_result.x.slice(cm_result.b)` | CrosshairTool callback |
| `cyq_avgcost_line.data` | `{x: [0, cm_result.x[average_index]], y: [avgCost, avgCost]}` | CrosshairTool callback |
| `div_cyq.text` | HTML template with `cm_result` metrics | CrosshairTool callback |

Sources: [instock/core/kline/visualization.py:92-107](), [instock/core/kline/cyq.js:228-353]()

### Hybrid Processing Architecture

The CYQ system implements a dual-processing architecture optimizing both performance and interactivity:

```mermaid
sequenceDiagram
    participant Browser
    participant TornadoServer
    participant PythonCYQ
    participant JavaScriptCYQ
    
    Browser->>TornadoServer: GET /dataIndicators
    TornadoServer->>PythonCYQ: CYQCalculator(kdata, 150, 120, 210)
    PythonCYQ->>PythonCYQ: calc(index) initial calculation
    PythonCYQ->>TornadoServer: CYQData result
    TornadoServer->>Browser: HTML + Bokeh plots + cyq.js
    
    Note over Browser: User hovers on K-line chart
    Browser->>JavaScriptCYQ: CrosshairTool callback
    JavaScriptCYQ->>JavaScriptCYQ: CYQDraw(hover_index)
    JavaScriptCYQ->>JavaScriptCYQ: new CYQCalculator(kline_data).calc(index)
    JavaScriptCYQ->>Browser: Update cyq_varea.data + div_cyq.text
```

**CYQ Hybrid Processing Sequence**

| Processing Mode | Implementation | Use Case | Performance |
|----------------|---------------|----------|-------------|
| **Server-side** | `cyq.py` `CYQCalculator` | Initial page load | High accuracy, lower frequency |
| **Client-side** | `cyq.js` `CYQCalculator` | Interactive hover updates | Real-time responsiveness |

Sources: [instock/core/kline/visualization.py:102-106](), [instock/web/dataIndicatorsHandler.py:15-40](), [instock/core/kline/cyq.js:357-365]()

## Visual Representation

The chip distribution appears as a vertical histogram to the right of the main K-line chart:

- The X-axis represents volume concentration
- The Y-axis represents price levels (aligned with the main chart)
- Red area shows distribution below current price (shareholders in profit)
- Blue area shows distribution above current price (shareholders at loss)
- Horizontal line indicates the average cost (50% level)

Below the charts, a detailed metrics panel displays:
- Current profit ratio with a visual bar
- Average cost value
- 90% and 70% cost ranges
- Concentration metrics
- Trading day count used in the calculation

Sources: [instock/core/kline/visualization.py:92-107](), [instock/core/kline/cyq.js:229-352]()

## Usage and Configuration

The CYQ module can be configured with several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| accuracy_factor | 150 | The number of discrete price levels to use |
| range | 120 | The number of K-lines to include in visualization |
| cyq_days | 210 | The trading day count to use for calculation |

These parameters balance calculation accuracy against performance. The default values provide a good compromise for most stocks.

Sources: [instock/core/kline/cyq.py:14-22](), [instock/core/kline/visualization.py:43-44]()

## Practical Applications

Chip Distribution analysis offers several practical benefits for stock analysis:

1. **Support/Resistance Identification**: High concentrations of chips often act as support (below price) or resistance (above price)
2. **Market Psychology Assessment**: The profit ratio indicates potential selling pressure (high profit %) or buying interest (low profit %)
3. **Trap Detection**: When a large volume of chips is concentrated at a particular price level that failed to hold, it may indicate a large number of trapped traders who might sell on rebounds
4. **Cost Analysis**: Comparing a stock's average cost to its current price helps evaluate whether it's overvalued or undervalued compared to its recent trading history

Combined with traditional technical indicators (see [Technical Indicators](#3.1)) and pattern recognition (see [K-line Pattern Recognition](#3.2)), chip distribution provides valuable context for trading decisions.

Sources: [instock/web/templates/index.html:273-278]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/.gitignore](instock/.gitignore)
- [instock/core/strategy/backtrace_ma250.py](instock/core/strategy/backtrace_ma250.py)
- [instock/core/strategy/breakthrough_platform.py](instock/core/strategy/breakthrough_platform.py)
- [instock/core/strategy/high_tight_flag.py](instock/core/strategy/high_tight_flag.py)
- [instock/core/strategy/keep_increasing.py](instock/core/strategy/keep_increasing.py)
- [instock/core/strategy/low_atr.py](instock/core/strategy/low_atr.py)
- [instock/core/strategy/low_backtrace_increase.py](instock/core/strategy/low_backtrace_increase.py)
- [instock/core/strategy/parking_apron.py](instock/core/strategy/parking_apron.py)
- [instock/core/strategy/turtle_trade.py](instock/core/strategy/turtle_trade.py)
- [instock/trade/strategies/stratey1.py](instock/trade/strategies/stratey1.py)

</details>



## Overview

The Trading Strategies component of InStock provides a framework for implementing, testing, and executing various stock selection methodologies. This document details the available trading strategies, their implementation, and their role in the system's stock selection process. For information about backtesting these strategies, see [Backtesting](#4.2), and for details on automatic trading implementation, see [Automatic Trading](#4.3).

The InStock system includes multiple pre-built trading strategies that analyze stock patterns, indicators, and price movements to identify potential investment opportunities according to different methodologies.

Sources: [README.md:114-159]()

## Strategy Architecture

Trading strategies in InStock follow a consistent implementation pattern, allowing for easy addition of new strategies while maintaining compatibility with the stock selection, backtesting, and visualization components.

```mermaid
flowchart TD
    subgraph "Strategy Framework"
        StrategyInterface["Strategy Interface"]
        StrategyImplementation["Strategy Implementations"]
        StrategyExecution["Strategy Execution"]
        
        StrategyInterface --> StrategyImplementation
        StrategyImplementation --> StrategyExecution
    end
    
    subgraph "Data Layer"
        DB[(Database)]
        StockData["Stock Data"]
        IndicatorData["Technical Indicators"]
        PatternData["K-line Patterns"]
        
        StockData --> DB
        IndicatorData --> DB
        PatternData --> DB
    end
    
    subgraph "Selection & Analysis"
        StockSelection["Stock Selection"]
        Backtesting["Backtesting"]
        
        StockSelection --> Backtesting
    end
    
    DB --> StrategyInterface
    StrategyExecution --> StockSelection
    StrategyExecution --> DB
```

Each strategy follows a common interface pattern with a `check()` function that:
1. Accepts stock code, historical data, date parameters
2. Returns a boolean indicating whether the stock meets the strategy criteria

Sources: [instock/core/strategy/breakthrough_platform.py:13-49](), [instock/core/strategy/backtrace_ma250.py:12-87](), [instock/core/strategy/keep_increasing.py:11-38]()

## Available Trading Strategies

InStock comes with 10 built-in trading strategies that implement different technical analysis methodologies. Each strategy is registered in the system and can be individually selected for analysis.

| Strategy ID | Chinese Name | English Name | Focus Area |
|-------------|-------------|--------------|------------|
| enter | 放量上涨 | Volume-Based Increase | Volume and price analysis |
| keep_increasing | 均线多头 | MA Uptrend | Moving average trend analysis |
| parking_apron | 停机坪 | Parking Apron | Consolidation after rise pattern |
| backtrace_ma250 | 回踩年线 | MA250 Retracement | Yearly moving average support |
| breakthrough_platform | 突破平台 | Platform Breakthrough | Breakout from consolidation |
| low_backtrace_increase | 无大幅回撤 | No Significant Pullback | Steady growth pattern |
| turtle_trade | 海龟交易法则 | Turtle Trading Rules | Breakout based system |
| high_tight_flag | 高而窄的旗形 | High Tight Flag | Flag pattern identification |
| climax_limitdown | 放量跌停 | Volume Limit Down | Climax selling opportunities |
| low_atr | 低ATR成长 | Low ATR Growth | Low volatility growth |

Sources: [instock/core/tablestructure.py:368-391]()

### Strategy Implementations

Below are detailed descriptions of several key strategies:

#### Platform Breakthrough (突破平台)

This strategy identifies stocks that have broken through their 60-day moving average with increased volume, indicating potential upward momentum.

**Selection Criteria:**
1. Stock's closing price >= 60-day moving average > opening price within the last 60 days
2. The breakthrough day must show increased volume (using the volume increase criteria)
3. Before the breakthrough, the stock's closing price must have been within -5% to +20% of the 60-day moving average

```mermaid
sequenceDiagram
    participant "Price Data" as PriceData
    participant "breakthrough_platform.check()" as Strategy
    participant "Technical Indicators" as Indicators
    participant "Volume Analysis" as Volume
    
    PriceData->>Strategy: Stock price history
    Strategy->>Indicators: Calculate MA60
    Strategy->>Strategy: Find where close>=MA60>open
    Strategy->>Volume: Verify volume increase
    Strategy->>Strategy: Check prior price-MA60 relationship
    Strategy-->>PriceData: Return selection decision
```

Sources: [instock/core/strategy/breakthrough_platform.py:13-49]()

#### MA250 Retracement (回踩年线)

This strategy looks for stocks that have recently pulled back to their 250-day moving average (yearly line) after a strong uptrend, with decreased volume during the pullback indicating a potential buying opportunity.

**Selection Criteria:**
1. Divide analysis into two segments: before and after the highest closing price in the last 60 days
2. First segment must show breakthrough from below the 250-day moving average
3. Second segment must remain above the 250-day moving average
4. The time between the highest price and lowest price in the second segment must be 10-50 days
5. Volume at highest price must be at least twice the volume at the lowest price
6. The lowest price must be less than 80% of the highest price

Sources: [instock/core/strategy/backtrace_ma250.py:12-87]()

#### MA Uptrend (均线多头)

This strategy identifies stocks with consistently rising moving averages, indicating strong upward momentum.

**Selection Criteria:**
1. The 30-day moving average from 30 days ago < 20 days ago < 10 days ago < current day
2. The current 30-day moving average must be at least 20% higher than the 30-day moving average from 30 days ago

Sources: [instock/core/strategy/keep_increasing.py:11-38]()

## Strategy System Integration

The trading strategies are integrated into the InStock system workflow as shown below:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        StockFetch["Stock Fetch"]
        ETFFetch["ETF Fetch"]
    end
    
    subgraph "Data Processing"
        Database[(Database)]
        IndicatorCalc["Technical Indicator Calculation"]
        PatternRecog["K-line Pattern Recognition"]
    end
    
    subgraph "Strategy Application"
        StrategyModules["Strategy Modules"]
        StrategyExecute["strategy_data_daily_job.py"]
    end
    
    subgraph "Analysis & Presentation"
        StockSelection["Stock Selection"]
        Backtesting["Backtesting"]
        WebInterface["Web Interface"]
    end
    
    StockFetch --> Database
    ETFFetch --> Database
    Database --> IndicatorCalc
    Database --> PatternRecog
    
    IndicatorCalc --> StrategyModules
    PatternRecog --> StrategyModules
    Database --> StrategyModules
    
    StrategyModules --> StrategyExecute
    StrategyExecute --> Database
    
    Database --> StockSelection
    Database --> Backtesting
    StockSelection --> WebInterface
    Backtesting --> WebInterface
```

Sources: [instock/core/tablestructure.py:368-391]()

## Strategy Execution

The strategies are executed as part of the daily job system. Each strategy is applied to all stocks in the database, and the results are stored for further analysis, backtesting, and visualization.

### Execution Process

1. **Data Collection**: Historical price data is retrieved from the database
2. **Technical Indicators**: Required indicators are calculated (MA60, MA250, etc.)
3. **Strategy Application**: Each strategy's `check()` function is called
4. **Result Storage**: Results are stored in the database in strategy-specific tables
5. **Integration**: Results feed into the stock selection and backtesting systems

### Batch Processing

InStock supports batch processing of strategies across multiple time periods:

1. Current time: `python strategy_data_daily_job.py`
2. Specific date: `python strategy_data_daily_job.py 2022-03-01`
3. Multiple dates: `python strategy_data_daily_job.py 2022-01-01,2021-02-08,2022-03-12`
4. Date range: `python strategy_data_daily_job.py 2022-01-01 2022-03-01`

Sources: [README.md:187-206]()

## Data Model

Trading strategies results are stored in their respective tables in the database, following a consistent structure:

```mermaid
erDiagram
    CN_STOCK_SPOT ||--o{ CN_STOCK_STRATEGIES : "applies to"
    CN_STOCK_STRATEGIES ||--o{ CN_STOCK_BACKTEST_DATA : "feeds into"
    
    CN_STOCK_SPOT {
        date date
        code string
        name string
        open float
        close float
        high float
        low float
        volume float
    }
    
    CN_STOCK_STRATEGIES {
        date date
        code string
        name string
        strategy_result boolean
    }
    
    CN_STOCK_BACKTEST_DATA {
        date date
        code string
        name string
        rate_1 float
        rate_2 float
        rate_3 float
        rate_5 float
        rate_10 float
        rate_20 float
        rate_60 float
    }
```

Each strategy has its own table (e.g., `cn_stock_strategy_enter`, `cn_stock_strategy_turtle_trade`) created with the structure defined in `TABLE_CN_STOCK_STRATEGIES`. These tables include the foreign key columns plus the rate fields for backtesting.

Sources: [instock/core/tablestructure.py:368-391](), [instock/core/tablestructure.py:275-277]()

## Adding Custom Strategies

InStock's modular design allows for easy addition of new trading strategies. To add a custom strategy:

1. Create a new Python file in the `instock/core/strategy/` directory
2. Implement the `check()` function with the standard interface:
   ```python
   def check(code_name, data, date=None, threshold=60):
       # Strategy logic here
       return True/False
   ```
3. Add the strategy to the `TABLE_CN_STOCK_STRATEGIES` list in `tablestructure.py`

## Conclusion

The trading strategies in InStock provide a robust framework for implementing and testing various technical analysis approaches. The system's modular design allows for easy extension with custom strategies, while the integrated backtesting capabilities enable validation and refinement of these strategies.

For more information on how these strategies are validated through historical testing, refer to the [Backtesting](#4.2) documentation.

---

# Page: Strategy Implementation Framework

# Strategy Implementation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/.gitignore](instock/.gitignore)
- [instock/core/strategy/backtrace_ma250.py](instock/core/strategy/backtrace_ma250.py)
- [instock/core/strategy/breakthrough_platform.py](instock/core/strategy/breakthrough_platform.py)
- [instock/core/strategy/high_tight_flag.py](instock/core/strategy/high_tight_flag.py)
- [instock/core/strategy/keep_increasing.py](instock/core/strategy/keep_increasing.py)
- [instock/core/strategy/low_atr.py](instock/core/strategy/low_atr.py)
- [instock/core/strategy/low_backtrace_increase.py](instock/core/strategy/low_backtrace_increase.py)
- [instock/core/strategy/parking_apron.py](instock/core/strategy/parking_apron.py)
- [instock/core/strategy/turtle_trade.py](instock/core/strategy/turtle_trade.py)
- [instock/trade/strategies/stratey1.py](instock/trade/strategies/stratey1.py)

</details>



This document details the comprehensive strategy implementation framework in the InStock system, covering both market analysis strategies and automated trading strategies. It includes the core strategy interface patterns, individual algorithm implementations, and their integration with the data processing pipeline and execution systems. For information about backtesting these strategies, see [Backtesting and Performance Analysis](#4.2), and for information about automated trading integration, see [Automated Trading Integration](#4.3).

## Strategy Framework Overview

Trading strategies in InStock follow a consistent implementation pattern with a common interface, allowing for modular integration with the data processing pipeline. Each strategy is implemented as a Python module with a primary check function that evaluates whether a stock meets specific trading criteria.

```mermaid
flowchart TD
    subgraph "Strategy Implementation Pattern"
        A["Stock Data\n(DataFrame)"] --> B["Strategy Check Function"]
        C["Date Parameter\n(Optional)"] --> B
        D["Threshold Parameter\n(Default Value)"] --> B
        B --> E["Boolean Result\n(True/False)"]
    end
```

Sources: [instock/core/strategy/breakthrough_platform.py:13-17](). [instock/core/strategy/turtle_trade.py:11-14]().

### Common Strategy Interface

Most strategies implement a primary `check` function (or similarly named function) with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `code_name` | tuple/list | Stock code and name |
| `data` | DataFrame | Historical price data for the stock |
| `date` | datetime (optional) | Date for evaluation (defaults to most recent date) |
| `threshold` | int | Number of days to consider (strategy-specific) |

The function returns a boolean value indicating whether the stock meets the strategy criteria.

Sources: [instock/core/strategy/breakthrough_platform.py:17-49](). [instock/core/strategy/backtrace_ma250.py:17-87]().

## Strategy Integration with System Components

Trading strategies in InStock are integrated with other system components through the daily job system and serve as inputs for stock selection and backtesting.

```mermaid
flowchart LR
    A["Database\n(Historical Data)"] --> B["Strategy Application"]
    B --> C["CN_STOCK_STRATEGIES\n(Database Table)"]
    C --> D["Stock Selection Module"]
    C --> E["Backtesting Module"]
    D --> F["Web Interface\n(Stock Recommendations)"]
    E --> G["Performance Results"]
```

Sources: System architecture overview, Daily job system

## Available Trading Strategies

The InStock system implements multiple trading strategies, each designed to identify specific market patterns or technical signals. Here are the key strategies available:

### Platform Breakthrough Strategy

This strategy identifies stocks that have broken through their 60-day moving average with increased volume, indicating potential momentum.

**Criteria:**
1. A day where closing price ≥ 60-day MA > opening price
2. Volume increase on the breakthrough day
3. Prior period price maintained within -5% to 20% of the 60-day MA

```mermaid
sequenceDiagram
    participant Data as "Stock Data"
    participant Strategy as "Breakthrough Platform Strategy"
    
    Note over Data, Strategy: Find Breakthrough Day
    Data->>Strategy: Provide price & volume data for threshold period
    Strategy->>Strategy: Calculate 60-day MA
    Strategy->>Strategy: Find day where close ≥ MA > open
    Strategy->>Strategy: Check volume increase
    Note over Data, Strategy: Verify Prior Period
    Strategy->>Strategy: Check if prices stayed within -5% to 20% of MA
    Strategy->>Data: Return boolean result
```

Sources: [instock/core/strategy/breakthrough_platform.py:13-49]().

### Turtle Trading Strategy

A trend-following strategy based on the famous Turtle Trading system, identifying stocks at new highs.

**Criteria:**
- Current closing price is equal to or greater than the highest price in the last 60 days

Sources: [instock/core/strategy/turtle_trade.py:11-37]().

### MA250 Backtrace Strategy

Identifies stocks that have pulled back to their 250-day moving average after a significant uptrend.

**Criteria:**
1. First portion: Price breaks above 250-day MA from below
2. Second portion: Price stays above 250-day MA
3. Low point after high is 10-50 days from high
4. Volume at high > 2x volume at recent low
5. Price at recent low < 80% of high price

```mermaid
flowchart TD
    A["Calculate 250-day MA"] --> B["Identify Highest Price Point"]
    B --> C["Identify Lowest Price Point"]
    C --> D{"Check Price Movement Patterns"}
    D -->|"Yes"| E["First Portion: Below MA to Above MA"]
    D -->|"No"| F["Reject Stock"]
    E --> G{"Check Second Portion"}
    G -->|"Stays Above MA"| H["Check Time Frame (10-50 days)"]
    G -->|"Falls Below MA"| F
    H -->|"Valid"| I["Check Volume Contraction (>2x)"]
    H -->|"Invalid"| F
    I -->|"Valid"| J["Check Price Contraction (<80%)"]
    I -->|"Invalid"| F
    J -->|"Valid"| K["Strategy Criteria Met"]
    J -->|"Invalid"| F
```

Sources: [instock/core/strategy/backtrace_ma250.py:12-87]().

### Continuous Growth Strategy

Identifies stocks with consistent upward momentum using the 30-day moving average.

**Criteria:**
1. 30-day MA is steadily increasing over different time periods
2. Current 30-day MA is at least 20% higher than the MA 30 days ago

Sources: [instock/core/strategy/keep_increasing.py:11-38]().

### Low ATR Growth Strategy

Identifies stocks with steady growth but relatively low volatility.

**Criteria:**
1. Stock must have at least 250 days of trading history
2. Highest close in last 10 days must be at least 10% higher than lowest close
3. Average True Range (ATR) must be below 10

Sources: [instock/core/strategy/low_atr.py:9-63]().

### Parking Apron Strategy

Identifies consolidation patterns after a significant price increase.

**Criteria:**
1. Recent 15-day period includes a day with >9.5% increase on high volume
2. Next trading day must open higher and close higher with less than 3% range
3. Following 2-3 days must maintain similar controlled price action

Sources: [instock/core/strategy/parking_apron.py:11-59]().

### Low Backtrace Increase Strategy

Identifies stocks with strong growth but without major pullbacks.

**Criteria:**
1. Price increase over 60 days must be >60%
2. No single day with >7% decline
3. No two consecutive days with >10% cumulative decline

Sources: [instock/core/strategy/low_backtrace_increase.py:9-40]().

### High Tight Flag Strategy

Identifies stocks with sharp price increases followed by tight consolidation.

**Criteria:**
1. Minimum 60 days of trading history
2. Current closing price is at least 90% higher than the lowest price 10-24 days ago
3. Two consecutive days with >9.5% gains during that period
4. Must appear on top trading lists with institutional participation

Sources: [instock/core/strategy/high_tight_flag.py:9-48]().

## Strategy Implementation Patterns

All strategies in InStock share common implementation patterns that make them consistent and maintainable:

### Data Preprocessing Pattern

```mermaid
flowchart TD
    A["Input: Stock Data and Parameters"] --> B["Date Filtering"]
    B --> C["Length Validation"]
    C --> D["Technical Indicator Calculation"]
    D --> E["Window Selection (tail/head)"]
    E --> F["Strategy-Specific Logic"]
```

Sources: All strategy implementation files

### Common Implementation Features

1. **Date Filtering**: All strategies allow optional date parameters for backtesting
   ```python
   if date is None:
       end_date = code_name[0]
   else:
       end_date = date.strftime("%Y-%m-%d")
   if end_date is not None:
       mask = (data['date'] <= end_date)
       data = data.loc[mask]
   ```

2. **Threshold Validation**: Ensuring sufficient data points for reliable analysis
   ```python
   if len(data.index) < threshold:
       return False
   ```

3. **Technical Indicator Calculation**: Many strategies use TA-Lib for indicators
   ```python
   data.loc[:, 'ma60'] = tl.MA(data['close'].values, timeperiod=60)
   data['ma60'].values[np.isnan(data['ma60'].values)] = 0.0
   ```

4. **Boolean Result**: All strategies return a clear True/False outcome

## Strategy Selection and Combination

The modular design of strategies allows for:

1. Individual strategy application for focused trading approaches
2. Strategy combination for more robust trading signals
3. Flexible backtesting of single or multiple strategies

When multiple strategies are applied, a stock must satisfy all selected criteria to be considered a valid trading opportunity.

Sources: System architecture overview

## Conclusion

The strategy implementation in InStock follows a consistent and modular approach, making it easy to understand, maintain, and extend. Each strategy focuses on specific market patterns or technical signals, providing a comprehensive toolkit for quantitative investment decision-making.

For information on how these strategies perform in backtesting, see [Backtesting](#4.2).

---

# Page: Backtesting and Performance Analysis

# Backtesting and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/job/backtest_data_daily_job.py](instock/job/backtest_data_daily_job.py)
- [instock/job/basic_data_daily_job.py](instock/job/basic_data_daily_job.py)
- [instock/job/indicators_data_daily_job.py](instock/job/indicators_data_daily_job.py)
- [instock/job/klinepattern_data_daily_job.py](instock/job/klinepattern_data_daily_job.py)
- [instock/job/strategy_data_daily_job.py](instock/job/strategy_data_daily_job.py)

</details>



## Overview

The backtesting system in InStock provides quantitative performance analysis for trading strategies and technical indicators through the `backtest_data_daily_job.py` module. This module calculates future returns for stocks selected by various strategies, computing performance metrics over 1-100 day periods to validate strategy effectiveness. The system integrates with the `rate_stats` module for statistical calculations and processes results from `indicators_data_daily_job.py` and `strategy_data_daily_job.py`. For information about implementing trading strategies, see page 4.1.

Sources: [instock/job/backtest_data_daily_job.py:24-43](), [instock/core/backtest/rate_stats.py:17]()

## Backtesting Architecture

The backtesting system is integrated into InStock's daily job processing pipeline, serving as the final validation step after data acquisition, indicator calculation, and strategy application. It takes the stocks selected by various strategies or technical indicators and calculates their subsequent performance over multiple time periods (up to 100 days).

### Backtesting Data Flow

```mermaid
flowchart TD
    subgraph "Data_Sources"
        stock_hist_data["stock_hist_data()"]
        CN_STOCK_SPOT["CN_STOCK_SPOT"]
    end
    
    subgraph "Selection_Jobs"
        indicators_job["indicators_data_daily_job.py"]
        strategy_job["strategy_data_daily_job.py"]
        pattern_job["klinepattern_data_daily_job.py"]
    end
    
    subgraph "Selection_Tables"
        TABLE_CN_STOCK_INDICATORS_BUY["TABLE_CN_STOCK_INDICATORS_BUY"]
        TABLE_CN_STOCK_INDICATORS_SELL["TABLE_CN_STOCK_INDICATORS_SELL"]
        TABLE_CN_STOCK_STRATEGIES["TABLE_CN_STOCK_STRATEGIES[0-9]"]
    end
    
    subgraph "Backtest_Engine"
        backtest_job["backtest_data_daily_job.py"]
        prepare_func["prepare()"]
        process_func["process()"]
        run_check_func["run_check()"]
        rate_stats["rate_stats.get_rates()"]
    end
    
    subgraph "Results"
        BACKTEST_DATA["TABLE_CN_STOCK_BACKTEST_DATA"]
    end
    
    stock_hist_data --> indicators_job
    stock_hist_data --> strategy_job
    stock_hist_data --> pattern_job
    
    indicators_job --> TABLE_CN_STOCK_INDICATORS_BUY
    indicators_job --> TABLE_CN_STOCK_INDICATORS_SELL
    strategy_job --> TABLE_CN_STOCK_STRATEGIES
    
    TABLE_CN_STOCK_INDICATORS_BUY --> prepare_func
    TABLE_CN_STOCK_INDICATORS_SELL --> prepare_func
    TABLE_CN_STOCK_STRATEGIES --> prepare_func
    
    prepare_func --> process_func
    process_func --> run_check_func
    run_check_func --> rate_stats
    rate_stats --> BACKTEST_DATA
```

Sources: [instock/job/backtest_data_daily_job.py:25-43](), [instock/job/indicators_data_daily_job.py:88-119](), [instock/job/strategy_data_daily_job.py:23-54]()

### Backtesting Components

The backtesting system consists of several key components:

1. **Data Source**: Uses the `stock_hist_data` singleton to access historical price data
2. **Target Tables**: Processes various result tables from indicator calculations and strategy applications
3. **Calculation Engine**: Computes performance statistics through the `rate_stats` module
4. **Storage System**: Stores results in database tables with performance metrics

Sources: [instock/job/backtest_data_daily_job.py:16-18](). [instock/core/tablestructure.py:274-277]().

## Backtesting Process

The backtesting process involves calculating the future performance (returns) of stocks that were selected by various technical indicators or trading strategies on a specific date.

### Backtesting Execution Process

```mermaid
sequenceDiagram
    participant execute_daily_job as "execute_daily_job.py"
    participant backtest_main as "backtest_data_daily_job.main()"
    participant prepare as "prepare()"
    participant process as "process(table, data_all, date)"
    participant run_check as "run_check(stocks, data_all)"
    participant rate_stats as "rate_stats.get_rates()"
    participant database as "mdb.engine()"
    
    execute_daily_job->>backtest_main: "Execute backtest job"
    backtest_main->>prepare: "Initialize backtesting"
    
    prepare->>database: "stock_hist_data().get_data()"
    database-->>prepare: "Historical stock data"
    
    loop "For each table in [TABLE_CN_STOCK_INDICATORS_BUY/SELL, TABLE_CN_STOCK_STRATEGIES]"
        prepare->>process: "Process table with ThreadPoolExecutor"
        process->>database: "SELECT * WHERE column_tail is NULL"
        database-->>process: "Stocks needing backtesting"
        
        process->>run_check: "run_check(stocks, data_all, date, backtest_column)"
        
        loop "For each stock (max_workers=40)"
            run_check->>rate_stats: "get_rates(stock, stock_data, backtest_column)"
            rate_stats-->>run_check: "rate_1, rate_3, rate_5...rate_100"
        end
        
        run_check-->>process: "Compiled results"
        process->>database: "mdb.update_db_from_df(data_new, table_name)"
    end
```

Sources: [instock/job/backtest_data_daily_job.py:97-103](), [instock/job/backtest_data_daily_job.py:25-43](), [instock/job/backtest_data_daily_job.py:45-72](), [instock/job/backtest_data_daily_job.py:74-94]()

### Implementation Details

The backtesting system uses concurrent processing to efficiently handle multiple stocks:

1. It identifies stock entries that need backtesting (those without completed performance data)
2. For each stock, it retrieves historical data and calculates future returns
3. Results are then batch-updated in the database

The system handles both technical indicator signals (buy/sell) and various trading strategies defined in the codebase.

Sources: [instock/job/backtest_data_daily_job.py:45-72](). [instock/core/tablestructure.py:368-391]().

## Data Model

The backtesting system uses a specialized table structure to store performance results.

### Backtesting Data Model

#### Target Tables for Backtesting

The `backtest_data_daily_job.py` processes tables defined in `tbs.TABLE_CN_STOCK_INDICATORS_BUY`, `tbs.TABLE_CN_STOCK_INDICATORS_SELL`, and `tbs.TABLE_CN_STOCK_STRATEGIES`:

| Table Constant | Table Name | Source Module | Purpose |
|----------------|------------|---------------|---------|
| `TABLE_CN_STOCK_INDICATORS_BUY` | `cn_stock_indicators_buy` | `indicators_data_daily_job.guess_buy()` | Technical indicator buy signals |
| `TABLE_CN_STOCK_INDICATORS_SELL` | `cn_stock_indicators_sell` | `indicators_data_daily_job.guess_sell()` | Technical indicator sell signals |
| `TABLE_CN_STOCK_STRATEGIES[0]` | `cn_stock_strategy_enter` | `strategy_data_daily_job.prepare()` | Volume increase strategy |
| `TABLE_CN_STOCK_STRATEGIES[1]` | `cn_stock_strategy_keep_increasing` | `strategy_data_daily_job.prepare()` | MA uptrend strategy |
| `TABLE_CN_STOCK_STRATEGIES[2]` | `cn_stock_strategy_parking_apron` | `strategy_data_daily_job.prepare()` | Parking apron strategy |

#### Backtest Results Schema

Each processed table receives columns from `TABLE_CN_STOCK_BACKTEST_DATA`:

```
backtest_columns = list(tbs.TABLE_CN_STOCK_BACKTEST_DATA['columns'])
backtest_columns.insert(0, 'code')
backtest_columns.insert(0, 'date')
```

The `rate_N` columns store percentage returns N trading days after the signal:
- `rate_1`: 1-day forward return  
- `rate_3`: 3-day forward return
- `rate_5`: 5-day forward return
- ...up to `rate_100`: 100-day forward return

Sources: [instock/job/backtest_data_daily_job.py:26-31](), [instock/job/indicators_data_daily_job.py:88-119](), [instock/job/indicators_data_daily_job.py:123-153](), [instock/job/strategy_data_daily_job.py:23-54]()

### Backtesting Target Selection

#### Technical Indicator Criteria

The `indicators_data_daily_job.py` module generates buy/sell signals using specific technical criteria:

**Buy Signals (`guess_buy()`):**
```sql
SELECT * FROM cn_stock_indicators WHERE date = '{date}' and 
kdjk >= 80 and kdjd >= 70 and kdjj >= 100 and rsi_6 >= 80 and 
cci >= 100 and cr >= 300 and wr_6 >= -20 and vr >= 160
```

**Sell Signals (`guess_sell()`):**
```sql  
SELECT * FROM cn_stock_indicators WHERE date = '{date}' and 
kdjk < 20 and kdjd < 30 and kdjj < 10 and rsi_6 < 20 and 
cci < -100 and cr < 40 and wr_6 < -80 and vr < 40
```

#### Strategy Selection Process

```mermaid
graph TD
    subgraph "TABLE_CN_STOCK_STRATEGIES"
        S0["cn_stock_strategy_enter"]
        S1["cn_stock_strategy_keep_increasing"] 
        S2["cn_stock_strategy_parking_apron"]
        S3["cn_stock_strategy_backtrace_ma250"]
        S4["cn_stock_strategy_breakthrough_platform"]
        S5["cn_stock_strategy_low_backtrace_increase"]
        S6["cn_stock_strategy_turtle_trade"]
        S7["cn_stock_strategy_high_tight_flag"]
        S8["cn_stock_strategy_climax_limitdown"]
        S9["cn_stock_strategy_low_atr"]
    end
    
    subgraph "Indicator_Tables"
        BUY["TABLE_CN_STOCK_INDICATORS_BUY"]
        SELL["TABLE_CN_STOCK_INDICATORS_SELL"]
    end
    
    subgraph "backtest_process_function"
        process["process(table, data_all, date)"]
        column_tail_check["WHERE column_tail is NULL"]
    end
    
    S0 --> process
    S1 --> process
    S2 --> process
    S3 --> process
    S4 --> process
    S5 --> process
    S6 --> process
    S7 --> process
    S8 --> process
    S9 --> process
    BUY --> process
    SELL --> process
    
    process --> column_tail_check
    column_tail_check --> rate_stats_get_rates["rate_stats.get_rates()"]
```

Sources: [instock/job/indicators_data_daily_job.py:88-119](), [instock/job/indicators_data_daily_job.py:123-153](), [instock/job/backtest_data_daily_job.py:45-72]()

## Executing Backtests

InStock provides multiple methods for executing backtests, allowing for testing over various time periods.

### Execution Options

The system supports several execution modes:

1. **Current time**: `python execute_daily_job.py`
2. **Specific date**: `python execute_daily_job.py 2022-03-01`
3. **Multiple specific dates**: `python execute_daily_job.py 2022-01-01,2021-02-08,2022-03-12`
4. **Date range**: `python execute_daily_job.py 2022-01-01 2022-03-01`
5. **Backtest-specific execution**: `python backtest_data_daily_job.py`

When executed, the system automatically identifies trading days and performs the necessary calculations.

Sources: [README.md:192-206](). [instock/job/backtest_data_daily_job.py:97-103]().

### Performance Metrics

The backtesting results can be used to:

1. Evaluate the success rate of different strategies
2. Compare performance across different market conditions
3. Identify optimal holding periods for each strategy
4. Refine strategy parameters based on historical performance

The web interface displays backtesting results, allowing for visual analysis of strategy performance.

Sources: [README.md:167-171]().

## Performance Analysis Implementation

The performance analysis system uses concurrent processing and statistical calculation to evaluate trading effectiveness.

### Core Components Architecture

```mermaid
classDiagram
    class backtest_data_daily_job {
        +prepare() "Main orchestrator"
        +process(table, data_all, date, backtest_column) "Table processor" 
        +run_check(stocks, data_all, date, backtest_column, workers=40) "Concurrent executor"
        +main() "Entry point"
    }
    
    class rate_stats {
        +get_rates(stock, stock_data, backtest_column, rate_len) "Calculate returns"
    }
    
    class stock_hist_data {
        +get_data() "Historical price data singleton"
        -data "Dict[(date, code, name)] -> DataFrame"
    }
    
    class mdb_database {
        +engine() "Database connection"
        +executeSql(sql) "Execute SQL commands"
        +update_db_from_df(df, table_name, keys) "Batch updates"
    }
    
    class concurrent_futures {
        +ThreadPoolExecutor() "Parallel processing"
        +as_completed() "Future completion handling"
    }
    
    backtest_data_daily_job --> rate_stats : "calls get_rates()"
    backtest_data_daily_job --> stock_hist_data : "uses get_data()"
    backtest_data_daily_job --> mdb_database : "queries and updates"
    backtest_data_daily_job --> concurrent_futures : "parallel processing"
    
    rate_stats --> stock_hist_data : "accesses historical data"
```

### Concurrent Processing Strategy

The `run_check()` function implements parallel backtesting with configurable worker threads:

```python
with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
    future_to_data = {executor.submit(rate.get_rates, stock,
                                      data_all.get((date, stock[1], stock[2])), 
                                      backtest_column, len(backtest_column) - 1): stock 
                      for stock in stocks}
```

This approach enables simultaneous processing of multiple stock performance calculations, significantly reducing backtesting execution time.

Sources: [instock/job/backtest_data_daily_job.py:74-94](), [instock/job/backtest_data_daily_job.py:6-7](), [instock/core/singleton_stock.py:18]()

## Conclusion

The backtesting system in InStock provides a robust framework for validating trading strategies and technical indicators. By systematically calculating the performance of selected stocks over various time horizons, it helps traders make informed decisions about which strategies to adopt for real trading. The integration with the daily job processing pipeline ensures that backtesting results are continuously updated as new market data becomes available.

---

# Page: Automated Trading Integration

# Automated Trading Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/.gitignore](instock/.gitignore)
- [instock/trade/strategies/stratey1.py](instock/trade/strategies/stratey1.py)

</details>



## Purpose and Scope

This section documents the automated trading integration framework within the InStock system, which provides the infrastructure for executing quantitative trading strategies in live market environments. The system enables automated order placement, real-time strategy execution, and integration with trading platforms through a structured framework.

For information about strategy development and implementation patterns, see [Strategy Implementation Framework](#4.1). For historical performance validation before live deployment, see [Backtesting and Performance Analysis](#4.2).

## Trading Strategy Execution Framework

The automated trading system is built around a strategy template pattern that provides a consistent interface for strategy development and deployment. The core framework enables strategies to operate autonomously with minimal manual intervention.

### Strategy Template Architecture

```mermaid
graph TB
    subgraph "Strategy Lifecycle"
        StrategyTemplate["StrategyTemplate<br/>(Base Class)"]
        Strategy1["Strategy<br/>(stratey1.py)"]
        CustomStrategy["Custom Strategy<br/>(User Defined)"]
    end
    
    subgraph "Core Components"
        ClockEngine["clock_engine<br/>(Timing System)"]
        UserInterface["user<br/>(Trading Interface)"]
        LogHandler["log_handler<br/>(Logging System)"]
    end
    
    subgraph "Execution Flow"
        Init["init()<br/>(Strategy Setup)"]
        Strategy["strategy()<br/>(Trading Logic)"]
        Clock["clock()<br/>(Event Handler)"]
        Shutdown["shutdown()<br/>(Cleanup)"]
    end
    
    StrategyTemplate --> Strategy1
    StrategyTemplate --> CustomStrategy
    
    Strategy1 --> ClockEngine
    Strategy1 --> UserInterface
    Strategy1 --> LogHandler
    
    Init --> Strategy
    Strategy --> Clock
    Clock --> Shutdown
    
    ClockEngine --> Clock
    UserInterface --> Strategy
    LogHandler --> Init
```

**Sources:** [instock/trade/strategies/stratey1.py:1-68]()

### Strategy Implementation Structure

The trading framework follows a structured approach where each strategy inherits from `StrategyTemplate` and implements specific lifecycle methods:

| Method | Purpose | Execution Timing |
|--------|---------|------------------|
| `init()` | Strategy initialization and event registration | Once at startup |
| `strategy()` | Core trading logic implementation | On clock events |
| `clock()` | Event handler for timing-based execution | Scheduled intervals |
| `log_handler()` | Custom logging configuration | During initialization |
| `shutdown()` | Cleanup operations before termination | At process end |

**Sources:** [instock/trade/strategies/stratey1.py:17-68]()

## Clock Engine and Timing Management

The automated trading system incorporates sophisticated timing management to ensure strategies execute at precise market moments and intervals.

### Event Registration System

```mermaid
graph LR
    subgraph "Clock Registration"
        MomentReg["register_moment()<br/>(Specific Time)"]
        IntervalReg["register_interval()<br/>(Recurring Events)"]
    end
    
    subgraph "Event Types"
        TradingMoment["Trading Moment<br/>(14:54:30)"]
        MinuteInterval["Minute Interval<br/>(1.5 minutes)"]
        MarketEvents["Market Events<br/>(open, close)"]
    end
    
    subgraph "Execution Context"
        TradingHours["During Trading<br/>(trading=True)"]
        AllTime["Anytime<br/>(trading=False)"]
    end
    
    MomentReg --> TradingMoment
    IntervalReg --> MinuteInterval
    IntervalReg --> MarketEvents
    
    TradingMoment --> TradingHours
    MinuteInterval --> AllTime
    MarketEvents --> TradingHours
```

The clock engine supports two primary registration mechanisms:

- **Moment Registration**: Executes strategy logic at specific times during trading hours
- **Interval Registration**: Triggers strategy execution at regular intervals, optionally including non-trading hours

**Sources:** [instock/trade/strategies/stratey1.py:24-30]()

### Clock Event Processing

The `clock()` method processes various event types to determine appropriate strategy actions:

```python
# Event data structure includes:
# - clock_event: [0.5, 1, 3, 5, 15, 30, 60] (minute intervals) or ['open', 'close']
# - trading_state: boolean indicating if currently in trading hours
```

**Sources:** [instock/trade/strategies/stratey1.py:47-53]()

## Trading Interface and Order Management

The automated trading system provides a unified interface for executing buy and sell orders through the `user` component, which abstracts the underlying broker connectivity.

### Order Execution Pattern

```mermaid
sequenceDiagram
    participant Strategy as "Strategy Class"
    participant User as "user Interface"
    participant Broker as "External Broker"
    
    Strategy->>Strategy: strategy() execution
    Strategy->>Strategy: Generate buy_stock list
    Strategy->>Strategy: Generate sell_stock list
    
    loop Buy Orders
        Strategy->>User: buy(code, price, amount)
        User->>Broker: Execute Buy Order
    end
    
    loop Sell Orders
        Strategy->>User: sell(code, price, amount)
        User->>Broker: Execute Sell Order
    end
    
    Strategy->>User: Check balance
    User-->>Strategy: Return portfolio status
```

### Trading Operations

The trading interface supports fundamental operations through standardized method calls:

| Operation | Method | Parameters |
|-----------|--------|------------|
| Buy Order | `user.buy()` | stock_code, price, amount |
| Sell Order | `user.sell()` | stock_code, price, amount |
| Balance Check | `user.balance` | Portfolio status property |

**Sources:** [instock/trade/strategies/stratey1.py:33-45]()

## Logging and Monitoring Infrastructure

The automated trading system includes comprehensive logging capabilities for monitoring strategy performance, debugging issues, and maintaining audit trails.

### Custom Log Handler Configuration

```mermaid
graph TB
    subgraph "Logging Architecture"
        DefaultLogHandler["DefaultLogHandler<br/>(Infrastructure Component)"]
        LogConfig["log_handler()<br/>(Strategy Method)"]
        FileOutput["Log File<br/>(/log/strategy_name.log)"]
    end
    
    subgraph "Log Configuration"
        LogType["log_type='file'<br/>(File-based Logging)"]
        LogPath["filepath<br/>(Custom Path)"]
        StrategyName["self.name<br/>(Strategy Identifier)"]
    end
    
    LogConfig --> DefaultLogHandler
    DefaultLogHandler --> LogType
    DefaultLogHandler --> LogPath
    DefaultLogHandler --> FileOutput
    
    StrategyName --> LogConfig
    LogPath --> FileOutput
```

Each strategy can implement custom logging configuration through the `log_handler()` method, enabling:

- **File-based Logging**: Persistent log storage for analysis and debugging
- **Strategy-specific Logs**: Separate log files per strategy for organized monitoring
- **Configurable Paths**: Flexible log file location management

**Sources:** [instock/trade/strategies/stratey1.py:55-60]()

## Strategy Lifecycle Management

The automated trading framework manages the complete lifecycle of trading strategies from initialization through shutdown, ensuring proper resource management and data persistence.

### Lifecycle Flow Control

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> init(): Strategy Setup
    init() --> Active: Registration Complete
    
    Active --> strategy(): Clock Event Triggered
    strategy() --> Active: Trading Logic Executed
    
    Active --> clock(): Event Processing
    clock() --> Active: Event Handled
    
    Active --> Shutdown: Termination Signal
    Shutdown --> shutdown(): Cleanup Operations
    shutdown() --> [*]
    
    note right of init()
        - Register clock events
        - Configure timing
        - Setup logging
    end note
    
    note right of strategy()
        - Execute trading logic
        - Place orders
        - Monitor positions
    end note
    
    note right of shutdown()
        - Save strategy data
        - Close connections
        - Clean resources
    end note
```

### Shutdown and Data Persistence

The framework ensures proper cleanup through the `shutdown()` method, which enables strategies to:

- **Save Strategy State**: Persist important strategy data before termination
- **Resource Cleanup**: Release connections and resources properly
- **Audit Trail Completion**: Finalize logging and monitoring data

**Sources:** [instock/trade/strategies/stratey1.py:62-67]()

## Integration Points and External Dependencies

The automated trading system integrates with several external components and systems to provide complete trading functionality:

| Component | Purpose | Integration Method |
|-----------|---------|-------------------|
| **DefaultLogHandler** | Logging infrastructure | Direct import and instantiation |
| **StrategyTemplate** | Base strategy framework | Class inheritance |
| **Clock Engine** | Timing and scheduling | Injected dependency |
| **Trading Interface** | Order execution | User component abstraction |
| **External Brokers** | Market connectivity | Through trading interface |

**Sources:** [instock/trade/strategies/stratey1.py:7-8]()

---

# Page: Web Interface and Visualization

# Web Interface and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/12.jpg](img/12.jpg)
- [img/13.jpg](img/13.jpg)
- [instock/core/kline/visualization.py](instock/core/kline/visualization.py)
- [instock/web/dataIndicatorsHandler.py](instock/web/dataIndicatorsHandler.py)
- [instock/web/templates/stock_web.html](instock/web/templates/stock_web.html)

</details>



This document covers the comprehensive web-based interface system that provides interactive data visualization, analysis tools, and user interaction capabilities for the InStock quantitative investment platform. The web interface serves as the primary user-facing component, delivering real-time stock data, technical analysis charts, and portfolio management tools through a modern browser-based application.

For information about the underlying web application architecture and request handling, see [Web Application Architecture](#5.1). For details about interactive data tables and spreadsheet functionality, see [Interactive Data Tables and Spreadsheets](#5.2). For technical charting and visualization components, see [K-line Charts and Technical Visualization](#5.3).

## System Architecture Overview

The web interface operates as a multi-layered system built on Tornado web server, integrating sophisticated data visualization libraries and providing responsive user interactions.

```mermaid
graph TB
    subgraph "Client Browser"
        Browser["Web Browser"]
        ClientJS["Client-side JavaScript<br/>jQuery, Bootstrap, Bokeh"]
        SpreadJS["SpreadJS Components<br/>Interactive Tables"]
    end
    
    subgraph "Tornado Web Server"
        WebService["web_service.py<br/>Main Server Entry"]
        
        subgraph "Request Handlers"
            DataIndicators["dataIndicatorsHandler.py<br/>GetDataIndicatorsHandler<br/>SaveCollectHandler"]
            BaseHandler["base.py<br/>BaseHandler"]
        end
        
        subgraph "Templates & Assets"
            StockWebHTML["stock_web.html<br/>Main Data Interface"]
            StockIndicatorsHTML["stock_indicators.html<br/>Chart Interface"]
            StaticFiles["Static Assets<br/>CSS, JS, Images"]
        end
    end
    
    subgraph "Visualization Engine"
        VisualizationPy["visualization.py<br/>get_plot_kline()"]
        BokehCharts["Bokeh Components<br/>K-line, Volume, Indicators"]
        CustomJS["cyq.js<br/>Chip Distribution Logic"]
    end
    
    subgraph "Data Layer"
        StockFetch["stockfetch.py<br/>Data Retrieval"]
        Database[(MySQL Database<br/>Stock Data)]
    end
    
    Browser --> WebService
    WebService --> DataIndicators
    DataIndicators --> BaseHandler
    
    DataIndicators --> StockWebHTML
    DataIndicators --> StockIndicatorsHTML
    StockWebHTML --> SpreadJS
    StockIndicatorsHTML --> VisualizationPy
    
    VisualizationPy --> BokehCharts
    VisualizationPy --> CustomJS
    BokehCharts --> ClientJS
    
    DataIndicators --> StockFetch
    StockFetch --> Database
    
    StaticFiles --> Browser
```

Sources: [instock/web/dataIndicatorsHandler.py:1-66](), [instock/core/kline/visualization.py:1-275](), [instock/web/templates/stock_web.html:1-217]()

## Core Web Components

The web interface consists of three primary functional components that work together to deliver a comprehensive user experience.

### Request Handler Architecture

```mermaid
graph LR
    subgraph "Handler Inheritance"
        BaseHandler["webBase.BaseHandler<br/>Base Functionality"]
        GetDataIndicators["GetDataIndicatorsHandler<br/>Chart Data Requests"]
        SaveCollect["SaveCollectHandler<br/>Watchlist Management"]
    end
    
    subgraph "Request Processing"
        GetMethod["get() method<br/>@gen.coroutine"]
        ParamExtraction["Parameter Extraction<br/>code, date, name"]
        DataFetching["Data Fetching<br/>stf.fetch_stock_hist()"]
        ChartGeneration["Chart Generation<br/>vis.get_plot_kline()"]
    end
    
    subgraph "Response Generation"
        TemplateRender["Template Rendering<br/>stock_indicators.html"]
        JSONResponse["JSON Response<br/>Watchlist Updates"]
    end
    
    BaseHandler --> GetDataIndicators
    BaseHandler --> SaveCollect
    
    GetDataIndicators --> GetMethod
    GetMethod --> ParamExtraction
    ParamExtraction --> DataFetching
    DataFetching --> ChartGeneration
    ChartGeneration --> TemplateRender
    
    SaveCollect --> JSONResponse
```

Sources: [instock/web/dataIndicatorsHandler.py:16-41](), [instock/web/dataIndicatorsHandler.py:44-66]()

### Data Table Interface Components

The main data interface uses SpreadJS to provide Excel-like functionality for stock data manipulation and analysis.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `GC.Spread.Sheets.Workbook` | Main spreadsheet container | Sheet management, data binding |
| `TableSheet` | Data table implementation | Filtering, sorting, hyperlinks |
| `StatusBar` | User feedback and metrics | Record counts, current position |
| `DataManager` | Data source management | Remote API integration, schema definition |
| `HyperLink` | Interactive navigation | Stock detail page integration |

```mermaid
graph TD
    subgraph "SpreadJS Components"
        Workbook["GC.Spread.Sheets.Workbook<br/>Main Container"]
        TableSheet["TableSheet<br/>Data Display"]
        DataManager["DataManager<br/>API Integration"]
        StatusBar["StatusBar<br/>User Feedback"]
    end
    
    subgraph "Data Flow"
        APIEndpoint["/instock/api_data<br/>Data API"]
        RemoteRead["Remote Read Configuration<br/>URL Parameters"]
        SchemaConfig["Schema Configuration<br/>Date Field Mapping"]
    end
    
    subgraph "User Interactions"
        DatePicker["Date Picker<br/>Bootstrap Datepicker"]
        FilterControls["Filter Controls<br/>Row Filtering"]
        ExcelExport["Excel Export<br/>GC.Spread.Excel.IO"]
    end
    
    Workbook --> TableSheet
    TableSheet --> DataManager
    DataManager --> APIEndpoint
    APIEndpoint --> RemoteRead
    RemoteRead --> SchemaConfig
    
    StatusBar --> Workbook
    DatePicker --> DataManager
    FilterControls --> TableSheet
    ExcelExport --> Workbook
```

Sources: [instock/web/templates/stock_web.html:39-87](), [instock/web/templates/stock_web.html:143-183]()

## Visualization System Architecture

The visualization system centers around Bokeh-based charting with extensive customization for financial data display.

### Chart Generation Pipeline

```mermaid
graph TB
    subgraph "Data Preparation"
        InputData["Stock DataFrame<br/>OHLCV + Indicators"]
        DataProcessing["Data Processing<br/>get_indicators()<br/>get_pattern_recognitions()"]
        DataSource["ColumnDataSource<br/>Bokeh Data Binding"]
    end
    
    subgraph "Chart Components"
        KlineChart["p_kline Figure<br/>Candlestick + Moving Averages"]
        VolumeChart["p_volume Figure<br/>Volume Bars + Volume MA"]
        CYQChart["p_cyq Figure<br/>Chip Distribution"]
        IndicatorCharts["p_indicator Figures<br/>MACD, RSI, KDJ, etc."]
    end
    
    subgraph "Interactive Elements"
        PatternLabels["Pattern Labels<br/>LabelSet Components"]
        CheckboxControls["CheckboxGroup<br/>Pattern Visibility"]
        HoverTools["HoverTool<br/>Data Inspection"]
        CrosshairTool["CrosshairTool<br/>Price Tracking"]
    end
    
    subgraph "Custom Features"
        CYQCallback["CustomJS Callback<br/>cyq.js Integration"]
        AttentionButton["Attention Button<br/>Watchlist Management"]
        ExternalLinks["External Links<br/>Eastmoney Integration"]
    end
    
    InputData --> DataProcessing
    DataProcessing --> DataSource
    DataSource --> KlineChart
    DataSource --> VolumeChart
    DataSource --> CYQChart
    DataSource --> IndicatorCharts
    
    DataSource --> PatternLabels
    PatternLabels --> CheckboxControls
    KlineChart --> HoverTools
    KlineChart --> CrosshairTool
    
    CYQChart --> CYQCallback
    KlineChart --> AttentionButton
    KlineChart --> ExternalLinks
```

Sources: [instock/core/kline/visualization.py:29-275]()

### Technical Indicator Integration

The system supports a comprehensive range of technical indicators organized through a tabbed interface.

```mermaid
graph LR
    subgraph "Indicator Categories"
        MovingAverages["Moving Averages<br/>MA10, MA20, MA50, MA200"]
        Oscillators["Oscillators<br/>MACD, RSI, KDJ"]
        VolumeIndicators["Volume Indicators<br/>VOL_5, VOL_10"]
        CustomIndicators["Custom Indicators<br/>CYQ, Pattern Recognition"]
    end
    
    subgraph "Rendering Methods"
        LineCharts["Line Charts<br/>p_indicator.line()"]
        BarCharts["Bar Charts<br/>p_indicator.vbar()"]
        AreaCharts["Area Charts<br/>p_cyq.varea()"]
        LabelOverlays["Label Overlays<br/>LabelSet Components"]
    end
    
    subgraph "Configuration"
        IndicatorDic["indicators_dic<br/>Configuration Array"]
        ColorPalette["Spectral11<br/>Color Palette"]
        TabPanels["TabPanel<br/>Indicator Organization"]
    end
    
    MovingAverages --> LineCharts
    Oscillators --> LineCharts
    VolumeIndicators --> BarCharts
    CustomIndicators --> AreaCharts
    CustomIndicators --> LabelOverlays
    
    IndicatorDic --> TabPanels
    ColorPalette --> LineCharts
    TabPanels --> LineCharts
```

Sources: [instock/core/kline/visualization.py:189-216](), [instock/core/kline/visualization.py:66-77]()

## Integration Points and Data Flow

The web interface integrates with multiple system components to provide a cohesive user experience.

### Data Retrieval and Processing Flow

```mermaid
sequenceDiagram
    participant Browser
    participant DataIndicatorsHandler
    participant StockFetch
    participant IndicatorCalculator
    participant PatternRecognition
    participant VisualizationEngine
    participant Database
    
    Browser->>DataIndicatorsHandler: GET /instock/data/indicators?code=XXX&date=YYYY-MM-DD
    DataIndicatorsHandler->>StockFetch: fetch_stock_hist() or fetch_etf_hist()
    StockFetch->>Database: Query historical data
    Database-->>StockFetch: OHLCV data
    StockFetch-->>DataIndicatorsHandler: Stock DataFrame
    
    DataIndicatorsHandler->>VisualizationEngine: get_plot_kline(code, stock, date, name)
    VisualizationEngine->>IndicatorCalculator: get_indicators(stock, date, threshold=360)
    IndicatorCalculator-->>VisualizationEngine: Enhanced DataFrame with indicators
    
    VisualizationEngine->>PatternRecognition: get_pattern_recognitions(data, columns, threshold=120)
    PatternRecognition-->>VisualizationEngine: DataFrame with pattern signals
    
    VisualizationEngine-->>DataIndicatorsHandler: {"script": bokeh_script, "div": bokeh_div}
    DataIndicatorsHandler-->>Browser: Rendered stock_indicators.html with charts
```

Sources: [instock/web/dataIndicatorsHandler.py:17-41](), [instock/core/kline/visualization.py:29-45]()

### Watchlist Management Integration

```mermaid
graph LR
    subgraph "Client Actions"
        AttentionButton["Attention Button<br/>onclick='attention(code,this)'"]
        ClientJS["Client JavaScript<br/>AJAX Request"]
    end
    
    subgraph "Server Processing"
        SaveCollectHandler["SaveCollectHandler<br/>GET /instock/save_collect"]
        DatabaseQuery["Database Operations<br/>INSERT/DELETE CN_STOCK_ATTENTION"]
    end
    
    subgraph "Database Schema"
        AttentionTable["CN_STOCK_ATTENTION<br/>datetime, code"]
        ExistsCheck["EXISTS Query<br/>Check Current Status"]
    end
    
    AttentionButton --> ClientJS
    ClientJS --> SaveCollectHandler
    SaveCollectHandler --> ExistsCheck
    ExistsCheck --> AttentionTable
    SaveCollectHandler --> DatabaseQuery
    DatabaseQuery --> AttentionTable
```

Sources: [instock/web/dataIndicatorsHandler.py:44-66](), [instock/core/kline/visualization.py:217-237]()

The web interface system provides a sophisticated platform for financial data analysis, combining modern web technologies with specialized financial visualization components to deliver professional-grade tools for quantitative investment analysis.

---

# Page: Web Application Architecture

# Web Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/job/init_job.py](instock/job/init_job.py)
- [instock/lib/database.py](instock/lib/database.py)
- [instock/lib/run_template.py](instock/lib/run_template.py)
- [instock/lib/trade_time.py](instock/lib/trade_time.py)
- [instock/web/dataTableHandler.py](instock/web/dataTableHandler.py)
- [instock/web/static/img/favicon.ico](instock/web/static/img/favicon.ico)
- [instock/web/static/img/favicon16.ico](instock/web/static/img/favicon16.ico)
- [instock/web/static/js/jquery.mobile.custom.min.js](instock/web/static/js/jquery.mobile.custom.min.js)
- [instock/web/templates/common/left_menu.html](instock/web/templates/common/left_menu.html)
- [instock/web/templates/common/meta.html](instock/web/templates/common/meta.html)
- [instock/web/templates/layout/indicators-main.html](instock/web/templates/layout/indicators-main.html)
- [instock/web/templates/layout/main.html](instock/web/templates/layout/main.html)
- [instock/web/web_service.py](instock/web/web_service.py)

</details>



## Purpose and Scope

This document covers the web application architecture of the InStock system's user interface layer. It details the Tornado-based web server, request handling flow, template system, and client-side integration components that provide interactive data visualization and system control capabilities.

For information about the underlying data processing and analysis engines that feed this web interface, see [Financial Analysis Engine](#3). For deployment and operational procedures, see [Deployment and Operations](#6).

## Web Server Framework and Application Structure

The InStock web application is built using the Tornado web framework, providing a non-blocking, scalable web server that serves both HTML pages and JSON APIs for financial data visualization.

### Application Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
        JavaScript["Client-side JavaScript<br/>jQuery, Bootstrap, Bokeh"]
    end
    
    subgraph "Tornado Web Server"
        Application["Application<br/>tornado.web.Application"]
        
        subgraph "Request Handlers"
            HomeHandler["HomeHandler<br/>Main dashboard"]
            GetStockHtmlHandler["GetStockHtmlHandler<br/>Stock data pages"]
            GetStockDataHandler["GetStockDataHandler<br/>JSON API endpoints"]
            GetDataIndicatorsHandler["GetDataIndicatorsHandler<br/>Technical indicators"]
            SaveCollectHandler["SaveCollectHandler<br/>User attention lists"]
        end
        
        subgraph "Base Infrastructure"
            BaseHandler["BaseHandler<br/>Common functionality"]
            TornDB["torndb.Connection<br/>Database connectivity"]
        end
    end
    
    subgraph "Template System"
        JinjaTemplates["Jinja2 Templates<br/>HTML generation"]
        LayoutTemplates["Layout Templates<br/>main.html, indicators-main.html"]
        ComponentTemplates["Component Templates<br/>left_menu.html, meta.html"]
    end
    
    subgraph "Static Assets"
        CSS["CSS Files<br/>Bootstrap, Ace, Custom styles"]
        JSLibraries["JavaScript Libraries<br/>jQuery, SpreadJS, Bokeh"]
        Images["Images and Icons<br/>favicon.ico, UI assets"]
    end
    
    Browser --> Application
    Application --> HomeHandler
    Application --> GetStockHtmlHandler
    Application --> GetStockDataHandler
    Application --> GetDataIndicatorsHandler
    Application --> SaveCollectHandler
    
    HomeHandler --> BaseHandler
    GetStockHtmlHandler --> BaseHandler
    GetStockDataHandler --> BaseHandler
    
    BaseHandler --> TornDB
    GetStockHtmlHandler --> JinjaTemplates
    HomeHandler --> JinjaTemplates
    
    JinjaTemplates --> LayoutTemplates
    JinjaTemplates --> ComponentTemplates
    JinjaTemplates --> CSS
    JinjaTemplates --> JSLibraries
    JinjaTemplates --> Images
    
    JavaScript --> Browser
```

Sources: [instock/web/web_service.py:1-87](), [instock/web/dataTableHandler.py:1-72]()

### Core Application Configuration

The main web application is configured in the `Application` class which extends `tornado.web.Application`:

| Configuration Item | Value/Description |
|-------------------|-------------------|
| **Server Port** | 9988 |
| **Template Engine** | Jinja2 |
| **Database Connection** | TornDB with PyMySQL backend |
| **Static Files Path** | `/instock/web/static/` |
| **Template Path** | `/instock/web/templates/` |
| **XSRF Protection** | Disabled |
| **Debug Mode** | Enabled |

The application initializes a global database connection shared across all request handlers using the `torndb.Connection` with MySQL connection parameters from the database configuration.

Sources: [instock/web/web_service.py:35-60](), [instock/lib/database.py:42-46]()

## Request Routing and Handler Architecture

### URL Routing Configuration

```mermaid
graph LR
    subgraph "URL Routes"
        RootPath["/"]
        InstockPath["/instock/"]
        DataAPIPath["/instock/api_data"]
        DataPath["/instock/data"]
        IndicatorsPath["/instock/data/indicators"]
        AttentionPath["/instock/control/attention"]
    end
    
    subgraph "Handler Classes"
        HomeHandler["HomeHandler<br/>Dashboard rendering"]
        GetStockDataHandler["GetStockDataHandler<br/>JSON data API"]
        GetStockHtmlHandler["GetStockHtmlHandler<br/>HTML page rendering"]
        GetDataIndicatorsHandler["GetDataIndicatorsHandler<br/>Technical indicators"]
        SaveCollectHandler["SaveCollectHandler<br/>User preferences"]
    end
    
    RootPath --> HomeHandler
    InstockPath --> HomeHandler
    DataAPIPath --> GetStockDataHandler
    DataPath --> GetStockHtmlHandler
    IndicatorsPath --> GetDataIndicatorsHandler
    AttentionPath --> SaveCollectHandler
```

Sources: [instock/web/web_service.py:37-48]()

### Request Handler Base Class

All request handlers inherit from `webBase.BaseHandler`, which provides common functionality including database access, authentication, and utility methods. The base handler integrates with the application's database connection and provides consistent response formatting.

Sources: [instock/web/web_service.py:29](), [instock/web/dataTableHandler.py:12]()

## Template System and Page Rendering

### Template Hierarchy and Layout Structure

```mermaid
graph TB
    subgraph "Layout Templates"
        MainLayout["main.html<br/>Primary page layout"]
        IndicatorsLayout["indicators-main.html<br/>Technical analysis layout"]
    end
    
    subgraph "Component Templates"
        MetaComponent["meta.html<br/>HTML head metadata"]
        LeftMenuComponent["left_menu.html<br/>Navigation sidebar"]
        HeaderComponent["header.html<br/>Page header"]
        FooterComponent["footer.html<br/>Page footer"]
    end
    
    subgraph "Content Templates"
        IndexTemplate["index.html<br/>Dashboard page"]
        StockWebTemplate["stock_web.html<br/>Stock data tables"]
        IndicatorTemplates["Indicator visualization<br/>templates"]
    end
    
    subgraph "Static Dependencies"
        BootstrapCSS["Bootstrap CSS 3.4.1"]
        FontAwesome["Font Awesome 4.5.0"]
        jQuery["jQuery 3.7.1"]
        AceUI["Ace Admin Theme"]
        SpreadJS["SpreadJS Components"]
    end
    
    MainLayout --> MetaComponent
    MainLayout --> LeftMenuComponent
    MainLayout --> HeaderComponent
    MainLayout --> FooterComponent
    
    IndexTemplate --> MainLayout
    StockWebTemplate --> MainLayout
    IndicatorTemplates --> IndicatorsLayout
    
    MetaComponent --> BootstrapCSS
    MetaComponent --> FontAwesome
    MetaComponent --> jQuery
    LeftMenuComponent --> AceUI
    StockWebTemplate --> SpreadJS
```

Sources: [instock/web/templates/layout/main.html:1-26](), [instock/web/templates/layout/indicators-main.html:1-20](), [instock/web/templates/common/meta.html:1-20](), [instock/web/templates/common/left_menu.html:1-93]()

### Page Rendering Process

The `GetStockHtmlHandler` demonstrates the typical page rendering flow:

1. **Parameter Extraction**: Extract `table_name` parameter from request
2. **Data Context Preparation**: Load web module configuration using `singleton_stock_web_module_data`
3. **Trade Date Calculation**: Determine appropriate date using `trade_time.get_trade_date_last()`
4. **Template Rendering**: Render HTML using Jinja2 with context data
5. **Menu Integration**: Include left navigation menu based on current URI

Sources: [instock/web/dataTableHandler.py:32-43]()

## Data API and JSON Serialization

### JSON Data Endpoints

The `GetStockDataHandler` provides JSON APIs for client-side data consumption with custom serialization handling:

```mermaid
graph LR
    subgraph "API Request Flow"
        ClientRequest["Client AJAX Request<br/>table_name, date params"]
        ParameterExtraction["Parameter Extraction<br/>name, date arguments"]
        ModuleDataLookup["Module Data Lookup<br/>singleton_stock_web_module_data"]
        SQLGeneration["Dynamic SQL Generation<br/>SELECT with WHERE/ORDER BY"]
        DatabaseQuery["Database Query<br/>self.db.query()"]
        JSONSerialization["JSON Serialization<br/>MyEncoder class"]
        ClientResponse["JSON Response<br/>application/json"]
    end
    
    ClientRequest --> ParameterExtraction
    ParameterExtraction --> ModuleDataLookup
    ModuleDataLookup --> SQLGeneration
    SQLGeneration --> DatabaseQuery
    DatabaseQuery --> JSONSerialization
    JSONSerialization --> ClientResponse
```

Sources: [instock/web/dataTableHandler.py:46-71]()

### Custom JSON Encoding

The `MyEncoder` class extends `json.JSONEncoder` to handle special data types commonly found in financial data:

| Data Type | Encoding Strategy |
|-----------|------------------|
| **bytes** | Convert to "是" (Yes) or "否" (No) based on byte value |
| **datetime.date** | Convert to Excel OADate format for SpreadJS compatibility |
| **Default types** | Use standard JSON encoding |

Sources: [instock/web/dataTableHandler.py:18-28]()

## Database Integration Layer

### Database Connection Management

The web application uses a dual-layer database connectivity approach:

```mermaid
graph TB
    subgraph "Database Configuration"
        DatabaseConfig["Database Configuration<br/>database.py"]
        EnvironmentVars["Environment Variables<br/>Docker compatibility"]
        ConnectionParams["Connection Parameters<br/>MYSQL_CONN_TORNDB"]
    end
    
    subgraph "Connection Layers"
        TornDBConnection["TornDB Connection<br/>Web request handling"]
        PyMySQLConnection["PyMySQL Connection<br/>Direct database access"]
        SQLAlchemyEngine["SQLAlchemy Engine<br/>Data processing"]
    end
    
    subgraph "Usage Patterns"
        WebQueries["Web Handler Queries<br/>self.db.query()"]
        BatchOperations["Batch Data Operations<br/>pandas DataFrame insertion"]
        SchemaManagement["Schema Management<br/>Table creation/indexing"]
    end
    
    DatabaseConfig --> ConnectionParams
    EnvironmentVars --> ConnectionParams
    ConnectionParams --> TornDBConnection
    ConnectionParams --> PyMySQLConnection
    ConnectionParams --> SQLAlchemyEngine
    
    TornDBConnection --> WebQueries
    PyMySQLConnection --> BatchOperations
    SQLAlchemyEngine --> SchemaManagement
```

Sources: [instock/lib/database.py:14-46](), [instock/web/web_service.py:59]()

### Database Configuration Parameters

The database connection supports both development and Docker deployment environments through environment variable overrides:

| Parameter | Default Value | Environment Variable |
|-----------|---------------|---------------------|
| **Host** | localhost | `db_host` |
| **User** | root | `db_user` |  
| **Password** | root | `db_password` |
| **Database** | instockdb | `db_database` |
| **Port** | 3306 | `db_port` |
| **Charset** | utf8mb4 | - |

Sources: [instock/lib/database.py:14-36]()

## Static Asset Management

### Asset Organization Structure

The web application serves static assets through Tornado's built-in static file handler with the following organization:

```mermaid
graph TB
    subgraph "CSS Framework"
        Bootstrap["bootstrap.min-3.4.1.css<br/>UI framework"]
        FontAwesome["font-awesome.min-4.5.0.css<br/>Icon fonts"]
        AceTheme["ace.min.css<br/>Admin dashboard theme"]
        CustomCSS["Custom stylesheets<br/>Application-specific"]
    end
    
    subgraph "JavaScript Libraries"
        jQueryCore["jquery.min-3.7.1.js<br/>DOM manipulation"]
        BootstrapJS["bootstrap.min-3.4.1.js<br/>UI components"]
        jQueryMobile["jquery.mobile.custom.min.js<br/>Touch support"]
        AceFramework["ace.min.js, ace-elements.min.js<br/>Dashboard framework"]
    end
    
    subgraph "Visualization Libraries"
        BokehJS["Bokeh JavaScript<br/>Interactive charts"]
        SpreadJSLib["SpreadJS Components<br/>Data table interactions"]
    end
    
    subgraph "Media Assets"
        Favicon["favicon.ico, favicon16.ico<br/>Browser icons"]
        Images["UI images and graphics"]
    end
```

Sources: [instock/web/templates/common/meta.html:4-10](), [instock/web/templates/common/left_menu.html:2-6](), [instock/web/static/img/favicon.ico:1](), [instock/web/static/img/favicon16.ico:1]()

### Responsive Design and Mobile Support

The application includes mobile-responsive features through conditional loading and viewport configuration:

- **Touch Detection**: Conditional loading of jQuery Mobile for touch devices
- **Dynamic Viewport**: JavaScript-calculated viewport scaling based on screen width
- **Responsive Breakpoints**: Bootstrap-based responsive grid system

Sources: [instock/web/templates/common/meta.html:7-9](), [instock/web/templates/layout/indicators-main.html:7-12]()

## Integration with Analysis Components

The web application integrates with the broader InStock system through several key integration points:

### Data Module Integration

The web layer connects to analysis results through the `singleton_stock_web_module_data` system, which provides metadata about available data tables, display configurations, and real-time data flags.

### Trade Time Integration  

The `trade_time` module integration ensures that web pages display appropriate data based on market hours and trading calendar:

- **Real-time Data**: Displayed during market hours with current date
- **Historical Data**: Displayed after market close with previous trading day
- **Date Navigation**: Supports historical data browsing with trade date validation

Sources: [instock/web/dataTableHandler.py:10-11](), [instock/web/dataTableHandler.py:37-41](), [instock/lib/trade_time.py:129-141]()

---

# Page: Interactive Data Tables and Spreadsheets

# Stock Data Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/12.jpg](img/12.jpg)
- [img/13.jpg](img/13.jpg)
- [instock/job/basic_data_after_close_daily_job.py](instock/job/basic_data_after_close_daily_job.py)
- [instock/web/static/css/gc.spread.sheets.excel2013white.css](instock/web/static/css/gc.spread.sheets.excel2013white.css)
- [instock/web/static/js/gc.spread.excelio.min.js](instock/web/static/js/gc.spread.excelio.min.js)
- [instock/web/static/js/gc.spread.sheets.all.min.js](instock/web/static/js/gc.spread.sheets.all.min.js)
- [instock/web/static/js/gc.spread.sheets.resources.zh.min.js](instock/web/static/js/gc.spread.sheets.resources.zh.min.js)
- [instock/web/static/js/gc.spread.sheets.tablesheet.min.js](instock/web/static/js/gc.spread.sheets.tablesheet.min.js)
- [instock/web/templates/stock_web.html](instock/web/templates/stock_web.html)

</details>



The Stock Data Display component in InStock provides a powerful Excel-like interface for viewing, filtering, and analyzing stock data. This page explains how stock data is presented to users in the web interface, the technical components involved, and how to interact with the displayed data. For information about visualization of technical indicators, see [Technical Indicator Visualization](#5.3).

## Overview

Stock Data Display is a critical part of the InStock web interface that transforms raw stock data from the database into an interactive grid for users. It provides an intuitive spreadsheet-like experience that allows users to:

- View stock data for specific dates
- Apply filters to find stocks meeting specific criteria
- Sort data by any column
- Export data to Excel format
- Track data statistics (total records, filtered records, etc.)

```mermaid
graph TD
    subgraph "Stock Data Display System"
        UI["Web Interface\n(stock_web.html)"]
        Handler["Data Table Handler\n(dataTableHandler.py)"]
        SpreadJS["SpreadJS Grid\n(gc.spread.sheets)"]
        DB[("Database")]
        TradeTime["Trade Time Utility\n(trade_time.py)"]
    end

    User[("User")] --> |"1. Request table\n(name parameter)"| UI
    UI --> |"2. Initialize page"| SpreadJS
    SpreadJS --> |"3. Request data\n(name, date parameters)"| Handler
    Handler --> |"4. Query data"| DB
    DB --> |"5. Return result set"| Handler
    Handler --> |"6. JSON response"| SpreadJS
    TradeTime --> |"Provide trade date information"| Handler
    SpreadJS --> |"7. Display formatted data"| UI
    UI --> |"8. Present to user"| User
```

Sources: 
- [instock/web/templates/stock_web.html:1-216]()
- [instock/web/dataTableHandler.py:1-72]()
- [instock/lib/trade_time.py:1-181]()

## User Interface Components

The Stock Data Display UI consists of several key components:

1. **Table Header** - Shows the selected table name and date selector
2. **Control Buttons** - Reset filter and save to Excel options
3. **Data Grid** - Interactive SpreadJS spreadsheet displaying the stock data
4. **Status Bar** - Shows information about the displayed data (total records, filtered records, current row)

```mermaid
flowchart TD
    subgraph "Stock Data Display UI"
        direction TB
        Header["Table Header & Date Selector"]
        Buttons["Control Buttons\n(resetFilter, saveExcel)"]
        Grid["Data Grid\n(SpreadJS)"]
        StatusBar["Status Bar\n(Record Count Info)"]
    end

    Header --> Grid
    Buttons --> Grid
    Grid --> StatusBar
    
    subgraph "Grid Features"
        direction LR
        Sort["Sorting"]
        Filter["Filtering"]
        Pin["Column Pinning"]
        Navigate["Navigation"]
        Hyperlinks["Code Hyperlinks"]
    end

    Grid --- Sort
    Grid --- Filter
    Grid --- Pin
    Grid --- Navigate
    Grid --- Hyperlinks
```

Sources:
- [instock/web/templates/stock_web.html:13-31]()
- [instock/web/templates/stock_web.html:39-63]()

## Data Fetching and Display Process

### Backend Data Handling

The system uses two main handlers to serve stock data:

1. **GetStockHtmlHandler** - Renders the HTML template with configuration for the requested table
2. **GetStockDataHandler** - Provides the actual stock data in JSON format based on the requested table name and date

```mermaid
sequenceDiagram
    participant Browser
    participant GetStockHtmlHandler
    participant GetStockDataHandler
    participant Database
    participant TradeTime

    Browser->>GetStockHtmlHandler: GET /instock/data/stock?table_name=xxx
    GetStockHtmlHandler->>TradeTime: get_trade_date_last()
    TradeTime-->>GetStockHtmlHandler: return run_date, run_date_nph
    GetStockHtmlHandler-->>Browser: Render stock_web.html

    Browser->>GetStockDataHandler: GET /instock/api_data?name=xxx&date=yyyy-mm-dd
    GetStockDataHandler->>Database: Execute SQL query
    Database-->>GetStockDataHandler: Return result set
    GetStockDataHandler-->>Browser: Return JSON data
```

Sources:
- [instock/web/dataTableHandler.py:31-43]()
- [instock/web/dataTableHandler.py:47-71]()
- [instock/lib/trade_time.py:129-141]()

### Frontend Data Processing

The frontend uses the SpreadJS library to create an interactive spreadsheet. Key JavaScript functions handle:

1. **SpreadJS Initialization** - Setting up the grid with appropriate columns and options
2. **Data Binding** - Fetching and binding data from the backend API
3. **Event Handling** - Processing user interactions like filtering and exporting
4. **Status Bar Management** - Updating information about visible records

The display adapts to different data types, including dates, numbers, and strings, formatting them appropriately.

Sources:
- [instock/web/templates/stock_web.html:39-63]()
- [instock/web/templates/stock_web.html:142-204]()

## Key Features

### Data Visualization

Stock data is displayed in a tabular format with:

1. **Column Headers** - Show field names with sorting capability
2. **Fixed Columns** - Critical columns (date, code, name) are pinned for easier navigation
3. **Formatted Cells** - Proper formatting for different data types (dates, numbers, text)
4. **Hyperlinks** - Stock codes link to detailed information pages

### Interactive Features

Users can interact with the data through:

1. **Date Selection** - Calendar control to choose the trading date
2. **Filtering** - Column-based filtering to find specific data
3. **Sorting** - Click column headers to sort data
4. **Export to Excel** - Save the current view to Excel format

### Status Information

The status bar provides real-time information about:

1. **Total Record Count** - Number of records in the dataset
2. **Filtered Record Count** - Number of records after applying filters
3. **Current Position** - Currently selected row number

Sources:
- [instock/web/templates/stock_web.html:89-140]()
- [instock/web/templates/stock_web.html:185-204]()

## Data Model

The data displayed in the grid comes from various database tables, with specific column information provided by the `stock_web_module_data` singleton. Each table has its own configuration including:

| Configuration Property | Purpose |
|-----------------------|---------|
| `table_name` | Name of the database table to query |
| `column_names` | Field definitions and display formats |
| `order_by` | Default sorting criteria |
| `order_columns` | Additional columns to include |
| `is_realtime` | Whether the data is real-time (affects date selection) |

The exact table schema depends on which stock data table is being displayed (main stock data, indicators, patterns, etc.).

Sources:
- [instock/web/dataTableHandler.py:47-71]()

## Date Handling

The system intelligently handles trading dates:

1. **Trading Calendar** - Recognizes which dates are valid trading days
2. **Default Date Selection** - Automatically selects the latest completed trading day
3. **Date Picker** - Allows selection of any historical trading date

The `trade_time.py` utility provides functions for determining:
- Whether a date is a trading day
- The previous and next trading dates
- Whether the market is currently open or closed

Sources:
- [instock/lib/trade_time.py:11-43]()
- [instock/lib/trade_time.py:129-141]()
- [instock/web/templates/stock_web.html:73-86]()

## Technical Implementation

### SpreadJS Configuration

The Stock Data Display uses SpreadJS with the following key configurations:

1. **TableSheet Type** - Uses a data-bound table sheet for efficient data handling
2. **Data Manager** - Remote data source with API URL binding
3. **Data View** - Filtered view of the data with column configuration
4. **Cell Formatting** - Custom formatting for different data types

```mermaid
classDiagram
    class SpreadJS {
        Workbook
        TableSheet
        DataManager
        View
    }
    
    class TableSheet {
        setDataView()
        togglePinnedColumns()
        rowFilter()
    }
    
    class DataManager {
        addTable()
    }
    
    class Table {
        addView()
        remote: RemoteSource
        schema: ColumnSchema
    }
    
    class View {
        fetch()
        length()
        visibleLength()
    }
    
    class StatusBar {
        StatusItem
        recordCountItem
    }
    
    SpreadJS --> TableSheet
    SpreadJS --> DataManager
    DataManager --> Table
    Table --> View
    SpreadJS --> StatusBar
```

Sources:
- [instock/web/templates/stock_web.html:39-62]()
- [instock/web/templates/stock_web.html:142-183]()
- [instock/web/static/js/gc.spread.sheets.tablesheet.min.js:1-10]()

### JSON Data Encoding

The backend uses a custom JSON encoder (`MyEncoder`) to properly handle:

1. **Date Objects** - Converts Python dates to OLE Automation format for Excel compatibility
2. **Binary Values** - Converts binary boolean values to human-readable text ("是"/"否")
3. **Standard Types** - Passes other types to the default encoder

Sources:
- [instock/web/dataTableHandler.py:18-28]()

## Usage Examples

### Accessing Stock Data

To view stock data:

1. Navigate to the stock data page
2. Select a table from the navigation menu
3. Choose a date using the date picker
4. The data will load in the grid

### Filtering and Sorting

To filter data:
1. Click on column headers to sort by that column
2. Use filter buttons in column headers to apply filters
3. The status bar will update to show how many records match the filter

### Exporting to Excel

To export data:
1. Apply any desired filters to get the data view you want
2. Click the "保存Excel" (Save Excel) button
3. The data will be downloaded as an Excel file with the format `[table_name][date].xlsx`

Sources:
- [instock/web/templates/stock_web.html:185-204]()

## Integration with Other Components

The Stock Data Display component integrates with other parts of the InStock system:

1. **Data Acquisition Layer** - Displays data collected from various sources
2. **Data Processing Layer** - Shows processed indicators and patterns
3. **Analysis Layer** - Provides data for stock selection and backtesting
4. **Detail Views** - Links to technical indicator visualizations and detailed stock information

When a user clicks on a stock code in the display, they are directed to the Technical Indicator Visualization page for that stock.

Sources:
- [instock/web/templates/stock_web.html:49-58]()

## Performance Considerations

To maintain good performance with large datasets, the system:

1. Uses efficient SpreadJS data binding
2. Implements server-side sorting and filtering when possible
3. Includes status tracking for helping users navigate large datasets
4. Uses a zoom-responsive UI that adjusts to screen size

Sources:
- [instock/web/templates/stock_web.html:62-72]()

---

# Page: K-line Charts and Technical Visualization

# K-line Charts and Technical Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/core/kline/visualization.py](instock/core/kline/visualization.py)
- [instock/web/dataIndicatorsHandler.py](instock/web/dataIndicatorsHandler.py)
- [instock/web/templates/stock_indicators.html](instock/web/templates/stock_indicators.html)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

The K-line Charts and Technical Visualization system provides interactive web-based charting capabilities for stock and ETF price data. This system integrates K-line candlestick charts with technical indicators, pattern recognition overlays, and chip distribution analysis using the Bokeh plotting library. The visualization layer serves as the primary interface for displaying analytical results from the Financial Analysis Engine (see [3](#3)) through the web interface architecture (see [5.1](#5.1)).

For information about data table visualization and Excel export functionality, see [Interactive Data Tables and Spreadsheets](#5.2).

## System Architecture

The visualization system is built around Bokeh-based interactive charts that combine multiple data sources and analytical outputs into a unified interface.

### Core Visualization Flow

```mermaid
graph TD
    WebRequest["GetDataIndicatorsHandler"] --> FetchData["stockfetch.fetch_stock_hist()"]
    FetchData --> HistoricalData["Historical Stock Data"]
    HistoricalData --> GetIndicators["calculate_indicator.get_indicators()"]
    GetIndicators --> TechnicalData["Technical Indicator Data"]
    TechnicalData --> PatternRec["pattern_recognitions.get_pattern_recognitions()"]
    PatternRec --> EnrichedData["Data with Patterns"]
    EnrichedData --> PlotKline["visualization.get_plot_kline()"]
    PlotKline --> BokehComponents["Bokeh Script & Div Components"]
    BokehComponents --> Template["stock_indicators.html"]
    Template --> Browser["Interactive Chart in Browser"]
    
    subgraph "Chart Components"
        PlotKline --> KlineChart["K-line Candlestick Chart"]
        PlotKline --> VolumeChart["Volume Bar Chart"] 
        PlotKline --> IndicatorTabs["Technical Indicator Tabs"]
        PlotKline --> PatternOverlay["Pattern Label Overlays"]
        PlotKline --> CYQChart["Chip Distribution Chart"]
    end
```

Sources: [instock/web/dataIndicatorsHandler.py:15-41](), [instock/core/kline/visualization.py:29-275]()

### Data Integration Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        StockData["Historical Stock Data"]
        IndicatorModule["calculate_indicator module"]
        PatternModule["pattern_recognitions module"]
        CYQModule["CYQ JavaScript Module"]
    end
    
    subgraph "Visualization Engine"
        MainFunction["get_plot_kline()"]
        BokehFigures["Bokeh Figure Objects"]
        ComponentSystem["Interactive Components"]
    end
    
    subgraph "Output Components"
        KlineFigure["p_kline Figure"]
        VolumeFigure["p_volume Figure"] 
        IndicatorFigures["p_indicator Figures"]
        CYQFigure["p_cyq Figure"]
        ControlWidgets["CheckboxGroup & Buttons"]
    end
    
    StockData --> MainFunction
    IndicatorModule --> MainFunction
    PatternModule --> MainFunction
    CYQModule --> MainFunction
    
    MainFunction --> BokehFigures
    BokehFigures --> ComponentSystem
    
    ComponentSystem --> KlineFigure
    ComponentSystem --> VolumeFigure
    ComponentSystem --> IndicatorFigures
    ComponentSystem --> CYQFigure
    ComponentSystem --> ControlWidgets
```

Sources: [instock/core/kline/visualization.py:33-42](), [instock/core/kline/visualization.py:189-212]()

## Chart Component System

### Primary Chart Components

The visualization system creates multiple interconnected chart components that share data sources and coordinate interactions.

| Component | Purpose | Bokeh Object | Key Features |
|-----------|---------|--------------|--------------|
| K-line Chart | Candlestick price display | `p_kline` | OHLC bars, moving averages, pattern overlays |
| Volume Chart | Trading volume visualization | `p_volume` | Volume bars with moving averages |
| Technical Indicators | Multi-tab indicator display | `p_indicator` | Configurable indicator panels |
| Chip Distribution | Price-volume distribution | `p_cyq` | Real-time CYQ calculation |
| Control Panel | Interactive controls | `CheckboxGroup` | Pattern visibility toggles |

The main chart creation function `get_plot_kline()` orchestrates the creation of all components using shared data sources and coordinated ranges.

```mermaid
graph TD
    DataSource["ColumnDataSource(data)"] --> KlineChart["K-line Chart p_kline"]
    DataSource --> VolumeChart["Volume Chart p_volume"]
    DataSource --> IndicatorCharts["Indicator Charts p_indicator"]
    
    KlineChart --> SharedXRange["Shared X-Range Coordination"]
    VolumeChart --> SharedXRange
    IndicatorCharts --> SharedXRange
    
    SharedXRange --> Tools["Shared Tool Set"]
    Tools --> Interactions["Pan, Zoom, Hover, Crosshair"]
    
    PatternData["Pattern Recognition Data"] --> PatternLabels["LabelSet Objects"]
    PatternLabels --> KlineChart
    
    CYQData["Chip Distribution Data"] --> CYQChart["CYQ Chart p_cyq"]
    CYQChart --> KlineChart
```

Sources: [instock/core/kline/visualization.py:46-77](), [instock/core/kline/visualization.py:158-170]()

### Color and Style System

The visualization uses a factor-based color mapping system to distinguish bullish and bearish price movements:

```python
c_cmap = factor_cmap("is_red", ["red", "green"], ["1", "0"])
```

This color map is applied consistently across K-line bars, volume bars, and other price-related visualizations.

Sources: [instock/core/kline/visualization.py:52-53]()

## Technical Indicator Visualization

### Multi-Tab Indicator System

Technical indicators are organized into tabbed panels using configuration from `indicator_web_dic`. Each tab contains a dedicated Bokeh figure for displaying specific indicator groups.

```mermaid
graph TD
    IndicatorConfig["indicator_web_dic.indicators_dic"] --> TabLoop["For each indicator config"]
    TabLoop --> CreateFigure["Create p_indicator Figure"]
    CreateFigure --> ProcessIndicators["Process indicator list"]
    
    ProcessIndicators --> BarChart["Bar Chart Indicators<br/>(MACD, PPO)"]
    ProcessIndicators --> LineChart["Line Chart Indicators<br/>(RSI, KDJ, etc.)"]
    
    BarChart --> PositiveNegative["Split Positive/Negative Values"]
    PositiveNegative --> ColorBars["Red/Green Bar Colors"]
    
    LineChart --> MultiLine["Multiple Line Series"]
    MultiLine --> LegendSystem["Interactive Legends"]
    
    ColorBars --> TabPanel["TabPanel Object"]
    LegendSystem --> TabPanel
    TabPanel --> TabsWidget["Tabs Widget"]
```

Sources: [instock/core/kline/visualization.py:189-216]()

### Special Indicator Handling

Bar-type indicators like MACD and PPO receive special treatment with positive and negative value separation:

```python
if name == 'macdh' or name == 'ppoh':
    up = [True if val > 0 else False for val in source.data[name]]
    down = [True if val < 0 else False for val in source.data[name]]
    view_upper = CDSView(filter=BooleanFilter(up))
    view_lower = CDSView(filter=BooleanFilter(down))
```

This creates distinct visual representations for positive (red) and negative (green) indicator values.

Sources: [instock/core/kline/visualization.py:194-202]()

## Pattern Recognition Overlay

### Dynamic Pattern Label System

The system creates dynamic pattern overlays based on pattern recognition results. Labels are positioned above (bullish) or below (bearish) price bars.

```mermaid
graph TD
    PatternData["Pattern Recognition Data"] --> FilterPatterns["Filter Positive/Negative Patterns"]
    FilterPatterns --> BullishLabels["Bullish Pattern Labels<br/>(Above High Prices)"]
    FilterPatterns --> BearishLabels["Bearish Pattern Labels<br/>(Below Low Prices)"]
    
    BullishLabels --> RedLabels["Red Labels at 90° Angle"]
    BearishLabels --> GreenLabels["Green Labels at 270° Angle"]
    
    RedLabels --> LabelSet["LabelSet Objects"]
    GreenLabels --> LabelSet
    
    LabelSet --> CheckboxArgs["Checkbox Control Arguments"]
    CheckboxArgs --> VisibilityControl["JavaScript Visibility Toggle"]
    
    VisibilityControl --> CheckboxGroup["Pattern CheckboxGroup Widget"]
    CheckboxGroup --> UserInterface["Interactive Pattern Controls"]
```

Sources: [instock/core/kline/visualization.py:111-178]()

### Pattern Control Interface

Users can toggle pattern visibility through an interactive checkbox system with "Select All" and "Clear All" buttons:

| Control Element | Function | Implementation |
|----------------|----------|----------------|
| `CheckboxGroup` | Individual pattern toggle | Dynamic JavaScript generation |
| `select_all` Button | Enable all patterns | CustomJS with array population |
| `select_none` Button | Disable all patterns | CustomJS with array clearing |

Sources: [instock/core/kline/visualization.py:172-186]()

## Interactive Features

### Tool System

The visualization provides a comprehensive set of interactive tools shared across all chart components:

```python
tools = pan, box_select, box_zoom, wheel_zoom, zoom_in, zoom_out, undo, redo, reset, save = \
    PanTool(description="平移"), BoxSelectTool(description="方框选取"), BoxZoomTool(description="方框缩放"), \
        WheelZoomTool(description="滚轮缩放"), ZoomInTool(description="放大"), ZoomOutTool(description="缩小"), \
        UndoTool(description="撤销"), RedoTool(description="重做"), ResetTool(description="重置"), \
        SaveTool(description="保存", filename=f"InStock_{code}({date})")
```

### Hover Information System

Detailed hover tooltips provide comprehensive data points for price analysis:

```python
tooltips = [('日期', '@date'), ('开盘', '@open'),
            ('最高', '@high'), ('最低', '@low'),
            ('收盘', '@close'), ('涨跌', '@quote_change%'),
            ('金额', '@amount{¥0}'), ('换手', '@turnover%')]
```

### Crosshair Tool

A sophisticated crosshair system provides precise data reading capabilities with dashed width and dotted height lines.

Sources: [instock/core/kline/visualization.py:57-90]()

## Chip Distribution (CYQ) Analysis

### Real-time CYQ Calculation

The system integrates chip distribution analysis through a JavaScript-based calculation engine that responds to user interactions.

```mermaid
graph TD
    CYQData["Historical Stock Data<br/>(210 days)"] --> JSArray["JavaScript Array<br/>Conversion"]
    JSArray --> CYQCallback["CustomJS CYQ Callback"]
    CYQCallback --> HoverTrigger["Hover Event Trigger"]
    
    HoverTrigger --> CYQCalculation["Real-time CYQ Calculation<br/>(cyq.js)"]
    CYQCalculation --> DistributionCurve["Price Distribution Curve"]
    DistributionCurve --> VisualComponents["CYQ Visual Components"]
    
    VisualComponents --> AvgCostLine["Average Cost Line<br/>(cyq_avgcost_line)"]
    VisualComponents --> UpArea["Up Area Chart<br/>(cyq_up_varea)"]
    VisualComponents --> DownArea["Down Area Chart<br/>(cyq_down_varea)"]
    VisualComponents --> CostText["Cost Text Label<br/>(cyq_avgcost_text)"]
```

The CYQ system uses a dedicated figure (`p_cyq`) positioned alongside the main K-line chart with coordinated Y-axis ranges.

Sources: [instock/core/kline/visualization.py:91-107]()

## Web Integration

### Request Handler Integration

The web interface integrates chart visualization through the `GetDataIndicatorsHandler` class:

```mermaid
graph LR
    WebRequest["HTTP GET Request"] --> Handler["GetDataIndicatorsHandler.get()"]
    Handler --> ParseParams["Extract code, date, name parameters"]
    ParseParams --> FetchData["stockfetch.fetch_stock_hist()"]
    FetchData --> GenerateChart["visualization.get_plot_kline()"]
    GenerateChart --> BokehComponents["Bokeh script & div components"]
    BokehComponents --> Template["stock_indicators.html template"]
    Template --> Response["HTML Response with embedded charts"]
    
    subgraph "Additional Features"
        Handler --> AttentionHandler["SaveCollectHandler"]
        AttentionHandler --> DatabaseOps["Stock attention database operations"]
    end
```

### Template Integration

The HTML template (`stock_indicators.html`) provides the framework for rendering Bokeh components with additional JavaScript functionality for stock attention management:

```javascript
function attention(code,obj){
    $.ajax({
        type : "get",
        url : "/instock/control/attention",
        data : {code:code,otype:obj.value},
        // Toggle attention status
    });
}
```

### External Link Integration

The system provides integrated links to external financial data sources:

| Link Type | URL Pattern | Purpose |
|-----------|-------------|---------|
| Market Data | `https://quote.eastmoney.com/{code}.html` | Real-time quotes |
| Company Info | `https://emweb.eastmoney.com/PC_HSF10/...` | Financial reports |
| Pattern Analysis | `https://www.ljjyy.com/archives/2023/04/100718.html` | Pattern interpretation |

Sources: [instock/web/dataIndicatorsHandler.py:15-66](), [instock/web/templates/stock_indicators.html:1-31]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [instock/bin/run_job.bat](instock/bin/run_job.bat)
- [instock/bin/run_job.sh](instock/bin/run_job.sh)
- [instock/bin/run_web.bat](instock/bin/run_web.bat)
- [instock/bin/run_web.sh](instock/bin/run_web.sh)

</details>



This document provides comprehensive technical instructions for deploying and operating the InStock quantitative investment system in production environments. It covers Docker containerization, job execution and scheduling, database management, and operational procedures. For information about the system's web interface, see [Web Interface and Visualization](#5).

## System Deployment Architecture

The InStock system is designed for containerized deployment using Docker with multi-service architecture. The deployment consists of application containers, database services, and automated job scheduling integrated with Chinese stock market operating hours.

### Production Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        subgraph "InStock Container"
            supervisord["supervisord<br>/data/InStock/supervisor/supervisord.conf"]
            web_service["web_service.py<br>Port 9988"]
            cron_daemon["cron daemon"]
            
            supervisord --> web_service
            supervisord --> cron_daemon
        end
        
        subgraph "Database Container"
            mariadb["MariaDB/MySQL<br>instockdb"]
        end
        
        subgraph "Job Execution System"
            run_job_sh["/data/InStock/instock/bin/run_job.sh"]
            execute_daily_job["execute_daily_job.py"]
            batch_jobs["Daily Job Scripts<br>*_daily_job.py"]
            
            cron_daemon --> run_job_sh
            run_job_sh --> execute_daily_job
            execute_daily_job --> batch_jobs
        end
        
        subgraph "Volume Mounts"
            config_vol["/data/InStock/instock/config"]
            log_vol["/data/InStock/instock/log"]
            cache_vol["/data/InStock/instock/cache"]
        end
    end
    
    subgraph "External Systems"
        eastmoney_api["Eastmoney APIs"]
        sina_api["Sina Finance APIs"]
        users["Web Users<br>Port 9988"]
    end
    
    web_service --> mariadb
    batch_jobs --> mariadb
    batch_jobs --> eastmoney_api
    batch_jobs --> sina_api
    users --> web_service
```

Sources: [docker/Dockerfile](), [instock/bin/run_web.sh](), [instock/bin/run_job.sh]()

## Core Operational Components

The system consists of three main operational layers:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Process Manager** | `supervisord` | Manages web service and cron daemon lifecycle |
| **Web Interface** | `web_service.py` on port 9988 | Provides user interface and data visualization |
| **Job Scheduler** | `cron` + shell scripts | Executes data processing jobs aligned with market hours |
| **Data Processing** | `execute_daily_job.py` | Orchestrates daily data collection and analysis |
| **Database Layer** | MariaDB/MySQL | Persistent storage for all financial data |

Sources: [docker/Dockerfile:76](), [instock/bin/run_web.sh:3](), [instock/bin/run_job.sh:6]()

## Docker Containerization

Docker provides the primary deployment mechanism for InStock, encapsulating all dependencies and runtime requirements in a consistent container environment optimized for financial data processing.

### Container Image Architecture

The InStock Docker image (`mayanghua/instock`) is built from Python 3.11-slim-bullseye with comprehensive financial computing capabilities:

```mermaid
flowchart TD
    subgraph "Docker Image Layers"
        base_image["python:3.11-slim-bullseye"]
        system_deps["System Dependencies<br>gcc, make, libmysqlclient-dev<br>cron, curl, build-essential"]
        python_deps["Python Dependencies<br>pandas, numpy, TA-Lib<br>tornado, bokeh, SQLAlchemy<br>PyMySQL, easytrader"]
        app_layer["InStock Application<br>/data/InStock/*"]
        config_layer["Process Configuration<br>supervisord.conf<br>crontab settings"]
        
        base_image --> system_deps
        system_deps --> python_deps
        python_deps --> app_layer
        app_layer --> config_layer
    end
```

Sources: [docker/Dockerfile:3-55]()

### Pre-built Image Deployment

Deploy using the official Docker Hub image:

```bash
# Pull latest stable version
docker pull mayanghua/instock:latest

# Production deployment with persistent volumes
docker run -d --name instock-prod \
  -p 9988:9988 \
  -v /opt/instock/config:/data/InStock/instock/config \
  -v /opt/instock/logs:/data/InStock/instock/log \
  -v /opt/instock/cache:/data/InStock/instock/cache \
  --restart unless-stopped \
  mayanghua/instock:latest
```

### Custom Image Building

Build customized images using the provided build system:

```mermaid
flowchart LR
    source_prep["Source Preparation<br>rsync stock/ files<br>exclude .git, __pycache__"]
    cron_setup["Cron Configuration<br>copy cron/ scripts"]
    docker_build["Docker Build<br>Dockerfile processing"]
    image_tag["Image Tagging<br>YYYYMM + latest"]
    registry_push["Registry Push<br>mayanghua/instock"]
    
    source_prep --> cron_setup
    cron_setup --> docker_build
    docker_build --> image_tag
    image_tag --> registry_push
```

```bash
# Execute build pipeline
cd stock/docker
./build.sh
```

The build script creates images tagged with both monthly timestamps and `latest`.

Sources: [docker/build.sh:3-18](), [docker/Dockerfile]()

### Container Runtime Environment

The container environment is configured with:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Working Directory** | `/data` | Application root |
| **Python Path** | `/data/InStock` | Module resolution |
| **Exposed Port** | `9988` | Web service access |
| **Timezone** | `Asia/Shanghai` | Chinese market alignment |
| **Locale** | `zh_CN.UTF-8` | Chinese language support |
| **Entrypoint** | `supervisord -n -c /data/InStock/supervisor/supervisord.conf` | Process management |

Sources: [docker/Dockerfile:7-76]()

### Volume Mount Strategy

Configure persistent storage for operational data:

| Mount Point | Host Path | Purpose |
|-------------|-----------|---------|
| `/data/InStock/instock/config` | `/opt/instock/config` | Configuration files, proxy settings |
| `/data/InStock/instock/log` | `/opt/instock/logs` | Application and job execution logs |
| `/data/InStock/instock/cache` | `/opt/instock/cache` | Database cache and temporary files |

Sources: [docker/Dockerfile:57-59]()

## Job Execution and Scheduling

InStock implements a comprehensive job scheduling system using cron and shell scripts, designed specifically for Chinese stock market operating hours and data processing workflows.

### Market-Aligned Cron Schedule

The cron configuration is optimized for Shanghai Stock Exchange trading patterns:

```mermaid
gantt
    title "InStock Job Execution Schedule"
    dateFormat  HH:mm
    axisFormat  %H:%M
    
    section Trading Hours (Mon-Fri)
    Morning Session    :active, ms, 09:30, 11:30
    Lunch Break        :lb, 11:30, 13:00  
    Afternoon Session  :active, as, 13:00, 15:00
    After Hours        :ah, 15:00, 17:30
    Evening Processing :active, ep, 17:30, 18:00
    
    section Job Execution
    Hourly Jobs        :crit, hj1, 09:30, 30m
    Hourly Jobs        :crit, hj2, 10:00, 30m
    Hourly Jobs        :crit, hj3, 10:30, 30m
    Hourly Jobs        :crit, hj4, 11:00, 30m
    Hourly Jobs        :crit, hj5, 13:00, 30m
    Hourly Jobs        :crit, hj6, 13:30, 30m
    Hourly Jobs        :crit, hj7, 14:00, 30m
    Hourly Jobs        :crit, hj8, 14:30, 30m
    Hourly Jobs        :crit, hj9, 15:00, 30m
    Daily Jobs         :milestone, dj, 17:30, 0m
    
    section Weekly Jobs
    Monthly Processing :mp, 10:30, 30m
```

The cron configuration in `/var/spool/cron/crontabs/root`:

```
*/30 9,10,11,13,14,15 * * 1-5 /bin/run-parts /etc/cron.hourly
30 17 * * 1-5 /bin/run-parts /etc/cron.workdayly  
30 10 * * 3,6 /bin/run-parts /etc/cron.monthly
```

Sources: [docker/Dockerfile:68-73]()

### Job Execution Architecture

```mermaid
flowchart TD
    subgraph "Job Execution Flow"
        cron["cron daemon"]
        run_parts["/bin/run-parts"]
        
        subgraph "Job Directories"
            cron_hourly["/etc/cron.hourly"]
            cron_workdayly["/etc/cron.workdayly"] 
            cron_monthly["/etc/cron.monthly"]
        end
        
        subgraph "Shell Scripts"
            run_job_sh["/data/InStock/instock/bin/run_job.sh"]
            run_job_bat["/data/InStock/instock/bin/run_job.bat"]
        end
        
        subgraph "Python Orchestration"
            execute_daily_job["execute_daily_job.py"]
        end
        
        subgraph "Individual Job Scripts"
            init_job["init_job.py"]
            basic_data_daily["basic_data_daily_job.py"]
            selection_data["selection_data_daily_job.py"]
            indicators_data["indicators_data_daily_job.py"]
            strategy_data["strategy_data_daily_job.py"]
            backtest_data["backtest_data_daily_job.py"]
        end
        
        cron --> run_parts
        run_parts --> cron_hourly
        run_parts --> cron_workdayly
        run_parts --> cron_monthly
        
        cron_hourly --> run_job_sh
        cron_workdayly --> run_job_sh
        cron_monthly --> run_job_sh
        
        run_job_sh --> execute_daily_job
        execute_daily_job --> init_job
        execute_daily_job --> basic_data_daily
        execute_daily_job --> selection_data
        execute_daily_job --> indicators_data
        execute_daily_job --> strategy_data
        execute_daily_job --> backtest_data
    end
```

Sources: [instock/bin/run_job.sh:6](), [docker/Dockerfile:60-67]()

### Cross-Platform Job Scripts

The system provides both Linux and Windows job execution scripts:

| Platform | Script | Execution Command |
|----------|---------|-------------------|
| **Linux/Docker** | `run_job.sh` | `/usr/local/bin/python3 /data/InStock/instock/job/execute_daily_job.py` |
| **Windows** | `run_job.bat` | `python execute_daily_job.py` (with working directory change) |

Both scripts support identical execution modes and parameter formats.

Sources: [instock/bin/run_job.sh:6](), [instock/bin/run_job.bat:25]()

### Job Execution Modes

The `execute_daily_job.py` orchestrator supports flexible execution patterns:

| Mode | Command Example | Purpose |
|------|-----------------|---------|
| **Current Date** | `python execute_daily_job.py` | Process today's market data |
| **Specific Date** | `python execute_daily_job.py 2023-03-01` | Process historical date |
| **Multiple Dates** | `python execute_daily_job.py 2023-03-01,2023-03-02` | Batch process discrete dates |
| **Date Range** | `python execute_daily_job.py 2023-03-01 2023-03-21` | Process continuous date range |

### Individual Job Components

| Job Script | Function | Execution Context |
|------------|----------|-------------------|
| `init_job.py` | Database schema creation and initialization | Manual/one-time setup |
| `basic_data_daily_job.py` | Real-time stock data collection | During trading hours |
| `basic_data_other_daily_job.py` | Non-real-time supplementary data | Post-market processing |
| `selection_data_daily_job.py` | Comprehensive stock screening and selection | Daily after close |
| `indicators_data_daily_job.py` | Technical indicator calculation | Daily post-processing |
| `klinepattern_data_daily_job.py` | Candlestick pattern recognition | Daily analysis |
| `strategy_data_daily_job.py` | Trading strategy application | Daily strategy execution |
| `backtest_data_daily_job.py` | Strategy performance backtesting | 2 hours after market close |
| `basic_data_after_close_daily_job.py` | Final end-of-day data processing | Evening completion |

Sources: [instock/bin/run_job.sh:14-22](), [instock/bin/run_job.bat:12-20]()

## Database Management and Configuration

InStock requires MySQL/MariaDB for persistent data storage, with specific database initialization and connection management procedures.

### Database Architecture

```mermaid
flowchart TD
    subgraph "Database Infrastructure"
        subgraph "Connection Management"
            database_py["database.py<br>Database Operations"]
            tablestructure_py["tablestructure.py<br>Schema Definitions"]
            torndb["TornDB<br>Connection Pool"]
            pymysql["PyMySQL<br>Driver"]
        end
        
        subgraph "Database Instance"
            instockdb["MySQL Database<br>instockdb"]
            
            subgraph "Core Tables"
                cn_stock_spot["CN_STOCK_SPOT"]
                cn_stock_indicators["CN_STOCK_INDICATORS"] 
                cn_stock_strategies["CN_STOCK_STRATEGIES"]
                cn_stock_kline_pattern["CN_STOCK_KLINE_PATTERN"]
                cn_stock_backtest["CN_STOCK_BACKTEST_DATA"]
            end
        end
        
        subgraph "Initialization"
            init_job_py["init_job.py<br>Schema Creation"]
        end
        
        database_py --> torndb
        torndb --> pymysql
        pymysql --> instockdb
        
        tablestructure_py --> init_job_py
        init_job_py --> instockdb
        
        instockdb --> cn_stock_spot
        instockdb --> cn_stock_indicators
        instockdb --> cn_stock_strategies
        instockdb --> cn_stock_kline_pattern
        instockdb --> cn_stock_backtest
    end
```

### Database Initialization Process

Database setup requires executing the initialization job:

```bash
# Manual database initialization
docker exec -it instock-prod /usr/local/bin/python3 \
    /data/InStock/instock/job/init_job.py
```

This creates all required table structures as defined in `tablestructure.py`.

### Configuration Management

The system requires configuration files for database connectivity and external API access:

| Configuration File | Purpose | Location |
|-------------------|---------|----------|
| Database connection | MySQL/MariaDB connection parameters | `/data/InStock/instock/config/` |
| Proxy settings | External API proxy configuration | `/data/InStock/proxy.txt` |
| Trading client | Automated trading broker settings | `/data/InStock/trade_client.json` |

Sources: Referenced from high-level system diagrams

## Process Management with Supervisord

Supervisord orchestrates all long-running processes within the Docker container, providing automatic restart capabilities and unified process control.

### Supervisord Process Architecture

```mermaid
flowchart TD
    subgraph "Container Process Management"
        docker_entrypoint["Docker ENTRYPOINT"]
        supervisord_conf["supervisord.conf<br>/data/InStock/supervisor/"]
        supervisord_daemon["supervisord -n -c"]
        
        subgraph "Managed Processes"
            web_service_py["web_service.py<br>Port 9988<br>Tornado Server"]
            cron_service["cron service<br>Job Scheduling"]
        end
        
        subgraph "Process Monitoring"
            auto_restart["Automatic Restart"]
            log_management["Log Management"]
            health_check["Health Monitoring"]
        end
        
        docker_entrypoint --> supervisord_conf
        supervisord_conf --> supervisord_daemon
        supervisord_daemon --> web_service_py
        supervisord_daemon --> cron_service
        
        supervisord_daemon --> auto_restart
        supervisord_daemon --> log_management
        supervisord_daemon --> health_check
    end
```

### Web Service Management

The Tornado-based web service is launched through both direct execution and supervisord management:

```bash
# Direct web service execution (development)
/usr/local/bin/python3 /data/InStock/instock/web/web_service.py

# Production access
http://localhost:9988/
```

The web service provides the primary user interface for system interaction and data visualization.

Sources: [docker/Dockerfile:76](), [instock/bin/run_web.sh:3-6]()

## Data Volume Configuration

For persistent data storage and customization, it's recommended to mount the following volumes when running the Docker container:

1. Configuration directory: `/data/InStock/instock/config`
2. Log directory: `/data/InStock/instock/log`
3. Database data (if using internal database): `/data/InStock/instock/cache`

```bash
docker run -d --name instock \
  -p 9988:9988 \
  -v /path/to/config:/data/InStock/instock/config \
  -v /path/to/logs:/data/InStock/instock/log \
  -v /path/to/data:/data/InStock/instock/cache \
  mayanghua/instock:latest
```

## Deployment Workflow

The complete deployment workflow involves the following steps:

```mermaid
flowchart TD
    subgraph "InStock Deployment Workflow"
        A["Pull Docker Image<br>mayanghua/instock:latest"]
        B["Run Container with<br>Appropriate Volumes"]
        C["Access Web UI<br>http://localhost:9988"]
        D["Configure Database<br>Connection"]
        E["Initialize Database<br>Using init_job.py"]
        F["Wait for Scheduled Jobs<br>to Populate Data"]
        G["System Ready for Use"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
```

Sources: [docker/Dockerfile](), [instock/bin/run_job.sh](), [instock/bin/run_web.sh]()

## Troubleshooting

### Common Issues

1. **Container fails to start**
   - Check if the required ports are available
   - Verify volume mount permissions
   - Review container logs: `docker logs instock`

2. **Jobs not running**
   - Check if cron service is running within container
   - Verify system time and timezone settings
   - Check job logs in `/data/InStock/instock/log`

3. **Web interface not accessible**
   - Verify the container is running
   - Check if port 9988 is exposed and mapped correctly
   - Review web service logs in `/data/InStock/instock/log`

For more details about the web interface and user interactions, see [Web Interface](#5).

---

# Page: Docker Containerization

# Docker Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [instock/config/.gitignore](instock/config/.gitignore)
- [instock/config/proxy.txt](instock/config/proxy.txt)
- [instock/core/.gitignore](instock/core/.gitignore)

</details>



This document covers the complete Docker containerization setup for the InStock quantitative investment system. The containerization provides a production-ready deployment environment with automated dependency management, service orchestration, and persistent data storage. For information about job execution and scheduling within containers, see [Job Execution and Scheduling](#6.2). For database configuration details, see [Database Management and Configuration](#6.3).

## Container Architecture Overview

The InStock system uses a multi-container architecture with Docker Compose to orchestrate two primary services: the main InStock application container and a MariaDB database container.

### Container Architecture Diagram
```mermaid
graph TB
    subgraph "Docker Host Environment"
        subgraph "instock_network (Bridge Network)"
            subgraph "InStock Container"
                WebServer["Tornado Web Server<br/>:9988"]
                CronJobs["Cron Jobs<br/>(Trading Hours)"]
                Supervisor["Supervisord<br/>(Process Manager)"]
                AppCode["InStock Application<br/>/data/InStock"]
            end
            
            subgraph "MariaDB Container"
                Database["MariaDB Database<br/>instockdb"]
                DataVolume["/var/lib/instockdb"]
            end
        end
        
        subgraph "Host Volumes"
            ProxyConfig["/data/instockproxy.txt"]
            DBStorage["/data/mariadb/data"]
        end
    end
    
    subgraph "External Access"
        WebUI["Web Interface<br/>Port 9988"]
        ExternalAPIs["Financial Data APIs<br/>(Eastmoney, Sina)"]
    end
    
    Supervisor --> WebServer
    Supervisor --> CronJobs
    WebServer --> Database
    CronJobs --> Database
    CronJobs --> ExternalAPIs
    
    DataVolume -.-> DBStorage
    AppCode -.-> ProxyConfig
    
    WebUI --> WebServer
```

Sources: [docker/docker-compose.yml:1-32](), [docker/Dockerfile:76]()

### Service Communication
The containers communicate through a dedicated Docker bridge network (`instock_network`), with the InStock container connecting to the database using the container hostname `InStockDbService`.

| Service | Container Name | Network Role | Exposed Ports |
|---------|---------------|--------------|---------------|
| instock | InStock | Application Server | 9988 (HTTP) |
| instockdbservice | InStockDbService | Database Server | Internal only |

Sources: [docker/docker-compose.yml:14-26]()

## Dockerfile Configuration

The main application container is built using a comprehensive Dockerfile that sets up the complete Python environment with all required dependencies.

### Base Image and Environment Setup
```mermaid
graph LR
    BaseImage["python:3.11-slim-bullseye"] --> LocaleSetup["Locale & Timezone<br/>Asia/Shanghai"]
    LocaleSetup --> MirrorConfig["Package Mirrors<br/>Aliyun Mirrors"]
    MirrorConfig --> DepsInstall["System Dependencies<br/>gcc, mysql-dev, etc."]
```

Sources: [docker/Dockerfile:3](), [docker/Dockerfile:7-9](), [docker/Dockerfile:20-27]()

The Dockerfile configures Chinese localization and uses Aliyun mirrors for faster package downloads in Chinese environments:

- **Base Image**: `python:3.11-slim-bullseye` for lightweight Python 3.11 environment
- **Locale**: UTF-8 Chinese locale configuration
- **Timezone**: Asia/Shanghai timezone setting
- **Package Mirrors**: Aliyun mirrors for both APT and pip packages

Sources: [docker/Dockerfile:20-25]()

### Python Dependencies Installation

The container installs a comprehensive set of Python packages required for financial data processing:

| Category | Packages | Purpose |
|----------|----------|---------|
| Database | `mysqlclient`, `PyMySQL`, `SQLAlchemy` | Database connectivity |
| Web Framework | `tornado`, `bokeh` | Web server and visualization |
| Data Processing | `pandas`, `numpy`, `TA-Lib` | Financial data analysis |
| Utilities | `requests`, `beautifulsoup4`, `tqdm` | Data crawling and utilities |
| Trading | `easytrader` | Trading system integration |

The most complex installation is TA-Lib, which requires compilation from source:

Sources: [docker/Dockerfile:28-55]()

### Application Deployment and Scheduling

The container includes comprehensive job scheduling using cron:

```mermaid
graph TB
    CopyApp["Copy Application<br/>/data/InStock"] --> CopyCron["Copy Cron Jobs<br/>/etc/cron.*"]
    CopyCron --> SetPermissions["Set Execute Permissions<br/>chmod 755"]
    SetPermissions --> CronConfig["Configure Crontab<br/>Trading Hours Schedule"]
    CronConfig --> Supervisor["Start Supervisord<br/>Process Manager"]
    
    subgraph "Cron Schedule"
        Hourly["Hourly Jobs<br/>9-15:00 Weekdays<br/>Every 30 min"]
        Daily["Daily Jobs<br/>17:30 Weekdays"]
        Monthly["Monthly Jobs<br/>Wed/Sat 10:30"]
    end
    
    CronConfig --> Hourly
    CronConfig --> Daily  
    CronConfig --> Monthly
```

Sources: [docker/Dockerfile:59-74](), [docker/Dockerfile:66-74]()

The cron schedule is specifically designed for Chinese stock market hours:
- **Hourly jobs**: Every 30 minutes during trading hours (9-11 AM, 1-3 PM)
- **Daily jobs**: 5:30 PM on weekdays for post-market analysis
- **Monthly jobs**: Wednesday and Saturday mornings for maintenance

Sources: [docker/Dockerfile:71-73]()

## Multi-Service Deployment

### Docker Compose Configuration

The `docker-compose.yml` file orchestrates the complete system deployment with proper service dependencies and network isolation.

```yaml
# Service Configuration Overview
services:
  instockdbservice: # MariaDB Database
    - Image: library/mariadb:latest
    - Root Password: root
    - Volume: /data/mariadb/data -> /var/lib/instockdb
    
  instock: # Main Application  
    - Image: mayanghua/instock:latest
    - Port: 9988 -> 9988
    - Environment: db_host=InStockDbService
    - Volume: /data/instockproxy.txt -> /data/InStock/instock/config/proxy.txt
    - Depends: instockdbservice
```

Sources: [docker/docker-compose.yml:3-26]()

### Volume Management

The system uses strategic volume mounts for persistence and configuration:

| Volume Mount | Purpose | Container Path | Host Path |
|--------------|---------|----------------|-----------|
| Database Data | MariaDB persistence | `/var/lib/instockdb` | `/data/mariadb/data` |
| Proxy Config | Network proxy settings | `/data/InStock/instock/config/proxy.txt` | `/data/instockproxy.txt` |

Sources: [docker/docker-compose.yml:10](), [docker/docker-compose.yml:22]()

### Network Architecture
```mermaid
graph TB
    subgraph "Host Network"
        HostPort9988["Host :9988"]
    end
    
    subgraph "Docker Bridge Network (instock_network)"
        InStockContainer["InStock Container<br/>:9988"]
        MariaDBContainer["MariaDB Container<br/>:3306"]
    end
    
    subgraph "External"
        WebUsers["Web Users"]
        FinancialAPIs["Financial APIs"]
    end
    
    WebUsers --> HostPort9988
    HostPort9988 --> InStockContainer
    InStockContainer --> MariaDBContainer
    InStockContainer --> FinancialAPIs
```

Sources: [docker/docker-compose.yml:28-31](), [docker/docker-compose.yml:17-18]()

## Build and Deployment Process

### Image Build Pipeline

The build process is automated through the `build.sh` script, which handles file synchronization, image building, and registry publishing.

```mermaid
graph LR
    CleanUp["Clean Previous Build<br/>rm -rf stock"] --> SyncFiles["Sync Source Files<br/>rsync with exclusions"]
    SyncFiles --> CopyCron["Copy Cron Jobs<br/>cp -r cron"]
    CopyCron --> BuildImage["Docker Build<br/>Multiple Tags"]
    BuildImage --> PushRegistry["Push to Registry<br/>Docker Hub"]
    
    subgraph "File Exclusions"
        GitFiles[".git, .idea"]
        TempFiles["__pycache__, logs"]
        DevFiles["*.md, *.bat"]
        DataFiles["cache, test"]
    end
    
    SyncFiles -.-> GitFiles
```

Sources: [docker/build.sh:3-6](), [docker/build.sh:12-18]()

The build script uses `rsync` with comprehensive exclusions to create a clean deployment package:

```bash
# Key exclusions from source synchronization
--exclude .git --exclude .idea --exclude *.md --exclude *.bat 
--exclude __pycache__ --exclude .gitignore --exclude stock/cron 
--exclude stock/img --exclude stock/docker --exclude instock/cache 
--exclude instock/log --exclude instock/test
```

Sources: [docker/build.sh:4]()

### Image Tagging Strategy

The build process creates multiple tags for flexible deployment:

| Tag Type | Format | Purpose |
|----------|--------|---------|
| Date-based | `YYYYMM` | Monthly releases |
| Latest | `latest` | Current stable version |

Sources: [docker/build.sh:9-10]()

### Registry Publishing

Images are published to Docker Hub under the `mayanghua/instock` repository:

Sources: [docker/build.sh:8](), [docker/build.sh:17-18]()

## Configuration Management

### Environment Variables

The containerized application uses environment variables for dynamic configuration:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PYTHONPATH` | `/data/InStock` | Python module path |
| `LANG` | `zh_CN.UTF-8` | Locale setting |
| `db_host` | `InStockDbService` | Database hostname |

Sources: [docker/Dockerfile:10](), [docker/Dockerfile:7](), [docker/docker-compose.yml:20]()

### Proxy Configuration

The system supports HTTP proxy configuration through an external file mount, allowing for flexible network setup in different deployment environments:

Sources: [docker/docker-compose.yml:22](), [instock/config/proxy.txt:1]()

### Process Management

The container uses Supervisord as the primary process manager, configured to run both the web service and cron daemon simultaneously:

```mermaid
graph TB
    Supervisord["supervisord -n -c<br/>/data/InStock/supervisor/supervisord.conf"] --> WebService["Tornado Web Server<br/>Port 9988"]
    Supervisord --> CronDaemon["Cron Daemon<br/>Job Scheduling"]
    
    CronDaemon --> HourlyJobs["Market Hours Jobs<br/>30min intervals"]
    CronDaemon --> DailyJobs["Post-Market Jobs<br/>17:30 daily"]
    CronDaemon --> MonthlyJobs["Maintenance Jobs<br/>Weekly"]
```

Sources: [docker/Dockerfile:76]()

This configuration ensures that both the web interface and automated data processing jobs run continuously within the container, providing a complete quantitative analysis system in a single deployable unit.

---

# Page: Job Execution and Scheduling

# Job Execution and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/bin/run_job.bat](instock/bin/run_job.bat)
- [instock/bin/run_job.sh](instock/bin/run_job.sh)
- [instock/bin/run_web.bat](instock/bin/run_web.bat)
- [instock/bin/run_web.sh](instock/bin/run_web.sh)
- [instock/job/execute_daily_job.py](instock/job/execute_daily_job.py)

</details>



## Overview

The Job Execution and Scheduling system provides automated batch processing capabilities for daily data collection, analysis, and processing operations across the InStock platform. This system orchestrates the execution of multiple interdependent jobs that gather market data, perform technical analysis, apply trading strategies, and generate backtest results.

For information about individual job implementations and data processing logic, see [Daily Data Processing Jobs](#2.3). For deployment and containerization aspects, see [Docker Containerization](#6.1).

## Execution Architecture

The job execution system consists of three main layers: entry point scripts, the main orchestrator, and individual job modules. The architecture supports both sequential and parallel execution patterns to optimize processing time while maintaining data dependencies.

```mermaid
graph TD
    subgraph "Entry Points"
        BatScript["run_job.bat<br/>(Windows)"]
        ShellScript["run_job.sh<br/>(Linux/Unix)"]
    end
    
    subgraph "Orchestration Layer"
        MainOrchestrator["execute_daily_job.py<br/>Main Job Orchestrator"]
    end
    
    subgraph "Job Modules"
        InitJob["init_job<br/>Database Setup"]
        BasicDataJob["basic_data_daily_job<br/>Real-time Stock Data"]
        SelectionJob["selection_data_daily_job<br/>Stock Selection Logic"]
        OtherDataJob["basic_data_other_daily_job<br/>Non-realtime Data"]
        IndicatorsJob["indicators_data_daily_job<br/>Technical Indicators"]
        PatternJob["klinepattern_data_daily_job<br/>Pattern Recognition"]
        StrategyJob["strategy_data_daily_job<br/>Strategy Application"]
        BacktestJob["backtest_data_daily_job<br/>Performance Analysis"]
        AfterCloseJob["basic_data_after_close_daily_job<br/>Post-market Data"]
    end
    
    BatScript --> MainOrchestrator
    ShellScript --> MainOrchestrator
    
    MainOrchestrator --> InitJob
    MainOrchestrator --> BasicDataJob
    MainOrchestrator --> SelectionJob
    MainOrchestrator --> OtherDataJob
    MainOrchestrator --> IndicatorsJob
    MainOrchestrator --> PatternJob
    MainOrchestrator --> StrategyJob
    MainOrchestrator --> BacktestJob
    MainOrchestrator --> AfterCloseJob
```

Sources: [instock/bin/run_job.bat:1-28](), [instock/bin/run_job.sh:1-24](), [instock/job/execute_daily_job.py:1-67]()

## Job Orchestration Flow

The `execute_daily_job.py` orchestrator implements a sophisticated execution flow that balances processing efficiency with data dependency requirements. The execution follows a specific sequence with parallel processing where appropriate.

```mermaid
graph TD
    Start["Job Execution Start<br/>execute_daily_job.main()"] --> LogSetup["Logging Setup<br/>stock_execute_job.log"]
    LogSetup --> InitDB["Step 1: init_job.main()<br/>Database Initialization"]
    InitDB --> BasicData["Step 2.1: basic_data_daily_job.main()<br/>Real-time Stock Data"]
    BasicData --> Selection["Step 2.2: selection_data_daily_job.main()<br/>Comprehensive Stock Selection"]
    
    Selection --> ParallelStart["Parallel Execution Phase<br/>ThreadPoolExecutor"]
    
    subgraph "Parallel Jobs"
        OtherData["hdtj.main()<br/>Other Basic Data"]
        Indicators["gdj.main()<br/>Technical Indicators"]
        KlinePatterns["kdj.main()<br/>K-line Patterns"]
        Strategies["sdj.main()<br/>Strategy Data"]
    end
    
    ParallelStart --> OtherData
    ParallelStart --> Indicators
    ParallelStart --> KlinePatterns
    ParallelStart --> Strategies
    
    OtherData --> ParallelEnd["Parallel Jobs Complete"]
    Indicators --> ParallelEnd
    KlinePatterns --> ParallelEnd
    Strategies --> ParallelEnd
    
    ParallelEnd --> Backtest["Step 6: bdj.main()<br/>Backtesting Analysis"]
    Backtest --> AfterClose["Step 7: acdj.main()<br/>After-Close Data"]
    AfterClose --> Complete["Job Execution Complete<br/>Log Execution Time"]
```

Sources: [instock/job/execute_daily_job.py:35-67]()

## Execution Modes and Parameters

The system supports multiple execution modes to accommodate different operational requirements, from current-day processing to historical batch processing across date ranges.

| Execution Mode | Command Syntax | Description |
|---------------|----------------|-------------|
| Current Date | `python execute_daily_job.py` | Processes data for current trading day |
| Single Date | `python execute_daily_job.py 2023-03-01` | Processes specific date |
| Multiple Dates | `python execute_daily_job.py 2023-03-01,2023-03-02` | Comma-separated date list |
| Date Range | `python execute_daily_job.py 2023-03-01 2023-03-21` | Inclusive date range processing |

### Individual Job Execution

Each job module can be executed independently for targeted processing:

| Job Module | Purpose | Batch Support |
|------------|---------|---------------|
| `init_job.py` | Database creation and setup | No (single execution) |
| `selection_data_daily_job.py` | Comprehensive stock selection | Yes |
| `basic_data_daily_job.py` | Real-time market data | Yes |
| `basic_data_other_daily_job.py` | Non-realtime basic data | Yes |
| `indicators_data_daily_job.py` | Technical indicator calculations | Yes |
| `klinepattern_data_daily_job.py` | K-line pattern recognition | Yes |
| `strategy_data_daily_job.py` | Trading strategy application | Yes |
| `backtest_data_daily_job.py` | Performance backtesting | Yes |

Sources: [instock/bin/run_job.sh:7-22](), [instock/bin/run_job.bat:7-20]()

## Cross-Platform Deployment Scripts

The system provides cross-platform execution capabilities through dedicated shell and batch scripts that handle environment setup and job invocation.

### Unix/Linux Script (`run_job.sh`)

```mermaid
graph LR
    ShellEntry["#!/bin/sh<br/>run_job.sh"] --> PythonPath["PYTHONPATH Setup<br/>(Optional)"]
    PythonPath --> JobExecution["Python3 Execution<br/>/usr/local/bin/python3"]
    JobExecution --> JobScript["execute_daily_job.py<br/>/data/InStock/instock/job/"]
    JobScript --> HelpOutput["Echo Job Options<br/>Usage Instructions"]
```

### Windows Script (`run_job.bat`)

```mermaid
graph LR
    BatchEntry["run_job.bat<br/>Windows Batch"] --> Encoding["chcp 65001<br/>UTF-8 Encoding"]
    Encoding --> DirectoryNav["Directory Navigation<br/>cd %~dp0/../job"]
    DirectoryNav --> JobExecution["python execute_daily_job.py"]
    JobExecution --> UserPause["pause<br/>User Interaction"]
```

Sources: [instock/bin/run_job.sh:1-24](), [instock/bin/run_job.bat:1-28]()

## Logging and Monitoring

The execution system implements comprehensive logging for monitoring job progress and troubleshooting execution issues.

### Logging Configuration

The logging system is configured in [instock/job/execute_daily_job.py:16-20]():

- **Log Directory**: `instock/log/` (created automatically if missing)
- **Log File**: `stock_execute_job.log`
- **Log Format**: Timestamp + message format
- **Log Level**: INFO level for operational visibility

### Execution Timing

The orchestrator tracks and logs execution timing information:

- **Start Time**: Logged at job initialization [instock/job/execute_daily_job.py:37-38]()
- **Completion Time**: Total execution duration logged [instock/job/execute_daily_job.py:61]()

## Parallel Processing Implementation

The system uses Python's `concurrent.futures.ThreadPoolExecutor` for parallel job execution during the analysis phase, optimizing processing time for independent operations.

```mermaid
graph TD
    Sequential["Sequential Phase<br/>Data Dependencies"] --> ParallelGate["ThreadPoolExecutor<br/>Context Manager"]
    
    subgraph "Parallel Execution Block"
        Thread1["executor.submit(hdtj.main)<br/>Other Basic Data"]
        Thread2["executor.submit(gdj.main)<br/>Technical Indicators"]
        Thread3["executor.submit(kdj.main)<br/>K-line Patterns"]
        Thread4["executor.submit(sdj.main)<br/>Strategy Data"]
    end
    
    ParallelGate --> Thread1
    ParallelGate --> Thread2
    ParallelGate --> Thread3
    ParallelGate --> Thread4
    
    Thread1 --> Synchronization["Context Manager Exit<br/>Thread Synchronization"]
    Thread2 --> Synchronization
    Thread3 --> Synchronization
    Thread4 --> Synchronization
    
    Synchronization --> FinalPhase["Final Sequential Phase<br/>Dependent Operations"]
```

Sources: [instock/job/execute_daily_job.py:45-54]()

## Integration with External Schedulers

The job execution system is designed to integrate with external scheduling systems such as:

- **Unix/Linux**: Cron jobs for automated daily execution
- **Windows**: Task Scheduler for Windows environments
- **Docker**: Container-based scheduling systems
- **CI/CD**: Integration with automated deployment pipelines

The standardized entry points ([instock/bin/run_job.sh]() and [instock/bin/run_job.bat]()) provide consistent interfaces for scheduler integration across platforms.

Sources: [instock/bin/run_job.sh:1-24](), [instock/bin/run_job.bat:1-28](), [instock/job/execute_daily_job.py:1-67]()

---

# Page: Database Management and Configuration

# Database Management and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instock/job/init_job.py](instock/job/init_job.py)
- [instock/lib/database.py](instock/lib/database.py)
- [instock/web/web_service.py](instock/web/web_service.py)

</details>



## Purpose and Scope

This document covers the database management and configuration system within the InStock application. It details the database connection management, initialization procedures, configuration options, and data persistence utilities that form the foundation of the system's data layer.

For information about the overall database schema and table structures, see [Data Model and Database Schema](#1.2). For deployment-specific database setup in Docker environments, see [Docker Containerization](#6.1).

## Database Configuration System

The InStock system uses MySQL/MariaDB as its primary database with flexible configuration options supporting both local development and containerized deployments.

### Connection Configuration

The system supports multiple configuration sources with environment variable override capabilities:

| Configuration Parameter | Default Value | Environment Variable | Purpose |
|------------------------|---------------|---------------------|---------|
| `db_host` | localhost | `db_host` | Database server hostname |
| `db_user` | root | `db_user` | Database username |
| `db_password` | root | `db_password` | Database password |
| `db_database` | instockdb | `db_database` | Database name |
| `db_port` | 3306 | `db_port` | Database port |
| `db_charset` | utf8mb4 | N/A | Character encoding |

The configuration system prioritizes environment variables over default values, enabling seamless Docker deployment without code modifications [instock/lib/database.py:21-36]().

### Connection String Generation

The system generates multiple connection string formats for different database access patterns:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConfig["Default Configuration<br/>db_host='localhost'<br/>db_user='root'<br/>db_password='root'"]
        EnvVars["Environment Variables<br/>db_host, db_user, db_password<br/>db_database, db_port"]
    end
    
    subgraph "Connection String Builders"
        EnvVars --> SQLAlchemyURL["MYSQL_CONN_URL<br/>mysql+pymysql://user:pass@host:port/db"]
        EnvVars --> PyMySQLConfig["MYSQL_CONN_DBAPI<br/>{host, user, password, database}"]
        EnvVars --> TornDBConfig["MYSQL_CONN_TORNDB<br/>{host:port, user, password}"]
        DefaultConfig --> SQLAlchemyURL
        DefaultConfig --> PyMySQLConfig
        DefaultConfig --> TornDBConfig
    end
    
    subgraph "Database Clients"
        SQLAlchemyURL --> SQLAlchemyEngine["create_engine()<br/>engine()"]
        PyMySQLConfig --> PyMySQLConn["pymysql.connect()<br/>get_connection()"]
        TornDBConfig --> TornDBConn["torndb.Connection<br/>web_service.py"]
    end
```

Sources: [instock/lib/database.py:14-46]()

## Database Connection Management

### Connection Factory Functions

The system provides specialized connection factory functions for different use cases:

#### SQLAlchemy Engine Connections
- `engine()` - Creates default database engine [instock/lib/database.py:50-51]()
- `engine_to_db(to_db)` - Creates engine for specific database [instock/lib/database.py:54-56]()

#### Raw PyMySQL Connections  
- `get_connection()` - Returns PyMySQL connection with error handling [instock/lib/database.py:60-65]()

#### Web Service Connections
- TornDB connection configured in `Application.__init__()` [instock/web/web_service.py:59]()

```mermaid
graph LR
    subgraph "Connection Management Architecture"
        ConfigVars["Environment Variables<br/>db_host, db_user, etc."] --> ConnectionConfigs["Connection Configurations<br/>MYSQL_CONN_URL<br/>MYSQL_CONN_DBAPI<br/>MYSQL_CONN_TORNDB"]
        
        ConnectionConfigs --> EngineFactory["engine()<br/>engine_to_db()"]
        ConnectionConfigs --> PyMySQLFactory["get_connection()"]
        ConnectionConfigs --> TornDBFactory["torndb.Connection()"]
        
        EngineFactory --> DataOperations["insert_db_from_df()<br/>insert_other_db_from_df()"]
        PyMySQLFactory --> DirectSQL["executeSql()<br/>executeSqlFetch()<br/>executeSqlCount()"]
        PyMySQLFactory --> TableOps["checkTableIsExist()<br/>update_db_from_df()"]
        TornDBFactory --> WebHandlers["dataTableHandler<br/>dataIndicatorsHandler"]
    end
```

Sources: [instock/lib/database.py:49-66](), [instock/web/web_service.py:59]()

## Database Initialization System

### Database Bootstrap Process

The `init_job.py` module handles database initialization and schema setup:

```mermaid
sequenceDiagram
    participant InitJob as "init_job.py"
    participant MySQLSys as "MySQL System DB"
    participant InstockDB as "instockdb"
    participant BaseTable as "cn_stock_attention"
    
    InitJob->>InstockDB: check_database()<br/>select 1
    alt Database Exists
        Note over InitJob: Initialization Complete
    else Database Not Found
        InitJob->>MySQLSys: create_new_database()
        MySQLSys->>InstockDB: CREATE DATABASE IF NOT EXISTS<br/>instockdb CHARACTER SET utf8mb4
        InitJob->>BaseTable: create_new_base_table()
        BaseTable->>InstockDB: CREATE TABLE IF NOT EXISTS<br/>cn_stock_attention
    end
```

Sources: [instock/job/init_job.py:19-60]()

#### Database Creation Process

The initialization follows this sequence:

1. **Database Existence Check**: Attempts `select 1` query against target database [instock/job/init_job.py:46-50]()
2. **Database Creation**: Creates database with UTF8MB4 charset if not exists [instock/job/init_job.py:26-27]()  
3. **Base Table Creation**: Creates `cn_stock_attention` table with primary key and index [instock/job/init_job.py:37-43]()

### Base Table Schema

The system creates an initial attention tracking table:

```sql
CREATE TABLE IF NOT EXISTS `cn_stock_attention` (
  `datetime` datetime(0) NULL DEFAULT NULL, 
  `code` varchar(6) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  PRIMARY KEY (`code`) USING BTREE,
  INDEX `INIX_DATETIME`(`datetime`) USING BTREE
) CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci ROW_FORMAT = Dynamic;
```

Sources: [instock/job/init_job.py:37-43]()

## Data Operations Utilities

### DataFrame to Database Operations

The system provides utilities for pandas DataFrame operations:

#### Insert Operations
- `insert_db_from_df(data, table_name, cols_type, write_index, primary_keys, indexs)` - Insert to default database [instock/lib/database.py:69-71]()
- `insert_other_db_from_df(to_db, data, table_name, cols_type, write_index, primary_keys, indexs)` - Insert to specific database [instock/lib/database.py:75-113]()

#### Update Operations  
- `update_db_from_df(data, table_name, where)` - Update records with DataFrame data [instock/lib/database.py:117-154]()

#### Table Management
- `checkTableIsExist(tableName)` - Verify table existence [instock/lib/database.py:158-168]()

### Direct SQL Execution

For direct database operations:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `executeSql(sql, params)` | Execute INSERT/UPDATE/DELETE | None |
| `executeSqlFetch(sql, params)` | Execute SELECT queries | Tuple of results |
| `executeSqlCount(sql, params)` | Execute COUNT queries | Integer |

```mermaid
flowchart TD
    subgraph "Data Persistence Layer"
        DataFrame["pandas.DataFrame"] --> InsertOp["insert_db_from_df()<br/>insert_other_db_from_df()"]
        DataFrame --> UpdateOp["update_db_from_df()"]
        
        InsertOp --> SQLAlchemy["SQLAlchemy Engine<br/>data.to_sql()"]
        UpdateOp --> PyMySQL["PyMySQL Connection<br/>Raw SQL UPDATE"]
        
        SQLAlchemy --> PrimaryKey["Primary Key Creation<br/>ALTER TABLE ADD PRIMARY KEY"]
        SQLAlchemy --> IndexCreation["Index Creation<br/>ALTER TABLE ADD INDEX"]
        
        DirectSQL["Direct SQL Operations"] --> ExecuteSQL["executeSql()<br/>executeSqlFetch()<br/>executeSqlCount()"]
        ExecuteSQL --> PyMySQL
        
        TableOps["Table Operations"] --> CheckTable["checkTableIsExist()"]
        CheckTable --> PyMySQL
    end
```

Sources: [instock/lib/database.py:69-206]()

## Web Service Database Integration

### TornDB Configuration

The web service uses TornDB for database connectivity with connection pooling:

```python
# Web service database configuration
MYSQL_CONN_TORNDB = {
    'host': f'{db_host}:{str(db_port)}', 
    'user': db_user, 
    'password': db_password,
    'database': db_database, 
    'charset': db_charset, 
    'max_idle_time': 3600, 
    'connect_timeout': 1000
}
```

The `Application` class initializes a global database connection:

```python
self.db = torndb.Connection(**mdb.MYSQL_CONN_TORNDB)
```

Sources: [instock/lib/database.py:45-46](), [instock/web/web_service.py:59]()

### Request Handler Database Access

Web request handlers access the database through the application instance:

```mermaid
graph TB
    subgraph "Web Service Database Architecture"
        WebService["web_service.py<br/>Application.__init__()"] --> TornDBConn["self.db = torndb.Connection<br/>MYSQL_CONN_TORNDB"]
        
        TornDBConn --> DataTableHandler["dataTableHandler<br/>GetStockDataHandler<br/>GetStockHtmlHandler"]
        TornDBConn --> IndicatorsHandler["dataIndicatorsHandler<br/>GetDataIndicatorsHandler<br/>SaveCollectHandler"]
        
        DataTableHandler --> QueryOps["self.application.db.query()<br/>Stock data retrieval"]
        IndicatorsHandler --> QueryOps
        IndicatorsHandler --> UpdateOps["self.application.db.execute()<br/>Attention updates"]
    end
```

Sources: [instock/web/web_service.py:35-59](), [instock/web/dataTableHandler.py](), [instock/web/dataIndicatorsHandler.py]()

## Configuration Best Practices

### Environment Variable Configuration

For production deployments, use environment variables to override default database settings:

```bash
# Docker environment variables
-e db_host=mariadb
-e db_user=instock_user  
-e db_password=secure_password
-e db_database=instockdb
-e db_port=3306
```

### Connection Pool Settings

TornDB connection parameters are optimized for web service usage:

- `max_idle_time: 3600` - 1-hour idle timeout
- `connect_timeout: 1000` - 1-second connection timeout
- `autocommit: True` - Automatic transaction commits for PyMySQL

Sources: [instock/lib/database.py:42-46]()