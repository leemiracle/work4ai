<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SOUL.md](SOUL.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/types.ts](src/tools/types.ts)

</details>



## Purpose and Scope

Dexter is an autonomous financial research agent that thinks, plans, and learns as it works. Built with **TypeScript** and the **Bun** runtime, it is designed to decompose complex financial queries into structured research plans, execute those plans using real-time market data, and iteratively refine results through self-reflection.

Unlike standard search-and-retrieval systems, Dexter operates as a "researcher who thinks," applying value-investing principles inspired by Warren Buffett and Charlie Munger. It leverages a sophisticated tool ecosystem to pull SEC filings, run DCF valuations, and perform web searches, ensuring all answers are data-backed and rigorously validated.

The system is designed for high observability, logging every internal reasoning step and tool interaction to a local scratchpad for transparency and debugging.

**Sources:** [package.json:1-9](), [README.md:1-32](), [SOUL.md:1-12]()

## System Architecture

Dexter is organized into a modular architecture where multiple user interfaces (CLI, WhatsApp, and Evaluation Runner) interact with a central **Agent Core**. This core manages the lifecycle of a research task, from initial planning to final answer generation, while delegating data acquisition to a specialized tool layer.

### System Component Map

The diagram below maps the relationship between the user-facing interfaces and the underlying code entities.

```mermaid
graph TB
    subgraph "User Interfaces (Code Entity Space)"
        CLI["CLI Entry<br/>src/index.tsx"]
        WhatsApp["WhatsApp Gateway<br/>src/gateway/index.ts"]
        Eval["Eval Runner<br/>src/evals/run.ts"]
    end
    
    subgraph "Agent Core (src/agent/)"
        Agent["Agent Class<br/>agent.ts"]
        Prompts["Prompt Logic<br/>prompts.ts"]
        Executor["AgentToolExecutor<br/>tool-executor.ts"]
        Scratchpad["Scratchpad Class<br/>scratchpad.ts"]
    end
    
    subgraph "LLM Layer (src/model/)"
        LlmRouter["LLM Router<br/>llm.ts"]
        Providers["Provider Registry<br/>src/providers.ts"]
    end
    
    subgraph "Tool Ecosystem (src/tools/)"
        Registry["Tool Registry<br/>registry.ts"]
        SearchTools["Web Search<br/>search/exa.ts"]
        FinTools["Financial Data<br/>financial_datasets/"]
        Browser["Browser Tool<br/>browser/"]
    end
    
    CLI --> Agent
    WhatsApp --> Agent
    Eval --> Agent
    
    Agent --> Prompts
    Agent --> LlmRouter
    Agent --> Executor
    Agent --> Scratchpad
    
    LlmRouter --> Providers
    Executor --> Registry
    Registry --> SearchTools
    Registry --> FinTools
    Registry --> Browser
```

**Sources:** [package.json:6-14](), [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35]()

## Core Components

The system's intelligence is distributed across several key components that handle reasoning, tool execution, and state management.

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Agent Orchestrator** | `Agent` | Coordinates the iterative loop, handles message history, and emits `AgentEvent` objects. |
| **Tool Executor** | `AgentToolExecutor` | Manages concurrent tool execution, handles tool approvals, and formats results for the LLM. |
| **Context Tracker** | `Scratchpad` | Records every reasoning step and tool result to `.dexter/scratchpad/` for debugging. |
| **LLM Interface** | `getChatModel()` | Provides a unified interface for OpenAI, Anthropic, Google, xAI, and local Ollama models. |
| **Search Providers** | `exaSearch` / `tavilySearch` | Interfaces with Exa and Tavily APIs to provide the agent with live web information. |

**Sources:** [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35](), [README.md:138-160]()

## Query Execution Flow

The following diagram bridges the **Natural Language Space** (the user's query) to the **Code Entity Space** (the functions and classes that process it).

```mermaid
sequenceDiagram
    participant User
    participant CLI as "src/index.tsx"
    participant Agent as "Agent.run()"
    participant Prompts as "src/agent/prompts.ts"
    participant LLM as "src/model/llm.ts"
    participant Executor as "AgentToolExecutor"
    
    User->>CLI: Enters financial query
    CLI->>Agent: Calls run(query)
    
    Agent->>Prompts: buildSystemPrompt()
    Note over Prompts: Injects SOUL.md & RULES.md
    
    loop Iterative Reasoning
        Agent->>LLM: callLlmWithMessages()
        LLM-->>Agent: Returns ToolCalls or Final Answer
        
        alt Has ToolCalls
            Agent->>Executor: executeAll(tool_calls)
            Executor->>Executor: Executes tools (e.g., get_income_statements)
            Executor-->>Agent: Returns formatted ToolMessages
        else Has Final Answer
            Agent-->>CLI: Yields DoneEvent
        end
    end
    
    CLI-->>User: Renders Markdown response
```

### Execution Characteristics
- **Autonomous Planning**: The agent uses the system prompt to decompose the user's intent into discrete steps.
- **Concurrent Tooling**: `AgentToolExecutor` can run multiple data requests in parallel to reduce latency.
- **Self-Correction**: If a tool returns an error or insufficient data, the agent can re-plan and try a different approach in the next iteration.
- **Observability**: Every action is logged to a JSONL scratchpad file in `.dexter/scratchpad/`, allowing developers to inspect the "thinking" process, raw tool results, and LLM summaries.

**Sources:** [README.md:32-45](), [README.md:138-160](), [src/tools/types.ts:6-12]()

## Technology Stack

Dexter is built on a modern, high-performance stack optimized for terminal-based AI agents.

| Technology | Purpose |
|------------|---------|
| **Bun** | Runtime, package manager, and test runner. |
| **TypeScript** | Primary language for the entire codebase. |
| **LangChain** | Integration with LLM providers and standardized message schemas (e.g., `DynamicStructuredTool`). |
| **pi-tui** | Framework for building the interactive Terminal User Interface. |
| **Playwright** | Powers the `browser` tool for web navigation and content extraction. |
| **Better-SQLite3** | Local database for long-term memory and session persistence. |
| **Exa / Tavily** | External APIs used for web search and information retrieval. |

**Sources:** [package.json:20-45](), [README.md:48-72](), [src/tools/search/exa.ts:1-5](), [src/tools/search/tavily.ts:1-5]()

---

