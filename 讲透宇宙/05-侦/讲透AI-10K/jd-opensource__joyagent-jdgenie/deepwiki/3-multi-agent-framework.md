<!-- source: DeepWiki mcp.deepwiki.com · repo jd-opensource/joyagent-jdgenie · page 3 Multi-Agent Framework · fetched 2026-11-19 -->

# Multi-Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [docs/img/deploy.png](docs/img/deploy.png)
- [docs/img/wechat2.png](docs/img/wechat2.png)
- [genie-backend/src/main/resources/application.yml](genie-backend/src/main/resources/application.yml)

</details>



This page is the parent section for the agent framework that runs inside `genie-backend`. It covers the overall design: agent modes, the tool dispatch layer, the DAG execution engine, and the three core innovations that distinguish JoyAgent-JDGenie from a plain orchestration framework. For backend infrastructure (Spring Boot setup, Maven build, LLM configuration), see the Backend Service section ([7](#7)). For individual tool implementations in `genie-tool`, see the Tool Service section ([8](#8)).

---

## What the Framework Does

The multi-agent framework accepts a user query, selects an appropriate agent mode, decomposes the work into tasks (optionally using a Planner LLM), executes each task by dispatching tool calls, and streams results back to the browser over SSE.

All framework configuration lives in `genie-backend/src/main/resources/application.yml` under the `autobots.autoagent` namespace. The entry point into the framework is `GenieController#buildToolCollection`, which assembles a `ToolCollection` containing all registered `BaseTool` instances before routing a query to an agent.

Sources: [genie-backend/src/main/resources/application.yml:55-131]()

---

## Framework Components

**Framework Architecture diagram: code entities in genie-backend**

```mermaid
flowchart TD
    subgraph "HTTP Layer"
        EP["POST /web/api/v1/gpt/queryAgentStreamIncr"]
    end

    subgraph "GenieController"
        BTC["buildToolCollection()"]
        POOL["ToolCollection\n(BaseTool instances + MCP tools)"]
    end

    subgraph "Agent Modes (autobots.autoagent.*)"
        PLANNER["planner\n(system_prompt, next_step_prompt,\nmodel_name, max_steps)"]
        EXECUTOR["executor\n(system_prompt, next_step_prompt,\nmodel_name, max_steps, max_observe)"]
        REACT["react\n(system_prompt, next_step_prompt,\nmodel_name, max_steps)"]
    end

    subgraph "DAG Execution Engine"
        DAG["High-concurrency DAG runner"]
    end

    subgraph "Tool Dispatch"
        PT["plan_tool"]
        CA["code_agent → :1601"]
        RT["report_tool → :1601"]
        FT["file_tool"]
        DS["deep_search_tool → :1601"]
        MCP["MCP tools → :8188"]
    end

    subgraph "Streaming Output"
        SSE["SSE chunks → browser"]
    end

    EP --> BTC --> POOL
    POOL --> PLANNER
    POOL --> EXECUTOR
    POOL --> REACT
    PLANNER --> DAG
    EXECUTOR --> DAG
    REACT --> DAG
    DAG --> PT & CA & RT & FT & DS & MCP
    DAG --> SSE
```

Sources: [genie-backend/src/main/resources/application.yml:55-131](), [README_EN.md:202-213]()

---

## Agent Modes

The framework provides three agent modes. Mode selection is driven by the incoming request configuration.

| Mode | Config Key | Role | Typical Use |
|---|---|---|---|
| Plan & Executor | `autobots.autoagent.planner` + `autobots.autoagent.executor` | Planner LLM decomposes work into a task list; Executor LLM runs each task with tool calls | Complex multi-step tasks |
| React | `autobots.autoagent.react` | Single LLM iterates through Thought → Action → Observation cycles | Simpler, reactive queries |

Both modes ultimately funnel through the same DAG execution engine and the same tool dispatch layer.

**Agent mode selection and execution flow**

```mermaid
flowchart LR
    Q["Incoming query"] --> SEL{"Agent mode\nselection"}

    SEL -->|"complex / multi-step"| PE_FLOW

    subgraph PE_FLOW["Plan and Executor Mode"]
        direction TB
        PL["Planner LLM\nmodel_name: gpt-4.1\nmax_steps: 40"]
        PL -->|"create task list\nvia plan_tool"| TASKS["Task DAG"]
        TASKS --> EX["Executor LLM\nmodel_name: gpt-4.1\nmax_steps: 40\nmax_observe: 10000"]
    end

    SEL -->|"simple / reactive"| RE_FLOW

    subgraph RE_FLOW["React Mode"]
        direction TB
        RT["React LLM\nmodel_name: gpt-4.1\nmax_steps: 40"]
        RT -->|"Thought"| ACT["Action: tool call"]
        ACT -->|"Observation"| RT
    end

    PE_FLOW --> DISPATCH["Tool Dispatcher"]
    RE_FLOW --> DISPATCH
    DISPATCH --> STREAM["SSE stream"]
```

Sources: [genie-backend/src/main/resources/application.yml:57-75]()

---

## Tool Registration

Tools are registered in `GenieController#buildToolCollection` and exposed to every agent uniformly. The `BaseTool` Java interface defines the contract for all tools, both built-in and custom:

| Method | Purpose |
|---|---|
| `getName()` | Unique tool identifier used by the LLM in function calls |
| `getDescription()` | Natural language description exposed to the LLM |
| `toParams()` | JSON Schema describing the tool's parameters |
| `execute(Object input)` | Implementation called by the dispatcher |

Built-in tools defined in `application.yml` under `autobots.autoagent.tool`:

| Tool key | Purpose | Backend |
|---|---|---|
| `plan_tool` | Create and mark task plan steps | Internal |
| `code_agent` | Python code execution | `genie-tool :1601` |
| `report_tool` | Generate HTML / PPT / Markdown reports | `genie-tool :1601` |
| `file_tool` | Read and write files | Internal + file server |
| `deep_search_tool` | Internet search | `genie-tool :1601` |
| MCP tools | External tool servers | `genie-client :8188` |

Sources: [genie-backend/src/main/resources/application.yml:76-130](), [README.md:313-354]()

---

## Three Core Innovations

The framework is built around three innovations beyond a basic orchestration loop.

### 1. Multi-level and Multi-pattern Thinking

The framework operates at two planning levels simultaneously:

- **Work level** — the Planner agent decomposes a full user task into an ordered list of sub-tasks. This happens before any tool calls are made.
- **Task level** — the Executor agent (or React agent) works through each sub-task by iterating its own Thought → Action → Observation cycle.

The two agent *patterns* (Plan & Executor and React) can be mixed. Simple queries go directly to React mode, while complex multi-step tasks pass through the Planner before reaching the Executor.

For full details, see [Multi-level and Multi-pattern Thinking (3.5)](#3.5).

### 2. Cross-Task Workflow Memory

The system can store the context of completed tasks and inject relevant prior workflow context into the DAG before execution begins. This allows the framework to reuse successful plans when it encounters similar queries.

For full details, see [Cross-Task Workflow Memory (3.7)](#3.7).

### 3. Tool Evolution via Auto-disassembly and Reassembly

Rather than requiring manual authoring of every new tool, the framework can implicitly decompose existing tools into atomic sub-tools and use an LLM to automatically reassemble them into new composite tools. This approach reduces the error rate compared to generating new tools from scratch.

For full details, see [Tool Evolution System (3.6)](#3.6).

Sources: [README_EN.md:219-232](), [README.md:226-234]()

---

## Configuration Reference

The table below maps the top-level YAML keys to the framework components they configure.

| YAML path | What it configures |
|---|---|
| `llm.default` | Default LLM endpoint, key, model, and token limits |
| `llm.settings` | Named model overrides (e.g. alternate models per agent) |
| `autobots.autoagent.planner` | Planner agent prompts, model, step limits |
| `autobots.autoagent.executor` | Executor agent prompts, model, step limits, observation truncation |
| `autobots.autoagent.react` | React agent prompts, model, step limits |
| `autobots.autoagent.tool.*` | Per-tool descriptions and JSON Schema parameter specs |
| `autobots.autoagent.code_interpreter_url` | Base URL for `genie-tool` (default `http://127.0.0.1:1601`) |
| `autobots.autoagent.mcp_client_url` | Base URL for `genie-client` (default `http://127.0.0.1:8188`) |
| `autobots.autoagent.mcp_server_url` | Comma-separated SSE URLs of external MCP servers |

Sources: [genie-backend/src/main/resources/application.yml:38-131]()

---

## Child Pages

The following pages cover each component of the framework in detail:

| Page | Topic |
|---|---|
| [Framework Overview (3.1)](#3.1) | GenieController, ToolCollection, DAG engine, streaming |
| [Planner Agent (3.2)](#3.2) | Task decomposition, plan_tool command set, prompts |
| [Executor Agent (3.3)](#3.3) | Per-task execution, tool call guidelines, prompts |
| [React Agent (3.4)](#3.4) | Thought-Action-Observation loop, when it is selected |
| [Multi-level and Multi-pattern Thinking (3.5)](#3.5) | How the two levels and two patterns interoperate |
| [Tool Evolution System (3.6)](#3.6) | Atom-tool disassembly and reassembly mechanism |
| [Cross-Task Workflow Memory (3.7)](#3.7) | Storage, retrieval, and injection of prior task context |

---

