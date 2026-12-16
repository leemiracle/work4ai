<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page Top Performance Reports · fetched 2026-11-12 -->

# Top Performance Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



## Purpose and Scope

Top Performance Reports in ZVT provide automated identification and reporting of top-performing financial instruments based on various metrics and time periods. These reports help traders and analysts quickly identify market leaders across different categories such as stocks (A-shares), Hong Kong stocks, and market sectors. This page documents the components, workflow, and customization options for generating and distributing top performance reports.

For reports focusing on bullish market trends, see [Bull Reports](#5.4.2). For reports analyzing core companies based on fundamentals, see [Core Company Reports](#5.4.3).

## Report Types

ZVT supports several types of top performance reports:

| Report Type | Description | Time Periods | Default Output |
|-------------|-------------|--------------|----------------|
| Short-term Top Stocks | Stocks with best performance over short periods | 1-15 days | Email + Eastmoney group "短期最强" |
| Medium-term Top Stocks | Stocks with best performance over medium periods | 30-50+ days | Email + Eastmoney group "中期最强" |
| Top Industries | Industry sectors with best performance | 2-30 days | Email + Eastmoney group "最强行业" |
| Top Concepts | Concept sectors with best performance | 2-30 days | Email + Eastmoney group "最强概念" |
| Volume Breakout Stocks | Stocks breaking through MA lines with high volume | Variable | Email + Eastmoney group "年线股票" |
| Hong Kong Top Stocks | Top Hong Kong stocks by performance | Short/medium term | Email + Various Eastmoney groups |

Sources: 
- [examples/reports/report_tops.py:22-169]()
- [examples/reports/report_vol_up.py:21-74]()

## Report Generation Workflow

### Top Performance Report Generation Flow

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        KData[("Stock/Index\nPrice Data")]
        EntityInfo[("Entity\nInformation")]
        TradeCalendar[("Trading\nCalendar")]
    end

    subgraph "Selection Process"
        GetEntities["get_entity_ids_by_filter()"]
        GetTopPerformance["get_top_performance_entities_by_periods()"]
        GetLimitUp["get_limit_up_stocks()"]
        FilterByVolume["get_top_volume_entities()"]
    end

    subgraph "Report Generation"
        ReportTopEntities["report_top_entities()"]
        GetTopStocks["get_top_stocks()"]
        Inform["inform()"]
    end
    
    subgraph "Distribution"
        Email["EmailInformer"]
        EastmoneyGroups["Eastmoney Groups"]
        TagGrouping["Group by Tag"]
    end

    KData --> GetTopPerformance
    EntityInfo --> GetEntities
    TradeCalendar --> GetTopPerformance
    
    GetEntities --> GetTopPerformance
    FilterByVolume --> GetTopPerformance
    
    GetTopPerformance --> ReportTopEntities
    GetLimitUp --> ReportTopEntities
    
    ReportTopEntities --> Inform
    GetTopStocks --> Inform
    
    Inform --> Email
    Inform --> EastmoneyGroups
    Inform --> TagGrouping
    TagGrouping --> EastmoneyGroups
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/report_utils.py:228-295]()
- [src/zvt/api/stats.py:62-160]()

### Key Components in Report Generation

```mermaid
classDiagram
    class TopType {
        <<enum>>
        positive
        negative
    }
    
    class WindowMethod {
        <<enum>>
        change
        avg
        sum
    }
    
    class EmailInformer {
        send_message()
    }
    
    class TopEntitiesAPI {
        get_top_performance_entities_by_periods()
        get_top_performance_entities()
        get_top_entities()
        get_top_volume_entities()
    }
    
    class ReportUtils {
        report_top_entities()
        report_targets()
        inform()
    }
    
    class ScheduledReports {
        report_top_stocks()
        report_top_blocks()
        report_top_stockhks()
        report_vol_up_stocks()
    }
    
    TopEntitiesAPI --> TopType
    TopEntitiesAPI --> WindowMethod
    ReportUtils --> TopEntitiesAPI
    ReportUtils --> EmailInformer
    ScheduledReports --> ReportUtils
```

Sources:
- [src/zvt/api/stats.py:28-601]()
- [examples/report_utils.py:23-295]()
- [examples/reports/report_tops.py:21-182]()

## Selection Criteria and Parameters

Top performance reports use sophisticated metrics and filters to identify leading financial instruments:

### Performance Metrics

1. **Price Change Percentage**: Primary metric for determining top performance
2. **Volume**: Used for filtering or as a primary metric for volume-related reports
3. **Turnover Rate**: Used as a filter to ensure adequate trading activity
4. **Market Capitalization**: Used for categorizing stocks (e.g., small vs. large cap)

### Filtering Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `periods` | Time periods to evaluate | `[*range(1, 15)]` for short-term, `[30, 50]` for mid-term |
| `top_count` | Number of top entities to select | 10-30 |
| `turnover_threshold` | Minimum trading volume | 100,000,000 for A-shares |
| `turnover_rate_threshold` | Minimum turnover rate | 0.01-0.02 |
| `ignore_new_stock` | Exclude newly listed stocks | `True` for medium/long term |
| `ignore_st` | Exclude Special Treatment stocks | `True` |
| `return_type` | Performance direction (TopType) | `TopType.positive` or `TopType.negative` |

Sources:
- [src/zvt/api/stats.py:62-160]()
- [examples/reports/report_tops.py:121-155]()
- [examples/report_utils.py:228-295]()

## Report Distribution Process

### Distribution Channels and Grouping

```mermaid
flowchart TD
    subgraph "Report Generation"
        ReportTopEntities["report_top_entities()"]
        ReportTargets["report_targets()"]
    end
    
    subgraph "Message Formatting"
        Inform["inform()"]
        GroupByTag["group_stocks_by_tag()"]
        GroupByTopic["msg_group_stocks_by_topic()"]
    end
    
    subgraph "Distribution Channels"
        SendEmail["EmailInformer.send_message()"]
        AddToEastmoney["add_to_eastmoney()"]
    end
    
    subgraph "Recipient Organization"
        MainLine["Main line stocks\n(主线)"]
        StrongShortTerm["Short-term\nleaders\n(短期最强)"]
        StrongMidTerm["Medium-term\nleaders\n(中期最强)"]
        StrongIndustry["Strong\nindustries\n(最强行业)"]
        StrongConcept["Strong\nconcepts\n(最强概念)"]
        Others["Other\ncategories"]
    end
    
    ReportTopEntities --> Inform
    ReportTargets --> Inform
    
    Inform --> GroupByTag
    Inform --> GroupByTopic
    Inform --> SendEmail
    
    GroupByTag --> AddToEastmoney
    GroupByTopic --> SendEmail
    
    AddToEastmoney --> MainLine
    AddToEastmoney --> StrongShortTerm
    AddToEastmoney --> StrongMidTerm
    AddToEastmoney --> StrongIndustry
    AddToEastmoney --> StrongConcept
    AddToEastmoney --> Others
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/tag_utils.py]() (referenced in report_utils.py)
- [examples/utils.py:118-137]()
- [zvt/informer/inform_utils.py]() (referenced in report_utils.py)

## Scheduled Execution

Top performance reports are automatically generated on a schedule using the `apscheduler` library. The schedule is configured as follows:

| Report | Schedule | Configuration |
|--------|----------|---------------|
| Top Stocks | Mon-Fri at 17:00 | `@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")` |
| Top Industry/Concept | Mon-Fri at 17:30 | `@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri")` |
| Top HK Stocks | Mon-Fri at 17:30 | `@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri")` |
| Volume Breakout | Mon-Fri at 17:00 | `@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")` |

The scheduler runs as a background process that executes these jobs at the specified times.

Sources:
- [examples/reports/report_tops.py:21-120]()
- [examples/reports/report_vol_up.py:21-51]()

## Implementation Details

### Core Statistical Functions

The top performance reports rely on several key statistical functions:

1. `get_top_performance_entities_by_periods()`: Identifies top performers across multiple time periods
   - Combines results from different time windows
   - Filters by trading volume and turnover rate
   - Returns entity IDs for top performers

2. `get_top_performance_entities()`: Identifies top performers for a specific time period
   - Uses `get_top_entities()` with a focus on price change

3. `get_top_entities()`: General purpose function for finding top entities
   - Supports different metrics (close price, turnover, etc.)
   - Supports different calculation methods (change, average, sum)
   - Can return both positive and negative top performers

These functions are used by the report generation functions to create the lists of top-performing entities.

Sources:
- [src/zvt/api/stats.py:62-160]()
- [src/zvt/api/stats.py:163-225]()
- [src/zvt/api/stats.py:431-525]()

### Report Generation Functions

Two main functions handle the report generation:

1. `report_top_entities()`: For reports based on historical performance
   - Takes parameters for entity type, providers, time periods, and filters
   - Uses statistical functions to identify top performers
   - Sends results to the informer

2. `report_targets()`: For reports based on factor analysis
   - Takes a factor class as input
   - Uses the factor to identify target entities
   - Sends results to the informer

Both functions ultimately use the `inform()` function to distribute the results.

Sources:
- [examples/report_utils.py:228-295]()
- [examples/report_utils.py:122-225]()
- [examples/report_utils.py:23-119]()

## Customization

Users can customize top performance reports in several ways:

1. **Time Periods**: Modify the `periods` parameter to analyze different time horizons
2. **Selection Count**: Adjust `top_count` to get more or fewer results
3. **Filtering Criteria**: Modify turnover thresholds, cap requirements, and other filters
4. **Distribution Groups**: Change the Eastmoney group names and overwrite settings
5. **Report Scheduling**: Modify the scheduled job timing
6. **Custom Reports**: Create new report types by combining existing functions with different parameters

Example for creating a custom top performance report:

```python
from examples.report_utils import report_top_entities
from zvt.api.stats import TopType
from zvt.informer import EmailInformer

# Create a custom report for top small-cap stocks
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=[7, 14, 21],  # Look at 7, 14, and 21-day performance
    ignore_new_stock=False,
    ignore_st=True,
    adjust_type=None,
    top_count=15,  # Get top 15 stocks
    turnover_threshold=50000000,  # Lower threshold for small caps
    turnover_rate_threshold=0.03,  # Higher turnover rate for more activity
    informer=EmailInformer(),
    em_group="Small Cap Leaders",
    title="Small Cap Leaders",
    em_group_over_write=True,
    return_type=TopType.positive,
)
```

Sources:
- [examples/reports/report_tops.py:22-169]()
- [examples/reports/report_vol_up.py:21-74]()
- [examples/report_utils.py:228-295]()

## Integration with Other ZVT Systems

Top Performance Reports integrate with several other components of the ZVT system:

```mermaid
flowchart TB
    subgraph "Data System"
        DataAPI["ZVT Data API"]
        KDATA["KData System"]
        Entity["Entity System"]
    end
    
    subgraph "Analysis System"
        Factor["Factor System"]
        Selector["Stock Selection"]
        PerformanceStats["Performance Statistics"]
    end
    
    subgraph "Tagging System"
        StockTags["Stock Tags"]
        StockPools["Stock Pools"]
    end
    
    subgraph "Reporting System"
        TopPerformance["Top Performance\nReports"]
        BullReports["Bull Reports"]
        CoreCompany["Core Company\nReports"]
    end
    
    subgraph "Distribution System"
        Email["Email Informer"]
        Eastmoney["Eastmoney Groups"]
    end
    
    DataAPI --> KDATA
    DataAPI --> Entity
    
    KDATA --> PerformanceStats
    Entity --> Selector
    
    PerformanceStats --> TopPerformance
    Selector --> TopPerformance
    Factor --> TopPerformance
    
    StockTags --> TopPerformance
    
    TopPerformance --> Email
    TopPerformance --> Eastmoney
    
    TopPerformance -.-> BullReports
    TopPerformance -.-> CoreCompany
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/reports/report_tops.py:22-169]()
- [src/zvt/api/stats.py:62-160]()

### Key Interactions

1. **Data System**: Top performance reports use the ZVT data API to access entity information and kdata (price data).

2. **Analysis System**: 
   - Uses the performance statistics module to calculate entity performance
   - Can use factors for more complex selection criteria
   - Uses selectors to filter entities based on various criteria

3. **Tagging System**:
   - Uses tags to group reported entities
   - May filter entities based on tags

4. **Distribution System**:
   - Sends reports via email using the EmailInformer
   - Organizes entities into Eastmoney groups for easy access

5. **Reporting System**:
   - Shares infrastructure with other report types
   - May provide input to other report types

Sources:
- [examples/report_utils.py:23-119]()
- [src/zvt/api/stats.py:62-160]()
- [examples/utils.py:118-137]()

## Usage Examples

### Running Top Performance Reports

To run all top performance reports:

```python
from examples.reports.report_tops import report_top_stocks, report_top_blocks, report_top_stockhks
from zvt import init_log

init_log("report_tops.log")

# Run individual reports
report_top_stocks()
report_top_blocks()
report_top_stockhks()
```

### Setting Up Scheduled Reporting

To schedule top performance reports:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from examples.reports.report_tops import report_top_stocks, report_top_blocks, report_top_stockhks
from zvt import init_log

init_log("report_tops.log")

sched = BackgroundScheduler()

# Add jobs to scheduler
sched.add_job(report_top_stocks, 'cron', hour=17, minute=0, day_of_week='mon-fri')
sched.add_job(report_top_blocks, 'cron', hour=17, minute=30, day_of_week='mon-fri')
sched.add_job(report_top_stockhks, 'cron', hour=17, minute=30, day_of_week='mon-fri')

# Start the scheduler
sched.start()
```

Sources:
- [examples/reports/report_tops.py:175-184]()
- [examples/reports/report_vol_up.py:77-84]()

## Conclusion

The Top Performance Reports in ZVT provide a systematic way to identify and track market leaders across different asset classes and time periods. By combining statistical analysis with automated reporting and distribution, these reports help traders and analysts maintain awareness of market opportunities and trends.

The modular design allows for customization to meet specific analytical needs, while integration with other ZVT systems provides context and enriches the value of the reports.

---

