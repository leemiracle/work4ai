<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 12 Python Prototype (python-master) · fetched 2026-11-12 -->

# Python Prototype (python-master)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/release/SKILL.md
- .github/workflows/release.yml
- .github/workflows/verify-macos-git.yml
- .trae/skills/release/SKILL.md
- NOTICE
- README.md
- README_EN.md
- assets/extract-demo.png
- internal/agent/DESIGN.md

</details>



The Python prototype served as the foundational proof-of-concept for Goink. It established the core multi-agent orchestration patterns and the structured memory model that were later ported to Go for improved performance, distribution, and local resource efficiency.

## Overview and Scope

The prototype was built using **FastAPI** for the backend, **LangGraph** for agent orchestration, and **ChromaDB** for vector storage. It demonstrated the feasibility of an AI writing system that doesn't just "chat," but actively manages a structured novel state (characters, locations, arcs) through autonomous tool usage.

**Key objectives of the prototype:**
*   Validate the **ReAct (Reasoning and Acting)** loop for creative writing.
*   Implement a **Multi-Agent architecture** where a "Reviewer" agent audits the "Writer" agent.
*   Test the **Structured Memory** concept using a vector-database-backed RAG pipeline.
*   Establish the **WebSocket-based streaming interface** for real-time AI interaction.

## Multi-Agent Architecture (LangGraph)

The prototype utilized LangGraph to define a stateful, multi-actor workflow. Unlike a linear pipeline, this architecture allowed the AI to loop between thinking, tool execution, and self-correction.

### Agent Roles
1.  **Main Agent:** The primary "Writer" responsible for drafting content and calling tools to update the novel state.
2.  **Review Agent:** A secondary agent that monitors the Main Agent's output for consistency against the established "World Bible" (characters, timeline).
3.  **Memory Agent:** A specialized agent focused on summarizing long-form content into vector embeddings for retrieval.

### Implementation Logic
The orchestration logic defined in the prototype informed the current Go implementation in `internal/agent/agent.go` [internal/agent/agent.go:32-57](). While the Go version removed the LangGraph dependency to reduce binary size, it retained the core `RunOptions` and `AgentLoopResult` structures [internal/agent/DESIGN.md:39-56]().

Sources: [internal/agent/DESIGN.md:1-57](), [README.md:38-44]()

## Data Flow: Natural Language to Code Entities

The prototype bridged the gap between a user's natural language intent and structured data modifications. The following diagram illustrates how a user request (e.g., "Add a new character") flows through the prototype's components.

**Prototype Data Flow Diagram**
```mermaid
graph TD
    User["User (WebSocket/Frontend)"] -- "NL Request" --> FastAPI["FastAPI (app/main.py)"]
    FastAPI -- "Message History" --> LangGraph["LangGraph Orchestrator"]
    
    subgraph "Agent Logic Space"
        LangGraph --> MainAgent["MainAgent (core/agent.py)"]
        MainAgent -- "Tool Call" --> ToolRegistry["ToolRegistry (core/tools/)"]
        ToolRegistry -- "SQL Update" --> SQLite["SQLite (Novel Data)"]
        ToolRegistry -- "Vector Insert" --> ChromaDB["ChromaDB (Semantic Index)"]
    end

    MainAgent -- "Draft Content" --> ReviewAgent["ReviewAgent (core/reviewer.py)"]
    ReviewAgent -- "Feedback/Approval" --> MainAgent
    MainAgent -- "Final SSE/WS Event" --> User
```
Sources: [internal/agent/DESIGN.md:9-27](), [README.md:202-210]()

## RAG & Semantic Search (ChromaDB)

The prototype's retrieval system was the precursor to the current `sqlite-vec` implementation. It utilized **ChromaDB** to store document chunks and perform similarity searches.

*   **Embedding Model:** Used OpenAI or local HuggingFace models (preceding the move to **ONNX BGE** [README.md:50-53]()).
*   **Chunking Strategy:** Established the 400-500 token window with overlap to maintain narrative context during retrieval.
*   **Functionality:** Allowed the agent to "remember" details from Chapter 1 while writing Chapter 50 by querying the vector store via a `search_context` tool.

Sources: [README.md:46-53](), [internal/agent/DESIGN.md:63-68]()

## Informed Design for Go Rewrite

The transition from the Python prototype to the Go "Master" version was driven by several technical requirements discovered during prototype testing:

| Feature | Python Prototype (python-master) | Go Implementation (Current) | Reason for Change |
| :--- | :--- | :--- | :--- |
| **Runtime** | Python 3.10+ (Requires Interpreter) | Go 1.25 (Single Binary) | Distribution & Ease of Install |
| **Orchestration** | LangGraph | Custom ReAct Loop [internal/agent/agent.go:321-380]() | Performance & Reduced Overhead |
| **Vector DB** | ChromaDB | `sqlite-vec` + ONNX Runtime | Local execution without heavy C++ deps |
| **UI Bridge** | FastAPI + WebSockets | Wails + `EventsEmit` [internal/agent/DESIGN.md:69-75]() | Tighter Desktop Integration |
| **Version Control** | Manual Snapshots | Internal Git Integration [README.md:207-207]() | Turn-level rollback reliability |

### Mapping Python Concepts to Go Entities
The following diagram maps the prototype's Python classes/concepts to their corresponding Go entities in the current codebase.

**Component Mapping Diagram**
```mermaid
graph LR
    subgraph "Python Prototype"
        PY_Agent["core.agent.Agent"]
        PY_Tools["core.tools.registry"]
        PY_DB["SQLAlchemy Models"]
        PY_Loop["LangGraph.compile()"]
    end

    subgraph "Go Codebase"
        GO_Agent["internal/agent.Agent struct"]
        GO_Tools["internal/mcp_tools.Registry"]
        GO_DB["internal/db.NovelStore (GORM)"]
        GO_Loop["internal/agent.Run() loop"]
    end

    PY_Agent -.-> GO_Agent
    PY_Tools -.-> GO_Tools
    PY_DB -.-> GO_DB
    PY_Loop -.-> GO_Loop
```
Sources: [internal/agent/DESIGN.md:29-57](), [internal/agent/DESIGN.md:77-88](), [README.md:199-210]()

## Technical Debt and Lessons Learned
1.  **Concurrency:** The Python prototype struggled with managing async SQLAlchemy sessions within the recursive LangGraph loops. The Go version moved to a synchronous-looking but internally concurrent loop using `gorm.DB` [internal/agent/DESIGN.md:59-68]().
2.  **Event Handling:** WebSocket management in Python was complex for a desktop app. Switching to **Wails Events** simplified the "Thinking -> Content -> ToolCall" event stream [internal/agent/DESIGN.md:137-179]().
3.  **Safety:** The prototype lacked a formal sandbox. The Go version introduced the **SafePath** and **Approval Service** to prevent the AI from modifying files outside the novel directory [README.md:172-174]().

Sources: [internal/agent/DESIGN.md:1-10](), [README.md:38-45]()

---

