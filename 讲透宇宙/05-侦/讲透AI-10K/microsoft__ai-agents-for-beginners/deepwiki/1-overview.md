<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 1 Overview · fetched 2026-11-19 -->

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

