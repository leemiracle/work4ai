<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page Bull Reports · fetched 2026-11-12 -->

# Bull Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/requirements.txt](examples/requirements.txt)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)

</details>



## Purpose and Scope
Bull Reports is a specialized reporting module in the ZVT (Zhou Variable Trading) system that automatically identifies and reports on stocks and market sectors (blocks) exhibiting bullish technical patterns. These reports help investors identify potential uptrend opportunities in the Chinese markets based on technical analysis factors.

The module serves to:
1. Identify stocks and market sectors showing bullish patterns
2. Generate regular reports on these opportunities 
3. Distribute reports via email and the Eastmoney platform
4. Focus specifically on medium and large-cap stocks with sufficient liquidity

This documentation covers the implementation, configuration, and execution of the Bull Reports system. For information about other types of reports in ZVT, see [Top Performance Reports](#5.4.1) and [Core Company Reports](#5.4.3).

Sources: [examples/reports/report_bull.py]()

## Implementation Components

### Key Files and Classes

- **report_bull.py**: The main script defining the report generation logic
- **BullAndUpFactor**: Technical factor class that identifies bullish patterns
- **report_targets()**: Utility function that generates reports
- **BackgroundScheduler**: Schedules the report generation
- **EmailInformer**: Delivers reports via email

### Bull Reports Architecture

```mermaid
flowchart TD
    subgraph "Data Collection"
        EMProvider["em Provider"]
        KData["Stock/Block KData"]
        EntityInfo["Entity Information"]
    end
    
    subgraph "Analysis"
        BullAndUpFactor["BullAndUpFactor"]
        Selector["get_middle_and_big_stock()"]
    end
    
    subgraph "Report Generation"
        ReportBull["report_bull()"]
        ReportTargets["report_targets()"]
    end
    
    subgraph "Report Delivery"
        EmailInformer["EmailInformer"]
        EMGroup["Eastmoney 'bull股票' Group"]
    end
    
    EMProvider --> KData
    EMProvider --> EntityInfo
    
    KData --> BullAndUpFactor
    EntityInfo --> Selector
    
    BullAndUpFactor --> ReportTargets
    Selector --> ReportBull
    
    ReportBull --> ReportTargets
    ReportTargets --> EmailInformer
    ReportTargets --> EMGroup
```

Sources: [examples/reports/report_bull.py](), [examples/factors/tech_factor.py]()

### Report Generation Process

```mermaid
sequenceDiagram
    participant Scheduler as "BackgroundScheduler"
    participant ReportBull as "report_bull()"
    participant KDataAPI as "get_latest_kdata_date()"
    participant Selector as "get_middle_and_big_stock()"
    participant ReportTargets as "report_targets()"
    participant BullFactorClass as "BullAndUpFactor"
    participant Email as "EmailInformer"
    participant EMGroup as "Eastmoney Group"
    
    Note over Scheduler: Triggers at 18:00 on weekdays
    
    Scheduler->>ReportBull: Execute scheduled job
    ReportBull->>KDataAPI: Get latest market data date
    Note right of KDataAPI: Uses entity_type="stock", adjust_type=AdjustType.hfq, provider="em"
    
    ReportBull->>Selector: Get medium/large-cap stocks
    Note right of Selector: Uses timestamp=target_date
    
    ReportBull->>ReportTargets: Generate stock report
    ReportTargets->>BullFactorClass: Analyze with BullAndUpFactor
    ReportTargets->>Email: Send via EmailInformer
    ReportTargets->>EMGroup: Post to "bull股票" group
    
    ReportBull->>ReportTargets: Generate block/sector report
    ReportTargets->>BullFactorClass: Analyze with BullAndUpFactor
    ReportTargets->>Email: Send via EmailInformer
    ReportTargets->>EMGroup: Post to "bull股票" group
```

Sources: [examples/reports/report_bull.py:20-55]()

## Configuration

### Stock Report Configuration
The configuration for stock analysis specifies which stocks are included and the criteria for identifying bullish patterns:

```python
report_targets(
    factor_cls=BullAndUpFactor,
    entity_provider="em",
    data_provider="em",
    title="bull股票",
    entity_type="stock",
    informer=email_informer,
    em_group="bull股票",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.hfq,
    start_timestamp="2019-01-01",
    turnover_threshold=300000000,
    turnover_rate_threshold=0.02,
    entity_ids=entity_ids,
)
```

Source: [examples/reports/report_bull.py:25-40]()

### Block/Sector Report Configuration
Similar configuration is used for market sectors, with different thresholds for trading volume:

```python
report_targets(
    factor_cls=BullAndUpFactor,
    entity_provider="em",
    data_provider="em",
    title="bull板块",
    entity_type="block",
    informer=email_informer,
    em_group="bull股票",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.qfq,
    start_timestamp="2019-01-01",
    turnover_threshold=10000000000,
    turnover_rate_threshold=0.02,
)
```

Source: [examples/reports/report_bull.py:41-55]()

### Configuration Parameters
The key parameters controlling Bull Reports behavior:

| Parameter | Description |
|-----------|-------------|
| `factor_cls` | The factor class used for analysis (BullAndUpFactor) |
| `entity_provider` | The data provider for entity information (em = Eastmoney) |
| `data_provider` | The data provider for market data (em = Eastmoney) |
| `title` | The title of the generated report |
| `entity_type` | The type of entity to analyze (stock or block) |
| `informer` | The mechanism for delivering reports (EmailInformer) |
| `em_group` | The Eastmoney group to post reports to |
| `em_group_over_write` | Whether to overwrite existing posts or append |
| `filter_by_volume` | Whether to filter entities by trading volume |
| `adjust_type` | The price adjustment type (hfq or qfq) |
| `start_timestamp` | The starting date for analysis |
| `turnover_threshold` | The minimum trading volume threshold |
| `turnover_rate_threshold` | The minimum turnover rate threshold |
| `entity_ids` | The specific entities to analyze (if provided) |

Sources: [examples/reports/report_bull.py:25-55]()

## Scheduling
Bull Reports uses the APScheduler library to schedule report generation at specific times:

```python
sched = BackgroundScheduler()

@sched.scheduled_job("cron", hour=18, minute=0, day_of_week="mon-fri")
def report_bull():
    # Report generation logic
```

Source: [examples/reports/report_bull.py:16-21]()

The reports are generated every weekday at 18:00 (6 PM), typically after market close. This ensures that the analysis is performed using the most recent trading day's data.

Sources: [examples/reports/report_bull.py:16-21](), [examples/requirements.txt:2]()

## Report Delivery
The generated reports are delivered through two channels:

1. **Email**: Reports are sent via the `EmailInformer` class to subscribed users
2. **Eastmoney Group**: Reports are posted to the "bull股票" group on the Eastmoney platform, with new reports appended to existing content

The report delivery is handled by the `report_targets` function, which takes an `informer` parameter (the `EmailInformer` instance) and Eastmoney group parameters (`em_group` and `em_group_over_write`).

Sources: [examples/reports/report_bull.py:17](), [examples/reports/report_bull.py:31-33](), [examples/reports/report_bull.py:47-49]()

## Running the Reporter
The Bull Reports script can be executed in two ways:

1. **Direct execution**: Running the script directly triggers an immediate report generation
2. **Scheduled execution**: Starting the scheduler and letting it run in the background

```python
if __name__ == "__main__":
    init_log("report_bull.log")
    
    # Generate reports immediately
    report_bull()
    
    # Start scheduler for regular reports
    sched.start()
    sched._thread.join()
```

Source: [examples/reports/report_bull.py:58-65]()

When executed as a standalone script, it first initializes logging to "report_bull.log", immediately generates reports by calling `report_bull()`, and then starts the scheduler to handle future automated report generation.

---

