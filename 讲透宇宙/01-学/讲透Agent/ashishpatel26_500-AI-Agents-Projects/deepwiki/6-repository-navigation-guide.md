<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 6 Repository Navigation Guide · fetched 2026-11-13 -->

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

