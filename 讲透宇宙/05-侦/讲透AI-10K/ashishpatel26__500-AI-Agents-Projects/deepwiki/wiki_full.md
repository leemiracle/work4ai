# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



The `500-AI-Agents-Projects` repository is a comprehensive technical catalog designed for developers, researchers, and teams to explore, run, and implement AI agent architectures. It serves as both a curated index of over 500 industry-specific use cases and a host for 21+ locally runnable, standardized agent implementations. The repository bridges the gap between high-level agentic design patterns and concrete code execution across five major frameworks: **LangGraph**, **CrewAI**, **AutoGen**, **Agno**, and **LlamaIndex**.

Sources: [README.md:1-31](), [README.md:71-77]()

## Repository Structure and Core Components

The repository is organized into distinct functional areas that separate documentation, interactive web interfaces, educational content, and runnable source code.

| Directory / File | Description |
|:---|:---|
| `agents/` | Contains 21+ self-contained, runnable AI agents. Each follows a strict five-file layout for reproducibility. |
| `web/` | A React-based Single Page Application (SPA) built with Vite that provides a GUI for the catalog. |
| `crewai_mcp_course/` | A specialized course focused on integrating CrewAI with Model Context Protocol (MCP) via FastMCP. |
| `images/` | Visual assets, including industry mind maps and architectural diagrams. |
| `README.md` | The primary entry point containing the framework comparison matrix and the master use case tables. |
| `CONTRIBUTION.md` | Defines the technical standards for new agents, including the `metadata.yaml` schema and DCO requirements. |

Sources: [README.md:54-63](), [CONTRIBUTION.md:24-57](), [crewai_mcp_course/README.md:1-15]()

### Logical Architecture: Data and Code Flow

The repository operates as a "pointer architecture," where the `web/` application dynamically imports agent data and industry metadata to provide an interactive experience.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Industry Use Cases Table"] -- "Defines" --> B["Business Requirements"]
        B -- "Maps to" --> C["Framework Selection"]
    end

    subgraph "Code_Entity_Space"
        D["agents/ directory"] -- "Contains" --> E["agent.py"]
        E -- "Uses" --> F["Framework Classes"]
        F -- "e.g." --> G["StateGraph (LangGraph)"]
        F -- "e.g." --> H["Crew (CrewAI)"]
        F -- "e.g." --> I["ConversableAgent (AutoGen)"]
        
        J["web/content.js"] -- "Imports" --> K["metadata.yaml"]
        K -- "References" --> E
    end

    C -.-> F
    A -.-> D
```

Sources: [README.md:71-83](), [CONTRIBUTION.md:44-57](), [README.md:91-108]()

## Supported Frameworks and Orchestration Patterns

The repository categorizes projects based on five core frameworks, each suited for specific architectural patterns.

*   **LangGraph**: Best for stateful, cyclic workflows and complex RAG pipelines using `StateGraph`.
*   **CrewAI**: Optimized for role-based multi-agent collaboration and business process automation using `Crews` and `Flows`.
*   **AutoGen**: Targeted at code generation and self-healing research workflows using `GroupChat` and `ConversableAgent`.
*   **Agno**: A lightweight framework for single-agent tool integration via the `Assistant` class.
*   **LlamaIndex**: Focused on data-centric agents and enterprise-grade document RAG pipelines.

Sources: [README.md:71-83]()

## Runnable Agent Pattern

Every project within the `agents/` directory follows a standardized implementation pattern to ensure "Quick Start" capability (running in under 5 minutes).

```mermaid
flowchart LR
    subgraph "Standardized_Agent_Package"
        direction TB
        M["metadata.yaml"] --> P["agent.py"]
        R["requirements.txt"] --> P
        E[".env.example"] --> P
        D["README.md"] --> P
    end

    P -- "Executes" --> L["LLM (GPT-4o/Local)"]
    P -- "Invokes" --> T["Tools/APIs"]
    
    subgraph "Execution_Environment"
        V["Python VirtualEnv / uv"]
    end
    
    V --> R
```

### The metadata.yaml Schema
The `metadata.yaml` file is critical for the repository's discoverability and automation. It includes fields such as `framework`, `difficulty`, `llm`, and `entrypoint`.

Sources: [CONTRIBUTION.md:24-57](), [README.md:34-48]()

## Educational Integration: CrewAI MCP Course
The `crewai_mcp_course/` directory provides a structured learning path for integrating agents with external data sources via the Model Context Protocol (MCP). It features three progressive lessons:
1.  **Lesson 1**: Basic `CrewAI` agent setup.
2.  **Lesson 2**: `FastMCP` server integration for tool access.
3.  **Lesson 3**: Advanced multi-agent workflows sharing data via an MCP server.

Sources: [crewai_mcp_course/README.md:9-53]()

## Navigation and Child Pages
For deeper technical dives into specific areas of the repository, refer to the following child pages:
*   **Industry Use Cases**: Detailed breakdown of applications in Healthcare, Finance, and more.
*   **Framework Details**: Deep dives into `LangGraph`, `CrewAI`, `AutoGen`, and `Agno` implementations.
*   **Web App Architecture**: Technical details of the React Atlas SPA located in `web/`.
*   **Contribution & Security**: Guidelines for DCO sign-offs and the `metadata.yaml` schema.

Sources: [README.md:54-63](), [CONTRIBUTION.md:107-139]()

---

# Page: AI Agent Use Cases by Industry

# AI Agent Use Cases by Industry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/AIAgentUseCase.jpg](images/AIAgentUseCase.jpg)
- [images/industry_usecase.png](images/industry_usecase.png)
- [images/industry_usecase1.png](images/industry_usecase1.png)

</details>



## Purpose and Scope

This document presents a high-level catalog of AI agent use cases organized by industry. The repository contains over 500 projects spanning frameworks like **LangGraph**, **CrewAI**, **AutoGen**, **Agno**, and **LlamaIndex** [README.md:24-25](). This page serves as a directory for industry-specific implementations, linking to child pages that contain deeper technical details and specific code entity associations.

## Industry Overview

The following diagram illustrates the primary industries and representative AI agent applications covered in this repository:

```mermaid
graph TD
    A["AI Agent Applications"] --> B["Healthcare"]
    A --> C["Finance"]
    A --> D["Education"]
    A --> E["Customer Service"]
    A --> F["Retail"]
    A --> G["Transportation"]
    A --> H["Manufacturing"]
    A --> I["Real Estate"]
    A --> J["Agriculture"]
    A --> K["Energy"]
    A --> L["Entertainment"]
    A --> M["Legal"]
    A --> N["Human Resources"]
    A --> O["Hospitality"]
    A --> P["Gaming"]
    A --> Q["Cybersecurity"]
    A --> R["E-commerce"]
    A --> S["Supply Chain"]
    
    B --> B1["HIA - Health Insights Agent"]
    B --> B2["AI Health Assistant"]
    C --> C1["Automated Trading Bot"]
    D --> D1["Virtual AI Tutor"]
    E --> E1["24/7 AI Chatbot"]
    F --> F1["Product Recommendation Agent"]
    G --> G1["Self-Driving Delivery Agent"]
    H --> H1["Factory Process Monitoring Agent"]
    I --> I1["Property Pricing Agent"]
    J --> J1["Smart Farming Assistant"]
    K --> K1["Energy Demand Forecasting Agent"]
    L --> L1["Content Personalization Agent"]
    M --> M1["Legal Document Review Assistant"]
    N --> N1["Recruitment Recommendation Agent"]
    O --> O1["Virtual Travel Assistant"]
    P --> P1["AI Game Companion Agent"]
    Q --> Q1["Real-Time Threat Detection Agent"]
    R --> R1["E-commerce Personal Shopper Agent"]
    S --> S1["Logistics Optimization Agent"]
```
Sources: [README.md:87-111]()

## Implementation Mapping

The repository maps industry needs to specific framework implementations and runnable agents found in the `agents/` directory.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Req["Business Requirement"]
        Ind["Industry Context"]
    end

    subgraph "Code Entity Space"
        direction TB
        AgentDir["agents/ directory"]
        Meta["metadata.yaml"]
        Script["agent.py"]
        Data["content.js (Web UI)"]
    end

    Req --> Ind
    Ind --> Data
    Data -- "references" --> AgentDir
    AgentDir -- "defines" --> Meta
    Meta -- "entrypoint" --> Script
```
Sources: [web/src/data/content.js:1-10](), [agents/21-pii-sanitization-agent/metadata.yaml:1-10]()

## Industry Specifics

### Healthcare
Healthcare agents focus on medical report analysis and diagnostic assistance. Key projects include the **Health Insights Agent (HIA)** and the **AI Health Assistant** [README.md:93-94]().
For details, see [Healthcare](#2.1).

### Finance
Financial implementations cover automated trading bots and smart contract wallet SDKs with enforced spend limits [README.md:95-96]().
For details, see [Finance](#2.2).

### Education
Educational use cases emphasize personalized learning through virtual tutors and adaptive content delivery [README.md:97]().
For details, see [Education](#2.3).

### Additional Industries
The repository also includes extensive implementations for:
* **Customer Service**: 24/7 chatbots using LangGraph [README.md:98]().
* **Retail & E-commerce**: Recommendation engines and personal shoppers [README.md:99,110]().
* **Legal**: Automated document review and clause highlighting [README.md:106]().
* **Cybersecurity**: Real-time threat detection and PII sanitization [README.md:109]().
For details, see [Additional Industries](#2.4).

## Industry Application Matrix

The following table provides a high-level summary of core industry implementations:

| Industry | Use Case | Description | Implementation Link |
|----------|----------|-------------|---------------------|
| Healthcare | HIA | Medical report analysis | [harshhh28/hia](https://github.com/harshhh28/hia) |
| Finance | Trading Bot | Real-time market analysis | [MingyuJ666/Stockagent](https://github.com/MingyuJ666/Stockagent) |
| Education | AI Tutor | Personalized learning | [hqanhh/EduGPT](https://github.com/hqanhh/EduGPT) |
| Legal | Doc Review | Clause highlighting | [firica/legalai](https://github.com/firica/legalai) |
| Manufacturing | Process Monitor | Quality control | [yuchenxia/llm4ias](https://github.com/yuchenxia/llm4ias) |

Sources: [README.md:91-111]()

## Usage Guidelines

To leverage these industry implementations:
1. **Browse via Web UI**: Use the React Atlas SPA (`/use-cases` route) to filter by industry [web/src/App.jsx:38]().
2. **Local Execution**: Navigate to the `agents/` directory for pre-configured, self-contained implementations [README.md:34-48]().
3. **Framework Selection**: Consult the [Framework Comparison](#-framework-comparison) in the README to choose between LangGraph, CrewAI, AutoGen, or Agno based on industry complexity [README.md:67-83]().

Sources: [README.md:54-64](), [web/src/App.jsx:30-50]()

---

# Page: Healthcare

# Healthcare

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of AI agent applications in the healthcare industry as catalogued in the `500-AI-Agents-Projects` repository. It details the implementation patterns for healthcare-specific AI agents, specifically focusing on the **Health Insights Agent (HIA)** and the **AI Health Assistant**. These agents leverage Large Language Models (LLMs) to bridge the gap between complex medical data and actionable clinical insights.

Sources: [README.md:22-31](), [README.md:91-94]()

## Healthcare AI Agent Use Cases

The repository identifies two primary healthcare AI agent implementations that serve as reference architectures for medical informatics:

| Agent Name | Industry | Description | Implementation Link |
|:---|:---|:---|:---|
| **HIA (Health Insights Agent)** | Healthcare | Analyses medical reports and provides health insights | [github.com/harshhh28/hia](https://github.com/harshhh28/hia) |
| **AI Health Assistant** | Healthcare | Diagnoses and monitors diseases using patient data | [github.com/ahmadvh/AI-Agents-for-Medical-Diagnostics](https://github.com/ahmadvh/AI-Agents-for-Medical-Diagnostics) |

Sources: [README.md:91-94]()

## Technical Architecture

### Health Insights Agent (HIA) Implementation

The HIA is designed as an analytical pipeline that transforms unstructured medical documentation into structured insights. It utilizes Natural Language Processing (NLP) to parse complex terminology.

#### Natural Language to Code Entity Mapping (HIA)

The following diagram maps high-level medical analysis requirements to the conceptual code entities required for an HIA implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Analyze this blood test report'"]
        NL2["'Summarize patient history'"]
    end

    subgraph "Code Entity Space (HIA Implementation)"
        direction TB
        E1["Medical_Document_Parser"]
        E2["NLP_Processor"]
        E3["Medical_Entity_Extractor"]
        E4["Health_Insights_Generator"]
        
        E1 -- "extracts text" --> E2
        E2 -- "identifies tokens" --> E3
        E3 -- "provides context to" --> E4
    end

    NL1 -.-> E1
    NL2 -.-> E4
```

Sources: [README.md:93-93]()

### AI Health Assistant Architecture

The AI Health Assistant operates as a monitoring agent, focusing on longitudinal patient data. It is often implemented using stateful frameworks like **LangGraph** to handle the temporal nature of disease monitoring.

#### System Architecture and Data Flow

```mermaid
graph TD
    subgraph "Data_Ingestion"
        A["Patient_Data_Collector"]
        B["Vital_Signs_Analyzer"]
    end

    subgraph "Core_Logic"
        C["Diagnostic_Engine"]
        D["Disease_Monitor"]
    end

    subgraph "Framework_Orchestration"
        E["StateGraph_Manager"]
        F["Medical_LLM_Interface"]
    end

    A --> B
    B --> E
    E --> C
    C --> D
    D --> F
    F --> G["Physician_Dashboard"]
```

Sources: [README.md:71-77](), [README.md:94-94]()

## Implementation Frameworks for Healthcare

Healthcare agents in this repository are categorized by the framework used for orchestration. The choice of framework impacts how medical data is processed:

| Framework | Role in Healthcare Agents | Suitability |
|:---|:---|:---|
| **LangGraph** | Managing stateful patient history and RAG-based clinical guidelines. | High (for complex diagnostics) |
| **CrewAI** | Multi-agent teams (e.g., a "Radiologist Agent" collaborating with a "General Practitioner Agent"). | High (for role-based analysis) |
| **Agno** | Lightweight agents for single-task tool integration (e.g., a calculator for BMI or dosage). | Medium (for simple tools) |

Sources: [README.md:71-84]()

## Data Flow and Security

Medical agents must adhere to strict data handling protocols. The repository includes a **PII Sanitization Agent** which serves as a critical utility for healthcare implementations to ensure HIPAA and GDPR compliance.

### PII Sanitization Flow

Before a medical report is sent to a non-HIPAA compliant LLM provider, it must pass through a sanitization layer:

```mermaid
sequenceDiagram
    participant MR as Medical Record
    participant PSA as PII_Sanitization_Agent
    participant LLM as Healthcare_LLM
    participant UI as Physician_Interface

    MR->>PSA: Raw Patient Data (Name, DOB, SSN)
    Note over PSA: Executes [agents/21-pii-sanitization-agent/agent.py]()
    PSA->>PSA: Identify & Mask Entities
    PSA->>LLM: Sanitized Data (Anonymized)
    LLM->>PSA: Clinical Analysis
    PSA->>UI: Re-identified Analysis (Internal Only)
```

Sources: [README.md:24-24](), [README.md:93-94]()

## Key Implementation Considerations

1.  **Medical Knowledge Integration**: Agents like HIA require integration with medical knowledge bases (e.g., PubMed, UMLS) to validate LLM outputs against clinical evidence.
2.  **State Management**: For the AI Health Assistant, maintaining a history of symptoms over time is crucial, making `StateGraph` patterns in LangGraph particularly effective [README.md:73-73]().
3.  **Tool Use**: Healthcare agents utilize specialized tools for calculating medical scores (e.g., CHADS2, MELD) via framework-specific tool-calling mechanisms [README.md:76-76]().

Sources: [README.md:71-84](), [README.md:91-94]()

---

# Page: Finance

# Finance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of AI agent implementations in the finance industry as presented in the `500-AI-Agents-Projects` repository. It covers automated trading systems, financial analytics agents, and non-custodial wallet SDKs across multiple AI frameworks including Agno, CrewAI, and LangGraph. These projects showcase practical applications of AI in financial markets, investment management, and decentralized finance (DeFi).

Sources: [README.md:24-30](), [README.md:95-96]()

## AI Agent Use Cases in Finance

Financial AI agents in this repository serve various specialized functions to enhance financial operations and decision-making:

| Agent Type | Primary Function | Framework | Code Source |
|------------|------------------|-----------|-------------|
| **Automated Trading Bot** | Stock trading with real-time market analysis | Independent | [README.md:95]() |
| **Agent Wallet SDK** | Non-custodial smart contract wallet SDK with spend limits | Independent | [README.md:96]() |
| **Stock Analysis Tool** | Financial data analysis and decision support | CrewAI | [README.md:213]() |
| **Finance Agent** | Market insights, analyst recommendations, financial deep-dives | Agno | [README.md:246]() |
| **Financial Reasoning Agent** | Stock analysis with reasoning tools and Yahoo Finance data | Agno | [README.md:252]() |
| **Thinking Finance Agent** | Stock market insights and financial analysis | Agno | [README.md:254]() |
| **Investment Portfolio Agent** | Portfolio management and optimization | CrewAI | [README.md:214]() |

Sources: [README.md:95-96](), [README.md:213-214](), [README.md:246-254]()

## Framework Implementation Overview

### Finance Agent System Architecture
This diagram illustrates the general architecture of finance-focused AI agents, mapping high-level functions to the underlying tools like `YFinanceTools` and `DuckDuckGo` commonly used in the `Agno` and `CrewAI` implementations.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["User Financial Query"] --> B["Intent Classifier"]
        B --> C["Agent Orchestrator"]
    end

    subgraph "Code Entity Space"
        C --> D["YFinanceTools"]
        C --> E["DuckDuckGo"]
        C --> F["ReasoningEngine"]
        
        D --> D1["get_stock_price()"]
        D --> D2["get_analyst_recommendations()"]
        E --> E1["search_market_news()"]
        F --> F1["Claude-3.5-Sonnet"]
    end

    subgraph "Data Sources"
        D1 --> G["Yahoo Finance API"]
        E1 --> H["Web Search Results"]
    end

    F1 --> I["Final Financial Report"]
```

Sources: [README.md:246-254](), [README.md:75-77]()

## Automated Trading and Wallets

### Automated Trading Bot
The **Automated Trading Bot** ([README.md:95]()) is a standalone implementation focused on executing trades based on real-time market signals. It integrates technical analysis indicators with execution logic to manage positions autonomously.

### Agent Wallet SDK
The **Agent Wallet SDK** ([README.md:96]()) introduces a security layer for financial agents. It provides a non-custodial smart contract wallet specifically designed for AI agents, featuring:
*   **Enforced Spend Limits**: Programmatic constraints on how much an agent can transact.
*   **Smart Contract Integration**: Secure interaction with blockchain protocols.

Sources: [README.md:95-96]()

## Multi-Agent Stock Analysis (CrewAI)

The CrewAI framework enables role-based collaboration for complex financial tasks. The `stock_analysis` implementation ([README.md:213]()) typically utilizes a "Crew" of specialized agents.

### Agent Collaboration Flow

```mermaid
flowchart LR
    subgraph "CrewAI_Finance_Crew"
        direction TB
        A["FinancialAnalyst"] -- "Technical Indicators" --> B["InvestmentAdvisor"]
        C["ResearchSpecialist"] -- "Market Sentiment" --> B
        B -- "Final Recommendation" --> D["Output_Report"]
    end

    subgraph "Tools_Layer"
        A --- T1["BrowserTool"]
        C --- T2["SearchTool"]
    end
```

Sources: [README.md:74](), [README.md:213]()

## Agno Finance Agents

The Agno framework (formerly Phidata) provides lightweight, tool-centric agents. The repository highlights three distinct Agno implementations:

1.  **Finance Agent**: A standard assistant configured with `YFinanceTools` to fetch stock prices, analyst recommendations, and company news [README.md:246]().
2.  **Financial Reasoning Agent**: Utilizes advanced reasoning models (like Claude 3.5 Sonnet) to perform multi-step deductions about market trends [README.md:252]().
3.  **Thinking Finance Agent**: Implements a "Chain of Thought" approach to analyze specific tickers like AAPL or NVDA before providing a final summary [README.md:254]().

### Agno Code-to-Function Mapping

```mermaid
flowchart TD
    subgraph "Agno Code Entities"
        Agent["Assistant / Agent Class"]
        Tools["YFinanceTools"]
        Model["LLM (OpenAI/Anthropic)"]
    end

    subgraph "Functional Roles"
        Agent -- "manages" --> Tools
        Agent -- "queries" --> Model
        Tools -- "provides" --> Data["Market Data"]
        Model -- "performs" --> Reasoning["Financial Reasoning"]
    end

    Data --> Reasoning
    Reasoning --> Result["Investment Insight"]
```

Sources: [README.md:76](), [README.md:246-254]()

## Technical Comparison of Implementations

| Feature | Trading Bot | CrewAI Analysis | Agno Finance Agents | Agent Wallet SDK |
|---------|-------------|-----------------|---------------------|------------------|
| **Primary Goal** | Execution | Research/Strategy | Real-time Insights | Transaction Security |
| **Framework** | Custom/Independent | CrewAI | Agno | Independent SDK |
| **Complexity** | High (Real-time) | Moderate (Workflows) | Low (Tool-based) | High (Security) |
| **Key Library** | Pandas, TA-Lib | crewai | agno | ethers/web3 |
| **LLM Role** | Strategy Logic | Collaborative Tasks | Tool Invocation | None (Logic-based) |

Sources: [README.md:71-78](), [README.md:95-96](), [README.md:246-254]()

## Integration with External Systems

Financial AI agents in this repository integrate with various external systems to access market data and execute financial actions:

*   **Market Data**: Yahoo Finance (via `YFinanceTools`), Alpha Vantage, and Bloomberg.
*   **Web Search**: DuckDuckGo and Google Search for sentiment and news analysis.
*   **Blockchain**: Smart contracts for non-custodial wallet operations via the `Agent Wallet SDK`.
*   **LLM Providers**: OpenAI (GPT-4o) and Anthropic (Claude 3.5 Sonnet) for reasoning and report generation.

Sources: [README.md:71-78](), [README.md:96](), [README.md:252]()

---

# Page: Education

# Education

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document examines AI agent use cases in the education sector as represented in the `500-AI-Agents-Projects` repository. It covers virtual tutoring systems, research assistants, study partners, and other AI-powered educational tools. The document focuses on technical implementations, architecture patterns, and integration approaches for education-specific AI agents.

Sources: [README.md:24-30](), [README.md:97]()

## Overview of AI Agents in Education

AI agents in the education sector serve as intelligent assistants that enhance the learning experience through personalized instruction, content creation, research assistance, and administrative support. These agents leverage Large Language Models (LLMs), retrieval systems, and specialized tools to deliver tailored educational experiences.

The primary categories of education-focused AI agents in this repository include:

1.  **Virtual AI Tutors**: Personalized educational assistants for students.
2.  **Research Assistants**: Tools for academic research and content synthesis.
3.  **Study Partners**: Interactive learning companions.
4.  **Educational Content Creators**: Systems that generate educational materials.

### Educational Agent Taxonomy
```mermaid
flowchart TD
    A["AI Agents in Education"] --> B["Virtual AI Tutors"]
    A --> C["Research Assistants"]
    A --> D["Study Partners"]
    A --> E["Educational Content Creators"]
    
    B --> B1["Personalized Instruction"]
    B --> B2["Progress Tracking"]
    B --> B3["Adaptive Learning"]
    
    C --> C1["Literature Review"]
    C --> C2["Citation Management"]
    C --> C3["Cross-Disciplinary Synthesis"]
    
    D --> D1["Learning Resource Discovery"]
    D --> D2["Question Answering"]
    D --> D3["Study Planning"]
    
    E --> E1["Curriculum Generation"]
    E --> E2["Assessment Creation"]
    E --> E3["Interactive Content"]
```
Sources: [README.md:97](), [README.md:247-249]()

## Key Education AI Agent Use Cases

### Virtual AI Tutor (EduGPT)
The **Virtual AI Tutor** (linked to the `EduGPT` project) provides personalized education tailored to individual learning needs and styles. This agent adapts content difficulty based on student performance and creates customized learning paths.

**Data Flow for Personalized Tutoring:**
```mermaid
sequenceDiagram
    participant S as "Student User"
    participant T as "EduGPT Agent"
    participant K as "Knowledge Base (RAG)"
    participant P as "Progress Tracker"
    
    S->>T: Submit question/request help
    T->>K: Retrieve relevant educational content
    K->>T: Return matching materials
    T->>P: Check student's learning history
    P->>T: Return progress data
    T->>T: Generate personalized response
    T->>S: Deliver tailored explanation
    S->>T: Complete practice exercises
    T->>P: Update student progress
```

**Technical Features:**
*   **Personalized learning pathways**: Adjusts explanations based on student history.
*   **Real-time feedback**: Offers immediate correction on practice exercises.
*   **Multi-format content**: Capable of handling various educational inputs.

Sources: [README.md:97]()

### Study Partner (Agno Framework)
The **Study Partner** agent assists learners by finding educational resources, answering questions, and creating comprehensive study plans. It is implemented using the `Agno` framework.

**Implementation Components:**
```mermaid
flowchart TD
    subgraph "Code Entity Space (Agno)"
        AG["Agno Assistant Class"]
        WS["Web Search Tool"]
        KB["Knowledge Base"]
    end

    subgraph "Natural Language Space"
        SP["Study Partner Agent"]
        RD["Resource Discovery"]
        SPP["Study Plan Creation"]
    end

    SP -- "implemented by" --> AG
    RD -- "uses" --> WS
    SPP -- "queries" --> KB
    AG -- "orchestrates" --> WS
    AG -- "orchestrates" --> KB
```

**Implementation Details:**
*   Built on the `Agno` framework [README.md:247]().
*   Integrates with web search capabilities for real-time resource discovery.
*   Generates structured study plans based on user-defined goals.

Sources: [README.md:247]()

### Research Scholar Agent
The **Research Scholar Agent** is an advanced academic assistant designed for sophisticated research tasks. It performs literature searches, analyzes recent publications, and synthesizes findings across disciplines.

**Key Capabilities:**
*   **Publication Analysis**: Extracts methodologies and results from academic papers.
*   **Citation Management**: Generates well-structured academic reports with proper citations.
*   **Knowledge Integration**: Recognizes patterns across different research domains.

Sources: [README.md:249]()

## Framework-Specific Educational Implementations

The repository features education-focused AI agents implemented across multiple frameworks, each with distinct orchestration patterns.

| Framework | Educational Agent Example | Key Capability |
| :--- | :--- | :--- |
| **Agno** | Study Partner | Lightweight tool integration for fast resource discovery [README.md:247](). |
| **Agno** | Research Scholar | Advanced RAG for academic synthesis [README.md:249](). |
| **Agno** | DeepKnowledge | Decomposes complex queries into sub-questions [README.md:258](). |
| **AutoGen** | Multimodal Agent Chat | Educational delivery combining text and visuals [README.md:151](). |
| **AutoGen** | Teaching Agents Skills | Demonstrates how agents can learn new capabilities [README.md:174](). |

### DeepKnowledge Agent Workflow
The `DeepKnowledge` agent (Agno) is particularly useful for education as it breaks down complex topics into digestible sub-components.

```mermaid
flowchart LR
    A["Complex Query"] --> B["DeepKnowledge Agent"]
    B --> C["Sub-question 1"]
    B --> D["Sub-question 2"]
    B --> E["Sub-question N"]
    C --> F["Synthesized Answer"]
    D --> F
    E --> F
    F --> G["Comprehensive Explanation"]
```
Sources: [README.md:258]()

## Technical Challenges and Considerations

Implementing AI agents in educational contexts presents several technical challenges:

| Challenge | Technical Requirement |
| :--- | :--- |
| **Knowledge Accuracy** | Implementation of **Self-RAG** or **Corrective RAG** to ensure factuality. |
| **Personalization** | Long-term memory management for student profiles. |
| **Alignment** | Mapping agent output to specific curriculum standards. |
| **Privacy** | Integration of agents like the `PII Sanitization Agent` to protect student data [README.md:293](). |

Sources: [README.md:97](), [README.md:247-249](), [README.md:293]()

---

# Page: Additional Industries

# Additional Industries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a detailed overview of AI agent applications across various industries not covered in previous sections. While [Healthcare](2.1), [Finance](2.2), and [Education](2.3) have dedicated pages due to their extensive AI agent implementations, this page examines the remaining industries showcased in the `500-AI-Agents-Projects` repository, including Customer Service, Retail, Transportation, Manufacturing, Real Estate, Agriculture, Energy, Entertainment, Legal, Human Resources, Hospitality, Gaming, Cybersecurity, E-commerce, and Supply Chain.

Sources: [README.md:87-113]()

## Industry Overview

The following industries represent diverse domains where AI agents are creating significant impact through specialized applications. Each industry leverages AI capabilities tailored to its unique requirements and challenges.

```mermaid
graph TD
    subgraph "Industry-Agent Mapping"
        A["Additional Industries"] --> B["Customer Service"]
        A --> C["Retail"]
        A --> D["Transportation"]
        A --> E["Manufacturing"]
        A --> F["Real Estate"]
        A --> G["Agriculture"]
        A --> H["Energy"]
        A --> I["Entertainment"]
        A --> J["Legal"]
        A --> K["Human Resources"]
        A --> L["Hospitality"]
        A --> M["Gaming"]
        A --> N["Cybersecurity"]
        A --> O["E-commerce"]
        A --> P["Supply Chain"]
        
        B --> B1["24/7 AI Chatbot"]
        C --> C1["Product Recommendation Agent"]
        D --> D1["Self-Driving Delivery Agent"]
        E --> E1["Factory Process Monitoring Agent"]
        F --> F1["Property Pricing Agent"]
        G --> G1["Smart Farming Assistant"]
        H --> H1["Energy Demand Forecasting Agent"]
        I --> I1["Content Personalization Agent"]
        J --> J1["Legal Document Review Assistant"]
        K --> K1["Recruitment Recommendation Agent"]
        L --> L1["Virtual Travel Assistant"]
        M --> M1["AI Game Companion Agent"]
        N --> N1["Real-Time Threat Detection Agent"]
        O --> O1["E-commerce Personal Shopper Agent"]
        P --> P1["Logistics Optimization Agent"]
    end
```

Sources: [README.md:98-113]()

## Industry-Specific AI Agent Use Cases

### Customer Service
The Customer Service industry utilizes AI agents to provide continuous support and handle routine inquiries.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| 24/7 AI Chatbot | Handles customer queries around the clock | [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents/blob/main/all_agents_tutorials/customer_support_agent_langgraph.ipynb) |

The customer support agent implementation typically follows a `LangGraph` workflow pattern for handling stateful inquiries [README.md:98]().

### Retail
Retail AI agents enhance the shopping experience by analyzing preferences to recommend relevant products.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Product Recommendation Agent | Suggests products based on preferences | [microsoft/RecAI](https://github.com/microsoft/RecAI) |

Sources: [README.md:99]()

### Transportation
In the transportation sector, AI agents optimize routes and enable autonomous delivery capabilities.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Self-Driving Delivery Agent | Optimizes routes and autonomously delivers packages | [sled-group/driVLMe](https://github.com/sled-group/driVLMe) |

Sources: [README.md:100]()

### Manufacturing
Manufacturing AI agents monitor production processes in real-time to ensure quality control.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Factory Process Monitoring Agent | Monitors production lines and quality | [yuchenxia/llm4ias](https://github.com/yuchenxia/llm4ias) |

Sources: [README.md:101]()

### Real Estate
AI agents in real estate analyze market trends and property data to provide accurate pricing.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Property Pricing Agent | Analyzes market trends for pricing | [AleksNeStu/ai-real-estate-assistant](https://github.com/AleksNeStu/ai-real-estate-assistant) |

Sources: [README.md:102]()

### Agriculture
Agricultural AI agents monitor crop conditions to optimize farming operations and yields.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Smart Farming Assistant | Insights on crop health and yield predictions | [mohammed97ashraf/LLM_Agri_Bot](https://github.com/mohammed97ashraf/LLM_Agri_Bot) |

Sources: [README.md:103]()

### Energy
In the energy sector, AI agents forecast demand patterns to optimize grid operations.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Energy Demand Forecasting Agent | Predicts energy usage for grid management | [yecchen/MIRAI](https://github.com/yecchen/MIRAI) |

Sources: [README.md:104]()

### Entertainment
Entertainment AI agents personalize content recommendations based on user preferences.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Content Personalization Agent | Recommends personalized media | [crosleythomas/MirrorGPT](https://github.com/crosleythomas/MirrorGPT) |

Sources: [README.md:105]()

### Legal
Legal AI agents automate document review processes to identify key clauses and streamline workflows.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Legal Document Review Assistant | Automates document review and highlights clauses | [firica/legalai](https://github.com/firica/legalai) |

Sources: [README.md:106]()

### Human Resources
HR AI agents match candidate profiles with job requirements to streamline recruitment.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Recruitment Recommendation Agent | Suggests best-fit candidates for job openings | [sentient-engineering/jobber](https://github.com/sentient-engineering/jobber) |

Sources: [README.md:107]()

### Hospitality
Hospitality AI agents help travelers plan itineraries based on their preferences and constraints.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Virtual Travel Assistant | Plans travel itineraries based on preferences | [nirbar1985/ai-travel-agent](https://github.com/nirbar1985/ai-travel-agent) |

Sources: [README.md:108]()

### Gaming
Gaming AI agents enhance player experiences by providing assistance and adapting to play styles.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| AI Game Companion Agent | Enhances player experience with assistance | [GaijinEntertainment/LLM-agent-game](https://github.com/GaijinEntertainment/LLM-agent-game) |

Sources: [README.md:109]()

### Cybersecurity
Cybersecurity AI agents monitor systems in real-time to detect and mitigate potential threats.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Real-Time Threat Detection Agent | Identifies potential threats and mitigates attacks | [tman-bose/cyber-security-llm-agents](https://github.com/tman-bose/cyber-security-llm-agents) |

Sources: [README.md:110]()

### E-commerce
E-commerce AI agents help customers discover products matching their preferences.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| E-commerce Personal Shopper Agent | Helps customers find products they'll love | [Rishabh-Jain-99/ShoppingGPT](https://github.com/Rishabh-Jain-99/ShoppingGPT) |

Sources: [README.md:111]()

### Supply Chain
Supply chain AI agents optimize logistics operations, including inventory management and routing.

| Use Case | Description | Source Repository |
|----------|-------------|------------|
| Logistics Optimization Agent | Efficient delivery routes and inventory management | [microsoft/OptiGuide](https://github.com/microsoft/OptiGuide) |

Sources: [README.md:112]()

## Implementation Architecture

The following diagram bridges the "Natural Language Space" of industry needs to the "Code Entity Space" of the repository's agents.

```mermaid
graph LR
    subgraph "Natural Language Space (Industry Needs)"
        Req1["Personalized Shopping"]
        Req2["Legal Review"]
        Req3["Supply Chain Optimization"]
    end

    subgraph "Code Entity Space (Implementation)"
        Code1["ShoppingGPT (E-commerce)"]
        Code2["legalai (Legal)"]
        Code3["OptiGuide (Supply Chain)"]
        
        AgentDir["agents/ directory"]
        Metadata["metadata.yaml"]
    end

    Req1 -.-> Code1
    Req2 -.-> Code2
    Req3 -.-> Code3
    
    Code1 --- AgentDir
    Code2 --- AgentDir
    Code3 --- AgentDir
    AgentDir --- Metadata
```

Sources: [README.md:87-113](), [README.md:58-60]()

## Framework Usage for Additional Industries

The repository provides a comparison of how different frameworks are suited for these diverse industry tasks.

| Framework | Best For | Complexity |
|-----------|----------|------------|
| **LangGraph** | Stateful workflows (Customer Service, Legal) | ⭐⭐⭐ |
| **CrewAI** | Role-based teams (Hospitality, HR) | ⭐⭐ |
| **AutoGen** | Code generation & Research (Cybersecurity, Supply Chain) | ⭐⭐⭐ |
| **Agno** | Lightweight tool integration (Retail, E-commerce) | ⭐ |

Sources: [README.md:71-78]()

## Conclusion

The additional industries covered in this document demonstrate the versatility of AI agents. From `ShoppingGPT` in E-commerce [README.md:111]() to `OptiGuide` in Supply Chain [README.md:112](), the repository provides working implementations that serve as templates for enterprise-grade agentic systems.

Sources: [README.md:1-24]()

---

# Page: Framework-Specific Implementations

# Framework-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [README.md](README.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the five primary AI agent frameworks featured in the 500-AI-Agents-Projects repository: **LangGraph**, **CrewAI**, **AutoGen**, **Agno**, and **LlamaIndex**. These frameworks represent the core orchestration engines used to build the projects in the `agents/` directory and the external use cases cataloged in the `README.md`.

For industry-specific applications, see [AI Agent Use Cases by Industry](#2). For details on the 21 self-contained implementations, see [Runnable Agent Implementations](#4).

Sources: [README.md:24-24](), [README.md:71-77]()

## Framework Comparison Matrix

The repository provides a decision guide for selecting a framework based on complexity, state management, and multi-agent capabilities.

| Framework | Best For | Complexity | Multi-Agent | Local LLM |
|-----------|----------|------------|-------------|-----------|
| **Agno** | Lightweight single agents, tool integration | ⭐ | ✅ | ✅ |
| **CrewAI** | Role-based teams, business automation | ⭐⭐ | ✅ | ✅ |
| **LlamaIndex** | Enterprise document pipelines, RAG | ⭐⭐ | ⚠️ | ✅ |
| **LangGraph** | Stateful workflows, complex graphs | ⭐⭐⭐ | ✅ | ✅ |
| **AutoGen** | Code generation, research, self-healing | ⭐⭐⭐ | ✅ | ✅ |

Sources: [README.md:71-83]()

## Framework Orchestration Patterns

The repository bridges high-level framework concepts to specific code entities. The following diagram illustrates how these frameworks map to implementation files and orchestration logic.

### Logic-to-Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space (Orchestration Patterns)"
        Stateful["Stateful Graphs & RAG"]
        RoleBased["Role-based Collaboration"]
        Conversation["Conversational Multi-Agent"]
        Specialized["Specialized Domain Assistants"]
    end

    subgraph "Code Entity Space (Framework Symbols)"
        LG["LangGraph: StateGraph / nodes"]
        CAI["CrewAI: Agent / Task / Crew"]
        AG["AutoGen: GroupChat / ConversableAgent"]
        PH["Agno: Assistant / Tool"]
    end

    subgraph "Repository Implementations"
        R1["agents/01-web-research-agent/agent.py"]
        R2["crewai_mcp_course/lesson_03/agent.py"]
        R3["agents/10-financial-analysis-agent/agent.py"]
    end

    Stateful -- "implements" --> LG
    RoleBased -- "implements" --> CAI
    Conversation -- "implements" --> AG
    Specialized -- "implements" --> PH

    LG -- "found in" --> R1
    CAI -- "found in" --> R2
    PH -- "found in" --> R3
```

Sources: [README.md:71-83](), [CONTRIBUTION.md:50-50](), [crewai_mcp_course/README.md:78-78]()

---

## CrewAI Framework
**Focus: Role-based Collaboration**

CrewAI is designed for business automation and rapid prototyping. It uses a structured approach where `Agent` objects are assigned specific `Task` objects, which are then orchestrated by a `Crew` using a `Process` (sequential or hierarchical). The repository includes a dedicated course for integrating CrewAI with Model Context Protocol (MCP) servers.

*   **Key Components:** `Agent`, `Task`, `Crew`, `Flow`.
*   **Featured Resource:** `crewai_mcp_course/` contains lessons on `FastMCP` server integration.
*   **For details, see [CrewAI Framework](#3.1).**

Sources: [README.md:74-74](), [crewai_mcp_course/README.md:11-53]()

---

## AutoGen Framework
**Focus: Code Generation & Conversational Solving**

AutoGen excels in scenarios requiring code execution and self-healing workflows. It relies on `ConversableAgent` instances that communicate via message passing. Complex patterns like `GroupChat` and `NestedChat` allow for sophisticated problem-solving where agents can invoke `UserProxyAgent` for human-in-the-loop or code execution.

*   **Key Components:** `ConversableAgent`, `GroupChat`, `GroupChatManager`.
*   **Primary Use Case:** Research and automated software engineering.
*   **For details, see [AutoGen Framework](#3.2).**

Sources: [README.md:75-75](), [README.md:82-82]()

---

## Agno Framework
**Focus: Lightweight Specialized Agents**

Agno (formerly Phidata) is the entry point for developers needing fast iteration. It centers around the `Assistant` class, which simplifies the integration of tools and domain-specific knowledge. It is highly effective for single-agent tasks like financial analysis or YouTube summarization.

*   **Key Components:** `Assistant`, `Tool`, `Storage`.
*   **Primary Use Case:** Fast prototyping and single-purpose specialized tools.
*   **For details, see [Agno Framework](#3.3).**

Sources: [README.md:76-76](), [README.md:80-80]()

---

## LangGraph Framework
**Focus: Stateful Graphs & Advanced RAG**

LangGraph provides the most granular control over agent logic by representing workflows as cyclic graphs. Using `StateGraph`, developers define `nodes` (functions) and `edges` (conditional transitions) that pass a shared `State` object. This is the preferred framework for production-grade RAG (Retrieval-Augmented Generation) pipelines.

*   **Key Components:** `StateGraph`, `END`, `Nodes`, `Conditional Edges`.
*   **Primary Use Case:** Adaptive RAG, Self-RAG, and complex stateful logic.
*   **For details, see [LangGraph Framework](#3.4).**

Sources: [README.md:73-73](), [README.md:81-81]()

---

## LlamaIndex Framework
**Focus: Data-Centric Agents**

While primarily a data framework, LlamaIndex is used in this repository for enterprise-grade document Q&A and data pipelines. It bridges the gap between raw data (PDFs, SQL, APIs) and agentic reasoning through sophisticated indexing and retrieval strategies.

*   **Key Components:** `VectorStoreIndex`, `QueryEngine`, `DataConnectors`.
*   **Primary Use Case:** Document-heavy enterprise RAG.

Sources: [README.md:77-77](), [README.md:83-83]()

## Framework Selection Workflow

The following diagram maps the developer's goal to the specific framework and the corresponding code entry point pattern.

```mermaid
graph LR
    subgraph "Developer Goal"
        G1["Build a Team of Workers"]
        G2["Write & Run Code"]
        G3["Complex State Logic"]
        G4["Simple Tool Use"]
    end

    subgraph "Target Framework"
        F1["CrewAI"]
        F2["AutoGen"]
        F3["LangGraph"]
        F4["Agno"]
    end

    subgraph "Code Entry Point"
        E1["agent.py (Crew/Task)"]
        E2["agent.py (GroupChat)"]
        E3["agent.py (StateGraph)"]
        E4["agent.py (Assistant)"]
    end

    G1 --> F1 --> E1
    G2 --> F2 --> E2
    G3 --> F3 --> E3
    G4 --> F4 --> E4
```

Sources: [README.md:79-84](), [CONTRIBUTION.md:45-57]()

---

# Page: CrewAI Framework

# CrewAI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [README.md](README.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the CrewAI framework, a specialized multi-agent orchestration system designed for role-based collaboration and business automation. CrewAI focuses on enabling multiple AI agents to work together as a "crew," each with defined roles, capabilities, and goals to accomplish complex multi-stage tasks. This page details the core architecture, workflow patterns, and the integration of Model Context Protocol (MCP) as covered in the repository's educational materials.

## Core Concepts and Architecture

CrewAI is built around the concept of AI agents collaborating in role-based teams. The framework is categorized as best for "Role-based teams, business automation, and rapid prototyping" with a moderate complexity level [README.md:74]().

### Framework Components

The framework's implementation logic is structured around several primary entities:

1.  **Agents**: Role-based entities defined by a `Role`, `Goal`, and `Backstory`. They are assigned specific `Tools` to interact with their environment [crewai_mcp_course/README.md:14,20]().
2.  **Tasks**: Discrete units of work with specific descriptions and expected outputs.
3.  **Crews**: The orchestration layer that brings agents and tasks together to execute a workflow [crewai_mcp_course/README.md:14,20]().
4.  **Flows**: Advanced stateful orchestration patterns used for complex business logic, such as the `email_auto_responder_flow` or `write_a_book_with_flows` [README.md:118,124]().

### Natural Language to Code Mapping

The following diagram bridges the conceptual "Crew" architecture with the code entities found in the repository's examples and course material.

```mermaid
graph TD
    subgraph "Code Entity Space (Python/CrewAI)"
        AgentClass["Agent (class)"]
        TaskClass["Task (class)"]
        CrewClass["Crew (class)"]
        ProcessEnum["Process (Enum)"]
        ToolClass["BaseTool / @tool"]
    end

    subgraph "Natural Language / System Space"
        Role["'Researcher' / 'Writer'"]
        Goal["'Analyze market trends'"]
        Workflow["'Sequential' / 'Hierarchical'"]
        Capability["'Search Web' / 'Query Database'"]
    end

    Role -.-> AgentClass
    Goal -.-> TaskClass
    Workflow -.-> ProcessEnum
    Capability -.-> ToolClass
    
    AgentClass --> CrewClass
    TaskClass --> CrewClass
    ProcessEnum --> CrewClass
```

Sources: [crewai_mcp_course/README.md:11-22](), [README.md:71-84]()

## Task Process Models

CrewAI supports different orchestration patterns, defined via the `process` parameter in the `Crew` class.

*   **Sequential**: Tasks are executed one after another. The output of one task can be passed as context to the next [crewai_mcp_course/README.md:18-22]().
*   **Hierarchical**: A manager agent (often an LLM) delegates tasks to worker agents, validates outputs, and coordinates the final result [crewai_mcp_course/README.md:38-44]().

### Data Flow: Hierarchical Multi-Agent System

This diagram represents the data flow in a hierarchical setup where a Researcher and Writer collaborate via an MCP server, as taught in the advanced lessons.

```mermaid
flowchart TD
    subgraph "Execution Layer (agent.py)"
        Manager["Manager Agent (LLM)"]
        Researcher["Researcher Agent"]
        Writer["Writer Agent"]
    end

    subgraph "Infrastructure Layer"
        MCP["FastMCP Server (mcp_server.py)"]
        LLM["OpenAI/Anthropic API"]
    end

    Manager -- "Delegates Task" --> Researcher
    Researcher -- "tool_use (query)" --> MCP
    MCP -- "returns data" --> Researcher
    Researcher -- "findings" --> Manager
    Manager -- "Delegates Writing" --> Writer
    Writer -- "draft" --> Manager
    Manager -- "Final Output" --> User["User/Output"]

    Researcher & Writer & Manager -- "inference" --> LLM
```

Sources: [crewai_mcp_course/README.md:45-53](), [crewai_mcp_course/README.md:77-80]()

## CrewAI with FastMCP Integration

The repository includes a dedicated course, `crewai_mcp_course/`, which focuses on extending CrewAI agents using the Model Context Protocol (MCP). This allows agents to access external data and tools through a standardized interface.

### Course Curriculum Structure
| Lesson | Focus | Key Components |
| :--- | :--- | :--- |
| **Lesson 1** | Setup & Basics | `agent.py`, `requirements.txt`, `.env` [crewai_mcp_course/README.md:11-16]() |
| **Lesson 2** | Custom Tools | `FastMCP` tool integration, error handling [crewai_mcp_course/README.md:24-29]() |
| **Lesson 3** | Advanced Patterns | Hierarchical processes, data sharing via `mcp_server.py` [crewai_mcp_course/README.md:38-44]() |

### Implementation Detail: MCP Tooling
Agents are granted capabilities by wrapping MCP server functions as CrewAI tools. In `lesson_03`, the `mcp_server.py` acts as a central data hub for the crew [crewai_mcp_course/README.md:77-80]().

Sources: [crewai_mcp_course/README.md:1-53]()

## Industry Use Cases

CrewAI is utilized for diverse business automation tasks. The repository lists several implementations categorized by industry:

| Industry | Use Case | Implementation Repository Reference |
| :--- | :--- | :--- |
| **Finance** | Stock Analysis Tool | `crewAI-examples/stock_analysis` [README.md:126]() |
| **HR** | Recruitment Workflow | `crewAI-examples/recruitment` [README.md:122]() |
| **Creative** | Write a Book with Flows | `crewAI-examples/write_a_book_with_flows` [README.md:124]() |
| **Marketing** | Instagram Post Generator | `crewAI-examples/instagram_post` [README.md:123]() |
| **Operations** | Meeting Assistant Flow | `crewAI-examples/meeting_assistant_flow` [README.md:119]() |

Sources: [README.md:118-132]()

## Technical Execution Flow

Running a CrewAI agent within this repository typically follows a standardized entrypoint pattern.

```mermaid
sequenceDiagram
    participant CLI as Terminal (agent.py)
    participant Env as .env File
    participant Agent as CrewAI Agent
    participant Task as CrewAI Task
    participant Crew as Crew Orchestrator

    CLI->>Env: Load API Keys (OPENAI_API_KEY)
    CLI->>Agent: Instantiate with Role & Tools
    CLI->>Task: Define Description & Expected Output
    CLI->>Crew: Initialize with [Agents], [Tasks], Process
    CLI->>Crew: kickoff()
    Crew->>Agent: Execute Task(n)
    Agent-->>Crew: Return Result
    Crew->>CLI: Final String Output
```

Sources: [README.md:38-48](), [crewai_mcp_course/README.md:57-81]()

## Comparison to Other Frameworks

In the repository's framework comparison, CrewAI is positioned as:
*   **Best For**: Role-based teams and business automation [README.md:74]().
*   **Multi-Agent Support**: Native and core to the framework [README.md:74]().
*   **Local LLM Support**: Supported [README.md:74]().
*   **Recommended For**: Developers just starting out (alongside Agno) [README.md:80]().

Sources: [README.md:67-84]()

---

# Page: AutoGen Framework

# AutoGen Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Overview and Purpose

AutoGen is a high-level framework designed for building multi-agent systems that can converse with each other to solve tasks. In the context of the `500-AI-Agents-Projects` repository, AutoGen is categorized as a framework best suited for **code generation, research, and self-healing workflows** [README.md:75-82](). It enables the creation of complex workflows by allowing multiple agents—each with specialized roles—to collaborate through automated conversations.

The framework is particularly powerful for technical applications where agents must generate, execute, and debug code iteratively [README.md:98-105]().

Sources: [README.md:71-84](), [README.md:96-105]()

## Architecture and Components

AutoGen's architecture centers on `ConversableAgent` objects that exchange messages to move a task toward completion.

### Core Class Hierarchy and Data Flow

The following diagram bridges the Natural Language interaction space with the specific Code Entities used to manage those interactions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Write a script to scrape news'"]
        AgentResponse["'Here is the code...'"]
        Feedback["'Error: Module not found'"]
    end

    subgraph "Code Entity Space (AutoGen Framework)"
        CA["ConversableAgent (Base Class)"]
        AA["AssistantAgent (LLM-Powered)"]
        UPA["UserProxyAgent (Code Executor)"]
        GCM["GroupChatManager (Orchestrator)"]
        GC["GroupChat (State Container)"]
        
        AA -- "Inherits" --> CA
        UPA -- "Inherits" --> CA
        GCM -- "Inherits" --> CA
        
        GCM --> GC
        GC -->|"List[Agents]"| AA
        GC -->|"List[Agents]"| UPA
    end

    UserPrompt --> UPA
    AA --> AgentResponse
    UPA -->|"execute_code()"| Feedback
    Feedback --> AA
```
*Bridging Natural Language prompts to AutoGen Class Entities*

Sources: [README.md:97-103](), [README.md:110-117](), [README.md:183-188]()

### Specialized Agent Types

| Class Name | Responsibility | Code Reference |
|:---|:---|:---|
| `AssistantAgent` | Uses LLMs to generate text or code; acts as the "thinker". | [README.md:110-111]() |
| `UserProxyAgent` | Acts as a proxy for the human; executes code and triggers tool calls. | [README.md:112-113]() |
| `GroupChatManager` | A specialized agent that decides which agent should speak next in a group. | [README.md:114-115]() |
| `SocietyOfMindAgent` | Wraps a group chat as a single agent to simplify complex hierarchies. | [README.md:185-186]() |
| `RetrieveChat` | Implements RAG (Retrieval-Augmented Generation) within the conversation. | [README.md:118-120]() |

Sources: [README.md:110-120](), [README.md:183-188]()

## Multi-Agent Collaboration Patterns

AutoGen supports diverse orchestration patterns, allowing developers to move beyond simple linear chains.

### 1. GroupChat and NestedChat
`GroupChat` allows more than two agents to participate in a single conversation thread, managed by a `GroupChatManager` [README.md:114-117](). `NestedChat` allows an agent to start a hidden "sub-conversation" to process information before replying to the main thread [README.md:127-130]().

### 2. RetrieveChat (RAG Integration)
`RetrieveChat` enables agents to retrieve relevant document snippets before generating a response, effectively integrating vector databases into the conversation flow [README.md:118-120]().

### 3. Society of Mind
The `SocietyOfMindAgent` pattern allows a complex multi-agent group to be treated as a single `ConversableAgent`. This enables recursive architectures where an "agent" is actually a whole team of sub-agents [README.md:183-188]().

```mermaid
flowchart LR
    subgraph "SocietyOfMindAgent (External View)"
        A["Interface Agent"]
    end

    subgraph "Internal GroupChat (Hidden)"
        B["Manager"] --> C["Researcher"]
        B --> D["Writer"]
        C --> E["Reviewer"]
        E --> B
    end

    A <--> B
```
*Society of Mind Pattern: Encapsulating GroupChat complexity*

Sources: [README.md:114-130](), [README.md:183-188]()

## Tool Integration and Code Execution

A defining feature of AutoGen is the interaction between the `AssistantAgent` (which writes code) and the `UserProxyAgent` (which executes it).

### Code Execution Workflow

1.  **Generation**: `AssistantAgent` generates a markdown code block (e.g., Python).
2.  **Extraction**: `UserProxyAgent` extracts the code from the message.
3.  **Execution**: The code is run in a local environment or a Docker container.
4.  **Feedback**: The `stdout` or `stderr` is sent back to the `AssistantAgent` as a new message.
5.  **Self-Healing**: If an error occurred, the `AssistantAgent` generates a fix [README.md:75-82]().

### Tool/Function Calling Entity Mapping

The diagram below maps the conceptual tool usage to the code structures used for registration.

```mermaid
sequenceDiagram
    participant LLM as "AssistantAgent (LLM)"
    participant UPA as "UserProxyAgent (Executor)"
    participant Tool as "Python Function (e.g. calculate_tax)"

    Note over UPA, Tool: Registered via register_for_execution()
    Note over LLM, Tool: Registered via register_for_llm()

    LLM->>UPA: "call calculate_tax(amount=100)"
    UPA->>Tool: Invoke Function
    Tool-->>UPA: Return 15.0
    UPA->>LLM: "Result: 15.0"
```
*Mapping Function Calling to Agent Entities*

Sources: [README.md:98-105](), [README.md:144-160]()

## Use Case Categories in 500-AI-Agents-Projects

The repository highlights several specialized implementations using AutoGen:

*   **Supply Chain Optimization**: Using the `OptiGuide` framework for large-scale decision support [README.md:132-133]().
*   **Web Research**: Agents that utilize search tools and scrapers to compile reports [README.md:152-153]().
*   **Data Analysis**: Agents capable of generating SQL and creating visualizations [README.md:156-157]().
*   **Software Development**: Multi-agent teams consisting of a `Coder`, `Product Manager`, and `Reviewer` [README.md:159-160]().

Sources: [README.md:132-160]()

## Advanced Features

### Long Context Management
AutoGen provides utilities for handling long conversations, including message compression and summarization strategies to stay within LLM token limits [README.md:208-209]().

### Agent Teaching
Agents can be "taught" new skills by providing them with examples of successful tool usage or code execution, which they can store and retrieve for future tasks [README.md:174-177]().

Sources: [README.md:174-209]()

---

# Page: Agno Framework

# Agno Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the Agno Framework, a lightweight Python platform designed for building specialized, tool-integrated AI agents. Agno focuses on fast iteration and single-agent specialization while providing robust support for the Model Context Protocol (MCP) and structured reasoning patterns. For information about alternative agent frameworks, see [3.1 CrewAI Framework](), [3.2 AutoGen Framework](), and [3.4 LangGraph Framework]().

## Overview

Agno is positioned as a lightweight framework ideal for developers starting out with AI agents [README.md:76-80](). It excels at single-agent implementations that require deep tool integration and fast iteration cycles [README.md:76](). The framework supports various LLM providers including OpenAI (GPT-4o), Anthropic (Claude 3.5), and Meta (Llama) [README.md:73-77, 244-245]().

### Framework Positioning
| Feature | Specification |
|---------|---------------|
| **Complexity** | Low (⭐) |
| **Best For** | Lightweight single agents, tool integration, fast iteration |
| **Multi-Agent** | Supported |
| **Streaming** | Supported |
| **Local LLM** | Supported |

Sources: [README.md:71-80]()

## Core Components and the Assistant Class

The Agno framework is architected around the concept of specialized agents that leverage a modular suite of tools and knowledge bases. While the framework supports multi-agent patterns, its primary strength lies in the configuration of individual `Assistant` entities (often referred to as Agents in the documentation) optimized for specific domains.

### System Architecture
The following diagram maps the logical flow of an Agno agent implementation to the functional entities described in the codebase examples.

```mermaid
graph TD
    subgraph "Agno Agent (Assistant Class)"
        A["AgentCore"] --> B["LLM Config"]
        A --> C["Toolbox"]
        A --> D["Knowledge Base"]
        A --> E["Storage / Memory"]
    end
    
    subgraph "Data Space"
        D --> D1["VectorDB (e.g. PgVector)"]
        D --> D2["Document Readers"]
    end

    subgraph "Action Space (Tools)"
        C --> C1["YahooFinanceTools"]
        C --> C2["ExaTools"]
        C --> C3["DuckDuckGo"]
        C --> C4["Newspaper4k"]
    end
    
    B --> B1["gpt-4o"]
    B --> B2["claude-3-5-sonnet"]
    
    U["User Input"] --> A
    A --> R["Response Generation"]
```
Sources: [README.md:76, 244-261]()

### Key Classes and Capabilities
1.  **Assistant / Agent**: The primary orchestration class used to define the LLM, instructions, and available tools [README.md:244-261]().
2.  **Tools**: Modular extensions that allow agents to interact with the web (e.g., `DuckDuckGo`), financial data (`YahooFinanceTools`), or academic databases (`ExaTools`) [README.md:244-253]().
3.  **MCP (Model Context Protocol)**: Agno provides native support for MCP, allowing agents to connect to standardized tool servers and context providers [README.md:244-245]().
4.  **Knowledge Base**: Integration with vector databases for RAG (Retrieval-Augmented Generation) workflows [README.md:257-258]().

## Specialized Domain Agents

Agno provides pre-configured patterns for several industries, utilizing specific toolsets to achieve domain-specific reasoning.

### Finance and Research Patterns
Agno implementations often utilize the "Thinking" pattern, where the agent is instructed to perform multi-step reasoning before outputting a final answer.

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agno Finance Agent
    participant T as YahooFinanceTools
    participant L as LLM (GPT-4o)

    U->>A: "Analyze NVDA stock"
    A->>L: Generate plan for analysis
    L-->>A: Need stock price and analyst recommendations
    A->>T: get_stock_price("NVDA")
    T-->>A: $135.50
    A->>T: get_analyst_recommendations("NVDA")
    T-->>A: "Strong Buy"
    A->>L: Synthesize data into report
    L-->>A: Final Financial Analysis
    A->>U: Comprehensive Report
```
Sources: [README.md:246, 253]()

### Implementation Examples by Industry
*   **Finance**: Uses `YahooFinanceTools` for real-time market data and analyst insights [README.md:246, 253]().
*   **Research**: Employs `ExaTools` for academic searches and `Newspaper4k` for web article parsing [README.md:249]().
*   **Media**: Utilizes `YouTubeTools` to transcribe and summarize video content [README.md:244]().
*   **Legal**: Implements PDF knowledge bases with vector search for document review [README.md:257]().

## Implementation Flow

Creating an Agno agent typically follows this technical workflow:

1.  **Environment Setup**: Defining API keys for LLM providers (OpenAI, Anthropic) and tools (Exa, Tavily).
2.  **Tool Initialization**: Instantiating classes like `DuckDuckGo()`, `YahooFinanceTools()`, or custom Python functions.
3.  **Agent Configuration**:
    *   Defining the `model` (e.g., `OpenAIChat(id="gpt-4o")`).
    *   Providing `instructions` as a list of strings to guide agent behavior.
    *   Registering `tools` to the agent instance.
    *   Enabling `markdown=True` for formatted outputs.
4.  **Execution**: Calling `agent.print_response()` or `agent.run()` to process user queries.

Sources: [README.md:244-261, 38-48]()

## Framework Comparison

| Feature | Agno | LangGraph | CrewAI |
| :--- | :--- | :--- | :--- |
| **Logic Flow** | Linear / Tool-calling | Graph-based (Stateful) | Role-based (Sequential/Hierarchical) |
| **Learning Curve** | Lowest | Highest | Moderate |
| **Best Use Case** | Quick utility agents | Complex RAG pipelines | Business process automation |

Sources: [README.md:71-84]()

---

# Page: LangGraph Framework

# LangGraph Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



LangGraph is a library designed for building stateful, multi-agent applications with LLMs by representing workflows as cyclic graphs. Unlike linear chains, LangGraph allows for iterative loops, conditional branching, and persistent state management, making it the preferred choice for complex RAG pipelines and autonomous agent architectures [README.md:71-73]().

## Core Concepts: StateGraph and Nodes

The fundamental building block of LangGraph is the `StateGraph`. It defines the structure of the agentic workflow by coordinating nodes (functions or agents) and edges (control flow).

### Data Flow and State Management
In LangGraph, the "State" is a shared data structure (often a TypedDict or Pydantic model) that is passed between nodes. Each node receives the current state, performs an operation, and returns an update to the state.

*   **Nodes**: Represent discrete units of work, such as calling an LLM, querying a database, or processing a tool output.
*   **Edges**: Define the transition between nodes.
    *   **Normal Edges**: Direct transitions from one node to the next.
    *   **Conditional Edges**: Use a router function to determine the next node based on the current state (e.g., deciding whether to continue looping or finish).
*   **State Persistence**: LangGraph supports "checkpointers" that allow the graph to save its state at every step, enabling human-in-the-loop interactions and error recovery.

### Structural Logic Diagram
This diagram bridges the conceptual "Stateful Workflow" to the code entities used to implement them.

**Workflow to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task"]
        Decision["Decision Point"]
        Memory["Workflow Memory"]
    end

    subgraph "Code Entity Space"
        StateGraph["StateGraph Class"]
        NodeFunc["Node Function (async def)"]
        CondEdge["add_conditional_edges()"]
        StateSchema["State Schema (TypedDict)"]
    end

    Task -->|Defined in| StateGraph
    Decision -->|Implemented via| CondEdge
    Memory -->|Stored in| StateSchema
    NodeFunc -->|Updates| StateSchema
    StateGraph -->|Contains| NodeFunc
```
**Sources:** [README.md:71-73](), [README.md:79-81]()

---

## Multi-Agent Patterns

LangGraph excels at orchestrating multiple specialized agents through specific design patterns.

### 1. Supervisor Pattern
In this pattern, a "Supervisor" node acts as a central router. It receives the user input, decides which specialized worker agent should act next, and reviews their output. This is highly effective for tasks requiring diverse skill sets (e.g., a "Research Supervisor" delegating to a "Web Search Agent" and a "Coder Agent").

### 2. Plan-and-Execute Pattern
This pattern separates the reasoning from the action:
1.  **Planner**: Creates a list of steps to accomplish the goal.
2.  **Executor**: Takes the plan and executes the first step using tools.
3.  **Re-planner**: Evaluates the result and updates the plan dynamically.

### Agent Orchestration Diagram
The following diagram illustrates how LangGraph manages the flow between a Supervisor and specialized Workers.

**Supervisor Orchestration Flow**
```mermaid
graph TD
    User["User Input"] --> Supervisor["Supervisor Node"]
    
    subgraph "Worker Nodes"
        SearchAgent["Search_Agent.py"]
        MathAgent["Math_Agent.py"]
        WriterAgent["Writer_Agent.py"]
    end
    
    Supervisor -->|delegates to| SearchAgent
    Supervisor -->|delegates to| MathAgent
    Supervisor -->|delegates to| WriterAgent
    
    SearchAgent -->|returns result| Supervisor
    MathAgent -->|returns result| Supervisor
    WriterAgent -->|returns result| Supervisor
    
    Supervisor -->|final_answer| End(["END"])
```
**Sources:** [README.md:73](), [README.md:98]()

---

## Advanced RAG Variants

LangGraph is frequently used to implement sophisticated Retrieval-Augmented Generation (RAG) patterns that overcome the limitations of standard "retrieve-then-read" pipelines.

| Pattern | Description | Key Mechanism |
| :--- | :--- | :--- |
| **Adaptive RAG** | Routes queries to different retrieval strategies based on complexity. | A router node analyzes the query to choose between local vector stores or web search. |
| **Corrective RAG (CRAG)** | Self-corrects retrieval if the initial documents are irrelevant. | A "Grade Documents" node evaluates relevance; if low, it triggers a web search. |
| **Self-RAG** | The agent critiques its own generations for hallucinations and relevance. | Nodes for "Grade Hallucination" and "Grade Answer" loop back to retrieval if quality is poor. |

### Implementation in Code
These patterns are implemented by defining specific nodes for grading and routing:
*   **Grade Documents Node**: Evaluates the `state["documents"]` against the `state["question"]`.
*   **Web Search Node**: Acts as a fallback when `state["run_web_search"]` is True.
*   **Generate Node**: Produces the final response only when the state satisfies relevance checks.

**Sources:** [README.md:73](), [README.md:98]()

---

## Comparison with Other Frameworks

LangGraph is positioned as a high-control framework compared to others in the repository.

| Feature | LangGraph | CrewAI | AutoGen |
| :--- | :--- | :--- | :--- |
| **Control Flow** | Explicit (Graph-based) | Semi-structured (Flows) | Implicit (Conversational) |
| **State Management** | Fine-grained persistence | Task-based context | Message history |
| **Complexity** | High [README.md:73]() | Moderate [README.md:74]() | High [README.md:75]() |
| **Best For** | Custom RAG & Stateful Apps | Business Process Automation | Code & Research |

**Sources:** [README.md:67-83]()

---

# Page: Runnable Agent Implementations

# Runnable Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [agents/16-documentation-writer/agent.py](agents/16-documentation-writer/agent.py)
- [agents/21-pii-sanitization-agent/agent.py](agents/21-pii-sanitization-agent/agent.py)
- [agents/21-pii-sanitization-agent/metadata.yaml](agents/21-pii-sanitization-agent/metadata.yaml)
- [agents/21-pii-sanitization-agent/requirements.txt](agents/21-pii-sanitization-agent/requirements.txt)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



The `agents/` directory contains 21 production-ready, locally runnable AI agents that serve as reference implementations for various frameworks and industries. Each agent follows a strict standardized architecture to ensure reproducibility, security, and ease of integration. These implementations bridge the gap between abstract industry use cases and concrete, executable code.

### Standardized Agent Architecture

Every agent in the repository is contained within its own directory (e.g., `agents/NN-agent-name/`) and is required to include exactly five core files [CONTRIBUTION.md:25-29](). This structure allows the **React Atlas** web application to programmatically discover and display agent details while ensuring developers have a consistent experience across different projects.

| File | Purpose |
| :--- | :--- |
| `agent.py` | The main entrypoint for the agent's logic [CONTRIBUTION.md:32](). |
| `README.md` | Quick start guide, sample outputs, and documentation [CONTRIBUTION.md:31](). |
| `requirements.txt` | Pinned dependencies for the Python environment [CONTRIBUTION.md:34](). |
| `metadata.yaml` | Structured data for the web UI and automation [CONTRIBUTION.md:36](). |
| `.env.example` | Template for required API keys and environment variables [CONTRIBUTION.md:35](). |

For details on the schema and asset management, see [Agent Directory Structure and Metadata Schema](#4.1).

### Agent Discovery and Metadata

The discovery mechanism relies on the `metadata.yaml` file, which categorizes agents by framework (e.g., `langgraph`, `crewai`, `autogen`), difficulty level, and target LLM [CONTRIBUTION.md:44-57](). This metadata is consumed by the frontend to provide filtering and search capabilities.

**Agent Entity Mapping**
The following diagram illustrates how the logical "Agent" concept maps to specific code entities within a project folder.

Standardized Agent Components
```mermaid
graph LR
    subgraph "Logic & Execution"
        A["agent.py"] -- "contains" --> B["main()"]
        A -- "uses" --> C["LLM / Framework"]
    end

    subgraph "Configuration & Metadata"
        D["metadata.yaml"] -- "defines" --> E["framework / tags"]
        F[".env.example"] -- "specifies" --> G["API Keys"]
    end

    subgraph "Environment"
        H["requirements.txt"] -- "pins" --> I["Dependencies"]
    end

    B -- "references" --> G
    C -- "installs via" --> I
```
Sources: [CONTRIBUTION.md:25-57](), [agents/21-pii-sanitization-agent/metadata.yaml:1-11]()

### Featured Implementation: PII Sanitization

A key example of the "fail-closed" security pattern is the `21-pii-sanitization-agent`. Unlike agents that purely generate content, this agent acts as a security middleware, using the **TrustBoost API** to scrub sensitive information (emails, phones, API keys) from text before it reaches external LLMs [agents/21-pii-sanitization-agent/agent.py:1-10]().

It demonstrates advanced features such as:
* **Fail-Closed Security**: If the sanitization service is unreachable, the agent redacts all content rather than risking a leak [agents/21-pii-sanitization-agent/agent.py:53-60]().
* **Multi-tier Usage**: Supports both a free "TRIAL" mode and paid tiers via Solana transaction hashes [agents/21-pii-sanitization-agent/agent.py:37-44]().

For a deep-dive into this implementation, see [Featured Agent: PII Sanitization Agent](#4.2).

### Execution Flow

Agents are designed to be run via the CLI. A typical execution involves setting up a virtual environment, installing dependencies, and running the `entrypoint` defined in the metadata.

**Generic Agent Execution Pattern**
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant E as .env
    participant A as agent.py
    participant S as External API / LLM

    U->>E: Configure API Keys
    U->>A: python agent.py --text "input"
    A->>A: load_dotenv()
    A->>A: parse_args()
    A->>S: Request (e.g. LLM Inference / Sanitization)
    S-->>A: Response Data
    A->>U: Print JSON/Markdown Result
```
Sources: [agents/21-pii-sanitization-agent/agent.py:90-114](), [agents/16-documentation-writer/agent.py:155-195]()

### Development and Contribution

To maintain high quality, the repository enforces several standards for new runnable agents:
* **DCO Sign-off**: Every commit must be signed to certify authorship [CONTRIBUTION.md:117-144](), verified by the `DCO` GitHub Action [.github/workflows/dco.yml:1-16]().
* **Performance**: The `agent.py` entrypoint must run end-to-end in under 10 minutes [CONTRIBUTION.md:32]().
* **Data Hygiene**: Large models or datasets must be hosted externally (e.g., Hugging Face) and fetched via scripts rather than committed to the repo [CONTRIBUTION.md:77-82]().

For more information on the course-based implementations, see [CrewAI Framework](#3.1) and the `crewai_mcp_course/` materials [crewai_mcp_course/README.md:1-15]().

---
**Child Pages:**
* [Agent Directory Structure and Metadata Schema](#4.1)
* [Featured Agent: PII Sanitization Agent](#4.2)

---

# Page: Agent Directory Structure and Metadata Schema

# Agent Directory Structure and Metadata Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [agents/21-pii-sanitization-agent/.env.example](agents/21-pii-sanitization-agent/.env.example)
- [agents/21-pii-sanitization-agent/metadata.yaml](agents/21-pii-sanitization-agent/metadata.yaml)
- [agents/21-pii-sanitization-agent/requirements.txt](agents/21-pii-sanitization-agent/requirements.txt)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



This page details the standardized organizational structure and metadata requirements for all runnable AI agents within the `500-AI-Agents-Projects` repository. Adherence to this schema ensures that agents are discoverable by the React Atlas web application and maintain high reproducibility for technical users.

## The Standardized Five-File Layout

Each agent project is contained within a dedicated subdirectory under `agents/NN-agent-name/`, where `NN` represents the next available incremental index [CONTRIBUTION.md:27-28](). To maintain a clean and automatable catalog, every agent folder must contain exactly five specific files [CONTRIBUTION.md:29]().

### File Definitions

| File Name | Purpose | Technical Requirement |
| :--- | :--- | :--- |
| `agent.py` | The runnable entrypoint. | Must run end-to-end in under 10 minutes [CONTRIBUTION.md:32](). |
| `README.md` | Documentation and quickstart. | Must include exact commands and sample output [CONTRIBUTION.md:31](). |
| `requirements.txt` | Dependency management. | Must pin specific versions for reproducibility [CONTRIBUTION.md:34](). |
| `metadata.yaml` | Machine-readable manifest. | Must follow the defined schema for web cataloging [CONTRIBUTION.md:36](). |
| `.env.example` | Environment configuration. | Contains placeholders for all required API keys/vars [CONTRIBUTION.md:35](). |

### Logical Component Mapping
The following diagram bridges the high-level project structure to the specific code entities required for a valid contribution.

**Diagram: Directory to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Directory: agents/NN-agent-name/"
        A["metadata.yaml"] -- "Defines" --> B["entrypoint: agent.py"]
        A -- "References" --> C["requirements: requirements.txt"]
        D[".env.example"] -- "Template for" --> E[".env (Local Only)"]
        F["README.md"] -- "Contains" --> G["Sample Output"]
    end

    subgraph "Execution Context"
        B -- "Imports" --> C
        B -- "Loads" --> E
    end
```
Sources: [CONTRIBUTION.md:27-36](), [agents/21-pii-sanitization-agent/metadata.yaml:10-11]()

## Metadata Schema (metadata.yaml)

The `metadata.yaml` file is the primary source of truth for the React Atlas frontend. It allows the system to categorize agents by framework, industry, and difficulty level.

### Schema Fields

*   **title**: A concise name for the agent (e.g., `pii-sanitization-agent`) [agents/21-pii-sanitization-agent/metadata.yaml:1]().
*   **framework**: The orchestration library used. Supported values: `langgraph`, `crewai`, `autogen`, `agno`, `llamaindex`, or `other` [CONTRIBUTION.md:50]().
*   **difficulty**: The complexity level for an onboarding developer (`beginner`, `intermediate`, `advanced`) [CONTRIBUTION.md:53]().
*   **llm**: The specific model the agent is optimized for (e.g., `gpt-4o-mini` or `none` for utility agents) [CONTRIBUTION.md:54](), [agents/21-pii-sanitization-agent/metadata.yaml:9]().
*   **entrypoint**: The primary script file, typically `agent.py` [CONTRIBUTION.md:55]().
*   **tags**: A list of strings used for search indexing (e.g., `[privacy, pii, compliance]`) [agents/21-pii-sanitization-agent/metadata.yaml:6]().

### Example Manifest
```yaml
title: pii-sanitization-agent
description: Sanitizes PII from text before it reaches LLMs
author: teodorofodocrispin-cmyk
language: python
framework: other
tags: [privacy, pii, sanitization]
industry: general
difficulty: beginner
llm: none
entrypoint: agent.py
requirements: requirements.txt
```
Sources: [CONTRIBUTION.md:45-57](), [agents/21-pii-sanitization-agent/metadata.yaml:1-11]()

## Data and Asset Hygiene

To prevent repository bloat and ensure security, the project enforces strict rules regarding large assets and sensitive information.

### Pointer Architecture for Large Assets
Binary files, large datasets, and model weights must not be committed to the repository [CONTRIBUTION.md:41](). Instead, developers must implement a "Pointer Architecture":
1.  **External Hosting**: Store artifacts on Hugging Face, S3, or Zenodo [CONTRIBUTION.md:79]().
2.  **Download Scripts**: Provide a `download.py` or `download.sh` script to fetch these artifacts into the local environment [CONTRIBUTION.md:79]().
3.  **Path Documentation**: The `README.md` must specify the expected local directory structure after the download is complete [CONTRIBUTION.md:80]().

### Environment Configuration Flow
Sensitive data is handled through a strict template-to-local flow to prevent accidental leakage of API keys.

**Diagram: Environment Variable Data Flow**
```mermaid
graph TD
    subgraph "Repository (Public)"
        A[".env.example"] -- "Placeholder: TRUSTBOOST_WALLET=your-id" --> B["Version Control"]
    end

    subgraph "Local Environment (Private)"
        C["User Action: cp .env.example .env"]
        D[".env"] -- "Real Key: TRUSTBOOST_WALLET=0x123..." --> E["agent.py"]
    end

    E -- "Calls" --> F["python-dotenv"]
    F -- "Populates" --> G["os.environ"]
```
Sources: [CONTRIBUTION.md:35](), [agents/21-pii-sanitization-agent/.env.example:1-11](), [agents/21-pii-sanitization-agent/requirements.txt:2]()

## Contribution Validation

The repository uses GitHub Actions to enforce the structural integrity of new agents.

*   **DCO Check**: Every commit must be signed off using `git commit -s` to certify the [Developer Certificate of Origin](https://developercertificate.org/) [.github/workflows/dco.yml:15-38]().
*   **Smoke Tests**: Contributions are encouraged to include a lightweight smoke test that the CI can execute to verify the `entrypoint` script functions as expected [CONTRIBUTION.md:90]().
*   **Reproducibility**: The `README.md` must contain a "How to run" section with exact `pip install` and `python` execution commands [CONTRIBUTION.md:156-158]().

Sources: [CONTRIBUTION.md:107-139](), [.github/workflows/dco.yml:1-68]()

---

# Page: Featured Agent: PII Sanitization Agent

# Featured Agent: PII Sanitization Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/21-pii-sanitization-agent/.env.example](agents/21-pii-sanitization-agent/.env.example)
- [agents/21-pii-sanitization-agent/README.md](agents/21-pii-sanitization-agent/README.md)
- [agents/21-pii-sanitization-agent/agent.py](agents/21-pii-sanitization-agent/agent.py)
- [agents/21-pii-sanitization-agent/metadata.yaml](agents/21-pii-sanitization-agent/metadata.yaml)

</details>



The `21-pii-sanitization-agent` serves as a critical security guardrail within the repository's ecosystem. It is designed to intercept and redact Personally Identifiable Information (PII) from text streams before they are transmitted to Large Language Models (LLMs) or third-party APIs [agents/21-pii-sanitization-agent/README.md:1-4](). 

As a "thin client" implementation, it demonstrates the **fail-closed** security posture: if the sanitization service is unavailable or an error occurs, the agent defaults to redacting all content rather than risking a data leak [agents/21-pii-sanitization-agent/agent.py:8-10]().

## System Architecture and Data Flow

The agent operates as a bridge between raw user input and external processing entities. It utilizes the **TrustBoost API** to perform semantic detection of sensitive entities, including emails, phone numbers, national IDs (e.g., RFC, CPF, CUIT), bank accounts, and API keys [agents/21-pii-sanitization-agent/README.md:6-10]().

### Request Orchestration Diagram
This diagram maps the natural language intent of "Sanitizing Text" to the specific Python entities and API interactions.

```mermaid
graph TD
    User["User/CLI Input"] -- "--text / --file" --> Main["main() in agent.py"]
    Main -- "text, context, tx_hash" --> SanitizeFunc["sanitize() function"]
    
    subgraph "Local Agent Environment"
        SanitizeFunc -- "POST payload" --> RequestsLib["requests.post()"]
        Env["os.environ"] -- "TRUSTBOOST_API_BASE" --> SanitizeFunc
    end

    subgraph "External TrustBoost Service"
        RequestsLib -- "https://api.trustboost.dev/sanitize" --> TrustBoostAPI["TrustBoost API Endpoint"]
        TrustBoostAPI -- "Detect & Redact" --> MLModels["Multilingual ML Models"]
    end

    TrustBoostAPI -- "JSON Response" --> SanitizeFunc
    SanitizeFunc -- "dict" --> Main
    Main -- "JSON Output" --> StdOut["Terminal Output"]
```
**Sources:** [agents/21-pii-sanitization-agent/agent.py:33-63](), [agents/21-pii-sanitization-agent/agent.py:90-114]()

## Key Implementation Details

### Fail-Closed Security Posture
The agent is explicitly coded to prevent data leakage during transport failures or API errors. In the `sanitize()` function, any exception raised by the `requests` library or any non-200 HTTP status code triggers a fallback that returns `[REDACTED]` content [agents/21-pii-sanitization-agent/agent.py:51-80]().

| Condition | Response `sanitized_content` | Risk Category |
| :--- | :--- | :--- |
| **RequestException** | `[REDACTED — sanitization service unreachable]` | CRITICAL |
| **HTTP 402** | `[REDACTED — payment required to sanitize]` | CRITICAL |
| **Unexpected Status** | `[REDACTED — unexpected response]` | CRITICAL |

**Sources:** [agents/21-pii-sanitization-agent/agent.py:53-80]()

### Solana-Based Usage Tiers
The agent integrates with a blockchain-based payment verification system. Usage is governed by the `tx_hash` parameter [agents/21-pii-sanitization-agent/agent.py:37-44]():

1.  **Free Tier:** By default, `TRUSTBOOST_TX_HASH` is set to `TRIAL`, allowing for 50 free sanitizations [agents/21-pii-sanitization-agent/.env.example:7-8](), [agents/21-pii-sanitization-agent/README.md:31-32]().
2.  **Paid Tier:** For higher volumes, users provide a Solana transaction hash representing payment via the x402 protocol [agents/21-pii-sanitization-agent/README.md:32-36]().

### Configuration and Environment
The agent is configured via environment variables, ensuring that sensitive identifiers like wallet addresses are not hardcoded [agents/21-pii-sanitization-agent/.env.example:1-11]().

```mermaid
graph LR
    subgraph "Environment Configuration"
        A[".env file"] --> B["load_dotenv()"]
        B --> C["os.environ.get()"]
    end

    subgraph "agent.py Constants"
        C -- "TRUSTBOOST_API_BASE" --> D["API_BASE"]
        C -- "TRUSTBOOST_WALLET" --> E["wallet_address"]
        C -- "TRUSTBOOST_TX_HASH" --> F["tx_hash"]
    end

    D --> G["ENDPOINT"]
    E --> H["payload dict"]
    F --> H
    G --> I["requests.post()"]
    H --> I
```
**Sources:** [agents/21-pii-sanitization-agent/agent.py:25-52](), [agents/21-pii-sanitization-agent/.env.example:1-11]()

## Compliance and Capabilities

The agent is designed to meet requirements for various international data protection regulations, including **GDPR** (EU), **HIPAA** (US), and **LGPD** (Brazil) [agents/21-pii-sanitization-agent/README.md:76-79]().

### Supported Contexts and Entities
Users can specify a `context` to tune the detection sensitivity [agents/21-pii-sanitization-agent/agent.py:42]():
*   `general`
*   `financial`
*   `legal`
*   `medical`
*   `code`

### Multilingual Support
The underlying API supports semantic detection across multiple languages and regional identifiers [agents/21-pii-sanitization-agent/README.md:18-20]():
*   **Languages:** English (EN), Spanish (ES-LATAM), Portuguese (PT-BR), German (DE), Japanese (JA).
*   **LATAM Identifiers:** RFC (Mexico), CPF (Brazil), CUIT (Argentina), RUT (Chile).

**Sources:** [agents/21-pii-sanitization-agent/README.md:18-23](), [agents/21-pii-sanitization-agent/agent.py:37-50]()

---

# Page: React Atlas Web Application

# React Atlas Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/index.html](web/index.html)
- [web/package.json](web/package.json)
- [web/src/App.jsx](web/src/App.jsx)
- [web/src/content.js](web/src/content.js)
- [web/src/main.jsx](web/src/main.jsx)
- [web/src/styles.css](web/src/styles.css)
- [web/vite.config.js](web/vite.config.js)

</details>



The **React Atlas** is a premium Single Page Application (SPA) located in the `web/` directory that provides an interactive frontend for the 500+ AI agent projects. Built with **Vite** and **React**, it serves as a visual discovery layer for the repository's agents, use cases, frameworks, and the CrewAI MCP course.

The application functions as a data-driven "atlas," dynamically parsing the repository's markdown files and local agent directories to present a searchable, categorized interface for technical users.

### System Mapping: User Interface to Code Entities

The following diagram maps the conceptual "Natural Language" features of the Atlas to the specific React components and data structures that implement them.

**Atlas Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Browse Agents'"]
        B["'Search Use Cases'"]
        C["'Start Course'"]
        D["'Framework Map'"]
    end

    subgraph "Code Entity Space"
        A --> E["AgentCard Component"]
        B --> F["SearchPanel / matchesQuery"]
        C --> G["CoursePage / catalog.courseLessons"]
        D --> H["FrameworksPage / catalog.frameworks"]
        
        E -.-> I["import.meta.glob('../../agents/*')"]
        F -.-> J["parseReadmeUseCases()"]
        G -.-> K["courseFiles glob"]
    end

    [web/src/App.jsx:204-219] --> F
    [web/src/content.js:7-14] --> I
    [web/src/content.js:131-234] --> J
```
**Sources:** [web/src/App.jsx:204-219](), [web/src/content.js:7-20](), [web/src/content.js:131-234]()

---

## Application Architecture and Routing

The Atlas utilizes a lightweight, hash-based routing system to maintain compatibility with GitHub Pages deployment without requiring complex server-side redirects. The core navigation is managed by the `useHashRoute` hook [web/src/App.jsx:33-43]().

### Core Components
- **Shell**: The primary layout wrapper providing the `topbar` navigation and `brand` identity [web/src/App.jsx:81-119]().
- **GraphHero**: An interactive SVG-based visualization on the home page that connects different sections of the repository [web/src/App.jsx:145-202]().
- **StatStrip**: A dynamic display showing real-time counts of runnable agents, use cases, and lessons [web/src/App.jsx:121-143]().
- **Catalog Data Layer**: The `content.js` file acts as the application's "database," using Vite's `import.meta.glob` to ingest raw markdown and YAML data directly from the repository root [web/src/content.js:7-20]().

For a deep dive into the component tree and data parsing logic, see [Application Architecture and Routing](#5.1).

**Sources:** [web/src/App.jsx:33-43](), [web/src/App.jsx:81-202](), [web/src/content.js:7-20]()

---

## Build and Deployment

The web application is built using the **Vite** build tool, which compiles the React source into a static distribution. The deployment is fully automated via GitHub Actions, targeting the `gh-pages` branch.

### Deployment Pipeline
The project uses a standard Vite pipeline where `npm run build` generates the `web/dist` folder [web/package.json:6-9](). The `vite.config.js` is configured with a specific `base` path to support repository-level hosting on GitHub Pages [web/vite.config.js:4-6]().

**CI/CD Flow**
```mermaid
graph LR
    subgraph "Local Development"
        DEV["'npm run dev'"]
    end

    subgraph "GitHub Actions (CI/CD)"
        PR["PR Build Check"]
        MAIN["Main Branch Deploy"]
    end

    subgraph "Hosting"
        GHP["GitHub Pages"]
    end

    DEV --> PR
    PR --> MAIN
    MAIN -->|"vite build"| GHP
    
    style GHP stroke-dasharray: 5 5
```

For details on the environment requirements (Node.js 22+) and the GitHub Actions workflow configuration, see [Build and Deployment](#5.2).

**Sources:** [web/package.json:6-9](), [web/vite.config.js:1-12]()

---

## Technical Stack Summary

| Category | Technology | Usage |
| :--- | :--- | :--- |
| **Framework** | React 18 | UI Component architecture [web/package.json:13]() |
| **Build Tool** | Vite 6 | Bundling and HMR [web/package.json:18]() |
| **Icons** | Lucide React | Visual language and UI indicators [web/package.json:12]() |
| **Styling** | CSS Variables | Dark-themed, grid-based layout [web/src/styles.css:1-19]() |
| **Data Ingestion** | Vite Glob Imports | Parsing local `.md` and `.yaml` files [web/src/content.js:7-20]() |

**Sources:** [web/package.json:1-20](), [web/src/styles.css:1-19](), [web/src/content.js:7-20]()

---

# Page: Application Architecture and Routing

# Application Architecture and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/src/App.jsx](web/src/App.jsx)
- [web/src/content.js](web/src/content.js)
- [web/src/main.jsx](web/src/main.jsx)

</details>



The React Atlas is a Single Page Application (SPA) designed to provide an interactive, searchable interface for the 500+ AI agent projects and use cases contained within the repository. It functions as a data-driven catalog that parses the repository's filesystem and documentation to generate a dynamic exploration experience.

## Architecture Overview

The application follows a decoupled data-layer architecture where the frontend components are separated from the content ingestion logic. The architecture is built on React and Vite, leveraging a custom hash-based routing system to ensure compatibility with GitHub Pages without requiring server-side redirects.

### Data Flow and Ingestion
The application uses a "Content-as-Code" approach. Instead of a database, it uses Vite's `import.meta.glob` to scan the repository at build time.

1.  **Static Imports**: `web/src/content.js` imports the primary `README.md` files from the root, `agents/`, and `crewai_mcp_course/` directories using raw loaders [web/src/content.js:3-5]().
2.  **Filesystem Scanning**: The `import.meta.glob` function scans for all agent-related files (`agent.py`, `metadata.yaml`, etc.) and course materials [web/src/content.js:7-20]().
3.  **Parsing Engine**: The `parseReadmeUseCases` function iterates through the markdown files, identifying tables that match use-case patterns (e.g., containing "Description" and "Link" headers) and converting them into JSON objects [web/src/content.js:131-234]().
4.  **Catalog Export**: All parsed data is aggregated into a `catalog` object, which serves as the single source of truth for the UI [web/src/App.jsx:23]().

### System Component Relationship

The following diagram illustrates how Natural Language documentation and filesystem entities are transformed into code objects within the React application.

**Diagram: Documentation to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        R1["README.md (Tables)"]
        M1["metadata.yaml"]
        A1["agent.py"]
    end

    subgraph "Data Processing (content.js)"
        P1["parseReadmeUseCases()"]
        P2["parseYaml()"]
        P3["import.meta.glob"]
    end

    subgraph "Code Entity Space (App.jsx)"
        C1["catalog.useCases"]
        C2["catalog.agents"]
        C3["catalog.frameworks"]
    end

    R1 --> P1
    M1 --> P2
    A1 --> P3
    P1 --> C1
    P2 --> C2
    P3 --> C2
    C1 --> UI["React Components (Shell, StatStrip)"]
    C2 --> UI
```
**Sources:** [web/src/content.js:3-20](), [web/src/content.js:131-133](), [web/src/App.jsx:23]()

---

## Routing Implementation

The application uses a custom hook, `useHashRoute`, to manage navigation. This avoids the 404 issues common when deploying SPAs to GitHub Pages by using the URL hash (e.g., `#/agents`) instead of pathnames.

### Hash-Based Routing
The `useHashRoute` hook listens for the `hashchange` event on the window object [web/src/App.jsx:33-43](). When a user clicks a link generated by `pathFor` [web/src/App.jsx:45-47](), the state updates, triggering a re-render of the `App` component.

### Main Routes
The application defines five primary navigation paths [web/src/App.jsx:25-31]():

| Route | Component | Purpose |
| :--- | :--- | :--- |
| `/` | `GraphHero` | Landing page with interactive node graph and repository stats. |
| `/course` | `CoursePage` | Lessons and materials from the `crewai_mcp_course`. |
| `/agents` | `AgentsPage` | Browsable grid of the 21 runnable agents in `/agents`. |
| `/use-cases`| `UseCasesPage` | Filterable list of all 500+ use cases parsed from READMEs. |
| `/frameworks`| `FrameworksPage`| Categorized view of projects by framework (CrewAI, LangGraph, etc.). |
| `/go/:id` | Redirect Logic | Direct navigation to specific agent or use case details. |

**Sources:** [web/src/App.jsx:25-47]()

---

## Key UI Components

The UI is organized into a `Shell` that provides consistent navigation and several specialized view components.

### Layout and Navigation
*   **`Shell`**: The top-level wrapper providing the `topbar`, `brand` mark, and `nav-links` [web/src/App.jsx:81-119](). It highlights the active route by checking if the current hash starts with the link's path [web/src/App.jsx:98-102]().
*   **`StatStrip`**: A data-driven component that displays counts of runnable agents, use cases, and lessons by querying the `catalog` [web/src/App.jsx:121-143]().

### Visual Discovery
*   **`GraphHero`**: An interactive SVG-based visualization. It maps routes to coordinates (`x`, `y`) on a 100x100 grid, drawing edges between them to represent the interconnected nature of the repository [web/src/App.jsx:145-202]().
*   **`SearchPanel`**: A centralized search interface that uses `matchesQuery` to filter both `catalog.agents` and `catalog.useCases` simultaneously [web/src/App.jsx:204-225]().

### Data Display
*   **`AgentCard`**: Displays metadata for runnable agents, including framework tags and links to the source code.
*   **`UseCaseCard`**: Represents a single row from the repository's README tables, showing the industry, framework, and a link to the external implementation [web/src/App.jsx:207]().

**Diagram: Component Hierarchy and Data Flow**
```mermaid
graph TD
    subgraph "Application Root"
        main["main.jsx"] --> App["App.jsx"]
    end

    subgraph "Core Layout"
        App --> Shell["Shell Component"]
        App --> Router["useHashRoute()"]
    end

    subgraph "View Components"
        Shell --> GH["GraphHero"]
        Shell --> SS["StatStrip"]
        Shell --> SP["SearchPanel"]
        Shell --> Pages["Route-Specific Pages"]
    end

    subgraph "Data Layer"
        Catalog["catalog (content.js)"] -.-> SS
        Catalog -.-> SP
        Catalog -.-> Pages
    end
```
**Sources:** [web/src/main.jsx:6-10](), [web/src/App.jsx:81-84](), [web/src/App.jsx:121-127](), [web/src/App.jsx:204-208]()

---

## Content Parsing Logic (`content.js`)

The `catalog` is generated through several key functions that clean and structure raw markdown data.

### Utility Functions
*   **`stripMarkdown`**: Removes HTML tags, images, links, and formatting characters to create searchable plain text [web/src/content.js:22-30]().
*   **`slugify`**: Converts titles into URL-friendly identifiers for internal routing [web/src/content.js:32-41]().
*   **`extractUrl`**: Uses regex to find the last valid URL in a table cell, specifically ignoring tracking pixels like `shields.io` [web/src/content.js:74-86]().

### Table Parsing Implementation
The `parseReadmeUseCases` function is the most critical logic in the data layer:
1.  It identifies table headers using `splitTableRow` [web/src/content.js:88-95]().
2.  It validates if a table is a "Use Case Table" by checking for keywords like "description", "code", or "github" in the headers [web/src/content.js:114-122]().
3.  It tracks the hierarchy of the table (H2 > H3 > Subheading) to assign `industry` and `framework` metadata to each row [web/src/content.js:148-163]().
4.  It handles duplicate IDs by appending a numeric suffix [web/src/content.js:198-205]().

**Sources:** [web/src/content.js:22-122](), [web/src/content.js:131-234]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)
- [web/public/.nojekyll](web/public/.nojekyll)
- [web/vite.config.js](web/vite.config.js)

</details>



This page details the automated build and deployment infrastructure for the **React Atlas** web application. The project utilizes a Vite-based build pipeline integrated with GitHub Actions to transform the repository's content (markdown tables, agent metadata, and course materials) into a static Single Page Application (SPA) hosted on GitHub Pages.

## Build Pipeline Architecture

The build process is centered around the `web/` directory, which contains the React source code. The pipeline is designed to ingest data from the root directory and sibling folders, such as `agents/` and `crewai_mcp_course/`, to populate the UI dynamically.

### Vite Configuration and Environment
The project uses **Vite** as the build tool and development server. A critical aspect of the configuration is the file system access, as the web application must read files outside its own root directory to parse agent `metadata.yaml` and `README.md` files.

*   **Base Path**: The application is configured to serve from the `/500-AI-Agents-Projects/` base URL to maintain compatibility with GitHub Pages project site structures [web/vite.config.js:5-5]().
*   **File System Access**: The `server.fs.allow` setting is configured to allow access to the parent directory (`..`), enabling the build process to reach `agents/` and other root-level assets [web/vite.config.js:8-10]().
*   **Static Assets**: A `.nojekyll` file is included in the `web/public/` directory to ensure that GitHub Pages does not attempt to process the site with Jekyll, which would otherwise ignore directories starting with underscores [web/public/.nojekyll:1]().

### Local Build Commands
The build pipeline is triggered via standard npm scripts within the `web` directory:
1.  **Dependency Installation**: `npm install` [ .github/workflows/jekyll-gh-pages.yml:40-42]().
2.  **Production Build**: `npm run build` [ .github/workflows/jekyll-gh-pages.yml:44-46](). This command generates the production-ready static files in `web/dist` [ .github/workflows/jekyll-gh-pages.yml:51-51]().

**Sources:**
- [.github/workflows/jekyll-gh-pages.yml:40-51]()
- [web/vite.config.js:4-12]()
- [web/public/.nojekyll:1]()

## CI/CD Workflow (GitHub Actions)

The repository uses a GitHub Actions workflow defined in `.github/workflows/jekyll-gh-pages.yml` to automate the testing and deployment of the React Atlas interface.

### Workflow Triggers and Gating
The workflow is designed with specific triggers to balance resource usage and deployment safety:
*   **Push to Main**: Automatically triggers a full build and deployment [ .github/workflows/jekyll-gh-pages.yml:4-5]().
*   **Pull Requests**: Triggers a **build-only** check for PRs targeting `main` [ .github/workflows/jekyll-gh-pages.yml:6-7](). This ensures that changes to `web/**`, `agents/**`, `README.md`, or the `crewai_mcp_course/**` do not break the build pipeline [ .github/workflows/jekyll-gh-pages.yml:8-13]().
*   **Manual Trigger**: Supports `workflow_dispatch` for manual runs [ .github/workflows/jekyll-gh-pages.yml:14-14]().

### Deployment Gating Logic
The workflow employs a conditional check to ensure that only successful builds from the `main` branch result in a deployment to production. The `deploy` job is explicitly gated by `if: github.event_name != 'pull_request'`, preventing PR previews from overwriting the live site [ .github/workflows/jekyll-gh-pages.yml:54-54]().

### Concurrency and Permissions
To prevent race conditions during simultaneous deployments, the workflow uses a concurrency group named `"pages"` with `cancel-in-progress: false` [ .github/workflows/jekyll-gh-pages.yml:21-23](). It requires specific permissions to interact with GitHub Pages: `pages: write` and `id-token: write` [ .github/workflows/jekyll-gh-pages.yml:18-19]().

### Workflow Data Flow

The following diagram illustrates the transition from source code to the deployed GitHub Pages environment.

**CI/CD Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        SRC["Source Code (main branch)"]
        AGENTS["agents/ (Metadata & READMEs)"]
        WEB["web/ (React Source)"]
    end

    subgraph "GitHub Actions Runner (Ubuntu Latest)"
        SETUP["actions/setup-node@v4 (Node 22)"]
        INSTALL["npm install (web/)"]
        BUILD["npm run build (Vite)"]
        ARTIFACT["web/dist (Production Assets)"]
    end

    subgraph "Deployment Space"
        PAGES["GitHub Pages (Environment: github-pages)"]
    end

    SRC --> SETUP
    AGENTS --> BUILD
    WEB --> INSTALL
    INSTALL --> BUILD
    BUILD --> ARTIFACT
    ARTIFACT -- "if event != pull_request" --> PAGES
```
**Sources:**
- [.github/workflows/jekyll-gh-pages.yml:1-63]()

## Technical Requirements and Execution

### Node.js 22 Requirement
The build environment is strictly pinned to **Node.js version 22** [ .github/workflows/jekyll-gh-pages.yml:35-35](). This ensures consistency between local development and the CI environment, particularly for modern JavaScript features and dependency resolution.

### Build and Deployment Sequence
The workflow executes in two primary jobs: `build` and `deploy`.

| Step | Action | Code Reference |
| :--- | :--- | :--- |
| **1. Checkout** | Fetches the repository content. | [ .github/workflows/jekyll-gh-pages.yml:29-30]() |
| **2. Setup Node** | Configures Node.js 22 environment. | [ .github/workflows/jekyll-gh-pages.yml:32-35]() |
| **3. Build** | Executes `npm run build` in `web/`. | [ .github/workflows/jekyll-gh-pages.yml:44-46]() |
| **4. Upload** | Creates an artifact from `web/dist`. | [ .github/workflows/jekyll-gh-pages.yml:48-51]() |
| **5. Deploy** | Deploys artifact to `github-pages`. | [ .github/workflows/jekyll-gh-pages.yml:61-63]() |

### Code-to-System Mapping
This diagram maps specific GitHub Action steps and Vite configurations to their functional roles in the deployment system.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Vite Build System"
        V_CFG["vite.config.js"]
        V_DIST["web/dist"]
        V_BASE["base: '/500-AI-Agents-Projects/'"]
    end

    subgraph "GitHub CI/CD (jekyll-gh-pages.yml)"
        G_NODE["node-version: 22"]
        G_ARTI["upload-pages-artifact@v3"]
        G_DEPLOY["deploy-pages@v4"]
        G_CONC["concurrency: group: 'pages'"]
    end

    V_CFG --> V_BASE
    V_BASE --> V_DIST
    G_NODE --> V_DIST
    V_DIST --> G_ARTI
    G_ARTI --> G_DEPLOY
    G_DEPLOY --> G_CONC
```

**Sources:**
- [.github/workflows/jekyll-gh-pages.yml:21-22]()
- [.github/workflows/jekyll-gh-pages.yml:35-35]()
- [.github/workflows/jekyll-gh-pages.yml:48-51]()
- [.github/workflows/jekyll-gh-pages.yml:61-63]()
- [web/vite.config.js:4-6]()

---

# Page: Repository Navigation Guide

# Repository Navigation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [README.md](README.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



## Purpose
This guide provides technical instructions for navigating the `500-AI-Agents-Projects` repository. It covers the discovery of locally runnable agents, industry-specific use cases, framework-specific implementations, and educational resources. The repository is structured to support both high-level browsing via a web UI and direct filesystem access for development.

Sources: [README.md:12-32](), [README.md:54-64]()

## Repository Architecture
The repository is organized into four primary functional areas:
1.  **Runnable Agents (`agents/`)**: Self-contained Python implementations following a standardized five-file schema.
2.  **Web Interface (`web/`)**: A React-based Single Page Application (SPA) called "React Atlas" for interactive browsing.
3.  **Educational Content (`crewai_mcp_course/`)**: A structured course on CrewAI and Model Context Protocol (MCP) integration.
4.  **Reference Index (`README.md`)**: A comprehensive set of tables mapping 500+ use cases to external and internal repositories.

### Directory Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        ROOT["/ (Repository Root)"]
        AGENTS["agents/ (21+ Runnable Agents)"]
        WEB["web/ (React Atlas SPA)"]
        COURSE["crewai_mcp_course/ (Tutorials)"]
        README["README.md (Central Index)"]
    end

    subgraph "Natural Language Space"
        B1["'I want to run an agent now'"]
        B2["'I want to browse visually'"]
        B3["'I want to learn CrewAI'"]
        B4["'I want to find a specific industry'"]
    end

    B1 -.-> AGENTS
    B2 -.-> WEB
    B3 -.-> COURSE
    B4 -.-> README

    AGENTS --> A1["NN-agent-name/agent.py"]
    WEB --> W1["src/content.js (Data Layer)"]
    COURSE --> C1["lesson_01/agent.py"]
```
Sources: [README.md:54-64](), [CONTRIBUTION.md:27-36](), [crewai_mcp_course/README.md:9-15]()

## Navigation via `agents/` Directory
The `agents/` directory contains production-ready examples. Each agent is a standalone module designed for immediate execution.

### Standardized Agent Structure
Every agent follows a strict five-file layout to ensure predictability during navigation:
*   `agent.py`: The primary entrypoint [CONTRIBUTION.md:32-33]().
*   `metadata.yaml`: Machine-readable attributes (framework, difficulty, LLM) [CONTRIBUTION.md:36-57]().
*   `README.md`: Local documentation and sample output [CONTRIBUTION.md:31-31]().
*   `requirements.txt`: Pinned dependencies [CONTRIBUTION.md:34-34]().
*   `.env.example`: Template for required API keys [CONTRIBUTION.md:35-35]().

### Discovery Flow
To find a runnable agent:
1.  List directories in `agents/`.
2.  Inspect `metadata.yaml` to verify the `framework` (e.g., `langgraph`, `crewai`) and `difficulty` [CONTRIBUTION.md:44-57]().
3.  Follow the **Quick Start** pattern: `cd agents/XX-name && pip install -r requirements.txt && python agent.py` [README.md:34-48]().

Sources: [CONTRIBUTION.md:24-57](), [README.md:34-51]()

## Navigation via React Atlas (`web/`)
The `web/` directory contains a Vite-powered React application that provides a graphical interface to the repository's data.

### Data Flow and Routing
The web UI parses the repository's metadata to generate a searchable catalog.

```mermaid
sequenceDiagram
    participant User
    participant Router as "useHashRoute (web/src/hooks)"
    participant Content as "content.js (Data Layer)"
    participant View as "AgentCard / UseCaseCard"

    User->>Router: Navigate to /agents
    Router->>Content: Request Agent Catalog
    Note over Content: Imports metadata via import.meta.glob
    Content-->>View: Return JSON Array
    View-->>User: Render Interactive Grid
```

### Key Routes
*   `/agents`: Browse the 21 locally runnable implementations.
*   `/use-cases`: Browse the 500+ industry-specific entries defined in the root `README.md`.
*   `/frameworks`: Filter agents by `LangGraph`, `CrewAI`, `AutoGen`, `Agno`, or `LlamaIndex`.
*   `/course`: Access the CrewAI + MCP lessons.

Sources: [README.md:14-14](), [web/ (Application Architecture and Routing section)]()

## Navigation via `crewai_mcp_course/`
For users seeking structured learning, the `crewai_mcp_course/` directory provides a progressive path from basic agent setup to advanced multi-agent MCP (Model Context Protocol) workflows.

### Lesson Hierarchy
*   **Lesson 1**: Environment setup and basic `CrewAI` agent execution [crewai_mcp_course/README.md:11-15]().
*   **Lesson 2**: `FastMCP` tool integration and data handling [crewai_mcp_course/README.md:24-29]().
*   **Lesson 3**: Advanced patterns, including `mcp_server.py` and multi-agent sharing [crewai_mcp_course/README.md:38-44]().

Sources: [crewai_mcp_course/README.md:9-53]()

## Navigation via README Tables
The root `README.md` acts as a high-density index for users who prefer text-based search.

### Industry and Framework Tables
The repository uses Markdown tables to categorize external projects:
*   **Industry Use Cases**: Organized by domain (Healthcare, Finance, etc.) [README.md:91-108]().
*   **Framework Comparison**: A technical matrix comparing complexity and multi-agent support [README.md:71-78]().
*   **Framework-wise Usecases**: Deep dives into `CrewAI`, `AutoGen`, and `Agno` specific implementations [README.md:59-60]().

### Search Strategy
Use `Ctrl+F` (or `Cmd+F`) within the `README.md` to find specific keywords like "PII", "RAG", or "Trading" to jump directly to the relevant table row and its corresponding GitHub link.

Sources: [README.md:56-64](), [README.md:67-84](), [README.md:87-108]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/link-checker.yml](.github/workflows/link-checker.yml)
- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/star-history.yml](.github/workflows/star-history.yml)
- [.markdownlint-cli2.jsonc](.markdownlint-cli2.jsonc)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)
- [images/star-history.svg](images/star-history.svg)
- [scripts/star-history.mjs](scripts/star-history.mjs)

</details>



This document outlines the technical requirements and workflows for contributing to the 500-AI-Agents-Projects repository. It covers the standardized agent structure, metadata requirements, and the CI/CD checks that govern the repository's quality and legal compliance.

## Contribution Overview

The repository accepts two primary types of contributions: additions to the curated catalog of external links and locally runnable agent implementations within the `agents/` directory.

### What to Contribute
*   **New Agent Projects**: Single- or multi-agent code, notebooks, or demos [CONTRIBUTION.md:14-14]().
*   **Templates**: Boilerplates for reactive, planning-based, or LLM-based agents [CONTRIBUTION.md:15-15]().
*   **Integrations**: Observability tools, simulators, or environment wrappers [CONTRIBUTION.md:16-16]().
*   **Shared Tooling**: Evaluation harnesses, benchmarks, and dataset loaders [CONTRIBUTION.md:17-17]().

Sources: [CONTRIBUTION.md:13-20]()

## The Five-File Agent Layout

All agents added to the `agents/` directory must follow a strict five-file schema to ensure they are discoverable by the React Atlas web application and maintainable by the community. Agents are stored in `agents/NN-agent-name/`, where `NN` is the next available integer [CONTRIBUTION.md:27-29]().

### Standard File Requirements
| File | Purpose | Requirement |
| :--- | :--- | :--- |
| `README.md` | Documentation | Must include quick start commands and sample output [CONTRIBUTION.md:31-31](). |
| `agent.py` | Entrypoint | The main runnable script; must execute in under 10 minutes [CONTRIBUTION.md:32-32](). |
| `requirements.txt` | Dependencies | Pinned versions for reproducibility [CONTRIBUTION.md:34-34](). |
| `.env.example` | Environment | Placeholder values for all required API keys [CONTRIBUTION.md:35-35](). |
| `metadata.yaml` | Catalog Data | Machine-readable metadata for the web frontend [CONTRIBUTION.md:36-36](). |

Sources: [CONTRIBUTION.md:24-37]()

## Metadata Schema (`metadata.yaml`)

The `metadata.yaml` file is critical for the `content.js` data layer in the React Atlas SPA to correctly categorize and display the agent.

```yaml
title: web-research-agent
description: Searches the web for a topic and synthesizes a report
author: your-github-username
language: python
framework: langgraph        # Options: langgraph, crewai, autogen, agno, llamaindex, other
tags: [research, rag]
industry: general
difficulty: intermediate    # Options: beginner, intermediate, advanced
llm: gpt-4o-mini
entrypoint: agent.py
requirements: requirements.txt
```

Sources: [CONTRIBUTION.md:44-57]()

## Model and Data Hygiene

To keep the repository lightweight and legally compliant, contributors must adhere to strict data policies:
*   **No Binaries**: Do not commit large datasets or model checkpoints [CONTRIBUTION.md:78-78]().
*   **External Hosting**: Use Hugging Face, S3, or Zenodo for large assets [CONTRIBUTION.md:79-79]().
*   **Download Scripts**: Provide a `download.sh` or `download.py` if the agent requires external weights [CONTRIBUTION.md:79-80]().
*   **Licensing**: State dataset licenses and attribution clearly in the `README.md` [CONTRIBUTION.md:81-82]().

Sources: [CONTRIBUTION.md:77-84]()

## Development Workflow & DCO

The repository enforces the **Developer Certificate of Origin (DCO)** to ensure all contributions are compatible with the MIT license.

### Commit Sign-off
Every commit must be signed using `git commit -s`. This appends a `Signed-off-by: Name <email>` line to the commit message [CONTRIBUTION.md:117-123](). The `.github/workflows/dco.yml` action validates this on every PR by comparing the sign-off to the commit author [dco.yml:29-38]().

### Technical Workflow
```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHub Actions
    participant M as Maintainer
    
    C->>C: git commit -s -m "feat: new agent"
    C->>G: Push PR
    activate G
    G->>G: Run dco.yml (Sign-off check)
    G->>G: Run markdown-lint.yml
    G->>G: Run link-checker.yml (README.md)
    deactivate G
    G-->>C: Check Failures (if any)
    C->>C: git rebase --signoff origin/main
    C->>G: Force Push
    G->>M: Checks Pass -> Request Review
    M->>G: Merge PR
    G->>G: Trigger star-history.yml (Weekly)
```

*Diagram: The lifecycle of a contribution from commit to merge.*

Sources: [CONTRIBUTION.md:107-145](), [.github/workflows/dco.yml:1-13](), [.github/workflows/markdown-lint.yml:1-20]()

## CI/CD and Linting Checks

The repository utilizes several automated checks to maintain code and documentation quality:

### Markdown Linting
The `.github/workflows/markdown-lint.yml` workflow uses `markdownlint-cli2` to scan all `.md` files [markdown-lint.yml:24-28](). The configuration in `.markdownlint-cli2.jsonc` disables cosmetic rules like line length (`MD013`) to accommodate large tables but enforces structural integrity:
*   `MD011`: Reversed link syntax [markdownlint-cli2.jsonc:21-21]().
*   `MD042`: Empty links [markdownlint-cli2.jsonc:21-21]().
*   `MD024`: Duplicate headings [markdownlint-cli2.jsonc:23-23]().

### Link Checking
The `.github/workflows/link-checker.yml` workflow runs weekly and on PRs affecting `README.md` [link-checker.yml:4-12](). It uses `lycheeverse/lychee-action` to ensure all external resource links remain active [link-checker.yml:25-42]().

### Smoke Testing
Contributors are encouraged to include a lightweight smoke test that can be run quickly in CI to verify the agent's core logic without consuming excessive LLM credits [CONTRIBUTION.md:90-90]().

Sources: [.github/workflows/markdown-lint.yml:1-27](), [.markdownlint-cli2.jsonc:1-25](), [.github/workflows/link-checker.yml:1-42]()

## PR Checklist

Before submitting a Pull Request, ensure the following:
1.  [ ] Branch follows `feat/<desc>` or `fix/<desc>` naming [CONTRIBUTION.md:109-109]().
2.  [ ] Every commit is signed off (`git commit -s`) [CONTRIBUTION.md:110-110]().
3.  [ ] `metadata.yaml` is present and valid [CONTRIBUTION.md:111-111]().
4.  [ ] Real sample output is pasted into the agent's `README.md` [CONTRIBUTION.md:112-112]().
5.  [ ] No secrets or API keys are committed [CONTRIBUTION.md:113-113]().
6.  [ ] The branch is rebased onto the current `main` [CONTRIBUTION.md:114-114]().

Sources: [CONTRIBUTION.md:107-116]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [README.md](README.md)
- [agents/21-pii-sanitization-agent/README.md](agents/21-pii-sanitization-agent/README.md)
- [agents/21-pii-sanitization-agent/agent.py](agents/21-pii-sanitization-agent/agent.py)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)
- [web/src/content.js](web/src/content.js)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for engineers working on the **500-AI-Agents-Projects** repository. It covers agentic architecture, framework-specific abstractions, repository conventions, and security patterns used in the local agent implementations.

## Core Agentic Concepts

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Agentic Workflow** | A stateful process where an LLM controls the flow of execution, often involving planning, tool use, and self-correction. | [README.md:73-83]() |
| **Multi-Agent System (MAS)** | A design pattern where multiple specialized agents collaborate to solve a task (e.g., Researcher + Writer). | [crewai_mcp_course/README.md:38-53]() |
| **Tool/Action** | A function or interface provided to an agent to interact with the external world (e.g., web search, API call). | [web/src/content.js:10-14]() |
| **Orchestrator** | The component (like `Crew` or `StateGraph`) that manages the execution order and state sharing between agents. | [README.md:71-77]() |
| **RAG (Retrieval-Augmented Generation)** | A technique connecting LLMs to external data sources to provide grounded answers. | [README.md:73-83]() |

### Mapping Natural Language to Code Entities (Orchestration)
The following diagram bridges the conceptual "Agent Workflow" to the specific classes and files found in the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Role-based Team'"]
        B["'Stateful Graph'"]
        C["'Autonomous Tool Use'"]
    end

    subgraph "Code Entity Space"
        A --> D["Crew (crewai)"]
        B --> E["StateGraph (langgraph)"]
        C --> F["FastMCP (FastMCP Server)"]
        
        D -.-> G["agents/NN-agent-name/agent.py"]
        E -.-> G
        F -.-> H["crewai_mcp_course/lesson_03/mcp_server.py"]
    end
```
**Sources:** [README.md:71-83](), [crewai_mcp_course/README.md:77-80](), [CONTRIBUTION.md:27-32]()

---

## Framework-Specific Terminology

### CrewAI
*   **Crew**: The container for agents and tasks that defines the strategy for execution (sequential, hierarchical) [README.md:74]().
*   **Task**: A specific assignment given to an agent with a clear description and expected output [crewai_mcp_course/README.md:14-15]().

### LangGraph
*   **StateGraph**: A graph structure where nodes represent functions and edges represent transitions, maintaining a persistent `State` object [README.md:73]().

### Agno (formerly Phidata)
*   **Assistant**: The primary class used to define a single agent with built-in tool and knowledge base support [README.md:76]().

### MCP (Model Context Protocol)
*   **FastMCP**: A high-level framework for building MCP servers that provide tools and resources to agents [crewai_mcp_course/README.md:1-5]().
*   **MCP Server**: A standardized service that exposes local or remote tools to an LLM agent [crewai_mcp_course/README.md:24-28]().

---

## Repository Conventions

### Agent Standard Layout
Every agent in the `agents/` directory must adhere to a "Five-File Layout" to ensure reproducibility and compatibility with the React Atlas frontend [CONTRIBUTION.md:25-36]().

*   `agent.py`: The entrypoint script [CONTRIBUTION.md:32]().
*   `metadata.yaml`: Structured data for the web catalog [CONTRIBUTION.md:36]().
*   `README.md`: Documentation and sample output [CONTRIBUTION.md:31]().
*   `requirements.txt`: Pinned dependencies [CONTRIBUTION.md:34]().
*   `.env.example`: Template for required environment variables [CONTRIBUTION.md:35]().

### Metadata Schema
The `metadata.yaml` file uses specific enumerated values to drive the UI filters in `web/src/content.js`.

| Field | Expected Values |
|:---|:---|
| `framework` | `langgraph`, `crewai`, `autogen`, `agno`, `llamaindex` [CONTRIBUTION.md:50]() |
| `difficulty` | `beginner`, `intermediate`, `advanced` [CONTRIBUTION.md:53]() |
| `llm` | e.g., `gpt-4o-mini`, `claude-3-5-sonnet` [CONTRIBUTION.md:54]() |

### Code vs. Use Case
*   **Runnable Agent**: A self-contained project in `agents/` that can be executed locally [README.md:58]().
*   **Use Case**: A reference to an external repository or implementation listed in the `README.md` tables [README.md:91-108]().

---

## Security & Compliance Jargon

### PII Sanitization
The process of detecting and redacting Personally Identifiable Information (PII) before data is sent to an LLM [agents/21-pii-sanitization-agent/README.md:3-4]().

*   **Fail-Closed**: A security posture where, if the sanitization service fails, the agent redacts everything rather than risking a leak of raw PII [agents/21-pii-sanitization-agent/agent.py:54-60]().
*   **Context Modes**: Specific PII detection profiles such as `financial`, `medical`, or `legal` [agents/21-pii-sanitization-agent/agent.py:42-45]().
*   **DCO (Developer Certificate of Origin)**: A requirement for contributors to sign off on commits to certify they have the right to submit the code under the MIT license [CONTRIBUTION.md:117-145]().

### PII Agent Data Flow
This diagram illustrates the "Fail-Closed" logic implemented in the sanitization agent.

```mermaid
graph TD
    subgraph "agents/21-pii-sanitization-agent/agent.py"
        Input["Raw Text Input"] --> Call["sanitize() function"]
        Call --> Req["requests.post(ENDPOINT)"]
        
        Req -- "200 OK" --> Success["Return JSON Data"]
        Req -- "RequestException" --> FailClosed["[REDACTED — service unreachable]"]
        Req -- "402 Payment" --> PayReq["[REDACTED — payment required]"]
        
        Success --> Output["Sanitized Content"]
        FailClosed --> Output
        PayReq --> Output
    end
```
**Sources:** [agents/21-pii-sanitization-agent/agent.py:37-81]()

---

## Technical Infrastructure

### React Atlas
The Single Page Application (SPA) located in `web/` that serves as the visual catalog for the repository [web/src/content.js:3-5]().

*   **import.meta.glob**: A Vite-specific feature used to dynamically import all agent `metadata.yaml` and `README.md` files at build time [web/src/content.js:7-20]().
*   **slugify**: A utility function in `web/src/content.js` that converts titles into URL-friendly strings for hash-based routing [web/src/content.js:32-41]().
*   **content.js**: The data processing layer that parses the root `README.md` markdown tables into JSON objects for the UI [web/src/content.js:131-234]().

### CI/CD Terms
*   **jekyll-gh-pages.yml**: The GitHub Action responsible for building the React app and deploying it to GitHub Pages [ .github/workflows/jekyll-gh-pages.yml:1-5]().
*   **DCO Check**: A workflow that ensures every commit includes a `Signed-off-by` line [ .github/workflows/dco.yml:1-5]().

**Sources:** [web/src/content.js:7-41](), [web/src/content.js:131-234](), [ .github/workflows/jekyll-gh-pages.yml:1-5](), [ .github/workflows/dco.yml:1-5]()