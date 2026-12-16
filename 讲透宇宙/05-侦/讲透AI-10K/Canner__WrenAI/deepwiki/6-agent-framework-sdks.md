<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 6 Agent Framework SDKs · fetched 2026-11-19 -->

# Agent Framework SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/wren-langchain/CHANGELOG.md](sdk/wren-langchain/CHANGELOG.md)
- [sdk/wren-langchain/pyproject.toml](sdk/wren-langchain/pyproject.toml)
- [sdk/wren-langchain/src/wren_langchain/__init__.py](sdk/wren-langchain/src/wren_langchain/__init__.py)
- [sdk/wren-pydantic/CHANGELOG.md](sdk/wren-pydantic/CHANGELOG.md)
- [sdk/wren-pydantic/pyproject.toml](sdk/wren-pydantic/pyproject.toml)
- [sdk/wren-pydantic/src/wren_pydantic/__init__.py](sdk/wren-pydantic/src/wren_pydantic/__init__.py)

</details>



The Agent Framework SDKs provide high-level Python adapters that expose a CLI-prepared Wren project as a toolkit for popular AI agent frameworks. These SDKs allow agents to perform schema resolution, memory recall, and governed SQL execution by leveraging the underlying semantic layer (MDL) and memory subsystem [sdk/wren-langchain/pyproject.toml:31-32](), [sdk/wren-pydantic/pyproject.toml:31-32]().

### Overview of Integration
Wren AI supports two primary Python agent frameworks. Each SDK acts as a thin wrapper around the `wrenai` core logic, ensuring that business rules captured in instructions and context indexed in memory are available to the LLM [sdk/wren-langchain/pyproject.toml:5-15](), [sdk/wren-pydantic/pyproject.toml:5-15]().

| Framework | Package Name | Primary Use Case |
| --- | --- | --- |
| **LangChain / LangGraph** | `wren-langchain` | Building ReAct agents or complex stateful graphs with LangGraph [sdk/wren-langchain/pyproject.toml:6-16]() |
| **Pydantic AI** | `wren-pydantic` | Building agents with strong type safety and structured output support [sdk/wren-pydantic/pyproject.toml:6-16]() |

### Bridging Natural Language to Code Entities

The following diagrams illustrate how the SDKs bridge the "Natural Language Space" (user questions) to the "Code Entity Space" (Wren's internal planning and execution components).

**SDK Orchestration Flow**
This diagram shows how a `WrenToolkit` instance coordinates between framework-specific tools and the core `wrenai` CLI/SDK logic.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    User["UserQuestion"]
  end

  subgraph "AgentFrameworkSDKs"
    WT["WrenToolkit"]
    subgraph "Tools"
      WQ["wren_query"]
      WDP["wren_dry_plan"]
      WFC["wren_fetch_context"]
    end
  end

  subgraph "CodeEntitySpace"
    WE["WrenEngine"]
    MS["MemoryStore"]
    CTER["cte_rewriter.py"]
    Conn["ConnectorABC"]
  end

  User --> WT
  WT --> WQ & WDP & WFC
  WQ --> WE
  WFC --> MS
  WE --> CTER
  CTER --> Conn
```
Sources: [sdk/wren-langchain/pyproject.toml:30-41](), [sdk/wren-pydantic/pyproject.toml:30-37](), [sdk/wren-langchain/src/wren_langchain/__init__.py:3-15](), [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-15]()

**Query Execution Sequence**
This sequence traces a request from an LLM tool call through the SDK components to the governed SQL output.

```mermaid
sequenceDiagram
  participant LLM as "LLM / Agent"
  participant SDK as "WrenToolkit (SDK)"
  participant Core as "WrenEngine (Python)"
  participant Rust as "wren-core-py (Python Bindings)"
  participant DB as "Data Source"

  LLM->>SDK: call wren_query(sql)
  SDK->>Core: query(sql)
  Core->>Rust: transform_sql(sql)
  Rust-->>Core: Transpiled SQL (CTEs)
  Core->>DB: execute via ConnectorABC
  DB-->>LLM: Result (pyarrow.Table)
```
Sources: [sdk/wren-langchain/src/wren_langchain/__init__.py:3-15](), [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-15]()

---

### [wren-langchain: LangChain and LangGraph Integration](#6.1)

The `wren-langchain` SDK provides a `WrenToolkit` [sdk/wren-langchain/src/wren_langchain/__init__.py:3-3]() that integrates with LangChain agents and LangGraph state graphs. It exposes runtime tools (`wren_query`, `wren_dry_plan`, `wren_list_models`) and memory tools (`wren_fetch_context`, `wren_recall_queries`, `wren_store_query`). 

The toolkit automatically detects memory index availability and generates system prompts incorporating project instructions. For details, see [wren-langchain: LangChain and LangGraph Integration](#6.1).

### [wren-pydantic: Pydantic AI Integration](#6.2)

The `wren-pydantic` SDK is tailored for Pydantic AI [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-5](), focusing on type safety and structured outputs. It provides a `toolset()` method returning a `FunctionToolset` compatible with Pydantic AI agents, along with automatic `ModelRetry` conversion for SQL errors and strict validation. For details, see [wren-pydantic: Pydantic AI Integration](#6.2).

### [Shared SDK Internals: Prompts and Providers](#6.3)

Both SDKs share internal infrastructure for instruction generation (`_prompt.py`, `_instructions.py`), MDL source providers, and conftest test fixtures. For details, see [Shared SDK Internals: Prompts and Providers](#6.3).

### Shared Prerequisites
Both SDKs require a CLI-prepared Wren project. Before initializing `WrenToolkit.from_project()`, ensure the project is set up:
1. `wren profile add` — Setup connection credentials.
2. `wren context init` — Initialize project structure.
3. `wren context build` — Produces the `target/mdl.json` manifest.
4. `wren memory index` — (Optional) Required for memory tools.

Sources: [sdk/wren-langchain/pyproject.toml:30-41](), [sdk/wren-pydantic/pyproject.toml:30-37]()

---

