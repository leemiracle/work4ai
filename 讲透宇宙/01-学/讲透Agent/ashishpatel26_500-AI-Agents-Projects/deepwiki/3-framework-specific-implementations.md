<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 3 Framework-Specific Implementations · fetched 2026-11-13 -->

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

