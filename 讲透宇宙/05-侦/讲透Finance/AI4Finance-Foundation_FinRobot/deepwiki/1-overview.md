<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finrobot/__init__.py](finrobot/__init__.py)
- [finrobot_equity/core/src/modules/retail_sentiment_client.py](finrobot_equity/core/src/modules/retail_sentiment_client.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



FinRobot is an open-source AI agent platform designed specifically for financial analysis using Large Language Models (LLMs). It unifies multiple AI technologies—including LLMs, reinforcement learning, and quantitative analytics—to power investment research automation, algorithmic trading strategies, and risk assessment [README.md:19-23]().

This page provides a high-level introduction to the FinRobot system, its architecture, and core capabilities.

## What is FinRobot?

FinRobot transcends traditional LLM applications by creating a comprehensive platform that integrates AI agents with specialized financial capabilities. These agents leverage LLMs as their "brain" to perceive financial environments, make decisions based on financial data, and execute actions to achieve specific financial analysis objectives [README.md:21-23]().

The platform is split into two primary components:
1.  **Core `finrobot` Package**: The foundational framework containing agent classes, data source utilities, and functional modules [README.md:143-167]().
2.  **`finrobot_equity` Module**: A specialized subsystem (FinRobot Pro) focused on automated equity research and report generation, featuring a FastAPI-based web interface [README.md:28-41](), [README.md:107-107]().

For detailed installation instructions, see [Installation and Setup](#1.1).

## Four-Layer Architecture

FinRobot is organized into a hierarchical four-layer architecture, each layer addressing specific aspects of financial AI processing [README.md:131-155]().

```mermaid
graph TB
    subgraph "FinRobot Architecture"
        direction TB
        Layer1["Financial AI Agents Layer"] --> Layer2["Financial LLMs Algorithms Layer"]
        Layer2 --> Layer3["LLMOps and DataOps Layers"]
        Layer3 --> Layer4["Multi-source LLM Foundation Models Layer"]
        
        subgraph "Layer 1: Financial AI Agents"
            MarketAgents["Market Forecasting Agents"]
            DocAgents["Document Analysis Agents"]
            TradingAgents["Trading Strategies Agents"]
        end
        
        subgraph "Layer 2: Financial LLMs Algorithms"
            DomainModels["Domain-Specific Models"]
            MarketAnalysis["Global Market Analysis"]
        end
        
        subgraph "Layer 3: LLMOps and DataOps"
            Integration["Multi-source Integration"]
            DataProcessing["Financial Data Processing"]
        end
        
        subgraph "Layer 4: Foundation Models"
            GeneralLLMs["General-purpose LLMs"]
            SpecializedLLMs["Finance-specialized LLMs"]
        end
    end
```

1.  **Financial AI Agents Layer**: Implements specialized agents using Financial Chain-of-Thought (CoT) prompting for complex financial analysis and decision-making [README.md:132-135]().
2.  **Financial LLMs Algorithms Layer**: Configures and utilizes domain-specific tuned models for financial analysis [README.md:137-140]().
3.  **LLMOps and DataOps Layers**: Implements multi-source integration to select suitable LLMs for specific financial tasks [README.md:142-145]().
4.  **Multi-source LLM Foundation Models Layer**: Supports plug-and-play functionality of various general and specialized LLMs [README.md:147-150]().

For deeper technical architecture details, see [System Architecture](#1.2).

## Agent Workflow System

FinRobot agents follow a structured three-phase workflow that mirrors human cognitive processes: **Perception-Brain-Action** [README.md:158-185]().

```mermaid
flowchart LR
    subgraph "Agent Workflow System"
        direction LR
        Perception["Perception Module"] --> Brain["Brain Module"] --> Action["Action Module"]
        
        subgraph "Perception Components"
            FinancialData["Financial Data Capture"]
            NewsFeeds["News Feeds Processing"]
            MarketIndicators["Market Indicators"]
        end
        
        subgraph "Brain Components"
            LLMProcessing["LLM Processing"]
            FinancialCoT["Financial Chain-of-Thought"]
            InstructionGeneration["Instruction Generation"]
        end
        
        subgraph "Action Components"
            ReportGeneration["Report Generation"]
            TradingExecution["Trading Execution"]
            Visualization["Data Visualization"]
        end
    end
```

-   **Perception Module**: Captures and interprets multimodal financial data from market feeds, news, and economic indicators [README.md:159-163]().
-   **Brain Module**: Acts as the core processing unit, using LLMs and Financial Chain-of-Thought to generate structured instructions [README.md:165-174]().
-   **Action Module**: Executes instructions from the Brain, applying tools to translate analytical insights into actionable outcomes [README.md:176-185]().

For details on orchestration and the Smart Scheduler, see [Agent Workflow System](#1.3).

## Core Components and File Structure

The codebase is organized to separate agent logic, data acquisition, and analytical tools.

```mermaid
graph TD
    subgraph "FinRobot Core Components"
        direction TB
        Agents["finrobot/agents/"] --- DataSource["finrobot/data_source/"] --- Functional["finrobot/functional/"]
        
        subgraph "Agents Framework"
            AgentLibrary["agent_library.py"]
            Workflow["workflow.py"]
        end
        
        subgraph "Data Sources"
            FinnhubUtils["finnhub_utils.py"]
            FMPUtils["fmp_utils.py"]
            SECUtils["sec_utils.py"]
            YFinanceUtils["yfinance_utils.py"]
            RetailSentiment["retail_sentiment_client.py"]
        end
        
        subgraph "Functional Tools"
            Analyzer["analyzer.py"]
            Charting["charting.py"]
            Quantitative["quantitative.py"]
            ReportLab["reportlab.py"]
        end
    end
```

### Key Modules
-   **Agents**: Includes framework classes like `SingleAssistant`, `MultiAssistant`, and `SingleAssistantShadow` [README.md:195-225]().
-   **Data Sources**: Utilities for interacting with APIs such as FinnHub, FMP, and SEC [README.md:230-245](). It also includes the `RetailSentimentClient` for Adanos-backed sentiment analysis [finrobot_equity/core/src/modules/retail_sentiment_client.py:14-15]().
-   **Functional**: Specialized tools for financial data analysis (`analyzer.py`), charting (`charting.py`), and PDF generation (`reportlab.py`) [README.md:250-265]().

Sources: [README.md:143-167](), [finrobot_equity/core/src/modules/retail_sentiment_client.py:14-15](), [setup.py:11-41]()

## Key Use Cases

FinRobot demonstrates its capabilities through several key financial applications:
-   **Equity Research**: Automated generation of professional reports with 15+ chart types [README.md:98-98]().
-   **Market Forecasting**: Predicting stock movements using news and financial data [README.md:133-134]().
-   **Portfolio Optimization**: Multi-agent collaboration for investment group decision-making [README.md:215-220]().

Sources: [README.md:94-105](), [README.md:131-155]()

---

