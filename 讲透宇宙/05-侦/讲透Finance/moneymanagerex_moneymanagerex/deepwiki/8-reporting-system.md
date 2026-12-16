<!-- source: DeepWiki mcp.deepwiki.com · repo moneymanagerex/moneymanagerex · page 8 Reporting System · fetched 2026-11-12 -->

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/general_report_manager.cpp](src/general_report_manager.cpp)
- [src/general_report_manager.h](src/general_report_manager.h)
- [src/mmreportspanel.cpp](src/mmreportspanel.cpp)
- [src/mmreportspanel.h](src/mmreportspanel.h)
- [src/model/Model_Report.cpp](src/model/Model_Report.cpp)
- [src/model/Model_Report.h](src/model/Model_Report.h)
- [src/reports/reportbase.cpp](src/reports/reportbase.cpp)
- [src/reports/reportbase.h](src/reports/reportbase.h)

</details>



## Purpose and Scope

The Reporting System provides comprehensive financial analysis and visualization capabilities within MoneyManagerEx. This system enables users to view pre-built financial reports and create custom reports using SQL queries, Lua scripting, and HTML templates. All reports are rendered as interactive HTML with optional charts.

For information about displaying reports in the UI, see [Report Display and Configuration](#8.1). For details on creating custom reports, see [Custom Report System](#8.4). For chart generation specifics, see [Chart Generation](#8.5).

## System Architecture

The reporting system consists of two parallel subsystems: built-in reports with fixed logic, and custom reports with user-defined SQL/Lua/HTML processing.

```mermaid
graph TB
    subgraph "Report Display Layer"
        RP["mmReportsPanel<br/>(Panel Container)"]
        Browser["wxWebView<br/>(HTML Renderer)"]
    end
    
    subgraph "Built-in Report System"
        RB["mmPrintableBase<br/>(Base Class)"]
        Cashflow["mmReportCashFlow"]
        CategoryExp["mmReportCategoryExpenses"]
        IncExp["mmReportIncomeExpenses"]
        Summary["mmReportSummaryByDate"]
        Payee["mmReportPayeeExpenses"]
        Stocks["mmReportSummaryStocks"]
        Budget["mmReportBudgetingPerformance"]
    end
    
    subgraph "Custom Report System"
        GRM["mmGeneralReportManager<br/>(Editor Dialog)"]
        ModelReport["Model_Report<br/>(Database Storage)"]
        GenReport["mmGeneralReport<br/>(Report Executor)"]
    end
    
    subgraph "HTML Generation"
        HB["mmHTMLBuilder<br/>(HTML Builder)"]
        Chart["Chart Generation<br/>(ApexCharts)"]
        Template["mm_html_template<br/>(Template Engine)"]
    end
    
    subgraph "Data Sources"
        Models["Data Models<br/>Model_Checking<br/>Model_Account<br/>Model_Category<br/>Model_Budget"]
        DB[("SQLite Database")]
    end
    
    RP -->|displays| Browser
    RP -->|holds| RB
    
    RB -->|generates via| HB
    Cashflow -.->|extends| RB
    CategoryExp -.->|extends| RB
    IncExp -.->|extends| RB
    Summary -.->|extends| RB
    Payee -.->|extends| RB
    Stocks -.->|extends| RB
    Budget -.->|extends| RB
    
    GRM -->|edits| ModelReport
    GRM -->|executes| GenReport
    ModelReport -->|stored in| DB
    GenReport -->|processes via| Template
    
    HB -->|creates| Chart
    Template -->|outputs to| HB
    
    RB -->|queries| Models
    GenReport -->|queries via SQL| DB
    Models -->|access| DB
    
    Browser -->|loads| HB
```

**Sources:** [src/mmreportspanel.h:33-60](), [src/reports/reportbase.h:33-48](), [src/reports/htmlbuilder.h:47-51](), [src/general_report_manager.h:51-66](), [src/model/Model_Report.h:25-32]()

## Report Types

MoneyManagerEx supports two categories of reports, each serving different use cases:

| Category | Implementation | Customizable | Data Access | Use Case |
|----------|---------------|--------------|-------------|----------|
| **Built-in Reports** | C++ classes extending `mmPrintableBase` | Parameters only | Model layer | Standard financial analysis |
| **Custom Reports** | SQL + Lua + HTML in database | Fully editable | Direct SQL | User-defined reporting |

### Built-in Report Types

Built-in reports are hardcoded C++ implementations that query data models and generate HTML output. Each report type has specific parameters for customization.

```mermaid
graph LR
    subgraph "Transaction Reports"
        CF["Cash Flow Reports<br/>Daily/Monthly/Transactions"]
    end
    
    subgraph "Category Reports"
        CE["Category Expenses<br/>Where Money Goes/Comes"]
        CO["Category Over Time<br/>Performance Tracking"]
    end
    
    subgraph "Summary Reports"
        SUM["Account Summaries<br/>Monthly/Yearly Balances"]
        IE["Income vs Expenses<br/>Summary/Monthly"]
    end
    
    subgraph "Specialized Reports"
        PAY["Payee Report"]
        STK["Stock Reports<br/>Summary/Performance"]
        BDG["Budget Reports<br/>Performance/Summary"]
        USG["Usage Report"]
        FC["Forecast Report"]
    end
    
    Base["mmPrintableBase"]
    
    CF -.->|extends| Base
    CE -.->|extends| Base
    CO -.->|extends| Base
    SUM -.->|extends| Base
    IE -.->|extends| Base
    PAY -.->|extends| Base
    STK -.->|extends| Base
    BDG -.->|extends| Base
    USG -.->|extends| Base
    FC -.->|extends| Base
```

**Sources:** [src/reports/cashflow.h:30-68](), [src/reports/categexp.h:29-70](), [src/reports/summary.h:29-67](), [src/reports/incexpenses.h:29-48](), [src/reports/payee.h:28-44](), [src/reports/summarystocks.h:28-47](), [src/reports/budgetingperf.cpp:31-37](), [src/reports/myusage.cpp:25-29]()

#### Report Parameters

Each built-in report declares its configurable parameters via the `setReportParameters()` method:

| Parameter Flag | Control Type | Reports Using It |
|----------------|--------------|------------------|
| `DATE_RANGE` | Start/End date pickers | Most transaction-based reports |
| `SINGLE_DATE` | Single date picker | Specific point-in-time reports |
| `MONTHES` | Month navigation | Category over time |
| `ONLY_YEARS` | Year dropdown | Yearly summaries |
| `BUDGET_DATES` | Budget period selector | Budget performance reports |
| `ACCOUNTS_LIST` | Account filter | Category, income/expense reports |
| `FORWARD_MONTHS` | Future period spinner | Cash flow forecasts |
| `CHART` | Show/Hide chart toggle | Reports with visualizations |

**Sources:** [src/reports/reportbase.cpp:39-66](), [src/mmreportspanel.cpp:282-461]()

## Key Components

### mmReportsPanel - Report Display

`mmReportsPanel` is the primary UI container for displaying reports. It manages the report parameter controls and embeds a `wxWebView` browser for HTML rendering.

**Core Responsibilities:**
- Create and manage parameter controls (date pickers, dropdowns, etc.)
- Execute reports and render HTML output
- Handle user interactions (filter changes, drill-down links)
- Persist report-specific filter settings

**Key Methods:**
- `CreateControls()` - Builds parameter UI based on report's declared parameters
- `saveReportText()` - Executes report and loads HTML into browser
- `OnNewWindow()` - Handles interactive report links (drill-down to transactions)

**Sources:** [src/mmreportspanel.cpp:66-897](), [src/mmreportspanel.h:33-103]()

### mmHTMLBuilder - HTML Generation

`mmHTMLBuilder` provides a fluent API for constructing HTML reports with consistent styling and structure.

```mermaid
graph TB
    Init["init()<br/>Start HTML document"]
    Header["addReportHeader()<br/>Title and metadata"]
    Chart["addChart(GraphData)<br/>ApexCharts visualization"]
    Table["HTML Table Methods<br/>startTable(), addTableCell(), etc."]
    End["end()<br/>Close document"]
    
    Init --> Header
    Header --> Chart
    Chart --> Table
    Table --> End
    
    subgraph "Table Building API"
        Table --> TR["startTableRow()"]
        Table --> TD["addTableCell()"]
        Table --> Money["addMoneyCell()"]
        Table --> Currency["addCurrencyCell()"]
    end
    
    subgraph "Styling"
        Table --> AltRow["startAltTableRow()"]
        Table --> TotalRow["addTotalRow()"]
        Table --> ColorMarker["addColorMarker()"]
    end
```

**Key Features:**
- Sortable tables with `startSortTable()`
- Money/currency formatting with locale-aware precision
- Chart integration via `addChart(GraphData)`
- Responsive CSS grid layout with `addDivContainer()`
- Alternating row colors and total row highlighting

**Sources:** [src/reports/htmlbuilder.cpp:151-748](), [src/reports/htmlbuilder.h:47-125]()

### mmGeneralReportManager - Custom Report Editor

`mmGeneralReportManager` provides a complete IDE for creating and managing custom reports with three editable components: SQL queries, Lua processing scripts, and HTML templates.

**Editor Components:**

| Tab | Language | Purpose | Editor Features |
|-----|----------|---------|----------------|
| SQL | SQL | Database queries | Syntax highlighting, schema browser, test execution |
| Lua | Lua | Record processing | Syntax highlighting, record manipulation API |
| Template | HTML | Output formatting | Syntax highlighting, template variable substitution |
| Description | HTML | Report documentation | Rich text description |

**Workflow:**

```mermaid
stateDiagram-v2
    [*] --> TreeSelection: Select Report
    TreeSelection --> EditSQL: Edit SQL Query
    EditSQL --> TestSQL: Test Query
    TestSQL --> ViewResults: View Test Results
    ViewResults --> GenerateTemplate: Auto-generate Template
    GenerateTemplate --> EditLua: Add Lua Processing
    EditLua --> EditTemplate: Customize Template
    EditTemplate --> Save: Save Report
    Save --> Run: Run Report
    Run --> Output: Display HTML Output
    Output --> [*]
    
    ViewResults --> EditSQL: Refine Query
    Run --> EditSQL: Fix Errors
```

**Sources:** [src/general_report_manager.cpp:278-897](), [src/general_report_manager.h:51-176]()

### Model_Report - Custom Report Storage

`Model_Report` persists custom reports in the database with the following schema:

| Field | Type | Description |
|-------|------|-------------|
| `REPORTID` | INTEGER | Primary key |
| `REPORTNAME` | TEXT | Display name |
| `GROUPNAME` | TEXT | Optional grouping |
| `SQLCONTENT` | TEXT | SQL query with parameter placeholders |
| `LUACONTENT` | TEXT | Lua script for processing |
| `TEMPLATECONTENT` | TEXT | HTML template with variables |
| `DESCRIPTION` | TEXT | HTML documentation |
| `ACTIVE` | INTEGER | Visibility flag (0/1) |

**SQL Parameter Substitution:**

Custom reports support parameter placeholders that are replaced at runtime:

| Placeholder | Control | Example |
|-------------|---------|---------|
| `&begin_date` | Date picker | `'2024-01-01'` |
| `&end_date` | Date picker | `'2024-12-31'` |
| `&single_date` | Date picker | `'2024-06-15'` |
| `&single_time` | Time picker | `'14:30:00'` |
| `&only_years` | Year dropdown | `'2024'` |

**Sources:** [src/model/Model_Report.cpp:52-416](), [src/model/Model_Report.h:25-68](), [src/general_report_manager.cpp:630-648]()

## Report Execution Flow

### Built-in Report Execution

```mermaid
sequenceDiagram
    participant User
    participant mmReportsPanel
    participant Report as mmPrintableBase
    participant HTMLBuilder as mmHTMLBuilder
    participant Models as Data Models
    participant Browser as wxWebView
    
    User->>mmReportsPanel: Change parameters
    mmReportsPanel->>mmReportsPanel: saveReportText()
    mmReportsPanel->>Report: Pass date_range, accounts
    Report->>Models: Query data
    Models-->>Report: Return data structures
    Report->>HTMLBuilder: Build HTML with data
    HTMLBuilder->>HTMLBuilder: Format tables, charts
    HTMLBuilder-->>Report: Return HTML string
    Report-->>mmReportsPanel: Return HTML
    mmReportsPanel->>Browser: LoadURL(virtual file)
    Browser-->>User: Display report
    
    User->>Browser: Click transaction link
    Browser->>mmReportsPanel: OnNewWindow(URL)
    mmReportsPanel->>mmReportsPanel: Parse link (viewtrans:categoryID)
    mmReportsPanel->>Report: Update filter
    Report->>HTMLBuilder: Regenerate with filter
    HTMLBuilder-->>mmReportsPanel: Filtered HTML
    mmReportsPanel->>Browser: LoadURL(updated report)
```

**Sources:** [src/mmreportspanel.cpp:120-173](), [src/reports/reportbase.cpp:68-180]()

### Custom Report Execution

```mermaid
sequenceDiagram
    participant GRM as mmGeneralReportManager
    participant ModelReport as Model_Report
    participant DB as SQLite Database
    participant Lua as LuaGlue Engine
    participant Template as mm_html_template
    participant Browser as wxWebView
    
    GRM->>GRM: OnRun()
    GRM->>ModelReport: get(reportID)
    ModelReport-->>GRM: Report data (SQL/Lua/HTML)
    GRM->>ModelReport: PrepareSQL(sql, params)
    Note over ModelReport: Replace &begin_date, etc.
    ModelReport->>DB: ExecuteQuery(prepared_sql)
    DB-->>ModelReport: ResultSet
    
    loop For each row
        ModelReport->>Lua: invokeFunction("handle_record", record)
        Lua->>Lua: Process/transform record
        Lua-->>ModelReport: Modified record
    end
    
    ModelReport->>Lua: invokeFunction("complete", result)
    Lua-->>ModelReport: Final calculations
    
    ModelReport->>Template: Process(html_template, records, result)
    Template->>Template: Substitute <TMPL_VAR> tags
    Template->>Template: Process <TMPL_LOOP> constructs
    Template-->>ModelReport: Final HTML
    
    ModelReport-->>GRM: HTML output
    GRM->>Browser: LoadURL(html)
    Browser-->>GRM: Display report
```

**Sources:** [src/model/Model_Report.cpp:235-416](), [src/general_report_manager.cpp:769-789]()

## Report Interactivity

Reports support several interactive features through special URL schemes:

| URL Scheme | Purpose | Example | Handler |
|------------|---------|---------|---------|
| `viewtrans:catID:subCatID:payeeID` | Filter transactions by criteria | `viewtrans:5:-1:0` | Sets filter and regenerates report |
| `trxid:transactionID` | Navigate to transaction account | `trxid:12345` | Opens checking panel with transaction selected |
| `trx:transactionID` | Edit transaction inline | `trx:12345` | Opens transaction dialog, refreshes on save |
| `budget:estimate\|actual\|catID\|year\|month` | Edit budget entry | `budget:100.00\|85.50\|5\|2024\|3` | Opens budget entry dialog |
| `attachment:RefType\|refID` | Open attachments | `attachment:Transaction\|12345` | Opens attachment manager |

**Sources:** [src/mmreportspanel.cpp:598-797]()

## Chart Generation

Charts are generated using ApexCharts.js library through the `GraphData` and `GraphSeries` structures:

```mermaid
graph TB
    Data["Report Data"]
    GraphData["GraphData Structure"]
    GraphSeries["GraphSeries Structure"]
    Builder["mmHTMLBuilder::addChart()"]
    JSON["ApexCharts JSON Config"]
    Script["JavaScript in HTML"]
    Chart["Rendered Chart"]
    
    Data -->|structure into| GraphSeries
    GraphSeries -->|add to| GraphData
    GraphData -->|configure type, labels| GraphData
    GraphData -->|pass to| Builder
    Builder -->|generate| JSON
    JSON -->|embed in| Script
    Script -->|renders as| Chart
```

**Supported Chart Types:**

| GraphData::GraphType | ApexCharts Type | Use Case |
|---------------------|-----------------|----------|
| `BAR` | bar | Comparing discrete values |
| `LINE` | line | Trends over categorical data |
| `LINE_DATETIME` | line (datetime x-axis) | Time-series data |
| `PIE` | pie | Part-to-whole relationships |
| `DONUT` | donut | Part-to-whole with emphasis |
| `RADAR` | radar | Multi-dimensional comparison |
| `BARLINE` | mixed bar+line | Combined bar and line series |
| `STACKEDBARLINE` | stacked bar+line | Cumulative bar with line overlay |
| `STACKEDAREA` | area (stacked) | Cumulative area over time |

**Chart Configuration:**

The `addChart()` method generates ApexCharts configuration with:
- Responsive width based on data density
- Dark/light theme support via `mmThemeMetaString()`
- Locale-aware number formatting
- Custom color palettes from `mmThemeMetaColourArray()`
- Interactive tooltips with formatted values
- Disabled animations for performance

**Sources:** [src/reports/htmlbuilder.cpp:577-748](), [src/reports/htmlbuilder.h:30-45]()

## Configuration Persistence

Report-specific settings are persisted in `Model_Infotable` using JSON serialization:

### Filter Settings

For reports with `DATE_RANGE` parameters, filter state is saved:

```json
{
  "FILTER_ID": 1,
  "FILTER_NAME": "Last 30 Days",
  "FILTER_DATE": "Last 30 Days",
  "FILTER_DATE_BEGIN": "2024-01-01",
  "FILTER_DATE_END": "2024-01-31"
}
```

**Storage Keys:**
- `CHECK_FILTER_ALL` - Shared filter for all reports (default)
- `REPORT_FILTER_DEDICATED_{reportID}` - Per-report filter (when enabled)

### Report Settings

Each built-in report stores its parameter values:

```json
{
  "REPORTID": 5,
  "CHART": 0,
  "DATESELECTION": 201,
  "ACCOUNTS": 0,
  "FORWARDMONTHS": 12
}
```

Settings include:
- Account selection (`ACCOUNTS`)
- Date range selection (`DATESELECTION`)
- Chart visibility (`CHART`)
- Forward months for forecasts (`FORWARDMONTHS`)

**Sources:** [src/mmreportspanel.cpp:187-262](), [src/reports/reportbase.cpp:68-140]()

## Database Schema for Custom Reports

Custom reports are stored in `REPORT_V1` table with the following indexing strategy:

```mermaid
erDiagram
    REPORT_V1 {
        INTEGER REPORTID PK
        TEXT REPORTNAME "Indexed, not unique"
        TEXT GROUPNAME "For organization"
        TEXT SQLCONTENT "Query with placeholders"
        TEXT LUACONTENT "Processing script"
        TEXT TEMPLATECONTENT "HTML template"
        TEXT DESCRIPTION "Documentation"
        INTEGER ACTIVE "Visibility flag"
    }
```

**Import/Export Format:**

Reports can be exported as `.grm` or `.zip` files containing:
- `report.sql` - SQL query
- `report.lua` - Lua script (optional)
- `report.htt` - HTML template
- `readme.txt` or `readme.html` - Description

**Sources:** [src/model/Model_Report.cpp:52-78](), [src/general_report_manager.cpp:655-729]()

## Report Template System

Custom reports use a template engine that supports variables and loops:

### Template Variables

| Syntax | Description | Example |
|--------|-------------|---------|
| `<TMPL_VAR NAME>` | Simple variable substitution | `<TMPL_VAR REPORTNAME>` |
| `<TMPL_VAR TODAY>` | Current date | Automatically provided |
| `<TMPL_VAR DECIMAL_POINT>` | Locale decimal separator | From base currency |
| `<TMPL_VAR GROUP_SEPARATOR>` | Locale thousands separator | From base currency |
| `<TMPL_VAR PFX_SYMBOL>` | Currency prefix | From base currency |
| `<TMPL_VAR SFX_SYMBOL>` | Currency suffix | From base currency |

### Template Loops

```html
<TMPL_LOOP NAME=CONTENTS>
    <tr>
        <td><TMPL_VAR COLUMN1></td>
        <td><TMPL_VAR COLUMN2></td>
    </tr>
</TMPL_LOOP>
```

The `CONTENTS` loop iterates over all result rows, with each SQL column available as a template variable.

### Lua Record Processing

Lua scripts can manipulate records and compute aggregates:

```lua
local total_balance = 0

function handle_record(record)
    -- Process each row
    total_balance = total_balance + record:get('VALUE')
    record:set('FORMATTED', string.format("%.2f", record:get('VALUE')))
end

function complete(result)
    -- Set final results
    result:set('TOTAL_BALANCE', total_balance)
end
```

**Record API:**
- `record:get(column_name)` - Retrieve column value as string
- `record:set(column_name, value)` - Set/add column value

**Sources:** [src/model/Model_Report.cpp:271-416](), [src/general_report_manager.cpp:75-161]()

---

