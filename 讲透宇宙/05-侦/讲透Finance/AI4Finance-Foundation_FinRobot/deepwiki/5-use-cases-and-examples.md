<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 5 Use Cases and Examples · fetched 2026-11-12 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/agents/utils.py](finrobot/agents/utils.py)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)
- [tutorials_beginner/agent_annual_report.ipynb](tutorials_beginner/agent_annual_report.ipynb)

</details>



This page provides an overview of practical applications of the FinRobot platform, demonstrating its capabilities through real-world use cases and examples. For detailed information about the underlying architecture and components, see [System Architecture](#1.2) and [Agent Framework](#2).

## Overview of Use Cases

FinRobot's AI agent framework enables a wide range of financial analysis and decision-making tasks. The platform's modular architecture allows for flexible application across different financial scenarios, each leveraging the Perception-Brain-Action workflow paradigm.

```mermaid
flowchart TB
    subgraph "FinRobot Use Cases"
        A["Annual Report Generation"] --> W["Perception-Brain-Action Workflow"]
        B["Market Forecasting"] --> W
        C["Portfolio Optimization"] --> W
        D["Trading Strategy Development"] --> W
    end
    
    W --> Tools["Financial Tools & Data Sources"]
    
    subgraph "Tools & Data Sources"
        DS["Data Sources<br>(FinnHub, YFinance, FMP, SEC)"]
        AT["Analysis Tools<br>(ReportAnalysis, BackTrader)"]
        CG["Chart Generation<br>(MplFinance, ReportChart)"]
        RG["Report Generation<br>(ReportLab)"]
    end
    
    Tools --> DS
    Tools --> AT
    Tools --> CG
    Tools --> RG
```

Sources: [tutorials_advanced/agent_annual_report.ipynb:51-61](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:28-30](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:70-74]()

## Annual Report Generation

The Annual Report Generation use case demonstrates FinRobot's ability to analyze company financial data, SEC filings, and other relevant information to produce comprehensive financial reports.

### Workflow Overview

```mermaid
flowchart TD
    subgraph "Annual Report Generation Workflow"
        I["Input: Company Ticker & Year"] --> RA["RetrieveAnalysis"]
        RA --> FS["Financial Statement Analysis"]
        RA --> BS["Business Highlights Analysis"] 
        RA --> RP["Risk Assessment"]
        FS --> GC["Generate Charts"]
        BS --> GC
        RP --> GC
        GC --> PDF["Build PDF Report"]
    end
    
    subgraph "Code Entity Space"
        SA["SingleAssistantShadow"]
        FMP["FMPUtils"]
        RAU["ReportAnalysisUtils"]
        RCU["ReportChartUtils"]
        RLU["ReportLabUtils"]
    end
    
    I --> SA
    SA -- "calls" --> FMP
    SA -- "calls" --> RAU
    SA -- "calls" --> RCU
    SA -- "calls" --> RLU
```

Sources: [tutorials_advanced/agent_annual_report.ipynb:9-19](), [tutorials_beginner/agent_annual_report.ipynb:68-73]()

### Implementation Details

The Annual Report Generation use case is implemented using a `SingleAssistantShadow` agent [tutorials_beginner/agent_annual_report.ipynb:68-73]() that coordinates the analysis process. The agent follows these steps:

1. **Data Collection**: Retrieves SEC report URLs and filing dates using `get_sec_report` [tutorials_beginner/agent_annual_report.ipynb:102-103]().
2. **Financial Analysis**: Analyzes balance sheets, cash flows, and income statements [tutorials_beginner/agent_annual_report.ipynb:104-107]().
3. **Business Context**: Extracts key business highlights and strategic initiatives [tutorials_beginner/agent_annual_report.ipynb:110-111]().
4. **Risk Assessment**: Identifies and summarizes key business risks [tutorials_beginner/agent_annual_report.ipynb:112-112]().
5. **Visualization**: Generates charts for financial performance metrics [tutorials_beginner/agent_annual_report.ipynb:114-117]().
6. **Report Compilation**: Assembles all components into a PDF report using `build_annual_report` [tutorials_beginner/agent_annual_report.ipynb:121-121]().

For details, see [Annual Report Generation](#5.1).

Sources: [tutorials_beginner/agent_annual_report.ipynb:100-125]()

## Market Forecasting

The Market Forecasting use case demonstrates FinRobot's capability to predict stock movements by analyzing financial data, company profiles, and market news. This is often modeled after the FinGPT-Forecaster pattern [tutorials_advanced/agent_fingpt_forecaster.ipynb:14-16]().

### Workflow Overview

```mermaid
flowchart TD
    subgraph "Market Forecasting Workflow"
        I["Input: Company Ticker"] --> CP["Get Company Profile"]
        I --> CN["Get Company News"]
        I --> BF["Get Financial Basics"]
        I --> SD["Get Stock Data"]
        
        CP --> Analysis
        CN --> Analysis
        BF --> Analysis
        SD --> Analysis
        
        Analysis["Analyze Data & News"] --> F["Forecast Stock Movement"]
    end
    
    subgraph "Code Entity Space"
        MA["Market_Analyst (AssistantAgent)"]
        FH["FinnHubUtils"]
        YF["YFinanceUtils"]
    end
    
    I --> MA
    MA -- "calls" --> FH
    MA -- "calls" --> YF
```

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:64-69](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:101-122]()

### Implementation Details

The Market Forecasting use case is implemented using an `AssistantAgent` [tutorials_advanced/agent_fingpt_forecaster.ipynb:64-69]() that retrieves and analyzes financial data. The process involves:

1. **Company Profile Analysis**: Retrieving basic company information using `get_company_profile` from `FinnHubUtils` [tutorials_advanced/agent_fingpt_forecaster.ipynb:103-106]().
2. **News Analysis**: Gathering and analyzing recent company news using `get_company_news` from `FinnHubUtils` [tutorials_advanced/agent_fingpt_forecaster.ipynb:108-111]().
3. **Financial Metrics Analysis**: Examining financial indicators using `get_financial_basics` from `FinnHubUtils` [tutorials_advanced/agent_fingpt_forecaster.ipynb:113-116]().
4. **Stock Performance Analysis**: Reviewing recent stock price data using `get_stock_data` from `YFinanceUtils` [tutorials_advanced/agent_fingpt_forecaster.ipynb:118-121]().

For details, see [Market Forecasting](#5.2).

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:144-145]()

## Trading Strategy Development

The Trading Strategy Development use case showcases FinRobot's ability to develop, test, and optimize algorithmic trading strategies using historical market data and backtesting engines like `BackTrader`.

### Implementation Details

The Trading Strategy Development use case employs specialized agents:

1. **Trade Strategist**: A `MultimodalConversableAgent` [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-91]() or `AssistantAgent` [tutorials_advanced/agent_trade_strategist.ipynb:85-99]() that defines trading rules and parameters.
2. **Backtesting Analyst**: An `AssistantAgent` [tutorials_advanced/lmm_agent_opt_smacross.ipynb:93-107]() that tests strategies against historical data using `BackTraderUtils.back_test` [tutorials_advanced/lmm_agent_opt_smacross.ipynb:121-121]().
3. **Multimodal Inspection**: Uses GPT-4V to inspect charts generated by `MplFinanceUtils.plot_stock_price_chart` [tutorials_advanced/lmm_agent_opt_smacross.ipynb:122-122]() to tune parameters.

For details, see [Trading Strategy Development](#5.4).

Sources: [tutorials_advanced/lmm_agent_opt_smacross.ipynb:14-17](), [tutorials_advanced/agent_trade_strategist.ipynb:111-112]()

## Portfolio Optimization

This use case involves multi-agent collaboration to optimize investment portfolios. It typically uses the `MultiAssistantWithLeader` orchestration to coordinate between different analysts (Fundamental, Sentiment, Risk) and a CIO agent.

For details, see [Portfolio Optimization](#5.3).

## Summary of Core Tools

| Category | Utility Class | Key Functions |
| :--- | :--- | :--- |
| **Data Sources** | `FinnHubUtils` | `get_company_profile`, `get_company_news` |
| **Analysis** | `BackTraderUtils` | `back_test` |
| **Visualization** | `MplFinanceUtils` | `plot_stock_price_chart` |
| **Reporting** | `ReportLabUtils` | `build_annual_report` |

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:101-122](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:119-127](), [tutorials_advanced/agent_annual_report.ipynb:53-60]()

---

