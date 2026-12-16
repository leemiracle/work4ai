<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/prompts.ts](src/agent/prompts.ts)
- [src/memory/chunker.ts](src/memory/chunker.ts)
- [src/memory/database.ts](src/memory/database.ts)
- [src/memory/embeddings.ts](src/memory/embeddings.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/finance/get-financials.ts](src/tools/finance/get-financials.ts)
- [src/tools/finance/get-market-data.ts](src/tools/finance/get-market-data.ts)
- [src/tools/registry.ts](src/tools/registry.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Dexter repository. It serves as a technical reference for onboarding engineers to understand the implementation and data flow associated with these terms.

## Core Agent Concepts

### Agent Loop
The iterative process where the `Agent` class coordinates between the LLM and available tools. Each iteration involves sending the current message history to the LLM, parsing tool calls, executing them via the `AgentToolExecutor`, and appending results back to the history until a final answer is produced or `maxIterations` is reached.
*   **Implementation**: `Agent.run()` in [src/agent/agent.ts:128-174]() manages the while-loop and event emission.
*   **Configuration**: Defaulted to 10 iterations in [src/agent/agent.ts:24-24]().

### Scratchpad
An append-only, newline-delimited JSON (JSONL) file that serves as the single source of truth for all work performed during a single query execution. It tracks initialization, thinking steps, and tool results. It also includes soft limit warnings to guide the LLM and prevent retry loops.
*   **Implementation**: `Scratchpad` class in `src/agent/scratchpad.ts`.
*   **Storage**: Persisted in `.dexter/scratchpad/` with a filename combining a timestamp and a query hash.
*   **Graceful Exit**: Uses call tracking to inject warnings into the prompt if the agent repeats similar queries or exceeds call limits.

### Microcompact
A per-turn lightweight context management strategy that clears the content of old `ToolMessage` entities to save tokens while preserving the logical sequence of the conversation.
*   **Implementation**: `microcompactMessages` function in [src/agent/microcompact.ts:15-15]() (referenced in [src/agent/agent.ts:152-157]()).
*   **Data Flow**: Triggered at the start of every agent iteration before the LLM call [src/agent/agent.ts:152-157]().

### Context Compaction
A heavy-duty context management process where the agent uses an LLM to summarize previous tool results and reasoning into a single block, effectively "resetting" the token count when approaching the model's context window limit.
*   **Implementation**: `compactContext` in [src/agent/compact.ts:14-14]() (referenced in [src/agent/agent.ts:14-14]()).
*   **Threshold**: Calculated based on the model's context window minus a safety buffer [src/utils/tokens.ts:8-8]().

## Tooling & Execution

### Tool Registry
The central repository of all capabilities available to the agent. Each tool is registered with a name, a LangChain `StructuredToolInterface` instance, and both rich and compact descriptions for prompt injection.
*   **Implementation**: `getToolRegistry` in [src/tools/registry.ts:47-161]().
*   **Concurrency**: Tools are marked as `concurrencySafe: true` if they are read-only and can be executed in parallel [src/tools/registry.ts:54-54]().

### Meta-Tools (Routers)
Specialized tools like `get_financials` or `get_market_data` that act as routers. They take a complex user intent and internally map it to specific API calls (e.g., income statements, stock prices) to provide a unified interface to the LLM by performing internal "sub-calls" to more granular tools.
*   **Implementation**: `createGetFinancials` in [src/tools/finance/get-financials.ts:129-158]() and `createGetMarketData` in [src/tools/finance/get-market-data.ts:133-162]().
*   **Logic**: Uses a specialized router prompt to guide a fast LLM call to select specific sub-tools [src/tools/finance/get-financials.ts:79-118]().

### Tool Approval Flow
A safety mechanism for "sensitive" tools (e.g., `write_file`, `edit_file`) that requires explicit user confirmation before execution.
*   **Implementation**: `AgentToolExecutor` in [src/agent/agent.ts:62-70]() handles the approval logic during the tool execution phase.

## Memory & Context

### Memory System
A hybrid storage and retrieval system combining a Markdown-based `MemoryStore` with a SQLite-backed `MemoryDatabase` for vector and keyword search.
*   **Manager**: `MemoryManager` orchestrates indexing and search [src/memory/index.ts:55-72]().
*   **Hybrid Search**: Combines FTS5 keyword matching and cosine similarity on vector embeddings [src/memory/database.ts:86-114]().
*   **Embeddings**: Supports multiple providers including OpenAI, Gemini, and Ollama [src/memory/embeddings.ts:69-117]().

### SOUL.md & RULES.md
Specialized Markdown documents that define Dexter's core personality and user-defined research rules.
*   **SOUL.md**: Defines personality, tone, and behavioral constraints [src/agent/prompts.ts:32-48]().
*   **RULES.md**: Contains user-defined research rules injected into the system prompt [src/agent/prompts.ts:54-61]().

## System Architecture Diagrams

### Agent Execution Data Flow
The following diagram maps the Natural Language Space (User Query) to the Code Entity Space (Agent Logic).

```mermaid
graph TD
    User["User Query (String)"] --> AgentRun["Agent.run() [src/agent/agent.ts]"]
    AgentRun --> History["InMemoryChatHistory [src/utils/in-memory-chat-history.ts]"]
    
    subgraph "Iteration Loop"
        AgentRun --> MC["microcompactMessages() [src/agent/microcompact.ts]"]
        MC --> LLM["callLlmWithMessages() [src/model/llm.ts]"]
        LLM --> ToolCalls["AIMessage (with tool_calls)"]
        ToolCalls --> Executor["AgentToolExecutor [src/agent/agent.ts]"]
        Executor --> Registry["getToolRegistry() [src/tools/registry.ts]"]
        Registry --> MetaTool["get_financials [src/tools/finance/get-financials.ts]"]
        MetaTool --> SubTool["get_income_statements [src/tools/finance/fundamentals.ts]"]
        SubTool --> Result["Tool Output"]
    end
    
    AgentRun --> Final["AgentEvent (type: done)"]
```
**Sources**: [src/agent/agent.ts:128-174](), [src/tools/registry.ts:47-161](), [src/tools/finance/get-financials.ts:129-158]()

### Context & Memory Integration
This diagram shows how different memory entities are synthesized into the LLM's system prompt.

```mermaid
graph LR
    subgraph "Filesystem (.dexter/)"
        Soul["SOUL.md"]
        Rules["RULES.md"]
        MemFiles["memory/*.md"]
    end

    subgraph "Context Assembly"
        BP["buildSystemPrompt() [src/agent/prompts.ts]"]
        MM["MemoryManager [src/memory/index.ts]"]
        DB["MemoryDatabase [src/memory/database.ts]"]
        SR["discoverSkills() [src/skills/registry.ts]"]
    end

    Soul --> BP
    Rules --> BP
    MemFiles --> MM
    MM --> DB
    SR --> BP
    MM -->|loadSessionContext| BP
    
    BP --> Agent["Agent.create() [src/agent/agent.ts]"]
    Agent --> Provider["resolveProvider() [src/providers.ts]"]
```
**Sources**: [src/agent/prompts.ts:112-120](), [src/agent/agent.ts:77-123](), [src/memory/index.ts:55-117](), [src/skills/registry.ts:62-78]()

## Key Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JSONL** | Newline-delimited JSON. Used for scratchpad logs to allow resilient appending. | N/A |
| **Token Usage** | Metadata returned by LLMs indicating input, output, and total tokens consumed. | [src/model/llm.ts:176-202]() |
| **Channel** | The interface through which the agent communicates (e.g., `cli`, `whatsapp`). | [src/agent/prompts.ts:115-115]() |
| **Group Context** | Metadata about a WhatsApp group (members, group name) used to adjust agent behavior. | [src/agent/prompts.ts:171-180]() |
| **Heartbeat** | A periodic check/task system that Dexter uses to maintain state or perform scheduled research. | [src/tools/registry.ts:127-132]() |
| **Skill** | A predefined, multi-step workflow (e.g., DCF Valuation) that orchestrates multiple tools via `SKILL.md`. | [src/skills/registry.ts:62-78]() |
| **FTS5** | SQLite Full-Text Search extension used for keyword-based memory retrieval. | [src/memory/database.ts:55-58]() |
| **MMR** | Maximum Marginal Relevance. A re-ranking algorithm used to balance relevance and diversity in memory search. | [src/memory/index.ts:31-31]() |
| **Provider** | An LLM service abstraction (OpenAI, Anthropic, etc.) handled via factories. | [src/model/llm.ts:68-144]() |
| **Fast Model** | A smaller, faster model variant used for routing and summarization tasks. | [src/providers.ts:15-16]() |

**Sources**: [src/model/llm.ts:1-202](), [src/agent/prompts.ts:1-202](), [src/memory/database.ts:38-72](), [src/skills/registry.ts:1-125](), [src/providers.ts:1-111]()