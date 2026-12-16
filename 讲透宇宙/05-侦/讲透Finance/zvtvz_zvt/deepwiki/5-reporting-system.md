<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 5 Reporting System · fetched 2026-11-12 -->

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/domain.png](docs/imgs/domain.png)
- [docs/imgs/pytest.jpg](docs/imgs/pytest.jpg)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/reports/subscriber_emails.json](examples/reports/subscriber_emails.json)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [tests/recorders/eastmoney/test_meta_recorder.py](tests/recorders/eastmoney/test_meta_recorder.py)

</details>



The ZVT Reporting System is designed to automatically generate and distribute financial market insights based on data analysis. It provides mechanisms to identify significant market movements, top-performing securities, and other actionable insights, then deliver these reports to users through various channels like email and financial platforms. This forms a critical component of the ZVT framework's output layer, converting raw data and analysis into actionable information.

## Architecture Overview

The Reporting System serves as a bridge between ZVT's analysis capabilities and end users. It sits on top of the data and analysis layers, consuming their outputs to produce meaningful reports.

### Reporting System Architecture

```mermaid
flowchart TD
    subgraph "Data Sources"
        Data[("SQLite Database")]
    end

    subgraph "Analysis Components"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end

    subgraph "Report Generation"
        RTargets["report_targets()"]
        RTopEntities["report_top_entities()"]
        InformUtil["inform()"]
    end

    subgraph "Distribution Channels"
        Email["EmailInformer"]
        Eastmoney["Eastmoney Groups"]
    end

    Data --> Factors
    Data --> Selectors
    Data --> Stats
    
    Factors --> RTargets
    Selectors --> RTargets
    Stats --> RTopEntities
    
    RTargets --> InformUtil
    RTopEntities --> InformUtil
    
    InformUtil --> Email
    InformUtil --> Eastmoney
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295]()

## Core Components

### Report Generation Functions

The reporting system is built around three primary functions that work together to generate and distribute reports:

```mermaid
flowchart LR
    subgraph "Core Functions"
        direction TB
        inform["inform()"] --> |"Formats and sends\nreport content"| dist
        report_targets["report_targets()"] --> |"Uses factors to\nidentify targets"| inform
        report_top_entities["report_top_entities()"] --> |"Finds top performers\nby statistics"| inform
        
        subgraph dist["Distribution Methods"]
            email["Email"]
            eastmoney["Eastmoney Groups"]
        end
    end
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295]()

#### inform()

The `inform()` function is the central message formatting and distribution component. It takes entity data, formats it according to specified parameters, and sends it through configured channels.

Key features:
- Groups stocks by tag or topic
- Formats messages with entity names and codes
- Distributes to email and Eastmoney platforms
- Handles errors gracefully

Sources: [examples/report_utils.py:23-119]()

#### report_targets()

The `report_targets()` function uses the Factor System to identify trading targets and generate reports:

```
report_targets(
    factor_cls: Type[Factor],  # The factor class used to identify targets
    entity_provider,           # Data provider for entity information
    data_provider,             # Data provider for market data
    title,                     # Report title
    entity_type="stock",       # Type of entity (stock, stockhk, etc.)
    informer: EmailInformer,   # Distribution channel
    em_group=None,             # Eastmoney group name
    ...                        # Additional parameters
)
```

This function:
1. Gets the latest market data
2. Applies filters (volume, turnover, etc.)
3. Creates and applies the specified factor
4. Gets targets identified by the factor
5. Calls `inform()` to distribute the report

Sources: [examples/report_utils.py:122-225]()

#### report_top_entities()

The `report_top_entities()` function uses statistical analysis to identify top-performing entities:

```
report_top_entities(
    entity_provider,           # Data provider for entity information
    data_provider,             # Data provider for market data
    periods=None,              # Time periods to analyze
    ignore_new_stock=True,     # Whether to ignore newly listed stocks
    ignore_st=True,            # Whether to ignore ST stocks (special treatment)
    entity_type="stock",       # Type of entity
    top_count=30,              # Number of top entities to return
    turnover_threshold=100000000,  # Minimum turnover requirement
    ...                        # Additional parameters
)
```

This function:
1. Gets the latest market data
2. Calls `get_top_performance_entities_by_periods()` to identify top performers
3. Optionally includes limit-up stocks
4. Calls `inform()` to distribute the report

Sources: [examples/report_utils.py:228-295]()

### Distribution Channels

The reporting system supports two primary distribution channels:

1. **Email**: Uses the `EmailInformer` class to send reports via email to subscribers
2. **Eastmoney Groups**: Uses the `add_to_eastmoney()` function to share reports to Eastmoney platform groups

#### Email Distribution

The email distribution is configured by:
- Email username and credentials in ZVT configuration
- Subscriber list in JSON format

Sources: [examples/reports/subscriber_emails.json:1-4]()

#### Eastmoney Integration

Reports can be shared to Eastmoney Groups through the `add_to_eastmoney()` function, which organizes entities by groups and shares them to the platform.

Sources: [examples/report_utils.py:87-99]()

## Report Types

The reporting system can generate several types of reports:

### Top Performance Reports

Reports on the best-performing entities (stocks, blocks, etc.) over various time periods:

- Short-term top performers
- Medium-term top performers 
- Industry and concept leaders

```mermaid
flowchart TD
    TopStats["get_top_performance_entities_by_periods()"] --> |"Identifies top performers"| Report["Top Performance Report"]
    Report --> Short["Short-term Top Stocks"]
    Report --> Medium["Medium-term Top Stocks"]
    Report --> Industry["Top Industries"]
    Report --> Concept["Top Concepts"]
```

Sources: [examples/reports/report_tops.py:21-54](), [examples/reports/report_tops.py:72-116]()

### Volume Up Reports

Reports on stocks that have broken through important moving averages with increased volume:

- Volume up small-cap stocks
- Volume up large-cap stocks
- Hong Kong stocks with volume breakouts

Sources: [examples/reports/report_vol_up.py:21-51](), [examples/reports/report_vol_up.py:54-74]()

### Bull Reports

Reports focused on identifying bullish stocks and market trends based on technical indicators.

### Core Company Reports

Reports providing fundamental analysis of core companies based on factors like financial performance, valuation metrics, etc.

## Scheduling and Automation

The reporting system uses `BackgroundScheduler` from the APScheduler library to automate the generation and distribution of reports at specified times:

```python
# Schedule top stocks report on weekdays at 17:00
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Report generation code
```

Sources: [examples/reports/report_tops.py:21-21](), [examples/reports/report_vol_up.py:21-21]()

## Integration with Other ZVT Systems

The Reporting System integrates with several other systems in the ZVT framework:

```mermaid
flowchart TD
    subgraph "Data System"
        DB[("SQLite Database")]
        DataAPI["Data API"]
    end
    
    subgraph "Analysis System"
        Factors["Factor System"]
        Selectors["Stock Selection"]
        Stats["Performance Statistics"]
    end
    
    subgraph "Tagging System"
        Tags["Stock Tags"]
        Topics["Hot Topics"]
    end
    
    subgraph "Reporting System"
        RTargets["report_targets()"]
        RTopEntities["report_top_entities()"]
        Inform["inform()"]
        Distribution["Distribution Channels"]
    end
    
    DB --> DataAPI
    DataAPI --> Factors
    DataAPI --> Selectors
    DataAPI --> Stats
    
    Factors --> RTargets
    Selectors --> RTargets
    Stats --> RTopEntities
    
    Tags --> Inform
    Topics --> Inform
    
    RTargets --> Inform
    RTopEntities --> Inform
    Inform --> Distribution
```

Sources: [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295](), [examples/report_utils.py:23-119]()

### Data System Integration

The Reporting System queries data from the ZVT Data System using:
- `get_latest_kdata_date()` - To get the latest available data date
- `get_entities()` - To retrieve entity information
- `query_data()` - To fetch specific data points

Sources: [src/zvt/contract/api.py:573-652](), [src/zvt/api/kdata.py:41-52]()

### Analysis System Integration

The Reporting System leverages the Analysis System through:
- Using factors to identify trading targets
- Utilizing stock selectors to filter entities
- Employing statistical functions to measure performance

Sources: [src/zvt/api/stats.py:62-161](), [src/zvt/api/stats.py:431-525]()

### Tagging System Integration

The Reporting System uses the Tagging System to:
- Group stocks by tags in reports
- Organize stocks by topics for more meaningful insights

Sources: [examples/report_utils.py:61-83](), [examples/utils.py:37-137]()

## Usage Examples

### Basic Usage Example

To generate and send a report on top-performing stocks:

```python
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities

# Create an email informer
email_informer = EmailInformer()

# Generate and send a report on top-performing stocks
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=[*range(1, 15)],  # Analyze performance over 1-15 days
    ignore_new_stock=True,
    ignore_st=True,
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    informer=email_informer,
    title="Top Performing Stocks",
    em_group="Top Stocks"
)
```

### Scheduled Report Example

To schedule automated reports:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities

# Create scheduler
sched = BackgroundScheduler()

# Create email informer
email_informer = EmailInformer()

# Schedule daily report at 17:00 on weekdays
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def daily_top_stocks_report():
    report_top_entities(
        entity_type="stock",
        entity_provider="em",
        data_provider="em",
        periods=[*range(1, 15)],
        top_count=30,
        informer=email_informer,
        title="Daily Top Stocks"
    )

# Start the scheduler
sched.start()
```

## Summary

The ZVT Reporting System transforms data and analysis into actionable insights through automated report generation and distribution. It integrates with other systems in the ZVT framework to provide comprehensive market analysis and trading signals to users through email and financial platforms. The system is highly customizable, allowing users to create various types of reports based on different criteria and distribute them through multiple channels.

---

