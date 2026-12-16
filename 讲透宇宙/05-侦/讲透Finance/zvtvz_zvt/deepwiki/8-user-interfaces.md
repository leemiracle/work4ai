<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 8 User Interfaces · fetched 2026-11-12 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



This page documents the various user interfaces provided by the ZVT (Zhou Variable Trading) framework for interacting with the system, visualizing data, and managing trading strategies. ZVT offers multiple interfaces to accommodate different workflows, from research and development to production trading systems.

For information about the data systems these interfaces interact with, see [Data System](#2).

## Interface Types Overview

ZVT provides several distinct user interface types:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        DashPlotly["Dash & Plotly UI"]
        RestAPI["REST API Server"]
        StandaloneUI["Standalone UI"]
        VisAPI["Programmatic Visualization API"]
        Reports["Reporting Interfaces"]
    end

    subgraph "Core ZVT Systems"
        DataSystem["Data System"]
        Analysis["Analysis System"]
        Trading["Trading System"]
        TagSystem["Tag System"]
    end

    CLI --> DashPlotly
    CLI --> RestAPI
    CLI --> DataSystem
    
    DashPlotly --> Analysis
    DashPlotly --> Trading
    
    RestAPI --> DataSystem
    RestAPI --> Analysis
    RestAPI --> Trading
    RestAPI --> TagSystem
    
    StandaloneUI --> RestAPI
    
    VisAPI --> DataSystem
    VisAPI --> Analysis
    
    Reports --> Analysis
    Reports --> Trading
```

Sources: [setup.py](), [README.md](), [src/zvt/zvt_server.py]()

## Command Line Interface

ZVT provides several command-line tools defined in [setup.py:71-75]():

| Command | Description |
|---------|-------------|
| `zvt` | Main CLI tool that launches the Dash & Plotly UI |
| `zvt_server` | Starts the REST API server |
| `zvt_export` | Utility for exporting data |

### Usage Examples

```bash
# Start the Dash & Plotly UI
zvt

# Start the REST API server
zvt_server
```

Sources: [setup.py:71-75]()

## Dash & Plotly UI

The Dash & Plotly UI is a web-based interface primarily designed for backtesting and research. According to the README, it's "good for backtest and research, but it is not applicable for real-time market data and user interaction."

### Dash & Plotly Architecture

```mermaid
graph TD
    subgraph "Client Interface"
        Browser["Web Browser\nhttp://127.0.0.1:8050/"]
    end

    subgraph "Server Components"
        DashServer["Dash Server"]
        Plotly["Plotly Visualization"]
        FactorTab["Factor Tab"]
        TraderTab["Trader Tab"]
    end

    subgraph "ZVT Core"
        Factors["Factor System"]
        Traders["Trading System"]
        Backtesting["Backtesting Engine"]
        Data["Data System"]
    end

    Browser --> DashServer
    DashServer --> Plotly
    Plotly --> FactorTab
    Plotly --> TraderTab
    
    FactorTab --> Factors
    TraderTab --> Traders
    
    Factors --> Data
    Traders --> Backtesting
    Backtesting --> Data
```

### Accessing the UI

After installation, run the `zvt` command and open http://127.0.0.1:8050/ in a web browser.

### Key Features

- Factor visualization (technical indicators, signals)
- Trading strategy performance visualization
- Backtesting results analysis
- Interactive charts for data exploration

Sources: [README.md:30-50](), [setup.py:52-55]()

## REST API and Standalone UI

The REST API provides a more flexible interface designed to handle real-time market data and user interaction, making it suitable for production trading systems.

### REST API Architecture

```mermaid
graph TD
    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        subgraph "Endpoint Routers"
            DataRouter["data_router"]
            FactorRouter["factor_router"]
            TradingRouter["trading_router"]
            WorkRouter["work_router"]
            MiscRouter["misc_router"]
        end
        CORS["CORS Middleware"]
        Documentation["API Docs\n/docs endpoint"]
    end

    subgraph "Client Applications"
        StandaloneUI["Standalone UI\n(React Frontend)"]
        CustomApps["Custom Applications"]
    end

    subgraph "ZVT Modules"
        DataSystem["Data System"]
        FactorSystem["Factor System"]
        TradingSystem["Trading System"]
        TagSystem["Tag System"]
    end

    FastAPI --> CORS
    CORS --> DataRouter
    CORS --> FactorRouter
    CORS --> TradingRouter
    CORS --> WorkRouter
    CORS --> MiscRouter
    FastAPI --> Documentation
    
    DataRouter --> DataSystem
    FactorRouter --> FactorSystem
    TradingRouter --> TradingSystem
    WorkRouter --> DataSystem
    MiscRouter --> TagSystem
    
    StandaloneUI --> DataRouter
    StandaloneUI --> FactorRouter
    StandaloneUI --> TradingRouter
    StandaloneUI --> MiscRouter
    CustomApps --> FastAPI
```

### Starting the REST API Server

```bash
# Install uvicorn (if not already installed)
pip install uvicorn

# Start the server
zvt_server
```

After starting the server, API documentation is available at http://127.0.0.1:8090/docs.

### Standalone UI

The standalone UI is a separate React-based frontend application that connects to the REST API. It's available at https://github.com/zvtvz/zvt_ui.

### Setup Process for Standalone UI

1. **Initialize the tag system** by running these scripts:
   - [src/zvt/tasks/init_tag_system.py]()
   - [src/zvt/tasks/stock_pool_runner.py]()
   - [src/zvt/tasks/qmt_data_runner.py]()
   - [src/zvt/tasks/qmt_tick_runner.py]()

2. **Run the ZVT server**:
   ```bash
   zvt_server
   ```

3. **Deploy the frontend**:
   - Clone the repository: https://github.com/zvtvz/zvt_ui
   - Configure the `.env` file to point to your ZVT server
   - Start the frontend service according to the frontend's README

Sources: [README.md:51-98](), [src/zvt/zvt_server.py](), [src/zvt/tasks/init_tag_system.py](), [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/qmt_data_runner.py](), [src/zvt/tasks/qmt_tick_runner.py]()

## Programmatic Visualization API

ZVT provides programmatic interfaces for creating visualizations through the `zvt.api.intent` module. These functions allow you to generate visualizations directly from code without using the web interfaces.

### Visualization Function Hierarchy

```mermaid
graph TD
    subgraph "API Functions"
        Compare["compare()"]
        CompareDf["compare_df()"]
        Distribute["distribute()"]
        DistributeDf["distribute_df()"]
        Composite["composite()"]
        CompositeDf["composite_df()"]
        CompositeAll["composite_all()"]
    end

    subgraph "Drawer System"
        Drawer["Drawer Class"]
        ChartType["ChartType Enum"]
    end

    subgraph "Rendering Methods"
        DrawKline["draw_kline()"]
        Draw["draw()"]
        DrawHistogram["draw_histogram()"]
        DrawPie["draw_pie()"]
    end

    Compare --> Drawer
    CompareDf --> Drawer
    Distribute --> Drawer
    DistributeDf --> Drawer
    Composite --> Drawer
    CompositeDf --> Drawer
    CompositeAll --> Drawer
    
    Drawer --> DrawKline
    Drawer --> Draw
    Drawer --> DrawHistogram
    Drawer --> DrawPie
    
    ChartType --> Draw
```

### Key Visualization Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `compare()` | Compare indicators across entities | `entity_ids`, `schema`, `columns`, `chart_type` |
| `distribute()` | Show distribution of indicator values | `data_schema`, `columns`, `histnorm` |
| `composite()` | Show composition of indicators for an entity | `entity_id`, `data_schema`, `columns` |
| `composite_all()` | Show composition of indicators across all entities | `data_schema`, `column`, `timestamp` |

### Example Usage

```python
from zvt.api.intent import compare, distribute, composite
from zvt.domain import Stock1dHfqKdata, FinanceFactor, CashFlowStatement
from zvt.contract.drawer import ChartType
from zvt.utils.time_utils import to_pd_timestamp

# Compare stock prices
compare(entity_ids=["stock_sz_000001", "stock_sh_601318"])

# Compare ROE as scatter plot
compare(
    entity_ids=["stock_sz_000001", "stock_sh_601318"],
    schema_map_columns={FinanceFactor: [FinanceFactor.roe]},
    chart_type=ChartType.scatter
)

# Show ROE distribution
distribute(data_schema=FinanceFactor, columns=["roe"])

# Show cash flow composition
composite(
    entity_id="stock_sz_000338",
    data_schema=CashFlowStatement,
    columns=[
        CashFlowStatement.net_op_cash_flows,
        CashFlowStatement.net_investing_cash_flows,
        CashFlowStatement.net_financing_cash_flows,
    ],
    filters=[
        CashFlowStatement.report_period == "year",
        CashFlowStatement.report_date == to_pd_timestamp("2015-12-31"),
    ]
)
```

Sources: [src/zvt/api/intent.py](), [tests/api/test_intent.py]()

## Reporting Interfaces

ZVT can generate and distribute reports through different channels, including email and the EastMoney platform.

### Reporting System Architecture

```mermaid
graph TD
    subgraph "Report Generation"
        Reporter["Reporter Functions"]
        ReportTargets["report_targets()"]
        ReportTopEntities["report_top_entities()"]
        Inform["inform()"]
    end

    subgraph "Distribution Channels"
        EmailInformer["EmailInformer"]
        EastMoneyGroups["EastMoney Groups"]
    end

    subgraph "Scheduled Tasks"
        LimitUpReport["report_limit_up()"]
        ShootReport["calculate_top()"]
    end

    Reporter --> ReportTargets
    Reporter --> ReportTopEntities
    ReportTargets --> Inform
    ReportTopEntities --> Inform
    
    Inform --> EmailInformer
    Inform --> EastMoneyGroups
    
    LimitUpReport --> EmailInformer
    ShootReport --> EastMoneyGroups
```

### Email Reports

Email reporting is implemented using the `EmailInformer` class. The system can send reports about various insights such as limit-up stocks, new concepts, or top-performing stocks.

### EastMoney Integration

ZVT can share reports with the EastMoney platform using functions like `add_to_eastmoney()`. This allows for wider distribution of insights to users of the EastMoney platform.

Sources: [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/today_shoot_runner.py]()

## Data Flow Across Interfaces

All ZVT interfaces interact with the same underlying data system, ensuring consistency across different interfaces.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        DashUI["Dash & Plotly UI"]
        RestAPI["REST API"]
        VisAPI["Visualization API"]
        Reports["Reporting Interfaces"]
    end

    subgraph "Data Access Layer"
        QueryData["query_data()"]
        RecordData["record_data()"]
    end

    subgraph "Data Storage"
        SQLite[(SQLite Database)]
    end

    CLI --> QueryData
    CLI --> RecordData
    DashUI --> QueryData
    RestAPI --> QueryData
    RestAPI --> RecordData
    VisAPI --> QueryData
    Reports --> QueryData
    
    QueryData --> SQLite
    RecordData --> SQLite
```

This shared data architecture ensures that:
- Data recorded through any interface is immediately available to all others
- The same query methods work consistently across all interfaces
- Analysis and visualization can be performed on any data in the system

Sources: [README.md](), [src/zvt/contract/zvt_info.py]()

## Interface Selection Guidelines

| Interface | Best For | Not Suitable For |
|-----------|----------|------------------|
| Dash & Plotly UI | Backtesting, strategy research, historical data analysis | Real-time trading, user interaction |
| REST API & Standalone UI | Real-time trading, custom applications, user interaction | Quick prototyping |
| Command Line | Basic operations, automation | Complex visualization |
| Visualization API | Programmatic data analysis, custom reports | User interaction |
| Reporting | Automated insights, sharing with users | Interactive analysis |

## Summary

ZVT provides multiple user interfaces to accommodate different workflows and use cases:

1. The **Command Line Interface** provides basic operations and access to other interfaces
2. The **Dash & Plotly UI** offers visualization tools for backtesting and research
3. The **REST API and Standalone UI** enable real-time trading and custom applications
4. The **Visualization API** allows for programmatic creation of visualizations
5. The **Reporting Interfaces** facilitate sharing insights with users

These interfaces work together to provide a comprehensive environment for financial data analysis and trading.

Sources: [setup.py](), [README.md](), [src/zvt/zvt_server.py](), [src/zvt/api/intent.py]()

---

