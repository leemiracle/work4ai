# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OAI_CONFIG_LIST](OAI_CONFIG_LIST)
- [config_api_keys](config_api_keys)
- [finrobot/data_source/finnlp_utils.py](finrobot/data_source/finnlp_utils.py)
- [finrobot/utils.py](finrobot/utils.py)
- [finrobot_equity/core/config/config.ini.example](finrobot_equity/core/config/config.ini.example)
- [finrobot_equity/core/requirements.txt](finrobot_equity/core/requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides technical instructions for installing the FinRobot AI Agent Platform and configuring the necessary environment files and API keys for both the core `finrobot` package and the `finrobot_equity` module.

## System Requirements

FinRobot requires a specific Python environment to ensure compatibility with its financial and LLM dependencies:

- **Python Version**: `>=3.10, <3.12` (Python 3.12 is currently not supported due to dependency constraints).
- **Package Managers**: `pip` (standard) or source-based installation.
- **Operating System**: Platform independent (`any`).

Sources: [setup.py:39-40](), [finrobot_equity/core/requirements.txt:2-2]()

## Installation Process

### Core Package Installation

The core `finrobot` package handles agent orchestration, data source utilities, and general financial analysis tools.

1.  **From Source (Recommended for Developers)**:
    ```bash
    git clone https://github.com/AI4Finance-Foundation/FinRobot.git
    cd FinRobot
    pip install -e .
    ```
    The `setup.py` script automatically parses `requirements.txt` to install all necessary libraries, including `pyautogen`, `yfinance`, and `finnhub-python`.

Sources: [setup.py:1-41](), [requirements.txt:1-20]()

### Equity Module Installation

The `finrobot_equity` module is a specialized research report generator with its own dependency set.

1.  **Install Equity Dependencies**:
    Navigate to the equity module directory and install requirements:
    ```bash
    pip install -r finrobot_equity/core/requirements.txt
    ```
    Key dependencies include `openai-agents`, `tabulate` for markdown formatting, and `nest-asyncio` for Jupyter compatibility.

Sources: [finrobot_equity/core/requirements.txt:1-22]()

## Environment Configuration

FinRobot utilizes three primary configuration files to manage LLM access and financial data provider credentials.

### 1. LLM Configuration (`OAI_CONFIG_LIST`)
This file is used by `pyautogen` to manage connections to OpenAI or Azure OpenAI. It must be placed in the project root.

| Field | Description |
| :--- | :--- |
| `model` | The LLM identifier (e.g., `gpt-4-0125-preview`). |
| `api_key` | Your provider API key. |
| `base_url` | (Optional) Custom endpoint for Azure or proxy services. |
| `api_type` | Set to `azure` for Azure OpenAI instances. |

Sources: [OAI_CONFIG_LIST:1-24]()

### 2. Core API Keys (`config_api_keys`)
This JSON file stores credentials for data retrieval utilities within the `finrobot` package.

```json
{
    "FINNHUB_API_KEY": "YOUR_FINNHUB_API_KEY",
    "FMP_API_KEY": "YOUR_FMP_API_KEY",
    "SEC_API_KEY": "YOUR_SEC_API_KEY",
    "REDDIT_CLIENT_ID": "YOUR_REDDIT_CLIENT_ID",
    "REDDIT_CLIENT_SECRET": "YOUR_REDDIT_CLIENT_SECRET"
}
```
The function `register_keys_from_json` in `finrobot/utils.py` reads this file and exports the keys to `os.environ`.

Sources: [config_api_keys:1-9](), [finrobot/utils.py:31-35]()

### 3. Equity Module Config (`config.ini`)
The `finrobot_equity` module uses a standard INI format for its specific pipeline. Copy `finrobot_equity/core/config/config.ini.example` to `config.ini`.

| Section | Key | Purpose |
| :--- | :--- | :--- |
| `[API_KEYS]` | `fmp_api_key` | Financial Modeling Prep access. |
| `[API_KEYS]` | `openai_api_key` | Direct OpenAI API access. |
| `[API_KEYS]` | `adanos_api_key` | (Optional) Retail sentiment insights. |

Sources: [finrobot_equity/core/config/config.ini.example:1-30]()

## Implementation Mapping: Config to Code

The following diagram bridges the configuration files (Natural Language/Environment Space) to the specific code entities that consume them.

```mermaid
graph LD
    subgraph "Environment_Files"
        OAI["OAI_CONFIG_LIST"]
        CAK["config_api_keys"]
        INI["config.ini"]
    end

    subgraph "Code_Entities"
        UTL["finrobot/utils.py"]
        FMP["finrobot/data_source/fmp_utils.py"]
        FNN["finrobot/data_source/finnhub_utils.py"]
        NLP["finrobot/data_source/finnlp_utils.py"]
        EQ_MGR["EquityResearchAgentManager"]
    end

    CAK -- "parsed by" --> UTL
    UTL -- "sets os.environ" --> FMP
    UTL -- "sets os.environ" --> FNN
    INI -- "read by" --> EQ_MGR
    OAI -- "loaded by" --> NLP
```

Sources: [finrobot/utils.py:31-35](), [finrobot/data_source/finnlp_utils.py:127-130](), [finrobot_equity/core/config/config.ini.example:1-10]()

## Data Flow: Installation to Execution

This diagram illustrates how the installed dependencies and configurations interact during a typical data retrieval task.

```mermaid
sequenceDiagram
    participant User
    participant Utils as "finrobot.utils.register_keys_from_json"
    participant NLP as "finrobot.data_source.FinNLPUtils"
    participant API as "External Financial API"

    User->>Utils: Load config_api_keys
    Utils->>NLP: Set FINNHUB_API_KEY in Environ
    User->>NLP: Call finnhub_news_download()
    NLP->>API: Request news for [start_date, end_date]
    API-->>NLP: Return JSON Data
    NLP->>NLP: Convert to pandas.DataFrame
    NLP-->>User: Return Selected Columns
```

Sources: [finrobot/utils.py:31-35](), [finrobot/data_source/finnlp_utils.py:127-142]()

## Troubleshooting

### Python Version Constraint
If using Python 3.12, the installation will fail or behave unexpectedly because `setup.py` explicitly restricts the environment to `<3.12`.
Sources: [setup.py:40-40]()

### Dependency Conflicts
FinRobot pins several critical versions to ensure stability:
- `pandas==2.0.3`
- `numpy==1.26.4`
- `pyautogen>=0.2.19`
Using newer versions of these packages may break the `RetrieveUserProxyAgent` or financial data parsing logic.
Sources: [requirements.txt:1-44]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [finrobot/data_source/__init__.py](finrobot/data_source/__init__.py)
- [finrobot/functional/__init__.py](finrobot/functional/__init__.py)
- [finrobot_equity/README.md](finrobot_equity/README.md)
- [finrobot_equity/core/src/modules/retail_sentiment_client.py](finrobot_equity/core/src/modules/retail_sentiment_client.py)

</details>



This document outlines the architectural design of the FinRobot platform, focusing on its four-layer structure, the interaction between the core `finrobot` package and the `finrobot_equity` module, and the technical implementation of its subsystems.

## 1. Architecture Overview

FinRobot is organized into a four-layer architecture designed to bridge the gap between raw financial data and intelligent investment insights. This structure ensures modularity, allowing developers to swap foundation models or data sources without re-engineering the agent logic.

```mermaid
graph TD
    subgraph "FinRobot Architecture"
        L1["Financial AI Agents Layer"]
        L2["Financial LLMs Algorithms Layer"]
        L3["LLMOps and DataOps Layers"]
        L4["Multi-source LLM Foundation Models Layer"]
        
        L4 --> L3
        L3 --> L2
        L2 --> L1
    end
```

Sources: [README.md:131-140]()

### 1.1 Financial AI Agents Layer
This layer handles complex decision-making and task execution. It utilizes **Financial Chain-of-Thought (CoT)** prompting to decompose financial challenges into logical steps. Key agent types include Market Forecasting, Document Analysis, and Trading Strategy agents.
Sources: [README.md:132-135]()

### 1.2 Financial LLMs Algorithms Layer
Provides the specialized logic for financial tasks, including fine-tuned model configurations and domain-specific algorithms for analysis and quantitative modeling.
Sources: [README.md:136-137]()

### 1.3 LLMOps and DataOps Layers
Manages the lifecycle of data and models. It facilitates multi-source data integration (DataOps) and streamlines the deployment and optimization of LLMs (LLMOps) for financial accuracy.
Sources: [README.md:138-139]()

### 1.4 Multi-source LLM Foundation Models Layer
The base layer supporting a "plug-and-play" approach for various foundation models, including OpenAI, local models via Ollama, and other specialized financial LLMs.
Sources: [README.md:140]()

---

## 2. Subsystem Interaction: Core vs. Equity

FinRobot consists of two primary subsystems: the core `finrobot` library (general-purpose financial agents) and the `finrobot_equity` module (specialized equity research report generation).

### 2.1 The finrobot_equity Module
The `finrobot_equity` module is a vertical application built on top of the platform. It uses a three-stage pipeline to transform raw ticker symbols into professional PDF/HTML reports.

```mermaid
graph LR
    subgraph "finrobot_equity Pipeline"
        S1["generate_financial_analysis.py"]
        S2["create_equity_report.py"]
        S3["generate_pdf_report.py"]
        
        S1 -- "CSV/JSON/TXT" --> S2
        S2 -- "HTML Assets" --> S3
    end

    subgraph "Core Dependencies"
        S1 --> FMP["FMPUtils"]
        S1 --> AG["EquityResearchAgentManager"]
        S2 --> CG["ChartGenerator"]
    end
```

Sources: [finrobot_equity/README.md:66-82](), [finrobot_equity/README.md:13-16]()

### 2.2 Data Flow and Shared Utilities
While `finrobot_equity` is specialized, it relies on the data acquisition utilities defined in the core package's `data_source` module.

| Core Utility Class | finrobot_equity Usage | File Path |
|:---|:---|:---|
| `FMPUtils` | Fetches Income Statements, Balance Sheets, Cash Flows | [finrobot/data_source/fmp_utils.py]() |
| `SECUtils` | Downloads and parses 10-K/10-Q filings | [finrobot/data_source/sec_utils.py]() |
| `RedditUtils` | Scrapes sentiment from r/wallstreetbets | [finrobot/data_source/reddit_utils.py]() |

Sources: [finrobot/data_source/__init__.py:3-7](), [finrobot_equity/README.md:18-22]()

---

## 3. Detailed Component Mapping

The following diagram maps high-level system components to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        REQ["'Analyze NVDA's growth'"]
    end

    subgraph "Code Entity Space (Implementation)"
        subgraph "Agents [finrobot_equity/core/src/modules/equity_agents/]"
            MGR["agent_manager.py<br/>EquityResearchAgentManager"]
            COA["company_overview_agent.py"]
            VAA["valuation_overview_agent.py"]
            RIA["risks_agent.py"]
        end

        subgraph "Functional Modules [finrobot/functional/]"
            ANA["analyzer.py<br/>ReportAnalysisUtils"]
            CHT["charting.py<br/>ReportChartUtils"]
            QNT["quantitative.py<br/>BackTraderUtils"]
        end

        subgraph "Data Clients [finrobot/data_source/]"
            FMP["fmp_utils.py<br/>FMPUtils"]
            YF["yfinance_utils.py<br/>YFinanceUtils"]
            AD["retail_sentiment_client.py<br/>RetailSentimentClient"]
        end
    end

    REQ --> MGR
    MGR --> COA
    MGR --> VAA
    MGR --> RIA
    COA --> FMP
    VAA --> ANA
    RIA --> AD
```

Sources: [finrobot_equity/README.md:37-46](), [finrobot/functional/__init__.py:1-7](), [finrobot_equity/core/src/modules/retail_sentiment_client.py:14]()

---

## 4. Specialized Data Integration: Adanos & Retail Sentiment

A unique architectural feature is the integration of the `RetailSentimentClient`. This component connects to the Adanos API to supplement traditional financial data with retail activity from social platforms.

*   **Supported Platforms**: Reddit, X.com, Polymarket. [finrobot_equity/core/src/modules/retail_sentiment_client.py:17-39]()
*   **Metrics**: Buzz Score (activity volume), Bullish Percentage (sentiment), and Source Alignment (consensus across platforms). [finrobot_equity/core/src/modules/retail_sentiment_client.py:68-84]()
*   **Prompt Integration**: The `format_retail_sentiment_for_prompt` function converts these metrics into a text block for the `news_summary_agent.py`. [finrobot_equity/core/src/modules/retail_sentiment_client.py:174-202]()

---

## 5. Web Application Architecture

The `finrobot_equity/web_app` provides a RESTful interface for the equity research pipeline, built with FastAPI and SQLAlchemy.

```mermaid
graph TD
    subgraph "Web Layer"
        API["main.py<br/>FastAPI App"]
        AUTH["auth.py<br/>GitHub OAuth"]
    end

    subgraph "Storage Layer"
        DB["database/connection.py"]
        MOD["database/models.py<br/>User, ReportRequest"]
    end

    subgraph "Execution Layer"
        PIPE["Subprocess Call<br/>generate_financial_analysis.py"]
    end

    API --> AUTH
    API --> DB
    DB --> MOD
    API --> PIPE
```

Sources: [finrobot_equity/README.md:51-64](), [.gitignore:23-26]()

## 6. Configuration Management

The system manages secrets and environment settings through a dual-file approach:
1.  **`config.ini`**: Stores API keys for FMP, OpenAI, and Adanos. [README.md:48-53]()
2.  **`OAI_CONFIG_LIST`**: Used by the underlying AutoGen framework to manage LLM endpoint configurations. [.gitignore:1]()

Sources: [finrobot_equity/README.md:88-99](), [.gitignore:1-3]()

---

# Page: Agent Workflow System

# Agent Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/multi_factor_agents.py](experiments/multi_factor_agents.py)
- [experiments/quantitative_investment_group_config.json](experiments/quantitative_investment_group_config.json)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [finrobot/toolkits.py](finrobot/toolkits.py)
- [finrobot_equity/core/src/modules/retail_sentiment_client.py](finrobot_equity/core/src/modules/retail_sentiment_client.py)

</details>



The Agent Workflow System is the core orchestration layer of FinRobot, implementing a **Perception-Brain-Action** cycle. It utilizes a **Smart Scheduler** to coordinate specialized agents, ensuring that complex financial tasks are decomposed and assigned to the most capable entities.

## Perception-Brain-Action Workflow

FinRobot agents operate on a modular three-stage pipeline that bridges raw financial data with actionable intelligence.

### Workflow Architecture
```mermaid
flowchart LR
    subgraph "Perception_Space [Data Source]"
        FMP["FMP API"]
        YF["YFinance"]
        SEC["SEC Utils"]
        Adanos["RetailSentimentClient"]
    end

    subgraph "Brain_Space [FinRobot Class]"
        direction TB
        FR["FinRobot(AssistantAgent)"]
        CoT["Financial CoT Prompting"]
        Logic["_preprocess_config"]
    end

    subgraph "Action_Space [Toolkits]"
        direction TB
        Rep["ReportLabUtils"]
        Chart["ReportChartUtils"]
        Trade["BackTraderUtils"]
    end

    Perception_Space -- "Structured Data" --> Brain_Space
    Brain_Space -- "Tool Calling" --> Action_Space
    Action_Space -- "Execution Results" --> Brain_Space
```

1.  **Perception**: The system captures multimodal financial data. This includes market data via `YFinanceUtils`, financial statements via `FMPUtils` [finrobot/agents/agent_library.py:71-72](), and retail sentiment via `RetailSentimentClient` [finrobot_equity/core/src/modules/retail_sentiment_client.py:14-51]().
2.  **Brain**: The `FinRobot` class, extending `AssistantAgent` [finrobot/agents/workflow.py:22-31](), acts as the processing unit. It uses `_preprocess_config` to inject `role_system_message` and `leader_system_message` [finrobot/agents/workflow.py:60-97](), applying Financial Chain-of-Thought (CoT) to generate instructions.
3.  **Action**: The `Action Module` executes instructions using registered toolkits. For instance, the `Expert_Investor` agent uses `ReportLabUtils.build_annual_report` to generate PDFs [finrobot/agents/agent_library.py:75]().

**Sources:** [README.md:131-140](), [finrobot/agents/workflow.py:22-97](), [finrobot/agents/agent_library.py:41-80]()

---

## Smart Scheduler and Coordination

The Smart Scheduler manages multi-agent environments, ensuring model diversity and task-specific optimization. It is primarily realized through hierarchical agent structures.

### Coordination Logic
```mermaid
flowchart TD
    User["User"] -- "initiate_chat" --> Manager["MultiAssistantWithLeader"]
    
    subgraph "Scheduler_Core [Smart Scheduler]"
        Director["Leader Agent / Group_Leader"]
        Registry["Agent Library"]
        Adaptor["Agent Adaptor / register_proxy"]
    end

    Manager --> Director
    Director -- "order_trigger" --> Worker1["Market_Analyst"]
    Director -- "order_trigger" --> Worker2["Financial_Analyst"]
    
    Registry -.-> Worker1
    Registry -.-> Worker2
    
    Worker1 -- "Tool Results" --> Director
    Worker2 -- "Tool Results" --> Director
    Director -- "Consolidated Report" --> User
```

### Key Components
*   **Director Agent**: Implemented as a `Group_Leader` or a `Leader` in `MultiAssistantWithLeader` [finrobot/agents/workflow.py:397-405](). It is responsible for summarizing project status and assigning tasks using the format `"[<name of staff>] <order>"` [experiments/multi_factor_agents.py:40-53]().
*   **Agent Registration**: Agents are defined in the `library` [finrobot/agents/agent_library.py:5-81](). This registry contains profiles and specific `toolkits` for roles like `Market_Analyst` and `Expert_Investor`.
*   **Agent Adaptor**: Handled by `register_toolkits` and `register_proxy` [finrobot/agents/workflow.py:99-100](). It binds specialized tools (e.g., `FinnHubUtils`) to specific agent instances [finrobot/toolkits.py:22-52]().
*   **Task Manager**: Coordinates the sequence of execution. In multi-factor experiments, `order_trigger` and `order_message` functions parse the leader's instructions to trigger nested chats for specific sub-tasks [experiments/multi_factor_agents.py:79-116]().

**Sources:** [finrobot/agents/workflow.py:397-469](), [finrobot/agents/agent_library.py:5-81](), [experiments/multi_factor_agents.py:40-116]()

---

## Implementation Details

### Agent Class Hierarchy
The workflow system is built on a structured class hierarchy to support different complexity levels.

| Class | Base | Purpose |
| :--- | :--- | :--- |
| `FinRobot` | `AssistantAgent` | Base class; handles profile preprocessing and toolkit registration [finrobot/agents/workflow.py:22-55](). |
| `SingleAssistant` | `SingleAssistantBase` | Orchestrates a chat between one `FinRobot` agent and a `UserProxyAgent` [finrobot/agents/workflow.py:125-151](). |
| `SingleAssistantRAG`| `SingleAssistant` | Integrates `get_rag_function` to allow agents to query external documents [finrobot/agents/workflow.py:169-204](). |
| `MultiAssistant` | `MultiAssistantBase` | Implements `GroupChat` where multiple agents interact in a shared space [finrobot/agents/workflow.py:304-338](). |
| `MultiAssistantWithLeader`| `MultiAssistantBase`| Hierarchical hub-and-spoke model where a leader coordinates specialized subordinates [finrobot/agents/workflow.py:397-420](). |

**Sources:** [finrobot/agents/workflow.py:22-469](), [finrobot/functional/rag.py:1-20]()

### Task Assignment and Data Flow
In a multi-agent scenario (e.g., `MultiAssistantWithLeader`), the data flow follows a strict delegation pattern:

1.  **Initiation**: `UserProxyAgent` starts the chat with the leader agent [finrobot/agents/workflow.py:448-454]().
2.  **Delegation**: The leader identifies a sub-task and issues an order. The `order_trigger` detects the recipient's name in the message [experiments/multi_factor_agents.py:79-82]().
3.  **Execution**: The `order_message` utility extracts the specific command and prompts the specialized agent to execute using its toolkits [experiments/multi_factor_agents.py:85-102]().
4.  **Reporting**: Results are returned to the leader, who checks for completion or requests further iterations before replying `TERMINATE` [experiments/multi_factor_agents.py:47-49]().

**Sources:** [finrobot/agents/workflow.py:438-469](), [experiments/multi_factor_agents.py:79-116]()

---

# Page: Agent Framework

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/multi_factor_agents.py](experiments/multi_factor_agents.py)
- [experiments/quantitative_investment_group_config.json](experiments/quantitative_investment_group_config.json)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [finrobot/toolkits.py](finrobot/toolkits.py)

</details>



This page documents the Agent Framework of FinRobot, which provides the foundation for creating, configuring, and orchestrating AI agents for financial tasks. The framework offers various agent configurations and workflow patterns to support different use cases, from simple single-agent workflows to complex multi-agent collaborations.

For information about how agents integrate with data sources, see [Financial Data Sources](#3). For details on the agent execution workflow and scheduler, see [Agent Workflow System](#1.3).

## Architecture Overview

The Agent Framework is built on top of [AutoGen](https://github.com/microsoft/autogen), extending its capabilities with specialized components for financial applications. The framework is organized into three main layers:

1.  **Core Components**: Base agent class, workflow abstractions, and utilities.
2.  **Agent Types**: Single-agent and multi-agent workflow implementations.
3.  **Configuration Layer**: Predefined agent profiles and dynamic configuration options.

```mermaid
flowchart TD
    subgraph "Core Components"
        [FinRobot]
        [Toolkits]
        [Utils]
    end

    subgraph "Agent Types"
        direction TB
        [SingleAssistantBase]
        [SingleAssistant]
        [SingleAssistantRAG]
        [SingleAssistantShadow]
        
        [MultiAssistantBase]
        [MultiAssistant]
        [MultiAssistantWithLeader]
        
        [SingleAssistantBase] --> [SingleAssistant]
        [SingleAssistant] --> [SingleAssistantRAG]
        [SingleAssistant] --> [SingleAssistantShadow]
        
        [MultiAssistantBase] --> [MultiAssistant]
        [MultiAssistantBase] --> [MultiAssistantWithLeader]
    end

    subgraph "Configuration Layer"
        [library]
        [CustomConfigs]
        [ToolkitConfig]
    end

    [FinRobot] --> [SingleAssistantBase]
    [FinRobot] --> [MultiAssistantBase]
    
    [library] --> [FinRobot]
    [CustomConfigs] --> [FinRobot]
    [ToolkitConfig] --> [Toolkits]
    
    [Toolkits] --> [FinRobot]
    [Utils] --> [SingleAssistant]
    [Utils] --> [MultiAssistant]
```

Sources: [finrobot/agents/workflow.py:22-102](), [finrobot/agents/workflow.py:103-167](), [finrobot/agents/workflow.py:267-469](), [finrobot/agents/agent_library.py:5-82](), [finrobot/toolkits.py:22-52]()

## Core Components

### FinRobot Base Agent

The `FinRobot` class is the foundation of the Agent Framework, extending AutoGen's `AssistantAgent` [finrobot/agents/workflow.py:22-22]() with additional capabilities for financial applications. It serves as the base class for all agent implementations.

```mermaid
classDiagram
    class AssistantAgent {
        +name: str
        +system_message: str
        +llm_config: dict
    }
    class FinRobot {
        +toolkits: list
        +__init__(agent_config, system_message, toolkits, proxy)
        +_preprocess_config(config)
        +register_proxy(proxy)
    }
    AssistantAgent <|-- FinRobot
```

Key features of the `FinRobot` class:
- **Agent Configuration**: Can be initialized with a string identifier matched against the `library` [finrobot/agents/workflow.py:33-37]() or a dictionary configuration.
- **Toolkit Integration**: Supports registration of specialized financial tools via `register_toolkits` [finrobot/agents/workflow.py:100-100]().
- **Profile Management**: The `_preprocess_config` method processes agent responsibilities and creates structured system messages [finrobot/agents/workflow.py:60-97]().

Sources: [finrobot/agents/workflow.py:22-102]()

### Toolkit Registration

The toolkit system allows agents to access various financial data sources and utilities. Tools are registered to agents and executed through a proxy agent.

```mermaid
flowchart LR
    ["FinRobot"] -- "Calls" --> ["Registered Tool"]
    ["Registered Tool"] -- "Executes" --> ["UserProxyAgent"]
    ["UserProxyAgent"] -- "Returns Result" --> ["FinRobot"]
    
    ["register_toolkits"] -- "Registers" --> ["FinRobot"]
    
    subgraph "Available Toolkits"
        ["FinnHubUtils"]
        ["YFinanceUtils"]
        ["FMPUtils"]
        ["CodingUtils"]
    end
    
    ["FinnHubUtils"] --> ["register_toolkits"]
    ["YFinanceUtils"] --> ["register_toolkits"]
    ["FMPUtils"] --> ["register_toolkits"]
    ["CodingUtils"] --> ["register_toolkits"]
```

Sources: [finrobot/toolkits.py:22-52](), [finrobot/agents/workflow.py:99-100](), [finrobot/agents/agent_library.py:41-47]()

## Agent Types

The framework provides two main categories of agent workflows: Single-Assistant and Multi-Assistant.

### Single-Assistant Workflows

Single-Assistant workflows involve one AI assistant interacting with a `UserProxyAgent`. For details, see [Single Assistant Workflows](#2.1).

- **SingleAssistant**: Standard assistant that interacts directly with the user proxy [finrobot/agents/workflow.py:125-168]().
- **SingleAssistantRAG**: Extends `SingleAssistant` with Retrieval-Augmented Generation capabilities using `get_rag_function` [finrobot/agents/workflow.py:169-209]().
- **SingleAssistantShadow**: Implements a "shadow agent" pattern where an internal assistant handles complex reasoning via nested chats [finrobot/agents/workflow.py:211-259]().

Sources: [finrobot/agents/workflow.py:103-259]()

### Multi-Assistant Workflows

Multi-Assistant workflows involve multiple agents working together to solve complex tasks. For details, see [Multi-Assistant Workflows](#2.2).

- **MultiAssistant (Group Chat)**: Creates a group conversation where multiple agents interact using AutoGen's `GroupChat` [finrobot/agents/workflow.py:317-360]().
- **MultiAssistantWithLeader**: Implements a hierarchical structure where a leader agent coordinates specialized assistants [finrobot/agents/workflow.py:362-469]().

Sources: [finrobot/agents/workflow.py:269-469]()

## Agent Configurations and Library

The framework includes a `library` of predefined agent configurations [finrobot/agents/agent_library.py:5-81]() that can be used to quickly initialize agents with specific capabilities and personas.

### Agent Library

The agent library provides ready-to-use configurations for various financial roles:

| Agent Name | Description | Toolkits (Examples) |
| :--- | :--- | :--- |
| `Market_Analyst` | Financial market analyzer | `FinnHubUtils`, `YFinanceUtils` [finrobot/agents/agent_library.py:42-45]() |
| `Expert_Investor` | Report generator | `FMPUtils`, `ReportLabUtils`, `ReportChartUtils` [finrobot/agents/agent_library.py:72-77]() |
| `Data_Analyst` | Adept at analyzing data using Python | - [finrobot/agents/agent_library.py:11-13]() |
| `Software_Developer` | Python programming expertise | - [finrobot/agents/agent_library.py:7-9]() |

Sources: [finrobot/agents/agent_library.py:5-82]()

## RAG Integration

FinRobot supports Retrieval-Augmented Generation to allow agents to process private or vast document sets like SEC filings. For details, see [RAG Integration](#2.3).

- **RetrieveUserProxyAgent**: Used to handle retrieval tasks.
- **get_rag_function**: A helper that creates a RAG tool and its associated assistant [finrobot/agents/workflow.py:197-197]().

Sources: [finrobot/agents/workflow.py:169-209](), [finrobot/functional/rag.py]()

## Integration with Other Systems

The Agent Framework integrates with other components of the FinRobot platform:

1.  **Data Sources**: Agents access market data via `FinnHubUtils`, `YFinanceUtils`, and `FMPUtils` [finrobot/agents/agent_library.py:42-45]().
2.  **Analysis Tools**: Agents utilize specialized functional modules like `ReportChartUtils` and `ReportAnalysisUtils` for report generation [finrobot/agents/agent_library.py:76-77]().
3.  **Coding Utilities**: `CodingUtils` provides file management and code modification tools [finrobot/toolkits.py:57-79]().

Sources: [finrobot/agents/agent_library.py:41-78](), [finrobot/toolkits.py:54-82]()

## Conclusion

The Agent Framework provides a flexible foundation for building AI-powered financial agents. Its modular design supports a wide range of use cases, from simple single-agent tasks to complex multi-agent collaborations. By leveraging the framework's capabilities, developers can quickly create specialized financial assistants with access to various data sources and analysis tools.

For more detailed information about specific components:
- Single Assistant implementations: [Single Assistant Workflows](#2.1)
- Multi-Agent implementations: [Multi-Assistant Workflows](#2.2)
- RAG integration: [RAG Integration](#2.3)

---

# Page: Single Assistant Workflows

# Single Assistant Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [agent_builder_demo.py](agent_builder_demo.py)
- [configs/save_config_forecaster.json](configs/save_config_forecaster.json)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/utils.py](finrobot/agents/utils.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [tutorials_beginner/agent_annual_report.ipynb](tutorials_beginner/agent_annual_report.ipynb)

</details>



This page documents the implementation and usage of single agent workflows in the FinRobot platform. Single Assistant Workflows provide a streamlined approach for deploying AI agents focused on specific financial tasks with a clear perception-brain-action pattern. For multi-agent collaborative workflows, see [Multi-Assistant Workflows](#2.2).

## Architecture Overview

The Single Assistant Workflow architecture is designed around a central assistant agent paired with a user proxy agent that handles code execution and tool invocation. This pairing allows a clean separation between the reasoning capabilities of the AI assistant and the execution environment that interacts with external systems.

### Class Hierarchy

The following diagram illustrates the relationship between the base workflow classes and their specialized implementations.

```mermaid
classDiagram
    class SingleAssistantBase {
        <<abstract>>
        +FinRobot assistant
        +__init__(agent_config, llm_config)
        +chat()*
        +reset()*
    }
    
    class SingleAssistant {
        +UserProxyAgent user_proxy
        +__init__(agent_config, llm_config, is_termination_msg, human_input_mode, max_consecutive_auto_reply, code_execution_config)
        +chat(message, use_cache)
        +reset()
    }
    
    class SingleAssistantRAG {
        +ConversableAgent rag_assistant
        +__init__(agent_config, llm_config, retrieve_config, rag_description)
        +reset()
    }
    
    class SingleAssistantShadow {
        +__init__(agent_config, llm_config)
        #_register_nested_chats()
    }
    
    SingleAssistantBase <|-- SingleAssistant
    SingleAssistant <|-- SingleAssistantRAG
    SingleAssistant <|-- SingleAssistantShadow
```

Sources: [finrobot/agents/workflow.py:103-262]()

## Core Workflow Components

### The FinRobot Base Agent

All single assistant workflows are built around a `FinRobot` agent, which extends AutoGen's `AssistantAgent` [finrobot/agents/workflow.py:22-22]() with financial domain-specific knowledge and tools.

```mermaid
classDiagram
    class AssistantAgent {
        +name
        +system_message
        +llm_config
    }
    
    class FinRobot {
        +List toolkits
        +__init__(agent_config, system_message, toolkits, proxy)
        +_preprocess_config(config)
        +register_proxy(proxy)
    }
    
    AssistantAgent <|-- FinRobot
```

The `FinRobot` agent constructor handles:
- **Configuration Preprocessing**: It extracts "responsibilities" and "group_desc" to format a comprehensive system message using `role_system_message` and `leader_system_message` templates [finrobot/agents/workflow.py:60-97]().
- **Library Lookup**: If `agent_config` is a string, it retrieves the configuration from the `library` defined in `agent_library.py` [finrobot/agents/workflow.py:33-37]().
- **Toolkit Registration**: Tools are registered via `register_toolkits` to both the assistant and the proxy [finrobot/agents/workflow.py:99-100]().

Sources: [finrobot/agents/workflow.py:22-101](), [finrobot/agents/agent_library.py:1-81]()

### The Basic Single Assistant Pattern

The standard `SingleAssistant` workflow connects a `FinRobot` agent with a `UserProxyAgent` [finrobot/agents/workflow.py:142-149]() and provides methods for initiating and managing conversations.

```mermaid
sequenceDiagram
    participant User
    participant SA as "SingleAssistant"
    participant Assistant as "FinRobot (AssistantAgent)"
    participant UserProxy as "User_Proxy (UserProxyAgent)"
    participant Tool as "External Toolkit (e.g., YFinanceUtils)"
    
    User->>SA: chat(message)
    SA->>UserProxy: initiate_chat(assistant, message)
    UserProxy->>Assistant: Send user message
    Assistant->>UserProxy: Suggest tool call (LLM Decision)
    UserProxy->>Tool: Execute function (Code Execution)
    Tool-->>UserProxy: Return result
    UserProxy->>Assistant: Tool execution results
    Assistant->>UserProxy: Response / TERMINATE
    UserProxy->>SA: Conversation ends
    SA->>SA: reset() (Calls user_proxy.reset() & assistant.reset())
    SA-->>User: Return results
```

Sources: [finrobot/agents/workflow.py:125-167](), [tutorials_beginner/agent_annual_report.ipynb:65-74]()

## Single Assistant Workflow Types

### 1. Basic Single Assistant

The standard workflow connects a FinRobot assistant to a user proxy that can execute code and tools.

Key characteristics:
- **Encapsulation**: Manages the `User_Proxy` and `assistant` life cycle [finrobot/agents/workflow.py:142-150]().
- **Cache Support**: The `chat` method supports disk-based caching via `autogen.cache.Cache` [finrobot/agents/workflow.py:153-159]().
- **Automatic Reset**: Agents are reset after every `chat` call to ensure a clean state for subsequent tasks [finrobot/agents/workflow.py:161-166]().

Sources: [finrobot/agents/workflow.py:125-167]()

### 2. Single Assistant with RAG

The `SingleAssistantRAG` extends the basic workflow by integrating Retrieval-Augmented Generation capabilities.

```mermaid
flowchart TD
    A["User Query"] --> B["SingleAssistantRAG"]
    B --> C["FinRobot Assistant"]
    C -- "Suggest Tool Call" --> D["RAG Function (rag_func)"]
    D --> E["get_rag_function()"]
    E --> F["RetrieveUserProxyAgent"]
    F --> G["Vector DB / Context Retrieval"]
    G --> H["RAG Assistant"]
    H --> I["Formatted Context"]
    I --> C
    C -- "Final Analysis" --> J["User Proxy (Executor)"]
    J --> B
```

Key features:
- **RAG Function Injection**: Uses `get_rag_function` to create a retrieval tool [finrobot/agents/workflow.py:197-197]().
- **Dual Registration**: The RAG function is registered with the `assistant` as the caller and the `user_proxy` as the executor [finrobot/agents/workflow.py:199-204]().

Sources: [finrobot/agents/workflow.py:169-209](), [finrobot/functional/rag.py]()

### 3. Single Assistant with Shadow

The `SingleAssistantShadow` implements a shadow agent pattern. It is designed to handle isolated, complex reasoning tasks or long-context document processing without cluttering the main conversation history.

Key features:
- **Shadow Agent Creation**: It initializes a second agent (the "Shadow") with the same configuration but appends "_Shadow" to the name [finrobot/agents/workflow.py:236-241]().
- **Nested Chat Registration**: It uses `register_nested_chat` to trigger the shadow agent when specific conditions are met [finrobot/agents/workflow.py:249-261]().

Sources: [finrobot/agents/workflow.py:211-262]()

## Implementation Details

### Nested Chat and Triggers

The shadow workflow relies on utility functions to manage transitions between the primary assistant and the shadow assistant.

| Function | File Location | Purpose |
|----------|---------------|---------|
| `instruction_trigger` | `finrobot/agents/utils.py:5-7` | Returns `True` if the message contains the string "instruction & resources saved to". |
| `instruction_message` | `finrobot/agents/utils.py:10-16` | Reads an instruction from a text file path extracted from the last message. |
| `_register_nested_chats` | `finrobot/agents/workflow.py:249-261` | Configures the `user_proxy` to delegate tasks to the `shadow_agent` when the trigger is fired. |

Sources: [finrobot/agents/utils.py:5-16](), [finrobot/agents/workflow.py:249-261]()

### Agent Library and Toolkits

The platform provides a `library` of predefined agent configurations. For example, the `Expert_Investor` agent is configured with specific tools for SEC reporting and PDF generation.

| Agent Name | Primary Toolkits | Source |
|------------|------------------|--------|
| `Market_Analyst` | `FinnHubUtils`, `YFinanceUtils` | [finrobot/agents/agent_library.py:39-47]() |
| `Expert_Investor` | `FMPUtils`, `ReportLabUtils`, `ReportAnalysisUtils`, `ReportChartUtils` | [finrobot/agents/agent_library.py:49-79]() |

## Usage Examples

### Basic Assistant Usage
```python
from finrobot.agents.workflow import SingleAssistant

assistant = SingleAssistant(
    "Market_Analyst",
    llm_config=llm_config
)
assistant.chat("Get the latest news for NVDA.")
```

### Shadow Assistant for Annual Reports
The `SingleAssistantShadow` is frequently used for generating complex PDF reports from SEC filings, as seen in the beginner tutorial.

```python
from finrobot.agents.workflow import SingleAssistantShadow

assistant = SingleAssistantShadow(
    "Expert_Investor",
    llm_config,
    human_input_mode="TERMINATE",
)
assistant.chat("Write an annual report based on Microsoft's 2023 10-k report, format it into a pdf.")
```

Sources: [tutorials_beginner/agent_annual_report.ipynb:68-73](), [tutorials_beginner/agent_annual_report.ipynb:85-95]()

---

# Page: Multi-Assistant Workflows

# Multi-Assistant Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/investment_group.py](experiments/investment_group.py)
- [experiments/portfolio_optimization.py](experiments/portfolio_optimization.py)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/prompts.py](finrobot/agents/prompts.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [finrobot/data_source/fmp_utils.py](finrobot/data_source/fmp_utils.py)
- [finrobot/data_source/reddit_utils.py](finrobot/data_source/reddit_utils.py)

</details>



This document details the implementation and usage of multi-agent collaborative workflows in the FinRobot platform. These workflows enable coordinating multiple specialized AI agents to solve complex financial tasks through structured collaboration patterns. For single-agent implementations, see [Single Assistant Workflows](2.1), and for retrieval-augmented generation capabilities, see [RAG Integration](2.3).

## Architecture Overview

The FinRobot platform provides two primary multi-assistant workflow implementations. Both inherit from `MultiAssistantBase` [finrobot/agents/workflow.py:269-354](), which handles the initialization of the underlying `FinRobot` agents and the `UserProxyAgent`.

```mermaid
classDiagram
    class MultiAssistantBase {
        <<abstract>>
        +UserProxyAgent user_proxy
        +List~ConversableAgent~ agents
        +ConversableAgent representative
        +__init__(group_config, llm_config)
        +_init_agents()
        +_get_representative()*
        +chat(message, use_cache)
        +reset()
    }
    
    class MultiAssistant {
        +GroupChat group_chat
        +GroupChatManager representative
        +_get_representative()
    }
    
    class MultiAssistantWithLeader {
        +FinRobot leader
        +_get_representative()
    }
    
    MultiAssistantBase <|-- MultiAssistant
    MultiAssistantBase <|-- MultiAssistantWithLeader
```

Sources: [finrobot/agents/workflow.py:269-354]()

## Group Chat Workflow

The `MultiAssistant` class implements a group chat workflow where multiple agents collaborate as peers in a shared conversation space [finrobot/agents/workflow.py:356-394]().

```mermaid
graph TD
    subgraph "MultiAssistant_Workflow"
        User["User"] 
        UP["UserProxyAgent"]
        GCM["GroupChatManager"]
        
        subgraph "GroupChat"
            A1["FinRobot_Agent_1"]
            A2["FinRobot_Agent_2"]
            A3["FinRobot_Agent_3"]
        end
        
        User -- "1. initiates chat" --> UP
        UP -- "2. forwards message" --> GCM
        GCM -- "3. manages conversation" --> GroupChat
        A1 <-- "4. collaborate" --> A2
        A2 <-- "4. collaborate" --> A3
        A3 <-- "4. collaborate" --> A1
        GroupChat -- "5. final response" --> UP
        UP -- "6. delivers result" --> User
    end
```

The workflow uses AutoGen's `GroupChat` and `GroupChatManager` mechanisms. A custom speaker selection function `_get_speaker_selection_func` is used to determine which agent should speak next based on the task description and agent profiles [finrobot/agents/workflow.py:372-386](). The `GroupChatManager` serves as the `representative` agent that externally represents the entire group when nested in larger workflows [finrobot/agents/workflow.py:392-394]().

Sources: [finrobot/agents/workflow.py:356-394]()

## Leader-Based Workflow

The `MultiAssistantWithLeader` class implements a hierarchical hub-and-spoke workflow where a leader agent coordinates specialized agents [finrobot/agents/workflow.py:397-469]().

```mermaid
graph TD
    User["User"] -- "1. task" --> UserProxy["UserProxyAgent"]
    UserProxy -- "2. forward" --> Leader["FinRobot_Leader"]
    
    Leader -- "3a. nested_chat [Agent_1]" --> A1["FinRobot_Agent_1"]
    Leader -- "3b. nested_chat [Agent_2]" --> A2["FinRobot_Agent_2"]
    Leader -- "3c. nested_chat [Agent_3]" --> A3["FinRobot_Agent_3"]
    
    A1 -- "4a. response" --> Leader
    A2 -- "4b. response" --> Leader
    A3 -- "4c. response" --> Leader
    
    Leader -- "5. integrated result" --> UserProxy
    UserProxy -- "6. final response" --> User
```

In this workflow:
1. A leader agent (an instance of `FinRobot`) is designated to coordinate the team [finrobot/agents/workflow.py:418-421]().
2. The leader uses `register_nested_chats` to communicate with subordinates [finrobot/agents/workflow.py:441-456]().
3. Communication is triggered by the `order_trigger` utility, which detects patterns like `[<name of staff>]` in the leader's output [finrobot/agents/utils.py:19-24]().
4. The `order_message` function extracts the specific instruction for the subordinate agent [finrobot/agents/utils.py:26-33]().

Sources: 
- [finrobot/agents/workflow.py:397-469]()
- [finrobot/agents/utils.py:19-33]()
- [finrobot/agents/prompts.py:4-21]()

## Configuration and Prompting

Workflows are configured using structured dictionaries. The `FinRobot` class pre-processes these configs to generate system messages based on titles and responsibilities [finrobot/agents/workflow.py:60-97]().

### Prompt Templates
- **Leader Message**: Uses `leader_system_message` to instruct the agent on how to issue orders in the format `[<name of staff>] <order>` [finrobot/agents/prompts.py:4-21]().
- **Role Message**: Uses `role_system_message` to define specific responsibilities for subordinates [finrobot/agents/prompts.py:22-29]().
- **Order Template**: Used during nested chats to ensure subordinates follow the leader's specific instructions [finrobot/agents/prompts.py:30-41]().

Sources:
- [finrobot/agents/workflow.py:60-97]()
- [finrobot/agents/prompts.py:1-41]()

## Investment Group Experiment

The platform supports complex hierarchical organization, as seen in the portfolio optimization experiment. This experiment uses a `CIO` (Chief Investment Officer) as a top-level leader overseeing three sub-groups: Market Sentiment, Risk Assessment, and Fundamental Analysts [experiments/investment_group.py:3-11]().

```mermaid
graph TD
    subgraph "Main_Group [MultiAssistantWithLeader]"
        CIO["CIO (Leader)"]
        SG1_Rep["SentimentGroup_Rep"]
        SG2_Rep["RiskGroup_Rep"]
        SG3_Rep["FundamentalGroup_Rep"]
    end
    
    subgraph "Market_Sentiment_Group [MultiAssistantWithLeader]"
        SG1_Leader["Senior Market Sentiment Analyst"]
        SA1["Market Sentiment Analyst"]
        SA2["Junior Market Sentiment Analyst"]
        
        SG1_Leader -- "nested_chat" --> SA1
        SG1_Leader -- "nested_chat" --> SA2
        SG1_Rep -- "is" --> SG1_Leader
    end
    
    subgraph "Fundamental_Analysis_Group [MultiAssistant]"
        FA1["Fundamental Analyst 1"]
        FA2["Fundamental Analyst 2"]
        SG3_Rep -- "is" --> GCM["GroupChatManager"]
    end
    
    CIO -- "delegates to" --> SG1_Rep
    CIO -- "delegates to" --> SG2_Rep
    CIO -- "delegates to" --> SG3_Rep
```

### Implementation Details
- **Nested Groups**: Each group can be either a `MultiAssistant` or `MultiAssistantWithLeader` [experiments/portfolio_optimization.py:56-70]().
- **Representatives**: The `representative` property of a group (either the leader or the `GroupChatManager`) is passed to the higher-level `Main_Group` [experiments/portfolio_optimization.py:80-87]().
- **Tool Integration**: Tools like `get_rag_function` are registered to individual agents within the groups to allow them to query specific financial documents (e.g., PDD's 2022 20-F) [experiments/portfolio_optimization.py:38-46, 72-78]().

Sources:
- [experiments/portfolio_optimization.py:48-87]()
- [experiments/investment_group.py:1-163]()

## Integration with Financial Data Tools

Agents in these workflows are equipped with specialized toolkits from the `finrobot.data_source` module. For example:
- **Market Sentiment Analysts**: Use `FinnHubUtils.get_company_news` and `RedditUtils.get_reddit_posts` [experiments/investment_group.py:35-38]().
- **Fundamental Analysts**: Use `FMPUtils.get_financial_metrics` and `FMPUtils.get_sec_report` [finrobot/data_source/fmp_utils.py:65-71, 149-153]().

Sources:
- [finrobot/data_source/fmp_utils.py:29-180]()
- [finrobot/data_source/reddit_utils.py:32-103]()
- [finrobot/agents/agent_library.py:39-79]()

---

# Page: RAG Integration

# RAG Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/functional/rag.py](finrobot/functional/rag.py)
- [finrobot/functional/ragquery.py](finrobot/functional/ragquery.py)
- [report/2023-07-27_10-K_msft-20230630.htm.pdf](report/2023-07-27_10-K_msft-20230630.htm.pdf)
- [tutorials_beginner/agent_rag_earnings_call_sec_filings.ipynb](tutorials_beginner/agent_rag_earnings_call_sec_filings.ipynb)
- [tutorials_beginner/agent_rag_qa.ipynb](tutorials_beginner/agent_rag_qa.ipynb)
- [tutorials_beginner/agent_rag_qa_up.ipynb](tutorials_beginner/agent_rag_qa_up.ipynb)

</details>



## Purpose

This document describes the Retrieval-Augmented Generation (RAG) integration in the FinRobot platform. RAG enhances language model capabilities by retrieving and incorporating relevant information from external documents during the generation process. In FinRobot, RAG enables agents to access information from specialized financial documents such as SEC filings (10-K, 10-Q) and earnings call transcripts, allowing for accurate, data-backed responses.

## Architecture Overview

RAG integration in FinRobot is implemented through a combination of functional utilities for database management and specialized agent configurations.

```mermaid
graph TD
    User["User"] --> SingleAssistantRAG["SingleAssistantRAG"]
    
    subgraph "Natural Language Space"
        SingleAssistantRAG -- "Natural Language Query" --> retrieve_content["retrieve_content (Annotated[str])"]
        SingleAssistantRAG -- "Question + Quarter/Form" --> query_database_earnings_call["query_database_earnings_call"]
        SingleAssistantRAG -- "Question + Form Name" --> query_database_unstructured_sec["query_database_unstructured_sec"]
    end
    
    subgraph "Code Entity Space"
        retrieve_content -- "Calls" --> RAG_Assistant["RetrieveUserProxyAgent (rag.py)"]
        query_database_earnings_call -- "Uses" --> Chroma_Earnings["Chroma DB (earnings-call-db)"]
        query_database_unstructured_sec -- "Uses" --> Chroma_SEC["Chroma DB (sec-filings-db)"]
        RAG_Assistant -- "Similarity Search" --> Chroma_Generic["Chroma DB (Generic)"]
    end
    
    subgraph "Data Sources"
        Chroma_Earnings --> EarningsTranscripts["Earnings Call Transcripts"]
        Chroma_SEC --> SECFilings["SEC 10-K/10-Q Filings"]
        EarningsTranscripts -- "Extracted by" --> get_data["get_data (finance_data.py)"]
    end
```

Sources: [finrobot/functional/rag.py:1-73](), [finrobot/functional/ragquery.py:17-157](), [tutorials_beginner/agent_rag_qa.ipynb:17-19]()

## Core Components

### RAG Function Module (`rag.py`)

The `rag.py` module provides a generic framework for integrating autogen's `RetrieveUserProxyAgent` into any agent workflow.

*   **`get_rag_function`**: A factory function that initializes a `RetrieveUserProxyAgent` (named `RAG_Assistant`) and returns a wrapper function `retrieve_content` which can be registered as a tool [finrobot/functional/rag.py:14-73]().
*   **`PROMPT_RAG_FUNC`**: A default prompt template that instructs the LLM on how to handle retrieved context and when to ask for more information [finrobot/functional/rag.py:5-11]().

### Specialized RAG Utilities (`ragquery.py`)

The `ragquery.py` module contains high-level functions to build and query domain-specific vector databases for financial analysis.

| Function | Data Source | Key Features |
|----------|-------------|--------------|
| `rag_database_earnings_call` | Earnings Call Transcripts | Filters by `quarter` and `speaker` metadata [finrobot/functional/ragquery.py:17-97](). |
| `rag_database_sec` | SEC Filings (10-K, 10-Q) | Supports unstructured text or Markdown-based parsing (via `FROM_MARKDOWN`) [finrobot/functional/ragquery.py:105-157](). |

#### Earnings Call RAG Flow
This utility uses `SentenceTransformerEmbeddings` ("all-MiniLM-L6-v2") and a `RecursiveCharacterTextSplitter` with a chunk size of 1024 [finrobot/functional/ragquery.py:24-30](). It performs a similarity search with a metadata filter to ensure the retrieved context matches the requested financial quarter and relevant speakers mentioned in the query [finrobot/functional/ragquery.py:66-79]().

#### SEC Filings RAG Flow
The `rag_database_sec` function retrieves data via `get_data` and indexes it into a Chroma collection named `sec_filings` [finrobot/functional/ragquery.py:111-119](). Queries can target specific forms (e.g., "10-K" or "10-Q2") using metadata filters [finrobot/functional/ragquery.py:135-141]().

Sources: [finrobot/functional/ragquery.py:17-157]()

## Implementation and Workflow

The following diagram maps the code execution flow when an agent uses the `ragquery` utilities.

```mermaid
sequenceDiagram
    participant Agent as "Planner Admin (ConversableAgent)"
    participant Tool as "query_database_earnings_call"
    participant Chroma as "Chroma DB (earnings-call-db)"
    participant Data as "finance_data.get_data"

    Note over Agent, Data: Initialization Phase
    Agent->>Data: get_data(ticker, year, 'earnings_calls')
    Data-->>Agent: earnings_docs, quarter_vals, speakers
    Agent->>Chroma: Chroma.from_documents(split_docs)
    
    Note over Agent, Data: Query Phase
    Agent->>Tool: question="AI strategy", quarter="Q3"
    Tool->>Chroma: similarity_search(filter={"quarter": "Q3"})
    Chroma-->>Tool: List[Document]
    Tool-->>Agent: Formatted String (Speaker: Text)
```

Sources: [finrobot/functional/ragquery.py:17-97](), [tutorials_beginner/agent_rag_qa_up.ipynb:101-218]()

## Usage Examples

### Generic Document RAG
Using `SingleAssistantRAG` to analyze a local PDF report:

```python
from finrobot.agents.workflow import SingleAssistantRAG

assistant = SingleAssistantRAG(
    "Data_Analyst",
    llm_config,
    retrieve_config={
        "task": "qa",
        "docs_path": ["../report/MSFT_2023_Annual_Report.pdf"],
        "chunk_token_size": 1000,
        "collection_name": "msft_analysis",
        "get_or_create": True,
    }
)
assistant.chat("Summarize the income statement.")
```

Sources: [tutorials_beginner/agent_rag_qa.ipynb:28-317]()

### SEC & Earnings Call Integration
In a multi-tool setup, agents can select between SEC filings and earnings calls:

```python
# Setup databases
query_db_earnings, quarters, speakers = rag_database_earnings_call(ticker="NVDA", year="2023")
query_db_sec, forms = rag_database_sec(ticker="NVDA", year="2023")

# Register tools to an Autogen agent
from autogen import register_function
register_function(
    query_db_earnings,
    caller=planner_agent,
    executor=tool_proxy,
    name="query_database_earnings_call",
    description="Tool to query earnings call transcripts"
)
```

Sources: [tutorials_beginner/agent_rag_qa_up.ipynb:101-218](), [finrobot/functional/ragquery.py:17-157]()

## Best Practices

1.  **Metadata Filtering**: When querying earnings calls, always specify the `quarter` to avoid cross-quarter data contamination [finrobot/functional/ragquery.py:55]().
2.  **Speaker Context**: The `rag_database_earnings_call` logic attempts to match speaker names within the query to filter results, providing more relevant quotes [finrobot/functional/ragquery.py:60-64]().
3.  **Chunking Strategy**: For complex financial reports, use `RecursiveCharacterTextSplitter` with an overlap (e.g., 100 characters) to maintain context across boundaries [finrobot/functional/ragquery.py:26-29]().
4.  **Markdown Parsing**: For high-precision RAG over SEC filings, set `FROM_MARKDOWN=True` in `rag_database_sec` to utilize header-based splitting [finrobot/functional/ragquery.py:159-166]().

Sources: [finrobot/functional/ragquery.py:17-166]()

---

# Page: Financial Data Sources

# Financial Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config_api_keys](config_api_keys)
- [finrobot/data_source/__init__.py](finrobot/data_source/__init__.py)
- [finrobot/data_source/finnlp_utils.py](finrobot/data_source/finnlp_utils.py)
- [finrobot/functional/__init__.py](finrobot/functional/__init__.py)
- [finrobot/utils.py](finrobot/utils.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the financial data source utilities integrated into the FinRobot platform. It covers the available data providers, integration patterns, and how these sources are registered within the system's `DataOps` layer.

For specific details about working with particular market data APIs, see [Market Data APIs](#3.1). For information about SEC filings integration, see [SEC Filings and Reports](#3.2). For social media and alternative data sources, see [Alternative Data Sources](#3.3).

## Data Source Architecture

The FinRobot platform integrates multiple financial data providers through a consistent utility-based architecture. Each data source is encapsulated in a dedicated utility class within the `finrobot.data_source` package.

### Data Source Integration Model

The following diagram illustrates how data utilities bridge the gap between external APIs and the internal Agent Perception system.

```mermaid
graph TD
    subgraph "External_Data_Providers"
        FHP_API["FinnHub API"]
        YF_API["Yahoo Finance"]
        FMP_API["FMP API"]
        SEC_EDGAR["SEC EDGAR"]
        RED_API["Reddit API"]
    end
    
    subgraph "finrobot.data_source_Entities"
        DS1["FinnHubUtils"]
        DS2["YFinanceUtils"]
        DS3["FMPUtils"]
        DS4["SECUtils"]
        DS5["RedditUtils"]
        DS6["FinNLPUtils"]
    end
    
    subgraph "Internal_Consumers"
        Perception["Agent Perception Module"]
        RA["ReportAnalysisUtils"]
        BT["BackTraderUtils"]
    end
    
    FHP_API --> DS1
    YF_API --> DS2
    FMP_API --> DS3
    SEC_EDGAR --> DS4
    RED_API --> DS5
    
    DS1 --> Perception
    DS2 --> Perception
    DS3 --> Perception
    DS4 --> Perception
    DS5 --> Perception
    DS6 --> Perception
    
    DS1 --> RA
    DS2 --> BT
    DS3 --> RA
    DS4 --> RA
```

Sources: [finrobot/data_source/__init__.py:3-14](), [finrobot/functional/__init__.py:1-4]()

## Available Data Sources

FinRobot integrates with the following financial data sources, most of which are exported via the main data source entry point [finrobot/data_source/__init__.py:10]().

| Data Source | Utility Class | API Key Required | Primary Use Cases |
|-------------|--------------|------------------|-------------------|
| **Finnhub** | `FinnHubUtils` | Yes | Market news, basic financials, company profiles. |
| **Yahoo Finance** | `YFinanceUtils` | No | Historical OHLCV price data and stock info. |
| **Financial Modeling Prep** | `FMPUtils` | Yes | Financial statements (10-K/Q data), ratios, and metrics. |
| **SEC** | `SECUtils` | Yes | Regulatory filings, section extraction, and PDF reports. |
| **Reddit** | `RedditUtils` | Yes | Social sentiment analysis (e.g., r/wallstreetbets). |
| **FinNLP** | `FinNLPUtils` | Varies | Streaming news from CNBC, Yicai, and StockTwits. |

Sources: [finrobot/data_source/__init__.py:3-14](), [finrobot/data_source/finnlp_utils.py:60-65]()

## Configuration and Authentication

Most data sources require API keys. FinRobot centralizes these in a configuration structure that is typically loaded into environment variables using `register_keys_from_json`.

### API Keys Mapping
The system expects keys to be defined in a JSON format as seen in [config_api_keys:2-9](). These are mapped to environment variables used by the utility classes.

```json
{
    "FINNHUB_API_KEY": "YOUR_FINNHUB_API_KEY",
    "FMP_API_KEY": "YOUR_FMP_API_KEY",
    "SEC_API_KEY": "YOUR_SEC_API_KEY",
    "REDDIT_CLIENT_ID": "YOUR_REDDIT_CLIENT_ID",
    "REDDIT_CLIENT_SECRET": "YOUR_REDDIT_CLIENT_SECRET"
}
```

The utility function `register_keys_from_json` in [finrobot/utils.py:31-35]() iterates through this JSON and populates `os.environ` for global access by the data modules.

Sources: [config_api_keys:1-9](), [finrobot/utils.py:31-35]()

## Data Processing Patterns

Data sources in FinRobot often return `pandas.DataFrame` objects. The system provides a `save_output` helper to standardize how this data is persisted to disk for the agents to read later.

### Logic Flow: Natural Language to Code Entity

This diagram shows how a user's request for "news" is resolved through the `FinNLPUtils` streaming logic.

```mermaid
sequenceDiagram
    participant User as "User/Agent"
    participant Utils as "FinNLPUtils"
    participant SD as "streaming_download"
    participant Source as "CNBC_Streaming/Yicai_Streaming"
    participant Save as "save_output"

    User->>Utils: cnbc_news_download(keyword, rounds)
    Utils->>SD: calls streaming_download with CNBC_Streaming
    SD->>Source: downloader.download_streaming_search(keyword)
    Source-->>SD: returns raw dataframe
    SD->>Save: save_output(selected, tag, save_path)
    Save-->>User: returns DataFrame [pandas.DataFrame]
```

Sources: [finrobot/data_source/finnlp_utils.py:32-43](), [finrobot/data_source/finnlp_utils.py:66-72](), [finrobot/utils.py:21-25]()

## Extensibility and Conditional Imports

The platform is designed to be modular. For instance, `FinNLPUtils` is only registered in the `__all__` export list if the `finnlp` package is detected in the environment.

```python
if importlib.util.find_spec("finnlp") is not None:
    from .finnlp_utils import FinNLPUtils
    __all__.append("FinNLPUtils")
```

Sources: [finrobot/data_source/__init__.py:12-14]()

## Summary

Financial data sources in FinRobot provide the "Perception" layer for AI agents. By standardizing diverse APIs into a common set of utility classes (`FinnHubUtils`, `YFinanceUtils`, etc.), the platform allows agents to query complex financial datasets using simple Python method calls.

For details on specific implementations:
- See [Market Data APIs](#3.1) for price and statement data.
- See [SEC Filings and Reports](#3.2) for regulatory document processing.
- See [Alternative Data Sources](#3.3) for sentiment and social media streaming.

---

# Page: Market Data APIs

# Market Data APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/investment_group.py](experiments/investment_group.py)
- [finrobot/data_source/finance_data.py](finrobot/data_source/finance_data.py)
- [finrobot/data_source/finnhub_utils.py](finrobot/data_source/finnhub_utils.py)
- [finrobot/data_source/fmp_utils.py](finrobot/data_source/fmp_utils.py)
- [finrobot/data_source/yfinance_utils.py](finrobot/data_source/yfinance_utils.py)

</details>



This document provides a comprehensive guide to the market data APIs integrated into the FinRobot platform. The Market Data APIs provide standardized access to financial and market data from multiple providers, serving as the foundation for the platform's financial analysis capabilities. For information about alternative data sources like social media and sentiment analysis, see [Alternative Data Sources](3.3).

## Overview

FinRobot integrates with three primary financial data providers:
- **Financial Modeling Prep (FMP)**: Specialized in financial statements, historical metrics, and SEC filing links.
- **Yahoo Finance (YFinance)**: Primary source for historical price data (OHLCV), dividends, and real-time stock info.
- **Finnhub**: Used for company profiles, market news, and basic financial ratios.

### Data Source Integration Architecture

```mermaid
graph TD
    subgraph "FinRobot Platform"
        subgraph "Market Data APIs"
            direction TB
            FMPUtils["FMPUtils"]
            YFinanceUtils["YFinanceUtils"]
            FinnHubUtils["FinnHubUtils"]
        end
        
        AgentFramework["Agent Framework"]
        FinancialAnalysis["Financial Analysis Tools"]
        ReportGeneration["Report Generation"]
    end
    
    subgraph "External Data Sources"
        FMP["Financial Modeling Prep API"]
        YFinance["Yahoo Finance API"]
        Finnhub["Finnhub API"]
    end
    
    FMP --> FMPUtils
    YFinance --> YFinanceUtils
    Finnhub --> FinnHubUtils
    
    FMPUtils --> AgentFramework
    YFinanceUtils --> AgentFramework
    FinnHubUtils --> AgentFramework
    
    FMPUtils --> FinancialAnalysis
    YFinanceUtils --> FinancialAnalysis
    FinnHubUtils --> FinancialAnalysis
    
    FinancialAnalysis --> ReportGeneration
```

Sources: [finrobot/data_source/fmp_utils.py:29](), [finrobot/data_source/yfinance_utils.py:21](), [finrobot/data_source/finnhub_utils.py:32]()

### Available Data Types by Provider

```mermaid
graph LR
    subgraph "Market Data APIs"
        FMPUtils["FMPUtils"]
        YFinanceUtils["YFinanceUtils"]
        FinnHubUtils["FinnHubUtils"]
    end
    
    subgraph "Data Categories"
        StockPrices["Stock Prices (OHLCV)"]
        CompanyProfiles["Company Profiles"]
        FinancialStatements["Financial Statements"]
        SECFilings["SEC Filings Links"]
        AnalystData["Analyst Recommendations"]
        CompanyNews["Company News"]
        FinancialMetrics["Financial Metrics & Ratios"]
    end
    
    YFinanceUtils --> StockPrices
    YFinanceUtils --> CompanyProfiles
    YFinanceUtils --> FinancialStatements
    YFinanceUtils --> AnalystData
    
    FMPUtils --> SECFilings
    FMPUtils --> FinancialMetrics
    
    FinnHubUtils --> CompanyProfiles
    FinnHubUtils --> CompanyNews
    FinnHubUtils --> FinancialMetrics
```

Sources: [finrobot/data_source/fmp_utils.py:31-152](), [finrobot/data_source/yfinance_utils.py:23-97](), [finrobot/data_source/finnhub_utils.py:34-134]()

## Common API Design Patterns

All market data APIs in FinRobot follow consistent design patterns:

1.  **Initialization Decorators**: Utility classes use decorators like `init_fmp_api` or `init_finnhub_client` to validate environment variables before execution [finrobot/data_source/fmp_utils.py:13-25](), [finrobot/data_source/finnhub_utils.py:13-28]().
2.  **Ticker Auto-Initialization**: `YFinanceUtils` uses `init_ticker` to automatically instantiate `yf.Ticker` objects from a string symbol [finrobot/data_source/yfinance_utils.py:9-17]().
3.  **Standardized Output**: Most methods return `pandas.DataFrame` or formatted strings, often supporting a `save_path` parameter to cache results locally [finrobot/data_source/yfinance_utils.py:31-32](), [finrobot/data_source/finnhub_utils.py:67-68]().

### API Initialization Pattern

```mermaid
flowchart TD
    start["Function Call"] --> checkKey["Check for API Key in Environment Variables"]
    checkKey -->|"Key Found"| initClient["Initialize API Client / Global Key"]
    checkKey -->|"Key Not Found"| errorMessage["Print Error & Return None"]
    initClient --> executeFunction["Execute Function Logic"]
    executeFunction --> returnResults["Return Results (DF/Str/Dict)"]
    errorMessage --> endNode["End"]
    returnResults --> endNode
```

Sources: [finrobot/data_source/fmp_utils.py:13-25](), [finrobot/data_source/finnhub_utils.py:13-28]()

## Financial Modeling Prep (FMP) API

The `FMPUtils` class provides high-level access to the Financial Modeling Prep API, focusing on valuation metrics and filing discovery.

### FMP Available Methods

| Method | Description | Key Code Logic |
|--------|-------------|----------------|
| `get_target_price` | Returns a range and median of analyst price targets [finrobot/data_source/fmp_utils.py:31-34](). | Calculates min, max, and median from JSON response [finrobot/data_source/fmp_utils.py:57](). |
| `get_sec_report` | Retrieves the direct link to a company's 10-K filing [finrobot/data_source/fmp_utils.py:65-72](). | Filters by year or returns the latest "finalLink" [finrobot/data_source/fmp_utils.py:85-95](). |
| `get_historical_market_cap` | Fetches market capitalization for a specific date [finrobot/data_source/fmp_utils.py:99-103](). | Uses `get_next_weekday` to ensure valid trading date [finrobot/data_source/fmp_utils.py:104](). |
| `get_financial_metrics` | Aggregates Revenue, Gross Margin, EPS, and other ratios over several years [finrobot/data_source/fmp_utils.py:149-153](). | Merges data from `/income-statement`, `/ratios`, and `/key-metrics` endpoints [finrobot/data_source/fmp_utils.py:162-166](). |

Sources: [finrobot/data_source/fmp_utils.py:29-180]()

## Yahoo Finance API

`YFinanceUtils` wraps the `yfinance` library to provide easy access to price history and core financial statements.

### Yahoo Finance Available Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| `get_stock_data` | Historical OHLCV data for a specific period [finrobot/data_source/yfinance_utils.py:23-33](). | Calls `ticker.history(start, end)` [finrobot/data_source/yfinance_utils.py:35](). |
| `get_company_info` | Basic metadata (Industry, Sector, Country) [finrobot/data_source/yfinance_utils.py:47-51](). | Parses `ticker.info` dictionary [finrobot/data_source/yfinance_utils.py:53-60](). |
| `get_income_stmt` | Annual/Quarterly income statement [finrobot/data_source/yfinance_utils.py:79-80](). | Returns `ticker.financials` DataFrame [finrobot/data_source/yfinance_utils.py:82](). |
| `get_analyst_recommendations` | Latest consensus recommendation [finrobot/data_source/yfinance_utils.py:97-98](). | Identifies majority voting result from recommendations [finrobot/data_source/yfinance_utils.py:108-111](). |

Sources: [finrobot/data_source/yfinance_utils.py:21-112]()

## Finnhub API

`FinnHubUtils` provides company profiles and curated news streams, often used for sentiment analysis.

### Finnhub Available Methods

| Method | Description | Implementation |
|--------|-------------|----------------|
| `get_company_profile` | Generates a narrative introduction of the company [finrobot/data_source/finnhub_utils.py:34-37](). | Uses a template string to format `company_profile2` data [finrobot/data_source/finnhub_utils.py:42-52](). |
| `get_company_news` | Fetches recent news headlines and summaries [finrobot/data_source/finnhub_utils.py:54-71](). | Randomly samples news if count exceeds `max_news_num` [finrobot/data_source/finnhub_utils.py:84-85](). |
| `get_basic_financials_history` | Historical series of specific ratios (e.g., PE, PB, ROE) [finrobot/data_source/finnhub_utils.py:92-111](). | Filters the `basic_financials` series by date range and selected columns [finrobot/data_source/finnhub_utils.py:121-127](). |

Sources: [finrobot/data_source/finnhub_utils.py:32-132]()

## Integration with Agent Framework

Market Data APIs are primarily registered as toolkits for specialized agents. In multi-agent experiments, different analysts are assigned specific API tools based on their role.

```mermaid
graph TD
    subgraph "Agent Tool Assignment"
        MSA["Market Sentiment Analyst"]
        FA["Fundamental Analyst"]
    end
    
    subgraph "Toolkits (Code Entities)"
        MSA_Tools["FinnHubUtils.get_company_news"]
        FA_Tools_1["FMPUtils.get_financial_metrics"]
        FA_Tools_2["YFinanceUtils.get_stock_data"]
    end
    
    MSA -- "toolkits" --> MSA_Tools
    FA -- "toolkits" --> FA_Tools_1
    FA -- "toolkits" --> FA_Tools_2
```

Sources: [experiments/investment_group.py:35-36](), [experiments/investment_group.py:176-178]()

## Authentication and Setup

To use these APIs, set the following environment variables:

1.  **FMP**: `FMP_API_KEY` (Required for `FMPUtils`) [finrobot/data_source/fmp_utils.py:17-21]().
2.  **Finnhub**: `FINNHUB_API_KEY` (Required for `FinnHubUtils`) [finrobot/data_source/finnhub_utils.py:17-23]().
3.  **YFinance**: No key required (uses public API) [finrobot/data_source/yfinance_utils.py:14]().

### Data Transformation Pipeline

Data typically flows from raw API responses through a transformation layer before reaching the agent:

1.  **Request**: API utility triggers HTTP GET via `requests` or SDK [finrobot/data_source/fmp_utils.py:41]().
2.  **Validation**: Status code check (e.g., `response.status_code == 200`) [finrobot/data_source/fmp_utils.py:44]().
3.  **Parsing**: JSON data is converted to `pandas.DataFrame` or formatted string [finrobot/data_source/finnhub_utils.py:128]().
4.  **Persistence**: If `save_path` is provided, data is saved to disk using `save_output` [finrobot/data_source/finnhub_utils.py:130]().

Sources: [finrobot/data_source/fmp_utils.py:41-61](), [finrobot/data_source/finnhub_utils.py:120-132]()

---

# Page: SEC Filings and Reports

# SEC Filings and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/data_source/earnings_calls_src/__init__.py](finrobot/data_source/earnings_calls_src/__init__.py)
- [finrobot/data_source/earnings_calls_src/earningsData.py](finrobot/data_source/earnings_calls_src/earningsData.py)
- [finrobot/data_source/earnings_calls_src/main_earningsData.py](finrobot/data_source/earnings_calls_src/main_earningsData.py)
- [finrobot/data_source/filings_src/__init__.py](finrobot/data_source/filings_src/__init__.py)
- [finrobot/data_source/filings_src/prepline_sec_filings/__init__.py](finrobot/data_source/filings_src/prepline_sec_filings/__init__.py)
- [finrobot/data_source/filings_src/prepline_sec_filings/api/__init__.py](finrobot/data_source/filings_src/prepline_sec_filings/api/__init__.py)
- [finrobot/data_source/filings_src/prepline_sec_filings/api/app.py](finrobot/data_source/filings_src/prepline_sec_filings/api/app.py)
- [finrobot/data_source/filings_src/secData.py](finrobot/data_source/filings_src/secData.py)
- [finrobot/data_source/marker_sec_src/__init__.py](finrobot/data_source/marker_sec_src/__init__.py)
- [finrobot/data_source/marker_sec_src/pdf_to_md.py](finrobot/data_source/marker_sec_src/pdf_to_md.py)
- [finrobot/data_source/marker_sec_src/pdf_to_md_parallel.py](finrobot/data_source/marker_sec_src/pdf_to_md_parallel.py)
- [finrobot/data_source/marker_sec_src/sec_filings_to_pdf.py](finrobot/data_source/marker_sec_src/sec_filings_to_pdf.py)
- [finrobot/data_source/sec_utils.py](finrobot/data_source/sec_utils.py)
- [finrobot/functional/analyzer.py](finrobot/functional/analyzer.py)
- [finrobot/functional/charting.py](finrobot/functional/charting.py)
- [finrobot/functional/reportlab.py](finrobot/functional/reportlab.py)
- [finrobot/functional/text.py](finrobot/functional/text.py)

</details>



## Purpose and Scope

This document details how FinRobot retrieves, processes, and analyzes SEC filings and reports, particularly focusing on 10-K annual reports. The system enables automated extraction of sections from SEC filings and facilitates detailed financial analysis based on this regulatory data. It also covers advanced PDF-to-Markdown conversion pipelines for unstructured data processing.

## Architecture Overview

The SEC Filings and Reports system integrates with the SEC API to retrieve financial regulatory filings and incorporates functionality to extract specific sections, analyze financial statements, and generate comprehensive reports.

```mermaid
flowchart TD
    User["User/Agent"] --> SECUtils["SECUtils"]
    
    subgraph "SEC API Integration"
        SECUtils --> ExtractorAPI["ExtractorApi"]
        SECUtils --> QueryAPI["QueryApi"]
        SECUtils --> RenderAPI["RenderApi"]
        
        ExtractorAPI --> SECAPI["SEC API"]
        QueryAPI --> SECAPI
        RenderAPI --> SECAPI
    end
    
    subgraph "Data Processing Pipelines"
        SECUtils --> ReportAnalysisUtils["ReportAnalysisUtils"]
        MarkerSEC["marker_sec_src"] --> PDFtoMD["PDF-to-Markdown (Marker)"]
        FilingsSrc["filings_src"] --> Prepline["prepline_sec_filings (FastAPI)"]
    end
    
    subgraph "Analysis & Output"
        ReportAnalysisUtils --> IncomeAnalysis["Income Statement Analysis"]
        ReportAnalysisUtils --> ReportLabUtils["ReportLabUtils"]
        PDFtoMD --> MarkdownOutput["Structured Markdown"]
    end
    
    Cache["Local Cache"] <--> SECUtils
```

Sources: [finrobot/data_source/sec_utils.py:10-200](), [finrobot/data_source/marker_sec_src/__init__.py:1-4](), [finrobot/data_source/filings_src/prepline_sec_filings/api/app.py:14-33]()

## SEC API Integration

The SEC API integration is handled through the `SECUtils` class [finrobot/data_source/sec_utils.py:32](), which provides methods for accessing SEC filings. The system uses three key API interfaces:

1. **ExtractorApi**: Extracts specific sections from SEC filings [finrobot/data_source/sec_utils.py:22]().
2. **QueryApi**: Searches for SEC filings based on criteria [finrobot/data_source/sec_utils.py:23]().
3. **RenderApi**: Retrieves complete filings [finrobot/data_source/sec_utils.py:24]().

### API Authentication

The system requires an SEC API key to function, which must be set as an environment variable `SEC_API_KEY` [finrobot/data_source/sec_utils.py:18](). API initialization is managed through the `init_sec_api` decorator [finrobot/data_source/sec_utils.py:14-28]().

## SEC Filing Retrieval and Conversion

### Metadata and Download
The `SECUtils` class provides several methods for retrieving SEC filings:
- **Metadata**: `get_10k_metadata` searches for filings within a date range [finrobot/data_source/sec_utils.py:34-55]().
- **HTML Download**: `download_10k_filing` saves the filing as an `.htm` file [finrobot/data_source/sec_utils.py:57-90]().
- **PDF Download**: `download_10k_pdf` uses the `PDF_GENERATOR_API` to convert filings to PDF [finrobot/data_source/sec_utils.py:92-137]().

### Section Extraction
The `get_10k_section` method extracts specific items (e.g., Item 7 for MD&A) from a 10-K report [finrobot/data_source/sec_utils.py:139-166](). It utilizes a local cache located at `.cache/sec_utils/` to improve performance [finrobot/data_source/sec_utils.py:10](), [finrobot/data_source/sec_utils.py:183-185]().

### PDF-to-Markdown Pipeline (`marker_sec_src`)
For advanced processing, FinRobot includes a pipeline to convert SEC PDFs into clean Markdown:
1. **sec_save_pdfs**: Searches for filings by CIK and saves them as PDFs [finrobot/data_source/marker_sec_src/sec_filings_to_pdf.py:55-120]().
2. **run_marker**: Converts a single PDF to Markdown using the `marker` library [finrobot/data_source/marker_sec_src/pdf_to_md.py:11-31]().
3. **run_marker_mp**: A parallelized version using `torch.multiprocessing` for batch processing [finrobot/data_source/marker_sec_src/pdf_to_md_parallel.py:69-179]().

Sources: [finrobot/data_source/sec_utils.py:139-200](), [finrobot/data_source/marker_sec_src/sec_filings_to_pdf.py:55-120](), [finrobot/data_source/marker_sec_src/pdf_to_md_parallel.py:143-166]()

## Financial Report Analysis

The `ReportAnalysisUtils` class provides extensive functionality for analyzing financial data extracted from SEC filings.

### Core Analysis Methods
| Method | Description | Source |
| :--- | :--- | :--- |
| `analyze_income_stmt` | Analyzes revenue, margins, and EPS from Item 7. | [finrobot/functional/analyzer.py:24-60]() |
| `analyze_balance_sheet` | Evaluates liquidity, solvency, and equity. | [finrobot/functional/analyzer.py:62-89]() |
| `analyze_cash_flow` | Scrutinizes operating, investing, and financing activities. | [finrobot/functional/analyzer.py:91-118]() |
| `get_risk_assessment` | Extracts and analyzes risk factors from Item 1A. | [finrobot/functional/analyzer.py:186-219]() |

### Workflow: Section Analysis
```mermaid
sequenceDiagram
    participant Agent as "Agent/User"
    participant RAU as "ReportAnalysisUtils"
    participant SEC as "SECUtils"
    participant YF as "YFinanceUtils"
    
    Agent->>RAU: analyze_income_stmt(ticker, fyear)
    RAU->>YF: get_income_stmt(ticker)
    RAU->>SEC: get_10k_section(ticker, fyear, 7)
    SEC-->>RAU: Returns MD&A text
    RAU->>RAU: combine_prompt(instruction, section, table)
    RAU-->>Agent: Returns analysis instructions & resources
```
Sources: [finrobot/functional/analyzer.py:24-60](), [finrobot/functional/analyzer.py:8-13]()

## Report Generation

The `ReportLabUtils` class integrates SEC analyses into PDF reports.

### Build Annual Report
The `build_annual_report` method [finrobot/functional/reportlab.py:29-59]() aggregates:
- **Operating Results**: Summarized income data [finrobot/functional/reportlab.py:32-35]().
- **Market Position**: Geographic and customer share [finrobot/functional/reportlab.py:36-39]().
- **Risk Assessment**: Extracted from SEC filings [finrobot/functional/reportlab.py:44-47]().
- **Charts**: Performance visualizations generated via `ReportChartUtils` [finrobot/functional/reportlab.py:52-57]().

### Document Layout
The system uses a multi-template layout including `TwoColumns` and `OneCol` frames [finrobot/functional/reportlab.py:120-137]() to present financial data and textual analysis side-by-side.

Sources: [finrobot/functional/reportlab.py:84-139](), [finrobot/functional/reportlab.py:194-202]()

## Unstructured Data Pipeline (`filings_src`)

FinRobot includes a FastAPI-based sub-application for processing SEC filings using the `prepline_sec_filings` pipeline [finrobot/data_source/filings_src/prepline_sec_filings/api/app.py:14-20](). This pipeline provides a dedicated `section_router` for granular access to filing sections [finrobot/data_source/filings_src/prepline_sec_filings/api/app.py:33]().

Sources: [finrobot/data_source/filings_src/prepline_sec_filings/api/app.py:11-33]()

---

# Page: Alternative Data Sources

# Alternative Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [config_api_keys](config_api_keys)
- [experiments/portfolio_optimization.py](experiments/portfolio_optimization.py)
- [finrobot/agents/prompts.py](finrobot/agents/prompts.py)
- [finrobot/data_source/finnlp_utils.py](finrobot/data_source/finnlp_utils.py)
- [finrobot/data_source/reddit_utils.py](finrobot/data_source/reddit_utils.py)
- [finrobot/utils.py](finrobot/utils.py)
- [finrobot_equity/core/src/modules/retail_sentiment_client.py](finrobot_equity/core/src/modules/retail_sentiment_client.py)

</details>



This document provides a comprehensive overview of the alternative data sources integrated within the FinRobot platform. Alternative data sources complement traditional financial data (covered in [Market Data APIs](#3.1) and [SEC Filings and Reports](#3.2)) by offering insights from social media, news articles, and retail sentiment indicators. These sources provide valuable market sentiment information and early indicators of market movements not readily apparent in conventional financial data.

## Overview of Alternative Data in FinRobot

FinRobot integrates alternative data through three main utility modules:
1. `RedditUtils` - For accessing financial discussions on Reddit [finrobot/data_source/reddit_utils.py:32-103]().
2. `FinNLPUtils` - For accessing news and social media content via the FinNLP library [finrobot/data_source/finnlp_utils.py:60-174]().
3. `RetailSentimentClient` - For Adanos-backed retail sentiment snapshots [finrobot_equity/core/src/modules/retail_sentiment_client.py:14-15]().

### Alternative Data Architecture

The following diagram bridges the natural language concepts of "Alternative Data" to the specific code entities responsible for their retrieval and processing.

**Alternative Data Source Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        direction TB
        SocialMedia["Social Media Sentiment"]
        StreamingNews["Streaming Financial News"]
        RetailBuzz["Retail Buzz & Alignment"]
    end

    subgraph "Code Entity Space"
        direction TB
        RedditUtils["RedditUtils Class"]
        FinNLPUtils["FinNLPUtils Class"]
        AdanosClient["RetailSentimentClient Class"]
        
        subgraph "Internal Functions"
            stream["streaming_download"]
            snap["get_snapshot"]
            reddit_posts["get_reddit_posts"]
        end
    end

    SocialMedia -.-> RedditUtils
    StreamingNews -.-> FinNLPUtils
    RetailBuzz -.-> AdanosClient

    RedditUtils --> reddit_posts
    FinNLPUtils --> stream
    AdanosClient --> snap

    reddit_posts --> df["pandas.DataFrame"]
    stream --> df
    snap --> dict["Sentiment Dict"]
```
Sources: [finrobot/data_source/reddit_utils.py:32-34](), [finrobot/data_source/finnlp_utils.py:32-32](), [finrobot_equity/core/src/modules/retail_sentiment_client.py:14-15]()

## Reddit Data Integration

`RedditUtils` provides access to financial discussions from popular subreddits, allowing agents to gauge retail investor sentiment.

### Implementation Details

The `RedditUtils` class uses a decorator `init_reddit_client` to ensure the PRAW client is initialized with environment variables `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` before any method execution [finrobot/data_source/reddit_utils.py:10-31]().

The primary method `get_reddit_posts` searches across three subreddits: `wallstreetbets`, `stocks`, and `investing` [finrobot/data_source/reddit_utils.py:66-69]().

**Reddit Data Flow**
```mermaid
sequenceDiagram
    participant Agent as "FinRobot Agent"
    participant RU as "RedditUtils.get_reddit_posts"
    participant PRAW as "PRAW.Reddit"
    participant API as "Reddit API"
    
    Agent->>RU: query, start_date, end_date
    RU->>PRAW: search(query, limit)
    PRAW->>API: GET /r/{subreddit}/search
    API-->>PRAW: JSON Results
    PRAW-->>RU: Post Objects
    RU->>RU: Filter by timestamp [start_date, end_date]
    RU->>RU: Convert to DataFrame [selected_columns]
    RU-->>Agent: DataFrame
```
Sources: [finrobot/data_source/reddit_utils.py:34-103]()

## Retail Sentiment Insights (Adanos API)

The `RetailSentimentClient` provides structured retail sentiment snapshots by aggregating data from Reddit, X (formerly Twitter), and Polymarket [finrobot_equity/core/src/modules/retail_sentiment_client.py:17-39]().

### Key Metrics and Alignment
- **Buzz Score**: A normalized measure of discussion volume [finrobot_equity/core/src/modules/retail_sentiment_client.py:113-113]().
- **Bullish Percentage**: The ratio of bullish vs bearish sentiment [finrobot_equity/core/src/modules/retail_sentiment_client.py:114-114]().
- **Source Alignment**: A calculated metric determining if different platforms show consistent sentiment (e.g., "Bullish alignment", "Wide divergence") [finrobot_equity/core/src/modules/retail_sentiment_client.py:136-153]().

### Prompt Formatting
The function `format_retail_sentiment_for_prompt` transforms the raw API dictionary into a plain-text summary suitable for LLM context, including average buzz, bullish averages, and specific platform trends [finrobot_equity/core/src/modules/retail_sentiment_client.py:174-202]().

Sources: [finrobot_equity/core/src/modules/retail_sentiment_client.py:51-84]()

## Financial News and Social Media via FinNLP

`FinNLPUtils` interfaces with the FinNLP library (integrated as a submodule [ .gitmodules:1-4]()) to provide streaming and historical news.

### Available Data Sources

| Category | Source | Method | Implementation |
|----------|--------|--------|----------------|
| **Streaming News** | CNBC | `cnbc_news_download` | `CNBC_Streaming` [finrobot/data_source/finnlp_utils.py:66-72]() |
| **Streaming News** | Yicai | `yicai_news_download` | `Yicai_Streaming` [finrobot/data_source/finnlp_utils.py:75-81]() |
| **Streaming News** | InvestorPlace | `investor_place_news_download` | `InvestorPlace_Streaming` [finrobot/data_source/finnlp_utils.py:84-90]() |
| **Date Range News** | Sina Finance | `sina_finance_news_download` | `Sina_Finance_Date_Range` [finrobot/data_source/finnlp_utils.py:107-124]() |
| **Date Range News** | Finnhub | `finnhub_news_download` | `Finnhub_Date_Range` [finrobot/data_source/finnlp_utils.py:127-135]() |
| **Social Media** | Stocktwits | `stocktwits_social_media_download` | `Stocktwits_Streaming` [finrobot/data_source/finnlp_utils.py:153-159]() |
| **Social Media** | Xueqiu | `xueqiu_social_media_download` | `Xueqiu_Streaming` [finrobot/data_source/finnlp_utils.py:144-150]() |

### Core Processing Logic
- `streaming_download`: Dynamically checks for `download_streaming_search`, `download_streaming_stock`, or `download_streaming_all` methods on the FinNLP downloader object [finrobot/data_source/finnlp_utils.py:34-39]().
- `date_range_download`: Handles historical data and optionally calls `gather_content` to retrieve full article bodies [finrobot/data_source/finnlp_utils.py:46-57]().

Sources: [finrobot/data_source/finnlp_utils.py:32-58]()

## Integration with FinRobot Agents

Alternative data sources are utilized by agents during the perception phase to build a holistic view of a stock. For example, in portfolio optimization experiments, the "Market Sentiment Analysts" are tasked with providing sentiment scores based on social media and news [experiments/portfolio_optimization.py:105-108]().

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Collection"
        API["External APIs\n(Reddit, Adanos, CNBC)"]
        Utils["Utility Classes\n(RedditUtils, RetailSentimentClient)"]
    end
    
    subgraph "Transformation"
        DF["pandas.DataFrame"]
        Prompt["Formatted Prompt String"]
        Save["save_output (CSV)"]
    end
    
    subgraph "Consumption"
        Agent["FinRobot Agent\n(Market Sentiment Analyst)"]
        RAG["RAG System\n(get_rag_function)"]
    end

    API --> Utils
    Utils --> DF
    Utils --> Prompt
    DF --> Save
    Save --> RAG
    RAG --> Agent
    Prompt --> Agent
```
Sources: [finrobot/utils.py:21-24](), [finrobot_equity/core/src/modules/retail_sentiment_client.py:174-202](), [experiments/portfolio_optimization.py:38-46]()

## API Key Configuration

Authentication keys for alternative sources must be configured in environment variables or loaded via `register_keys_from_json` [finrobot/utils.py:31-35]().

| Source | Environment Variable |
|--------|----------------------|
| Reddit | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` [config_api_keys:6-7]() |
| Twitter/X | `TWITTER_BEARER_TOKEN` [config_api_keys:8]() |
| Adanos | `ADANOS_API_KEY` [README.md:52]() |
| Finnhub | `FINNHUB_API_KEY` [config_api_keys:3]() |

Sources: [README.md:43-53](), [config_api_keys:1-9]()

---

# Page: Financial Analysis Tools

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

# Page: Financial Report Generation

# Financial Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/data_source/sec_utils.py](finrobot/data_source/sec_utils.py)
- [finrobot/functional/analyzer.py](finrobot/functional/analyzer.py)
- [finrobot/functional/charting.py](finrobot/functional/charting.py)
- [finrobot/functional/reportlab.py](finrobot/functional/reportlab.py)
- [finrobot/functional/text.py](finrobot/functional/text.py)
- [finrobot_equity/core/src/create_equity_report.py](finrobot_equity/core/src/create_equity_report.py)
- [finrobot_equity/core/src/generate_financial_analysis.py](finrobot_equity/core/src/generate_financial_analysis.py)
- [finrobot_equity/core/src/generate_pdf_report.py](finrobot_equity/core/src/generate_pdf_report.py)
- [finrobot_equity/core/src/modules/catalyst_analyzer.py](finrobot_equity/core/src/modules/catalyst_analyzer.py)
- [finrobot_equity/core/src/modules/equity_agents/agent_manager.py](finrobot_equity/core/src/modules/equity_agents/agent_manager.py)
- [finrobot_equity/core/src/modules/html_renderer.py](finrobot_equity/core/src/modules/html_renderer.py)
- [finrobot_equity/core/src/modules/html_template_professional.py](finrobot_equity/core/src/modules/html_template_professional.py)
- [finrobot_equity/core/src/modules/market_data_api.py](finrobot_equity/core/src/modules/market_data_api.py)
- [finrobot_equity/core/src/modules/news_integrator.py](finrobot_equity/core/src/modules/news_integrator.py)
- [finrobot_equity/core/src/modules/professional_pdf_report.py](finrobot_equity/core/src/modules/professional_pdf_report.py)
- [finrobot_equity/core/src/modules/sensitivity_analyzer.py](finrobot_equity/core/src/modules/sensitivity_analyzer.py)
- [finrobot_equity/core/src/modules/text_generator_agents.py](finrobot_equity/core/src/modules/text_generator_agents.py)
- [finrobot_equity/core/src/modules/valuation_engine.py](finrobot_equity/core/src/modules/valuation_engine.py)
- [finrobot_equity/core/tests/test_retail_sentiment_client.py](finrobot_equity/core/tests/test_retail_sentiment_client.py)

</details>



## Purpose and Scope

This document describes the Financial Report Generation system in FinRobot, which transforms raw financial data into comprehensive, professional-grade financial analysis reports. The system has evolved from a legacy `ReportAnalysisUtils`/`ReportLabUtils` pipeline to a sophisticated three-stage engine in the `finrobot_equity` module. This new pipeline utilizes an `EquityResearchAgentManager` with eight specialized agents to perform deep-dive analysis, peer benchmarking, and professional PDF/HTML compilation.

## System Evolution and Pipelines

FinRobot supports two primary methods for report generation:

1.  **Legacy Pipeline (Functional Core):** Uses `ReportAnalysisUtils` for prompt preparation and `ReportLabUtils` for PDF layout. This pipeline relies heavily on SEC 10-K section extraction [finrobot/functional/analyzer.py:22-124]().
2.  **Equity Research Pipeline (finrobot_equity):** A modern, three-stage workflow that uses the Financial Modeling Prep (FMP) API for structured data and a multi-agent system for text generation [finrobot_equity/core/src/generate_financial_analysis.py:117-156]().

### The Three-Stage Equity Pipeline

The new pipeline is orchestrated through three main scripts:

```mermaid
flowchart LR
    subgraph "Stage 1: Data & Analysis"
        S1["generate_financial_analysis.py"]
    end
    subgraph "Stage 2: Formatting"
        S2["create_equity_report.py"]
    end
    subgraph "Stage 3: Export"
        S3["generate_pdf_report.py"]
    end

    S1 -->|"CSV/JSON Artifacts"| S2
    S2 -->|"HTML Report"| S3
    S3 -->|"Final PDF"| Final["Professional Research Report"]
```

Sources: [finrobot_equity/core/src/generate_financial_analysis.py](), [finrobot_equity/core/src/create_equity_report.py](), [finrobot_equity/core/src/generate_pdf_report.py]()

---

## Multi-Agent Text Generation

The `finrobot_equity` module employs a specialized `EquityResearchAgentManager` (referenced via `text_generator_agents.py`) that delegates sections of the report to specific agent roles.

### Specialized Agents and Prompts
Each section of the report is handled by a system prompt tailored to a specific financial expertise [finrobot_equity/core/src/modules/text_generator_agents.py:27-36]():

| Agent Role | Section Generated | Responsibilities |
| :--- | :--- | :--- |
| **Equity Analyst** | `tagline` | 3-sentence summary of financial position. |
| **Financial Analyst** | `company_overview` | 300-400 words on business model and market position. |
| **Investment Analyst** | `investment_overview` | Analysis of growth drivers and outlook. |
| **Valuation Analyst** | `valuation_overview` | Peer comparison and fair value assessment. |
| **Risk Analyst** | `risks` | Identification of 5 specific investment risks. |
| **Competitive Analyst** | `competitor_analysis` | Benchmarking against industry peers. |
| **Takeaway Analyst** | `major_takeaways` | Key points on Revenue, Margins, and EBITDA. |
| **News Analyst** | `news_summary` | Synthesis of recent news and retail sentiment. |

### Data-to-Text Flow
The `generate_text_section` function bridges raw data into the agent's reasoning space [finrobot_equity/core/src/modules/text_generator_agents.py:82-115]():

```mermaid
flowchart TD
    Data["Financial Data Dict"] --> PromptPrep["_prepare_user_prompt()"]
    subgraph "Prompt Construction"
        PromptPrep --> Metrics["Financial Metrics Table"]
        PromptPrep --> Peers["Peer EBITDA Comparison"]
        PromptPrep --> News["Recent News Articles"]
        PromptPrep --> Sentiment["Retail Sentiment Insights"]
    end
    PromptPrep --> LLM["OpenAI Chat API (gpt-4o-mini)"]
    LLM --> Text["Professional Report Section"]
    Text --> Fallback["_get_fallback_text() (on failure)"]
```

Sources: [finrobot_equity/core/src/modules/text_generator_agents.py:50-115]()

---

## Technical Analysis Components

### 1. Financial Statement Analysis (Legacy & Core)
The `ReportAnalysisUtils` class provides the foundational logic for interpreting statements [finrobot/functional/analyzer.py:22-118]():
*   **`analyze_income_stmt`**: Focuses on Revenue trends, COGS, and EPS [finrobot/functional/analyzer.py:24-60]().
*   **`analyze_balance_sheet`**: Focuses on liquidity (current assets/liabilities) and solvency (debt ratios) [finrobot/functional/analyzer.py:62-89]().
*   **`analyze_cash_flow`**: Focuses on operational cash flow vs. capital expenditures [finrobot/functional/analyzer.py:91-118]().

### 2. Advanced Analysis Modules (Equity Engine)
The new engine introduces specialized analytical classes:
*   **`SensitivityAnalyzer`**: Evaluates how changes in revenue growth or margins affect valuation [finrobot_equity/core/src/generate_financial_analysis.py:53]().
*   **`CatalystAnalyzer`**: Identifies events like product launches or regulatory approvals that may trigger stock movement [finrobot_equity/core/src/modules/catalyst_analyzer.py:33-50]().
*   **`RetailSentimentClient`**: Aggregates buzz scores and bullishness from Reddit, X, and Polymarket via the Adanos API [finrobot_equity/core/tests/test_retail_sentiment_client.py:28-86]().

Sources: [finrobot_equity/core/src/generate_financial_analysis.py:20-23](), [finrobot_equity/core/src/modules/catalyst_analyzer.py](), [finrobot_equity/core/tests/test_retail_sentiment_client.py]()

---

## Report Compilation and Rendering

### HTML Rendering (Modern)
The system uses `html_renderer.py` and `html_template_professional.py` to create visually dense, fintech-style reports.
*   **`_auto_bold_key_data`**: A regex-based utility that automatically identifies and bolds currency amounts, percentages, and multiples (e.g., "$10B", "15%", "25x") [finrobot_equity/core/src/modules/html_renderer.py:9-25]().
*   **`_markdown_to_html`**: Converts agent-generated markdown into styled HTML with specific color schemes like `#002855` (Deep Blue) and `#8B6914` (Gold) [finrobot_equity/core/src/modules/html_renderer.py:39-97]().

### PDF Generation (Legacy vs. Modern)
*   **Legacy (`ReportLabUtils`)**: Uses the `reportlab` library to build PDFs using `SimpleDocTemplate` and `Frame` objects [finrobot/functional/reportlab.py:79-139](). It supports a two-column layout for the first page and single-column for subsequent pages [finrobot/functional/reportlab.py:120-137]().
*   **Modern (`generate_pdf_report.py`)**: Orchestrates the loading of CSV artifacts (financial metrics, peer comparisons, price history) and passes them to the `professional_pdf_report` module to generate a 3-page A4 report [finrobot_equity/core/src/generate_pdf_report.py:48-178]().

Sources: [finrobot_equity/core/src/modules/html_renderer.py](), [finrobot_equity/core/src/modules/html_template_professional.py](), [finrobot/functional/reportlab.py:27-139](), [finrobot_equity/core/src/generate_pdf_report.py]()

---

## Data Flow Diagram

The following diagram maps the flow from raw data acquisition to the final report entities:

```mermaid
flowchart TD
    subgraph "Data Acquisition"
        FMP["FMP API"] -->|JSON| GFA["generate_financial_analysis.py"]
        YF["yfinance"] -->|DataFrame| GFA
    end

    subgraph "Processing Logic"
        GFA -->|Metrics| FDP["financial_data_processor.py"]
        GFA -->|Sentiment| RSC["RetailSentimentClient"]
        GFA -->|Catalysts| CAN["CatalystAnalyzer"]
    end

    subgraph "Entity Generation (Artifacts)"
        FDP --> CSV1["financial_metrics_and_forecasts.csv"]
        CAN --> JSON1["catalyst_analysis.json"]
        RSC --> JSON2["retail_sentiment.json"]
    end

    subgraph "Final Assembly"
        CSV1 --> CER["create_equity_report.py"]
        JSON1 --> CER
        JSON2 --> CER
        CER --> HTML["HTML Report (Professional Template)"]
        HTML --> GPR["generate_pdf_report.py"]
        GPR --> PDF["Final PDF Report"]
    end
```

Sources: [finrobot_equity/core/src/generate_financial_analysis.py:117-156](), [finrobot_equity/core/src/create_equity_report.py:41-110](), [finrobot_equity/core/src/generate_pdf_report.py:48-178]()

---

# Page: Chart Generation

# Chart Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/data_source/sec_utils.py](finrobot/data_source/sec_utils.py)
- [finrobot/functional/analyzer.py](finrobot/functional/analyzer.py)
- [finrobot/functional/charting.py](finrobot/functional/charting.py)
- [finrobot/functional/reportlab.py](finrobot/functional/reportlab.py)
- [finrobot/functional/text.py](finrobot/functional/text.py)
- [finrobot_equity/core/src/modules/chart_generator.py](finrobot_equity/core/src/modules/chart_generator.py)
- [finrobot_equity/core/src/modules/enhanced_chart_generator.py](finrobot_equity/core/src/modules/enhanced_chart_generator.py)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)

</details>



This document describes the chart generation capabilities of the FinRobot platform, covering both the core functional utilities and the specialized `finrobot_equity` visualization engine. The system provides a wide range of financial visualizations, from standard candlestick charts to advanced equity research graphics like revenue trends, peer comparisons, and sensitivity heatmaps.

## Overview

FinRobot's chart generation system is split into two primary domains: the core `finrobot` functional modules for general-purpose financial plotting and the `finrobot_equity` module for professional-grade equity research reports.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Instructions)"
        Task["'Plot stock performance vs S&P 500'"]
        Task2["'Show revenue and EBITDA trends'"]
    end

    subgraph "Code Entity Space (finrobot core)"
        MFU["MplFinanceUtils"]
        RCU["ReportChartUtils"]
    end

    subgraph "Code Entity Space (finrobot_equity)"
        CG["chart_generator.py"]
        ECG["enhanced_chart_generator.py"]
    end

    Task --> RCU
    Task2 --> CG
    MFU -->|"plot_stock_price_chart"| MPF["mplfinance"]
    RCU -->|"get_share_performance"| MAT["matplotlib"]
    CG -->|"generate_revenue_ebitda_chart"| MAT
    ECG -->|"generate_sensitivity_heatmap"| MAT
```

Sources: [finrobot/functional/charting.py:13-152](), [finrobot_equity/core/src/modules/chart_generator.py:109-192]()

## Core Visualization Utilities

### 1. MplFinanceUtils (Standard Market Charts)
Located in `finrobot/functional/charting.py`, this class wraps the `mplfinance` library to provide standard technical analysis charts.

*   **`plot_stock_price_chart`**: Fetches historical data via `YFinanceUtils` and renders various chart types including `candle`, `ohlc`, `line`, `renko`, and `pnf` [finrobot/functional/charting.py:15-44]().
*   **Features**: Supports moving averages (`mav`), volume overlays, and multiple visual styles like `yahoo` or `nightclouds` [finrobot/functional/charting.py:54-63]().

### 2. ReportChartUtils (Financial Analysis)
This utility focuses on comparative and fundamental visualizations used in standard report templates.

*   **`get_share_performance`**: Plots a company's stock performance against the S&P 500 (`^GSPC`) over the past year, calculating percentage changes [finrobot/functional/charting.py:76-102]().
*   **`get_pe_eps_performance`**: A dual-axis chart plotting the Price-to-Earnings (PE) ratio and Earnings Per Share (EPS) over a multi-year period (default 4 years) [finrobot/functional/charting.py:152-192]().

Sources: [finrobot/functional/charting.py:13-192]()

## FinRobot Equity Visualization Engine

The `finrobot_equity` module introduces a more sophisticated visualization suite designed for professional equity research, characterized by a specific color palette (Deep Blue and Gold) [finrobot_equity/core/src/modules/chart_generator.py:24-52]().

### Chart Generator Module
The `chart_generator.py` module handles fundamental financial trends and peer benchmarking.

| Function | Purpose | Data Source |
| :--- | :--- | :--- |
| `generate_revenue_ebitda_chart` | Combo bar (Revenue) and line (EBITDA) chart [finrobot_equity/core/src/modules/chart_generator.py:109-120](). | Financial Statements |
| `generate_ev_ebitda_peer_chart` | Grouped bar chart comparing the target company's EV/EBITDA against peers [finrobot_equity/core/src/modules/chart_generator.py:201-213](). | Market Data / Peer Groups |
| `generate_stock_price_chart` | Professional stock price trend chart with custom branding [finrobot_equity/core/src/modules/chart_generator.py:314](). | Historical Prices |

### Enhanced Chart Generator Module
The `enhanced_chart_generator.py` module provides complex visualizations for valuation and segment analysis.

*   **Radar Charts**: Used for multi-factor company comparisons (e.g., Growth, Value, Profitability).
*   **Waterfall Charts**: Visualizing the bridge between different financial components (e.g., EBITDA to Net Income).
*   **Sensitivity Heatmaps**: Showing how valuation (like DCF) changes based on different WACC and Terminal Growth rate assumptions.

Sources: [finrobot_equity/core/src/modules/chart_generator.py:24-314](), [finrobot_equity/core/src/modules/enhanced_chart_generator.py:1-100]()

## Integration and Data Flow

Charts are typically generated as intermediate assets during an agent's workflow and then consumed by the PDF generation engine.

```mermaid
sequenceDiagram
    participant A as Financial Agent
    participant D as Data Source (YFinance/FMP)
    participant C as Charting Utility
    participant R as ReportLabUtils
    
    A->>D: Fetch Financials/Prices
    D-->>A: DataFrames
    A->>C: call generate_revenue_ebitda_chart(df)
    C->>C: Apply ChartColors (Deep Blue/Gold)
    C-->>A: Save image.png & Return path
    A->>R: build_annual_report(image_path)
    R-->>A: Final PDF
```

Sources: [finrobot/functional/reportlab.py:29-59](), [finrobot_equity/core/src/modules/chart_generator.py:87-103]()

### Implementation Details
*   **Color Specification**: The `ChartColors` class defines the platform's visual identity, using `#0B1B33` for primary data and `#D2A74A` for accents [finrobot_equity/core/src/modules/chart_generator.py:24-31]().
*   **Base64 Encoding**: For web-based reporting, charts can be converted to Base64 strings using `save_chart_to_base64` to be embedded directly in HTML or JSON responses [finrobot_equity/core/src/modules/chart_generator.py:87-103]().
*   **Style Configuration**: `setup_chart_style` configures global Matplotlib parameters such as font (Arial/Helvetica), grid transparency, and axis colors to ensure consistency across all generated assets [finrobot_equity/core/src/modules/chart_generator.py:58-84]().

## Usage in Agent Workflows

Agents are equipped with these tools through the `register_toolkits` mechanism. For example, a `Backtesting_Analyst` agent uses `MplFinanceUtils.plot_stock_price_chart` to visualize trading signals, while an `Expert_Investor` agent uses `ReportChartUtils` to populate an annual report [tutorials_advanced/lmm_agent_opt_smacross.ipynb:119-127](), [tutorials_advanced/agent_annual_report.ipynb:53-59]().

Sources: [finrobot/functional/charting.py:1-236](), [finrobot_equity/core/src/modules/chart_generator.py:1-314]()

---

# Page: Backtesting System

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/portfolio_optimization.py](experiments/portfolio_optimization.py)
- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/agents/prompts.py](finrobot/agents/prompts.py)
- [finrobot/data_source/reddit_utils.py](finrobot/data_source/reddit_utils.py)
- [finrobot/functional/coding.py](finrobot/functional/coding.py)
- [finrobot/functional/quantitative.py](finrobot/functional/quantitative.py)
- [test_module.py](test_module.py)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)

</details>



## Purpose and Scope

The Backtesting System in FinRobot provides a technical framework for evaluating trading strategies against historical market data. It leverages the **Backtrader** library to simulate trading environments, allowing for the rigorous testing of algorithmic strategies before deployment. The system supports modular strategy definitions, custom position sizing, and a comprehensive suite of performance analyzers, including a specialized multimodal optimization loop that uses vision-capable LLMs to tune parameters based on visual chart inspection.

Sources: [finrobot/functional/quantitative.py:38-83](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:14-17]()

## System Architecture

The architecture centers on the `BackTraderUtils` interface, which wraps the Backtrader `Cerebro` engine. It manages data ingestion from YFinance, strategy instantiation, and the execution of the backtesting lifecycle.

### Natural Language to Code Entity Mapping: Backtesting Workflow
The following diagram bridges the gap between high-level backtesting concepts and the specific code entities that implement them.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        direction TB
        NL_Data["'Fetch AAPL data'"]
        NL_Strat["'Use SMA Crossover'"]
        NL_Cash["'Start with $10k'"]
        NL_Opt["'Optimize parameters'"]
    end

    subgraph "Code Entity Space"
        direction TB
        CE_BT["BackTraderUtils.back_test"]
        CE_YF["yf.download"]
        CE_SMA["backtrader.strategies.SMA_CrossOver"]
        CE_CR["bt.Cerebro"]
        CE_LMM["MultimodalConversableAgent"]
    end

    NL_Data --> CE_YF
    NL_Strat --> CE_SMA
    NL_Cash --> CE_CR
    NL_Opt --> CE_LMM
    CE_YF --> CE_BT
    CE_SMA --> CE_BT
    CE_CR --> CE_BT
```
Sources: [finrobot/functional/quantitative.py:38-106](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-91]()

## Core Components

### BackTraderUtils
`BackTraderUtils` is the primary functional module for quantitative analysis. Its `back_test` method handles the dynamic loading of strategies and sizers.

*   **Strategy Loading**: Supports predefined strings like `'SMA_CrossOver'` or custom module paths (e.g., `'my_module:TestStrategy'`) using `importlib` [finrobot/functional/quantitative.py:86-94]().
*   **Data Feed**: Automatically downloads historical data using `yf.download` and converts it to a `bt.feeds.PandasData` format [finrobot/functional/quantitative.py:99-103]().
*   **Sizers and Indicators**: Allows for fixed stake sizes or custom sizer/indicator classes passed via JSON strings [finrobot/functional/quantitative.py:108-130]().

### DeployedCapitalAnalyzer
A custom analyzer class `DeployedCapitalAnalyzer(bt.Analyzer)` tracks the actual capital committed to the market. Unlike standard return analyzers that look at total portfolio value, this calculates the return specifically on the capital executed in trades.

*   `notify_order`: Records the price and size of completed buy/sell orders [finrobot/functional/quantitative.py:18-24]().
*   `stop`: Calculates `net_profit / total_deployed` at the end of the simulation [finrobot/functional/quantitative.py:25-32]().

Sources: [finrobot/functional/quantitative.py:13-35]()

## Multimodal Optimization Loop

A unique feature of FinRobot is the integration of Vision-LLMs (GPT-4V) to optimize backtesting parameters. This mimics a human trader's ability to "see" trends and adjust.

### Agent-Based Optimization Workflow

```mermaid
sequenceDiagram
    participant S as "Trade_Strategist (GPT-4V)"
    participant A as "Backtesting_Analyst (GPT-4)"
    participant E as "Backtesting_Analyst_Executor"
    participant BT as "BackTraderUtils"

    S->>A: Request chart with initial MA params
    A->>E: Generate plot code (MplFinanceUtils)
    E->>BT: Execute plotting
    BT-->>E: result.png
    E->>A: display_image(result.png)
    A->>S: "Inspect this image <img result.png>"
    Note over S: Vision Analysis of Trends
    S->>A: Optimized fast/slow params
    A->>E: back_test(params)
    E->>BT: Run Backtest
    BT-->>S: Stats & Final Performance Chart
```
Sources: [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-128](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:159-170]()

## Performance Analyzers

The system attaches multiple analyzers to the `Cerebro` engine to provide a holistic view of strategy performance.

| Analyzer | Implementation | Purpose |
| :--- | :--- | :--- |
| **Sharpe Ratio** | `bt.analyzers.SharpeRatio` | Risk-adjusted return metric [finrobot/functional/quantitative.py:133](). |
| **Drawdown** | `bt.analyzers.DrawDown` | Measures peak-to-trough decline [finrobot/functional/quantitative.py:134](). |
| **Trade Analyzer** | `bt.analyzers.TradeAnalyzer` | Detailed stats on win/loss counts and streaks [finrobot/functional/quantitative.py:136](). |
| **Returns** | `bt.analyzers.Returns` | Standard percentage returns over the period [finrobot/functional/quantitative.py:135](). |

## Technical Implementation Details

### Strategy Definition Example
Custom strategies must inherit from `bt.Strategy`. The platform provides `SMA_CrossOver` as a default, but users can define others (e.g., `TestStrategy`) which implement `notify_order` and `next` methods to handle logic per bar.

Sources: [test_module.py:5-15](), [test_module.py:57-90]()

### Execution Interface
The `back_test` function returns a formatted string containing the results of all analyzers, which can then be parsed by agents or displayed in notebooks.

```python
# Example of the back_test return structure
stats_dict = {
    "Starting Portfolio Value:": 10000.0,
    "Final Portfolio Value": 11500.0,
    "Sharpe Ratio": {...},
    "Drawdown": {...},
    "Trade Analysis": {...}
}
```
Sources: [finrobot/functional/quantitative.py:139-167]()

## Integration with Coding Module
The backtesting system frequently interacts with `IPythonUtils` and `CodingUtils` to manage the lifecycle of strategy files and visualizations:
*   `IPythonUtils.display_image`: Used by agents to render backtest plots in the chat interface [finrobot/functional/coding.py:23-35]().
*   `CodingUtils.create_file_with_code`: Used by the `Trade_Strategist` agent to save newly generated strategy modules to the `coding/` directory before execution [finrobot/functional/coding.py:78-89]().

Sources: [finrobot/functional/coding.py:5-89](), [tutorials_advanced/agent_trade_strategist.ipynb:85-112]()

---

# Page: Use Cases and Examples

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

# Page: Annual Report Generation

# Annual Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/agents/utils.py](finrobot/agents/utils.py)
- [finrobot_equity/core/output/COP_Equity_Research_Report.html](finrobot_equity/core/output/COP_Equity_Research_Report.html)
- [finrobot_equity/core/output/META_Equity_Research_Report.html](finrobot_equity/core/output/META_Equity_Research_Report.html)
- [finrobot_equity/core/output/MSFT_Equity_Research_Report.html](finrobot_equity/core/output/MSFT_Equity_Research_Report.html)
- [finrobot_equity/core/output/NVDA_Equity_Research_Report.html](finrobot_equity/core/output/NVDA_Equity_Research_Report.html)
- [finrobot_equity/core/output/TSLA_Equity_Research_Report.html](finrobot_equity/core/output/TSLA_Equity_Research_Report.html)
- [finrobot_equity/core/src/Run.ipynb](finrobot_equity/core/src/Run.ipynb)
- [report/NVDA_report.pdf](report/NVDA_report.pdf)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)
- [tutorials_beginner/agent_annual_report.ipynb](tutorials_beginner/agent_annual_report.ipynb)

</details>



## Purpose and Scope

The Annual Report Generation module within FinRobot provides a comprehensive framework for creating professional financial analysis reports based on company data from SEC filings, stock market performance, and financial metrics. This page documents the architecture, components, and workflows involved in generating equity research reports with detailed financial analysis, charts, and business overviews.

The system supports two primary implementation patterns:
1. **Agent-Based Pipeline**: A multi-agent workflow utilizing a "Shadow Agent" pattern to handle long-context SEC filings without polluting the main conversation history.
2. **FinRobot Equity Pipeline**: A structured three-stage pipeline (Analysis → Equity Report → PDF/HTML) used in the web application and professional research tasks.

Sources: [finrobot/functional/reportlab.py:29-397](), [finrobot/functional/analyzer.py:22-408](), [tutorials_advanced/agent_annual_report.ipynb:108-112]()

## System Architecture

The architecture bridges natural language instructions from the user to specific functional modules that interface with financial data providers.

```mermaid
graph TD
    subgraph "Natural Language Space (Agents)"
        UserProxy["User_Proxy (autogen.UserProxyAgent)"]
        Expert["Expert_Investor (autogen.AssistantAgent)"]
        Shadow["Expert_Investor_Shadow (autogen.AssistantAgent)"]
    end

    subgraph "Code Entity Space (Toolkits)"
        Analysis["ReportAnalysisUtils (finrobot.functional.analyzer)"]
        Lab["ReportLabUtils (finrobot.functional.reportlab)"]
        Charts["ReportChartUtils (finrobot.functional.charting)"]
        FMP["FMPUtils (finrobot.data_source.fmp_utils)"]
    end

    UserProxy <--> Expert
    Expert -- "Nested Chat" --> Shadow
    UserProxy -- "Executes" --> Analysis
    UserProxy -- "Executes" --> Lab
    UserProxy -- "Executes" --> Charts
    UserProxy -- "Executes" --> FMP
    
    Analysis -.->|"analyze_income_stmt"| FMP
    Analysis -.->|"analyze_balance_sheet"| FMP
    Charts -.->|"get_share_performance"| FMP
    Lab -.->|"build_annual_report"| Analysis
```

The system retrieves data from multiple financial data sources, processes it through analysis and charting modules, and compiles the final output through the `ReportLabUtils` component.

Sources: [finrobot/functional/analyzer.py:22-408](), [finrobot/functional/reportlab.py:27-397](), [finrobot/functional/charting.py:74-227](), [tutorials_advanced/agent_annual_report.ipynb:122-148]()

## Report Generation Process

### 1. Agent-Based Workflow (Shadow Pattern)
In the advanced tutorial, the system uses a `SingleAssistantShadow` or a manual shadow agent configuration to manage context. This is essential because SEC filings are extremely long; keeping them in the main chat history would exceed token limits and increase costs.

```mermaid
sequenceDiagram
    participant U as User_Proxy
    participant E as Expert_Investor
    participant S as Expert_Investor_Shadow
    participant T as Functional Tools

    U->>E: Request Annual Report (e.g. MSFT 2023)
    E->>T: get_sec_report(ticker, year)
    T-->>E: Filing URL & Date
    E->>S: Analyze 10-K Section (e.g. Item 1A Risk)
    Note over S: Isolated Long Context
    S-->>E: Summarized Analysis
    E->>T: get_share_performance()
    T-->>E: performance_chart.png
    E->>T: build_annual_report(analyses, charts)
    T-->>U: Final PDF Report
```

Sources: [tutorials_advanced/agent_annual_report.ipynb:108-112](), [tutorials_beginner/agent_annual_report.ipynb:68-74](), [finrobot/agents/utils.py:10-16]()

### 2. FinRobot Equity Pipeline
The professional equity pipeline (often seen in `finrobot_equity`) follows a more rigid three-stage execution model:
- **Data Acquisition**: Fetching 10-K, 10-Q, and real-time price data.
- **Sectional Analysis**: Parallel processing of Business Description, Risk Factors, and Financial Statements.
- **PDF/HTML Compilation**: Using `ReportLabUtils` for PDF or modern HTML templates for the web UI.

Sources: [finrobot_equity/core/output/MSFT_Equity_Research_Report.html:10-175](), [finrobot/functional/reportlab.py:65-80]()

## Main Components

### ReportAnalysisUtils
The `ReportAnalysisUtils` class serves as the primary analytical engine. It generates instructions for the LLM to process raw data into financial insights.

| Method | Key Functionality | Source |
|--------|-------------------|--------|
| `analyze_income_stmt` | Identifies revenue trends, profit margins, and EPS. | [finrobot/functional/analyzer.py:38-65]() |
| `analyze_balance_sheet` | Evaluates liquidity, solvency, and equity position. | [finrobot/functional/analyzer.py:67-94]() |
| `analyze_cash_flow` | Examines operating, investing, and financing activities. | [finrobot/functional/analyzer.py:96-123]() |
| `get_risk_assessment` | Extracts top 3 risk factors from SEC filings. | [finrobot/functional/analyzer.py:175-201]() |
| `get_competitors_analysis` | Compares P/E, Market Cap, and Revenue with peers. | [finrobot/functional/analyzer.py:203-238]() |

### ReportLabUtils
The `ReportLabUtils` class handles the compilation of analyzed data into a structured PDF. The `build_annual_report` method uses a two-column layout for the first page and a single-column layout for subsequent pages.

```mermaid
graph TD
    subgraph "PDF Layout Structure"
        direction TB
        P1["Page 1: Executive Summary"]
        P2["Page 2: Risks & Competitors"]
        
        subgraph "P1_Columns"
            direction LR
            ColL["Left Column: Business Overview, Operating Results, Metrics Table"]
            ColR["Right Column: Share Performance Chart, PE/EPS Chart, Key Data"]
        end
        
        P1 --> P1_Columns
        P2 --> Risks["Risk Assessment Section"]
        P2 --> Comp["Competitor Benchmarking"]
    end
```

Sources: [finrobot/functional/reportlab.py:65-368]()

## Data Sources Integration

The system leverages specialized utilities to fetch multi-source data:
- **SEC Data**: `SECUtils` for downloading 10-K/10-Q filings and extracting specific items (e.g., Item 1, Item 7).
- **Market Data**: `YFinanceUtils` for historical price data used in performance charts.
- **Financial Metrics**: `FMPUtils` (Financial Modeling Prep) for standardized financial statements and competitor lists.

Sources: [tutorials_advanced/agent_annual_report.ipynb:60](), [finrobot/data_source/sec_utils.py:32-200]()

## Advanced Visualization

Visualizations are generated via `ReportChartUtils` and integrated into the report:
- **Share Performance**: Compares company stock price against the S&P 500 benchmark.
- **PE & EPS Trends**: Plots 4-year trends of Price-to-Earnings and Earnings Per Share.
- **Backtesting Charts**: In advanced trading strategist workflows, `BackTraderUtils` is used to visualize strategy performance.

Sources: [finrobot/functional/charting.py:74-227](), [tutorials_advanced/agent_trade_strategist.ipynb:112]()

## Usage Example (Agent Implementation)

To initiate report generation via an agent, the `User_Proxy` sends a structured task:

```python
# From tutorials_beginner/agent_annual_report.ipynb
task = """
With the tools you've been provided, write an annual report based on Microsoft's 2023 10-k report, format it into a pdf.
Pay attention to the followings:
- Explicitly explain your working plan before you kick off.
- All your file operations should be done in "../report". 
- All the paragraphs should combine between 400 and 450 words.
"""
user_proxy.initiate_chat(assistant, message=task)
```

Sources: [tutorials_beginner/agent_annual_report.ipynb:85-95](), [tutorials_advanced/agent_annual_report.ipynb:163-167]()

---

# Page: Market Forecasting

# Market Forecasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)
- [tutorials_beginner/agent_fingpt_forecaster.ipynb](tutorials_beginner/agent_fingpt_forecaster.ipynb)
- [tutorials_beginner/ollama function call.ipynb](tutorials_beginner/ollama function call.ipynb)
- [tutorials_beginner/ollama stock chart.ipynb](tutorials_beginner/ollama stock chart.ipynb)

</details>



## Purpose and Scope

This document outlines the Market Forecasting capabilities within the FinRobot platform. Market Forecasting enables users to analyze financial data, news, and company information to predict future stock price movements. This system leverages the FinGPT-Forecaster pattern, which aggregates news and basic financials to predict stock up/down percentages. It covers the basic `SingleAssistant` workflow, advanced multi-agent configurations, and local model integration via Ollama for function calling and charting.

## Market Forecasting System Overview

The Market Forecasting system utilizes FinRobot's agent framework to implement a comprehensive workflow for predicting stock price movements. It combines financial data collection, news analysis, and AI-driven reasoning to generate informed market predictions.

### Market Forecasting Architecture

```mermaid
flowchart TD
    subgraph "Market Forecasting System"
        A["SingleAssistant / Market_Analyst"] --- B["Perception Module"]
        B --- C["Brain Module"]
        C --- D["Action Module"]
        
        subgraph "Data Collection (Perception)"
            B1["FinnHubUtils.get_company_profile"]
            B2["FinnHubUtils.get_company_news"]
            B3["FinnHubUtils.get_basic_financials"]
            B4["YFinanceUtils.get_stock_data"]
        end
        
        subgraph "Analysis Process (Brain)"
            C1["Sentiment Analysis"]
            C2["Financial Indicators Analysis"]
            C3["News Relevance Filtering"]
            C4["Chain-of-Thought Reasoning"]
        end
        
        subgraph "Output Generation (Action)"
            D1["Positive Developments Summary"]
            D2["Potential Concerns Summary"]
            D3["Price Movement Prediction"]
            D4["Supporting Analysis"]
        end
        
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        
        C --> C1
        C --> C2
        C --> C3
        C --> C4
        
        D --> D1
        D --> D2
        D --> D3
        D --> D4
    end

    P["User Query"] --> A
    D --> R["Market Forecast Result"]
```

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:10-16](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:101-123]()

### Code Entity Space Mapping

This diagram associates high-level system components with the specific code entities used in the forecasting tutorials.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UQ["User Query: 'Predict Apple stock'"]
    end
    
    subgraph "Code Entity Space"
        SA["SingleAssistant Class"]
        MA["AssistantAgent: 'Market_Analyst'"]
        UP["UserProxyAgent: 'User_Proxy'"]
        
        subgraph "Toolkits & Utils"
            FHU["FinnHubUtils"]
            YFU["YFinanceUtils"]
            RT["register_toolkits"]
        end
    end
    
    UQ --> SA
    SA --> MA
    SA --> UP
    RT --> MA
    RT --> UP
    MA --> FHU
    MA --> YFU
```

Sources: [tutorials_beginner/agent_fingpt_forecaster.ipynb:27-30](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:64-81](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:99-123]()

## Market Forecasting Components

### 1. Data Collection Module
The forecasting agent is equipped with specific tools to gather a holistic view of a company.

| Data Type | Code Entity | Purpose |
|-----------|-------------|---------|
| Company Profile | `FinnHubUtils.get_company_profile` | Industry, market cap, and basic metadata. |
| Market News | `FinnHubUtils.get_company_news` | Recent headlines for sentiment and event analysis. |
| Basic Financials | `FinnHubUtils.get_basic_financials` | P/E ratios, margins, and growth metrics. |
| Historical Prices | `YFinanceUtils.get_stock_data` | Recent price trends and volatility. |

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:101-123](), [tutorials_beginner/ollama function call.ipynb:63-71]()

### 2. Analysis Engine (The "Brain")
The analysis leverages the **FinGPT-Forecaster** pattern. The agent follows a structured reasoning path:
1. **Perception**: Retrieve news and financials for a specific date range (e.g., one week prior to the target date).
2. **Cognition**: Identify 2-4 positive developments and 2-4 potential concerns.
3. **Prediction**: Estimate a rough percentage movement (e.g., "up by 2-3%") for the following week.

Sources: [tutorials_advanced/agent_fingpt_forecaster.ipynb:14-16](), [tutorials_advanced/agent_fingpt_forecaster.ipynb:142-144]()

## Implementation Patterns

### Beginner: SingleAssistant Workflow
The simplest implementation uses the `SingleAssistant` wrapper, which abstracts the interaction between the `AssistantAgent` and `UserProxyAgent`.

```python
from finrobot.agents.workflow import SingleAssistant

# Initialize the automated analyst
assistant = SingleAssistant("Market_Analyst", llm_config)

# Run the forecasting task
assistant.chat(
    "Use all the tools provided to retrieve information available for APPLE upon 2024-05-23. "
    "Analyze positive developments and concerns... Then make a rough prediction."
)
```

Sources: [tutorials_beginner/agent_fingpt_forecaster.ipynb:27-30](), [tutorials_beginner/agent_fingpt_forecaster.ipynb:70-80]()

### Local Model Integration (Ollama)
FinRobot supports local execution using Ollama for market forecasting tasks, including function calling and charting.

**Function Calling with Ollama:**
Using a local model like `llama3`, the agent can trigger `YFinanceUtils` to fetch stock data.
```python
config_list = [{
    "model": "llama3",
    "base_url": "http://127.0.0.1:4000",
    "api_key": "ollama",
}]
# Register YFinanceUtils.get_stock_data as a tool
```
Sources: [tutorials_beginner/ollama function call.ipynb:27-33](), [tutorials_beginner/ollama function call.ipynb:63-72]()

**Stock Charting with Ollama:**
The agent can generate Python code to plot stock trends using `yfinance` and `matplotlib`.
Sources: [tutorials_beginner/ollama stock chart.ipynb:59-76]()

### Multimodal Analysis (GPT-4V)
For visual forecasting, the `MultimodalConversableAgent` can inspect stock charts generated by `MplFinanceUtils` to identify technical patterns.

```mermaid
sequenceDiagram
    participant Strategist as Multimodal_Strategist (GPT-4V)
    participant Analyst as Backtesting_Analyst (GPT-4)
    participant Tool as MplFinanceUtils
    
    Strategist->>Analyst: Request price chart with MA parameters
    Analyst->>Tool: plot_stock_price_chart()
    Tool-->>Analyst: Save chart image (e.g., test.png)
    Analyst-->>Strategist: "Optimize parameters based on <img test.png>"
    Strategist->>Strategist: Inspect visual trends
    Strategist->>Analyst: Request backtest with optimized parameters
```

Sources: [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-127](), [tutorials_advanced/lmm_agent_mplfinance.ipynb:83-111]()

## Key Classes and Functions

| Class/Function | File Path | Role |
|----------------|-----------|------|
| `SingleAssistant` | [finrobot/agents/workflow.py]() | Encapsulates a standard analyst-proxy pair. |
| `FinnHubUtils.get_company_news` | [finrobot/data_source/finnhub_utils.py]() | Fetches news used for sentiment analysis. |
| `MplFinanceUtils.plot_stock_price_chart` | [finrobot/functional/charting.py]() | Generates candlestick charts for multimodal agents. |
| `MultimodalConversableAgent` | `autogen.agentchat.contrib` | Used for visual inspection of market trends. |

Sources: [tutorials_beginner/agent_fingpt_forecaster.ipynb:29](), [tutorials_advanced/lmm_agent_mplfinance.ipynb:131-139](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:119-127]()

## Integration with Trading Strategies
Forecasts generated by these agents often serve as inputs for the **Trade Strategist**. The strategist uses the predicted direction to develop `BackTrader` style algorithms, which are then validated through backtesting.

Sources: [tutorials_advanced/agent_trade_strategist.ipynb:85-99](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-91]()

---

# Page: Portfolio Optimization

# Portfolio Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/investment_group.py](experiments/investment_group.py)
- [experiments/portfolio_optimization.py](experiments/portfolio_optimization.py)
- [finrobot/agents/prompts.py](finrobot/agents/prompts.py)
- [finrobot/data_source/fmp_utils.py](finrobot/data_source/fmp_utils.py)
- [finrobot/data_source/reddit_utils.py](finrobot/data_source/reddit_utils.py)
- [tutorials_advanced/agent_openbb.ipynb](tutorials_advanced/agent_openbb.ipynb)

</details>



## Purpose and Scope

This page documents the portfolio optimization system in FinRobot, which enables multi-agent collaboration for investment analysis and portfolio decision-making. The system leverages specialized AI agents to evaluate investment opportunities from multiple perspectives—fundamental, sentiment, and risk—to provide consolidated investment recommendations and target price estimations.

Sources: [experiments/portfolio_optimization.py:1-169]()

## System Overview

The portfolio optimization system implements a hierarchical multi-agent architecture simulating an institutional investment committee. Multiple specialized analyst groups collaborate under the coordination of a Chief Investment Officer (CIO) agent.

### Multi-Agent Portfolio Optimization Architecture

```mermaid
graph TD
    UserProxy["UserProxyAgent"] --- MainGroup["Main Group (MultiAssistantWithLeader)"]
    
    subgraph "Main Group"
        CIO["CIO (Leader)"]
        CIO --- MSA_Rep["Market Sentiment Rep"]
        CIO --- RAA_Rep["Risk Assessment Rep"]
        CIO --- FA_Rep["Fundamental Analysis Rep"]
    end
    
    subgraph "Analyst Groups"
        MSA_Rep --- MSA["Market Sentiment Group"]
        RAA_Rep --- RAA["Risk Assessment Group"]
        FA_Rep --- FA["Fundamental Group"]
        
        MSA --- MSA_L["Senior Analyst (Leader)"]
        MSA --- MSA_A["Analyst/Junior (Employees)"]
        
        RAA --- RAA_L["Senior Risk Analyst (Leader)"]
        RAA --- RAA_A["Risk Analyst (Employees)"]
        
        FA --- FA_L["Senior Fundamental Analyst (Leader)"]
        FA --- FA_A["Fundamental Analyst (Employees)"]
    end
```

Sources: [experiments/portfolio_optimization.py:48-87](), [experiments/investment_group.py:4-170]()

## Agent Organization and Coordination

The system utilizes two primary orchestration patterns from the `finrobot.agents.workflow` module:

1.  **`MultiAssistantWithLeader`**: A hierarchical hub-and-spoke model where a leader agent coordinates "employees". This is used for the Main Group (CIO) and complex sub-groups. [finrobot/agents/workflow.py:108-164]()
2.  **`MultiAssistant`**: A group chat model for peer-to-peer collaboration without a formal hierarchy. [finrobot/agents/workflow.py:65-106]()

### Code Entity to Agent Mapping

```mermaid
graph TD
    subgraph "Workflow Classes"
        MA["MultiAssistant (finrobot.agents.workflow)"]
        MAL["MultiAssistantWithLeader (finrobot.agents.workflow)"]
    end
    
    subgraph "Logic Implementation"
        MAL_Main["Main Group"]
        MAL_Main --> CIO_Agent["CIO Agent (leader_system_message)"]
        
        MSG["Market Sentiment Group"]
        RAG["Risk Assessment Group"]
        FG["Fundamental Group"]
        
        MAL --> RAG
        MAL --> FG
        MA --> MSG
    end

    subgraph "Prompts"
        LSM["leader_system_message (finrobot.agents.prompts)"]
        RSM["role_system_message (finrobot.agents.prompts)"]
        OT["order_template (finrobot.agents.prompts)"]
    end

    CIO_Agent -.-> LSM
    MSG -.-> RSM
    RAG -.-> OT
```

Sources: [finrobot/agents/workflow.py:65-164](), [finrobot/agents/prompts.py:4-41](), [experiments/portfolio_optimization.py:56-87]()

## Data Integration and Tools

Agents are equipped with specific toolkits to gather market intelligence and financial data.

### Tool Integration Table

| Analyst Group | Data Source Utilities | Key Functions |
| :--- | :--- | :--- |
| **Market Sentiment** | `FinnHubUtils`, `RedditUtils` | `get_company_news`, `get_reddit_posts` |
| **Fundamental** | `FMPUtils`, `YFinanceUtils` | `get_financial_metrics`, `get_historical_bvps` |
| **Risk Assessment** | `FMPUtils`, `SECUtils` | `get_sec_report`, `get_target_price` |

Sources: [experiments/investment_group.py:35-38](), [experiments/investment_group.py:163-170](), [finrobot/data_source/fmp_utils.py:29-152](), [finrobot/data_source/reddit_utils.py:32-103]()

### RAG and OpenBB Integration
The system integrates Retrieval-Augmented Generation (RAG) to process unstructured data like SEC filings (e.g., Form 20-F).
*   **RAG Function**: Created via `get_rag_function` to query specific document collections. [experiments/portfolio_optimization.py:38-46]()
*   **OpenBB Integration**: A hierarchical function-calling agent (`DSPYOpenBBAgent`) is used to discover and traverse OpenBB's extensive financial toolset. [tutorials_advanced/agent_openbb.ipynb:67-107]()

## Portfolio Optimization Workflow

The analysis follows a structured task description provided to the CIO.

### Data Flow Diagram

```mermaid
flowchart TD
    User["UserProxyAgent"] -- "Task: Evaluate PDD" --> CIO["CIO Agent"]
    
    subgraph "Group Analysis Phase"
        CIO -- "Order" --> MSA["Market Sentiment Analysts"]
        CIO -- "Order" --> RAA["Risk Assessment Analysts"]
        CIO -- "Order" --> FA["Fundamental Analysts"]
        
        MSA -- "News/Reddit Data" --> MS_Score["Sentiment Score"]
        RAA -- "SEC Filings/Ratios" --> R_Score["Risk Score"]
        FA -- "Financial Statements" --> F_Metrics["Financial Metrics"]
    end
    
    MS_Score --> Integration["CIO Integration"]
    R_Score --> Integration
    F_Metrics --> Integration
    
    Integration --> Final["6-Month Target Price & Recommendation"]
    Final --> User
```

Sources: [experiments/portfolio_optimization.py:89-125](), [finrobot/agents/prompts.py:4-20]()

## Implementation Details

### 1. Group Configuration
Groups are defined in `investment_group.py` with specific titles, responsibilities, and toolkits. The experiment allows toggling between hierarchical and flat structures using the `with_leader_config`.

Sources: [experiments/investment_group.py:1-170](), [experiments/portfolio_optimization.py:48-52]()

### 2. Coordination Logic
The `leader_system_message` instructs the leader to:
*   Summarize project status.
*   Issue detailed orders to specific staff members using the `[<name of staff>] <order>` format.
*   Check results before proceeding to the next order.

Sources: [finrobot/agents/prompts.py:4-21]()

### 3. OpenBB Hierarchical Discovery
To manage the vast number of tools in OpenBB, the system uses a graph-based discovery mechanism. Instead of searching all functions, it traverses a graph of parent nodes (routers) to leaf nodes (specific provider functions), narrowing the search space via LLM reasoning.

Sources: [tutorials_advanced/agent_openbb.ipynb:92-107]()

---

# Page: Trading Strategy Development

# Trading Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot/agents/__init__.py](finrobot/agents/__init__.py)
- [finrobot/functional/coding.py](finrobot/functional/coding.py)
- [finrobot/functional/quantitative.py](finrobot/functional/quantitative.py)
- [test_module.py](test_module.py)
- [tutorials_advanced/agent_annual_report.ipynb](tutorials_advanced/agent_annual_report.ipynb)
- [tutorials_advanced/agent_fingpt_forecaster.ipynb](tutorials_advanced/agent_fingpt_forecaster.ipynb)
- [tutorials_advanced/agent_trade_strategist.ipynb](tutorials_advanced/agent_trade_strategist.ipynb)
- [tutorials_advanced/lmm_agent_mplfinance.ipynb](tutorials_advanced/lmm_agent_mplfinance.ipynb)
- [tutorials_advanced/lmm_agent_opt_smacross.ipynb](tutorials_advanced/lmm_agent_opt_smacross.ipynb)

</details>



## Purpose and Scope

This document describes how to develop, test, and refine algorithmic trading strategies using the FinRobot platform. The focus is on the backtesting framework that allows users to evaluate trading strategy performance using historical market data, optimized through specialized AI agents and multimodal visual inspection.

Sources: [finrobot/functional/quantitative.py:38-167](), [tutorials_advanced/agent_trade_strategist.ipynb:7-16](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:7-18]()

## Trading Strategy Development Workflow

The FinRobot platform provides a structured approach to trading strategy development through its integration with the BackTrader library and Autogen agents.

```mermaid
flowchart TD
    A["Strategy Design"] --> B["Strategy Implementation"]
    B --> C["Historical Data Collection"]
    C --> D["BackTraderUtils.back_test()"]
    
    subgraph "Agent Optimization Loop"
        D --> E["Multimodal Inspection (GPT-4V)"]
        E --> F["Performance Analysis"]
        F --> G["Parameter Refinement"]
        G -->|Iterate| D
    end
    
    F -->|"Satisfactory Results"| H["Strategy Deployment"]
```

The workflow integrates standard backtesting with an AI-driven optimization loop. Agents like the `Trade_Strategist` can write code, execute backtests via `BackTraderUtils`, and visually inspect result charts to refine parameters.

Sources: [finrobot/functional/quantitative.py:38-167](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-127]()

## Core Components and Implementation

### BackTraderUtils Class
The `BackTraderUtils` class is the primary interface for backtesting. It handles data fetching via `yfinance` and execution via `backtrader`.

[finrobot/functional/quantitative.py:38-167]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `ticker_symbol` | `str` | Stock ticker (e.g., 'AAPL') |
| `strategy` | `str` | 'SMA_CrossOver' or custom 'module:Class' |
| `strategy_params` | `str` | JSON string of parameters (e.g., `{"fast": 10, "slow": 30}`) |
| `cash` | `float` | Initial capital (default 10000.0) |
| `save_fig` | `str` | Path to save the Matplotlib plot of results |

### DeployedCapitalAnalyzer
A custom analyzer tracking capital efficiency rather than just absolute returns.

[finrobot/functional/quantitative.py:13-35]()

```mermaid
classDiagram
    class BackTraderUtils {
        +back_test(ticker, start, end, strategy, strategy_params, sizer, indicator, cash, save_fig)
    }
    class DeployedCapitalAnalyzer {
        +deployed_capital: list
        +initial_cash: float
        +notify_order(order)
        +stop()
        +get_analysis()
    }
    class SMA_CrossOver {
        <<BackTrader Strategy>>
    }
    BackTraderUtils ..> DeployedCapitalAnalyzer : attaches to Cerebro
    BackTraderUtils ..> SMA_CrossOver : executes
```

Sources: [finrobot/functional/quantitative.py:13-35](), [finrobot/functional/quantitative.py:86-87]()

## AI Agent Roles in Strategy Development

FinRobot employs specialized agents to automate the strategy lifecycle:

1.  **Trade Strategist**: An `AssistantAgent` or `MultimodalConversableAgent` that designs the logic and determines parameters. [tutorials_advanced/agent_trade_strategist.ipynb:85-99]()
2.  **Backtesting Analyst**: Orchestrates the execution of tools and provides visual data to the strategist. [tutorials_advanced/lmm_agent_opt_smacross.ipynb:93-107]()
3.  **Backtesting Analyst Executor**: A `UserProxyAgent` that runs the actual Python code and manages the workspace. [tutorials_advanced/lmm_agent_opt_smacross.ipynb:108-118]()

### Natural Language to Code Mapping

The following diagram bridges the agent roles to their underlying code entities and tool registrations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Strategist: 'Optimize SMA parameters'"]
        A["Analyst: 'Plot chart and backtest'"]
    end

    subgraph "Code Entity Space"
        TS["MultimodalConversableAgent (name='Trade_Strategist')"]
        BA["AssistantAgent (name='Backtesting_Analyst')"]
        BAE["UserProxyAgent (name='Backtesting_Analyst_Executor')"]
        
        BTU["BackTraderUtils.back_test"]
        MFU["MplFinanceUtils.plot_stock_price_chart"]
        IPU["IPythonUtils.display_image"]
    end

    S --> TS
    A --> BA
    TS -- "Nested Chat" --> BAE
    BAE -- "Tool Execution" --> BTU
    BAE -- "Tool Execution" --> MFU
    BAE -- "Tool Execution" --> IPU
    BA -- "System Message Instructions" --> TS
```

Sources: [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-127](), [tutorials_advanced/lmm_agent_opt_smacross.ipynb:159-170]()

## Multimodal Optimization (GPT-4V)

A key innovation in FinRobot is using GPT-4V to "see" backtest results. Instead of just analyzing raw numbers (Sharpe ratio, drawdown), the agent inspects the `mplfinance` or `backtrader` generated charts to identify momentum shifts or false signals.

### Visual Technical Analysis Workflow
1.  **Data Provision**: `MplFinanceUtils.plot_stock_price_chart` generates a candlestick chart with volume. [finrobot/functional/charting.py:234-269]()
2.  **Image Display**: `IPythonUtils.display_image` renders the plot in the agent's context. [finrobot/functional/coding.py:23-35]()
3.  **LMM Inspection**: The `Trade_Strategist` (using `gpt-4-vision-preview`) analyzes the image to suggest new `fast` and `slow` SMA periods. [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-91]()

```mermaid
sequenceDiagram
    participant TS as Trade_Strategist (GPT-4V)
    participant BA as Backtesting_Analyst (GPT-4)
    participant BAE as Analyst_Executor
    
    TS->>BA: Request chart for MSFT with SMA(50, 200)
    BA->>BAE: call MplFinanceUtils.plot_stock_price_chart
    BAE-->>BA: result.png saved
    BA->>BAE: call IPythonUtils.display_image
    BAE-->>TS: <img result.png>
    TS->>TS: Inspects chart visuals
    TS->>BA: Request backtest with optimized parameters SMA(20, 100)
```

Sources: [tutorials_advanced/lmm_agent_opt_smacross.ipynb:76-127](), [tutorials_advanced/lmm_agent_mplfinance.ipynb:83-111]()

## Example: SMA Crossover Strategy

The system includes a pre-defined `SMA_CrossOver` strategy and supports custom implementations via the `test_module.py` pattern.

[finrobot/functional/quantitative.py:86-95]()

### Custom Strategy Implementation
Users can define strategies by inheriting from `bt.Strategy`, implementing:
*   `__init__`: For indicator setup (e.g., `bt.indicators.SMA`).
*   `next`: For the core logic (e.g., `if self.fast > self.slow: self.buy()`).
*   `notify_order`: To track execution price and commission.

Sources: [test_module.py:5-90](), [finrobot/functional/quantitative.py:100-136]()

## Performance Metrics

The backtesting engine automatically attaches several analyzers to provide a quantitative summary after the visual inspection:

| Analyzer | Purpose | File Reference |
|----------|---------|----------------|
| `SharpeRatio` | Risk-adjusted returns | [finrobot/functional/quantitative.py:133]() |
| `DrawDown` | Max peak-to-trough decline | [finrobot/functional/quantitative.py:134]() |
| `TradeAnalyzer` | Win rate, profit/loss per trade | [finrobot/functional/quantitative.py:136]() |
| `Returns` | Total, average, and compound returns | [finrobot/functional/quantitative.py:135]() |

Sources: [finrobot/functional/quantitative.py:144-156]()

---

# Page: FinRobot Equity Web Application

# FinRobot Equity Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot_equity/web_app/database/connection.py](finrobot_equity/web_app/database/connection.py)
- [finrobot_equity/web_app/database/crud.py](finrobot_equity/web_app/database/crud.py)
- [finrobot_equity/web_app/main.py](finrobot_equity/web_app/main.py)
- [finrobot_equity/web_app/templates/index.html](finrobot_equity/web_app/templates/index.html)
- [requirements-equity.txt](requirements-equity.txt)

</details>



The FinRobot Equity Web Application is a professional-grade, FastAPI-based interface designed to provide a user-friendly frontend for the complex equity research report generation pipeline. It bridges the gap between the low-level agentic workflows and end-users by providing authentication, task management, real-time progress tracking, and report archival.

### System Overview

The application is structured as a full-stack solution integrating a FastAPI backend with a Vue.js-driven frontend. It manages the lifecycle of an equity research task from the initial ticker submission to the final PDF generation.

#### Core Application Architecture
The following diagram illustrates the relationship between the web application components and the underlying equity research scripts.

**Web Application to Pipeline Bridge**
```mermaid
graph TD
    subgraph "Web Application Space (FastAPI)"
        A["main.py (App Entry)"] --> B["auth.py (Authentication)"]
        A --> C["database/crud.py (Persistence)"]
        A --> D["admin_routes.py (Management)"]
        A --> E["Task Manager (In-Memory/File)"]
    end

    subgraph "Execution Space (Subprocess)"
        E -- "subprocess.Popen" --> F["generate_financial_analysis.py"]
        F --> G["create_equity_report.py"]
        G --> H["generate_pdf_report.py"]
    end

    subgraph "Storage Layer"
        C --> I[("finrobot.db / PostgreSQL")]
        E --> J["logs/task_ID.log"]
        H --> K["output/report_ID.pdf"]
    end
```
**Sources:** [finrobot_equity/web_app/main.py:1-70](), [finrobot_equity/web_app/database/crud.py:193-223]()

### Key Features

*   **Asynchronous Task Execution:** Research reports are generated in the background using Python's `subprocess` and `threading` modules to prevent blocking the web server [finrobot_equity/web_app/main.py:3-4]().
*   **Dual-Layer Logging:** Progress is tracked simultaneously in memory for rapid frontend polling and persisted to the filesystem in `finrobot_equity/logs/` for historical auditing [finrobot_equity/web_app/main.py:82-117]().
*   **Secure Authentication:** Supports local email/password registration and GitHub OAuth integration, managed via session cookies [finrobot_equity/web_app/main.py:19-22, 118-183]().
*   **Relational Persistence:** Uses SQLAlchemy to manage users, sessions, and report requests, supporting both SQLite for local development and PostgreSQL for production [finrobot_equity/web_app/database/connection.py:9-27]().

### Component Interaction

The web application acts as an orchestrator for the `finrobot_equity` core logic. When a user submits a ticker via the `index.html` interface, the backend creates a `ReportRequest` entry in the database and spawns a background thread to execute the three-stage report generation pipeline.

**Data Flow: Request to Report**
```mermaid
sequenceDiagram
    participant U as "User (Vue.js)"
    participant A as "FastAPI (main.py)"
    participant D as "DB (crud.py)"
    participant S as "Script (Subprocess)"

    U->>A: POST /api/reports (Ticker)
    A->>D: create_report_request()
    D-->>A: task_id
    A->>S: Run Stage 1: Analysis
    A-->>U: 202 Accepted (task_id)
    loop Polling
        U->>A: GET /api/tasks/{task_id}
        A->>D: get_report_request()
        A-->>U: Status + Logs
    end
    S->>A: Pipeline Complete
    A->>D: update_report_request(status='completed')
```
**Sources:** [finrobot_equity/web_app/main.py:110-117](), [finrobot_equity/web_app/database/crud.py:226-250](), [finrobot_equity/web_app/templates/index.html:80-117]()

---

### Detailed Documentation

The following child pages provide deep-dives into specific layers of the application:

#### [Web API and Frontend](#6.1)
Covers the FastAPI REST endpoints, the GitHub OAuth flow implementation, and the Vue.js frontend architecture. It details how the application handles the subprocess-based execution of the analysis pipeline and the dual-logging strategy for real-time updates.

#### [Database and Deployment](#6.2)
Covers the SQLAlchemy ORM models (`User`, `Session`, `ReportRequest`), the multi-environment database connection strategy, and the configuration required for deploying the application via Docker or Google Cloud SQL.

### Technical Requirements
The web application requires specific dependencies listed in `requirements-equity.txt`, including `fastapi`, `sqlalchemy`, and `pg8000` for production database connectivity [requirements-equity.txt:37-46]().

---

# Page: Web API and Frontend

# Web API and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finrobot_equity/web_app/admin_routes.py](finrobot_equity/web_app/admin_routes.py)
- [finrobot_equity/web_app/auth.py](finrobot_equity/web_app/auth.py)
- [finrobot_equity/web_app/database/crud.py](finrobot_equity/web_app/database/crud.py)
- [finrobot_equity/web_app/main.py](finrobot_equity/web_app/main.py)
- [finrobot_equity/web_app/middleware/request_logger.py](finrobot_equity/web_app/middleware/request_logger.py)
- [finrobot_equity/web_app/static/style.css](finrobot_equity/web_app/static/style.css)
- [finrobot_equity/web_app/templates/index.html](finrobot_equity/web_app/templates/index.html)
- [finrobot_equity/web_app/templates/login.html](finrobot_equity/web_app/templates/login.html)
- [finrobot_equity/web_app/templates/parallel_dashboard.html](finrobot_equity/web_app/templates/parallel_dashboard.html)

</details>



The FinRobot Equity Research Platform provides a modern, asynchronous web interface for orchestrating complex financial analysis workflows. The system is built on a **FastAPI** REST backend and a **Vue.js** frontend, utilizing a subprocess-based execution model to handle long-running agentic tasks without blocking the web server.

## 1. System Architecture and Data Flow

The web application follows a decoupled architecture where the API manages task state and user sessions while offloading the heavy lifting of the three-stage analysis pipeline to background processes.

### 1.1 Implementation Overview
- **Backend Framework**: FastAPI [finrobot_equity/web_app/main.py:42]()
- **Frontend Framework**: Vue.js (v3) via CDN [finrobot_equity/web_app/templates/index.html:9]()
- **Database ORM**: SQLAlchemy with support for SQLite and PostgreSQL [finrobot_equity/web_app/main.py:50-52]()
- **Task Execution**: Python `subprocess` with thread-safe monitoring [finrobot_equity/web_app/main.py:3-4, 307-320]()

### 1.2 Analysis Pipeline Execution Model
The system uses a **Three-Stage Subprocess Pipeline** to generate reports. Each stage is executed as a separate script to ensure memory isolation and process stability:
1.  **Stage 1: Analysis**: `generate_financial_analysis.py` [finrobot_equity/web_app/main.py:311]()
2.  **Stage 2: Formatting**: `create_equity_report.py` [finrobot_equity/web_app/main.py:334]()
3.  **Stage 3: PDF Generation**: `generate_pdf_report.py` [finrobot_equity/web_app/main.py:356]()

### 1.3 System Entity Mapping
The following diagram bridges the high-level web concepts to the specific code entities implementing them.

**Web-to-Code Entity Map**
```mermaid
graph TD
    subgraph "Frontend Space (Vue.js)"
        UI["index.html"]
        POLL["pollStatus()"]
        LAUNCH["launchTask()"]
    end

    subgraph "API Space (FastAPI)"
        EP_LAUNCH["/api/analyze (POST)"]
        EP_STATUS["/api/status/{task_id} (GET)"]
        MW_LOG["RequestLoggerMiddleware"]
    end

    subgraph "Execution Space (Subprocess)"
        STAGE1["generate_financial_analysis.py"]
        STAGE2["create_equity_report.py"]
        STAGE3["generate_pdf_report.py"]
    end

    UI --> LAUNCH
    LAUNCH -- "JSON Body" --> EP_LAUNCH
    EP_LAUNCH -- "subprocess.Popen" --> STAGE1
    POLL -- "Interval 2s" --> EP_STATUS
    EP_STATUS -- "Read tasks dict" --> UI
    STAGE1 --> STAGE2 --> STAGE3
    MW_LOG -- "log_request()" --> DB[(Database)]

    linkStyle default stroke-width:2px;
```
Sources: [finrobot_equity/web_app/main.py:284-400](), [finrobot_equity/web_app/templates/index.html:80-120](), [finrobot_equity/web_app/middleware/request_logger.py:12-20]()

---

## 2. Web API Endpoints

The REST API is organized into functional groups: authentication, task management, and administrative monitoring.

### 2.1 Authentication and GitHub OAuth
The platform supports local credentials and GitHub OAuth integration.
- **Local Auth**: Handled via `authenticate_user` and `create_user_session` [finrobot_equity/web_app/auth.py:49, 86]().
- **GitHub OAuth**: Uses `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` environment variables [finrobot_equity/web_app/main.py:20-21]().
- **Session Management**: Implemented using HTTP-only cookies (`session_id`) with configurable "remember me" duration [finrobot_equity/web_app/main.py:130-145]().

### 2.2 Task Management Endpoints
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/analyze` | POST | Triggers the 3-stage pipeline via `run_analysis_task` [finrobot_equity/web_app/main.py:284]() |
| `/api/status/{task_id}` | GET | Returns task progress, logs, and result paths [finrobot_equity/web_app/main.py:417]() |
| `/api/tasks` | GET | Lists all active and completed tasks for the current user [finrobot_equity/web_app/main.py:456]() |
| `/api/download/{task_id}` | GET | Retrieves the generated PDF or HTML report [finrobot_equity/web_app/main.py:476]() |

Sources: [finrobot_equity/web_app/main.py:120-185, 284-480]()

---

## 3. Frontend Implementation

The frontend is a single-page application (SPA) built with **Vue.js 3** and **Tailwind CSS**. It provides a real-time dashboard for launching and monitoring analysis "missions".

### 3.1 Task Polling Mechanism
The frontend maintains a `tasks` reactive object. When a mission is launched:
1.  The `launchTask` function sends the configuration to `/api/analyze` [finrobot_equity/web_app/templates/index.html:119]().
2.  The UI receives a `task_id` and begins polling `/api/status/{task_id}` every 2 seconds [finrobot_equity/web_app/templates/index.html:137]().
3.  The `pollStatus` function updates the UI state, including a real-time log terminal [finrobot_equity/web_app/templates/index.html:145]().

### 3.2 Dual Logging Strategy
FinRobot employs a dual logging strategy to ensure persistence and real-time visibility:
- **In-Memory Logs**: Current session logs are stored in the `tasks` dictionary for immediate retrieval [finrobot_equity/web_app/main.py:113-114]().
- **File-Based Logs**: Logs are persisted to `logs/task_{task_id}.log` [finrobot_equity/web_app/main.py:84-86]().
- **Function**: `append_task_log(task_id, message)` updates both simultaneously [finrobot_equity/web_app/main.py:110-116]().

---

## 4. Subprocess Pipeline Flow

The core logic of report generation is decoupled from the web server thread using `threading.Thread` and `subprocess.Popen`.

**Analysis Pipeline Flow**
```mermaid
sequenceDiagram
    participant WebApp as main.py
    participant DB as models.ReportRequest
    participant P1 as generate_financial_analysis.py
    participant P2 as create_equity_report.py
    participant P3 as generate_pdf_report.py

    WebApp->>DB: create_report_request (Status: pending)
    WebApp->>WebApp: Start background thread
    WebApp->>P1: subprocess.Popen (Stage 1)
    P1-->>WebApp: Logs via stdout/stderr
    Note over P1: Data Fetching & Analysis
    WebApp->>P2: subprocess.Popen (Stage 2)
    Note over P2: Report Formatting
    WebApp->>P3: subprocess.Popen (Stage 3)
    Note over P3: PDF Rendering
    WebApp->>DB: update_report_request (Status: completed)
```
Sources: [finrobot_equity/web_app/main.py:307-380](), [finrobot_equity/web_app/database/crud.py:193-223]()

### 4.1 Key Functions in Pipeline Management
- `run_analysis_task(task_id, ...)`: The main background thread function that orchestrates the sequence of subprocesses [finrobot_equity/web_app/main.py:307]().
- `append_task_log(task_id, message)`: Captures output from subprocess `stdout` and pipes it to the UI and log files [finrobot_equity/web_app/main.py:110]().
- `crud.update_report_request(...)`: Updates the database state (pending -> running -> completed/failed) [finrobot_equity/web_app/database/crud.py:226]().

---

## 5. Administrative Features

The application includes a set of administrative routes for monitoring system health and user activity.
- **Request Logging**: `RequestLoggerMiddleware` captures every API call (excluding static files) and logs metadata (IP, duration, status) to the `RequestLog` table [finrobot_equity/web_app/middleware/request_logger.py:12-105]().
- **Stats Dashboard**: The `/api/admin/stats` endpoint provides aggregated data on total users, reports generated, and recent API traffic [finrobot_equity/web_app/admin_routes.py:47-58]().
- **User Management**: Admins can view active users and detailed request histories [finrobot_equity/web_app/admin_routes.py:61-123]().

Sources: [finrobot_equity/web_app/admin_routes.py:1-160](), [finrobot_equity/web_app/middleware/request_logger.py:1-106]()

---

# Page: Database and Deployment

# Database and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [deploy.gcloud.sh](deploy.gcloud.sh)
- [finrobot_equity/core/tests/test_generate_report.py](finrobot_equity/core/tests/test_generate_report.py)
- [finrobot_equity/core/tests/test_modules.py](finrobot_equity/core/tests/test_modules.py)
- [finrobot_equity/web_app/database/__init__.py](finrobot_equity/web_app/database/__init__.py)
- [finrobot_equity/web_app/database/connection.py](finrobot_equity/web_app/database/connection.py)
- [finrobot_equity/web_app/database/models.py](finrobot_equity/web_app/database/models.py)
- [requirements-equity.txt](requirements-equity.txt)

</details>



This page documents the data persistence layer and deployment infrastructure for the FinRobot Equity Research web application. The system utilizes a flexible database strategy to support both local development and enterprise cloud environments, alongside a containerized deployment pipeline for Google Cloud Platform.

## Database Architecture

The application uses **SQLAlchemy ORM** to manage data persistence. The architecture is designed to be environment-agnostic, automatically switching between a local file-based database and a managed cloud database based on environment variables [finrobot_equity/web_app/database/connection.py:9-12]().

### Connection Strategy

The `DATABASE_URL` environment variable acts as the primary switch for the connection logic [finrobot_equity/web_app/database/connection.py:10-12]().

| Environment | Database Type | Implementation Details |
| :--- | :--- | :--- |
| **Local Dev** | SQLite | Uses a local file `finrobot.db` in the `data` directory. Configured with `StaticPool` and `check_same_thread: False` for compatibility with FastAPI's asynchronous nature [finrobot_equity/web_app/database/connection.py:17-27](). |
| **Production** | PostgreSQL | Typically deployed via Google Cloud SQL. Uses the `pg8000` driver for Python-native connectivity [requirements-equity.txt:46-46](), [deploy.gcloud.sh:79-79](). |

### Data Model Entity Relationship
The following diagram illustrates the relationship between the core SQLAlchemy models defined in `finrobot_equity/web_app/database/models.py`.

**FinRobot Web App Entity Schema**
```mermaid
erDiagram
    "User" ||--o{ "Session" : "manages"
    "User" ||--o{ "RequestLog" : "tracks"
    "User" ||--o{ "ReportRequest" : "submits"

    "User" {
        int id PK
        string email UK
        string password_hash
        string provider "local/github"
        datetime created_at
    }

    "Session" {
        int id PK
        string session_id UK
        int user_id FK
        datetime expires_at
    }

    "ReportRequest" {
        int id PK
        string task_id UK
        int user_id FK
        string ticker
        string status "pending/running/completed/failed"
        boolean generate_pdf
        datetime created_at
    }

    "RequestLog" {
        int id PK
        int user_id FK
        string endpoint
        int response_status
        int duration_ms
        datetime created_at
    }
```
Sources: [finrobot_equity/web_app/database/models.py:12-107](), [finrobot_equity/web_app/database/__init__.py:3-3]()

## Core Database Operations

The `crud.py` module (exposed via `finrobot_equity/web_app/database/__init__.py`) abstracts the standard Create, Read, Update, and Delete operations.

*   **User Management**: Handles user creation, email-based lookups, and password verification [finrobot_equity/web_app/database/__init__.py:5-7]().
*   **Session Handling**: Manages stateful user sessions for the FastAPI frontend [finrobot_equity/web_app/database/__init__.py:8-10]().
*   **Task Tracking**: The `create_report_request` and `update_report_request` functions are critical for the asynchronous report generation pipeline, allowing the frontend to poll for task status via `task_id` [finrobot_equity/web_app/database/__init__.py:12-13]().
*   **Analytics**: Provides system-wide statistics such as `get_user_stats` and `get_report_stats` for administrative monitoring [finrobot_equity/web_app/database/__init__.py:14-16]().

Sources: [finrobot_equity/web_app/database/crud.py](), [finrobot_equity/web_app/database/__init__.py:4-17]()

## Deployment Configuration

The application is containerized using Docker and optimized for deployment on **Google Cloud Run**.

### Containerization (Docker)
The `Dockerfile` uses a multi-stage approach to minimize image size while ensuring all financial visualization dependencies are met.

*   **Base Image**: `python:3.13-slim` [Dockerfile:1]().
*   **System Dependencies**: Installs `build-essential` for compiling numerical libraries and `libfreetype6`/`libfontconfig1` for `matplotlib` font rendering in PDF reports [Dockerfile:8-11]().
*   **Entrypoint**: Launches the FastAPI application using `uvicorn` on port 8001 [Dockerfile:24]().

### Cloud Infrastructure (GCP)
The `deploy.gcloud.sh` script automates the provisioning of the full production stack.

**Deployment Flow: Local to Cloud**
```mermaid
graph TD
    subgraph "Local Environment"
        "Code"["Source Code"]
        "Config"["config.ini"]
    end

    subgraph "Google Cloud Platform"
        "CB"["Cloud Build"]
        "AR"["Artifact Registry"]
        "SM"["Secret Manager"]
        "GCS"["Cloud Storage"]
        "SQL"["Cloud SQL (PostgreSQL)"]
        "CR"["Cloud Run (finrobot-equity)"]
    end

    "Code" --> "CB"
    "CB" --> "AR"
    "AR" --> "CR"
    "Config" --> "SM"
    "SM" -.-> "CR"
    "CR" <--> "SQL"
    "CR" <--> "GCS"
```

**Key Deployment Components:**
1.  **Secret Manager**: Stores `config.ini` containing sensitive API keys (OpenAI, FMP, etc.), which are mounted as a volume in the container at `/app/finrobot_equity/core/config/config.ini` [deploy.gcloud.sh:94-108](), [deploy.gcloud.sh:143-143]().
2.  **Cloud Storage (GCS)**: Used for persistent storage of generated PDF reports. The bucket is mounted to the container's output directory using Cloud Run's second-generation execution environment [deploy.gcloud.sh:145-146]().
3.  **Cloud SQL**: A PostgreSQL instance is provisioned to handle the SQLAlchemy models defined in the application [deploy.gcloud.sh:55-65]().

Sources: [Dockerfile:1-24](), [deploy.gcloud.sh:15-163](), [.dockerignore:1-20]()

## Environment Setup and Requirements

The `requirements-equity.txt` file specifies the necessary drivers and libraries for the database and web layer:
*   `sqlalchemy>=2.0.0`: Core ORM [requirements-equity.txt:39]().
*   `pg8000`: Pure-python PostgreSQL driver for Cloud SQL [requirements-equity.txt:46]().
*   `fastapi`: Web framework [requirements-equity.txt:38]().
*   `bcrypt`: Secure password hashing for the `User` model [requirements-equity.txt:43]().

Sources: [requirements-equity.txt:37-47]()

---

# Page: Glossary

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