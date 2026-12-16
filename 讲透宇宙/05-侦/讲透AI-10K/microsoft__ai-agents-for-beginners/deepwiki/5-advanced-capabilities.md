<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/ai-agents-for-beginners · page 5 Advanced Capabilities · fetched 2026-11-19 -->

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

