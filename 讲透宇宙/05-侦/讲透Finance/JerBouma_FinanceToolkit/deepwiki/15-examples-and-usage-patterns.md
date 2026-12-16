<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceToolkit · page 15 Examples and Usage Patterns · fetched 2026-11-12 -->

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Finance Toolkit - 0. README Examples.ipynb](examples/Finance Toolkit - 0. README Examples.ipynb)
- [examples/Finance Toolkit - 1. Getting Started.ipynb](examples/Finance Toolkit - 1. Getting Started.ipynb)
- [examples/Finance Toolkit - 10. Fixed Income Module.ipynb](examples/Finance Toolkit - 10. Fixed Income Module.ipynb)
- [examples/Finance Toolkit - 11. Portfolio Module.ipynb](examples/Finance Toolkit - 11. Portfolio Module.ipynb)
- [examples/Finance Toolkit - 2. Discovery Module.ipynb](examples/Finance Toolkit - 2. Discovery Module.ipynb)
- [examples/Finance Toolkit - 3. Ratios Module.ipynb](examples/Finance Toolkit - 3. Ratios Module.ipynb)
- [examples/Finance Toolkit - 4. Models Module.ipynb](examples/Finance Toolkit - 4. Models Module.ipynb)
- [examples/Finance Toolkit - 5. Options Module.ipynb](examples/Finance Toolkit - 5. Options Module.ipynb)
- [examples/Finance Toolkit - 6. Technicals Module.ipynb](examples/Finance Toolkit - 6. Technicals Module.ipynb)
- [examples/Finance Toolkit - 7. Risk Module.ipynb](examples/Finance Toolkit - 7. Risk Module.ipynb)
- [examples/Finance Toolkit - 8. Performance Module.ipynb](examples/Finance Toolkit - 8. Performance Module.ipynb)
- [examples/Finance Toolkit - 9. Economics Module.ipynb](examples/Finance Toolkit - 9. Economics Module.ipynb)
- [examples/Finance Toolkit - Using External Datasets.ipynb](examples/Finance Toolkit - Using External Datasets.ipynb)

</details>



This page demonstrates the five primary user interaction patterns supported by the FinanceToolkit, ranging from basic company analysis to advanced custom data integration. Each pattern is illustrated with practical examples from the included Jupyter notebooks.

## Overview of Interaction Patterns

The FinanceToolkit supports five distinct usage patterns, each designed for different analysis scenarios:

**Pattern Flow Overview**

```mermaid
graph TB
    User["User/Analyst"]
    
    subgraph P1["Pattern 1: Company Analysis"]
        T1["Toolkit(tickers, api_key)"]
        T1 --> D1["Auto-fetch Data"]
        D1 --> M1["Access Module Properties"]
        M1 --> A1["ratios, models, options<br/>technicals, risk, performance"]
    end
    
    subgraph P2["Pattern 2: Market Research"]
        I2["Discovery(api_key)"]
        I2a["Economics(start_date)"]
        I2 --> S2["search_instruments()<br/>get_stock_screener()"]
        I2a --> E2["get_gdp()<br/>get_unemployment_rate()"]
    end
    
    subgraph P3["Pattern 3: Bond Analysis"]
        FI["FixedIncome(start_date)"]
        FI --> B3["get_treasury_yield()<br/>get_ice_bofa_indices()"]
    end
    
    subgraph P4["Pattern 4: Portfolio Management"]
        P4a["Portfolio(portfolio_file)"]
        P4a --> L4["Read Excel/CSV"]
        L4 --> IT4["Create Internal Toolkit"]
        IT4 --> PM4["Portfolio Metrics"]
    end
    
    subgraph P5["Pattern 5: Custom Analysis"]
        C5["Direct Function Calls"]
        C5 --> CD5["Provide Custom DataFrames"]
        CD5 --> R5["Run Calculations"]
    end
    
    User --> P1
    User --> P2
    User --> P3
    User --> P4
    User --> P5
```

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88](), [examples/Finance Toolkit - 2. Discovery Module.ipynb:86-87](), [examples/Finance Toolkit - 9. Economics Module.ipynb:86-87](), [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:82-83](), [examples/Finance Toolkit - 11. Portfolio Module.ipynb:103-104]()

## Pattern 1: Company Analysis

The primary usage pattern involves initializing the `Toolkit` class with ticker symbols and an API key. This pattern automatically fetches and caches historical data and financial statements. For a step-by-step guide, see [Getting Started Examples](#15.1).

**Pattern 1 Architecture**

```mermaid
graph LR
    Init["Toolkit(__init__)"] --> Config["tickers<br/>api_key<br/>start_date<br/>quarterly"]
    Config --> Fetch["Multi-threaded Data Fetch"]
    Fetch --> Cache["_historical_data<br/>_income_statement<br/>_balance_sheet_statement<br/>_cash_flow_statement"]
    Cache --> Props["Module Properties"]
    
    Props --> Ratios["ratios property"]
    Props --> Models["models property"]
    Props --> Options["options property"]
    Props --> Tech["technicals property"]
    Props --> Risk["risk property"]
    Props --> Perf["performance property"]
    Props --> FI["fixedincome property"]
    Props --> Econ["economics property"]
    
    Ratios --> R1["collect_profitability_ratios()"]
    Ratios --> R2["get_return_on_equity()"]
    Models --> M1["get_dupont_analysis()"]
    Options --> O1["get_black_scholes_model()"]
```

Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88](), [examples/Finance Toolkit - 0. README Examples.ipynb:154-186]()

### Basic Initialization
Initialization requires tickers and an API key. The toolkit defaults to daily historical data and annual financial statements unless `quarterly=True` is specified [examples/Finance Toolkit - 1. Getting Started.ipynb:67-68]().

Example:
```python
companies = Toolkit(["AAPL", "MSFT"], api_key=API_KEY, start_date="2005-01-01")
```
Sources: [examples/Finance Toolkit - 1. Getting Started.ipynb:85-88]()

## Pattern 2: Market Research

Pattern 2 uses standalone modules that operate independently of the `Toolkit` class. These modules - `Discovery` and `Economics` - do not require ticker symbols at initialization.

### Discovery Module Pattern
The `Discovery` class is used for finding instruments, screening stocks, and retrieving market lists [examples/Finance Toolkit - 2. Discovery Module.ipynb:68-69]().

```python
discovery = Discovery(api_key=API_KEY)
stocks = discovery.get_stock_list()
```
Sources: [examples/Finance Toolkit - 2. Discovery Module.ipynb:86-94]()

### Economics Module Pattern
The `Economics` class provides macroeconomic indicators like GDP and Inflation for 60+ countries [examples/Finance Toolkit - 9. Economics Module.ipynb:69-95]().

```python
economics = Economics(start_date="2015-01-01")
gdp_growth = economics.get_gdp_growth()
```
Sources: [examples/Finance Toolkit - 9. Economics Module.ipynb:86-95]()

## Pattern 3: Bond Analysis

Pattern 3 focuses on fixed income analysis using the `FixedIncome` standalone module. It supports bond statistics calculations and market data retrieval from sources like ICE BofA and the Fed [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:65-66]().

**Fixed Income Interaction**
```mermaid
graph TD
    FI["FixedIncome(start_date)"]
    FI --> BondStats["collect_bond_statistics()"]
    FI --> Yields["get_ice_bofa_effective_yield()"]
    FI --> Duration["get_macaulay_duration()"]
```

Sources: [examples/Finance Toolkit - 10. Fixed Income Module.ipynb:139-147](), [examples/Finance Toolkit - 0. README Examples.ipynb:183]()

## Pattern 4: Portfolio Management

Pattern 4 involves transaction-based analysis using the `Portfolio` class. It reads from a template (XLSX/CSV) and generates an internal `Toolkit` instance for weighted calculations [examples/Finance Toolkit - 11. Portfolio Module.ipynb:67-69]().

**Portfolio Data Requirements**
The template requires six specific columns: `Date`, `Identifier`, `Currency`, `Volume`, `Price`, and `Costs` [examples/Finance Toolkit - 11. Portfolio Module.ipynb:113-118]().

```python
portfolio = Portfolio(api_key=API_KEY, benchmark_ticker="^GSPC")
overview = portfolio.get_portfolio_overview(view='performance')
```
Sources: [examples/Finance Toolkit - 11. Portfolio Module.ipynb:103-138]()

## Pattern 5: Custom Analysis

Pattern 5 enables direct use of calculation functions with external data sources, bypassing the automatic acquisition layer. This is ideal for integrating with platforms like OpenBB or custom DataFrames. For implementation details, see [External Data Integration](#15.3).

**Custom Data Flow**
```mermaid
graph LR
    UserDF["User DataFrame"] --> Match["Format Match"]
    Match --> FTFunc["FinanceToolkit Function<br/>(Direct Call)"]
    FTFunc --> Result["Calculation Result"]
```

Sources: [examples/Finance Toolkit - Using External Datasets.ipynb]()

---

### Detailed Examples
- **[Getting Started Examples](#15.1)**: Basic setup, lazy loading, and caching.
- **[Advanced Module Usage](#15.2)**: Deep dives into Ratios, Models, Risk, and Technicals.
- **[External Data Integration](#15.3)**: Using custom DataFrames and external APIs.

---

