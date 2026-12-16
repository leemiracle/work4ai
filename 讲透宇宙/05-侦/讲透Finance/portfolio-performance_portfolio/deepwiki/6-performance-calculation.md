<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 6 Performance Calculation · fetched 2026-11-12 -->

# Performance Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java](name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java)
- [name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml](name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java)

</details>



This page explains the performance calculation system in Portfolio Performance, including how investment returns are calculated, what metrics are provided, and how different methodologies affect the results. The performance calculation system provides various metrics to evaluate the performance of portfolios and track returns over specified time periods.

For information about data import mechanisms, see [Data Import](#5). For information about quote data retrieval from online sources, see [Quote Data Retrieval](#7).

## 1. Overview of Performance Calculation

The performance calculation system in Portfolio Performance provides detailed analysis of investment performance by tracking changes in valuation over a specified time period. It breaks down performance into various components such as capital gains, income, and costs.

The performance calculation is based on a snapshot approach, where the application compares the state of a portfolio at two points in time, and analyzes all transactions that occurred during that period to determine various performance categories. The system supports both time-weighted and money-weighted (IRR) performance metrics.

```mermaid
flowchart TD
    subgraph "Performance Calculation Flow"
        A["User selects time period"] --> B["Create snapshot at start date"]
        B --> C["Create snapshot at end date"]
        C --> D["Calculate transactions during period"]
        D --> E["Categorize performance components"]
        E --> F["Calculate IRR"]
        F --> G["Display performance metrics"]
    end
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:42-180](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java:1-162](). [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:87-207]().

## 2. Core Components

The performance calculation system consists of several key components that work together to analyze portfolio performance:

```mermaid
classDiagram
    class ClientPerformanceSnapshot {
        -Client client
        -CurrencyConverter converter
        -Interval period
        -ClientSnapshot snapshotStart
        -ClientSnapshot snapshotEnd
        -boolean useFifo
        +calculate()
        +getPerformanceIRR()
        +getAbsoluteDelta()
        +getValue(CategoryType)
    }
    
    class Category {
        -String label
        -String sign
        -Money valuation
        -List~Position~ positions
    }
    
    class Position {
        -String label
        -Security security
        -Money value
        -Money forexGain
        +getValue()
        +getForexGain()
    }
    
    class CategoryType {
        <<enumeration>>
        INITIAL_VALUE
        CAPITAL_GAINS
        REALIZED_CAPITAL_GAINS
        EARNINGS
        FEES
        TAXES
        CURRENCY_GAINS
        TRANSFERS
        FINAL_VALUE
    }
    
    ClientPerformanceSnapshot -- Category : contains
    Category -- Position : contains
    ClientPerformanceSnapshot -- CategoryType : uses
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:42-690](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java:21-161]().

## 3. Performance Categories

Performance calculation in Portfolio Performance classifies results into several distinct categories, helping users understand the different components of their returns:

### 3.1 Primary Performance Categories

The performance calculation system breaks down the performance into the following categories:

| Category | Description |
|----------|-------------|
| Initial Value | The value of all assets at the start of the selected period |
| Capital Gains | Unrealized price appreciation/depreciation of held securities |
| Realized Capital Gains | Gains/losses from securities sold during the period |
| Earnings | Dividends, interest, and other income received |
| Fees | Transaction fees, account fees, and other costs |
| Taxes | Taxes paid on transactions and income |
| Currency Gains | Gains/losses from changes in exchange rates |
| Transfers | Net deposits/withdrawals during the period |
| Final Value | The value of all assets at the end of the selected period |

```mermaid
flowchart LR
    subgraph "Performance Components"
        IV["Initial Value"] --> |"+"| RCG["Realized Capital Gains"]
        RCG --> |"+"| CG["Capital Gains"]
        CG --> |"+"| E["Earnings"]
        E --> |"-"| F["Fees"]
        F --> |"-"| T["Taxes"]
        T --> |"+"| Curr["Currency Gains"]
        Curr --> |"+"| Tr["Transfers"]
        Tr --> |"="| FV["Final Value"]
    end
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:161-187](). [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:334-376]().

### 3.2 Calculation of Each Category

#### Initial and Final Values

The system creates snapshots of the client's assets at the start and end dates, calculating the total monetary value of all securities and cash accounts.

```
Initial Value = Value of all assets on start date
Final Value = Value of all assets on end date
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:332-351]().

#### Capital Gains

The system calculates both realized and unrealized capital gains:

- **Unrealized Capital Gains**: Price appreciation of currently held securities
- **Realized Capital Gains**: Profits or losses from securities sold during the period

Capital gains can be calculated using either FIFO (First-In-First-Out) or Moving Average methods, which affects how the cost basis is determined.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:370-414]().

#### Earnings

This includes dividends, interest, and other types of income:

```
Earnings = Dividends + Interest + Other Income
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-568]().

#### Fees and Taxes

Fees include transaction fees, account fees, and other costs. Taxes include capital gains taxes, dividend taxes, etc.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-596]().

#### Currency Gains

For investments in foreign currencies, the system calculates gains or losses due to exchange rate fluctuations.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:599-689]().

## 4. Performance Metrics

Portfolio Performance provides several metrics to evaluate performance:

### 4.1 Absolute Performance

The absolute performance is the total change in value, adjusted for cash flows:

```
Absolute Delta = Final Value - Initial Value - Transfers
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:263-287]().

### 4.2 Internal Rate of Return (IRR)

The IRR is a money-weighted performance measure that calculates the annualized return, taking into account the timing and amount of cash flows:

```mermaid
flowchart LR
    subgraph "IRR Calculation"
        A["Collect all cash flows\nwith dates"] --> B["Add initial value\nas negative cash flow"]
        B --> C["Add final value\nas positive cash flow"]
        C --> D["Apply IRR algorithm"]
        D --> E["Return annualized IRR"]
    end
```

The IRR is calculated using a numerical algorithm that finds the discount rate at which the net present value of all cash flows equals zero.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java:1-161](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:353]().

### 4.3 Tax and Fee Metrics

Portfolio Performance also calculates metrics related to taxes and fees:

- **Portfolio Tax Rate**: The ratio of taxes paid to gross returns
- **Portfolio Fee Rate**: The ratio of fees paid to gross returns

These metrics help users understand the impact of taxes and fees on their overall performance.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:296-328]().

## 5. Capital Gains Calculation Methods

Portfolio Performance supports two methods for calculating capital gains:

### 5.1 FIFO Method (First-In-First-Out)

In the FIFO method, it's assumed that securities bought first are sold first. This affects the cost basis used for calculating capital gains:

```
Cost Basis = Purchase Price of Oldest Holdings
```

When securities are sold, the cost basis is determined from the oldest shares in the portfolio.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:364-382]().

### 5.2 Moving Average Method

In the Moving Average method, the cost basis is the weighted average cost of all shares held:

```
Cost Basis = Average Purchase Price of All Holdings
```

This method smooths out the cost basis over time as new purchases are made.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:389-402]().

### 5.3 Method Selection

Users can choose which method to use through the performance view's configuration:

```mermaid
flowchart TD
    A["User selects capital gains method"] --> B{"FIFO selected?"}
    B -->|Yes| C["Calculate capital gains\nusing FIFO method"]
    B -->|No| D["Calculate capital gains\nusing Moving Average method"]
    C --> E["Display capital gains\nin performance view"]
    D --> E
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:134-162]().

## 6. Currency Handling

Portfolio Performance handles investments in multiple currencies, calculating both the performance in each currency and the impacts of currency exchange rate fluctuations:

### 6.1 Currency Conversion

The system uses a `CurrencyConverter` to convert monetary amounts from one currency to another using historical exchange rates:

```mermaid
flowchart LR
    A["Transaction in\nforeign currency"] --> B["Currency Converter"]
    B --> C["Exchange Rate Provider"]
    C --> D["Historical\nExchange Rates"]
    D --> E["Converted amount\nin base currency"]
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java:1-71](). [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java:1-61]().

### 6.2 Currency Gains Calculation

Portfolio Performance calculates currency gains or losses for investments in foreign currencies:

```
Currency Gain = (Current Exchange Rate - Purchase Exchange Rate) * Investment Amount
```

This allows users to separate performance due to security price changes from performance due to currency fluctuations.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:599-689]().

## 7. UI Components for Performance Analysis

The performance view in Portfolio Performance provides several tabs and components for analyzing performance:

### 7.1 Performance View Structure

```mermaid
flowchart TD
    subgraph "Performance View"
        A["Performance Calculation Tab"] --> B["Assets at Start Tab"]
        B --> C["Assets at End Tab"]
        C --> D["Earnings Tab"]
        D --> E["Earnings by Account Tab"]
        E --> F["Taxes Tab"]
        F --> G["Fees Tab"]
    end
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:215-228]().

### 7.2 Performance Calculation UI

The main performance calculation tab displays a hierarchical tree of performance categories and their values:

| Category | Value | Forex Gains |
|----------|-------|-------------|
| Initial Value | X | - |
| Capital Gains | Y | Z |
| ... | ... | ... |
| Final Value | A | - |

This allows users to drill down into each category to see the individual positions contributing to that category.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:264-429]().

### 7.3 Transaction Views

The earnings, taxes, and fees tabs display the individual transactions contributing to each category, allowing users to see the detailed breakdown of their performance.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:463-778]().

## 8. Integration with Other Components

The performance calculation system integrates with other components of Portfolio Performance:

### 8.1 Portfolio and Account Integration

The performance calculation uses data from portfolios and accounts to calculate performance metrics. It analyzes transactions in both portfolios and accounts to determine the different performance categories.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:435-535]().

### 8.2 Price Data Integration

The system uses security price data to calculate security values at the start and end dates, as well as for calculating capital gains.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java:1-144]().

### 8.3 Transaction Analysis

The performance calculation analyzes transactions during the specified period to determine earnings, fees, taxes, and other performance components.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-596]().

## 9. Configuration Options

Portfolio Performance provides several configuration options for performance calculation:

### 9.1 Time Period Selection

Users can select the time period for performance analysis, including custom date ranges.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:144-162]().

### 9.2 Pre-Tax or Post-Tax Analysis

Users can choose to view performance with or without considering taxes, allowing for pre-tax or post-tax analysis.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:134-143]().

### 9.3 Capital Gains Method

As mentioned earlier, users can choose between FIFO and Moving Average methods for capital gains calculation.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:144-162]().

## 10. Summary

The performance calculation system in Portfolio Performance provides a comprehensive framework for analyzing investment performance. It breaks down performance into various categories, calculates different performance metrics, and supports multiple calculation methods and configurations.

Key features include:
- Detailed categorization of performance components
- Support for both FIFO and Moving Average cost basis methods
- Currency conversion and forex gain calculation
- IRR (money-weighted) performance metric
- Pre-tax and post-tax analysis options

This system allows users to gain deep insights into their investment performance and understand the factors contributing to their returns.

---

