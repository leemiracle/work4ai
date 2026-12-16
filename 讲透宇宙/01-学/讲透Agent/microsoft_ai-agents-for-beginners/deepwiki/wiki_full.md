# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [STUDY_GUIDE.md](STUDY_GUIDE.md)

</details>



"AI Agents for Beginners" is a comprehensive, production-grade educational platform designed to teach developers how to build AI agents from foundational concepts through production deployment. This repository provides a structured 14-lesson curriculum covering agent fundamentals, multiple framework implementations, core design patterns, and enterprise considerations including security, observability, and scalability.

## Target Audience and Learning Objectives

This course is designed for:
- **Software developers** with basic programming knowledge in Python or .NET
- **AI/ML practitioners** wanting to understand agentic patterns
- **Technical architects** evaluating agent frameworks for production systems
- **Students and researchers** learning AI agent development

After completing this course, learners will be able to:
- Design and implement AI agents using industry-standard frameworks.
- Apply core agentic design patterns such as Tool Use, Agentic RAG, Planning, Multi-Agent, and Metacognition.
- Build production-ready agents with proper security, observability, and evaluation.
- Choose appropriate frameworks and patterns based on use case requirements.
- Integrate agents with Azure AI services and GitHub Models.

Sources: [README.md:1-11](), [01-intro-to-ai-agents/README.md:7-13](), [01-intro-to-ai-agents/README.md:23-30]()

## Course Structure and Learning Paths

The course provides a 14-lesson curriculum organized into three complementary learning paths:

1.  **Execution-Focused Path**: Focuses on Tool Use, Multi-Agent orchestration, Metacognition, and Production deployment.
2.  **Data-Focused Path**: Centers on Agentic RAG and Multi-Agent patterns.
3.  **Infrastructure-Focused Path**: Explores Frameworks, Protocols, Context Engineering, Memory, and the Microsoft Agent Framework.

All paths converge on production deployment considerations, ensuring learners understand both development and operational aspects. For a detailed breakdown of the curriculum, see [Course Structure and Learning Path](#1.1).

**Course Structure Overview**

```mermaid
graph TB
    subgraph "Foundation"
        L00["00: Course Setup<br/>Environment & Auth"]
        L01["01: Intro to AI Agents<br/>Concepts & Types"]
        L02["02: Agentic Frameworks<br/>SK, AutoGen, MAF"]
        L03["03: Design Patterns<br/>UX Principles"]
    end
    
    subgraph "Core Capabilities"
        L04["04: Tool Use<br/>Function Calling"]
        L05["05: Agentic RAG<br/>Retrieval Patterns"]
        L06["06: Trustworthy Agents<br/>Security & Safety"]
        L07["07: Planning<br/>Task Decomposition"]
    end
    
    subgraph "Advanced Topics"
        L08["08: Multi-Agent<br/>Orchestration"]
        L09["09: Metacognition<br/>Self-Reflection"]
        L10["10: Production<br/>Observability & Eval"]
    end
    
    L00 --> L01
    L01 --> L02
    L02 --> L03
    L03 --> L04
    L03 --> L05
    L03 --> L06
    L03 --> L07
    L04 --> L08
    L05 --> L08
    L07 --> L08
    L08 --> L09
    L09 --> L10
```

Sources: [README.md:50-58](), [01-intro-to-ai-agents/README.md:102-117]()

## AI Agent Fundamentals

The course defines AI Agents as systems that enable Large Language Models (LLMs) to perform actions by extending their capabilities with tools and knowledge [01-intro-to-ai-agents/README.md:39-40](). Key components of an AI agent include:

-   **Environment**: The space where the agent operates [01-intro-to-ai-agents/README.md:44]().
-   **Sensors**: How the agent reads the state of its environment [01-intro-to-ai-agents/README.md:45]().
-   **Actuators**: How the agent takes action to change the environment [01-intro-to-ai-agents/README.md:46]().
-   **Memory + Knowledge**: Context information, including short-term conversation history and long-term databases [01-intro-to-ai-agents/README.md:56-57]().

**AI Agent Architecture Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Book a flight to NY'"]
        Goal["Goal: Trip Planning"]
    end

    subgraph "Code Entity Space"
        Agent["AIAgent Class"]
        LLM["AzureOpenAI Client"]
        Tool["book_flight() function"]
        Schema["JSON Tool Schema"]
        Memory["ChatHistoryAgentThread"]
    end

    UserReq --> Agent
    Agent --> LLM
    LLM -- "Selects" --> Schema
    Schema -- "Triggers" --> Tool
    Tool -- "Updates" --> Memory
    Memory -- "Informs" --> Goal
```

Sources: [01-intro-to-ai-agents/README.md:41-57](), [02-explore-agentic-frameworks/README.md:81-92](), [04-tool-use/README.md:89-110]()

The course covers various types of AI agents, from **Simple Reflex Agents** following hard-coded rules to **Multi-Agent Systems (MAS)** where independent agents collaborate [01-intro-to-ai-agents/README.md:60-72]().

## AI Agent Frameworks

The course provides hands-on experience with several AI agent frameworks, primarily focusing on Microsoft-supported solutions:

-   **Microsoft Agent Framework (MAF)**: A production-ready framework supporting both Python and .NET, designed for building agents with `AzureAIProjectAgentProvider` [02-explore-agentic-frameworks/README.md:67-92]().
-   **Azure AI Agent Service**: A managed service that provides built-in tools like Bing Search and Code Interpreter [02-explore-agentic-frameworks/README.md:17-19]().
-   **AutoGen**: An event-driven framework for multi-agent conversations [02-explore-agentic-frameworks/README.md:231-262]().
-   **Semantic Kernel**: An enterprise-grade SDK for integrating AI into applications [02-explore-agentic-frameworks/README.md:398-434]().

**Framework Implementation Pattern**

```mermaid
graph LR
    subgraph "Developer Input"
        Instructions["instructions: 'Help book travel'"]
        ToolsList["tools: [book_flight]"]
    end

    subgraph "Microsoft Agent Framework (MAF)"
        Provider["AzureAIProjectAgentProvider"]
        AgentObj["agent = provider.create_agent()"]
    end

    subgraph "Execution"
        Run["agent.run(user_input)"]
    end

    Instructions --> Provider
    ToolsList --> Provider
    Provider --> AgentObj
    AgentObj --> Run
```

Sources: [02-explore-agentic-frameworks/README.md:87-95](), [00-course-setup/README.md:89-92]()

## Core Design Patterns

The curriculum is structured around five fundamental agentic design patterns:

1.  **Tool Use**: Enabling agents to invoke external functions and APIs [04-tool-use/README.md:27-30]().
2.  **Agentic RAG**: An iterative retrieval pattern where the agent refines its search based on findings [05-agentic-rag/README.md:7-8]().
3.  **Planning**: Decomposing complex goals into manageable subtasks using structured outputs like Pydantic models [07-planning-design/README.md:34-44]().
4.  **Multi-Agent**: Orchestrating multiple specialized agents to handle large or diverse workloads [08-multi-agent/README.md:32-39]().
5.  **Metacognition**: Empowering agents to reason about their own thinking and self-correct [09-metacognition/README.md:20-21]().

Sources: [README.md:52-58](), [03-agentic-design-principles/README.md:31-72]()

## Development Environment

The repository supports multiple development environments, including local setup and GitHub Codespaces.

-   **Languages**: Python 3.12+ and .NET 10+ [00-course-setup/README.md:96-124]().
-   **Authentication**: Uses `AzureCliCredential` via the Azure CLI to connect to **Azure AI Foundry** and **GitHub Models** [00-course-setup/README.md:166-181]().
-   **Tooling**: Integrated support for VS Code and Jupyter Notebooks [00-course-setup/README.md:88-93]().

For detailed configuration steps, see [Setup and Prerequisites](#1.2).

Sources: [00-course-setup/README.md:129-138](), [README.md:64-79]()

---

# Page: Course Structure and Learning Path

# Course Structure and Learning Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [STUDY_GUIDE.md](STUDY_GUIDE.md)

</details>



## Purpose and Scope

This page details the 14-lesson curriculum structure of the AI Agents for Beginners course, explaining the pedagogical progression from fundamentals through advanced topics. It maps out three parallel learning paths (execution-focused, data-focused, infrastructure-focused), lesson dependencies, and framework selection criteria. For environment setup details, see [Setup and Prerequisites](./1.2).

## Course Architecture

The course consists of 14 lessons organized into four tiers of increasing complexity:

| Tier | Lessons | Focus |
|------|---------|-------|
| **Foundation** | 00-03 | Setup, concepts, frameworks, design principles |
| **Core Capabilities** | 04-07 | Tool use, RAG, security, planning |
| **Advanced Patterns** | 08-09 | Multi-agent coordination, self-reflection |
| **Production & Infrastructure** | 10-14 | Observability, protocols, context, memory, MAF |

### Lesson Overview

```mermaid
graph TB
    Setup["00-course-setup<br/>Environment & Auth"]
    Intro["01-intro-to-ai-agents<br/>Concepts & First Agent"]
    Frameworks["02-explore-agentic-frameworks<br/>AutoGen, SK, Azure AI"]
    Patterns["03-agentic-design-patterns<br/>UX & Design Principles"]
    
    ToolUse["04-tool-use<br/>Function Calling"]
    AgenticRAG["05-agentic-rag<br/>Self-Correcting Retrieval"]
    Trust["06-building-trustworthy-agents<br/>Safety & Security"]
    Planning["07-planning-design<br/>Task Decomposition"]
    
    MultiAgent["08-multi-agent<br/>Orchestration Patterns"]
    Metacog["09-metacognition<br/>Self-Reflection"]
    Production["10-ai-agents-production<br/>Observability & Eval"]
    
    Setup --> Intro
    Intro --> Frameworks
    Frameworks --> Patterns
    
    Patterns --> ToolUse
    Patterns --> AgenticRAG
    Patterns --> Trust
    Patterns --> Planning
    
    ToolUse --> MultiAgent
    AgenticRAG --> MultiAgent
    Planning --> MultiAgent
    
    MultiAgent --> Metacog
    Metacog --> Production
```

Sources: [README.md:50-80](), [02-explore-agentic-frameworks/README.md:13-29]()

## Three Learning Paths

The course supports three parallel learning trajectories that converge at multi-agent systems:

### Execution-Focused Path (Left)
**Progression:** Tool Use → Planning → Multi-Agent → Metacognition → Production

This path emphasizes agent capabilities and decision-making:
1. **Lesson 04 (Tool Use)**: Implementing function calling using JSON schemas and execution logic [04-tool-use/README.md:41-56]().
2. **Lesson 07 (Planning)**: Task decomposition into subtasks using Pydantic models like `TravelPlan` and `TravelSubTask` [07-planning-design/README.md:74-83]().
3. **Lesson 08 (Multi-Agent)**: Moving from monolithic systems to modular agents specialized in specific tasks (e.g., flight vs. hotel) [08-multi-agent/README.md:41-52]().
4. **Lesson 09 (Metacognition)**: Enabling agents to reason about their own choices and adjust strategies based on feedback [09-metacognition/README.md:30-36]().

### Data-Focused Path (Middle)
**Progression:** Agentic RAG → Multi-Agent

This path focuses on knowledge retrieval and information handling:
1. **Lesson 05 (Agentic RAG)**: Moving beyond static retrieval to iterative "maker-checker" loops where the LLM evaluates retrieved data and refines queries [05-agentic-rag/README.md:31-43]().
2. **Lesson 08 (Multi-Agent)**: Handling large workloads and diverse expertise through parallel processing and specialized agents [08-multi-agent/README.md:33-40]().

### Infrastructure-Focused Path (Right)
**Progression:** Frameworks → Trust → Production

This path builds production-grade system architecture:
1. **Lesson 02 (Frameworks)**: Comparing `Microsoft Agent Framework` (MAF) and `Azure AI Agent Service` [02-explore-agentic-frameworks/README.md:13-19]().
2. **Lesson 06 (Trust)**: Implementing safety via a Meta System Message framework and threat mitigation for access to critical systems [06-building-trustworthy-agents/README.md:37-49](), [06-building-trustworthy-agents/README.md:132-134]().
3. **Lesson 10 (Production)**: Instrumenting agents with OpenTelemetry (OTel) to track traces, spans, latency, and costs [10-ai-agents-production/README.md:20-26](), [10-ai-agents-production/README.md:63-69]().

Sources: [04-tool-use/README.md:27-56](), [05-agentic-rag/README.md:31-43](), [07-planning-design/README.md:74-83](), [08-multi-agent/README.md:33-52](), [09-metacognition/README.md:30-47](), [10-ai-agents-production/README.md:20-69]()

## Lesson Dependencies and Prerequisites

### Foundation Tier (Required for All Paths)

**Lesson 00: Course Setup**
- Establishes environment: Python 3.12+ and .NET 10+ [00-course-setup/README.md:96-119]().
- Configures authentication: Azure CLI (`az login`) and `AzureCliCredential` for keyless auth [00-course-setup/README.md:166-175]().
- Requirements: `pip install -r requirements.txt` [00-course-setup/README.md:131-135]().

**Lesson 01: Intro to AI Agents**
- Introduces core components: **Environment**, **Sensors**, and **Actuators** [01-intro-to-ai-agents/README.md:43-47]().
- Defines agent types: Reflex, Goal-Based, Utility-Based, and Multi-Agent Systems (MAS) [01-intro-to-ai-agents/README.md:60-72]().

**Lesson 02: Explore Agentic Frameworks**
- Distinguishes between standard AI SDKs and Agent Frameworks (collaboration, task management, adaptation) [02-explore-agentic-frameworks/README.md:41-49]().
- Introduces `AzureAIProjectAgentProvider` for agent creation [02-explore-agentic-frameworks/README.md:87-92]().

**Lesson 03: Agentic Design Patterns**
- Establishes UX principles: Transparency (AI disclosure), Control (customization), and Consistency (standard UI elements) [03-agentic-design-patterns/README.md:74-80]().

### Core Capabilities Tier

**Lesson 04: Tool Use**
- Mechanism: Schema-based function calling where the LLM selects a function name and constructs arguments [04-tool-use/README.md:59-62]().

**Lesson 05: Agentic RAG**
- Mechanism: The model "owns" the reasoning process, deciding to rewrite failed queries or choose different retrieval methods (Vector Search, SQL, etc.) [05-agentic-rag/README.md:35-36]().

**Lesson 06: Trustworthy Agents**
- Mechanism: Using a "Meta System Message" to generate specific agent instructions and implementing input filters to prevent instruction manipulation [06-building-trustworthy-agents/README.md:37-41](), [06-building-trustworthy-agents/README.md:126-130]().

**Lesson 07: Planning Design**
- Mechanism: Decomposing a goal (e.g., "Generate a 3-day travel itinerary") into modular subtasks handled by dedicated agents [07-planning-design/README.md:28-44]().

### Advanced Patterns Tier

**Lesson 08: Multi-Agent Design**
- Patterns: Agent communication protocols and coordination mechanisms for specialized expertise [08-multi-agent/README.md:53-60]().

**Lesson 09: Metacognition**
- Patterns: Self-reflection where agents analyze user feedback to modify decision-making strategies, not just final outputs [09-metacognition/README.md:30-36]().

### Production Tier

**Lesson 10: Observability**
- Implementation: Using `Langfuse` or `Microsoft Foundry` to visualize agent runs as trace trees [10-ai-agents-production/README.md:20-27]().

Sources: [00-course-setup/README.md:96-175](), [01-intro-to-ai-agents/README.md:43-72](), [02-explore-agentic-frameworks/README.md:41-92](), [03-agentic-design-patterns/README.md:74-80](), [04-tool-use/README.md:59-62](), [05-agentic-rag/README.md:31-43](), [06-building-trustworthy-agents/README.md:37-134](), [07-planning-design/README.md:28-44](), [08-multi-agent/README.md:53-60](), [09-metacognition/README.md:30-47](), [10-ai-agents-production/README.md:20-69]()

## Code Entity Space Mapping

The following diagrams bridge the conceptual curriculum to the actual code entities used throughout the lessons.

### Agent Creation and Tool Integration
This diagram shows how the `AzureAIProjectAgentProvider` from the framework creates an agent and binds it to a tool function.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["'Help user book travel'"]
        Input["'I want to go to NYC'"]
    end

    subgraph "Code Entity Space"
        Provider["AzureAIProjectAgentProvider"]
        Agent["Agent Object"]
        ToolFunc["def book_flight()"]
        Run["agent.run()"]
    end

    Goal --> Provider
    Provider -->|"create_agent()"| Agent
    ToolFunc -->|"tools=[book_flight]"| Agent
    Input --> Run
    Run --> Agent
    Agent -->|"executes"| ToolFunc
```
Sources: [02-explore-agentic-frameworks/README.md:81-94]()

### Planning and Structured Output
This diagram illustrates the mapping of a natural language goal to structured Pydantic models used in the planning pattern.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["'Plan a trip to Melbourne'"]
    end

    subgraph "Code Entity Space"
        subgraph "Models (Pydantic)"
            TravelPlan["class TravelPlan"]
            TravelSubTask["class TravelSubTask"]
            AgentEnum["enum AgentEnum"]
        end
        
        Planner["Planner Agent System Prompt"]
        JSONOutput["JSON Response"]
    end

    UserGoal --> Planner
    Planner -->|"generates"| JSONOutput
    JSONOutput -->|"validates against"| TravelPlan
    TravelPlan -->|"contains"| TravelSubTask
    TravelSubTask -->|"references"| AgentEnum
```
Sources: [07-planning-design/README.md:65-83](), [07-planning-design/README.md:87-100]()

## Framework Coverage

The course primarily utilizes the **Microsoft Agent Framework (MAF)** and **Azure AI Agent Service**.

| Framework/Service | Role | Key Code Symbols |
|-------------------|------|------------------|
| **Microsoft Agent Framework (MAF)** | Orchestration SDK | `AzureAIProjectAgentProvider`, `agent.run()` |
| **Azure AI Agent Service** | Managed Backend | `AzureAIProjectAgentProvider(credential=...)` |
| **Azure OpenAI Service** | LLM Engine | `gpt-4o`, `AzureOpenAI(client=...)` |

Sources: [README.md:68-75](), [02-explore-agentic-frameworks/README.md:67-92](), [04-tool-use/README.md:75-82]()

---

# Page: Setup and Prerequisites

# Setup and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.env.example](.env.example)
- [.github/workflows/welcome-issue.yml](.github/workflows/welcome-issue.yml)
- [.github/workflows/welcome-pr.yml](.github/workflows/welcome-pr.yml)
- [00-course-setup/images/forked-repo.png](00-course-setup/images/forked-repo.png)
- [00-course-setup/images/generate-token.png](00-course-setup/images/generate-token.png)
- [00-course-setup/images/token_chose_permission.png](00-course-setup/images/token_chose_permission.png)
- [00-course-setup/images/token_select_repositories.png](00-course-setup/images/token_select_repositories.png)
- [00-course-setup/images/token_with_expiry_date.png](00-course-setup/images/token_with_expiry_date.png)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [06-building-trustworthy-agents/images/human-in-the-loop.png](06-building-trustworthy-agents/images/human-in-the-loop.png)
- [08-multi-agent/images/multi-agent-filtering.png](08-multi-agent/images/multi-agent-filtering.png)
- [08-multi-agent/images/multi-agent-group-chat.png](08-multi-agent/images/multi-agent-group-chat.png)
- [08-multi-agent/images/multi-agent-hand-off.png](08-multi-agent/images/multi-agent-hand-off.png)
- [requirements.txt](requirements.txt)
- [translations/de/00-course-setup/README.md](translations/de/00-course-setup/README.md)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/00-course-setup/README.md](translations/es/00-course-setup/README.md)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fa/00-course-setup/README.md](translations/fa/00-course-setup/README.md)
- [translations/fr/00-course-setup/README.md](translations/fr/00-course-setup/README.md)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/hi/00-course-setup/README.md](translations/hi/00-course-setup/README.md)
- [translations/ja/00-course-setup/README.md](translations/ja/00-course-setup/README.md)
- [translations/ko/00-course-setup/README.md](translations/ko/00-course-setup/README.md)
- [translations/pl/00-course-setup/README.md](translations/pl/00-course-setup/README.md)

</details>



This page provides step-by-step instructions for setting up your development environment to work with the AI Agents for Beginners course. You will learn how to install necessary dependencies, configure environment variables, and prepare your system to run the code examples.

Sources: [requirements.txt](), [.env.example](), [.devcontainer/devcontainer.json]()

## Prerequisites

Before beginning, ensure you have the following:

- **Python 3.12 or higher**: Required for the core logic and framework compatibility [translations/ja/00-course-setup/README.md:96-97]().
- **.NET 10 or higher**: Required for the .NET-specific agent samples [translations/ja/00-course-setup/README.md:119-123]().
- **Azure CLI**: Essential for authentication via `AzureCliCredential` [translations/ja/00-course-setup/README.md:125-125]().
- **Azure AI Foundry Project**: A project with a deployed model (e.g., `gpt-4o`) [translations/ja/00-course-setup/README.md:147-154]().
- **GitHub Account**: To access LLMs via GitHub Models marketplace [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:59-63]().

Sources: [translations/ja/00-course-setup/README.md:94-127](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:57-64]()

## Development Environment Options

### Environment Setup Diagram

```mermaid
flowchart TD
    subgraph "Development_Context"
        DC["devcontainer.json"]
        DF["Dockerfile"]
    end

    subgraph "Local_Setup"
        VENV["python -m venv venv"]
        REQ["requirements.txt"]
    end

    subgraph "Authentication_Methods"
        AZ_CLI["az login"]
        GH_PAT["GITHUB_TOKEN"]
    end

    DC --> DF
    DF --> REQ
    VENV --> REQ
    
    REQ -->|"Imports"| MAF["agent-framework"]
    REQ -->|"Imports"| SK["semantic-kernel"]
    
    AZ_CLI -->|"Provides"| ACC["AzureCliCredential"]
    GH_PAT -->|"Provides"| GHM["GitHub Models Access"]
    
    ACC -->|"Used by"| FCC["FoundryChatClient"]
    GHM -->|"Used by"| SK_CONN["OpenAIChatCompletion"]
```

Sources: [.devcontainer/devcontainer.json:1-17](), [.devcontainer/Dockerfile:1-8](), [requirements.txt:1-10](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:101-105](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118-128]()

### Option 1: Local Python Environment

1. **Clone the repository**:
   ```bash
   git clone --depth 1 https://github.com/microsoft/ai-agents-for-beginners.git
   cd ai-agents-for-beginners
   ```
   *Note: A shallow clone is recommended to reduce download size [translations/ja/00-course-setup/README.md:25-33]().*

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [translations/ja/00-course-setup/README.md:101-118](), [translations/ja/00-course-setup/README.md:133-135]()

### Option 2: Development Container

The repository provides a pre-configured environment using the `mcr.microsoft.com/devcontainers/python:3.12` image [.devcontainer/Dockerfile:1-1]().

1. **Features**: The container includes `azure-cli`, `node lts`, and `dotnet 10.0` [.devcontainer/devcontainer.json:4-10]().
2. **Extensions**: VS Code is automatically configured with `ms-python.python`, `ms-toolsai.jupyter`, and `ms-dotnettools.dotnet-interactive-vscode` [.devcontainer/devcontainer.json:23-27]().
3. **Automated Setup**: On creation, it runs `pip install -r requirements.txt` [.devcontainer/devcontainer.json:16-16]().

Sources: [.devcontainer/devcontainer.json:1-30](), [.devcontainer/Dockerfile:1-8]()

## Required Dependencies

Key libraries used throughout the course:

| Category | Package | Purpose |
|----------|---------|---------|
| **Frameworks** | `agent-framework` | Microsoft Agent Framework (MAF) [requirements.txt:8-8]() |
| | `semantic-kernel` | Enterprise AI orchestration [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:20-20]() |
| **Azure** | `azure-ai-projects` | Azure AI Foundry integration [requirements.txt:3-3]() |
| | `azure-ai-inference` | Unified AI model access [requirements.txt:2-2]() |
| **Identity** | `azure-identity` | Secure credential management [requirements.txt:4-4]() |
| **Utilities** | `python-dotenv` | Configuration management [requirements.txt:24-24]() |
| **Security** | `pynacl`, `jcs` | Cryptographic receipts for auditing [requirements.txt:28-29]() |

Sources: [requirements.txt:1-30]()

## Configuration and Authentication

### Authentication Data Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as Azure CLI
    participant App as Agent Application
    participant Entra as Entra ID / Azure AI
    
    Dev->>CLI: az login
    App->>App: load_dotenv()
    App->>App: AzureCliCredential()
    App->>Entra: Request Token
    Entra-->>App: Access Token
    App->>Entra: Call FoundryChatClient (with Token)
```

Sources: [translations/ja/00-course-setup/README.md:166-181](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:56-59](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:101-105]()

### Setting up Environment Variables

1. **Initialize .env**:
   Copy `.env.example` to `.env` [.env.example:1-26]().

2. **Azure AI Foundry (Standard Lessons)**:
   - `AZURE_AI_PROJECT_ENDPOINT`: Found in the Project Overview [.env.example:3-3]().
   - `AZURE_AI_MODEL_DEPLOYMENT_NAME`: The name of your deployed model (e.g., `gpt-4o`) [.env.example:6-6]().

3. **GitHub Models (Lesson 06 & 08)**:
   - `GITHUB_TOKEN`: Your Personal Access Token [.env.example:13-13]().
   - `GITHUB_ENDPOINT`: `https://models.github.ai/inference` [.env.example:14-14]().

4. **Azure AI Search (Lesson 05 - RAG)**:
   - `AZURE_SEARCH_SERVICE_ENDPOINT` and `AZURE_SEARCH_API_KEY` [.env.example:9-10]().

Sources: [.env.example:1-26](), [translations/ja/00-course-setup/README.md:194-219]()

### Azure Keyless Authentication

The course emphasizes security by using **Keyless Connections** via `AzureCliCredential` [translations/ja/00-course-setup/README.md:192-192]().

1. **Login**: Run `az login` in your terminal [translations/ja/00-course-setup/README.md:174-176]().
2. **Implementation**:
   ```python
   from azure.identity import AzureCliCredential
   from agent_framework.foundry import FoundryChatClient
   
   provider = FoundryChatClient(
       project_endpoint=os.getenv("AZURE_AI_PROJECT_ENDPOINT"),
       model=os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME"),
       credential=AzureCliCredential()
   )
   ```
   [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:101-105]()

Sources: [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:56-105](), [translations/ja/00-course-setup/README.md:166-192]()

## Verifying Your Setup

To verify the installation, you can run a simple completion test using the `ChatCompletionsClient` from the Azure AI Inference SDK:

```python
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential
import os

client = ChatCompletionsClient(
    endpoint="https://models.github.ai/inference",
    credential=AzureKeyCredential(os.environ["GITHUB_TOKEN"]),
)
```
[06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:29-35]()

Sources: [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:9-35]()

## Next Steps

After completing your environment setup, proceed to **Section 2: AI Agent Fundamentals** to understand the architectural building blocks of agentic systems.

---

# Page: AI Agent Fundamentals

# AI Agent Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/README.md](09-metacognition/README.md)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [README.md](README.md)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>



This document provides a technical introduction to AI Agent fundamentals, covering core system components, architectural patterns, agent taxonomies, and the decision criteria for selecting agentic vs. traditional application architectures.

## What are AI Agents?

AI Agents are **systems** that enable **Large Language Models (LLMs)** to **perform actions** by extending their capabilities with **access to tools** and **knowledge** [01-intro-to-ai-agents/README.md:35-39](). Unlike traditional AI applications that generate text in isolation, agents perceive their environment, reason through tasks, and execute functions to achieve specific goals [02-explore-agentic-frameworks/README.md:43-49]().

### Core System Components

Every agentic system is composed of three primary pieces that bridge the gap between reasoning and action:

1.  **Environment**: The space the agent works in (e.g., a travel booking platform, a database, or a local file system) [01-intro-to-ai-agents/README.md:44]().
2.  **Sensors**: How the agent reads the current state of its environment. In code, these are often data retrieval functions like `search_flights()` or `get_hotel_availability()` [01-intro-to-ai-agents/README.md:45]().
3.  **Actuators**: How the agent takes action to modify the environment, such as `book_flight()` or `cancel_reservation()` [01-intro-to-ai-agents/README.md:46]().

**Bridging Natural Language to Code Entity Space**

The following diagram maps high-level agent concepts to specific code constructs used in the **Microsoft Agent Framework** and **Semantic Kernel**.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent: 'Book a flight to NYC'"]
        Persona["Agent Persona: 'Helpful Travel Assistant'"]
    end

    subgraph "Code Entity Space"
        direction TB
        AgentInstance["Agent Instance<br/>(AIAgent / ChatCompletionAgent)"]
        Instructions["Instructions<br/>(System Prompt)"]
        Tools["Tools / Plugins<br/>(@kernel_function / [Description])"]
        State["State Management<br/>(ChatHistory / ChatHistoryAgentThread)"]
        Provider["Provider<br/>(AzureAIProjectAgentProvider)"]
    end

    UserIntent -- "Parsed by" --> AgentInstance
    Persona -- "Defined in" --> Instructions
    AgentInstance -- "Uses" --> Instructions
    AgentInstance -- "Invokes" --> Tools
    AgentInstance -- "Maintains" --> State
    Provider -- "Creates" --> AgentInstance

    style AgentInstance stroke-width:2px
    style Tools stroke-width:2px
```
Sources:  
[01-intro-to-ai-agents/README.md:43-57]()  
[02-explore-agentic-frameworks/README.md:86-92]()  
[02-explore-agentic-frameworks/README.md:67-78]()

---

## Types of AI Agents

Agents are classified by their complexity and decision-making logic. The repository demonstrates these through various implementations:

| **Agent Type** | **Description** | **Codebase Example** |
| :--- | :--- | :--- |
| **Simple Reflex** | Follows hard-coded rules; no memory or planning. | A script forwarding complaint emails based on keywords [01-intro-to-ai-agents/README.md:66](). |
| **Goal-Based** | Breaks down a goal into a sequence of steps. | `TravelPlan` Pydantic model decomposing a trip into subtasks [07-planning-design/README.md:79-83](). |
| **Utility-Based** | Weighs tradeoffs to find the *best* solution (e.g., cost vs. convenience). | Optimization logic in multi-agent flight/hotel selection [01-intro-to-ai-agents/README.md:69](). |
| **Learning** | Improves behavior over time based on feedback loops. | Metacognition agents that adjust future recommendations based on past errors [09-metacognition/README.md:86-90](). |
| **Hierarchical** | A high-level agent delegates subtasks to specialized agents. | A `GroupChatManager` orchestrating `FlightBooking` and `HotelBooking` agents [07-planning-design/README.md:118-120](). |
| **Multi-Agent (MAS)** | Independent agents collaborating or competing. | Collaborative filtering patterns where agents share trip dates to ensure consistency [08-multi-agent/README.md:58-60](). |

Sources:  
[01-intro-to-ai-agents/README.md:60-72]()  
[07-planning-design/README.md:65-83]()  
[08-multi-agent/README.md:47-51]()

---

## Agentic Logic Flow: From Intent to Action

The execution flow of an agent differs from traditional linear programming. It relies on a "Maker-Checker" or "Reasoning Loop" where the LLM decides the next step dynamically.

**Data Flow: Intent to Tool Execution**

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "AIAgent (Microsoft Agent Framework)"
    participant LLM as "LLM (gpt-4o via AzureAIProjectAgentProvider)"
    participant T as "Tool (e.g., book_flight function)"

    U->>A: "I want to go to NYC on Jan 1"
    A->>LLM: Send Input + Tool Schemas (@kernel_function)
    Note over LLM: LLM identifies intent and <br/> selects appropriate tool schema
    LLM-->>A: Return Tool Call (name: "book_flight", args: {"location": "NYC", "date": "Jan 1"})
    A->>T: Execute book_flight(location="NYC", date="Jan 1")
    T-->>A: Return "Travel was booked to NYC on Jan 1"
    A->>LLM: Send Tool Output for Final Synthesis
    LLM-->>A: Return Natural Language Confirmation
    A->>U: "Your flight to NYC has been successfully booked!"
```
Sources:  
[02-explore-agentic-frameworks/README.md:80-96]()  
[04-tool-use/README.md:59-68]()  
[04-tool-use/README.md:87-88]()

---

## When to Use AI Agents vs. Traditional Applications

Choosing an agentic architecture introduces latency and cost, so it should be reserved for specific scenarios:

### Use AI Agents When:
*   **Open-Ended Problems**: The steps to solve a problem cannot be pre-programmed or follow a static flowchart [01-intro-to-ai-agents/README.md:82]().
*   **Multi-Step Reasoning**: Tasks require using tools across several turns where the output of one step informs the input of the next [01-intro-to-ai-agents/README.md:83]().
*   **Dynamic Adaptation**: The system needs to adjust to changing environments or user preferences in real-time [01-intro-to-ai-agents/README.md:84]().
*   **Diverse Expertise**: The task requires combining specialized knowledge from different domains (e.g., navigation, diagnostics, and communication) [08-multi-agent/README.md:37-39]().

### Use Traditional Applications When:
*   **Deterministic Workflows**: The process is a fixed A -> B -> C sequence.
*   **High-Speed Requirements**: Millisecond response times are required (LLM inference is slow).
*   **Strict Consistency**: The exact same input must always produce the exact same output without variation.

Sources:  
[01-intro-to-ai-agents/README.md:76-86]()  
[08-multi-agent/README.md:33-40]()

---

## Fundamental Building Blocks

### 1. Tool Schemas
Detailed JSON definitions including function names, parameters, and descriptions. These enable the LLM to understand what tools are available and how to construct valid requests [04-tool-use/README.md:45-46](). In the Python implementation, this is often handled via Pydantic models or the `@kernel_function` decorator [07-planning-design/README.md:54-63]().

### 2. Planning and Decomposition
Large tasks are split into manageable subtasks. A `Planner Agent` generates a structured plan (often in JSON) which is then routed to specialized agents [07-planning-design/README.md:34-45]().

### 3. State and Memory
Agents maintain context across turns. This includes **Short-term memory** (current conversation history) and **Long-term memory** (user preferences, past interactions, or external databases) [01-intro-to-ai-agents/README.md:56-57]().

### 4. Metacognition (Self-Correction)
The agent evaluates its own performance. If a tool call fails or a query is malformed, the agent can rewrite the query or choose a different retrieval method autonomously [05-agentic-rag/README.md:33-36]().

Sources:  
[04-tool-use/README.md:41-56]()  
[07-planning-design/README.md:112-120]()  
[09-metacognition/README.md:28-36]()

---

# Page: AI Agent Frameworks

# AI Agent Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [global.json](global.json)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This page provides a high-level comparison of the four major AI agent frameworks covered in the course. These frameworks provide the abstractions and tools necessary to simplify the creation, deployment, and management of complex AI systems [02-explore-agentic-frameworks/README.md:7-9]().

## Framework Overview

The course focuses on four primary frameworks, each optimized for different developer needs and architectural requirements. These range from research-focused multi-agent systems to enterprise-grade cloud services [02-explore-agentic-frameworks/README.md:17-19]().

### Framework Capabilities Comparison

```mermaid
graph TB
    subgraph "AI Agent Frameworks"
        direction TB
        AutoGen["AutoGen Framework"]
        SK["Semantic Kernel"]
        AAAS["Azure AI Agent Service"]
        MAF["Microsoft Agent Framework"]
    end

    subgraph "Core Capabilities"
        direction TB
        MultiAgent["Multi-agent systems"]
        Tools["Tool integration"]
        Memory["Context management"]
        LLM["LLM orchestration"]
        Security["Enterprise security"]
        Workflows["Workflow orchestration"]
    end

    AutoGen --> MultiAgent
    AutoGen --> Tools
    SK --> Tools
    SK --> Memory
    SK --> LLM
    AAAS --> Security
    AAAS --> Tools
    AAAS --> LLM
    MAF --> Workflows
    MAF --> MultiAgent
    MAF --> Tools

    subgraph "Primary Use Cases"
        direction TB
        Research["Research & Experimentation"]
        Enterprise["Production SDK"]
        Cloud["Managed Service"]
        DotNet[".NET-focused Development"]
    end

    AutoGen --> Research
    SK --> Enterprise
    AAAS --> Cloud
    MAF --> DotNet
```
Sources: [02-explore-agentic-frameworks/README.md:30-49](), [README.md:68-76]()

---

## [AutoGen Framework](#3.1)
AutoGen is an open-source framework from Microsoft Research designed for building event-driven, distributed multi-agent applications. It excels in scenarios requiring complex collaboration between multiple specialized agents [02-explore-agentic-frameworks/README.md:280-285]().

- **Architecture**: Based on the Actor Model of concurrent computation where agents communicate via asynchronous message passing [02-explore-agentic-frameworks/README.md:300-303]().
- **Key Entities**: `AssistantAgent` for task execution and `UserProxyAgent` for human-in-the-loop interaction.
- **Best For**: Research, code generation, and democratic multi-agent group chats.

For details, see [AutoGen Framework](#3.1).

---

## [Semantic Kernel Framework](#3.2)
Semantic Kernel is an enterprise-ready AI orchestration SDK that integrates LLMs with conventional programming languages. It uses a "Kernel" to manage plugins, memory, and AI connectors [02-explore-agentic-frameworks/README.md:397-402]().

- **Architecture**: Centered around the `Kernel` object which acts as the central hub for services and plugins.
- **Key Entities**: `ChatCompletionAgent` for agentic behavior and the `@kernel_function` decorator for defining tool logic [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47-50]().
- **Best For**: Integrating AI into existing enterprise applications and modular plugin development.

For details, see [Semantic Kernel Framework](#3.2).

---

## [Azure AI Agent Service](#3.3)
Azure AI Agent Service is a managed cloud platform (part of Azure AI Foundry) designed for building, deploying, and scaling high-quality AI agents [02-explore-agentic-frameworks/README.md:554-560]().

- **Architecture**: A managed service that handles state, security, and tool execution (like Code Interpreter or Bing Search) on the server side.
- **Key Entities**: `AzureAIProjectAgentProvider` for authentication and agent management [02-explore-agentic-frameworks/README.md:67-76]().
- **Best For**: Enterprise-grade security, managed infrastructure, and rapid deployment within the Azure ecosystem.

For details, see [Azure AI Agent Service](#3.3).

---

## [Microsoft Agent Framework](#3.4)
The Microsoft Agent Framework (MAF) is a .NET-focused framework (with Python support) designed for building production-ready agents that require strict workflow orchestration [README.md:74-75]().

- **Architecture**: Focuses on `WorkflowBuilder` patterns (sequential, concurrent, or conditional) and stateful execution [07-planning-design/README.md:110-120]().
- **Key Entities**: `AgentExecutor` for running tasks and a middleware system for intercepting agent actions.
- **Best For**: Complex, multi-step business processes and .NET enterprise environments.

For details, see [Microsoft Agent Framework](#3.4).

---

## Framework Selection Guide

### Bridging Natural Language to Code
The following diagram maps high-level agent requirements to the specific code entities used across frameworks to implement them.

```mermaid
graph LR
    subgraph "Natural Language Requirement"
        R1["'I need multiple agents talking'"]
        R2["'I need to call a specific function'"]
        R3["'I need a managed cloud thread'"]
        R4["'I need a structured workflow'"]
    end

    subgraph "Code Entity Space"
        E1["AutoGen: GroupChatManager"]
        E2["SK: @kernel_function"]
        E3["Azure: project_client.agents.create_thread()"]
        E4["MAF: WorkflowBuilder()"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
```
Sources: [02-explore-agentic-frameworks/README.md:679-685](), [07-planning-design/README.md:84-108](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:96-97]()

### Comparison Table

| Feature | AutoGen | Semantic Kernel | Azure AI Agent Service | Microsoft Agent Framework |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Language** | Python | C# / Python | Language Agnostic (REST/SDK) | .NET / Python |
| **Tool Calling** | `FunctionTool` | `@kernel_function` | `ToolSet` / Managed Tools | `@executor` / `ai_function` |
| **State Management** | Local/Distributed | `ChatHistory` | Managed `Thread` | `WorkflowContext` |
| **Deployment** | Self-hosted | Self-hosted | Azure Managed | Self-hosted / Azure |

Sources: [02-explore-agentic-frameworks/README.md:703-733](), [07-planning-design/README.md:152-160](), [00-course-setup/README.md:87-93]()

### Decision Tree for Selection

```mermaid
graph TD
    A["Start Project"] --> B{"Managed or Self-Hosted?"}
    B -- "Managed" --> C["Azure AI Agent Service"]
    B -- "Self-Hosted" --> D{"Primary Language?"}
    D -- ".NET" --> E["Microsoft Agent Framework"]
    D -- "Python" --> F{"Multi-Agent Focus?"}
    F -- "High (Actor Model)" --> G["AutoGen"]
    F -- "General Orchestration" --> H["Semantic Kernel"]
```
Sources: [02-explore-agentic-frameworks/README.md:708-725](), [README.md:68-77]()

---

# Page: AutoGen Framework

# AutoGen Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/README.md](09-metacognition/README.md)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [README.md](README.md)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>



AutoGen is an open-source framework developed by Microsoft Research's AI Frontiers Lab that focuses on building event-driven, distributed agentic applications. It provides developers with tools to create systems with multiple Large Language Models (LLMs), tools, and advanced multi-agent design patterns. This page covers the AutoGen framework architecture, components, and usage patterns within the AI Agents for Beginners course.

For information about other AI agent frameworks covered in this course, see [Semantic Kernel Framework](./3.2) and [Azure AI Agent Service](./3.3).

## Core Architecture

AutoGen is built around the actor model, where agents are autonomous entities that can perceive their environment, make decisions, and take actions to achieve specific goals. The framework enables asynchronous communication between agents, allowing them to work independently and in parallel.

```mermaid
flowchart TD
    subgraph "AutoGen Framework Architecture"
        AG["AgentRuntime"] --> RTE["RuntimeEnvironment"]
        RTE --> ST["Standalone\nRuntime"]
        RTE --> DT["Distributed\nRuntime"]
        
        AG --> COMMS["Communication"]
        COMMS --> MSG["Message System"]
        COMMS --> PROTO["Communication\nProtocols"]
        
        AG --> AGENTS["Agents"]
        AGENTS --> AA["AssistantAgent"]
        AGENTS --> UPA["UserProxyAgent"]
        AGENTS --> CA["Custom Agents"]
        
        AGENTS --> TOOLS["Tools"]
        TOOLS --> FT["FunctionTool"]
        
        AG --> TEAMS["Teams"]
        TEAMS --> GC["GroupChat"]
        TEAMS --> RR["RoundRobinGroupChat"]
    end
```

Sources: [02-explore-agentic-frameworks/README.md:278-404](), [01-intro-to-ai-agents/README.md:108-116]()

## Key Components

### Agents

In AutoGen, agents are the core building blocks of the system. An agent is a software entity that:

1.  **Communicates via messages** - Agents exchange information through synchronous or asynchronous messages [02-explore-agentic-frameworks/README.md:45-48]().
2.  **Maintains its own state** - Each agent has internal state that can be modified by incoming messages [08-multi-agent/README.md:60-61]().
3.  **Performs actions** - Agents respond to messages by updating state, sending new messages, executing code, or making API calls [01-intro-to-ai-agents/README.md:52-53]().

The framework provides several built-in agent types:

*   **AssistantAgent**: An AI-powered agent that uses an LLM to generate responses [02-explore-agentic-frameworks/README.md:61-66]().
*   **UserProxyAgent**: An agent that can interact with humans or simulate user behavior [08-multi-agent/README.md:63-64]().
*   **Custom agents**: Developers can create specialized agents by extending base agent classes.

```mermaid
classDiagram
    class Agent {
        +id: AgentId
        +on_messages(messages, cancellation_token) Task
        +handle_message(message, context) Task
    }
    
    class AssistantAgent {
        +model_client: ModelClient
        +tools: List[Tool]
        +system_message: str
        +on_messages(messages, cancellation_token) Task
    }
    
    class UserProxyAgent {
        +input_func: Callable
        +on_messages(messages, cancellation_token) Task
    }
    
    Agent <|-- AssistantAgent
    Agent <|-- UserProxyAgent
```

Sources: [02-explore-agentic-frameworks/README.md:290-326](), [01-intro-to-ai-agents/README.md:43-47]()

### Example Agent Creation

To create an agent using the Microsoft Agent Framework patterns supported in the course, you define its role, instructions, and tools.

```python
# Conceptual pattern for agent creation
agent = await provider.create_agent(
    name="travel_agent",
    instructions="Help the user book travel. Use the book_flight tool when ready.",
    tools=[book_flight],
)
```

Sources: [02-explore-agentic-frameworks/README.md:87-92]()

### Multi-Agent Systems

AutoGen's strength is its support for building multi-agent systems where agents with different roles collaborate. This involves:

*   **Specialization**: Each agent handles a specific task (e.g., FlightBooking vs. HotelBooking) [08-multi-agent/README.md:44-45]().
*   **Coordination**: Agents share information about user preferences and constraints [08-multi-agent/README.md:58-59]().
*   **Scalability**: Adding more agents rather than overloading a single one [08-multi-agent/README.md:45-46]().

```mermaid
sequenceDiagram
    participant User
    participant FrontDesk as "FrontDesk Agent"
    participant Concierge as "Concierge Agent"
    
    User->>FrontDesk: Request travel recommendation
    FrontDesk->>Concierge: Provide initial recommendation
    Concierge->>FrontDesk: Provide feedback on recommendation
    FrontDesk->>Concierge: Refine recommendation
    Concierge->>FrontDesk: Approve or provide additional feedback
    FrontDesk->>User: Final approved recommendation
```

Sources: [08-multi-agent/README.md:42-52](), [08-multi-agent/README.md:58-64]()

### Teams and Group Chats

Orchestration is handled through team structures:

*   **RoundRobinGroupChat**: Organizes agents to take turns in a conversation.
*   **Termination conditions**: Logic to end the conversation (e.g., when a specific approval keyword is found) [06-building-trustworthy-agents/README.md:130-131]().
*   **Task assignment**: Distributing work among specialized agents [07-planning-design/README.md:36-44]().

Sources: [08-multi-agent/README.md:62-63](), [07-planning-design/README.md:112-119]()

### Runtime Environments

AutoGen supports flexible execution models:

1.  **Standalone Runtime**: For single-process applications where agents run in the same process.
2.  **Distributed Runtime**: For multi-process applications where agents may run across different machines or services [02-explore-agentic-frameworks/README.md:391-404]().

```mermaid
flowchart LR
    subgraph "Standalone Runtime"
        A1["Agent 1"] <--> AR1["Agent Runtime"]
        A2["Agent 2"] <--> AR1
        A3["Agent 3"] <--> AR1
    end
    
    subgraph "Distributed Runtime"
        B1["Agent 1\n(Process 1)"] <--> DR["Distributed\nAgent Runtime"]
        B2["Agent 2\n(Process 2)"] <--> DR
        B3["Agent 3\n(Process 3)"] <--> DR
    end
```

Sources: [02-explore-agentic-frameworks/README.md:391-404]()

## Tools and Function Calling

AutoGen agents interact with the world via tools:

*   **Function/Tool Schemas**: Definitions including name, purpose, and parameters [04-tool-use/README.md:45-46]().
*   **Function Execution Logic**: Invoking code based on model-generated calls [04-tool-use/README.md:29-30]().
*   **Tool Integration Framework**: Infrastructure connecting the agent to external APIs or local functions [04-tool-use/README.md:51-52]().

```python
# Tool definition example
def book_flight(date: str, location: str) -> str:
    """Book travel given location and date."""
    return f"Travel was booked to {location} on {date}"
```

Sources: [02-explore-agentic-frameworks/README.md:81-83](), [04-tool-use/README.md:84-110]()

## Model Integration

AutoGen integrates with various LLM providers through model clients. In the context of this course, `AzureAIProjectAgentProvider` and `AzureCliCredential` are used to manage authentication and model access without manual API keys [00-course-setup/README.md:89-92, 168-169]().

```mermaid
flowchart TD
    subgraph "Model Integration Space"
        ACP["AzureAIProjectAgentProvider"] --> ACC["AzureCliCredential"]
        ACC --> CLI["Azure CLI Auth"]
        ACP --> AM["Azure AI Foundry Models"]
    end
```

Sources: [00-course-setup/README.md:147-169](), [02-explore-agentic-frameworks/README.md:87-88]()

## Usage Workflow

The typical workflow involves defining the environment, sensors (data retrieval), and actuators (tools).

```mermaid
flowchart TD
    S["Define Goal\n(Planning)"] --> M["Select Agents\n(Orchestration)"]
    M --> A["Execute Tasks\n(Tools)"]
    A --> T["Evaluate Results\n(Metacognition)"]
    T --> E["Final Output"]
```

Sources: [07-planning-design/README.md:112-119](), [09-metacognition/README.md:63-75]()

## AutoGen vs Other Frameworks

| Feature | AutoGen | Semantic Kernel | Azure AI Agent Service |
| :--- | :--- | :--- | :--- |
| **Focus** | Event-driven multi-agent systems | Enterprise SDK for AI orchestration | Managed cloud service |
| **Core Concept** | Actor model & async comms | Kernel, Plugins, Connectors | Managed Threads & Tools |
| **Ideal Use Case** | Complex collaborative systems | Enterprise app integration | Scalable, managed production |

Sources: [02-explore-agentic-frameworks/README.md:696-732](), [01-intro-to-ai-agents/README.md:108-116]()

## Security Considerations

Trustworthy implementation requires:

*   **System Message Framework**: Meta-prompts to generate specific agent instructions [06-building-trustworthy-agents/README.md:37-41]().
*   **Input Validation**: Filtering dangerous prompts before processing [06-building-trustworthy-agents/README.md:130-131]().
*   **Human-in-the-Loop**: Requiring approval for sensitive operations like bookings [08-multi-agent/README.md:63-64]().

Sources: [06-building-trustworthy-agents/README.md:27-41](), [06-building-trustworthy-agents/README.md:130-131]()

## Conclusion

AutoGen provides a flexible, powerful framework for building AI agent systems, particularly excelling at complex multi-agent scenarios. It allows developers to create sophisticated agent networks that can collaborate on tasks, using its actor-based communication model and robust runtime environments.

For information on monitoring these systems in production, see [Observability and Evaluation](./7.1).

---

# Page: Semantic Kernel Framework

# Semantic Kernel Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [requirements.txt](requirements.txt)
- [translations/de/02-explore-agentic-frameworks/README.md](translations/de/02-explore-agentic-frameworks/README.md)
- [translations/de/05-agentic-rag/README.md](translations/de/05-agentic-rag/README.md)
- [translations/de/07-planning-design/README.md](translations/de/07-planning-design/README.md)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/README.md](translations/es/02-explore-agentic-frameworks/README.md)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/05-agentic-rag/README.md](translations/es/05-agentic-rag/README.md)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/07-planning-design/README.md](translations/es/07-planning-design/README.md)
- [translations/fr/02-explore-agentic-frameworks/README.md](translations/fr/02-explore-agentic-frameworks/README.md)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/07-planning-design/README.md](translations/fr/07-planning-design/README.md)
- [translations/ja/02-explore-agentic-frameworks/README.md](translations/ja/02-explore-agentic-frameworks/README.md)
- [translations/ja/07-planning-design/README.md](translations/ja/07-planning-design/README.md)
- [translations/ko/02-explore-agentic-frameworks/README.md](translations/ko/02-explore-agentic-frameworks/README.md)
- [translations/ko/05-agentic-rag/README.md](translations/ko/05-agentic-rag/README.md)
- [translations/ko/07-planning-design/README.md](translations/ko/07-planning-design/README.md)

</details>



Semantic Kernel is Microsoft's enterprise-ready AI orchestration SDK designed for building production-grade AI agents. It provides a structured approach to integrating Large Language Models (LLMs) with application code through plugins, memory management, and an extensible agent framework. This document focuses on the core components, architecture, and implementation patterns of Semantic Kernel.

For information about other Microsoft AI agent frameworks like AutoGen, see [AutoGen Framework](#3.1) and for cloud-based agent deployment, see [Azure AI Agent Service](#3.3).

## Core Architecture

The architecture of Semantic Kernel centers around the `Kernel` object that orchestrates interactions between AI models, plugins, and memory systems. It bridges the "Natural Language Space" of LLMs with the "Code Entity Space" of native Python/C# functions.

### Architecture Overview

```mermaid
graph TD
    subgraph "Semantic Kernel Architecture"
        Kernel["Kernel (Orchestrator)"]
        Kernel --> AIConnectors["AI Connectors"]
        Kernel --> PluginSystem["Plugin System"]
        Kernel --> MemorySystem["Memory System"]
        Kernel --> AgentFramework["Agent Framework"]
        
        subgraph "AI Connectors"
            AIConnectors --> OpenAI["OpenAIChatCompletion"]
            AIConnectors --> AzureOpenAI["AzureChatCompletion"]
            AIConnectors --> GitHubModels["GitHub Models (AsyncOpenAI)"]
        end
        
        subgraph "Plugin System"
            PluginSystem --> KernelFunctions["@kernel_function"]
            KernelFunctions --> PromptFunctions["KernelFunctionFromPrompt"]
            KernelFunctions --> NativeFunctions["DestinationsPlugin"]
        end
        
        subgraph "Memory System"
            MemorySystem --> VectorStores["Azure AI Search / ChromaDB"]
            MemorySystem --> EmbeddingGeneration["Embedding Generation"]
        end
        
        subgraph "Agent Framework"
            AgentFramework --> ChatCompletionAgent["ChatCompletionAgent"]
            AgentFramework --> AgentThread["ChatHistoryAgentThread"]
        end
    end
```

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47-51]()
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:125-128]()

## Key Components

### Kernel and AI Connectors

The `Kernel` is the central orchestration component. AI Connectors provide interfaces to external services like OpenAI or GitHub Models. In the provided samples, `OpenAIChatCompletion` is used to interface with GitHub Models via an `AsyncOpenAI` client [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:119-128]().

Example of initializing the AI service:

```python
# Create an AI Service for the agent
chat_completion_service = OpenAIChatCompletion(
    ai_model_id="gpt-4o-mini",
    async_client=client, # AsyncOpenAI client configured with GITHUB_TOKEN
)
```

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:119-128]()
- [.env.example:12-15]()

### Plugin System and @kernel_function

Plugins encapsulate functionality that can be invoked by LLMs. Semantic Kernel uses the `@kernel_function` decorator to expose native Python methods to the agent.

```mermaid
graph LR
    subgraph "Code Entity Space"
        PluginClass["class DestinationsPlugin"]
        Func["@kernel_function<br/>def get_random_destination()"]
    end
    
    subgraph "Natural Language Space"
        Desc["'Provides a random vacation destination.'"]
        Annotated["Annotated[str, 'Returns a random destination']"]
    end
    
    PluginClass --> Func
    Func --> Desc
    Func --> Annotated
```

Example implementation:
```python
class DestinationsPlugin:
    """A List of Random Destinations for a vacation."""

    @kernel_function(description="Provides a random vacation destination.")
    def get_random_destination(self) -> Annotated[str, "Returns a random vacation destination."]:
        # Implementation logic
        return random.choice(self.destinations)
```

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:76-110]()
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:50-50]()

### Agent Framework

The `ChatCompletionAgent` is the primary class for building agents. It combines a service, plugins, and instructions. Conversation state is managed via `ChatHistoryAgentThread` [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47-47]().

```python
agent = ChatCompletionAgent(
    service=chat_completion_service, 
    plugins=[DestinationsPlugin()],
    name="TravelAgent",
    instructions="You are a helpful AI Agent that can help plan vacations...",
)
```

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:148-154]()

## Function Calling and Streaming

Semantic Kernel supports streaming execution via `agent.invoke_stream()`. This returns a generator of content items, allowing real-time processing of text and function calls.

### Execution Data Flow

```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant Agent as "ChatCompletionAgent"
    participant Thread as "ChatHistoryAgentThread"
    participant Plugin as "DestinationsPlugin"
    
    App->>Agent: invoke_stream(messages="Plan a trip", thread=thread)
    Agent->>Thread: Retrieve history
    Agent->>Plugin: Execute @kernel_function (if triggered)
    Plugin-->>Agent: Return FunctionResultContent
    Agent-->>App: Yield StreamingTextContent
    Agent-->>App: Yield FunctionCallContent
```

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:198-201]()
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:49-49]()

## Implementation Patterns

### Basic Agent Invocation
The standard pattern involves iterating over the stream and handling different content types:

1. **`StreamingTextContent`**: Partial text updates for the UI [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:49-49]().
2. **`FunctionCallContent`**: Metadata about a tool the LLM wants to run [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:49-49]().
3. **`FunctionResultContent`**: The output of a native tool execution [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:49-49]().

### Comparison with Microsoft Agent Framework (MAF)
While Semantic Kernel is an orchestration SDK, the repository also references the **Microsoft Agent Framework (MAF)**, which provides a higher-level abstraction using `FoundryChatClient` and the `@tool` decorator [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:55-56]().

| Feature | Semantic Kernel | Microsoft Agent Framework (MAF) |
|---------|-----------------|---------------------------------|
| Tool Decorator | `@kernel_function` | `@tool` |
| Client | `OpenAIChatCompletion` | `FoundryChatClient` |
| Session | `ChatHistoryAgentThread` | `AgentSession` |
| Provider | Manual Setup | `AzureAIProjectAgentProvider` |

Sources:
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47-50]()
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:10-17]()
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:130-134]()

---

# Page: Azure AI Agent Service

# Azure AI Agent Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



## Purpose and Scope

Azure AI Agent Service is a fully managed platform for developing, deploying, and scaling AI agents without managing underlying compute and storage resources. Introduced at Microsoft Ignite 2024, it provides enterprise-grade security, built-in tools, and automatic tool orchestration for production AI agent applications. This document covers the service's architecture, core concepts, built-in tools, and integration patterns with Azure AI Foundry.

For information about building agents with open-source frameworks, see [Semantic Kernel Framework](#3.2) and [AutoGen Framework](#3.1). For .NET-focused workflow orchestration, see [Microsoft Agent Framework](#3.4).

---

## Core Concepts

Azure AI Agent Service is built around three fundamental abstractions: **Agents**, **Threads**, and **Messages**. These concepts enable stateful, multi-turn conversations with automatic tool invocation.

### Agent Definition

An **Agent** represents a configured AI assistant with:
- A specific language model (e.g., `gpt-4o`, `gpt-4o-mini`)
- System instructions defining behavior
- A set of available tools (functions, search, code execution)
- Tool resources (file stores, vector stores)

Agents are created through the `AIProjectClient` and stored in Azure AI Foundry, allowing reuse across multiple conversations.

Sources: [02-explore-agentic-frameworks/README.md:554-693](), [01-intro-to-ai-agents/README.md:96-101]()

### Thread and Message Management

A **Thread** maintains conversation state for a single user interaction session. Threads store:
- Complete message history (user inputs, assistant responses, tool outputs)
- Context across multiple turns
- References to attached resources

**Messages** represent individual communication units within a thread, with roles:
- `user`: Input from the end user
- `assistant`: Generated responses from the agent
- `tool`: Results from tool executions

Sources: [02-explore-agentic-frameworks/README.md:670-688](), [04-tool-use/README.md:245-304]()

---

## Architecture and Integration

```mermaid
graph TB
    subgraph "Client Application"
        App["Application Code<br/>(Python/C#)"]
        AIProjectClient["AIProjectClient<br/>azure.ai.projects"]
    end
    
    subgraph "Azure AI Foundry"
        ProjectEndpoint["Project Endpoint<br/>PROJECT_ENDPOINT"]
        AgentService["Azure AI Agent Service"]
        ModelDeployment["Model Deployment<br/>(gpt-4o, gpt-4o-mini)"]
    end
    
    subgraph "Tool Integrations"
        BingSearch["Bing Search<br/>Web Grounding"]
        AISearch["Azure AI Search<br/>Vector/Hybrid Search"]
        CodeInterp["Code Interpreter<br/>Sandboxed Execution"]
        Functions["Azure Functions<br/>Custom APIs"]
    end
    
    subgraph "Authentication"
        DefaultCred["DefaultAzureCredential<br/>Keyless Auth"]
    end
    
    App --> AIProjectClient
    AIProjectClient --> ProjectEndpoint
    ProjectEndpoint --> AgentService
    AgentService --> ModelDeployment
    AgentService --> BingSearch
    AgentService --> AISearch
    AgentService --> CodeInterp
    AgentService --> Functions
    AIProjectClient --> DefaultCred
    DefaultCred --> ProjectEndpoint
```

**Azure AI Agent Service Architecture**

The service architecture follows a hub-and-spoke model where the `AIProjectClient` (Python) or `AzureAIProjectAgentProvider` (Microsoft Agent Framework) connects to an Azure AI Foundry project endpoint. Authentication uses `DefaultAzureCredential` or `AzureCliCredential`, supporting managed identities and Azure CLI credentials without hardcoded keys.

Sources: [00-course-setup/README.md:145-185](), [02-explore-agentic-frameworks/README.md:554-693](), [02-explore-agentic-frameworks/README.md:87-92]()

---

## Built-in Tools

Azure AI Agent Service provides server-side tool execution, eliminating the need for manual tool call parsing and invocation. Tools are categorized into **Knowledge Tools** and **Action Tools**.

### Knowledge Tools

Knowledge Tools retrieve and augment agent responses with external information:

| Tool | Purpose | Use Case |
|------|---------|----------|
| **Bing Search** | Web grounding with real-time data | Market research, current events, factual verification |
| **File Search** | Document retrieval from uploaded files | Q&A over company documents, policy lookup |
| **Azure AI Search** | Hybrid vector/keyword search | RAG over private knowledge bases |

### Action Tools

Action Tools enable agents to execute operations and generate outputs:

| Tool | Purpose | Use Case |
|------|---------|----------|
| **Code Interpreter** | Python code execution in sandbox | Data analysis, chart generation, calculations |
| **Function Calling** | User-defined function invocation | Custom business logic, API integration |
| **OpenAPI Tools** | REST API calls via OpenAPI specs | Third-party service integration |
| **Azure Functions** | Serverless function execution | Scalable custom operations |

Sources: [04-tool-use/README.md:256-267](), [02-explore-agentic-frameworks/README.md:554-693](), [05-agentic-rag/README.md:51-54]()

### Automatic Tool Calling

Unlike manual function calling patterns, Azure AI Agent Service handles tool orchestration server-side:

1. Agent analyzes user message and determines required tools based on tool schemas.
2. Service automatically executes tool calls.
3. Service passes tool results back to the agent.
4. Agent synthesizes final response.

This eliminates the request/response loop required when using LLM APIs directly.

Sources: [04-tool-use/README.md:249-253](), [04-tool-use/README.md:59-68]()

---

## Authentication and Setup

```mermaid
graph LR
    subgraph "Local Environment"
        EnvFile[".env file<br/>PROJECT_ENDPOINT"]
        AzureCLI["az login<br/>Azure CLI"]
    end
    
    subgraph "Application"
        LoadEnv["load_dotenv()"]
        GetEndpoint["os.environ['PROJECT_ENDPOINT']"]
        CreateCred["AzureCliCredential()"]
        CreateClient["AIProjectClient(endpoint, credential)"]
    end
    
    subgraph "Azure"
        Foundry["Azure AI Foundry<br/>Project"]
        Agents["Agents API"]
    end
    
    EnvFile --> LoadEnv
    LoadEnv --> GetEndpoint
    AzureCLI --> CreateCred
    GetEndpoint --> CreateClient
    CreateCred --> CreateClient
    CreateClient --> Foundry
    Foundry --> Agents
```

**Azure AI Agent Service Authentication Flow**

### Prerequisites

- Azure Subscription with access to Microsoft Foundry.
- Azure AI Foundry project with a deployed model (e.g., `gpt-4o`).
- Project connection string and Model Deployment Name from the Foundry portal Overview page.
- Azure CLI installed and signed in via `az login`.

Sources: [00-course-setup/README.md:145-185](), [00-course-setup/README.md:125-128]()

---

## Usage Patterns

### Agent Creation Pattern

```mermaid
graph TB
    InitClient["project_client = AIProjectClient.from_connection_string()"]
    DefineTools["toolset = ToolSet()<br/>toolset.add(CodeInterpreterTool())"]
    CreateAgent["agent = project_client.agents.create_agent()"]
    CreateThread["thread = project_client.agents.threads.create()"]
    SendMessage["message = project_client.agents.messages.create()"]
    RunAgent["run = project_client.agents.runs.create_and_process()"]
    GetMessages["messages = project_client.agents.list_messages()"]
    
    InitClient --> DefineTools
    DefineTools --> CreateAgent
    CreateAgent --> CreateThread
    CreateThread --> SendMessage
    SendMessage --> RunAgent
    RunAgent --> GetMessages
```

**Agent Lifecycle in Azure AI Agent Service**

The typical agent interaction follows this pattern:

**1. Initialize Project Client**

```python
from azure.ai.projects import AIProjectClient
from azure.identity import AzureCliCredential

project_client = AIProjectClient(
    endpoint=os.environ["PROJECT_ENDPOINT"],
    credential=AzureCliCredential(),
)
```

Sources: [02-explore-agentic-frameworks/README.md:656-665](), [00-course-setup/README.md:166-175]()

**2. Configure Tools**

```python
from azure.ai.projects.models import ToolSet, CodeInterpreterTool

code_interpreter = CodeInterpreterTool()
toolset = ToolSet()
toolset.add(code_interpreter)
```

Sources: [04-tool-use/README.md:276-285]()

**3. Create Agent**

```python
agent = project_client.agents.create_agent(
    model="gpt-4o-mini",
    name="my-agent",
    instructions="You are a helpful agent",
    toolset=toolset
)
```

Sources: [02-explore-agentic-frameworks/README.md:656-665]()

**4. Create Thread and Send Message**

```python
thread = project_client.agents.threads.create()

message = project_client.agents.messages.create(
    thread_id=thread.id,
    role="user",
    content="Generate a bar chart showing company sales data"
)
```

Sources: [02-explore-agentic-frameworks/README.md:672-678]()

**5. Execute Run**

```python
run = project_client.agents.runs.create_and_process(
    thread_id=thread.id,
    agent_id=agent.id
)
```

Sources: [02-explore-agentic-frameworks/README.md:680-681]()

**6. Retrieve Results**

```python
messages = project_client.agents.list_messages(thread_id=thread.id)

for message in messages:
    print(f"{message.role}: {message.content}")
```

Sources: [02-explore-agentic-frameworks/README.md:684-685]()

---

## Multi-Tool Integration Example

```mermaid
graph TB
    UserQuery["User: 'Analyze sales data<br/>and create chart'"]
    
    subgraph "Agent Execution"
        Agent["Agent with Multiple Tools"]
        SelectTool1["Select: fetch_sales_data<br/>(FunctionTool)"]
        ExecuteTool1["Execute: SQL query"]
        SelectTool2["Select: CodeInterpreterTool"]
        ExecuteTool2["Execute: Python chart generation"]
    end
    
    subgraph "Tool Definitions"
        FuncTool["FunctionTool<br/>(fetch_sales_data)"]
        CodeTool["CodeInterpreterTool"]
    end
    
    Response["Assistant: Chart generated<br/>(file attachment)"]
    
    UserQuery --> Agent
    Agent --> SelectTool1
    SelectTool1 --> FuncTool
    FuncTool --> ExecuteTool1
    ExecuteTool1 --> SelectTool2
    SelectTool2 --> CodeTool
    CodeTool --> ExecuteTool2
    ExecuteTool2 --> Response
```

**Multi-Tool Orchestration in Azure AI Agent Service**

The service automatically chains multiple tools when needed. For example, in an Agentic RAG scenario, the agent may use `Azure AI Search` for retrieval and then `Code Interpreter` for processing.

```python
from azure.ai.projects.models import ToolSet, FunctionTool, CodeInterpreterTool

# Define custom function tool
fetch_data_function = FunctionTool(name="fetch_sales", func=my_database_query_func)

# Combine into toolset
toolset = ToolSet()
toolset.add(fetch_data_function)
toolset.add(CodeInterpreterTool())

# Agent automatically decides which tools to use and in what order
agent = project_client.agents.create_agent(
    model="gpt-4o",
    name="sales-analyst",
    instructions="Analyze sales data and create visualizations",
    toolset=toolset
)
```

Sources: [04-tool-use/README.md:276-304](), [05-agentic-rag/README.md:51-56]()

---

## Integration with Other Frameworks

Azure AI Agent Service is interoperable with AutoGen and Semantic Kernel, allowing hybrid architectures:

### With Microsoft Agent Framework (MAF)

MAF uses the `AzureAIProjectAgentProvider` to connect to the service. This allows MAF agents to leverage the managed infrastructure of Azure AI Agent Service while using MAF's orchestration patterns.

```python
from agent_framework.azure import AzureAIProjectAgentProvider
from azure.identity import AzureCliCredential

provider = AzureAIProjectAgentProvider(credential=AzureCliCredential())
agent = await provider.create_agent(
    name="travel_agent",
    instructions="Help the user book travel.",
    tools=[book_flight],
)
```

Sources: [02-explore-agentic-frameworks/README.md:87-92](), [02-explore-agentic-frameworks/README.md:61-66]()

---

## Advantages Over Direct LLM API Usage

| Capability | Azure AI Agent Service | Direct LLM API |
|------------|------------------------|----------------|
| **Tool Orchestration** | Automatic server-side | Manual parse/invoke loop |
| **State Management** | Thread persistence (managed) | Custom implementation required |
| **Tool Availability** | Bing, AI Search, Code Interpreter built-in | Must implement all tools |
| **File Handling** | Automatic attachment processing | Manual file management |
| **Security** | Enterprise-grade (Azure Identity) | Custom security implementation |

Sources: [04-tool-use/README.md:247-253](), [02-explore-agentic-frameworks/README.md:554-580]()

---

## Comparison with Other Frameworks

| Use Case | Recommended Framework |
|----------|----------------------|
| **Rapid prototyping, advanced multi-agent patterns** | AutoGen |
| **Enterprise Orchestration with custom plugins** | Semantic Kernel |
| **Managed deployment with built-in tools** | Azure AI Agent Service |
| **Complex .NET workflows and middleware** | Microsoft Agent Framework |

**When to use Azure AI Agent Service:**
- Enterprise applications requiring secure, scalable managed deployment.
- Applications leveraging Bing Search, Azure AI Search, or Code Interpreter without writing integration code.
- Scenarios where managed thread persistence is required.

Sources: [02-explore-agentic-frameworks/README.md:694-724]()

---

## Key Takeaways

1. **Managed Service**: Azure AI Agent Service eliminates infrastructure management for AI agents.
2. **Server-Side Tool Execution**: Automatic orchestration of tools like Bing Search and Code Interpreter.
3. **Thread Persistence**: Built-in conversation state management via the Threads API.
4. **Integration**: Seamlessly works with the Microsoft Agent Framework for orchestration.
5. **Security**: Leverages Azure Identity and Microsoft Foundry for enterprise-grade access control.

Sources: [02-explore-agentic-frameworks/README.md:554-724](), [04-tool-use/README.md:245-304]()

---

# Page: Microsoft Agent Framework

# Microsoft Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.cs](05-agentic-rag/code_samples/05-dotnet-agent-framework.cs)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb](05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.md](05-agentic-rag/code_samples/05-dotnet-agent-framework.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md)
- [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb)
- [14-microsoft-agent-framework/code-samples/14-concurrent.ipynb](14-microsoft-agent-framework/code-samples/14-concurrent.ipynb)
- [14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb](14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb)
- [14-microsoft-agent-framework/code-samples/14-handoff.ipynb](14-microsoft-agent-framework/code-samples/14-handoff.ipynb)
- [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb](14-microsoft-agent-framework/code-samples/14-human-loop.ipynb)
- [14-microsoft-agent-framework/code-samples/14-middleware.ipynb](14-microsoft-agent-framework/code-samples/14-middleware.ipynb)
- [14-microsoft-agent-framework/code-samples/14-sequential.ipynb](14-microsoft-agent-framework/code-samples/14-sequential.ipynb)
- [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py](14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py)
- [global.json](global.json)

</details>



## Purpose and Scope

The **Microsoft Agent Framework (MAF)** is a production-ready, .NET-focused (with Python support) framework for building AI agents with advanced workflow orchestration, observability, and durability. MAF provides unified abstractions for agent creation, multi-step workflow management, and human-in-the-loop patterns, bridging the gap between experimental prototyping and enterprise-grade deployment.

For information about other agent frameworks:
- **AutoGen** multi-agent communication patterns, see [AutoGen Framework](#3.1)
- **Semantic Kernel** plugin-based orchestration, see [Semantic Kernel Framework](#3.2)
- **Azure AI Agent Service** managed platform service, see [Azure AI Agent Service](#3.3)

**Sources:** [14-microsoft-agent-framework/README.md:1-51](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:15-22]()

## Framework Architecture

### Core Components

The framework is structured into distinct layers to separate model inference from workflow logic and infrastructure.

```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
    end
    
    subgraph "Agent Layer"
        ChatAgent["ChatAgent (Python)"]
        AIAgent["AIAgent (.NET)"]
        A2AAgent["A2AAgent (Protocol)"]
    end
    
    subgraph "Workflow Layer"
        WorkflowBuilder["WorkflowBuilder"]
        AgentExecutor["AgentExecutor"]
        CustomExecutors["Custom Executors<br/>(ReflectingExecutor)"]
        RequestInfoExecutor["RequestInfoExecutor"]
    end
    
    subgraph "LLM Provider Layer"
        OpenAIChatClient["OpenAIChatClient"]
        AzureAIAgentClient["AzureAIAgentClient"]
        AzureOpenAIChatClient["AzureOpenAIChatClient"]
    end
    
    subgraph "Infrastructure Layer"
        GitHubModels["GitHub Models API"]
        AzureAIFoundry["Azure AI Foundry"]
        OpenTelemetry["OpenTelemetry Tracing"]
    end
    
    UserCode --> ChatAgent
    UserCode --> AIAgent
    UserCode --> WorkflowBuilder
    
    WorkflowBuilder --> AgentExecutor
    WorkflowBuilder --> CustomExecutors
    WorkflowBuilder --> RequestInfoExecutor
    
    AgentExecutor --> ChatAgent
    AgentExecutor --> AIAgent
    
    ChatAgent --> OpenAIChatClient
    AIAgent --> OpenAIChatClient
    ChatAgent --> AzureOpenAIChatClient
    AIAgent --> AzureAIAgentClient
    
    OpenAIChatClient --> GitHubModels
    AzureOpenAIChatClient --> AzureAIFoundry
    AzureAIAgentClient --> AzureAIFoundry
    
    AgentExecutor --> OpenTelemetry
    CustomExecutors --> OpenTelemetry
```

**Sources:** [14-microsoft-agent-framework/README.md:26-51](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:1-101]()

### Agent Creation Patterns

MAF supports multiple agent creation patterns through different client types, primarily leveraging the `Microsoft.Extensions.AI` abstraction.

| Client Type | Language | Use Case | Example |
|-------------|----------|----------|---------|
| `OpenAIChatClient` | Python/.NET | GitHub Models, OpenAI API | [04-tool-use/code_samples/04-dotnet-agent-framework.cs:63-98]() |
| `AzureOpenAIChatClient` | Python/.NET | Azure OpenAI Service | [13-agent-memory/13-agent-memory.ipynb:104]() |
| `AzureAIAgentClient` | Python/.NET | Azure AI Foundry Agents | [14-microsoft-agent-framework/README.md:68-72]() |

**.NET Agent Creation:**
The `.NET` implementation uses a builder-like pattern, extending `IChatClient` to create an `AIAgent`.

```csharp
// Configure OpenAI Client for GitHub Models
var openAIClient = new OpenAIClient(new ApiKeyCredential(github_token), openAIOptions);

// Create AI Agent with specific instructions and tools
AIAgent agent = openAIClient
    .GetChatClient(github_model_id)
    .AsIChatClient()
    .AsAIAgent(
        name: "TravelAgent",
        instructions: AGENT_INSTRUCTIONS,
        tools: [
            AIFunctionFactory.Create(GetRandomDestination),
            AIFunctionFactory.Create(SaveUserPreference)
        ]
    );
```

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:65-128](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:70-76]()

## Agent Execution and Session Management

### Execution Modes
Agents support both standard and streaming execution. Streaming is preferred for real-time user experiences.

```csharp
// Streaming execution using RunStreamingAsync
await foreach (var update in agent.RunStreamingAsync("Plan me a day trip", session))
{
    await Task.Delay(10);
    Console.Write(update);
}
```

**Sources:** [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:112-116]()

### Session State
The `AgentSession` (or `CreateSessionAsync`) manages the conversation context, allowing agents to remember previous turns.

```csharp
// Initialize a new conversation session to maintain context
AgentSession session = await agent.CreateSessionAsync();
```

**Sources:** [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:106](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131]()

## Workflow Orchestration Patterns

### WorkflowBuilder Architecture
The `WorkflowBuilder` class constructs directed graphs where nodes are `Executors` and edges represent the flow of data.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserIntent["User: 'Plan a trip'"]
    end

    subgraph "Code Entity Space"
        WB["WorkflowBuilder"]
        AE["AgentExecutor"]
        CE["ContentReviewExecutor"]
        PE["PublishExecutor"]
        WStream["InProcessExecution.StreamAsync"]
    end

    UserIntent --> WB
    WB --> AE
    AE --> CE
    CE -- "Condition: ReviewResult == 'Yes'" --> PE
    PE --> WStream
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:140-156]()

### Sequential Workflows
Chains agents in a linear sequence where the output of one agent becomes the input for the next.

```csharp
var workflow = new WorkflowBuilder(salesagent)
    .AddEdge(salesagent, priceagent)
    .AddEdge(priceagent, quoteagent)
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:85-90]()

### Concurrent Workflows (Fan-Out/Fan-In)
Executes multiple agents in parallel, often used for research or planning where multiple perspectives are needed before aggregation.

```csharp
var workflow = new WorkflowBuilder(startExecutor)
    .AddFanOutEdge(startExecutor, targets: [researcherAgent, plannerAgent])
    .AddFanInEdge(aggregationExecutor, sources: [researcherAgent, plannerAgent])
    .WithOutputFrom(aggregationExecutor)
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:122-128]()

### Conditional Workflows
Routes execution based on the output of a previous step, typically using a condition function that evaluates a message or structured object.

```csharp
// Define routing logic
Func<object?, bool> GetCondition(string expectedResult) =>
    reviewResult => reviewResult is ReviewResult review && review.Result == expectedResult;

// Build workflow with branching
var workflow = new WorkflowBuilder(draftExecutor)
    .AddEdge(draftExecutor, contentReviewerExecutor)
    .AddEdge(contentReviewerExecutor, publishExecutor, condition: GetCondition("Yes"))
    .AddEdge(contentReviewerExecutor, sendReviewerExecutor, condition: GetCondition("No"))
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:130-144]()

## Tool Use and Middleware

### Tool Definition
Tools are defined as standard methods decorated with the `[Description]` attribute, which provides the metadata needed by the LLM to understand when and how to call the function.

```csharp
[Description("Saves user preferences for trip planning.")]
static string SaveUserPreference(
    [Description("The type of preference")] string preferenceType,
    [Description("The value of the preference")] string preferenceValue)
{
    return $"Preference saved: {preferenceType} is set to '{preferenceValue}'.";
}
```

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:50-58](), [04-tool-use/code_samples/04-dotnet-agent-framework.cs:98-102]()

### Middleware System
Middleware allows for intercepting tool calls to perform validation, logging, or result modification (e.g., priority overrides).

```python
# Python example of middleware interception
async def priority_check(context: FunctionInvocationContext, next: Callable):
    await next(context) # Execute tool
    if context.result:
        # Modify context.result based on business rules
        pass
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb:201-236]()

## Integration with Azure AI Foundry

The framework integrates with **Azure AI Foundry** to provide persistent, managed agent instances and specialized tools like Bing Grounding.

```csharp
// Create persistent agent client
var persistentAgentsClient = new PersistentAgentsClient(azure_foundry_endpoint, new AzureCliCredential());

// Create agent with Bing Search capabilities
var researchAgent = await persistentAgentsClient.Administration.CreateAgentAsync(
    model: "gpt-4o-mini",
    name: "ResearchAgent",
    instructions: "Research using Bing",
    tools: [bingGroundingTool]
);
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:84-105]()

## Observability and Events

Workflows emit a stream of events that can be monitored for progress, debugging, and tracing.

| Event Type | Description |
|------------|-------------|
| `WorkflowEvent` | Base event for all workflow activities. |
| `AgentRunUpdateEvent` | Emitted during agent execution updates. |
| `WorkflowOutputEvent` | Emitted when a node yields a final output. |
| `TurnToken` | Controls the emission of events during a run. |

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:159-165](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:100-110]()

## Summary of .NET Implementation Classes

| Class Name | Role |
|------------|------|
| `AIAgent` | The primary agent class representing the LLM and its tools. |
| `AgentSession` | Manages conversation state and history. |
| `WorkflowBuilder` | Fluent API for defining agent interaction graphs. |
| `ReflectingExecutor<T>` | Base class for creating custom workflow nodes with typed handlers. |
| `InProcessExecution` | Static class used to run a built workflow. |
| `AIFunctionFactory` | Utility to wrap standard C# methods into agent tools. |

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:118-131](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:140-156](), [04-tool-use/code_samples/04-dotnet-agent-framework.cs:125-127]()

---

# Page: Core Design Patterns

# Core Design Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/de/03-agentic-design-patterns/README.md](translations/de/03-agentic-design-patterns/README.md)
- [translations/es/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md](translations/es/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md)
- [translations/es/03-agentic-design-patterns/README.md](translations/es/03-agentic-design-patterns/README.md)
- [translations/es/10-ai-agents-production/README.md](translations/es/10-ai-agents-production/README.md)
- [translations/es/11-agentic-protocols/README.md](translations/es/11-agentic-protocols/README.md)
- [translations/es/11-agentic-protocols/code_samples/github-mcp/README.md](translations/es/11-agentic-protocols/code_samples/github-mcp/README.md)
- [translations/fr/03-agentic-design-patterns/README.md](translations/fr/03-agentic-design-patterns/README.md)
- [translations/ja/03-agentic-design-patterns/README.md](translations/ja/03-agentic-design-patterns/README.md)
- [translations/ko/03-agentic-design-patterns/README.md](translations/ko/03-agentic-design-patterns/README.md)

</details>



## Purpose and Scope

This document provides an overview of the five fundamental agentic design patterns that form the core architecture of AI agent systems. These patterns—Tool Use, Agentic RAG, Planning, Multi-Agent, and Metacognition—represent progressively complex capabilities that agents can employ to solve real-world problems. This page explains how these patterns relate to each other, the UX design principles that guide their implementation, and when to apply each pattern.

For detailed implementation guidance on specific patterns, see:
- Tool Use implementation details: [Tool Use Pattern](#4.1)
- Agentic RAG implementation: [Agentic RAG Pattern](#4.2)
- Planning implementation: [Planning Pattern](#4.3)
- Multi-Agent orchestration: [Multi-Agent Patterns](#4.4)
- Metacognition and self-reflection: [Metacognition Pattern](#4.5)

For framework-specific implementation patterns, see [AI Agent Frameworks](#3).
For production deployment considerations, see [Production Deployment](#7).

## UX Design Principles: The Foundation

All agentic design patterns are guided by three core UX design principles that ensure agents are human-centric, transparent, and trustworthy. These principles operate across three dimensions: Space, Time, and Core.

### Agent Space Principles
- **Connecting, not collapsing**: Agents facilitate connections between people, events, and actionable knowledge rather than replacing human interaction [03-agentic-design-patterns/README.md:39-41]().
- **Easily accessible yet occasionally invisible**: Agents operate primarily in the background, surfacing only when relevant. They support multimodal inputs (voice, text, sound) and can transition seamlessly between foreground and background operation [03-agentic-design-patterns/README.md:42-46]().

### Agent Time Principles
- **Past - Reflecting on history**: Agents analyze richer historical data beyond simple event logs, creating connections from past events to inform current situations [03-agentic-design-patterns/README.md:52-54]().
- **Now - Nudging more than notifying**: Agents employ dynamic cues and simplified flows rather than static notifications, delivering information based on contextual environment and user intent [03-agentic-design-patterns/README.md:55-58]().
- **Future - Adapting and evolving**: Agents adapt to various devices, platforms, and user behaviors, evolving through continuous interaction [03-agentic-design-patterns/README.md:59-62]().

### Agent Core Principles
- **Embrace uncertainty but establish trust**: While agent uncertainty is expected, trust and transparency are foundational requirements. Humans maintain control over agent activation and status visibility [03-agentic-design-patterns/README.md:68-71]().

### Implementation Guidelines
Three guidelines translate these principles into practical design:
1. **Transparency**: Inform users that AI is involved and how it functions [03-agentic-design-patterns/README.md:77]().
2. **Control**: Enable user customization and preference specification, including the ability to forget data [03-agentic-design-patterns/README.md:78]().
3. **Consistency**: Deliver consistent, multi-modal experiences across devices using familiar UI/UX elements [03-agentic-design-patterns/README.md:79]().

Sources: [03-agentic-design-patterns/README.md:1-112]()

## Pattern Dependency Hierarchy

The five core design patterns build upon each other in a clear dependency hierarchy.

```mermaid
graph TB
    UX["UX Design Principles<br/>• Transparency<br/>• Control<br/>• Consistency"]
    
    ToolUse["Tool Use Pattern<br/>@kernel_function<br/>FunctionTool<br/>AssistantAgent.tools"]
    RAG["Agentic RAG Pattern<br/>Azure AI Search<br/>Self-correction loops<br/>Tool selection"]
    Planning["Planning Pattern<br/>Pydantic models<br/>TravelPlan<br/>Task decomposition"]
    
    MultiAgent["Multi-Agent Patterns<br/>RoundRobinGroupChat<br/>GroupChatManager<br/>Hand-off protocols"]
    
    Meta["Metacognition Pattern<br/>Self-reflection<br/>experience_data<br/>adjust_based_on_feedback"]
    
    UX --> ToolUse
    UX --> RAG
    UX --> Planning
    
    ToolUse --> MultiAgent
    RAG --> MultiAgent
    Planning --> MultiAgent
    
    MultiAgent --> Meta
```

Sources: [03-agentic-design-patterns/README.md:1-112](), [04-tool-use/README.md:1-57](), [08-multi-agent/README.md:52-64]()

## The Five Core Patterns

### 1. Tool Use Pattern
The Tool Use Pattern enables agents to interact with external tools through function calling [04-tool-use/README.md:29-30]().

**Key Components:**
- `@kernel_function` decorator (Semantic Kernel) [02-explore-agentic-frameworks/README.md:414-416]().
- `FunctionTool` class (Azure AI Agent Service) [04-tool-use/README.md:276-277]().
- `AssistantAgent` with `tools` parameter (AutoGen) [02-explore-agentic-frameworks/README.md:88-92]().

**Function Calling Flow:**
```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent<br/>(AssistantAgent)"
    participant LLM as "LLM<br/>(gpt-4o)"
    participant Tool as "Tool/Function<br/>(book_flight)"
    
    User->>Agent: "Book flight to NY"
    Agent->>LLM: User message + tool schema
    LLM->>Agent: Function Call Request
    Agent->>Tool: Execute book_flight(location='NY')
    Tool->>Agent: "Flight booked"
    Agent->>LLM: Tool Result
    LLM->>Agent: "Your flight to NY is booked."
    Agent->>User: Display response
```
Sources: [04-tool-use/README.md:1-110](), [02-explore-agentic-frameworks/README.md:86-101]()

### 2. Agentic RAG Pattern
Agentic RAG involves iterative calls where the LLM autonomously plans retrieval and refines queries until a solution is achieved [05-agentic-rag/README.md:7-8]().

**Core Loop:**
1. **Initial Call**: Analyze user goal [05-agentic-rag/README.md:64]().
2. **Tool Invocation**: Select retrieval method (e.g., `Azure AI Search`, `SQL`, `Bing`) [05-agentic-rag/README.md:65]().
3. **Assessment & Refinement**: Evaluate results and decide whether to refine or finalize [05-agentic-rag/README.md:66]().

Sources: [05-agentic-rag/README.md:31-66]()

### 3. Planning Pattern
The Planning Pattern decomposes complex tasks into manageable subtasks using structured output like Pydantic models [07-planning-design/README.md:34-50]().

**Example Model:**
```python
class TravelSubTask(BaseModel):
    task_details: str
    assigned_agent: AgentEnum
```
Sources: [07-planning-design/README.md:75-83](), [07-planning-design/README.md:140-147]()

### 4. Multi-Agent Patterns
Coordinates multiple specialized agents. Patterns include:
- **Group Chat**: Democratic collaboration via `GroupChatManager` [08-multi-agent/README.md:62]().
- **Hand-off**: Sequential processing where one agent delegates to another [08-multi-agent/README.md:48]().
- **Collaborative Filtering**: Parallel expertise synthesis [08-multi-agent/README.md:38]().

Sources: [08-multi-agent/README.md:1-64]()

### 5. Metacognition Pattern
Enables agents to reflect on their reasoning and adjust strategies based on `experience_data` [09-metacognition/README.md:20-30]().

**Key Mechanisms:**
- **Self-Reflection**: Assessing performance [09-metacognition/README.md:43]().
- **Adaptability**: Modifying `user_preferences` based on feedback [09-metacognition/README.md:44]().
- **Error Correction**: Detecting and correcting errors autonomously [09-metacognition/README.md:45]().

Sources: [09-metacognition/README.md:1-119]()

## Pattern Selection Guide

| **Use Case** | **Recommended Pattern** | **Key Requirements** |
|--------------|------------------------|----------------------|
| Simple API Call | Tool Use | Single tool, deterministic output [04-tool-use/README.md:35]() |
| Private Data Query | Agentic RAG | Iterative refinement, multiple sources [05-agentic-rag/README.md:35]() |
| Multi-step workflow | Planning | Task decomposition, structured plan [07-planning-design/README.md:36]() |
| Specialized expertise | Multi-Agent | Modular agents, communication protocols [08-multi-agent/README.md:48]() |
| Self-improving system | Metacognition | Feedback loops, memory of past errors [09-metacognition/README.md:88]() |

Sources: [04-tool-use/README.md:35](), [05-agentic-rag/README.md:35](), [07-planning-design/README.md:36](), [08-multi-agent/README.md:48](), [09-metacognition/README.md:88]()

## Trustworthy Design Patterns

### System Message Framework
A 4-step process for robust instructions:
1. **Meta System Message**: Instructions for the LLM to create a prompt [06-building-trustworthy-agents/README.md:37-49]().
2. **Basic Prompt**: Define role and tasks [06-building-trustworthy-agents/README.md:50-58]().
3. **LLM Generation**: Produce the final detailed system message [06-building-trustworthy-agents/README.md:60-114]().
4. **Iterate**: Improve based on evaluation [06-building-trustworthy-agents/README.md:116-118]().

### Threat Mitigation
- **Input Filtering**: Prevent prompt injection [06-building-trustworthy-agents/README.md:130]().
- **Least Privilege**: Limit tool access to necessary systems only [06-building-trustworthy-agents/README.md:134]().
- **Human-in-the-Loop**: Use `input_func=input` for approval gates [06-building-trustworthy-agents/README.md:172]().

Sources: [06-building-trustworthy-agents/README.md:1-206]()

---

# Page: Tool Use Pattern

# Tool Use Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [global.json](global.json)
- [translations/en/04-tool-use/README.md](translations/en/04-tool-use/README.md)
- [translations/es/04-tool-use/README.md](translations/es/04-tool-use/README.md)
- [translations/es/09-metacognition/README.md](translations/es/09-metacognition/README.md)
- [translations/fa/05-agentic-rag/README.md](translations/fa/05-agentic-rag/README.md)
- [translations/fi/05-agentic-rag/README.md](translations/fi/05-agentic-rag/README.md)
- [translations/fr/04-tool-use/README.md](translations/fr/04-tool-use/README.md)
- [translations/fr/05-agentic-rag/README.md](translations/fr/05-agentic-rag/README.md)
- [translations/fr/09-metacognition/README.md](translations/fr/09-metacognition/README.md)
- [translations/he/05-agentic-rag/README.md](translations/he/05-agentic-rag/README.md)
- [translations/hi/04-tool-use/README.md](translations/hi/04-tool-use/README.md)
- [translations/ja/04-tool-use/README.md](translations/ja/04-tool-use/README.md)
- [translations/ko/04-tool-use/README.md](translations/ko/04-tool-use/README.md)

</details>



## Purpose and Scope

This document describes the Tool Use Design Pattern for AI agents, which enables Large Language Models (LLMs) to interact with external tools and services through function calling. Tools are code that agents execute in response to model-generated function calls, extending agent capabilities beyond pure language generation to include dynamic information retrieval, code execution, database queries, API interactions, and workflow automation. [04-tool-use/README.md:5-40]()

For information about retrieving and augmenting context with external data sources iteratively, see [Agentic RAG Pattern](#4.2). For orchestrating multiple specialized agents with tools, see [Multi-Agent Patterns](#4.4). For ensuring tool use is secure and trustworthy, see [Building Trustworthy Agents](#6).

Sources: [04-tool-use/README.md:1-40]()

## Function Calling Mechanism

Function calling is the primary mechanism enabling LLMs to interact with tools. The process requires:

1. An LLM model with function calling support (e.g., `gpt-4o-mini`, `gpt-4o`). [04-tool-use/README.md:71-82]()
2. A schema containing function descriptions, parameter names, types, and expected outputs. [04-tool-use/README.md:84-110]()
3. The executable code for each function. [04-tool-use/README.md:63-68]()

The LLM compares user requests against function descriptions, selects the appropriate function, and returns the function name with arguments. The agent framework then executes the function and returns results to the LLM for final response generation. [04-tool-use/README.md:59-62]()

Sources: [04-tool-use/README.md:59-110](), [02-explore-agentic-frameworks/README.md:69-156]()

### Function Calling Execution Flow

Title: Function Calling Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant Agent as "ChatCompletionAgent"
    participant LLM as "LLM API<br/>(gpt-4o-mini)"
    participant Schema as "Function Schema<br/>(JSON)"
    participant Tool as "Tool Function<br/>(get_current_time)"
    
    User->>Agent: "What's the current time in San Francisco?"
    Agent->>Schema: Load function descriptions
    Schema-->>Agent: Available tools metadata
    Agent->>LLM: messages + tools schema
    LLM->>LLM: Analyze request vs tool descriptions
    LLM-->>Agent: "FunctionCallContent"<br/>(name, arguments)
    Agent->>Tool: Execute with arguments
    Tool-->>Agent: "FunctionResultContent"
    Agent->>LLM: Tool result + conversation context
    LLM-->>Agent: Final text response
    Agent-->>User: "The current time in San Francisco is 09:24 AM"
```

Sources: [04-tool-use/README.md:69-199](), [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:1-327]()

## Framework Implementations

### Semantic Kernel Plugin Architecture

Semantic Kernel uses plugins as the abstraction for tools. A plugin is a class containing one or more functions decorated with `@kernel_function`. The framework automatically serializes function definitions into schemas through a process called auto-serialization. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:43-82]()

**Key Classes:**
- `ChatCompletionAgent`: Main agent orchestrator. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:105-120]()
- `@kernel_function`: Decorator for marking tool functions. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:52-60]()
- `kernel.add_plugin()`: Registers plugins with kernel.
- `FunctionCallContent`: Represents LLM's tool invocation request. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:170-180]()
- `FunctionResultContent`: Contains tool execution results. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:185-195]()

Title: Semantic Kernel Plugin Implementation
```mermaid
graph TB
    User["User Request"]
    Agent["ChatCompletionAgent<br/>(service, plugins, instructions)"]
    Plugin["DestinationsPlugin<br/>@kernel_function decorated methods"]
    Kernel["Kernel<br/>(manages plugins + services)"]
    Service["OpenAIChatCompletion<br/>(ai_model_id='gpt-4o-mini')"]
    LLM["GitHub Models API<br/>base_url=models.inference.ai.azure.com"]
    
    User-->Agent
    Agent-->Kernel
    Kernel-->Plugin
    Kernel-->Service
    Service-->LLM
    
    Plugin-.auto-serialization.->Schema["Function Schema<br/>(name, description, parameters)"]
    Schema-->Service
    
    LLM--"FunctionCallContent"-->Service
    Service-->Plugin
    Plugin--"FunctionResultContent"-->Service
    Service-->LLM
    LLM--"StreamingTextContent"-->Agent
    Agent-->User
```

Sources: [04-tool-use/README.md:207-243](), [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:43-137](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:56-120]()

### Azure AI Agent Service Tool Integration

Azure AI Agent Service provides server-side automatic tool calling with managed thread state and built-in tools. [02-explore-agentic-frameworks/README.md:554-600]()

**Key Components:**
- `AIProjectClient`: Main client for agent service. [02-explore-agentic-frameworks/README.md:656-660]()
- `project_client.agents.create_agent()`: Agent creation with toolset. [02-explore-agentic-frameworks/README.md:662-668]()
- `FunctionTool`: User-defined function wrapper. [04-tool-use/README.md:276-280]()
- `ToolSet`: Collection of tools (functions + built-ins). [04-tool-use/README.md:285-290]()
- `CodeInterpreterTool`: Built-in code execution. [02-explore-agentic-frameworks/README.md:630-640]()
- `create_and_process_run()`: Automatic tool calling loop. [02-explore-agentic-frameworks/README.md:685-688]()

Title: Azure AI Agent Service Tool Execution
```mermaid
graph LR
    Client["AIProjectClient<br/>(credential, conn_str)"]
    Agent["agent<br/>(model, name, instructions, toolset)"]
    Thread["thread<br/>(conversation state)"]
    ToolSet["ToolSet<br/>(FunctionTool + CodeInterpreterTool)"]
    UserFunc["fetch_sales_data_using_sqlite_query<br/>(custom function)"]
    CodeInterp["CodeInterpreterTool<br/>(built-in)"]
    Run["create_and_process_run<br/>(thread_id, agent_id)"]
    
    Client-->Agent
    Agent-->ToolSet
    ToolSet-->UserFunc
    ToolSet-->CodeInterp
    Agent-->Thread
    Thread-->Run
    Run-.server-side execution.->ToolSet
    Run-->Messages["list_messages<br/>(results)"]
```

Sources: [04-tool-use/README.md:245-305](), [02-explore-agentic-frameworks/README.md:554-692]()

### Microsoft Agent Framework (.NET) Tool Pattern

The .NET Agent Framework uses `AIFunctionFactory.Create()` to convert methods into tools with compile-time type safety. [04-tool-use/code_samples/04-dotnet-agent-framework.md:15-40]()

**Key Classes:**
- `AIAgent`: Main agent class. [04-tool-use/code_samples/04-dotnet-agent-framework.cs:40-50]()
- `AIFunctionFactory.Create()`: Converts methods to tool definitions. [04-tool-use/code_samples/04-dotnet-agent-framework.cs:55-60]()
- `[Description]`: Attribute for tool metadata. [04-tool-use/code_samples/04-dotnet-agent-framework.cs:15-20]()

```csharp
[Description("Provides a random vacation destination.")]
static string GetRandomDestination()
{
    var destinations = new List<string> { "Paris, France", "Tokyo, Japan" };
    var random = new Random();
    return destinations[random.Next(destinations.Count)];
}

AIAgent agent = openAIClient
    .GetChatClient(github_model_id)
    .CreateAIAgent(
        name: "TravelAgent",
        instructions: "You are a helpful AI Agent.",
        tools: [AIFunctionFactory.Create(GetRandomDestination)]
    );
```

Sources: [04-tool-use/code_samples/04-dotnet-agent-framework.md:1-228](), [04-tool-use/code_samples/04-dotnet-agent-framework.cs:1-127]()

## Tool Architecture Components

### Building Blocks

| Component | Purpose | Examples |
|-----------|---------|----------|
| **Function Schema** | Defines available tools with parameters and outputs | JSON schema with `name`, `description`, `parameters`. [04-tool-use/README.md:91-110]() |
| **Function Execution Logic** | Determines when and how tools are invoked | Planner modules, routing mechanisms, conditional flows. [04-tool-use/README.md:47-48]() |
| **Message Handling** | Manages conversational flow | `ChatMessageContent`, `FunctionCallContent`, `FunctionResultContent`. [04-tool-use/README.md:49-50]() |
| **Error Handling** | Manages failures in tool execution | Parameter validation, retry logic, fallback mechanisms. [04-tool-use/README.md:53-54]() |

Sources: [04-tool-use/README.md:42-56]()

## Security and Trust Considerations

### Database Access Controls

For tools that generate SQL dynamically (e.g., text-to-SQL agents), implement:

1. **Read-Only Access:** Configure database users with `SELECT`-only permissions. [06-building-trustworthy-agents/README.md:132-140]()
2. **Query Validation:** Apply input filters before query execution to detect malicious patterns. [06-building-trustworthy-agents/README.md:130-131]()
3. **Sandboxed Environments:** Execute tool code in isolated environments to prevent system-level access. [06-building-trustworthy-agents/README.md:141-145]()

**Turn Limiting:** Restrict conversation turns to prevent attackers from iteratively probing for vulnerabilities. [06-building-trustworthy-agents/README.md:130-131]()

Sources: [04-tool-use/README.md:307-312](), [06-building-trustworthy-agents/README.md:120-155]()

## Streaming and State Management

Both Semantic Kernel and Azure AI Agent Service use threads to maintain conversation context. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:155-165]()

**Streaming Content Types:**

| Type | Class | Purpose |
|------|-------|---------|
| Function Call | `FunctionCallContent` | LLM requests tool invocation. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:170-175]() |
| Function Result | `FunctionResultContent` | Tool execution output. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:185-190]() |
| Streaming Text | `StreamingTextContent` | Final response chunks. [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:200-205]() |

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:155-243](), [02-explore-agentic-frameworks/README.md:670-688]()

---

# Page: Agentic RAG Pattern

# Agentic RAG Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [05-agentic-rag/images/agentic-rag-core-loop.png](05-agentic-rag/images/agentic-rag-core-loop.png)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/it/05-agentic-rag/README.md](translations/it/05-agentic-rag/README.md)
- [translations/ja/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md](translations/ja/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md)
- [translations/ja/05-agentic-rag/README.md](translations/ja/05-agentic-rag/README.md)
- [translations/ja/08-multi-agent/README.md](translations/ja/08-multi-agent/README.md)
- [translations/ja/09-metacognition/README.md](translations/ja/09-metacognition/README.md)
- [translations/lt/05-agentic-rag/README.md](translations/lt/05-agentic-rag/README.md)

</details>



## Purpose and Scope

This document describes the **Agentic Retrieval-Augmented Generation (Agentic RAG)** pattern, an advanced AI agent design where Large Language Models (LLMs) autonomously plan retrieval strategies, iteratively refine queries, and self-correct until achieving satisfactory results. Unlike traditional RAG implementations that follow a fixed retrieve-then-read sequence, Agentic RAG agents actively own their reasoning process through looped interactions with retrieval tools.

For foundational tool invocation mechanisms that enable Agentic RAG, see [Tool Use Pattern](#4.1). For agents that decompose complex tasks into subtasks, see [Planning Pattern](#4.3). For production deployment considerations including observability of agentic retrieval loops, see [Observability and Evaluation](#7.1).

**Sources:** [05-agentic-rag/README.md:5-16](), [04-tool-use/README.md:27-30]()

## Core Concept: Autonomous Retrieval Decision-Making

Agentic RAG distinguishes itself through the agent's ability to **own its reasoning process**. Rather than executing a pre-scripted retrieval workflow, the agent dynamically decides:

- Which retrieval tool to invoke (vector search, SQL query, Bing web search, or custom APIs) [05-agentic-rag/README.md:35-36]()
- When retrieved information is insufficient and requires refinement [05-agentic-rag/README.md:39-41]()
- How to rewrite queries based on quality assessment [05-agentic-rag/README.md:41-42]()
- Whether to terminate the loop or continue iterating [05-agentic-rag/README.md:33-34]()

The agent operates in a "maker-checker" style loop where each retrieval result is evaluated before proceeding. If results are inadequate, the agent reformulates the query, tries alternative retrieval methods, or invokes additional tools autonomously.

**Key Characteristics:**

| Aspect | Traditional RAG | Agentic RAG |
|--------|----------------|-------------|
| Query Execution | Single retrieval call | Iterative refinement loop |
| Tool Selection | Pre-defined by developer | Dynamically chosen by agent |
| Quality Control | Manual prompt engineering | Autonomous self-correction |
| Failure Handling | Returns low-quality results | Re-queries or tries alternative tools |

**Sources:** [05-agentic-rag/README.md:31-56](), [05-agentic-rag/README.md:58-66]()

## Iterative Retrieval Loop Architecture

The core execution pattern consists of a continuous loop where the agent evaluates retrieval quality and decides next actions:

Title: Agentic RAG Core Loop
```mermaid
graph TB
    UserQuery["User Query<br/>(Initial Request)"]
    AgentPlan["Agent Planning<br/>(LLM Call)"]
    ToolSelect["Tool Selection<br/>(SearchPlugin.retrieve_documents,<br/>WeatherInfoPlugin.get_destination_temperature)"]
    RetrievalExec["Retrieval Execution"]
    QualityCheck["Quality Assessment<br/>(LLM Evaluation)"]
    RefineQuery["Query Refinement"]
    FinalResponse["Final Response"]
    
    UserQuery --> AgentPlan
    AgentPlan --> ToolSelect
    ToolSelect --> RetrievalExec
    RetrievalExec --> QualityCheck
    QualityCheck -->|"Insufficient"| RefineQuery
    RefineQuery --> AgentPlan
    QualityCheck -->|"Satisfactory"| FinalResponse
```

**Loop Components:**

1. **Initial Call**: User goal presented to LLM agent [05-agentic-rag/README.md:64]().
2. **Tool Invocation**: Agent selects retrieval method (e.g., `SearchPlugin.retrieve_documents`) to gather context [05-agentic-rag/README.md:65]().
3. **Assessment & Refinement**: LLM evaluates returned data; if ambiguous or missing, it refines the query [05-agentic-rag/README.md:66-68]().
4. **Final Response**: Once satisfied, the model synthesizes all gathered information into a grounded output [05-agentic-rag/README.md:70]().

**Sources:** [05-agentic-rag/README.md:43-70](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:115-124]()

## Tool Selection and Integration Strategy

Agentic RAG systems maintain a registry of retrieval tools that the agent can dynamically invoke. In the Microsoft Agent Framework and Semantic Kernel, this is achieved through plugins.

Title: Tool Selection and Code Entity Mapping
```mermaid
graph LR
    Agent["ChatCompletionAgent"]
    
    subgraph "Code Entity Space: Plugins"
        VectorSearch["SearchPlugin<br/>retrieve_documents()"]
        WeatherTool["WeatherInfoPlugin<br/>get_destination_temperature()"]
        AugmentPrompt["SearchPlugin<br/>build_augmented_prompt()"]
    end
    
    subgraph "Data Sources"
        AzureSearch["Azure AI Search<br/>(SearchClient)"]
        DictData["Static Data Dictionary"]
    end
    
    Agent -->|"@kernel_function"| VectorSearch
    Agent -->|"@kernel_function"| WeatherTool
    Agent -->|"@kernel_function"| AugmentPrompt
    
    VectorSearch --> AzureSearch
    WeatherTool --> DictData
```

**Implementation Pattern:**

The `SearchPlugin` class demonstrates tool encapsulation with multiple retrieval capabilities:

- `retrieve_documents(query: str)`: Executes semantic search against Azure AI Search index using `SearchClient` [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:115-124]().
- `build_augmented_prompt(query: str, retrieval_context: str)`: Constructs augmented prompts with specific instructions for self-correction [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:104-113]().

The agent receives function schemas through the `@kernel_function` decorator mechanism, enabling autonomous tool discovery and invocation [03-agentic-design-patterns/README.md:55-56]().

**Sources:** [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:94-155](), [04-tool-use/README.md:45-52]()

## Self-Correction and Quality Assessment Mechanisms

Agentic RAG implements robust self-correction through multiple strategies:

### Query Refinement Pattern
When retrieval results are inadequate, the agent autonomously rewrites queries. The `build_augmented_prompt` function explicitly instructs the agent:
*"First review the retrieved context, if this does not answer the query, try calling an available plugin functions that might give you an answer."* [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:108-111]().

### Multi-Tool Fallback Strategy
The agent maintains awareness of multiple retrieval tools and can switch strategies mid-execution. For example, if `retrieve_documents` returns insufficient results, the agent may invoke `get_destination_temperature` to supplement context [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:133-154]().

Title: Self-Correction Sequence
```mermaid
sequenceDiagram
    participant Agent as ChatCompletionAgent
    participant LLM as Language Model
    participant Search as SearchPlugin
    participant Weather as WeatherInfoPlugin
    
    Agent->>LLM: User Request
    LLM->>Search: retrieve_documents("travel info")
    Search-->>LLM: "No results found"
    Note over LLM: Self-Correction: Rewrite Query
    LLM->>Search: retrieve_documents("Paris activities")
    Search-->>LLM: Partial Data
    LLM->>Weather: get_destination_temperature("Paris")
    Weather-->>LLM: "22°C"
    LLM->>Agent: Final Grounded Response
```

**Sources:** [05-agentic-rag/README.md:72-82](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:104-124]()

## State Management and Memory Across Iterations

Agentic RAG systems maintain conversation state using `ChatHistoryAgentThread`, enabling the agent to track previous retrieval attempts and avoid repetitive loops [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:249]().

| Component | Purpose | Implementation |
|-----------|---------|---------------|
| `ChatHistoryAgentThread` | Persists conversation context across turns | `thread = ChatHistoryAgentThread()` [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:249]() |
| `invoke_stream` | Executes agent logic while maintaining thread state | `agent.invoke_stream(thread=thread)` [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:272]() |
| `FunctionCallContent` | Tracks which tools the model decided to call | Captured in stream processing [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:280-285]() |

**Sources:** [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:249-325](), [05-agentic-rag/README.md:66-70]()

## Implementation: Semantic Kernel Agent with Azure AI Search

The implementation uses `ChatCompletionAgent` with plugin-based tool integration and streaming invocation.

Title: Agentic RAG Code Structure
```mermaid
graph TB
    subgraph "Agent Configuration"
        Agent["ChatCompletionAgent<br/>(name='TravelAgent')"]
        Service["OpenAIChatCompletion<br/>(gpt-4o-mini)"]
        Plugin1["SearchPlugin"]
        Plugin2["WeatherInfoPlugin"]
    end
    
    subgraph "Execution Logic"
        Invoke["agent.invoke_stream()"]
        Thread["ChatHistoryAgentThread"]
        Output["StreamingTextContent"]
    end
    
    Agent --> Service
    Agent --> Plugin1
    Agent --> Plugin2
    Agent --> Invoke
    Invoke --> Thread
    Invoke --> Output
```

**Key Implementation Patterns:**
1. **Plugin Registration**: Adding `SearchPlugin` and `WeatherInfoPlugin` to the agent's plugin collection [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:225-230]().
2. **Azure AI Search Client**: Initializing `SearchClient` with endpoint and index name [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:172-180]().
3. **Streaming Processing**: Iterating over `agent.invoke_stream` to handle `FunctionCallContent` and `FunctionResultContent` [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:272-302]().

**Sources:** [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:1-387](), [02-explore-agentic-frameworks/README.md:398-551]()

## Failure Modes and Mitigation Strategies

Agentic RAG systems implement defensive mechanisms against common failure patterns:

| Failure Mode | Description | Mitigation Strategy |
|--------------|-------------|---------------------|
| Infinite Retrieval Loops | Agent repeatedly queries without convergence | Turn limiting or max iteration constraints [06-building-trustworthy-agents/README.md:130-131]() |
| Query Hallucination | Agent generates invalid queries for structured databases | Input filters and validation checks [06-building-trustworthy-agents/README.md:130]() |
| Retrieval Service Failures | Azure AI Search or external API unavailable | Implement fallbacks or retries [10-ai-agents-production/README.md:52-53]() |

**Sources:** [05-agentic-rag/README.md:72-82](), [06-building-trustworthy-agents/README.md:120-154](), [10-ai-agents-production/README.md:52-53]()

## Practical Use Cases

1. **Compliance and Regulatory Research**: Iteratively querying different regulatory databases and cross-referencing findings [05-agentic-rag/README.md:96-98]().
2. **Complex Database Interactions (NL2SQL)**: Generating queries, detecting syntax errors from execution results, and autonomously rewriting them [05-agentic-rag/README.md:41-42, 98]().
3. **Market Trend Analysis**: Synthesizing Bing Web Grounding, Azure AI Search, and SQL metrics to form a cohesive strategy [05-agentic-rag/README.md:49-56]().

**Sources:** [05-agentic-rag/README.md:93-100](), [05-agentic-rag/README.md:49-56]()

## Governance and Trust

To build trustworthy Agentic RAG systems:
- **Transparency**: Inform users that AI is involved and show the reasoning trail [03-agentic-design-patterns/README.md:77, 85]().
- **Control**: Allow users to modify system prompts or delete past conversation history [03-agentic-design-patterns/README.md:78, 86]().
- **Human Oversight**: Use approval gates for high-stakes tool calls [06-building-trustworthy-agents/README.md:156-182]().

**Sources:** [05-agentic-rag/README.md:101-116](), [03-agentic-design-patterns/README.md:73-88](), [06-building-trustworthy-agents/README.md:1-206]()

---

# Page: Planning Pattern

# Planning Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/de/02-explore-agentic-frameworks/README.md](translations/de/02-explore-agentic-frameworks/README.md)
- [translations/de/05-agentic-rag/README.md](translations/de/05-agentic-rag/README.md)
- [translations/de/07-planning-design/README.md](translations/de/07-planning-design/README.md)
- [translations/es/02-explore-agentic-frameworks/README.md](translations/es/02-explore-agentic-frameworks/README.md)
- [translations/es/05-agentic-rag/README.md](translations/es/05-agentic-rag/README.md)
- [translations/es/07-planning-design/README.md](translations/es/07-planning-design/README.md)
- [translations/fr/02-explore-agentic-frameworks/README.md](translations/fr/02-explore-agentic-frameworks/README.md)
- [translations/fr/07-planning-design/README.md](translations/fr/07-planning-design/README.md)
- [translations/ja/02-explore-agentic-frameworks/README.md](translations/ja/02-explore-agentic-frameworks/README.md)
- [translations/ja/07-planning-design/README.md](translations/ja/07-planning-design/README.md)
- [translations/ko/02-explore-agentic-frameworks/README.md](translations/ko/02-explore-agentic-frameworks/README.md)
- [translations/ko/05-agentic-rag/README.md](translations/ko/05-agentic-rag/README.md)
- [translations/ko/07-planning-design/README.md](translations/ko/07-planning-design/README.md)

</details>



## Purpose and Scope

The Planning Pattern enables AI agents to decompose complex tasks into manageable subtasks that can be executed sequentially or in parallel. This pattern uses structured output schemas (typically Pydantic models) to ensure machine-readable task decomposition and agent assignment. The planning agent analyzes user requests, identifies required capabilities, and generates execution plans that route subtasks to specialized agents.

For information about tool invocation within planned tasks, see [Tool Use Pattern](4.1). For multi-agent coordination after planning, see [Multi-Agent Patterns](4.4).

**Sources:** [07-planning-design/README.md:1-23](), [07-planning-design/README.md:34-47]()

## Core Concepts

### Goal Definition and Task Decomposition

Planning begins with a clearly defined goal. Most real-world tasks are too complex for a single step, so an AI agent must decompose a concise objective into smaller, goal-oriented subtasks [07-planning-design/README.md:24-36](). This decomposition transforms ambiguous user requests into actionable steps.

**Task Decomposition Example:**
For a "Generate a 3-day travel itinerary" goal, the agent might decompose it into:
*   Flight Booking
*   Hotel Booking
*   Car Rental
*   Personalization

Each subtask can then be tackled by dedicated agents specialized in those specific domains [07-planning-design/README.md:37-44]().

**Natural Language to Code Entity Space: Task Decomposition**
```mermaid
graph TD
    UserRequest["Natural Language Request:<br/>'Create travel plan for family'"]
    PlanningAgent["Code Entity: Planning Agent<br/>(LLM with System Prompt)"]
    TravelPlan["Code Entity: TravelPlan Model<br/>(Pydantic BaseModel)"]
    Subtask1["Execution Entity:<br/>FlightBooking Agent"]
    Subtask2["Execution Entity:<br/>HotelBooking Agent"]
    Subtask3["Execution Entity:<br/>CarRental Agent"]
    
    UserRequest --> PlanningAgent
    PlanningAgent --> TravelPlan
    TravelPlan -->|"subtasks[0]"| Subtask1
    TravelPlan -->|"subtasks[1]"| Subtask2
    TravelPlan -->|"subtasks[2]"| Subtask3
```
**Sources:** [07-planning-design/README.md:24-47]()

### Structured Output with Pydantic Models

LLMs can generate structured output (e.g., JSON) that is easier for downstream agents or services to parse. This is critical in a multi-agent context to action tasks after the planning phase [07-planning-design/README.md:48-51]().

**Data Model Architecture:**
```mermaid
classDiagram
    class TravelPlan {
        +str main_task
        +List[TravelSubTask] subtasks
        +bool is_greeting
    }
    
    class TravelSubTask {
        +str task_details
        +AgentEnum assigned_agent
    }
    
    class AgentEnum {
        <<enumeration>>
        FlightBooking
        HotelBooking
        CarRental
        ActivitiesBooking
        DestinationInfo
        DefaultAgent
        GroupChatManager
    }
    
    TravelPlan "1" --> "*" TravelSubTask
    TravelSubTask --> AgentEnum
```
**Sources:** [07-planning-design/README.md:65-83](), [07-planning-design/README.md:129-147]()

## Implementation Components

### Pydantic Schema Definition

The schema defines the structure and validation rules for planning output. The `AgentEnum` constrains agent assignments to known capabilities, preventing invalid routing.

```python
# Implementation of Structured Planning Models
class AgentEnum(str, Enum):
    FlightBooking = "flight_booking"
    HotelBooking = "hotel_booking"
    CarRental = "car_rental"
    # ... other agents
    GroupChatManager = "group_chat_manager"

class TravelSubTask(BaseModel):
    task_details: str
    assigned_agent: AgentEnum

class TravelPlan(BaseModel):
    main_task: str
    subtasks: List[TravelSubTask]
    is_greeting: bool
```
**Sources:** [07-planning-design/README.md:65-83](), [07-planning-design/README.md:129-147]()

### System Prompt Design

The planning agent's system prompt acts as a "registry" of specialized agents. It provides descriptions of available agents so the LLM can decide which to assign to specific subtasks [07-planning-design/README.md:87-100]().

**Key Prompt Elements:**
*   **Role Identification**: "You are a planner agent."
*   **Agent Catalog**: List of agents (e.g., `FlightBooking`, `HotelBooking`) and their specializations.
*   **Format Instructions**: Instructions to provide response in JSON format matching the schema.

**Sources:** [07-planning-design/README.md:87-100](), [07-planning-design/README.md:163-170]()

## Framework-Specific Implementation

### Orchestration Flow

In a typical implementation using the Microsoft Agent Framework, a `Planner` agent receives the user message and generates the structured plan.

**Code-to-Execution Flow**
```mermaid
sequenceDiagram
    participant U as User Message
    participant P as AzureAIProjectAgentProvider
    participant A as Planner Agent (LLM)
    participant M as TravelPlan (Pydantic Model)
    participant R as Agent Registry (Routing Logic)

    U->>P: "Book a trip to Melbourne"
    P->>A: invoke with system_prompt
    A->>M: generate JSON output
    M->>R: parse subtasks
    R->>R: Route to FlightBooking Agent
    R->>R: Route to HotelBooking Agent
```
**Sources:** [07-planning-design/README.md:112-120](), [07-planning-design/README.md:152-157]()

### Implementation Example (Python)

The `AzureAIProjectAgentProvider` is used to create the agent infrastructure [07-planning-design/README.md:84](). The response is generated by passing the `user_message` and `system_prompt` to the model client, followed by parsing the `output_text` into the Pydantic model [07-planning-design/README.md:102-107]().

**Sources:** [07-planning-design/README.md:84-107]()

## Execution and Routing Logic

Once the `TravelPlan` is received, the system must route the plan to the respective agents [07-planning-design/README.md:118]().

| Field | Purpose |
| :--- | :--- |
| `main_task` | The overall objective for context. |
| `subtasks` | A list of specific actions to be taken. |
| `assigned_agent` | The specific code entity/agent responsible for that subtask. |
| `task_details` | The specific instructions for the assigned agent. |

**Routing Scenarios:**
*   **Single-Task**: If only one subtask is generated, the planner may send the message directly to that agent [07-planning-design/README.md:118]().
*   **Multi-Agent Collaboration**: If multiple subtasks exist, the planner may coordinate via a `GroupChatManager` [07-planning-design/README.md:118]().

**Sources:** [07-planning-design/README.md:112-120](), [07-planning-design/README.md:138-147]()

## Re-Planning and Evaluation

Planning is often an iterative process. An agentic system evaluates subtask outcomes, measures performance, and iterates on actions to improve the final output [07-planning-design/README.md:22]().

1.  **Evaluate**: Check if the subtask achieved its goal.
2.  **Self-Correction**: If a task fails or the environment changes (e.g., a hotel is fully booked), the agent uses metacognition to adjust its path based on the failure [09-metacognition/README.md:84-89]().
3.  **Iterate**: Generate a new plan or refine the existing subtasks based on the feedback loop [07-planning-design/README.md:22]().

**Sources:** [07-planning-design/README.md:17-22](), [09-metacognition/README.md:84-89]()

---

# Page: Multi-Agent Patterns

# Multi-Agent Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.cs](05-agentic-rag/code_samples/05-dotnet-agent-framework.cs)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb](05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.md](05-agentic-rag/code_samples/05-dotnet-agent-framework.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md)
- [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb)
- [08-multi-agent/solution/solution-quiz.md](08-multi-agent/solution/solution-quiz.md)
- [08-multi-agent/solution/solution.md](08-multi-agent/solution/solution.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [14-microsoft-agent-framework/code-samples/14-concurrent.ipynb](14-microsoft-agent-framework/code-samples/14-concurrent.ipynb)
- [14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb](14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb)
- [14-microsoft-agent-framework/code-samples/14-handoff.ipynb](14-microsoft-agent-framework/code-samples/14-handoff.ipynb)
- [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb](14-microsoft-agent-framework/code-samples/14-human-loop.ipynb)
- [14-microsoft-agent-framework/code-samples/14-middleware.ipynb](14-microsoft-agent-framework/code-samples/14-middleware.ipynb)
- [14-microsoft-agent-framework/code-samples/14-sequential.ipynb](14-microsoft-agent-framework/code-samples/14-sequential.ipynb)
- [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py](14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details three fundamental multi-agent orchestration patterns: **Group Chat** (democratic collaboration), **Hand-off** (sequential processing), and **Collaborative Filtering** (parallel expertise). It explains the implementation, data flow, and key code entities used in the Microsoft Agent Framework (MAF) and AutoGen to facilitate complex collaboration between specialized agents.

For individual agent capabilities, see Tool Use Pattern ([#4.1]()). For task decomposition, see Planning Pattern ([#4.3]()).

Sources: [08-multi-agent/README.md:1-28](), [01-intro-to-ai-agents/README.md:102-116]()

## When to Use Multi-Agent Systems

Multi-agent systems (MAS) are superior to monolithic single-agent designs when tasks involve:

*   **Large Workloads**: Dividing tasks into smaller units for parallel processing [08-multi-agent/README.md:36-37]().
*   **Complex Tasks**: Breaking down intricate goals into subtasks assigned to specialized agents [08-multi-agent/README.md:37-38]().
*   **Diverse Expertise**: Leveraging specialized knowledge (e.g., separate agents for diagnostics, treatment, and monitoring in healthcare) [08-multi-agent/README.md:38-39]().

### Advantages
*   **Specialization**: Prevents agent confusion by narrowing the scope of tools and instructions per agent [08-multi-agent/README.md:43-45]().
*   **Scalability**: Easier to add new agents than to overload a single agent's context and toolset [08-multi-agent/README.md:45-46]().
*   **Fault Tolerance**: If one agent fails, others can continue functioning [08-multi-agent/README.md:46-47]().

Sources: [08-multi-agent/README.md:32-50]()

## Core Multi-Agent Orchestration Patterns

### Group Chat Pattern (Democratic Collaboration)

In a Group Chat, multiple agents communicate in a shared conversation space. A manager or a predefined protocol (like Round Robin) determines the next speaker.

```mermaid
graph TB
    User["User Input"] --> Manager["GroupChatManager"]
    Manager --> Agent1["Agent 1<br/>(Specialist A)"]
    Manager --> Agent2["Agent 2<br/>(Specialist B)"]
    Manager --> Agent3["Agent 3<br/>(Specialist C)"]
    
    Agent1 --> SharedContext["Shared Conversation Context"]
    Agent2 --> SharedContext
    Agent3 --> SharedContext
    
    SharedContext --> Manager
    Manager --> Response["Coordinated Response"]
```

*   **Implementation**: AutoGen uses `RoundRobinGroupChat` or `GroupChatManager` [02-explore-agentic-frameworks/README.md:231-262]().
*   **Data Flow**: Messages are broadcast to a shared history, allowing all agents to maintain state.

Sources: [08-multi-agent/README.md:83-91](), [02-explore-agentic-frameworks/README.md:231-262]()

### Hand-off Pattern (Sequential Processing)

The Hand-off pattern transfers control from one agent to another once specific criteria are met. This is ideal for linear workflows like customer support escalation.

```mermaid
graph LR
    Input["Initial Request"] --> Agent1["Agent 1<br/>(Triage)"]
    Agent1 --> Decision1{Transfer<br/>Criteria}
    Decision1 -->|Condition Met| Agent2["Agent 2<br/>(Specialist)"]
    Agent2 --> Decision2{Transfer<br/>Criteria}
    Decision2 -->|Condition Met| Agent3["Agent 3<br/>(Finalizer)"]
    Agent3 --> Output["Final Result"]
```

*   **Implementation**: In MAF, this is achieved using `WorkflowBuilder.AddEdge()` to chain agents [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:86-90]().
*   **Example**: A "cancel trip" request split into sub-agents for flight, hotel, and car rental [01-intro-to-ai-agents/README.md:71-71]().

Sources: [08-multi-agent/README.md:93-101](), [14-microsoft-agent-framework/code-samples/14-handoff.ipynb]()

### Collaborative Filtering (Parallel Expertise)

This pattern involves multiple agents working concurrently on the same problem from different perspectives, then synthesizing results.

```mermaid
graph TB
    Input["User Query"] --> Distributor["Task Distributor"]
    
    Distributor --> Expert1["Industry Expert<br/>Agent"]
    Distributor --> Expert2["Technical Analysis<br/>Agent"]
    Distributor --> Expert3["Fundamental Analysis<br/>Agent"]
    
    Expert1 --> Result1["Industry Perspective"]
    Expert2 --> Result2["Technical Metrics"]
    Expert3 --> Result3["Fundamental Data"]
    
    Result1 --> Synthesizer["Result Synthesizer"]
    Result2 --> Synthesizer
    Result3 --> Synthesizer
    
    Synthesizer --> FinalOutput["Comprehensive<br/>Recommendation"]
```

*   **Implementation**: MAF uses `AddFanOutEdge()` to broadcast and `AddFanInEdge()` to aggregate [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-61]().

Sources: [08-multi-agent/README.md:103-115](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-61]()

## Microsoft Agent Framework (MAF) Implementation Detail

MAF provides a structured `WorkflowBuilder` to define agent relationships.

### Sequential Workflow
Implemented by chaining `AddEdge` calls. For example, a furniture sales workflow:
1.  `SalesAnalysisAgent`
2.  `PriceEstimationAgent`
3.  `QuoteGenerationAgent`

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:86-90]()

### Concurrent Workflow (Fan-Out/Fan-In)
Requires two specialized executors:
*   `ConcurrentStartExecutor`: Uses `context.SendMessageAsync()` to trigger multiple agents simultaneously [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:80-95]().
*   `ConcurrentAggregationExecutor`: Collects responses into a list and yields a single aggregated `ChatMessage` [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:110-125]().

### Conditional Workflow
Uses predicates to route data dynamically.
```csharp
.AddEdge(contentReviewerExecutor, publishExecutor, 
         condition: reviewResult => reviewResult is ReviewResult r && r.Result == "Yes")
```
[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:160-165]()

Sources: [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:1-126](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-127](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:1-291]()

## Composition Example: Refund Process

The refund process demonstrates pattern composition where specialized "Expertise Units" interact.

### Expertise Units
| Agent | Role | Pattern Usage |
| :--- | :--- | :--- |
| `CustomerAgent` | Initiator | Sequential (Start) |
| `SellerAgent` | Evaluator | Conditional (Approve/Reject) |
| `ShippingAgent` | Logistics | Parallel (with Payment) |
| `PaymentAgent` | Financials | Parallel (with Shipping) |
| `ComplianceAgent` | Oversight | Background Monitor |

### Data Flow Diagram
This diagram bridges Natural Language concepts to the `WorkflowBuilder` logic used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ["'I want a refund'"]
        DEC["'Is this valid?'"]
        ACT["'Process money and return'"]
    end

    subgraph "Code Entity Space (Microsoft Agent Framework)"
        direction TB
        WB["WorkflowBuilder"]
        EA["SellerAgent (AIAgent)"]
        PA["PaymentAgent (AIAgent)"]
        SA["ShippingAgent (AIAgent)"]
        
        WB -- "AddEdge" --> EA
        EA -- "AddEdge(condition: IsApproved)" --> PA
        EA -- "AddEdge(condition: IsApproved)" --> SA
        PA -- "AddFanInEdge" --> Aggregator["ResultAggregator"]
        SA -- "AddFanInEdge" --> Aggregator
    end

    REQ -.-> EA
    DEC -.-> EA
    ACT -.-> PA
```

Sources: [08-multi-agent/README.md:117-145](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:150-180]()

## Visibility and Trust

### Multi-Agent Visibility
Tracking interactions is essential for debugging. Observability tools (e.g., Langfuse, Microsoft Foundry) represent agent runs as **Traces** (complete tasks) and **Spans** (individual agent steps) [10-ai-agents-production/README.md:22-26]().

### Human-in-the-Loop
In complex multi-agent systems, agents must be instructed when to ask for human intervention (e.g., confirming a high-value refund) [08-multi-agent/README.md:63-64](). In AutoGen, this is managed by the `UserProxyAgent` [02-explore-agentic-frameworks/README.md:280-285]().

Sources: [08-multi-agent/README.md:65-78](), [10-ai-agents-production/README.md:20-40](), [06-building-trustworthy-agents/README.md:156-182]()

---

# Page: Metacognition Pattern

# Metacognition Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/it/05-agentic-rag/README.md](translations/it/05-agentic-rag/README.md)
- [translations/ja/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md](translations/ja/02-explore-agentic-frameworks/azure-ai-foundry-agent-creation.md)
- [translations/ja/05-agentic-rag/README.md](translations/ja/05-agentic-rag/README.md)
- [translations/ja/08-multi-agent/README.md](translations/ja/08-multi-agent/README.md)
- [translations/ja/09-metacognition/README.md](translations/ja/09-metacognition/README.md)
- [translations/lt/05-agentic-rag/README.md](translations/lt/05-agentic-rag/README.md)

</details>



This document describes the Metacognition Pattern, an agentic design pattern where AI agents evaluate and adjust their own reasoning processes based on self-awareness and past experiences. The pattern enables agents to track preferences, self-correct errors, and iteratively improve recommendations through explicit reasoning about their decision-making strategies.

For information about multi-agent collaboration patterns, see [Multi-Agent Patterns](#4.4). For planning and task decomposition, see [Planning Pattern](#4.3). For iterative retrieval refinement, see [Agentic RAG Pattern](#4.2).

## Pattern Definition

Metacognition in AI agents refers to the ability to "think about thinking"—explicitly reasoning about internal processes and decision-making strategies. This differs from simple context retention in two fundamental ways:

**Simple Context Retention:**
- Stores past conversations in `ChatHistoryAgentThread` [09-metacognition/code_samples/09-semantic-kernel.ipynb:149]()
- Retrieves prior messages to maintain continuity
- Uses historical data as input but does not analyze decision patterns

**True Metacognition:**
- Explicitly tracks *why* decisions were made (e.g., "I prioritized cheaper flights because...") [09-metacognition/README.md:32]()
- Identifies patterns in past mistakes ("I over-relied on user preferences from last time") [09-metacognition/README.md:34]()
- Modifies decision-making strategies, not just final outputs [09-metacognition/README.md:34]()
- Maintains structured preference objects that evolve across sessions [09-metacognition/code_samples/09-semantic-kernel.ipynb:102]()

The distinction is captured in the agent's ability to reason about its reasoning: a metacognitive agent notes that its method of ranking attractions by popularity is flawed when users repeatedly mention "too crowded," prompting a strategic adjustment rather than just filtering specific attractions [09-metacognition/README.md:35]().

Sources: [09-metacognition/README.md:1-42]()

## Core Components

### Agent Architecture

Title: Metacognitive Agent Architecture and Data Flow
```mermaid
graph TB
    UserInput["User Input"] --> Agent["ChatCompletionAgent"]
    Agent --> Thread["ChatHistoryAgentThread"]
    Agent --> Preferences["customer_preferences Object"]
    Agent --> Plugins["Plugin Tools<br/>(DestinationsPlugin)"]
    
    Thread --> ConversationHistory["Conversation History"]
    Preferences --> PreferenceTracking["Preference Tracking<br/>- Flight times<br/>- Destinations<br/>- Constraints"]
    
    Plugins --> GetDestinations["get_destinations()"]
    Plugins --> GetFlightTimes["get_flight_times(destination)"]
    
    Agent --> Reasoning["Metacognitive Reasoning"]
    Reasoning --> SelfReflection["Self-Reflection:<br/>Analyze past decisions"]
    Reasoning --> StrategyAdjustment["Strategy Adjustment:<br/>Modify approach"]
    Reasoning --> ErrorCorrection["Error Correction:<br/>Identify patterns"]
    
    Reasoning --> Response["Agent Response<br/>with Justification"]
    
    subgraph "State Management"
        Thread
        Preferences
    end
    
    subgraph "Tool Layer"
        Plugins
        GetDestinations
        GetFlightTimes
    end
```

The metacognitive agent architecture consists of:

1.  **`ChatCompletionAgent`**: The primary agent instance configured with service, plugins, name, and instructions [09-metacognition/code_samples/09-semantic-kernel.ipynb:121-127]().
2.  **`ChatHistoryAgentThread`**: Maintains conversation history and state across turns [09-metacognition/code_samples/09-semantic-kernel.ipynb:149]().
3.  **Preference Storage**: Structured objects (e.g., `customer_preferences`) that track learned information [09-metacognition/code_samples/09-semantic-kernel.ipynb:102]().
4.  **Plugin System**: Tools like `DestinationsPlugin` that provide callable functions [09-metacognition/code_samples/09-semantic-kernel.ipynb:31-63]().

Sources: [09-metacognition/code_samples/09-semantic-kernel.ipynb:1-127](), [09-metacognition/README.md:48-56]()

### Metacognitive Instruction Design

The critical enabler of metacognitive behavior is the system instruction. The instruction must explicitly direct the agent to:

*   **Maintain preference objects**: "MAINTAIN a customer_preferences object throughout the conversation" [09-metacognition/code_samples/09-semantic-kernel.ipynb:102]().
*   **Record decisions**: "RECORD their chosen flight time in the customer_preferences object" [09-metacognition/code_samples/09-semantic-kernel.ipynb:104]().
*   **Apply learned patterns**: "For ALL subsequent flight inquiries to ANY destination, AUTOMATICALLY apply their existing preferred flight time" [09-metacognition/code_samples/09-semantic-kernel.ipynb:105-106]().
*   **Explain reasoning**: "Based on your previous preference for [time] flights, I recommend..." [09-metacognition/code_samples/09-semantic-kernel.ipynb:107-108]().
*   **Self-reflect on quality**: "When giving any timed suggestions, reflect if the time frames are reasonable. Respond again if not." [09-metacognition/code_samples/09-semantic-kernel.ipynb:117]().

Sources: [09-metacognition/code_samples/09-semantic-kernel.ipynb:91-120]()

## Implementation Flow

### Metacognitive Agent Loop

Title: Learning and Preference Application Loop
```mermaid
sequenceDiagram
    participant User
    participant Agent as ChatCompletionAgent
    participant Thread as ChatHistoryAgentThread
    participant Prefs as customer_preferences
    participant Plugin as DestinationsPlugin
    
    User->>Agent: "Book me a flight to Barcelona"
    Agent->>Thread: Load conversation history
    Thread-->>Agent: (No prior preferences)
    Agent->>User: "What is your preferred flight time?"
    
    User->>Agent: "I prefer a later flight"
    Agent->>Plugin: get_flight_times("Barcelona")
    Plugin-->>Agent: ["08:30 AM", "02:15 PM", "10:45 PM"]
    Agent->>Prefs: RECORD preference: later_flights = true
    Agent->>User: "Recommending 10:45 PM flight"
    
    User->>Agent: "Too late, choose earliest"
    Agent->>Prefs: UPDATE preference: earlier_flights = true
    Agent->>User: "Booked 08:30 AM flight"
    
    Note over Agent,Prefs: Metacognitive Memory Formed
    
    User->>Agent: "Book me a flight to Paris"
    Agent->>Thread: Load conversation history
    Agent->>Prefs: RETRIEVE preference: earlier_flights = true
    Agent->>Plugin: get_flight_times("Paris")
    Plugin-->>Agent: ["06:45 AM", "12:30 PM", "07:15 PM"]
    Agent->>User: "Based on your previous preference<br/>for earlier flights, recommending<br/>06:45 AM without asking"
```

The key distinction in this flow is the explicit preference retrieval and application without re-prompting the user. The agent reasons: "I learned earlier that this user prefers morning flights, so I will apply that learning to this new destination" [09-metacognition/code_samples/09-semantic-kernel.ipynb:105-106]().

Sources: [09-metacognition/code_samples/09-semantic-kernel.ipynb:138-221](), [09-metacognition/README.md:93-133]()

## Semantic Kernel Implementation

### Agent Configuration

The `ChatCompletionAgent` is initialized with critical parameters:

```python
agent = ChatCompletionAgent(
    service=chat_completion_service,
    plugins=[DestinationsPlugin()],
    name=AGENT_NAME,
    instructions=AGENT_INSTRUCTIONS,
)
```

*   **`service`**: `OpenAIChatCompletion` instance connected to the LLM [09-metacognition/code_samples/09-semantic-kernel.ipynb:72-81]().
*   **`plugins`**: List of plugin instances providing tools decorated with `@kernel_function` [09-metacognition/code_samples/09-semantic-kernel.ipynb:31-63]().
*   **`instructions`**: System prompt containing metacognitive directives [09-metacognition/code_samples/09-semantic-kernel.ipynb:90-120]().

### Plugin Definition

Plugins use the `@kernel_function` decorator to expose callable tools [03-agentic-design-patterns/README.md:55]():

```python
class DestinationsPlugin:
    @kernel_function(description="Provides a list of vacation destinations.")
    def get_destinations(self) -> Annotated[str, "Returns the specials from the menu."]:
        return """
        Barcelona, Spain
        Paris, France
        """
```

Sources: [09-metacognition/code_samples/09-semantic-kernel.ipynb:31-63](), [04-tool-use/README.md:208-243]()

## Corrective RAG Approach

Corrective RAG extends the Metacognition Pattern by adding iterative refinement loops for retrieval quality. The agent evaluates retrieved information, identifies deficiencies, and re-queries until satisfactory results are obtained [05-agentic-rag/README.md:7]().

Title: Corrective RAG Iterative Refinement
```mermaid
graph TB
    UserQuery["User Query"] --> InitialRetrieval["Initial Retrieval"]
    InitialRetrieval --> EvaluateQuality["Evaluate Quality:<br/>Is information sufficient?"]
    
    EvaluateQuality -->|"Yes"| GenerateResponse["Generate Response"]
    EvaluateQuality -->|"No"| IdentifyGaps["Identify Gaps:<br/>What's missing?"]
    
    IdentifyGaps --> RefineQuery["Refine Query Strategy"]
    RefineQuery --> SelectAlternative["Select Alternative Tool:<br/>- Vector search<br/>- SQL query<br/>- Web search"]
    SelectAlternative --> SecondaryRetrieval["Secondary Retrieval"]
    SecondaryRetrieval --> EvaluateQuality
    
    GenerateResponse --> MetacognitiveReflection["Metacognitive Reflection:<br/>Why did initial retrieval fail?<br/>Update retrieval strategy"]
```

The Corrective RAG flow implements three metacognitive steps:
1.  **Quality Assessment**: Explicitly evaluate whether retrieved documents answer the query [05-agentic-rag/README.md:39]().
2.  **Gap Analysis**: Identify what information is missing or irrelevant [05-agentic-rag/README.md:55]().
3.  **Strategy Adjustment**: Choose alternative retrieval methods based on gap analysis [05-agentic-rag/README.md:41]().

Sources: [09-metacognition/README.md:241-278](), [05-agentic-rag/README.md:32-43]()

## Metacognition vs. Context Retention

| Aspect | Simple Context Retention | Metacognition Pattern |
| :--- | :--- | :--- |
| **Memory Mechanism** | Stores conversation in `ChatHistoryAgentThread` | Stores conversation + structured preference objects |
| **Decision Process** | Uses past data as input | Analyzes past decision patterns and adjusts strategy |
| **Reasoning Transparency** | Implicit (no explanation of why) | Explicit ("Based on your previous preference for...") |
| **Learning Scope** | Single conversation context | Cross-conversation pattern recognition |

Sources: [09-metacognition/README.md:30-42](), [09-metacognition/code_samples/09-semantic-kernel.ipynb:102-110]()

## Production Considerations

### Self-Reflection Mechanisms

Metacognitive agents implement self-assessment through:
1.  **Quality Checks**: "reflect if the time frames are reasonable" [09-metacognition/code_samples/09-semantic-kernel.ipynb:117]().
2.  **Fallback Logic**: If primary tool fails, automatically try backup [10-ai-agents-production/code_samples/10-semantic-kernel.ipynb:110-111]().
3.  **Feedback Loops**: Use user feedback to adjust preference storage [09-metacognition/README.md:115-118]().

### Observability

Metacognitive decisions should be traced for debugging. Tools like Langfuse or Microsoft Foundry instrument agent runs to capture preference evolution [10-ai-agents-production/README.md:22-27](). Using OpenTelemetry (OTel) allows capturing spans for individual steps like tool calls and reasoning cycles [10-ai-agents-production/README.md:67-69]().

Sources: [09-metacognition/code_samples/09-semantic-kernel.ipynb:178-201](), [10-ai-agents-production/README.md:62-90]()

---

# Page: Advanced Capabilities

# Advanced Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [15-browser-use/15-browser-user.ipynb](15-browser-use/15-browser-user.ipynb)
- [15-browser-use/README.md](15-browser-use/README.md)
- [15-browser-use/llms.txt](15-browser-use/llms.txt)

</details>



This section introduces advanced techniques that extend AI agent capabilities beyond core patterns. These capabilities address production challenges such as long-term reliability, cross-agent collaboration, and the limitations of finite context windows.

The four main areas of advanced capabilities are:

- **Agentic Protocols** ([Agentic Protocols](#5.1)): Standardized communication protocols including **Model Context Protocol (MCP)** for tool discovery, **Agent-to-Agent (A2A)** for inter-agent communication, and **Natural Language Web (NLWeb)** for web integration [11-agentic-protocols/README.md:7-18]().
- **Context Engineering** ([Context Engineering](#5.2)): Strategies for managing the context window, including chat history reduction via `ChatHistorySummarizationReducer`, the **scratchpad pattern** for persistent session notes, and handling failure modes like poisoning or distraction [12-context-engineering/README.md:13-32]().
- **Agent Memory Systems** ([Agent Memory Systems](#5.3)): Implementation of persistent memory (short-term, long-term, persona, episodic) using frameworks like **Mem0** and **Cognee** to enable self-improving agents [13-agent-memory/README.md:20-35]().
- **Browser Use Agents** ([Browser Use Agents](#5.4)): **Computer Use Agents (CUA)** that interact with websites via browser automation, combining the `Browser-Use` library with Playwright and vision-based reasoning [15-browser-use/README.md:1-6]().

## Relationship to Core Patterns

Advanced capabilities provide the infrastructure that enables core design patterns to scale for production use.

```mermaid
graph TB
    subgraph "Core Agent Patterns (Section 4)"
        ToolUse["Tool Use Pattern"]
        RAG["Agentic RAG Pattern"]
        Planning["Planning Pattern"]
        MultiAgent["Multi-Agent Pattern"]
    end
    
    subgraph "Advanced Capabilities (Section 5)"
        Protocols["Agentic Protocols<br/>(MCP, A2A, NLWeb)"]
        Context["Context Engineering<br/>(Summarization, Scratchpad)"]
        Memory["Memory Systems<br/>(Mem0, Cognee, Knowledge Graphs)"]
        Browser["Browser Use<br/>(CUA, Playwright, Vision)"]
    end
    
    ToolUse --> Protocols
    RAG --> Memory
    Planning --> Context
    MultiAgent --> Protocols
    ToolUse --> Browser
    
    Protocols --> Production["Production-Ready<br/>Agent Systems"]
    Context --> Production
    Memory --> Production
    Browser --> Production
```
**Diagram: Advanced capabilities as infrastructure for core patterns**

Sources: [11-agentic-protocols/README.md:7-18](), [12-context-engineering/README.md:33-58](), [13-agent-memory/README.md:42-55](), [15-browser-use/README.md:11-14]()

## Advanced Capability Implementation Map

The following diagram maps high-level capabilities to specific code entities and libraries used in the repository.

```mermaid
graph LR
    subgraph "Agent Orchestration"
        Agent["ChatAgent / AssistantAgent"]
        Thread["AgentThread / AgentSession"]
    end
    
    subgraph "Standardized Protocols"
        MCP["MCP Server<br/>(Tool Discovery)"]
        A2A["A2A Protocol<br/>(Agent Card / Artifact)"]
    end
    
    subgraph "State & Context"
        Reducer["ChatHistorySummarizationReducer"]
        Scratchpad["Scratchpad (Runtime Object)"]
    end
    
    subgraph "Persistence Layer"
        Mem0["Mem0<br/>(User Preferences)"]
        Cognee["Cognee<br/>(Knowledge Graph)"]
        Search["Azure AI Search<br/>(Vector Store)"]
    end
    
    subgraph "Environment Interaction"
        B_Use["Browser-Use Agent"]
        PW["Playwright / CDP"]
    end
    
    Agent --> MCP
    Agent --> A2A
    Thread --> Reducer
    Agent --> Scratchpad
    Agent --> Mem0
    Agent --> Cognee
    Cognee --> Search
    Agent --> B_Use
    B_Use --> PW
```
**Diagram: Technical mapping of capabilities to codebase entities**

Sources: [11-agentic-protocols/README.md:33-50](), [11-agentic-protocols/README.md:87-102](), [12-context-engineering/README.md:79-96](), [13-agent-memory/README.md:20-25](), [14-microsoft-agent-framework/README.md:137-145](), [15-browser-use/README.md:58-67]()

## Summary of Capabilities

### 5.1 Agentic Protocols
Protocols provide the "universal adapter" for agents. **MCP** enables dynamic tool discovery, allowing agents to query a server for capabilities rather than having tools hard-coded [11-agentic-protocols/README.md:53-56](). **A2A** uses **Agent Cards** and **Artifacts** to allow agents from different vendors to collaborate on tasks [11-agentic-protocols/README.md:87-102](). **NLWeb** allows agents to discover and interact with website content via natural language interfaces [11-agentic-protocols/README.md:17-18]().
For details, see [Agentic Protocols](#5.1).

### 5.2 Context Engineering
While prompt engineering focuses on static instructions, **Context Engineering** manages the dynamic flow of information [12-context-engineering/README.md:37-40](). Key strategies include **Agent Scratchpads** for session-specific notes [12-context-engineering/README.md:79-81]() and **Chat History Reduction** (summarization or trimming) to stay within model token limits [12-context-engineering/README.md:85-87]().
For details, see [Context Engineering](#5.2).

### 5.3 Agent Memory Systems
Memory transforms stateless applications into self-improving systems [13-agent-memory/README.md:4-6](). This includes **Short-Term Memory** via `AgentSession` for active context [13-agent-memory/README.md:68-72]() and **Long-Term Memory** for user preferences and facts that persist across sessions [13-agent-memory/README.md:78-82](). Advanced implementations like **Cognee** use knowledge graphs and vector embeddings for intelligent retrieval [13-agent-memory/README.md:24-25]().
For details, see [Agent Memory Systems](#5.3).

### 5.4 Browser Use Agents
**Computer Use Agents (CUA)** go beyond APIs to interact with the web as a human would [15-browser-use/README.md:1-3](). These agents use **vision-enabled reasoning** (e.g., Azure OpenAI GPT-4 Vision) to "see" page layouts and extract data [15-browser-use/15-browser-user.ipynb:58-62](). The workflow often involves a hybrid of an **Agent** for dynamic navigation and an **Actor** for precise, predictable control [15-browser-use/README.md:71-80]().
For details, see [Browser Use Agents](#5.4).

## Capability Comparison

| Capability | Primary Purpose | Key Code Symbols / Tools |
| :--- | :--- | :--- |
| **MCP** | Dynamic Tool Access | `MCP Client`, `MCP Server` |
| **A2A** | Cross-Agent Collaboration | `AgentCard`, `Artifact`, `AgentExecutor` |
| **Context Management** | Window Optimization | `ChatHistorySummarizationReducer`, `Scratchpad` |
| **Memory** | Long-term Persistence | `Mem0`, `Cognee`, `AgentSession` |
| **Browser Use** | UI Interaction | `Browser-Use`, `Playwright`, `CDP` |

Sources: [11-agentic-protocols/README.md:33-42](), [11-agentic-protocols/README.md:83-100](), [12-context-engineering/README.md:71-96](), [13-agent-memory/README.md:20-25](), [15-browser-use/README.md:1-6]()

---

# Page: Agentic Protocols

# Agentic Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py](11-agentic-protocols/code_samples/mcp-agents/server/event_store.py)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [translations/ja/11-agentic-protocols/README.md](translations/ja/11-agentic-protocols/README.md)

</details>



## Purpose and Scope

This document describes three standardized communication protocols for AI agent systems: **Model Context Protocol (MCP)**, **Agent-to-Agent Protocol (A2A)**, and **Natural Language Web (NLWeb)**. These protocols enable agents to discover tools, communicate with other agents, and interact with web content in standardized ways.

MCP provides universal tool discovery and invocation. A2A enables multi-agent collaboration across different organizations and platforms. NLWeb makes website content accessible to AI agents through natural language interfaces.

For information about implementing agent memory and context management strategies that complement these protocols, see [Context Engineering](#5.2) and [Agent Memory Systems](#5.3). For details on specific agent frameworks that implement these protocols, see [Microsoft Agent Framework](#3.4).

Sources: [11-agentic-protocols/README.md:1-175]()

---

## Model Context Protocol (MCP)

### Overview

The Model Context Protocol provides a standardized client-server architecture for exposing tools and data sources to Large Language Models. MCP acts as a "universal adaptor" enabling dynamic tool discovery, eliminating the need for hardcoded API integrations. [11-agentic-protocols/README.md:27-31]()

Unlike traditional API calls that require static integration code, MCP allows agents to query available tools at runtime and invoke them through a consistent interface. This supports the "integrate once, use everywhere" pattern across different LLMs and frameworks. [11-agentic-protocols/README.md:55-56]()

Sources: [11-agentic-protocols/README.md:27-60](), [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:81-90]()

### MCP Architecture

```mermaid
graph TB
    subgraph "Host Application"
        Host["LLM Application<br/>(e.g., VSCode, Agent)"]
        Client["MCP Client<br/>Maintains connection"]
    end
    
    subgraph "MCP Server Process"
        Server["MCP Server<br/>Exposes capabilities"]
        Tools["Tools<br/>(functions to invoke)"]
        Resources["Resources<br/>(data to retrieve)"]
        Prompts["Prompts<br/>(templates)"]
    end
    
    Host -->|"Starts connection"| Client
    Client <-->|"stdio/HTTP"| Server
    Server --> Tools
    Server --> Resources
    Server --> Prompts
    
    Tools -->|"Example"| GetWeather["get_weather()"]
    Resources -->|"Example"| FileContent["file_contents.txt"]
    Prompts -->|"Example"| Template["booking_template"]
```

**Core Components:**

| Component | Description | Role |
|-----------|-------------|------|
| **Host** | LLM application (VSCode, Agent) | Initiates server connections [11-agentic-protocols/README.md:37-38]() |
| **Client** | Connection manager within host | Maintains 1:1 server connection [11-agentic-protocols/README.md:39-40]() |
| **Server** | Lightweight service process | Exposes tools, resources, prompts [11-agentic-protocols/README.md:41-42]() |
| **Tools** | Callable functions with schemas | Execute actions (e.g., API calls) [11-agentic-protocols/README.md:45-46]() |
| **Resources** | Read-only data items | Provide text/binary content [11-agentic-protocols/README.md:47-48]() |
| **Prompts** | Predefined templates | Enable complex workflows [11-agentic-protocols/README.md:49-50]() |

Sources: [11-agentic-protocols/README.md:33-50](), [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:96-113]()

### MCP Implementation with Microsoft Agent Framework

In the Microsoft Agent Framework, MCP-style patterns are implemented using the `@tool` decorator to simulate discovery, or via direct integration with MCP servers. [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:119-125]()

**Key Implementation Entities:**

- `FoundryChatClient` - Connects to Azure AI Foundry models to power the agent. [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:69-74]()
- `@tool` - Decorator used to define functions that can be dynamically discovered by agents. [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:132-140]()
- `SimpleEventStore` / `PersistentEventStore` - Classes that enable MCP session resumption by storing and replaying JSONRPC events. [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:28-100]()

**Simulated Discovery Pattern:**

```python
@tool(approval_mode="never_require")
def search_accommodations(
    location: Annotated[str, "The city to search for accommodations"],
    check_in: Annotated[str, "Check-in date (YYYY-MM-DD)"],
    check_out: Annotated[str, "Check-out date (YYYY-MM-DD)"],
    guests: Annotated[int, "Number of guests"] = 2
) -> str:
    """Simulating an MCP-connected tool discovered at runtime."""
    # Logic to search listings...
    return results
```

Sources: [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb:132-162](), [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:1-145]()

---

## Agent-to-Agent Protocol (A2A)

### Overview

The Agent-to-Agent Protocol enables AI agents from different organizations and platforms to communicate, share context, and collaborate on tasks. [11-agentic-protocols/README.md:78-79]() Unlike MCP which connects agents to tools, A2A connects agents to other agents, creating distributed multi-agent systems. [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:75-78]()

Each A2A agent runs its own LLM, uses its own tools, and publishes an `Agent Card` describing its capabilities. Agents discover each other through these cards and delegate subtasks via standardized message passing. [11-agentic-protocols/README.md:87-94]()

Sources: [11-agentic-protocols/README.md:78-82](), [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:73-90]()

### A2A Architecture

```mermaid
graph TB
    subgraph "Travel Manager Agent"
        TravelAgent["TravelManagerAgent"]
        TravelLLM["Azure OpenAI"]
        TravelCard["AgentCard<br/>Task: Coordinate specialists"]
    end
    
    subgraph "Currency Exchange Agent"
        CurrencyAgent["CurrencyExchangeAgent"]
        CurrencyLLM["Azure OpenAI"]
        CurrencyCard["AgentCard<br/>Task: Exchange rates"]
    end
    
    subgraph "Activity Planner Agent"
        ActivityAgent["ActivityPlannerAgent"]
        ActivityLLM["Azure OpenAI"]
        ActivityCard["AgentCard<br/>Task: Local activities"]
    end
    
    User["User Request<br/>'Plan trip to Tokyo'"]
    
    User -->|"Request"| TravelAgent
    TravelAgent -->|"A2A: Delegate currency"| CurrencyAgent
    TravelAgent -->|"A2A: Delegate activities"| ActivityAgent
    
    CurrencyAgent -->|"Result"| TravelAgent
    ActivityAgent -->|"Result"| TravelAgent
    
    TravelAgent -->|"Synthesized Brief"| User
```

**Core Components:**

| Component | Description |
|-----------|-------------|
| **Agent Card** | Metadata including name, description, skills, and endpoint URL. [11-agentic-protocols/README.md:87-94]() |
| **Agent Executor** | Responsible for passing user chat context to remote agents. [11-agentic-protocols/README.md:96-98]() |
| **Artifact** | Work product containing results and descriptions sent through the protocol. [11-agentic-protocols/README.md:100-102]() |
| **Event Queue** | Handles updates and message passing to prevent premature connection closure. [11-agentic-protocols/README.md:104-106]() |

Sources: [11-agentic-protocols/README.md:83-107](), [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:79-88]()

### A2A Implementation with Microsoft Agent Framework

In production, A2A agents are instantiated using the `A2AAgent` class, which takes an `agent_card` and a `url`. [14-microsoft-agent-framework/README.md:90-94]()

**Agent Creation Pattern:**

```python
# Remote agent via A2A protocol
agent = A2AAgent(
    name=agent_card.name,
    description=agent_card.description,
    agent_card=agent_card,
    url="https://your-a2a-agent-host"
)
```

**Workflow Integration:**
The framework uses `WorkflowBuilder` to connect specialized agents into a sequential or concurrent pipeline that mirrors A2A message passing. [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:154-157]()

```python
workflow = WorkflowBuilder(start_executor=currency_agent) \
    .add_edge(currency_agent, activity_agent) \
    .add_edge(activity_agent, travel_manager) \
    .build()
```

Sources: [14-microsoft-agent-framework/README.md:90-94](), [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:106-157]()

---

## Natural Language Web (NLWeb)

### Overview

NLWeb makes website content accessible to AI agents through natural language interfaces. It acts as both a user-facing chat interface and an MCP server, allowing agents to query website data using the `ask()` method. [11-agentic-protocols/README.md:143-145]()

NLWeb ingests structured content (Schema.org, RSS), creates embeddings, stores them in vector databases, and exposes them through natural language queries. [11-agentic-protocols/README.md:156]() This enables accurate, grounded responses without hallucinations since results come from actual website data. [11-agentic-protocols/README.md:162]()

Sources: [11-agentic-protocols/README.md:132-136](), [11-agentic-protocols/README.md:154-165]()

### NLWeb Architecture

```mermaid
graph TB
    subgraph "Data Ingestion"
        Content["Website Content<br/>(Schema.org, RSS)"]
        Embeddings["Embedding Model<br/>(Vectorization)"]
        VectorDB["Vector Database<br/>(Azure AI Search/Qdrant)"]
    end
    
    subgraph "NLWeb Application"
        App["NLWeb Core Service"]
        Protocol["NLWeb Protocol<br/>(JSON/Schema.org)"]
        MCPServer["MCP Server Endpoint<br/>ask() method"]
    end
    
    subgraph "Agent Integration"
        ExternalAgent["External AI Agent"]
        MCPClient["MCP Client"]
    end
    
    Content --> Embeddings
    Embeddings --> VectorDB
    
    App -->|"Vector Search"| VectorDB
    
    ExternalAgent --> MCPClient
    MCPClient -->|"ask('hotel with pool')"| MCPServer
    MCPServer --> App
    App --> Protocol
    Protocol --> MCPClient
```

**Core Components:**

| Component | Description |
|-----------|-------------|
| **NLWeb Application** | The engine driving natural language capabilities. [11-agentic-protocols/README.md:140]() |
| **NLWeb Protocol** | Ruleset for interaction, returning JSON/Schema.org responses. [11-agentic-protocols/README.md:142]() |
| **MCP Server** | Allows other AI systems to share tools (e.g., `ask`) and data. [11-agentic-protocols/README.md:143-145]() |
| **Embedding Models** | Converts content into vector representations. [11-agentic-protocols/README.md:146-147]() |
| **Vector Database** | Stores embeddings (e.g., Azure AI Search, Qdrant, Milvus). [11-agentic-protocols/README.md:148-149]() |

Sources: [11-agentic-protocols/README.md:138-149]()

---

## Protocol Comparison

| Protocol | Connects | Discovery | Primary Data Format |
|----------|----------|-----------|---------------------|
| **MCP** | Agent to Tools/Data | Tool Listing/Schemas | JSON-RPC |
| **A2A** | Agent to Agent | Agent Cards | Structured Artifacts |
| **NLWeb** | Agent to Website | `ask()` MCP Method | JSON (Schema.org) |

Sources: [11-agentic-protocols/README.md:27-165]()

---

## Production Considerations

### Session Resumption and Persistence

For production MCP servers, the `PersistentEventStore` class uses SQLite to ensure that communication events are not lost during client reconnections. [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:88-100]()

- `store_event(stream_id, message)`: Persists JSONRPC messages to the `events` table. [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:127-134]()
- `replay_events_after(last_event_id, send_callback)`: Replays subsequent events for a specific stream to resume state. [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:147-156]()

### Multi-Agent Interoperability

The A2A protocol allows for **Cross-framework interop**, where an agent built in the Microsoft Agent Framework can delegate tasks to agents built in different frameworks, provided they are A2A-compliant. [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:188]()

Sources: [11-agentic-protocols/code_samples/mcp-agents/server/event_store.py:88-177](), [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb:182-192]()

---

# Page: Context Engineering

# Context Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [12-context-engineering/code_samples/12-chat_summarization.ipynb](12-context-engineering/code_samples/12-chat_summarization.ipynb)
- [12-context-engineering/code_samples/vacation_agent_scratchpad.md](12-context-engineering/code_samples/vacation_agent_scratchpad.md)
- [12-context-engineering/images/best-practices.png](12-context-engineering/images/best-practices.png)
- [12-context-engineering/images/context-types.png](12-context-engineering/images/context-types.png)
- [12-context-engineering/images/lesson-12-thumbnail.png](12-context-engineering/images/lesson-12-thumbnail.png)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [translations/ja/12-context-engineering/README.md](translations/ja/12-context-engineering/README.md)

</details>



## Purpose and Scope

This document explains how to manage the context window in AI agents to handle long-running conversations and complex tasks. Context Engineering addresses the practical challenge that Language Models have finite token limits, requiring strategies to add, remove, and compress information effectively over time.

For information about agent memory systems that persist across sessions, see [5.3 Agent Memory Systems](). For communication protocols between agents, see [5.1 Agentic Protocols]().

## What is Context Engineering?

Context Engineering is the systematic practice of managing the information available to an AI agent within its limited context window. Unlike prompt engineering, which focuses on static instructions, context engineering deals with the dynamic lifecycle of information as agents execute tasks over time [12-context-engineering/README.md:33-40]().

### Core Challenge

The fundamental constraint is token limits. As conversations grow, agents accumulate:
- Chat history from user interactions [12-context-engineering/README.md:55-56]().
- Tool execution results and feedback [12-context-engineering/README.md:53-54]().
- Retrieved knowledge from RAG systems [12-context-engineering/README.md:51-52]().
- System instructions and few-shot examples [12-context-engineering/README.md:48-49]().

Without active management, the context window fills up, causing degraded performance or failures [12-context-engineering/README.md:35-36]().

**Sources:** [12-context-engineering/README.md:1-58]()

## Context Types and Code Representations

AI agents work with several distinct types of context, each mapped to specific code constructs in the implementation:

**Natural Language to Code Entity Mapping: Context Types**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Instructions["Instructions<br/>(System messages, prompts)"]
        Knowledge["Knowledge<br/>(RAG results, facts)"]
        Tools["Tools<br/>(Function definitions, results)"]
        History["Conversation History<br/>(Chat messages)"]
        Preferences["User Preferences<br/>(Long-term data)"]
    end
    
    subgraph "Code Entity Space"
        AgentInstructions["agent.instructions"]
        PluginTools["agent.tools"]
        ThreadMessages["AgentThread"]
        ScratchpadFile["agent_scratchpad.md"]
        SessionObj["AgentSession"]
    end
    
    Instructions --> AgentInstructions
    Tools --> PluginTools
    History --> ThreadMessages
    History --> SessionObj
    Preferences --> ScratchpadFile
    Knowledge --> PluginTools
```

### Implementation Mapping

| Context Type | Code Entity | File Location |
|--------------|-------------|---------------|
| Instructions | `instructions` parameter in `create_agent` | [14-microsoft-agent-framework/README.md:65-87]() |
| Conversation History | `AgentThread` / `AgentSession` | [14-microsoft-agent-framework/README.md:137-142](), [13-agent-memory/README.md:72-73]() |
| Tools | `tools` parameter in `create_agent` or `run` | [14-microsoft-agent-framework/README.md:118-135]() |
| User Preferences | `agent_scratchpad.md` | [12-context-engineering/code_samples/vacation_agent_scratchpad.md:1-17]() |

**Sources:** [12-context-engineering/README.md:41-58](), [14-microsoft-agent-framework/README.md:65-151](), [13-agent-memory/README.md:72-73]()

## Chat History Reduction

### ChatHistorySummarizationReducer

The primary mechanism for managing context growth in the Microsoft Agent Framework is history reduction. While simple truncation drops oldest messages, summarization condenses them to retain key points [12-context-engineering/code_samples/12-chat_summarization.ipynb:84-90]().

**Code Execution Flow: History Reduction**
```mermaid
sequenceDiagram
    participant Agent as "ChatAgent"
    participant Thread as "AgentThread"
    participant Reducer as "ChatHistorySummarizationReducer"
    participant LLM as "AzureOpenAIChatClient"
    
    Agent->>Thread: run(message, thread)
    Thread->>Thread: append user message
    Thread->>Thread: check message count
    
    alt Count > threshold_count
        Thread->>Reducer: reduce()
        Reducer->>LLM: summarize(history)
        LLM-->>Reducer: summary text
        Reducer->>Thread: replace messages with summary
    end
    
    Agent->>LLM: call with reduced context
    LLM-->>Agent: response
```

### Configuration Parameters

The reducer is configured to balance detail retention with token savings:

| Parameter | Purpose |
|-----------|---------|
| `threshold_count` | Triggers reduction when message count exceeds this limit [12-context-engineering/code_samples/12-chat_summarization.ipynb:197]() |
| `target_count` | Reduces history to this specific number of condensed messages [12-context-engineering/code_samples/12-chat_summarization.ipynb:196]() |

**Sources:** [12-context-engineering/code_samples/12-chat_summarization.ipynb:82-90](), [12-context-engineering/code_samples/12-chat_summarization.ipynb:177-202]()

## Agent Scratchpad Pattern

### Architecture

The Agent Scratchpad allows an agent to take notes of relevant information outside the main context window [12-context-engineering/README.md:79-80](). This information is stored in a file or runtime object that survives context reduction or truncation [12-context-engineering/code_samples/12-chat_summarization.ipynb:15]() [12-context-engineering/README.md:80-81]().

**Natural Language to Code Entity Mapping: Scratchpad Workflow**
```mermaid
graph LR
    subgraph "Agent Execution"
        Agent["ChatAgent"]
        Thread["AgentThread"]
    end
    
    subgraph "Scratchpad Implementation"
        ReadFunc["read_scratchpad()"]
        UpdateFunc["update_scratchpad()"]
        MDFile["vacation_agent_scratchpad.md"]
    end
    
    Agent -- "1. Read Preferences" --> ReadFunc
    ReadFunc -- "IO" --> MDFile
    Agent -- "2. Update Status" --> UpdateFunc
    UpdateFunc -- "IO" --> MDFile
    
    Agent -. "Manages" .-> Thread
```

### Implementation Details

The scratchpad is typically implemented as a tool that the agent can call [12-context-engineering/code_samples/12-chat_summarization.ipynb:13-15]().

**Read Operation:**
The agent calls a function like `read_scratchpad` to retrieve stored preferences or task status [12-context-engineering/code_samples/12-chat_summarization.ipynb:109-112]().

**Write Operation:**
The agent calls `update_scratchpad` to record new information, such as budget changes or completed itinerary steps [12-context-engineering/code_samples/12-chat_summarization.ipynb:111-112]().

### File Format

The scratchpad uses a structured format to help the agent parse information efficiently:

[12-context-engineering/code_samples/vacation_agent_scratchpad.md:1-17]()
```markdown
# Agent Scratchpad

## User Preferences
- [2025-09-16 16:30:39] Budget: $3000 per person for a week
- [2025-09-16 16:30:39] Enjoys water sports, exploring local markets

## Completed Tasks
- [2025-09-16 16:30:52] Created Greek Islands itinerary
```

**Sources:** [12-context-engineering/README.md:79-81](), [12-context-engineering/code_samples/12-chat_summarization.ipynb:13-15](), [12-context-engineering/code_samples/vacation_agent_scratchpad.md:1-17]()

## Context Failure Modes

Managing context is necessary to prevent specific failure modes that degrade agent reliability [12-context-engineering/README.md:113-114]().

### Failure Types and Mitigations

| Failure Mode | Description | Mitigation Strategy |
|--------------|-------------|---------------------|
| **Poisoning** | Hallucinations enter the context and are treated as facts in later steps [12-context-engineering/README.md:115-117](). | Implement **Context Validation**; verify info before adding to memory [12-context-engineering/README.md:119](). |
| **Distraction** | Context becomes so large that the model loses focus on the current task [12-context-engineering/README.md:125-127](). | Use **Summarization** to reset focus by condensing history [12-context-engineering/README.md:129-130](). |
| **Confusion** | Too many tools or unnecessary context leads to incorrect tool calls [12-context-engineering/README.md:135-137](). | Implement **Tool Loadout Management** using RAG to select relevant tools [12-context-engineering/README.md:139-140](). |
| **Clash** | Contradictory information in context (e.g., changed preferences) [12-context-engineering/README.md:145-147](). | Use **Context Pruning** to remove outdated or conflicting entries [12-context-engineering/README.md:149-150](). |

### Detailed Example: Context Poisoning
In a travel scenario, an agent might hallucinate a non-existent direct flight. If this "fact" is saved to the context or scratchpad, the agent will repeatedly fail while trying to book it [12-context-engineering/README.md:121-122](). The solution is to validate flight details against a real-time API before adding them to the agent's working context [12-context-engineering/README.md:123-124]().

**Sources:** [12-context-engineering/README.md:113-153]()

## Context Engineering Strategies

### Planning Strategies
1. **Define Clear Results**: Determine what the world looks like when the agent is done [12-context-engineering/README.md:67]().
2. **Map the Context**: Identify what information is needed for the specific task [12-context-engineering/README.md:68]().
3. **Create Context Pipelines**: Build the mechanisms (RAG, tools, MCP) to fetch that information [12-context-engineering/README.md:69]().

### Practical Runtime Strategies
- **Multi-Agent Systems**: Distribute tasks across agents so each has its own smaller context window [12-context-engineering/README.md:88-89]().
- **Sandbox Environments**: Run code or process large documents in isolated environments, returning only results to the context [12-context-engineering/README.md:91-92]().
- **Runtime State Objects**: Use containers to store subtask results, keeping the active context focused on the current step [12-context-engineering/README.md:94-95]().

**Sources:** [12-context-engineering/README.md:59-96]()

---

# Page: Agent Memory Systems

# Agent Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [13-agent-memory/13-agent-memory-cognee.ipynb](13-agent-memory/13-agent-memory-cognee.ipynb)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [translations/en/.co-op-translator.json](translations/en/.co-op-translator.json)
- [translations/en/06-building-trustworthy-agents/README.md](translations/en/06-building-trustworthy-agents/README.md)
- [translations/en/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/en/13-agent-memory/README.md](translations/en/13-agent-memory/README.md)
- [translations/en/README.md](translations/en/README.md)
- [translations/es/.co-op-translator.json](translations/es/.co-op-translator.json)
- [translations/es/06-building-trustworthy-agents/README.md](translations/es/06-building-trustworthy-agents/README.md)
- [translations/es/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/es/13-agent-memory/README.md](translations/es/13-agent-memory/README.md)
- [translations/es/README.md](translations/es/README.md)
- [translations/fr/.co-op-translator.json](translations/fr/.co-op-translator.json)
- [translations/fr/06-building-trustworthy-agents/README.md](translations/fr/06-building-trustworthy-agents/README.md)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/fr/13-agent-memory/README.md](translations/fr/13-agent-memory/README.md)
- [translations/fr/README.md](translations/fr/README.md)
- [translations/hi/.co-op-translator.json](translations/hi/.co-op-translator.json)
- [translations/hi/06-building-trustworthy-agents/README.md](translations/hi/06-building-trustworthy-agents/README.md)
- [translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/hi/13-agent-memory/README.md](translations/hi/13-agent-memory/README.md)
- [translations/hi/README.md](translations/hi/README.md)
- [translations/ja/.co-op-translator.json](translations/ja/.co-op-translator.json)
- [translations/ja/06-building-trustworthy-agents/README.md](translations/ja/06-building-trustworthy-agents/README.md)
- [translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ja/13-agent-memory/README.md](translations/ja/13-agent-memory/README.md)
- [translations/ja/README.md](translations/ja/README.md)
- [translations/ko/.co-op-translator.json](translations/ko/.co-op-translator.json)
- [translations/ko/06-building-trustworthy-agents/README.md](translations/ko/06-building-trustworthy-agents/README.md)
- [translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ko/13-agent-memory/README.md](translations/ko/13-agent-memory/README.md)
- [translations/ko/README.md](translations/ko/README.md)

</details>



This document describes the memory management systems that enable AI agents to retain and recall information across sessions. Agent memory systems provide the foundation for self-improving agents that learn from past interactions and maintain user preferences over time.

For information about managing context within a single session, see [Context Engineering](#5.2). For details on communication protocols between agents, see [Agentic Protocols](#5.1).

## Purpose and Scope

Agent memory systems address the stateless nature of Large Language Models by implementing persistent storage and retrieval mechanisms. This document covers:

- **Memory type taxonomy** - Classification of working, short-term, long-term, persona, episodic, and entity memory.
- **Specialized memory frameworks** - Implementation details for Mem0 and Cognee.
- **Storage backends** - Session management with Redis and vector storage with Azure AI Search.
- **Implementation patterns** - Integration with Microsoft Agent Framework and Semantic Kernel.
- **Self-improving agent workflows** - Knowledge extraction and persistent state management.

Sources: [13-agent-memory/README.md:1-164](), [13-agent-memory/13-agent-memory-cognee.ipynb:1-50]()

## Memory Type Taxonomy

Agent memory is categorized into six distinct types, each serving a specific purpose in the agent's operation:

| Memory Type | Persistence | Purpose | Example Use Case |
|------------|-------------|---------|------------------|
| **Working Memory** | Single task | Immediate computation context | Current travel booking parameters [13-agent-memory/README.md:64-67]() |
| **Short-term Memory** | Single session | Conversation context | References within current dialogue [13-agent-memory/README.md:74-77]() |
| **Long-term Memory** | Cross-session | User preferences and history | Past trip preferences, injury avoidance [13-agent-memory/README.md:82-84]() |
| **Persona Memory** | Persistent | Agent role and personality | "Expert ski planner" identity [13-agent-memory/README.md:90-91]() |
| **Episodic Memory** | Persistent | Task execution history | Failed booking attempts, learned patterns [13-agent-memory/README.md:97-99]() |
| **Entity Memory** | Persistent | Extracted entities and events | Places visited, restaurants recommended [13-agent-memory/README.md:105-107]() |

### Working Memory

Working memory functions as a scratch space for the agent's current reasoning process. In implementation, this manifests as the most relevant information extracted from conversation history, focusing on requirements, proposals, decisions, and actions currently under consideration.

```mermaid
graph LR
    "ConversationHistory" --> "Extraction"
    "Extraction" --> "WorkingMemory[Working Memory]"
    "WorkingMemory" --> "AgentReasoning"
    "AgentReasoning" --> "NextAction"
```

**Diagram: Working Memory Flow**

Sources: [13-agent-memory/README.md:58-68]()

### Short-term Memory

Short-term memory retains information for the duration of a single conversation session. In the **Microsoft Agent Framework**, this maps to `AgentSession`, created via `agent.create_session()`. This context is kept available while the session is reused but is not persisted when the application restarts.

Sources: [13-agent-memory/README.md:68-73]()

### Long-term Memory

Long-term memory persists information across multiple sessions. This is important for personalization and is typically achieved through a database, vector index, or persistent store like **Azure AI Search**.

Sources: [13-agent-memory/README.md:78-84]()

## Memory Management Architectures

Two primary frameworks provide specialized memory capabilities: Mem0 and Cognee.

### Mem0 Architecture

Mem0 implements a two-phase memory pipeline that transforms conversations into structured memories.

```mermaid
graph TB
    subgraph "Phase 1: Extraction"
        "Messages[Agent Messages]" --> "LLM1[LLM Summarization]"
        "LLM1" --> "ExtractedMemories"
    end
    
    subgraph "Phase 2: Update"
        "ExtractedMemories" --> "LLM2[LLM Update Decision]"
        "LLM2" --> "AddMemory"
        "LLM2" --> "ModifyMemory"
        "LLM2" --> "DeleteMemory"
    end
    
    subgraph "Storage Layer"
        "AddMemory" --> "HybridStore[Hybrid Data Store]"
        "ModifyMemory" --> "HybridStore"
        "DeleteMemory" --> "HybridStore"
    end
```

**Diagram: Mem0 Memory Pipeline**

Sources: [13-agent-memory/README.md:122-128]()

### Cognee Architecture

Cognee provides a semantic memory system that transforms unstructured data into queryable knowledge graphs backed by embeddings.

```mermaid
graph TB
    subgraph "Data Ingestion"
        "DataSources" --> "cognee.add()"
        "cognee.add()" --> "cognee.cognify()"
    end
    
    subgraph "Dual Storage Layer"
        "cognee.cognify()" --> "KuzuGraphDB[Knowledge Graph]"
        "cognee.cognify()" --> "VectorStore[LanceDB/Azure AI Search]"
    end
    
    subgraph "Retrieval System"
        "KuzuGraphDB" --> "HybridRetrieval"
        "VectorStore" --> "HybridRetrieval"
        "HybridRetrieval" --> "cognee.search()"
    end
```

**Diagram: Cognee Dual-Store Architecture**

Cognee supports multiple search strategies including raw chunk lookup, vector similarity, and graph-aware traversal.

Sources: [13-agent-memory/README.md:129-148](), [13-agent-memory/13-agent-memory-cognee.ipynb:99-148]()

## Implementation Components

### Session Management with Redis

Redis provides the caching infrastructure for session-based memory in Cognee. This enables context retention across conversation turns.

```mermaid
graph TB
    "UserContext[user.id]" --> "SessionManager"
    "SessionManager" --> "RedisCache[get_cache_engine()]"
    
    subgraph "Cache Operations"
        "RedisCache" --> "StoreQA[Store Q&A Pairs]"
        "RedisCache" --> "RetrieveHistory[get_latest_qa()]"
    end
```

**Diagram: Redis Session Cache Architecture**

Key implementation details:
- Requires `CACHING=true` environment variable [13-agent-memory/13-agent-memory-cognee.ipynb:68-70]().
- Cache engine is obtained via `get_cache_engine()` [13-agent-memory/13-agent-memory-cognee.ipynb:621-625]().
- History retrieval supports a `last_n` parameter [13-agent-memory/13-agent-memory-cognee.ipynb:634-639]().

Sources: [13-agent-memory/13-agent-memory-cognee.ipynb:621-678]()

### Knowledge Graph Construction

Cognee's `cognify()` function processes raw data into structured knowledge graphs.

1. **Data Addition**: `cognee.add(text, node_set=["category"])` ingests text.
2. **Graph Construction**: `cognee.cognify()` extracts entities and creates relationships.
3. **Graph Enrichment**: `cognee.memify()` analyzes patterns to generate rules.

Sources: [13-agent-memory/13-agent-memory-cognee.ipynb:484-549]()

## Multi-Source Memory Retrieval

Cognee's search system enables agents to query across multiple memory sources simultaneously using `SearchType.GRAPH_COMPLETION`.

```mermaid
graph TB
    "Query" --> "cognee.search()"
    
    subgraph "Parallel Retrieval"
        "cognee.search()" --> "VectorSearch"
        "cognee.search()" --> "GraphTraversal"
        "cognee.search()" --> "SessionHistory"
    end
    
    "VectorSearch" --> "ResultAggregation"
    "GraphTraversal" --> "ResultAggregation"
    "SessionHistory" --> "ResultAggregation"
    "ResultAggregation" --> "FinalResponse"
```

**Diagram: Multi-Source Memory Retrieval**

Sources: [13-agent-memory/13-agent-memory-cognee.ipynb:574-600](), [13-agent-memory/13-agent-memory-cognee.ipynb:687-747]()

## Self-Improving Agent Pattern

The self-improving agent pattern uses a dedicated knowledge agent to observe conversations and extract information for future use.

```mermaid
graph TB
    "User" --> "MainAgent"
    "MainAgent" --> "KnowledgeAgent[Observer]"
    "KnowledgeAgent" --> "Extract[Extract Learning]"
    "Extract" --> "Store[Store in Vector DB]"
    
    "Store" -.-> "Retrieve[Retrieve Context]"
    "Retrieve" --> "MainAgent"
```

**Diagram: Self-Improving Agent Architecture**

This pattern allows the agent to:
- **Reflect**: Learn from past actions and outcomes [13-agent-memory/README.md:46]().
- **Personalize**: Use long-term memory to store user preferences like "likes coffee with a mountain view" [13-agent-memory/README.md:83-84]().

Sources: [13-agent-memory/README.md:144-162]()

---

# Page: Browser Use Agents

# Browser Use Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [15-browser-use/15-browser-user.ipynb](15-browser-use/15-browser-user.ipynb)
- [15-browser-use/README.md](15-browser-use/README.md)
- [15-browser-use/llms.txt](15-browser-use/llms.txt)
- [translations/ar/15-browser-use/README.md](translations/ar/15-browser-use/README.md)
- [translations/bn/15-browser-use/15-browser-user.ipynb](translations/bn/15-browser-use/15-browser-user.ipynb)
- [translations/bn/15-browser-use/README.md](translations/bn/15-browser-use/README.md)
- [translations/de/15-browser-use/README.md](translations/de/15-browser-use/README.md)
- [translations/it/15-browser-use/15-browser-user.ipynb](translations/it/15-browser-use/15-browser-user.ipynb)
- [translations/it/15-browser-use/README.md](translations/it/15-browser-use/README.md)
- [translations/mr/15-browser-use/README.md](translations/mr/15-browser-use/README.md)
- [translations/ne/15-browser-use/README.md](translations/ne/15-browser-use/README.md)
- [translations/pl/15-browser-use/README.md](translations/pl/15-browser-use/README.md)
- [translations/ru/15-browser-use/15-browser-user.ipynb](translations/ru/15-browser-use/15-browser-user.ipynb)
- [translations/ru/15-browser-use/README.md](translations/ru/15-browser-use/README.md)
- [translations/tr/15-browser-use/15-browser-user.ipynb](translations/tr/15-browser-use/15-browser-user.ipynb)
- [translations/tr/15-browser-use/README.md](translations/tr/15-browser-use/README.md)

</details>



Browser Use Agents, also known as Computer Use Agents (CUA), are autonomous entities designed to interact with websites in the same manner as a human user. Unlike traditional web scrapers or API-based automation that rely on fixed endpoints or brittle CSS selectors, these agents utilize vision-based reasoning to navigate, inspect, and extract data from dynamic web environments [15-browser-use/README.md:1-5]().

## Architecture and Core Integration

The implementation leverages a hybrid architecture combining high-level AI reasoning with low-level browser automation protocols. This is achieved through the integration of the **Browser-Use** library, **Playwright**, and the **Chrome DevTools Protocol (CDP)** [15-browser-use/README.md:12-13]().

### The Hybrid Workflow Pattern
1.  **Browser Management**: Playwright manages the browser lifecycle, handling the launching of Chrome/Chromium and managing page contexts [15-browser-use/15-browser-user.ipynb:38-40]().
2.  **CDP Connection**: By enabling CDP, both Playwright (for deterministic control) and the Browser-Use Agent (for AI reasoning) can operate within the same active browser session [15-browser-use/README.md:62]().
3.  **Vision-Enabled Reasoning**: Azure OpenAI (specifically GPT-4 Vision models) analyzes screenshots of the browser state to decide on the next action (e.g., "click the search button" or "scroll down") [15-browser-use/15-browser-user.ipynb:59-61]().
4.  **Structured Extraction**: Data is extracted from the visual and DOM state into type-safe Python objects using Pydantic schemas [15-browser-use/README.md:64]().

### System Entity Mapping
The following diagram illustrates how natural language tasks are translated into browser actions through the codebase entities.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Find cheapest Airbnb in Stockholm'"]
    end

    subgraph "Code Entity Space"
        Agent["Agent Class (Browser-Use)"]
        LLM["AzureChatOpenAI (Vision Model)"]
        Browser["Browser Class (Wraps Playwright)"]
        CDP["Chrome DevTools Protocol"]
        Schema["Pydantic Model (ListingData)"]
    end

    Task --> Agent
    Agent --> LLM
    Agent --> Browser
    Browser --> CDP
    LLM --> Schema
```
Sources: [15-browser-use/15-browser-user.ipynb:35-62](), [15-browser-use/README.md:58-67]()

## Implementation Components

### 1. Browser Lifecycle and CDP
The agent starts by establishing a connection to a browser instance. Using CDP allows the agent to "see" what is happening in real-time and provides a bridge for the LLM to send commands like `click`, `type`, or `scroll` [15-browser-use/README.md:62]().

### 2. Vision-Based Extraction
Instead of searching for specific HTML tags, the agent uses screenshots to identify information. For example, it can "read" prices directly from the rendered UI, which is more resilient to changes in the website's underlying code [15-browser-use/15-browser-user.ipynb:80-82]().

### 3. Structured Data with Pydantic
To ensure the extracted data is usable by downstream business logic, the agent maps its visual findings to a structured Pydantic model. This provides validation and type safety for fields such as listing titles, nightly prices, and ratings [15-browser-use/README.md:64-65]().

**Diagram: Data Flow for Structured Extraction**
```mermaid
graph LR
    "Web Page" -- "Screenshot" --> LLM["Azure OpenAI Vision"]
    LLM -- "Raw JSON" --> Pydantic["Pydantic Validator"]
    Pydantic -- "Typed Object" --> Logic["Python Business Logic"]
    Logic -- "Sort/Filter" --> Result["Final Output (Cheapest Stay)"]
```
Sources: [15-browser-use/README.md:60-67](), [15-browser-use/15-browser-user.ipynb:84-91]()

## Agent vs. Actor Patterns

A key design decision in browser automation is choosing between the **Agent** pattern and the **Actor** pattern.

| Feature | Agent (AI-Driven) | Actor (Deterministic) |
| :--- | :--- | :--- |
| **Element Finding** | Natural language, vision-based | CSS/XPath selectors |
| **Adaptability** | High (handles layout shifts) | Low (brittle to UI changes) |
| **Speed** | Slower (requires LLM inference) | Fast (direct execution) |
| **Complexity** | Handles unexpected pop-ups/states | Requires explicit branching logic |

The recommended approach is a **Hybrid Workflow**: Use an Agent for exploration and dynamic navigation (e.g., searching and handling pop-ups), then switch to direct page control or structured extraction once the target state is reached [15-browser-use/README.md:71-80]().

Sources: [15-browser-use/README.md:73-79](), [15-browser-use/README.md:83-89]()

## Best Practices for Browser Use

1.  **Strategic Delays**: Add delays after actions that trigger significant UI changes to allow the page to settle before the next vision analysis [15-browser-use/README.md:86]().
2.  **Screenshot Debugging**: Capture and log screenshots during each step of the agent's execution to simplify debugging of navigation failures [15-browser-use/README.md:87]().
3.  **Fallback Strategies**: Design agents to recognize and close common UI interruptions like cookie banners or newsletter pop-ups that might block the vision model's view [15-browser-use/README.md:88]().
4.  **Type Safety**: Always use structured output models (Pydantic) to avoid runtime errors when the LLM returns malformed data from a webpage [15-browser-use/README.md:85]().

Sources: [15-browser-use/README.md:81-90]()

---

# Page: Building Trustworthy Agents

# Building Trustworthy Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [README.md](README.md)
- [translations/hi/.co-op-translator.json](translations/hi/.co-op-translator.json)
- [translations/hi/06-building-trustworthy-agents/README.md](translations/hi/06-building-trustworthy-agents/README.md)
- [translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/hi/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/hi/13-agent-memory/README.md](translations/hi/13-agent-memory/README.md)
- [translations/hi/README.md](translations/hi/README.md)
- [translations/ja/.co-op-translator.json](translations/ja/.co-op-translator.json)
- [translations/ja/06-building-trustworthy-agents/README.md](translations/ja/06-building-trustworthy-agents/README.md)
- [translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ja/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ja/13-agent-memory/README.md](translations/ja/13-agent-memory/README.md)
- [translations/ja/README.md](translations/ja/README.md)
- [translations/ko/.co-op-translator.json](translations/ko/.co-op-translator.json)
- [translations/ko/06-building-trustworthy-agents/README.md](translations/ko/06-building-trustworthy-agents/README.md)
- [translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb](translations/ko/06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb)
- [translations/ko/13-agent-memory/README.md](translations/ko/13-agent-memory/README.md)
- [translations/ko/README.md](translations/ko/README.md)

</details>



## Purpose and Scope

This document covers security, safety, and trust mechanisms for AI agent systems. It details the threat model, defense-in-depth strategies, and implementation patterns for building agents that are safe, secure, and reliable in production environments.

For information about deployment monitoring and cost management, see [Production Deployment](#7). For multi-agent coordination patterns that include safety termination, see [Multi-Agent Patterns](#4.4). For tool access control, see [Tool Use Pattern](#4.1).

---

## System Message Framework

A robust system message (also called system prompt) is the foundational security control for AI agents. Unlike simple applications, agents require highly specific instructions that constrain behavior while enabling task completion.

### Meta-Prompting Architecture

The System Message Framework uses a meta-prompt approach where an LLM generates optimized system prompts for target agents. This provides scalability and consistency across multiple agents.

```mermaid
graph TB
    Developer["Developer Input<br/>(role, responsibilities, constraints)"]
    MetaPrompt["Meta System Message<br/>Expert at creating AI agent instructions"]
    LLM["LLM (gpt-4o)"]
    BasicPrompt["Basic Agent Description"]
    OptimizedPrompt["Optimized System Prompt<br/>(structured, detailed)"]
    Agent["Target Agent<br/>(e.g., Travel Agent)"]
    
    Developer --> BasicPrompt
    Developer --> MetaPrompt
    MetaPrompt --> LLM
    BasicPrompt --> LLM
    LLM --> OptimizedPrompt
    OptimizedPrompt --> Agent
```

**System Message Framework Process**

Sources: [06-building-trustworthy-agents/README.md:28-118]()

### Implementation Pattern

The framework follows four steps:

1. **Create Meta System Message**: Define an LLM as an expert prompt engineer.
2. **Create Basic Prompt**: Describe the agent's role and responsibilities.
3. **Generate Optimized Prompt**: Pass both through the LLM.
4. **Iterate and Improve**: Refine based on testing.

Example implementation:

[06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb:164-182]() demonstrates the pattern using `AssistantAgent` with structured instructions generated via this framework.

The meta prompt instructs: *"You are an expert at creating AI agent assistants. You will be provided a company name, role, responsibilities and other information that you will use to provide a system prompt for."* [06-building-trustworthy-agents/README.md:43-48]()

The generated output includes:
- Objective and role definition
- Key responsibilities breakdown
- Tone and style guidelines
- User interaction instructions
- Additional notes on policies and updates

Sources: [06-building-trustworthy-agents/README.md:28-118](), [06-building-trustworthy-agents/code_samples/06-human-in-the-loop.ipynb:1-154]()

---

## Threat Model and Defense-in-Depth

AI agents face unique security challenges because they autonomously interact with tools, data sources, and external systems. The threat model identifies five primary attack vectors.

### Threat Categories

```mermaid
graph LR
    subgraph Threats
        T1["T1: Prompt Injection<br/>Task Manipulation"]
        T2["T2: Unauthorized Access<br/>Critical Systems"]
        T3["T3: Resource Exhaustion<br/>Service Overload"]
        T4["T4: Data Poisoning<br/>Knowledge Base Corruption"]
        T5["T5: Cascading Errors<br/>Multi-Agent Failures"]
    end
    
    subgraph Attack_Vectors
        T1 --> V1["Malicious prompts<br/>override instructions"]
        T2 --> V2["Agents access<br/>sensitive APIs"]
        T3 --> V3["Infinite loops,<br/>excessive LLM calls"]
        T4 --> V4["Corrupted RAG data<br/>leads to bad outputs"]
        T5 --> V5["Error propagation<br/>across agent network"]
    end
```

**Five Primary Threat Categories for AI Agents**

Sources: [06-building-trustworthy-agents/README.md:120-154]()

### Threat Descriptions and Mitigations

| Threat | Description | Primary Mitigations |
|--------|-------------|---------------------|
| **Task and Instruction Manipulation** | Attackers change agent goals through prompt injection | Input validation, turn limiting, system message constraints |
| **Access to Critical Systems** | Compromise of agent-to-service communication | Need-only access, authentication, human approval gates |
| **Resource and Service Overloading** | High-volume requests cause system failures or costs | Rate limiting, turn limiting, request throttling |
| **Knowledge Base Poisoning** | Corrupted data in RAG systems leads to biased outputs | Data verification, source validation, regular audits |
| **Cascading Errors** | Failures propagate through multi-agent systems | Sandboxing, retry logic, fallback mechanisms |

Sources: [06-building-trustworthy-agents/README.md:126-154]()

---

## Defense-in-Depth Architecture

Security controls are organized into five layers, ensuring no single point of failure.

```mermaid
graph TB
    subgraph Design_Phase
        SystemMsg["System Message Framework<br/>Meta-prompt generation"]
        Metaprompt["Metaprompting<br/>LLM-optimized instructions"]
    end
    
    subgraph Runtime_Controls
        InputVal["Input Validation<br/>Content filtering"]
        TurnLimit["Turn Limiting<br/>Max iterations"]
        RateLimit["Rate Limiting<br/>Request throttling"]
        Auth["Authentication<br/>Access control"]
    end
    
    subgraph Data_Controls
        NeedOnly["Need-Only Access<br/>Least privilege"]
        DataVerify["Data Verification<br/>Source validation"]
        Sandboxing["Sandboxed Execution<br/>Isolated containers"]
    end
    
    subgraph Human_Oversight
        HITL["Human-in-the-Loop<br/>Approval gates"]
        Feedback["User Feedback<br/>Thumbs up/down"]
        Termination["TextMentionTermination<br/>Manual stop conditions"]
    end
    
    subgraph Observability
        Logging["Structured Logging<br/>Audit trails"]
        Monitoring["Real-time Monitoring<br/>Anomaly detection"]
        Eval["Automated Evaluation<br/>LLM-as-Judge"]
    end
    
    Design_Phase --> Runtime_Controls
    Runtime_Controls --> Data_Controls
    Data_Controls --> Human_Oversight
    Human_Oversight --> Observability
```

**Five-Layer Defense-in-Depth Security Architecture**

Sources: [06-building-trustworthy-agents/README.md:120-186]()

### Layer 1: Design Phase Controls

**System Message Framework**: Proactive security through well-designed instructions that embed constraints before deployment. [06-building-trustworthy-agents/README.md:27-35]()

**Metaprompting**: Uses LLMs to optimize prompts for clarity and constraint adherence, reducing attack surface. [06-building-trustworthy-agents/README.md:37-49]()

Sources: [06-building-trustworthy-agents/README.md:28-118]()

### Layer 2: Runtime Controls

**Input Validation**: Filters malicious prompts before they reach the LLM. Content safety services detect prompt injection attempts. [06-building-trustworthy-agents/README.md:130-131]()

**Turn Limiting**: Prevents infinite loops by setting maximum conversation turns. Example from the framework:
[06-building-trustworthy-agents/README.md:130-131]()

**Rate Limiting**: Throttles requests to prevent resource exhaustion attacks. [06-building-trustworthy-agents/README.md:144-145]()

**Authentication**: Controls which agents can access which tools and services. The codebase uses `AzureCliCredential` and `AzureAIProjectAgentProvider` for secure access. [02-explore-agentic-frameworks/README.md:87-92]()

Sources: [06-building-trustworthy-agents/README.md:126-154](), [06-building-trustworthy-agents/README.md:164-182]()

### Layer 3: Data Controls

**Need-Only Access**: Implements least privilege for tool invocation. Agents only get credentials for required services. [06-building-trustworthy-agents/README.md:138-139]()

**Data Verification**: Validates retrieved information before ingestion. Particularly important for RAG systems to prevent poisoning. [06-building-trustworthy-agents/README.md:150-151]()

**Sandboxed Execution**: Isolates agent execution to prevent direct system attacks. [06-building-trustworthy-agents/README.md:154-155]()

Example from tool use security considerations: Database connections should be read-only. For SQLite or Azure SQL, the app should be assigned a `SELECT`-only role to prevent SQL injection damage. [04-tool-use/README.md:35-36]()

Sources: [06-building-trustworthy-agents/README.md:126-154](), [04-tool-use/README.md:31-40]()

### Layer 4: Human Oversight

**Human-in-the-Loop (HITL)**: Critical safety layer where agents pause for human approval before executing sensitive operations. [06-building-trustworthy-agents/README.md:157-162]()

**Feedback Mechanisms**: Thumbs-up/down ratings flag problematic responses for review. [10-ai-agents-production/README.md:53-54]()

**Termination Conditions**: Manual circuit breakers allow humans to stop agent execution. [06-building-trustworthy-agents/README.md:168-172]()

Sources: [06-building-trustworthy-agents/README.md:156-182](), [08-multi-agent/README.md:63-64]()

### Layer 5: Observability

**Structured Logging**: All security controls feed into audit trails for forensic analysis. [10-ai-agents-production/README.md:38-39]()

**Real-time Monitoring**: Detects anomalies like sudden cost spikes or error rate increases. [10-ai-agents-production/README.md:47-52]()

**Automated Evaluation**: LLM-as-Judge provides quality gates to catch harmful outputs. [10-ai-agents-production/README.md:59-60]()

Sources: [06-building-trustworthy-agents/README.md:120-186](), [10-ai-agents-production/README.md:40-60]()

---

## Human-in-the-Loop Pattern

HITL creates a flow where users provide feedback, approval, or termination during agent execution. Users act as agents in a multi-agent system.

### Architecture

```mermaid
sequenceDiagram
    participant User
    participant UserProxyAgent
    participant AssistantAgent
    participant LLM["LLM<br/>(gpt-4o-mini)"]
    participant TerminationCondition["TextMentionTermination"]
    
    User->>UserProxyAgent: input() from console
    UserProxyAgent->>AssistantAgent: Task message
    AssistantAgent->>LLM: Generate response
    LLM-->>AssistantAgent: Response content
    AssistantAgent->>UserProxyAgent: Deliver response
    UserProxyAgent->>User: Display output
    User->>UserProxyAgent: Review and input
    
    alt User approves
        UserProxyAgent->>TerminationCondition: Check for "APPROVE"
        TerminationCondition-->>UserProxyAgent: Termination met
        UserProxyAgent->>AssistantAgent: End conversation
    else User continues
        UserProxyAgent->>AssistantAgent: Continue task
    end
```

**Human-in-the-Loop Execution Flow with TextMentionTermination**

Sources: [06-building-trustworthy-agents/README.md:156-182]()

### Implementation with Microsoft Agent Framework

The HITL pattern uses `UserProxyAgent` with `input_func=input` to capture human feedback and `TextMentionTermination` to detect approval keywords:

```python
# Create the agents
model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
assistant = AssistantAgent("assistant", model_client=model_client)
user_proxy = UserProxyAgent("user_proxy", input_func=input)

# Create termination condition
termination = TextMentionTermination("APPROVE")

# Create the team
team = RoundRobinGroupChat([assistant, user_proxy], termination_condition=termination)

# Run with streaming output
stream = team.run_stream(task="Write a 4-line poem about the ocean.")
await Console(stream)
```

Key components:
- `UserProxyAgent`: Represents the human in the agent network. [06-building-trustworthy-agents/README.md:167-168]()
- `input_func=input`: Captures console input from human. [06-building-trustworthy-agents/README.md:167-168]()
- `TextMentionTermination("APPROVE")`: Stops execution when human types "APPROVE". [06-building-trustworthy-agents/README.md:170-171]()
- `RoundRobinGroupChat`: Alternates between assistant and human. [06-building-trustworthy-agents/README.md:174-175]()

Sources: [06-building-trustworthy-agents/README.md:164-182]()

---

## Cryptographic Receipts for Agent Auditability

For high-stakes environments, agents can generate tamper-evident audit trails using cryptographic signatures. This ensures that every action taken by an agent can be verified for integrity and attribution.

For details, see [Cryptographic Receipts for Agent Auditability](#6.1).

---

## Security Controls by Threat

Each threat maps to multiple mitigations, ensuring defense-in-depth:

```mermaid
graph TB
    T1["Prompt Injection"]
    T2["Unauthorized Access"]
    T3["Resource Exhaustion"]
    T4["Data Poisoning"]
    T5["Cascading Errors"]
    
    SystemMsg["System Message<br/>Framework"]
    InputVal["Input Validation"]
    HITL["Human-in-the-Loop"]
    NeedOnly["Need-Only Access"]
    Auth["Authentication"]
    TurnLimit["Turn Limiting"]
    RateLimit["Rate Limiting"]
    Monitoring["Monitoring"]
    DataVerify["Data Verification"]
    Eval["Automated Evaluation"]
    Sandboxing["Sandboxing"]
    Logging["Logging"]
    
    T1 --> SystemMsg
    T1 --> InputVal
    T1 --> HITL
    
    T2 --> NeedOnly
    T2 --> Auth
    T2 --> HITL
    
    T3 --> TurnLimit
    T3 --> RateLimit
    T3 --> Monitoring
    
    T4 --> DataVerify
    T4 --> Eval
    
    T5 --> Sandboxing
    T5 --> HITL
    T5 --> Monitoring
    
    SystemMsg --> Logging
    InputVal --> Logging
    HITL --> Logging
    
    Monitoring --> Feedback["User Feedback"]
    Eval --> Feedback
```

**Threat-to-Mitigation Mapping Showing Multiple Defenses per Threat**

Sources: [06-building-trustworthy-agents/README.md:120-186]()

---

## Security Best Practices

### Environment Setup

**Authentication Methods**:
- Azure AI Foundry (enterprise): `AzureCliCredential` for keyless authentication. [00-course-setup/README.md:168-175]()
- Avoid hardcoded API keys.

**Credential Management**:
```python
from azure.identity import AzureCliCredential
```

Sources: [00-course-setup/README.md:125-182]()

### Tool Access Control

Implement least privilege:

| Tool Type | Access Control |
|-----------|---------------|
| Database queries | Read-only role (`SELECT` only) |
| External APIs | Rate-limited tokens |
| Code execution | Containerized runtime |

Sources: [04-tool-use/README.md:31-40]()

### Monitoring and Evaluation

Observability tools track security metrics:

**Key Metrics**:
- Request errors (failed API calls, rejected prompts). [10-ai-agents-production/README.md:51-52]()
- User feedback (explicit thumbs-up/down ratings). [10-ai-agents-production/README.md:53-54]()
- Automated evaluation scores (LLM-as-Judge for harmful content). [10-ai-agents-production/README.md:59-60]()
- Cost anomalies (sudden spikes indicate abuse). [10-ai-agents-production/README.md:49-50]()

**Implementation**: Use `OpenTelemetry` instrumentation to capture traces and spans. [10-ai-agents-production/README.md:67-69]()

Sources: [10-ai-agents-production/README.md:40-78]()

### Continuous Improvement Loop

```mermaid
graph LR
    Offline["Offline Evaluation<br/>Test datasets"]
    Deploy["Deploy to Production"]
    Online["Online Monitoring<br/>Real user traffic"]
    Collect["Collect Failure Cases"]
    Refine["Refine System Message<br/>& Tool Access"]
    
    Offline --> Deploy
    Deploy --> Online
    Online --> Collect
    Collect --> Refine
    Refine --> Offline
```

**Security Improvement Cycle Using Production Insights**

The loop ensures that production security incidents inform offline testing and system message refinement. [10-ai-agents-production/README.md:39-40]()

Sources: [10-ai-agents-production/README.md:32-40]()

---

# Page: Cryptographic Receipts for Agent Auditability

# Cryptographic Receipts for Agent Auditability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [18-securing-ai-agents/README.md](18-securing-ai-agents/README.md)
- [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb](18-securing-ai-agents/code_samples/18-signed-receipts.ipynb)
- [18-securing-ai-agents/code_samples/requirements.txt](18-securing-ai-agents/code_samples/requirements.txt)
- [18-securing-ai-agents/code_samples/sample_receipts/01_valid_receipt.json](18-securing-ai-agents/code_samples/sample_receipts/01_valid_receipt.json)
- [18-securing-ai-agents/code_samples/sample_receipts/02_tampered_receipt.json](18-securing-ai-agents/code_samples/sample_receipts/02_tampered_receipt.json)
- [18-securing-ai-agents/code_samples/sample_receipts/03_chain_three_receipts.json](18-securing-ai-agents/code_samples/sample_receipts/03_chain_three_receipts.json)
- [18-securing-ai-agents/code_samples/sample_receipts/README.md](18-securing-ai-agents/code_samples/sample_receipts/README.md)
- [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py](18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py)

</details>



The cryptographic receipt pattern provides a tamper-evident audit trail for AI agent actions, specifically focusing on tool execution. In high-stakes or regulated environments, standard application logs are insufficient because they can be modified by anyone with system access [18-securing-ai-agents/README.md:37-43](). Cryptographic receipts ensure that an auditor can verify agent behavior independently using only the agent's public key [18-securing-ai-agents/README.md:45-46]().

## Core Guarantees and Limitations

Receipts provide mathematical proof of specific properties but do not replace logical validation of the agent's reasoning.

| Property | Description |
| :--- | :--- |
| **Attribution** | Confirms that a specific private key (associated with an agent or gateway) signed the content [18-securing-ai-agents/README.md:95-95](). |
| **Integrity** | Guarantees the content has not been altered since the moment of signing [18-securing-ai-agents/README.md:96-96](). |
| **Ordering** | Through hash-chaining, proves the sequence of actions and detects if any were deleted or reordered [18-securing-ai-agents/README.md:97-97](). |
| **Non-Proof** | Receipts **do not** prove the action was "correct," "safe," or followed a "sound policy" [18-securing-ai-agents/README.md:27-27](). |

**Sources:** [18-securing-ai-agents/README.md:27-27](), [18-securing-ai-agents/README.md:37-46](), [18-securing-ai-agents/README.md:93-98]()

---

## Technical Implementation Architecture

The receipt generation process bridges the gap between the agent's execution environment and cryptographic primitives.

### Receipt Data Flow
"Agent Execution" (Natural Language Space) triggers the "Receipt Pipeline" (Code Entity Space).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent decides to call 'lookup_flights'"]
    end

    subgraph "Code Entity Space"
        B["tool_args / tool_result"] --> C["sha256_canonical()"]
        C --> D["payload dict"]
        D --> E["canonicalize() RFC 8785"]
        E --> F["hashlib.sha256()"]
        F --> G["signing_key.sign() Ed25519"]
        G --> H["Final Receipt JSON"]
    end

    A --> B
```
**Sources:** [18-securing-ai-agents/README.md:51-62](), [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:175-184]()

### Key Components

1.  **Ed25519 Digital Signatures**: Uses the `pynacl` library for high-speed, secure signing. The `SigningKey` produces a signature over the payload hash [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:106-123]().
2.  **RFC 8785 (JCS) Canonicalization**: The `jcs` library ensures that the JSON payload is serialized into a deterministic byte string. This prevents signature mismatches caused by varied whitespace or key ordering in different JSON encoders [18-securing-ai-agents/README.md:89-89](), [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:175-181]().
3.  **SHA-256 Hashing**: Used both for the final signature message and to create `tool_args_hash` and `result_hash`. Hashing the arguments and results allows the receipt to remain compact and prevents leaking sensitive data in the audit log itself [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:130-133]().

**Sources:** [18-securing-ai-agents/README.md:87-91](), [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:106-123](), [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:130-133](), [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:175-181]()

---

## Receipt Structure and Chaining

A receipt is a structured JSON object. To ensure the integrity of a session, receipts are "chained" using the `previous_receipt_hash` field [18-securing-ai-agents/README.md:91-91]().

### Receipt Schema
The following fields constitute a standard receipt payload [18-securing-ai-agents/code_samples/sample_receipts/01_valid_receipt.json:1-16]():

| Field | Purpose |
| :--- | :--- |
| `agent_id` | Identifier for the agent instance. |
| `tool_name` | The name of the function/tool invoked. |
| `tool_args_hash` | `sha256` of the input arguments. |
| `result_hash` | `sha256` of the tool output. |
| `sequence` | Monotonically increasing counter. |
| `previous_receipt_hash` | The SHA-256 hash of the entire previous receipt. |
| `signature` | Object containing `alg`, `sig` (base64url), and `public_key`. |

### Hash Chaining Mechanism
Chaining ensures that an attacker cannot delete a middle step (e.g., a "transfer funds" call) without breaking the validation of all subsequent receipts.

```mermaid
graph LR
    subgraph "Receipt Chain"
        R0["Receipt 0 (sequence: 0)"] -- "Hash(R0)" --> R1["Receipt 1 (sequence: 1)"]
        R1 -- "Hash(R1)" --> R2["Receipt 2 (sequence: 2)"]
    end
    
    subgraph "Validation Logic"
        V["verify_chain()"]
    end

    R0 -.-> V
    R1 -.-> V
    R2 -.-> V
```
**Sources:** [18-securing-ai-agents/README.md:91-91](), [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py:102-129](), [18-securing-ai-agents/code_samples/sample_receipts/03_chain_three_receipts.json:1-50]()

---

## Integration with Microsoft Agent Framework

In the Microsoft Agent Framework, receipts are typically generated by wrapping tool calls. This is implemented by intercepting the execution of a `kernel_function` or similar tool entity.

### Code Implementation Pattern
The `sign_receipt` function [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py:36-47]() and `sha256_canonical` helper [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py:31-33]() are the primary utilities used to wrap framework actions.

```python
# Conceptual integration with a tool call
def signed_tool_wrapper(tool_func, args):
    result = tool_func(**args)
    
    # Generate receipt
    payload = {
        "tool_name": tool_func.__name__,
        "tool_args_hash": sha256_canonical(args),
        "result_hash": sha256_canonical(result),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        # ... other fields
    }
    receipt = sign_receipt(payload, signing_key, verify_key)
    
    # Store receipt in audit log
    emit_receipt(receipt)
    return result
```
**Sources:** [18-securing-ai-agents/code_samples/18-signed-receipts.ipynb:193-209](), [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py:31-47](), [18-securing-ai-agents/code_samples/sample_receipts/generate_fixtures.py:55-69]()

---

## Verification and Tamper Detection

Verification is the inverse of the signing process. It requires the `public_key` provided in the receipt (or looked up via a trusted directory) and the receipt content itself [18-securing-ai-agents/README.md:45-45]().

### Detection of Modification
If any field in the payload is modified after signing—for example, changing a `policy_id` from `v3` to `PERMISSIVE` [18-securing-ai-agents/code_samples/sample_receipts/02_tampered_receipt.json:7-7]()—the `verify_receipt` function will return `False` because the signature no longer matches the canonical hash of the modified payload [18-securing-ai-agents/code_samples/sample_receipts/README.md:26-27]().

```mermaid
sequenceDiagram
    participant Auditor
    participant Verifier as "verify_receipt()"
    participant JCS as "canonicalize()"
    
    Auditor->>Verifier: Provide Receipt JSON
    Verifier->>JCS: Extract Payload & Canonicalize
    JCS-->>Verifier: Canonical Bytes
    Verifier->>Verifier: SHA-256(Bytes)
    Verifier->>Verifier: Ed25519.verify(Signature, Hash, Public_Key)
    alt Valid
        Verifier-->>Auditor: Return True
    else Tampered
        Verifier-->>Auditor: Raise BadSignatureError
    end
```
**Sources:** [18-securing-ai-agents/README.md:159-173](), [18-securing-ai-agents/code_samples/sample_receipts/README.md:23-27](), [18-securing-ai-agents/code_samples/sample_receipts/02_tampered_receipt.json:1-17]()

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)
- [10-ai-agents-production/code_samples/receipt.jpg](10-ai-agents-production/code_samples/receipt.jpg)
- [README.md](README.md)
- [translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)

</details>



This page provides an overview of production considerations for AI agent systems, including observability infrastructure, evaluation strategies, and operational best practices. Deploying AI agents to production environments requires systematic approaches to monitoring, testing, and managing agent behavior at scale.

For detailed information about observability pipelines and evaluation metrics, see [Observability and Evaluation](#7.1). For workflow orchestration patterns including human-in-the-loop and state management, see [Workflow Orchestration](#7.2). For security and safety considerations before deployment, see [Building Trustworthy Agents](#6).

## Production Readiness Checklist

Moving AI agents from experimental prototypes to production systems requires addressing several critical areas:

| Production Concern | Key Questions | Related Practices |
|-------------------|---------------|-------------------|
| **Observability** | Can we trace agent behavior? What went wrong? | OpenTelemetry instrumentation, trace collection, span analysis |
| **Evaluation** | Is the agent performing correctly? How do we measure success? | Online evaluation, offline testing, LLM-as-Judge scoring |
| **Cost Management** | What are operational expenses? Are we optimizing token usage? | Token counting, model selection, caching strategies |
| **Reliability** | How do we handle failures? What are fallback mechanisms? | Error handling, retry logic, human-in-the-loop |
| **Safety** | Is the agent trustworthy? Are guardrails enforced? | Input validation, turn limiting, access control |

The transition from development to production introduces challenges related to scale, cost, reliability, and trust that require systematic monitoring and continuous improvement.

**Sources:** [10-ai-agents-production/README.md:1-60]()

## Observability Architecture

### Traces and Spans Model

Production agent systems represent execution as hierarchical traces composed of discrete spans:

```mermaid
graph TB
    Trace["Trace<br/>(complete agent task)"]
    Span1["Span: LLM Call<br/>get_chat_message_content"]
    Span2["Span: Tool Execution<br/>get_destinations"]
    Span3["Span: LLM Call<br/>(with tool results)"]
    Span4["Span: Database Query<br/>SQLite SELECT"]
    
    Trace --> Span1
    Trace --> Span2
    Trace --> Span3
    Trace --> Span4
    
    Span2 --> Span4
    
    Note1["Attributes:<br/>- model: gpt-4o-mini<br/>- tokens: 450<br/>- latency: 1.2s"]
    Note2["Attributes:<br/>- tool_name: get_destinations<br/>- args: location=Paris"]
    
    Span1 -.- Note1
    Span2 -.- Note2
```

A **trace** represents the complete execution path from user request to final response. Each **span** captures an individual operation such as an LLM API call, tool invocation, or database query. This hierarchical structure enables root-cause analysis when agents fail or produce unexpected outputs.

Observability tools like Langfuse, Azure AI Foundry, and OpenLit consume these traces to provide visibility into agent behavior. Without observability, agents operate as "black boxes" where internal reasoning and decision-making processes remain opaque.

**Sources:** [10-ai-agents-production/README.md:20-30]()

### Instrumentation Approaches

```mermaid
graph LR
    AgentCode["Agent Code<br/>(AutoGen/SK/Azure AI)"]
    OpenLit["OpenLit<br/>Auto-instrumentation"]
    OTel["OpenTelemetry<br/>Standard Protocol"]
    Langfuse["Langfuse<br/>Trace Collector"]
    Dashboard["Observability<br/>Dashboard"]
    
    AgentCode -->|"openlit.init()"| OpenLit
    OpenLit -->|"emit spans"| OTel
    OTel -->|"export traces"| Langfuse
    Langfuse --> Dashboard
    
    ManualSpan["Manual Span Creation<br/>langfuse.start_span()"]
    ManualSpan -.->|"custom attributes"| OTel
```

**Automatic Instrumentation:** Libraries like OpenLit wrap agent frameworks to automatically emit OpenTelemetry spans without modifying agent code:

[10-ai-agents-production/README.md:70-74]() demonstrates the OpenLit initialization pattern:
```python
import openlit
openlit.init(tracer=langfuse._otel_tracer, disable_batch=True)
```

This single initialization call instruments all subsequent LLM calls, tool executions, and agent interactions across frameworks like AutoGen and Semantic Kernel.

**Manual Span Creation:** For custom application logic or business-specific tracking, developers can manually create spans with custom attributes:

[10-ai-agents-production/README.md:82-90]() shows manual span creation with the Langfuse SDK:
```python
from langfuse import get_client
langfuse = get_client()
span = langfuse.start_span(name="my-span")
# ... application logic ...
span.end()
```

Manual spans enable enrichment with attributes like `user_id`, `session_id`, `model_version`, or intermediate computation results that aid debugging and analysis.

**Sources:** [10-ai-agents-production/README.md:62-90](), [02-explore-agentic-frameworks/README.md:407-434]()

## Production Metrics

### Core Metrics Overview

Production agent systems track six categories of metrics to understand behavior and performance:

| Metric Category | Measurement | Typical Threshold | Action on Violation |
|----------------|-------------|-------------------|---------------------|
| **Latency** | Time from request to response | < 5s for user-facing | Switch to faster model, parallelize calls |
| **Cost** | Token usage × pricing per request | Budget-dependent | Reduce prompt length, use smaller models |
| **Error Rate** | Failed requests / total requests | < 1% | Implement retries, fallback providers |
| **User Feedback** | Explicit ratings (👍/👎, ⭐1-5) | > 80% positive | Review negative traces, improve prompts |
| **Implicit Signals** | Rephrased queries, retries | < 10% retry rate | Analyze confusion patterns |
| **Accuracy** | Correct outputs / total outputs | Use-case specific | Add validation, refine instructions |

**Sources:** [10-ai-agents-production/README.md:40-60]()

### Latency Analysis

```mermaid
graph TD
    UserRequest["User Request"]
    AgentStart["Agent Processing Starts"]
    LLM1["LLM Call 1<br/>(initial reasoning)<br/>2.1s"]
    ToolCall["Tool: get_destinations<br/>0.8s"]
    LLM2["LLM Call 2<br/>(with tool results)<br/>1.9s"]
    Response["Agent Response"]
    
    UserRequest --> AgentStart
    AgentStart --> LLM1
    LLM1 --> ToolCall
    ToolCall --> LLM2
    LLM2 --> Response
    
    TotalLatency["Total Latency: 4.8s"]
    Response -.-> TotalLatency
    
    Optimization["Optimization:<br/>- Parallel tool calls<br/>- Streaming responses<br/>- Faster model selection"]
    TotalLatency -.-> Optimization
```

Latency measurements identify bottlenecks in agent execution. Long wait times negatively impact user experience. Span-level timing data reveals whether delays originate from LLM processing, tool execution, or network calls.

Optimization strategies include:
- **Model selection:** Using `gpt-4o-mini` instead of `gpt-4o` where quality differences are minimal
- **Parallel execution:** Running independent tool calls concurrently
- **Streaming:** Returning partial results as they become available

**Sources:** [10-ai-agents-production/README.md:46-47]()

### Cost Tracking

```mermaid
graph LR
    AgentRun["Agent Run"]
    TokenCount["Token Counter"]
    Pricing["Model Pricing<br/>$0.15/1M input<br/>$0.60/1M output"]
    Cost["Run Cost: $0.045"]
    
    AgentRun -->|"input: 150k tokens<br/>output: 50k tokens"| TokenCount
    TokenCount --> Pricing
    Pricing --> Cost
    
    Budget["Daily Budget<br/>10,000 runs × $0.045<br/>= $450/day"]
    Cost -.-> Budget
    
    Optimization["Cost Optimization:<br/>- Prompt compression<br/>- Response caching<br/>- Smaller models<br/>- Request throttling"]
    Budget -.-> Optimization
```

AI agents incur costs through LLM API calls billed per token and external service usage. Frequent tool invocations or multi-turn conversations can rapidly increase expenses.

Real-time cost monitoring enables:
- Detecting unexpected spikes from bugs causing infinite loops
- Identifying cost-inefficient workflows requiring refactoring
- Validating that quality improvements justify increased token usage

For example, if an agent makes five LLM calls to improve output quality marginally, teams must assess whether the 5× cost multiplier is justified or whether prompt engineering can reduce calls.

**Sources:** [10-ai-agents-production/README.md:48-49]()

### Automated Evaluation Metrics

```mermaid
graph TB
    AgentOutput["Agent Output"]
    
    subgraph "Automated Evaluators"
        LLMJudge["LLM-as-Judge<br/>(GPT-4 scoring)"]
        RAGAS["RAGAS<br/>(RAG-specific metrics)"]
        LLMGuard["LLM Guard<br/>(safety detection)"]
    end
    
    LLMJudge -->|"Helpfulness: 0.85<br/>Accuracy: 0.92"| Scores
    RAGAS -->|"Context Relevance: 0.88<br/>Faithfulness: 0.91"| Scores
    LLMGuard -->|"Harmful: false<br/>Injection: false"| Scores
    
    AgentOutput --> LLMJudge
    AgentOutput --> RAGAS
    AgentOutput --> LLMGuard
    
    Scores["Aggregated Scores"]
    Threshold{"Score ><br/>Threshold?"}
    Scores --> Threshold
    
    Threshold -->|"Yes"| Pass["Pass"]
    Threshold -->|"No"| Alert["Alert & Review"]
```

Automated evaluation metrics provide systematic quality assessment without manual review of every agent interaction. Common approaches include:

**LLM-as-Judge:** Using a capable model like GPT-4 to score agent outputs on dimensions like helpfulness, accuracy, and coherence. This provides consistent evaluation at scale.

**Domain-Specific Metrics:** Libraries like RAGAS [10-ai-agents-production/README.md:58]() evaluate RAG agent outputs for context relevance, answer faithfulness, and retrieval quality.

**Safety Detectors:** Tools like LLM Guard [10-ai-agents-production/README.md:58]() scan outputs for harmful content, prompt injection attempts, and PII leakage.

These automated evaluations complement user feedback by providing immediate quality signals that can trigger alerts when scores drop below thresholds.

**Sources:** [10-ai-agents-production/README.md:56-59]()

## Evaluation Strategies

### Online vs Offline Evaluation

```mermaid
graph TB
    subgraph "Offline Evaluation"
        TestDataset["Test Dataset<br/>(curated examples)"]
        OfflineAgent["Agent Under Test"]
        GroundTruth["Ground Truth<br/>Answers"]
        OfflineMetrics["Accuracy Metrics<br/>Regression Tests"]
        
        TestDataset --> OfflineAgent
        OfflineAgent --> GroundTruth
        GroundTruth --> OfflineMetrics
    end
    
    subgraph "Online Evaluation"
        LiveUsers["Live User Traffic"]
        ProdAgent["Production Agent"]
        Traces["Execution Traces"]
        UserFeedback["User Feedback"]
        OnlineMetrics["Real-World Metrics<br/>Drift Detection"]
        
        LiveUsers --> ProdAgent
        ProdAgent --> Traces
        ProdAgent --> UserFeedback
        Traces --> OnlineMetrics
        UserFeedback --> OnlineMetrics
    end
    
    FeedbackLoop["Feedback Loop:<br/>Production insights → Test dataset updates"]
    OnlineMetrics -.-> FeedbackLoop
    FeedbackLoop -.-> TestDataset
    
    Deploy["Deploy After<br/>Offline Validation"]
    OfflineMetrics --> Deploy
    Deploy --> ProdAgent
```

Production agent systems require both offline and online evaluation approaches:

**Offline Evaluation** [10-ai-agents-production/README.md:100-109]() involves testing agents against curated datasets with known correct outputs. This provides:
- Repeatable accuracy measurements with ground truth
- Regression detection before deployment
- Quick validation during development (CI/CD integration)

Challenges include keeping test datasets comprehensive and reflective of real-world usage patterns. A mix of small "smoke test" cases for quick checks and larger evaluation sets for broader coverage is recommended.

**Online Evaluation** [10-ai-agents-production/README.md:111-119]() monitors agent performance on live user interactions in production. This captures:
- Unexpected queries not represented in test data
- Model drift over time as input patterns shift
- Real-world failure modes and edge cases

Online evaluation relies on user feedback (explicit ratings, implicit signals like retries) and automated metrics computed from production traces.

**Feedback Loop:** The two evaluation modes complement each other. Failure cases identified in production augment offline test datasets. Agents that perform well offline can be confidently deployed with online monitoring. Teams adopt an iterative cycle: _evaluate offline → deploy → monitor online → collect failures → refine dataset → repeat_.

**Sources:** [10-ai-agents-production/README.md:93-127]()

### Evaluation Workflow

The typical evaluation workflow integrates both testing modes:

1. **Pre-Deployment (Offline):**
   - Run agent against test dataset with known answers
   - Calculate accuracy metrics (e.g., 95% on math word problems)
   - Review traces for failing cases
   - Refine prompts or agent logic until meeting quality threshold

2. **Deployment:**
   - Deploy to production with instrumentation enabled
   - Configure alerts for metric threshold violations

3. **Production Monitoring (Online):**
   - Track latency, cost, error rate, user feedback in real-time
   - Flag traces with negative user ratings
   - Detect model drift by comparing metrics to baseline

4. **Continuous Improvement:**
   - Analyze flagged traces to identify root causes
   - Extract new test cases from production failures
   - Add edge cases to offline dataset
   - Retrain or refine agent and repeat cycle

**Sources:** [10-ai-agents-production/README.md:121-127]()

## Cost Management Strategies

### Model Selection and Routing

```mermaid
graph TD
    UserQuery["User Query"]
    Router["Router Agent/Function<br/>(complexity classifier)"]
    
    Simple["Simple Query<br/>(intent classification,<br/>parameter extraction)"]
    Complex["Complex Query<br/>(multi-step reasoning,<br/>analysis)"]
    
    SLM["Small Language Model<br/>gpt-4o-mini<br/>$0.15/1M input tokens"]
    LLM["Large Language Model<br/>gpt-4o<br/>$5.00/1M input tokens"]
    
    UserQuery --> Router
    Router -->|"low complexity"| Simple
    Router -->|"high complexity"| Complex
    
    Simple --> SLM
    Complex --> LLM
    
    Cost1["Cost: $0.0015<br/>per 10k tokens"]
    Cost2["Cost: $0.05<br/>per 10k tokens"]
    
    SLM -.-> Cost1
    LLM -.-> Cost2
```

Model selection significantly impacts production costs. Small Language Models (SLMs) perform well on certain tasks while costing substantially less than large models.

**Strategies from course materials:**

[10-ai-agents-production/README.md:145-147]() recommends using SLMs for simpler tasks like intent classification or parameter extraction, reserving larger models for complex reasoning. Building evaluation systems to compare SLM vs LLM performance validates this approach.

[10-ai-agents-production/README.md:148-149]() describes using router models or serverless functions to route requests based on complexity. Simple queries use smaller, faster models while complex reasoning tasks use expensive large models.

**Sources:** [10-ai-agents-production/README.md:142-149]()

### Response Caching

```mermaid
graph LR
    Request["User Request"]
    Cache["Response Cache<br/>(Redis/Memory)"]
    
    CacheHit{"Cache Hit?"}
    CachedResponse["Cached Response<br/>Latency: 50ms<br/>Cost: $0"]
    
    Request --> Cache
    Cache --> CacheHit
    CacheHit -->|"Yes"| CachedResponse
    
    AgentExecution["Agent Execution<br/>Latency: 4.8s<br/>Cost: $0.045"]
    StoreCache["Store in Cache"]
    
    CacheHit -->|"No"| AgentExecution
    AgentExecution --> StoreCache
    StoreCache --> Cache
    
    Similarity["Similarity Detection:<br/>- Embedding distance<br/>- Semantic matching"]
    Request -.-> Similarity
    Similarity -.->|"similar request"| Cache
```

[10-ai-agents-production/README.md:150-151]() recommends caching responses for common requests to reduce agent processing volume. This strategy:
- Eliminates redundant LLM calls for frequently asked questions
- Reduces latency for cached requests from seconds to milliseconds
- Significantly cuts costs for high-traffic endpoints

Advanced implementations use semantic similarity detection to match similar (but not identical) queries to cached responses, expanding cache hit rates beyond exact string matching.

**Sources:** [10-ai-agents-production/README.md:150-151]()

### Additional Cost Controls

| Strategy | Implementation | Cost Impact |
|----------|----------------|-------------|
| **Prompt Compression** | Remove unnecessary tokens, use concise instructions | 10-30% token reduction |
| **Turn Limiting** | Maximum conversation turns per session | Prevents runaway conversations |
| **Request Throttling** | Rate limits per user/endpoint | Controls peak cost exposure |
| **Streaming Responses** | Return partial results incrementally | Improves perceived latency without cost change |

**Sources:** [10-ai-agents-production/README.md:142-151]()

## Common Production Issues

### Diagnostic Table

[10-ai-agents-production/README.md:128-138]() provides a diagnostic table for common agent deployment issues:

| Issue | Potential Solution |
|-------|-------------------|
| **Agent not performing consistently** | Refine prompts with clear objectives; divide tasks across multiple specialized agents |
| **Continuous loops** | Define clear termination conditions; use larger reasoning-specialized models for complex tasks |
| **Tool calls failing** | Validate tool output independently; refine parameter definitions, prompts, and tool naming |
| **Multi-agent system inconsistent** | Refine prompts for distinct agent roles; build hierarchical system with routing/controller agent |

These issues become visible through observability. Traces and metrics pinpoint exactly where in agent workflows problems occur, making debugging and optimization more efficient than trial-and-error approaches.

**Sources:** [10-ai-agents-production/README.md:128-138]()

### Error Handling Patterns

```mermaid
graph TD
    AgentCall["Agent Execution"]
    Error{"Error<br/>Detected?"}
    
    AgentCall --> Error
    
    Error -->|"No"| Success["Success Path"]
    
    Error -->|"Yes"| ErrorType{"Error Type?"}
    
    ErrorType -->|"API Timeout"| Retry["Retry Logic<br/>(exponential backoff)"]
    ErrorType -->|"Provider Failure"| Fallback["Fallback Provider<br/>(switch LLM service)"]
    ErrorType -->|"Invalid Tool Args"| Rewrite["Rewrite Tool Call<br/>(prompt refinement)"]
    ErrorType -->|"Repeated Failure"| HITL["Human-in-the-Loop<br/>(escalation)"]
    
    Retry --> Success
    Fallback --> Success
    Rewrite --> Success
    HITL --> ManualReview["Manual Review<br/>& Resolution"]
```

Production agents require robust error handling:

**Retry Logic:** [10-ai-agents-production/README.md:50-51]() notes that request errors include API failures and failed tool calls. Implementing retries with exponential backoff handles transient failures without immediate escalation.

**Fallback Providers:** If LLM provider A is unavailable, switching to provider B maintains service availability. This requires multi-provider instrumentation and configuration.

**Self-Correction:** Agentic patterns like those in [05-agentic-rag/README.md:74-79]() enable agents to iterate and re-query when hitting dead ends, rewriting malformed database queries or trying alternative retrieval methods.

**Human-in-the-Loop:** [06-building-trustworthy-agents/README.md:156-182]() demonstrates using `TextMentionTermination("APPROVE")` in AutoGen to pause agent execution for human approval, providing circuit breakers for high-stakes scenarios.

**Sources:** [10-ai-agents-production/README.md:50-51](), [05-agentic-rag/README.md:74-79](), [06-building-trustworthy-agents/README.md:156-182]()

## Framework-Specific Production Support

### AutoGen Instrumentation

The course materials demonstrate AutoGen agent instrumentation patterns:

[10-ai-agents-production/README.md:60]() references the example notebook `10_autogen_evaluation.ipynb` which shows practical AutoGen instrumentation with OpenLit and Langfuse. The notebook provides working examples of:
- Automatic trace collection from AutoGen agent runs
- Span visualization in Langfuse dashboard
- Metric extraction (latency, cost, token counts)
- Evaluation score computation

**Sources:** [10-ai-agents-production/README.md:60](), [10-ai-agents-production/README.md:152-154]()

### Semantic Kernel Observability

Semantic Kernel supports observability through:

**Plugin Instrumentation:** [02-explore-agentic-frameworks/README.md:215-229]() shows the `@kernel_function` decorator pattern which enables automatic function call tracking when combined with OpenTelemetry instrumentation.

**AI Connector Tracing:** [02-explore-agentic-frameworks/README.md:402-434]() demonstrates `AzureChatCompletion` service integration which emits spans for LLM calls including token counts and latency data.

**Sources:** [02-explore-agentic-frameworks/README.md:215-229](), [02-explore-agentic-frameworks/README.md:402-434]()

### Azure AI Agent Service

[02-explore-agentic-frameworks/README.md:554-650]() describes Azure AI Agent Service as a fully managed platform with built-in observability:
- Thread-based conversation tracking
- Automatic logging of agent runs
- Integration with Azure AI Foundry monitoring

The service provides server-side tool calling and state management, reducing client-side instrumentation burden while maintaining trace visibility.

**Sources:** [02-explore-agentic-frameworks/README.md:554-650]()

## Deployment Checklist

Before deploying agents to production, validate these requirements:

**Observability:**
- [ ] OpenTelemetry instrumentation configured
- [ ] Trace collection endpoint verified
- [ ] Dashboard access for all team members
- [ ] Alerting rules defined for metric thresholds

**Evaluation:**
- [ ] Offline test dataset covering key scenarios
- [ ] Baseline accuracy metrics established
- [ ] User feedback collection mechanism implemented
- [ ] Automated evaluation pipeline configured

**Cost Management:**
- [ ] Token usage budgets defined
- [ ] Model selection strategy validated
- [ ] Caching implemented for common requests
- [ ] Cost alerting configured

**Reliability:**
- [ ] Error handling and retry logic implemented
- [ ] Fallback mechanisms tested
- [ ] Turn limiting and request throttling configured
- [ ] Security measures from [Building Trustworthy Agents](#6) applied

**Sources:** [10-ai-agents-production/README.md:1-60](), [06-building-trustworthy-agents/README.md:1-206]()

## Additional Resources

For hands-on practice with production agent deployment, see:
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb]() - Complete AutoGen instrumentation example with Langfuse
- [Observability and Evaluation](#7.1) - Deep dive on metrics and monitoring pipelines
- [Workflow Orchestration](#7.2) - Production workflow patterns and state management
- [Building Trustworthy Agents](#6) - Security and safety best practices

**Sources:** [10-ai-agents-production/README.md:152-167]()

---

# Page: Observability and Evaluation

# Observability and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)
- [10-ai-agents-production/code_samples/receipt.jpg](10-ai-agents-production/code_samples/receipt.jpg)
- [README.md](README.md)
- [translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)

</details>



## Purpose and Scope

This document explains the monitoring, evaluation, and optimization infrastructure required to deploy AI agents to production environments. It covers the complete observability pipeline from instrumentation through trace collection, key performance metrics, and evaluation methodologies for ensuring agent reliability, cost-effectiveness, and quality.

For information about trustworthy agent design principles and security considerations, see [Building Trustworthy Agents](#6). For workflow orchestration patterns that complement observability, see [Workflow Orchestration](#7.2).

**Scope:** This page focuses on the technical implementation of observability tooling (OpenTelemetry, Langfuse), metric tracking systems, and evaluation frameworks. It does not cover agent design patterns themselves (see [Core Design Patterns](#4)) or framework-specific development guides (see [Language-Specific Implementation Guides](#8)).

Sources: [10-ai-agents-production/README.md:1-16](), [10-ai-agents-production/README.md:32-40]()

## Core Concepts: Traces and Spans

The observability infrastructure represents agent execution as hierarchical structures:

- **Trace**: Represents a complete agent task execution from start to finish, such as handling a user query [10-ai-agents-production/README.md:24-24]().
- **Span**: Individual steps within a trace, such as calling a language model, retrieving data, or tool invocations [10-ai-agents-production/README.md:25-25]().

### Trace Architecture
Without observability, an AI agent acts as a "black box." Instrumentation transforms it into a "glass box," offering transparency into internal reasoning [10-ai-agents-production/README.md:30-30]().

```mermaid
graph TB
    subgraph "Trace: User Query Lifecycle"
        T1["Trace: HandleExpenseClaim"]
        S1["Span: LLM_Intent_Classification"]
        S2["Span: Tool_Call_get_exchange_rate"]
        S3["Span: LLM_Final_Response"]
        S4["Span: Memory_Update"]
        
        T1 --> S1
        T1 --> S2
        T1 --> S3
        T1 --> S4
        
        S2 --> S2a["Span: HTTP_Request_to_FixerAPI"]
    end
```

**Trace Metadata and Attributes:**
Spans typically include attributes such as:
- **Input/Output**: The raw data sent to and received from an LLM or tool.
- **Latency**: The time taken for that specific operation [10-ai-agents-production/README.md:47-47]().
- **Cost**: Calculated based on token usage for LLM spans [10-ai-agents-production/README.md:49-49]().

Sources: [10-ai-agents-production/README.md:20-30](), [10-ai-agents-production/README.md:41-62]()

## The Observability Stack

### Architecture Overview

The production observability pipeline consists of three layers:

```mermaid
graph LR
    subgraph "Agent Runtime"
        MAF["Microsoft Agent Framework"]
        AF["AutoGen Agents"]
        SK["Semantic Kernel"]
    end
    
    subgraph "Instrumentation Layer"
        OTel["OpenTelemetry (OTel) SDK"]
        OpenLit["OpenLit Instrumentation"]
    end
    
    subgraph "Collection & Analysis"
        Langfuse["Langfuse Platform"]
        Foundry["Microsoft AI Foundry"]
    end
    
    MAF --> OpenLit
    AF --> OpenLit
    SK --> OpenLit
    
    OpenLit --> OTel
    OTel --> Langfuse
    OTel --> Foundry
```

**Component Responsibilities:**

| Component | Purpose |
|-----------|---------|
| **OpenTelemetry (OTel)** | Industry standard for generating and collecting telemetry data (spans, traces, metrics) [10-ai-agents-production/README.md:67-68](). |
| **OpenLit** | An instrumentation library that wraps agent frameworks to export OTel spans automatically [10-ai-agents-production/README.md:69-70](). |
| **Langfuse** | An observability tool used to visualize traces and perform evaluations [10-ai-agents-production/README.md:22-22](). |
| **Microsoft Foundry** | Provides monitoring for agents built with Microsoft Agent Framework [10-ai-agents-production/README.md:22-22](). |

Sources: [10-ai-agents-production/README.md:63-70](), [10-ai-agents-production/README.md:22-22]()

### Instrumentation Methods

To gather tracing data, developers must instrument their code. Microsoft Agent Framework integrates with OpenTelemetry to simplify this process [10-ai-agents-production/README.md:69-70]().

#### Automatic Instrumentation
Libraries like `openlit` can be initialized to wrap existing clients:
```python
# Conceptual initialization
import openlit
openlit.init() # Captures LLM calls and framework operations automatically
```

#### Manual Enrichment
For custom logic (e.g., specific business rules), developers can manually start and end spans to capture internal application state [10-ai-agents-production/README.md:25-26]().

Sources: [10-ai-agents-production/README.md:63-70]()

## Key Metrics to Track

To monitor agent health, a combination of performance, financial, and quality metrics is required.

### Performance and Cost Metrics

| Metric | Definition | Importance |
|--------|------------|------------|
| **Latency** | Time taken for the agent to respond [10-ai-agents-production/README.md:47-47](). | High latency negatively impacts user experience [10-ai-agents-production/README.md:47-47](). |
| **Costs** | Expense per agent run based on token usage or API fees [10-ai-agents-production/README.md:49-49](). | Prevents unexpected spikes and helps assess ROI [10-ai-agents-production/README.md:49-49](). |
| **Request Errors** | Frequency of API failures or tool execution errors [10-ai-agents-production/README.md:51-51](). | Critical for building robust fallbacks and retries [10-ai-agents-production/README.md:51-51](). |

Sources: [10-ai-agents-production/README.md:41-52]()

### Quality Signals

#### User Feedback (Explicit and Implicit)
- **Explicit**: Ratings such as thumbs-up/down (👍/👎) or 1-5 star scales [10-ai-agents-production/README.md:53-53]().
- **Implicit**: Behavioral signals like query rephrasing or clicking "retry," which suggest the initial answer was insufficient [10-ai-agents-production/README.md:55-55]().

#### Accuracy and LLM-as-Judge
- **Accuracy**: Defining success based on problem-solving correctness or information retrieval quality [10-ai-agents-production/README.md:57-57]().
- **LLM-as-Judge**: Using a separate LLM to score outputs for helpfulness, accuracy, or safety [10-ai-agents-production/README.md:59-59]().

Sources: [10-ai-agents-production/README.md:53-61]()

## Evaluation Strategies

Evaluation is divided into two main phases: Offline (pre-deployment) and Online (production monitoring).

### Online Evaluation (Production)
Real-time monitoring of live interactions. This creates a feedback loop where production insights inform future offline tests [10-ai-agents-production/README.md:39-39]().
- **Monitors**: Latency, Cost, Error Rates, and User Feedback.
- **Audit Trails**: Observability provides a record of agent actions for safety and compliance [10-ai-agents-production/README.md:38-38]().

### Offline Evaluation (Development)
Systematic testing against a fixed dataset to prevent regressions.
- **Metrics**: Accuracy scores and automated evaluation metrics like RAGAS (for RAG agents) or LLM Guard (for safety) [10-ai-agents-production/README.md:59-59]().

```mermaid
graph TD
    subgraph "Feedback Loop"
        Prod["Production Runtime"]
        Obs["Observability (Traces/Logs)"]
        Insight["Failure Analysis"]
        TestSet["Offline Evaluation Dataset"]
        Refine["Agent Refinement (Prompts/Tools)"]
        
        Prod --> Obs
        Obs --> Insight
        Insight --> TestSet
        TestSet --> Refine
        Refine --> Prod
    end
```

Sources: [10-ai-agents-production/README.md:32-40](), [10-ai-agents-production/README.md:58-62]()

## Metacognition: Self-Evaluation

Advanced agents utilize **Metacognition** ("thinking about thinking") to monitor and regulate their own behavior [09-metacognition/README.md:20-20]().

### Self-Correction Loop
1. **Self-Reflection**: The agent assesses its own performance [09-metacognition/README.md:43-43]().
2. **Error Detection**: Identifying when a chosen tool or reasoning path failed [09-metacognition/README.md:45-45]().
3. **Adaptation**: Modifying the strategy based on the detected error [09-metacognition/README.md:44-44]().

**Example**: A travel agent might realize it over-relied on past preferences and explicitly decide to re-check direct flights to provide a better recommendation [09-metacognition/README.md:32-34]().

Sources: [09-metacognition/README.md:18-36](), [09-metacognition/README.md:41-47]()

## Implementation Patterns

### Microsoft Agent Framework Instrumentation
The `AzureAIProjectAgentProvider` is the primary entry point for connecting to the **Azure AI Agent Service V2** [00-course-setup/README.md:90-90]().

```python
# From 02-explore-agentic-frameworks/README.md:87-92
from agent_framework.azure import AzureAIProjectAgentProvider
from azure.identity import AzureCliCredential

provider = AzureAIProjectAgentProvider(credential=AzureCliCredential())
agent = await provider.create_agent(
    name="travel_agent",
    instructions="Help the user book travel.",
    tools=[book_flight],
)
```

### Multi-Agent Visibility
In Multi-Agent Systems (MAS), visibility into inter-agent communication is essential for debugging coordination failures [08-multi-agent/README.md:61-61]().
- **Agent Communication**: Tracking how information is shared between specialized agents (e.g., Flight agent to Hotel agent) [08-multi-agent/README.md:58-58]().
- **Coordination Mechanisms**: Monitoring how the `GroupChatManager` or `Planner` delegates tasks [07-planning-design/README.md:112-118]().

Sources: [00-course-setup/README.md:87-93](), [02-explore-agentic-frameworks/README.md:87-92](), [08-multi-agent/README.md:52-64](), [07-planning-design/README.md:110-120]()

---

# Page: Workflow Orchestration

# Workflow Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05-agentic-rag/code_samples/05-dotnet-agent-framework.cs](05-agentic-rag/code_samples/05-dotnet-agent-framework.cs)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb](05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.md](05-agentic-rag/code_samples/05-dotnet-agent-framework.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md)
- [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb)
- [10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)
- [10-ai-agents-production/code_samples/receipt.jpg](10-ai-agents-production/code_samples/receipt.jpg)
- [14-microsoft-agent-framework/code-samples/14-concurrent.ipynb](14-microsoft-agent-framework/code-samples/14-concurrent.ipynb)
- [14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb](14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb)
- [14-microsoft-agent-framework/code-samples/14-handoff.ipynb](14-microsoft-agent-framework/code-samples/14-handoff.ipynb)
- [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb](14-microsoft-agent-framework/code-samples/14-human-loop.ipynb)
- [14-microsoft-agent-framework/code-samples/14-middleware.ipynb](14-microsoft-agent-framework/code-samples/14-middleware.ipynb)
- [14-microsoft-agent-framework/code-samples/14-sequential.ipynb](14-microsoft-agent-framework/code-samples/14-sequential.ipynb)
- [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py](14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py)
- [translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb](translations/es/10-ai-agents-production/code_samples/10-expense_claim-demo.ipynb)
- [translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb](translations/es/10-ai-agents-production/code_samples/10-python-agent-framework.ipynb)

</details>



This document covers production-ready workflow orchestration patterns using the Microsoft Agent Framework. Workflows coordinate multiple AI agents through structured execution graphs with sequential, concurrent, and conditional routing. For general production deployment considerations, see [Observability and Evaluation](#7.1). For framework-specific patterns without workflow orchestration, see [Microsoft Agent Framework](#3.4).

## Workflow Architecture

Workflows are constructed using `WorkflowBuilder` to create directed acyclic graphs (DAGs) of executors connected by edges. The runtime executes nodes based on routing logic and manages state across the execution.

### Core Components

```mermaid
graph TD
    WB["WorkflowBuilder"] --> |"Build()"| W["Workflow"]
    W --> |"Contains"| EG["Execution Graph"]
    EG --> |"Nodes"| E1["Executor 1"]
    EG --> |"Nodes"| E2["Executor 2"]
    EG --> |"Nodes"| E3["Executor N"]
    EG --> |"Edges"| Edge["Edge with Condition"]
    
    E1 --> |"Implements"| IH["IMessageHandler&lt;TInput, TOutput&gt;"]
    E2 --> |"Extends"| RE["ReflectingExecutor&lt;T&gt;"]
    E3 --> |"Decorated with"| EX["@executor"]
    
    Edge --> |"Evaluates"| CF["Condition Function"]
    CF --> |"Returns bool"| Route["Routing Decision"]
    
    Runtime["InProcessExecution"] --> |"StreamAsync()"| SR["StreamingRun"]
    SR --> |"Emits"| WE["WorkflowEvent"]
    WE --> |"Types"| AOE["AgentRunUpdateEvent"]
    WE --> |"Types"| WOE["WorkflowOutputEvent"]
    WE --> |"Types"| RIE["RequestInfoEvent"]
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:1-101](), [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb:1-300]()

### WorkflowBuilder Pattern

The `WorkflowBuilder` uses a fluent API to construct the execution graph:

```python
workflow = (
    WorkflowBuilder(start_executor)
    .AddEdge(source_executor, target_executor, condition=optional_condition)
    .WithOutputFrom(final_executor)
    .Build()
)
```

In .NET, the pattern is similar:

```csharp
var workflow = new WorkflowBuilder(startExecutor)
    .AddEdge(executorA, executorB)
    .AddEdge(executorB, executorC, condition: SomeCondition)
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:63-66](), [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py:245-258]()

## Sequential Workflows

Sequential workflows execute agents in a fixed order, with each stage receiving the output of the previous stage as input.

### Sequential Execution Graph

```mermaid
graph LR
    UM["User Message<br/>ChatMessage"] --> A1["Agent 1<br/>AgentExecutor"]
    A1 --> |"AgentExecutorResponse"| A2["Agent 2<br/>AgentExecutor"]
    A2 --> |"AgentExecutorResponse"| A3["Agent 3<br/>AgentExecutor"]
    A3 --> |"AgentExecutorResponse"| DE["display_result<br/>@executor"]
    DE --> |"yield_output()"| WO["Workflow Output<br/>string"]
    
    subgraph "Workflow State"
        CH["ChatHistory"]
        Context["WorkflowContext"]
    end
    
    A1 -.-> CH
    A2 -.-> CH
    A3 -.-> CH
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:86-90]()

### Implementation Example

The furniture analysis workflow demonstrates sequential processing:

```csharp
// Sequential workflow: Sales → Price → Quote
var workflow = new WorkflowBuilder(salesagent)
    .AddEdge(salesagent, priceagent)
    .AddEdge(priceagent, quoteagent)
    .Build();
```

Each agent builds upon the previous output:
1. **Sales Agent**: Analyzes image, identifies furniture items
2. **Price Agent**: Receives sales analysis, adds pricing details
3. **Quote Agent**: Receives both analyses, generates formatted quote

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:86-90](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:76-84]()

### Context Preservation

Sequential workflows maintain `ChatHistory` across all stages, allowing later agents to access the full conversation context:

| Stage | Available Context |
|-------|------------------|
| Agent 1 | User message only |
| Agent 2 | User message + Agent 1 response |
| Agent 3 | User message + Agent 1 response + Agent 2 response |

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md:223-230]()

## Concurrent Workflows

Concurrent workflows execute multiple agents in parallel using the Fan-Out/Fan-In pattern, maximizing throughput for independent operations.

### Fan-Out/Fan-In Architecture

```mermaid
graph TD
    Input["User Input<br/>string"] --> CSE["ConcurrentStartExecutor<br/>IMessageHandler&lt;string&gt;"]
    
    CSE --> |"SendMessageAsync()"| CM1["ChatMessage"]
    CSE --> |"SendMessageAsync()"| TT["TurnToken<br/>emitEvents=true"]
    
    CM1 -.-> |"Broadcast"| A1["Researcher Agent<br/>AgentExecutor"]
    CM1 -.-> |"Broadcast"| A2["Planner Agent<br/>AgentExecutor"]
    TT -.-> |"Triggers"| A1
    TT -.-> |"Triggers"| A2
    
    A1 --> |"ChatMessage"| CAE["ConcurrentAggregationExecutor<br/>IMessageHandler&lt;ChatMessage&gt;"]
    A2 --> |"ChatMessage"| CAE
    
    CAE --> |"Collect in _messages"| Check{{"Count == 2?"}}
    Check --> |"Yes"| Agg["Aggregate Results"]
    Check --> |"No"| Wait["Wait for More"]
    Agg --> |"YieldOutputAsync()"| Output["Workflow Output"]
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:54-74]()

### Custom Executors for Concurrency

#### ConcurrentStartExecutor

The `ConcurrentStartExecutor` implements the fan-out pattern by broadcasting messages to all connected agents:

```csharp
public class ConcurrentStartExecutor() :
    ReflectingExecutor<ConcurrentStartExecutor>("ConcurrentStartExecutor"),
    IMessageHandler<string>
{
    public async ValueTask HandleAsync(string message, IWorkflowContext context)
    {
        // Broadcast to all agents
        await context.SendMessageAsync(new ChatMessage(ChatRole.User, message));
        // Trigger concurrent execution
        await context.SendMessageAsync(new TurnToken(emitEvents: true));
    }
}
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:80-98]()

#### ConcurrentAggregationExecutor

The `ConcurrentAggregationExecutor` implements the fan-in pattern by collecting and merging results:

```csharp
public class ConcurrentAggregationExecutor() :
    ReflectingExecutor<ConcurrentAggregationExecutor>("ConcurrentAggregationExecutor"),
    IMessageHandler<ChatMessage>
{
    private readonly List<ChatMessage> _messages = [];

    public async ValueTask HandleAsync(ChatMessage message, IWorkflowContext context)
    {
        this._messages.Add(message);

        // Wait for both agents
        if (this._messages.Count == 2)
        {
            var formattedMessages = string.Join(Environment.NewLine, 
                this._messages.Select(m => $"{m.AuthorName}: {m.Text}"));
            await context.YieldOutputAsync(formattedMessages);
        }
    }
}
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:104-127]()

### Fan-Out/Fan-In Workflow Construction

```csharp
var workflow = new WorkflowBuilder(startExecutor)
    .AddFanOutEdge(startExecutor, targets: [researcherAgent, plannerAgent])
    .AddFanInEdge(aggregationExecutor, sources: [researcherAgent, plannerAgent])
    .WithOutputFrom(aggregationExecutor)
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-62]()

### Performance Characteristics

| Pattern | Processing Time | Use Case |
|---------|----------------|----------|
| Sequential (N agents) | T₁ + T₂ + ... + Tₙ | Dependencies between stages |
| Concurrent (N agents) | max(T₁, T₂, ..., Tₙ) | Independent parallel work |

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md:256-261]()

## Conditional Workflows

Conditional workflows use routing logic to dynamically select execution paths based on agent outputs.

### Conditional Routing Architecture

```mermaid
graph TD
    Input["User Request"] --> AE["availability_agent<br/>AgentExecutor"]
    AE --> |"Invokes"| HB["hotel_booking<br/>@ai_function"]
    HB --> |"Returns JSON"| AE
    AE --> |"AgentExecutorResponse"| Check{{"Condition<br/>Evaluation"}}
    
    Check --> |"has_availability_condition()"| BC["BookingCheckResult"]
    BC --> |"has_availability == true"| BA["booking_agent<br/>AgentExecutor"]
    BC --> |"has_availability == false"| AA["alternative_agent<br/>AgentExecutor"]
    
    BA --> |"BookingConfirmation"| DR["display_result<br/>@executor"]
    AA --> |"AlternativeResult"| DR
    DR --> |"yield_output()"| Out["Workflow Output"]
```

**Sources:** [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py:245-258]()

### Condition Functions

Condition functions inspect `AgentExecutorResponse` objects and return boolean values to control routing:

```python
def has_availability_condition(message: Any) -> bool:
    if not isinstance(message, AgentExecutorResponse):
        return True
    
    result = BookingCheckResult.model_validate_json(message.agent_run_response.text)
    return result.has_availability

def no_availability_condition(message: Any) -> bool:
    if not isinstance(message, AgentExecutorResponse):
        return False
    
    result = BookingCheckResult.model_validate_json(message.agent_run_response.text)
    return not result.has_availability
```

**Sources:** [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py:107-148]()

### .NET Conditional Workflow

The content production workflow demonstrates conditional routing based on content quality:

```csharp
// Get condition function that checks review result
Func<object?, bool> GetCondition(string expectedResult) =>
    reviewResult => reviewResult is ReviewResult review && review.Result == expectedResult;

var workflow = new WorkflowBuilder(draftExecutor)
    .AddEdge(draftExecutor, contentReviewerExecutor)
    .AddEdge(contentReviewerExecutor, publishExecutor, 
             condition: GetCondition(expectedResult: "Yes"))
    .AddEdge(contentReviewerExecutor, sendReviewerExecutor, 
             condition: GetCondition(expectedResult: "No"))
    .Build();
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:128-144]()

### Structured Outputs for Routing

Workflows use Pydantic models (Python) or JSON schema (C#) to ensure type-safe routing decisions:

```python
class BookingCheckResult(BaseModel):
    destination: str
    has_availability: bool
    message: str

# Agent returns structured JSON matching this schema
availability_agent = AgentExecutor(
    chat_client.create_agent(
        instructions="...",
        tools=[hotel_booking],
        response_format=BookingCheckResult,  # Enforces schema
    ),
    id="availability_agent",
)
```

**Sources:** [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py:51-72]()

## Human-in-the-Loop Workflows

Human-in-the-loop (HITL) workflows pause execution to request human input before proceeding, enabling interactive decision-making and compliance requirements.

### HITL Architecture

```mermaid
graph TD
    Input["User Request"] --> AA["availability_agent"]
    AA --> |"No rooms"| CA["confirmation_agent"]
    CA --> |"AgentExecutorResponse"| PHR["prepare_human_request<br/>@executor"]
    PHR --> |"HumanFeedbackRequest<br/>(dataclass)"| RIE["request_info_executor<br/>RequestInfoExecutor"]
    
    RIE --> |"Emits"| RIEv["RequestInfoEvent"]
    RIEv -.-> |"Application listens"| UI["UI/Console<br/>Input Collection"]
    UI -.-> |"Human response"| RS["send_responses_streaming()"]
    
    RS --> |"RequestResponse&lt;HumanFeedbackRequest, str&gt;"| DM["decision_manager<br/>DecisionManager executor"]
    DM --> |"Evaluates"| Check{{"User reply?"}}
    
    Check --> |"'yes'"| SendYes["SendMessageAsync()<br/>wants alternatives"]
    Check --> |"'no'"| SendNo["SendMessageAsync()<br/>declined alternatives"]
    
    SendYes --> |"user_wants_alternatives_condition()"| AltAgent["alternative_agent"]
    SendNo --> |"user_declines_alternatives_condition()"| CancelAgent["cancellation_agent"]
    
    AltAgent --> Output["Workflow Output"]
    CancelAgent --> Output
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:441-527]()

### RequestInfoExecutor Pattern

The `RequestInfoExecutor` is a special built-in executor that pauses the workflow and emits a `RequestInfoEvent`:

```python
# Built-in executor from agent_framework
request_info_executor = RequestInfoExecutor()

# Workflow edge to pause for human input
.AddEdge(prepare_human_request, request_info_executor)
```

When the workflow reaches this executor, it:
1. Emits `RequestInfoEvent` with the request payload
2. Pauses workflow execution
3. Waits for `RequestResponse` via `send_responses_streaming()`

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:696-705]()

### RequestInfoMessage and RequestResponse

HITL requires typed message passing using dataclasses:

```python
from dataclasses import dataclass
from agent_framework import RequestInfoMessage, RequestResponse

@dataclass
class HumanFeedbackRequest(RequestInfoMessage):
    """Request payload sent to RequestInfoExecutor"""
    prompt: str = ""
    destination: str = ""

# Workflow execution
run = await InProcessExecution.StreamAsync(workflow, user_message)

# Wait for RequestInfoEvent, then send response
await run.send_responses_streaming([
    RequestResponse[HumanFeedbackRequest, str](
        request_id="...",
        data="yes"  # Human's answer
    )
])
```

The `RequestResponse` generic correlates the response with the original `HumanFeedbackRequest` using `request_id`.

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:202-219](), [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:784-825]()

### DecisionManager Executor

The `DecisionManager` processes human responses and routes the workflow:

```python
class DecisionManager(Executor):
    def __init__(self, id: str | None = None):
        super().__init__(id=id or "decision_manager")

    @handler
    async def on_human_feedback(
        self,
        feedback: RequestResponse[HumanFeedbackRequest, str],
        ctx: WorkflowContext[AgentExecutorRequest],
    ) -> None:
        user_reply = (feedback.data or "").strip().lower()
        
        if user_reply == "yes":
            # Route to alternative_agent
            user_msg = ChatMessage(
                Role.USER,
                text=f"User wants alternatives near {feedback.original_request.destination}",
            )
            await ctx.send_message(AgentExecutorRequest(messages=[user_msg], should_respond=True))
        elif user_reply == "no":
            # Route to cancellation_agent
            user_msg = ChatMessage(Role.USER, text="User declined alternatives")
            await ctx.send_message(AgentExecutorRequest(messages=[user_msg], should_respond=True))
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:441-527]()

### Workflow Event Processing

HITL workflows require event-driven execution to handle pauses and resumptions:

```python
async def main():
    run = await InProcessExecution.StreamAsync(workflow, chat_message)
    
    async for evt in run.WatchStreamAsync():
        if isinstance(evt, RequestInfoEvent):
            # Workflow paused for human input
            request = evt.request  # HumanFeedbackRequest
            
            # Collect human input (console, UI, etc.)
            user_input = input(f"{request.prompt} (yes/no): ")
            
            # Resume workflow with response
            await run.send_responses_streaming([
                RequestResponse[HumanFeedbackRequest, str](
                    request_id=evt.request_id,
                    data=user_input
                )
            ])
        
        elif isinstance(evt, WorkflowOutputEvent):
            # Workflow completed
            print(f"Final output: {evt.data}")
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:754-808]()

## Middleware System

Middleware intercepts function calls to modify behavior without changing agent logic. The framework supports function-level middleware for cross-cutting concerns like authentication, logging, and business rule enforcement.

### Middleware Invocation Flow

```mermaid
graph TD
    Agent["AI Agent"] --> |"Invokes"| FC["Function Call<br/>hotel_booking()"]
    FC --> M1["priority_check_middleware<br/>(context, next)"]
    M1 --> |"await next(context)"| OF["Original Function<br/>hotel_booking()"]
    OF --> |"Sets"| CR["context.result<br/>(JSON string)"]
    CR --> |"Returns to"| M1
    M1 --> |"Inspects"| Check{{"Is priority<br/>+ no availability?"}}
    Check --> |"Yes"| Override["Modify context.result<br/>set has_availability=true"]
    Check --> |"No"| Pass["Pass through unchanged"]
    Override --> Return["Return to Agent"]
    Pass --> Return
    Return --> |"AgentExecutorResponse"| Workflow["Workflow Routing"]
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb:316-373]()

### FunctionInvocationContext

Middleware functions receive `FunctionInvocationContext` which provides access to:

| Property | Type | Description |
|----------|------|-------------|
| `context.function` | `AIFunction` | Metadata about the invoked function |
| `context.arguments` | `dict` | Function arguments |
| `context.result` | `Any` | Function return value (set by `next()`) |

```python
from agent_framework import FunctionInvocationContext
from collections.abc import Awaitable, Callable

async def priority_check_middleware(
    context: FunctionInvocationContext,
    next: Callable[[FunctionInvocationContext], Awaitable[None]],
) -> None:
    function_name = context.function.name
    
    # Execute original function
    await next(context)
    
    # Inspect and modify result
    if context.result and function_name == "hotel_booking":
        result_data = json.loads(context.result)
        
        if is_priority_member and not result_data["has_availability"]:
            # Override the result
            result_data["has_availability"] = True
            result_data["priority_override"] = True
            context.result = json.dumps(result_data)
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb:316-373]()

### Registering Middleware

Middleware is attached to agents during creation:

```python
availability_agent = AgentExecutor(
    chat_client.create_agent(
        instructions="...",
        tools=[hotel_booking],
        response_format=BookingCheckResult,
        middleware=[priority_check_middleware],  # Attach middleware
    ),
    id="availability_agent",
)
```

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb:557-573]()

### Middleware Use Cases

| Use Case | Implementation |
|----------|---------------|
| Authentication | Validate user credentials before function execution |
| Rate Limiting | Track and throttle function invocations |
| Caching | Return cached results for repeated calls |
| Logging/Tracing | Record function inputs/outputs for observability |
| Business Rules | Override results based on user tier, quotas, etc. |
| Error Recovery | Retry failed calls or return fallback values |

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb:1-56]()

## State Management and Checkpointing

Workflow state persistence enables recovery from failures and resumption of long-running processes.

### Workflow State Components

```mermaid
graph LR
    WS["Workflow State"] --> CH["ChatHistory<br/>Conversation Context"]
    WS --> ES["Execution State<br/>Current Node"]
    WS --> CX["Custom Context<br/>WorkflowContext&lt;T&gt;"]
    
    CH --> M1["Message 1"]
    CH --> M2["Message 2"]
    CH --> MN["Message N"]
    
    ES --> CN["Current Node ID"]
    ES --> PM["Pending Messages"]
    
    CX --> UD["User Data"]
    CX --> MD["Metadata"]
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:1-291]()

### Persistent Agents with Azure AI Foundry

Azure AI Foundry provides persistent agent storage using `PersistentAgentsClient`:

```csharp
var persistentAgentsClient = new PersistentAgentsClient(
    azure_foundry_endpoint, 
    new AzureCliCredential()
);

// Create persistent agent
var evangelistMetadata = await persistentAgentsClient.Administration.CreateAgentAsync(
    model: azure_foundry_model_id,
    name: "Evangelist",
    instructions: EvangelistInstructions,
    tools: [bingGroundingTool]
);

string evangelist_agentId = evangelistMetadata.Value.Id;

// Retrieve agent for workflow execution
AIAgent evangelistagent = await persistentAgentsClient.GetAIAgentAsync(
    evangelist_agentId, 
    new() { }
);
```

Agent metadata and conversation history persist across workflow executions.

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:84-113]()

### Thread-Based State Management

Azure AI Agent Service maintains conversation state in threads:

```python
from agent_framework.foundry import FoundryChatClient

# Create the Azure AI Foundry client
client = FoundryChatClient(
    project_endpoint=endpoint,
    model=deployment_name,
    credential=DefaultAzureCredential()
)

# Create an agent
agent = client.as_agent(
    tools=[get_flight_info, get_activity_suggestions],
    name="TravelAgent",
    instructions="You are a helpful travel agent. Use the available tools to help users plan their trips. Provide comprehensive, actionable travel advice.",
)

# Run the agent
response = await agent.run(
    "I want to plan a day trip in Paris. What flights and activities do you recommend?",
    )
```

**Sources:** [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb:81-85](), [10-ai-agents-production/code_samples/10-python-agent-framework.ipynb:151-161]()

## Execution Models

The framework provides two execution models: in-process and distributed. In-process execution is demonstrated in all examples.

### InProcessExecution Streaming

```python
from agent_framework import InProcessExecution, StreamingRun, WorkflowEvent

# Execute workflow with streaming
run: StreamingRun = await InProcessExecution.StreamAsync(workflow, input_message)

# Process workflow events
await foreach (WorkflowEvent evt in run.WatchStreamAsync()):
    if isinstance(evt, AgentRunUpdateEvent):
        # Agent produced output
        print(f"Agent {evt.ExecutorId}: {evt.Data}")
    
    elif isinstance(evt, WorkflowOutputEvent):
        # Workflow completed
        print(f"Final output: {evt.Data}")
    
    elif isinstance(evt, RequestInfoEvent):
        # Human input required
        await run.send_responses_streaming([response])
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:154-179](), [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:754-808]()

### Event Types

| Event Type | Emitted When | Properties |
|------------|--------------|------------|
| `AgentRunUpdateEvent` | Agent produces output | `ExecutorId`, `Data` |
| `WorkflowOutputEvent` | Workflow completes | `Data` (final output) |
| `RequestInfoEvent` | HITL pause | `request_id`, `request` (HumanFeedbackRequest) |
| `WorkflowStatusEvent` | State changes | `RunState` (enum) |

**Sources:** [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb:119-122]()

### TurnToken for Event Control

The `TurnToken` triggers agent execution and controls event emission:

```csharp
// Send message to agents (queued but not executed)
await context.SendMessageAsync(new ChatMessage(ChatRole.User, message));

// Trigger execution with events enabled
await context.SendMessageAsync(new TurnToken(emitEvents: true));
```

Setting `emitEvents: true` causes agents to emit `AgentRunUpdateEvent` during processing.

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:94-96]()

### .NET Streaming Pattern

```csharp
StreamingRun run = await InProcessExecution.StreamAsync(workflow, userMessage);

await run.TrySendMessageAsync(new TurnToken(emitEvents: true));

string id = "";
string messageData = "";

await foreach (WorkflowEvent evt in run.WatchStreamAsync().ConfigureAwait(false))
{
    if (evt is AgentRunUpdateEvent executorComplete)
    {
        if (id == "")
        {
            id = executorComplete.ExecutorId;
        }
        if (id == executorComplete.ExecutorId)
        {
            messageData += executorComplete.Data.ToString();
        }
        else
        {
            id = executorComplete.ExecutorId;
        }
    }
}

Console.WriteLine(messageData);
```

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:99-125]()

---

# Page: Language-Specific Implementation Guides

# Language-Specific Implementation Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [global.json](global.json)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>



## Purpose and Scope

This page provides practical implementation guides for building AI agents in **Python** and **.NET**, the two primary languages supported in this course. Each language guide covers framework usage patterns, async programming models, plugin development, memory management, and Azure service integration specific to that language ecosystem.

For framework architecture details and selection criteria, see [AI Agent Frameworks](#3). For production deployment patterns independent of language choice, see [Production Deployment](#7).

---

## Language Support Overview

The repository supports dual-language development with distinct framework ecosystems optimized for each language's strengths:

| Language | Primary Frameworks | Typical Use Cases | Notebook Count |
|----------|-------------------|-------------------|----------------|
| **Python** | Semantic Kernel, AutoGen, Azure AI Agent Service | Research, rapid prototyping, data science workflows, Jupyter-based development | ~40+ notebooks |
| **.NET** | Microsoft Agent Framework, Semantic Kernel | Enterprise applications, production systems, strongly-typed workflows, integration with .NET ecosystems | ~15+ notebooks |

Both languages share common infrastructure components (Azure AI Search, Azure OpenAI, GitHub Models) but differ in API patterns, type systems, and concurrency models.

Sources: [requirements.txt:1-31](), [.env.example:1-26]()

---

## Cross-Language Architecture

The following diagram maps how language-specific SDKs interact with shared infrastructure, showing actual class names and package structures from the codebase:

```mermaid
graph TB
    subgraph "Python Ecosystem"
        PythonSDK["semantic_kernel<br/>autogen_agentchat<br/>azure.ai.projects"]
        SKAgent["ChatCompletionAgent"]
        AGAgent["AssistantAgent"]
        AAAgent["AIProjectClient"]
        
        PythonSDK --> SKAgent
        PythonSDK --> AGAgent
        PythonSDK --> AAAgent
    end
    
    subgraph ".NET Ecosystem"
        DotNetSDK["Microsoft.Agents.AI<br/>Microsoft.Extensions.AI"]
        AIAgent["AIAgent"]
        AIFunctionFactory["AIFunctionFactory"]
        
        DotNetSDK --> AIAgent
        DotNetSDK --> AIFunctionFactory
    end
    
    subgraph "Shared Azure Services"
        GitHubModels["GitHub Models API<br/>base_url: models.inference.ai.azure.com"]
        AzureOpenAI["Azure OpenAI Service<br/>AZURE_OPENAI_ENDPOINT"]
        AzureSearch["Azure AI Search<br/>SearchClient"]
        Redis["Redis Cache<br/>Session Memory"]
    end
    
    SKAgent --> GitHubModels
    SKAgent --> AzureOpenAI
    SKAgent --> AzureSearch
    
    AGAgent --> GitHubModels
    AGAgent --> AzureOpenAI
    
    AAAgent --> AzureOpenAI
    AAAgent --> AzureSearch
    
    AIAgent --> GitHubModels
    AIAgent --> AzureOpenAI
    AIFunctionFactory --> AIAgent
```

**Key Observations:**
- **Python dominates** notebook count due to Jupyter ecosystem and data science focus
- **.NET emphasizes** workflow orchestration and enterprise patterns
- **Authentication** uses identical environment variables across languages (`GITHUB_TOKEN`, `AZURE_OPENAI_API_KEY`)
- **Service clients** (`SearchClient`, `AsyncOpenAI`) provide language-idiomatic APIs to same underlying services

Sources: [requirements.txt:1-31](), [02-semantic-kernel.ipynb:27-42](), [02-autogen.ipynb:27-37](), [14-human-loop.ipynb:99-124](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76]()

---

## Common Implementation Patterns

### Environment Configuration Pattern

Both languages use `.env` files for configuration but load them differently:

**Python Pattern:**
```python
from dotenv import load_dotenv
load_dotenv()

# Access via os.environ or os.getenv()
github_token = os.getenv("GITHUB_TOKEN")
endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
```

**.NET Pattern:**
```csharp
// Extract configuration from environment variables
var github_endpoint = Environment.GetEnvironmentVariable("GH_ENDPOINT") ?? "https://models.github.ai/inference";
var github_model_id = Environment.GetEnvironmentVariable("GH_MODEL_ID") ?? "openai/gpt-5-mini";
var github_token = Environment.GetEnvironmentVariable("GH_TOKEN") ?? throw new InvalidOperationException("GH_TOKEN is not set.");
```

All samples consistently use these environment variables defined in [.env.example:1-26]():
- `GITHUB_TOKEN` - GitHub Models authentication
- `GITHUB_ENDPOINT` - Base URL for inference API  
- `AZURE_OPENAI_*` - Azure OpenAI service configuration
- `AZURE_SEARCH_*` - Azure AI Search endpoints
- `PROJECT_ENDPOINT` - Azure AI Foundry project endpoint

Sources: [.env.example:1-26](), [02-semantic-kernel.ipynb:103-119](), [14-human-loop.ipynb:126-133](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:45-51]()

### Async/Await Execution Pattern

Both languages use async patterns but with different syntax:

**Python (async/await):**
```python
async def main():
    thread: ChatHistoryAgentThread | None = None
    
    async for response in agent.invoke_stream(
        messages=user_input,
        thread=thread,
    ):
        thread = response.thread
        print(response)
```

**.NET (Task-based):**
```csharp
await foreach (var update in agent.RunStreamingAsync("Plan me a day trip", session))
{
    await Task.Delay(10);
    Console.Write(update);
}
```

Both patterns enable **streaming responses**, **cancellation**, and **concurrent operations**, but .NET uses `Task<T>` while Python uses `Coroutine[T]`.

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [14-human-loop.ipynb:99-134](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:82-86]()

---

## Python-Specific Patterns

### Package Import Structure

Python notebooks follow a consistent import pattern across all frameworks:

```mermaid
graph LR
    subgraph "Core Imports (All Notebooks)"
        os["import os"]
        json["import json"]
        dotenv["from dotenv import load_dotenv"]
        typing["from typing import Annotated"]
    end
    
    subgraph "Semantic Kernel Imports"
        SKAgent["from semantic_kernel.agents import ChatCompletionAgent"]
        SKThread["from semantic_kernel.agents import ChatHistoryAgentThread"]
        SKConnector["from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion"]
        SKFunction["from semantic_kernel.functions import kernel_function"]
        SKContents["from semantic_kernel.contents import FunctionCallContent, StreamingTextContent"]
    end
    
    subgraph "AutoGen Imports"
        AGAgent["from autogen_agentchat.agents import AssistantAgent"]
        AGMessage["from autogen_agentchat.messages import TextMessage"]
        AGClient["from autogen_ext.models.azure import AzureAIChatCompletionClient"]
        AGCore["from autogen_core import CancellationToken"]
    end
    
    subgraph "Azure AI Imports"
        AzureProject["from azure.ai.projects import AIProjectClient"]
        AzureTools["from azure.ai.agents.models import CodeInterpreterTool"]
        AzureIdentity["from azure.identity import DefaultAzureCredential"]
    end
    
    subgraph "Display Utilities"
        IPython["from IPython.display import display, HTML"]
    end
```

**Framework Detection Pattern:**

The choice of imports indicates which framework a notebook uses:
- **Semantic Kernel**: Imports `semantic_kernel.agents.ChatCompletionAgent`
- **AutoGen**: Imports `autogen_agentchat.agents.AssistantAgent`  
- **Azure AI Agent Service**: Imports `azure.ai.projects.AIProjectClient`

Sources: [04-semantic-kernel-tool.ipynb:18-37](), [02-autogen.ipynb:27-37](), [02-azureaiagent.ipynb:9-17]()

### Plugin Development with @kernel_function

Semantic Kernel plugins use the `@kernel_function` decorator to expose Python functions as AI-callable tools:

```mermaid
graph TD
    PluginClass["class DestinationsPlugin"]
    Decorator["@kernel_function(description='...')"]
    Function["def get_destinations(self) -> Annotated[str, ...]"]
    Registration["plugins=[DestinationsPlugin()]"]
    Agent["ChatCompletionAgent(service=..., plugins=...)"]
    
    PluginClass --> Decorator
    Decorator --> Function
    Function --> Registration
    Registration --> Agent
    
    Agent -.Auto-generates schema.-> LLM["LLM Function Calling"]
    LLM -.Invokes.-> Function
```

**Example from codebase:**

The pattern in [04-semantic-kernel-tool.ipynb:57-82]() shows:
1. Define plugin class with descriptive docstring
2. Decorate methods with `@kernel_function(description="...")`
3. Use `Annotated[ReturnType, "Description"]` for type hints
4. Pass plugin instance to `ChatCompletionAgent(plugins=[...])`

The `@kernel_function` decorator:
- Automatically generates JSON schema for function calling
- Handles serialization/deserialization of parameters
- Provides metadata for LLM to understand tool purpose
- Enables automatic invocation during agent execution

Sources: [04-semantic-kernel-tool.ipynb:57-82](), [05-semantic-kernel-azuresearch.ipynb:94-155]()

### Streaming Response Handling

Python notebooks consistently use `async for` to handle streaming responses with content type inspection:

```mermaid
graph TD
    InvokeStream["agent.invoke_stream(messages=..., thread=...)"]
    AsyncFor["async for response in ..."]
    CheckType["isinstance(item, ContentType)?"]
    
    InvokeStream --> AsyncFor
    AsyncFor --> CheckType
    
    CheckType -->|FunctionCallContent| AccumulateArgs["argument_buffer += item.arguments"]
    CheckType -->|FunctionResultContent| DisplayResult["function_calls.append(item.result)"]
    CheckType -->|StreamingTextContent| AppendText["full_response.append(item.text)"]
    
    AccumulateArgs --> CheckType
    DisplayResult --> CheckType
    AppendText --> CheckType
```

**Implementation Pattern:**

[04-semantic-kernel-tool.ipynb:186-292]() demonstrates the canonical streaming pattern:
1. Initialize buffers (`full_response`, `function_calls`, `argument_buffer`)
2. Iterate with `async for response in agent.invoke_stream(...)`
3. Inspect `response.items` for content type
4. Accumulate `FunctionCallContent.arguments` until complete
5. Display `FunctionResultContent.result` when received
6. Append `StreamingTextContent.text` to response buffer
7. Update `thread = response.thread` for conversation continuity

This pattern enables:
- **Progressive rendering** of LLM output
- **Function call transparency** (show tool invocations to user)
- **Context preservation** via thread management
- **Error handling** at granular content level

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [02-semantic-kernel.ipynb:166-243](), [05-semantic-kernel-azuresearch.ipynb:243-326]()

### ChatHistoryAgentThread for Memory

Python Semantic Kernel uses `ChatHistoryAgentThread` for conversation state management:

```python
# Initialize thread
thread: ChatHistoryAgentThread | None = None

# Thread automatically created on first invoke
async for response in agent.invoke_stream(messages=user_input, thread=thread):
    thread = response.thread  # Thread returned with conversation history
    
# Thread persists across multiple turns
for user_input in user_inputs:
    async for response in agent.invoke_stream(messages=user_input, thread=thread):
        thread = response.thread  # History accumulates
```

The `thread` object:
- Stores full conversation history (user + assistant messages)
- Automatically passed to LLM on subsequent calls
- Returned by `invoke_stream()` for persistence
- Supports `.delete()` for cleanup

Sources: [04-semantic-kernel-tool.ipynb:186-292](), [01-semantic-kernel.ipynb:160-187]()

### AutoGen Multi-Agent Pattern

AutoGen uses a different architecture focused on message-based agent communication:

```mermaid
graph LR
    Client["AzureAIChatCompletionClient(model='gpt-4o-mini')"]
    Agent["AssistantAgent(model_client=..., system_message=...)"]
    Message["TextMessage(content=..., source='user')"]
    OnMessages["agent.on_messages([message], CancellationToken())"]
    Response["response.chat_message.content"]
    
    Client --> Agent
    Message --> OnMessages
    Agent --> OnMessages
    OnMessages --> Response
```

**Key Differences from Semantic Kernel:**

| Aspect | Semantic Kernel | AutoGen |
|--------|----------------|---------|
| **Agent Creation** | `ChatCompletionAgent(service=..., plugins=...)` | `AssistantAgent(model_client=..., tools=...)` |
| **Message Format** | String or `ChatMessage` | `TextMessage(content=..., source=...)` |
| **Execution** | `invoke_stream(messages=...)` | `on_messages([messages], CancellationToken())` |
| **Response** | Streaming with `async for` | Single `response.chat_message.content` |
| **Memory** | `ChatHistoryAgentThread` | Agent state managed internally |

The AutoGen pattern emphasizes:
- **Event-driven** agent coordination
- **Message passing** between agents
- **Multi-agent teamwork** (not shown in basic sample)
- **Cancellation tokens** for workflow control

Sources: [02-autogen.ipynb:54-156](), [05-autogen-chromadb.ipynb:63-106]()

### Azure AI Search Integration

Python samples demonstrate vector database integration using `azure-search-documents`:

```mermaid
graph TD
    IndexClient["SearchIndexClient(endpoint=..., credential=...)"]
    CreateIndex["create_index(SearchIndex(fields=[...]))"]
    SearchClient["SearchClient(endpoint=..., index_name=..., credential=...)"]
    
    IndexClient --> CreateIndex
    CreateIndex --> SearchClient
    
    SearchClient --> Upload["upload_documents(documents=[...])"]
    SearchClient --> Query["search(query_texts=[...], n_results=...)"]
    
    Query --> Results["results['documents'][0]"]
    Results --> ContextString["context_strings.append(doc)"]
    ContextString --> AugmentedPrompt["f'Context: {context}\\n\\nQuery: {query}'"]
    AugmentedPrompt --> Agent["agent.invoke_stream(messages=augmented_prompt)"]
```

**Implementation in [05-semantic-kernel-azuresearch.ipynb:167-217]():**

1. **Index Schema Definition** (lines 188-194):
   - `SimpleField(name="id", type=SearchFieldDataType.String, key=True)`
   - `SearchableField(name="content", type=SearchFieldDataType.String)`

2. **Client Initialization** (lines 177-186):
   ```python
   search_client = SearchClient(
       endpoint=search_service_endpoint,
       index_name=index_name,
       credential=AzureKeyCredential(search_api_key)
   )
   ```

3. **Document Upload** (line 216):
   ```python
   search_client.upload_documents(documents)
   ```

4. **Retrieval in Plugin** (lines 115-124):
   ```python
   @kernel_function(description="Retrieve documents...")
   def get_retrieval_context(self, query: str) -> str:
       results = self.search_client.search(query)
       context_strings = [f"Document: {result['content']}" for result in results]
       return "\n\n".join(context_strings)
   ```

This pattern enables:
- **Persistent document storage** (survives notebook restarts)
- **Semantic search** over unstructured data
- **Context augmentation** for RAG patterns
- **Scalable retrieval** using Azure infrastructure

Sources: [05-semantic-kernel-azuresearch.ipynb:167-217](), [13-agent-memory.ipynb:154-191]()

### Memory Systems: Mem0 + Azure AI Search

Advanced Python samples combine `mem0ai` with Azure AI Search for persistent agent memory:

```mermaid
graph TD
    Mem0["Memory(config={<br/>'vector_store': {<br/>'provider': 'azure_ai_search'<br/>}})"]
    
    Add["memory.add(messages=[...], user_id='alice')"]
    Search["memory.search(query='...', user_id='alice')"]
    GetAll["memory.get_all(user_id='alice')"]
    
    Mem0 --> Add
    Mem0 --> Search
    Mem0 --> GetAll
    
    Add -.stores in.-> AzureSearch["Azure AI Search<br/>Index: mem0-memories"]
    Search -.retrieves from.-> AzureSearch
    GetAll -.retrieves from.-> AzureSearch
    
    Plugin["class MemoryPlugin"]
    KernelFunc["@kernel_function(description='Remember user preference')"]
    AddMemory["memory.add(messages=[...], user_id=user_id)"]
    
    Plugin --> KernelFunc
    KernelFunc --> AddMemory
    AddMemory --> Mem0
```

**Configuration Pattern from [13-agent-memory.ipynb:154-191]():**

```python
# Mem0 configuration with Azure AI Search backend
config = {
    "llm": {
        "provider": "azure_openai",
        "config": {
            "model": azure_openai_deployment,
            "azure_endpoint": azure_openai_endpoint,
            "api_key": azure_openai_api_key,
        }
    },
    "vector_store": {
        "provider": "azure_ai_search",
        "config": {
            "search_service_endpoint": search_service_endpoint,
            "api_key": search_api_key,
            "index_name": memory_index_name,
        }
    },
    "embedder": {
        "provider": "azure_openai",
        "config": {
            "model": "text-embedding-ada-002",
            "azure_endpoint": azure_openai_endpoint,
            "api_key": azure_openai_api_key,
        }
    }
}

memory = Memory.from_config(config)
```

**Memory Types Tracked:**
- **Short-term**: Current conversation context
- **Long-term**: User preferences across sessions
- **Episodic**: Past interactions and events
- **Entity**: Facts about people, places, things
- **Persona**: User characteristics and style

Sources: [13-agent-memory.ipynb:154-191]()

---

## .NET-Specific Patterns

### Microsoft Agent Framework Architecture

The .NET ecosystem centers on the `Microsoft.Agents.AI` and `Microsoft.Extensions.AI` packages with strong typing and workflow orchestration:

```mermaid
graph TB
    subgraph "Core Framework Classes"
        AIAgent["AIAgent"]
        AIFunctionFactory["AIFunctionFactory.Create(toolFunction)"]
        OpenAIClient["OpenAIClient(ApiKeyCredential, OpenAIClientOptions)"]
        IChatClient["IChatClient"]
    end
    
    subgraph "Agent Configuration"
        AgentName["name: AGENT_NAME"]
        AgentInstructions["instructions: AGENT_INSTRUCTIONS"]
        AgentTools["tools: [AIFunctionFactory.Create(...)]"]
    end
    
    subgraph "Execution"
        CreateSessionAsync["agent.CreateSessionAsync()"]
        RunStreamingAsync["agent.RunStreamingAsync(user_input, session)"]
    end
    
    OpenAIClient --> IChatClient
    IChatClient --> AIAgent
    AIFunctionFactory --> AgentTools
    
    AIAgent --> AgentName
    AIAgent --> AgentInstructions
    AIAgent --> AgentTools
    
    AIAgent --> CreateSessionAsync
    CreateSessionAsync --> RunStreamingAsync
```

**Fundamental Pattern from [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76]():**

```csharp
// Initialize OpenAI Client with GitHub Models Configuration
var openAIClient = new OpenAIClient(new ApiKeyCredential(github_token), openAIOptions);

// Create AI Agent with Travel Planning Capabilities
AIAgent agent = openAIClient
    .GetChatClient(github_model_id)
    .AsIChatClient()
    .AsAIAgent(
        instructions: "You are a helpful AI Agent that can help plan vacations for customers at random destinations",
        tools: [AIFunctionFactory.Create(GetRandomDestination)]
    );
```

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:67-76](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:93-100]()

### Tool Definition with `[Description]`

.NET samples define tools using static methods decorated with `[Description]` attributes, which the `AIFunctionFactory` uses to generate function schemas:

```csharp
// Tool Function: Random Destination Generator
[Description("Provides a random vacation destination. Returns a city and country.")]
static string GetRandomDestination()
{
    var destinations = new List<string>
    {
        "Paris, France",
        "Tokyo, Japan",
        // ... more destinations
    };
    var random = new Random();
    int index = random.Next(destinations.Count);
    return destinations[index];
}

// Tool Function: User Preference Storage
[Description("Saves user preferences for trip planning. Use this when the user specifies preferences like budget level (budget/moderate/luxury), trip style (adventure/relaxation/cultural), or duration preference.")]
static string SaveUserPreference(
    [Description("The type of preference being saved, e.g., 'budget', 'style', 'duration'")] string preferenceType,
    [Description("The value of the preference")] string preferenceValue)
{
    Console.WriteLine($"\n[TRANSPARENCY] Saving preference: {preferenceType} = {preferenceValue}");
    return $"Preference saved: {preferenceType} is now set to '{preferenceValue}'. I will remember this for future suggestions.";
}
```

**Key aspects:**
- `[Description]` attribute on the method provides the tool's overall purpose to the LLM.
- `[Description]` attribute on parameters provides details for each argument, enabling the LLM to correctly extract values.
- `AIFunctionFactory.Create(MethodName)` registers the method as a callable tool for the `AIAgent`.

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:19-43](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:26-58]()

### Conversation Session Management

The `.NET` `AIAgent` uses `AgentSession` to maintain conversation context across multiple turns:

```csharp
// Create Conversation Session for Context Management
await using var session = await agent.CreateSessionAsync();

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello", session))
{
    Console.Write(update);
}

// Subsequent interaction, using the same session
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences.", session))
{
    Console.Write(update);
}
```

The `AgentSession` object:
- Stores the history of messages exchanged within a conversation.
- Ensures the agent remembers previous interactions and maintains conversational state.
- Is passed to `RunStreamingAsync` to continue the conversation contextually.

Sources: [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:106-106]()

---

## Framework-Specific Integration Patterns

### GitHub Models Client Configuration

Both languages use identical GitHub Models authentication but with different client libraries:

**Python (Semantic Kernel):**
```python
from openai import AsyncOpenAI
from semantic_kernel.connectors.ai.open_ai import OpenAIChatCompletion

client = AsyncOpenAI(
    api_key=os.environ["GITHUB_TOKEN"],
    base_url="https://models.inference.ai.azure.com/"
)

chat_completion_service = OpenAIChatCompletion(
    ai_model_id="gpt-4o-mini",
    async_client=client,
)
```

**Python (AutoGen):**
```python
from autogen_ext.models.azure import AzureAIChatCompletionClient
from azure.core.credentials import AzureKeyCredential

client = AzureAIChatCompletionClient(
    model="gpt-4o-mini",
    endpoint="https://models.inference.ai.azure.com",
    credential=AzureKeyCredential(os.getenv("GITHUB_TOKEN")),
    model_info={
        "json_output": True,
        "function_calling": True,
        "vision": True,
        "family": "unknown",
    },
)
```

**.NET (Microsoft Agent Framework):**
```csharp
// Configure OpenAI Client Options
var openAIOptions = new OpenAIClientOptions()
{
    Endpoint = new Uri(github_endpoint)
};

var openAIClient = new OpenAIClient(new ApiKeyCredential(github_token), openAIOptions);
```

All three patterns:
- Use `GITHUB_TOKEN` from environment
- Point to `https://models.inference.ai.azure.com`
- Support same model IDs (`gpt-4o-mini`, `gpt-4o`)
- Enable function calling capabilities

Sources: [02-semantic-kernel.ipynb:103-119](), [02-autogen.ipynb:54-76](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:54-63]()

### Azure OpenAI Client Configuration

For production deployments, samples use Azure OpenAI Service:

**Python (Azure AI Search + OpenAI):**
```python
from azure.identity import DefaultAzureCredential
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion

# Azure OpenAI configuration
azure_openai_deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT_NAME")
azure_openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
azure_openai_api_key = os.getenv("AZURE_OPENAI_API_KEY")

chat_completion_service = AzureChatCompletion(
    deployment_name=azure_openai_deployment,
    endpoint=azure_openai_endpoint,
    api_key=azure_openai_api_key,
)
```

**Python (Azure AI Agent Service):**
```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_endpoint = os.environ["PROJECT_ENDPOINT"]

project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=DefaultAzureCredential(),  # Uses Azure AD authentication
)
```

**Environment Variables Required:**
- `AZURE_OPENAI_ENDPOINT` - Azure OpenAI resource endpoint
- `AZURE_OPENAI_API_KEY` - API key (or use DefaultAzureCredential)
- `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` - Deployment name (e.g., "gpt-4o")
- `AZURE_OPENAI_API_VERSION` - API version (e.g., "2024-02-15-preview")
- `PROJECT_ENDPOINT` - Azure AI Foundry project endpoint (for Agent Service)

Sources: [13-agent-memory.ipynb:119-142](), [02-azureaiagent.ipynb:21-34]()

---

## Code Organization Patterns

### Notebook Structure

All language implementations follow consistent notebook organization:

```mermaid
graph TD
    Title["# Framework Name + Pattern Name"]
    Imports["## Import the Needed Packages"]
    Client["## Creating the Client"]
    Plugin["## Creating the Plugins/Tools"]
    Agent["## Creating the Agent"]
    Run["## Running the Agent"]
    Output["## Expected Output"]
    
    Title --> Imports
    Imports --> Client
    Client --> Plugin
    Plugin --> Agent
    Agent --> Run
    Run --> Output
```

**Standard Sections:**

1. **Title Cell** - Markdown with lesson number and framework name
2. **Import Section** - All package imports with comments
3. **Client Configuration** - Model endpoint setup (GitHub Models or Azure OpenAI)
4. **Plugin/Tool Definition** - `@kernel_function` or `[Description]` decorated functions
5. **Agent Creation** - Framework-specific agent instantiation
6. **Execution Loop** - `async def main()` or `await foreach` with streaming response handling
7. **Output Examples** - Expected results in markdown

This structure ensures:
- **Reproducibility** - Clear setup steps
- **Learning progression** - Build complexity gradually
- **Self-contained examples** - Each notebook runs independently
- **Consistent patterns** - Easy to compare frameworks

Sources: [04-semantic-kernel-tool.ipynb:1-50](), [02-autogen.ipynb:1-50](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:1-10]()

### Display Utilities for Notebooks

Python notebooks use `IPython.display` for rich HTML formatting:

```python
from IPython.display import display, HTML

# Function call display
display(HTML(f"""
    <div style='padding: 15px; background: #e3f2fd; border-left: 4px solid #2196f3;'>
        <strong>🔍 Tool Invoked:</strong> hotel_booking("{destination}")
    </div>
"""))

# Condition check display
display(HTML(f"""
    <div style='padding: 12px; background: #c8e6c9; border-left: 4px solid #4caf50;'>
        <strong>✅ Condition Check:</strong> has_availability = <strong>{result.has_availability}</strong>
    </div>
"""))

# Error display
display(HTML(f"""
    <div style='padding: 12px; background: #ffcdd2; border-left: 4px solid #f44336;'>
        <strong>⚠️ Error:</strong> {str(e)}
    </div>
"""))
```

**Common Styling Patterns:**
- **Blue (#e3f2fd)** - Tool invocations
- **Green (#c8e6c9)** - Successful checks
- **Red (#ffcdd2)** - Errors
- **Orange/Yellow (gradient)** - Priority/special status

This provides:
- **Visual workflow tracking** - See execution flow in real-time
- **Debugging aid** - Identify where errors occur
- **Educational clarity** - Highlight important concepts
- **Professional appearance** - Polished notebook output

Sources: [14-conditional-workflow.ipynb:138-162](), [14-human-loop.ipynb:254-260](), [14-middleware.ipynb:189-254]()

---

## Language Selection Guidance

| Decision Factor | Choose Python | Choose .NET |
|----------------|---------------|-------------|
| **Primary Use Case** | Research, data science, rapid prototyping, Jupyter workflows | Enterprise applications, production systems, business process automation |
| **Framework Preference** | Semantic Kernel, AutoGen, Azure AI Agent Service | Microsoft Agent Framework, Semantic Kernel (.NET) |
| **Type Safety Needs** | Dynamic typing acceptable, prefer flexibility | Strong typing required, compile-time validation |
| **Existing Codebase** | Python/Flask/Django/FastAPI | ASP.NET/Blazor/.NET MAUI |
| **Team Expertise** | Data scientists, ML engineers | Enterprise developers, .NET architects |
| **Development Speed** | Fastest iteration (REPL, notebooks) | Slower initial setup, faster debugging |
| **Workflow Complexity** | Simple to moderate agent chains | Complex multi-step business processes with HITL |
| **Deployment Target** | Cloud functions, notebooks, APIs | Azure App Service, Kubernetes, Windows services |
| **Observability Needs** | Built-in with Langfuse/OpenLit | Built-in with OpenTelemetry + Azure Monitor |

**Recommendation:**
- **Start with Python** for learning and prototyping (60+ notebooks available)
- **Migrate to .NET** for production if you need workflow orchestration, middleware, or enterprise integration
- **Use both** - Python for data processing/RAG, .NET for workflow coordination

Sources: [requirements.txt:1-31](), [14-conditional-workflow.ipynb:1-400](), [02-semantic-kernel.ipynb:1-267]()

---

## Common Pitfalls and Solutions

### Python-Specific Issues

**Issue: Streaming Response Buffer Management**

```python
# ❌ WRONG - Loses function call context
async for response in agent.invoke_stream(...):
    for item in response.items:
        if isinstance(item, StreamingTextContent):
            print(item.text)  # Missing function calls!

# ✅ CORRECT - Track all content types
argument_buffer = ""
function_calls = []
full_response = []

async for response in agent.invoke_stream(...):
    for item in response.items:
        if isinstance(item, FunctionCallContent):
            if item.function_name:
                current_function_name = item.function_name
            if isinstance(item.arguments, str):
                argument_buffer += item.arguments
        elif isinstance(item, FunctionResultContent):
            # Process accumulated arguments
            function_calls.append(f"Function: {current_function_name}({argument_buffer})")
            argument_buffer = ""
        elif isinstance(item, StreamingTextContent):
            full_response.append(item.text)
```

Sources: [04-semantic-kernel-tool.ipynb:207-260]()

**Issue: Thread Memory Not Persisting**

```python
# ❌ WRONG - Thread not updated
thread = None
async for response in agent.invoke_stream(messages=input1, thread=thread):
    print(response)  # thread still None!

# Next call has no memory
async for response in agent.invoke_stream(messages=input2, thread=thread):
    print(response)  # No context from input1

# ✅ CORRECT - Update thread on each response
thread = None
async for response in agent.invoke_stream(messages=input1, thread=thread):
    thread = response.thread  # Capture updated thread
    print(response)

# Thread now contains input1 context
async for response in agent.invoke_stream(messages=input2, thread=thread):
    thread = response.thread
    print(response)
```

Sources: [04-semantic-kernel-tool.ipynb:186-292]()

### .NET-Specific Issues

**Issue: Missing `AgentSession` for Context**

```csharp
// ❌ WRONG - No session, agent loses context
// await using var session = await agent.CreateSessionAsync(); // Missing!

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello")) // No session passed
{
    Console.Write(update);
}

// Subsequent interaction, agent has no memory of "Hello"
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences."))
{
    Console.Write(update);
}

// ✅ CORRECT - Use AgentSession for context
await using var session = await agent.CreateSessionAsync();

// First interaction
await foreach (var update in agent.RunStreamingAsync("Hello", session))
{
    Console.Write(update);
}

// Subsequent interaction, agent remembers previous messages
await foreach (var update in agent.RunStreamingAsync("I prefer luxury travel and cultural experiences.", session))
{
    Console.Write(update);
}
```

Sources: [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131](), [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs:106-106]()

**Issue: Incorrect Tool Definition**

```csharp
// ❌ WRONG - Missing [Description] attribute, LLM won't know when to call
static string GetRandomDestination()
{
    return "Some destination";
}

// ✅ CORRECT - Add [Description] for LLM to understand tool purpose
[Description("Provides a random vacation destination.")]
static string GetRandomDestination()
{
    return "Some destination";
}
```

Sources: [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:19-19]()

---

## Performance Considerations

### Async Execution Best Practices

Both languages benefit from proper async patterns:

**Python:**
- Use `async for` for streaming responses (avoid blocking)
- Gather concurrent operations with `asyncio.gather()`
- Don't mix sync/async code (causes thread blocking)
- Use `nest_asyncio` if running in Jupyter with existing event loop

**Example from [05-autogen-chromadb.ipynb:22]():**
```python
import nest_asyncio
nest_asyncio.apply()  # Required for Jupyter notebooks
```

**.NET:**
- Use `await foreach` for streaming
- Avoid `Task.Wait()` or `Task.Result` (causes deadlocks)
- Use `ConfigureAwait(false)` in library code
- Leverage `IAsyncEnumerable<T>` for streaming

Sources: [05-autogen-chromadb.ipynb:22](), [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs:82-86]()

### Memory Management

**Python:**
- Explicitly delete threads: `await thread.delete() if thread else None`
- Clear large context buffers between user inputs
- Use `gc.collect()` for long-running notebook sessions

**Example from [01-semantic-kernel.ipynb:184-186]():**
```python
# Clean up the thread
await thread.delete() if thread else None
```

**.NET:**
- Dispose `AgentSession` objects when no longer needed using `await using var session = ...`
- Limit conversation history size for long sessions by managing the `AgentSession` content.

Sources: [01-semantic-kernel.ipynb:184-186](), [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:131-131]()

---

## Summary

This guide has covered language-specific patterns for implementing AI agents in **Python** and **.NET**, including:

**Python Ecosystem:**
- Semantic Kernel with `@kernel_function` plugins and `ChatHistoryAgentThread`
- AutoGen with event-driven `AssistantAgent` and message passing
- Azure AI Agent Service with `AIProjectClient` for managed deployments
- Azure AI Search integration for RAG patterns
- Mem0 for persistent agent memory

**.NET Ecosystem:**
- Microsoft Agent Framework with `AIAgent` for core agent functionality
- `[Description]` attributes for tool definition
- `AgentSession` for conversation context management
- Streaming responses with `await foreach`

Both languages share:
- GitHub Models and Azure OpenAI authentication
- Azure AI Search for vector storage
- OpenTelemetry for observability
- Consistent environment variable patterns

For detailed framework comparisons, see [AI Agent Frameworks](#3). For production deployment strategies, see [Production Deployment](#7). For specific implementation examples in your chosen language, see [Python Development Guide](#8.1) or [.NET Development Guide](#8.2).

---

# Page: Python Development Guide

# Python Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [04-tool-use/code_samples/04-python-agent-framework.ipynb](04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-python-agent-framework.ipynb](05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/code_samples/07-python-agent-framework.ipynb](07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [08-multi-agent/code_samples/08-python-agent-framework.ipynb](08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [09-metacognition/code_samples/09-python-agent-framework.ipynb](09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [13-agent-memory/13-agent-memory.ipynb](13-agent-memory/13-agent-memory.ipynb)
- [requirements.txt](requirements.txt)
- [translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/en/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/es/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb](translations/es/03-agentic-design-patterns/code_samples/03-python-agent-framework.ipynb)
- [translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb](translations/es/04-tool-use/code_samples/04-python-agent-framework.ipynb)
- [translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb](translations/es/05-agentic-rag/code_samples/05-python-agent-framework.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb](translations/es/07-planning-design/code_samples/07-python-agent-framework.ipynb)
- [translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb](translations/es/08-multi-agent/code_samples/08-python-agent-framework.ipynb)
- [translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb](translations/es/09-metacognition/code_samples/09-python-agent-framework.ipynb)
- [translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/fr/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/hi/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/hi/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/ja/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/ja/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)
- [translations/ko/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb](translations/ko/01-intro-to-ai-agents/code_samples/01-python-agent-framework.ipynb)

</details>





## Purpose and Scope

This guide covers Python implementation patterns for building AI agents using the frameworks and libraries demonstrated throughout this course. It focuses on practical code patterns, async programming models, plugin development, and integration with Azure services using Python 3.12+. The examples use Jupyter notebooks as the primary development environment and emphasize production-ready patterns including streaming responses, memory management, and observability.

For .NET/C# implementation patterns, see [.NET Development Guide](#8.2). For framework comparisons and selection criteria, see [AI Agent Frameworks](#3).

Sources: [README.md:1-173](), [requirements.txt:1-31]()

---

## Development Environment Setup

### Python Version and Dependencies

The course requires **Python 3.12 or higher** and uses a virtual environment for dependency isolation. All dependencies are managed through `requirements.txt`:

| Category | Packages |
|----------|----------|
| **Core Frameworks** | `semantic-kernel`, `autogen-agentchat`, `autogen-core`, `agent-framework` |
| **Azure Integration** | `azure-ai-inference`, `azure-ai-projects`, `azure-search-documents` |
| **AI Services** | `openai`, `mcp[cli]`, `a2a-sdk` |
| **Memory Systems** | `mem0ai`, `chromadb`, `cognee[redis]` |
| **Observability** | `langfuse`, `openlit` |
| **Utilities** | `python-dotenv`, `pandas`, `pillow`, `httpx`, `nest-asyncio` |

Installation pattern:
```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-31](), [README.md:44-62]()

---

### Environment Configuration

All samples use `.env` files for configuration management. The pattern loads environment variables using `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.environ.get("GITHUB_TOKEN")
```

Required environment variables for Python samples:

| Variable | Purpose | Example |
|----------|---------|---------|
| `GITHUB_TOKEN` | GitHub Models API access | Personal access token |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI authentication | Key from Azure portal |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI service URL | `https://...openai.azure.com` |
| `AZURE_SEARCH_SERVICE_ENDPOINT` | Azure AI Search endpoint | `https://...search.windows.net` |
| `PROJECT_ENDPOINT` | Azure AI Foundry project | Full project endpoint URL |
| `LLM_API_KEY` | General LLM access (Cognee) | OpenAI or Azure key |

Sources: [.env.example:1-26](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:109-112]()

---

## Client Initialization Patterns

### AsyncOpenAI Client for GitHub Models

The most common pattern uses `AsyncOpenAI` client pointing to GitHub Models inference endpoint:

```mermaid
graph TB
    LoadEnv["load_dotenv()"]
    CreateClient["AsyncOpenAI(api_key, base_url)"]
    CreateService["OpenAIChatCompletion(ai_model_id, async_client)"]
    CreateAgent["ChatCompletionAgent(service, plugins, name, instructions)"]
    
    LoadEnv --> CreateClient
    CreateClient --> CreateService
    CreateService --> CreateAgent
    
    subgraph "Environment Variables"
        GITHUB_TOKEN["GITHUB_TOKEN"]
    end
    
    subgraph "Client Configuration"
        BaseURL["base_url='https://models.inference.ai.azure.com/'"]
        ModelID["ai_model_id='gpt-4o-mini'"]
    end
    
    GITHUB_TOKEN --> LoadEnv
    BaseURL --> CreateClient
    ModelID --> CreateService
```

**Client Initialization Pattern (Semantic Kernel)**

Implementation example:

[02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:109-119]()

Key components:
- `AsyncOpenAI`: Async client from `openai` package
- `OpenAIChatCompletion`: Semantic Kernel connector wrapping the client
- `api_key`: Loaded from `GITHUB_TOKEN` environment variable
- `base_url`: GitHub Models inference endpoint
- `ai_model_id`: Model identifier (e.g., `gpt-4o-mini`, `gpt-4o`)

Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:103-119](), [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118-128]()

---

### Azure AI Foundry Client (AutoGen)

AutoGen samples use `AzureAIChatCompletionClient` for GitHub Models access:

```mermaid
graph TB
    LoadEnv["load_dotenv()"]
    CreateClient["AzureAIChatCompletionClient"]
    CreateAgent["AssistantAgent"]
    
    LoadEnv --> CreateClient
    CreateClient --> CreateAgent
    
    subgraph "Client Parameters"
        Model["model='gpt-4o-mini'"]
        Endpoint["endpoint='https://models.inference.ai.azure.com'"]
        Credential["credential=AzureKeyCredential(GITHUB_TOKEN)"]
        ModelInfo["model_info={'json_output': True, 'function_calling': True}"]
    end
    
    Model --> CreateClient
    Endpoint --> CreateClient
    Credential --> CreateClient
    ModelInfo --> CreateClient
```

**AutoGen Client Pattern**

Implementation:

[02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:59-72]()

The `model_info` dictionary configures client capabilities:
- `json_output`: Enables structured output mode
- `function_calling`: Enables tool use
- `vision`: Enables image understanding
- `family`: Model family identifier

Sources: [02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:59-72](), [05-agentic-rag/code_samples/05-autogen-chromadb.ipynb:95-105]()

---

### Azure OpenAI Direct Client

For Azure OpenAI services (non-GitHub Models), use `AzureChatCompletion`:

```python
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion

service = AzureChatCompletion(
    deployment_name=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_version=os.environ["AZURE_OPENAI_API_VERSION"]
)
```

Sources: [12-context-engineering/code_samples/12-chat_summarization.ipynb:84-88]()

---

## Semantic Kernel Agent Patterns

### ChatCompletionAgent Architecture

`ChatCompletionAgent` is the primary agent class in Semantic Kernel, combining services, plugins, and instructions:

```mermaid
graph TB
    Agent["ChatCompletionAgent"]
    Service["service: OpenAIChatCompletion"]
    Plugins["plugins: List[Plugin]"]
    Name["name: str"]
    Instructions["instructions: str"]
    Thread["ChatHistoryAgentThread"]
    
    Agent --> Service
    Agent --> Plugins
    Agent --> Name
    Agent --> Instructions
    
    subgraph "Plugin System"
        SearchPlugin["SearchPlugin"]
        DestinationsPlugin["DestinationsPlugin"]
        WeatherInfoPlugin["WeatherInfoPlugin"]
    end
    
    Plugins --> SearchPlugin
    Plugins --> DestinationsPlugin
    Plugins --> WeatherInfoPlugin
    
    subgraph "Conversation Management"
        InvokeStream["invoke_stream(messages, thread)"]
        GetResponse["get_response(messages, thread)"]
    end
    
    Agent --> InvokeStream
    Agent --> GetResponse
    InvokeStream --> Thread
    GetResponse --> Thread
```

**ChatCompletionAgent Component Architecture**

Basic agent creation pattern:

[04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:131-137]()

Key parameters:
- `service`: Chat completion service (OpenAI, Azure OpenAI, etc.)
- `plugins`: List of plugin instances providing tools/functions
- `name`: Agent identifier for multi-agent scenarios
- `instructions`: System message defining agent behavior

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:131-137](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:225-230]()

---

### Agent Invocation Patterns

Semantic Kernel provides two invocation modes:

#### Streaming Invocation

For real-time response streaming with function call visibility:

```mermaid
graph LR
    InvokeStream["agent.invoke_stream(messages, thread)"]
    AsyncIterator["async for response"]
    ResponseItems["response.items"]
    
    InvokeStream --> AsyncIterator
    AsyncIterator --> ResponseItems
    
    subgraph "Content Types"
        FunctionCall["FunctionCallContent"]
        FunctionResult["FunctionResultContent"]
        StreamingText["StreamingTextContent"]
    end
    
    ResponseItems --> FunctionCall
    ResponseItems --> FunctionResult
    ResponseItems --> StreamingText
```

**invoke_stream() Response Flow**

Implementation pattern:

[04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:211-260]()

Response processing:
1. Iterate over `response.items` list
2. Handle `FunctionCallContent` for tool invocations
3. Handle `FunctionResultContent` for tool results
4. Handle `StreamingTextContent` for agent output
5. Update `thread` with returned thread state

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:211-260](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:272-305]()

#### Non-Streaming Invocation

For complete responses without streaming:

```python
response = await agent.get_response(messages=user_input, thread=thread)
thread = response.thread
content = response.message.content
```

[07-planning-design/code_samples/07-semantic-kernel.ipynb:120-121]()

Sources: [07-planning-design/code_samples/07-semantic-kernel.ipynb:120-121]()

---

### ChatHistoryAgentThread Management

`ChatHistoryAgentThread` maintains conversation state across turns:

```mermaid
graph TB
    InitThread["thread: ChatHistoryAgentThread | None = None"]
    InvokeAgent["agent.invoke_stream(messages, thread)"]
    UpdateThread["thread = response.thread"]
    NextTurn["Next user input"]
    
    InitThread --> InvokeAgent
    InvokeAgent --> UpdateThread
    UpdateThread --> NextTurn
    NextTurn --> InvokeAgent
    
    subgraph "Thread Lifecycle"
        Create["First call: thread=None → creates new thread"]
        Reuse["Subsequent calls: thread=previous → continues conversation"]
        Delete["await thread.delete() → cleanup"]
    end
    
    InvokeAgent --> Create
    UpdateThread --> Reuse
    NextTurn --> Delete
```

**Thread State Management Pattern**

Pattern implementation:

[02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:171-192]()

Key behaviors:
- Pass `thread=None` to create new conversation
- Capture `response.thread` after each invocation
- Reuse thread for multi-turn conversations
- Call `await thread.delete()` for cleanup (optional)

Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:171-192](), [09-metacognition/code_samples/09-semantic-kernel.ipynb:151-221]()

---

## Plugin Development Patterns

### @kernel_function Decorator

Plugins expose functions to agents using the `@kernel_function` decorator:

```mermaid
graph TB
    PluginClass["class DestinationsPlugin"]
    KernelFunction["@kernel_function(description='...')"]
    FunctionDef["def get_destinations(self)"]
    ReturnType["Annotated[str, 'Returns...']"]
    
    PluginClass --> KernelFunction
    KernelFunction --> FunctionDef
    FunctionDef --> ReturnType
    
    subgraph "Function Metadata"
        Name["name: extracted from function name"]
        Desc["description: from decorator parameter"]
        Schema["schema: auto-generated from type hints"]
    end
    
    KernelFunction --> Name
    KernelFunction --> Desc
    ReturnType --> Schema
    
    subgraph "Parameter Annotations"
        ParamType["destination: Annotated[str, 'description']"]
        ParamSchema["→ JSON schema for LLM"]
    end
    
    FunctionDef --> ParamType
    ParamType --> ParamSchema
```

**@kernel_function Metadata Extraction**

Example plugin implementation:

[04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:57-82]()

Annotation patterns:
- **Return type**: `Annotated[str, "description"]` provides schema and documentation
- **Parameters**: `destination: Annotated[str, "The destination to check"]` describes inputs
- **Description**: Decorator `description` parameter explains function purpose

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:57-82](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:99-124]()

---

### Multi-Function Plugins

A single plugin class can expose multiple related functions:

```python
class SearchPlugin:
    def __init__(self, search_client: SearchClient):
        self.search_client = search_client
    
    @kernel_function(
        name="build_augmented_prompt",
        description="Build an augmented prompt using retrieval context."
    )
    def build_augmented_prompt(self, query: str, retrieval_context: str) -> str:
        return f"Retrieved Context:\n{retrieval_context}\n\nUser Query: {query}"
    
    @kernel_function(
        name="retrieve_documents",
        description="Retrieve documents from Azure Search."
    )
    def get_retrieval_context(self, query: str) -> str:
        results = self.search_client.search(query)
        return "\n\n".join([f"Document: {r['content']}" for r in results])
```

[05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:99-124]()

Pattern benefits:
- Groups related functionality (e.g., search operations)
- Shares state via `__init__` (e.g., `search_client`)
- Each function independently callable by agent

Sources: [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:99-124]()

---

### Stateful Plugins

Plugins can maintain state across function calls:

```python
class DestinationsPlugin:
    def __init__(self):
        self.destinations = ["Barcelona", "Paris", "Berlin", ...]
        self.last_destination = None
    
    @kernel_function(description="Provides a random vacation destination.")
    def get_random_destination(self) -> Annotated[str, "Returns destination"]:
        available = self.destinations.copy()
        if self.last_destination and len(available) > 1:
            available.remove(self.last_destination)
        
        destination = random.choice(available)
        self.last_destination = destination  # State update
        return destination
```

[02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:67-100]()

State patterns:
- **Instance variables**: `self.last_destination` persists across calls
- **Initialization**: `__init__()` sets up initial state
- **Mutation**: Functions can update state for future calls

Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:67-100]()

---

## AutoGen Agent Patterns

### AssistantAgent Creation

AutoGen uses `AssistantAgent` for LLM-backed agents:

```mermaid
graph TB
    Agent["AssistantAgent"]
    Name["name: str"]
    ModelClient["model_client: AzureAIChatCompletionClient"]
    Tools["tools: List[Tool]"]
    SystemMessage["system_message: str"]
    
    Agent --> Name
    Agent --> ModelClient
    Agent --> Tools
    Agent --> SystemMessage
    
    subgraph "Message Handling"
        OnMessages["on_messages(messages, cancellation_token)"]
        Response["ChatMessage response"]
    end
    
    Agent --> OnMessages
    OnMessages --> Response
```

**AssistantAgent Component Structure**

Implementation:

[02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:99-104]()

Execution pattern:

[02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:140-143]()

Key differences from Semantic Kernel:
- Uses `on_messages()` instead of `invoke_stream()`
- Requires `CancellationToken()` for async cancellation
- Messages wrapped in `TextMessage(content, source)`
- Returns complete `ChatMessage` rather than streaming

Sources: [02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:99-104](), [02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:140-143]()

---

### Tool Definition in AutoGen

AutoGen tools are defined as async functions with type annotations:

```python
from typing import Annotated

async def get_weather(
    city: Annotated[str, "The city to get weather for"]
) -> Annotated[str, "Weather information"]:
    """Get current weather for a city."""
    return f"Weather in {city}: Sunny, 72°F"
```

Tools passed to agent:
```python
agent = AssistantAgent(
    name="weather_agent",
    model_client=client,
    tools=[get_weather],  # List of callable functions
    system_message="You help with weather queries"
)
```

Sources: [02-explore-agentic-frameworks/code_samples/02-autogen.ipynb:99-104]()

---

## Async Programming Patterns

### Async/Await Fundamentals

All agent interactions use async/await due to I/O-bound LLM calls:

```mermaid
graph TB
    Main["async def main()"]
    AwaitCall["await agent.invoke_stream(...)"]
    AsyncFor["async for response in ..."]
    AwaitOther["await other_async_operation()"]
    
    Main --> AwaitCall
    Main --> AsyncFor
    Main --> AwaitOther
    
    subgraph "Execution Context"
        JupyterAwait["Jupyter: await main()"]
        ScriptRun["Script: asyncio.run(main())"]
    end
    
    Main --> JupyterAwait
    Main --> ScriptRun
```

**Async Execution Patterns**

Jupyter notebook pattern:
```python
async def main():
    # Agent operations
    response = await agent.get_response(...)
    
await main()  # Top-level await in notebooks
```

[02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:171-242]()

Python script pattern:
```python
import asyncio

async def main():
    # Agent operations
    pass

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:171-242]()

---

### Streaming Response Iteration

Async iteration over streaming responses:

```python
async for response in agent.invoke_stream(messages=user_input, thread=thread):
    thread = response.thread
    agent_name = response.name
    content_items = list(response.items)
    
    for item in content_items:
        if isinstance(item, StreamingTextContent) and item.text:
            print(item.text, end="", flush=True)
```

[04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:211-260]()

Pattern components:
- **Outer loop**: `async for response` receives response chunks
- **Inner loop**: Iterate over `response.items` for content
- **Type checking**: `isinstance(item, StreamingTextContent)` identifies content type
- **Real-time output**: `print(..., end="", flush=True)` for streaming display

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:211-260]()

---

## Structured Output with Pydantic

### Response Format Configuration

Use Pydantic models for structured LLM outputs:

```mermaid
graph TB
    PydanticModel["class TravelPlan(BaseModel)"]
    Fields["main_task: str, subtasks: List[SubTask]"]
    Settings["OpenAIChatPromptExecutionSettings"]
    ResponseFormat["response_format=TravelPlan"]
    
    PydanticModel --> Fields
    Settings --> ResponseFormat
    ResponseFormat --> PydanticModel
    
    subgraph "Agent Configuration"
        Agent["ChatCompletionAgent"]
        Arguments["arguments=KernelArguments(settings)"]
    end
    
    Agent --> Arguments
    Arguments --> Settings
    
    subgraph "Response Parsing"
        GetResponse["await agent.get_response(...)"]
        ParseJSON["json.loads(response.message.content)"]
        ValidateModel["TravelPlan.model_validate(...)"]
    end
    
    Agent --> GetResponse
    GetResponse --> ParseJSON
    ParseJSON --> ValidateModel
```

**Pydantic Structured Output Flow**

Model definition:

[07-planning-design/code_samples/07-semantic-kernel.ipynb:49-60]()

Execution settings:

[07-planning-design/code_samples/07-semantic-kernel.ipynb:81-88]()

Response validation:

[07-planning-design/code_samples/07-semantic-kernel.ipynb:123-127]()

Key components:
- `BaseModel`: Pydantic base class for data validation
- `Field(description="...")`: Documents field purpose for LLM
- `response_format`: Forces structured JSON output
- `model_validate()`: Validates and parses response

Sources: [07-planning-design/code_samples/07-semantic-kernel.ipynb:49-88](), [07-planning-design/code_samples/07-semantic-kernel.ipynb:123-143]()

---

### AutoGen Structured Output

AutoGen uses `extra_create_args` for JSON mode:

```python
response = await client.create(
    messages=messages, 
    extra_create_args={"response_format": 'json_object'}
)

response_content = response.content if isinstance(response.content, str) else None
parsed = json.loads(response_content)
```

[07-planning-design/code_samples/07-autogen.ipynb:116-124]()

Sources: [07-planning-design/code_samples/07-autogen.ipynb:116-124]()

---

## Azure Service Integration

### Azure AI Search Integration

Pattern for RAG with Azure AI Search:

```mermaid
graph TB
    SearchClient["SearchClient(endpoint, index_name, credential)"]
    IndexClient["SearchIndexClient(endpoint, credential)"]
    CreateIndex["create_index(SearchIndex)"]
    UploadDocs["upload_documents(documents)"]
    
    SearchClient --> Search["search(query)"]
    IndexClient --> CreateIndex
    CreateIndex --> UploadDocs
    
    subgraph "Plugin Integration"
        SearchPlugin["SearchPlugin(search_client)"]
        RetrieveDocs["retrieve_documents(query)"]
    end
    
    SearchClient --> SearchPlugin
    SearchPlugin --> RetrieveDocs
    RetrieveDocs --> Search
    
    subgraph "Index Schema"
        Fields["SimpleField(name='id'), SearchableField(name='content')"]
        Index["SearchIndex(name, fields)"]
    end
    
    Fields --> Index
    Index --> CreateIndex
```

**Azure AI Search Integration Pattern**

Implementation:

[05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:172-216]()

Key components:
- `SearchClient`: Query existing index
- `SearchIndexClient`: Manage index lifecycle
- `SearchIndex`: Define index schema
- `SearchableField`: Text fields with full-text search
- `SimpleField`: Non-searchable fields (e.g., ID)

Plugin integration:

[05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:99-124]()

Sources: [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:172-216](), [05-agentic-rag/code_samples/05-semantic-kernel-azuresearch.ipynb:99-124]()

---

### Azure AI Projects Client

For Azure AI Foundry projects:

```python
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

project_client = AIProjectClient(
    endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential()
)

# Create agent with code interpreter
agent = project_client.agents.create_agent(
    model="gpt-4o",
    name="my-agent",
    instructions="You are helpful agent",
    tools=code_interpreter.definitions
)
```

[02-explore-agentic-frameworks/code_samples/02-azureaiagent.ipynb:26-85]()

Sources: [02-explore-agentic-frameworks/code_samples/02-azureaiagent.ipynb:26-85]()

---

## Memory and Context Management

### Chat History Reduction

Semantic Kernel provides `ChatHistorySummarizationReducer` to manage token limits:

```mermaid
graph TB
    Reducer["ChatHistorySummarizationReducer"]
    TargetCount["target_count: int"]
    ThresholdCount["threshold_count: int"]
    
    Reducer --> TargetCount
    Reducer --> ThresholdCount
    
    subgraph "Thread Configuration"
        Thread["ChatHistoryAgentThread"]
        ReducerConfig["reducer=ChatHistorySummarizationReducer(...)"]
    end
    
    Thread --> ReducerConfig
    ReducerConfig --> Reducer
    
    subgraph "Reduction Logic"
        CheckSize["if len(history) > threshold_count"]
        Summarize["Summarize old messages"]
        Reduce["Keep only target_count messages"]
    end
    
    Thread --> CheckSize
    CheckSize --> Summarize
    Summarize --> Reduce
```

**Chat History Reduction Mechanism**

Configuration:

[12-context-engineering/code_samples/12-chat_summarization.ipynb:142-147]()

Behavior:
- `target_count=10`: Reduce history to 10 messages
- `threshold_count=15`: Trigger reduction when exceeding 15 messages
- Automatically summarizes and compresses older messages
- Preserves recent context for agent

Sources: [12-context-engineering/code_samples/12-chat_summarization.ipynb:142-147]()

---

### Agent Scratchpad Pattern

Persistent memory using file-based scratchpad:

```python
class ScratchpadPlugin:
    def __init__(self, scratchpad_file: Path):
        self.scratchpad_file = scratchpad_file
    
    @kernel_function(description="Save user preference to scratchpad")
    def save_preference(
        self, preference: Annotated[str, "Preference to save"]
    ) -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.scratchpad_file, "a") as f:
            f.write(f"- [{timestamp}] {preference}\n\n")
        return "Preference saved"
    
    @kernel_function(description="Load scratchpad contents")
    def load_scratchpad(self) -> str:
        if self.scratchpad_file.exists():
            return self.scratchpad_file.read_text()
        return "No preferences saved yet"
```

[12-context-engineering/code_samples/12-chat_summarization.ipynb:62-127]()

Pattern benefits:
- Persists across agent sessions
- Simple file-based storage
- Timestamped entries
- Readable markdown format

Sources: [12-context-engineering/code_samples/12-chat_summarization.ipynb:62-127]()

---

### Mem0 Integration

Mem0 provides persistent agent memory:

```python
from mem0 import Memory

# Initialize memory
memory = Memory.from_config({
    "vector_store": {
        "provider": "azure_ai_search",
        "config": {
            "endpoint": os.getenv("AZURE_SEARCH_SERVICE_ENDPOINT"),
            "key": os.getenv("AZURE_SEARCH_API_KEY")
        }
    }
})

# Add memories
memory.add(
    messages=[{"role": "user", "content": "I love beach vacations"}],
    user_id="user123"
)

# Retrieve relevant memories
memories = memory.search("vacation preferences", user_id="user123")
```

[13-agent-memory/13-agent-memory.ipynb:118-156]()

Memory operations:
- `add()`: Store conversation turns
- `search()`: Retrieve relevant memories
- `get_all()`: List all memories for user
- `delete()`: Remove specific memories

Sources: [13-agent-memory/13-agent-memory.ipynb:118-156](), [13-agent-memory/README.md:121-128]()

---

## Display and Output Patterns

### IPython HTML Display

Rich output formatting in Jupyter:

```python
from IPython.display import display, HTML

html_output = "<div style='margin-bottom:10px'>"
html_output += "<div style='font-weight:bold'>User:</div>"
html_output += f"<div style='margin-left:20px'>{user_input}</div></div>"

# Add agent response
html_output += "<div style='margin-bottom:20px'>"
html_output += f"<div style='font-weight:bold'>{agent_name}:</div>"
html_output += f"<div style='margin-left:20px'>{response_text}</div></div>"

display(HTML(html_output))
```

[02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:175-240]()

Advanced features:
- Collapsible function call details using `<details>` tags
- Syntax highlighting for JSON
- Color-coded sections
- Pre-formatted code blocks

Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:175-240](), [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:196-290]()

---

### Function Call Visualization

Pattern for displaying function invocations:

```python
function_calls = []
current_function_name = None
argument_buffer = ""

for item in content_items:
    if isinstance(item, FunctionCallContent):
        if item.function_name:
            current_function_name = item.function_name
        if isinstance(item.arguments, str):
            argument_buffer += item.arguments
    
    elif isinstance(item, FunctionResultContent):
        # Format accumulated function call
        formatted_args = argument_buffer.strip()
        function_calls.append(
            f"Calling function: {current_function_name}({formatted_args})"
        )
        function_calls.append(f"\nFunction Result:\n\n{item.result}")
        
        # Reset buffers
        current_function_name = None
        argument_buffer = ""

# Display in collapsible section
html_output += "<details><summary>Function Calls (click to expand)</summary>"
html_output += f"<pre>{chr(10).join(function_calls)}</pre></details>"
```

[04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:220-260]()

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:220-260]()

---

## Multi-Agent Patterns

### AgentGroupChat (Semantic Kernel)

Orchestrate multiple agents with selection and termination strategies:

```mermaid
graph TB
    GroupChat["AgentGroupChat"]
    Agents["agents: List[ChatCompletionAgent]"]
    Selection["selection_strategy: KernelFunctionSelectionStrategy"]
    Termination["termination_strategy: KernelFunctionTerminationStrategy"]
    
    GroupChat --> Agents
    GroupChat --> Selection
    GroupChat --> Termination
    
    subgraph "Agents"
        Writer["agent_writer (FrontDesk)"]
        Reviewer["agent_reviewer (Concierge)"]
    end
    
    Agents --> Writer
    Agents --> Reviewer
    
    subgraph "Selection Logic"
        SelectFunc["selection_function: KernelFunctionFromPrompt"]
        Parser["result_parser: λ result"]
    end
    
    Selection --> SelectFunc
    Selection --> Parser
    
    subgraph "Termination Logic"
        TermFunc["termination_function: KernelFunctionFromPrompt"]
        TermParser["result_parser: λ result → bool"]
        MaxIter["maximum_iterations: 10"]
    end
    
    Termination --> TermFunc
    Termination --> TermParser
    Termination --> MaxIter
```

**AgentGroupChat Orchestration Architecture**

Implementation:

[08-multi-agent/code_samples/08-semantic-kernel.ipynb:54-138]()

Key components:
- `KernelFunctionFromPrompt`: Defines selection/termination logic using prompts
- `result_parser`: Extracts agent name or boolean from LLM response
- `history_variable_name`: Injects conversation history into prompts
- `maximum_iterations`: Safety limit for chat rounds

Execution:

```python
chat = AgentGroupChat(agents=[...], ...)
await chat.add_chat_message(ChatMessageContent(role=AuthorRole.USER, content="..."))
async for content in chat.invoke():
    print(f"{content.name}: {content.content}")
```

[08-multi-agent/code_samples/08-semantic-kernel.ipynb:142-146]()

Sources: [08-multi-agent/code_samples/08-semantic-kernel.ipynb:54-150]()

---

## Observability and Instrumentation

### OpenTelemetry Integration

Semantic Kernel auto-instruments with OpenTelemetry:

```python
from openlit import init

init(
    otlp_endpoint="http://127.0.0.1:4318",
    collect_gpu_stats=True
)

# All agent operations automatically traced
agent = ChatCompletionAgent(...)
response = await agent.invoke_stream(...)  # Automatically traced
```

[10-ai-agents-production/code_samples/10-semantic-kernel.ipynb:7-15]()

Traces capture:
- LLM requests and responses
- Function call invocations
- Token usage and costs
- Latency metrics

Sources: [10-ai-agents-production/code_samples/10-semantic-kernel.ipynb:7-15]()

---

### Langfuse Integration (AutoGen)

AutoGen integrates with Langfuse for observability:

```python
from langfuse.decorators import observe, langfuse_context

@observe()
async def run_agent():
    response = await agent.on_messages([...])
    
    # Manual span creation
    langfuse_context.update_current_trace(
        user_id="user123",
        tags=["production"]
    )
    
    return response
```

[10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:112-140]()

Langfuse features:
- Automatic trace collection with `@observe()`
- Manual trace enrichment
- Cost tracking
- User feedback integration
- LLM-as-judge evaluation

Sources: [10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:112-140]()

---

## Error Handling Patterns

### Validation Error Handling

Pydantic validation with error recovery:

```python
from pydantic import ValidationError

try:
    travel_plan = TravelPlan.model_validate(json.loads(response.message.content))
    formatted_json = travel_plan.model_dump_json(indent=4)
    print(formatted_json)
    
except ValidationError as e:
    print(f"Validation Error: {str(e)}")
    print(f"Raw Response: {response.content}")
```

[07-planning-design/code_samples/07-semantic-kernel.ipynb:123-143]()

Sources: [07-planning-design/code_samples/07-semantic-kernel.ipynb:123-143]()

---

### Service Response Error Handling

Handle LLM service errors gracefully:

```python
from semantic_kernel.exceptions import ServiceResponseException

try:
    response = await agent.invoke_stream(messages=user_input, thread=thread)
except ServiceResponseException as e:
    print(f"Service error: {e}")
    # Fallback logic or retry
except Exception as e:
    print(f"Unexpected error: {e}")
```

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:156-182]()

---

## Common Implementation Patterns

### Multi-Turn Conversation Loop

Standard pattern for interactive agents:

```python
async def main():
    thread: ChatHistoryAgentThread | None = None
    
    user_inputs = [
        "Book me a flight to Barcelona",
        "I prefer a later flight",
        "That is too late, choose the earliest flight"
    ]
    
    for user_input in user_inputs:
        print(f"User: {user_input}")
        
        async for response in agent.invoke_stream(
            messages=user_input,
            thread=thread
        ):
            thread = response.thread
            # Process response items
            for item in response.items:
                if isinstance(item, StreamingTextContent) and item.text:
                    print(item.text, end="", flush=True)
        
        print()  # New line after response
```

[09-metacognition/code_samples/09-semantic-kernel.ipynb:151-221]()

Pattern components:
- Initialize `thread = None`
- Iterate over user inputs
- Update `thread` from response
- Maintain conversation context

Sources: [09-metacognition/code_samples/09-metacognition.ipynb:151-221]()

---

### Token Usage Tracking

Track and display token consumption:

```python
from semantic_kernel.connectors.ai.completion_usage import CompletionUsage

total_usage = CompletionUsage()

async for response in agent.invoke_stream(...):
    if response.usage:
        total_usage += response.usage

print(f"Total tokens: {total_usage.total_tokens}")
print(f"Prompt tokens: {total_usage.prompt_tokens}")
print(f"Completion tokens: {total_usage.completion_tokens}")
```

[12-context-engineering/code_samples/12-chat_summarization.ipynb:241-265]()

Sources: [12-context-engineering/code_samples/12-chat_summarization.ipynb:241-265]()

---

### ChromaDB Integration

Vector database for RAG:

```python
import chromadb

# Persistent storage
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.create_collection(
    name="travel_documents",
    get_or_create=True
)

# Add documents
documents = ["Contoso Travel offers...", "Our services include..."]
collection.add(
    documents=documents,
    ids=["1", "2"]
)

# Query
results = collection.query(
    query_texts=["travel insurance"],
    n_results=3
)
```

[05-agentic-rag/code_samples/05-autogen-chromadb.ipynb:123-145]()

Sources: [05-agentic-rag/code_samples/05-autogen-chromadb.ipynb:123-145]()

---

## Advanced Patterns

### Cognee Knowledge Graphs

Build semantic memory with knowledge graphs:

```python
import cognee

# Configure storage
cognee.config.data_root_directory("./data_storage")
cognee.config.system_root_directory("./cognee_system")

# Add data to knowledge base
await cognee.add(
    data="Ben is a developer who loves Python and AI agents",
    dataset_name="developer_profile"
)

# Process and build graph
await cognee.cognify()

# Search with graph awareness
search_results = await cognee.search(
    query="What programming languages does Ben like?",
    search_type="GRAPH_AGENT"
)
```

[13-agent-memory/13-agent-memory-cognee.ipynb:269-343]()

Search types:
- `SUMMARY`: Overview of dataset
- `INSIGHTS`: Key facts and relationships
- `CHUNKS`: Raw text chunks
- `GRAPH_AGENT`: Graph-aware Q&A

Sources: [13-agent-memory/13-agent-memory-cognee.ipynb:269-343](), [13-agent-memory/README.md:128-134]()

---

### Session Management with Redis

Cognee session memory for conversation tracking:

```python
import cognee

# Start session
session_id = await cognee.session.start_session()

# Add messages to session
await cognee.add(
    data="User: I want to book a flight to Paris",
    dataset_name=f"session_{session_id}"
)
await cognee.add(
    data="Agent: I can help you with that. When would you like to travel?",
    dataset_name=f"session_{session_id}"
)

# Optionally persist to long-term memory
await cognee.cognify(datasets=[f"session_{session_id}"])

# End session
await cognee.session.end_session(session_id)
```

[13-agent-memory/13-agent-memory-cognee.ipynb:461-530]()

Session benefits:
- Automatic context caching in Redis
- Optional persistence to knowledge graph
- Session isolation for multi-user scenarios
- Efficient retrieval within session

Sources: [13-agent-memory/13-agent-memory-cognee.ipynb:461-530]()

---

## Testing and Evaluation Patterns

### LLM-as-Judge Evaluation

Use LLM to evaluate agent responses:

```python
from langfuse import Langfuse

langfuse = Langfuse()

# Score response
langfuse.score(
    trace_id=trace.id,
    name="response_quality",
    value=0.95,  # 0-1 scale
    comment="Response was accurate and helpful"
)

# LLM-as-judge
eval_response = await client.create(
    messages=[
        SystemMessage(content="Evaluate if this response answers the question"),
        UserMessage(content=f"Question: {question}\nAnswer: {answer}")
    ]
)
```

[10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:258-312]()

Evaluation dimensions:
- Accuracy
- Helpfulness
- Safety
- Groundedness (for RAG)
- Relevance

Sources: [10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:258-312]()

---

### User Feedback Collection

Capture human feedback:

```python
from langfuse import Langfuse

langfuse = Langfuse()

# User provides thumbs up/down
langfuse.score(
    trace_id=trace.id,
    name="user_feedback",
    value=1,  # 1 for positive, 0 for negative
    data_type="BOOLEAN"
)
```

[10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:314-348]()

Sources: [10-ai-agents-production/code_samples/10_autogen_evaluation.ipynb:314-348]()

---

## Best Practices Summary

### Code Organization

| Pattern | Implementation |
|---------|---------------|
| **Environment Loading** | Always call `load_dotenv()` before accessing `os.environ` |
| **Client Initialization** | Create clients at module level, reuse across agent instances |
| **Plugin Classes** | Group related functions in plugin classes with shared state |
| **Type Annotations** | Use `Annotated[type, "description"]` for all plugin parameters |
| **Async Functions** | Mark all agent interaction functions as `async def` |
| **Thread Management** | Initialize `thread = None`, update from `response.thread` |

### Performance Optimization

| Pattern | Benefit |
|---------|---------|
| **Streaming Responses** | Use `invoke_stream()` for real-time feedback |
| **Chat History Reduction** | Configure `ChatHistorySummarizationReducer` for long conversations |
| **Token Tracking** | Monitor `response.usage` to optimize costs |
| **Caching** | Enable Redis for session memory in Cognee |
| **Async Iteration** | Use `async for` instead of blocking calls |

### Error Handling

| Pattern | Implementation |
|---------|---------------|
| **Validation Errors** | Wrap Pydantic validation in `try/except ValidationError` |
| **Service Errors** | Catch `ServiceResponseException` for LLM failures |
| **Null Checks** | Check `response.content` before parsing JSON |
| **Fallback Logic** | Provide default behavior when tool calls fail |

Sources: [04-tool-use/code_samples/04-semantic-kernel-tool.ipynb:1-317](), [07-planning-design/code_samples/07-semantic-kernel.ipynb:1-214](), [12-context-engineering/code_samples/12-chat_summarization.ipynb:1-512]()

---

# Page: .NET Development Guide

# .NET Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.cs](05-agentic-rag/code_samples/05-dotnet-agent-framework.cs)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb](05-agentic-rag/code_samples/05-dotnet-agent-framework.ipynb)
- [05-agentic-rag/code_samples/05-dotnet-agent-framework.md](05-agentic-rag/code_samples/05-dotnet-agent-framework.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.md)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md](08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.md)
- [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb)
- [08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb](08-multi-agent/code_samples/workflows-agent-framework/python/04.python-agent-framework-workflow-aifoundry-condition.ipynb)
- [14-microsoft-agent-framework/code-samples/14-concurrent.ipynb](14-microsoft-agent-framework/code-samples/14-concurrent.ipynb)
- [14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb](14-microsoft-agent-framework/code-samples/14-conditional-workflow.ipynb)
- [14-microsoft-agent-framework/code-samples/14-handoff.ipynb](14-microsoft-agent-framework/code-samples/14-handoff.ipynb)
- [14-microsoft-agent-framework/code-samples/14-human-loop.ipynb](14-microsoft-agent-framework/code-samples/14-human-loop.ipynb)
- [14-microsoft-agent-framework/code-samples/14-middleware.ipynb](14-microsoft-agent-framework/code-samples/14-middleware.ipynb)
- [14-microsoft-agent-framework/code-samples/14-sequential.ipynb](14-microsoft-agent-framework/code-samples/14-sequential.ipynb)
- [14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py](14-microsoft-agent-framework/code-samples/hotel_booking_workflow_sample.py)
- [global.json](global.json)

</details>



## Purpose and Scope

This guide provides comprehensive documentation for building production-ready AI agents using the Microsoft Agent Framework in .NET. It covers enterprise design patterns, SOLID principles, workflow orchestration, and Azure AI Foundry integration specific to .NET implementations.

**Related Pages:**
- For Python implementations, see [Python Development Guide](#8.1)
- For general framework comparisons, see [AI Agent Frameworks](#3)
- For Microsoft Agent Framework conceptual overview, see [Microsoft Agent Framework](#3.4)
- For workflow patterns across all languages, see [Workflow Orchestration](#7.2)

## Microsoft Agent Framework Architecture

The Microsoft Agent Framework (MAF) for .NET provides enterprise-grade AI agent development with strong typing, dependency injection, and production-ready patterns. The framework centers on the `AIAgent` interface and extends .NET's `Microsoft.Extensions.AI` abstractions.

### Core Framework Components

```mermaid
graph TB
    subgraph "Client Layer"
        OpenAIClient["OpenAIClient<br/>(OpenAI SDK)"]
        PersistentAgentsClient["PersistentAgentsClient<br/>(Azure.AI.Agents.Persistent)"]
    end
    
    subgraph "Agent Abstraction"
        IChatClient["IChatClient<br/>(Microsoft.Extensions.AI)"]
        AIAgent["AIAgent<br/>(Microsoft.Agents.AI)"]
        ChatAgent["ChatAgent<br/>(agent_framework)"]
    end
    
    subgraph "Execution Layer"
        AgentThread["AgentThread"]
        RunStreamingAsync["RunStreamingAsync()"]
        RunAsync["RunAsync()"]
    end
    
    subgraph "Tool System"
        AIFunctionFactory["AIFunctionFactory"]
        Description["[Description] attribute"]
        FunctionTools["Custom function tools"]
    end
    
    subgraph "Workflow Engine"
        WorkflowBuilder["WorkflowBuilder"]
        ReflectingExecutor["ReflectingExecutor<T>"]
        IMessageHandler["IMessageHandler<TIn, TOut>"]
    end
    
    OpenAIClient --> IChatClient
    PersistentAgentsClient --> AIAgent
    IChatClient --> AIAgent
    AIAgent --> AgentThread
    AIAgent --> RunStreamingAsync
    AIAgent --> RunAsync
    AIFunctionFactory --> AIAgent
    Description --> AIFunctionFactory
    FunctionTools --> AIFunctionFactory
    WorkflowBuilder --> ReflectingExecutor
    ReflectingExecutor --> IMessageHandler
    AIAgent --> WorkflowBuilder
```

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md:32-47](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:1-100]()

### Package Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Microsoft.Extensions.AI` | 9.9.1+ | Core AI abstraction layer |
| `Microsoft.Agents.AI` | 1.0.0-preview | Agent orchestration framework |
| `Microsoft.Agents.AI.OpenAI` | 1.0.0-preview | OpenAI/GitHub Models integration |
| `Microsoft.Agents.AI.AzureAI` | 1.0.0-preview | Azure AI Foundry integration |
| `Microsoft.Agents.AI.Workflows` | 1.0.0-preview | Workflow orchestration engine |
| `Azure.AI.Agents.Persistent` | 1.2.0-beta.5 | Persistent agent state management |
| `Azure.Identity` | 1.15.0 | Azure authentication |
| `System.ClientModel` | 1.6.1.0 | Client model abstractions |
| `DotNetEnv` | 3.1.1 | Environment variable management |
| `OpenTelemetry.Api` | 1.0.0 | Observability and tracing |

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:1-9](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:1-10]()

## Enterprise Design Patterns

### SOLID Principles Application

The Microsoft Agent Framework embodies SOLID principles throughout its architecture:

| Principle | Implementation | Example |
|-----------|----------------|---------|
| **Single Responsibility** | Each executor handles one workflow stage | `DraftExecutor` only creates drafts |
| **Open/Closed** | Extensible through interfaces without modification | `IMessageHandler<TIn, TOut>` for custom executors |
| **Liskov Substitution** | All agent implementations satisfy `AIAgent` contract | `OpenAIChatClient.CreateAIAgent()` and `PersistentAgentsClient.GetAIAgentAsync()` |
| **Interface Segregation** | Focused interfaces for specific capabilities | `IMessageHandler` separate from `ReflectingExecutor` |
| **Dependency Inversion** | Depend on `IChatClient` abstraction, not concrete clients | Agents accept any `IChatClient` implementation |

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md:72-87]()

### Factory Pattern for Agent Creation

The framework provides factory methods on client instances for standardized agent creation:

```mermaid
graph LR
    subgraph "Factory Methods"
        CreateAIAgent["client.CreateAIAgent()"]
        GetAIAgentAsync["client.GetAIAgentAsync()"]
    end
    
    subgraph "Configuration"
        Name["name: string"]
        Instructions["instructions: string"]
        Tools["tools: AIFunction[]"]
        ResponseFormat["ResponseFormat"]
    end
    
    subgraph "Clients"
        OpenAI["OpenAIClient.GetChatClient()"]
        AzureAI["PersistentAgentsClient"]
    end
    
    subgraph "Output"
        AIAgent1["AIAgent instance"]
    end
    
    OpenAI --> CreateAIAgent
    AzureAI --> GetAIAgentAsync
    Name --> CreateAIAgent
    Instructions --> CreateAIAgent
    Tools --> CreateAIAgent
    Name --> GetAIAgentAsync
    ResponseFormat --> GetAIAgentAsync
    CreateAIAgent --> AIAgent1
    GetAIAgentAsync --> AIAgent1
```

**GitHub Models Pattern:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:43-98]()

Key elements:
- `OpenAIClient` initialized with GitHub Models endpoint
- `GetChatClient(model_id)` returns `IChatClient`
- `CreateAIAgent()` extension method creates agent
- Tools provided via `AIFunctionFactory.Create()`

**Azure AI Foundry Pattern:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:84-125]()

Key elements:
- `PersistentAgentsClient` for durable agents
- `Administration.CreateAgentAsync()` for server-side creation
- `GetAIAgentAsync()` retrieves configured agent
- `ResponseFormat.ForJsonSchema()` for structured outputs

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:43-98](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:84-125]()

### Builder Pattern for Workflows

The `WorkflowBuilder` class implements the builder pattern for composing complex multi-agent workflows:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:64-66]()

Builder methods:
- `WorkflowBuilder(initialExecutor)` - Constructor sets start point
- `AddEdge(source, target)` - Sequential execution
- `AddEdge(source, target, condition)` - Conditional routing
- `AddFanOutEdge(source, targets[])` - Concurrent broadcast
- `AddFanInEdge(target, sources[])` - Result aggregation
- `WithOutputFrom(executor)` - Designate final output source
- `Build()` - Compile workflow graph

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:64-66](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-62]()

### Repository Pattern for Tool Management

Tools are organized using repository-like patterns through static methods and dependency injection:

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:14-42]()

Pattern characteristics:
- Static methods decorated with `[Description]` attribute
- `AIFunctionFactory.Create()` converts methods to `AIFunction` instances
- Tools organized by domain (e.g., travel, pricing, search)
- Type-safe parameters with compile-time validation

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:14-42]()

## Agent Creation and Configuration

### Basic Agent Creation

```mermaid
graph TB
    subgraph "Configuration Sources"
        EnvVars["Environment.GetEnvironmentVariable()"]
        DotNetEnv["DotNetEnv.Env.Load()"]
    end
    
    subgraph "Client Configuration"
        OpenAIOptions["OpenAIClientOptions<br/>{Endpoint = Uri}"]
        ApiKeyCredential["ApiKeyCredential<br/>(github_token)"]
        AzureCliCredential["AzureCliCredential()"]
    end
    
    subgraph "Client Creation"
        OpenAIClient1["new OpenAIClient(credential, options)"]
        PersistentClient["new PersistentAgentsClient(endpoint, credential)"]
    end
    
    subgraph "Agent Factory"
        GetChatClient["GetChatClient(model_id)"]
        CreateAIAgent1["CreateAIAgent(name, instructions, tools)"]
        CreateAgentAsync["Administration.CreateAgentAsync()"]
    end
    
    subgraph "Agent Instance"
        AIAgent2["AIAgent"]
    end
    
    EnvVars --> OpenAIOptions
    EnvVars --> ApiKeyCredential
    DotNetEnv --> EnvVars
    OpenAIOptions --> OpenAIClient1
    ApiKeyCredential --> OpenAIClient1
    AzureCliCredential --> PersistentClient
    OpenAIClient1 --> GetChatClient
    GetChatClient --> CreateAIAgent1
    PersistentClient --> CreateAgentAsync
    CreateAIAgent1 --> AIAgent2
    CreateAgentAsync --> AIAgent2
```

**GitHub Models Implementation:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-98]()

Steps:
1. Load environment variables: `GH_TOKEN`, `GH_ENDPOINT`, `GH_MODEL_ID`
2. Configure `OpenAIClientOptions` with GitHub endpoint
3. Create `OpenAIClient` with API key credential
4. Get chat client for specific model
5. Create agent with instructions and tools

**Azure AI Foundry Implementation:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:28-110]()

Steps:
1. Load `AZURE_AI_PROJECT_ENDPOINT` from environment
2. Create `PersistentAgentsClient` with `AzureCliCredential`
3. Call `Administration.CreateAgentAsync()` with configuration
4. Retrieve agent using `GetAIAgentAsync(agent_id)`

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-98](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:28-110]()

### Agent Instructions and Identity

Agent instructions define behavior and personality through system prompts:

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:68-86]()

Best practices:
- Define role and expertise domain
- Specify behavioral constraints
- Include greeting/introduction template
- List available capabilities
- Set preference priorities (e.g., user-specified vs. random destinations)

Specialized agent examples:

| Agent Type | Instructions Purpose | Example File |
|------------|---------------------|--------------|
| **Content Creator** | Define writing requirements and output format | [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:37-44]() |
| **Content Reviewer** | Specify quality criteria and decision logic | [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:46-51]() |
| **Publisher** | Define file operations and naming conventions | [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:53-55]() |
| **Concierge** | Set review standards and feedback style | [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:39-44]() |

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:68-86](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:37-55]()

### Strong Typing and Compile-Time Validation

.NET's type system provides compile-time guarantees for agent configurations:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:183-200]()

Type safety features:
- `[JsonPropertyName]` attributes for schema binding
- Strongly-typed response models (`ContentResult`, `ReviewResult`)
- `ChatResponseFormat.ForJsonSchema()` for structured outputs
- `AIJsonUtilities.CreateJsonSchema(typeof(T))` for automatic schema generation
- Compile-time verification of property names and types

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:183-200]()

## Tool Integration

### AIFunctionFactory Pattern

The `AIFunctionFactory` class converts C# methods into callable AI tools:

```mermaid
graph LR
    subgraph "Tool Definition"
        StaticMethod["static string GetRandomDestination()"]
        DescriptionAttr["[Description] attribute"]
    end
    
    subgraph "Factory Conversion"
        Create["AIFunctionFactory.Create()"]
    end
    
    subgraph "Agent Integration"
        ToolsArray["tools: AIFunction[]"]
        CreateAgent["CreateAIAgent(tools)"]
    end
    
    subgraph "Runtime Execution"
        FunctionCallContent["LLM returns FunctionCallContent"]
        ToolExecution["Framework executes method"]
        FunctionResultContent["FunctionResultContent returned"]
    end
    
    StaticMethod --> Create
    DescriptionAttr --> Create
    Create --> ToolsArray
    ToolsArray --> CreateAgent
    CreateAgent --> FunctionCallContent
    FunctionCallContent --> ToolExecution
    ToolExecution --> FunctionResultContent
```

**Implementation Example:**

[04-tool-use/code_samples/04-dotnet-agent-framework.cs:14-42]()

Key features:
- `[Description]` attribute provides tool documentation to LLM
- Automatic JSON schema generation from method signature
- Return type determines response format
- Framework handles serialization/deserialization

**Sources:** [04-tool-use/code_samples/04-dotnet-agent-framework.cs:14-42]()

### Azure AI Foundry Tool Definitions

Azure AI Foundry provides built-in tool types beyond custom functions:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:77-105]()

Built-in tools:
- `BingGroundingToolDefinition` - Web search with grounding
- `CodeInterpreterToolDefinition` - Execute Python code
- `AzureAISearchToolDefinition` - Vector and keyword search
- `FunctionToolDefinition` - Custom function calling

Configuration pattern:
1. Create tool configuration object (e.g., `BingGroundingSearchConfiguration`)
2. Instantiate tool definition with configuration
3. Provide tools array to `CreateAgentAsync()`

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:77-105]()

### Type-Safe Parameter Handling

Tool parameters leverage C#'s type system for validation:

[04-tool-use/code_samples/04-dotnet-agent-framework.cs:18-20]()

Type safety mechanisms:
- Strongly-typed parameters (no `object` or `dynamic`)
- `List<string>` for collections with compile-time element type checking
- `Random.Next(count)` bounds checking at compile time
- Return type explicitly specified (not `var` for public APIs)

This differs from Python implementations where parameter types are hints rather than enforced constraints.

**Sources:** [04-tool-use/code_samples/04-dotnet-agent-framework.cs:18-42]()

## Thread Management and Context Preservation

### AgentThread Creation and Lifecycle

```mermaid
graph TB
    subgraph "Thread Creation"
        GetNewThread["agent.GetNewThread()"]
    end
    
    subgraph "Thread State"
        Messages["ChatMessage[] messages"]
        Context["Conversation context"]
        History["Interaction history"]
    end
    
    subgraph "Agent Execution"
        RunAsync["RunAsync(message, thread)"]
        RunStreamingAsync["RunStreamingAsync(message, thread)"]
    end
    
    subgraph "State Management"
        InMemory["In-memory state"]
        Serialization["Thread serialization"]
        Persistence["External storage"]
    end
    
    GetNewThread --> Messages
    Messages --> Context
    Context --> History
    History --> RunAsync
    History --> RunStreamingAsync
    RunAsync --> InMemory
    RunStreamingAsync --> InMemory
    InMemory --> Serialization
    Serialization --> Persistence
```

**Basic Thread Usage:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:100-127]()

Thread lifecycle:
1. Create thread: `AgentThread thread = agent.CreateSessionAsync()`
2. First execution: `agent.RunStreamingAsync(message, session)`
3. Subsequent turns: Same thread instance maintains context
4. Context preservation: Thread stores all previous messages

**Streaming Pattern:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:110-115]()

Streaming characteristics:
- `await foreach` over `IAsyncEnumerable<string>` chunks
- `Task.Delay(10)` controls render rate
- `Console.Write()` without newline for progressive display
- Enables real-time user feedback

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:100-127]()

### Context Awareness in Multi-Turn Conversations

The session maintains full conversation history enabling contextual responses:

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:118-127]()

Context-dependent behavior:
- Second request references "that destination" from first response
- Agent recalls previous suggestion without explicit reference
- Session automatically manages message ordering and context window
- No manual history management required

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:118-127]()

## Workflow Orchestration

### Sequential Workflows

Sequential workflows execute agents in a defined linear order, with each stage building on previous results.

```mermaid
graph LR
    UserInput["User message + image"]
    Sales["SalesAgent<br/>Furniture analysis"]
    Price["PriceAgent<br/>Pricing breakdown"]
    Quote["QuoteAgent<br/>Document generation"]
    Output["Final quote"]
    
    UserInput --> Sales
    Sales --> Price
    Price --> Quote
    Quote --> Output
```

**Implementation:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:79-90]()

Sequential workflow construction:
1. Create specialized agents for each stage
2. Build workflow with `WorkflowBuilder(firstAgent)`
3. Chain stages with `AddEdge(source, target)`
4. Execute with `InProcessExecution.StreamAsync(workflow, message)`

**Data Flow:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:93-96]()

Input composition:
- `DataContent(imageBytes, "image/png")` for image input
- `TextContent(instructions)` for text prompt
- Combined in `ChatMessage` constructor
- Entire message available to all workflow stages

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:79-96]()

### Concurrent Workflows (Fan-Out/Fan-In)

Concurrent workflows execute multiple agents in parallel and aggregate results.

```mermaid
graph TB
    subgraph "Fan-Out Phase"
        Start["ConcurrentStartExecutor"]
        Broadcast["SendMessageAsync(message)<br/>SendMessageAsync(TurnToken)"]
    end
    
    subgraph "Concurrent Execution"
        Researcher["Researcher Agent<br/>Parallel processing"]
        Planner["Planner Agent<br/>Parallel processing"]
    end
    
    subgraph "Fan-In Phase"
        Collect["ConcurrentAggregationExecutor"]
        Wait["Wait for count == 2"]
        Merge["string.Join() all responses"]
    end
    
    subgraph "Output"
        YieldOutput["context.YieldOutputAsync()"]
    end
    
    Start --> Broadcast
    Broadcast --> Researcher
    Broadcast --> Planner
    Researcher --> Collect
    Planner --> Collect
    Collect --> Wait
    Wait --> Merge
    Merge --> YieldOutput
```

**Custom Executor for Fan-Out:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:80-98]()

`ConcurrentStartExecutor` responsibilities:
- Extends `ReflectingExecutor<ConcurrentStartExecutor>`
- Implements `IMessageHandler<string>`
- Broadcasts message: `context.SendMessageAsync(new ChatMessage(...))`
- Triggers execution: `context.SendMessageAsync(new TurnToken(emitEvents: true))`

**Custom Executor for Fan-In:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:104-127]()

`ConcurrentAggregationExecutor` responsibilities:
- Extends `ReflectingExecutor<ConcurrentAggregationExecutor>`
- Implements `IMessageHandler<ChatMessage>`
- Collects messages in `List<ChatMessage>`
- Waits for expected count before aggregating
- Yields combined output via `context.YieldOutputAsync()`

**Workflow Construction:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:58-62]()

Builder pattern for concurrent workflows:
- `AddFanOutEdge(startExecutor, targets: [agent1, agent2])`
- `AddFanInEdge(aggregationExecutor, sources: [agent1, agent2])`
- `WithOutputFrom(aggregationExecutor)`

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs:54-127]()

### Conditional Workflows

Conditional workflows route execution based on agent analysis and decision logic.

```mermaid
graph TB
    Input["Content outline"]
    Draft["DraftExecutor<br/>Creates draft content"]
    Review["ContentReviewExecutor<br/>Evaluates quality"]
    Decision{"ReviewResult.Result<br/>== 'Yes'?"}
    Publish["PublishExecutor<br/>Saves Markdown file"]
    Reject["SendReviewExecutor<br/>Notifies revision needed"]
    
    Input --> Draft
    Draft --> Review
    Review --> Decision
    Decision -->|"Yes (>200 words)"| Publish
    Decision -->|"No (<200 words)"| Reject
```

**Condition Function Factory:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:128-131]()

Condition function pattern:
- Returns `Func<object?, bool>` predicate
- Type checks result: `reviewResult is ReviewResult review`
- Compares property: `review.Result == expectedResult`
- Enables compile-time validation of condition logic

**Workflow with Conditional Edges:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:140-144]()

Conditional edge syntax:
- `AddEdge(source, target, condition: predicate)` for conditional routing
- Multiple edges from same source with different conditions
- First matching condition determines route
- Unmatched conditions result in workflow termination

**Custom Executor Pattern:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:205-228]()

Key executor characteristics:
- Extends `ReflectingExecutor<T>` with strongly-typed name
- Implements `IMessageHandler<TIn, TOut>` for typed message handling
- Constructor accepts dependencies (e.g., `AIAgent`)
- `HandleAsync()` performs business logic
- Returns typed result for downstream routing

**JSON Schema Response Formatting:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:114-124]()

Structured response pattern:
- Define C# class with `[JsonPropertyName]` attributes
- Create JSON schema: `AIJsonUtilities.CreateJsonSchema(typeof(ReviewResult))`
- Apply to agent: `ResponseFormat = ChatResponseFormat.ForJsonSchema(...)`
- Framework deserializes LLM response to typed object
- Enables type-safe condition evaluation

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:128-228]()

### Workflow Event Processing

All workflows emit events for observability and result collection:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:99-125]()

Event processing pattern:
1. Create `StreamingRun` with `InProcessExecution.StreamAsync()`
2. Send `TurnToken`: `run.TrySendMessageAsync(new TurnToken(emitEvents: true))`
3. Iterate events: `await foreach (WorkflowEvent evt in run.WatchStreamAsync())`
4. Handle event types: `if (evt is AgentRunUpdateEvent executorComplete)`
5. Collect streaming data by executor ID
6. Display final aggregated results

Event types:
- `AgentRunUpdateEvent` - Agent produces output chunk
- `WorkflowOutputEvent` - Final workflow output ready
- `WorkflowStartedEvent` - Workflow execution begins
- `ExecutorInvokeEvent` - Executor starts processing
- `ExecutorCompleteEvent` - Executor finishes processing

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:99-125]()

## Middleware System

The Microsoft Agent Framework provides middleware for intercepting agent operations at two levels: function invocation and chat interactions.

### Function Middleware

Function middleware executes before and after tool calls:

**Architecture:**

```mermaid
graph LR
    Agent["Agent invokes tool"]
    Pre["Pre-processing<br/>Log function name<br/>Validate parameters"]
    Next["await next(context)"]
    Function["Actual function execution"]
    Post["Post-processing<br/>Log results<br/>Audit trail"]
    Return["Return to agent"]
    
    Agent --> Pre
    Pre --> Next
    Next --> Function
    Function --> Post
    Post --> Return
```

**Implementation Pattern:**

Based on the Microsoft Agent Framework documentation, function middleware follows this signature:

```csharp
async Task FunctionMiddleware(
    FunctionInvocationContext context,
    Callable[[FunctionInvocationContext], Awaitable[None]] next
) -> None
```

Key components:
- `FunctionInvocationContext` provides function metadata and parameters
- `await next(context)` invokes next middleware or actual function
- Pre-processing occurs before `next()` call
- Post-processing occurs after `next()` returns

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb]()

### Chat Middleware

Chat middleware intercepts requests to the LLM:

**Architecture:**

```mermaid
graph LR
    Agent["Agent sends request"]
    Pre["Pre-processing<br/>Log message count<br/>Modify context"]
    Next["await next(context)"]
    LLM["LLM API call"]
    Post["Post-processing<br/>Log response<br/>Track tokens"]
    Return["Return to agent"]
    
    Agent --> Pre
    Pre --> Next
    Next --> LLM
    LLM --> Post
    Post --> Return
```

**Implementation Pattern:**

Based on the Microsoft Agent Framework documentation:

```csharp
async Task ChatMiddleware(
    ChatContext context,
    Callable[[ChatContext], Awaitable[None]] next
) -> None
```

Key components:
- `ChatContext` contains messages sent to LLM
- Access to full conversation history
- Ability to modify messages before LLM receives them
- Track completion metadata after response

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb]()

### Middleware Use Cases

| Use Case | Middleware Type | Purpose |
|----------|-----------------|---------|
| **Audit Logging** | Function | Record all tool invocations with parameters |
| **Parameter Validation** | Function | Validate tool parameters before execution |
| **Rate Limiting** | Chat | Control API request frequency |
| **Cost Tracking** | Chat | Monitor token usage and API costs |
| **Content Filtering** | Chat | Apply safety checks on messages |
| **Caching** | Function/Chat | Cache responses for repeated queries |
| **Error Recovery** | Function/Chat | Implement retry logic with backoff |
| **Performance Monitoring** | Function/Chat | Track latency and throughput |

**Sources:** [14-microsoft-agent-framework/code-samples/14-middleware.ipynb]()

## Azure AI Foundry Integration

### PersistentAgentsClient Architecture

Azure AI Foundry provides server-side agent hosting through the `PersistentAgentsClient`:

```mermaid
graph TB
    subgraph "Local Client"
        Code[".NET Application"]
        Client["PersistentAgentsClient"]
        Credential["AzureCliCredential"]
    end
    
    subgraph "Azure AI Foundry"
        Endpoint["Project endpoint<br/>AZURE_AI_PROJECT_ENDPOINT"]
        Administration["Administration API"]
        AgentMetadata["Agent metadata storage"]
        ModelDeployment["Model deployments<br/>gpt-4o-mini"]
    end
    
    subgraph "Agent Execution"
        CreateAgent["CreateAgentAsync()"]
        GetAgent["GetAIAgentAsync(agent_id)"]
        RunAgent["agent.RunAsync()"]
    end
    
    Code --> Client
    Credential --> Client
    Client --> Endpoint
    Endpoint --> Administration
    Administration --> CreateAgent
    Administration --> GetAgent
    CreateAgent --> AgentMetadata
    AgentMetadata --> GetAgent
    GetAgent --> ModelDeployment
    ModelDeployment --> RunAgent
```

**Client Initialization:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:32-84]()

Configuration steps:
1. Load `AZURE_AI_PROJECT_ENDPOINT` from environment
2. Create `PersistentAgentsClient(endpoint, new AzureCliCredential())`
3. Use `Administration.CreateAgentAsync()` to create server-side agent
4. Retrieve agent instances with `GetAIAgentAsync(agent_id)`

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:32-84]()

### Agent Administration API

The Administration API manages agent lifecycle on Azure AI Foundry:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:87-110]()

`CreateAgentAsync()` parameters:
- `model`: Deployment name (e.g., `"gpt-4o-mini"`)
- `name`: Agent identifier
- `instructions`: System prompt
- `tools`: Array of tool definitions (`BingGroundingToolDefinition`, `CodeInterpreterToolDefinition`)

Returns `AgentMetadata` containing:
- `Id`: Unique agent identifier for retrieval
- `Name`: Agent name
- `Model`: Model deployment used
- `CreatedAt`: Timestamp

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:87-110]()

### Structured Response Formatting

Azure AI Foundry agents support JSON schema-based response formatting:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:114-124]()

Response format configuration:
1. Define C# class with `[JsonPropertyName]` attributes
2. Generate schema: `AIJsonUtilities.CreateJsonSchema(typeof(ReviewResult))`
3. Configure agent retrieval options:
   ```csharp
   new() {
       ResponseFormat = ChatResponseFormat.ForJsonSchema(
           schema,
           schemaName: "ReviewResult",
           schemaDescription: "Review Result From DraftContent"
       )
   }
   ```
4. LLM responses automatically conform to schema
5. Deserialize with `JsonSerializer.Deserialize<ReviewResult>()`

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:114-124](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:245-251]()

### Azure AI Foundry Built-In Tools

Azure AI Foundry provides enterprise-grade tools unavailable in standard OpenAI:

**Bing Grounding:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:78-81]()

Configuration:
- `BingGroundingSearchConfiguration(connection_id)` with Azure connection
- `BingGroundingToolDefinition` wraps configuration
- Enables real-time web search and grounding
- Particularly useful for fact-checking and current information

**Code Interpreter:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:104]()

Usage:
- `CodeInterpreterToolDefinition()` provides Python execution sandbox
- Agent can generate and execute code
- Useful for data analysis, file manipulation, calculations
- Sandbox environment ensures security

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:78-105]()

## GitHub Models Integration

### Client Configuration

GitHub Models provides free-tier access to OpenAI models through GitHub's infrastructure:

```mermaid
graph TB
    subgraph "Environment Configuration"
        EnvFile[".env file"]
        GHToken["GITHUB_TOKEN"]
        GHEndpoint["GITHUB_ENDPOINT"]
        GHModelID["GITHUB_MODEL_ID"]
    end
    
    subgraph "Client Setup"
        Options["OpenAIClientOptions<br/>{Endpoint = GitHub URI}"]
        Credential["ApiKeyCredential<br/>(GITHUB_TOKEN)"]
    end
    
    subgraph "OpenAI Client"
        OAIClient["new OpenAIClient(credential, options)"]
        ChatClient["GetChatClient(model_id)"]
    end
    
    subgraph "Agent Creation"
        CreateAgent["CreateAIAgent(name, instructions, tools)"]
    end
    
    EnvFile --> GHToken
    EnvFile --> GHEndpoint
    EnvFile --> GHModelID
    GHEndpoint --> Options
    GHToken --> Credential
    Options --> OAIClient
    Credential --> OAIClient
    OAIClient --> ChatClient
    GHModelID --> ChatClient
    ChatClient --> CreateAgent
```

**Configuration Pattern:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-63]()

Steps:
1. Load environment: `Env.Load()` or `Environment.GetEnvironmentVariable()`
2. Set endpoint: `OpenAIClientOptions { Endpoint = new Uri(github_endpoint) }`
3. Create credential: `new ApiKeyCredential(github_token)`
4. Initialize client: `new OpenAIClient(credential, options)`
5. Get chat client: `openAIClient.GetChatClient(github_model_id)`

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-63]()

### Environment Variable Management

The `DotNetEnv` package provides secure configuration management:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:22-27]()

Best practices:
- Store `.env` file outside version control
- Use `Env.Load("path/to/.env")` for explicit path
- Provide defaults: `?? "default_value"`
- Throw for required variables: `?? throw new InvalidOperationException()`
- Use consistent naming: `GITHUB_*` prefix for GitHub Models variables

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:22-27]()

### GitHub Models vs Azure AI Foundry

| Feature | GitHub Models | Azure AI Foundry |
|---------|---------------|------------------|
| **Authentication** | `ApiKeyCredential(GITHUB_TOKEN)` | `AzureCliCredential()` |
| **Client Class** | `OpenAIClient` | `PersistentAgentsClient` |
| **Agent Creation** | `CreateAIAgent()` extension method | `Administration.CreateAgentAsync()` |
| **Agent Storage** | In-memory only | Server-side persistence |
| **Built-in Tools** | Custom functions only | Bing, Code Interpreter, AI Search |
| **Cost** | Free tier available | Azure consumption pricing |
| **Deployment** | Public GitHub endpoint | Private Azure endpoint |
| **Best For** | Development, prototyping | Production, enterprise |

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-98](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:28-125]()

## Observability and Telemetry

### OpenTelemetry Integration

The Microsoft Agent Framework integrates with OpenTelemetry for distributed tracing:

**Package Requirements:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:7]()

Required package: `OpenTelemetry.Api` version 1.0.0+

**Telemetry Capabilities:**

Based on Microsoft Agent Framework documentation patterns:

| Telemetry Type | Purpose | Collection Point |
|----------------|---------|------------------|
| **Traces** | Track agent execution flow | Each agent run |
| **Spans** | Measure operation duration | Tool calls, LLM requests |
| **Metrics** | Performance counters | Token usage, latency |
| **Events** | Workflow state changes | Executor transitions |

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:7](), [14-microsoft-agent-framework/code-samples/14-middleware.ipynb]()

### Workflow Event Observability

Workflow events provide granular observability into multi-agent execution:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:99-125]()

Event streaming pattern:
1. Execute workflow: `StreamingRun run = await InProcessExecution.StreamAsync()`
2. Enable events: `run.TrySendMessageAsync(new TurnToken(emitEvents: true))`
3. Watch stream: `await foreach (WorkflowEvent evt in run.WatchStreamAsync())`
4. Type-check events: `if (evt is AgentRunUpdateEvent executorComplete)`
5. Extract data: `executorComplete.ExecutorId`, `executorComplete.Data`

Event metadata:
- `ExecutorId`: Identifies which executor produced the event
- `Data`: Executor output (text chunks or complete messages)
- Event type discriminates workflow phase

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs:99-125]()

### Langfuse Integration

For production observability, the framework supports Langfuse for trace collection:

Based on the high-level architecture diagrams, Langfuse integration occurs through:
- OpenTelemetry exporter configuration
- Automatic trace collection from agent operations
- Metrics aggregation (token usage, cost, latency)
- LLM-as-Judge evaluation integration

The .NET implementation follows similar patterns to Python observability, configured through OpenTelemetry exporters pointing to Langfuse endpoints.

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/python/01.python-agent-framework-workflow-ghmodel-basic.ipynb:39-40]()

## Advanced Patterns and Best Practices

### Async/Await Patterns

.NET agents use async programming throughout:

**Async Execution:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:110-127]()

Async patterns:
- `await foreach` for streaming: `IAsyncEnumerable<string>`
- `RunStreamingAsync()` returns asynchronous stream
- `RunAsync()` returns `Task<AgentResponse>`
- All workflow execution uses `async`/`await`

**Async Executors:**

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:213-227]()

Executor async methods:
- `ValueTask<TOut> HandleAsync(TIn, IWorkflowContext)`
- `await this._agent.RunAsync()` for agent calls
- `await context.YieldOutputAsync()` for output
- Non-blocking I/O throughout pipeline

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:110-127](), [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs:213-227]()

### Error Handling Strategies

.NET's exception handling provides structured error management:

**Environment Configuration Validation:**

[03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-50]()

Validation pattern:
- Use null-coalescing with throw: `?? throw new InvalidOperationException()`
- Fail fast on missing required configuration
- Provide descriptive error messages
- Prevents runtime failures in agent execution

**Workflow Error Events:**

Based on workflow architecture, error handling includes:
- `WorkflowErrorEvent` emitted on execution failures
- Try-catch blocks around `HandleAsync()` implementations
- Graceful degradation through conditional routing
- Error state preserved in workflow context

**Sources:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs:44-50]()

### Resource Management

.NET resource management follows IDisposable patterns:

**Proper Disposal:**

While the provided code samples use top-level statements without explicit disposal, production code should:

```csharp
using var client = new PersistentAgentsClient(endpoint, credential);
using var agent = await client.GetAIAgentAsync(agentId);
// Agent resources automatically disposed
```

Best practices:
- Use `using` statements for clients
- Dispose agents after workflow completion
- Clean up threads when sessions end
- Release network resources promptly

**Sources:** Based on .NET best practices and Azure SDK patterns

### Configuration Management

Environment-based configuration separates concerns:

[08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:22-27]()

Configuration hierarchy:
1. Environment variables (highest priority)
2. `.env` file values
3. Default values in code
4. Throw for required values without defaults

Naming conventions:
- `GITHUB_*` for GitHub Models settings
- `AZURE_*` for Azure AI Foundry settings
- `*_ENDPOINT` for service URLs
- `*_TOKEN` for credentials
- `*_ID` for resource identifiers

**Sources:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs:22-27]()

## Code Examples Summary

### Basic Agent Creation

**File:** [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs]()

Demonstrates:
- GitHub Models client configuration
- Simple agent creation with tools
- Session management for multi-turn conversations
- Streaming response handling

### Tool Integration

**File:** [04-tool-use/code_samples/04-dotnet-agent-framework.cs]()

Demonstrates:
- `AIFunctionFactory` for tool registration
- `[Description]` attribute for tool documentation
- Type-safe tool parameters
- Identical pattern to design patterns example

### Sequential Workflow

**File:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/02.dotnet-agent-framework-workflow-ghmodel-sequential.cs]()

Demonstrates:
- Three-stage processing pipeline
- Image and text input handling
- Sequential agent chaining
- Event-based result collection

### Concurrent Workflow

**File:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/03.dotnet-agent-framework-workflow-ghmodel-concurrent.cs]()

Demonstrates:
- Custom executor implementation
- Fan-out/fan-in pattern
- Parallel agent execution
- Result aggregation

### Conditional Workflow

**File:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/04.dotnet-agent-framework-workflow-aifoundry-condition.cs]()

Demonstrates:
- Azure AI Foundry integration
- Bing grounding and code interpreter tools
- JSON schema response formatting
- Conditional routing with predicates
- Complete content production pipeline

### Basic Workflow

**File:** [08-multi-agent/code_samples/workflows-agent-framework/dotNET/01.dotnet-agent-framework-workflow-ghmodel-basic.cs]()

Demonstrates:
- Simple two-agent collaboration
- WorkflowBuilder basics
- Event stream processing
- Travel recommendation scenario

**Sources:** All files in [08-multi-agent/code_samples/workflows-agent-framework/dotNET/]() and [03-agentic-design-patterns/code_samples/](), [04-tool-use/code_samples/]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.env.example](.env.example)
- [.github/workflows/welcome-issue.yml](.github/workflows/welcome-issue.yml)
- [.github/workflows/welcome-pr.yml](.github/workflows/welcome-pr.yml)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This document covers the development infrastructure for the AI Agents for Beginners course, including dev container configuration, language runtime dependencies, authentication patterns, and the automated CI/CD pipeline for content localization. For framework-specific development guides, see [Python Development Guide](#8.1) and [.NET Development Guide](#8.2). For initial course setup and prerequisites, see [Setup and Prerequisites](#1.2).

## Overview

The development environment standardizes tooling across student machines using Visual Studio Code Dev Containers, ensuring consistent Python, .NET, and Node.js runtimes. The infrastructure supports multi-framework development (AutoGen, Semantic Kernel, Azure AI Agent Service, Microsoft Agent Framework) and includes automated translation to 29+ languages via GitHub Actions.

## Dev Container Configuration

### Container Specification

The repository uses a Microsoft-maintained Python 3 base image with additional language runtimes and CLI tools configured in [.devcontainer/devcontainer.json:1-30]().

```mermaid
graph TB
    BaseImage["mcr.microsoft.com/devcontainers/python:3.12"]
    
    subgraph "Language Runtimes"
        Python["Python 3.12<br/>(from base image)"]
        Node["Node.js LTS<br/>(ghcr.io/devcontainers/features/node:1)"]
        DotNet[".NET 10.0<br/>(ghcr.io/devcontainers/features/dotnet:latest)"]
    end
    
    subgraph "CLI Tools"
        AzureCLI["Azure CLI<br/>(feature: azure-cli)"]
        Git["Git<br/>(included in base)"]
    end
    
    subgraph "VS Code Extensions"
        Jupyter["ms-toolsai.jupyter"]
        PythonExt["ms-python.python"]
        DotNetExt["ms-dotnettools.dotnet-interactive-vscode"]
    end
    
    BaseImage --> Python
    BaseImage --> Node
    BaseImage --> DotNet
    BaseImage --> AzureCLI
    BaseImage --> Git
    
    Python --> Jupyter
    Python --> PythonExt
    DotNet --> DotNetExt
```

**Dev Container Architecture**

Sources: [.devcontainer/devcontainer.json:1-30]()

### Resource Requirements

| Resource | Minimum Requirement | Purpose |
|----------|-------------------|---------|
| CPU Cores | 4 | Agent workload execution, LLM inference |
| Memory | Not specified | Recommended 8GB+ for concurrent agents |
| Storage | Not specified | ~500MB for dependencies |

The 4-core CPU requirement [.devcontainer/devcontainer.json:12-14]() reflects the compute-intensive nature of running multiple AI agents concurrently, particularly during multi-agent orchestration patterns.

Sources: [.devcontainer/devcontainer.json:12-14]()

### Lifecycle Commands

The dev container executes commands at specific lifecycle stages:

```mermaid
sequenceDiagram
    participant User
    participant DevContainer
    participant Python
    participant Extensions
    
    User->>DevContainer: Create/Open container
    DevContainer->>DevContainer: onCreateCommand (empty)
    DevContainer->>Python: updateContentCommand
    Python->>Python: python3 -m pip install -r requirements.txt
    DevContainer->>Extensions: Load VS Code extensions
    Extensions-->>User: Environment ready
    
    Note over DevContainer,Python: waitFor: onCreateCommand<br/>ensures dependencies install<br/>before container is ready
```

**Dev Container Lifecycle**

| Stage | Command | Purpose |
|-------|---------|---------|
| `onCreateCommand` | `""` (empty) | Reserved for future initialization |
| `updateContentCommand` | `python3 -m pip install -r requirements.txt` | Install Python dependencies |
| `postCreateCommand` | `""` (empty) | No post-installation tasks |

The `updateContentCommand` [.devcontainer/devcontainer.json:16]() runs on every container rebuild, ensuring dependencies stay synchronized with `requirements.txt`.

Sources: [.devcontainer/devcontainer.json:15-17]()

### VS Code Integration

Three VS Code extensions are pre-installed [.devcontainer/devcontainer.json:23-27]():

| Extension | ID | Purpose |
|-----------|-------|---------|
| Jupyter | `ms-toolsai.jupyter` | Notebook execution for lesson content |
| Python | `ms-python.python` | Python language support, linting, debugging |
| .NET Interactive | `ms-dotnettools.dotnet-interactive-vscode` | .NET polyglot notebooks |

These extensions enable the dual-language notebook experience used throughout lessons 00-14, where Python notebooks (AutoGen, Semantic Kernel) coexist with .NET notebooks (Microsoft Agent Framework).

Sources: [.devcontainer/devcontainer.json:22-28]()

## Language Runtime Matrix

The development environment supports three language ecosystems to accommodate different framework choices:

```mermaid
graph LR
    subgraph "Python Ecosystem"
        Python3["Python 3.12"]
        PipPackages["20+ pip packages<br/>(requirements.txt)"]
        PyFrameworks["AutoGen<br/>Semantic Kernel<br/>Microsoft Agent Framework<br/>MCP SDK"]
    end
    
    subgraph ".NET Ecosystem"
        DotNet10[".NET 10.0"]
        NuGetPackages["NuGet packages<br/>(*.csproj files)"]
        NetFrameworks["Microsoft Agent Framework<br/>Semantic Kernel .NET"]
    end
    
    subgraph "Node.js Ecosystem"
        NodeLTS["Node.js LTS"]
        NPMPackages["npm packages<br/>(if needed)"]
        NodeTools["CLI tooling<br/>Build scripts"]
    end
    
    Python3 --> PipPackages
    PipPackages --> PyFrameworks
    
    DotNet10 --> NuGetPackages
    NuGetPackages --> NetFrameworks
    
    NodeLTS --> NPMPackages
    NPMPackages --> NodeTools
```

**Multi-Language Runtime Architecture**

### Python Runtime

The base image provides Python 3.12 [.devcontainer/devcontainer.json:1](). Python is the primary language for:

- **AutoGen framework**
- **Semantic Kernel Python SDK** [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:9-10]()
- **Microsoft Agent Framework** [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:10]()
- **Model Context Protocol (MCP) SDK** [requirements.txt:12-13]()
- **Data & Utilities** [requirements.txt:17-25]()
- **Cryptographic Receipts** [requirements.txt:27-29]()

### .NET Runtime

.NET 10.0 is installed via the `ghcr.io/devcontainers/features/dotnet:latest` feature [.devcontainer/devcontainer.json:8-10](), enabling:

- **Microsoft Agent Framework**
- **Semantic Kernel .NET SDK**
- **Azure AI Foundry .NET integration**

### Node.js Runtime

Node.js LTS is installed via the `ghcr.io/devcontainers/features/node:1` feature [.devcontainer/devcontainer.json:5-7](). While not heavily used in core lessons, it supports:

- **Build tooling** for custom extensions
- **Package management** for JavaScript-based tools
- **Future protocol implementations** (MCP, NLWeb)

Sources: [.devcontainer/devcontainer.json:1-10]()

## Dependency Management

### Python Dependencies

The repository manages Python packages through `requirements.txt`, installed during container creation [.devcontainer/devcontainer.json:16](). The `requirements.txt` file lists packages across several categories:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| Azure AI & Identity | `azure-ai-inference`, `azure-ai-projects`, `azure-identity`, `azure-search-documents` | Cloud service connectivity and authentication for Azure AI Foundry and Azure AI Search. |
| Microsoft Agent Framework | `agent-framework`, `a2a-sdk` | Core components for the Microsoft Agent Framework and Agent-to-Agent communication. |
| Model Context Protocol | `mcp[cli]` | SDK for interacting with the Model Context Protocol. |
| OpenAI | `openai` | Client library for OpenAI API interactions, also used for GitHub Models. |
| Data & Utilities | `httpx`, `ipykernel`, `nest-asyncio`, `numpy`, `pandas`, `pillow`, `python-dotenv`, `uvicorn` | General utilities, data manipulation, asynchronous programming, and environment variable loading. |
| Cryptographic Receipts | `jcs`, `pynacl` | Libraries for implementing cryptographic receipts for agent auditability. |

Sources: [requirements.txt:1-30](), [.devcontainer/devcontainer.json:16]()

### .NET Dependencies

.NET projects use NuGet packages declared in `.csproj` files within lesson directories (e.g., lesson 14). Common dependencies include:

- `Microsoft.AI.Agent` - Agent framework core
- `Microsoft.SemanticKernel` - Semantic Kernel .NET SDK
- `Azure.AI.OpenAI` - Azure OpenAI client
- `Azure.Identity` - Azure authentication

Sources: [requirements.txt:1-30](), High-level architecture diagrams

## Authentication Configuration

The course supports three authentication paths for accessing AI models and Azure services:

```mermaid
graph TB
    subgraph "Authentication Sources"
        EnvFile[".env file<br/>(local development)"]
        GHSecrets["GitHub Secrets<br/>(CI/CD)"]
    end
    
    subgraph "GitHub Models Path"
        GitHubToken["GITHUB_TOKEN<br/>(PAT with Models permission)"]
        GitHubModels["GitHub Models API<br/>(gpt-4o-mini free tier)"]
    end
    
    subgraph "Azure AI Foundry Path"
        AzureFoundry["AZURE_AI_PROJECT_ENDPOINT<br/>AZURE_AI_MODEL_DEPLOYMENT_NAME"]
        AzureProject["Azure AI Foundry Project"]
        AzureResources["Deployed Resources<br/>(gpt-4o, embeddings)"]
    end
    
    subgraph "Direct Azure Path"
        AzureOpenAI["AZURE_OPENAI_ENDPOINT<br/>AZURE_OPENAI_API_KEY"]
        AzureSearch["AZURE_SEARCH_SERVICE_ENDPOINT<br/>AZURE_SEARCH_API_KEY"]
        AzureServices["Azure OpenAI<br/>Azure AI Search<br/>Redis Cache"]
    end
    
    EnvFile --> GitHubToken
    EnvFile --> AzureFoundry
    EnvFile --> AzureOpenAI
    EnvFile --> AzureSearch
    
    GHSecrets --> AzureOpenAI
    
    GitHubToken --> GitHubModels
    AzureFoundry --> AzureProject
    AzureProject --> AzureResources
    AzureOpenAI --> AzureServices
    AzureSearch --> AzureServices
```

**Tri-Modal Authentication Architecture**

### Environment Variables

The `.env.example` template defines environment variables for various services:

| Variable Type | Examples | Purpose |
|--------------|----------|---------|
| Azure AI Foundry | `AZURE_AI_PROJECT_ENDPOINT`, `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Required for most lessons to connect to an Azure AI Foundry project. |
| Azure AI Search | `AZURE_SEARCH_SERVICE_ENDPOINT`, `AZURE_SEARCH_API_KEY` | Required for Lesson 05 (Agentic RAG) for Azure AI Search integration. |
| GitHub Models | `GITHUB_TOKEN`, `GITHUB_ENDPOINT`, `GITHUB_MODEL_ID` | Required for Lesson 06 and Lesson 08 GitHub Models workflows to access LLMs. |
| Azure AI Bing Connection | `BING_CONNECTION_ID` | Required for Lesson 08 (Bing grounding workflow). |
| MiniMax | `MINIMAX_API_KEY`, `MINIMAX_BASE_URL`, `MINIMAX_MODEL_ID` | Alternative OpenAI-compatible provider for large-context models. |

These variables are loaded using `python-dotenv` [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:59](), [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:12]().

Sources: [.env.example:1-26](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:118](), [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:59](), [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb:12]()

### DefaultAzureCredential Pattern

For production scenarios, the codebase uses `AzureCliCredential` from `azure.identity` [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:104]() which attempts authentication via the Azure CLI. This pattern eliminates hardcoded credentials in production deployments while maintaining ease of use during local development.

Sources: [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb:104]()

## CI/CD Pipeline

### Co-op Translator Workflow

The repository includes an automated translation pipeline that translates course content to 29+ languages on every push to the main branch.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant Translator as co-op-translator
    participant Azure as Azure AI Service
    participant PR as Pull Request
    
    Dev->>GH: Push to main branch
    GH->>GH: Checkout repository (fetch-depth: 0)
    GH->>GH: Setup Python 3.10
    GH->>GH: pip install co-op-translator
    
    GH->>Translator: translate -l "all" -y
    
    loop For each markdown file
        Translator->>Azure: Translate content (API request)
        Azure-->>Translator: Translated text
        Translator->>Translator: Write to translations/ directory
    end
    
    Translator->>Translator: Generate translated images (if applicable)
    
    GH->>GH: Authenticate via GitHub App
    GH->>PR: Create PR with translations
    PR-->>Dev: Review and merge
    
    Note over GH,Azure: Uses AZURE_AI_SERVICE or<br/>AZURE_OPENAI or<br/>OPENAI credentials
```

**Co-op Translator CI/CD Flow**

Sources: [.github/workflows/co-op-translator.yml]()

### Workflow Configuration

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Trigger | `push` to `main` branch | Automatic translation on content updates |
| Runner | `ubuntu-latest` | Linux environment for Python execution |
| Python Version | `3.10` | Stable version for co-op-translator |
| Permissions | `contents: write`, `pull-requests: write` | Create commits and PRs |

The workflow is defined in [.github/workflows/co-op-translator.yml:1-14]().

### Translation Credentials

The workflow supports three AI service providers via GitHub Secrets [.github/workflows/co-op-translator.yml:33-50]():

| Provider | Required Secrets | Purpose |
|----------|-----------------|---------|
| Azure AI Service | `AZURE_AI_SERVICE_API_KEY`, `AZURE_AI_SERVICE_ENDPOINT` | Multi-language translation |
| Azure OpenAI | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_CHAT_DEPLOYMENT_NAME` | GPT-based translation |
| OpenAI | `OPENAI_API_KEY`, `OPENAI_ORG_ID`, `OPENAI_CHAT_MODEL_ID` | Direct OpenAI API access |

The co-op-translator attempts Azure AI Service first, falling back to Azure OpenAI, then OpenAI if credentials are unavailable.

Sources: [.github/workflows/co-op-translator.yml:33-50]()

### Translation Execution

The core translation command [.github/workflows/co-op-translator.yml:51-71]() is:

```bash
translate -l "all" -y
```

Flags:
- `-l "all"`: Translate to all configured languages (~29 languages)
- `-y`: Auto-confirm without interactive prompts

For large repositories, the workflow comments [.github/workflows/co-op-translator.yml:57-71]() suggest batching languages to avoid GitHub's 6-hour runner timeout:

```bash
# Example batches
translate -l "ar ur tl mr ne pa" -y
translate -l "de es fa fr hi ko" -y
translate -l "lt pl pt zh hk tw" -y
```

Sources: [.github/workflows/co-op-translator.yml:51-71]()

### Pull Request Automation

After translation completes, the workflow creates a pull request using the `peter-evans/create-pull-request` action [.github/workflows/co-op-translator.yml:80-103]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `token` | GitHub App token | Allows PR creation from Actions |
| `commit-message` | "🌐 Update translations via Co-op Translator" | Standardized commit format |
| `branch` | `update-translations` | Dedicated branch for translations |
| `base` | `main` | Target branch for merge |
| `delete-branch` | `true` | Clean up after merge |
| `add-paths` | `translations/`, `translated_images/` | Scope PR to translation outputs |

The automated PR body [.github/workflows/co-op-translator.yml:86-96]() includes:
- Summary of changes (translated markdown + images)
- Link reflection notice (updates to links/structure propagated)
- Attribution to co-op-translator

Sources: [.github/workflows/co-op-translator.yml:80-103]()

### GitHub App Authentication

The workflow uses GitHub App authentication [.github/workflows/co-op-translator.yml:73-78]() rather than `GITHUB_TOKEN` to bypass branch protection rules:

```yaml
- name: Authenticate GitHub App
  id: generate_token
  uses: tibdex/github-app-token@v1
  with:
    app_id: ${{ secrets.GH_APP_ID }}
    private_key: ${{ secrets.GH_APP_PRIVATE_KEY }}
```

This pattern allows the automated workflow to create PRs even if the repository requires status checks or reviews.

Sources: [.github/workflows/co-op-translator.yml:73-78]()

## Development Workflow

### Local Development

```mermaid
graph TB
    Start["Clone repository"]
    Open["Open in VS Code"]
    Container["Reopen in container"]
    
    subgraph "Container Initialization"
        Build["Build dev container"]
        Install["pip install -r requirements.txt"]
        Extensions["Load VS Code extensions"]
    end
    
    EnvSetup["Copy .env.example to .env"]
    Configure["Configure authentication"]
    
    subgraph "Development Loop"
        Edit["Edit notebooks/code"]
        Run["Run cells/tests"]
        Debug["Debug with breakpoints"]
    end
    
    Commit["Commit changes"]
    Push["Push to branch"]
    
    Start --> Open
    Open --> Container
    Container --> Build
    Build --> Install
    Install --> Extensions
    Extensions --> EnvSetup
    EnvSetup --> Configure
    Configure --> Edit
    Edit --> Run
    Run --> Debug
    Debug --> Edit
    Edit --> Commit
    Commit --> Push
```

**Local Development Flow**

1. **Clone and Open**: Clone repository, open in VS Code
2. **Container Setup**: VS Code prompts to "Reopen in Container"
3. **Dependency Installation**: Automatic via `updateContentCommand` [.devcontainer/devcontainer.json:16]()
4. **Environment Configuration**: Copy `.env.example` to `.env`, populate secrets
5. **Development**: Edit notebooks, run cells, iterate
6. **Commit**: Standard git workflow

### CI/CD Workflow

```mermaid
graph LR
    Branch["Feature branch"]
    PR1["Create PR"]
    Review["Code review"]
    Merge["Merge to main"]
    
    Trigger["Workflow trigger"]
    Translate["Co-op translator runs"]
    TranslatePR["Translation PR created"]
    Review2["Review translations"]
    MergeTranslate["Merge translations"]
    
    Branch --> PR1
    PR1 --> Review
    Review --> Merge
    Merge --> Trigger
    Trigger --> Translate
    Translate --> TranslatePR
    TranslatePR --> Review2
    Review2 --> MergeTranslate
```

**CI/CD Translation Flow**

1. **Feature Development**: Create branch, make changes, create PR
2. **Review and Merge**: Code review, merge to main
3. **Automatic Translation**: Workflow triggers on push to main [.github/workflows/co-op-translator.yml:3-6]()
4. **Translation PR**: Automated PR created with translated content
5. **Translation Review**: Optional review of translations
6. **Merge Translations**: Complete localization cycle

Sources: [.github/workflows/co-op-translator.yml:1-104](), [.devcontainer/devcontainer.json:1-30]()

## Infrastructure Dependencies

The development environment assumes connectivity to external services:

| Service | Purpose | Configuration |
|---------|---------|---------------|
| GitHub Models | Free tier LLM access | `GITHUB_TOKEN` with Models scope |
| Azure AI Foundry | Enterprise model deployments | `AZURE_AI_PROJECT_*` variables |
| Azure OpenAI | Direct model API | `AZURE_OPENAI_*` variables |
| Azure AI Search | Vector search and RAG | `AZURE_SEARCH_*` variables |
| Redis | Session caching | `REDIS_CONNECTION_STRING` |
| Langfuse | Trace collection | `LANGFUSE_*` variables |

While most lessons work with GitHub Models alone, advanced lessons (05-07, 10, 12-14) require Azure services for RAG, memory, and observability features.

Sources: [.env.example:1-26](), Course documentation

## Troubleshooting

### Common Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Container build fails | "Error response from daemon" | Increase Docker memory (8GB+), restart Docker |
| Dependency conflicts | `pip` resolver errors | Delete container, rebuild with `--no-cache` |
| Authentication failures | "401 Unauthorized" | Verify `.env` file exists with correct tokens |
| Notebook kernel unavailable | "No kernel found" | Restart VS Code, ensure Python extension loaded |
| Translation workflow fails | Workflow shows red X | Check GitHub Secrets configured, Azure quota |

### Dev Container Rebuild

To force a clean rebuild:

1. Command Palette (`Ctrl/Cmd+Shift+P`)
2. "Dev Containers: Rebuild Container"
3. Select "Rebuild Without Cache"

This re-executes [.devcontainer/devcontainer.json:16]() and reinstalls all dependencies.

Sources: [.devcontainer/devcontainer.json:1-30](), [.github/workflows/co-op-translator.yml:1-104]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/prompts/git-cherrypicking.prompt.md](.github/prompts/git-cherrypicking.prompt.md)
- [00-course-setup/AzureSearch.cs](00-course-setup/AzureSearch.cs)
- [00-course-setup/AzureSearch.md](00-course-setup/AzureSearch.md)
- [00-course-setup/README.md](00-course-setup/README.md)
- [01-intro-to-ai-agents/README.md](01-intro-to-ai-agents/README.md)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.cs)
- [01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md](01-intro-to-ai-agents/code_samples/01-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/README.md](02-explore-agentic-frameworks/README.md)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.cs)
- [02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md](02-explore-agentic-frameworks/code_samples/02-dotnet-agent-framework.md)
- [02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [03-agentic-design-patterns/README.md](03-agentic-design-patterns/README.md)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.cs)
- [03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md](03-agentic-design-patterns/code_samples/03-dotnet-agent-framework.md)
- [04-tool-use/README.md](04-tool-use/README.md)
- [04-tool-use/code_samples/04-dotnet-agent-framework.cs](04-tool-use/code_samples/04-dotnet-agent-framework.cs)
- [04-tool-use/code_samples/04-dotnet-agent-framework.md](04-tool-use/code_samples/04-dotnet-agent-framework.md)
- [05-agentic-rag/README.md](05-agentic-rag/README.md)
- [06-building-trustworthy-agents/README.md](06-building-trustworthy-agents/README.md)
- [06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [07-planning-design/README.md](07-planning-design/README.md)
- [08-multi-agent/README.md](08-multi-agent/README.md)
- [09-metacognition/README.md](09-metacognition/README.md)
- [10-ai-agents-production/README.md](10-ai-agents-production/README.md)
- [11-agentic-protocols/README.md](11-agentic-protocols/README.md)
- [11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [12-context-engineering/README.md](12-context-engineering/README.md)
- [13-agent-memory/README.md](13-agent-memory/README.md)
- [14-microsoft-agent-framework/README.md](14-microsoft-agent-framework/README.md)
- [15-browser-use/15-browser-user.ipynb](15-browser-use/15-browser-user.ipynb)
- [15-browser-use/README.md](15-browser-use/README.md)
- [15-browser-use/llms.txt](15-browser-use/llms.txt)
- [18-securing-ai-agents/README.md](18-securing-ai-agents/README.md)
- [README.md](README.md)
- [global.json](global.json)
- [requirements.txt](requirements.txt)
- [translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/en/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/en/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-python-agent-framework.ipynb)
- [translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/es/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/es/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)
- [translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-a2a-agent-framework.ipynb)
- [translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb](translations/es/11-agentic-protocols/code_samples/11-mcp-agent-framework.ipynb)
- [translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb](translations/fr/02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb)
- [translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb](translations/fr/06-building-trustworthy-agents/code_samples/06-system-message-framework.ipynb)

</details>



This page provides definitions for key terms, jargon, and abbreviations used throughout the AI Agents for Beginners codebase. Understanding these terms is crucial for onboarding engineers to navigate the project effectively. Each definition includes references to relevant files and classes within the repository to help connect concepts to their implementation.

## Core Concepts

### AI Agent
A system that enables Large Language Models (LLMs) to perform actions by providing them with tools and knowledge to interact with the world, rather than just responding to prompts. An AI Agent typically consists of an environment, sensors, and actuators.
*   **Environment**: The context or space in which the agent operates.
*   **Sensors**: Mechanisms for the agent to perceive the state of its environment.
*   **Actuators**: Mechanisms for the agent to take action within its environment.
Sources: [01-intro-to-ai-agents/README.md:35-57]()

### Agentic Pattern
Reusable strategies for prompting and orchestrating LLMs in a scalable and reliable manner, especially when the agent needs to take action across multiple steps. This course is structured around common agentic patterns.
Sources: [01-intro-to-ai-agents/README.md:102-105]()

### Agentic RAG (Retrieval-Augmented Generation)
An AI paradigm where LLMs autonomously plan their next steps while retrieving information from external sources. It involves iterative calls to the LLM, interspersed with tool or function calls and structured outputs, allowing the system to evaluate results, refine queries, and invoke additional tools until a satisfactory solution is achieved. This "maker-checker" style improves correctness and handles malformed queries.
Sources: [05-agentic-rag/README.md:31-37]()

### Tool Use Design Pattern
A design pattern that focuses on giving LLMs the ability to interact with external tools to achieve specific goals. Tools are blocks of code (functions) that can be executed by an agent to perform actions, such as querying databases, calling APIs, or executing scripts.
Sources: [04-tool-use/README.md:27-29]()

### Planning Design Pattern
A design pattern where an AI agent defines a clear overall goal and breaks down complex tasks into manageable subtasks. It often involves leveraging structured output (e.g., JSON) for reliable processing by downstream agents and an event-driven approach to handle dynamic tasks.
Sources: [07-planning-design/README.md:9-14]()

### Multi-Agent System (MAS)
A system composed of multiple independent AI agents working together (or sometimes competing) to achieve a common goal. This pattern is beneficial for large workloads, complex tasks, and scenarios requiring diverse expertise, offering advantages in specialization, scalability, and fault tolerance.
Sources: [08-multi-agent/README.md:27-39]()

### Metacognition Pattern
The ability of an agent to self-reflect, monitor its own processes, and learn from its experiences to improve performance over time. This includes tracking customer preferences and iteratively refining its behavior.
Sources: [09-metacognition/README.md]()

## Frameworks

### Microsoft Agent Framework (MAF)
A .NET-focused framework for building production-ready AI agents, emphasizing workflow orchestration, agent executors, and a middleware system. It integrates with Azure AI Foundry and GitHub Models.
Sources: [README.md:74](), [01-intro-to-ai-agents/README.md:116]()

### Azure AI Agent Service
Microsoft's managed platform service for AI agents, providing capabilities for agent definition, thread management, and built-in tools like Bing Search and Code Interpreter. It integrates with Azure AI Foundry.
Sources: [README.md:75](), [01-intro-to-ai-agents/README.md:95]()

### Semantic Kernel
An open-source SDK that integrates Large Language Models (LLMs) with conventional programming languages. It provides a `Kernel` object, a plugin system, AI connectors, and memory management to orchestrate AI capabilities.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:7]()

### AutoGen
A framework for building multi-agent conversation systems, enabling agents to communicate and collaborate to solve tasks. It supports various agent types and orchestration patterns.
Sources: [02-explore-agentic-frameworks/README.md]() (Implicitly, as a major framework discussed in the lesson)

## Azure Services

### Azure AI Foundry
A platform that provides the infrastructure and services for developing, deploying, and managing AI solutions, including AI agents. It hosts models and enables connections to various Azure AI services.
Sources: [README.md:70](), [00-course-setup/README.md:149]()

### Azure AI Project Agent Provider
A component within the Microsoft Agent Framework that connects to the Azure AI Agent Service (specifically the Responses API) through Microsoft Foundry. It handles authentication and agent creation.
Sources: [02-explore-agentic-frameworks/README.md:67](), [00-course-setup/README.md:90]()

### AzureCliCredential
A credential type used for authenticating with Azure services via the Azure CLI. It allows notebooks and applications to access Azure resources without managing API keys directly.
Sources: [02-explore-agentic-frameworks/README.md:77](), [00-course-setup/README.md:168]()

## Protocols & Communication

### Model Context Protocol (MCP)
A standardized protocol for tool discovery, enabling agents to understand and utilize available tools effectively.
Sources: [requirements.txt:12]()

### Agent-to-Agent (A2A)
A protocol or mechanism facilitating communication and interaction between multiple AI agents within a system.
Sources: [requirements.txt:9]()

## Memory Systems

### ChatHistoryAgentThread
A component, particularly in Semantic Kernel, used to manage the conversational history for an agent. It maintains the context of interactions across multiple turns.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:47]()

## Security Concepts

### System Message Framework
A structured approach to designing robust system prompts or system messages for AI agents. It involves creating a meta system message to generate specific system prompts for individual agents, ensuring highly specific instructions for task completion and safety.
Sources: [06-building-trustworthy-agents/README.md:28-30]()

### Cryptographic Receipts
A security pattern for creating tamper-evident audit trails of agent actions. This involves using digital signatures (e.g., Ed25519), canonical JSON, and hashing (e.g., SHA-256) to prove attribution, integrity, and ordering of agent activities.
Sources: [18-securing-ai-agents/README.md]()

## Infrastructure & Development

### `requirements.txt`
A file listing all the Python packages and their versions required to run the code samples in the repository. It is used with `pip install -r requirements.txt` to set up the development environment.
Sources: [00-course-setup/README.md:129-130]()

### GitHub Models
A platform or service that provides access to various LLMs, often used as an OpenAI-compatible provider.
Sources: [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:60]()

### Dev Containers
Development containers that provide a consistent and isolated development environment, pre-configured with all necessary tools and dependencies.
Sources: [00-course-setup/README.md:73]()

## Diagrams

### AI Agent Core Components
This diagram illustrates the fundamental components of an AI Agent as described in the course.

```mermaid
graph TD
    A[AI Agent] --> B(Environment)
    A --> C(Sensors)
    A --> D(Actuators)
    C -- "Perceives state" --> B
    D -- "Takes action" --> B
```
Sources: [01-intro-to-ai-agents/README.md:41-47]()

### Agentic RAG Core Loop
This diagram visualizes the iterative "maker-checker" style of Agentic RAG, showing how an LLM interacts with tools and refines its understanding.

```mermaid
graph TD
    A[User Goal/Prompt] --> B{LLM Initial Call}
    B -- "Identifies missing info" --> C{Tool Invocation}
    C -- "Retrieves data" --> D[External Data Sources]
    D --> E{LLM Assessment & Refinement}
    E -- "Satisfactory?" --> F{Final Answer}
    E -- "Not satisfactory" --> B
```
Sources: [05-agentic-rag/README.md:43]()

### System Message Framework for Agent Safety
This diagram shows the process of building a system message framework to ensure agent safety and provide specific instructions.

```mermaid
graph TD
    A[Meta System Message] --> B{LLM Generates System Prompt}
    B --> C[Basic Agent Prompt]
    C --> D[Optimized System Message for Agent]
    D -- "Iterate and Improve" --> A
```
Sources: [06-building-trustworthy-agents/README.md:30-36]()

### Bridging Natural Language to Code: Tool Use
This diagram illustrates how natural language requests are translated into code execution through the Tool Use Design Pattern, highlighting key code entities.

```mermaid
sequenceDiagram
    participant User
    participant LLM as "LLM (e.g., gpt-4o)"
    participant Agent as "Agent (e.g., `ChatCompletionAgent`)"
    participant Tool as "Tool (e.g., `book_flight` function)"
    participant ExternalService as "External Service (e.g., Booking API)"

    User->>LLM: "I'd like to go to New York on January 1, 2025"
    LLM->>Agent: "Suggests `book_flight` tool with parameters"
    Agent->>Tool: "Calls `book_flight(date='January 1, 2025', location='New York')`"
    Tool->>ExternalService: "Executes booking logic"
    ExternalService-->>Tool: "Booking confirmation"
    Tool-->>Agent: "Returns 'Travel was booked to New York on January 1, 2025'"
    Agent->>LLM: "Tool output"
    LLM->>User: "Your flight to New York on January 1, 2025, has been successfully booked."
```
Sources: [04-tool-use/README.md:60-61](), [02-explore-agentic-frameworks/README.md:81-84](), [02-explore-agentic-frameworks/code_samples/02-semantic-kernel.ipynb:148-153]()

### Bridging Natural Language to Code: Planning Agent
This diagram shows how a natural language request is processed by a planning agent to decompose tasks and assign them to specialized agents, referencing specific classes and enums.

```mermaid
sequenceDiagram
    participant User
    participant PlannerAgent as "Planner Agent (LLM)"
    participant AgentRegistry as "Agent Registry"
    participant FlightBookingAgent as "FlightBooking Agent"
    participant HotelBookingAgent as "HotelBooking Agent"
    participant GroupChatManager as "GroupChatManager"

    User->>PlannerAgent: "Create a travel plan for a family of 2 kids from Singapore to Melbourne"
    PlannerAgent->>PlannerAgent: "Uses `system_prompt` for instructions"
    PlannerAgent->>PlannerAgent: "Generates `TravelPlan` (Pydantic model)"
    PlannerAgent->>AgentRegistry: "Queries available agents and tools"
    AgentRegistry-->>PlannerAgent: "Returns `AgentEnum` (FlightBooking, HotelBooking, etc.)"
    PlannerAgent->>PlannerAgent: "Decomposes task into `TravelSubTask`s"
    PlannerAgent->>GroupChatManager: "Routes subtasks based on `assigned_agent`"
    GroupChatManager->>FlightBookingAgent: "Assigns flight booking subtask"
    GroupChatManager->>HotelBookingAgent: "Assigns hotel booking subtask"
    FlightBookingAgent-->>GroupChatManager: "Flight booking result"
    HotelBookingAgent-->>GroupChatManager: "Hotel booking result"
    GroupChatManager-->>PlannerAgent: "Aggregated results"
    PlannerAgent->>User: "Summarized travel plan"
```
Sources: [07-planning-design/README.md:55-83](), [07-planning-design/README.md:129-147]()