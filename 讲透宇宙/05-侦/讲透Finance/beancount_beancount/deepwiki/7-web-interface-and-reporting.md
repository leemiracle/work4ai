<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/beancount · page 7 Web Interface and Reporting · fetched 2026-11-12 -->

# Web Interface and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dir-locals.el](.dir-locals.el)
- [CHANGES](CHANGES)
- [COPYING](COPYING)
- [Makefile](Makefile)
- [README.rst](README.rst)
- [TODO](TODO)
- [index.html](index.html)

</details>



## Purpose and Scope

This document describes Beancount's capabilities for visualizing financial data through web interfaces and generating reports. It covers both historical tools that were part of the Beancount core and current recommended approaches.

Note that as of Beancount 2.3.0 (July 2020), the built-in web interface (`bean-web`) and reporting tool (`bean-report`) have been deprecated in favor of Fava (for web interface) and `bean-query` (for reporting). This document covers both the historical tools and current recommended approaches.

For information about the query system that powers many reports, see [Query System](#5).

## System Overview

Beancount provides multiple ways to visualize and analyze financial data, from command-line reporting tools to interactive web interfaces. These components sit at the end of the data processing pipeline, after parsing, validation, and booking.

```mermaid
flowchart TD
    subgraph "Core Processing"
        input["Beancount Files"] --> parser["Parser"]
        parser --> entries["Entries"]
        entries --> plugins["Apply Plugins"]
        plugins --> validate["Validation"]
        validate --> final["Final Entries"]
    end
    
    subgraph "Visualization & Reporting"
        final --> query["Query System (bean-query)"]
        final --> fava["Fava Web Interface"]
        final --> export["Export Functions"]
        
        query --> customReports["Custom Reports"]
        query --> stdReports["Standard Reports"]
        
        export --> csv["CSV Export"]
        export --> sheets["Google Sheets"]
    end
```

Sources: The diagram is based on the high-level system architecture provided in the input.

## Historical Web Interface (bean-web)

Beancount originally included a built-in web interface (bean-web) that provided basic visualization capabilities for Beancount data. This tool served as a simple way to browse transactions, accounts, and generate reports from a web browser.

```mermaid
flowchart TD
    subgraph "bean-web Architecture"
        beanweb["bean-web Command"] --> server["Web Server"]
        server --> templates["HTML Templates"]
        server --> |"/income"|incomeHandler["Income Statement Handler"]
        server --> |"/balance"|balanceHandler["Balance Sheet Handler"]
        server --> |"/journal"|journalHandler["Journal Handler"]
        server --> |"/holdings"|holdingsHandler["Holdings Handler"]
        server --> |"/source"|sourceHandler["Source File Handler"]
        
        incomeHandler --> render["Render Results"]
        balanceHandler --> render
        journalHandler --> render
        holdingsHandler --> render
        sourceHandler --> render
        
        render --> html["HTML Response"]
    end
```

Sources: The structure is inferred from references to bean-web in the CHANGES file.

### Deprecation Notice

As noted in the CHANGES file, `bean-web` has been removed from Beancount v3:

```
2020-07-05
 - Removed bean-web and bean-bake (for v3). Use Fava instead.
 - Moved beancount.web.scrape to beancount.utils.scrape in preparation of 
   removing beancount.web.
```

Users are now recommended to use Fava, a more feature-rich web interface for Beancount files.

## Historical Reporting System (bean-report)

Prior to version 2.3.0, Beancount included a reporting tool called `bean-report` that could generate various standard reports from command-line.

### Report Types

The historical `bean-report` tool supported various report types:

| Report Type | Description |
|-------------|-------------|
| balance sheet | A snapshot of assets, liabilities, and equity |
| income statement | Summary of income and expenses over a period |
| cash flow | Analysis of cash inflows and outflows |
| holdings | Current investment positions |
| net worth | Total assets minus liabilities over time |
| journal | Transaction ledger view |

### Deprecation Notice

As noted in the CHANGES file, `bean-report` has also been removed:

```
2020-07-05
 - Removed bean-report and all associated codes. Use bean-query instead (or Fava).
```

## Current Approach: Bean-Query

The current recommended approach for generating reports from the command-line is to use `bean-query`, which provides a SQL-like interface to query Beancount data.

```mermaid
flowchart TD
    subgraph "bean-query System"
        beanquery["bean-query Command"] --> parser["SQL Parser"]
        parser --> executor["Query Executor"]
        executor --> |"Tables: entries, postings, etc."|tables["Data Tables"]
        executor --> |"Functions: sum(), account(), etc."|functions["SQL Functions"]
        tables --> results["Query Results"]
        functions --> results
        results --> formatter["Result Formatter"]
        formatter --> output["Formatted Output"]
    end
```

Sources: This is based on the information about the query system from the high-level architecture diagrams.

### Example Queries

Bean-query allows for flexible, customized reports using SQL-like syntax. For example:

1. Income Statement:
```
SELECT account, sum(position) 
WHERE account ~ 'Income:' OR account ~ 'Expenses:' 
GROUP BY account 
ORDER BY account;
```

2. Balance Sheet:
```
SELECT account, sum(position) 
WHERE account ~ 'Assets:' OR account ~ 'Liabilities:' 
GROUP BY account 
ORDER BY account;
```

3. Portfolio Holdings:
```
SELECT account, currency, sum(position) 
WHERE account ~ 'Assets:.*Invest' 
GROUP BY account, currency 
ORDER BY account, currency;
```

### Output Formats

Bean-query can output results in various formats:

- Text (default)
- CSV
- HTML
- XML

## Fava: The Recommended Web Interface

Fava is now the recommended web interface for Beancount. It's a separate project but tightly integrated with Beancount.

```mermaid
flowchart TD
    subgraph "Fava Architecture"
        favaCmd["fava Command"] --> favaServer["Fava Web Server"]
        favaServer --> beancount["Beancount Library"]
        favaServer --> flaskApp["Flask Application"]
        flaskApp --> |"/"|dashboardRoute["Dashboard"]
        flaskApp --> |"/income_statement/"|incomeRoute["Income Statement"]
        flaskApp --> |"/balance_sheet/"|balanceRoute["Balance Sheet"]
        flaskApp --> |"/holdings/"|holdingsRoute["Holdings"]
        flaskApp --> |"/editor/"|editorRoute["File Editor"]
        flaskApp --> |"/query/"|queryRoute["Query Interface"]
        
        dashboardRoute --> renderer["Renderer"]
        incomeRoute --> renderer
        balanceRoute --> renderer
        holdingsRoute --> renderer
        editorRoute --> renderer
        queryRoute --> renderer
        
        renderer --> htmlResp["HTML Response"]
    end
```

Sources: This is based on general knowledge of Fava as the recommended alternative to bean-web.

### Key Features of Fava

Fava offers numerous advantages over the historical bean-web:

| Feature | Description |
|---------|-------------|
| Interactive interface | Dynamic, browser-based UI with charts and visualizations |
| Account trees | Hierarchical view of accounts with expandable/collapsible sections |
| Editor | Built-in editor for Beancount files with syntax highlighting |
| Query interface | Web interface to the bean-query functionality |
| Charts | Visual representations of income, expenses, net worth over time |
| Multiple themes | User-selectable display themes |
| Better rendering | Improved display of complex transactions |
| File management | Handle multiple Beancount files |

### Using Fava

To use Fava, you need to install it separately from Beancount:

1. Install Fava: `pip install fava`
2. Run Fava: `fava your-beancount-file.bean`
3. Open a web browser and navigate to `http://localhost:5000`

## Data Export Capabilities

Beancount provides several ways to export data for use in other tools:

```mermaid
flowchart TD
    subgraph "Data Export System"
        entries["Beancount Entries"] --> exportFunc["Export Functions"]
        
        exportFunc --> csvExport["CSV Export"]
        exportFunc --> spreadsheet["Google Sheets Export"]
        exportFunc --> ledgerExport["Ledger Export"]
        exportFunc --> hledgerExport["hledger Export"]
        
        spreadsheet --> googleAPI["Google Sheets API"]
        googleAPI --> sheetDoc["Google Sheet Document"]
        
        csvExport --> csvFile["CSV File"]
        ledgerExport --> ledgerFile["Ledger File"]
        hledgerExport --> hledgerFile["hledger File"]
    end
```

Sources: Information about export capabilities from TODO file, lines 124-145.

### Export to Google Sheets

Beancount includes functionality to export holdings to Google Sheets, which is particularly useful for:

- Portfolio tracking with intra-day updates
- Creating custom visualizations
- Sharing financial data with others
- Integrating with other financial tools

The export script is located in `beancount.projects.export` as mentioned in the CHANGES file (line 661-664).

### Export to Other Formats

In addition to Google Sheets, Beancount can export data to:

- CSV files
- Excel (XLS) files
- Ledger format
- hledger format

## Generating Custom Reports

Beyond the standard reports, Beancount allows creating custom reports through:

1. The bean-query SQL-like interface
2. Writing Python scripts using the Beancount API
3. Using Fava's query interface

### Python API Example

Users can create custom reports by writing Python scripts that use the Beancount API:

```python
from beancount import loader
from beancount.query import query

# Load the Beancount file
entries, errors, options_map = loader.load_file('example.beancount')

# Execute a query
sql_query = """
SELECT account, sum(position) 
WHERE account ~ 'Expenses:' 
GROUP BY account 
ORDER BY sum_position DESC;
"""
rtypes, rrows = query.run_query(entries, options_map, sql_query)

# Process and display the results
for row in rrows:
    print(row)
```

## Summary

Beancount's reporting and visualization system has evolved from built-in tools (bean-web, bean-report) to a more modular approach using bean-query for reporting and Fava for web visualization. This change has enhanced flexibility and improved the user experience while maintaining the core strengths of Beancount's data model.

The current recommended approach is:
- Use bean-query for command-line reports and data extraction
- Use Fava for web-based visualization and interaction
- Use export functions for integration with external tools like Google Sheets

These tools provide powerful ways to analyze and visualize financial data stored in Beancount, making it easier to gain insights and make financial decisions.

---

