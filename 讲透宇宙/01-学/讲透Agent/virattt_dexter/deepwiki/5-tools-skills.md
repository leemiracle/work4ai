<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 5 Tools & Skills · fetched 2026-11-13 -->

# Tools & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



This document provides a comprehensive overview of Dexter's tool ecosystem and skills system. Tools are the primary mechanism by which the agent interacts with external data sources, APIs, and systems to gather information and perform actions. Skills orchestrate multiple tools into multi-step workflows for complex tasks.

For implementation details on specific tool categories, see:
- Financial tools: [Financial Data Tools](#5.2), [Stock Screener & Fundamentals](#5.3), [Market Data & News Tools](#5.4), [SEC Filings Tools](#5.5)
- Web capabilities: [Web Search Tools](#5.6), [Browser Tool](#5.7)
- Skills orchestration: [Skills System Overview](#5.8), [Built-in Skills](#5.9)
- Memory: [Memory Tools](#5.10)
- Developer guides: [Creating New Tools](#5.11)

## Tool System Architecture

Dexter's tool system is built around a central registry that manages tool discovery, registration, and provisioning to the agent. The architecture supports multiple tool types with varying levels of abstraction, including specialized financial tools, general-purpose web tools, and agentic delegation tools.

### Tool Registry Structure

```mermaid
graph TB
    subgraph "Agent_Core"
        Agent["Agent.run()"]
        Executor["AgentToolExecutor"]
    end
    
    subgraph "Registry_Module"
        getToolRegistry["getToolRegistry(model)"]
        RegisteredTool["RegisteredTool Interface"]
    end
    
    subgraph "Financial_Tools"
        get_financials["createGetFinancials(model)"]
        get_market_data["createGetMarketData(model)"]
        read_filings["createReadFilings(model)"]
        stock_screener["createScreenStocks(model)"]
    end
    
    subgraph "Web_&_Browser"
        web_fetch["createWebFetch(model)"]
        browser["browserTool"]
        web_search["createWebSearchTool()"]
    end
    
    subgraph "System_&_Memory"
        memory["memory_search / memory_update"]
        files["read_file / write_file / edit_file"]
        subagent["spawn_subagent"]
        automation["heartbeat / cron"]
    end
    
    Agent -->|"calls"| getToolRegistry
    getToolRegistry --> RegisteredTool
    
    RegisteredTool --> get_financials
    RegisteredTool --> get_market_data
    RegisteredTool --> read_filings
    RegisteredTool --> stock_screener
    
    RegisteredTool --> web_fetch
    RegisteredTool --> browser
    RegisteredTool --> web_search
    
    RegisteredTool --> memory
    RegisteredTool --> files
    RegisteredTool --> subagent
    RegisteredTool --> automation
    
    Executor -->|"invokes"| RegisteredTool
```
**Sources:** [src/tools/registry.ts:47-161]()

The `getToolRegistry(model)` function at [src/tools/registry.ts:47-161]() serves as the central entry point for tool provisioning. It returns an array of `RegisteredTool` objects, each containing:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Tool identifier matching the tool's name property [src/tools/registry.ts:29]() |
| `tool` | StructuredToolInterface | LangChain tool instance implementing the logic [src/tools/registry.ts:31]() |
| `description` | string | Rich description for system prompt injection [src/tools/registry.ts:33]() |
| `compactDescription` | string | 1-2 sentence description for token optimization [src/tools/registry.ts:35]() |
| `concurrencySafe` | boolean | Whether the tool can execute in parallel [src/tools/registry.ts:37]() |

## Tool Categories

Dexter's tools are organized into functional categories based on their abstraction level and purpose:

### Financial Intelligence Tools

These tools provide access to institutional-grade financial data via specialized wrappers that handle multi-company and multi-metric queries.

| Tool | Function | Purpose |
|------|----------|---------|
| `get_financials` | `createGetFinancials(model)` | Financial statements and metrics (Income, Balance, Cash Flow) [src/tools/registry.ts:49-55]() |
| `get_market_data` | `createGetMarketData(model)` | Stock/crypto prices, company news, and insider trades [src/tools/registry.ts:56-62]() |
| `read_filings` | `createReadFilings(model)` | SEC filings (10-K, 10-Q, 8-K) section extraction [src/tools/registry.ts:63-69]() |
| `stock_screener` | `createScreenStocks(model)` | Screen stocks by financial criteria like P/E or growth [src/tools/registry.ts:70-76]() |

**Sources:** [src/tools/registry.ts:49-76]()

### Web & Search Capabilities

Dexter supports multiple search providers with conditional registration based on available API keys. The `createWebSearchTool` function builds a fallback chain over configured providers [src/tools/registry.ts:165-180]().

```mermaid
graph LR
    Start["Check API Keys"]
    Exa["EXASEARCH_API_KEY"]
    Perp["PERPLEXITY_API_KEY"]
    Tav["TAVILY_API_KEY"]
    
    Start --> Exa
    Exa --"Yes"--> ToolExa["web_search (Exa)"]
    Exa --"No"--> Perp
    Perp --"Yes"--> ToolPerp["web_search (Perplexity)"]
    Perp --"No"--> Tav
    Tav --"Yes"--> ToolTav["web_search (Tavily)"]
```
**Sources:** [src/tools/registry.ts:165-185]()

In addition to general search, the `browser` tool provides Playwright-based interactive navigation for JavaScript-heavy sites [src/tools/registry.ts:99-104]().

### Memory & Persistence

The memory system allows Dexter to maintain context across sessions and store user preferences through a hybrid search mechanism.

| Tool | Implementation | Purpose |
|------|----------------|---------|
| `memory_search` | `memorySearchTool` | Search persistent memory and past conversations [src/tools/registry.ts:141-146]() |
| `memory_get` | `memoryGetTool` | Read specific memory file sections by line range [src/tools/registry.ts:148-153]() |
| `memory_update` | `memoryUpdateTool` | Add, edit, or delete persistent memory entries [src/tools/registry.ts:155-160]() |

**Sources:** [src/tools/registry.ts:141-160]()

## Skills System

Skills are multi-step workflows defined in `SKILL.md` files. They are discovered dynamically and exposed to the agent via a specialized `skillTool` [src/tools/registry.ts:7]().

### Skill Discovery & Loading

The `discoverSkills()` function scans directories for skills, prioritizing project-specific skills over built-in ones [src/skills/registry.ts:15-18]().

```mermaid
graph TD
    Registry["discoverSkills()"]
    Builtin["src/skills/ (builtin)"]
    Project[".dexter/skills/ (project)"]
    
    Registry --> Builtin
    Registry --> Project
    
    Project --"Overrides"--> Builtin
    
    Registry --> Metadata["SkillMetadata (Name/Description)"]
    Metadata --> Prompt["System Prompt Injection"]
```
**Sources:** [src/skills/registry.ts:15-78](), [src/skills/types.ts:12-21]()

### Skill Execution Flow

1.  **Discovery**: Agent sees available skills in its system prompt generated by `buildSkillMetadataSection()` [src/skills/registry.ts:107-117]().
2.  **Invocation**: Agent calls the `skill` tool with a skill name and arguments.
3.  **Loading**: The system loads the full `instructions` from the `SKILL.md` file on-demand via `getSkill(name)` [src/skills/registry.ts:86-99]().
4.  **Execution**: The skill body (Markdown instructions) is provided to the agent to guide a multi-step orchestration of other tools.

**Sources:** [src/skills/types.ts:27-30](), [src/skills/registry.ts:62-117]()

## Tool Approval & Safety

Dexter categorizes tools by their potential impact. Tools that modify the environment or local filesystem require explicit user approval.

- **Read-Only (Concurrency Safe)**: `get_financials`, `get_market_data`, `read_filings`, `stock_screener`, `web_fetch`, `browser`, `read_file`, `memory_search`, `spawn_subagent` [src/tools/registry.ts:54, 61, 68, 75, 82, 96, 103, 110, 145]().
- **Write/Modify (Requires Approval)**: `write_file`, `edit_file`, `memory_update` [src/tools/registry.ts:117, 124, 159]().

The `concurrencySafe` flag in the `RegisteredTool` metadata informs the `AgentToolExecutor` whether multiple tool calls can be dispatched simultaneously to improve performance [src/tools/registry.ts:37]().

**Sources:** [src/tools/registry.ts:27-161]()

---

