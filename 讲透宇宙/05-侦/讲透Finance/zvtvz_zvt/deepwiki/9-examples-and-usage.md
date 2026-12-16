<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 9 Examples and Usage · fetched 2026-11-12 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



This document provides practical examples and use cases for ZVT (Zhou Variable Trading), a quantitative finance framework for Chinese markets. It demonstrates common workflows, from data querying to report generation and analysis. For information about system architecture, see [System Architecture](#1.3), and for details about the data system fundamentals, see [Data System](#2).

## Query and Data Selection Examples

ZVT provides a rich API for querying financial data and selecting entities based on various criteria. This section demonstrates common data access patterns.

### Basic Entity Queries

The most basic operation in ZVT is querying entities (stocks, indices, etc.) using the `get_entities` function:

```python
from zvt.contract.api import get_entities
from zvt.domain import Stock

# Get all stocks from eastmoney provider
stocks = get_entities(entity_type="stock", provider="em", return_type="df")

# Get stocks with specific codes
target_stocks = get_entities(
    entity_type="stock", 
    provider="em", 
    codes=["000001", "600000"], 
    return_type="domain"
)
```

Sources: [src/zvt/contract/api.py:573-616](). 

### Filtering Entities

The `get_entity_ids_by_filter` function allows applying complex filters to find entities:

```python
from zvt.api.selector import get_entity_ids_by_filter

# Get non-ST, non-delisted stocks
normal_stocks = get_entity_ids_by_filter(
    provider="em", 
    ignore_st=True, 
    ignore_delist=True
)

# Get stocks by market cap size
from zvt.api.selector import get_entity_list_by_cap, get_middle_and_big_stock
large_stocks = get_middle_and_big_stock(timestamp="2023-01-01", provider="em")
```

Sources: [src/zvt/api/selector.py:29-62](), [src/zvt/api/selector.py:258-290]().

### K-data Queries

The `get_kdata` function allows fetching time-series data for financial instruments:

```python
from zvt.api.kdata import get_kdata
from zvt.contract import IntervalLevel, AdjustType

# Get daily HFQ kdata for a stock
kdata = get_kdata(
    entity_id="stock_sh_600000", 
    provider="em", 
    level=IntervalLevel.LEVEL_1DAY.value,
    adjust_type=AdjustType.hfq,
    start_timestamp="2022-01-01",
    end_timestamp="2022-12-31"
)
```

Sources: [src/zvt/api/kdata.py:78-118]().

### Data Flow Diagram

The following diagram illustrates the typical data query flow in ZVT:

```mermaid
flowchart LR
    subgraph "Filter and Selection"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
        get_middle_and_big_stock["get_middle_and_big_stock()"]
        get_limit_up_stocks["get_limit_up_stocks()"]
    end

    subgraph "Data Access API"
        get_entities["get_entities()"]
        get_kdata["get_kdata()"]
        query_data["query_data()"]
    end

    subgraph "Database"
        Stock[("Stock")]
        StockKdata[("Stock1dHfqKdata")]
    end

    Filter["Filter & Selection Functions"] --> get_entity_ids_by_filter
    get_entity_ids_by_filter --> get_entities
    get_entity_list_by_cap --> get_entities
    get_middle_and_big_stock --> get_entity_list_by_cap
    
    get_entities --> Stock
    get_kdata --> StockKdata
    query_data --> Stock
    query_data --> StockKdata
    
    Application["User Application"] --> Filter
    Application --> get_entities
    Application --> get_kdata
```

Sources: [src/zvt/api/selector.py](), [src/zvt/contract/api.py](), [src/zvt/api/kdata.py]().

## Statistical Analysis Examples

ZVT includes functions for performance analysis and statistical calculations on financial data.

### Performance Analysis

The `get_top_performance_entities` function identifies top-performing entities over a period:

```python
from zvt.api.stats import get_top_performance_entities, TopType

# Get top 10% performing stocks in a time window
top_stocks, _ = get_top_performance_entities(
    entity_type="stock",
    start_timestamp="2023-01-01",
    end_timestamp="2023-06-30",
    pct=0.1,
    return_type=TopType.positive,
    data_provider="em"
)
```

Sources: [src/zvt/api/stats.py:163-212]().

### Period-Based Performance

To get top performers across multiple time periods:

```python
from zvt.api.stats import get_top_performance_entities_by_periods

# Get top stocks across multiple time periods (1-20 days)
selected, real_period = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    periods=range(1, 21),
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02
)
```

Sources: [src/zvt/api/stats.py:62-160]().

### Volume Analysis

The `get_top_volume_entities` function finds entities with highest trading volumes:

```python
from zvt.api.stats import get_top_volume_entities, WindowMethod

# Get top 10% stocks by average trading volume
high_volume_stocks = get_top_volume_entities(
    entity_type="stock",
    start_timestamp="2023-01-01",
    end_timestamp="2023-06-30",
    pct=0.1,
    method=WindowMethod.avg,
    data_provider="em"
)
```

Sources: [src/zvt/api/stats.py:357-391]().

### Statistical Analysis Flow

```mermaid
flowchart TD
    subgraph "Statistical Functions"
        get_top_performance_entities["get_top_performance_entities()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
        get_top_volume_entities["get_top_volume_entities()"]
        get_top_turnover_rate_entities["get_top_turnover_rate_entities()"]
    end

    subgraph "Internal Functions"
        get_top_entities["get_top_entities()"]
    end

    subgraph "Data Access"
        get_kdata_schema["get_kdata_schema()"]
        query_data["query_data()"]
    end

    subgraph "Processing"
        WindowMethod["WindowMethod (change/avg/sum)"]
        TopType["TopType (positive/negative)"]
        groupby["pandas.groupby()"]
        sort["sorting & filtering"]
    end

    get_top_performance_entities --> get_top_entities
    get_top_performance_entities_by_periods --> get_top_performance_entities
    get_top_volume_entities --> get_top_entities
    get_top_turnover_rate_entities --> get_top_entities
    
    get_top_entities --> get_kdata_schema
    get_kdata_schema --> query_data
    
    get_top_entities --> WindowMethod
    get_top_entities --> TopType
    
    query_data --> groupby
    groupby --> sort
```

Sources: [src/zvt/api/stats.py]().

## Report Generation Examples

ZVT includes utilities for generating various types of financial reports and distributing them via email or to platforms like Eastmoney.

### Basic Report Generation

The `report_utils.py` file contains functions for generating and distributing reports:

```python
from examples.report_utils import report_targets, report_top_entities
from zvt.informer import EmailInformer

# Create an email informer
email_informer = EmailInformer()

# Report top performing entities
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=range(1, 15),  # Look at multiple periods
    top_count=10,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    informer=email_informer,
    title="Top Performing Stocks"
)
```

Sources: [examples/report_utils.py:228-295]().

### Types of Report Examples

ZVT includes several pre-built report examples:

1. **Top Performers Report**: Reports stocks with highest performance over periods

```python
# From examples/reports/report_tops.py
report_top_stocks()  # Reports short-term and mid-term strongest stocks
report_top_blocks()  # Reports strongest industry and concept blocks
```

2. **Bull Market Report**: Reports stocks showing bullish patterns

```python
# From examples/reports/report_bull.py
report_bull()  # Reports stocks with bull market characteristics
```

3. **Volume Breakthrough Report**: Reports stocks with volume breakouts

```python
# From examples/reports/report_vol_up.py
report_vol_up_stocks()  # Reports stocks breaking moving averages with volume
```

4. **Core Company Report**: Reports fundamentally strong core companies

```python
# From examples/reports/report_core_compay.py
report_core_company()  # Reports core asset stocks based on fundamentals
```

Sources: [examples/reports/report_tops.py](), [examples/reports/report_bull.py](), [examples/reports/report_vol_up.py](), [examples/reports/report_core_compay.py]().

### Scheduled Reports

Reports can be scheduled using the `apscheduler` library:

```python
from apscheduler.schedulers.background import BackgroundScheduler

sched = BackgroundScheduler()

# Schedule daily top stock report at 5:00 PM on weekdays
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def scheduled_top_stocks_report():
    report_top_stocks()

# Start the scheduler
sched.start()
```

Sources: [examples/reports/report_tops.py:21-22](), [examples/reports/report_bull.py:20-21]().

### Report Generation Flow

```mermaid
flowchart TD
    subgraph "Report Types"
        report_top_stocks["report_top_stocks()"]
        report_bull["report_bull()"]
        report_vol_up_stocks["report_vol_up_stocks()"]
        report_core_company["report_core_company()"]
    end

    subgraph "Report Utilities"
        report_top_entities["report_top_entities()"]
        report_targets["report_targets()"]
        inform["inform()"]
    end

    subgraph "Data and Analysis"
        get_top_stocks["get_top_stocks()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
        FundamentalSelector["FundamentalSelector"]
        BullAndUpFactor["BullAndUpFactor"]
        VolumeUpMaFactor["VolumeUpMaFactor"]
    end

    subgraph "Distribution"
        EmailInformer["EmailInformer"]
        add_to_eastmoney["add_to_eastmoney()"]
    end

    report_top_stocks --> report_top_entities
    report_top_stocks --> get_top_stocks
    report_bull --> report_targets
    report_bull --> BullAndUpFactor
    report_vol_up_stocks --> inform
    report_vol_up_stocks --> get_top_stocks
    report_core_company --> FundamentalSelector
    
    report_top_entities --> get_top_performance_entities_by_periods
    report_top_entities --> inform
    report_targets --> inform
    
    inform --> EmailInformer
    inform --> add_to_eastmoney
```

Sources: [examples/reports/report_tops.py](), [examples/reports/report_bull.py](), [examples/reports/report_vol_up.py](), [examples/reports/report_core_compay.py](), [examples/report_utils.py]().

## Data Collection Examples

ZVT includes functionality for collecting financial data from various sources.

### Data Recorder Examples

The `kdata_runner.py` file demonstrates how to set up and run data recorders:

```python
from zvt.utils.recorder_utils import run_data_recorder
from zvt.domain import Stock, Stock1dHfqKdata
from zvt.api.selector import get_entity_ids_by_filter

# Record stock metadata
run_data_recorder(domain=Stock, data_provider="em", force_update=False)

# Record stock price data for normal stocks
normal_stock_ids = get_entity_ids_by_filter(
    provider="em", 
    ignore_delist=True, 
    ignore_st=False
)

# Record daily HFQ kdata for those stocks
run_data_recorder(
    entity_ids=normal_stock_ids,
    domain=Stock1dHfqKdata,
    data_provider="em",
    entity_provider="em",
    day_data=True,
    sleeping_time=0
)
```

Sources: [examples/data_runner/kdata_runner.py:85-154]().

### Scheduled Data Collection

Data collection can be scheduled using `apscheduler`:

```python
from apscheduler.schedulers.background import BackgroundScheduler

sched = BackgroundScheduler()

# Schedule daily stock data collection at 3:30 PM on weekdays
@sched.scheduled_job("cron", hour=15, minute=30, day_of_week="mon-fri")
def scheduled_stock_data_collection():
    record_stock_data()

# Start the scheduler
sched.start()
```

Sources: [examples/data_runner/kdata_runner.py:85-86]().

### Data Collection Flow

```mermaid
flowchart TD
    subgraph "Scheduled Jobs"
        record_stock_data["record_stock_data()"]
        record_stockhk_data["record_stockhk_data()"]
        record_stock_news["record_stock_news()"]
    end

    subgraph "Data Recorder API"
        run_data_recorder["run_data_recorder()"]
    end

    subgraph "Domain Schemas"
        Stock["Stock"]
        Stock1dHfqKdata["Stock1dHfqKdata"]
        Stockhk["Stockhk"]
        Stockhk1dHfqKdata["Stockhk1dHfqKdata"]
        Block["Block"]
        Block1dKdata["Block1dKdata"]
        Index["Index"]
        Index1dKdata["Index1dKdata"]
        StockNews["StockNews"]
        LimitUpInfo["LimitUpInfo"]
    end

    subgraph "Filtering"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
    end

    record_stock_data --> Index & Block & Stock
    record_stock_data --> Index1dKdata & Block1dKdata & Stock1dHfqKdata
    record_stock_data --> get_entity_ids_by_filter
    record_stock_data --> run_data_recorder
    
    record_stockhk_data --> Stockhk & Stockhk1dHfqKdata
    record_stockhk_data --> run_data_recorder
    
    record_stock_news --> StockNews
    record_stock_news --> get_entity_ids_by_filter
    record_stock_news --> run_data_recorder
    
    get_entity_ids_by_filter --> Stock
```

Sources: [examples/data_runner/kdata_runner.py]().

## Custom Factor Development

ZVT provides a framework for developing custom technical and fundamental factors.

### Technical Factor Example

Technical factors analyze price, volume, and other technical metrics:

```python
from zvt.contract.factor import Factor
from zvt.factors.ma.ma_factor import MaFactor
from zvt.utils.pd_utils import pd_is_not_null

# Example of a volume breakout factor
class VolumeUpMaFactor(MaFactor):
    def __init__(
        self,
        entity_schema=None,
        entity_provider=None,
        entity_ids=None,
        exchanges=None,
        codes=None,
        start_timestamp=None,
        end_timestamp=None,
        columns=None,
        filters=None,
        order=None,
        provider=None,
        level=IntervalLevel.LEVEL_1DAY,
        category_field=None,
        time_field="timestamp",
        computing_window=None,
        keep_all_timestamp=False,
        fill_value=None,
        effective_number=None,
        transformer=None,
        windows=[120, 250],
        over_mode="or",
        up_intervals=60,
        **kwargs
    ):
        # Initialize parent class and set properties
        super().__init__(
            entity_schema=entity_schema,
            entity_provider=entity_provider,
            entity_ids=entity_ids,
            # ... other parameters
        )
        self.windows = windows
        self.over_mode = over_mode
        self.up_intervals = up_intervals

    def do_compute(self):
        # Check if target data exists
        if pd_is_not_null(self.pipe_df):
            # Implement factor computation logic
            # ...
```

### Fundamental Factor Example

Fundamental factors analyze financial statements and company data:

```python
class FundamentalSelector(TargetSelector):
    def __init__(
        self,
        entity_schema=Stock,
        entity_provider="joinquant",
        entity_ids=None,
        exchanges=None,
        codes=None,
        start_timestamp=None,
        end_timestamp=None,
        filter_by=None,
        # ... other parameters
    ):
        # Initialize parent class
        super().__init__(
            entity_schema=entity_schema,
            entity_provider=entity_provider,
            entity_ids=entity_ids,
            # ... other parameters
        )
        # Set up fundamental screening criteria
        self.filter_by = filter_by
```

### Factor Development Flow

```mermaid
flowchart TD
    subgraph "Factor Base Classes"
        Factor["Factor"]
        ScoreFactor["ScoreFactor"]
        MaFactor["MaFactor"]
        TargetSelector["TargetSelector"]
    end

    subgraph "Custom Factors"
        BullAndUpFactor["BullAndUpFactor"]
        VolumeUpMaFactor["VolumeUpMaFactor"]
        FundamentalSelector["FundamentalSelector"]
    end

    subgraph "Factor Lifecycle"
        init["Constructor (init parameters)"]
        compute["do_compute() (calculate factor)"]
        transform["transform() (apply transformations)"]
        get_targets["get_targets() (select targets)"]
    end

    Factor --> ScoreFactor
    Factor --> MaFactor
    Factor --> TargetSelector
    
    MaFactor --> VolumeUpMaFactor
    ScoreFactor --> BullAndUpFactor
    TargetSelector --> FundamentalSelector
    
    init --> compute
    compute --> transform
    transform --> get_targets
    
    VolumeUpMaFactor & BullAndUpFactor & FundamentalSelector --> init
```

## Integration with External Systems

ZVT can integrate with external systems for reporting and data sharing.

### Email Integration

The `EmailInformer` class allows sending reports via email:

```python
from zvt.informer import EmailInformer
from zvt import zvt_config

# Create email informer
email_informer = EmailInformer()

# Send a report by email
email_informer.send_message(
    zvt_config["email_username"],
    "Daily Stock Report - 2023-07-01",
    "This is the report content...\n" + stock_list
)
```

Sources: [examples/report_utils.py:23-119]().

### Eastmoney Integration

ZVT can add stocks to Eastmoney groups for tracking:

```python
from zvt.informer.inform_utils import add_to_eastmoney

# Add stocks to an Eastmoney group
add_to_eastmoney(
    codes=["000001", "600000"],
    entity_type="stock",
    group="Strong Stocks",
    over_write=True
)
```

Sources: [examples/report_utils.py:105-107]().

### Topic-Based Grouping

ZVT can group stocks by news topics:

```python
from examples.utils import msg_group_stocks_by_topic

# Group stocks by news topics
msg = msg_group_stocks_by_topic(
    entities=entities,
    threshold=1,
    days_ago=60
)
```

Sources: [examples/utils.py:118-137](), [examples/report_utils.py:56-58]().

### External Integration Flow

```mermaid
flowchart TD
    subgraph "Report Generation"
        inform["inform()"]
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
    end

    subgraph "Topic Analysis"
        msg_group_stocks_by_topic["msg_group_stocks_by_topic()"]
        group_stocks_by_topic["group_stocks_by_topic()"]
        count_hot_words["count_hot_words()"]
    end

    subgraph "External Systems"
        EmailInformer["EmailInformer.send_message()"]
        add_to_eastmoney["add_to_eastmoney()"]
    end

    inform --> EmailInformer
    inform --> msg_group_stocks_by_topic
    inform --> add_to_eastmoney
    
    report_targets --> inform
    report_top_entities --> inform
    
    msg_group_stocks_by_topic --> group_stocks_by_topic
    group_stocks_by_topic --> count_hot_words
    
    group_stocks_by_topic --> StockNews["StockNews"]
```

Sources: [examples/report_utils.py](), [examples/utils.py]().

## Summary

This page has covered the main examples and usage patterns of the ZVT framework, including:

1. Querying and selecting financial data
2. Performing statistical analysis
3. Generating and scheduling reports
4. Collecting data from various sources
5. Developing custom factors
6. Integrating with external systems

These examples provide a foundation for building quantitative finance applications with ZVT. For more detailed information about specific components, refer to the corresponding wiki pages.

---

