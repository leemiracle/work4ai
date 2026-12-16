<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 1 Overview · fetched 2026-11-19 -->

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

