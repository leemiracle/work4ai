<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 3 Analysis System · fetched 2026-11-12 -->

# Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



The Analysis System in ZVT provides tools and components for deriving insights and investment signals from financial data. It serves as the bridge between raw data collection and trading decisions, transforming market data into actionable intelligence through factors, statistical analysis, stock selection, and performance evaluation.

This page explains the key components and usage of the Analysis System. For information about data collection and storage, see [Data System](#2). For details on implementing trading strategies based on analysis results, see [Trading System](#6).

## System Overview

The Analysis System sits between the Data Layer, which collects and stores financial information, and the Application Layer, which uses analysis results for trading and reporting. It processes raw data through various analytical components to identify trading opportunities.

```mermaid
flowchart TD
    subgraph "Data Layer"
        Database[(SQLite Database)]
        query_data[query_data()]
    end

    subgraph "Analysis System"
        FactorSystem["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Performance Statistics"]
        TimeSeriesAnalysis["Time Series Analysis"]
    end

    subgraph "Application Layer"
        TradingDecisions["Trading Decisions"]
        Reports["Reports"]
        Visualization["Visualization"]
    end

    Database --> query_data
    query_data --> FactorSystem
    query_data --> Selectors
    query_data --> Stats
    query_data --> TimeSeriesAnalysis
    
    FactorSystem --> TradingDecisions
    FactorSystem --> Reports
    Selectors --> TradingDecisions
    Selectors --> Reports
    Stats --> Reports
    TimeSeriesAnalysis --> TradingDecisions
    TimeSeriesAnalysis --> Reports
```

Sources: [README.md:102-111](), [README-cn.md:26-29]()

## Factor System

The Factor System forms the core of the analysis capabilities, providing a framework for calculating technical and fundamental indicators across multiple entities (stocks, indices, etc.) over time.

### Factor Architecture

ZVT factors use a two-dimensional index multi-entity calculation model, which enables efficient computation of indicators across multiple securities and time periods simultaneously.

```mermaid
flowchart LR
    subgraph "Factor Calculation Process"
        data_df["data_df
        (Raw Data)"]
        
        factor_df["factor_df
        (Calculated Indicators)"]
        
        result_df["result_df
        (Filter Results/Scores)"]
        
        targets["Selected Targets"]
    end
    
    data_df -->|"transformer()"| factor_df
    factor_df -->|"compute_result()"| result_df
    result_df -->|"get_targets()"| targets
```

Sources: [README.md:532-607]()

The factor calculation process follows these steps:

1. **data_df**: Raw data retrieved from the database using `query_data()`
2. **factor_df**: Data transformed by factor-specific calculations (e.g., MACD, moving averages)
3. **result_df**: Results indicating whether entities meet factor criteria (filter_result) or how strongly they match (score_result)
4. **targets**: Final selected entities based on factor results

### Key Factor Types

The system supports various factor types:

| Factor Type | Description | Examples |
|-------------|-------------|----------|
| Technical Factors | Based on price and volume patterns | MACD, Moving Averages, Bull Factors |
| Fundamental Factors | Based on company financials | ROE, Profit Growth, Valuation |
| Custom Factors | User-defined calculations | Machine Learning Models, Multi-factor Models |

Sources: [examples/report_utils.py:122-225](), [src/zvt/factors/top_stocks.py]()

### Factor Usage Example

The following shows how to create and use a factor to find stocks with volume breakouts above their moving averages:

```python
# Create a volume-up factor to find stocks breaking above their moving averages
factor = VolumeUpMaFactor(
    entity_schema=Stock,
    entity_provider="em",
    provider="em",
    entity_ids=current_entity_pool,
    start_timestamp=date_time_by_interval(target_date, -600),
    end_timestamp=target_date,
    adjust_type=AdjustType.hfq,
    windows=[120, 250],  # 120-day and 250-day moving averages
    over_mode="or",
    up_intervals=60,
    turnover_threshold=300000000,
    turnover_rate_threshold=0.02,
)

# Get positive targets (stocks breaking above their MAs)
selected_stocks = factor.get_targets(timestamp=target_date, target_type=TargetType.positive)
```

Sources: [src/zvt/factors/top_stocks.py:84-100](), [examples/reports/report_vol_up.py:56-74]()

## Stock Selection

The Stock Selection system provides methods for identifying stocks based on various criteria, which can be used independently or in conjunction with the Factor System.

### Selection Architecture

```mermaid
flowchart TD
    subgraph "Selection Methods"
        FilterBased["Filter-Based Selection"]
        PerformanceBased["Performance-Based Selection"]
        VolumeBased["Volume-Based Selection"]
        MarketCapBased["Market Cap-Based Selection"]
    end

    subgraph "Selection Functions"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
        get_limit_up_stocks["get_limit_up_stocks()"]
        get_top_performance_entities["get_top_performance_entities_by_periods()"]
        get_top_vol["get_top_vol()"]
        get_vol_up_stocks["get_vol_up_stocks()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
    end

    FilterBased --> get_entity_ids_by_filter
    FilterBased --> get_limit_up_stocks
    PerformanceBased --> get_top_performance_entities
    VolumeBased --> get_top_vol
    VolumeBased --> get_vol_up_stocks
    MarketCapBased --> get_entity_list_by_cap
```

Sources: [src/zvt/api/selector.py:29-291]()

### Key Selection Methods

ZVT provides several approaches for selecting stocks:

1. **Filter-based Selection**:
   - `get_entity_ids_by_filter()`: Filter stocks based on criteria like ignoring delisted stocks, ST stocks, or new stocks
   - `get_limit_up_stocks()`: Get stocks that hit their limit up price

2. **Market Cap-based Selection**:
   - `get_entity_list_by_cap()`: General function for filtering by market capitalization
   - Specialized functions like `get_big_cap_stock()`, `get_middle_cap_stock()`, `get_small_cap_stock()`

3. **Volume-based Selection**:
   - `get_top_vol()`: Get stocks with highest trading volumes
   - `get_shoot_today()`: Get stocks with sudden price movements in recent intervals

4. **Performance-based Selection**:
   - `get_top_performance_entities_by_periods()`: Find top performers across multiple time periods

Sources: [src/zvt/api/selector.py:29-376]()

### Selection Usage Example

```python
# Get high-quality small-cap stocks
# 1. Get small-cap stocks
small_caps = get_mini_and_small_stock(timestamp=target_date, provider="em")

# 2. Filter by turnover and turnover rate
kdata_schema = Stock1dHfqKdata
filters = [
    kdata_schema.timestamp == to_pd_timestamp(target_date),
    kdata_schema.turnover >= 300000000,
    kdata_schema.turnover_rate >= 0.02,
]
kdata_df = kdata_schema.query_data(
    provider="em", 
    filters=filters, 
    columns=["entity_id", "timestamp"], 
    index="entity_id"
)

# 3. Combine the filters
filtered_stocks = set(small_caps) & set(kdata_df.index.tolist())
```

Sources: [src/zvt/factors/top_stocks.py:55-82]()

## Performance Statistics

The Performance Statistics system enables analysis of historical performance, helping identify trends and potential opportunities.

### Key Statistical Functions

```mermaid
flowchart TD
    subgraph "Performance Statistics"
        TopEntities["Top Entities Analysis"]
        PerformanceMetrics["Performance Metrics"]
        VolumeAnalysis["Volume Analysis"]
        InstitutionalActivity["Institutional Activity"]
    end

    subgraph "Analysis Functions"
        get_top_performance_entities["get_top_performance_entities()"]
        get_performance_stats["get_performance_stats()"]
        get_top_volume_entities["get_top_volume_entities()"]
        get_dragon_and_tigger_player["get_dragon_and_tigger_player()"]
        get_player_performance["get_player_performance()"]
    end

    TopEntities --> get_top_performance_entities
    PerformanceMetrics --> get_performance_stats
    VolumeAnalysis --> get_top_volume_entities
    InstitutionalActivity --> get_dragon_and_tigger_player
    InstitutionalActivity --> get_player_performance
```

Sources: [src/zvt/api/stats.py:62-268]()

The system provides several types of statistical analyses:

1. **Performance Analysis**:
   - `get_performance_stats()`: Calculate performance statistics for a given period
   - `get_performance_stats_by_month()`: Calculate monthly performance statistics

2. **Top Performers**:
   - `get_top_performance_entities()`: Find top-performing entities over a given period
   - `get_top_performance_entities_by_periods()`: Find top performers over multiple periods

3. **Volume Analysis**:
   - `get_top_volume_entities()`: Find entities with highest trading volumes

4. **Institutional Analysis**:
   - `get_top_fund_holding_stocks()`: Find stocks with highest fund holdings
   - `get_dragon_and_tigger_player()`: Analyze market participant performance

Sources: [src/zvt/api/stats.py:39-163](), [src/zvt/api/selector.py:71-220]()

### Statistics Usage Example

Finding top-performing stocks across multiple time periods:

```python
selected, period = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    target_date=target_date,
    periods=[*range(1, 20)],      # Check performance across 1-19 day periods
    ignore_new_stock=False,
    ignore_st=True,
    entity_ids=filtered_entity_ids,
    entity_type="stock",
    adjust_type=AdjustType.hfq,
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    return_type=TopType.positive,  # Look for positive performers
)
```

Sources: [src/zvt/factors/top_stocks.py:180-194](), [examples/reports/report_tops.py:30-52]()

## Reporting System

The Reporting System facilitates the creation and distribution of analysis reports based on the insights derived from the Analysis System.

### Report Generation and Distribution

```mermaid
flowchart TD
    subgraph "Analysis Results"
        FactorResults["Factor Results"]
        StockSelections["Stock Selections"]
        PerformanceStats["Performance Statistics"]
    end

    subgraph "Reporting Functions"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution Channels"
        EmailInformer["Email Notifications"]
        EastmoneyGroups["Eastmoney Groups"]
    end

    FactorResults --> report_targets
    StockSelections --> report_targets
    StockSelections --> report_top_entities
    PerformanceStats --> report_top_entities
    
    report_targets --> inform
    report_top_entities --> inform
    
    inform --> EmailInformer
    inform --> EastmoneyGroups
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-226](), [examples/report_utils.py:228-296]()

The reporting workflow typically involves:

1. **Data Analysis**: Calculating factors, selecting stocks, or generating statistics
2. **Report Generation**: Creating reports using `report_targets()` or `report_top_entities()`
3. **Distribution**: Sending reports via email or posting to Eastmoney groups using `inform()`

### Grouping Reports by Tags

Reports can be organized by tags to provide better insights:

```python
# Group stocks by tag for more insightful reports
main_line_hidden_tags = get_main_line_hidden_tags()
sorted_entities = group_stocks_by_tag(
    entities=entities, 
    hidden_tags=main_line_hidden_tags + [special_hidden_tag]
)

# Create structured report sections by tag
msg = ""
for index, (tag, stocks) in enumerate(sorted_entities):
    msg = msg + f"^^^^^^ {tag}[{len(stocks)}/{len(entities)}] ^^^^^^\n"
    msg = msg + "\n".join([f"{stock.name}({stock.code})" for stock in stocks]) + "\n"
```

Sources: [examples/report_utils.py:60-83]()

### Report Usage Example

Generating a report on stocks breaking above their moving averages:

```python
report_targets(
    factor_cls=VolumeUpMaFactor,
    entity_provider="em",
    data_provider="em",
    informer=email_informer,
    em_group="年线股票",
    title="放量突破(半)年线港股",
    entity_type="stockhk",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.hfq,
    start_timestamp="2021-01-01",
    # factor args
    windows=[120, 250],
    over_mode="or",
    up_intervals=60,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.01,
)
```

Sources: [examples/reports/report_vol_up.py:56-74]()

## Time Series Analysis

Time series analysis tools allow for more sophisticated processing of financial data sequences.

### Key Time Series Features

1. **Machine Learning Integration**:
   - Training models on historical price and volume data
   - Predicting future values using trained models

2. **Pattern Recognition**:
   - Identifying chart patterns
   - Detecting trend reversals

3. **Seasonality Analysis**:
   - Detecting cyclical patterns
   - Adjusting for seasonal effects

4. **Volatility Analysis**:
   - Measuring price volatility
   - Identifying volatility regimes

Sources: [README.md:102-111]()

### Time Series Usage Example

Using machine learning to predict stock prices:

```python
# Example from README showing ML application
from zvt.domain import Stock, Stock1dHfqKdata
from zvt.ml import MaStockMLMachine

Stock.record_data(provider="em")
entity_ids = ["stock_sz_000001", "stock_sz_000338", "stock_sh_601318"]
Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids, sleeping_time=1)
machine = MaStockMLMachine(entity_ids=["stock_sz_000001"], data_provider="em")
machine.train()
machine.predict()
machine.draw_result(entity_id="stock_sz_000001")
```

Sources: [README.md:102-111]()

## Integration with Other Systems

The Analysis System seamlessly integrates with other ZVT components, enabling a comprehensive financial analysis and trading workflow.

```mermaid
flowchart TD
    subgraph "ZVT Ecosystem"
        DataSystem["Data System"]
        AnalysisSystem["Analysis System"]
        TaggingSystem["Tagging System"]
        TradingSystem["Trading System"]
        ReportingSystem["Reporting System"]
        REST_API["REST API"]
    end
    
    DataSystem -->|"provides data"| AnalysisSystem
    AnalysisSystem -->|"generates signals"| TradingSystem
    AnalysisSystem -->|"categorizes assets"| TaggingSystem
    AnalysisSystem -->|"produces insights"| ReportingSystem
    AnalysisSystem -->|"exposes functionality"| REST_API
    TaggingSystem -->|"enhances selection"| AnalysisSystem
```

Sources: [README.md:26-48](), [src/zvt/zvt_server.py:35-39]()

### Key Integration Points

1. **Data System**: Retrieves financial data required for analysis
2. **Tagging System**: Uses tags to categorize and filter stocks
3. **Trading System**: Uses analysis results to make trading decisions
4. **Reporting System**: Distributes analysis results through reports
5. **REST API**: Exposes analysis capabilities through API endpoints

### REST API Integration

The factor API endpoints expose analysis capabilities:

```python
# API integration in zvt_server.py
app.include_router(factor_router)
```

Sources: [src/zvt/zvt_server.py:36]()

## Scheduled Analysis Tasks

ZVT supports automated analysis through scheduled tasks that run on a predetermined schedule.

```mermaid
flowchart TD
    subgraph "Scheduled Tasks"
        report_vol_up_stocks["report_vol_up_stocks()\n(daily 17:00)"]
        report_vol_up_stockhks["report_vol_up_stockhks()\n(daily 17:30)"]
        report_top_stocks["report_top_stocks()\n(daily 17:00)"]
        report_top_blocks["report_top_blocks()\n(daily 17:30)"]
        report_top_stockhks["report_top_stockhks()\n(daily 17:30)"]
    end
    
    subgraph "Analysis Functions"
        VolumeUpMaFactor["VolumeUpMaFactor"]
        get_top_stocks["get_top_stocks()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
    end
    
    subgraph "Report Distribution"
        inform["inform()"]
        EmailInformer["EmailInformer"]
        EastmoneyGroups["Eastmoney Groups"]
    end
    
    report_vol_up_stocks --> get_top_stocks
    report_vol_up_stockhks --> VolumeUpMaFactor
    report_top_stocks --> get_top_stocks
    report_top_blocks --> get_top_performance_entities_by_periods
    report_top_stockhks --> get_top_performance_entities_by_periods
    
    VolumeUpMaFactor --> inform
    get_top_stocks --> inform
    get_top_performance_entities_by_periods --> inform
    
    inform --> EmailInformer
    inform --> EastmoneyGroups
```

Sources: [examples/reports/report_vol_up.py:21-74](), [examples/reports/report_tops.py:21-155](), [src/zvt/tasks/stock_pool_runner.py:115-124]()

### Key Scheduled Tasks

1. **Performance Reports**:
   - `report_top_stocks()`: Reports on top-performing stocks
   - `report_top_blocks()`: Reports on top-performing sectors/concepts

2. **Technical Analysis Reports**:
   - `report_vol_up_stocks()`: Reports on stocks breaking above their moving averages

3. **System Maintenance**:
   - `record_data_and_build_stock_pools()`: Updates data and rebuilds stock pools
   - `calculate_top()`: Updates top stocks for today

Sources: [examples/reports/report_tops.py:21-54](), [examples/reports/report_vol_up.py:21-74](), [src/zvt/tasks/stock_pool_runner.py:115-124](), [src/zvt/tasks/today_shoot_runner.py:22-52]()

## Conclusion

The Analysis System forms the analytical backbone of ZVT, transforming raw financial data into actionable insights through factors, statistical analysis, stock selection, and reporting. By leveraging these capabilities, users can develop sophisticated trading strategies, identify market opportunities, and make data-driven investment decisions.

For information about data collection and management, see [Data System](#2). For details on implementing trading strategies using the analysis results, see [Trading System](#6).

Sources: [README.md:26-48](), [README-cn.md:26-29]()

---

