<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 4 Financial Analysis Tools · fetched 2026-11-12 -->

# Financial Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/data_source/sec_utils.py](finrobot/data_source/sec_utils.py)
- [finrobot/functional/analyzer.py](finrobot/functional/analyzer.py)
- [finrobot/functional/charting.py](finrobot/functional/charting.py)
- [finrobot/functional/coding.py](finrobot/functional/coding.py)
- [finrobot/functional/quantitative.py](finrobot/functional/quantitative.py)
- [finrobot/functional/reportlab.py](finrobot/functional/reportlab.py)
- [finrobot/functional/text.py](finrobot/functional/text.py)
- [test_module.py](test_module.py)

</details>



This page documents the financial analysis capabilities in the FinRobot platform. The tools described here transform raw financial data into actionable insights through sophisticated analysis, visualization, and reporting mechanisms.

## Overview

FinRobot provides a comprehensive suite of financial analysis tools designed to process, analyze, and visualize financial data. These tools form a crucial layer in the platform's architecture, bridging raw data sources and higher-level agent-based applications.

The platform distinguishes between core functional utilities for general analysis and the specialized `finrobot_equity` engine for high-fidelity research.

```mermaid
graph TD
    subgraph "Financial Analysis Tools (Core & Equity)"
        RA["Report Analysis\n(ReportAnalysisUtils)"]
        RL["Report Generation\n(ReportLabUtils)"]
        CG["Chart Generation\n(MplFinanceUtils, ReportChartUtils)"]
        BT["Backtesting\n(BackTraderUtils)"]
        EQ["Equity Engine\n(finrobot_equity)"]
    end

    subgraph "Data Sources"
        DS["YFinanceUtils, SECUtils, FMPUtils"]
    end

    subgraph "Outputs"
        PDF["PDF Reports"]
        CHARTS["Financial Charts"]
        BTR["Backtesting Results"]
    end

    DS --> RA
    DS --> CG
    DS --> BT
    DS --> EQ
    
    RA --> RL
    CG --> RL
    CG --> CHARTS
    EQ --> PDF
    
    RL --> PDF
    BT --> BTR
```

Sources: [finrobot/functional/analyzer.py](), [finrobot/functional/reportlab.py](), [finrobot/functional/charting.py](), [finrobot/functional/quantitative.py]()

## Report Analysis

The `ReportAnalysisUtils` class provides methods for analyzing financial data from various sources, particularly focusing on SEC filings, income statements, balance sheets, and other financial documents. It prepares structured prompts and instructions for LLMs to interpret financial data.

### Key Analysis Methods

| Method | Purpose | Primary Inputs |
|--------|---------|----------------|
| `analyze_income_stmt` | Analyzes income statements with YoY comparisons | Ticker, fiscal year [finrobot/functional/analyzer.py:24-60]() |
| `analyze_balance_sheet` | Examines assets, liabilities, and equity structure | Ticker, fiscal year [finrobot/functional/analyzer.py:62-89]() |
| `analyze_cash_flow` | Evaluates operational, investing, and financing activities | Ticker, fiscal year [finrobot/functional/analyzer.py:91-118]() |
| `analyze_segment_stmt` | Creates segment-level performance analysis | Ticker, fiscal year [finrobot/functional/analyzer.py:120-155]() |
| `get_risk_assessment` | Summarizes top risks from 10-K reports | Ticker, fiscal year [finrobot/functional/analyzer.py:214-245]() |
| `get_competitors_analysis` | Compares financial metrics against competitors | Ticker, competitor list [finrobot/functional/analyzer.py:247-302]() |
| `analyze_business_highlights` | Extracts performance highlights per business line | Ticker, fiscal year [finrobot/functional/analyzer.py:304-338]() |
| `analyze_company_description` | Creates company overview and industry context | Ticker, fiscal year [finrobot/functional/analyzer.py:340-374]() |

For more details on the analysis pipeline, see [Financial Report Generation](#4.1).

Sources: [finrobot/functional/analyzer.py:22-407]()

## Report Generation

The platform supports two primary reporting pipelines:
1. **Legacy Pipeline**: Uses `ReportLabUtils` to convert analysis into formatted PDF reports using `SimpleDocTemplate` [finrobot/functional/reportlab.py:79]().
2. **Equity Pipeline**: A three-stage process involving financial analysis generation, report structure creation, and final PDF rendering.

### Report Generation Process

```mermaid
flowchart TD
    subgraph "Analysis Inputs"
        BO["business_overview"]
        MP["market_position"]
        OR["operating_results"]
        RA["risk_assessment"]
        CA["competitors_analysis"]
        SPH["share_performance_image_path"]
        PEH["pe_eps_performance_image_path"]
    end

    subgraph "Report Generation (ReportLabUtils)"
        BAR["build_annual_report()"]
    end

    subgraph "PDF Components"
        TI["Title & Company Info"]
        BOSC["Business Overview Section"]
        ORSC["Operating Results Section"]
        FMSC["Financial Metrics Table"]
        SPSC["Share Performance Chart"]
        PESC["PE & EPS Chart"]
    end

    BO --> BAR
    MP --> BAR
    OR --> BAR
    RA --> BAR
    CA --> BAR
    SPH --> BAR
    PEH --> BAR
    
    BAR --> TI
    BAR --> BOSC
    BAR --> ORSC
    BAR --> FMSC
    BAR --> SPSC
    BAR --> PESC
    
    TI & BOSC & ORSC & FMSC & SPSC & PESC --> PDF["Final PDF Report"]
```

Sources: [finrobot/functional/reportlab.py:29-397]()

For details on the `EquityResearchAgentManager` and its specialized agents, see [Financial Report Generation](#4.1).

## Chart Generation

FinRobot offers specialized chart generation utilities to visualize financial trends and performance:

- **`MplFinanceUtils`**: Handles standard financial charting such as candlesticks, OHLC, and moving averages via the `plot_stock_price_chart` method [finrobot/functional/charting.py:15-71]().
- **`ReportChartUtils`**: Generates comparative and fundamental charts like Share Performance vs S&P 500 [finrobot/functional/charting.py:76-150]() and PE/EPS trends [finrobot/functional/charting.py:152-227]().

For documentation on advanced charts like Radar, Waterfall, and Sensitivity Heatmaps, see [Chart Generation](#4.2).

## Backtesting System

The `BackTraderUtils` class provides a framework for testing trading strategies using historical market data via the `backtrader` library.

### Backtesting Components

- **`back_test`**: The main interface for executing strategies, allowing custom strategies, sizers, and indicators [finrobot/functional/quantitative.py:40-167]().
- **`DeployedCapitalAnalyzer`**: A custom analyzer class that tracks capital efficiency and net profit relative to initial cash [finrobot/functional/quantitative.py:13-35]().
- **`SMA_CrossOver`**: A pre-defined strategy available for immediate testing [finrobot/functional/quantitative.py:86-87]().

```mermaid
flowchart TD
    subgraph "Backtesting Entities"
        BTU["BackTraderUtils.back_test"]
        CB["bt.Cerebro Engine"]
        DCA["DeployedCapitalAnalyzer"]
        SMA["SMA_CrossOver Strategy"]
    end

    subgraph "Execution Flow"
        BTU -->|Initialize| CB
        CB -->|Attach| DCA
        CB -->|Run| SMA
        CB -->|Output| Stats["Sharpe, Drawdown, Returns"]
    end
```

For details on the multimodal agent optimization loop and quantitative modules, see [Backtesting System](#4.3).

Sources: [finrobot/functional/quantitative.py:1-185]()

## Integration with the Platform

The financial analysis tools are triggered by the **Action Module** of FinRobot agents. Agents use `IPythonUtils.exec_python` to execute these functional modules dynamically based on the task at hand [finrobot/functional/coding.py:10-21]().

Sources: [finrobot/functional/coding.py:8-35](), [finrobot/functional/analyzer.py]()

---

