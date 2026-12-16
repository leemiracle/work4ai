<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · extra page Core Company Reports · fetched 2026-11-12 -->

# Core Company Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)

</details>



This document details the Core Company Reports module in ZVT, which identifies fundamentally strong companies based on a set of financial criteria and generates reports for distribution to subscribers. The focus is on selecting "core assets" (核心资产) - companies with solid fundamentals that represent potential long-term investment opportunities.

For information about other report types, see [Top Performance Reports](#5.4.1) or [Bull Reports](#5.4.2).

## Overview

The Core Company Reports subsystem runs as a scheduled task that selects companies with strong fundamental indicators, creates a formatted report, and distributes it via email and the Eastmoney platform. It leverages the Fundamental Selection system to identify companies meeting predefined financial criteria.

```mermaid
flowchart TB
    subgraph "Data Sources"
        stock["Stock Data"]
        financial["Financial Data"]
        actor["Institutional Holdings"]
    end

    subgraph "Core Company Reporting System"
        selector["FundamentalSelector"]
        report_function["report_core_company()"]
        formatter["stocks_with_info()"]
    end

    subgraph "Distribution Channels"
        email_informer["EmailInformer"]
        eastmoney["Eastmoney Groups"]
    end

    stock --> selector
    financial --> selector
    selector --> report_function
    actor --> formatter
    report_function --> formatter
    formatter --> email_informer
    formatter --> eastmoney
```

Sources: [examples/reports/report_core_compay.py:24-74]()</a>, [examples/reports/__init__.py:73-104]()

## Implementation Details

### Report Generator

The core functionality is implemented in the `report_core_company()` function which:

1. Initializes the `FundamentalSelector` with a start date and current date range
2. Runs the selector to identify companies meeting fundamental criteria
3. Retrieves the long targets (companies to potentially invest in)
4. Adds selected stocks to an Eastmoney group named "core"
5. Enriches stock data with institutional holding information
6. Formats and distributes the report via email

```mermaid
sequenceDiagram
    participant Scheduler as "Background Scheduler"
    participant Generator as "report_core_company()"
    participant Selector as "FundamentalSelector"
    participant DB as "Database"
    participant Formatter as "stocks_with_info()"
    participant Eastmoney as "Eastmoney Platform"
    participant Email as "Email System"

    Scheduler->>Generator: Schedule (Saturday 16:00)
    Generator->>Selector: Initialize(2016-01-01, current_date)
    Selector->>DB: Query financial data
    DB-->>Selector: Return financial data
    Selector->>Selector: Apply selection criteria
    Selector-->>Generator: Return long targets
    Generator->>DB: Get stock entities
    DB-->>Generator: Return stock details
    Generator->>Eastmoney: Add stocks to "core" group
    Generator->>Formatter: Enrich stock data
    Formatter->>DB: Query institutional holdings
    DB-->>Formatter: Return holdings data
    Formatter-->>Generator: Return formatted stock info
    Generator->>Email: Send report to subscribers
```

Sources: [examples/reports/report_core_compay.py:24-74]()

### Scheduler Configuration

The Core Company Reports are generated weekly on Saturdays at 16:00 using APScheduler's cron system:

```python
@sched.scheduled_job("cron", hour=16, minute=0, day_of_week="6")
def report_core_company():
    # Implementation details...
```

Sources: [examples/reports/report_core_compay.py:23-24]()

### Stock Information Enrichment

The `stocks_with_info()` function enriches the basic stock information with institutional holdings data:

1. For each stock, it retrieves the latest fund (raised_fund) holdings data
2. It also retrieves QFII (Qualified Foreign Institutional Investor) holdings data
3. Formats this information including:
   - Number of institutions holding the stock
   - Percentage of total holdings
   - Changes in holdings ratio

This provides valuable context about institutional interest in the selected companies.

```mermaid
flowchart LR
    subgraph "Input"
        stocks["List[Stock]"]
    end
    
    subgraph "Processing"
        iteration["For each stock:"]
        query_fund["Query fund holdings"]
        query_qfii["Query QFII holdings"]
        format["Format information"]
    end
    
    subgraph "Output"
        infos["List of formatted strings"]
    end
    
    stocks --> iteration
    iteration --> query_fund
    iteration --> query_qfii
    query_fund --> format
    query_qfii --> format
    format --> infos
```

Sources: [examples/reports/__init__.py:73-104]()

## Database Interactions

The Core Company Reports system interacts with the following database entities:

1. **Stock**: Basic stock information (code, name)
2. **StockActorSummary**: Institutional holding information
   - Fund (raised_fund) holdings
   - QFII holdings

It queries these entities using the ZVT data query API to build comprehensive reports.

## Distribution System

Reports are distributed through two channels:

1. **Email**: Sent to subscribers retrieved from a JSON configuration file
2. **Eastmoney Platform**: Selected stocks are added to a group named "core"

### Email Format

The email format includes:
- Subject: "{date} 核心资产选股结果" (Core asset stock selection results for {date})
- Body: List of stocks with their code, name, and institutional holding information

### Error Handling

The system includes robust error handling:
- Retries up to 10 times with 3-minute intervals between attempts
- Sends error notifications to the administrator email specified in configuration
- Logs errors for debugging purposes

Sources: [examples/reports/report_core_compay.py:66-73]()

## Usage

The Core Company Reports system runs automatically when scheduled, but can also be run manually:

```python
# Initialize logging
init_log("report_core_company.log")

# Run the report generation
report_core_company()

# Start the scheduler (for continuous operation)
sched.start()
```

Sources: [examples/reports/report_core_compay.py:76-83]()

## Integration with Other Systems

Core Company Reports integrates with:

1. **Analysis System**: Uses `FundamentalSelector` from the factor system to identify stocks (see [Factor System](#3.1))
2. **Data System**: Retrieves stock and financial data from the database
3. **Informer System**: Utilizes `EmailInformer` for sending reports and `add_to_eastmoney` for sharing on the Eastmoney platform

This report type is part of the broader reporting ecosystem in ZVT that helps users identify investment opportunities using different methodologies.

---

