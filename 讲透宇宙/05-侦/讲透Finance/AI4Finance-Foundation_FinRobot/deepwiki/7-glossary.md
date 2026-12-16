<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/investment_group.py](experiments/investment_group.py)
- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [finrobot/data_source/fmp_utils.py](finrobot/data_source/fmp_utils.py)
- [finrobot/data_source/sec_utils.py](finrobot/data_source/sec_utils.py)
- [finrobot/functional/analyzer.py](finrobot/functional/analyzer.py)
- [finrobot/functional/charting.py](finrobot/functional/charting.py)
- [finrobot/functional/reportlab.py](finrobot/functional/reportlab.py)
- [finrobot/functional/text.py](finrobot/functional/text.py)
- [finrobot_equity/core/src/modules/retail_sentiment_client.py](finrobot_equity/core/src/modules/retail_sentiment_client.py)
- [finrobot_equity/core/src/modules/text_generator_agents.py](finrobot_equity/core/src/modules/text_generator_agents.py)
- [finrobot_equity/core/tests/test_retail_sentiment_client.py](finrobot_equity/core/tests/test_retail_sentiment_client.py)
- [finrobot_equity/web_app/database/crud.py](finrobot_equity/web_app/database/crud.py)
- [finrobot_equity/web_app/main.py](finrobot_equity/web_app/main.py)
- [finrobot_equity/web_app/templates/index.html](finrobot_equity/web_app/templates/index.html)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the FinRobot platform. It maps high-level financial and AI concepts to their specific implementations in the `finrobot` core and `finrobot_equity` modules.

## Core Platform Concepts

### AI Agent
An intelligent entity that uses a Large Language Model (LLM) as its "brain" to perceive environments, make decisions, and execute actions via tools [README.md:21-22](). In FinRobot, agents are typically instances of `FinRobot` (a subclass of `autogen.AssistantAgent`) [finrobot/agents/workflow.py:22-55]().

### Agent Library
A centralized repository of pre-configured agent profiles, including roles like `Financial_Analyst`, `Market_Analyst`, and `Expert_Investor` [finrobot/agents/agent_library.py:5-81](). These profiles define the agent's system message and the set of toolkits they can access.

### Shadow Agent
A pattern used for nested reasoning or isolated long-context Q&A. A "Shadow" agent (e.g., `Expert_Investor_Shadow`) is often used to process large documents like SEC filings without cluttering the main conversation history [tutorials_advanced/agent_annual_report.ipynb:110-112](), [finrobot/agents/workflow.py:211-220]().

---

## Technical Components

### Perception-Brain-Action
The architectural workflow where:
1.  **Perception**: Data is gathered via `data_source` utilities (e.g., `FMPUtils`, `YFinanceUtils`) [finrobot/data_source/fmp_utils.py:29-30]().
2.  **Brain**: LLMs process the data using specific prompts defined in `SYSTEM_PROMPTS` or `agent_library` [finrobot_equity/core/src/modules/text_generator_agents.py:27-36]().
3.  **Action**: Agents execute functions like `build_annual_report` or `analyze_income_stmt` [finrobot/functional/reportlab.py:29-59](), [finrobot/functional/analyzer.py:22-32]().

### Toolkits
Collections of Python functions registered to an agent, allowing it to perform external tasks. These are registered using `register_toolkits` [finrobot/agents/workflow.py:99-100]().

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user request for a "Financial Analysis" is translated into specific code executions within the system.

**Workflow: Report Generation Request**
```mermaid
graph TD
    User["User Request: 'Analyze NVDA'"] --> Proxy["User_Proxy (UserProxyAgent)"]
    Proxy -- "initiate_chat" --> Brain["Expert_Investor (AssistantAgent)"]
    
    subgraph "Code Entity Space"
        Brain -- "calls" --> Tool1["ReportAnalysisUtils.analyze_income_stmt"]
        Tool1 -- "fetches" --> API1["YFinanceUtils.get_income_stmt"]
        Tool1 -- "fetches" --> API2["SECUtils.get_10k_section"]
        
        Brain -- "calls" --> Tool2["ReportLabUtils.build_annual_report"]
        Tool2 -- "uses" --> Lib["ReportLab Library"]
    end
    
    API1 -.-> Data1[("Market Data")]
    API2 -.-> Data2[("SEC Filings")]
    Lib --> FinalPDF["NVDA_Equity_Research_report.pdf"]
```
**Sources:** [finrobot/functional/analyzer.py:24-32](), [finrobot/functional/reportlab.py:29-79](), [finrobot/agents/workflow.py:152-160]()

---

## Domain-Specific Terms

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **10-K** | Annual financial report required by the SEC. | `SECUtils.get_10k_section` [finrobot/functional/analyzer.py:54]() |
| **DCF** | Discounted Cash Flow; a valuation method. | `generate_financial_analysis.py` pipeline [README.md:96]() |
| **FMP** | Financial Modeling Prep; a data provider API. | `FMPUtils` [finrobot/data_source/fmp_utils.py:29]() |
| **Buzz Score** | A sentiment metric derived from retail sources. | `RetailSentimentClient.get_snapshot` [finrobot_equity/web_app/modules/retail_sentiment_client.py]() |
| **Terminal Message** | A specific string (usually "TERMINATE") used to end agent conversations. | `is_termination_msg` [finrobot/agents/workflow.py:131-132]() |

---

## Web Application Infrastructure

### Task Manager
The backend logic in the FastAPI app that manages the asynchronous execution of the equity research pipeline. It uses `BackgroundTasks` to trigger subprocesses [finrobot_equity/web_app/main.py:13]().

### Subprocess Pipeline
The web app executes the analysis in stages by calling external scripts:
1.  `generate_financial_analysis.py`: Data fetching and numerical forecasting [README.md:78-83]().
2.  `create_equity_report.py`: AI agent text generation and HTML assembly [README.md:86-92]().

**System Mapping: Web App to Core Logic**
```mermaid
graph LR
    subgraph "Natural Language Space (Frontend)"
        Input["Ticker: 'TSLA'"]
        Btn["'Generate Report' Button"]
    end

    subgraph "Web API Layer (FastAPI)"
        Route["/api/reports/generate (main.py)"]
        DB["ReportRequest Model (database/models.py)"]
    end

    subgraph "Execution Layer (Subprocess)"
        GenAnal["generate_financial_analysis.py"]
        GenText["text_generator_agents.py"]
        GenPDF["create_equity_report.py"]
    end

    Input --> Route
    Btn --> Route
    Route --> DB
    Route -- "subprocess.Popen" --> GenAnal
    GenAnal --> GenText
    GenText --> GenPDF
    GenPDF --> Output[("output/TSLA/report.pdf")]
```
**Sources:** [finrobot_equity/web_app/main.py:42-52](), [finrobot_equity/web_app/database/crud.py:193-223](), [README.md:94-98]()

---

## Financial Analysis Tools

### ReportAnalysisUtils
A utility class containing domain-specific prompts and data aggregation logic for analyzing financial statements (Income, Balance, Cash Flow) [finrobot/functional/analyzer.py:22-118]().

### ReportLabUtils
Handles the physical generation of PDF reports, defining layouts (frames, templates) and styling (fonts, tables) using the ReportLab library [finrobot/functional/reportlab.py:27-187]().

### Retail Sentiment
Integration with the Adanos API to track social sentiment from Reddit, X (Twitter), and Polymarket. It calculates "average buzz" and "bullish alignment" [finrobot_equity/core/tests/test_retail_sentiment_client.py:28-85]().

**Sources:** [finrobot/functional/analyzer.py:1-118](), [finrobot/functional/reportlab.py:1-187](), [finrobot_equity/web_app/main.py:1-200](), [finrobot/agents/workflow.py:1-220](), [finrobot/agents/agent_library.py:1-81]()